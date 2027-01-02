import { decodeGrid, elevation } from './grid.js'
import ib from './ib.json' with { type: 'json' }

// Bundle overlapping floors per building. Keep links off the grid sent to
// the route worker so it only copies one level.
export const floors = ['zhongone', 'gallery', 'zhongthree', 'zhongfour']
export const flights = ['flight1', 'flight2', 'flight3']
export const summitLevels = ['lounge', 'stone', 'landing', 'tower']
const stairs = ib.wells.flatMap((well) => {
  const levels = ib.levels[well.wing]
  return levels.slice(1).map((upper, i) => ({
    ...well,
    id: well.id + i,
    landings: [levels[i], upper],
  }))
})
const ibLevels = [...new Set(stairs.flatMap((s) => [...s.landings, s.id]))]
export const bundles = { east: [...floors, ...flights], summit: summitLevels, international: ibLevels }
export function walkFile(id) {
  return Object.keys(bundles).find((key) => bundles[key].includes(id)) || id
}
export function internationalFloor(level, p) {
  const stair = stairs.find((s) => s.id === level)
  if (stair) return '国际部 ' + stair.wing + ' 区 · ' + stair.name
  const { south, north } = ib.bridge
  const wing = level === 'iblibrary' || (p.y < south && ib.levels.B.includes(level)) ? 'B' : 'C'
  const i = ib.levels[wing].indexOf(level)
  if (p.y >= south && p.y <= north && i > 0 && i < 4)
    return '国际部 · ' + ['', '一层连桥', '玻璃连廊', '红色连桥'][i]
  return '国际部 ' + wing + ' 区 · ' + ['底层', '一层', '二层', '三层', '屋顶'][i]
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
  if (wing.iblibrary) {
    // All four wells have the same local convention: u increases from
    // the first nosing towards the window. Never jump to the other run.
    const h = elevation(grid, p)
    if (h === null) return null
    for (const s of stairs) {
      const u = (p.x - s.x) * s.dx + (p.y - s.y) * s.dy
      if (grid.level === s.id && u < 0.31) {
        for (const floor of s.landings) if (elevation(wing[floor], p) === h) return wing[floor]
      } else if (u > 0.46 && s.landings.includes(grid.level) && elevation(wing[s.id], p) === h)
        return wing[s.id]
    }
    return null
  }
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
