// Exercise rapid room changes under bandwidth contention. Measure
// the wait from the final click. The page itself has no benchmark hooks.
import assert from 'node:assert/strict'
import { writeFileSync } from 'node:fs'
import { open, checkpoint, watch, output } from './setup.mjs'
const run = await open()
const rows = []
async function sample(url, stops = ['dining', 'lecture', 'hall', 'classroom']) {
  const page = await run.browser.newPage({ viewport: { width: 1280, height: 800 }, reducedMotion: 'reduce' })
  const { errors } = watch(page)
  const cdp = await page.context().newCDPSession(page)
  await cdp.send('Network.enable')
  await page.goto(url + '?hd=0')
  await checkpoint(page)
  await page.click('#all')
  await page.click('#roomTab')
  await page.waitForTimeout(700)
  await page.keyboard.press('Escape')
  const canceled = [],
    requested = []
  const record = (list) => (request) => {
    const name = request.url().split('/').at(-1)
    if (name.startsWith('room-')) list.push(name)
  }
  page.on('request', record(requested))
  page.on('requestfailed', record(canceled))
  await cdp.send('Network.emulateNetworkConditions', {
    offline: false,
    latency: 80,
    downloadThroughput: 625000,
    uploadThroughput: 625000,
  })
  const ms = await page.evaluate(async (stops) => {
    const visit = (id) => {
      document.querySelector('#all').click()
      document.querySelector('#roomTab').click()
      document.querySelector('#places [data-view="' + id + '"]').click()
    }
    const wait = (n) => new Promise((resolve) => setTimeout(resolve, n))
    for (const key of stops.slice(0, -1)) {
      visit(key)
      await wait(240)
    }
    const start = performance.now()
    const last = stops.at(-1)
    visit(last)
    while (performance.now() - start < 16000) {
      if (document.body.dataset.view === last && document.body.dataset.mode === 'walk')
        return Math.round(performance.now() - start)
      await wait(15)
    }
    return null
  }, stops)
  assert.ok(ms, 'room switch did not complete')
  assert.deepEqual(errors, [])
  const row = { stops, ms, requested: requested.slice(), canceled: canceled.slice() }
  await page.context().close()
  console.log(JSON.stringify(row))
  return row
}
try {
  for (let i = 0; i < 3; i++) {
    const row = await sample(run.url)
    assert.equal(row.requested.length, 4)
    assert.deepEqual(row.canceled.sort(), ['room-academy.glb', 'room-canteen.glb', 'room-concert.glb'])
    rows.push(row)
  }
  const shared = await sample(run.url, ['foyer', 'lecture', 'studio'])
  assert.deepEqual(shared.requested, ['room-academy.glb'])
  assert.deepEqual(shared.canceled, [])
  const acrossBridge = await sample(run.url, ['iblibrary', 'ibglass', 'ibarch'])
  assert.deepEqual(acrossBridge.requested, ['room-international.glb'])
  assert.deepEqual(acrossBridge.canceled, [])
  const median = rows.map((r) => r.ms).sort((a, b) => a - b)[1]
  console.log('5 Mbps, 80 ms. Median wait for final room', median, 'ms')
  writeFileSync(output + 'switch.json', JSON.stringify({ median, rows, shared, acrossBridge }, null, 2))
} finally {
  await run.close()
}
