// Create a standalone comparison from the actual renderer, without any
// user interface, moving water, crop rescaling or recompression.
import assert from 'node:assert/strict'
import { readFileSync, writeFileSync } from 'node:fs'
import { open, checkpoint, watch, output, engine } from '../test/setup.mjs'
import { byId } from '../src/stations.js'
import yard from '../assets/walk-yard.json' with { type: 'json' }

const scenes = [
  ['willow', '湖岸汀步', 550, 486],
  ['arcade', '竺可桢长廊', 517, 282],
  ['bark', '树干', 496, 324],
  ['grass', '草坪', 551, 317],
  ['classyard', '教学楼', 908, 180],
  ['lake', '淳佑桥', 466, 367],
  ['spring', '涌泉池', 522, 397],
  ['track', '跑道', 461, 519],
  ['classroom', '教室', 470, 337],
  ['lounge', '四层休息区', 486, 366],
  ['tower', '二中之巅', 548, 313],
  ['air', '全校俯瞰', 460, 327],
]

// Sample these close-ups at ordinary walking positions.
// Aim at the trunk from the actual landing point after map pixel rounding.
async function closeup(page, bark) {
  const [x, y] = bark ? [3.608, 93.417] : [-186.142, 142.175]
  await page.keyboard.press('m')
  const rect = await page.locator('#large').boundingBox()
  await page.mouse.click(
    rect.x + (((x - yard.x) / yard.step + 0.5) / yard.w) * rect.width,
    rect.y + (1 - ((y - yard.y) / yard.step + 0.5) / yard.h) * rect.height,
  )
  await page.waitForSelector('#atlas[open]', { state: 'detached' })
  await page.waitForFunction(
    ([x, y]) => {
      const [a, b] = document.querySelector('#tour').dataset.position.split(',').map(Number)
      return Math.hypot(a - x, b - y) < 1.5
    },
    [x, y],
  )
  const pose = await page.locator('#tour').getAttribute('data-position')
  const [east, north, yaw, pitch] = pose.split(',').map(Number)
  const heading = bark ? (Math.atan2(3.608 - east, 96.567 - north) * 180) / Math.PI : -165
  const rate = (54 / 900) * 1.32
  const dx = -(((heading - yaw + 540) % 360) - 180) / rate
  const dy = ((bark ? -8 : -26) - pitch) / rate
  const steps = Math.ceil(Math.max(Math.abs(dx) / 1050, Math.abs(dy) / 640))
  for (let i = 0; i < steps; i++) {
    await page.mouse.move(720 - dx / (2 * steps), 450 - dy / (2 * steps))
    await page.mouse.down()
    await page.mouse.move(720 + dx / (2 * steps), 450 + dy / (2 * steps))
    await page.mouse.up()
  }
  if (bark) for (let i = 0; i < 3; i++) await page.keyboard.press('=')
}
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
    if (id === 'bark' || id === 'grass') {
      await closeup(page, id === 'bark')
    } else if (id === 'air') {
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
const tabs = scenes.map(
  ([id, name]) => '<button data-view="' + id + '" aria-pressed="false">' + name + '</button>',
)
const html = text('compare.html')
  .replace('__MARK__', mark)
  .replace('__TABS__', tabs.join('\n'))
  .replace('__FIRST__', scenes[0][0])
  .replace('__SOURCES__', JSON.stringify(data))
writeFileSync(output + '同机位画质对比.html', html)
