import * as T from 'three'
import { makeSurfaces, sun } from '../../src/surfaces.js'
import { textures } from '../../src/world.js'
import { reflectionLayer } from '../../src/reflections.js'
import { landscape } from './garden.js'
import { towerInk } from './ink.js'
import { waterSystem } from './water.js'
import { glassMaps } from './glass.js'
import { finishMaps } from './finishes.js'
import { finishShader } from './finishShader.js'
import { modelLoader } from './models.js'
import { stream } from './stream.js'
import chunks from '../assets/chunks.json'
import panels from '../assets/panels.json'

const loader = new T.TextureLoader()

// Uploading an <img> to WebGL can still force a synchronous decode.
// Decode the glass and material atlases directly from their WebP bytes
// instead. Keep them available for a context restore until disposal.
async function loadAtlas(url) {
  if (typeof createImageBitmap !== 'function') return loader.loadAsync(url)
  const response = await fetch(url)
  if (!response.ok) throw Error(url + ' ' + response.status)
  const bytes = await response.blob()
  let image
  try {
    // WebGL ignores UNPACK_FLIP_Y_WEBGL for ImageBitmap sources.
    image = await createImageBitmap(bytes, {
      imageOrientation: 'flipY',
      premultiplyAlpha: 'none',
      colorSpaceConversion: 'none',
    })
  } catch {
    // Some clients implement only a subset of the bitmap decoders.
    const local = URL.createObjectURL(bytes)
    try {
      return await loader.loadAsync(local)
    } finally {
      URL.revokeObjectURL(local)
    }
  }
  const texture = new T.Texture(image)
  texture.flipY = false
  texture.needsUpdate = true
  texture.addEventListener('dispose', () => image.close())
  return texture
}

// These shaders only sample .r. Store a single channel, including the mip chain.
function scalarMap(texture) {
  texture.format = T.RedFormat
  texture.unpackAlignment = 1
}
async function json(name) {
  const r = await fetch(ASSETS + name + '.json')
  if (!r.ok) throw Error(name + ' ' + r.status)
  return r.json()
}

function bakeShadow(renderer, core, uniforms, compact) {
  const size = Math.min(compact ? 2048 : 4096, renderer.capabilities.maxTextureSize)
  const target = new T.WebGLRenderTarget(size, size, {
    depthTexture: new T.DepthTexture(size, size, T.UnsignedIntType),
    format: T.RedFormat,
    minFilter: T.NearestFilter,
    magFilter: T.NearestFilter,
  })
  const light = new T.OrthographicCamera(-307, 307, 191, -191, 1, 760)
  const focus = new T.Vector3(18, 14, -130)
  light.position.copy(sun).multiplyScalar(380).add(focus)
  light.lookAt(focus)
  light.updateMatrixWorld()
  uniforms.sunSpace.value.multiplyMatrices(light.projectionMatrix, light.matrixWorldInverse)
  uniforms.texel.value = 1 / size
  const scene = new T.Scene()
  const opaque = new T.MeshBasicMaterial({ side: T.DoubleSide, colorWrite: false })
  for (const item of core.children) {
    if (!item.name.startsWith('outer-')) continue
    const cast = new T.Mesh(item.geometry, opaque)
    cast.matrix.copy(item.matrix)
    cast.matrixAutoUpdate = false
    scene.add(cast)
  }
  renderer.setRenderTarget(target)
  renderer.render(scene, light)
  renderer.setRenderTarget(null)
  uniforms.shadowTex.value = target.depthTexture
  opaque.dispose()
}

function signs(scene, requestDraw, anisotropy, renderer) {
  const entries = panels.map(({ id, points }) => {
    const geo = new T.BufferGeometry()
    geo.setAttribute('position', new T.Float32BufferAttribute(points, 3))
    geo.setAttribute('uv', new T.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 1, 1], 2))
    geo.setIndex([0, 1, 2, 2, 1, 3])
    geo.computeBoundingSphere()
    const obj = new T.Mesh(
      geo,
      new T.MeshBasicMaterial({
        side: T.DoubleSide,
        alphaTest: 0.38,
        polygonOffset: true,
        polygonOffsetFactor: -0.7,
        polygonOffsetUnits: -1,
      }),
    )
    obj.visible = false
    obj.matrixAutoUpdate = false
    scene.add(obj)
    return { id, obj, retry: 0 }
  })
  return (camera, settledHD) => {
    for (const r of entries) {
      const near =
        r.obj.geometry.boundingSphere.distanceToPoint(camera.position) < (r.id === 'runners' ? 94 : 56)
      const show = near && !!r.obj.material.map
      if (r.obj.visible !== show) {
        r.obj.visible = show
        requestDraw()
      }
      // The 3072 px track sign is behind the courtyard camera. It is
      // already downloaded but culled. Do its one-time upload while still
      // so the first turn doesn't have to decode and mip it mid-frame.
      if (settledHD && show && r.id === 'runners' && !r.warm) {
        renderer.initTexture(r.obj.material.map)
        renderer.compile(r.obj, camera, scene)
        r.warm = true
      }
      if (!near || r.obj.material.map || r.loading || performance.now() < r.retry) continue
      r.loading = true
      loader
        .loadAsync(ASSETS + r.id + '.webp')
        .then((t) => {
          t.colorSpace = T.SRGBColorSpace
          t.anisotropy = Math.min(8, anisotropy)
          r.obj.material.map = t
          r.obj.material.needsUpdate = true
          requestDraw()
        })
        .catch(() => {
          r.retry = performance.now() + 10000
        })
        .finally(() => {
          r.loading = false
        })
    }
  }
}

