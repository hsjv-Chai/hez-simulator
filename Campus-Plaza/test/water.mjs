// Inspect the exact matrices uploaded to WebGL by the production bundle.
// No GPU readback or changes to the viewer's render loop are required.
import assert from 'node:assert/strict'
import { writeFileSync } from 'node:fs'
import { Matrix4, Vector3, Vector4 } from 'three'
import { launch, out } from './launch.mjs'

const engine = process.argv.includes('--webkit') ? 'webkit' : 'chromium'
const baseline = process.argv.includes('--baseline')
const run = await launch(engine)
const report = []
const tag = (baseline ? 'old' : 'new') + '-water-' + engine

function observe() {
  const gl = WebGL2RenderingContext.prototype
  const matrices = new WeakMap(),
    locations = new WeakMap()
  function programState(program) {
    if (!matrices.has(program)) matrices.set(program, {})
    return matrices.get(program)
  }
  let active,
    offscreen = false,
    size = [],
    captures = [],
    camera
  const log = (window.waterTest = { frames: [], phase: '' })
  function tap(method, before) {
    const original = gl[method]
    gl[method] = function (...args) {
      before(...args)
      return original.apply(this, args)
    }
  }
  const locate = gl.getUniformLocation
  gl.getUniformLocation = function (program, name) {
    const key = locate.call(this, program, name)
    if (key) {
      locations.set(key, name)
      if (name === 'poolMirror' || name === 'mirror') programState(program).water = true
    }
    return key
  }
  tap('useProgram', (program) => {
    if (!program) return
    active = programState(program)
  })
  tap('uniformMatrix4fv', (key, _, array) => {
    const name = locations.get(key)
    if (name && ['inverseProjection', 'cameraWorld', 'poolMatrix', 'wallMatrix'].includes(name))
      active[name] = Array.from(array)
  })
  tap('bindFramebuffer', (target, buffer) => {
    if (target !== WebGL2RenderingContext.READ_FRAMEBUFFER) offscreen = !!buffer
  })
  tap('viewport', (x, y, w, h) => {
    size = [w, h]
  })
  tap('drawElements', (_, count) => {
    if (count === 6 && active?.cameraWorld) {
      const view = { world: active.cameraWorld, inv: active.inverseProjection, size }
      if (offscreen) captures.push(view)
      else camera = view
    }
    if (!offscreen && active?.water && camera) {
      log.frames.push({
        phase: log.phase,
        t: document.timeline.currentTime,
        camera,
        captures,
        pool: active.poolMatrix,
        wall: active.wallMatrix,
      })
      captures = []
    }
  })
}

const matrix = (a) => new Matrix4().fromArray(a)
const project = (c) => matrix(c.inv).invert().multiply(matrix(c.world).invert())
const percentile = (a, p) => a.slice().sort((x, y) => x - y)[Math.floor((a.length - 1) * p)]
const round = (n) => (Number.isFinite(n) ? +n.toFixed(2) : null)

// Compare the projected water point with a fixed point on the reflected
// ray behind it. They must sample the same location, ignoring the deliberate
// wave displacement. Report offsets in equivalent main framebuffer pixels.
function measure(frames, section, body) {
  const h = body === 'pool' ? 0.424 : 0.2506
  const samples =
    body === 'pool'
      ? [
          [4, -45],
          [6, -44],
          [8, -43],
          [3, -50],
          [1, -41],
          [6, -52],
        ]
      : [
          [1, -66],
          [6, -66],
          [-1, -65],
          [10, -65],
        ]
  const errors = [],
    times = [],
    sizes = new Set()
  let prev,
    updates = 0,
    count = 0
  for (const f of frames) {
    for (const capture of f.captures) {
      const height = (capture.world[13] + 1.78) / 2
      if (Math.abs(height - h) < 0.002) {
        prev = project(capture)
        if (f.phase === section) updates++
      }
    }
    if (f.phase !== section) continue
    count++
    times.push(f.t)
    sizes.add(f.camera.size.join('x'))
    const eye = new Vector3().setFromMatrixPosition(matrix(f.camera.world))
    eye.y = 2 * h - eye.y
    const main = project(f.camera)
    const lookup = f[body] ? matrix(f[body]) : null
    let error = -1
    for (const [x, z] of samples) {
      const p = new Vector3(x, h, z)
      const s = p.clone().applyMatrix4(main)
      if (Math.abs(s.x) > 0.96 || Math.abs(s.y) > 0.96 || Math.abs(s.z) > 1) continue
      assert.ok(prev, 'missing mirror for ' + body)
      const marker = p.clone().lerp(eye, -3)
      const sample = new Vector4(s.x, -s.y, 0, 1)
      if (lookup) {
        sample.set(p.x - eye.x, p.y - eye.y, p.z - eye.z, 0).applyMatrix4(lookup)
        assert.ok(sample.w > 0)
        sample.divideScalar(sample.w)
        assert.ok(Math.abs(sample.x) < 1 && Math.abs(sample.y) < 1, 'surface outside reflection image')
      } else {
        assert.ok(baseline, 'missing water matrix')
      }
      const expected = marker.applyMatrix4(prev)
      error = Math.max(
        error,
        Math.hypot(
          ((sample.x - expected.x) * f.camera.size[0]) / 2,
          ((sample.y - expected.y) * f.camera.size[1]) / 2,
        ),
      )
    }
    if (error >= 0) errors.push(error)
  }
  const intervals = times.slice(1).map((t, i) => t - times[i])
  return {
    section,
    count,
    updates,
    samples: errors.length,
    size: [...sizes],
    fps: count > 1 ? round((1000 * (count - 1)) / (times.at(-1) - times[0])) : 0,
    p95ms: round(percentile(intervals, 0.95)),
    p95px: round(percentile(errors, 0.95)),
    maxPx: round(Math.max(...errors)),
    stale: errors.filter((e) => e > 1).length,
  }
}

