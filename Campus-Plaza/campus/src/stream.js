// Additive detail over a permanent, very coarse campus shell. A chunk is
// ranked by distance to its footprint, not the grid centre, to avoid seams.
import catalog from '../assets/chunks.json' with { type: 'json' }
const extent = {
  'west-shell': [-246, 10, -138, 260],
  'leaves-lake': [-85, 102, -39, 145],
  'leaves-maples': [-63, 89, -36, 132],
  'leaves-willows': [-64, 100, -50, 133],
  'leaves-floor': [-141, 90, -42, 139],
  'leaves-bamboo': [-184, 67, -170, 88],
  'leaves-south': [-29, 79, 30, 94],
  'tower-lounge': [-62, 47, -29, 81],
  'tower-net': [-41, 68, -29, 81],
  fountain: [0.1, 43, 7, 51],
  city: [-330, -75, 350, 315],
}
// Only exclude tiles hidden behind solid walls in these two rooms. Keep
// the shell and the narrow sight lines through the foyer doors. Checked
// against all candidate tiles in six directions at 128 positions per room.
// Match whole keys and all subdivisions, even when the exporter splits
// another dense tile. Avoid allocating arrays for every tile on each turn.
const occluded = {
  lecture: /^(?:area-46|near-46|area-38|area-48)(?:-|$)/,
  hall: /^(?:area-13|area-31|leaves-lake|near-23-0)(?:-|$)/,
}

export function bounds(name, chunks = catalog) {
  if (chunks[name]?.[2]) return chunks[name][2]
  name = name.replace(/-part-\d+$/, '')
  if (extent[name]) return extent[name]
  const [, key, ...children] = name.split('-')
  let w = 54,
    h = 50,
    x = -246 + w * (key % 10),
    y = 10 + h * Math.floor(key / 10)
  for (const q of children) {
    w *= 0.5
    h *= 0.5
    x += (q & 1) * w
    y += (q >> 1) * h
  }
  return [x, y, x + w, y + h]
}

export function selection(records, p, compact, air = false) {
  const angle = (p.yaw * Math.PI) / 180,
    dx = Math.sin(angle),
    dy = Math.cos(angle)
  const inside = !!p.house
  const hidden = inside ? occluded[p.id] : null
  const list = []
  for (const item of records) {
    if (hidden?.test(item.name)) continue
    const {
      name,
      bounds: [x, y, r, t],
      fine,
    } = item
    if (name.startsWith('tower-')) {
      // Only the corresponding part of the occupied tower needs these.
      // Prefetch through the stair landing before the next storey appears.
      if (p.house === 'tower' && !air && (name === 'tower-lounge' ? p.eye < 19.9 : p.eye > 15.1))
        list.push({ item, score: -40, draw: true })
      continue
    }
    let distance = Math.hypot(Math.max(x - p.x, 0, p.x - r), Math.max(y - p.y, 0, p.y - t))
    if (name === 'west-shell') {
      if (air || distance < 130 || p.house === 'tower')
        list.push({ item, score: air ? -5 : Math.min(12, distance - 32), draw: true })
      continue
    }
    if (name.startsWith('sign-')) {
      const range = inside ? 7 : compact ? 18 : 25
      if (!air && distance < range + 4) list.push({ item, score: distance - 12, draw: distance < range })
      continue
    }
    if (name.startsWith('detail-')) {
      if (air || !inside || !name.startsWith('detail-' + p.house + '-')) continue
      const dz = Math.max(0, item.bounds[4] - p.eye, p.eye - item.bounds[5])
      const range = name.endsWith('-play') ? 11 : compact ? 16 : 23
      if (distance < range + 3 && dz < 4.1)
        list.push({ item, score: -32 + distance + dz * 4, draw: distance < range && dz < 3.5 })
      continue
    }
    if (name === 'city') {
      // Windows on the upper tower floors look over the gate into the street.
      if (!inside || p.house === 'tower') list.push({ item, score: air ? -4 : inside ? -45 : 26, draw: true })
      continue
    }
    if (air) continue
    const vx = (x + r) * 0.5 - p.x,
      vy = (y + t) * 0.5 - p.y
    const facing = (dx * vx + dy * vy) / Math.max(1, Math.hypot(vx, vy))
    let max = fine ? (compact ? 26 : 34) : compact ? 83 : 111
    if (inside) max = fine ? 13 : 44
    if (name === 'leaves-floor') max = compact ? 9 : 13
    if ((name.startsWith('leaves-trees') || name.startsWith('leaves-willows')) && !inside)
      max = compact ? 45 : 64
    if (facing < 0.1 && distance > 0) max *= fine ? 0.59 : 0.56
    if (name === 'fountain') max = inside ? 0 : 27
    if (distance > max + 7) continue
    // A large tile can surround the eye while its centre is behind the
    // camera. Keep nearby leaves and trim ahead of distant, forward tiles.
    const directional = distance + (fine ? 14 : 0) - Math.max(-1, facing) * 7
    const proximity = fine ? 5 + distance * 1.5 : 4 + distance * 2
    const score = Math.min(directional, proximity) - (name === 'fountain' ? 30 : 0)
    list.push({ item, score, draw: distance < max + 2 })
  }
  // Prefetch only with the budget left by drawable tiles.
  list.sort((a, b) => Number(b.draw) - Number(a.draw) || a.score - b.score)
  return list
}

