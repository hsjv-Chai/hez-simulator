import * as T from 'three'

const tau = Math.PI * 2
function patch(x, y, entire = false) {
  const pos = [],
    uv = [],
    tri = []
  const w = entire ? 144 : 24,
    h = entire ? 72 : 24
  for (let j = 0; j <= h; j++) {
    const t = j / h,
      polar = Math.PI * (entire ? t : (y + t) / 4)
    for (let i = 0; i <= w; i++) {
      const s = i / w,
        yaw = (entire ? s - 0.5 : (x + s) / 8 - 0.5) * tau
      pos.push(
        50 * Math.sin(polar) * Math.sin(yaw),
        50 * Math.cos(polar),
        -50 * Math.sin(polar) * Math.cos(yaw),
      )
      if (entire) uv.push(s, 1 - t)
      else uv.push((2 + s * 1024) / 1028, 1 - (2 + t * 1024) / 1028)
      if (i < w && j < h) {
        const k = j * (w + 1) + i
        tri.push(k, k + 1, k + w + 1, k + 1, k + w + 2, k + w + 1)
      }
    }
  }
  const g = new T.BufferGeometry()
  g.setAttribute('position', new T.Float32BufferAttribute(pos, 3))
  g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2))
  g.setIndex(tri)
  const mesh = new T.Mesh(
    g,
    new T.MeshBasicMaterial({ side: T.DoubleSide, depthTest: false, depthWrite: false }),
  )
  mesh.frustumCulled = false
  mesh.renderOrder = entire ? -1 : 0
  mesh.visible = false
  return mesh
}

function removeMap(mesh) {
  mesh.material.map?.dispose()
  mesh.material.map = null
  mesh.visible = false
}

// Determine visible longitude/latitude cells by unprojecting through the actual
// camera. Sampling the viewport also handles wrapping at the south meridian.
function wanted(camera) {
  const dir = new T.Vector3(),
    cells = new Map()
  const nx = 32,
    ny = 24
  for (let j = 0; j <= ny; j++)
    for (let i = 0; i <= nx; i++) {
      const x = (i / nx) * 2 - 1,
        y = (j / ny) * 2 - 1
      dir.set(x, y, 0.5).unproject(camera).normalize()
      const col = Math.floor((Math.atan2(dir.x, -dir.z) / tau + 0.5) * 8) % 8
      const row = Math.min(3, Math.floor((Math.acos(Math.max(-1, Math.min(1, dir.y))) / Math.PI) * 4))
      const k = 8 * row + col,
        d = x * x + y * y
      if (!cells.has(k) || d < cells.get(k)) cells.set(k, d)
    }
  return [...cells.keys()].sort((a, b) => cells.get(a) - cells.get(b))
}

export function panorama(renderer, assets, requestDraw, onError, compact) {
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera()
  const background = patch(0, 0, true)
  const pieces = Array.from({ length: 32 }, (_, i) => patch(i % 8, i >> 3))
  scene.add(background, ...pieces)
  const loader = new T.TextureLoader()
  const pending = new Set(),
    lastSeen = new Map(),
    failed = new Set()
  let transfers = new AbortController(),
    switching = false,
    folder = '',
    visible = [],
    stamp = 0
  const budget = compact ? 10 : 14
  function apply(mesh, texture) {
    texture.colorSpace = T.SRGBColorSpace
    texture.anisotropy = 2
    mesh.material.map = texture
    mesh.material.needsUpdate = true
    mesh.visible = true
    requestDraw()
  }
  // Changing an <img> source does not stop the transfer in all browsers.
  // Use one abortable group per station and keep the decoded image path
  // identical for the preview and all the patches.
  async function download(path, signal) {
    const response = await fetch(path, { signal })
    if (!response.ok) throw Error(path + ' ' + response.status)
    const blob = await response.blob()
    signal.throwIfAborted()
    const url = URL.createObjectURL(blob)
    try {
      return await loader.loadAsync(url)
    } finally {
      URL.revokeObjectURL(url)
    }
  }
  function pump() {
    if (switching) return
    const { signal } = transfers
    for (const i of visible) {
      if (pending.size >= 2) return
      if (pieces[i].visible || pending.has(i) || failed.has(i)) continue
      pending.add(i)
      download(folder + '/' + (i % 8) + '-' + (i >> 3) + '.webp', signal)
        .then((texture) => {
          if (signal.aborted) return texture.dispose()
          apply(pieces[i], texture)
          lastSeen.set(i, stamp)
          while (lastSeen.size > Math.max(budget, visible.length)) {
            const coldest = [...lastSeen.keys()]
              .filter((k) => !visible.includes(k))
              .sort((a, b) => lastSeen.get(a) - lastSeen.get(b))[0]
            if (coldest == null) break
            removeMap(pieces[coldest])
            lastSeen.delete(coldest)
          }
        })
        .catch(() => {
          if (!signal.aborted) {
            if (!failed.size) onError('部分高清图块暂不可用，继续显示预览')
            failed.add(i)
          }
        })
        .finally(() => {
          if (!signal.aborted) {
            pending.delete(i)
            pump()
          }
        })
    }
  }
  function cancel() {
    transfers.abort()
    transfers = new AbortController()
    pending.clear()
    switching = false
  }
  function release() {
    folder = ''
    visible = []
    failed.clear()
    lastSeen.clear()
    for (const mesh of [background, ...pieces]) removeMap(mesh)
  }
  function clear() {
    cancel()
    release()
  }
  async function load(id) {
    // A panorama-only visit may have no walking scene in memory. Keep the
    // last good view until the replacement preview has actually decoded.
    const dir = (typeof assets === 'function' ? assets(id) : assets) + 'pano/' + id
    cancel()
    const { signal } = transfers
    switching = true
    try {
      // A reset or another selection in the same turn can supersede this
      // camera before the browser needs to start a network request.
      await Promise.resolve()
      if (signal.aborted) return false
      const texture = await download(dir + '/preview.webp', signal)
      if (signal.aborted) {
        texture.dispose()
        return false
      }
      release()
      folder = dir
      apply(background, texture)
      return true
    } catch (e) {
      if (!signal.aborted) throw e
      return false
    } finally {
      if (!signal.aborted) switching = false
    }
  }
  function draw(source, paused = false) {
    camera.copy(source)
    camera.position.set(0, 0, 0)
    camera.updateMatrixWorld()
    stamp++
    visible = wanted(camera)
    for (const i of visible) if (lastSeen.has(i)) lastSeen.set(i, stamp)
    if (!paused) pump()
    renderer.render(scene, camera)
  }
  return { load, draw, clear, cancel }
}
