// Verify the delivered 4:3 and 16:9 cameras, including the small fitted roll, against
// the matrices submitted to WebGL. All shots must remain walkable.
import assert from 'node:assert/strict'
import { open, watch, engine, output, checkpoint } from './setup.mjs'
import { observe } from '../../test/observe-water.mjs'
import lakeside from '../assets/lakeside.json' with { type: 'json' }
import summit from '../assets/summit.json' with { type: 'json' }

import { readFileSync } from 'node:fs'
import { decodeGrid, nearest } from '../src/grid.js'
import west from '../assets/west.json' with { type: 'json' }
import international from '../assets/international.json' with { type: 'json' }
const tower = process.argv.includes('--summit')
const newer = process.argv.includes('--r17')
const grids = new Map()
const cameras = newer
  ? west.concat(international).map((c) => {
      const id = c.level || 'yard'
      if (!grids.has(id))
        grids.set(
          id,
          decodeGrid(JSON.parse(readFileSync(new URL('../assets/walk-' + id + '.json', import.meta.url)))),
        )
      return { ...c, ...nearest(grids.get(id), c.footing || c) }
    })
  : tower
    ? summit
    : lakeside

const run = await open()
const save = process.argv.includes('--screens')
const rad = Math.PI / 180
try {
  const page = await run.browser.newPage({
    viewport: { width: tower || newer ? 1280 : 1200, height: tower || newer ? 720 : 900 },
    reducedMotion: 'reduce',
  })
  await page.addInitScript(observe)
  const { errors, requests } = watch(page)
  await page.goto(run.url + '?frame=' + cameras[0].frame)
  await checkpoint(page)
  const select = async (frame) => {
    await page.click('#help')
    await page.selectOption('#lakeView', String(frame))
    await page.click('#lakeGo')
    await page.waitForSelector('#manual', { state: 'hidden' })
    await checkpoint(page)
  }
  let maximum = 0
  for (const [index, c] of cameras.entries()) {
    if (index) await select(c.frame)
    assert.equal(await page.getAttribute('body', 'data-mode'), 'walk')
    assert.equal(await page.innerText('#location'), c.name)
    const stream = JSON.parse(await page.getAttribute('#tour', 'data-stream'))
    assert.equal(stream.failed, 0, c.name)
    const { world: m, inv } = await page.evaluate(() => window.waterTest.camera)
    const diffs = [
      m[12] - c.x,
      m[13] - c.eye,
      m[14] + c.y,
      Math.atan2(-m[8], m[10]) - c.yaw * rad,
      Math.asin(-m[9]) - c.pitch * rad,
      Math.atan2(m[1], m[5]) - c.roll * rad,
      2 * Math.atan(inv[0]) - c.portrait * rad,
      2 * Math.atan(inv[5]) - c.fov * rad,
    ]
    maximum = Math.max(maximum, ...diffs.map(Math.abs))
    assert.ok(maximum < 0.00002, c.name + ' ' + JSON.stringify(diffs))
    if (save) {
      await page.keyboard.press('h')
      await page.screenshot({ path: output + engine + '-frame-' + c.frame + '.jpg', quality: 94 })
      await page.keyboard.press('h')
    }
  }
  if (tower) {
    assert.deepEqual(
      requests.filter((n) => n.startsWith('room-')),
      ['room-tower.glb'],
    )
    assert.ok(requests.includes('tower-lounge.glb') && requests.includes('tower-net.glb'))
    assert.equal(requests.filter((n) => /^ink-.*\.webp$/.test(n)).length, 6)
  } else if (newer) {
    assert.deepEqual([...new Set(requests.filter((n) => n.startsWith('room-')))], ['room-international.glb'])
    assert.ok(requests.includes('detail-international-play.glb'))
  } else assert.ok(!requests.some((n) => /^(room-|ink|tower-|preview\.webp|study-)/.test(n)))
  const before = await page.getAttribute('#tour', 'data-position')
  await page.keyboard.down('a')
  await page.waitForTimeout(380)
  await page.keyboard.up('a')
  assert.notEqual(await page.getAttribute('#tour', 'data-position'), before)
  await page.keyboard.press('Home')
  await page.waitForSelector('body[data-view=spring]')
  await checkpoint(page)
  assert.equal(await page.innerText('#location'), '涌泉池')
  await page.setViewportSize({ width: 320, height: 568 })
  await page.click('#help')
  const fits = await page.locator('#manual').evaluate((el) => el.scrollWidth <= el.clientWidth)
  assert.ok(fits)
  if (save)
    await page.screenshot({
      path: output + engine + (tower ? '-tower-menu.jpg' : newer ? '-west-menu.jpg' : '-lake-menu.jpg'),
      quality: 93,
    })
  await page.click('#lakeGo')
  await checkpoint(page)
  assert.equal(await page.innerText('#location'), cameras.at(-1).name)
  assert.deepEqual(errors, [])
  console.log(
    engine,
    cameras.length,
    'authored views and return to walk, max error in metres or radians',
    maximum,
  )
} finally {
  await run.close()
}
