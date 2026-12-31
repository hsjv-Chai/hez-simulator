// Local coordinates on the verified central route in summit_walk.py,
// transformed by M from the original 45-degree tower survey.
export function towerPoint(x, y) {
  return { x: -35.0359 + (x - y) * Math.SQRT1_2, y: 74.1042 + (x + y) * Math.SQRT1_2 }
}
export const ascent = [
  [2.164, 1.623],
  [2.164, -1.993],
  [-2.311, -1.993],
  [-2.311, 1.7765],
  [-1.9, 1.7765],
  [1.12, 1.7765],
  [1.82, 1.68],
  [2.136, 1.552],
  [2.136, -1.4],
  [-2.064, -1.4],
  [-2.064, 1.412],
  [-1.418, 1.412],
].map(([x, y]) => towerPoint(x, y))
