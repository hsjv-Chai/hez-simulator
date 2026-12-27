import { planRoute } from './grid.js'
let grid
self.onmessage = ({ data }) => {
  if (data.grid) grid = data.grid
  try {
    self.postMessage({ id: data.id, steps: planRoute(grid, data.from, data.to) })
  } catch {
    self.postMessage({ id: data.id, steps: [] })
  }
}
