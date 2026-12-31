// Fetch failures below are deliberate. Check the visitor-visible result and
// exercise retries, including canceling an in-flight indoor transition.
import assert from 'node:assert/strict'
import { engine, open, checkpoint } from './setup.mjs'
const run = await open()
try {
  const page = await run.browser.newPage({ viewport: { width: 1100, height: 760 }, reducedMotion: 'reduce' })
  const errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  const fail = (route) => route.fulfill({ status: 503, body: '' })
  const once = { times: 1 }
  async function hold(pattern) {
    let release
    const barrier = new Promise((resolve) => {
      release = resolve
    })
    await page.route(
      pattern,
      async (route) => {
        await barrier
        await route.continue()
      },
      once,
    )
    const started = page.waitForRequest(pattern)
    return async (leave) => {
      const active = await started
      const canceled = page.waitForEvent('requestfailed', (request) => request === active)
      await leave()
      release()
      await canceled
    }
  }
  await page.route('**/core.glb', fail, once)
  await page.goto(run.url)
  await page.waitForSelector('#retry')
  assert.match(await page.textContent('#loadText'), /加载失败/)
  await page.click('#retry')
  await checkpoint(page)
  const wait = (view, mode = 'walk') =>
    page.waitForFunction(
      ([key, expected]) => {
        const d = document.body.dataset
        return d.view === key && d.mode === expected
      },
      [view, mode],
    )
  const shot = () => page.locator('#tour').getAttribute('data-position')
  const start = await shot()
  await page.route('**/room-teaching.glb', fail, once)
  await page.keyboard.press('5')
  await page.waitForFunction(() => document.querySelector('#toast').textContent.includes('保留原视角'))
  await wait('spring')
  assert.equal(await shot(), start)
  await page.keyboard.press('5')
  await wait('classroom')
  await checkpoint(page)
  const room = await shot()
  async function visitRoom(id) {
    await page.click('#all')
    await page.click('#roomTab')
    await page.click('#places [data-view=' + id + ']')
  }
  // A failed floor download keeps the current room and its collision grid.
  await page.route('**/walk-dining.json', fail, once)
  await visitRoom('dining')
  await page.waitForFunction(() => document.querySelector('#toast').textContent.includes('保留原视角'))
  await wait('classroom')
  assert.equal(await shot(), room)
  await visitRoom('dining')
  await wait('dining')
  await checkpoint(page)
  // A slow model must not take over the screen after the user goes home.
  const pendingRoom = await hold('**/room-concert.glb')
  await visitRoom('hall')
  await pendingRoom(() => page.keyboard.press('Home'))
  await wait('spring')
  await checkpoint(page)
  assert.equal(await shot(), start)
  await visitRoom('hall')
  await wait('hall')
  await checkpoint(page)
  // Failed indoor deep links should leave a working, retryable entrance.
  await page.route('**/room-academy.glb', fail, once)
  await page.goto(run.url + '?view=foyer')
  await checkpoint(page)
  await wait('spring')
  await visitRoom('foyer')
  await wait('foyer')
  await checkpoint(page)
  // Exterior relief is optional. An indoor start should not fetch it.
  // Even if both maps fail outdoors, navigation and other textures work.
  const relief = /\/(bark|grass)-hd\.webp$/
  const requested = []
  await page.route(relief, (route) => {
    requested.push(route.request().url().split('/').at(-1))
    return fail(route)
  })
  const lit = page.waitForResponse('**/field-hd.webp')
  await page.goto(run.url + '?view=classroom&hd=1')
  await wait('classroom')
  await lit
  assert.deepEqual(requested, [])
  const failed = ['bark', 'grass'].map((key) => page.waitForResponse('**/' + key + '-hd.webp'))
  await page.keyboard.press('1')
  await wait('spring')
  for (const r of await Promise.all(failed)) assert.equal(r.status(), 503)
  await page.keyboard.press('2')
  await wait('bridge')
  await checkpoint(page)
  assert.deepEqual(requested.sort(), ['bark-hd.webp', 'grass-hd.webp'])
  // A missing decal must not prevent climbing, or persist across a new visit.
  await page.route('**/ink-panel.webp', fail, once)
  const panel = page.waitForResponse('**/ink-panel.webp')
  await visitRoom('tower')
  await wait('tower')
  assert.equal((await panel).status(), 503)
  await checkpoint(page)
  const tower = await shot()
  await page.keyboard.down('w')
  await page.waitForFunction((start) => document.querySelector('#tour').dataset.position !== start, tower)
  await page.keyboard.up('w')
  await page.keyboard.press('1')
  await wait('spring')
  const recovered = page.waitForResponse('**/ink-panel.webp')
  await visitRoom('tower')
  await wait('tower')
  assert.equal((await recovered).status(), 200)
  await checkpoint(page)
  await page.addInitScript(() => {
    Object.defineProperty(navigator, 'connection', { value: { saveData: true } })
  })
  await page.goto(run.url + '?hd=1')
  await checkpoint(page)
  await page.waitForTimeout(1000)
  const saved = await page.evaluate(() => performance.getEntriesByType('resource').map((r) => r.name))
  assert.ok(saved.some((url) => url.endsWith('/field.webp')))
  assert.ok(!saved.some((url) => url.endsWith('/glass.webp')))
  assert.ok(!saved.some((url) => url.endsWith('-hd.webp')))
  const towerRequests = []
  page.on('request', (r) => towerRequests.push(r.url().split('/').at(-1)))
  await visitRoom('tower')
  await wait('tower')
  await checkpoint(page)
  assert.ok(towerRequests.includes('room-tower.glb'))
  assert.ok(!towerRequests.some((k) => k.startsWith('ink')))
  assert.deepEqual(errors, [])
  console.log(engine, 'startup retry, room recovery, floor retry, aborts, texture fallback and saveData OK')
} finally {
  await run.close()
}
