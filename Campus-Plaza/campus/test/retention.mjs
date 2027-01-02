// Check the allocation requests that reach the WebGL driver, including
// repeated uploads of attributes from a shared GLB buffer. This is not a
// measurement of total GPU memory, framebuffer size or decoded image data.
import { open, watch, checkpoint, engine, output } from './setup.mjs'
import { byId } from '../src/stations.js'
import assert from 'node:assert/strict'
import { writeFileSync } from 'node:fs'

function observeMemory() {
  const proto = WebGL2RenderingContext.prototype
  const sizes = new Map()
  const textures = new Set()
  const bound = new Map()
  const studyTargets = new Set()
  function hook(name, after) {
    const original = proto[name]
    proto[name] = function (...args) {
      const result = original.apply(this, args)
      after.call(this, result, ...args)
      return result
    }
  }
  hook('bindBuffer', (_, target, object) => bound.set(target, object))
  hook('bufferData', (_, target, input, usage, offset = 0, length = 0) => {
    const unit = input.BYTES_PER_ELEMENT || 1
    sizes.set(
      bound.get(target),
      typeof input === 'number' ? input : length ? length * unit : input.byteLength - unit * offset,
    )
  })
  hook('deleteBuffer', (_, object) => sizes.delete(object))
  // The local viewer has a separate WebGL context. Its renderer creates
  // placeholder textures on first use, independent of the main renderer.
  hook('createTexture', function (object) {
    if (this.canvas.id !== 'studyCanvas') textures.add(object)
  })
  // The renderer keeps empty scratch framebuffers for its lifetime.
  // Track only textures actually attached to the local shadow target.
  hook('framebufferTexture2D', function (_, target, attachment, type, texture) {
    if (this.canvas.id === 'studyCanvas' && texture) studyTargets.add(texture)
  })
  hook('deleteTexture', (_, object) => {
    textures.delete(object)
    studyTargets.delete(object)
  })
  window.memorySnapshot = () => ({
    bytes: [...sizes.values()].reduce((a, b) => a + b, 0),
    buffers: sizes.size,
    textures: textures.size,
    studyTargets: studyTargets.size,
    error: document.getElementById('tour').getContext('webgl2').getError(),
  })
}
const run = await open()
try {
  const page = await run.browser.newPage({
    viewport: { width: 390, height: 844 },
    deviceScaleFactor: 3,
    hasTouch: true,
    isMobile: true,
    reducedMotion: 'reduce',
  })
  const { errors } = watch(page)
  await page.addInitScript(observeMemory)
  const rows = []
  const snapshot = async (id) => {
    const row = await page.evaluate(() => window.memorySnapshot())
    assert.equal(row.error, 0, id)
    assert.ok(row.bytes > 0 && row.bytes < 60 * 1024 * 1024, id + ' ' + row.bytes)
    rows.push({ id, ...row })
    return row
  }
  await page.goto(run.url + '?hd=1')
  await checkpoint(page)
  await page.waitForFunction(() =>
    performance.getEntriesByType('resource').some((r) => r.name.endsWith('field-hd.webp')),
  )
  await snapshot('start')
  let previous
  for (let i = 0; i < 3; i++) {
    for (const id of [
      'bridge',
      'willow',
      'arcade',
      'zhongone',
      'zhongfour',
      'xifour',
      'tower',
      'classroom',
      'dining',
      'lecture',
      'hall',
      'court',
      'track',
      'arches',
      'ibarch',
      'ibglass',
      'iblibrary',
      'woodwalk',
      'piano',
      'drop',
      'spring',
    ]) {
      await page.click('#all')
      await page.click(byId[id].house ? '#roomTab' : '#yardTab')
      await page.click('#places [data-view="' + id + '"]')
      await page.waitForFunction(
        (id) => document.body.dataset.view === id && document.body.dataset.mode === 'walk',
        id,
      )
      await checkpoint(page)
      await snapshot(id)
    }
    const spring = rows.at(-1)
    await page.click('#all')
    await page.click('#studyTab')
    await page.waitForSelector('#studyCanvas[data-rendered="redgate"]')
    assert.ok((await snapshot('redgate')).studyTargets > 0)
    await page.click('#atlas form button')
    await page.waitForFunction(() => window.memorySnapshot().studyTargets === 0)
    assert.equal((await snapshot('closed')).studyTargets, 0)
    await page.click('#air')
    await page.waitForSelector('body[data-mode="air"]')
    await checkpoint(page)
    await snapshot('aerial')
    await page.click('#walk')
    await page.waitForSelector('body[data-mode="walk"][data-view="spring"]')
    await checkpoint(page)
    const rest = await snapshot('rest')
    assert.equal(rest.studyTargets, 0)
    assert.equal(rest.textures, spring.textures, 'textures retained after leaving the aerial view')
    if (previous) {
      assert.ok(rest.bytes <= previous.bytes + 1024 * 1024, 'buffers accumulating after a second lap')
      assert.ok(rest.textures <= previous.textures, 'textures accumulating after a second lap')
    }
    previous = rest
    console.log(engine, 'touch lap', i + 1, rest)
  }
  assert.deepEqual(errors, [])
  writeFileSync(output + 'buffers-' + engine + '.json', JSON.stringify(rows, null, 2))
  console.log('Largest sampled buffer allocation', Math.max(...rows.map((r) => r.bytes)), 'bytes')
} finally {
  await run.close()
}
