import * as T from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { MeshoptDecoder } from 'meshoptimizer/meshopt_decoder.module.js'
import { makeSurfaces, sun } from './surfaces.js'
import { garden } from './foliage.js'
import { addSprayReflection, createMirror, poolLevel, reflectionLayer, wallLevel } from './reflections.js'

const texLoader = new T.TextureLoader()
const worldLoader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
const tick = () => new Promise((resolve) => requestAnimationFrame(resolve))

export async function textures(base, anisotropy, { leafAtlas = true } = {}) {
  const out = {}
  const maps = ['sky', 'grain', 'brick', 'probe', 'light']
  if (leafAtlas) maps.push('leaves')
  await Promise.all(
    maps.map(async (key) => {
      const t = await texLoader.loadAsync(base + key + '.webp')
      if (['sky', 'probe', 'leaves'].includes(key)) t.colorSpace = T.SRGBColorSpace
      if (key === 'leaves') t.flipY = false
      if (key === 'sky' || key === 'probe') t.wrapS = T.RepeatWrapping
      if (key === 'brick' || key === 'grain') t.wrapT = t.wrapS = T.RepeatWrapping
      if (['grain', 'brick', 'light'].includes(key)) t.anisotropy = Math.min(8, anisotropy)
      out[key] = t
    }),
  )
  return out
}

