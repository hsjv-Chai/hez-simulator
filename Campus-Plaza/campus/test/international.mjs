// Start on the glazed bridge, visit both wings, climb the north stair
// to the roof and return to the teaching wing across the red bridge.
import assert from 'node:assert/strict'
import { checkpoint, engine, open, watch, walkPath } from './setup.mjs'

const run = await open()
try {
  const page = await run.browser.newPage({ viewport: { width: 1100, height: 676 }, reducedMotion: 'reduce' })
  const { errors, requests } = watch(page)
  await page.goto(run.url + '?view=ibglass&hd=1')
  await checkpoint(page)
  await page.waitForSelector('body[data-finish="enhanced"]')
  const step = (x, y, fast = false) => ({ x, y, fast })
  const flight = [step(-155.06, 149.54), step(-155.06, 155.18), step(-153.07, 155.18), step(-153.07, 149.54)]
  // The authored yaw is 1.27° off the bridge axis. Re-centre before
  // each narrow opening instead of strafing a metre towards one rail.
  const crossing = [132, 124, 116, 108.5].map((y) => step(-157.47, y, true))
  const walk = await walkPath(page, [
    ...crossing,
    ...crossing.slice(0, -1).reverse(),
    step(-157.47, 140, true),
    step(-157.47, 148.55, true),
    step(-155.06, 148.55),
    ...flight,
    ...flight,
    ...flight.slice(0, -1).reverse(),
    step(-155.06, 148.55),
    step(-157.23, 148.55),
    step(-157.23, 143),
    step(-157.47, 140),
    ...crossing,
  ])
  console.log(engine, 'international crossing', JSON.stringify(walk))
  await checkpoint(page)
  assert.deepEqual(walk.stations, ['ibglass', 'ibred', 'ibroof', 'ibred'])
  assert.deepEqual(walk.floors, [
    '二层玻璃连廊',
    '国际部 · 玻璃连廊',
    '国际部 B 区 · 二层',
    '国际部 · 玻璃连廊',
    '国际部 C 区 · 二层',
    '国际部 C 区 · 窗梯',
    '国际部 C 区 · 三层',
    '国际部 C 区 · 窗梯',
    '国际部 C 区 · 屋顶',
    '国际部 C 区 · 窗梯',
    '国际部 C 区 · 三层',
    '国际部 · 红色连桥',
    '国际部 B 区 · 三层',
  ])
  assert.ok(walk.jump < 0.3, walk.jump)
  assert.ok(walk.peak > 16.2 && walk.peak < 16.7, walk.peak)
  for (const file of ['room-international.glb', 'walk-international.json', 'finish.webp'])
    assert.equal(requests.filter((n) => n === file).length, 1, file)
  for (const level of ['ibglass', 'ibwindow2', 'ibred', 'ibwindow3', 'ibroof'])
    assert.ok(requests.includes('contact-' + level + '.webp'), level)
  assert.ok(!requests.includes('detail-international-play.glb'))
  assert.deepEqual(errors, [])
  assert.equal(await page.getAttribute('body', 'data-finish'), 'enhanced')
} finally {
  await run.close()
}
