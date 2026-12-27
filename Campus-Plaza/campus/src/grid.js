// Walk cells store the surveyed floor elevation in centimetres. Zero is a
// wall, railing, body of water or an area without standing clearance.
export function decodeGrid({ x, y, w, h, step, runs }) {
  const bytes = atob(runs)
  if (bytes.length % 4 || w * h > 5000000 || !(step > 0)) throw Error('Invalid grid')
  const data = new Uint16Array(w * h)
  let offset = 0
  for (let j = 0; j < bytes.length; j += 4) {
    const count = bytes.charCodeAt(j) + (bytes.charCodeAt(j + 1) << 8)
    const cm = bytes.charCodeAt(j + 2) + (bytes.charCodeAt(j + 3) << 8)
    data.fill(cm, offset, offset + count)
    offset += count
  }
  if (offset !== data.length) throw Error('Incomplete grid')
  return { x, y, w, h, step, data }
}

export function cell(g, x, y) {
  const i = Math.round((x - g.x) / g.step)
  const j = Math.round((y - g.y) / g.step)
  return i >= 0 && i < g.w && j >= 0 && j < g.h ? j * g.w + i : -1
}

export function point(g, i) {
  return { x: g.x + (i % g.w) * g.step, y: g.y + Math.floor(i / g.w) * g.step }
}
export function elevation(g, p) {
  const cm = g.data[cell(g, p.x, p.y)]
  return cm ? ((cm & 32767) - 128) * 0.01 : null
}
export function nearest(g, p, radius = 1.3) {
  const start = cell(g, p.x, p.y)
  if (start < 0) return null
  if (g.data[start]) return { x: p.x, y: p.y }
  let best = radius ** 2,
    result = null
  const n = Math.ceil(radius / g.step)
  for (let y = -n; y <= n; y++)
    for (let x = -n; x <= n; x++) {
      const i = start + y * g.w + x
      if (!g.data[i]) continue
      const q = point(g, i),
        d = (q.x - p.x) ** 2 + (q.y - p.y) ** 2
      if (d < best) {
        best = d
        result = q
      }
    }
  return result
}

function pass(data, a, b) {
  return data[b] !== 0 && Math.abs(data[b] - data[a]) <= 25
}
// Swept cells, including both sides of diagonal corners. Path compression
// and manual steering must agree even at a thin post or a flight of stairs.
export function clearLine(g, a, b) {
  const { step, w, data } = g
  let i = cell(g, a.x, a.y)
  const goal = cell(g, b.x, b.y)
  if (!data[i] || !data[goal]) return false
  const dx = b.x - a.x,
    dy = b.y - a.y
  const sx = Math.sign(dx),
    sy = Math.sign(dy)
  const ux = dx ? step / Math.abs(dx) : Infinity,
    uy = dy ? step / Math.abs(dy) : Infinity
  let tx = dx ? (g.x + ((i % w) + sx * 0.5) * step - a.x) / dx : Infinity
  let ty = dy ? (g.y + (Math.floor(i / w) + sy * 0.5) * step - a.y) / dy : Infinity
  let left = Math.abs((goal % w) - (i % w)),
    up = Math.abs(Math.floor(goal / w) - Math.floor(i / w))
  while (left || up) {
    const hor = left > 0 && (up === 0 || tx < ty + 1e-8)
    const ver = up > 0 && (left === 0 || ty < tx + 1e-8)
    let j = i
    if (hor) {
      if (!pass(data, i, i + sx)) return false
      j += sx
      tx += ux
      left--
    }
    if (ver) {
      if (!pass(data, i, i + sy * w)) return false
      j += sy * w
      ty += uy
      up--
    }
    if (!pass(data, i, j)) return false
    i = j
  }
  return i === goal
}

export function move(g, p, dx, dy, slide = true) {
  if (!Number.isFinite(dx + dy)) return false
  const n = Math.max(1, Math.ceil(Math.max(Math.abs(dx), Math.abs(dy)) / (g.step * 0.46)))
  dx /= n
  dy /= n
  let moved = false
  for (let i = 0; i < n; i++) {
    const q = { x: p.x + dx, y: p.y + dy }
    if (clearLine(g, p, q)) {
      p.x = q.x
      p.y = q.y
    } else if (slide && dx && clearLine(g, p, { x: q.x, y: p.y })) p.x = q.x
    else if (slide && dy && clearLine(g, p, { x: p.x, y: q.y })) p.y = q.y
    else break
    moved = true
  }
  return moved
}

