// Exercise the packed, quantized trees used in both touring modes.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { readFileSync } from 'node:fs'
import { Vector3 } from 'three'

const assets = (name) => JSON.parse(readFileSync(new URL('../assets/' + name + '.json', import.meta.url)))
const trees = assets('trees')

test('large boughs share the stem mesh and split at distinct heights', () => {
  // r17's willows come from the original shore meshes. Generic tree
  // templates are packed only when a placement references them.
  for (const kind of Object.keys(trees).filter((k) => k !== 'spire')) {
    const [vertices, indices] = trees[kind][0].map((data) => Buffer.from(data, 'base64'))
    const sides = kind === 'street' ? 7 : 10
    const rim = 7 * sides
    // The four lower trunk tubes and seven flared roots precede the crown.
    const firstFace = 8 * sides + 14 * (kind === 'street' ? 3 : 4)
    const edges = Array.from({ length: vertices.length / 16 }, () => new Set())
    const pos = (v) => new Vector3(...[0, 2, 4].map((i) => vertices.readInt16LE(16 * v + i)))
    const normal = (v) => new Vector3(...[6, 7, 8].map((i) => vertices.readInt8(16 * v + i)))
    for (let i = firstFace * 6; i < indices.length; i += 6) {
      const [a, b, c] = [0, 2, 4].map((j) => indices.readUInt16LE(i + j))
      const face = pos(b)
        .sub(pos(a))
        .cross(pos(c).sub(pos(a)))
      const smooth = normal(a).add(normal(b)).add(normal(c))
      assert.ok(face.dot(smooth) > 0, kind + ' collapsed or inverted triangle ' + i / 6)
      for (const [u, v] of [
        [a, b],
        [b, c],
        [c, a],
      ]) {
        assert.ok(!edges[u].has(v), kind + ' duplicate half-edge')
        edges[u].add(v)
      }
    }

    function connected(start, allow) {
      const seen = new Set([start])
      for (const a of seen) for (const b of edges[a]) if (allow(b)) seen.add(b)
      return seen
    }
    // The stem and its largest forks form a single surface whose only
    // boundary is the last ring of the existing trunk.
    const crown = connected(rim, () => true)
    const boundary = []
    for (const a of crown) for (const b of edges[a]) if (!edges[b].has(a)) boundary.push([a, b])
    const expected = Array.from({ length: sides }, (_, i) => [rim + i, rim + ((i + 1) % sides)])
    assert.deepEqual(
      boundary.sort(([a], [b]) => a - b),
      expected,
      kind,
    )

    // Nonzero bark distance marks the part that turns away from the stem.
    const lateral = (v) => vertices.readUInt16LE(16 * v + 14) > 0
    const remaining = new Set([...crown].filter(lateral))
    const heights = []
    for (const v of remaining) {
      const arm = connected(v, lateral)
      heights.push(Math.min(...[...arm].map((id) => pos(id).y)) / 1600)
      for (const id of arm) remaining.delete(id)
    }
    heights.sort((a, b) => a - b)
    assert.equal(heights.length, kind === 'wide' ? 4 : 3, kind)
    for (let i = 1; i < heights.length; i++)
      assert.ok(heights[i] - heights[i - 1] > 0.25, kind + ' crowded forks')
  }
})

test('the new branches stay within the full-detail triangle budget for the same plantings', () => {
  // Original wood mesh sizes. Weight both versions with today's placements
  // so that future changes to the number of trees do not change this test.
  const original = { wide: 1110, street: 354, garden: 694, willow: 908 }
  const plants = assets('plants')
  let before = 0,
    after = 0
  for (const [kind, faces] of Object.entries(original)) {
    const count = plants.filter(([k]) => k === kind).length
    if (!count) continue
    before += count * faces
    after += count * (Buffer.from(trees[kind][0][1], 'base64').length / 6)
  }
  assert.ok(after <= before, after + ' > ' + before)
})
