import * as T from 'three'
import { createWorld } from './world.js'
import { panorama } from './panorama.js'
import { controls } from './controls.js'
import { setupMap } from './map.js'
import { createQuality } from './quality.js'
import { distance, path, walkable } from './navigation.js'
import views from './views.json'

const $ = (id) => document.getElementById(id)
const icon = (id) => '<svg aria-hidden="true"><use href="#i-' + id + '"/></svg>'
const rad = Math.PI / 180
const compact = matchMedia('(pointer:coarse)').matches
const walkQuality = createQuality(compact)
const panoQuality = createQuality(compact)
const preference = 'plaza.quality'
const reduced = matchMedia('(prefers-reduced-motion:reduce)').matches
const clamp = (v, a, b) => Math.min(b, Math.max(a, v))
const state = { p: { ...views[0] }, current: 0, route: [], ready: false, pano: false, loading: false }
const canvas = $('tour'),
  body = document.body
const camera = new T.PerspectiveCamera(54, 1, 0.104, 480)
const pick = new T.Raycaster(),
  plane = new T.Plane(new T.Vector3(0, 1, 0), -0.075)
let renderer, world, pano, input, toastTimer, hintTimer
let dirty = true,
  showPerformance = false,
  lastBoundary = -Infinity
let mapDirty = true,
  screenDirty = true,
  lastMotion = -1000
let lastFrame = 0,
  lastDraw = -1000,
  wasMoving = false,
  wet = false,
  lastStream = -1000
let frameStart = 0,
  frames = 0
let hd = true,
  settled = false
const requestDraw = () => {
  dirty = true
}
const modal = () => $('manual').open || $('atlas').open
const map = setupMap(choose, go)
const spots = views.map((view, i) => {
  const b = document.createElement('button')
  b.className = 'spot'
  b.title = view.name + ' (' + (i + 1) + ')'
  b.innerHTML =
    '<img alt="" draggable="false" src="' +
    ASSETS +
    'pano/' +
    view.id +
    '/thumb.webp"><span>' +
    view.name +
    '</span>'
  b.onclick = () => choose(i)
  $('views').append(b)
  return b
})

function toast(message, ms = 1700) {
  clearTimeout(toastTimer)
  $('toast').textContent = message
  $('toast').classList.add('show')
  toastTimer = setTimeout(() => $('toast').classList.remove('show'), ms)
}
function hint() {
  const text = state.pano
    ? [
        ['hand', '拖动环视'],
        [null, compact ? '双指缩放' : '滚轮缩放'],
      ]
    : compact
      ? [
          ['walk', '摇杆行走'],
          ['hand', '拖动环视'],
        ]
      : [
          ['keys', '移动'],
          ['hand', '拖动环视'],
          ['arrow', '点击地面前往'],
        ]
  $('hint').innerHTML = text
    .map(([i, s]) => (i === 'keys' ? '<kbd>WASD</kbd>' : i ? icon(i) : '') + s)
    .join('<i></i>')
  $('hint').classList.remove('gone')
  clearTimeout(hintTimer)
  hintTimer = setTimeout(() => $('hint').classList.add('gone'), 7000)
}
function updateUI() {
  body.classList.toggle('panorama', state.pano || state.loading)
  body.dataset.mode = state.pano ? 'panorama' : state.loading ? 'loading' : 'walk'
  $('walk').setAttribute('aria-pressed', String(!state.pano && !state.loading))
  $('pan').setAttribute('aria-pressed', String(state.pano || state.loading))
  spots.forEach((b, i) => b.setAttribute('aria-current', String(i === state.current)))
  mapDirty = true
  requestDraw()
}
function interact() {
  $('hint').classList.add('gone')
  lastMotion = performance.now()
  dirty = true
}
function cancel() {
  if (!state.route.length) return
  state.route.length = 0
  world?.target(null)
  mapDirty = true
}
function updatePosition() {
  if (state.current !== -1 && distance(views[state.current], state.p) > 0.2) {
    state.current = -1
    updateUI()
  }
  if (!state.route.length) world.target(null)
  mapDirty = true
  requestDraw()
}
function boundary() {
  const now = performance.now()
  if (now - lastBoundary > 2400) {
    lastBoundary = now
    toast('已到游览边界，请沿广场铺装行走')
  }
}
function turn(dx, dy) {
  state.p.yaw = ((state.p.yaw + dx + 540) % 360) - 180
  state.p.pitch = clamp(state.p.pitch + dy, -79, 84)
  interact()
  mapDirty = true
}
function zoom(delta) {
  state.p.fov = clamp(state.p.fov + delta, state.pano ? 18 : 27, 76)
  interact()
}
function useStation(i, keepLook = false) {
  const v = views[i]
  if (!v || !walkable(v.x, v.y)) return
  if (!keepLook) Object.assign(state.p, v)
  else Object.assign(state.p, { x: v.x, y: v.y })
  state.current = i
  world.refresh()
  $('hint').classList.add('gone')
  updateUI()
}

