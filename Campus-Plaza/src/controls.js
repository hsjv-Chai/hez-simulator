import { move, distance } from './navigation.js'

const rad = Math.PI / 180
const keys = new Set([
  'KeyW',
  'KeyA',
  'KeyS',
  'KeyD',
  'KeyQ',
  'KeyE',
  'ArrowLeft',
  'ArrowRight',
  'ArrowUp',
  'ArrowDown',
  'ShiftLeft',
  'ShiftRight',
])
export function controls(stage, state, act) {
  const translate = act.move || move
  const held = new Set(),
    pointers = new Map()
  const stick = document.querySelector('#stick')
  const nub = stick.firstElementChild
  let joystick = null,
    forward = 0,
    side = 0
  let spread = 0
  function screenSpan() {
    const [a, b] = pointers.values()
    return Math.max(4, Math.hypot(a.x - b.x, a.y - b.y))
  }
  stage.addEventListener('pointerdown', (e) => {
    if (e.button !== 0 || !state.ready) return
    stage.focus({ preventScroll: true })
    stage.setPointerCapture(e.pointerId)
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY, dx: 0, dy: 0, click: pointers.size === 0 })
    if (pointers.size >= 2) {
      spread = screenSpan()
      for (const p of pointers.values()) p.click = false
    }
    stage.classList.add('dragging')
    act.interact()
  })
  stage.addEventListener('pointermove', (e) => {
    const p = pointers.get(e.pointerId)
    if (!p) return
    const dx = e.clientX - p.x,
      dy = e.clientY - p.y
    p.x = e.clientX
    p.y = e.clientY
    p.dx += dx
    p.dy += dy
    if (pointers.size > 1) {
      const d = screenSpan()
      act.zoom(52 * Math.log(spread / d))
      spread = d
    } else {
      if (Math.hypot(p.dx, p.dy) > 4) p.click = false
      if (p.click) return
      // The dragged world follows the hand. A tap only walks; it never flies.
      const rate = (state.p.fov / Math.min(940, Math.max(330, stage.clientHeight))) * 1.32
      act.turn(-dx * rate, dy * rate)
    }
  })
  function release(e) {
    const p = pointers.get(e.pointerId)
    if (!p) return
    pointers.delete(e.pointerId)
    if (!pointers.size) stage.classList.remove('dragging')
    if (p.click && e.type === 'pointerup') act.ground(p.x, p.y)
  }
  stage.addEventListener('pointerup', release)
  stage.addEventListener('pointercancel', release)
  stage.addEventListener('lostpointercapture', release)
  stage.addEventListener(
    'wheel',
    (e) => {
      e.preventDefault()
      act.zoom(Math.sign(e.deltaY) * Math.min(9, Math.abs(e.deltaY) * (e.deltaMode === 0 ? 0.052 : 1.6)))
    },
    { passive: false },
  )
  stage.addEventListener('contextmenu', (e) => e.preventDefault())

  function steer(e) {
    if (joystick !== e.pointerId) return
    const rect = stick.getBoundingClientRect()
    const u = (e.clientX - rect.left - rect.width / 2) / (rect.width * 0.31)
    const v = (e.clientY - rect.top - rect.height / 2) / (rect.height * 0.31)
    const len = Math.max(1, Math.hypot(u, v))
    side = u / len
    forward = -v / len
    nub.style.transform = 'translate(' + side * 75 + '%,' + -forward * 75 + '%)'
    act.interact()
  }
  function resetStick() {
    joystick = null
    forward = side = 0
    nub.style.transform = ''
  }
  stick.addEventListener('pointerdown', (e) => {
    if (joystick !== null) return
    stick.setPointerCapture(e.pointerId)
    joystick = e.pointerId
    act.cancel()
    steer(e)
  })
  stick.addEventListener('pointermove', steer)
  for (const event of ['lostpointercapture', 'pointerup', 'pointercancel'])
    stick.addEventListener(event, (e) => {
      if (e.pointerId === joystick) resetStick()
    })

  function clear() {
    held.clear()
    resetStick()
    pointers.clear()
    stage.classList.remove('dragging')
  }
  window.addEventListener('blur', clear)
  document.addEventListener('visibilitychange', clear)
  window.addEventListener('keyup', (e) => held.delete(e.code))
  window.addEventListener('keydown', (e) => {
    if (!state.ready || e.altKey || e.ctrlKey || e.metaKey || act.modal()) return
    if (act.key?.(e)) return
    if (keys.has(e.code)) {
      e.preventDefault()
      if (!e.code.startsWith('Shift') && !e.code.match(/^Key[QE]$/)) {
        act.resume()
        act.cancel()
      }
      held.add(e.code)
      act.interact()
      return
    }
    const shortcuts = {
      Home: 'reset',
      KeyH: 'hide',
      KeyM: 'map',
      KeyP: 'meter',
      KeyG: 'quality',
      KeyC: 'photo',
      Slash: 'help',
      Escape: 'escape',
      Minus: 'out',
      Equal: 'in',
      NumpadAdd: 'in',
      NumpadSubtract: 'out',
    }
    if (shortcuts[e.code]) {
      e.preventDefault()
      if (!e.repeat || ['in', 'out'].includes(shortcuts[e.code])) act.shortcut(shortcuts[e.code])
    } else if (/^Digit[1-5]$/.test(e.code) && !e.repeat) act.choose(Number(e.code.at(-1)) - 1)
  })
  const down = (...codes) => Number(codes.some((code) => held.has(code)))
  function advance(dt) {
    const p = state.p
    const spin = down('KeyE') - down('KeyQ')
    if (spin) act.turn(dt * spin * 82, 0)
    if (state.pano || state.loading) return !!spin
    const north = forward + down('ArrowUp', 'KeyW') - down('ArrowDown', 'KeyS')
    const east = side + down('ArrowRight', 'KeyD') - down('ArrowLeft', 'KeyA')
    const d = Math.hypot(north, east)
    if (d > 0.045) {
      act.cancel()
      const speed = (down('ShiftLeft', 'ShiftRight') ? 6.2 : 3.35) * (act.pace?.() ?? 1)
      const yaw = p.yaw * rad,
        step = (dt * speed) / Math.max(1, d)
      const success = translate(
        p,
        (north * Math.sin(yaw) + east * Math.cos(yaw)) * step,
        (north * Math.cos(yaw) - east * Math.sin(yaw)) * step,
      )
      if (!success) act.boundary()
      act.updatePosition()
      return true
    }
    if (!state.route.length) return !!spin
    const q = state.route[0],
      len = distance(p, q)
    const scale = Math.min(1, (dt * 4.85 * (act.pace?.() ?? 1)) / Math.max(0.00001, len))
    if (!translate(p, (q.x - p.x) * scale, (q.y - p.y) * scale)) {
      act.cancel()
      act.boundary()
    }
    if (scale === 1 || len < 0.002) state.route.shift()
    act.updatePosition()
    return true
  }
  return { advance, clear }
}
