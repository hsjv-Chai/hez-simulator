import assert from 'node:assert/strict'
import { fileURLToPath } from 'node:url'
import { engine, open, checkpoint } from './setup.mjs'

// Replace only the plaza capture. Windows elsewhere must be independent
// of it even when their local map is missing. The actual plaza sculpture
// serves as a positive control for this substitution.
const run = await open()
try {
  const page = await run.browser.newPage({ viewport: { width: 1060, height: 660 }, reducedMotion: 'reduce' })
  const errors = []
  const sky = fileURLToPath(new URL('../assets/sky.webp', import.meta.url))
  page.on('pageerror', (e) => errors.push(e.message))
  const captures = []
  let overviews = 0
  let reference
  page.on('request', (request) => {
    if (request.url().endsWith('/glass.webp')) overviews++
    if (/\/glass-\d+-hd\.webp$/.test(request.url())) captures.push(request.url())
  })
  let substitute, unavailable
  await page.route('**/probe.webp', (route) =>
    substitute ? route.fulfill({ path: sky, contentType: 'image/webp' }) : route.continue(),
  )
  await page.route('**/glass.webp', (route) =>
    unavailable ? route.fulfill({ status: 503, body: '' }) : route.continue(),
  )
  async function view(id, replace, fail = false) {
    substitute = replace
    unavailable = fail
    const loaded = page.waitForResponse('**/glass.webp')
    await page.goto(run.url + '?view=' + id + '&hd=0')
    assert.equal((await loaded).status(), fail ? 503 : 200)
    await checkpoint(page)
    await page.keyboard.press('h')
    await page.waitForTimeout(420)
    return page.screenshot()
  }
  for (const id of ['classyard', 'refectory', 'spring']) {
    const original = await view(id, false)
    if (id === 'classyard') reference = original
    const replaced = await view(id, true)
    assert.equal(original.equals(replaced), id !== 'spring', id + ' plaza reflection')
    if (id !== 'spring') {
      const missing = await view(id, false, true)
      const missingReplaced = await view(id, true, true)
      assert.ok(!original.equals(missing), id + ' did not use the local environment')
      assert.ok(missing.equals(missingReplaced), id + ' fell back to the plaza')
    }
  }
  // Match both compatibility paths against the browser's normal
  // orientation and colour conversion. A decode failure must reuse the
  // compressed bytes instead of requesting the overview a second time.
  await page.addInitScript(() => {
    window.createImageBitmap = location.search.includes('noBitmap')
      ? undefined
      : async () => {
          window.bitmapFailed = true
          throw new DOMException('Unsupported image format', 'InvalidStateError')
        }
  })
  for (const mode of ['rejectBitmap', 'noBitmap']) {
    const seen = overviews
    const legacy = await view('classyard&' + mode + '=1', false)
    assert.equal(overviews, seen + 1)
    assert.ok(legacy.equals(reference), mode + ' changed reflections')
    if (mode === 'rejectBitmap') assert.equal(await page.evaluate(() => window.bitmapFailed), true)
  }
  assert.deepEqual(captures, [])
  assert.deepEqual(errors, [])
  console.log(engine, 'independent glass reflections, sky fallback and plaza control OK')
} finally {
  await run.close()
}
