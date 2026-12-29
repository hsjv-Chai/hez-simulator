import assert from 'node:assert/strict'
import { test } from 'node:test'
import * as T from 'three'
import { reflectionLayer } from '../../src/reflections.js'
import { decodeTree } from '../../src/foliage.js'
import { makeSurfaces } from '../../src/surfaces.js'
import { crownTemplate, sprays, setDetail } from '../src/canopy.js'
import { landscape } from '../src/garden.js'
import trees from '../assets/trees.json' with { type: 'json' }
import plants from '../assets/plants.json' with { type: 'json' }

const treeKinds = Object.keys(trees)
const shrubs = ['bush', 'hedge', 'flower']
const vector = (attr, i) => new T.Vector3().fromBufferAttribute(attr, i)

test('each folded leaf has its own attachment and survives on the same twig at lower detail', () => {
  for (const kind of [...treeKinds, ...shrubs]) {
    const levels = sprays(kind)
    const { position, uv, petiole } = levels[0].attributes
    for (const attr of Object.values(levels[0].attributes)) assert.ok(attr.array.every(Number.isFinite))
    const blades = new Set()
    for (const [level, geometry] of levels.entries()) {
      assert.equal(geometry.attributes.position, position)
      assert.equal(geometry.attributes.petiole, petiole)
      const faces = geometry.index.array
      if (level) assert.ok(faces.length < levels[level - 1].index.count)
      for (let i = 0; i < faces.length; i += 3) {
        const a = faces[i],
          b = faces[i + 1],
          c = faces[i + 2]
        assert.ok(Math.max(a, b, c) < position.count)
        if (uv.getY(a) === -1) {
          assert.equal(uv.getY(b), -1)
          assert.equal(uv.getY(c), -1)
          continue
        }
        // No triangle may bridge two blades or span a whole cluster.
        const base = vector(petiole, a)
        for (const id of [a, b, c]) {
          assert.ok(petiole.getW(id) >= level)
          assert.ok(vector(petiole, id).equals(base))
          assert.ok(vector(position, id).distanceTo(base) < 0.23, kind)
        }
        const key = base.toArray().join(',')
        if (level) assert.ok(blades.has(key))
        else blades.add(key)
      }
    }
    assert.ok(blades.size > 250, kind)
    for (let i = 0; i < position.count; i++) {
      if (uv.getY(i) === -1) continue
      // Two triangles fold about a common midrib, whose base is on the stem.
      const [base, left, right, tip] = [0, 1, 2, 3].map((j) => vector(position, i + j))
      const root = base.clone().lerp(tip, -uv.getY(i) / (uv.getY(i + 3) - uv.getY(i)))
      assert.ok(root.distanceTo(vector(petiole, i)) < 1e-6)
      const axis = tip.sub(base)
      const cross = left.sub(base).cross(axis).normalize()
      assert.ok(Math.abs(cross.dot(right.sub(base))) > 1e-4, kind + ' flat leaf')
      i += 3
    }
  }
})

test('original crown centres carry three independent axes and share one set of instance buffers per species', () => {
  for (const kind of treeKinds) {
    const source = decodeTree(trees[kind][1])
    const make = crownTemplate(kind, source, new T.MeshBasicMaterial())
    const first = make(),
      second = make()
    assert.equal(first.instanceMatrix, second.instanceMatrix)
    assert.equal(first.instanceColor, second.instanceColor)
    assert.equal(first.geometry, second.geometry)
    const position = source.attributes.position
    assert.equal(first.count * 9, position.count)
    const matrix = new T.Matrix4()
    for (let i = 0; i < first.count; i++) {
      first.getMatrixAt(i, matrix)
      assert.ok(matrix.determinant() > 0.01, kind + ' collapsed twig')
      const center = new T.Vector3()
      for (let j = 0; j < 8; j++) center.addScaledVector(vector(position, 9 * i + j), 0.125)
      assert.ok(center.distanceTo(new T.Vector3().setFromMatrixPosition(matrix)) < 1e-5)
    }
    const range = new T.Vector2(10, 18)
    const [near, mid, far] = first.userData.levels
    for (const [distance, expected] of [
      [1, near],
      [11, near],
      [13, mid],
      [11, mid],
      [19, mid],
      [22, far],
      [19, far],
      [18, mid],
      [10, near],
    ]) {
      setDetail(first, distance, range)
      assert.equal(first.geometry, expected)
      assert.equal(second.geometry, far)
    }
  }
})

