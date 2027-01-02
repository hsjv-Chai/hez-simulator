import assert from 'node:assert/strict'
import test from 'node:test'
import { readFileSync } from 'node:fs'
import { views, byId, doors, outsideViews, insideViews } from '../src/stations.js'
import international from '../assets/international.json' with { type: 'json' }
import west from '../assets/west.json' with { type: 'json' }
import summit from '../assets/summit.json' with { type: 'json' }
import { ascent } from './summit-path.mjs'
import lakeside from '../assets/lakeside.json' with { type: 'json' }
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
import { adjoining, connectedGrid, flights, floors, summitLevels } from '../src/levels.js'
import { quickRoute } from '../src/navigation.js'

const grid = (id) =>
  decodeGrid(JSON.parse(readFileSync(new URL('../assets/walk-' + id + '.json', import.meta.url))))
const g = grid('yard')

test('all eight lake cameras are reachable without moving the tripod or crossing a barrier', () => {
  assert.deepEqual(
    lakeside.map((v) => v.frame),
    [1201, 1206, 1211, 1216, 1221, 1226, 1231, 1236],
  )
  for (const v of lakeside) {
    assert.deepEqual(nearest(g, v), { x: v.x, y: v.y })
    const height = v.eye - elevation(g, v)
    assert.ok(height > 1.25 && height < 1.8, v.name)
    assert.ok(planRoute(g, byId.arcade, v).length > 0, v.name)
  }
})

test('all 99 new walkable views have a reachable footing at their original eye height', () => {
  const extra = west.concat(international)
  assert.equal(extra.length, 99)
  assert.equal(new Set(extra.map((v) => v.frame)).size, 99)
  const floors = new Map()
  const moved = []
  for (const v of extra) {
    if (v.level && !floors.has(v.level)) floors.set(v.level, grid(v.level))
    const space = v.level ? floors.get(v.level) : g
    const start = nearest(space, v.footing || v)
    if (v.footing) assert.deepEqual(start, v.footing)
    assert.ok(start, v.name)
    const h = v.eye - elevation(space, start)
    assert.ok(h > 1.15 && h < 2.2, v.name)
    const d = Math.hypot(v.x - start.x, v.y - start.y)
    if (d) moved.push(v.frame)
    assert.ok(d < 0.65, v.name)
  }
  assert.deepEqual(moved, [1151, 2181, 2191, 2311])
  assert.equal(floors.size, 6)
})

test('every station has a real floor and sufficient room for a first step', () => {
  assert.equal(views.length, 70)
  assert.equal(new Set(views.map((v) => v.id)).size, views.length)
  assert.equal(insideViews.length, 28)
  for (const v of views) {
    const space = v.house ? grid(v.id) : g
    const start = nearest(space, v)
    assert.ok(start, v.id)
    if (v.house) assert.ok(byId[doors[v.house]])
    assert.deepEqual(start, { x: v.x, y: v.y }, v.id)
    const height = v.eye - elevation(space, start)
    assert.ok(height >= 1.15 && height <= 2.2, v.id + ' ' + height)
    const i = cell(space, start.x, start.y)
    assert.ok(
      [-1, 1, -space.w, space.w].some((d) => space.data[i + d]),
      v.id,
    )
  }
})

function walkTo(space, p, goal, step) {
  const path = route(space, p, goal)
  assert.ok(path.length, JSON.stringify(goal))
  let length = 0
  for (const q of path) {
    const segment = Math.hypot(q.x - p.x, q.y - p.y)
    length += segment
    for (let n = Math.ceil(segment / step); n > 0; n--) {
      const before = elevation(space, p)
      assert.ok(move(space, p, (q.x - p.x) / n, (q.y - p.y) / n, false))
      assert.ok(Math.abs(elevation(space, p) - before) < 0.251)
    }
    assert.ok(Math.hypot(q.x - p.x, q.y - p.y) < 1e-5)
  }
  return length
}

