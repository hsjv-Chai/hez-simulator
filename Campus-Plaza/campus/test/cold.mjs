import { open, output } from './setup.mjs'
import assert from 'node:assert/strict'
import { writeFileSync } from 'node:fs'

const run = await open()
const rows = []
try {
  for (const [name, width, height, mbps, rtt, id = 'spring'] of [
    ['desktop', 1440, 900, 20, 45],
    ['mobile', 390, 844, 20, 45],
    ['slow', 390, 844, 5, 80],
    ['loopback', 1440, 900, 0, 0],
    ['lakeside', 390, 844, 5, 80, 'willow'],
    ['woodwalk', 390, 844, 20, 45, 'woodwalk'],
    ['ibcourt', 1440, 900, 20, 45, 'ibcourt'],
  ]) {
    const context = await run.browser.newContext({
      viewport: { width, height },
      deviceScaleFactor: width < 500 ? 3 : 1,
      hasTouch: width < 500,
      isMobile: width < 500,
    })
    const page = await context.newPage()
    const errors = []
    page.on('pageerror', (e) => errors.push(e.message))
    page.on('console', (m) => {
      if (m.type() === 'error') errors.push(m.text())
    })
    const cdp = await context.newCDPSession(page)
    await cdp.send('Network.enable')
    if (mbps)
      await cdp.send('Network.emulateNetworkConditions', {
        offline: false,
        latency: rtt,
        downloadThroughput: (mbps * 1e6) / 8,
        uploadThroughput: (mbps * 1e6) / 8,
      })
    await page.addInitScript(() => {
      window.blocks = []
      new PerformanceObserver((list) => {
        for (const entry of list.getEntries())
          window.blocks.push([Math.round(entry.startTime), Math.round(entry.duration)])
      }).observe({ type: 'longtask', buffered: true })
    })
    for (const warm of [false, true]) {
      if (warm) await page.reload()
      else await page.goto(run.url + (id === 'spring' ? '' : '?view=' + id))
      await page.waitForSelector('body[data-ready="true"]')
      await page.waitForTimeout(510)
      if (!warm) await page.screenshot({ path: output + 'cold-' + name + '.jpg', scale: 'css', quality: 90 })
      await page.waitForTimeout(1250)
      const perf = await page.evaluate(() => {
        const mark = performance.getEntriesByName('campus-interactive')[0].startTime
        const assets = [
          ...performance.getEntriesByType('navigation'),
          ...performance.getEntriesByType('resource'),
        ].map((e) => ({
          name: e.name.split('/').at(-1),
          start: Math.round(e.startTime),
          end: Math.round(e.responseEnd),
          bytes: e.transferSize,
        }))
        const initial = assets.filter((e) => e.end <= mark)
        const kb = (a) => Math.round(a.reduce((n, e) => n + e.bytes, 0) / 1000)
        return {
          interactive: Math.round(mark),
          firstPaint: Math.round(performance.getEntriesByName('first-contentful-paint')[0]?.startTime),
          initialKB: kb(initial),
          totalKB: kb(assets),
          blocks: window.blocks,
          assets,
        }
      })
      const { assets, ...short } = perf
      assert.equal(await page.getAttribute('body', 'data-mode'), 'walk')
      assert.equal(await page.getAttribute('body', 'data-view'), id)
      assert.ok(assets.some((p) => p.name === 'core.glb'))
      assert.ok(assets.every((p) => !/^\d-\d\.webp$|^room-|^contact-|^preview\.webp$/.test(p.name)))
      const details = assets.filter((p) => p.name.endsWith('-hd.webp') || p.name.startsWith('finish'))
      assert.ok(details.every((p) => p.start >= perf.interactive))
      const sheet = width < 500 ? 'finish-lite.webp' : 'finish.webp'
      assert.ok(details.every((p) => !p.name.startsWith('finish') || p.name === sheet))
      assert.ok(perf.initialKB < 3200)
      rows.push({ name, warm, ...perf })
      console.log(JSON.stringify({ name, warm, ...short }))
    }
    assert.deepEqual(errors, [])
    await context.close()
  }
  writeFileSync(output + 'network.json', JSON.stringify(rows, null, 2))
} finally {
  await run.close()
}
