// Same page, same camera, production bundle. Measure actual canvas sizes and
// the cadence of submitted movement, including any mid-walk quality change.
import assert from 'node:assert/strict'
import { existsSync, writeFileSync } from 'node:fs'
import { launch, out } from './launch.mjs'

const engine = process.argv.includes('--webkit') ? 'webkit' : 'chromium'
const campus = process.argv.includes('--campus')
const campusTest = campus ? await import('../campus/test/setup.mjs') : null
const model = campus ? 'core.glb' : 'plaza.glb'
const maps = ['brick-hd.webp', 'grain-hd.webp']
if (campus) {
  const available = (name) =>
    !process.argv.includes('--draft') || existsSync(new URL('../campus/assets/' + name, import.meta.url))
  maps.push('bark-hd.webp', 'grass-hd.webp')
  if (available('light.webp') && available('light-hd.webp')) maps.push('field-hd.webp')
  // The spring route stays within the same two groups of outdoor captures.
  const { detailNames } = await import('../campus/src/glass.js')
  if (available('glass.webp') && detailNames.every(available)) maps.push(detailNames[15], detailNames[16])
}
const run = await launch(engine, campusTest?.dist)
const report = []
const prefix = (campusTest?.output ?? out) + engine + '-quality-'

async function route() {
  const canvas = document.querySelector('#tour')
  const size = () => [canvas.width, canvas.height].join('×')
  const next = () => new Promise(requestAnimationFrame)
  const key = (code, down) => dispatchEvent(new KeyboardEvent(down ? 'keydown' : 'keyup', { code }))
  async function leg(codes, steps) {
    const times = [],
      sizes = {}
    for (const code of codes) {
      key(code, true)
      for (let i = 0; i < steps; i++) {
        times.push(await next())
        sizes[size()] = (sizes[size()] || 0) + 1
      }
      key(code, false)
    }
    const intervals = times
      .slice(1)
      .map((t, i) => t - times[i])
      .sort((a, b) => a - b)
    return {
      sizes,
      fps: +((1000 * intervals.length) / (times.at(-1) - times[0])).toFixed(2),
      p95ms: +intervals[Math.floor(intervals.length * 0.95)].toFixed(2),
    }
  }
  const turn = await leg(
    Array.from({ length: 10 }, (_, i) => (i % 2 ? 'KeyQ' : 'KeyE')),
    18,
  )
  const strafe = await leg(['KeyA', 'KeyD', 'KeyA', 'KeyD'], 21)
  return { turn, strafe }
}

