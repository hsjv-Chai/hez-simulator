import { strict as assert } from 'node:assert'
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..')
const work = resolve(root, '.test/leaf-cards/qa')
const cache = resolve(root, 'Campus-LeafCards/.test/browser')
const out = resolve(root, '滨江校区·叶簇优化版')
mkdirSync(work, { recursive: true })
mkdirSync(cache, { recursive: true })
writeFileSync(resolve(cache, 'browser.mjs'), readFileSync(resolve(root, 'Campus-3D/source/view/browser.mjs')))
process.env.CAMPUS_QA = work
const { launch } = await import('../.test/browser/browser.mjs')
const reports = []
for (const engine of ['chromium', 'webkit']) {
  const { browser, open, page, shot, errors, network } = await launch(1440, 900, false, engine)
  const snap = (title) => shot('tree-' + engine + '-' + title, 200)
  page.setDefaultTimeout(9000)
  try {
    await open(resolve(out, '树木对照.html'))
    const checks = []
    async function layout(tab) {
      const r = await page.evaluate(() => {
        const root = document.documentElement
        const over = Array.from(document.querySelectorAll('button,.caption,#settings'))
          .filter((el) => el.clientWidth && el.scrollWidth > el.clientWidth + 2)
          .map((el) => el.textContent)
        return { width: innerWidth, height: innerHeight, overflow: root.scrollWidth - innerWidth, over }
      })
      checks.push({ ...r, tab })
      assert(r.overflow <= 1 && !r.over.length, JSON.stringify(r))
    }
    const change = async (key, n) =>
      page.locator(key).evaluate((el, value) => {
        el.value = value
        el.dispatchEvent(new Event('input'))
      }, n)
    await page.waitForFunction(() => document.querySelector('#after').naturalWidth === 1792)
    await snap('compare')
    const photos = page.locator('#places button')
    assert.equal(await photos.count(), 6)
    await layout('comparison')
    for (let i = 0; i < 6; i++) {
      await photos.nth(i).click()
      await page.waitForFunction(() =>
        ['before', 'after'].every((id) => document.getElementById(id).naturalWidth === 1792),
      )
    }
    await change('#slider', 0)
    assert(await page.locator('#leftLabel').isHidden())
    await change('#slider', 100)
    assert(await page.locator('#rightLabel').isHidden())
    await page.locator('#slider').dblclick({ position: { x: 63, y: 41 } })
    assert.equal(await page.locator('#slider').inputValue(), '50')
    await page.locator('#kit').click()
    await page.waitForSelector('#trees[data-ready=true]', { timeout: 20000 })
    const types = page.locator('#types button')
    assert.equal(await types.count(), 6)
    await layout('templates')
    for (let i = 0; i < 6; i++) {
      await types.nth(i).click()
      assert.equal(await types.nth(i).getAttribute('aria-pressed'), 'true')
      await snap('type-' + i)
    }
    await types.nth(0).click()
    const c = page.locator('canvas')
    const frame = () => c.screenshot({ type: 'jpeg', quality: 88 })
    await page.waitForTimeout(220)
    const rgba = await frame()
    assert(rgba.length > 28000, 'Empty tree preview')
    await change('#azimuth', 122)
    await page.waitForTimeout(170)
    const moved = await frame()
    assert(!moved.equals(rgba), 'Changing sun should change the shading')
    await page.locator('#wire').click()
    await snap('wire')
    const wire = await frame()
    assert(!wire.equals(moved))
    await page.locator('#bare').click()
    await page.locator('#wire').click()
    await snap('branches')
    assert(!(await frame()).equals(wire))
    await page.locator('#reset').click()
    assert.equal(await page.locator('#bare').getAttribute('aria-pressed'), 'false')
    assert.equal(await page.locator('#azimuth').inputValue(), '-42')
    const rect = await c.boundingBox()
    await page.mouse.move(rect.x + rect.width * 0.36, rect.y + rect.height * 0.5)
    await page.mouse.down()
    await page.mouse.move(rect.x + rect.width * 0.64, rect.y + rect.height * 0.6, { steps: 10 })
    await page.mouse.up()
    await page.waitForTimeout(150)
    assert(!(await frame()).equals(rgba), 'Orbit did not move')
    await page.locator('#reset').click()
    for (const [width, height] of [
      [1024, 768],
      [768, 1024],
      [667, 375],
      [390, 844],
      [320, 568],
    ]) {
      await page.setViewportSize({ width, height })
      await page.locator('#kit').click()
      await page.waitForTimeout(200)
      await layout('templates')
      if (width <= 390) await snap('mobile-kit-' + width)
      await page.locator('#pair').click()
      await photos.nth(0).click()
      await layout('comparison')
      if (width <= 390) await snap('mobile-photo-' + width)
    }
    await page.locator('#credit').click()
    await page.locator('dialog button').click()
    assert.deepEqual(errors, [])
    assert.deepEqual(network, [])
    reports.push({ engine, version: browser.version(), checks, errors, network })
    console.log(engine, '6 comparisons, 5 meshes + group, lighting, wire, trunk, orbit, and layouts passed')
  } finally {
    await browser.close()
  }
}
writeFileSync(resolve(out, '验证/树木对照.json'), JSON.stringify(reports, null, 2) + '\n')
