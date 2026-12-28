// Rebuild the woody skeleton offline. The outer targets come from the
// original leaf clusters, so the canopy, clearances and instance sizes stay put.
import { Quaternion, Vector3 } from 'three'

const up = new Vector3(0, 1, 0)
const mix = (a, b, t) => a + (b - a) * t

// grove.py orders the leaf clusters from the crown skirt to the leader.
// Each span up to a collar height, in metres above the trunk, supports a
// large bough. Higher arms attach at a height or at [parent, fraction].
const crowns = {
  wide: {
    collars: [0.44, 0.86, 1.32, 1.73],
    arms: [[1, 0.34], [0, 0.39], [1, 0.57], [2, 0.46], 2.21, 2.95, 3.71, 4.54],
  },
  street: { collars: [0.38, 0.81, 1.22], arms: [1.54, [1, 0.47], [0, 0.38], 2.55] },
  garden: { collars: [0.42, 0.83, 1.24], arms: [[0, 0.37], 1.63, [2, 0.43], [1, 0.49], 2.49] },
  willow: { collars: [0.44, 0.87, 1.28], arms: [[0, 0.47], [1, 0.37], [2, 0.48], 1.98] },
}

// Read the two rims of each donor tube in its original order. A scaffold
// occupies two tubes, followed by small shoots and, on willows, pendants.
function readWood(p, indices, style, count) {
  const center = (i, sides) => {
    const c = new Vector3()
    for (let j = i; j < i + sides; j++) c.add(new Vector3().fromArray(p, 3 * j))
    return c.divideScalar(sides)
  }
  const rods = []
  for (let i = 0; i < p.length / 3; ) {
    const j = 3 * i
    const sides = indices[j + 2] - indices[j + 1]
    if (sides < 3 || sides > 10 || indices[j] !== i || indices[j + 5] !== i + sides)
      throw Error('Unexpected branch topology')
    const a = center(i, sides)
    const b = center(i + sides, sides)
    const radius = new Vector3().fromArray(p, 3 * i).distanceTo(a)
    rods.push({ i, sides, a, b, radius })
    i += 2 * sides
  }
  // Keep the four repaired trunk spans and seven root flares. Every
  // branch in the source starts with two connected spans. Thin shoots
  // are less than 6 cm in radius. Only willows have hanging pairs.
  const targets = []
  for (let i = 11; i < rods.length; ) {
    const lower = rods[i++],
      upper = rods[i++]
    if (!upper || lower.b.distanceTo(upper.a) > 0.001) throw Error('Missing branch bend')
    const tips = []
    while (i < rods.length && rods[i].radius < 0.06) {
      const { b: end } = rods[i++]
      const pendants = []
      if (style === 'willow') {
        while (rods[i]?.sides === 3) pendants.push(rods[i++].b)
        if (pendants.length && pendants.length !== 2) throw Error('Unpaired willow pendant')
      }
      tips.push({ end, pendants })
    }
    if (tips.length > 5) throw Error('Unexpected number of shoots')
    targets.push({ end: upper.b, tips })
  }
  if (targets.length !== count + 1 + (style === 'wide' ? 17 : 0)) throw Error('Unexpected crown')
  return { first: rods[11].i, top: rods[3], targets }
}

function point(center, radius) {
  return { center, radius }
}

// Sample the actual polygonal centreline. Using the unmeshed spline here
// can leave finger-width gaps at the base of thin lateral branches.
function along(path, t) {
  const u = t * (path.length - 1)
  const i = Math.min(Math.floor(u), path.length - 2)
  const a = path[i],
    b = path[i + 1]
  return point(a.center.clone().lerp(b.center, u - i), mix(a.radius, b.radius, u - i))
}

function leader(base, target, heights) {
  const delta = target.clone().sub(base.center)
  const path = [base]
  // One span per large crotch, followed by a taper inside the crown.
  const offsets = [
    [0.06, -0.035],
    [-0.045, -0.12],
    [-0.14, -0.025],
    [-0.07, 0.13],
    [0.16, 0.13],
    [0.08, -0.1],
    [-0.075, -0.09],
  ]
  const rise = heights.slice()
  for (const t of [0.61, 0.77, 0.9]) rise.push(delta.y * t)
  for (const [i, y] of rise.entries()) {
    const [x, z] = offsets[i]
    const center = base.center.clone().addScaledVector(delta, y / delta.y)
    center.addScaledVector(new Vector3(x, 0, z), i < heights.length ? 0.6 : 1)
    path.push(point(center, base.radius * (1 - (0.93 * y) / delta.y)))
  }
  path.push(point(target, 0))
  return path
}

