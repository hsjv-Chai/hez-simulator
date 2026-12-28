import * as T from 'three'

const up = new T.Vector3(0, 1, 0)
const angle = Math.PI * (3 - Math.sqrt(5))

// Reuse one small scalar relief map across individual blades. Build it once
// so even dense crowns need only one filtered sample for the midrib and veins.
export function leafRelief() {
  const w = 128,
    h = 256
  const data = new Uint8Array(w * h)
  let seed = 35
  for (let j = 0; j < h; j++)
    for (let i = 0; i < w; i++) {
      const x = ((i + 0.5) / w) * 2 - 1,
        t = (j + 0.5) / h
      const u = Math.abs(x)
      const rib = Math.exp(-1700 * u * u)
      const side = 7.6 * t - 2.2 * u + 0.64 * u * u + 0.18 * (x > 0)
      const veins = Math.exp(-160 * (side - Math.round(side)) ** 2)
      seed = (Math.imul(1664525, seed) + 1013904223) >>> 0
      const grain =
        0.21 * (seed / 4294967296 - 0.5) +
        0.032 * Math.sin(x * 17 + 3 * Math.cos(t * 20)) +
        0.03 * Math.sin(x * 32 + t * 19) * Math.cos(t * 48 - x * 24)
      const light = 0.76 + 0.32 * t + 0.39 * rib + 0.125 * veins - 0.12 * u + 0.092 * Math.sign(x) + grain
      data[j * w + i] = Math.round(Math.min(255, light * 156))
    }
  const map = new T.DataTexture(data, w, h, T.RedFormat)
  map.generateMipmaps = true
  map.minFilter = T.LinearMipmapLinearFilter
  map.magFilter = T.LinearFilter
  map.needsUpdate = true
  return map
}

function direction(y, a) {
  const r = Math.sqrt(1 - y * y)
  return new T.Vector3(r * Math.cos(a), y, r * Math.sin(a))
}

