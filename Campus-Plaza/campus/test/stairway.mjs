// Exercise floor changes through the actual keyboard controller. The only
// feedback is the viewer's public position, floor title and request history.
import assert from 'node:assert/strict'
import { checkpoint, engine, open, output, watch } from './setup.mjs'
import { floors, flights } from '../src/east-stair.js'
import { byId, locationName } from '../src/stations.js'

const run = await open()
try {
  const page = await run.browser.newPage({ viewport: { width: 1100, height: 676 }, reducedMotion: 'reduce' })
  const { errors, requests } = watch(page)
  await page.goto(run.url + '?view=zhongone')
  await checkpoint(page)
  const waypoints = [
    [28, 82.11],
    [28, 82.53],
  ]
  for (let i = 1; i < 4; i++) {
    waypoints.push([34, 82.53], [34, 84.42], [28, 84.42, floors[i]])
    if (i < 3) waypoints.push([28, 82.53])
  }
  for (let i = 2; i >= 0; i--) {
    waypoints.push([34, 84.42], [34, 82.53], [28, 82.53, floors[i]])
    if (i > 0) waypoints.push([28, 84.42])
  }
  const results = await page.evaluate(async (waypoints) => {
    const tour = document.getElementById('tour')
    const position = () => tour.dataset.position.split(',').map(Number)
    const held = new Set()
    const set = (code, down) => {
      if (held.has(code) === down) return
      if (down) held.add(code)
      else held.delete(code)
      window.dispatchEvent(new KeyboardEvent(down ? 'keydown' : 'keyup', { code, bubbles: true }))
    }
    const history = []
    let z = position()[4],
      jump = 0
    try {
      for (const [gx, gy, floor] of waypoints) {
        const started = performance.now()
        for (;;) {
          const [x, y, , , eye] = position()
          jump = Math.max(jump, Math.abs(eye - z))
          z = eye
          const dx = gx - x,
            dy = gy - y
          if (Math.hypot(dx, dy) < 0.119) break
          if (performance.now() - started > 30000) throw Error('Blocked from ' + [x, y] + ' to ' + [gx, gy])
          // The first floor camera faces along the eastward corridor.
          set('ShiftLeft', Math.hypot(dx, dy) > 1.2)
          set('KeyW', dx > 0.08)
          set('KeyS', dx < -0.08)
          set('KeyA', dy > 0.08)
          set('KeyD', dy < -0.08)
          await new Promise(requestAnimationFrame)
        }
        if (floor)
          history.push([document.body.dataset.view, document.getElementById('location').textContent, z])
      }
    } finally {
      for (const code of held) set(code, false)
    }
    return { history, jump }
  }, waypoints)
  await checkpoint(page)
  const travelled = [...floors.slice(1), ...floors.slice(0, -1).reverse()]
  assert.deepEqual(
    results.history.map((a) => a.slice(0, 2)),
    travelled.map((id) => [id, locationName(byId[id])]),
  )
  assert.ok(results.jump < 0.26, results.jump)
  assert.equal(requests.filter((n) => n === 'room-teaching.glb').length, 1)
  assert.equal(requests.filter((n) => n === 'walk-east.json').length, 1)
  for (const name of [...floors, ...flights]) {
    assert.ok(requests.includes('contact-' + name + '.webp'), name)
  }
  assert.deepEqual(errors, [])
  console.log(engine, 'east stair ascent/descent', JSON.stringify(results))
  if (process.argv.includes('--screens')) await page.screenshot({ path: output + engine + '-east-stair.png' })
} finally {
  await run.close()
}
