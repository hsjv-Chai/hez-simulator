// A detached scene has no reliable address or route on the campus map.
// Give it its own camera and draw on demand while the walk is paused.
import * as T from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { readModel } from './models.js'
import { finishFile } from './finishes.js'
import { finishShader } from './finishShader.js'

const $ = (id) => document.getElementById(id)
const rad = 180 / Math.PI
const compact = matchMedia('(pointer:coarse)').matches

// These models have their own coordinate system and orbit camera. Share
// the finish IDs and lighting response, excluding campus-specific masks.
function useFinishes(material, renderer, draw) {
  const finishMap = { value: null },
    finishZone = { value: new T.Vector2() }
  const button = $('studyFinish')
  let request, texture
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, { finishMap, finishZone })
    shader.vertexShader =
      `
      attribute vec2 _surface;
      varying vec3 world;
      flat varying float finishId;
      flat varying float kind;
    ` +
      shader.vertexShader.replace(
        '#include <project_vertex>',
        `
      #include <project_vertex>
      world=(modelMatrix*vec4(transformed,1.)).xyz;
      finishId=_surface.y;
      kind=_surface.x;
    `,
      )
    shader.fragmentShader = shader.fragmentShader
      .replace(
        '#include <common>',
        `
        #include <common>
        varying vec3 world;
        flat varying float kind;
        const float detailBias=-.3;
        const vec3 sunDir=normalize(vec3(-.55,.87,.65));
        ${finishShader}
      `,
      )
      .replace(
        '#include <opaque_fragment>',
        `
        if (finishZone.y>0.) {
          vec3 n=inverseTransformDirection(normal,viewMatrix);
          vec3 ray=cameraPosition-world;
          vec2 coord=abs(n.y)>.7 ? world.xz : vec2(dot(world.xz,normalize(vec2(n.z,-n.x)+.0001)),world.y);
          vec3 base=outgoingLight;
          finishSurface(int(kind+.5),n,normalize(ray),coord,.34,length(ray),base,outgoingLight);
        }
        #include <opaque_fragment>
      `,
      )
  }
  function apply(enabled) {
    const active = !!texture && enabled
    finishMap.value = active ? texture : null
    finishZone.value.set(4, active ? 1 : 0)
    button.setAttribute('aria-pressed', String(active))
    button.textContent = active ? '增强材质' : '原版材质'
    button.disabled = false
    draw()
  }
  return {
    update(state) {
      button.hidden = !state.hd || !!navigator.connection?.saveData
      if (button.hidden || !state.finishes || texture) return apply(!button.hidden && state.finishes)
      button.disabled = true
      button.textContent = '加载材质'
      const pending = (request = new T.TextureLoader().loadAsync(DETAILS + finishFile(compact)))
      pending
        .then((t) => {
          if (pending !== request) return t.dispose()
          texture = t
          texture.anisotropy = Math.min(4, renderer.capabilities.getMaxAnisotropy())
          apply(state.finishes)
        })
        .catch(() => {
          if (pending === request) {
            apply(false)
            button.disabled = true
          }
        })
    },
    clear(reuse) {
      request = finishMap.value = null
      if (!reuse) {
        texture?.dispose()
        texture = null
      }
      button.hidden = true
    },
  }
}

