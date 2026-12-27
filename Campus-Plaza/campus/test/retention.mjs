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
  function hook(name, after) {
    const original = proto[name]
    proto[name] = function (...args) {
      const result = original.apply(this, args)
      after(result, ...args)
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
  hook('createTexture', (object) => textures.add(object))
  hook('deleteTexture', (_, object) => textures.delete(object))
  window.memorySnapshot = () => ({
    bytes: [...sizes.values()].reduce((a, b) => a + b, 0),
    buffers: sizes.size,
    textures: textures.size,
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
      'classroom',
      'dining',
      'lecture',
      'hall',
      'court',
      'track',
      'arches',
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
    await page.click('#pan')
    await page.waitForSelector('body[data-mode="panorama"]')
    await page.keyboard.down('e')
    await page.waitForTimeout(2400)
    await page.keyboard.up('e')
    await page.waitForTimeout(350)
    const pano = await snapshot('panorama')
    assert.ok(pano.textures > spring.textures && pano.textures <= spring.textures + 12)
    await page.keyboard.press('Home')
    await checkpoint(page)
    const rest = await snapshot('rest')
    assert.equal(rest.textures, spring.textures, 'panorama textures retained after exit')
    if (previous) {
      // Turning can expose a couple of previously unseen panorama patches.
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
