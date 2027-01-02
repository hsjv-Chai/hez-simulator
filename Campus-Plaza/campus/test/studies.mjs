import assert from 'node:assert/strict'
import { open, watch, engine, output, checkpoint } from './setup.mjs'
import catalog from '../assets/studies.json' with { type: 'json' }

const run = await open()
const save = process.argv.includes('--screens')
// Observe allocations in the local WebGL context only. A carousel switch
// reuses its material atlas, closing the viewer must free that allocation.
function traceAtlas() {
  const gl = WebGL2RenderingContext.prototype
  const storage = gl.texStorage2D,
    dispose = gl.deleteTexture
  const atlases = new Set()
  let uploads = 0
  gl.texStorage2D = function (target, levels, format, w, h) {
    const result = storage.apply(this, arguments)
    if (
      this.canvas.id === 'studyCanvas' &&
      target === this.TEXTURE_2D &&
      ((w === 2048 && h === 1024) || (w === 1280 && h === 640))
    ) {
      uploads++
      atlases.add(this.getParameter(this.TEXTURE_BINDING_2D))
    }
    return result
  }
  gl.deleteTexture = function (texture) {
    atlases.delete(texture)
    return dispose.call(this, texture)
  }
  window.atlasStats = () => ({ uploads, live: atlases.size })
}
const visit = async (phone) => {
  const page = await run.browser.newPage({
    viewport: phone ? { width: 390, height: 844 } : { width: 1280, height: 800 },
    deviceScaleFactor: phone ? 2 : 1,
    isMobile: phone,
    hasTouch: phone,
    reducedMotion: 'reduce',
  })
  await page.addInitScript(traceAtlas)
  const atlasStats = () => page.evaluate(() => window.atlasStats())
  const { errors, requests } = watch(page)
  const canvas = page.locator('#studyCanvas')
  const model = async (id) => page.locator('#studyCanvas[data-rendered="' + id + '"]').waitFor()
  const position = () => page.getAttribute('#tour', 'data-position')
  const pick = async (id) => {
    await page.locator('#places [data-study="' + id + '"]').click()
    await model(id)
  }
  const snap = async (id) => {
    if (save)
      await page.screenshot({
        path: output + engine + '-study-' + (phone ? 'phone-' : '') + id + '.jpg',
        quality: 90,
        scale: 'css',
      })
  }
  try {
    await page.goto(run.url + '?view=arcade' + (phone ? '&study=ramp' : ''))
    await page.waitForSelector('body[data-ready=true]')
    if (phone) {
      await model('ramp')
      await snap('ramp')
      await page.click('#atlas form button')
      await page.waitForSelector('#atlas', { state: 'hidden' })
    }
    await checkpoint(page)
    const start = await position()
    await page.click('#all')
    if (!phone) assert.ok(requests.every((n) => !n.startsWith('study-')))
    await page.click('#studyTab')
    await model('redgate')
    await page.waitForSelector('#studyFinish[aria-pressed="true"]')
    await page.waitForSelector('#studyCanvas[data-loading="0"]')
    // Focus outlines and hover colours of the overlaid button must not
    // count as a material difference or affect the pixel round trip.
    // Chromium dithers the backdrop gradient differently as the dialog
    // repaints. Use a solid background behind the transparent WebGL view.
    const pixels = () =>
      canvas.screenshot({
        style:
          '#studyFinish,#studyCaption{visibility:hidden!important}#studyFrame{background:#dfebee!important}',
      })
    const enhanced = await pixels()
    const initial = await atlasStats()
    assert.equal(initial.live, 1)
    await page.click('#studyFinish')
    assert.equal(await page.getAttribute('#studyFinish', 'aria-pressed'), 'false')
    assert.ok(!(await pixels()).equals(enhanced), 'material control must update the model')
    await page.keyboard.press('b')
    assert.equal(await page.getAttribute('#studyFinish', 'aria-pressed'), 'true')
    assert.ok((await pixels()).equals(enhanced), 'restoring materials must preserve the view')
    assert.ok(await page.isHidden('#plan'))
    assert.ok(await page.isHidden('#routeOption'))
    await snap('redgate')
    if (!phone) {
      assert.deepEqual(
        requests.filter((n) => /^study-.+\.glb$/.test(n)),
        ['study-redgate.glb'],
      )
      const box = await canvas.boundingBox()
      const before = await canvas.screenshot()
      await page.mouse.move(box.x + box.width * 0.4, box.y + box.height * 0.5)
      await page.mouse.down()
      await page.mouse.move(box.x + box.width * 0.66, box.y + box.height * 0.61, { steps: 6 })
      await page.mouse.up()
      const turned = await canvas.screenshot()
      assert.notDeepEqual(turned, before)
      await page.click('#studyReset')
      await page.waitForTimeout(220)
      assert.ok((await canvas.screenshot()).equals(before), 'reset must return to the authored camera')
      for (const { id, cameras } of catalog) {
        if (id !== 'redgate') await pick(id)
        assert.ok((await page.innerText('#studyAngle')).startsWith(cameras[0][0]))
        await page.waitForSelector('#studyFinish[aria-pressed="true"]')
        await page.waitForSelector('#studyCanvas[data-loading="0"]')
        if (id !== 'redgate') {
          await snap(id)
          const current = await pixels()
          await page.keyboard.press('b')
          await page.waitForSelector('#studyFinish[aria-pressed="false"]')
          assert.ok(!(await pixels()).equals(current), id + ' has no visible finish')
          await page.keyboard.press('b')
          await page.waitForSelector('#studyFinish[aria-pressed="true"]')
          assert.ok((await pixels()).equals(current), id + ' changed on restore')
        }
        assert.equal(await page.isHidden('#studyPrev'), cameras.length === 1)
        assert.equal(await page.isHidden('#studyNext'), cameras.length === 1)
        if (cameras.length === 1) {
          await page.click('#studyReset')
          continue
        }
        await page.click('#studyPrev')
        assert.ok((await page.innerText('#studyAngle')).startsWith(cameras.at(-1)[0]))
        await page.click('#studyNext')
        assert.ok((await page.innerText('#studyAngle')).startsWith(cameras[0][0]))
      }
    } else {
      for (const [width, height] of [
        [320, 568],
        [375, 667],
        [412, 915],
        [844, 390],
      ]) {
        await page.setViewportSize({ width, height })
        const { tabs, close, wrapper, angle } = await page.evaluate(() => {
          const box = (id) => document.querySelector(id).getBoundingClientRect()
          return {
            tabs: box('#tabs').right,
            close: box('#atlas form button').left,
            wrapper: box('#atlas').width,
            angle: box('#studyAngle').width,
          }
        })
        assert.ok(
          tabs <= close && wrapper <= width && angle >= 110,
          JSON.stringify({ width, tabs, close, wrapper, angle }),
        )
        await snap(width)
      }
    }
    assert.deepEqual(await atlasStats(), initial)
    await page.click('#roomTab')
    assert.equal((await atlasStats()).live, 0)
    assert.equal(await canvas.getAttribute('data-rendered'), null)
    assert.ok(await page.isVisible('#plan'))
    await page.click('#studyTab')
    await page.click('#atlas form button')
    await page.waitForTimeout(280)
    assert.equal(await canvas.getAttribute('data-rendered'), null)
    assert.equal((await atlasStats()).live, 0)
    assert.equal(await position(), start)
    assert.deepEqual(errors, [])
    console.log(
      engine,
      phone ? 'mobile' : 'desktop',
      'detached models, camera controls and return to arcade OK',
    )
  } finally {
    await page.close()
  }
}
try {
  await visit(false)
  await visit(true)
} finally {
  await run.close()
}