// Each shoot carries individual leaves. The same tips and stem positions are
// reused at every viewing distance, with fewer, wider leaves further away.
export function sprays(kind) {
  const hedge = kind === 'hedge',
    flower = kind === 'flower',
    shrub = kind === 'bush' || hedge || flower
  const pine = kind === 'spire',
    willow = kind === 'willow'
  let state = 131 + kind.length * 343
  const random = () => (state = (Math.imul(state, 1664525) + 1013904223) >>> 0) / 4294967296
  const p = [],
    n = [],
    c = [],
    uv = [],
    bases = [],
    indices = [[], [], []]
  const vertex = (point, normal, color, u, v, base = point, rank = -1) => {
    p.push(point.x, point.y, point.z)
    n.push(normal.x, normal.y, normal.z)
    c.push(...color)
    uv.push(u, v)
    bases.push(base.x, base.y, base.z, rank)
  }

  // Tapered twigs and blades share one draw. V = -1 selects the wood.
  function stem(root, tip, thickness) {
    const axis = tip.clone().sub(root).normalize()
    const side = new T.Vector3()
      .crossVectors(axis, Math.abs(axis.y) > 0.99 ? new T.Vector3(1, 0, 0) : up)
      .normalize()
    const cross = new T.Vector3().crossVectors(side, axis)
    const first = p.length / 3
    // Preserve the tip at every distance. A single face can disappear
    // edge-on and leave the outermost blades floating.
    if (!shrub) {
      indices[2].push(first, first + 2, first + 1, first + 2, first + 4, first + 3)
    }
    for (let i = 0; i < 3; i++) {
      const a = (i * 2 * Math.PI) / 3
      const radial = side.clone().multiplyScalar(Math.sin(a)).addScaledVector(cross, Math.cos(a))
      vertex(root.clone().addScaledVector(radial, thickness), radial, [0.077, 0.05, 0.03], 0, -1)
      vertex(tip.clone().addScaledVector(radial, thickness * 0.47), radial, [0.095, 0.087, 0.032], 0, -1)
      const a0 = first + i * 2,
        b0 = first + ((i + 1) % 3) * 2
      indices[0].push(a0, b0, a0 + 1, b0, b0 + 1, a0 + 1)
      if (!shrub) indices[1].push(a0, b0, a0 + 1, b0, b0 + 1, a0 + 1)
    }
  }

  // The triangles meet at the midrib. The corners extend just beyond the
  // curved outline clipped by the fragment shader, keeping each tip sharp.
  function blade(base, dir, normal, length, width, color, bend, rank) {
    const first = p.length / 3
    const side = new T.Vector3().crossVectors(dir, normal).normalize()
    const face = new T.Vector3().crossVectors(side, dir)
    for (const [s, t] of [
      [0, -0.13],
      [-1.26, 0.43],
      [1.26, 0.43],
      [0, 1.12],
    ]) {
      const point = base
        .clone()
        .addScaledVector(dir, length * t)
        .addScaledVector(side, width * s * 0.5)
        .addScaledVector(face, -Math.abs(s) * width * bend)
      const norm = face
        .clone()
        .addScaledVector(side, s * bend * 2.5)
        .addScaledVector(dir, (t - 0.5) * 0.31)
        .normalize()
      vertex(point, norm, color, s, t, base, rank)
    }
    for (let level = 0; level <= rank; level++)
      indices[level].push(first, first + 1, first + 3, first, first + 3, first + 2)
  }

  // Branches start at staggered positions on a central twig. For the
  // hedge distribute the shoots over the six trimmed faces instead.
  const shoots = hedge ? 294 : flower ? 29 : shrub ? 89 : pine ? 20 : 17
  const count = shrub ? 12 : pine ? 18 : 15
  if (!shrub) {
    stem(new T.Vector3(), new T.Vector3(0, 0.63, 0), 0.009)
    stem(new T.Vector3(), new T.Vector3(0, -0.63, 0), 0.009)
  }
  for (let i = 0; i < shoots; i++) {
    const y = ((i + 0.5) * 2) / shoots - 1
    const a = angle * i + (random() - 0.5) * 0.78
    const axis = direction(y, a)
    let root, tip
    if (hedge) {
      const side = Math.floor(i / 49)
      const u = (((i % 7) + random()) / 7 - 0.5) * 0.93,
        v = (((Math.floor(i / 7) % 7) + random()) / 7 - 0.5) * 0.93
      const face = side % 3
      tip = new T.Vector3().setComponent(face, (side < 3 ? -1 : 1) * (0.42 + 0.034 * random()))
      tip.setComponent((face + 1) % 3, u).setComponent((face + 2) % 3, v)
      // The clipped hedges overlap along the wall. Round back their
      // lower corners to keep the hanging foliage out of the footpath.
      const trim = 0.68 - 0.25 * Math.max(0, -tip.y * 2) ** 2
      tip.x *= trim
      tip.z *= trim
      root = tip.clone().multiplyScalar(0.6)
    } else if (shrub) {
      tip = axis.clone().multiplyScalar(0.425 + random() * 0.064)
      root = axis.clone().multiplyScalar(0.13 + 0.11 * random())
    } else {
      root = new T.Vector3(0, 0.61 * y, 0)
      tip = axis.clone().multiplyScalar(0.72 + random() * 0.24)
    }
    axis.subVectors(tip, root).normalize()
    const side = new T.Vector3().crossVectors(axis, up).normalize()
    const cross = new T.Vector3().crossVectors(side, axis)
    stem(root, tip, shrub ? 0.003 : 0.0057)
    const turn = random() * 2 * Math.PI
    for (let j = 0; j < count; j++) {
      const t = 0.04 + 0.96 * Math.sqrt((j + 0.75) / count)
      const base = root.clone().lerp(tip, t)
      const spin = turn + (pine ? Math.PI : angle) * j + (pine ? 0.32 : 0.78) * random()
      const out = side.clone().multiplyScalar(Math.sin(spin)).addScaledVector(cross, Math.cos(spin))
      const dir = axis
        .clone()
        .multiplyScalar(0.35 + 0.66 * random())
        .addScaledVector(out, 0.82)
        .normalize()
      const roll = (random() - 0.5) * 2.05
      const normal = new T.Vector3().crossVectors(dir, axis).applyAxisAngle(dir, roll)
      const length = (hedge ? 0.075 : shrub ? 0.11 : pine ? 0.132 : 0.154) * (0.72 + 0.53 * random())
      const width = length * (pine ? 0.225 : willow ? 0.28 : 0.492) * (0.76 + random() * 0.45)
      const gain = (0.39 + 0.8 * t) * (0.68 + 0.58 * random())
      const warm = random()
      const color = [
        (0.117 + 0.097 * warm) * gain,
        (0.255 + 0.046 * warm) * gain,
        (0.033 + 0.036 * random()) * gain,
      ]
      const bend = 0.084 + 0.14 * random()
      const phase = (j + i) % 9
      const rank = phase === 0 ? 2 : phase % 3 === 0 ? 1 : 0
      blade(base, dir, normal, length, width, color, bend, rank)
    }
  }
  // Only the index buffers change. A blade keeps the same attachment,
  // direction, fold and colour whenever it survives a change of detail.
  const attributes = {
    position: new T.Float32BufferAttribute(p, 3),
    normal: new T.Float32BufferAttribute(n, 3),
    color: new T.Float32BufferAttribute(c, 3),
    uv: new T.Float32BufferAttribute(uv, 2),
    petiole: new T.Float32BufferAttribute(bases, 4),
  }
  return indices.map((faces) => {
    const geometry = new T.BufferGeometry().setIndex(faces)
    for (const [key, attr] of Object.entries(attributes)) geometry.setAttribute(key, attr)
    return geometry
  })
}

