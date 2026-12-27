import assert from 'node:assert/strict'
import { test } from 'node:test'
import { Box3, Frustum, Matrix4, PerspectiveCamera, Vector3, Vector4 } from 'three'
import { createMirror, poolLevel, wallLevel, reflectionLayer } from '../src/reflections.js'

const basin = new Box3(new Vector3(-5.5, 0.34, -54.85), new Vector3(10.2, 0.55, -39.3))
const wall = new Box3(new Vector3(-13.55, 0.22, -71), new Vector3(18.5, 0.32, -63))
function setup(bounds, height) {
  const texture = { value: null },
    matrix = { value: new Matrix4() }
  const captures = []
  const mirror = createMirror(bounds, height, texture, matrix, [512, 320], [1024, 640])
  const view = new Matrix4(),
    frustum = new Frustum()
  function draw(camera, moving = true) {
    camera.updateProjectionMatrix()
    camera.updateMatrixWorld()
    view.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)
    frustum.setFromProjectionMatrix(view)
    return mirror.update(camera, frustum, moving, (eye, target, level) => {
      assert.equal(level, height)
      assert.equal(eye.layers.isEnabled(0), false)
      assert.equal(eye.layers.isEnabled(reflectionLayer), true)
      assert.equal(eye.position.y, 2 * level - camera.position.y)
      captures.push([target.width, target.height])
    })
  }
  return { draw, view, captures, texture, matrix, invalidate: mirror.invalidate }
}

test('two visible water levels have independent cameras, motion targets and release frames', () => {
  const pool = setup(basin, poolLevel),
    trough = setup(wall, wallLevel)
  const camera = new PerspectiveCamera(54, 1.6, 0.104, 480)
  camera.position.set(2.42, 1.78, -28.3)
  camera.rotation.set(-0.1, 0, 0, 'YXZ')
  assert.ok(pool.draw(camera) && trough.draw(camera))
  assert.notEqual(pool.texture.value, trough.texture.value)
  assert.ok(!pool.matrix.value.equals(trough.matrix.value))
  camera.rotation.y += 0.01
  pool.draw(camera)
  assert.deepEqual(pool.captures, [[512, 320]], 'heading within the guard band can reuse the texture')
  camera.position.x += 0.01
  pool.draw(camera)
  pool.draw(camera, false)
  pool.draw(camera, false)
  assert.deepEqual(pool.captures, [
    [512, 320],
    [512, 320],
    [1024, 640],
  ])
  pool.invalidate()
  pool.draw(camera, false)
  assert.equal(pool.captures.length, 4)
  camera.rotation.y = Math.PI
  assert.equal(pool.draw(camera), false)
  assert.equal(trough.draw(camera), false)
  assert.equal(pool.captures.length, 4)
  assert.equal(trough.captures.length, 1)
})

test('view changes at the pool edges keep all visible rays within the captured patch', () => {
  const pool = setup(basin, poolLevel)
  const camera = new PerspectiveCamera(54, 1.6, 0.104, 480)
  let checked = 0
  for (const [x, z] of [
    [11.4, -46],
    [-6.6, -50],
    [3, -56.1],
    [0, -38.1],
    [12.9, -36.15],
  ]) {
    camera.position.set(x, 1.78, z)
    for (const [aspect, fov] of [
      [390 / 844, 105],
      [1.6, 54],
      [2.2, 27],
    ]) {
      camera.aspect = aspect
      camera.fov = fov
      for (let i = 0; i < 180; i++) {
        camera.rotation.set(-0.37 + 0.49 * Math.sin(i / 17), (i * Math.PI) / 90, 0, 'YXZ')
        const visible = pool.draw(camera)
        for (let u = -5; u <= 10; u += 3)
          for (let v = -54; v <= -40; v += 2) {
            const p = new Vector3(u, poolLevel, v)
            const screen = p.clone().applyMatrix4(pool.view)
            if (Math.max(Math.abs(screen.x), Math.abs(screen.y), Math.abs(screen.z)) >= 1) continue
            assert.ok(visible)
            const ray = new Vector4(u - x, camera.position.y - poolLevel, v - z, 0).applyMatrix4(
              pool.matrix.value,
            )
            assert.ok(ray.w > 0)
            const sample = ray.divideScalar(ray.w)
            assert.ok(Math.max(Math.abs(sample.x), Math.abs(sample.y)) < 1)
            p.applyMatrix4(pool.matrix.value)
            assert.ok(Math.hypot(sample.x - p.x, sample.y - p.y) < 1e-6)
            checked++
          }
      }
    }
  }
  assert.ok(checked > 5000)
})
