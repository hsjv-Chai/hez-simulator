// Count actual submissions (including reflections), not just the last
// renderer.info pass. Playwright probes the built page without an app API.
import { open, output, engine, watch, checkpoint } from './setup.mjs'
import { finishArea } from '../src/finishes.js'
import { byId } from '../src/stations.js'
import { writeFileSync } from 'node:fs'
import assert from 'node:assert/strict'
const phone = process.argv.includes('--phone'),
  quick = process.argv.includes('--quick'),
  materials = process.argv.includes('--materials'),
  original = materials && process.argv.includes('--original')
const mode = process.argv.includes('--standard') ? 'standard' : 'hd'
const size = phone ? { width: 390, height: 844 } : { width: 1440, height: 900 }
const run = await open()
const ctx = await run.browser.newContext({
  viewport: size,
  deviceScaleFactor: phone ? 3 : 1.5,
  hasTouch: phone,
  isMobile: phone,
})
const page = await ctx.newPage()
const { errors, requests } = watch(page)
const rows = []
const names = process.argv.slice(2).filter((v) => byId[v] || v === 'aerial')
const samples = [
  'spring',
  'lounge',
  'classyard',
  'arcade',
  'bridge',
  'woodwalk',
  'pavilion',
  'ibcourt',
  'bamboo',
  'ibarch',
  'ibglass',
  'iblibrary',
  'hall',
  'piano',
  'track',
  'classroom',
]
const places = names.length
  ? names
  : materials
    ? samples
    : ['spring', 'wall', 'lake', 'bridge', 'track', 'classroom', 'dining', 'court', 'hall', 'aerial']

// Check the uniform actually delivered to WebGL, including adaptive
// fallbacks. A button that still reads HD doesn't establish that by itself.
function trackFinish() {
  const gl = WebGL2RenderingContext.prototype
  const slots = new WeakSet()
  const get = gl.getUniformLocation,
    set = gl.uniform2f
  gl.getUniformLocation = function (program, name) {
    const slot = get.call(this, program, name)
    if (slot && name === 'finishZone') slots.add(slot)
    return slot
  }
  gl.uniform2f = function (slot, id, weight) {
    if (slots.has(slot)) window.finishId = weight > 0 ? id : 0
    return set.call(this, slot, id, weight)
  }
}
try {
  if (materials) await page.addInitScript(trackFinish)
  await page.addInitScript(() => {
    const proto = WebGL2RenderingContext.prototype
    const stats = (window.statistics = { tri: 0, calls: 0, frames: [], record: false })
    for (const [key, n, instances] of [
      ['drawElements', 1],
      ['drawArrays', 2],
      ['drawElementsInstanced', 1, 4],
      ['drawArraysInstanced', 2, 3],
    ]) {
      const f = proto[key]
      proto[key] = function (...args) {
        if (args[0] === 4) {
          stats.tri += (args[n] / 3) * (instances ? args[instances] : 1)
          stats.calls++
        }
        return f.apply(this, args)
      }
    }
    requestAnimationFrame(function sample(now) {
      if (stats.record && stats.calls) {
        const canvas = document.getElementById('tour')
        stats.frames.push([now, stats.calls, stats.tri, canvas.width, canvas.height, window.finishId ?? 0])
      }
      stats.tri = stats.calls = 0
      requestAnimationFrame(sample)
    })
  })
  await page.goto(run.url + '?hd=' + (mode === 'hd' ? 1 : 0) + (original ? '&materials=0' : ''))
  await page.locator('body[data-ready="true"]').waitFor()
  await checkpoint(page)
  assert.ok(!requests.some((s) => s.startsWith('room-')))
  const gpu = await page.evaluate(() => {
    const gl = document.querySelector('#tour').getContext('webgl2')
    const ext = gl.getExtension('WEBGL_debug_renderer_info')
    return ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : 'WebGL 2'
  })
  console.log(engine, gpu, phone ? 'phone' : 'desktop', mode)
  for (const id of places) {
    if (id === 'aerial') await page.keyboard.press('v')
    else {
      await page.keyboard.press('m')
      await page.locator(byId[id].house ? '#roomTab' : '#yardTab').click()
      await page.locator('#places [data-view="' + id + '"]').click()
    }
    await page.waitForFunction((id) => document.body.dataset.view === id, id)
    await checkpoint(page)
    if (materials && mode === 'hd' && id !== 'aerial')
      await page.waitForSelector(original ? 'body[data-finish="original"]' : 'body[data-finish="enhanced"]')
    for (const key of quick ? ['e'] : ['d', 'e']) {
      await page.evaluate(() => {
        window.statistics.frames = []
        window.statistics.record = true
      })
      await page.keyboard.down(key)
      await page.waitForTimeout(quick ? 1190 : 3100)
      await page.keyboard.up(key)
      const frames = await page.evaluate(() => {
        window.statistics.record = false
        return window.statistics.frames
      })
      assert.ok(frames.length > 2, id + ' did not draw')
      const values = frames
        .slice(1)
        .map((f, i) => f[0] - frames[i][0])
        .sort((a, b) => a - b)
      const p = (q) => Math.round(10 * values[Math.floor((values.length - 1) * q)]) / 10
      const fps = ((frames.length - 1) * 1000) / (frames.at(-1)[0] - frames[0][0])
      rows.push({
        id,
        key,
        fps: +fps.toFixed(1),
        median: p(0.5),
        p95: p(0.95),
        max: p(1),
        calls: Math.max(...frames.map((f) => f[1])),
        maxK: Math.round(Math.max(...frames.map((f) => f[2])) / 1000),
        endSize: frames.at(-1).slice(3, 5).join('x'),
        ...(materials &&
          id !== 'aerial' && {
            enhancedFrames: frames.filter((f) => f[5] === finishArea(byId[id].house && id, false)).length,
            totalFrames: frames.length,
          }),
      })
      console.log(JSON.stringify(rows.at(-1)))
    }
  }
  assert.deepEqual(errors, [])
  assert.ok(!requests.some((s) => /^\d-\d\.webp$/.test(s)))
  if (original) {
    assert.ok(!requests.some((s) => /^finish(?:-lite)?\.webp$/.test(s)))
    assert.ok(rows.every((r) => !r.enhancedFrames))
  }
  writeFileSync(
    output +
      engine +
      '-' +
      mode +
      (materials ? '-materials' : '') +
      (original ? '-original' : '') +
      (phone ? '-phone' : '') +
      (quick ? '-quick' : '') +
      '-fps.json',
    JSON.stringify({ gpu, size, rows }, null, 2),
  )
} finally {
  await run.close()
}
