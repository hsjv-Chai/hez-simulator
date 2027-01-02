import { launch } from '../../test/launch.mjs'
import { fileURLToPath } from 'node:url'
import { mkdirSync } from 'node:fs'
export const dist = fileURLToPath(new URL('../dist/', import.meta.url))
export const output = fileURLToPath(new URL('../../../.test/campus/qa/', import.meta.url))
mkdirSync(output, { recursive: true })
export const engine = process.argv.includes('--webkit') ? 'webkit' : 'chromium'
export const open = () => launch(engine, dist)

export function watch(page) {
  const errors = [],
    requests = []
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text())
  })
  page.on('pageerror', (e) => errors.push(e.stack || e.message))
  page.on('response', (r) => {
    requests.push(r.url().split('/').at(-1))
    if (r.status() >= 400) errors.push(r.url() + ' ' + r.status())
  })
  return { errors, requests }
}
export async function checkpoint(page) {
  await page.waitForFunction(
    () => document.body.dataset.mode !== 'loading' && document.body.dataset.ready === 'true',
  )
  await page.waitForTimeout(760)
  await page.waitForFunction(
    () => {
      const s = JSON.parse(document.querySelector('#tour').dataset.stream || 'null')
      return s && !s.pending && !s.waiting
    },
    null,
    { timeout: 15000 },
  )
  await page.waitForTimeout(140)
}

// Follow a surveyed path through the real input controller. Only read the
// public pose and labels so collision, easing and floor changes stay active.
export async function walkPath(page, points) {
  return page.evaluate(async (points) => {
    const tour = document.getElementById('tour')
    const location = document.getElementById('location')
    const held = new Set()
    function set(code, down) {
      if (held.has(code) === down) return
      if (down) held.add(code)
      else held.delete(code)
      window.dispatchEvent(new KeyboardEvent(down ? 'keydown' : 'keyup', { code, bubbles: true }))
    }
    const floors = [],
      stations = []
    let lastEye,
      jump = 0,
      peak = 0
    try {
      for (const target of points) {
        const started = performance.now()
        for (;;) {
          const [x, y, yaw, , eye] = tour.dataset.position.split(',').map(Number)
          peak = Math.max(peak, eye)
          jump = Math.max(jump, Math.abs(eye - (lastEye ?? eye)))
          lastEye = eye
          if (floors.at(-1) !== location.textContent) floors.push(location.textContent)
          if (stations.at(-1) !== document.body.dataset.view) stations.push(document.body.dataset.view)
          const dx = target.x - x,
            dy = target.y - y
          if (Math.hypot(dx, dy) < 0.094) break
          if (performance.now() - started > (target.fast ? 25000 : 10000))
            throw Error('Blocked ' + JSON.stringify({ x, y, eye, target, floors }))
          const a = (yaw * Math.PI) / 180
          const across = dx * Math.cos(a) - dy * Math.sin(a)
          const ahead = dx * Math.sin(a) + dy * Math.cos(a)
          set('ShiftLeft', !!target.fast && Math.hypot(dx, dy) > 1.1)
          set('KeyD', across > 0.055)
          set('KeyA', across < -0.055)
          set('KeyW', ahead > 0.055)
          set('KeyS', ahead < -0.055)
          await new Promise(requestAnimationFrame)
        }
      }
    } finally {
      for (const code of held) set(code, false)
    }
    return { floors, stations, peak, jump, lastEye }
  }, points)
}
