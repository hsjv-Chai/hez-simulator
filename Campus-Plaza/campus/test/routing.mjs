// Include free clicks away from all camera stations. Traverse the returned
// path with the same movement and collision checks as the visitor.
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import { decodeGrid, move, clearLine, planRoute, point } from '../src/grid.js'
const g = decodeGrid(JSON.parse(readFileSync(new URL('../assets/walk-yard.json', import.meta.url))))
let seed = 20221635
const random = () => (seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 4294967296
function spot() {
  while (true) {
    const i = Math.floor(random() * g.data.length)
    if (!g.data[i] || g.data[i] & 32768) continue
    const p = point(g, i)
    return { x: p.x + random() * 0.106 - 0.053, y: p.y + random() * 0.106 - 0.053 }
  }
}
const pairs = Array.from({ length: 500 }, () => [spot(), spot()])
const elapsed = []
let total = 0,
  walked = 0
for (const [a, b] of pairs) {
  const start = performance.now()
  const steps = planRoute(g, a, b)
  elapsed.push(performance.now() - start)
  assert.ok(steps.length, 'path missing ' + JSON.stringify([a, b]))
  const p = { ...a }
  for (const q of steps) {
    const len = Math.hypot(p.x - q.x, p.y - q.y)
    total += len
    assert.ok(clearLine(g, p, q))
    for (let k = Math.ceil(len / 0.146); k > 0; k--) {
      assert.ok(move(g, p, (q.x - p.x) / k, (q.y - p.y) / k, false), 'blocked ' + JSON.stringify([p, q]))
      walked++
    }
    assert.ok(Math.hypot(p.x - q.x, p.y - q.y) < 0.000001)
  }
  assert.ok(Math.hypot(p.x - b.x, p.y - b.y) < 0.000001)
}
elapsed.sort((a, b) => a - b)
console.log(
  '500 free walks, distance in metres',
  Math.round(total),
  'steps',
  walked,
  'ms p50,p95,p99,max',
  ...[0.5, 0.95, 0.99, 1].map((k) => +elapsed[Math.floor(k * (elapsed.length - 1))].toFixed(2)),
)
