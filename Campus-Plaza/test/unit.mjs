import { test } from 'node:test'
import assert from 'node:assert/strict'
import { walkable, move, direct, path } from '../src/navigation.js'
import views from '../src/views.json' with { type: 'json' }

test('all camera stations are reachable in both directions, without cutting the pool', () => {
  for (const a of views)
    for (const b of views) {
      let prev = a
      assert.ok(walkable(a.x, a.y), a.id)
      const segments = path(a, b)
      assert.equal(segments.at(-1), b, a.id + ' to ' + b.id)
      for (const p of segments) {
        assert.ok(direct(prev, p))
        prev = p
      }
    }
})
test('gate, water, steps, planters, interior and non-finite coordinates rejected', () => {
  for (const [x, y] of [
    [2, 17],
    [2, 47],
    [2, 65],
    [0, 74],
    [42, 41],
    [-41, 48],
    [-16.5, 25.1],
    [35.13, 68.95],
    [1, 100],
    [-60, 50],
    [40, 5],
    [1, NaN],
    [Infinity, 38],
    [null, 30],
  ]) {
    assert.equal(walkable(x, y), false, [x, y].join(','))
    assert.deepEqual(path(views[0], { x, y }), [])
  }
  const p = { x: 2.42, y: 31 }
  assert.ok(move(p, 0, 100) === false)
  assert.ok(p.y < 38.2 && p.y > 38)
})
test('manual motion remains inside the paving under large repeated inputs', () => {
  let seed = 1899
  const r = () => (seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 2 ** 32
  for (const v of views) {
    const p = { ...v }
    for (let i = 0; i < 1600; i++) {
      move(p, (r() - 0.5) * 12, (r() - 0.5) * 12)
      assert.ok(walkable(p.x, p.y))
    }
  }
})
