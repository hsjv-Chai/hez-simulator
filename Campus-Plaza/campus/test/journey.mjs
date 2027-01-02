// Follow an actual route long enough to cross streaming boundaries. This
// includes network/decoding time, camera turns and climbs up the steps.
import assert from 'node:assert/strict'
import { writeFileSync } from 'node:fs'
import { byId } from '../src/stations.js'
import { checkpoint, open, watch, output, engine } from './setup.mjs'

const phone = process.argv.includes('--phone')
const limited = process.argv.includes('--limited')
const standard = process.argv.includes('--standard')
const stops = process.argv.slice(2).filter((s) => !s.startsWith('--'))
if (!stops.length) stops.push('spring', 'bridge', 'concert')
assert.ok(stops.length > 1 && stops.every((k) => Object.hasOwn(byId, k) && !byId[k].house))
const run = await open()
const rows = []
try {
  const page = await run.browser.newPage({
    viewport: phone ? { width: 390, height: 844 } : { width: 1440, height: 900 },
    isMobile: phone,
    hasTouch: phone,
    deviceScaleFactor: phone ? 3 : 1.5,
  })
  const { errors, requests } = watch(page)
  if (limited) {
    const cdp = await page.context().newCDPSession(page)
    await cdp.send('Network.enable')
    await cdp.send('Network.emulateNetworkConditions', {
      offline: false,
      latency: 45,
      downloadThroughput: 2500000,
      uploadThroughput: 2500000,
    })
  }
  await page.goto(run.url + '?view=' + stops[0] + '&hd=' + (standard ? 0 : 1))
  await checkpoint(page)
  if (!standard) await page.waitForSelector('body[data-finish="enhanced"]')
  await page.evaluate(() => {
    const canvas = document.querySelector('#tour')
    const log = (window.journey = [])
    requestAnimationFrame(function measure(t) {
      if (canvas.classList.contains('moving')) {
        log.push([
          t,
          canvas.dataset.position,
          canvas.width,
          canvas.height,
          canvas.dataset.stream,
          document.body.dataset.finish,
        ])
      }
      requestAnimationFrame(measure)
    })
  })
  for (const id of stops.slice(1)) {
    await page.click('#all')
    await page.check('#route')
    await page.evaluate(() => {
      window.journey.length = 0
    })
    const before = requests.length
    await page.locator('#places [data-view="' + id + '"]').click()
    await page.waitForSelector('#tour.moving')
    await page.waitForSelector('#tour.moving', { state: 'detached', timeout: 180000 })
    assert.equal(await page.getAttribute('body', 'data-view'), id)
    assert.equal(await page.textContent('#location'), byId[id].name)
    // The HUD publishes millimetres. Several surveyed lakeside cameras
    // have a fourth decimal, so compare at the same precision as the HUD.
    const landed = await page.locator('#tour').getAttribute('data-position')
    assert.equal(landed.split(',')[4], byId[id].eye.toFixed(3))
    const frames = await page.evaluate(() => window.journey)
    assert.ok(frames.length > 3)
    const [x, y] = frames.at(-1)[1].split(',').map(Number)
    assert.ok(
      Math.hypot(x - byId[id].x, y - byId[id].y) < 0.38,
      'stopped short of ' + id + ' at ' + x + ',' + y,
    )
    const intervals = frames
      .slice(1)
      .map((a, i) => a[0] - frames[i][0])
      .sort((a, b) => a - b)
    const stream = frames.map((a) => JSON.parse(a[4]))
    assert.ok(stream.every((v) => !v.failed))
    const row = {
      to: id,
      seconds: +((frames.at(-1)[0] - frames[0][0]) / 1000).toFixed(1),
      fps: +(((frames.length - 1) * 1000) / (frames.at(-1)[0] - frames[0][0])).toFixed(1),
      p95: +intervals[Math.floor(intervals.length * 0.95)].toFixed(1),
      p99: +intervals[Math.floor(intervals.length * 0.99)].toFixed(1),
      max: +intervals.at(-1).toFixed(1),
      over50: intervals.filter((n) => n > 50.1).length,
      enhancedFrames: frames.filter((a) => a[5] === 'enhanced').length,
      totalFrames: frames.length,
      peak: Math.max(...stream.map((s) => s.cached)),
      transfers: requests.slice(before).filter((k) => k.endsWith('.glb')).length,
    }
    console.log(engine, JSON.stringify(row))
    rows.push(row)
  }
  assert.deepEqual(errors, [])
  assert.ok(!requests.some((s) => /^room-|^contact-|^\d-\d\.webp$/.test(s)))
  const sheets = requests.filter((s) => /^finish(?:-lite)?\.webp$/.test(s))
  assert.deepEqual(sheets, standard ? [] : [phone ? 'finish-lite.webp' : 'finish.webp'])
  const key = [
    engine,
    phone ? 'phone' : 'desktop',
    standard ? 'standard' : 'hd',
    limited ? '20Mbps' : 'local',
    ...stops,
  ].join('-')
  writeFileSync(output + 'walk-' + key + '.json', JSON.stringify(rows, null, 2))
} finally {
  await run.close()
}
