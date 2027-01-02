// Exercise the shipped controls, not a debug rendering path.
import { highlights, materialComparison } from '../tools/comparison.mjs'
import assert from 'node:assert/strict'
import { writeFileSync } from 'node:fs'
import { open, output, engine, watch, checkpoint } from './setup.mjs'

const run = await open()
const prefix = output + engine + '-material-'
const atlases = (requests) => requests.filter((name) => /^finish(?:-lite)?\.webp$/.test(name))
const expectMode = (page, mode) => page.waitForFunction((m) => document.body.dataset.finish === m, mode)
const camera = (page) => page.locator('#tour').evaluate((c) => [c.dataset.position, c.width, c.height])
async function ready(page, id, options = 'hd=1') {
  await page.goto(run.url + '?view=' + id + '&' + options)
  await checkpoint(page)
  await page.waitForSelector('#loading', { state: 'hidden' })
}

async function desktop() {
  const page = await run.browser.newPage({
    viewport: { width: 1280, height: 720 },
    deviceScaleFactor: 1.5,
    reducedMotion: 'reduce',
  })
  page.setDefaultTimeout(18000)
  const { errors, requests } = watch(page)
  const press = (key) => page.keyboard.press(key)
  for (const id of [...highlights.map(([id]) => id), 'spring', 'library', 'pavilion']) {
    const start = requests.length
    await ready(page, id)
    await expectMode(page, 'enhanced')
    await page.waitForFunction(() =>
      performance.getEntriesByType('resource').some((r) => r.name.endsWith('field-hd.webp')),
    )
    await page.waitForTimeout(1050)
    assert.deepEqual(atlases(requests.slice(start)), ['finish.webp'])
    const pose = await camera(page)
    const button = await page.locator('#quality').boundingBox()
    assert.deepEqual(pose.slice(1), [1920, 1080])
    await page.locator('#finish').click()
    await expectMode(page, 'original')
    assert.equal(await page.getAttribute('#finish', 'aria-pressed'), 'false')
    await press('h')
    await page.addStyleTag({ content: '#restore{visibility:hidden}' })
    let reference
    for (const mode of ['original', 'enhanced', 'original']) {
      if (reference) await press('b')
      await expectMode(page, mode)
      await page.waitForTimeout(260)
      assert.deepEqual(await camera(page), pose)
      assert.equal(await page.getAttribute('body', 'data-quality'), 'hd')
      const image = await page.screenshot()
      if (reference) {
        assert.equal(image.equals(reference), mode === 'original', id + ' unexpected difference in ' + mode)
      } else reference = image
      writeFileSync(prefix + id + '-' + mode + '.png', image)
    }
    await press('h')
    await press('g')
    await expectMode(page, 'off')
    assert.ok(await page.isHidden('#finish'))
    assert.ok(await page.isVisible('#quality'))
    assert.deepEqual(await page.locator('#quality').boundingBox(), button)
    assert.equal(await page.getAttribute('body', 'data-quality'), 'standard')
    await page.locator('#quality').click()
    await expectMode(page, 'original')
    await press('b')
    await expectMode(page, 'enhanced')
    assert.deepEqual(await camera(page), pose)
    console.log(engine, id, 'same camera, HD pixels and reversible materials', pose)
  }
  await press('v')
  await expectMode(page, 'off')
  assert.ok(await page.isHidden('#finish'))
  assert.deepEqual(errors, [])
  await page.close()
}

