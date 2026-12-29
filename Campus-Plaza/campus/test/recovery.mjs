// Fetch failures below are deliberate. Check the visitor-visible result and
// exercise retries, including leaving an in-flight panorama.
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
  await page.route('**/pano/classroom/preview.webp', fail, once)
  await page.click('#pan')
  await page.waitForFunction(() => document.querySelector('#toast').textContent.includes('返回漫游'))
  await wait('classroom')
  assert.equal(await shot(), room)
  await page.route(/\/pano\/classroom\/[0-7]-[0-3]\.webp$/, fail, once)
  await page.click('#pan')
  await wait('classroom', 'panorama')
  await page.waitForFunction(() => document.querySelector('#toast').textContent.includes('继续显示预览'))
  await page.click('#walk')
  await wait('classroom')
  // Use another preview. WebKit can retain the decoded classroom image
  // across navigation even when request interception disables HTTP caching.
  await page.click('#all')
  await page.click('#places [data-view=gallery]')
  await wait('gallery')
  const pendingPreview = await hold('**/pano/gallery/preview.webp')
  await page.click('#pan')
  await pendingPreview(() => page.keyboard.press('Home'))
  await wait('spring')
  await checkpoint(page)
  assert.equal(await shot(), start)
  await wait('spring')
  // Start with no 3D model. An unreachable next photo and a failed first
  // attempt to load geometry must both leave the original panorama usable.
  const pendingTile = await hold(/\/pano\/hall\/[0-7]-[0-3]\.webp$/)
  await page.goto(run.url + '?mode=panorama&view=hall')
  await wait('hall', 'panorama')
  await checkpoint(page)
  const original = await shot()
  await page.route('**/pano/dining/preview.webp', fail, once)
  await page.click('#all')
  await pendingTile(() => page.click('#places [data-view=dining]'))
  await page.waitForFunction(() => document.querySelector('#toast').textContent.includes('保留原画面'))
  await wait('hall', 'panorama')
  assert.equal(await shot(), original)
  await page.route('**/core.glb', fail, once)
  await page.click('#air')
  await page.waitForFunction(() => document.querySelector('#toast').textContent.includes('校园模型'))
  await wait('hall', 'panorama')
  assert.equal(await shot(), original)
  await page.click('#walk')
  await wait('hall')
  await checkpoint(page)
  await page.route('**/pano/foyer/preview.webp', fail, once)
  await page.goto(run.url + '?mode=panorama&view=foyer')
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
  assert.deepEqual(errors, [])
  console.log(
    engine,
    'startup retry, room recovery, panorama fallback, aborts, texture fallback and saveData OK',
  )
} finally {
  await run.close()
}
