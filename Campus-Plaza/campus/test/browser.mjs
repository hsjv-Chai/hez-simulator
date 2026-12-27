// Integration tests drive the shipped controls and inspect real network requests.
import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import { PerspectiveCamera, Vector3 } from 'three'
import { byId, insideViews, outsideViews, views } from '../src/stations.js'
import { open, watch, checkpoint, engine, output } from './setup.mjs'

const draft = process.argv.includes('--draft')
const available = views.filter(
  (v) =>
    !draft ||
    v.zone === '校前广场' ||
    existsSync(new URL('../assets/pano/' + v.id + '/7-3.webp', import.meta.url)),
)
const run = await open()
const yard = JSON.parse(readFileSync(new URL('../assets/walk-yard.json', import.meta.url)))

async function viewer(phone = false) {
  const width = phone ? 390 : 1280,
    height = phone ? 844 : 800
  const page = await run.browser.newPage({
    viewport: { width, height },
    deviceScaleFactor: phone ? 3 : 1.5,
    hasTouch: phone,
    isMobile: phone,
    reducedMotion: 'reduce',
  })
  page.setDefaultTimeout(16000)
  const { errors, requests } = watch(page)
  const position = () => page.locator('#tour').evaluate((c) => c.dataset.position.split(',').map(Number))
  const state = (id, mode = 'walk') =>
    page.waitForFunction(
      ({ id, mode }) => {
        const d = document.body.dataset
        return d.ready === 'true' && (!id || d.view === id) && d.mode === mode
      },
      { id, mode },
    )
  const go = async (id, mode = 'walk') => {
    await page.locator('#all').click()
    await page.locator(byId[id].house ? '#roomTab' : '#yardTab').click()
    if (await page.isChecked('#route')) await page.uncheck('#route')
    await page.locator('#places [data-view="' + id + '"]').click()
    await state(id, mode)
  }
  const press = (key) => page.keyboard.press(key)
  const ready = async (query = '', id = 'spring', mode = 'walk') => {
    await page.goto(run.url + query)
    await state(id, mode)
    await page.waitForSelector('#loading', { state: 'hidden' })
  }
  const size = () => page.locator('#tour').evaluate((c) => c.width * c.height)
  const stream = () => page.locator('#tour').evaluate((c) => JSON.parse(c.dataset.stream))
  return { page, requests, errors, position, state, go, press, ready, size, stream }
}
async function desktop() {
  const { page, requests, errors, position, state, go, press, ready, size, stream } = await viewer()
  try {
    await ready()
    await checkpoint(page)
    assert.equal(await page.getAttribute('body', 'data-quality'), 'hd')
    assert.equal(requests.filter((k) => k === 'core.glb').length, 1)
    assert.ok(!requests.some((k) => /^(room-|contact-|[0-7]-[0-3]\.webp|silver\.webp|preview\.webp)/.test(k)))
    assert.equal((await stream()).failed, 0)
    const start = await position()
    const pixels = await size()
    await page.click('#quality')
    await page.waitForSelector('body[data-quality=standard]')
    await page.waitForTimeout(250)
    assert.deepEqual(await position(), start)
    assert.ok((await size()) <= pixels)
    await ready()
    assert.equal(await page.getAttribute('body', 'data-quality'), 'standard')
    await press('g')
    assert.equal(await page.getAttribute('#quality', 'aria-pressed'), 'true')
    await press('p')
    await page.locator('#performance').waitFor()
    await press('p')
    await press('h')
    await page.locator('#restore').click()
    await page.click('#help')
    await page.waitForSelector('#manual[open]')
    await press('Escape')
    // The path to the opposite bank requires a detour around the pool.
    const routers = []
    page.on('worker', (w) => {
      if (/\/tour-[a-f0-9]+\.js$/.test(w.url())) routers.push(w.url())
    })
    await press('m')
    assert.equal(await page.locator('#places button').count(), outsideViews.length)
    await page.check('#route')
    await page.locator('#places [data-view=bridge]').click()
    await page.waitForSelector('#tour.moving')
    await page.waitForTimeout(370)
    await press('Escape')
    await page.waitForSelector('#tour.moving', { state: 'detached' })
    assert.notDeepEqual((await position()).slice(0, 2), start.slice(0, 2))
    assert.equal(routers.length, 0, 'a station pair should not need a path worker')
    // An arbitrary map destination needs a fresh search, even after a
    // precomputed trip. It must still work and respond to cancellation.
    await press('Home')
    await state('spring')
    await press('m')
    await page.check('#route')
    const plan = await page.locator('#large').boundingBox()
    await page.mouse.click(
      plan.x + (((123 - yard.x) / yard.step + 0.5) / yard.w) * plan.width,
      plan.y + (1 - ((111 - yard.y) / yard.step + 0.5) / yard.h) * plan.height,
    )
    await page.waitForSelector('#tour.moving')
    assert.equal(routers.length, 1)
    await press('Escape')
    await press('Home')
    await state('spring')
    await press('v')
    await state('aerial', 'air')
    await page.waitForTimeout(250)
    const camera = new PerspectiveCamera(51, 1280 / 800, 1, 2600)
    camera.rotation.set((-54 * Math.PI) / 180, 0, 0, 'YXZ')
    camera.position
      .set(0, 0, 407)
      .applyQuaternion(camera.quaternion)
      .add(new Vector3(15, 4, -130))
    camera.updateMatrixWorld()
    const q = new Vector3(byId.track.x, 0.1, -byId.track.y).project(camera)
    await page.mouse.click((1 + q.x) * 640, (1 - q.y) * 400)
    await state('track')
    await page.waitForTimeout(120)
    const [x, y] = await position()
    assert.ok(Math.hypot(x - byId.track.x, y - byId.track.y) < 1.1)
    await go('classyard')
    await page.click('#door')
    await state('classroom')
    await page.click('#door')
    await state('classyard')
    console.log(engine, 'quality, map routes, aerial landing and doorway OK')
    // Rapid switches must never leave the model of an old house active.
    await page.evaluate(() => {
      const visit = (id) => {
        document.getElementById('all').click()
        document.getElementById('roomTab').click()
        document.querySelector('#places [data-view=' + id + ']').click()
      }
      visit('dining')
      visit('hall')
      document.querySelector('#views [data-view=bridge]').click()
    })
    await state('bridge')
    await checkpoint(page)
    assert.equal(await page.getAttribute('body', 'data-room'), '')
    for (const v of insideViews) {
      await go(v.id)
      await page.waitForTimeout(180)
      const [x, y, , , eye] = await position()
      assert.ok(Math.hypot(x - v.x, y - v.y) < 1.31 && Math.abs(eye - v.eye) < 0.02, v.id)
      assert.ok(requests.includes('room-' + v.house + '.glb'), v.id)
      assert.ok(requests.includes('walk-' + v.id + '.json'), v.id)
      assert.equal(await page.textContent('#location'), v.name)
      assert.equal(await page.getAttribute('body', 'data-room'), v.id)
      await page.locator('#door').waitFor()
    }
    await checkpoint(page)
    assert.equal((await stream()).failed, 0)
    console.log(engine, 'all interiors and interrupted transitions OK')
    // A still viewpoint must request just the visible tiles.
    await go('spring')
    await page.click('#pan')
    await state('spring', 'panorama')
    await page.waitForTimeout(650)
    const tiles = requests.filter((k) => /^\d-\d\.webp$/.test(k))
    assert.ok(tiles.length > 0 && tiles.length < 32)
    for (const v of available) {
      if (v.id !== 'spring') await go(v.id, 'panorama')
      await page.waitForFunction(
        (id) =>
          performance
            .getEntriesByType('resource')
            .some((e) => e.name.includes('/pano/' + id + '/') && /\d-\d\.webp$/.test(e.name)),
        v.id,
      )
      assert.equal(await page.getAttribute('#pan', 'aria-pressed'), 'true')
    }
    await page.click('#walk')
    await state(available.at(-1).id)
    await checkpoint(page)
    await ready('?mode=panorama&view=classroom&hd=0', 'classroom', 'panorama')
    assert.equal(await page.getAttribute('body', 'data-quality'), 'standard')
    await go('hall', 'panorama')
    await go('classroom', 'panorama')
    const photoOnly = await page.evaluate(() =>
      performance.getEntriesByType('resource').map((r) => r.name.split('/').at(-1)),
    )
    assert.ok(!photoOnly.some((p) => /\.glb$|^walk-|^(sky|grain|leaves|brick|light)\.webp$/.test(p)), photoOnly)
    await page.click('#walk')
    await state('classroom')
    // A panorama-only session may not have a collision grid in memory
    // yet. The first tap on the map must still reject a closed building.
    await ready('?mode=panorama&view=lake', 'lake', 'panorama')
    const pick = async (x, y) => {
      await press('m')
      const box = await page.locator('#large').boundingBox()
      await page.mouse.click(
        box.x + (((x - yard.x) / yard.step + 0.5) / yard.w) * box.width,
        box.y + (1 - ((y - yard.y) / yard.step + 0.5) / yard.h) * box.height,
      )
    }
    await pick(73, 208)
    await page.waitForFunction(() => document.getElementById('toast').textContent.includes('没有可站立'))
    await state('lake', 'panorama')
    assert.ok(
      !(await page.evaluate(() =>
        performance.getEntriesByType('resource').some((r) => r.name.endsWith('.glb')),
      )),
    )
    await pick(123, 111)
    await state('track')
    await checkpoint(page)
    const [east, north] = await position()
    assert.ok(Math.hypot(east - 123, north - 111) < 1.3)
    await ready('?view=lake', 'lake')
    await checkpoint(page)
    const shore = await position()
    assert.equal(shore[4], byId.lake.eye)
    await page.click('#pan')
    await state('lake', 'panorama')
    await checkpoint(page)
    assert.deepEqual(await position(), shore)
    await page.click('#walk')
    await state('lake')
    await checkpoint(page)
    assert.deepEqual(await position(), shore)
    await ready('?view=__proto__')
    await ready('?view=swim')
    await ready('?mode=panorama&view=swim', 'spring', 'panorama')
    await press('v')
    await state('aerial', 'air')
    await press('v')
    await state('spring')
    await ready('?view=poolhouse', 'poolhouse')
    assert.equal(await page.locator('#door').isVisible(), false)
    await page.click('#all')
    await page.click('#roomTab')
    assert.equal(await page.locator('#places [data-view=swim]').count(), 0)
    assert.ok(!requests.some((name) => !name.includes('?') && /swim|aquatic/.test(name)))
    assert.deepEqual(errors, [])
    console.log(engine, available.length, 'tiled panoramas, exit and deep links OK')
  } catch (e) {
    await page.screenshot({ path: output + 'issue-' + engine + '.png' }).catch(() => {})
    console.error('Viewer errors', errors.slice(0, 5))
    throw e
  } finally {
    await page.context().close()
  }
}
async function phone() {
  const { page, press, ready, position, state, errors, stream } = await viewer(true)
  try {
    await ready()
    const original = await position()
    await page.tap('#quality')
    assert.equal(await page.getAttribute('body', 'data-quality'), 'standard')
    await page.tap('#quality')
    await page.tap('#all')
    await page.tap('#roomTab')
    assert.equal(await page.locator('#places button').count(), insideViews.length)
    await page.tap('#places [data-view=classroom]')
    await state('classroom')
    await checkpoint(page)
    const before = await position()
    await page.tap('#air')
    await state('aerial', 'air')
    await page.tap('#walk')
    await state('classroom')
    await checkpoint(page)
    assert.deepEqual(await position(), before)
    await page.tap('#door')
    await state('classyard')
    await press('Home')
    await state('spring')
    const box = await page.locator('#stick').boundingBox()
    const x = box.x + box.width * 0.5,
      y = box.y + box.height * 0.5
    await page.mouse.move(x, y)
    await page.mouse.down()
    await page.mouse.move(x, y - 32)
    await page.waitForTimeout(420)
    await page.mouse.up()
    assert.notDeepEqual((await position()).slice(0, 2), original.slice(0, 2))
    for (const [width, height] of [
      [320, 620],
      [768, 1024],
      [852, 393],
      [390, 844],
    ]) {
      await page.setViewportSize({ width, height })
      await page.waitForTimeout(90)
      const boxes = await page.evaluate(() =>
        ['#quality', '#air', '#all', '#map', '#help'].map((s) => {
          const r = document.querySelector(s).getBoundingClientRect()
          return [r.x, r.y, r.right, r.bottom, r.width]
        }),
      )
      assert.ok(
        boxes.every(
          ([x, y, right, bottom, w]) => x >= 0 && y >= 0 && right <= width && bottom <= height && w >= 16,
        ),
        JSON.stringify({ width, boxes }),
      )
      await page.tap('#map')
      for (const tab of ['#roomTab', '#yardTab']) {
        await page.tap(tab)
        const fit = await page.locator('#plan').evaluate((node) => {
          const area = node.getBoundingClientRect()
          const markers = Array.from(node.querySelectorAll('button'), (el) => el.getBoundingClientRect())
          return markers.every(
            (m, i) =>
              m.left >= area.left &&
              m.top >= area.top &&
              m.right <= area.right &&
              m.bottom <= area.bottom &&
              markers.slice(0, i).every((b) => Math.hypot(m.left - b.left, m.top - b.top) >= m.width),
          )
        })
        assert.ok(fit, 'overlapping markers on ' + tab + ' at ' + width + ' × ' + height)
      }
      await press('Escape')
    }
    await checkpoint(page)
    assert.equal((await stream()).failed, 0)
    assert.deepEqual(errors, [])
    console.log(engine, 'mobile controls, interior return, portrait and landscape OK')
  } finally {
    await page.context().close()
  }
}

try {
  await desktop()
  await phone()
} finally {
  await run.close()
}