export function stream(chunks, compact, load, dispose, requestDraw) {
  const records = Object.keys(chunks)
    .filter((k) => k !== 'core' && !k.startsWith('room-'))
    .concat('fountain')
    .map((name) => ({
      name,
      bounds: bounds(name, chunks),
      fine: name.startsWith('near-') || name.startsWith('leaves-'),
      used: 0,
      faces: name === 'fountain' ? 83832 : chunks[name][0],
      retry: 0,
    }))
  let pending = 0,
    visible = new Map(),
    queue = [],
    allow = true,
    last = 0,
    moving = false,
    failed = 0
  const limit = compact ? 750000 : 1320000
  const maxPending = compact ? 1 : 2
  const now = () => performance.now()
  function evict() {
    const idle = records.filter((r) => r.block && !visible.has(r)).sort((a, b) => b.used - a.used)
    let total = records.reduce((n, r) => n + (r.block ? r.faces : 0), 0)
    while (idle.length && total > limit) {
      const r = idle.pop()
      total -= r.faces
      dispose(r.block)
      r.block = null
    }
  }
  function pump() {
    if (!allow || (moving && now() - last < 85)) return
    while (pending < maxPending && queue.length) {
      const r = queue.shift()
      if (r.block || r.loading || now() < r.retry) continue
      pending++
      last = now()
      const request = new AbortController()
      r.loading = request
      load(r.name, request.signal)
        .then((block) => {
          if (request.signal.aborted) {
            block.root.visible = false
            dispose(block)
            return
          }
          r.block = block
          block.root.visible = visible.get(r)?.draw ?? false
          r.used = now()
          evict()
          requestDraw()
        })
        .catch(() => {
          if (request.signal.aborted) return
          failed++
          r.retry = now() + 8000
        })
        .finally(() => {
          r.loading = false
          pending--
          if (!moving) requestAnimationFrame(pump)
        })
      if (moving) break
    }
  }
  function update(p, walk, air) {
    moving = walk
    allow = true
    const list = selection(records, p, compact, air)
    visible = new Map()
    let cost = 0
    for (const entry of list) {
      const r = entry.item
      if (cost + r.faces > limit) continue
      visible.set(r, entry)
      cost += r.faces
      r.used = now()
    }
    queue = []
    for (const [r] of visible) if (!r.block && !r.loading && r.retry <= now()) queue.push(r)
    for (const r of records)
      if (r.block) {
        const next = visible.get(r)?.draw ?? false
        if (r.block.root.visible !== next) {
          r.block.root.visible = next
          requestDraw()
        }
      }
    evict()
    pump()
  }
  return {
    update,
    pause() {
      allow = false
      queue = []
      // Keep nearby tiles while turning. Only explicit view changes give
      // up in-flight transfers to make room for the new destination.
      for (const r of records) if (r.loading) r.loading.abort()
    },
    status() {
      const loaded = records.filter((r) => r.block)
      return {
        pending,
        waiting: queue.length,
        failed,
        loaded: loaded.length,
        cached: loaded.reduce((n, r) => n + r.faces, 0),
      }
    },
  }
}
