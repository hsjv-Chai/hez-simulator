import assert from 'node:assert/strict'
import { readFileSync, writeFileSync } from 'node:fs'
import { launch, out } from './launch.mjs'
import { walkable } from '../src/navigation.js'
import views from '../src/views.json' with { type: 'json' }

const engine = process.argv.includes('--webkit') ? 'webkit' : 'chromium'
const run = await launch(engine)
const logs = []
async function test(name, opt) {
  const context = await run.browser.newContext({ reducedMotion: 'reduce', acceptDownloads: true, ...opt })
  const page = await context.newPage()
  page.setDefaultTimeout(8500)
  const errors = [],
    traffic = []
  const shot = async (s, wait = 260) => {
    await page.waitForTimeout(wait)
    await page.screenshot({ path: out + engine + '-' + name + '-' + s + '.jpg', quality: 95, scale: 'css' })
  }
  const pos = async () => page.locator('#tour').evaluate((c) => c.dataset.position.split(',').map(Number))
  const coords = async () => (await pos()).slice(0, 2)
  const panoTiles = () => traffic.filter((u) => /\/\d-\d\.webp$/.test(u))
  const getBounds = async (selector) => page.locator(selector).boundingBox()
  const press = async (code, ms) => {
    await page.keyboard.down(code)
    await page.waitForTimeout(ms)
    await page.keyboard.up(code)
  }
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text())
  })
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('response', (r) => {
    if (r.url().startsWith('http')) traffic.push(r.url())
    if (r.status() >= 400) errors.push(r.url() + ' ' + r.status())
  })
  page.on('requestfailed', (r) => {
    if (!r.failure()?.errorText.includes('ABORTED')) errors.push('failed ' + r.url())
  })
  await page.addInitScript(() => {
    window.positions = []
    addEventListener('DOMContentLoaded', () => {
      const canvas = document.querySelector('#tour')
      const obs = new MutationObserver(() => {
        if (canvas.dataset.position) window.positions.push(canvas.dataset.position.split(',').map(Number))
      })
      obs.observe(canvas, { attributes: true, attributeFilter: ['data-position'] })
    })
  })
  try {
    // The published entry point must not accept arbitrary external positions.
    await page.goto(run.url + '?x=40&y=190&scene=31#flight')
    await page.locator('body[data-ready]').waitFor({ timeout: 22500 })
    await shot('entry', 1130)
    assert.equal(panoTiles().length, 0)
    assert.deepEqual(await coords(), [views[0].x, views[0].y])
    assert.equal(
      await page.getByRole('button', { name: '自由漫游', exact: true }).getAttribute('aria-pressed'),
      'true',
    )
    const buttons = await page.locator('main button:visible').evaluateAll((items) =>
      items.map((b) => {
        const r = b.getBoundingClientRect()
        return [
          b.id || b.innerText,
          r.left,
          r.top,
          r.right,
          r.bottom,
          b.contains(document.elementFromPoint(r.x + r.width * 0.5, r.y + r.height * 0.5)),
        ]
      }),
    )
    for (const [label, l, t, r, b, top] of buttons) {
      assert.ok(
        l >= -0.1 && t >= -0.1 && r <= opt.viewport.width + 0.1 && b <= opt.viewport.height + 0.1 && top,
        'inaccessible control ' + label,
      )
    }
    if (opt.hasTouch) {
      if (engine === 'chromium') {
        const cdp = await context.newCDPSession(page)
        const stick = await getBounds('#stick')
        const x = stick.x + stick.width / 2,
          y = stick.y + stick.height / 2
        const send = (type, points) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: points })
        await send('touchStart', [{ x, y, id: 1 }])
        await send('touchMove', [{ x: x + 33, y: y - 13, id: 1 }])
        await page.waitForTimeout(480)
        await send('touchEnd', [])
        assert.notDeepEqual(await coords(), [views[0].x, views[0].y])
        const a = (await pos())[2]
        await send('touchStart', [{ x: 220, y: 395, id: 2 }])
        await send('touchMove', [{ x: 106, y: 383, id: 2 }])
        await send('touchEnd', [])
        await page.waitForTimeout(200)
        assert.notEqual((await pos())[2], a)
        await send('touchStart', [
          { x: 167, y: 371, id: 1 },
          { x: 215, y: 371, id: 2 },
        ])
        await send('touchMove', [
          { x: 132, y: 371, id: 1 },
          { x: 240, y: 371, id: 2 },
        ])
        await send('touchEnd', [])
        await shot('pinch')
      }
    } else {
      const after = await pos()
      await page.mouse.move(550, 365)
      await page.mouse.down()
      await page.mouse.move(705, 435, { steps: 12 })
      await page.mouse.up()
      await page.waitForTimeout(100)
      assert.notEqual((await pos())[2], after[2])
      await page.mouse.wheel(0, -120)
      await page.locator('#in').click()
      await page.locator('#out').click()
      await page.keyboard.press('Home')
      // W points into the pool at the initial pose. Hold it against the corner.
      await page.keyboard.down('Shift')
      await press('w', 1850)
      await page.keyboard.up('Shift')
      const [x, y] = await pos()
      assert.ok(walkable(x, y) && Math.hypot(x - 12.9, y - 36.15) > 0.1, 'collision test')
      await page.keyboard.press('2')
      await page.keyboard.down('Shift')
      await press('w', 1900)
      await page.keyboard.up('Shift')
      const gate = await coords()
      assert.ok(gate[1] >= 19.42 && gate[1] < 20.4, 'gate boundary: ' + gate)
      await shot('boundary')
      await page.keyboard.press('5')
      // Wait until the gym camera is actually displayed. The station change
      // itself must not count as walking in response to the following click.
      await page.waitForFunction(({ x, y }) => {
        const [east, north] = document.querySelector('#tour').dataset.position.split(',').map(Number)
        return x === east && y === north
      }, views[4])
      const start = await coords()
      // Steps are beyond the route boundary. The paving below them is open.
      await page.mouse.click(opt.viewport.width * 0.51, opt.viewport.height * 0.785)
      await page.waitForFunction(() => document.getElementById('toast').textContent.includes('无法到达'))
      assert.deepEqual(await coords(), start, 'clicking the gym steps should not move the visitor')
      await page.mouse.click(opt.viewport.width * 0.51, opt.viewport.height * 0.85)
      await page.waitForFunction(
        (x) => Number(document.querySelector('#tour').dataset.position.split(',')[0]) > x + 1,
        start[0],
      )
      assert.ok(walkable(...(await coords())), 'click to move on the plaza paving')
      await page.keyboard.press('Escape')
      await page.keyboard.press('h')
      await page.locator('#restore').waitFor()
      await page.keyboard.press('h')
      await page.keyboard.press('p')
      await page.locator('#performance').waitFor()
      await page.waitForFunction(() => document.querySelector('#performance').innerText.includes('MB'))
      await page.keyboard.press('p')
      // Install the download handler before initiating the PNG export.
      const [download] = await Promise.all([page.waitForEvent('download'), page.locator('#photo').click()])
      const path = out + engine + '-capture.png'
      await download.saveAs(path)
      const png = readFileSync(path)
      assert.ok(png.subarray(1, 4).equals(Buffer.from('PNG')))
      assert.equal(png.readUInt32BE(16), opt.viewport.width)
      assert.equal(png.readUInt32BE(20), opt.viewport.height)
      assert.ok(png.length > 150000, 'unexpectedly small canvas capture')
    }
    await page.locator('#reset').click()
    await page.locator('#help').click()
    await shot('help')
    await page.locator('#manual form button').click()
    await page.locator('#map').click()
    await shot('map')
    const checkPins = async () => {
      const labels = await page.locator('#plan button').evaluateAll((items) =>
        items.map((b) => {
          const { left, top, right, bottom } = b.getBoundingClientRect()
          return { left, top, right, bottom, text: b.textContent }
        }),
      )
      const plan = await getBounds('#plan')
      for (const [i, b] of labels.entries()) {
        assert.ok(
          b.left >= plan.x &&
            b.right <= plan.x + plan.width &&
            b.top >= plan.y &&
            b.bottom <= plan.y + plan.height,
          'clipped map label ' + b.text,
        )
        for (const a of labels.slice(0, i)) {
          assert.ok(
            a.right <= b.left || b.right <= a.left || a.top >= b.bottom || b.top >= a.bottom,
            'overlapping labels ' + b.text + ', ' + a.text,
          )
        }
      }
    }
    await checkPins()
    if (opt.hasTouch) {
      await page.setViewportSize({ width: 320, height: 650 })
      await checkPins()
      await page.setViewportSize(opt.viewport)
    }
    const r = await getBounds('#large')
    const from = await coords()
    await page.mouse.click(r.x + 6, r.y + 6)
    assert.ok(await page.locator('#atlas').isVisible())
    assert.deepEqual(await coords(), from)
    // A stone floor point below the pool; the graph must navigate around it.
    const q = { x: r.x + r.width * (0.5 + (-8 - 2.4) / 112), y: r.y + r.height * (0.5 - (29 - 44) / 70) }
    await page.mouse.click(q.x, q.y)
    await page.locator('#atlas').waitFor({ state: 'hidden' })
    await page.waitForTimeout(390)
    assert.notDeepEqual(await coords(), from)
    await page.keyboard.press('Escape')
    for (const [i, v] of views.entries()) {
      await page.locator('#views .spot').nth(i).click()
      await shot('walk-' + v.id, 395)
      assert.deepEqual(await coords(), [v.x, v.y])
    }
    await page.locator('#views .spot').first().click()
    await page.locator('#pan').click()
    await page.locator('[data-mode=panorama]').waitFor()
    await shot('pano-spring', 890)
    let count = panoTiles().length
    assert.ok(count > 0 && count < 32, 'unexpected initial tile count: ' + count)
    assert.ok(panoTiles().every((u) => u.includes('/spring/')))
    for (const [i, v] of views.entries()) {
      if (!i) continue
      await page.locator('#views .spot').nth(i).click()
      await page.locator('[data-mode=panorama]').waitFor()
      await shot('pano-' + v.id, 620)
      assert.ok(panoTiles().some((u) => u.includes('/' + v.id + '/')))
      assert.deepEqual(await coords(), [v.x, v.y])
    }
    const before = await pos()
    await page.locator('#walk').click()
    await page.waitForTimeout(220)
    assert.deepEqual(await pos(), before, 'preserve panorama pose')
    await page.locator('#reset').click()
    // Switching before a tile or preview finishes must never restore stale poses.
    await page.evaluate(() => {
      const click = (id) => document.getElementById(id).click()
      click('pan')
      for (const index of [3, 1, 2]) document.querySelectorAll('.spot')[index].click()
      click('walk')
    })
    await page.waitForTimeout(430)
    assert.equal(await page.locator('body').getAttribute('data-mode'), 'walk')
    assert.deepEqual(await coords(), [views[0].x, views[0].y])
    const samples = await page.evaluate(() => window.positions)
    for (const [x, y] of samples) assert.ok(walkable(x, y), 'out of bounds ' + [x, y])
    assert.deepEqual(errors, [])
    assert.ok(traffic.every((u) => u.startsWith(run.url)))
    const stats = { engine, name, mode: 'OK', samples: samples.length, firstPanoramaTiles: count, errors }
    logs.push(stats)
    console.log(stats)
  } catch (e) {
    console.error(engine, name, errors)
    console.error(await page.locator('body').innerText())
    await shot('failure', 0)
    throw e
  } finally {
    await context.close()
  }
}
try {
  await test('desktop', { viewport: { width: 1440, height: 900 } })
  await test('phone', {
    viewport: { width: 390, height: 844 },
    deviceScaleFactor: 2,
    hasTouch: true,
    isMobile: true,
  })
} finally {
  writeFileSync(out + engine + '-browser.json', JSON.stringify(logs, null, 2))
  await run.close()
}
