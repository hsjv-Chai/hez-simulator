import { cell, clearLine, decodeGrid, nearest, point } from './grid.js'
import { closest, outsideViews } from './stations.js'
import { eastWing, floors } from './east-stair.js'
import bends from '../assets/routes.json' with { type: 'json' }

// A long walk between stations should start as quickly as a short one.
// The stored corners are hints, never permission to cross an obstacle.
export function quickRoute(grid, from, to) {
  if (clearLine(grid, from, to)) return [to]
  if (from.house) return null
  const a = closest(from, outsideViews)
  const b = closest(to, outsideViews)
  if (b.x !== to.x || b.y !== to.y || Math.hypot(a.x - from.x, a.y - from.y) > 2.25) return null
  const reverse = a.id > b.id
  const cells = bends[reverse ? b.id + '-' + a.id : a.id + '-' + b.id]
  if (!cells) return null
  const steps = cells.map((i) => point(grid, i))
  if (reverse) steps.reverse()
  steps.push(to)
  // A visitor may have walked a few steps away from the tripod.
  while (steps.length > 1 && clearLine(grid, from, steps[1])) steps.shift()
  return steps.every((p, i) => clearLine(grid, i ? steps[i - 1] : from, p)) ? steps : null
}

// Keep a worker only for the active floor. Close it on a floor change or
// cancellation so a long abandoned search cannot delay the next click.
export function paths() {
  let worker,
    active,
    token = 0,
    waiting = false
  function cancel() {
    token++
    if (waiting && worker) {
      worker.terminate()
      worker = null
    }
    waiting = false
  }
  function find(grid, from, to, done) {
    cancel()
    const id = token
    const a = { x: from.x, y: from.y },
      b = nearest(grid, to, 0.48)
    if (!b || (grid.data[cell(grid, a.x, a.y)] ^ grid.data[cell(grid, b.x, b.y)]) & 32768) {
      done([])
      return
    }
    const direct = quickRoute(grid, from, b)
    if (direct) {
      done(direct)
      return
    }
    const fresh = !worker || active !== grid
    try {
      if (fresh) {
        worker?.terminate()
        worker = new Worker(ROUTER)
        active = grid
      }
      waiting = true
      worker.onmessage = (e) => {
        if (e.data.id !== token) return
        waiting = false
        done(e.data.steps)
      }
      worker.onerror = () => {
        if (id !== token) return
        cancel()
        done([])
      }
      worker.postMessage({ id, from: a, to: b, grid: fresh ? grid : undefined })
    } catch {
      cancel()
      done([])
    }
  }
  return { cancel, find }
}

export async function walkGrid(id, signal) {
  const east = floors.includes(id)
  const res = await fetch(ASSETS + 'walk-' + (east ? 'east' : id) + '.json', { signal })
  if (!res.ok) throw Error(id + ' ' + res.status)
  const data = await res.json()
  return east ? eastWing(data, id) : decodeGrid(data)
}
