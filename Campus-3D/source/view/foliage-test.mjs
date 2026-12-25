import { launch } from './browser.mjs'
import { strict as assert } from 'node:assert'
const { browser, page, open, shot, errors, network } = await launch(1250, 824)
try {
  const start = Date.now()
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await open(process.env.MODEL || '滨江校区·独立沙盘.html')
  await page.waitForFunction(() => document.getElementById('wait').hidden, null, { timeout: 60000 })
  console.log('ready(ms)', Date.now() - start)
  const prefix = process.env.VARIANT || 'leaf'
  const capture = (name) => shot(prefix + '-' + name, 290)
  for (const id of ['all', 'splash', 'gym', 'gate', 'lake', 'track']) {
    const n = await page.evaluate((id) => window.SURVEY.places.findIndex((p) => p[0] === id), id)
    await page.locator('#place').selectOption(String(n))
    await capture(id)
  }
  await page.locator('#movie').click()
  await page.locator('#route').selectOption('134')
  await page.waitForTimeout(1300)
  for (const v of [0, 12.59, 40]) {
    await page.locator('#seek').evaluate((el, v) => {
      el.value = v
      el.dispatchEvent(new Event('input'))
    }, v)
    await capture('134-' + Math.round(v))
  }
  await page.locator('#play').click()
  console.log(
    'frame window(ms)',
    await page.evaluate(
      () =>
        new Promise((resolve) => {
          const times = []
          const frame = (t) => {
            times.push(t)
            if (times.length === 31) resolve(Math.round((times.at(-1) - times[0]) / 30))
            else requestAnimationFrame(frame)
          }
          requestAnimationFrame(frame)
        }),
    ),
  )
  assert.deepEqual(errors, [])
  assert.deepEqual(network, [])
} finally {
  await browser.close()
}
