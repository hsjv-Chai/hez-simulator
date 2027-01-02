// Inspect the main view, mirror views and texture matrices actually submitted
// to WebGL. Test all three water planes, even when two are visible together.
import assert from 'node:assert/strict'
import { writeFileSync } from 'node:fs'
import { Matrix4, Vector3, Vector4 } from 'three'
import { observe } from '../../test/observe-water.mjs'
import { poolLevel, wallLevel } from '../../src/reflections.js'
import { open, engine, watch, checkpoint, output } from './setup.mjs'
const places = [
  [
    'spring',
    poolLevel,
    0.375,
    [
      [1, 41],
      [8, 44],
      [3, 46],
      [4, 51],
      [6, 46],
    ],
  ],
  [
    'wall',
    wallLevel,
    wallLevel,
    [
      [1, 66],
      [6, 66],
      [-1, 65],
      [10, 65],
    ],
  ],
  [
    'lake',
    0.0803,
    0.0803,
    [
      [-66, 102],
      [-64, 105],
      [-60, 108],
      [-71, 104],
      [-62, 119],
    ],
  ],
]
const m = (data) => new Matrix4().fromArray(data)
const projection = (c) => m(c.inv).invert().multiply(m(c.world).invert())
function measure([id, height, surface, points], frames) {
  let prev = null,
    maxPx = 0,
    maxShift = 0,
    samples = 0,
    moving = 0,
    turning = 0,
    updates = 0,
    idle = 0
  for (const frame of frames) {
    const { camera, captures, phase } = frame
    for (const capture of captures) {
      if (Math.abs((capture.world[13] + camera.world[13]) * 0.5 - height) < 0.001) {
        prev = capture
        if (phase) updates++
        if (phase === 'idle') idle++
      }
    }
    if (!phase || Math.abs(frame.surface - surface) > 0.001) continue
    assert.ok(prev, id + ' never captured a reflection')
    const eye = new Vector3().setFromMatrixPosition(m(camera.world))
    eye.y = 2 * height - eye.y
    const reflected = new Vector3().setFromMatrixPosition(m(prev.world))
    maxShift = Math.max(maxShift, eye.distanceTo(reflected))
    const lookup = m(height > 0.33 ? frame.pool : frame.wall)
    const vp = projection(camera),
      reflection = projection(prev)
    let used = false
    for (const [x, y] of points) {
      const p = new Vector3(x, height, -y)
      const s = p.clone().applyMatrix4(vp)
      if (Math.max(Math.abs(s.x), Math.abs(s.y), Math.abs(s.z)) > 1) continue
      // Disable the intentional wave displacement for this comparison.
      const marker = p.clone().lerp(eye, -3).applyMatrix4(reflection)
      const sample = new Vector4(p.x - eye.x, p.y - eye.y, p.z - eye.z, 0).applyMatrix4(lookup)
      assert.ok(sample.w > 0)
      sample.divideScalar(sample.w)
      assert.ok(Math.max(Math.abs(sample.x), Math.abs(sample.y)) < 1, id + ' projected outside the texture')
      maxPx = Math.max(
        maxPx,
        Math.hypot(((sample.x - marker.x) * camera.size[0]) / 2, ((sample.y - marker.y) * camera.size[1]) / 2),
      )
      samples++
      used = true
    }
    if (used && phase === 'move') moving++
    if (used && phase === 'turn') turning++
  }
  const row = {
    id,
    samples,
    turning,
    moving,
    updates,
    idle,
    maxPx: +maxPx.toFixed(4),
    maxShift: +maxShift.toFixed(7),
  }
  console.log(JSON.stringify(row))
  assert.ok(moving > 12 && turning > 12, id + ' must stay visible during both tests')
  assert.ok(maxShift < 0.0001, id + ' used a stale mirror camera')
  assert.ok(maxPx < 1, id + ' projected with a stale matrix')
  assert.equal(idle, 0, id + ' should reuse the last capture at rest')
  return row
}
const run = await open()
const rows = []
const standard = process.argv.includes('--standard')
try {
  for (const phone of process.argv.includes('--quick') ? [false] : [false, true]) {
    const page = await run.browser.newPage({
      viewport: phone ? { width: 390, height: 844 } : { width: 1440, height: 900 },
      deviceScaleFactor: phone ? 3 : 1.5,
      isMobile: phone,
      hasTouch: phone,
    })
    const { errors } = watch(page)
    await page.addInitScript(observe)
    for (const place of places) {
      const [id] = place
      await page.goto(run.url + '?view=' + id + '&hd=' + (standard ? 0 : 1))
      await checkpoint(page)
      if (!standard) {
        await page.waitForSelector('body[data-finish="enhanced"]')
        // Texture refinement fetches one map per streaming tick. The
        // last reflected HD map legitimately refreshes stationary water.
        // Finish that work before measuring reuse of the settled image.
        await page.waitForFunction(() =>
          performance.getEntriesByType('resource').some((r) => r.name.endsWith('/field-hd.webp')),
        )
      }
      await page.waitForTimeout(600)
      const frames = await page.evaluate(async () => {
        const log = window.waterTest
        const key = (code, down) => dispatchEvent(new KeyboardEvent(down ? 'keydown' : 'keyup', { code }))
        async function phase(label, code, n) {
          log.phase = label
          if (code) key(code, true)
          for (let i = 0; i < n; i++) await new Promise(requestAnimationFrame)
          if (code) key(code, false)
        }
        for (const code of ['KeyQ', 'KeyE', 'KeyE', 'KeyQ']) await phase('turn', code, 9)
        for (const code of ['KeyD', 'KeyA', 'KeyA', 'KeyD']) await phase('move', code, 12)
        for (const code of ['Equal', 'Minus']) await phase('zoom', code, 5)
        await phase('settled', null, 40)
        await phase('idle', null, 30)
        return log.frames
      })
      rows.push({ phone, ...measure(place, frames) })
    }
    assert.deepEqual(errors, [])
    await page.context().close()
  }
  writeFileSync(output + engine + (standard ? '-standard' : '') + '-water.json', JSON.stringify(rows, null, 2))
} finally {
  await run.close()
}