function atHeight(path, y) {
  const i = path.findIndex((p) => p.center.y > y)
  const start = path[i - 1].center.y
  const t = (y - start) / (path[i].center.y - start)
  return along(path, (i - 1 + t) / (path.length - 1))
}

function limb(base, target, id, hanging, primary) {
  const a = base.center,
    end = target.clone().sub(a)
  const length = end.length()
  const side = new Vector3().crossVectors(up, end).normalize()
  const turn = Math.sin(2.39 * id + 1.7)
  const arch = hanging ? 0.11 : 0.02 + 0.041 * Math.cos(4.18 * id)
  const thick = base.radius * (0.68 + 0.087 * turn)
  const path = []
  // Flare at the collar, bend away from the trunk, turn up into the
  // foliage. Pendulous willows arch earlier than the other broadleaves.
  for (const [t, width, lift, sway] of [
    [0, 1.12, 0, 0],
    [0.164, 1, 0.033, 0.018],
    [0.32, 0.85, 0.042, 0.052],
    [0.5, 0.67, 0.007, 0.071],
    [0.69, 0.49, -0.035, 0.044],
    [0.86, 0.27, -0.035, 0.002],
  ]) {
    const center = a.clone().addScaledVector(end, t)
    center.addScaledVector(side, length * sway * turn)
    center.y += length * (lift + arch * Math.sin(t * Math.PI))
    if (primary && path.length === 1) center.y = a.y + Math.min(0.23 + turn * 0.047, center.y - a.y)
    if (primary && path.length === 2) center.y = a.y + Math.min(0.48 + turn * 0.07, center.y - a.y)
    path.push(point(center, thick * width))
  }
  path.push(point(target, 0))
  return path
}

function shoot(base, target, id) {
  const end = target.clone().sub(base.center)
  const mid = base.center.clone().addScaledVector(end, 0.56)
  mid.addScaledVector(new Vector3().crossVectors(up, end), 0.13 * Math.sin(id * 1.94))
  mid.y += end.length() * (0.02 + 0.08 * Math.cos(id * 1.35))
  const r = Math.min(0.032, base.radius * 0.58)
  return [point(base.center, r), point(mid, 0.54 * r), point(target, 0)]
}

const position = (mesh, i) => new Vector3().fromArray(mesh.p, i * 3)

// Remove the two quads facing a major bough. Their six boundary vertices
// are the first ring of that bough, so the union has no overlapping caps.
function socket(mesh, lower, upper, center, direction) {
  const scores = lower.map((id) => position(mesh, id).sub(center).dot(direction))
  const n = lower.length,
    j = scores.indexOf(Math.max(...scores))
  const prev = (j + n - 1) % n,
    next = (j + 1) % n
  const ring = [lower[prev], lower[j], lower[next], upper[next], upper[j], upper[prev]]
  // Round the four square corners into an oval collar.
  for (const i of [0, 2]) {
    const a = position(mesh, ring[i]),
      b = position(mesh, ring[5 - i])
    a.clone()
      .lerp(b, 0.1)
      .toArray(mesh.p, 3 * ring[i])
    b.lerp(a, 0.1).toArray(mesh.p, 3 * ring[5 - i])
  }
  for (const id of ring) mesh.joints.add(id)
  return ring
}

// Store the straightened cross section (8 + 8 bits), distance along
// the branch (12 bits) and projection weight (4 bits) in the existing
// two 16-bit UV fields. src/surfaces.js unpacks them in the vertex shader.
function barkUV(straighten, radial, radius, origin, length) {
  if (!straighten) return [0, 0]
  const r = radial.clone().applyQuaternion(straighten)
  const w = Math.round((15 * r.x ** 4) / (r.x ** 4 + r.z ** 4))
  r.multiplyScalar(radius).add(origin)
  const x = Math.round(127.5 + 240 * r.x),
    z = Math.round(127.5 + 240 * r.z)
  const y = Math.round(length * 256)
  if (x < 0 || x > 255 || z < 0 || z > 255 || y <= 0 || y > 4095) throw Error('Bark UV overflow')
  return [(x + 256 * z) / 65535, (16 * y + w) / 65535]
}

