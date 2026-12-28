import * as T from 'three'

const attr = (values, n) => new T.Float32BufferAttribute(values, n)
export function decodeTree([v, f]) {
  const bytes = Uint8Array.from(atob(v), (c) => c.charCodeAt(0))
  const faces = Uint8Array.from(atob(f), (c) => c.charCodeAt(0))
  const d = new DataView(bytes.buffer),
    p = [],
    n = [],
    c = [],
    uv = []
  for (let i = 0; i < bytes.length; i += 16) {
    for (let j = 0; j < 3; j++) {
      p.push(d.getInt16(i + 2 * j, true) / 1600)
      n.push(d.getInt8(i + 6 + j) / 127)
      c.push(d.getUint8(i + 9 + j) / 255)
    }
    uv.push(d.getUint16(i + 12, true) / 65535, d.getUint16(i + 14, true) / 65535)
  }
  return new T.BufferGeometry()
    .setIndex(new T.BufferAttribute(new Uint16Array(faces.buffer), 1))
    .setAttribute('position', attr(p, 3))
    .setAttribute('normal', attr(n, 3))
    .setAttribute('color', attr(c, 3))
    .setAttribute('uv', attr(uv, 2))
}

function leafCards(kind) {
  const vertices = [],
    normals = [],
    colors = [],
    uvs = [],
    indices = []
  const count = kind === 'flower' ? 10 : kind === 'hedge' ? 32 : 22
  const a = new T.Vector3(),
    u = new T.Vector3(),
    v = new T.Vector3(),
    axis = new T.Vector3(0, 1, 0)
  for (let k = 0; k < count; k++) {
    const angle = k * 2.3999632,
      h = (1.64 * (k + 0.5)) / count - 0.66,
      r = Math.sqrt(1 - h * h)
    a.set(r * Math.sin(angle), h, r * Math.cos(angle))
    u.crossVectors(axis, a).normalize()
    v.crossVectors(a, u).normalize()
    const half = 0.33 + 0.035 * Math.sin(178.47 * k)
    const x0 = (k % 2) * 0.5 + 0.009,
      y0 = ((k >> 1) % 2) * 0.5 + 0.009
    const mul = kind === 'hedge' ? 0.42 / Math.max(Math.abs(a.x), Math.abs(a.y), Math.abs(a.z)) : 0.35
    for (const [x, y] of [
      [0, 0],
      [1, 0],
      [1, 1],
      [0, 1],
    ]) {
      const q = a
        .clone()
        .multiplyScalar(mul)
        .addScaledVector(u, (x * 2 - 1) * half)
        .addScaledVector(v, (y * 2 - 1) * half)
      vertices.push(q.x, q.y, q.z)
      normals.push(...a.toArray())
      colors.push(0.81 + 0.23 * h, 0.96 + 0.22 * h, 0.78 + 0.21 * h)
      uvs.push(x0 + x * 0.482, y0 + y * 0.482)
    }
    const i = k * 4
    indices.push(i, i + 1, i + 2, i, i + 2, i + 3)
  }
  return new T.BufferGeometry()
    .setIndex(indices)
    .setAttribute('position', attr(vertices, 3))
    .setAttribute('normal', attr(normals, 3))
    .setAttribute('color', attr(colors, 3))
    .setAttribute('uv', attr(uvs, 2))
}

