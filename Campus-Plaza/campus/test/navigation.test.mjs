import assert from 'node:assert/strict'
import test from 'node:test'
import { readFileSync } from 'node:fs'
import { views, byId, doors, outsideViews, insideViews } from '../src/stations.js'
import {
  cell,
  clearLine,
  decodeGrid,
  elevation,
  move,
  nearest,
  point,
  route,
  planRoute,
  cast,
} from '../src/grid.js'
import { quickRoute } from '../src/navigation.js'

const grid = (id) =>
  decodeGrid(JSON.parse(readFileSync(new URL('../assets/walk-' + id + '.json', import.meta.url))))
const g = grid('yard')

test('every station has a real floor and sufficient room for a first step', () => {
  assert.equal(views.length, 31)
  assert.equal(new Set(views.map((v) => v.id)).size, 31)
  assert.equal(insideViews.length, 9)
  for (const v of views) {
    const space = v.house ? grid(v.id) : g
    const start = nearest(space, v)
    assert.ok(start, v.id)
    if (v.house) assert.ok(byId[doors[v.house]])
    else assert.deepEqual(start, { x: v.x, y: v.y }, v.id)
    const height = v.eye - elevation(space, start)
    assert.ok(height >= 1.15 && height <= 2.2, v.id + ' ' + height)
    const i = cell(space, start.x, start.y)
    assert.ok(
      [-1, 1, -space.w, space.w].some((d) => space.data[i + d]),
      v.id,
    )
  }
})
test('the fountain, water wall, lake, swimming pool, outer roads and fences block visitors', () => {
  for (const [x, y] of [
    [2.4, 44],
    [4, 67],
    [-65, 106],
    [-240, 0],
    [302, 101],
    [2.45, 18],
    [Infinity, 0],
    [NaN, 0],
  ]) {
    assert.equal(elevation(g, { x, y }), null, x + ' ' + y)
  }
  assert.equal(byId.swim, undefined)
  assert.equal(nearest(g, { x: 86.12, y: 237.82 }, 2.25), null)
  assert.ok(!insideViews.some((v) => v.house === 'aquatic'))
  for (let i = 0; i < g.data.length; i++) {
    if (!g.data[i]) continue
    const { x, y } = point(g, i)
    if (x >= 56.2 && x <= 90.35 && y >= 176.64 && y <= 240.66) assert.fail('Open cell in closed building')
  }
  const p = { x: 2.45, y: 36 }
  move(g, p, 0, 25)
  assert.ok(p.y < 39 && p.y > 36)
  assert.equal(clearLine(g, p, { x: p.x, y: 61 }), false)
  assert.ok(elevation(g, byId.bridge) > 1.6)
  assert.ok(elevation(g, byId.library) > 1.45)
  assert.ok(elevation(g, byId.arches) > 2.55)
  assert.equal(elevation(g, byId.practice), 0.13)
  assert.equal(cast(g, { x: 2.4, y: 2, z: -44 }, { x: 0, y: -1, z: 0 }, 12), null)
})
test('outdoor paths are walkable at human step size, including the raised court and bridge', () => {
  for (const v of outsideViews) {
    const steps = route(g, byId.spring, v)
    if (v.id === 'practice') {
      assert.deepEqual(steps, [])
      assert.ok(route(g, v, { x: -210, y: 218 }).length > 0)
      continue
    }
    assert.ok(steps.length, v.id)
    const p = { x: byId.spring.x, y: byId.spring.y }
    for (const q of steps) {
      assert.ok(clearLine(g, p, q), v.id)
      const count = Math.max(1, Math.ceil(Math.hypot(q.x - p.x, q.y - p.y) / 0.092))
      for (let k = count; k > 0; k--) {
        const z = elevation(g, p)
        assert.ok(move(g, p, (q.x - p.x) / k, (q.y - p.y) / k, false), v.id)
        assert.ok(Math.abs(elevation(g, p) - z) < 0.251, v.id)
      }
      assert.ok(Math.hypot(p.x - q.x, p.y - q.y) < 1e-5, v.id)
    }
    assert.ok(Math.hypot(p.x - v.x, p.y - v.y) < 1e-5)
  }
})
test('all 420 directed station walks use validated corners and reject blocked or off-route hints', () => {
  let count = 0,
    walked = 0
  for (const a of outsideViews)
    for (const b of outsideViews) {
      if (a === b) continue
      const steps = quickRoute(g, a, b)
      if (a.id === 'practice' || b.id === 'practice') {
        assert.equal(steps, null)
        continue
      }
      assert.ok(steps?.length, a.id + ' to ' + b.id)
      const p = { x: a.x, y: a.y }
      for (const q of steps) {
        const length = Math.hypot(q.x - p.x, q.y - p.y)
        walked += length
        for (let k = Math.ceil(length / 0.14); k > 0; k--)
          assert.ok(move(g, p, (q.x - p.x) / k, (q.y - p.y) / k, false))
        assert.ok(Math.hypot(q.x - p.x, q.y - p.y) < 1e-5)
      }
      assert.ok(Math.hypot(b.x - p.x, b.y - p.y) < 1e-5)
      count++
    }
  assert.equal(count, 420)
  const changed = { ...g, data: g.data.slice() }
  const corners = quickRoute(g, byId.spring, byId.bridge)
  const turn = corners[Math.floor(corners.length / 2)]
  changed.data[cell(g, turn.x, turn.y)] = 0
  assert.equal(quickRoute(changed, byId.spring, byId.bridge), null)
  assert.equal(quickRoute(g, byId.spring, { x: 123, y: 111 }), null)
  console.log(count, 'station walks,', Math.round(walked), 'metres')
})
test('sparse search checks every intervening cell and retries at narrow openings', () => {
  const w = 169,
    h = 18
  const data = new Uint16Array(w * h)
  const grid = { x: 0, y: 0, w, h, data, step: 0.175 }
  for (let j = 1; j < h - 1; j++) {
    data.fill(140, w * j + 1, w * j + w - 1)
    data[w * j + 82] = 0
  }
  const from = point(grid, w * 4 + 4),
    to = point(grid, w * 4 + 162)
  assert.deepEqual(planRoute(grid, from, to), [])
  data[w * 6 + 82] = 140
  assert.deepEqual(route(grid, from, to, 4), [])
  const steps = planRoute(grid, from, to)
  assert.ok(steps.length > 1)
  for (const [i, p] of steps.entries()) assert.ok(clearLine(grid, i ? steps[i - 1] : from, p))
  assert.deepEqual(steps.at(-1), to)
  // The coarse search may cross a long wall only through the wider opening.
  for (let j = 9; j <= 14; j++) data[w * j + 82] = 140
  const wide = route(grid, from, to, 4)
  assert.ok(wide.length > 1)
  for (const [i, p] of wide.entries()) assert.ok(clearLine(grid, i ? wide[i - 1] : from, p))
  assert.deepEqual(wide.at(-1), to)
})
test('manual steering cannot leave a valid component, including each room', () => {
  let state = 239092
  const sample = () => (state = (Math.imul(state, 1664525) + 1013904223) >>> 0) / 2 ** 32 - 0.5
  for (const v of views) {
    const space = v.house ? grid(v.id) : g
    const p = nearest(space, v)
    const area = space.data[cell(space, p.x, p.y)] & 32768
    for (let n = 0; n < 550; n++) {
      move(space, p, sample() * 1.15, sample() * 1.15)
      const index = cell(space, p.x, p.y)
      assert.ok(space.data[index], v.id)
      assert.equal(space.data[index] & 32768, area)
      assert.ok(clearLine(space, p, point(space, index)))
    }
  }
})
test('corner cutting and implausible vertical jumps are rejected even on tiny grids', () => {
  const data = new Uint16Array(25)
  const grid = { x: 0, y: 0, w: 5, h: 5, step: 1, data }
  const a = { x: 1, y: 1 },
    b = { x: 2, y: 2 }
  data[6] = data[12] = 135
  assert.ok(!clearLine(grid, a, b))
  assert.equal(route(grid, a, b).length, 0)
  data[7] = data[11] = 135
  assert.ok(clearLine(grid, a, b))
  data[12] = 175
  assert.ok(!clearLine(grid, a, b))
  assert.equal(route(grid, a, b).length, 0)
  assert.throws(() => decodeGrid({ w: 2, h: 2, step: 0.1, x: 0, y: 0, runs: '' }))
})