// Parallel-transport the cross section down each limb. Adjacent spans
// share a single ring and smooth normals through the bend. Close each tip
// to one point instead of leaving a cut cylinder under the leaf cards.
function sweep(mesh, path, sides, first, sockets = []) {
  let last = first
  const collar = first && !sockets.length
  let length = path[0].center.y
  const origin = new Vector3()
  if (collar) {
    // Ease the rapid change from the tapering stem into a side arm.
    const a = path[0],
      b = path[1]
    origin.copy(b.center).sub(a.center).setY(0).setLength(0.278).add(a.center)
    origin.y = a.center.y + 0.102
    path = [a, point(origin, b.radius * 1.055), ...path.slice(1)]
  }
  let u = new Vector3(1, 0, 0)
  const outlets = []
  for (let i = first ? 1 : 0; i < path.length; i++) {
    const { center, radius } = path[i]
    const a = path[Math.max(0, i - 1)],
      b = path[Math.min(path.length - 1, i + 1)]
    const axis = b.center.clone().sub(a.center)
    const slope = (a.radius - b.radius) / axis.length()
    axis.normalize()
    if (i === 1 && collar) {
      u = position(mesh, first[2]).sub(position(mesh, first[0])).normalize()
      // The chord across the lower three vertices points 150° from the first radius.
      u.applyAxisAngle(axis, (-5 * Math.PI) / 6)
    }
    if (!i && Math.abs(axis.x) > 0.86) u.set(0, 0, 1)
    u.addScaledVector(axis, -axis.dot(u)).normalize()
    const v = new Vector3().crossVectors(axis, u)
    const ring = []
    const straighten = !sockets.length && !(collar && i === 1) && new Quaternion().setFromUnitVectors(axis, up)
    length = straighten ? length + a.center.distanceTo(center) : center.y
    for (let j = 0; j < (radius ? sides : 1); j++) {
      const angle = (Math.PI * 2 * j) / sides
      const radial = u.clone().multiplyScalar(Math.cos(angle)).addScaledVector(v, Math.sin(angle))
      const p = center.clone().addScaledVector(radial, radius)
      mesh.uv.push(...barkUV(straighten, radial, radius, origin, length))
      const n = radius ? radial.addScaledVector(axis, slope).normalize() : axis
      ring.push(mesh.p.length / 3)
      mesh.p.push(p.x, p.y, p.z)
      mesh.n.push(n.x, n.y, n.z)
      const gain = !i ? 0.79 : 0.99 - 0.12 * (i / (path.length - 1)) + 0.044 * Math.sin(j * 3.56 + i)
      mesh.c.push(Math.round(30 * gain), Math.round(22 * gain), Math.round(15 * gain), 255)
    }
    let opening
    if (i && i <= sockets.length) {
      opening = socket(mesh, last, ring, a.center, sockets[i - 1].clone().sub(a.center))
      outlets.push(opening)
    }
    if (last) {
      for (let j = 0; j < sides; j++) {
        if (opening && (last[j] === opening[0] || last[j] === opening[1])) continue
        const k = (j + 1) % sides
        mesh.index.push(last[j], last[k], radius ? ring[k] : ring[0])
        if (radius) mesh.index.push(last[j], ring[k], ring[j])
      }
    }
    last = ring
  }
  return outlets
}

function smoothJoints(mesh) {
  const sums = new Map([...mesh.joints].map((i) => [i, new Vector3()]))
  for (let i = 0; i < mesh.index.length; i += 3) {
    const ids = mesh.index.slice(i, i + 3)
    if (!ids.some((id) => sums.has(id))) continue
    const [a, b, c] = ids.map((id) => position(mesh, id))
    const normal = b.sub(a).cross(c.sub(a)).normalize()
    for (const id of ids) sums.get(id)?.add(normal)
  }
  for (const [id, normal] of sums) normal.normalize().toArray(mesh.n, 3 * id)
}

