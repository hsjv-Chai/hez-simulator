// Local WebGL viewer. Decodes only the packed, non-interleaved glTF layout
// created by portable.py. The public GLB itself uses standard glTF 2.0.
import * as T from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js'
import { gunzipSync } from 'fflate'

const aspect = 2304 / 1215
const radians = T.MathUtils.degToRad
const V = T.Vector3
const deg = T.MathUtils.radToDeg
const clamp = T.MathUtils.clamp
const pause = () => new Promise((resolve) => requestAnimationFrame(resolve))
async function decompress(text) {
  let compressed
  if (Uint8Array.fromBase64) compressed = Uint8Array.fromBase64(text)
  else {
    const raw = atob(text)
    compressed = new Uint8Array(raw.length)
    for (let i = 0; i < raw.length; i++) compressed[i] = raw.charCodeAt(i)
  }
  if ('DecompressionStream' in window) {
    try {
      const stream = new Blob([compressed]).stream().pipeThrough(new DecompressionStream('gzip'))
      return await new Response(stream).arrayBuffer()
    } catch {}
  }
  return gunzipSync(compressed).buffer
}
async function imageTexture(blob) {
  let image
  try {
    image = await createImageBitmap(blob, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' })
  } catch {
    image = new Image()
    const src = URL.createObjectURL(blob)
    try {
      image.src = src
      await image.decode()
    } finally {
      URL.revokeObjectURL(src)
    }
  }
  const t = new T.Texture(image)
  t.colorSpace = T.SRGBColorSpace
  t.flipY = false
  t.wrapS = t.wrapT = T.RepeatWrapping
  t.anisotropy = 4
  t.needsUpdate = true
  return t
}
async function assemble(buf, into) {
  const dv = new DataView(buf)
  if (dv.getUint32(0, true) !== 0x46546c67 || dv.getUint32(4, true) !== 2) throw Error('Invalid GLB')
  const size = dv.getUint32(12, true),
    start = 28 + size
  const file = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 20, size)))
  const { nodes, images, bufferViews, accessors, meshes, materials, scenes } = file
  const pics = await Promise.all(
    images.map((img) => {
      const v = bufferViews[img.bufferView]
      return imageTexture(
        new Blob([new Uint8Array(buf, start + v.byteOffset, v.byteLength)], { type: img.mimeType }),
      )
    }),
  )
  const palette = materials.map((def) => {
    const pbr = def.pbrMetallicRoughness
    const tex = pbr.baseColorTexture
    const material = new T.MeshStandardMaterial({
      name: def.name,
      map: tex ? pics[file.textures[tex.index].source] : null,
      vertexColors: true,
      metalness: pbr.metallicFactor,
      roughness: pbr.roughnessFactor,
      side: T.DoubleSide,
      alphaTest: def.alphaMode === 'MASK' ? (def.alphaCutoff ?? 0.5) : 0,
      shadowSide: T.DoubleSide,
    })
    if (def.extras?.key === 'foliage' || def.extras?.key === 'spray') {
      material.color.setRGB(0.84, 0.93, 0.92)
      material.roughness = 0.76
    }
    if (def.extras?.key === 'metal') material.envMapIntensity = 1.46
    return material
  })
  const types = { 5126: Float32Array, 5125: Uint32Array, 5123: Uint16Array, 5121: Uint8Array }
  const attrs = { POSITION: 'position', NORMAL: 'normal', COLOR_0: 'color', TEXCOORD_0: 'uv' }
  const data = (index) => {
    const a = accessors[index],
      v = bufferViews[a.bufferView]
    const span = { VEC2: 2, VEC3: 3, VEC4: 4, SCALAR: 1 }[a.type]
    return new T.BufferAttribute(
      new types[a.componentType](buf, start + v.byteOffset + (a.byteOffset || 0), a.count * span),
      span,
      !!a.normalized,
    )
  }
  const instances = new Map()
  function collect(i, parent, layer) {
    const node = nodes[i]
    if (node.extras?.zone?.startsWith('11 ') || node.extras?.zone?.includes('街树')) layer = 1
    if (node.extras?.zone?.startsWith('13 ')) layer = 2
    const m = new T.Matrix4()
      .compose(
        new V(...(node.translation || [0, 0, 0])),
        new T.Quaternion(...(node.rotation || [0, 0, 0, 1])),
        new V(...(node.scale || [1, 1, 1])),
      )
      .premultiply(parent)
    if (node.mesh != null) {
      const key = node.mesh + '_' + layer
      if (!instances.has(key)) instances.set(key, { layer, list: [], index: node.mesh })
      instances.get(key).list.push(m)
    }
    node.children?.forEach((k) => collect(k, m, layer))
  }
  const layers = [new T.Group(), new T.Group(), new T.Group()]
  into.add(...layers)
  scenes[0].nodes.forEach((i) => collect(i, new T.Matrix4(), 0))
  const singles = new Map()
  function add(mesh, layer) {
    mesh.receiveShadow = mesh.castShadow = true
    mesh.matrixAutoUpdate = false
    mesh.updateMatrix()
    layers[layer].add(mesh)
  }
  for (const { index, list, layer } of instances.values()) {
    for (const p of meshes[index].primitives) {
      const geometry = new T.BufferGeometry()
      for (const [name, ac] of Object.entries(p.attributes)) geometry.setAttribute(attrs[name], data(ac))
      // A pre-bake test export can have a texture but no vertex tint yet.
      if (!geometry.hasAttribute('color')) {
        const c = new Uint8Array(geometry.getAttribute('position').count * 4)
        geometry.setAttribute('color', new T.BufferAttribute(c.fill(255), 4, true))
      }
      geometry.setIndex(data(p.indices))
      const m = palette[p.material]
      if (list.length > 1) {
        const model = new T.InstancedMesh(geometry, m, list.length)
        list.forEach((world, i) => model.setMatrixAt(i, world))
        model.computeBoundingSphere()
        add(model, layer)
      } else {
        const key = p.material + '_' + layer
        if (!singles.has(key)) singles.set(key, { layer, m, geos: [] })
        singles.get(key).geos.push(geometry.applyMatrix4(list[0]))
      }
    }
  }
  for (const { layer, m, geos } of singles.values()) {
    const merged = geos.length === 1 ? geos[0] : mergeGeometries(geos)
    merged.computeBoundingSphere()
    add(new T.Mesh(merged, m), layer)
  }
  return layers
}
function sky() {
  const w = 256,
    h = 128,
    d = new Float32Array(w * h * 4)
  for (let j = 0; j < h; j++)
    for (let i = 0; i < w; i++) {
      const a = (i * Math.PI * 2) / w,
        lat = (j / h - 0.5) * Math.PI
      const y = Math.sin(lat)
      const c =
        y < -0.01 ? new T.Color('#949087') : new T.Color('#ecf3f6').lerp(new T.Color('#76abd2'), Math.max(0, y))
      if (y < 0.16 + 0.021 * Math.sin(a * 82) && y > -0.06) c.lerp(new T.Color('#9da59c'), 0.53)
      if (y > 0.13 && Math.cos(a - 1.02) > 0.972) c.addScalar(1.36 * Math.max(0, 1 - Math.abs(y - 0.52) * 4))
      d.set([c.r, c.g, c.b, 1], 4 * (j * w + i))
    }
  const tex = new T.DataTexture(d, w, h, T.RGBAFormat, T.FloatType)
  tex.mapping = T.EquirectangularReflectionMapping
  tex.needsUpdate = true
  return tex
}
function getFlight(f) {
  return {
    ...f,
    points: f.points.map(([t, x, y, z, ...r]) => {
      const p = new V(x, y, z)
      const m = new T.Matrix4().makeBasis(
        new V(...r.slice(0, 3)),
        new V(...r.slice(3, 6)),
        new V(...r.slice(6)),
      )
      return { t, p, q: new T.Quaternion().setFromRotationMatrix(m).normalize() }
    }),
  }
}
window.loadCampus = async function ({ host, message, progress, arrival, getDistrict, onView = null }) {
  const S = window.SURVEY.scale
  const routes = window.SURVEY.flights.map(getFlight)
  const renderer = new T.WebGLRenderer({
    antialias: true,
    alpha: false,
    powerPreference: 'high-performance',
    logarithmicDepthBuffer: false,
  })
  const shadow = renderer.shadowMap
  shadow.enabled = true
  shadow.type = T.PCFSoftShadowMap
  shadow.autoUpdate = false
  shadow.needsUpdate = true
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera(37, 1, 0.123, 3300)
  const neutral = new T.Color('#d8dcdf'),
    filmBg = new T.Color('#bfd3de')
  scene.background = neutral
  const env = sky()
  scene.environment = env
  scene.environmentIntensity = 0.4
  const ambient = new T.HemisphereLight(0xe1efff, 0xefdec6, 0.956)
  const sun = new T.DirectionalLight(0xfff0df, 2.6)
  const target = sun.target
  target.position.set(7, 0, -118)
  sun.position.copy(target.position).add(new V(-292, 365, 170))
  sun.castShadow = true
  const res = Math.min(renderer.capabilities.maxTextureSize, innerWidth < 900 ? 2048 : 4096)
  sun.shadow.mapSize.set(res, res)
  const c = sun.shadow.camera
  Object.assign(c, { left: -285, right: 285, top: 269, bottom: -269, near: 120, far: 896 })
  c.updateProjectionMatrix()
  sun.shadow.bias = -0.000055
  sun.shadow.normalBias = 0.124
  sun.shadow.radius = 1.8
  const fill = new T.DirectionalLight(0xdbeaff, 0.348)
  fill.position.set(260, 182, -180)
  scene.add(ambient, sun, fill, target)
  const ground = new T.Mesh(new T.PlaneGeometry(4400, 4400), new T.ShadowMaterial({ opacity: 0.155 }))
  ground.rotation.x = -Math.PI / 2
  ground.position.y = -4.66
  ground.receiveShadow = true
  scene.add(ground)
  const controls = new OrbitControls(camera, renderer.domElement)
  controls.target.set(8, 4, -118)
  controls.cursor.copy(controls.target)
  controls.enableDamping = true
  controls.dampingFactor = 0.134
  controls.maxPolarAngle = 1.53
  controls.minPolarAngle = 0.012
  controls.minDistance = 3.6
  controls.maxDistance = 1820
  controls.maxTargetRadius = 377
  controls.zoomToCursor = true
  controls.screenSpacePanning = false
  controls.zoomSpeed = 1.21
  controls.rotateSpeed = 0.623
  const canvas = renderer.domElement
  canvas.setAttribute('aria-label', '杭州二中三维沙盘')
  message('正在解压本地模型')
  const buffer = await decompress(window.BINJIANG_GLB)
  window.BINJIANG_GLB = null
  message('正在装配建筑和植被')
  await pause()
  const [buildings, trees, base] = await assemble(buffer, scene)
  const surroundings = new T.Group()
  scene.add(surroundings)
  surroundings.visible = false
  let contextReady = false,
    incoming = null,
    city = false,
    avenues = null,
    late = false,
    measuring = false
  const haze = new T.Fog(0xb7cbd5, 163, 1116),
    nearHaze = new T.Fog(0xc0ced3, 372, 1712)
  function setEnvironment() {
    const enabled = city || !!flight
    const [dx, dy] = window.SURVEY.daylight
    if (flight || late) {
      sun.position.copy(target.position).add(new V(-dx, 1, dy).normalize().multiplyScalar(491))
      sun.color.set(0xffead5)
      sun.intensity = 2.23
      ambient.intensity = 1.21
    } else {
      sun.position.copy(target.position).add(new V(-292, 365, 170))
      sun.color.set(0xfff0df)
      sun.intensity = 2.6
      ambient.intensity = 0.956
    }
    surroundings.visible = enabled && contextReady
    base.visible = !surroundings.visible
    ground.visible = !surroundings.visible
    scene.background = enabled ? filmBg : neutral
    scene.fog = enabled ? (flight ? haze : nearHaze) : null
    if (avenues) avenues.visible = trees.visible
    shadow.needsUpdate = true
    mark()
  }
  async function district() {
    if (!incoming)
      incoming = (async () => {
        await getDistrict()
        const src = await decompress(window.DISTRICT_GLB)
        window.DISTRICT_GLB = null
        const data = await assemble(src, surroundings)
        avenues = data[1]
        contextReady = true
        setEnvironment()
      })()
    return incoming
  }
  host.replaceChildren(canvas)
  let active = false,
    pending = 0,
    transition = null,
    width = 0,
    height = 0,
    flight = null,
    offset = 0,
    lastTime = 0,
    playing = false
  let current = window.SURVEY.places[0],
    dirty = true
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches
  function resize() {
    if (!active) return
    const rect = host.getBoundingClientRect()
    let w = Math.max(1, rect.width),
      h = Math.max(1, rect.height)
    if (flight) {
      w = Math.min(w, h * aspect)
      h = w / aspect
    }
    width = Math.round(w)
    height = Math.round(h)
    canvas.style.width = width + 'px'
    canvas.style.height = height + 'px'
    canvas.style.left = (rect.width - width) * 0.5 + 'px'
    canvas.style.top = (rect.height - height) * 0.5 + 'px'
    renderer.setPixelRatio(
      Math.min(1.91, Math.sqrt(3300000 / (width * height)), innerWidth < 880 ? 1.54 : 1.91),
    )
    renderer.setSize(width, height, false)
    camera.aspect = width / height
    setLens()
    dirty = true
    schedule()
  }
  function setLens() {
    camera.fov = flight
      ? deg(2 * Math.atan(1215 / (2 * flight.focal)))
      : deg(2 * Math.atan(Math.max(0.323, 0.488 / camera.aspect)))
    camera.updateProjectionMatrix()
  }
  function schedule() {
    if (active && !pending) pending = requestAnimationFrame(tick)
  }
  function mark() {
    dirty = true
    schedule()
  }
  function sample() {
    const pts = flight.points
    const index = pts.findIndex((p) => p.t >= offset)
    const a = pts[Math.max(0, index - 1)],
      b = pts[index < 0 ? pts.length - 1 : index]
    const t = a.t === b.t ? 0 : clamp((offset - a.t) / (b.t - a.t), 0, 1)
    camera.position.lerpVectors(a.p, b.p, t)
    camera.quaternion.slerpQuaternions(a.q, b.q, t)
    progress(flight, offset, playing)
  }
  function tick(time) {
    pending = 0
    if (!active) return
    if (flight) {
      if (playing) {
        if (lastTime) offset += Math.min(0.2, (time - lastTime) / 1000)
        const end = flight.points.at(-1).t
        if (offset >= end) {
          offset = end
          playing = false
        }
        lastTime = time
        dirty = true
      }
      if (dirty) sample()
    } else if (transition) {
      const f = transition,
        t = clamp((time - f.start) / f.duration, 0, 1),
        ease = t * t * (3 - 2 * t)
      camera.position.lerpVectors(f.eye, f.to, ease)
      camera.position.y += Math.sin(t * Math.PI) * f.arc
      controls.target.lerpVectors(f.from, f.goal, ease)
      controls.update()
      dirty = true
      if (t === 1) transition = null
    } else {
      const changed = controls.update()
      if (changed) dirty = true
      if (controls.target.y < -2 || controls.target.y > 68) controls.target.y = clamp(controls.target.y, 0, 64)
    }
    if (dirty) {
      if (!flight && city) {
        const d = controls.getDistance()
        nearHaze.near = Math.max(66, d * 0.724)
        nearHaze.far = Math.max(979, d * 3.12)
      }
      const clip = flight ? 0.19 : clamp(controls.getDistance() * 0.027, 0.105, 15)
      if (camera.near !== clip) {
        camera.near = clip
        camera.updateProjectionMatrix()
      }
      renderer.render(scene, camera)
      if (onView) onView(camera, controls.getDistance(), !!flight, width, height)
      dirty = false
    }
    if (transition || playing) schedule()
  }
  function exitFlight() {
    playing = false
    lastTime = 0
    flight = null
    controls.enabled = true
    setEnvironment()
    ground.material.opacity = 0.155
    host.style.background = ''
    resize()
  }
  function position(place, immediate = false, vertical = false) {
    const was = !!flight
    if (was) exitFlight()
    current = place
    const [, , , x, y, z, d, a, e] = place
    const target =
      place[0] === 'all'
        ? new V(17 * S, (vertical ? 4 : -6) * S, (vertical ? -124 : -99) * S)
        : new V(x * S, z * S, -y * S)
    const h = radians(vertical ? 0 : a),
      v = radians(vertical ? 89 : e)
    const factor = place[0] === 'all' ? 1.061 : 1
    const eye = new V(Math.sin(h) * Math.cos(v), Math.sin(v), Math.cos(h) * Math.cos(v))
      .multiplyScalar(d * S * factor)
      .add(target)
    controls.enableDamping = false
    controls.update()
    controls.enableDamping = true
    if (immediate || reduce || was) {
      transition = null
      camera.position.copy(eye)
      controls.target.copy(target)
      controls.update()
      mark()
      return
    }
    transition = {
      start: performance.now(),
      duration: 825,
      eye: camera.position.clone(),
      to: eye,
      from: controls.target.clone(),
      goal: target,
      arc: Math.min(88, controls.target.distanceTo(target) * 0.24),
    }
    mark()
  }
  function take(id, t = 0, play = false) {
    const track = routes.find((f) => f.id == id)
    transition = null
    controls.enabled = false
    flight = track
    playing = play
    offset = clamp(+t, 0, track.points.at(-1).t)
    lastTime = 0
    setEnvironment()
    district().catch((e) => console.warn('街区图层未加载', e.message))
    ground.material.opacity = 0
    host.style.background = '#202b2c'
    resize()
    sample()
    mark()
  }
  controls.addEventListener('start', () => {
    transition = null
    mark()
  })
  controls.addEventListener('change', mark)
  // Distances are model-space distances. Ignore the showcase pedestal,
  // background and foreground vegetation when picking the campus surface.
  function pick(clientX, clientY) {
    if (flight) return null
    const b = canvas.getBoundingClientRect()
    const ray = new T.Raycaster()
    ray.setFromCamera(
      new T.Vector2((2 * (clientX - b.left)) / b.width - 1, 1 - (2 * (clientY - b.top)) / b.height),
      camera,
    )
    return ray.intersectObjects(buildings.children, false).find((p) => p.point.y > -0.82)
  }
  canvas.addEventListener('dblclick', (e) => {
    if (flight || measuring) return
    const hit = pick(e.clientX, e.clientY)
    if (!hit) return
    const near = window.SURVEY.places
      .slice(1)
      .map((p) => [p, Math.hypot(p[3] - hit.point.x / S, p[4] + hit.point.z / S)])
      .sort((a, b) => a[1] - b[1])[0]
    if (near[1] < 43) {
      arrival(near[0][0])
      return
    }
    const p = hit.point.clone(),
      d = camera.position.clone().sub(controls.target).normalize().multiplyScalar(63)
    transition = {
      start: performance.now(),
      duration: 555,
      eye: camera.position.clone(),
      from: controls.target.clone(),
      goal: p,
      to: p.clone().add(d),
      arc: 11,
    }
    mark()
  })
  const observer = new ResizeObserver(resize)
  observer.observe(host)
  document.addEventListener('visibilitychange', () => {
    lastTime = 0
    if (!document.hidden) mark()
  })
  canvas.addEventListener('webglcontextrestored', () => {
    shadow.needsUpdate = true
    mark()
  })
  return {
    show(p) {
      active = true
      resize()
      position(p, true)
      mark()
    },
    hide() {
      active = false
      playing = false
      transition = null
      lastTime = 0
      if (pending) {
        cancelAnimationFrame(pending)
        pending = 0
      }
    },
    position,
    resize,
    take,
    mark,
    pick(x, y) {
      return pick(x, y)?.point.clone() || null
    },
    survey(yes) {
      measuring = yes
    },
    late(yes) {
      late = yes
      setEnvironment()
    },
    north() {
      if (flight) return
      transition = null
      const p = camera.position.clone().sub(controls.target)
      camera.position.copy(controls.target).add(new V(0, p.y, Math.hypot(p.x, p.z)))
      controls.update()
      mark()
    },
    plants(yes) {
      trees.visible = yes
      if (avenues) avenues.visible = yes
      shadow.needsUpdate = true
      mark()
    },
    async district(yes) {
      city = yes
      setEnvironment()
      if (yes) await district()
    },
    home() {
      position(current, true)
    },
    top() {
      position(current, false, true)
    },
    scale(inc) {
      if (flight) return
      transition = null
      const d = camera.position
        .clone()
        .sub(controls.target)
        .multiplyScalar(inc > 0 ? 0.71 : 1 / 0.71)
      camera.position.copy(controls.target).add(d)
      controls.update()
      mark()
    },
    scrub(t) {
      if (flight) {
        offset = clamp(+t, 0, flight.points.at(-1).t)
        playing = false
        lastTime = 0
        mark()
      }
    },
    toggle() {
      if (!flight) return
      if (offset >= flight.points.at(-1).t) offset = 0
      playing = !playing
      lastTime = 0
      mark()
    },
  }
}