function refinement(materials, maps, anisotropy, compact, requestDraw, refresh) {
  const u = materials.uniforms
  const field = { url: ASSETS + 'field.webp' }
  const fieldHD = { url: DETAILS + 'field-hd.webp' }
  const vegetation = [
    { key: 'bark', url: DETAILS + 'bark-hd.webp', uniform: u.barkTex, enabled: u.hasBark },
    { key: 'grass', url: DETAILS + 'grass-hd.webp', uniform: u.grassTex, enabled: u.hasGrass },
  ]
  const surfaces = [
    ...vegetation,
    { key: 'brick', url: DETAILS + 'brick-hd.webp', uniform: u.brickTex },
    { key: 'grain', url: DETAILS + 'grain-hd.webp', uniform: u.grainTex },
  ]
  const glass = GLASS ? glassMaps(u, DETAILS) : null
  const finishes = finishMaps(u, DETAILS, anisotropy, compact)
  const items = FIELD ? [...surfaces, fieldHD] : surfaces
  const silver = { url: ASSETS + 'silver.webp' }
  let fetching = false
  function fetchDetail(hd, position, outdoors) {
    const local = outdoors && !navigator.connection?.saveData
    glass?.select(position, local)
    if (fetching) return
    const ready = (i) => !i.texture && (!i.retry || performance.now() > i.retry)
    const nearDrop =
      SILVER && ready(silver) && Math.hypot(position.x + 63.75, position.z + 88.25, position.y - 2.13) < 42
    const enhance = hd && !navigator.connection?.saveData
    let task
    if (nearDrop) task = silver
    else if (FIELD && ready(field)) task = field
    else if (glass && local && ready(glass.overview)) task = glass.overview
    else if (enhance) {
      task = finishes.next(ready) || items.find((i) => ready(i) && (outdoors || !vegetation.includes(i)))
      if (!task && local) task = glass?.next(ready)
    }
    if (!task) return
    fetching = true
    const request = task.install ? loadAtlas(task.url) : loader.loadAsync(task.url)
    request
      .then((t) => {
        if (task.uniform) {
          scalarMap(t)
          t.wrapS = t.wrapT = T.RepeatWrapping
        }
        if (task === silver) {
          t.wrapS = T.RepeatWrapping
          t.colorSpace = T.SRGBColorSpace
          u.silver.value = t
        }
        if (task.install) task.install(t)
        else {
          t.anisotropy = Math.min(compact ? 8 : 16, anisotropy)
          task.texture = t
        }
        // A window in a water reflection uses only the base map. Loading
        // its close-up detail must not invalidate a stationary mirror.
        if (!task.texture) return
        if (task.mainOnly) requestDraw()
        else refresh()
      })
      .catch(() => {
        task.retry = performance.now() + 30000
        if (task.mainOnly) requestDraw()
      })
      .finally(() => {
        fetching = false
      })
  }
  let applied
  function apply(hd, moving) {
    glass?.apply(hd)
    u.detailBias.value = hd && !moving ? -0.3 : 0
    if (moving && hd) return false
    let change = hd !== applied
    applied = hd
    const light = (hd && fieldHD.texture) || field.texture || null
    if (light !== u.campusLight.value) {
      u.campusLight.value = light
      u.hasCampusLight.value = light ? 1 : 0
      change = true
    }
    for (const i of surfaces) {
      const t = (hd && i.texture) || maps[i.key] || null
      if (i.uniform.value !== t) {
        i.uniform.value = t
        if (i.enabled) i.enabled.value = !!t
        change = true
      }
    }
    return change
  }
  return { fetchDetail, apply, finishes }
}

