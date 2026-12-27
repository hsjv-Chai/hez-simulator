import * as T from 'three'

// Only the sky, façades, vegetation silhouettes and major pool objects
// participate in the reflection pass. The main camera stays on layer 0.
export const reflectionLayer = 1
export const poolLevel = 0.424
export const wallLevel = 0.2506

// The exported spray mesh also contains the white stones and nozzle ring.
// Share the original vertex buffers and use a smaller, reflection-only index.
export function addSprayReflection(mesh) {
  const { index, attributes } = mesh.geometry
  const { position, _surface } = attributes
  const keep = []
  for (let i = 0; i < index.count; i += 3) {
    const a = index.getX(i),
      b = index.getX(i + 1),
      c = index.getX(i + 2)
    const p = position.getY(a),
      q = position.getY(b),
      r = position.getY(c)
    const top = Math.max(p, q, r)
    if (top * mesh.scale.y + mesh.position.y < poolLevel) continue
    // Material 8 includes both the falling sheet and thousands of tiny droplets.
    if (_surface.getX(a) === 8 && (top - Math.min(p, q, r)) * mesh.scale.y < 0.02) continue
    keep.push(a, b, c)
  }
  const geometry = new T.BufferGeometry()
  for (const [name, attr] of Object.entries(attributes)) geometry.setAttribute(name, attr)
  geometry.setIndex(keep)
  geometry.boundingSphere = mesh.geometry.boundingSphere
  const proxy = new T.Mesh(geometry, mesh.material)
  proxy.layers.set(reflectionLayer)
  proxy.matrixAutoUpdate = false
  mesh.add(proxy)
}

// A horizontal rectangle clipped by six frustum planes has at most ten
// corners. Reuse this scratch space for both pools, even while walking.
const points = () => Array.from({ length: 10 }, () => new T.Vector3())
const corners = points(),
  scratch = points()
function footprint(bounds, height, frustum) {
  const { min, max } = bounds
  let src = corners,
    dst = scratch,
    count = 4
  src[0].set(min.x, height, min.z)
  src[1].set(min.x, height, max.z)
  src[2].set(max.x, height, max.z)
  src[3].set(max.x, height, min.z)
  for (const plane of frustum.planes) {
    let n = 0,
      prev = src[count - 1],
      start = plane.distanceToPoint(prev)
    for (let i = 0; i < count; i++) {
      const end = plane.distanceToPoint(src[i])
      const inside = end >= 0
      if (inside !== start >= 0) dst[n++].lerpVectors(prev, src[i], start / (start - end))
      if (end >= 0) dst[n++].copy(src[i])
      prev = src[i]
      start = end
    }
    if (n < 3) return 0
    count = n
    const tmp = src
    src = dst
    dst = tmp
  }
  // Six swaps return the visible patch in corners.
  return count
}

// Capture a slightly wider area than the visible water. When just looking
// around, the reflected eye is fixed. Its cached image can be reprojected
// exactly until a new part of the surface enters view. Translation always
// needs new parallax, so it is captured before drawing that same main frame.
export function createMirror(bounds, height, texture, matrix, fastSize, stillSize) {
  const eye = new T.PerspectiveCamera()
  const fast = new T.WebGLRenderTarget(...fastSize)
  const still = new T.WebGLRenderTarget(...stillSize)
  const origin = new T.Vector3()
  const clip = new T.Vector3()
  const crop = new T.Matrix4()
  const vp = new T.Matrix4()
  let current = null
  function covers(count) {
    for (let i = 0; i < count; i++) {
      clip.copy(corners[i]).applyMatrix4(matrix.value)
      if (Math.abs(clip.x) > 0.95 || Math.abs(clip.y) > 0.95 || Math.abs(clip.z) > 1) return false
    }
    return true
  }
  function update(camera, frustum, moving, render) {
    const count = footprint(bounds, height, frustum)
    if (!count) return false
    if (
      current &&
      (moving || current === still) &&
      origin.equals(camera.position) &&
      eye.aspect === camera.aspect &&
      eye.fov === camera.fov &&
      covers(count)
    )
      return true

    eye.copy(camera)
    eye.layers.set(reflectionLayer)
    eye.position.y = 2 * height - camera.position.y
    eye.rotation.x = -camera.rotation.x
    eye.updateMatrixWorld()
    vp.multiplyMatrices(eye.projectionMatrix, eye.matrixWorldInverse)

    // Spend the available texels on the patch itself. The guard band
    // accommodates the ripple offsets and brief changes in heading.
    let left = 1,
      right = -1,
      bottom = 1,
      top = -1
    for (let i = 0; i < count; i++) {
      clip.copy(corners[i]).applyMatrix4(vp)
      left = Math.min(left, clip.x)
      right = Math.max(right, clip.x)
      bottom = Math.min(bottom, clip.y)
      top = Math.max(top, clip.y)
    }
    const sx = 2 / (right - left + 0.34),
      sy = 2 / (top - bottom + 0.26)
    crop.makeScale(sx, sy, 1)
    crop.setPosition(-sx * (right + left) * 0.5, -sy * (top + bottom) * 0.5, 0)
    eye.projectionMatrix.premultiply(crop)
    eye.projectionMatrixInverse.copy(eye.projectionMatrix).invert()
    current = moving ? fast : still
    render(eye, current, height)
    texture.value = current.texture
    matrix.value.multiplyMatrices(eye.projectionMatrix, eye.matrixWorldInverse)
    origin.copy(camera.position)
    return true
  }
  return {
    update,
    invalidate() {
      current = null
    },
  }
}