let sequence = 0
async function showPano(i, keepLook = false) {
  if (!state.ready || !views[i] || !walkable(views[i].x, views[i].y)) return
  cancel()
  input.clear()
  const token = ++sequence
  state.loading = true
  state.pano = false
  updateUI()
  const slow = setTimeout(() => toast('载入全景中…', 6000), 340)
  try {
    const ready = await pano.load(views[i].id)
    if (token !== sequence || !ready) return
    state.loading = false
    state.pano = true
    $('toast').classList.remove('show')
    useStation(i, keepLook)
    hint()
  } catch {
    if (token !== sequence) return
    resume()
    toast('全景暂时无法载入，已返回自由漫游')
  } finally {
    clearTimeout(slow)
  }
}
function resume() {
  if (!state.pano && !state.loading) return
  sequence++
  pano.clear()
  state.loading = state.pano = false
  state.p.fov = Math.max(27, state.p.fov)
  world.refresh()
  $('toast').classList.remove('show')
  updateUI()
}
function choose(i) {
  if (!state.ready || !views[i]) return
  if (state.pano || state.loading) return showPano(i)
  input.clear()
  cancel()
  useStation(i)
}
function go(target, fromMap = false) {
  if (!state.ready || state.loading) return false
  const route = path(state.p, target)
  if (!route.length) {
    if (!fromMap) toast('这里无法到达，请点击广场石板路')
    return false
  }
  resume()
  cancel()
  state.route = route
  world.target(target)
  if (fromMap) {
    const q = state.route[0]
    state.p.yaw = Math.atan2(q.x - state.p.x, q.y - state.p.y) / rad
    state.p.pitch = 1
  }
  mapDirty = true
  interact()
  return true
}
function ground(x, y) {
  if (state.pano || state.loading) return
  if (state.route.length) {
    cancel()
    return
  }
  const rect = canvas.getBoundingClientRect()
  pick.setFromCamera(
    { x: (2 * (x - rect.left)) / rect.width - 1, y: 1 - (2 * (y - rect.top)) / rect.height },
    camera,
  )
  const hit = pick.ray.intersectPlane(plane, new T.Vector3())
  if (!hit || hit.distanceTo(camera.position) > 85) return
  go({ x: hit.x, y: -hit.z })
}
function toggleMeter() {
  showPerformance = !showPerformance
  $('meter').checked = showPerformance
  $('performance').hidden = !showPerformance
  frameStart = performance.now()
  frames = 0
  requestDraw()
}
function showQuality() {
  $('qualityName').textContent = hd ? '高清' : '标准'
  $('quality').setAttribute('aria-pressed', String(hd))
  $('quality').title = hd ? '自适应高清 · 切换到标准画质 (G)' : '标准画质 · 切换到自适应高清 (G)'
  body.dataset.quality = hd ? 'hd' : 'standard'
  requestDraw()
}
try {
  hd = localStorage.getItem(preference) !== 'standard'
} catch {
  // Storage can be disabled in embedded viewers.
}
showQuality()
$('quality').onclick = () => {
  hd = !hd
  showQuality()
  try {
    localStorage.setItem(preference, body.dataset.quality)
  } catch {
    // Switching still works for this visit.
  }
}
function hide() {
  body.classList.toggle('clean')
  $('restore').hidden = !body.classList.contains('clean')
  $('performance').hidden = !showPerformance || !$('restore').hidden
  canvas.focus({ preventScroll: true })
}
function pop(id) {
  cancel()
  input.clear()
  if (id === 'atlas') $('mapHint').textContent = '点击机位切换视角，或点击浅色铺装前往。'
  $(id).showModal()
  map(state.p, state.route, state.current)
}
for (const dialog of document.querySelectorAll('dialog')) {
  dialog.addEventListener('click', (e) => {
    if (e.target !== dialog) return
    const r = dialog.getBoundingClientRect()
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) dialog.close()
  })
  dialog.addEventListener('close', () => {
    requestDraw()
    canvas.focus({ preventScroll: true })
  })
}
function shortcut(key) {
  if (key === 'hide') hide()
  else if (key === 'meter') toggleMeter()
  else if (key === 'escape') {
    cancel()
    if (!$('restore').hidden) hide()
    else resume()
  } else $(key)?.click()
}
$('in').onclick = () => zoom(-7)
$('out').onclick = () => zoom(7)
$('help').onclick = () => pop('manual')
$('meter').onchange = toggleMeter
$('map').onclick = () => pop('atlas')
$('restore').onclick = hide
$('walk').onclick = () => {
  resume()
  hint()
}
$('pan').onclick = () => {
  if (state.pano || state.loading) return
  const current = state.current
  const near =
    current >= 0
      ? current
      : views.reduce((i, v, k) => (distance(state.p, v) < distance(state.p, views[i]) ? k : i), 0)
  showPano(near, true).then(() => {
    if (state.pano && current === -1) toast('已切换到最近机位 · ' + views[near].name)
  })
}
$('reset').onclick = () => {
  cancel()
  if (state.pano || state.loading) choose(state.current >= 0 ? state.current : 0)
  else choose(0)
}
$('retry').onclick = () => location.reload()
$('full').hidden = !document.fullscreenEnabled
$('full').onclick = async () => {
  try {
    if (document.fullscreenElement) await document.exitFullscreen()
    else await document.documentElement.requestFullscreen()
  } catch {
    toast('浏览器未允许全屏')
  }
}
document.addEventListener('fullscreenchange', () => {
  const full = !!document.fullscreenElement
  $('full').innerHTML = icon(full ? 'shrink' : 'expand')
  $('full').title = full ? '退出全屏' : '进入全屏'
  $('full').setAttribute('aria-label', $('full').title)
})
$('photo').onclick = () => {
  if (!state.ready || state.loading) return
  render(performance.now(), false, true)
  canvas.toBlob((blob) => {
    if (!blob) {
      toast('未能保存画面')
      return
    }
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.download = '杭州二中 · ' + (views[state.current]?.name || '校前广场') + '.png'
    a.href = url
    a.click()
    setTimeout(() => URL.revokeObjectURL(url), 5000)
    toast('已生成无界面的 PNG 照片')
  }, 'image/png')
}