// Read the centre and two half-spans of the original octagonal fans. A
// third axis gives each branch volume even when viewed exactly edge on.
export function crownTemplate(kind, geometry, material) {
  const levels = sprays(kind)
  const { position, color } = geometry.attributes
  const count = position.count / 9
  const example = new T.InstancedMesh(levels[2], material, count)
  const transform = new T.Matrix4(),
    tint = new T.Color()
  for (let i = 0; i < count; i++) {
    const at = (j) => new T.Vector3().fromBufferAttribute(position, 9 * i + j)
    const center = new T.Vector3()
    for (let j = 0; j < 8; j++) center.addScaledVector(at(j), 1 / 8)
    let x = at(2).lerp(at(3), 0.5).sub(center)
    let y = at(0).lerp(at(1), 0.5).sub(center)
    if (kind === 'spire' && x.lengthSq() > y.lengthSq()) [x, y] = [y, x]
    const z = new T.Vector3().crossVectors(x, y).setLength(0.79 * Math.min(x.length(), y.length()))
    transform.makeBasis(x, y, z).setPosition(center)
    example.setMatrixAt(i, transform)
    example.setColorAt(i, tint.fromBufferAttribute(color, 9 * i + 8))
  }
  example.computeBoundingSphere()
  // Include the maximum blade displacement from the per-instance shader.
  example.boundingSphere.radius += 0.85
  function make() {
    const mesh = new T.InstancedMesh(levels[2], material, 0)
    mesh.instanceMatrix = example.instanceMatrix
    mesh.instanceColor = example.instanceColor
    mesh.count = count
    mesh.boundingSphere = example.boundingSphere
    mesh.userData.levels = levels
    return mesh
  }
  return make
}

// The vertex shader finishes thinning the leaves before we remove their
// indices. Allow for the 80 cm between spatial updates, then add hysteresis.
export function setDetail(mesh, d, range, shrub = false) {
  const [near, mid, far] = mesh.userData.levels
  const prev = mesh.geometry
  const factor = shrub ? 0.5 : 1
  const close = range.x * factor + 0.81 + (prev === near ? 1 : 0)
  const outer = range.y * factor + 0.81 + (prev === far ? 0 : 1.5)
  mesh.geometry = d < close ? near : d < outer ? mid : far
  return mesh.geometry !== prev
}
