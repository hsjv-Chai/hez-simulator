import assert from 'node:assert/strict'
import { test } from 'node:test'
import * as T from 'three'
import plants from '../assets/plants.json' with { type: 'json' }
import { groundcover } from '../src/groundcover.js'

const beds = plants.filter(([kind]) => kind === 'bed')
const material = new T.MeshBasicMaterial()

test('each library bed keeps one tree, with shaded ground cover confined to the soil', () => {
  assert.equal(beds.length, 3)
  const {
    meshes,
    update,
    shade: { texture, rect },
  } = groundcover(beds, material, false)
  assert.equal(meshes.length, beds.length)
  const { width, height, data } = texture.image
  assert.equal(texture.format, T.RedFormat)
  assert.ok(data.length < 200000)
  function shade(x, z) {
    const i = Math.floor((x - rect.x) * rect.z * width)
    const j = Math.floor((z - rect.y) * rect.w * height)
    return data[i + j * width]
  }
  const matrix = new T.Matrix4(),
    point = new T.Vector3()
  for (const [i, [, x, y, z, w, d]] of beds.entries()) {
    const inside = plants.filter(
      ([kind, a, , b]) => kind !== 'bed' && Math.abs(a - x) < w / 2 && Math.abs(b - z) < d / 2,
    )
    assert.deepEqual(
      inside.map((t) => t[0]),
      ['garden'],
    )
    assert.ok(Math.hypot(inside[0][1] - x, inside[0][3] - z) < 0.002)
    assert.ok(shade(x, z) < 64)
    const mesh = meshes[i]
    assert.ok(mesh.isInstancedMesh && mesh.count > 200)
    const levels = [0, 13, 42].map((offset) => {
      update(new T.Vector3(x, y, z + offset))
      return mesh.geometry.attributes
    })
    assert.equal(new Set(levels).size, 3)
    for (let j = 0; j < mesh.count; j++) {
      mesh.getMatrixAt(j, matrix)
      point.setFromMatrixPosition(matrix)
      assert.ok(Math.abs(point.y - y) < 0.001)
      assert.ok(shade(point.x, point.z) < 64)
      for (const { position, uv } of levels) {
        for (let k = 0; k < position.count; k++) {
          point.fromBufferAttribute(position, k).applyMatrix4(matrix)
          assert.ok(Math.abs(point.x - x) < w / 2 && Math.abs(point.z - z) < d / 2, 'leaf crosses the coping')
          assert.ok(Math.hypot(point.x - x, point.z - z) > 0.23, 'leaf intersects the trunk')
          if (uv.getY(k) === 0) assert.ok(point.y < y, 'floating root')
        }
      }
    }
  }
})

test('distance changes the blade detail independently without moving the plants', () => {
  const desktop = groundcover(beds, material, false)
  const compact = groundcover(beds, material, true)
  assert.deepEqual(desktop.shade.texture.image.data, compact.shade.texture.image.data)
  for (const scene of [desktop, compact]) {
    const [first, , last] = scene.meshes
    const at = (distance) => {
      const { center, radius } = first.boundingSphere
      scene.update(new T.Vector3(center.x - radius - distance, center.y, center.z))
      return first.geometry
    }
    const original = first.instanceMatrix.array.slice()
    const near = at(0)
    assert.notEqual(near, last.geometry)
    const cutoff = scene === desktop ? 7 : 5
    assert.equal(at(cutoff + 1), near)
    const middle = at(cutoff + 3)
    assert.equal(at(cutoff + 1), middle)
    const far = at(45)
    assert.ok(far.index.count < middle.index.count && middle.index.count < near.index.count)
    for (const geometry of [near, middle, far]) {
      for (const attr of Object.values(geometry.attributes)) assert.ok(attr.array.every(Number.isFinite))
      assert.ok(geometry.index.array.every((i) => i < geometry.attributes.position.count))
      const { position } = geometry.attributes
      const { array: ids } = geometry.index
      const face = new T.Triangle()
      for (let i = 0; i < ids.length; i += 3) {
        face.setFromAttributeAndIndices(position, ids[i], ids[i + 1], ids[i + 2])
        assert.ok(face.getArea() > 1e-8)
      }
    }
    assert.equal(at(0), near)
    assert.deepEqual(first.instanceMatrix.array, original)
  }
})