test('the circular window stair returns to the original floor', () => {
  const space = grid('roundhall')
  const start = byId.roundhall
  const p = { x: start.x, y: start.y }
  const end = { x: -114.6, y: 56.5 }
  const height = elevation(space, p)
  assert.ok(Math.abs(height - 12.14) > 3.6)
  assert.ok(!clearLine(space, p, end))
  walkTo(space, p, end, 0.045)
  assert.ok(Math.abs(elevation(space, p) - 12.14) < 0.02)
  walkTo(space, p, start, 0.045)
  assert.equal(elevation(space, p), height)
})

test('all twenty fitted summit cameras are on the specified tread or landing', () => {
  assert.equal(summit.length, 20)
  assert.equal(new Set(summit.map((v) => v.frame)).size, 20)
  for (const v of summit) {
    const g = grid(v.level)
    assert.deepEqual(nearest(g, v), { x: v.x, y: v.y }, v.name)
    assert.ok(v.eye - elevation(g, v) > 1.15 && v.eye - elevation(g, v) < 2.21, v.name)
  }
})

test('the 26 stone risers and single steel flight can be climbed in both directions', () => {
  const bundle = Object.fromEntries(
    summitLevels.map((id) => [
      id,
      JSON.parse(readFileSync(new URL('../assets/walk-' + id + '.json', import.meta.url))),
    ]),
  )
  for (const stride of [0.027, 0.09, 0.221]) {
    let g = connectedGrid(bundle, 'lounge')
    const p = { x: byId.lounge.x, y: byId.lounge.y }
    const levels = [g.level]
    const heights = new Set()
    for (const q of [...ascent, ...ascent.slice(0, -1).reverse(), byId.lounge]) {
      for (let n = Math.ceil(Math.hypot(q.x - p.x, q.y - p.y) / stride); n > 0; n--) {
        const before = elevation(g, p)
        assert.ok(move(g, p, (q.x - p.x) / n, (q.y - p.y) / n, false), JSON.stringify({ p, q, level: g.level }))
        const h = elevation(g, p)
        heights.add(h)
        assert.ok(Math.abs(h - before) < 0.25)
        const next = adjoining(g, p)
        if (next) {
          assert.equal(elevation(next, p), h)
          g = next
          levels.push(g.level)
        }
      }
    }
    assert.deepEqual(levels, [...summitLevels, 'landing', 'stone', 'lounge'])
    assert.ok(heights.size >= 45)
    assert.ok(Math.abs(Math.max(...heights) - 20.59) < 0.02)
    assert.equal(elevation(g, p), 12.57)
  }
})

