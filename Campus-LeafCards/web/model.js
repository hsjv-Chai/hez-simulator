import * as T from 'three'
import { ReflectedWater } from '../../campus-viewer/src/water.ts'
import { instancePass, prepareBatches, updateBatches } from './motion.js'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { assemble, makeNative, cullPlants, readModel, rendererForCampus, sky } from './assets.js'
import { clamp, rad, reduceMotion } from '../../campus-viewer/src/gestures.js'

const V = T.Vector3
const unit = (angle, elevation) =>
  new V(Math.sin(angle) * Math.cos(elevation), Math.sin(elevation), Math.cos(angle) * Math.cos(elevation))
const spinDelta = (a, b) => Math.atan2(Math.sin(b - a), Math.cos(b - a))
const raf = () => new Promise((resolve) => requestAnimationFrame(resolve))
export async function createModel(host, { onView, onQuality, onSelect, fail, notice }, data) {
  const { scale, places } = data
  const renderer = rendererForCampus()
  const canvas = renderer.domElement
  canvas.setAttribute('aria-label', '拖动旋转沙盘，右键平移，滚轮缩放，双击定位')
  const shadows = renderer.shadowMap
  const retainAll = instancePass(shadows)
  Object.assign(shadows, { enabled: true, type: T.PCFSoftShadowMap, autoUpdate: false, needsUpdate: true })
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera(36, 1, 0.2, 3600)
  const pale = new T.Color('#e4e8e8'),
    blue = new T.Color('#c3d5dd')
  const fog = new T.Fog(0xc5d3dc, 190, 1200)
  scene.background = pale
  scene.environment = sky()
  scene.environmentIntensity = 0.39
  const hemi = new T.HemisphereLight(0xe8f2ff, 0xf1e2d6, 0.884)
  const sun = new T.DirectionalLight(0xffedd8, 2.79),
    fill = new T.DirectionalLight(0xdbeaff, 0.26)
  fill.position.set(260, 182, -180)
  sun.target.position.set(7, 0, -120)
  sun.position.copy(sun.target.position).add(new V(-348, 343, 186))
  sun.castShadow = true
  const shadowSize = Math.min(renderer.capabilities.maxTextureSize, innerWidth < 720 ? 2048 : 4096)
  sun.shadow.mapSize.set(shadowSize, shadowSize)
  Object.assign(sun.shadow.camera, { left: -284, right: 284, top: 269, bottom: -269, near: 90, far: 919 })
  sun.shadow.camera.updateProjectionMatrix()
  sun.shadow.bias = -0.000045
  sun.shadow.normalBias = 0.1
  sun.shadow.radius = 1.6
  scene.add(hemi, fill, sun, sun.target)
  const floor = new T.Mesh(new T.PlaneGeometry(4400, 4400), new T.ShadowMaterial({ opacity: 0.147 }))
  floor.rotation.x = -Math.PI / 2
  floor.position.y = -4.665
  floor.receiveShadow = true
  scene.add(floor)
  const controls = new OrbitControls(camera, canvas)
  controls.target.set(6, 2, -120)
  controls.cursor.copy(controls.target)
  Object.assign(controls, {
    enableDamping: true,
    dampingFactor: 0.21,
    maxPolarAngle: 1.537,
    minPolarAngle: 0.006,
    minDistance: 3.1,
    maxDistance: 1420,
    maxTargetRadius: 353,
    zoomToCursor: true,
    screenSpacePanning: false,
    zoomSpeed: 1.14,
    rotateSpeed: 0.53,
  })
  const placement = new Map(),
    textures = new Map()
  const raw = await readModel('mesh', 'BINJIANG_GLB')
  const [building, landscaping, base, proxy] = await assemble(raw, scene, placement, textures)
  canvas.dataset.trees = String(landscaping.children.reduce((n, m) => n + (m.instanceColor ? m.count : 0), 0))
  const liquid = building.children.find((obj) => obj.material.userData.water)
  const water = liquid ? new ReflectedWater(liquid.material) : null
  const batches = prepareBatches([building, landscaping, proxy])
  const district = new T.Group()
  district.visible = false
  scene.add(district)
  let avenues = null,
    cityJob = null,
    dense = null,
    nativeJob = null,
    hasFineShadow = false,
    nativeFailed = false
  let canResume = false,
    current = places[0],
    targetDist = 580,
    w = 0,
    h = 0,
    active = false,
    frame = 0,
    transition = null,
    dirty = true,
    settleTimer
  let quality = true,
    trees = true,
    city = false,
    late = false,
    interacting = false,
    inTick = false,
    still = false,
    autoSpin = false
  let touched = 0,
    lastFrame = 0,
    overload = 0,
    budget = 1670000
  const notify = (state) => {
    if (canvas.dataset.quality !== state) {
      canvas.dataset.quality = state
      onQuality(state)
    }
  }
  const toScreen = (p) => {
    const v = new V(...p).project(camera)
    if (v.z < -1 || v.z > 1) return null
    return [((v.x + 1) * w) / 2, ((1 - v.y) * h) / 2]
  }
  function request() {
    if (active && !frame && !inTick) frame = requestAnimationFrame(tick)
  }
  function motion() {
    if (!active) return
    dirty = true
    still = false
    touched = performance.now()
    request()
  }
  function delayDetail() {
    clearTimeout(settleTimer)
    if (!active || autoSpin || transition || interacting) return
    settleTimer = setTimeout(() => {
      if (!active || transition || interacting || autoSpin) return
      if (performance.now() - touched < 127) {
        delayDetail()
        return
      }
      still = true
      dirty = true
      request()
    }, 175)
  }
  function environment() {
    const showCity = city && !!avenues
    district.visible = showCity
    floor.visible = base.visible = !showCity
    scene.background = showCity ? blue : pale
    scene.fog = showCity ? fog : null
    if (late) {
      const [a, b] = data.daylight
      sun.position.copy(sun.target.position).add(new V(-a, 1, b).normalize().multiplyScalar(507))
      sun.intensity = 2.42
      sun.color.set(0xffdfa9)
      hemi.intensity = 1.04
    } else {
      sun.position.copy(sun.target.position).add(new V(-348, 343, 186))
      sun.intensity = 2.79
      sun.color.set(0xffedd8)
      hemi.intensity = 0.884
    }
    if (avenues) avenues.visible = trees
    hasFineShadow = false
    shadows.needsUpdate = true
    motion()
    delayDetail()
  }
  function loadFine() {
    if (dense || nativeJob || nativeFailed || !quality || !trees) return
    nativeJob = readModel('garden', 'CAMPUS_GARDEN')
      .then((buf) => {
        dense = makeNative(buf, placement)
        dense.visible = false
        scene.add(dense)
        canvas.dataset.understory = String(dense.userData.plants)
        if (active && quality && trees && still) {
          dirty = true
          request()
        }
      })
      .catch(() => {
        nativeFailed = true
        if (active) notice('未找到精细花丛与绿篱，已使用轻量版。')
        if (active && still) notify('standard')
      })
  }
  async function changeCity(v) {
    city = v
    environment()
    if (city && !cityJob) {
      cityJob = readModel('district', 'DISTRICT_GLB')
        .then((buf) => assemble(buf, district, null, textures))
        .then((l) => {
          avenues = l[1]
          batches.push(...prepareBatches(l))
          environment()
        })
        .catch((err) => {
          city = false
          cityJob = null
          environment()
          throw err
        })
    }
    if (city) await cityJob
  }
  function resize() {
    if (!active) return
    const nw = Math.max(1, host.clientWidth),
      nh = Math.max(1, host.clientHeight)
    if (w === nw && h === nh) {
      dirty = true
      request()
      return
    }
    w = nw
    h = nh
    camera.aspect = w / h
    camera.fov = (2 * Math.atan(Math.max(0.315, 0.492 / camera.aspect))) / rad
    updateProjection()
    motion()
    delayDetail()
  }
  function updateProjection() {
    const off = document.body.classList.contains('clean') ? 0 : Math.min(46, h * 0.052)
    camera.setViewOffset(w, h, 0, off, w, h)
  }
  function draw() {
    const high = still && quality && trees && !!dense
    const detail = still
    const maxPixels = detail ? 5720000 : city ? budget * 0.79 : budget
    const r = Math.min(
      detail ? Math.max(1.3, Math.min(devicePixelRatio || 1, 2.1)) : 1.32,
      Math.sqrt(maxPixels / (w * h)),
    )
    const ww = Math.round(w * r),
      hh = Math.round(h * r)
    if (canvas.width !== ww || canvas.height !== hh) renderer.setSize(ww, hh, false)
    const distance = controls.getDistance()
    camera.near = clamp(distance * 0.021, 0.084, 12)
    updateProjection()
    camera.updateMatrixWorld()
    if (fog) {
      fog.near = Math.max(60, distance * 0.72)
      fog.far = Math.max(936, distance * 3.03)
    }
    landscaping.visible = trees
    proxy.visible = trees && !high
    if (dense) dense.visible = high
    water?.prepare(renderer, scene, camera, detail, (mirror) => {
      const full = retainAll()
      if (high) cullPlants(dense, mirror, full)
      updateBatches(batches, mirror, full, false)
    })
    if (high && !hasFineShadow) shadows.needsUpdate = true
    const full = retainAll()
    if (high) {
      cullPlants(dense, camera, full)
      hasFineShadow = true
    }
    updateBatches(batches, camera, full || (!city && distance > 535), !still && distance > 178)
    renderer.render(scene, camera)
    const d = camera.getWorldDirection(new V())
    onView({
      yaw: Math.atan2(d.x, -d.z) / rad,
      zoom: targetDist / distance,
      eye: camera.position.toArray(),
      project: toScreen,
      spinning: autoSpin,
      distance,
    })
    notify(
      !still
        ? 'motion'
        : high
          ? 'native'
          : !quality && trees
            ? 'lite'
            : trees && !nativeFailed
              ? 'preparing'
              : 'standard',
    )
    if (still && quality && trees && !dense) loadFine()
  }
  function tick(time) {
    frame = 0
    if (!active) return
    inTick = true
    const dt = time - lastFrame
    if (!still && dt > 0 && dt < 100) {
      overload = Math.max(0, overload + (dt > 26 ? 1 : -0.45))
      if (overload > 9 && budget > 980000) {
        budget *= 0.79
        overload = 0
      }
    }
    lastFrame = time
    if (transition) {
      const a = transition
      const t = clamp((time - a.start) / a.ms, 0, 1),
        k = t * t * (3 - 2 * t)
      controls.target.lerpVectors(a.p0, a.p1, k)
      const altitude = a.e0 + (a.e1 - a.e0) * k
      const r = a.d0 + (a.d1 - a.d0) * k
      const v = unit(a.a0 + a.turn * k, altitude).multiplyScalar(r)
      v.y += Math.sin(Math.PI * k) * a.arc
      camera.position.copy(controls.target).add(v)
      if (t === 1) transition = null
      dirty = true
    }
    if (autoSpin) {
      const p = camera.position.clone().sub(controls.target)
      p.applyAxisAngle(new V(0, 1, 0), 0.000125 * Math.min(dt, 42))
      camera.position.copy(controls.target).add(p)
      still = false
      dirty = true
    }
    controls.target.y = clamp(controls.target.y, -4, 64)
    controls.update()
    if (dirty) {
      draw()
      dirty = false
      if (!still) delayDetail()
    }
    inTick = false
    // Damping may require another frame even after the last physical pointer event.
    if (transition || autoSpin || (!still && time - touched < 36)) request()
  }
  function cancelInertia() {
    transition = null
    autoSpin = false
    controls.enableDamping = false
    controls.update()
    controls.enableDamping = true
  }
  function focus(p, d, a, e, instant = false) {
    cancelInertia()
    const off = camera.position.clone().sub(controls.target)
    const a0 = Math.atan2(off.x, off.z)
    if (instant || reduceMotion()) {
      controls.target.copy(p)
      camera.position.copy(p).add(unit(a, e).multiplyScalar(d))
      controls.update()
    } else {
      const travel = controls.target.distanceTo(p)
      transition = {
        p0: controls.target.clone(),
        p1: p,
        d0: off.length(),
        d1: d,
        a0,
        turn: spinDelta(a0, a),
        e0: Math.atan2(off.y, Math.hypot(off.x, off.z)),
        e1: e,
        arc: Math.min(75, travel * 0.24),
        start: performance.now(),
        ms: clamp(335 + travel * 1.55, 380, 830),
      }
    }
    motion()
    delayDetail()
  }
  function locate(p, immediate = false, top = false) {
    current = p
    const { id, raw } = p
    const [, , , x, y, z, r, a, e] = raw
    targetDist = r * scale * (id === 'all' ? 1.102 : 1)
    const pivot =
      id === 'all'
        ? new V(17, top ? 4 : -3, top ? -124 : -97).multiplyScalar(scale)
        : new V(x, z, -y).multiplyScalar(scale)
    focus(pivot, targetDist, top ? 0 : a * rad, top ? 89.5 * rad : e * rad, immediate)
  }
  function rotate(north = false, top = false) {
    const off = camera.position.clone().sub(controls.target)
    focus(
      controls.target.clone(),
      off.length(),
      north ? 0 : Math.atan2(off.x, off.z),
      top ? 89.5 * rad : Math.atan2(off.y, Math.hypot(off.x, off.z)),
    )
  }
  function zoom(factor) {
    cancelInertia()
    const q = camera.position.clone().sub(controls.target)
    camera.position.copy(controls.target).add(q.multiplyScalar(1 / factor))
    controls.update()
    motion()
  }
  controls.addEventListener('change', motion)
  controls.addEventListener('start', () => {
    transition = null
    interacting = true
    autoSpin = false
    controls.dampingFactor = 0.21
  })
  controls.addEventListener('end', () => {
    interacting = false
    controls.dampingFactor = 0.36
    delayDetail()
  })
  let pinch = 1
  canvas.addEventListener('gesturestart', (e) => {
    pinch = 1
    e.preventDefault()
  })
  canvas.addEventListener('gesturechange', (e) => {
    e.preventDefault()
    if (e.scale > 0) {
      zoom(e.scale / pinch)
      pinch = e.scale
    }
  })
  canvas.addEventListener('dblclick', (event) => {
    const rect = canvas.getBoundingClientRect(),
      ray = new T.Raycaster()
    ray.setFromCamera(
      {
        x: (2 * (event.clientX - rect.left)) / rect.width - 1,
        y: 1 - (2 * (event.clientY - rect.top)) / rect.height,
      },
      camera,
    )
    const hit = ray.intersectObjects(building.children, false).find((q) => q.point.y > -0.8)
    if (!hit) return
    const p = hit.point
    const nearest = places
      .slice(1)
      .map((a) => [a, Math.hypot(a.raw[3] * scale - p.x, a.raw[4] * scale + p.z)])
      .sort((a, b) => a[1] - b[1])[0]
    if (nearest[1] < 42 && nearest[0] !== current && controls.getDistance() > 85) {
      onSelect(nearest[0].id)
      return
    }
    const q = camera.position.clone().sub(controls.target)
    focus(
      p,
      clamp(q.length() * 0.48, 5, 68),
      Math.atan2(q.x, q.z),
      Math.max(0.28, Math.atan2(q.y, Math.hypot(q.x, q.z))),
    )
  })
  const observer = new ResizeObserver(resize)
  observer.observe(host)
  canvas.addEventListener('webglcontextlost', (e) => {
    e.preventDefault()
    hide()
    fail('三维显示已暂停。请刷新恢复，或切换到高清原图。')
  })
  host.replaceChildren(canvas)
  function hide() {
    canResume = active && !transition && still
    active = false
    transition = null
    autoSpin = false
    interacting = false
    clearTimeout(settleTimer)
    if (frame) cancelAnimationFrame(frame)
    frame = 0
  }
  async function show(p) {
    const first = !active
    active = true
    resize()
    if (first && canResume && current === p) {
      dirty = true
      request()
      if (!still) delayDetail()
    } else locate(p, first)
    await raf()
  }
  return {
    show,
    hide,
    resize,
    zoom,
    reset() {
      locate(current)
    },
    top() {
      rotate(true, true)
    },
    north() {
      rotate(true)
    },
    quality(v) {
      quality = v
      environment()
    },
    trees(v) {
      trees = v
      environment()
    },
    late(v) {
      late = v
      environment()
    },
    city: changeCity,
    spin() {
      autoSpin = !autoSpin
      motion()
      delayDetail()
    },
    pause() {
      if (autoSpin) {
        autoSpin = false
        motion()
        delayDetail()
      }
    },
  }
}
