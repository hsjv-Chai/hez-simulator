import { launch } from './browser.mjs'
const { page, browser, network, open, shot } = await launch(1366, 815)
try {
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await open('校园模型.html', '#orbit/all')
  await page.waitForSelector('#gl canvas', { timeout: 35000 })
  await page.waitForSelector('#wait', { state: 'hidden' })
  const ids = await page.evaluate(() => window.SURVEY.places.map((x) => x[0]))
  for (const [i, k] of ids.entries()) {
    if (process.argv[2] && !process.argv.slice(2).includes(k)) continue
    await page
      .locator('.placecard')
      .nth(i)
      .evaluate((el) => el.click())
    await shot('angle-' + k, 270)
  }
  console.log('Inspected', ids.length, 'locations. External requests', network)
} finally {
  await browser.close()
}