function render(now, moving, photo = false) {
  const p = state.p,
    w = canvas.clientWidth || 1,
    h = canvas.clientHeight || 1
  const quality = state.pano ? panoQuality : walkQuality
  const enhanced = hd && (photo || (settled && (!moving || quality.canEnhance(now))))
  const [sx, sy] = quality.size(w, h, devicePixelRatio, moving, enhanced, photo)
  if (sx !== canvas.width || sy !== canvas.height) renderer.setSize(sx, sy, false)
  screenDirty = false
  camera.aspect = w / h
  const normal = views.find((v) => v.id === p.id)
  const portraitFov = (2 * Math.atan(Math.tan((normal.portrait * rad) / 2) / camera.aspect)) / rad
  const baseFov = Math.max(normal.fov, Math.min(106, portraitFov))
  camera.fov = Math.min(108, (baseFov * p.fov) / normal.fov)
  camera.position.set(p.x, 1.78, -p.y)
  camera.rotation.set(rad * p.pitch, -rad * p.yaw, 0, 'YXZ')
  camera.updateProjectionMatrix()
  if (state.pano) pano.draw(camera)
  else wet = world.draw(camera, reduced ? 0 : now, moving, enhanced)
  lastDraw = now
  wasMoving = moving
  dirty = photo
  frames++
}