export async function createWorld(renderer, base, requestDraw, compact) {
  if (typeof Worker !== 'undefined') {
    try {
      MeshoptDecoder.useWorkers(1)
    } catch {
      /* inline decoding remains available */
    }
  }
  const json = async (key) => {
    const r = await fetch(base + key + '.json')
    if (!r.ok) throw Error(key + ' ' + r.status)
    return r.json()
  }
  const anisotropy = renderer.capabilities.getMaxAnisotropy()
  const [model, maps, trees, plants] = await Promise.all([
    worldLoader.loadAsync(base + 'plaza.glb'),
    textures(base, anisotropy),
    json('trees'),
    json('plants'),
  ])
  const scene = new T.Scene()
  const materials = makeSurfaces(maps)
  const uniforms = materials.uniforms
  const sky = new T.Mesh(new T.PlaneGeometry(2, 2), materials.sky)
  sky.renderOrder = -1000
  sky.frustumCulled = false
  sky.layers.enable(reflectionLayer)
  const bodies = new T.Group()
  const water = new T.Group()
  function add(g) {
    for (const mesh of [...g.scene.children]) {
      mesh.material.dispose()
      mesh.material = materials[mesh.name] || materials.static
      if (['east', 'facade', 'gate', 'border', 'pool', 'horizon'].includes(mesh.name))
        mesh.layers.enable(reflectionLayer)
      mesh.updateMatrix()
      mesh.matrixAutoUpdate = false
      mesh.geometry.computeBoundingSphere()
      if (mesh.name === 'spray') addSprayReflection(mesh)
      ;(mesh.name === 'water' ? water : bodies).add(mesh)
    }
  }
  add(model)
  // Deep shadow behind the open portico and high windows. These occluders
  // replace the unseen court and hall without publishing rooms or other walkways.
  function backstop(x, y, z, w, h, rotation = 0) {
    const panel = new T.Mesh(
      new T.PlaneGeometry(w, h),
      new T.MeshBasicMaterial({ color: 0x262b2d, side: T.DoubleSide }),
    )
    panel.position.set(x, y, z)
    panel.rotation.y = rotation
    panel.layers.enable(reflectionLayer)
    bodies.add(panel)
  }
  backstop(-58.45, 4.17, -71.6, 30.3, 4.95, Math.PI / 4)
  backstop(54.4, 8.65, -47.4, 34.5, 14.1, -Math.PI / 2)
  backstop(0.2, 7.64, -87, 52, 14)
  const plantsGroup = garden(trees, plants, materials)
  for (const mesh of plantsGroup.children) {
    const { foliage, sprig } = mesh.userData
    if (foliage === 'flower' || (sprig && (foliage === 'bush' || foliage === 'hedge'))) continue
    mesh.layers.enable(reflectionLayer)
  }
  const destination = new T.Mesh(
    new T.RingGeometry(0.32, 0.46, 40),
    new T.MeshBasicMaterial({ color: 0xfff2c9, transparent: true, opacity: 0.9, depthWrite: false }),
  )
  destination.rotation.x = -Math.PI / 2
  destination.visible = false
  function target(point) {
    destination.visible = !!point
    if (point) destination.position.set(point.x, 0.127, -point.y)
  }
  const surroundings = new T.Mesh(new T.PlaneGeometry(610, 610), new T.MeshBasicMaterial({ color: 0xaba9a1 }))
  surroundings.rotation.x = -Math.PI / 2
  surroundings.position.y = -0.29
  scene.add(sky, bodies, plantsGroup, water, surroundings)

  // Static sun depth is populated once. The baked floor map additionally
  // includes indirect illumination and the original, denser tree canopies.
  const size = Math.min(compact ? 2048 : 4096, renderer.capabilities.maxTextureSize)
  const shadow = new T.WebGLRenderTarget(size, size, {
    depthTexture: new T.DepthTexture(size, size, T.UnsignedIntType),
    minFilter: T.NearestFilter,
    magFilter: T.NearestFilter,
  })
  const light = new T.OrthographicCamera(-85, 85, 59, -59, 2, 280)
  const focus = new T.Vector3(0, 7, -45)
  light.position.copy(sun).multiplyScalar(142).add(focus)
  light.lookAt(focus)
  light.updateMatrixWorld()
  uniforms.sunSpace.value.multiplyMatrices(light.projectionMatrix, light.matrixWorldInverse)
  uniforms.texel.value = 1 / size
  const override = new T.MeshBasicMaterial({ side: T.DoubleSide, colorWrite: false })
  scene.overrideMaterial = override
  water.visible = sky.visible = plantsGroup.visible = surroundings.visible = false
  renderer.setRenderTarget(shadow)
  renderer.render(scene, light)
  renderer.setRenderTarget(null)
  uniforms.shadowTex.value = shadow.depthTexture
  scene.overrideMaterial = null
  override.dispose()
  scene.add(destination)
  water.visible = sky.visible = plantsGroup.visible = surroundings.visible = true

  const identity = new T.Matrix4()
  const frustum = new T.Frustum()
  const basin = new T.Box3(new T.Vector3(-5.5, 0.34, -54.85), new T.Vector3(10.2, 0.55, -39.3))
  const wall = new T.Box3(new T.Vector3(-13.55, 0.22, -71), new T.Vector3(18.5, 0.32, -63))
  const poolMirror = createMirror(
    basin,
    poolLevel,
    uniforms.poolMirror,
    uniforms.poolMatrix,
    compact ? [320, 200] : [512, 320],
    compact ? [480, 300] : [1024, 640],
  )
  const wallMirror = createMirror(
    wall,
    wallLevel,
    uniforms.wallMirror,
    uniforms.wallMatrix,
    compact ? [192, 96] : [320, 128],
    compact ? [320, 160] : [512, 256],
  )
  function refresh() {
    poolMirror.invalidate()
    wallMirror.invalidate()
  }
  // Separate from the scene queue so that a slow optional WebP cannot
  // postpone the fountain or a newly visible inscription.
  const detail = ['brick', 'grain'].map((key) => ({ key, uniform: uniforms[key + 'Tex'] }))
  let fetching = false
  async function loadDetail() {
    if (fetching || navigator.connection?.saveData) return
    const item = detail.find((d) => !d.texture && (!d.retry || performance.now() > d.retry))
    if (!item) return
    fetching = true
    try {
      const t = await texLoader.loadAsync(DETAILS + item.key + '-hd.webp')
      t.wrapS = t.wrapT = T.RepeatWrapping
      t.anisotropy = Math.min(compact ? 8 : 16, anisotropy)
      item.texture = t
      requestDraw()
    } catch {
      item.retry = performance.now() + 30000
    } finally {
      fetching = false
    }
  }
  function setDetail(hd, moving) {
    uniforms.detailBias.value = hd && !moving ? -0.3 : 0
    // A request may have finished after the visitor started moving, switched
    // modes or disabled HD. Bind (and upload) the new map only at rest.
    if (moving && hd) return
    for (const { key, texture, uniform } of detail) {
      const next = hd && texture ? texture : maps[key]
      if (uniform.value === next) continue
      uniform.value = next
      refresh()
    }
  }
  let updating = false
  const extras = [
    { id: 'skyline', near: () => true },
    { id: 'fountain', near: (x, y) => Math.hypot(x - 2.42, y - 47) < 25 },
    { id: 'horizon', near: () => true },
    { id: 'inscriptions', near: (x, y, gate) => y < 33 || x < -21 || (gate && y < 43) },
    { id: 'terrace', near: (x) => x < 0 },
  ]
  async function stream({ x, y, yaw }, hd) {
    if (updating) return
    const gate = hd && Math.abs(yaw) > 120
    const part = extras.find((p) => !p.done && p.near(x, y, gate) && (!p.retry || performance.now() > p.retry))
    if (!part) {
      if (hd) loadDetail()
      return
    }
    updating = true
    try {
      if (part.id === 'horizon') {
        const band = await texLoader.loadAsync(base + 'horizon.webp')
        band.colorSpace = T.SRGBColorSpace
        band.wrapS = T.RepeatWrapping
        materials.sky.uniforms.horizon.value = band
        materials.sky.uniforms.hasHorizon.value = true
      } else {
        const glb = await worldLoader.loadAsync(base + part.id + '.glb')
        await tick()
        add(glb)
      }
      part.done = true
      refresh()
      requestDraw()
    } catch {
      part.retry = performance.now() + 10000
    } finally {
      updating = false
    }
  }
  function setSky(cam) {
    materials.sky.uniforms.cameraWorld.value.copy(cam.matrixWorld)
    materials.sky.uniforms.inverseProjection.value.copy(cam.projectionMatrixInverse)
  }
  function capture(eye, target, height) {
    uniforms.reflection.value = height
    setSky(eye)
    renderer.setRenderTarget(target)
    renderer.render(scene, eye)
  }
  function draw(camera, now, moving, hd) {
    setDetail(hd, moving)
    camera.updateMatrixWorld()
    frustum.setFromProjectionMatrix(
      identity.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse),
    )
    const poolVisible = frustum.intersectsBox(basin)
    const { x, z } = camera.position
    const distance = Math.hypot(x - 2.42, z + 47)
    for (const m of bodies.children) {
      if (m.name === 'spray') {
        const visible = poolVisible && distance < (moving ? 20 : 29)
        // The stone/nozzle mesh also changes detail when movement ends.
        if (visible !== m.visible) poolMirror.invalidate()
        m.visible = visible
      }
      if (m.name === 'gate-detail') m.visible = z > -43 || x < -12
      if (m.name === 'west-detail') m.visible = x < 6 && (!moving || x < -12)
    }
    for (const mesh of plantsGroup.children) {
      const sphere = mesh.boundingSphere
      const d = Math.hypot(sphere.center.x - x, sphere.center.z - z) - sphere.radius
      const shrub = mesh.userData.foliage
      mesh.visible = !mesh.userData.sprig || d < (shrub === 'flower' ? 24 : shrub === 'bush' ? 47 : 140)
    }
    uniforms.time.value = now / 1000
    const poolInView = poolMirror.update(camera, frustum, moving, capture)
    const wallInView = wallMirror.update(camera, frustum, moving, capture)
    if (uniforms.reflection.value) {
      renderer.setRenderTarget(null)
      uniforms.reflection.value = 0
    }
    water.visible = poolInView || wallInView
    setSky(camera)
    renderer.render(scene, camera)
    return water.visible
  }
  return {
    draw,
    stream,
    target,
    refresh,
  }
}
