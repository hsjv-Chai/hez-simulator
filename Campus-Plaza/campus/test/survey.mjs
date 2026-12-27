// Visual checking of the real-time renderer or tiled panoramas at each viewpoint.
import { views } from '../src/stations.js'
import { open, engine, output, watch, checkpoint } from './setup.mjs'

const phone = process.argv.includes('--phone')
const poster = process.argv.includes('--poster')
const photo = process.argv.includes('--photo')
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
    path:
      output +
      (photo ? 'pano-' : '') +
      (phone ? 'phone-' : poster ? 'poster-' : '') +
      engine +
      '-' +
      id +
      '.jpg',
    quality: 93,
    scale: 'css',
  })
page.setDefaultTimeout(18000)
try {
  await page.goto(process.argv.includes('--live') ? 'http://127.0.0.1:4175/' : run.url)
  await page.locator('body[data-ready]').waitFor()
  await checkpoint(page)
  await shot('entry')
  await page.keyboard.press('m')
  await page
    .locator('#places img')
    .first()
    .evaluate((i) => i.decode())
  await shot('atlas')
  await page.click('#roomTab')
  await page
    .locator('#places img')
    .first()
    .evaluate((i) => i.decode())
  await shot('rooms')
  await page.keyboard.press('Escape')
  await page.keyboard.press('v')
  await checkpoint(page)
  await shot('air')
  await page.keyboard.press('v')
  if (photo) {
    await page.click('#pan')
    await page.waitForSelector('body[data-mode="panorama"]')
  }
  await page.keyboard.press('h')
  for (const v of views) {
    if (process.argv.includes('--guide')) break
    if (spots.length && !spots.includes(v.id)) continue
    await page.keyboard.press('m')
    await page.locator(v.house ? '#roomTab' : '#yardTab').click()
    await page.locator('#places [data-view="' + v.id + '"]').click()
    await page.waitForFunction(
      ([id, mode]) => document.body.dataset.view === id && document.body.dataset.mode === mode,
      [v.id, photo ? 'panorama' : 'walk'],
    )
    await checkpoint(page)
    await shot(v.id)
    console.log(v.id, await page.locator('#tour').getAttribute('data-stream'))
  }
} finally {
  if (errors.length) {
    console.log(errors.slice(0, 3))
    process.exitCode = 1
  }
  await run.close()
}