function frame(now) {
  const elapsed = now - lastFrame
  const drewLastFrame = lastDraw === lastFrame
  lastFrame = now
  const dt = clamp(elapsed / 1000, 0, 0.065)
  if (!modal() && !document.hidden) {
    const active = input.advance(dt)
    if (active) lastMotion = now
    const moving = now - lastMotion < 175
    if (moving && wasMoving && drewLastFrame && (active || dirty)) {
      const quality = state.pano ? panoQuality : walkQuality
      quality.sample(now, elapsed)
    }
    if (!state.pano && !state.loading && now - lastStream > 290) {
      // Leave bandwidth for a station or panorama chosen just after a turn.
      world.stream(state.p, hd && settled && now - lastMotion > 600)
      lastStream = now
    }
    // Only the wave phase ticks at rest. Camera changes redraw immediately,
    // including when reduced motion has stopped the waves altogether.
    const waterFrame = wet && !reduced && !state.pano && !state.loading && now - lastDraw >= 1000 / 30 - 1
    if (dirty || screenDirty || active || wasMoving !== moving || waterFrame) render(now, moving)
    if (mapDirty) {
      map(state.p, state.route, state.current)
      canvas.dataset.position = [state.p.x, state.p.y, state.p.yaw, state.p.pitch]
        .map((x) => x.toFixed(3))
        .join(',')
      canvas.classList.toggle('moving', state.route.length > 0)
      mapDirty = false
    }
    if (showPerformance && now - frameStart > 600) {
      const { triangles, calls } = renderer.info.render
      const fps = Math.round((frames * 1000) / (now - frameStart))
      const bytes = performance.getEntriesByType('resource').reduce((s, r) => s + r.transferSize, 0)
      $('performance').textContent =
        (moving ? fps + ' FPS' : '静止省电') +
        '  ·  ' +
        canvas.width +
        ' × ' +
        canvas.height +
        '\n' +
        Math.round(triangles / 1000) +
        'k 三角面  ·  ' +
        calls +
        ' 次绘制\n本次传输 ' +
        (bytes / 1e6).toFixed(2) +
        ' MB'
      frames = 0
      frameStart = now
    }
  }
  requestAnimationFrame(frame)
}

function failure(message) {
  body.setAttribute('aria-busy', 'true')
  $('loading').hidden = false
  $('loading').classList.remove('done')
  document.querySelector('.spinner').hidden = true
  $('loadText').textContent = message
  $('retry').hidden = false
}

async function start() {
  try {
    renderer = new T.WebGLRenderer({
      canvas,
      antialias: true,
      alpha: false,
      powerPreference: 'high-performance',
    })
  } catch {
    failure('需要支持 WebGL 2 的浏览器和硬件加速')
    return
  }
  canvas.addEventListener('webglcontextlost', (e) => {
    e.preventDefault()
    state.ready = false
    failure('三维画面中断，请重新加载')
  })
  world = await createWorld(renderer, ASSETS, requestDraw, compact)
  pano = panorama(renderer, ASSETS, requestDraw, toast, compact)
  input = controls(canvas, state, {
    ground,
    interact,
    cancel,
    resume,
    choose,
    modal,
    shortcut,
    updatePosition,
    boundary,
    turn,
    zoom,
  })
  window.addEventListener('resize', () => {
    screenDirty = mapDirty = true
  })
  window.addEventListener('blur', cancel)
  document.addEventListener('visibilitychange', () => {
    cancel()
    requestDraw()
  })
  render(performance.now(), false)
  await new Promise(requestAnimationFrame)
  state.ready = true
  updateUI()
  hint()
  $('loading').classList.add('done')
  setTimeout(() => {
    if (state.ready) {
      $('loading').hidden = true
      settled = true
      if (hd) requestDraw()
    }
  }, 390)
  body.setAttribute('aria-busy', 'false')
  body.dataset.ready = 'true'
  performance.mark('plaza-interactive')
  requestAnimationFrame(frame)
}
start().catch((err) => {
  console.error(err)
  failure('广场资源加载失败，请检查网络')
})
