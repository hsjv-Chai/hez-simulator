import * as T from 'three'
import { createQuality } from '../../src/quality.js'
import { panorama } from '../../src/panorama.js'
import { controls } from '../../src/controls.js'
import { views, byId, featured, closest, outsideViews } from './stations.js'
import { elevation, move, cast, nearest } from './grid.js'
import { paths, walkGrid } from './navigation.js'
import { createWorld } from './world.js'
import { setupMap } from './map.js'
import { $, hud, toast, thumb, failure } from './hud.js'

const compact = matchMedia('(pointer:coarse)').matches
const reduced = matchMedia('(prefers-reduced-motion:reduce)').matches
const clamp = (v, l, h) => Math.min(h, Math.max(l, v))
const rad = Math.PI / 180
const canvas = $('tour')
const camera = new T.PerspectiveCamera(54, 1, 0.104, 720)
const pick = new T.Raycaster()
const groundPlane = new T.Plane(new T.Vector3(0, 1, 0), -0.1)
const walkQuality = createQuality(compact),
  panoQuality = createQuality(compact)
const planner = paths()
const yard = YARD
const state = {
  p: { ...byId.spring, lens: byId.spring },
  current: 0,
  ready: false,
  hd: true,
  air: false,
  pano: false,
  meter: false,
  loading: false,
  route: [],
  grid: yard,
}
let renderer, world, input, guide, pano, map, building, terrain
let version = 0,
  slow,
  roomRequest,
  previous,
  walkPose
let dirty = true,
  mapDirty = true,
  settled = false,
  wet = false,
  movingLast = false
let lastMotion = -1000,
  lastDraw = -1000,
  lastTime = 0,
  lastStream = -1000,
  lastBoundary = -4000
let arrival,
  frames = 0,
  frameStart = 0,
  autoFrame = false,
  follow = false
