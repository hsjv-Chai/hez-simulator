// Check menu space, content clipping and tap targets in short and narrow browsers.
import { launch } from './browser.mjs'
import { writeFileSync as save } from 'node:fs'
import { strict as verify } from 'node:assert'
const engine = process.env.ENGINE || 'chromium'
const { page, browser, open, shot, errors, network } = await launch(390, 844, true)
const sizes = [
  [320, 568],
  [360, 740],
  [390, 844],
  [430, 932],
  [568, 320],
  [844, 390],
  [932, 430],
  [768, 1024],
  [1024, 768],
  [1280, 740],
  [1536, 960],
  [1920, 1080],
]
const runLog = []
const tag = (n) => 'fit-' + engine + '-' + n
try {
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await open()
  await page.tap('#files')
  await shot(tag('files'))
  await page.tap('dialog .dismiss')
  await page.tap('[data-mode="map"]')
  await page.tap('[data-place="track"]')
  verify.equal(await page.locator('#name').textContent(), '田径场')
  await page.tap('[data-mode="orbit"]')
  await page.waitForSelector('#gl canvas', { timeout: 60000 })
  await page.tap('#trees')
  await page.tap('#trees')
  await page.tap('#travel')
  await shot(tag('travel'), 900)
  await page.tap('#closeFlight')
  await page.tap('#cards [data-idx="0"]')
  for (const [width, height] of sizes) {
    await page.setViewportSize({ width, height })
    for (const mode of ['album', 'compare', 'map', 'orbit']) {
      await page.locator('[data-mode=' + mode + ']').evaluate((e) => e.click())
      if (mode === 'map') await page.locator('#cards [data-idx="0"]').evaluate((e) => e.click())
      await page.evaluate(() => {
        window.scrollTo(0, 0)
        return new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r())))
      })
      const stats = await page.evaluate(() => {
        const q = (s) => document.querySelector(s)
        const rect = (s) => q(s).getBoundingClientRect()
        const overlap = (a, b) =>
          Math.max(0, Math.min(a.right, b.right) - Math.max(a.left, b.left)) *
          Math.max(0, Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top))
        const conflict = ['#pairUI', '#mapUI', '#orbitUI', '#enter', '#fly'].filter(
          (node) => overlap(rect(node), rect('.controls')) > 0,
        )
        const h = rect('#cards').height
        const clipped = document.body.scrollWidth - innerWidth
        const outside = ['.controls', '#pairUI', '#orbitUI', '#mapUI', '#enter'].filter(
          (n) => rect(n).right > rect('#window').right + 1,
        )
        const pins = [...q('#pins').children].map((el) => el.getBoundingClientRect())
        let merged = 0,
          covered = 0
        if (document.body.dataset.page === 'map') {
          for (const [i, p] of pins.entries()) {
            const hit = document.elementFromPoint(p.x + p.width * 0.5, p.y + p.height * 0.5)
            if (!hit?.closest('.pin')) covered++
            for (const o of pins.slice(i + 1)) if (Math.hypot(o.x - p.x, o.y - p.y) < p.width - 0.25) merged++
          }
        }
        return {
          clipped,
          conflict,
          outside,
          merged,
          covered,
          cardsHeight: Math.round(h),
          view: [Math.round(rect('#window').width), Math.round(rect('#window').height)],
        }
      })
      const issues =
        stats.clipped > 1 ||
        stats.conflict.length ||
        stats.outside.length ||
        stats.merged ||
        stats.covered ||
        stats.cardsHeight < 40
      runLog.push({ width, height, mode, ...stats, issues: !!issues })
      if (issues) console.log('check', width, height, mode, JSON.stringify(stats))
      if (issues || [320, 390, 844, 768, 1024, 1920].includes(width)) await shot(tag(width + '-' + mode), 110)
    }
  }
  console.log('Screen checks', runLog.length, 'review', runLog.filter((s) => s.issues).length, errors, network)
  verify.deepEqual(errors, [])
  verify.deepEqual(network, [])
  verify.equal(runLog.filter((s) => s.issues).length, 0)
  save(
    'validation/layout-' + engine + '.json',
    JSON.stringify(
      { engine, offline: true, emulation: 'touch, 1 device pixel per CSS pixel', results: runLog },
      null,
      2,
    ) + '\n',
  )
} finally {
  await browser.close()
}
