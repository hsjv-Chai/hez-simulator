// Visual checking of the real-time renderer at each viewpoint.
import assert from 'node:assert/strict'
import { views } from '../src/stations.js'
import { open, engine, output, watch, checkpoint } from './setup.mjs'

const phone = process.argv.includes('--phone')
const poster = process.argv.includes('--poster')
const compare = process.argv.includes('--compare')
const size = phone
  ? { width: 390, height: 844 }
  : poster
    ? { width: 1680, height: 1050 }
    : { width: 1152, height: 720 }
const spots = process.argv.slice(2).filter((k) => !k.startsWith('--'))
const run = await open()
const ctx = await run.browser.newContext({
  viewport: size,
  hasTouch: phone,
  isMobile: phone,
  deviceScaleFactor: phone ? 2 : 1,
  reducedMotion: 'reduce',
})
const page = await ctx.newPage()
const { errors } = watch(page)
const shot = async (id) =>
  page.screenshot({
    path: output + (phone ? 'phone-' : poster ? 'poster-' : '') + engine + '-' + id + '.jpg',
    quality: 93,
    scale: 'css',
  })
// Lazy images arrive independently. Wait for every thumbnail in the visible
// part of the list before capturing the guide, without forcing offscreen loads.
const visibleThumbnails = () =>
  page.locator('#places').evaluate(async (list) => {
    const bounds = list.getBoundingClientRect()
    const images = [...list.querySelectorAll('img:not([hidden])')].filter((image) => {
      const { top, bottom } = image.getBoundingClientRect()
      return bottom > bounds.top && top < bounds.bottom
    })
    if (!images.length) throw Error('No visible guide thumbnails')
    await Promise.all(images.map((image) => image.decode()))
  })
// Compare the actual viewport after streaming settles. Require a visible
// change, unchanged camera/size and a pixel-exact return at every stop.
async function roundTrip(id) {
  const pose = () => page.locator('#tour').evaluate((c) => [c.dataset.position, c.width, c.height])
  const start = await pose()
  const pixels = () => page.screenshot({ scale: 'css' })
  await page.waitForFunction(() =>
    performance.getEntriesByType('resource').some((r) => r.name.endsWith('/field-hd.webp')),
  )
  await page.waitForTimeout(780)
  const enhanced = await pixels()
  for (const mode of ['original', 'enhanced']) {
    await page.keyboard.press('b')
    await page.waitForSelector('body[data-finish="' + mode + '"]')
    await page.waitForTimeout(170)
    assert.deepEqual(await pose(), start, id + ' changed the view')
    assert.equal((await pixels()).equals(enhanced), mode === 'enhanced', id + ' ' + mode)
  }
}
page.setDefaultTimeout(18000)
try {
  await page.goto(process.argv.includes('--live') ? 'http://127.0.0.1:4175/' : run.url)
  await page.locator('body[data-ready]').waitFor()
  await checkpoint(page)
  await shot('entry')
  await page.keyboard.press('m')
  await visibleThumbnails()
  await shot('atlas')
  await page.click('#roomTab')
  await visibleThumbnails()
  await shot('rooms')
  await page.keyboard.press('Escape')
  await page.keyboard.press('v')
  await checkpoint(page)
  await shot('air')
  await page.keyboard.press('v')
  await page.keyboard.press('h')
  await page.addStyleTag({ content: '#restore{visibility:hidden}' })
  for (const v of views) {
    if (process.argv.includes('--guide')) break
    if (spots.length && !spots.includes(v.id)) continue
    await page.keyboard.press('m')
    await page.locator(v.house ? '#roomTab' : '#yardTab').click()
    await page.locator('#places [data-view="' + v.id + '"]').click()
    await page.waitForFunction(
      (id) => document.body.dataset.view === id && document.body.dataset.mode === 'walk',
      v.id,
    )
    await checkpoint(page)
    await page.waitForSelector('body[data-finish="enhanced"]')
    // Some models display a temporary notice about inferred layouts.
    await page.waitForSelector('#toast.show', { state: 'detached' })
    const stream = JSON.parse(await page.locator('#tour').getAttribute('data-stream'))
    assert.equal(stream.failed, 0, v.id)
    if (compare) await roundTrip(v.id)
    await shot(v.id)
    console.log(v.id, JSON.stringify(stream))
  }
} finally {
  if (errors.length) {
    console.log(errors.slice(0, 3))
    process.exitCode = 1
  }
  await run.close()
}
