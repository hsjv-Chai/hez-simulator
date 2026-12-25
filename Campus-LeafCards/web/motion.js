import * as T from 'three'
import { prepareBatches as prepareOriginal } from '../../campus-viewer/src/motion.js'

// The existing reduction lists target architecture and legacy ground cover.
// Keep complete trees in both the motion and the still pass.
export function prepareBatches(groups) {
  const batches = prepareOriginal(groups)
  for (const entry of batches) {
    const obj = entry.object
    if (obj.userData.tree) entry.reduced = null
    if (entry.spheres && obj.instanceColor) {
      entry.colors = obj.instanceColor.array.slice()
      obj.instanceColor.setUsage(T.DynamicDrawUsage)
    }
  }
  return batches
}

const frustum = new T.Frustum()
const combo = new T.Matrix4()

export function updateBatches(batches, camera, fullPass, quick) {
  if (process.env.TEST_NO_CULLING) fullPass = true
  frustum.setFromProjectionMatrix(combo.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse))
  for (const entry of batches) {
    const { object, original, reduced, transforms, colors, spheres } = entry
    if (!object.parent.visible || object.parent.parent?.visible === false) continue
    if (reduced) object.geometry = quick && !fullPass ? reduced : original
    if (!spheres) continue
    const matrix = object.instanceMatrix
    const tint = object.instanceColor
    // Restore all casters for the static shadow pass, including off-screen trees.
    if (fullPass) {
      if (!entry.all) {
        matrix.array.set(transforms)
        matrix.needsUpdate = true
        if (colors) {
          tint.array.set(colors)
          tint.needsUpdate = true
        }
        object.count = spheres.length
        entry.all = true
      }
      continue
    }
    // Positions and colors always come from the same immutable source index,
    // including when a reflection pass rearranges the instances before the main pass.
    let n = 0
    for (let i = 0; i < spheres.length; i++) {
      if (!frustum.intersectsSphere(spheres[i])) continue
      if (n !== i || !entry.all) {
        matrix.array.set(transforms.subarray(i * 16, i * 16 + 16), n * 16)
        if (colors) tint.array.set(colors.subarray(i * 3, i * 3 + 3), n * 3)
      }
      n++
    }
    if (n !== spheres.length || !entry.all) {
      matrix.needsUpdate = true
      if (colors) tint.needsUpdate = true
    }
    entry.all = n === spheres.length
    object.count = n
  }
}

// Three r180 increments info.render.frame between scene projection and shadow
// submission. WebGLObjects caches the shadow matrices at the *next* projection's
// frame number. Compacting immediately then draws a shorter prefix of stale data.
// Call once before every render, including a water reflection if present.
export function instancePass(shadowMap) {
  let afterShadow = false
  return () => {
    const restore = afterShadow || shadowMap.needsUpdate
    afterShadow = shadowMap.needsUpdate
    return restore
  }
}