async function touch() {
  const page = await run.browser.newPage({
    viewport: { width: 390, height: 844 },
    hasTouch: true,
    isMobile: true,
    deviceScaleFactor: 3,
    reducedMotion: 'reduce',
  })
  const { errors, requests } = watch(page)
  await ready(page, 'classyard', 'hd=0')
  await expectMode(page, 'off')
  assert.deepEqual(atlases(requests), [])
  await page.tap('#quality')
  await expectMode(page, 'enhanced')
  assert.deepEqual(atlases(requests), ['finish-lite.webp'])
  for (const [width, height] of [
    [390, 844],
    [320, 568],
    [375, 812],
    [561, 640],
    [667, 375],
    [844, 390],
    [1024, 768],
  ]) {
    await page.setViewportSize({ width, height })
    await page.waitForTimeout(220)
    const problems = await page.evaluate(() => {
      const button = document.querySelector('#finish')
      const b = button.getBoundingClientRect()
      const bad = []
      if (
        b.left < 0 ||
        b.right > innerWidth ||
        b.top < 0 ||
        b.bottom > innerHeight ||
        document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2) !== button
      )
        bad.push('tap')
      for (const id of ['quality', 'help', 'modes', 'map', 'tools', 'location', 'views']) {
        const a = document.getElementById(id).getBoundingClientRect()
        if (b.x < a.right && a.x < b.right && b.y < a.bottom && a.y < b.bottom) bad.push(id)
      }
      return bad
    })
    assert.deepEqual(problems, [], width + 'px controls overlap ' + problems)
    if (width === 390 || width === 667) await page.screenshot({ path: prefix + width + '.png', scale: 'css' })
  }
  await page.tap('#finish')
  await expectMode(page, 'original')
  await page.tap('#finish')
  await expectMode(page, 'enhanced')
  assert.deepEqual(atlases(requests), ['finish-lite.webp'])
  assert.deepEqual(errors, [])
  await page.close()
  console.log(engine, 'touch controls and standard to HD loading OK')
}

async function bitmapFallback() {
  const page = await run.browser.newPage({ viewport: { width: 1152, height: 720 }, reducedMotion: 'reduce' })
  const { errors, requests } = watch(page)
  async function lounge() {
    const start = requests.length
    await ready(page, 'lounge')
    await expectMode(page, 'enhanced')
    await page.waitForFunction(() =>
      performance.getEntriesByType('resource').some((r) => r.name.endsWith('field-hd.webp')),
    )
    await page.keyboard.press('h')
    await page.addStyleTag({ content: '#restore{visibility:hidden}' })
    await page.waitForTimeout(500)
    assert.deepEqual(atlases(requests.slice(start)), ['finish.webp'])
    return page.screenshot()
  }
  const normal = await lounge()
  await page.addInitScript(() => {
    window.createImageBitmap = async () => {
      window.bitmapFailed = true
      throw new DOMException('Unsupported image format', 'InvalidStateError')
    }
  })
  const fallback = await lounge()
  assert.ok(await page.evaluate(() => window.bitmapFailed))
  assert.ok(fallback.equals(normal), 'fallback changed atlas orientation or colour')
  assert.deepEqual(errors, [])
  await page.close()
  console.log(engine, 'same material pixels after bitmap decode fallback')
}

async function fallback() {
  const page = await run.browser.newPage({ reducedMotion: 'reduce' })
  const { errors, requests } = watch(page)
  for (const id of ['spring', 'library']) {
    await ready(page, id, 'hd=0')
    await expectMode(page, 'off')
  }
  await ready(page, 'arcade', 'hd=1&materials=0')
  await expectMode(page, 'original')
  assert.deepEqual(atlases(requests), [])
  assert.deepEqual(errors, [])
  let aborted = 0
  await page.route('**/finish.webp', (route) => {
    aborted++
    return route.abort()
  })
  await page.click('#finish')
  await expectMode(page, 'unavailable')
  assert.equal(aborted, 1)
  assert.ok(await page.isDisabled('#finish'))
  assert.equal(await page.textContent('#finish'), '原版材质')
  await page.click('#quality')
  await expectMode(page, 'off')
  assert.equal(await page.getAttribute('body', 'data-quality'), 'standard')
  assert.deepEqual(
    errors.filter((m) => !/load resource|network|aborted|failed/i.test(m)),
    [],
  )
  await page.close()
  console.log(engine, 'standard mode, opt-out and download fallback OK')
}

try {
  await desktop()
  if (engine === 'chromium') materialComparison()
  if (!process.argv.includes('--compare')) {
    await touch()
    await bitmapFallback()
    await fallback()
  }
} finally {
  await run.close()
}