test('the lake walk connects both arcades, the hall landing and the lower shore path', () => {
  // Selected ground samples on the model's gallery_walk loop. A railing
  // near the hall prevents a direct line but must not require a detour.
  const loop = [
    [-41.293, 112.528, 0.903],
    [-43.83, 119.094, 0.885],
    [-46.168, 123.829, 0.885],
    [-48.033, 127.891, 0.885],
    [-50.015, 132.54, 0.885],
    [-52.142, 136.024, 0.885],
    [-56.343, 139.798, 0.885],
    [-64.096, 142.687, 0.885],
    [-71.616, 145.186, 0.885],
    [-76.86, 145.74, 0.882],
    [-80.921, 145.477, 0.882],
    [-89.663, 143.622, 0.885],
    [-97.367, 142.49, 0.885],
    [-99.454, 142.162, 0.885],
    [-100.239, 141.35, 0.885],
    [-100.552, 140.62, 0.885],
    [-98.884, 139.528, 0.885],
    [-98.593, 139.338, 1.054],
    [-97.429, 138.576, 1.73],
    [-95.973, 137.623, 2.575],
    [-94.226, 136.479, 3.589],
    [-91.703, 134.464, 3.589],
    [-94.808, 136.86, 3.251],
    [-96.555, 138.004, 2.237],
    [-98.593, 139.338, 1.054],
    [-99.185, 139.725, 0.885],
    [-100.239, 141.35, 0.885],
    [-97.367, 142.49, 0.885],
    [-83.924, 144.833, 0.882],
    [-82.214, 144.154, 0.882],
    [-82.214, 143.704, 0.882],
    [-82.214, 142.806, 0.566],
    [-82.214, 141.908, 0.243],
    [-82.214, 141.38, 0.227],
    [-80.784, 141.617, 0.227],
    [-76.662, 142.026, 0.227],
    [-74.859, 142.028, 0.227],
    [-73.731, 139.609, 0.209],
    [-67.078, 139.502, 0.216],
    [-60.271, 137.709, 0.216],
    [-56.594, 135.334, 0.216],
    [-53.93, 131.998, 0.216],
    [-51.574, 126.061, 0.216],
    [-48.397, 119.313, 0.216],
    [-46.007, 114.195, 0.216],
    [-45.198, 112.528, 0.216],
    [-43.544, 112.528, 0.376],
    [-42.87, 112.528, 0.726],
    [-41.293, 112.528, 0.903],
  ]
  const p = { x: loop[0][0], y: loop[0][1] }
  let metres = 0
  for (const [x, y, z] of loop.slice(1)) {
    metres += walkTo(g, p, { x, y }, 0.07)
    assert.ok(Math.abs(elevation(g, p) - z) < 0.16)
  }
  assert.ok(metres > 176 && metres < 182)
})
test('the fountain, water wall, lake, closed hall, outer roads and fences block visitors', () => {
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
  assert.ok(Math.abs(elevation(g, byId.bridge) - 1.415) < 0.015)
  assert.ok(elevation(g, byId.library) > 1.45)
  assert.ok(Math.abs(elevation(g, byId.arches) - 0.196) < 0.015)
  assert.ok(Math.abs(elevation(g, byId.ibcourt) - 3.055) < 0.02)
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
test('all 1640 directed station walks use validated corners and reject blocked or off-route hints', () => {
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
  assert.equal(count, 1640)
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

test('the three flights of the east stair are continuously walkable in both directions', () => {
  const bundle = Object.fromEntries(
    [...floors, ...flights].map((id) => [
      id,
      JSON.parse(readFileSync(new URL('../assets/walk-' + id + '.json', import.meta.url))),
    ]),
  )
  let space = connectedGrid(bundle, floors[0])
  const p = { x: 28, y: 82.53 }
  const visit = (x, y) => {
    for (let n = Math.ceil(Math.hypot(x - p.x, y - p.y) / 0.09); n > 0; n--) {
      const h = elevation(space, p)
      assert.ok(move(space, p, (x - p.x) / n, (y - p.y) / n, false), space.level + JSON.stringify(p))
      assert.ok(Math.abs(elevation(space, p) - h) < 0.25)
      const next = adjoining(space, p)
      if (next) {
        assert.equal(elevation(next, p), elevation(space, p))
        space = next
      }
    }
    assert.ok(Math.hypot(x - p.x, y - p.y) < 1e-6)
  }
  for (const id of floors) {
    const { x, y } = byId[id],
      g = connectedGrid(bundle, id)
    assert.ok(route(g, { x, y }, { x: 28, y: 82.53 }).length, id)
  }
  for (let i = 0; i < 3; i++) {
    visit(28, 82.53)
    visit(34, 82.53)
    assert.equal(space.level, flights[i])
    visit(34, 84.42)
    visit(28, 84.42)
    assert.equal(space.level, floors[i + 1])
  }
  for (let i = 2; i >= 0; i--) {
    visit(28, 84.42)
    visit(34, 84.42)
    assert.equal(space.level, flights[i])
    visit(34, 82.53)
    visit(28, 82.53)
    assert.equal(space.level, floors[i])
  }
})