function addShoots(mesh, style, limbs, stem, targets) {
  // A leaf cluster may already be supported by a neighbouring limb.
  // Thin crowded and backward shoots, leaving the willow curtains intact.
  const ends = limbs.flatMap((path) => path.slice(1).map((p) => p.center))
  const roots = limbs.map((path) => path[0].center)
  function growShoot(path, t, end) {
    const base = along(path, t)
    if (style !== 'willow') {
      const axis = along(path, t + 0.04)
        .center.sub(base.center)
        .normalize()
      const cosine = end.clone().sub(base.center).normalize().dot(axis)
      if (cosine > 0.94 || cosine < -0.04) return
      if (ends.some((p) => p.distanceTo(end) < 0.81)) return
      if (roots.some((p) => p.distanceTo(base.center) < 0.27)) return
    }
    ends.push(end)
    roots.push(base.center)
    const twig = shoot(base, end, ends.length)
    if (style === 'willow' || path[0].radius > 0.11) sweep(mesh, twig, 3)
    else sweep(mesh, [twig[0], twig[2]], 3)
    return twig
  }
  for (const [i, path] of limbs.entries()) {
    const offsets =
      style === 'willow'
        ? [0.55, 0.83, 0.91, 0.74, 0.64]
        : path === stem
          ? [0.82, 0.74, 0.88, 0.79, 0.93]
          : [0.69, 0.53, 0.79, 0.6, 0.86]
    for (const [j, { end, pendants }] of targets[i].tips.entries()) {
      const twig = growShoot(path, offsets[j], end)
      for (const [m, tip] of pendants.entries()) {
        const droop = along(twig, m ? 0.85 : 0.72)
        sweep(mesh, [point(droop.center, droop.radius * 0.69), point(tip, 0)], 3)
      }
    }
  }
  // The wide crown has a second skirt of 17 low sprays.
  for (const { end } of targets.slice(limbs.length)) {
    const t = 0.61 + 0.14 * Math.sin(end.x * 3.1)
    const nearest = limbs
      .slice(0, 5)
      .reduce((a, b) => (along(a, t).center.distanceTo(end) < along(b, t).center.distanceTo(end) ? a : b))
    growShoot(nearest, t, end)
  }
}

export function growBranches(style, geometry) {
  if (!crowns[style]) return geometry // Conifers already branch at staggered heights.
  const { collars, arms } = crowns[style]
  const { p, n, c, index: indices } = geometry
  const count = collars.length + arms.length
  const { first, top, targets } = readWood(p, indices, style, count)
  const mesh = {
    joints: new Set(),
    uv: Array(2 * first).fill(0),
    p: Array.from(p.subarray(0, first * 3)),
    n: Array.from(n.subarray(0, first * 3)),
    c: Array.from(c.subarray(0, first * 4)),
    index: Array.from(indices.subarray(0, first * 3)),
  }
  const ring = top.i + top.sides
  const base = point(top.b, top.b.distanceTo(new Vector3().fromArray(p, ring * 3)))
  const stem = leader(base, targets[count].end, collars)
  const rim = Array.from({ length: top.sides }, (_, i) => ring + i)
  const openings = sweep(
    mesh,
    stem,
    top.sides,
    rim,
    targets.slice(0, collars.length).map((t) => t.end),
  )
  const limbs = []
  for (const [i, opening] of openings.entries()) {
    const root = along(stem, (i + 0.49) / (stem.length - 1))
    const path = limb(root, targets[i].end, i, style === 'willow', true)
    if (style !== 'wide') path.splice(5, 1)
    sweep(mesh, path, opening.length, opening)
    limbs.push(path)
  }
  // Keep fewer spans for the thinner arms inside the foliage.
  for (const fork of arms) {
    const i = limbs.length
    const parent = Array.isArray(fork) && limbs[fork[0]]
    const root = parent ? along(parent, fork[1]) : atHeight(stem, top.b.y + fork)
    const path = limb(root, targets[i].end, i, style === 'willow', false)
    const arm = [path[0], path[2], path[4], path[6]]
    if (parent) {
      // Carry some of the parent's direction into the start of each split.
      const tangent = along(parent, fork[1] + 0.07)
        .center.sub(root.center)
        .normalize()
      path[1].center.lerp(root.center, 0.37).addScaledVector(tangent, 0.2)
      path[2].center.addScaledVector(tangent, 0.13)
      arm.splice(1, 0, path[1])
    }
    sweep(mesh, arm, arm[0].radius < 0.055 || style === 'street' ? 3 : 4)
    limbs.push(arm)
  }
  addShoots(mesh, style, [...limbs, stem], stem, targets)
  smoothJoints(mesh)
  return { p: mesh.p, n: mesh.n, c: mesh.c, uv: mesh.uv, index: Uint16Array.from(mesh.index) }
}
