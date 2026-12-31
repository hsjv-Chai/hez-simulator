// A detached scene has no reliable address or route on the campus map.
// Give it its own camera and draw on demand while the walk is paused.
import * as T from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { readModel } from './models.js'

const $ = (id) => document.getElementById(id)
const rad = 180 / Math.PI

function createStage(canvas) {
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: true })
  renderer.shadowMap.enabled = true
  renderer.shadowMap.autoUpdate = false
  renderer.shadowMap.type = T.PCFShadowMap
  const scene = new T.Scene()
  const camera = new T.PerspectiveCamera(50, 1, 0.025, 300)
  const controls = new OrbitControls(camera, canvas)
  controls.enablePan = false
  controls.zoomSpeed = 0.75
  controls.rotateSpeed = 0.54
  const sun = new T.DirectionalLight(0xfff0db, 2.7)
  sun.castShadow = true
  sun.shadow.mapSize.setScalar(matchMedia('(pointer:coarse)').matches ? 1024 : 2048)
  sun.shadow.bias = -0.00025
  scene.add(sun, sun.target, new T.HemisphereLight(0xf6fbff, 0xd6c7b9, 2.55))
  const solid = new T.MeshLambertMaterial({ vertexColors: true, side: T.DoubleSide })
  const glass = new T.MeshBasicMaterial({
    color: 0x609398,
    transparent: true,
    opacity: 0.32,
    side: T.DoubleSide,
    forceSinglePass: true,
    depthWrite: false,
  })
  const luminous = new T.MeshBasicMaterial({ vertexColors: true })
  let model, horizontal, aspect, roll, frame
  function draw() {
    if (!model || frame) return
    frame = requestAnimationFrame(() => {
      frame = 0
      if (!model) return
      // OrbitControls keeps a level horizon. Apply the source camera's
      // small roll to this frame only, without feeding it back into orbit.
      camera.rotateZ(roll)
      renderer.render(scene, camera)
      camera.rotateZ(-roll)
      canvas.dataset.rendered = String(model.name)
    })
  }
  function resize() {
    if (!model || !canvas.clientWidth || !canvas.clientHeight) return
    const w = canvas.clientWidth,
      h = canvas.clientHeight
    const scale = Math.min(window.devicePixelRatio, 2, Math.sqrt(1800000 / (w * h)))
    const width = Math.round(w * scale),
      height = Math.round(h * scale)
    if (canvas.width !== width || canvas.height !== height) renderer.setSize(width, height, false)
    camera.aspect = w / h
    camera.fov = 2 * rad * Math.atan(Math.tan(horizontal / 2) / Math.min(aspect, camera.aspect))
    camera.updateProjectionMatrix()
    draw()
  }
  new ResizeObserver(resize).observe(canvas)
  controls.addEventListener('change', draw)
  canvas.addEventListener('webglcontextrestored', () => {
    renderer.shadowMap.needsUpdate = true
    draw()
  })
  function clear() {
    delete canvas.dataset.rendered
    if (!model) return
    if (frame) cancelAnimationFrame(frame)
    frame = 0
    scene.remove(model)
    for (const part of model.children) part.geometry.dispose()
    model = null
    // Leave the context available for the next visit, but don't hold a
    // 2048² colour and depth target during the rest of the campus walk.
    sun.shadow.map?.dispose()
    sun.shadow.map = null
    renderer.renderLists.dispose()
    renderer.setSize(1, 1, false)
  }
  function mount(source, id) {
    model = source
    model.name = id
    for (const part of model.children) {
      part.material.dispose()
      const pane = part.name.startsWith('glass-')
      part.material = pane ? glass : part.name.startsWith('bulbs-') ? luminous : solid
      part.castShadow = part.receiveShadow = !pane
    }
    scene.add(model)
    const { center, radius } = new T.Box3().setFromObject(model).getBoundingSphere(new T.Sphere())
    sun.target.position.copy(center)
    sun.position
      .set(-0.55, 0.87, 0.65)
      .normalize()
      .multiplyScalar(radius * 2)
      .add(center)
    Object.assign(sun.shadow.camera, {
      left: -radius,
      right: radius,
      top: radius,
      bottom: -radius,
      far: 4 * radius,
    })
    sun.shadow.camera.updateProjectionMatrix()
    sun.shadow.normalBias = radius * 0.0008
    renderer.shadowMap.needsUpdate = true
    return model.children.find((m) => m.userData.cameras).userData.cameras
  }
  function aim([, x, y, z, yaw, pitch, fov, distance, ratio, tilt]) {
    horizontal = fov
    aspect = ratio
    roll = tilt
    camera.position.set(x, z, -y)
    camera.rotation.set(pitch, -yaw, 0, 'YXZ')
    camera.getWorldDirection(controls.target).multiplyScalar(distance).add(camera.position)
    controls.minDistance = Math.max(0.06, distance * 0.08)
    controls.maxDistance = Math.max(8, distance * 2.5)
    controls.update()
    resize()
  }
  return { mount, aim, clear }
}

export function studyViewer() {
  const panel = $('study'),
    status = $('studyStatus'),
    canvas = $('studyCanvas')
  const prev = $('studyPrev'),
    next = $('studyNext'),
    reset = $('studyReset')
  let controller,
    stage,
    shots = [],
    index
  function aim(position) {
    if (!shots.length) return
    index = (position + shots.length) % shots.length
    stage.aim(shots[index])
    const count = shots.length > 1 ? ' · ' + (index + 1) + ' / ' + shots.length : ''
    $('studyAngle').textContent = shots[index][0] + count
  }
  prev.onclick = () => aim(index - 1)
  next.onclick = () => aim(index + 1)
  reset.onclick = () => aim(index)
  function hide() {
    controller?.abort()
    controller = null
    stage?.clear()
    shots = []
    panel.hidden = true
  }
  async function show(view) {
    hide()
    controller = new AbortController()
    const { signal } = controller
    panel.hidden = false
    $('studyName').textContent = view.name
    $('studyAngle').textContent = ''
    status.hidden = false
    status.textContent = '正在载入局部模型…'
    prev.hidden = next.hidden = false
    prev.disabled = next.disabled = reset.disabled = true
    try {
      const source = await readModel(view.url + '.glb', signal)
      if (signal.aborted) return
      stage ??= createStage(canvas)
      shots = stage.mount(source, view.id)
      prev.hidden = next.hidden = shots.length === 1
      aim(0)
      prev.disabled = next.disabled = reset.disabled = false
      status.hidden = true
    } catch (error) {
      if (signal.aborted) return
      stage?.clear()
      status.textContent = '加载失败，可重新选择此处重试。'
      console.warn('Local model', view.id, error)
    }
  }
  return { show, hide }
}
