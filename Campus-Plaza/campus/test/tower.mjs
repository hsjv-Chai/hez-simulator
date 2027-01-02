// Walk both stair systems in the delivered viewer using keyboard events.
// Coordinates and labels are read back from the HUD, without changing the camera.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { checkpoint, engine, open, output, watch, walkPath } from './setup.mjs'
import { ascent } from './summit-path.mjs'
import { byId } from '../src/stations.js'
import { summitLevels } from '../src/levels.js'

// Read the batch sizes from the shipped meshes so different simplification
// budgets or quantization settings do not require updating the test.
function elementCount(model, name) {
  const bytes = readFileSync(new URL('../assets/' + model + '.glb', import.meta.url))
  const doc = JSON.parse(bytes.toString('utf8', 20, 20 + bytes.readUInt32LE(12)))
  const node = doc.nodes.find((n) => n.name === name)
  const surface = doc.meshes[node.mesh].primitives[0]
  return doc.accessors[surface.indices].count
}

async function delayDetail(page, frame, key) {
  const coarse = elementCount('room-tower', 'fallback-' + key)
  const fine = elementCount(key, 'inside-' + key)
  let release
  const pending = new Promise((resolve) => {
    release = resolve
  })
  const pattern = '**/' + key + '.glb'
  const ink = key === 'tower-lounge' ? 'window' : 'panel'
  const width = ink === 'window' ? 1280 : 1536
  const height = ink === 'window' ? 80 : 85
  const hold = async (route) => {
    await pending
    await route.continue()
  }
  await page.route(pattern, hold, { times: 1 })
  await page.route('**/ink-' + ink + '.webp', hold, { times: 1 })
  const requested = page.waitForRequest(pattern)
  try {
    await page.goto(run.url + '?frame=' + frame)
    await requested
    await page.waitForFunction((h) => window.uploads.some(([w, y]) => w === 160 && y === h), height)
    await page.waitForFunction((n) => window.submissions.has(n), coarse)
    assert.ok(!(await page.evaluate((n) => window.submissions.has(n), fine)))
    if (process.argv.includes('--screens')) {
      await page.keyboard.press('h')
      await page.waitForTimeout(1200)
      await page.screenshot({ path: output + engine + '-coarse-' + key + '.jpg', quality: 95 })
    }
  } finally {
    release()
  }
  await page.waitForFunction((n) => window.submissions.has(n), fine)
  await checkpoint(page)
  await page.waitForFunction((w) => window.uploads.some(([x, y]) => x === w && y > 500), width)
  await page.evaluate(() => window.submissions.clear())
  await page.keyboard.press('g')
  await page.waitForFunction((n) => window.submissions.has(n), fine)
  assert.ok(!(await page.evaluate((n) => window.submissions.has(n), coarse)), key + ' was drawn twice')
  console.log(engine, key, 'drawn while waiting, replaced after download')
}

const run = await open()
try {
  const page = await run.browser.newPage({ viewport: { width: 1100, height: 676 }, reducedMotion: 'reduce' })
  const { errors, requests } = watch(page)
  await page.goto(run.url + '?view=lounge')
  await checkpoint(page)
  const points = [...ascent, ...ascent.slice(0, -1).reverse(), byId.lounge]
  const walk = await walkPath(page, points)
  console.log(engine, 'summit walk', JSON.stringify(walk))
  await checkpoint(page)
  assert.deepEqual(walk.stations, ['lounge', 'landing', 'tower', 'landing', 'lounge'])
  const climb = ['四层休息区', '方塔石梯', '方塔钢梯', '二中之巅']
  assert.deepEqual(walk.floors, [...climb, ...climb.slice(0, -1).reverse()])
  assert.ok(Math.abs(walk.peak - 22.152) < 0.08, walk.peak)
  assert.ok(Math.abs(walk.lastEye - byId.lounge.eye) < 0.02)
  assert.ok(walk.jump < 0.3, walk.jump)
  for (const file of ['room-tower.glb', 'walk-summit.json', 'ink.json']) {
    assert.equal(requests.filter((n) => n === file).length, 1, file)
  }
  for (const level of summitLevels) assert.ok(requests.includes('contact-' + level + '.webp'), level)
  for (const kind of ['panel', 'window', 'accent', 'rail', 'tile', 'floor'])
    assert.ok(requests.includes('ink-' + kind + '.webp'), kind)
  for (const name of ['tower-lounge.glb', 'tower-net.glb', 'city.glb']) assert.ok(requests.includes(name), name)
  await page.addInitScript(() => {
    window.submissions = new Set()
    const proto = WebGL2RenderingContext.prototype
    window.uploads = []
    const allocate = proto.texStorage2D
    proto.texStorage2D = function (...args) {
      if (this.canvas.id === 'tour') window.uploads.push([args[3], args[4]])
      return allocate.apply(this, args)
    }
    const draw = proto.drawElements
    proto.drawElements = function (...args) {
      if (this.canvas.id === 'tour') window.submissions.add(args[1])
      return draw.apply(this, args)
    }
  })
  await delayDetail(page, 431, 'tower-lounge')
  await delayDetail(page, 471, 'tower-net')
  assert.deepEqual(errors, [])
} finally {
  await run.close()
}
