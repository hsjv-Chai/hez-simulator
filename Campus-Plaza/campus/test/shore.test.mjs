import assert from 'node:assert/strict'
import { test } from 'node:test'
import { Group, MeshBasicMaterial, Vector3 } from 'three'
import { meadow } from '../src/shore.js'
import data from '../assets/lawn.json' with { type: 'json' }
import { byId } from '../src/stations.js'

test('all tufts fit their source bounds and share four draw calls close to the shore', () => {
  const bytes = Buffer.from(data.points, 'base64')
  assert.equal(bytes.length, 22150 * 9)
  const counts = [0, 0, 0, 0]
  for (let i = 8; i < bytes.length; i += 9) {
    assert.ok(bytes[i] < 4)
    counts[bytes[i]]++
  }
  const eye = new Vector3()
  const look = { intersectsSphere: () => true }
  const away = { intersectsSphere: () => false }
  const peak = []
  for (const mobile of [true, false]) {
    const root = new Group()
    const material = new MeshBasicMaterial()
    const update = meadow(root, data, material, mobile)
    const meshes = root.children
    assert.equal(meshes.length, 4)
    for (const [i, m] of meshes.entries()) {
      assert.equal(m.instanceMatrix.count, counts[i])
      assert.ok(!m.visible)
      const g = m.geometry
      assert.equal(g.getAttribute('position').count, i < 2 ? 25 : 190)
      assert.ok(g.getAttribute('normal').array.every(Number.isFinite))
      assert.ok(g.index.array.every((v) => v < g.getAttribute('position').count))
    }
    let maximum = 0
    for (let x = Math.floor(data.lo[0]); x < data.hi[0]; x += 1.5)
      for (let y = Math.floor(data.lo[1]); y < data.hi[1]; y += 1.5) {
        update(look, eye.set(x, 1.6, -y))
        let triangles = 0
        for (const m of meshes) {
          assert.equal(m.visible, m.count > 0)
          assert.ok(m.count <= m.instanceMatrix.count)
          triangles += (m.count * m.geometry.index.count) / 3
        }
        maximum = Math.max(maximum, triangles)
      }
    peak.push(maximum)
    const v = byId.willow
    update(look, eye.set(v.x, v.eye, -v.y))
    const versions = meshes.map((m) => m.instanceMatrix.version)
    update(look, eye)
    assert.deepEqual(
      meshes.map((m) => m.instanceMatrix.version),
      versions,
    )
    for (const m of meshes) {
      assert.ok(m.count > 0)
      const a = m.instanceMatrix.array
      for (let i = 0; i < m.count * 16; i += 16) {
        for (const [j, pos] of [a[i + 12], -a[i + 14], a[i + 13]].entries()) {
          assert.ok(pos >= data.lo[j] - 0.001 && pos <= data.hi[j] + 0.001)
        }
      }
    }
    update(away, eye)
    assert.ok(meshes.every((m) => !m.visible && !m.count))
    update(look, eye.set(0, 1.7, -44))
    assert.ok(meshes.every((m) => !m.visible && !m.count))
    for (const m of meshes) {
      m.geometry.dispose()
      m.dispose()
    }
    material.dispose()
  }
  assert.ok(peak[0] < 210000 && peak[1] < 310000 && peak[0] < peak[1], String(peak))
})
