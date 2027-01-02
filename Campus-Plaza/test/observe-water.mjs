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
    camera = {}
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
  // The sky carries the main camera. Enhanced rendering draws it after
  // opaque water, while standard rendering draws it first. Share one
  // record per main pass so both orders sample the same frame's camera.
  tap('clear', (mask) => {
    if (!offscreen && mask & WebGL2RenderingContext.COLOR_BUFFER_BIT) camera = {}
  })
  tap('viewport', (x, y, w, h) => {
    size = [w, h]
  })
  tap('drawElements', (_, count) => {
    if (count === 6 && active?.cameraWorld) {
      const view = { world: active.cameraWorld, inv: active.inverseProjection, size }
      if (offscreen) captures.push(view)
      else {
        Object.assign(camera, view)
        log.camera = view
      }
    }
    if (!offscreen && active?.water) {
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