// A clipped hedge has a solid core under the leaf cards. A potted flower has
// small petal clusters above it. The source bounds drive the instance size.
function shrub(kind, shell = leafCards(kind)) {
  const core =
    kind === 'hedge' ? new T.BoxGeometry(0.76, 0.83, 0.78, 3, 2, 3) : new T.IcosahedronGeometry(0.38, 1)
  const pos = core.attributes.position,
    rgb = []
  for (let i = 0; i < pos.count; i++) {
    const h = pos.getY(i) + 0.5
    const scale = 0.59 + 0.35 * h + 0.095 * Math.sin(987 * i)
    rgb.push(0.043 * scale, 0.093 * scale, 0.024 * scale)
  }
  core.setAttribute('color', attr(rgb, 3))
  if (kind === 'flower') {
    const petals = new T.IcosahedronGeometry(0.083, 0).attributes
    const ps = [],
      ns = [],
      cs = []
    for (let i = 0; i < 10; i++) {
      const angle = i * 2.39996,
        r = 0.3 * Math.sqrt(i / 10)
      const tint = i % 2 ? [0.78, 0.091, 0.039] : [1, 0.36, 0.045]
      for (let j = 0; j < petals.position.count; j++) {
        ps.push(
          petals.position.getX(j) + r * Math.cos(angle),
          petals.position.getY(j) + 0.48 - r * 0.49,
          petals.position.getZ(j) + r * Math.sin(angle),
        )
        ns.push(petals.normal.getX(j), petals.normal.getY(j), petals.normal.getZ(j))
        cs.push(...tint)
      }
    }
    const petalsGeo = new T.BufferGeometry()
      .setAttribute('position', attr(ps, 3))
      .setAttribute('normal', attr(ns, 3))
      .setAttribute('color', attr(cs, 3))
    return [core, shell, petalsGeo]
  }
  return [core, shell]
}

export function garden(trees, placements, materials, shrubs) {
  const garden = new T.Group()
  const styles = {
    ...Object.fromEntries(Object.entries(trees).map(([k, v]) => [k, v.map(decodeTree)])),
    bush: shrub('bush', shrubs?.bush[2]),
    hedge: shrub('hedge', shrubs?.hedge[2]),
    flower: shrub('flower', shrubs?.flower[2]),
  }
  const batches = new Map()
  for (const item of placements) {
    const [k, x, , z] = item
    // Individual blades need tighter batches for distance and frustum culling.
    const cell = shrubs && (trees[k] || k === 'avenue' ? 16 : 9)
    const id = k + ':' + Math.floor((x + 14) / (cell || 36)) + ':' + Math.floor((z + 10) / (cell || 38))
    if (!batches.has(id)) batches.set(id, [])
    batches.get(id).push(item)
  }
  const dummy = new T.Object3D(),
    tint = new T.Color()
  const heights = { wide: 10.677, street: 11.06, garden: 10.789, spire: 10.866, willow: 10.475 }
  for (const list of batches.values()) {
    const avenue = list[0][0] === 'avenue'
    const kind = avenue ? 'street' : list[0][0],
      ht = heights[kind]
    styles[kind].forEach((g, i) => {
      const mesh = new T.InstancedMesh(g, i === 1 ? materials.leaf : materials.branch, list.length)
      list.forEach(([, x, y, z, w, h, d, red], j) => {
        const seed = Math.sin(x * 131.181 + z * 91.421 + y)
        const gain = 0.95 + 0.114 * seed
        dummy.position.set(x, y, z)
        dummy.rotation.y = kind === 'hedge' ? 0 : seed * 4.6
        if (avenue) {
          // Match the original perimeter trees in both the close and far views.
          dummy.rotation.y = Math.sin(x * 34 + z) * 3
          dummy.scale.setScalar(w / ht)
        } else if (ht) {
          const s = w / ht
          dummy.scale.set(s * (1 + 0.11 * seed), s, s * (1 + 0.08 * seed))
        } else dummy.scale.set(w, h, d)
        dummy.updateMatrix()
        mesh.setMatrixAt(j, dummy.matrix)
        tint.setRGB(gain, gain * (1 - 0.059 * seed), gain * (1 - 0.117 * seed))
        if (i === 1 && red) tint.multiply(new T.Color(1.28, 0.774, 0.67))
        mesh.setColorAt(j, tint)
      })
      mesh.computeBoundingSphere()
      mesh.matrixAutoUpdate = false
      mesh.userData.foliage = kind
      mesh.userData.sprig = i === 1
      mesh.userData.batch = list
      garden.add(mesh)
    })
  }
  return garden
}
