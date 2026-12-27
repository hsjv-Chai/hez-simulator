// Metres, east and north. Identical to the transform in grounds.plaza() followed
// by the track calibration. Everything, including pointer navigation, ends here.
const sigma = 1.0295643330484259
const scale = 0.8661592551342001 * sigma
const east = 2.092320262981273 * sigma,
  north = 9.284827963771756 * sigma
const metric = ([x, y]) => [east + x * scale, north + y * scale]
export const plaza = [
  [-49, 32],
  [-44, 27],
  [-23, 16],
  [-18, 8],
  [23, 8],
  [26, 18],
  [31, 25],
  [49, 25],
  [49, 60],
  [38, 64],
  [33, 70],
  [26, 70],
  [20, 66],
  [16, 62.25],
  [-17.4, 62.25],
  [-28, 69],
  [-49, 49],
].map(metric)
export const pool = [-6.05, 38.59, 10.9, 55.54]
export const curbs = [
  pool,
  [-14.1, 63.8, 19.1, 71.5],
  [-20, 15, -9.4, 23],
  [14.2, 15, 24.7, 23],
  [40.78, 30.3, 48, 63.2],
  [-24.8, 61.35, -11.75, 67.8],
  [17.15, 61.35, 26.8, 67.7],
  [31.68, 65.98, 32.92, 66.89], // bin north of the gym apron
]
export const beds = [
  [-16.5, 25.1, 5.32],
  [21.3, 25.1, 5.05],
  [-15.9, 64.1, 3.15],
  [20.9, 64.1, 3.15],
  [26.162, 70.386, 0.65],
  [-29.6, 23.36, 0.6],
  [-35.65, 24.2, 0.6],
  [35.13, 68.95, 0.7],
  ...[-1, 1].flatMap((i) => [-1, 1].map((j) => [...metric([0.305 + 9.951 * i, 42.055 + 9.947 * j]), 0.34])),
]
const edges = plaza.map(([x, y], i) => {
  const [u, v] = plaza[(i + 1) % plaza.length]
  return { x, y, u, v, dx: u - x, dy: v - y, length2: (u - x) ** 2 + (v - y) ** 2 }
})
const radius = 0.42
const square = (x) => x * x
export const distance = (a, b) => Math.hypot(a.x - b.x, a.y - b.y)
export function walkable(x, y) {
  if (!Number.isFinite(x) || !Number.isFinite(y) || x < -41.6 || x > 45.9 || y < 19.42 || y > 72) return false
  // Diagonal foot of the west terrace. The doors and both sets of steps stay out.
  if (y - x > 79.1 || (x > 37.3 && y > 62.5) || (x > 39.4 && y < 31)) return false
  let inside = false
  for (const e of edges) {
    if (e.y > y !== e.v > y && x < e.x + (e.dx * (y - e.y)) / e.dy) inside = !inside
    const u = Math.max(0, Math.min(1, ((x - e.x) * e.dx + (y - e.y) * e.dy) / e.length2))
    if (square(x - e.x - e.dx * u) + square(y - e.y - e.dy * u) < radius * radius) return false
  }
  if (!inside) return false
  for (const [l, b, r, t] of curbs)
    if (x > l - radius && x < r + radius && y > b - radius && y < t + radius) return false
  for (const [cx, cy, r] of beds) if (square(x - cx) + square(y - cy) < square(r + radius)) return false
  return true
}

// Substeps prevent tunnelling at low frame rates. Slide along the tangent
// whenever possible so an oblique approach does not stick the visitor in place.
export function move(p, dx, dy) {
  if (!Number.isFinite(dx + dy) || Math.abs(dx) + Math.abs(dy) > 200) return false
  const n = Math.max(1, Math.ceil(Math.hypot(dx, dy) / 0.085))
  dx /= n
  dy /= n
  let clear = true
  for (let i = 0; i < n; i++) {
    if (walkable(p.x + dx, p.y + dy)) {
      p.x += dx
      p.y += dy
      continue
    }
    clear = false
    if (dx && walkable(p.x + dx, p.y)) p.x += dx
    else if (dy && walkable(p.x, p.y + dy)) p.y += dy
    else break
  }
  return clear
}
export function direct(a, b) {
  const n = Math.max(1, Math.ceil(distance(a, b) / 0.078))
  for (let i = 0; i <= n; i++) {
    if (!walkable(a.x + ((b.x - a.x) * i) / n, a.y + ((b.y - a.y) * i) / n)) return false
  }
  return true
}

// Lazy navigation grid. No search or collision mesh needs to be transmitted.
// Only validated straight segments can be handed back to the camera.
const step = 0.55,
  w = 164,
  h = 100
const point = (i) => ({ x: -42 + (i % w) * step, y: 18 + Math.floor(i / w) * step })
let open
function nearest(p) {
  const x = Math.round((p.x + 42) / step),
    y = Math.round((p.y - 18) / step)
  let chosen = -1,
    best = Infinity
  for (let a = x - 2; a <= x + 2; a++)
    for (let b = y - 2; b <= y + 2; b++) {
      const i = b * w + a
      if (!open[i]) continue
      const q = point(i),
        d = distance(p, q)
      if (d < best && direct(p, q)) {
        best = d
        chosen = i
      }
    }
  return chosen
}
export function path(a, b) {
  if (!walkable(a.x, a.y) || !walkable(b.x, b.y)) return []
  if (direct(a, b)) return [b]
  if (!open)
    open = Uint8Array.from({ length: w * h }, (_, i) => {
      const p = point(i)
      return walkable(p.x, p.y)
    })
  const start = nearest(a),
    end = nearest(b)
  if (start < 0 || end < 0) return []
  const back = new Int32Array(w * h).fill(-1),
    queue = new Int32Array(w * h)
  back[start] = start
  queue[0] = start
  let head = 0,
    tail = 1
  const offsets = [1, -1, w, -w, w + 1, w - 1, -w + 1, -w - 1]
  while (head < tail && back[end] < 0) {
    const i = queue[head++]
    for (const delta of offsets) {
      const j = i + delta
      if (!open[j] || back[j] !== -1) continue
      if (Math.abs(delta) > 1 && Math.abs(delta) !== w) {
        const vertical = delta > 0 ? w : -w
        if (!open[i + vertical] || !open[j - vertical]) continue
      }
      back[j] = i
      queue[tail++] = j
    }
  }
  if (back[end] < 0) return []
  const raw = [b]
  for (let i = end; i !== start; i = back[i]) raw.push(point(i))
  raw.push(point(start))
  const result = []
  let last = a
  for (let i = raw.length - 1; i >= 0; ) {
    let k = 0
    while (k <= i && !direct(last, raw[k])) k++
    if (k > i) return []
    last = raw[k]
    result.push(last)
    i = k - 1
  }
  return result
}
