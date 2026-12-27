// Offline shortcuts between the outdoor cameras. Store only intermediate
// grid cells. The exact start/end coordinates come from the live visitor.
import { readFileSync, writeFileSync } from 'node:fs'
import { cell, clearLine, decodeGrid, point, route } from '../src/grid.js'
import { outsideViews } from '../src/stations.js'

const grid = decodeGrid(JSON.parse(readFileSync(new URL('../assets/walk-yard.json', import.meta.url))))
const cameras = outsideViews.slice().sort((a, b) => (a.id < b.id ? -1 : 1))
function length(path) {
  let d = 0
  for (let i = 1; i < path.length; i++) d += Math.hypot(path[i].x - path[i - 1].x, path[i].y - path[i - 1].y)
  return d
}
function valid(path) {
  return path.slice(1).every((p, i) => clearLine(grid, path[i], p))
}
const bends = {}
for (let i = 0; i < cameras.length; i++) {
  const a = cameras[i]
  for (const b of cameras.slice(i + 1)) {
    if (clearLine(grid, a, b)) continue
    const ab = route(grid, a, b)
    const ba = route(grid, b, a)
    if (!ab.length && !ba.length) continue // Separate fenced areas
    const ways = [[a, ...ab], [b, ...ba].reverse()].filter((path) => path.length > 1)
    // Weighted searches may skirt opposite sides of a building.
    // Choose the shorter valid walk and reuse it in both directions.
    const key = a.id + '-' + b.id
    const best = ways.sort((p, q) => length(p) - length(q))[0]
    const cells = best.slice(1, -1).map((p) => cell(grid, p.x, p.y))
    const path = [a, ...cells.map((i) => point(grid, i)), b]
    if (!valid(path) || !valid(path.reverse())) throw Error('Invalid path ' + key)
    bends[key] = cells
  }
  console.log(a.id, Object.keys(bends).length, 'paths')
}
writeFileSync(new URL('../assets/routes.json', import.meta.url), JSON.stringify(bends))
