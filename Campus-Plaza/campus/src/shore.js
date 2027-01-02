import * as T from 'three'

// Selected blades from the source tufts. Each one has two pairs of
// shoulders and an independent tip. Darken just the base at soil level.
function blades(template) {
  const vertices = []
  const colors = []
  const indices = []
  for (let i = 0; i < template.length; i += 5) {
    const tip = i % 17 === 0 ? [0.225, 0.152, 0.043] : [0.117 + (i % 7) * 0.011, 0.284 + (i % 9) * 0.008, 0.043]
    for (let j = 0; j < 5; j++) {
      const [x, y, z] = template[i + j]
      vertices.push(x / 10000, y / 10000, z / 10000)
      const t = j < 2 ? 0 : j < 4 ? 0.62 : 1
      colors.push(...[0.018, 0.064, 0.009].map((base, k) => base + (tip[k] - base) * t))
    }
    indices.push(i, i + 1, i + 3, i, i + 3, i + 2, i + 2, i + 3, i + 4)
  }
  const geo = new T.BufferGeometry()
  geo.setAttribute('position', new T.Float32BufferAttribute(vertices, 3))
  geo.setAttribute('color', new T.Float32BufferAttribute(colors, 3))
  geo.setIndex(indices)
  geo.computeVertexNormals()
  return geo
}

// Group on a 3 m lattice. Rebuild a visible prefix only as a group enters
// or leaves view, keeping at most four draws across all 48,318 growth points.
export function meadow(root, source, material, compact) {
  const { lo, hi, templates } = source
  const points = atob(source.points)
  const sets = templates.map(() => new Map())
  const byte = (i) => points.charCodeAt(i)
  const unpack = (k, v, max = 255) => lo[k] + ((hi[k] - lo[k]) * v) / max
  const size = 3
  const dummy = new T.Object3D()
  for (let i = 0; i < points.length; i += 9) {
    const x = unpack(0, byte(i) + 256 * byte(i + 1), 65535)
    const z = -unpack(1, byte(i + 2) + 256 * byte(i + 3), 65535)
    const y = unpack(2, byte(i + 4))
    const template = byte(i + 8)
    const row = Math.floor(z / size),
      col = Math.floor(x / size),
      key = row * 100 + col
    const set = sets[template]
    if (!set.has(key))
      set.set(key, {
        bounds: new T.Sphere(new T.Vector3((col + 0.5) * size, 0.24, (row + 0.5) * size), 2.4),
        data: [],
        show: false,
      })
    const sx = unpack(6, byte(i + 6) >> 4, 15)
    dummy.position.set(x, y, z)
    dummy.rotation.set(
      unpack(3, byte(i + 7) >> 4, 15),
      unpack(5, byte(i + 5)),
      -unpack(4, byte(i + 7) & 15, 15),
      'YZX',
    )
    dummy.scale.set(sx, unpack(8, byte(i + 6) & 15, 15), sx)
    dummy.updateMatrix()
    const bucket = set.get(key)
    dummy.matrix.toArray(bucket.data, bucket.data.length)
  }
  const batches = sets.map((set, i) => {
    const bins = Array.from(set.values())
    for (const bin of bins) bin.data = Float32Array.from(bin.data)
    const count = bins.reduce((n, b) => n + b.data.length / 16, 0)
    const mesh = new T.InstancedMesh(blades(templates[i]), material, count)
    mesh.name = 'meadow-' + i
    mesh.frustumCulled = mesh.matrixAutoUpdate = mesh.visible = false
    mesh.instanceMatrix.setUsage(T.DynamicDrawUsage)
    mesh.count = 0
    root.add(mesh)
    return { mesh, bins }
  })
  const radius = (compact ? 4.8 : 6.45) ** 2
  return (frustum, eye) => {
    for (const { mesh, bins } of batches) {
      let changed = false
      for (const b of bins) {
        const show = b.bounds.center.distanceToSquared(eye) < radius && frustum.intersectsSphere(b.bounds)
        if (b.show !== show) {
          b.show = show
          changed = true
        }
      }
      if (!changed) continue
      const attr = mesh.instanceMatrix
      let cursor = 0
      for (const b of bins)
        if (b.show) {
          attr.array.set(b.data, cursor)
          cursor += b.data.length
        }
      mesh.count = cursor / 16
      mesh.visible = !!cursor
      if (cursor) {
        attr.clearUpdateRanges()
        attr.addUpdateRange(0, cursor)
        attr.needsUpdate = true
      }
    }
  }
}