async function scenario(name, width, height, scale, touch = false, reduced = false) {
  const page = await run.browser.newPage({
    viewport: { width, height },
    deviceScaleFactor: scale,
    hasTouch: touch,
    isMobile: touch,
    reducedMotion: reduced ? 'reduce' : 'no-preference',
  })
  const errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text())
  })
  try {
    await page.addInitScript(observe)
    await page.goto(run.url)
    await page.waitForSelector('body[data-ready=true]', { timeout: 15000 })
    await page.waitForTimeout(1730)
    await page.keyboard.press('h')
    const frames = await page.evaluate(async () => {
      const log = window.waterTest
      const next = () => new Promise(requestAnimationFrame)
      const key = (code, down) => dispatchEvent(new KeyboardEvent(down ? 'keydown' : 'keyup', { code }))
      async function phase(label, code, n) {
        log.phase = label
        if (code) key(code, true)
        for (let i = 0; i < n; i++) await next()
        if (code) key(code, false)
      }
      await phase('start', 'KeyQ', 9)
      for (let i = 0; i < 3; i++) {
        await phase('turn', 'KeyE', 18)
        await phase('turn', 'KeyQ', 18)
      }
      await phase('stop', null, 24)
      await phase('reset', 'Digit1', 18)
      for (let i = 0; i < 2; i++) {
        await phase('strafe', 'KeyD', 21)
        await phase('strafe', 'KeyA', 21)
      }
      await phase('settle', null, 20)
      await phase('idle', null, 60)
      for (let i = 0; i < 8; i++) await phase('zoom', i % 2 ? 'Minus' : 'Equal', 2)
      await phase('switch', 'Digit4', 15)
      await phase('wall', 'KeyQ', 14)
      await phase('wall', 'KeyE', 14)
      return log.frames
    })
    assert.deepEqual(errors, [])
    const rows = ['turn', 'stop', 'strafe', 'idle', 'zoom', 'wall'].map((phase) =>
      measure(frames, phase, phase === 'wall' ? 'wall' : 'pool'),
    )
    console.log(name, JSON.stringify(rows))
    report.push({ name, rows })
    if (!baseline) {
      for (const row of rows) {
        assert.equal(row.stale, 0, 'misaligned reflection ' + name + ' ' + row.section)
        if (row.section === 'idle') {
          assert.equal(row.updates, 0, 'stationary waves must reuse the last reflection')
          if (reduced) assert.equal(row.count, 0)
          else assert.ok(row.count > 0)
          continue
        }
        if (row.section === 'stop') {
          assert.ok(row.samples >= 1, 'missing settled frame')
          continue
        }
        if (row.section === 'strafe') assert.equal(row.updates, row.count, 'translations must recapture')
        assert.ok(
          row.samples >= (row.section === 'zoom' ? 6 : 10),
          'too few visible test points ' + name + ' ' + row.section,
        )
      }
    }
  } finally {
    await page.close()
  }
}
try {
  await scenario('desktop', 1440, 900, 2)
  await scenario('phone', 390, 844, 3, true)
  await scenario('reduced', 1280, 800, 1, false, true)
} finally {
  writeFileSync(out + tag + '.json', JSON.stringify(report, null, 2))
  await run.close()
}