export async function createWorld(renderer, requestDraw, compact) {
  const aniso = renderer.capabilities.getMaxAnisotropy()
  const scene = new T.Scene()
  const materials = makeSurfaces({}, true, finishShader)
  const u = materials.uniforms
  const water = waterSystem(compact, materials)
  const models = modelLoader(scene, materials, water.waters, compact)
  // Generate the foliage atlas while the larger geometry transfer and
  // worker decode are still in flight.
  const [core, { images, plantsGroup }] = await Promise.all([
    models.load('core'),
    Promise.all([textures(ASSETS, aniso, { leafAtlas: false }), json('trees'), json('plants')]).then(
      ([images, trees, plants]) => {
        materials.sky.uniforms.canvasSky.value = images.sky
        scalarMap(images.grain)
        scalarMap(images.brick)
        for (const key of ['grain', 'brick', 'light']) u[key + 'Tex'].value = images[key]
        u.probe.value = images.probe
        u.silver.value = u.campusSky.value = images.sky
        u.waveTex.value = images.grain
        return { images, plantsGroup: landscape(renderer, trees, plants, materials, compact) }
      },
    ),
  ])
  bakeShadow(renderer, core.root, u, compact)

  const sky = new T.Mesh(new T.PlaneGeometry(2, 2), materials.sky)
  sky.renderOrder = -1000
  sky.frustumCulled = false
  sky.layers.enable(reflectionLayer)
  const ground = new T.Mesh(
    new T.PlaneGeometry(1900, 1900),
    new T.MeshBasicMaterial({ color: new T.Color(0.77, 0.831, 0.835) }),
  )
  ground.rotation.x = -Math.PI * 0.5
  ground.position.y = -0.46
  const destination = new T.Mesh(
    new T.RingGeometry(0.24, 0.37, 40),
    new T.MeshBasicMaterial({ color: 0xffedac, transparent: true, opacity: 0.92, depthWrite: false }),
  )
  destination.rotation.x = -Math.PI / 2
  destination.visible = false
  scene.add(sky, ground, plantsGroup.group, destination)

  const refresh = () => {
    water.invalidate()
    requestDraw()
  }
  const detail = refinement(materials, images, aniso, compact, requestDraw, refresh)
  const ink = towerInk(scene, requestDraw, aniso)
  const decals = signs(scene, requestDraw, aniso, renderer)
  const tiles = stream(chunks, compact, models.load, models.dispose, refresh)
  let house = null
  let floor = ''
  function activate(view, grid, returnTo) {
    house = view?.house || null
    models.activate(house, returnTo)
    ink.activate(house, returnTo)
    const next = house ? grid.level || view.id : ''
    if (next !== floor) {
      floor = next
      u.contact.value?.dispose()
      u.contact.value = null
      u.contactRect.value.set(0, 0, 0, 0)
      if (next)
        loader
          .loadAsync(ASSETS + 'contact-' + next + '.webp')
          .then((t) => {
            if (floor !== next) {
              t.dispose()
              return
            }
            const { x, y, w, h, step } = grid
            t.format = T.RGFormat
            t.unpackAlignment = 1
            t.anisotropy = Math.min(4, aniso)
            u.contact.value?.dispose()
            u.contact.value = t
            u.contactRect.value.set(x - step * 0.5, y - step * 0.5, w * step, h * step)
            refresh()
          })
          .catch(() => {
            /* the vertex lighting remains usable */
          })
    }
    refresh()
  }
  const identity = new T.Matrix4()
  const frustum = new T.Frustum()
  const mirrorView = new T.Frustum()
  let walking = false
  function setSky(eye) {
    materials.sky.uniforms.cameraWorld.value.copy(eye.matrixWorld)
    materials.sky.uniforms.inverseProjection.value.copy(eye.projectionMatrixInverse)
  }
  function capture(eye, target, height) {
    u.reflection.value = height
    mirrorView.setFromProjectionMatrix(identity.multiplyMatrices(eye.projectionMatrix, eye.matrixWorldInverse))
    models.cull(mirrorView, eye.position, true, walking)
    setSky(eye)
    renderer.setRenderTarget(target)
    plantsGroup.mirrorDetail(true)
    try {
      renderer.render(scene, eye)
    } finally {
      plantsGroup.mirrorDetail(false)
    }
  }
  function draw(camera, now, moving, hd, air, finishes) {
    walking = moving
    detail.finishes.apply(floor, air, finishes, navigator.connection?.saveData)
    if (detail.apply(hd, moving)) water.invalidate()
    camera.updateMatrixWorld()
    frustum.setFromProjectionMatrix(
      identity.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse),
    )
    plantsGroup.group.visible = floor !== 'hall' && floor !== 'lecture'
    if (plantsGroup.group.visible && plantsGroup.update(camera.position)) water.invalidate()
    u.time.value = now * 0.001
    const wet = water.update(camera, frustum, moving, capture, house, air)
    if (u.reflection.value) {
      renderer.setRenderTarget(null)
      u.reflection.value = 0
    }
    models.cull(frustum, camera.position, false, moving)
    setSky(camera)
    // The sky quad already sits on the far plane. In detailed views shade
    // only the sky pixels left uncovered by opaque geometry.
    if (u.finishZone.value.x > 0) {
      sky.material.depthTest = true
      sky.renderOrder = 1000
    }
    renderer.render(scene, camera)
    sky.material.depthTest = false
    sky.renderOrder = -1000
    return wet
  }
  function target(p, z = 0) {
    destination.visible = !!p
    if (p) destination.position.set(p.x, z + 0.05, -p.y)
    requestDraw()
  }
  return {
    draw,
    finishStatus: detail.finishes.status,
    refresh,
    target,
    prepare: models.prepare,
    prune: models.inactive,
    pause: tiles.pause,
    status: () => ink.status(tiles.status()),
    activate,
    stream(p, hd, moving, air, camera) {
      tiles.update(p, moving, air)
      ink.update(p.eye)
      decals(camera, hd && u.finishZone.value.x > 0)
      detail.fetchDetail(hd, camera.position, !house && !air)
    },
  }
}
