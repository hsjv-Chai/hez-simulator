// Render directory thumbnails and the initial cover in the actual walk viewer.
// A draft build can bootstrap this step with an empty directory of thumbnails.
import { strict as assert } from 'node:assert'
import { writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { checkpoint, open, watch } from '../test/setup.mjs'
import { views } from '../src/stations.js'

const assets = fileURLToPath(new URL('../assets/', import.meta.url))
const ids = new Set(process.argv.slice(2).filter((arg) => !arg.startsWith('--')))
for (const id of ids)
  assert.ok(
    views.some((v) => v.id === id),
    'Unknown station ' + id,
  )
const run = await open()
try {
  const page = await run.browser.newPage({
    viewport: { width: 992, height: 620 },
    deviceScaleFactor: 1.25,
    reducedMotion: 'reduce',
  })
  const { errors } = watch(page)
  // The capture control renders a fresh full-size frame, without a UI overlay.
  await page.addInitScript(() => {
    document.addEventListener(
      'click',
      (e) => {
        if (e.target.closest('a[download]')) e.preventDefault()
      },
      true,
    )
  })
  await page.goto(run.url + '?hd=1')
  await checkpoint(page)
  for (const v of views) {
    if (ids.size && !ids.has(v.id)) continue
    await page.keyboard.press('m')
    await page.locator(v.house ? '#roomTab' : '#yardTab').click()
    await page.locator('#places [data-view=' + v.id + ']').click()
    await page.waitForFunction(
      (id) => document.body.dataset.mode === 'walk' && document.body.dataset.view === id,
      v.id,
    )
    await checkpoint(page)
    await page.waitForSelector('body[data-finish="enhanced"]')
    const { thumb, cover, failed } = await page.evaluate((entrance) => {
      const src = document.querySelector('#tour')
      document.querySelector('#photo').click()
      const out = document.createElement('canvas')
      function webp(w, h, quality) {
        out.width = w
        out.height = h
        const ctx = out.getContext('2d')
        ctx.imageSmoothingQuality = 'high'
        ctx.drawImage(src, 0, 0, w, h)
        return out.toDataURL('image/webp', quality).split(',')[1]
      }
      return {
        failed: JSON.parse(src.dataset.stream).failed,
        thumb: webp(248, 155, 0.89),
        cover: entrance ? webp(960, 600, 0.8) : null,
      }
    }, v.id === 'spring')
    assert.equal(failed, 0, v.id)
    assert.ok(thumb.length > 1200, v.id)
    assert.deepEqual(errors, [])
    writeFileSync(assets + 'thumb-' + v.id + '.webp', Buffer.from(thumb, 'base64'))
    if (cover) writeFileSync(assets + 'cover.webp', Buffer.from(cover, 'base64'))
    console.log(v.id, v.name)
  }
} finally {
  await run.close()
}