for (const compact of [false, true]) {
  test(`nearby trees and shrubs use individual leaves, including the perimeter and planters (${compact ? 'touch' : 'desktop'})`, () => {
    const materials = makeSurfaces({}, true)
    let captures = 0
    const renderer = {
      capabilities: { maxTextureSize: 4096 },
      getClearColor: () => new T.Color(),
      getClearAlpha: () => 1,
      setRenderTarget() {},
      setClearColor() {},
      render(scene) {
        captures++
        const poses = scene.children.filter((o) => o.material === materials.crown)
        assert.equal(poses.length, treeKinds.length * 5)
        assert.equal(poses.filter((o) => o.rotation.x === Math.PI / 2).length, treeKinds.length)
      },
    }
    const { group, update, mirrorDetail } = landscape(renderer, trees, plants, materials, compact)
    const crowns = group.children.filter((o) => o.material === materials.crown)
    assert.equal(crowns.length, plants.filter(([k]) => treeKinds.includes(k) || k === 'avenue').length)
    assert.equal(new Set(crowns.map((o) => o.instanceMatrix)).size, treeKinds.length)
    assert.ok(!group.children.some((o) => o.material === materials.leaf))
    for (const kind of shrubs) {
      const groups = group.children.filter((o) => o.userData.foliage === kind && o.userData.sprig)
      assert.equal(
        groups.reduce((s, o) => s + o.count, 0),
        plants.filter(([k]) => k === kind).length,
      )
      for (const mesh of groups) {
        assert.equal(mesh.material, materials.shoot)
        assert.ok(mesh.geometry.attributes.petiole)
        if (kind === 'hedge')
          for (const [, x, y, z, , h] of mesh.userData.batch) {
            const original = plants.find((p) => p[0] === kind && p[1] === x && p[3] === z)
            assert.ok(Math.abs(y - h / 2 - 2.139) < 0.001)
            assert.ok(Math.abs(y + h / 2 - original[2] - original[5] / 2) < 0.001)
          }
      }
    }
    const silhouettes = group.children.filter((o) => o.geometry.hasAttribute('column'))
    assert.equal(silhouettes.length, 2)
    for (const mesh of silhouettes) {
      // One quad per tree in each pass. Extra edge-on sheets used to
      // produce horizontal and vertical streaks over the running track.
      assert.equal(mesh.geometry.index.count, 6)
      assert.equal(mesh.geometry.attributes.position.count, 4)
      assert.equal(mesh.material, silhouettes[0].material)
    }
    function moveTo(eye) {
      update(eye)
      // A tree is drawn exactly once, even when the reflection uses another level.
      for (const layer of [0, reflectionLayer]) {
        const far = silhouettes.find((o) => o.layers.isEnabled(layer))
        const close = crowns.filter((o) => o.visible && o.layers.isEnabled(layer))
        assert.equal(close.length + far.count, crowns.length)
        const matrix = new T.Matrix4()
        for (let i = 0; i < far.count; i++) {
          const column = far.geometry.attributes.column.getX(i)
          assert.ok(Number.isInteger(column) && column >= 0 && column < treeKinds.length)
          far.getMatrixAt(i, matrix)
          assert.ok(!close.some((o) => o.matrix.equals(matrix)))
        }
      }
    }
    const eye = crowns[0].userData.center.clone()
    moveTo(eye)
    assert.ok(crowns[0].visible && crowns[0].geometry === crowns[0].userData.levels[0])
    const direct = crowns.map((mesh) => mesh.geometry)
    mirrorDetail(true)
    assert.equal(crowns[0].geometry, crowns[0].userData.levels[1])
    mirrorDetail(false)
    crowns.forEach((mesh, i) => assert.equal(mesh.geometry, direct[i]))
    // Even a sub-threshold step must advance the continuous blade transition.
    update(eye.addScalar(0.1))
    assert.ok(materials.uniforms.leafEye.value.equals(eye))
    // A visitor can stand about five metres from a 24 m tree outside the fence.
    const [, x, y, z, height] = plants.find(([k, x]) => k === 'avenue' && x === 250.173)
    const trunk = new T.Vector3(x, y, z)
    const edge = crowns.find((o) => new T.Vector3().setFromMatrixPosition(o.matrix).distanceTo(trunk) < 0.001)
    const original = new T.Matrix4()
      .makeRotationY(Math.sin(x * 34 + z) * 3)
      .scale(new T.Vector3().setScalar(height / 11.06))
      .setPosition(trunk)
    assert.ok(edge.matrix.elements.every((v, i) => Math.abs(v - original.elements[i]) < 1e-5))
    moveTo(new T.Vector3(245.575, 1.7, -103.975))
    assert.ok(edge.visible)
    moveTo(eye.setY(250))
    assert.ok(crowns.every((o) => !o.visible))
    assert.equal(captures, 1)
  })
}