const modal = () => $('manual').open || $('atlas').open
const requestDraw = () => {
  dirty = true
}
// A direct panorama only needs the bounds to draw the map. Defer the
// 4.2 million floor samples until walking, orbiting or picking a map point.
function loadYard() {
  if (yard.data) return
  terrain ??= walkGrid('yard')
    .then((grid) => Object.assign(yard, grid))
    .finally(() => {
      terrain = null
    })
  return terrain
}
async function loadWorld() {
  if (world) return
  building ??= createWorld(renderer, requestDraw, compact).catch((e) => {
    building = null
    throw e
  })
  ;[world] = await Promise.all([building, loadYard()])
}
function redraw() {
  dirty = mapDirty = true
}
function interact() {
  $('hint').classList.add('gone')
  lastMotion = performance.now()
  requestDraw()
}
function boundary() {
  if (performance.now() - lastBoundary > 2500) {
    lastBoundary = performance.now()
    toast(state.p.house ? '请沿室内空地和过道行走' : '请沿校内道路、台阶或空地行走')
  }
}
function cancel() {
  planner.cancel()
  if (state.route.length) world.target(null)
  state.route.length = 0
  follow = false
  arrival = null
  mapDirty = true
}
function pose() {
  return { p: { ...state.p }, grid: state.grid, current: state.current }
}
function restore(snapshot) {
  state.p = { ...snapshot.p }
  state.current = snapshot.current
  state.grid = snapshot.grid
  state.air = state.pano = state.loading = false
  world.activate(state.p, state.grid)
  lastStream = -1000
  guide.update()
}
function stopPending(nextHouse) {
  version++
  if (roomRequest && roomRequest.house !== nextHouse) {
    roomRequest.controller.abort()
    roomRequest = null
  }
  clearTimeout(slow)
  toast('')
  if (state.loading === 'panorama') pano.cancel()
  state.loading = false
}
function begin(label, message, nextHouse) {
  stopPending(nextHouse)
  if (state.pano && label !== 'panorama') pano.cancel()
  input.clear()
  cancel()
  world?.pause()
  state.loading = label
  slow = setTimeout(() => toast(message, 12000), 310)
  guide.update()
  return version
}
function finish() {
  clearTimeout(slow)
  toast('')
  state.loading = false
  lastStream = -1000
  world?.prune()
  guide.update()
}
function eyeAt(grid, p) {
  const ground = elevation(grid, p)
  if (p.house) return ground + p.eyeHeight
  // Match the panorama at its tripod, then ease back to normal standing
  // height over the first few metres (especially on the sloping lakeshore).
  const v = arrival && Math.hypot(p.x - arrival.x, p.y - arrival.y) < 3.5 ? arrival : byId[p.id]
  const d = Math.hypot(p.x - v.x, p.y - v.y)
  if (d >= 3.5) return ground + 1.71
  return ground + T.MathUtils.lerp(v.eye - elevation(grid, v), 1.71, T.MathUtils.smoothstep(d, 0.2, 3.5))
}
function walkAt(v, grid, position, look) {
  const start = nearest(grid, position)
  if (!start) throw Error('No reachable floor for ' + v.id)
  state.grid = grid
  const p = { ...v, ...start, lens: look?.lens || v }
  if (p.house) p.eyeHeight = v.eye - elevation(grid, start)
  p.eye = eyeAt(grid, p)
  if (look) Object.assign(p, { yaw: look.yaw, pitch: clamp(look.pitch, -79, 84), fov: clamp(look.fov, 27, 76) })
  state.current = position === v ? v.i : -1
  state.p = p
  state.air = state.pano = false
  world?.activate(v, grid)
  lastMotion = -1000
}
function photoAt(v, look) {
  state.p = { ...v, lens: look?.lens || v }
  if (look) Object.assign(state.p, { yaw: look.yaw, pitch: look.pitch, fov: look.fov })
  state.grid = yard
  state.pano = true
  state.air = false
  state.current = v.i
}
async function choose(v, asPhoto = state.pano || state.loading === 'panorama', look = null, position = v) {
  if (!state.ready || !v) return
  if (asPhoto && !PHOTOS[v.id]) {
    if (state.pano || state.loading) resume()
    toast('此机位的高清全景正在制作中')
    return
  }
  if (asPhoto) {
    if (!state.pano) walkPose = state.air ? previous : pose()
    const id = begin('panorama', '正在载入全景…')
    try {
      const ok = await pano.load(v.id)
      if (id !== version || !ok) return
      photoAt(v, look)
      finish()
      guide.hint()
    } catch {
      if (id !== version) return
      finish()
      toast(state.pano || state.air ? '全景暂时不可用，已保留原画面' : '全景暂时不可用，已返回漫游')
    }
    return
  }
  const id = begin('walk', '正在载入' + v.name + '…', v.house)
  try {
    if (position !== v && !yard.data) {
      await loadYard()
      if (id !== version) return
      position = nearest(yard, position, 2.25)
      if (!position) {
        finish()
        toast('这处没有可站立的地面，请选择附近道路或机位')
        return
      }
    }
    if (!world) {
      await loadWorld()
      if (id !== version) return
    }
    let grid = yard
    if (v.house) {
      // Adjacent floors in the same building use the same model.
      roomRequest ??= { house: v.house, controller: new AbortController() }
      const { signal } = roomRequest.controller
      ;[grid] = await Promise.all([walkGrid(v.id, signal), world.prepare(v.house, signal)])
      if (id === version) roomRequest = null
    }
    if (id !== version) {
      if (!state.loading) world.prune()
      return
    }
    walkAt(v, grid, position, look)
    pano.clear()
    finish()
    if (v.inferred) toast('此处为推定布局')
  } catch (e) {
    if (id !== version) return
    roomRequest?.controller.abort()
    roomRequest = null
    console.warn(e)
    finish()
    toast('暂时无法载入该地点，已保留原视角')
  }
}
function resume() {
  if (state.loading) {
    stopPending()
    world?.prune()
    guide.update()
    return
  }
  if (state.air) {
    restore(previous)
    return
  }
  if (state.pano) {
    const v = views[state.current]
    return choose(v, false, state.p)
  }
}
function showPano() {
  if (state.loading || state.pano) return
  const v = views[state.current] || (state.p.house ? byId[state.p.id] : closest(state.p, outsideViews))
  choose(v, true, state.air ? null : state.p)
}
function frameCampus() {
  const portrait = canvas.clientWidth < canvas.clientHeight
  state.p.yaw = portrait ? 90 : 0
  state.p.pitch = portrait ? -65 : -54
}
async function air() {
  if (!state.ready || state.loading) return
  if (state.air) return resume()
  if (!world) {
    const id = begin('air', '正在载入俯瞰模型…')
    try {
      await loadWorld()
      if (id !== version) return
      finish()
    } catch {
      if (id !== version) return
      finish()
      toast('暂时无法载入校园模型，已保留原画面')
      return
    }
  }
  cancel()
  input.clear()
  world.pause()
  previous = state.pano ? walkPose : pose()
  pano.clear()
  state.grid = yard
  state.p = { id: 'aerial', x: 15, y: 130, fov: 51, eye: 0 }
  autoFrame = true
  frameCampus()
  state.current = -1
  state.air = true
  state.pano = false
  world.activate(null, null, previous.p.house)
  lastStream = -1000
  guide.update()
  guide.hint()
}
function updatePosition() {
  if (state.current >= 0) {
    const v = views[state.current]
    if (Math.hypot(state.p.x - v.x, state.p.y - v.y) > 0.2) {
      state.current = -1
      guide.update()
    }
  }
  if (!state.route.length) {
    world.target(null)
    follow = false
    if (arrival) {
      // Recognize the selected station without snapping heading or changing
      // the portrait field of view at the end of a continuous walk.
      const { yaw, pitch, fov, lens } = state.p
      Object.assign(state.p, arrival, { yaw, pitch, fov, lens })
      state.current = arrival.i
      arrival = null
      guide.update()
    }
  }
  guide.updateLocation()
  redraw()
}
function turn(dx, dy) {
  const p = state.p
  if (state.air) autoFrame = false
  p.yaw = ((p.yaw + dx + 540) % 360) - 180
  p.pitch = state.air ? clamp(p.pitch + dy, -87, -21) : clamp(p.pitch + dy, -79, 84)
  follow = false
  interact()
  mapDirty = true
}
function zoom(delta) {
  const p = state.p
  p.fov = clamp(p.fov + delta, state.pano ? 18 : state.air ? 12 : 27, 76)
  interact()
}
function translate(p, dx, dy) {
  if (state.air) {
    p.x = clamp(p.x + dx, -234, 267)
    p.y = clamp(p.y + dy, 19, 243)
    return true
  }
  return move(state.grid, p, dx, dy, state.route.length === 0)
}
function startRoute(target, face = false, station = null) {
  if (state.pano || state.air || state.loading) return
  cancel()
  planner.find(state.grid, state.p, target, (steps) => {
    if (!steps.length) return toast('两处之间没有可步行的路线，可用校园导览直接到达')
    state.route = steps
    follow = face
    arrival = station
    const end = steps.at(-1)
    world.target(end, elevation(state.grid, end))
    if (face) {
      state.p.yaw = Math.atan2(steps[0].x - state.p.x, steps[0].y - state.p.y) / rad
      state.p.pitch = 1
    }
    mapDirty = true
    interact()
  })
}
function locate(point, walking = false) {
  if (!state.ready || state.loading) return false
  const dest = yard.data ? nearest(yard, point, 2.25) : point
  if (!dest) return false
  if (walking) startRoute(dest, true, point.id ? point : null)
  else {
    const v = closest(dest, outsideViews)
    choose(v, false, { yaw: state.p.yaw, pitch: state.air ? 1 : state.p.pitch, fov: 54 }, dest)
  }
  return true
}
function ground(x, y) {
  if (state.pano || state.loading) return
  if (state.route.length) {
    cancel()
    return
  }
  const r = canvas.getBoundingClientRect()
  pick.setFromCamera({ x: ((x - r.left) * 2) / r.width - 1, y: 1 - ((y - r.top) * 2) / r.height }, camera)
  if (state.air) {
    const q = pick.ray.intersectPlane(groundPlane, new T.Vector3())
    if (!q || !locate({ x: q.x, y: -q.z })) toast('请点击校内空地落地，或按 V 返回漫游')
  } else {
    const p = cast(state.grid, camera.position, pick.ray.direction, state.p.house ? 38 : 86)
    if (p) startRoute(p)
    else if (pick.ray.direction.y < -0.09) boundary()
  }
}

