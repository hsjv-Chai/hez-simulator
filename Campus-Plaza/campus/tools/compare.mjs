// Create a standalone comparison from the actual renderer, without any
// user interface, moving water, crop rescaling or recompression.
import assert from 'node:assert/strict'
import { readFileSync, writeFileSync } from 'node:fs'
import { open, checkpoint, watch, output, engine } from '../test/setup.mjs'
import { byId } from '../src/stations.js'

const scenes = [
  ['classyard', '教学楼', 908, 180],
  ['lake', '淳佑桥', 466, 367],
  ['spring', '涌泉池', 522, 397],
  ['track', '跑道', 461, 519],
  ['classroom', '教室', 470, 337],
  ['air', '全校俯瞰', 460, 327],
]
const text = (path) => readFileSync(new URL(path, import.meta.url), 'utf8')
const data = {}
assert.equal(engine, 'chromium')
const run = await open()
try {
  const page = await run.browser.newPage({
    viewport: { width: 1440, height: 900 },
    deviceScaleFactor: 2,
    reducedMotion: 'reduce',
  })
  const { errors } = watch(page)
  await page.goto(run.url + '?hd=1')
  await checkpoint(page)
  await page.waitForFunction(() =>
    performance.getEntriesByType('resource').some((r) => r.name.endsWith('field-hd.webp')),
  )
  await page.keyboard.press('h')
  for (const [id, , x, y] of scenes) {
    if (id === 'air') {
      await page.keyboard.press('v')
      await page.waitForSelector('body[data-mode=air]')
    } else {
      await page.keyboard.press('m')
      await page.locator(byId[id].house ? '#roomTab' : '#yardTab').click()
      await page.locator('#places [data-view="' + id + '"]').click()
      await page.waitForFunction(
        (id) => document.body.dataset.view === id && document.body.dataset.mode === 'walk',
        id,
      )
    }
    await checkpoint(page)
    await page.waitForTimeout(550)
    const pictures = {}
    let position
    for (const mode of ['hd', 'standard', 'hd']) {
      if ((await page.getAttribute('body', 'data-quality')) !== mode) await page.keyboard.press('g')
      await page.waitForTimeout(340)
      const view = await page.locator('#tour').evaluate((el) => [el.dataset.position, el.width, el.height])
      position ??= view[0]
      assert.equal(view[0], position)
      assert.deepEqual(view.slice(1), mode === 'hd' ? [2683, 1677] : [2498, 1561])
      const pic = await page.screenshot({ clip: { x, y, width: 448, height: 252 } })
      if (pictures[mode]) assert.ok(pic.equals(pictures[mode]), 'HD changed on return to ' + id)
      pictures[mode] = pic
    }
    assert.ok(!pictures.hd.equals(pictures.standard), id + ' has identical quality settings')
    console.log(id, position, 'same viewpoint verified')
    data[id] = Object.fromEntries(
      Object.entries(pictures).map(([k, v]) => [k, 'data:image/png;base64,' + v.toString('base64')]),
    )
  }
  assert.deepEqual(errors, [])
} finally {
  await run.close()
}
const mark = text('../../src/index.html').match(/<svg viewBox="0 0 48 57"[\s\S]*?<\/svg>/)[0]
const tabs = scenes.map(([id, name]) =>
  '<button data-view="' + id + '" aria-pressed="false">' + name + '</button>',
)
const html = text('compare.html')
  .replace('__MARK__', mark)
  .replace('__TABS__', tabs.join('\n'))
  .replace('__FIRST__', scenes[0][0])
  .replace('__SOURCES__', JSON.stringify(data))
writeFileSync(output + '同机位画质对比.html', html)
