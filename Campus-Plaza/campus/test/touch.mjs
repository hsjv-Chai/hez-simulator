// Exercise simultaneous joystick/drag and touchcancel while details arrive.
// CPU and network throttling apply to Chromium. This is still the host GPU.
import { open, watch, output } from './setup.mjs'
import { byId } from '../src/stations.js'
import assert from 'node:assert/strict'
import { writeFileSync } from 'node:fs'
const original = process.argv.includes('--original')
const springOnly = process.argv.includes('--spring')
const run = await open()
const rate = 4
try {
  const page = await run.browser.newPage({
    viewport: { width: 390, height: 844 },
    deviceScaleFactor: 3,
    hasTouch: true,
    isMobile: true,
  })
  const { errors, requests } = watch(page)
  const cdp = await page.context().newCDPSession(page)
  const touch = (type, ...touchPoints) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints })
  const position = () => page.locator('#tour').evaluate((c) => c.dataset.position.split(',').map(Number))
  const rows = []
  await cdp.send('Network.enable')
  await cdp.send('Network.emulateNetworkConditions', {
    offline: false,
    latency: 80,
    downloadThroughput: 625000,
    uploadThroughput: 625000,
  })
  await cdp.send('Emulation.setCPUThrottlingRate', { rate })
  await page.addInitScript(() => {
    let submitted = false
    const proto = WebGL2RenderingContext.prototype
    const draw = proto.drawElements
    proto.drawElements = function (...args) {
      submitted = true
      return draw.apply(this, args)
    }
    requestAnimationFrame(function sample(t) {
      if (window.framesSeen && submitted) {
        const c = document.getElementById('tour')
        window.framesSeen.push([t, c.width, c.height, document.body.dataset.finish])
      }
      submitted = false
      requestAnimationFrame(sample)
    })
  })
  await page.goto(run.url + '?hd=1' + (original ? '&materials=0' : ''))
  await page.waitForSelector('body[data-ready=true]')
  for (const [id, dx, dy, release] of [
    ['spring', 32, 0, 'touchEnd'],
    ['track', 0, -32, 'touchCancel'],
    ['bridge', -14, -16, 'touchEnd'],
    ['classroom', 0, -32, 'touchCancel'],
    ['woodwalk', 0, -32, 'touchEnd'],
    ['ibglass', 0, -32, 'touchCancel'],
  ]) {
    if (springOnly && id !== 'spring') continue
    if (id !== 'spring') {
      await page.tap('#all')
      await page.tap(byId[id].house ? '#roomTab' : '#yardTab')
      await page.tap('#places [data-view="' + id + '"]')
      await page.waitForFunction(
        (v) => document.body.dataset.view === v && document.body.dataset.mode === 'walk',
        id,
      )
    }
    await page.waitForTimeout(130)
    const rect = await page.locator('#stick').boundingBox()
    const start = await position()
    const finger = { x: rect.x + rect.width * 0.5, y: rect.y + rect.height * 0.5, id: 1 }
    const stick = { x: finger.x + dx, y: finger.y + dy, id: 1 }
    const eye = { x: 306, y: 352, id: 2 }
    const old = requests.length
    await touch('touchStart', finger)
    await touch('touchMove', stick)
    await page.evaluate(() => {
      window.framesSeen = []
    })
    await page.waitForTimeout(400)
    await touch('touchStart', stick, eye)
    for (let i = 1; i <= 30; i++) {
      await touch('touchMove', stick, { ...eye, x: eye.x - i * 7 })
      await page.waitForTimeout(25)
    }
    await page.waitForTimeout(1720)
    await touch(release)
    const frames = await page.evaluate(() => {
      const seen = window.framesSeen
      window.framesSeen = null
      return seen
    })
    await page.waitForTimeout(320)
    const end = await position()
    await page.waitForTimeout(320)
    const stopped = await position()
    assert.deepEqual(stopped.slice(0, 4), end.slice(0, 4), 'continued moving after ' + release)
    const shift = Math.hypot(end[0] - start[0], end[1] - start[1])
    assert.ok(shift > 0.13, id + ' joystick did not move ' + start + ' -> ' + end)
    assert.ok(Math.abs(end[2] - start[2]) > 12, id + ' drag was ignored')
    assert.ok(frames.length > 3)
    const dt = frames
      .slice(1)
      .map((v, i) => v[0] - frames[i][0])
      .sort((a, b) => a - b)
    const q = (v) => +dt[Math.floor((dt.length - 1) * v)].toFixed(1)
    const slowest = frames.find((f, i) => i && f[0] - frames[i - 1][0] === dt.at(-1))
    const row = {
      id,
      release,
      shift: +shift.toFixed(2),
      yaw: +(end[2] - start[2]).toFixed(2),
      fps: +(((frames.length - 1) * 1000) / (frames.at(-1)[0] - frames[0][0])).toFixed(1),
      p95: q(0.95),
      p99: q(0.99),
      max: q(1),
      over50: dt.filter((t) => t > 50.1).length,
      slowestAt: Math.round(slowest[0] - frames[0][0]),
      slowestMode: slowest[3],
      enhancedFrames: frames.filter((f) => f[3] === 'enhanced').length,
      totalFrames: frames.length,
      widths: [...new Set(frames.map((f) => f[1]))],
      models: requests.slice(old).filter((k) => k.endsWith('.glb')).length,
    }
    rows.push(row)
    console.log(JSON.stringify(row))
  }
  assert.deepEqual(errors, [])
  if (original) assert.ok(!requests.some((name) => /^finish(?:-lite)?\.webp$/.test(name)))
  writeFileSync(
    output + 'touch-stress' + (original ? '-original' : '') + (springOnly ? '-spring' : '') + '.json',
    JSON.stringify(rows, null, 2),
  )
} finally {
  await run.close()
}
