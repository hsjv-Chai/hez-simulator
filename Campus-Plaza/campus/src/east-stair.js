import { decodeGrid, elevation } from './grid.js'

// One small bundle for four corridors and three double flights. Keep the
// links off the grid sent to the route worker so it only copies one level.
export const floors = ['zhongone', 'gallery', 'zhongthree', 'zhongfour']
export const flights = ['flight1', 'flight2', 'flight3']
const wings = new WeakMap()

export function eastWing(data, id) {
  const wing = {}
  for (const key of [...floors, ...flights]) {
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
  const north = p.y > 83.45
  const floor = floors.indexOf(grid.level)
  let next
  if (floor >= 0 && p.x > 30.18) next = wing[flights[floor - Number(north)]]
  else if (floor < 0 && p.x < 30.02) next = wing[floors[flights.indexOf(grid.level) + Number(north)]]
  if (!next) return null
  const h = elevation(next, p)
  return h !== null && h === elevation(grid, p) ? next : null
}
