import * as T from 'three'
import { createMirror, poolLevel, wallLevel } from '../../src/reflections.js'

// One plane per water level. Turning reuses a reflected viewpoint only if
// its guarded projection still covers the entire visible patch. A translated
// viewpoint always renders its new parallax before the main draw.
export function waterSystem(compact, materials) {
  const u = materials.uniforms
  const waters = {}
  const distant = new T.MeshBasicMaterial({ color: 0x50827e, side: T.DoubleSide })
  function add(id, height, rect, fast, still, range) {
    const [x, y, r, t] = rect
    const box = new T.Box3(new T.Vector3(x, height - 0.04, -t), new T.Vector3(r, height + 0.04, -y))
    const tex = { value: null },
      matrix = { value: new T.Matrix4() }
    const material = new T.ShaderMaterial({
      vertexShader: materials.water.vertexShader,
      fragmentShader: materials.water.fragmentShader,
      side: T.DoubleSide,
      uniforms: {
        ...u,
        // Only the spring shares a location with the plaza sculpture.
        probe: id === 'pool' ? u.probe : u.campusSky,
        poolMirror: tex,
        wallMirror: tex,
        poolMatrix: matrix,
        wallMatrix: matrix,
      },
      defines: id === 'lake' ? { LAKE: 1 } : {},
    })
    const scaled = ([w, h]) => (compact ? [Math.round(w * 0.55), Math.round(h * 0.55)] : [w, h])
    waters[id] = {
      id,
      material,
      box,
      range,
      mirror: createMirror(box, height, tex, matrix, scaled(fast), scaled(still)),
    }
  }
  add('pool', poolLevel, [-5.5, 39.3, 10.3, 54.85], [512, 320], [1024, 640], 42)
  add('wall', wallLevel, [-13.55, 63, 18.6, 71], [320, 128], [512, 256], 32)
  add('lake', 0.0803, [-77, 98.9, -50.1, 129], [576, 320], [1024, 640], 60)
  const all = Object.values(waters)
  function invalidate() {
    for (const w of all) w.mirror.invalidate()
  }
  function update(camera, frustum, moving, capture, house, air) {
    let visible = false
    for (const { box, mesh, range, mirror, material } of all) {
      if (!mesh) continue
      const active = !house && !air && box.distanceToPoint(camera.position) < range
      const wet = active && mirror.update(camera, frustum, moving, capture)
      mesh.material = wet ? material : distant
      if (wet) visible = true
    }
    return visible
  }
  return { waters, invalidate, update }
}
