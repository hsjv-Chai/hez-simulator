// Pass this function to Playwright as an init script. It has no module dependencies.
export function observe() {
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
    if (name === 'modelMatrix' && !active.water) return
    if (name && ['inverseProjection', 'cameraWorld', 'modelMatrix', 'poolMatrix', 'wallMatrix'].includes(name))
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
      else {
        camera = view
        log.camera = view
      }
    }
    if (!offscreen && active?.water && camera) {
      log.frames.push({
        phase: log.phase,
        t: document.timeline.currentTime,
        camera,
        captures,
        surface: active.modelMatrix?.[13],
        pool: active.poolMatrix,
        wall: active.wallMatrix,
      })
      captures = []
    }
  })
}
