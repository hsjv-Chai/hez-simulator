import * as T from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { MeshoptDecoder } from 'meshoptimizer/meshopt_decoder.module.js'
import { reflectionLayer, addSprayReflection } from '../../src/reflections.js'
import { meadow } from './shore.js'

const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
const nextFrame = () => new Promise(requestAnimationFrame)

// Both the campus chunks and the independent views are self-contained.
// Cancel the network transfer before decoding if the visitor moves on.
export async function readModel(url, signal) {
  const response = await fetch(url, { signal })
  if (!response.ok) throw Error(url + ' ' + response.status)
  const bytes = await response.arrayBuffer()
  signal?.throwIfAborted()
  const scene = (await loader.parseAsync(bytes, '')).scene
  signal?.throwIfAborted()
  return scene
}

function repeated(high, low, material, compact) {
  const { matrices, reach, limit = Infinity } = high.userData
  const copies = matrices.map(([a, b, c, x, d, e, f, y, g, h, i, z]) =>
    new T.Matrix4().set(a, c, -b, x, g, i, -h, z, -d, -f, e, -y, 0, 0, 0, 1),
  )
  const group = new T.Group()
  const views = []
  for (const src of [high, low]) {
    if (!src) continue
    const mesh = new T.InstancedMesh(src.geometry, material, copies.length)
    mesh.layers.enable(reflectionLayer)
    mesh.name = src.name
    mesh.matrixAutoUpdate = false
    const data = copies.map((mat) => mat.clone().multiply(src.matrix))
    data.forEach((m, i) => mesh.setMatrixAt(i, m))
    mesh.computeBoundingSphere()
    group.add(mesh)
    views.push({ mesh, data })
  }
  // A ball pit is culled as a single small box. Testing thousands of
  // individual balls would re-upload most matrices every time we turn.
  if (high.userData.fixed) return group
  const a = views[0],
    b = views[1]
  // A single chair visible in the back row should not submit the entire
  // auditorium. Only rewrite a buffer when the set of copies has changed.
  const volumes = a.data.map((m, i) => {
    const bounds = high.geometry.boundingSphere.clone().applyMatrix4(m)
    if (b) bounds.union(low.geometry.boundingSphere.clone().applyMatrix4(b.data[i]))
    return bounds
  })
  const choices = new Uint8Array(volumes.length).fill(255)
  const threshold = (reach * (compact ? 0.76 : 1)) ** 2
  group.userData.cull = (frustum, camera) => {
    let changed = false
    for (let i = 0; i < volumes.length; i++) {
      const box = volumes[i]
      const distance = camera.distanceToSquared(box.center)
      const choice =
        distance > limit * limit || !frustum.intersectsSphere(box) ? 0 : !b || distance <= threshold ? 1 : 2
      if (choices[i] !== choice) {
        changed = true
        choices[i] = choice
      }
    }
    if (!changed) return
    for (const { mesh } of views) mesh.count = 0
    for (let i = 0; i < choices.length; i++)
      if (choices[i]) {
        const target = views[choices[i] - 1]
        target.mesh.setMatrixAt(target.mesh.count++, target.data[i])
      }
    for (const { mesh } of views) {
      mesh.visible = !!mesh.count
      mesh.instanceMatrix.needsUpdate = true
    }
  }
  return group
}

