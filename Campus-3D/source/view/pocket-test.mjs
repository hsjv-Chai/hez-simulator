import { launch, dir } from './browser.mjs'
import { strict as assert } from 'node:assert'
import { copyFileSync, writeFileSync, readFileSync, mkdtempSync } from 'node:fs'
import { join } from 'node:path'
const engine = process.env.ENGINE || 'chromium'
const calibration = JSON.parse(readFileSync('reference/calibration.json'))
const { browser, page, errors, network, open, shot } = await launch(1430, 913)
const target = join(mkdtempSync(join(dir, 'offline-')), 'solo.html')
copyFileSync('滨江校区·独立沙盘.html', target)
const result = {
  engine,
  version: browser.version(),
  file: 'standalone',
  network,
  errors,
  frames: [],
  screenTests: [],
}
page.setDefaultTimeout(20000)
const at = (id) => page.locator('#' + id)
const click = (id) => at(id).click()
const shotOf = async (key) => shot('pocket-' + engine + '-' + key, 350)
const wait = () =>
  page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r()))))
const select = async (id) => {
  const idx = await page.evaluate((id) => window.SURVEY.places.findIndex((p) => p[0] === id), id)
  await at('place').selectOption(String(idx))
  await wait()
}
async function trial(id, x, y, z) {
  // Independent perspective projection at 89 degrees, after clicking "俯视".
  const [, , , cx, cy, cz, d] = await page.evaluate((id) => window.SURVEY.places.find((p) => p[0] === id), id)
  const b = await at('scene').boundingBox()
  const focal = (b.height * 0.5) / Math.max(0.323, (0.488 * b.height) / b.width)
  const a = (89 * Math.PI) / 180
  const depth = d + (cz - z) * Math.sin(a) + (y - cy) * Math.cos(a)
  const u = ((x - cx) / depth) * focal
  const v = (((z - cz) * Math.cos(a) + (y - cy) * Math.sin(a)) / depth) * focal
  return [b.x + b.width / 2 + u, b.y + b.height / 2 - v]
}
async function pair(id, a, b) {
  await select(id)
  await click('plan')
  if ((await at('ruler').getAttribute('aria-pressed')) !== 'true') await click('ruler')
  await wait()
  const clickA = await trial(id, ...a),
    clickB = await trial(id, ...b)
  await page.mouse.click(...clickA)
  assert.match(await at('values').textContent(), /起点/)
  await page.mouse.click(...clickB)
  await wait()
  const raw = await at('values').textContent()
  console.log(id, raw)
  const read = raw.match(/\d+\.\d+/g)?.map(Number)
  assert.equal(read?.length, 3, raw)
  const [plan, height, direct] = read
  assert.ok(Math.abs(Math.hypot(plan, height) - direct) < 0.2)
  assert.ok((await at('wire').getAttribute('d')).includes(' L'))
  await shotOf(id)
  return { plan, height, direct }
}
try {
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await open(target)
  await page.waitForFunction(() => document.querySelector('#wait').hidden, null, { timeout: 60000 })
  assert.equal(await page.locator('canvas').count(), 1)
  assert.equal(await page.locator('#place option').count(), 24)
  assert.equal(await page.locator('img,[src],link[rel=stylesheet]').count(), 0)
  assert.equal(
    await page.evaluate(() => window.SURVEY.flights.map((f) => f.points.length).reduce((a, b) => a + b, 0)),
    436,
  )
  await shotOf('first')
  await click('next')
  assert.equal(await at('title').textContent(), '南门')
  await click('previous')
  assert.equal(await at('title').textContent(), '校园全貌')
  await click('plant')
  await click('sun')
  const { x, y, radius: r } = calibration.track
  result.track = await pair('track', [x - r, y, 0.145], [x + r, y, 0.145])
  result.expectedDiameter = +(2 * r * calibration.units_to_m).toFixed(3)
  assert.ok(Math.abs(result.expectedDiameter - result.track.plan) < 0.5)
  assert.ok(result.track.height < 0.3)
  await click('redo')
  assert.equal(await at('wire').getAttribute('d'), '')
  result.tower = await pair('academy', [131.8, 222.1, 47.81], [131.8, 196, 0.1])
  assert.ok(result.tower.height > 47 && result.tower.height < 54)
  await click('ruler')
  await click('plant')
  await click('sun')
  await click('home')
  await click('north')
  await click('plus')
  await click('minus')
  await click('city')
  await page.waitForFunction(() => !document.querySelector('#city').disabled)
  assert.equal(await at('city').getAttribute('aria-pressed'), 'true')
  await shotOf('district')
  await click('movie')
  for (const id of [124, 130, 134, 138]) {
    await at('route').selectOption(String(id))
    await at('seek').evaluate((el) => {
      el.value = 12.59
      el.dispatchEvent(new Event('input'))
    })
    await wait()
    result.frames.push([id, await at('total').textContent(), await at('elapsed').textContent()])
    assert.equal(result.frames.at(-1)[2], '0:12')
    if (id === 134) await shotOf('flight')
  }
  await click('play')
  await page.waitForFunction(() => document.querySelector('#play').title === '暂停')
  await click('play')
  await page.waitForFunction(() => document.querySelector('#play').title === '播放')
  await click('orbit')
  await click('help')
  await page.keyboard.press('Escape')
  assert.equal(await at('notes').isVisible(), false)
  for (const [width, height] of [
    [1024, 768],
    [768, 1024],
    [568, 320],
    [390, 844],
    [360, 640],
    [320, 568],
  ]) {
    await page.setViewportSize({ width, height })
    await wait()
    const test = await page.evaluate(() => {
      const pos = (id) => document.getElementById(id).getBoundingClientRect()
      const b = ['tools', 'north', 'locator', 'zoom', 'help', 'scale']
      return [
        document.documentElement.scrollWidth <= innerWidth,
        b.every((id) => pos(id).x >= 0 && pos(id).right <= innerWidth + 1),
        pos('tools').right < pos('north').left,
        pos('locator').right < pos('zoom').left,
        pos('locator').top >= pos('scale').bottom || pos('locator').left > pos('scale').right,
        document.querySelector('.wordmark').getBoundingClientRect().right <=
          document.querySelector('nav').getBoundingClientRect().left,
      ]
    })
    result.screenTests.push({ width, height, test })
    if (width <= 390 || width === 568) await shotOf(width)
    assert.ok(test.every(Boolean), JSON.stringify(result.screenTests.at(-1)))
  }
  assert.deepEqual(errors, [])
  assert.deepEqual(network, [])
  writeFileSync('validation/standalone-' + engine + '.json', JSON.stringify(result, null, 2) + '\n')
  console.log('Standalone checks OK', result.engine)
} finally {
  await browser.close()
}
