import { launch } from './browser.mjs'
const { page, browser, network, open, shot } = await launch(1430, 913)
try {
  await open()
  await shot('initial', 500)
  await page.click('[data-mode=compare]')
  await shot('pair', 400)
  await page.click('[data-mode=map]')
  await shot('map', 250)
  await page.click('.pin[data-place=track]')
  await shot('track', 100)
  await page.click('[data-mode=orbit]')
  await page.waitForSelector('#gl canvas', { timeout: 35000 })
  await shot('viewer', 1100)
  const size = await page.evaluate(() => [
    innerWidth,
    innerHeight,
    document.querySelector('canvas').width,
    document.querySelector('canvas').height,
  ])
  console.log('Desktop render', size)
  await page.click('[data-mode=compare]')
  await page.click('#actions button')
  await shot('jump', 1300)
  await page.selectOption('#take', '138')
  await page.locator('#time').evaluate((el) => {
    el.value = 37.654
    el.dispatchEvent(new Event('input'))
  })
  await shot('jump2', 610)
  await page.click('#closeFlight')
  await page.click('#district')
  await page.locator('.placecard').first().click()
  await shot('context', 1500)
  await page.click('#district')
  await page.click('[data-mode=album]')
  await page.setViewportSize({ width: 390, height: 844 })
  await shot('small', 470)
  await page.click('[data-mode=map]')
  await shot('smallmap')
  await page.click('[data-mode=compare]')
  await shot('smallpair')
  await page.click('[data-mode=orbit]')
  await shot('small3d', 770)
  console.log('External requests', network)
} finally {
  await browser.close()
}
