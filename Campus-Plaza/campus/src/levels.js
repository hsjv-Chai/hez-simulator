import { decodeGrid, elevation } from './grid.js'

// Bundle overlapping floors per building. Keep links off the grid sent to
// the route worker so it only copies one level.
export const floors = ['zhongone', 'gallery', 'zhongthree', 'zhongfour']
export const flights = ['flight1', 'flight2', 'flight3']
export const summitLevels = ['lounge', 'stone', 'landing', 'tower']
export const bundles = { east: [...floors, ...flights], summit: summitLevels }
export function walkFile(id) {
  return bundles.east.includes(id) ? 'east' : summitLevels.includes(id) ? 'summit' : id
}
const wings = new WeakMap()
const ascent = [13.15, 16.35, 20.03, Infinity]
const descent = [-Infinity, 12.95, 16.1, 19.8]

export function connectedGrid(data, id) {
  const wing = {}
  for (const key of bundles[walkFile(id)]) {
    const grid = decodeGrid(data[key])
    grid.level = key
    wings.set(grid, wing)
    wing[key] = grid
  }
  return wing[id]
}

// Overlap on the first few treads, where both grids describe precisely
// the same steps. Eastbound the south run ascends. Westbound the north
// run reaches the next storey. Turning around midway works in reverse.
export function adjoining(grid, p) {
  const wing = wings.get(grid)
  if (!wing) return null
  if (wing.tower) {
    // Two-way thresholds lie on shared treads. Hysteresis avoids repeated
    // switches when stopping on a riser or approaching it diagonally.
    const h = elevation(grid, p)
    if (h === null) return null
    const i = summitLevels.indexOf(grid.level)
    const next = h > ascent[i] ? wing[summitLevels[i + 1]] : h < descent[i] ? wing[summitLevels[i - 1]] : null
    return next && elevation(next, p) === h ? next : null
  }
  const north = p.y > 83.45
  const floor = floors.indexOf(grid.level)
  let next
  if (floor >= 0 && p.x > 30.18) next = wing[flights[floor - Number(north)]]
  else if (floor < 0 && p.x < 30.02) next = wing[floors[flights.indexOf(grid.level) + Number(north)]]
  if (!next) return null
  const h = elevation(next, p)
  return h !== null && h === elevation(grid, p) ? next : null
}
