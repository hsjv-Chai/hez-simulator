import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import test from 'node:test'
import ib from '../src/ib.json' with { type: 'json' }
import { adjoining, bundles, connectedGrid, internationalFloor } from '../src/levels.js'
import { byId, nearby } from '../src/stations.js'
import { decodeGrid, elevation, move, route } from '../src/grid.js'

const raw = (key) => JSON.parse(readFileSync(new URL('../assets/walk-' + key + '.json', import.meta.url)))
const data = Object.fromEntries(bundles.international.map((key) => [key, raw(key)]))

// Handrail clearances and tread centres are from the four wells in scene 31.
export const dimensions = {
  ibmiddle: [3.455, 3.216, 1.842, -1],
  ibsouth: [3.234, 3.228, 2.02, -1],
  ibnorth: [3.298, 3.289, 2.06, 1],
  ibwindow: [3.988, 3.769, 2.356, 1],
}
for (const { id, wing, x, y, dx, dy } of ib.wells) {
  const [width, run, landing, side] = dimensions[id]
  const point = (u, v) => ({ x: x + u * dx - v * dy, y: y + u * dy + v * dx })
  const a = (side * width) / 4
  const mid = run + landing * 0.51
  const floors = ib.levels[wing]
  test(id + ' connects every landing both ways without crossing a railing', () => {
    for (let i = 0; i < floors.length - 1; i++)
      for (const stride of [0.027, 0.09, 0.221]) {
        // On B0 both leaves open into the well. Stay inside their handles.
        const approach =
          !i && wing === 'B'
            ? [
                point(-2.136, 0),
                point(-1.305, 0),
                point(-0.498, side * 0.398),
                point(0.24, side * 0.398),
                point(0.927, a),
              ]
            : [point(-0.67, a)]
        const path = [...approach, point(mid, a), point(mid, -a), point(-0.67, -a)]
        let g = connectedGrid(data, floors[i])
        const p = { ...path[0] },
          log = [g.level]
        for (const to of [...path.slice(1), ...path.slice(0, -1).reverse()]) {
          const distance = Math.hypot(to.x - p.x, to.y - p.y)
          for (let j = Math.ceil(distance / stride); j > 0; j--) {
            const h = elevation(g, p)
            assert.ok(
              h !== null && move(g, p, (to.x - p.x) / j, (to.y - p.y) / j, false),
              JSON.stringify({ id, i, stride, p, level: g.level, h }),
            )
            assert.ok(Math.abs(elevation(g, p) - h) < 0.25)
            const next = adjoining(g, p)
            if (next) {
              assert.equal(elevation(next, p), elevation(g, p))
              g = next
              log.push(g.level)
            }
          }
          assert.ok(Math.hypot(to.x - p.x, to.y - p.y) < 1e-5)
        }
        assert.deepEqual(log, [floors[i], id + i, floors[i + 1], id + i, floors[i]])
      }
  })
}
test('the labels follow the surveyed ends of all three bridges', () => {
  for (const [level, name] of [
    ['ibhall', '一层连桥'],
    ['ibglass', '玻璃连廊'],
    ['ibred', '红色连桥'],
  ]) {
    assert.match(internationalFloor(level, { y: 110.8 }), /B 区/)
    for (const y of [111, 125, 140.4]) assert.equal(internationalFloor(level, { y }), '国际部 · ' + name)
    assert.match(internationalFloor(level, { y: 140.5 }), /C 区/)
  }
  assert.equal(nearby(byId.iblibrary), byId.ibcourt)
  assert.equal(nearby(byId.ibglass), byId.arches)
  assert.equal(nearby(byId.ibarch), byId.arches)
})

test('three distinct bridges join the teaching and north wings at the correct heights', () => {
  for (let i = 1; i <= 3; i++) {
    const g = decodeGrid(data[ib.levels.B[i]])
    const a = { x: -157.492, y: 105.048 },
      b = { x: -157.492, y: 148.366 }
    for (const [from, to] of [
      [a, b],
      [b, a],
    ]) {
      const path = route(g, from, to)
      assert.ok(path.length, 'bridge ' + i)
      let last = from,
        length = 0
      for (const p of path) {
        length += Math.hypot(p.x - last.x, p.y - last.y)
        last = p
      }
      assert.ok(length < 45.5)
    }
    assert.ok(Math.abs(elevation(g, { x: a.x, y: 125 }) - [0, 3.315, 7.106, 11.244][i]) < 0.02)
  }
})