// The north stair contains three levels and several adjoining rooms. Keep
// the envelope permanently, with a bounded set of nearby detail batches.
function studyDetails(model, url, entries, solid, refresh) {
  const records = entries.map(({ file, bounds: [x, y, r, t, z, h], faces }) => ({
    url: new URL(file + '.glb', new URL(url, document.baseURI)),
    box: new T.Box3(new T.Vector3(x, z, -t), new T.Vector3(r, h, -y)),
    faces,
  }))
  const limit = compact ? 280000 : 510000
  let pending = 0,
    queue = []
  function pump() {
    while (pending < 2 && queue.length) {
      const item = queue.shift()
      const controller = (item.request = new AbortController())
      pending++
      readModel(item.url, controller.signal)
        .then((block) => {
          if (controller.signal.aborted) return
          for (const part of block.children) {
            part.material.dispose()
            part.material = solid
            part.castShadow = part.receiveShadow = true
          }
          item.block = block
          model.add(block)
          refresh()
        })
        .catch(() => {
          if (!controller.signal.aborted) item.retry = performance.now() + 5000
        })
        .finally(() => {
          if (item.request === controller) item.request = null
          pending--
          pump()
        })
    }
    if (model.parent) $('studyCanvas').dataset.loading = String(pending + queue.length)
  }
  return (eye, at) => {
    queue = []
    for (const item of records)
      item.distance = eye ? Math.min(item.box.distanceToPoint(eye), item.box.distanceToPoint(at)) : Infinity
    records.sort((a, b) => a.distance - b.distance)
    let cost = 0
    for (const item of records) {
      if (item.distance < 17 && cost + item.faces <= limit) {
        cost += item.faces
        if (!item.block && !item.request && !(performance.now() < item.retry)) queue.push(item)
      } else {
        item.request?.abort()
        item.request = null
        if (item.block) {
          item.block.removeFromParent()
          for (const part of item.block.children) part.geometry.dispose()
          item.block = null
          if (eye) refresh()
        }
      }
    }
    pump()
  }
}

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
  sun.shadow.mapSize.setScalar(compact ? 1024 : 2048)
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
  const finishes = useFinishes(solid, renderer, draw)
  let model, horizontal, aspect, roll, frame, details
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
  controls.addEventListener('end', () => details?.(camera.position, controls.target))
  canvas.addEventListener('webglcontextrestored', () => {
    renderer.shadowMap.needsUpdate = true
    draw()
  })
  function clear(reuse = false) {
    delete canvas.dataset.rendered
    details?.()
    details = null
    finishes.clear(reuse)
    if (model) {
      if (frame) cancelAnimationFrame(frame)
      frame = 0
      scene.remove(model)
      for (const part of model.children) part.geometry.dispose()
      model = null
      renderer.renderLists.dispose()
    }
    // Keep the shared texture and shadow target only between two studies.
    // A cancelled switch can close the viewer while model is already null.
    if (reuse) {
      renderer.clear()
      return
    }
    sun.shadow.map?.dispose()
    sun.shadow.map = null
    renderer.setSize(1, 1, false)
  }
  function mount(source, view, state) {
    model = source
    canvas.dataset.loading = '0'
    model.name = view.id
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
    const data = model.children.find((m) => m.userData.cameras).userData
    if (data.details?.length)
      details = studyDetails(model, view.url, data.details, solid, () => {
        renderer.shadowMap.needsUpdate = true
        draw()
      })
    finishes.update(state)
    return data.cameras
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
    details?.(camera.position, controls.target)
    resize()
  }
  return { mount, aim, clear, finishes }
}

export function studyViewer(state, requestDraw) {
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
  const toggle = $('studyFinish')
  toggle.onclick = () => {
    state.finishes = !state.finishes
    stage.finishes.update(state)
    requestDraw()
  }
  // Dragging the model or switching cameras can leave focus on the
  // document. Keep B scoped to the open, visible study in that case.
  document.addEventListener('keydown', (e) => {
    if (
      e.code !== 'KeyB' ||
      e.altKey ||
      e.metaKey ||
      e.ctrlKey ||
      !$('atlas').open ||
      panel.hidden ||
      toggle.hidden
    )
      return
    e.preventDefault()
    e.stopPropagation()
    if (!e.repeat) toggle.click()
  })
  function detach(reuse) {
    controller?.abort()
    controller = null
    stage?.clear(reuse)
    shots = []
  }
  function hide() {
    detach(false)
    panel.hidden = true
  }
  async function show(view) {
    detach(true)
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
      shots = stage.mount(source, view, state)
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
