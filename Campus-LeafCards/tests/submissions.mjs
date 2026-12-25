// Observe the final color pass on the default framebuffer. Do not count water
// reflections or the sun's shadow pass a second time. Both builds load their own
// original plant layer at rest, as they would without the instrumentation.
import { strict as assert } from 'node:assert'
import { writeFileSync, mkdirSync, readFileSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..')
const out = resolve(root, '滨江校区·叶簇优化版')
const cache = resolve(root, 'Campus-LeafCards/.test/browser')
mkdirSync(cache, { recursive: true })
writeFileSync(
  resolve(cache, 'launch.mjs'),
  readFileSync(resolve(root, 'campus-viewer/tests/launch.mjs'), 'utf8')
    .replace("new URL('../../',", "new URL('../../../',")
    .replace("'.test/campus-viewer'", "'.test/leaf-cards'"),
)
const { launch, viewer } = await import('../.test/browser/launch.mjs')
const setup = { width: 1440, height: 900, dpr: 2, engine: 'chromium' }
const { page, browser, errors, network, warnings, open } = await launch(setup)
const report = {
  version: browser.version(),
  setup,
  network,
  errors,
  warnings,
  views: {},
  pass: 'default framebuffer GL_TRIANGLES',
}
try {
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await page.addInitScript(() => {
    const proto = WebGL2RenderingContext.prototype
    const bind = proto.bindFramebuffer
    const targets = new WeakMap()
    proto.bindFramebuffer = function (target, framebuffer) {
      if (target === this.FRAMEBUFFER || target === this.DRAW_FRAMEBUFFER) targets.set(this, framebuffer)
      return bind.call(this, target, framebuffer)
    }
    const frames = (window.submissions = [])
    let triangles = 0,
      calls = 0,
      primitives = 0
    for (const [name, count, instances] of [
      ['drawArrays', 2, 0],
      ['drawElements', 1, 0],
      ['drawElementsInstanced', 1, 4],
      ['drawArraysInstanced', 2, 3],
    ]) {
      const draw = proto[name]
      proto[name] = function (...args) {
        if (!targets.get(this) && this.canvas.parentElement?.id === 'model' && args[0] === this.TRIANGLES) {
          triangles += (args[count] * (instances ? args[instances] : 1)) / 3
          calls++
          if (instances) primitives += args[instances]
        }
        return draw.apply(this, args)
      }
    }
    function tally() {
      if (calls) {
        const c = document.querySelector('#model canvas')
        frames.push({
          quality: c.dataset.quality,
          triangles,
          calls,
          instances: primitives,
          width: c.width,
          height: c.height,
        })
        triangles = calls = primitives = 0
      }
      requestAnimationFrame(tally)
    }
    requestAnimationFrame(tally)
  })
  for (const [key, file] of Object.entries({
    original: viewer,
    optimized: resolve(out, '离线查看器/打开校园.html'),
  })) {
    for (const id of ['all', 'lake']) {
      await open(file, '#model/' + id)
      await page.waitForSelector('body[data-view="model/' + id + '"] #model canvas[data-quality="native"]', {
        timeout: 45000,
      })
      await page.waitForTimeout(700)
      const frame = await page.evaluate(() => window.submissions.filter((x) => x.quality === 'native').at(-1))
      assert(frame?.triangles > 100000, JSON.stringify(frame))
      const r = (report.views[id] ??= {})
      r[key] = frame
      console.log(id, key, JSON.stringify(frame))
    }
  }
  for (const r of Object.values(report.views)) {
    const { original, optimized } = r
    assert.equal(original.width, optimized.width)
    assert.equal(original.height, optimized.height)
    assert(original.triangles > optimized.triangles)
    r.percentFewer = Number((100 * (1 - optimized.triangles / original.triangles)).toFixed(2))
  }
  assert.deepEqual(errors, [])
  assert.deepEqual(network, [])
  writeFileSync(resolve(out, '验证/绘制对照.json'), JSON.stringify(report, null, 2) + '\n')
} finally {
  await browser.close()
}