export function modelLoader(scene, materials, waters, compact) {
  if (typeof Worker !== 'undefined') {
    try {
      MeshoptDecoder.useWorkers(1)
    } catch {
      /* inline decoder */
    }
  }
  const windowGlass = new T.MeshBasicMaterial({
    color: 0xa8ccc9,
    transparent: true,
    opacity: 0.135,
    depthWrite: false,
    side: T.DoubleSide,
    forceSinglePass: true,
  })
  const panes = []
  // A tower detail replaces its coarse stand-in only while it is drawn.
  // Eviction, failed downloads and returning from aerial mode are reversible.
  const towerDetails = new Map()
  async function load(key, signal) {
    const [source, bank] = await Promise.all([
      readModel(ASSETS + key + '.glb', signal),
      key === 'leaves-floor'
        ? fetch(ASSETS + 'lawn.json', { signal }).then((r) => {
            if (!r.ok) throw Error('lawn ' + r.status)
            return r.json()
          })
        : null,
    ])
    if (key !== 'core') await nextFrame()
    signal?.throwIfAborted()
    const root = new T.Group()
    const items = [...source.children]
    const lod = [],
      opaque = []
    const room = key.startsWith('room-')
    if (bank) lod.push(meadow(root, bank, materials.branch, compact))
    for (const mesh of items) {
      mesh.material.dispose()
      mesh.material = materials.static
      // Static batches use the exact accessor bounds emitted by the packer.
      // A tight per-copy sphere is only needed for repeated furniture.
      if (!mesh.geometry.boundingSphere || mesh.name.startsWith('inst-')) mesh.geometry.computeBoundingSphere()
      if (!mesh.geometry.boundingBox) mesh.geometry.computeBoundingBox()
      mesh.updateMatrix()
      mesh.matrixAutoUpdate = false
    }
    for (const mesh of items) {
      const name = mesh.name
      if (name.endsWith('-far')) continue
      if (name.startsWith('inst-')) {
        const objects = repeated(
          mesh,
          items.find((g) => g.name === name + '-far'),
          materials[mesh.userData.surface] || materials.static,
          compact,
        )
        if (!room) for (const item of objects.children) item.layers.disable(reflectionLayer)
        root.add(objects)
        if (objects.userData.cull) lod.push(objects.userData.cull)
        continue
      }
      if (name.startsWith('mirror-')) {
        const part = waters[name.slice(7)]
        part.mesh = mesh
        mesh.material = part.material
      } else {
        if (name.startsWith('pane-')) panes.push(mesh)
        if (name.startsWith('glass-')) mesh.material = windowGlass
        else if (name === 'spray') addSprayReflection(mesh)
        else if (!name.startsWith('near-') && !name.startsWith('district') && !key.startsWith('detail-'))
          mesh.layers.enable(reflectionLayer)
        opaque.push({
          mesh,
          box: mesh.geometry.boundingBox.clone().applyMatrix4(mesh.matrix),
          fallback: name.startsWith('fallback-') ? name.slice(9) : null,
        })
      }
      root.add(mesh)
    }
    root.name = key
    root.userData.solid = opaque
    root.userData.lod = lod
    root.visible = !room
    root.matrixAutoUpdate = false
    scene.add(root)
    if (key.startsWith('tower-')) towerDetails.set(key, root)
    return { root, lod }
  }
  function dispose(block) {
    const root = block.root
    if (towerDetails.get(root.name) === root) towerDetails.delete(root.name)
    root.removeFromParent()
    root.traverse((o) => {
      if (o.isInstancedMesh) o.dispose()
      if (o.geometry) o.geometry.dispose()
      if (o.name.startsWith('mirror-')) {
        const w = waters[o.name.slice(7)]
        if (w?.mesh === o) w.mesh = null
      }
    })
    block.lod.length = 0
  }
  // At most one active and one warm interior. In-flight area changes must
  // never reveal a half-loaded room or displace the active one.
  const rooms = new Map()
  let active = null,
    retained = null,
    stamp = 0
  function prune() {
    const ready = [...rooms.entries()]
      .filter(([k, v]) => k !== active && k !== retained && v.block)
      .sort((a, b) => b[1].seen - a[1].seen)
    for (const [k, v] of ready.slice(compact || retained ? 0 : 1)) {
      dispose(v.block)
      rooms.delete(k)
    }
  }
  function prepare(house, signal) {
    if (!house) return Promise.resolve()
    const item = rooms.get(house)
    if (item && (item.block || !item.signal.aborted)) {
      item.seen = ++stamp
      return item.promise
    }
    const entry = { seen: ++stamp, signal }
    rooms.set(house, entry)
    entry.promise = load('room-' + house, signal)
      .then((block) => {
        entry.block = block
      })
      .catch((e) => {
        if (rooms.get(house) === entry) rooms.delete(house)
        throw e
      })
    return entry.promise
  }
  function activate(house, returnTo) {
    active = house || null
    // An aerial detour temporarily hides the interior. Keep its buffers
    // until the visitor lands, including on devices with no warm cache.
    retained = returnTo || null
    for (const [k, v] of rooms) if (v.block) v.block.root.visible = k === active
    for (const pane of panes) {
      pane.material = pane.name === 'pane-' + active ? windowGlass : materials.static
      pane.layers.enable(reflectionLayer)
    }
    materials.uniforms.interior.value = active ? 1 : 0
    prune()
  }
  // Three's sphere around a 54 m street tile can surround the eye even if
  // the entire façade lies behind it. Test the exact world AABB separately
  // for the cropped mirror camera and for the main eye.
  function cull(frustum, position, mirror, moving) {
    for (const group of scene.children) {
      const list = group.userData.solid
      if (!list || !group.visible) continue
      const near = group.name.startsWith('near-'),
        area = group.name.startsWith('area-')
      if (mirror && (near || group.name === 'city' || group.name.startsWith('leaves-'))) continue
      for (const select of group.userData.lod) select(frustum, position)
      const distance = mirror
        ? area
          ? moving
            ? 24
            : 41
          : 160
        : moving
          ? near
            ? active
              ? 8
              : 20
            : area
              ? active
                ? 32
                : 76
              : Infinity
          : Infinity
      for (const { mesh, box, fallback } of list) {
        const range = mesh.name === 'outer-fountain' && position.y < 50 ? 75 : distance
        mesh.visible =
          (!fallback || !towerDetails.get(fallback)?.visible) &&
          frustum.intersectsBox(box) &&
          (range === Infinity || box.distanceToPoint(position) < range)
      }
    }
  }
  return {
    load,
    prepare,
    activate,
    dispose,
    cull,
    inactive: prune,
  }
}