async function compare(name, width, height, scale, touch) {
  const page = await run.browser.newPage({
    viewport: { width, height },
    deviceScaleFactor: scale,
    hasTouch: touch,
    isMobile: touch,
    reducedMotion: 'reduce',
  })
  page.setDefaultTimeout(15000)
  const errors = [],
    traffic = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text())
  })
  page.on('request', (r) => traffic.push(r.url().split('/').at(-1)))
  const button = page.locator('#quality')
  const ready = () => page.waitForSelector('body[data-ready=true]')
  const snapshot = () =>
    page.evaluate(() => {
      const c = document.querySelector('#tour')
      return { pose: c.dataset.position, mode: document.body.dataset.mode, size: c.width + '×' + c.height }
    })
  const toggle = async (enabled, shortcut = false) => {
    const prev = await snapshot()
    if (shortcut) await page.keyboard.press('g')
    else await button.click()
    await page.waitForTimeout(120)
    const current = await snapshot()
    assert.equal(await button.getAttribute('aria-pressed'), String(enabled))
    assert.equal(await button.locator('#qualityName').textContent(), enabled ? '高清' : '标准')
    assert.equal(current.mode, prev.mode)
    assert.equal(current.pose, prev.pose)
    return current
  }
  try {
    await page.goto(run.url)
    await ready()
    await page.waitForFunction((expected) => {
      const loaded = performance.getEntriesByType('resource').map((r) => r.name.split('/').at(-1))
      return expected.every((name) => loaded.includes(name))
    }, maps)
    if (campus) await campusTest.checkpoint(page)
    await page.waitForTimeout(220)
    assert.equal(await button.getAttribute('aria-pressed'), 'true')
    assert.equal(traffic.filter((t) => t === 'leaves.webp').length, campus ? 0 : 1)
    for (const name of [model, 'cover.webp', 'sky.webp', 'grain.webp'])
      assert.equal(traffic.filter((t) => t === name).length, 1, 'downloaded more than once: ' + name)
    assert.equal(
      traffic.some((t) => /^\d-\d.webp$/.test(t)),
      false,
    )
    await page.keyboard.press('=')
    await page.waitForTimeout(350)
    const high = await snapshot()
    const normal = await toggle(false)
    assert.equal(normal.size, touch ? '780×1688' : '2498×1561')
    assert.equal(high.size, touch ? normal.size : '2683×1677')
    await page.keyboard.press('h')
    // Real screenshots include the projection, texture bindings and zoom.
    const shot = (suffix) => page.screenshot({ path: prefix + name + '-' + suffix + '.png' })
    const original = await shot('standard')
    assert.deepEqual(await toggle(true, true), high)
    const upgraded = await shot('hd')
    assert.ok(!original.equals(upgraded), 'HD must change the rendered scene')
    await toggle(false, true)
    const again = await page.screenshot()
    assert.ok(original.equals(again), 'repeated switch changed the image or camera')
    await page.keyboard.press('h')
    for (const mode of ['standard', 'hd']) {
      await page.keyboard.press('1')
      await page.waitForTimeout(320)
      if (mode === 'hd') await toggle(true)
      const result = await page.evaluate(route)
      await page.waitForTimeout(420)
      const still = (await snapshot()).size
      const entry = { name, mode, ...result, still }
      report.push(entry)
      console.log(JSON.stringify(entry))
      if (mode === 'standard') assert.equal(still, normal.size)
    }
    assert.deepEqual(traffic.filter((t) => t.endsWith('-hd.webp')).sort(), [...maps].sort())
    if (maps.some((t) => t.startsWith('glass-')))
      assert.equal(traffic.filter((t) => t === 'glass.webp').length, 1)
    assert.equal(traffic.filter((t) => t === model).length, 1)
    await page.keyboard.press('1')
    if (campus) {
      assert.equal(await page.locator('#pan').count(), 0)
      await page.locator('#air').click()
      await page.waitForSelector('body[data-mode=air]')
      await campusTest.checkpoint(page)
      await toggle(false)
      await page.locator('#walk').click()
      await page.waitForSelector('body[data-mode=walk][data-view=spring]')
      assert.ok(!traffic.some((t) => /^(?:preview|\d-\d)\.webp$/.test(t)))
    } else {
      await page.locator('#pan').click()
      await page.waitForSelector('body[data-mode=panorama]')
      await page.waitForTimeout(640)
      const initial = traffic.filter((t) => /^\d-\d\.webp$/.test(t)).length
      assert.ok(initial > 0)
      await toggle(false)
      assert.equal(traffic.filter((t) => /^\d-\d\.webp$/.test(t)).length, initial)
    }
    traffic.length = 0
    await page.reload()
    await ready()
    await page.waitForTimeout(1550)
    assert.equal(await button.getAttribute('aria-pressed'), 'false')
    assert.equal(traffic.filter((t) => t.endsWith('-hd.webp')).length, 0)
    assert.deepEqual(errors, [])
  } finally {
    await page.close()
  }
}

async function slowMaps() {
  const page = await run.browser.newPage({
    viewport: { width: 1280, height: 800 },
    deviceScaleFactor: 2,
    reducedMotion: 'reduce',
  })
  const errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  let release
  const pending = new Promise((resolve) => {
    release = resolve
  })
  await page.route('**/brick-hd.webp', async (request) => {
    await pending
    await request.continue()
  })
  await page.route('**/grain-hd.webp', (request) => request.fulfill({ status: 503, body: '' }))
  try {
    const requested = page.waitForRequest('**/brick-hd.webp')
    await page.goto(run.url)
    await requested
    if (campus) await campusTest.checkpoint(page)
    await page.keyboard.press('h')
    await page.keyboard.press('g')
    await page.waitForTimeout(220)
    const standard = await page.screenshot()
    const complete = page.waitForResponse('**/brick-hd.webp')
    release()
    await complete
    await page.waitForTimeout(330)
    assert.ok(standard.equals(await page.screenshot()), 'late texture changed the standard view')
    const failure = page.waitForResponse('**/grain-hd.webp')
    await page.keyboard.press('g')
    await failure
    await page.keyboard.press(campus ? '2' : '4')
    await page.waitForTimeout(400)
    assert.equal(await page.locator('body').getAttribute('data-ready'), 'true')
    const position = await page.locator('#tour').getAttribute('data-position')
    if (campus) {
      const { byId } = await import('../campus/src/stations.js')
      const { x, y } = byId.bridge
      assert.equal(await page.locator('body').getAttribute('data-view'), 'bridge')
      assert.deepEqual(position.split(',').slice(0, 2), [x.toFixed(3), y.toFixed(3)])
    } else {
      assert.match(position, /^-6\.700,58\.800,/)
    }
    assert.deepEqual(errors, [])
  } finally {
    release()
    await page.close()
  }
}

try {
  await compare('desktop', 1440, 900, 2, false)
  await compare('phone', 390, 844, 3, true)
  await slowMaps()
} finally {
  writeFileSync(prefix + 'results.json', JSON.stringify(report, null, 2))
  await run.close()
}