// Step the pick ray against the walk surface, independent of geometry streaming.
// Never snap a tap on an upper landing down to the lawn underneath.
export function cast(g, start, ray, limit) {
  if (ray.y >= -0.001) return null
  const stride = g.step * 0.55
  for (let t = 0.08; t <= limit; t += stride) {
    const q = { x: start.x + ray.x * t, y: -(start.z + ray.z * t) }
    const height = elevation(g, q)
    if (height !== null && start.y + ray.y * t <= height + 0.025 && start.y + ray.y * t > height - 0.32)
      return q
  }
  return null
}

// A weighted A* runs off the UI thread for long cross-campus walks. Use
// integer costs and a binary heap. The one-cell perimeter is always closed.
export function route(g, a, b, hop = 1) {
  const { data, w } = g
  const source = cell(g, a.x, a.y),
    target = cell(g, b.x, b.y)
  if (!data[source] || !data[target] || (data[source] ^ data[target]) & 32768) return []
  if (clearLine(g, a, b)) return [b]
  // A search with a larger step keeps the starting cell's x,y residues.
  // There is only one reachable sample in each hop × hop block. Heap keys
  // and collision checks still refer to full-resolution cell numbers.
  const cols = Math.ceil(w / hop)
  const size = cols * Math.ceil(g.h / hop)
  const slot = hop === 1 ? (i) => i : (i) => Math.floor((i % w) / hop) + Math.floor(i / (w * hop)) * cols
  const dist = new Uint32Array(size)
  const parent = new Int8Array(size)
  const offsets = [-1, 1, -w, w, -w - 1, -w + 1, w - 1, w + 1]
  if (hop !== 1) for (let k = 0; k < 8; k++) offsets[k] *= hop
  const tx = target % w,
    ty = Math.floor(target / w)
  const heap = []
  const stride = data.length
  function push(i, cost) {
    const x = Math.abs((i % w) - tx),
      y = Math.abs(Math.floor(i / w) - ty)
    const key = (cost + 11 * Math.max(x, y) + 4 * Math.min(x, y)) * stride + i
    let j = heap.length
    while (j) {
      const u = (j - 1) >> 1
      if (heap[u] <= key) break
      heap[j] = heap[u]
      j = u
    }
    heap[j] = key
  }
  function pop() {
    const key = heap[0],
      tail = heap.pop()
    let i = 0
    while (i * 2 + 1 < heap.length) {
      let child = i * 2 + 1
      if (child + 1 < heap.length && heap[child + 1] < heap[child]) child++
      if (heap[child] >= tail) break
      heap[i] = heap[child]
      i = child
    }
    if (heap.length) heap[i] = tail
    return key % stride
  }
  push(source, 1)
  dist[slot(source)] = 1
  while (heap.length) {
    const i = pop()
    const u = slot(i)
    if (parent[u] < 0) continue
    const x = i % w,
      y = Math.floor(i / w)
    const current = hop > 1 ? point(g, i) : null
    if (
      i === target ||
      (hop > 1 && Math.abs(x - tx) <= hop && Math.abs(y - ty) <= hop && clearLine(g, current, b))
    ) {
      const cells = [b]
      for (let j = i; j !== source; j -= offsets[Math.abs(parent[slot(j)]) - 1]) cells.push(point(g, j))
      cells.push(point(g, source), a)
      const result = []
      for (let start = cells.length - 1; start > 0; ) {
        let end = start - 1
        // Check forward monotonically and stop at the first obstruction.
        // This avoids corner cutting without a quadratic scan of the path.
        for (let j = start - 2; j >= 0; j--) {
          if (!clearLine(g, cells[start], cells[j])) break
          end = j
        }
        result.push(cells[end])
        start = end
      }
      return result
    }
    parent[u] = -(parent[u] || 9)
    for (let k = 0; k < 8; k++) {
      const j = i + offsets[k]
      if (!data[j]) continue
      const v = slot(j)
      if (parent[v] < 0) continue
      const cost = dist[u] + (k < 4 ? 10 : 14) * hop
      if (dist[v] && dist[v] <= cost) continue
      if (hop === 1) {
        if (!pass(data, i, j)) continue
        if (k >= 4 && (!pass(data, i, i + offsets[k & 1]) || !pass(data, i, i + offsets[2 + ((k >> 1) & 1)])))
          continue
      } else {
        if (Math.abs((j % w) - x) > hop || !clearLine(g, current, point(g, j))) continue
      }
      dist[v] = cost
      parent[v] = k + 1
      push(j, cost)
    }
  }
  return []
}

// A 70 cm lattice finds long routes with 1/16 of the cost and parent arrays.
// Sweep each edge against the 17.5 cm collision grid, including both sides
// of a diagonal. Retry at full resolution for narrow passages and corners.
export function planRoute(g, a, b) {
  if (g.step === 0.175 && Math.hypot(b.x - a.x, b.y - a.y) > 24) {
    const steps = route(g, a, b, 4)
    if (steps.length) return steps
  }
  return route(g, a, b)
}
