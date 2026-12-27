import { writeFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import { launch, out } from './launch.mjs'

// Local CDP trace, not a public Lighthouse score. 'plaza-interactive' is marked
// after the first 3D drawing and the keyboard/pointer handlers are installed.
const run = await launch()
const results = []
try {
  for (const profile of [
    { name: 'desktop', width: 1440, height: 900, mbps: 20, rtt: 45, scale: 1 },
    { name: 'phone', width: 390, height: 844, mbps: 20, rtt: 45, scale: 3 },
    { name: 'slow', width: 390, height: 844, mbps: 5, rtt: 80, scale: 3 },
    { name: 'local', width: 1440, height: 900, mbps: 0, rtt: 0, scale: 1 },
  ]) {
    const { name, width, height, scale, mbps, rtt } = profile
    const context = await run.browser.newContext({
      viewport: { width, height },
      deviceScaleFactor: scale,
      hasTouch: width < 500,
      isMobile: width < 500,
    })
    const page = await context.newPage()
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
      window.sample = { cls: 0, lcp: null, longest: 0, blocks: 0 }
      for (const type of ['largest-contentful-paint', 'layout-shift', 'longtask']) {
        new PerformanceObserver((list) => {
          for (const e of list.getEntries()) {
            if (type === 'layout-shift' && !e.hadRecentInput) window.sample.cls += e.value
            if (type === 'largest-contentful-paint') window.sample.lcp = e.startTime
            if (type === 'longtask') {
              window.sample.longest = Math.max(window.sample.longest, e.duration)
              window.sample.blocks += Math.max(0, e.duration - 50)
            }
          }
        }).observe({ type, buffered: true })
      }
    })
    const errors = []
    page.on('pageerror', (e) => errors.push(String(e)))
    page.on('console', (m) => {
      if (m.type() === 'error') errors.push(m.text())
    })
    if (name === 'desktop')
      await cdp.send('Tracing.start', {
        categories: 'devtools.timeline,blink.user_timing,loading',
        transferMode: 'ReturnAsStream',
      })
    for (const visit of ['cold', 'warm']) {
      if (visit === 'cold') await page.goto(run.url)
      else await page.reload()
      await page.waitForSelector('body[data-ready="true"]', { timeout: 30000 })
      await page.waitForTimeout(1150)
      const perf = await page.evaluate(() => {
        const mark = performance.getEntriesByName('plaza-interactive')[0].startTime
        const assets = [
          ...performance.getEntriesByType('navigation'),
          ...performance.getEntriesByType('resource'),
        ].map((e) => ({
          file: new URL(e.name).pathname.split('/').at(-1),
          start: Math.round(e.startTime),
          done: Math.round(e.responseEnd),
          bytes: e.transferSize,
          encoded: e.encodedBodySize,
          decoded: e.decodedBodySize,
        }))
        const kb = (rows) => Math.round(rows.reduce((a, e) => a + e.bytes, 0) / 1000)
        return {
          interactive: Math.round(mark),
          firstPaint: Math.round(performance.getEntriesByName('first-contentful-paint')[0]?.startTime),
          ...window.sample,
          initialKB: kb(assets.filter((e) => e.done <= mark)),
          totalKB: kb(assets),
          assets,
        }
      })
      const { assets, ...summary } = perf
      assert.ok(
        !assets.some((e) => /^\d-\d\.webp$/.test(e.file)),
        'panorama tiles should not be fetched during free walk',
      )
      assert.equal(assets.filter((e) => e.file === 'plaza.glb').length, 1)
      assert.ok(
        assets.every((e) => !e.file.endsWith('-hd.webp') || e.start >= perf.interactive),
        'optional maps must not compete with the first interactive view',
      )
      if (name === 'desktop' && visit === 'cold') {
        const done = new Promise((resolve) => cdp.once('Tracing.tracingComplete', resolve))
        await cdp.send('Tracing.end')
        const { stream } = await done
        const chunks = []
        for (;;) {
          const r = await cdp.send('IO.read', { handle: stream })
          chunks.push(Buffer.from(r.data, r.base64Encoded ? 'base64' : 'utf8'))
          if (r.eof) break
        }
        await cdp.send('IO.close', { handle: stream })
        writeFileSync(out + 'trace.json', Buffer.concat(chunks))
        writeFileSync(out + 'accessibility.txt', await page.locator('body').ariaSnapshot())
      }
      // Keyboard rotation keeps the camera moving continuously without being
      // constrained by Playwright event round trips or a traversal endpoint.
      await page.evaluate(() => {
        const canvas = document.querySelector('#tour')
        addEventListener(
          'keydown',
          () => {
            const start = performance.now()
            const before = canvas.dataset.position
            const observer = new MutationObserver(() => {
              if (before === canvas.dataset.position) return
              // The tour updates data-position after submitting its draw calls.
              window.inputToDraw = performance.now() - start
              observer.disconnect()
            })
            observer.observe(canvas, { attributes: true, attributeFilter: ['data-position'] })
          },
          { once: true },
        )
      })
      await page.keyboard.down('e')
      await page.waitForTimeout(420)
      const frames = await page.evaluate(
        () =>
          new Promise((resolve) => {
            const times = [],
              start = performance.now()
            function next(now) {
              times.push(now)
              if (now - start < 3000) {
                requestAnimationFrame(next)
                return
              }
              const intervals = times
                .slice(1)
                .map((v, i) => v - times[i])
                .sort((a, b) => a - b)
              const canvas = document.querySelector('#tour')
              resolve({
                fps: Math.round((10000 * (times.length - 1)) / (now - times[0])) / 10,
                p95FrameMs: Math.round(intervals[Math.floor(intervals.length * 0.95)] * 10) / 10,
                inputToDrawMs: Math.round(window.inputToDraw * 10) / 10,
                pixels: canvas.width + '×' + canvas.height,
              })
            }
            requestAnimationFrame(next)
          }),
      )
      await page.keyboard.up('e')
      assert.ok(Number.isFinite(frames.inputToDrawMs))
      await page.keyboard.press('Home')
      await page.waitForTimeout(300)
      // Time the visible 8K data, including its preview but excluding the
      // thumbnails already used by the station picker. This is network timing.
      await page.evaluate(() => {
        performance.mark('choose-panorama')
        document.querySelector('#pan').click()
      })
      await page.waitForFunction(
        () =>
          performance.getEntriesByType('resource').filter((e) => /\/spring\/\d-\d\.webp$/.test(e.name))
            .length >= 4,
      )
      const pano = await page.evaluate(() => {
        const start = performance.getEntriesByName('choose-panorama')[0].startTime
        const loaded = performance
          .getEntriesByType('resource')
          .filter((e) => e.startTime >= start && e.name.includes('/spring/'))
        const preview = loaded.find((e) => e.name.endsWith('/preview.webp'))
        return {
          previewMs: Math.round(preview.responseEnd - start),
          firstTilesMs: Math.round(Math.max(...loaded.map((e) => e.responseEnd)) - start),
          panoramaKB: Math.round(loaded.reduce((s, e) => s + e.transferSize, 0) / 1000),
          tiles: loaded.length - 1,
        }
      })
      assert.equal(pano.tiles, 4)
      console.log(name, visit, JSON.stringify({ ...summary, ...frames, ...pano }))
      results.push({ profile, visit, ...perf, ...frames, ...pano })
      assert.deepEqual(errors, [])
    }
    await context.close()
  }
} finally {
  writeFileSync(out + 'performance.json', JSON.stringify({ browser: run.browser.version(), results }, null, 2))
  await run.close()
}