function render(now, moving, photo = false) {
  // Count the whole frame in the optional meter, including all mirrors.
  renderer.info.reset()
  const p = state.p,
    w = canvas.clientWidth || 1,
    h = canvas.clientHeight || 1
  const quality = state.pano ? panoQuality : walkQuality
  const hd = state.hd && (photo || (settled && (!moving || quality.canEnhance(now))))
  // In the still overview, railings and lane paint are smaller than a
  // screen pixel. Supersample once, within the same desktop HD budget.
  const ratio = state.air && !moving && !compact && hd ? Math.max(1.6, devicePixelRatio) : devicePixelRatio
  const [sx, sy] = quality.size(w, h, ratio, moving, hd, photo)
  if (sx !== canvas.width || sy !== canvas.height) renderer.setSize(sx, sy, false)
  camera.aspect = w / h
  camera.near = state.air ? 35 : state.p.house ? 0.055 : 0.104
  camera.far = state.air ? 2600 : 740
  camera.rotation.set(rad * p.pitch, -rad * p.yaw, 0, 'YXZ')
  if (state.air) {
    camera.fov = p.fov
    // Frame the campus along its long axis on a portrait display. Leave
    // space for the near edge of the campus, closer than the centre point.
    const distance =
      camera.aspect < 1 ? Math.max(675, 284 / camera.aspect + 106) : Math.max(407, 555 / camera.aspect + 60)
    camera.position.set(0, 0, distance).applyQuaternion(camera.quaternion)
    camera.position.add(new T.Vector3(p.x, 4, -p.y))
  } else {
    const v = p.lens
    const vertical = (2 * Math.atan(Math.tan((v.portrait * rad) / 2) / camera.aspect)) / rad
    camera.fov = Math.min(108, (Math.max(v.fov, Math.min(vertical, 106)) * p.fov) / v.fov)
    camera.position.set(p.x, p.eye, -p.y)
  }
  camera.updateProjectionMatrix()
  if (state.pano) pano.draw(camera, state.loading)
  else wet = world.draw(camera, reduced ? 0 : now, moving, hd, state.air)
  movingLast = moving
  lastDraw = now
  dirty = photo
  frames++
}
function frame(now) {
  const elapsed = now - lastTime,
    drew = lastDraw === lastTime
  const dt = clamp(elapsed * 0.001, 0, 0.065)
  lastTime = now
  if (!modal() && !document.hidden) {
    const p = state.p
    if (follow && state.route.length) {
      const q = state.route[0],
        yaw = Math.atan2(q.x - p.x, q.y - p.y) / rad
      p.yaw += clamp(((yaw - p.yaw + 540) % 360) - 180, -dt * 145, dt * 145)
      p.yaw = ((p.yaw + 540) % 360) - 180
    }
    const active = input.advance(dt)
    if (active) lastMotion = now
    if (!state.air && !state.pano) {
      const desired = eyeAt(state.grid, p)
      const delta = desired - p.eye
      if (Math.abs(delta) > 0.001) {
        p.eye += delta * (reduced ? 1 : 1 - Math.exp(-dt * 16))
        redraw()
      }
    }
    const moving = now - lastMotion < 175
    if (moving && movingLast && drew && (active || dirty))
      (state.pano ? panoQuality : walkQuality).sample(now, elapsed)
    const ripple = wet && !reduced && !state.pano && !state.loading && now - lastDraw >= 1000 / 30 - 1
    if (active || dirty || movingLast !== moving || ripple) render(now, moving)
    if (!state.pano && !state.loading && now - lastStream > (moving ? 125 : 240)) {
      world.stream(p, state.hd && settled && now - lastMotion > 600, moving, state.air, camera)
      lastStream = now
    }
    if (mapDirty) {
      map.render()
      canvas.dataset.position = [p.x, p.y, p.yaw, p.pitch, p.eye].map((x) => x.toFixed(3)).join(',')
      canvas.classList.toggle('moving', state.route.length > 0)
      mapDirty = false
    }
    if (now - frameStart > 560) {
      const status = world?.status() || { pending: 0, waiting: 0, loaded: 0, failed: 0, cached: 0 }
      canvas.dataset.stream = JSON.stringify(status)
      if (state.meter) {
        const { triangles, calls } = renderer.info.render
        const fps = Math.round((frames * 1000) / (now - frameStart))
        const bytes = performance.getEntriesByType('resource').reduce((n, r) => n + r.transferSize, 0)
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
          ' 次绘制\n' +
          status.loaded +
          ' 个分块  ·  传输 ' +
          (bytes / 1e6).toFixed(2) +
          ' MB'
      }
      frameStart = now
      frames = 0
    }
  }
  requestAnimationFrame(frame)
}
function dialog(name) {
  if (!state.ready) return
  cancel()
  input.clear()
  if (name === 'atlas') map.open()
  else $(name).showModal()
}
async function start() {
  try {
    renderer = new T.WebGLRenderer({
      canvas,
      antialias: true,
      alpha: false,
      powerPreference: 'high-performance',
    })
    renderer.info.autoReset = false
  } catch {
    failure('需要支持 WebGL 2 的浏览器和硬件加速')
    return
  }
  canvas.addEventListener('webglcontextlost', (e) => {
    e.preventDefault()
    state.ready = false
    failure('三维画面中断，请重新加载')
  })
  performance.setResourceTimingBufferSize?.(2200)
  const query = new URLSearchParams(location.search)
  const target = views.find((v) => v.id === query.get('view')) || byId.spring
  const startPhoto = query.get('mode') === 'panorama' && PHOTOS[target.id]
  pano = panorama(renderer, (id) => PHOTOS[id], requestDraw, toast, compact)
  const photo = startPhoto && (await pano.load(target.id).catch(() => false))
  if (!photo) await loadWorld()
  guide = hud(
    state,
    {
      choose,
      redraw,
      zoom,
      air,
      pan: showPano,
      resume,
      escape() {
        cancel()
        resume()
      },
      capture: () => render(performance.now(), false, true),
      help: () => dialog('manual'),
      directory: () => dialog('atlas'),
    },
    compact,
  )
  input = controls(canvas, state, {
    ground,
    turn,
    zoom,
    interact,
    move: translate,
    pace: () => (state.air ? 12 : state.p.house ? 0.56 : 1),
    cancel,
    resume: () => {
      if (!state.air && !state.loading) resume()
    },
    updatePosition,
    boundary,
    modal,
    shortcut: guide.shortcut,
    choose: (i) => choose(featured[i]),
    key: (e) => {
      if (e.code !== 'KeyV') return false
      e.preventDefault()
      if (!e.repeat) air()
      return true
    },
  })
  map = setupMap(yard, state, choose, locate, thumb, redraw)
  window.addEventListener('resize', () => {
    if (state.air && autoFrame) frameCampus()
    redraw()
  })
  window.addEventListener('blur', cancel)
  document.addEventListener('visibilitychange', () => {
    cancel()
    redraw()
  })
  if (!photo) walkAt(byId.spring, yard, byId.spring)
  state.ready = true
  if (photo) {
    walkPose = pose()
    photoAt(target)
  } else if (query.get('mode') === 'air') await air()
  else {
    if (target !== byId.spring) await choose(target, false)
    if (startPhoto) toast('全景暂时不可用，已返回漫游')
  }
  render(performance.now(), false)
  await new Promise(requestAnimationFrame)
  guide.update()
  guide.hint()
  $('loading').classList.add('done')
  setTimeout(() => {
    if (!state.ready) return
    $('loading').hidden = true
    settled = true
    if (state.hd) requestDraw()
  }, 390)
  document.body.setAttribute('aria-busy', 'false')
  document.body.dataset.ready = 'true'
  performance.mark('campus-interactive')
  requestAnimationFrame(frame)
}
$('retry').onclick = () => location.reload()
start().catch((err) => {
  console.error(err)
  failure('校园资源加载失败，请检查网络')
})
