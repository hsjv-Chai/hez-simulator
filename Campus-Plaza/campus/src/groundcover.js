import * as T from 'three'

// Arch each blade out from a common root. All levels share the same
// directions. The distant blades cover the gaps left by their neighbours.
function clump(profile, step = 1) {
  const p = [],
    n = [],
    c = [],
    uv = [],
    index = []
  for (let i = 0; i < 15; i += step) {
    const a = i * Math.PI * (3 - Math.sqrt(5))
    const spread = (((i * 7) % 15) + 0.48) / 15
    const reach = 0.071 + 0.193 * Math.sqrt(spread)
    const height = 0.231 - 0.148 * spread + 0.019 * Math.sin(i * 17.6)
    const bend = 1.51 + 1.36 * spread
    const width = 0.012 + 0.003 * Math.cos(i * 9.6)
    const radial = new T.Vector3(Math.cos(a), 0, Math.sin(a))
    const side = new T.Vector3(-radial.z, 0, radial.x)
    const tint = 0.94 + 0.27 * Math.sin(i * 4.86)
    let last
    for (const [t, w] of profile) {
      const center = radial.clone().multiplyScalar(0.007 + reach * (0.45 * t + 0.55 * t * t))
      center.addScaledVector(side, 0.029 * Math.sin(t * 3.1 + i) * t)
      center.y = -0.008 + height * Math.sin(bend * t)
      const slope = -height * bend * Math.cos(bend * t)
      const normal = radial
        .clone()
        .multiplyScalar(slope)
        .setY(reach * (0.45 + 1.1 * t))
        .normalize()
      const roll = 0.78 * Math.sin(i * 2.15 + 2.56 * t)
      const edge = side.clone().multiplyScalar(Math.cos(roll)).addScaledVector(normal, Math.sin(roll))
      normal.multiplyScalar(Math.cos(roll)).addScaledVector(side, -Math.sin(roll))
      const first = p.length / 3
      for (let j = w ? -1 : 0; j <= 1; j += 2) {
        const v = center.clone().addScaledVector(edge, j * w * width)
        p.push(v.x, v.y, v.z)
        const face = normal
          .clone()
          .addScaledVector(edge, 0.46 * j)
          .normalize()
        n.push(face.x, face.y, face.z)
        const light = tint * (0.15 + 0.85 * Math.sqrt(t))
        c.push((0.064 + 0.094 * t) * light, 0.314 * light, 0.066 * light)
        uv.push(0.5 + 0.5 * j, t)
      }
      if (last !== undefined) {
        index.push(last, last + 1, first)
        if (w) index.push(first, last + 1, first + 1)
      }
      last = first
    }
  }
  return new T.BufferGeometry()
    .setIndex(index)
    .setAttribute('position', new T.Float32BufferAttribute(p, 3))
    .setAttribute('normal', new T.Float32BufferAttribute(n, 3))
    .setAttribute('color', new T.Float32BufferAttribute(c, 3))
    .setAttribute('uv', new T.Float32BufferAttribute(uv, 2))
}

// Paint the contact shadows once, in the same coordinates as the roots.
// One small single-channel map covers the whole row without extra draw calls.
function soilShade(beds, roots) {
  const density = 48
  const bounds = new T.Box2()
  for (const [, x, , z, w, d] of beds) {
    bounds.expandByPoint(new T.Vector2(x - w / 2, z - d / 2))
    bounds.expandByPoint(new T.Vector2(x + w / 2, z + d / 2))
  }
  bounds.expandByScalar(0.1)
  const { min, max } = bounds
  const width = Math.ceil((max.x - min.x) * density),
    height = Math.ceil((max.y - min.y) * density)
  const pixels = new Uint8Array(width * height).fill(255)
  const stamp = (x, z, r, amount) => {
    const u = (x - min.x) * density - 0.5,
      v = (z - min.y) * density - 0.5,
      R = r * density
    for (let j = Math.ceil(v - R); j <= v + R; j++) {
      for (let i = Math.ceil(u - R); i <= u + R; i++) {
        const t = 1 - ((i - u) ** 2 + (j - v) ** 2) / (R * R)
        if (t > 0) pixels[j * width + i] *= 1 - amount * t * t
      }
    }
  }
  for (const [, x, , z, w, d] of beds) {
    const u = (x - min.x) * density - 0.5,
      v = (z - min.y) * density - 0.5
    const a = (w * density) / 2,
      b = (d * density) / 2
    for (let j = Math.floor(v - b); j <= Math.ceil(v + b); j++) {
      for (let i = Math.floor(u - a); i <= Math.ceil(u + a); i++) {
        const edge = Math.min(a - Math.abs(u - i), b - Math.abs(v - j))
        pixels[j * width + i] = 255 - 147 * Math.max(0, 1 - Math.max(edge, 0) / 5) ** 2
      }
    }
    stamp(x, z, 0.58, 0.83)
  }
  for (const [x, , z, scale] of roots) {
    stamp(x + 0.04 * scale, z - 0.05 * scale, 0.27 * scale, 0.32)
    stamp(x, z, 0.198 * scale, 0.55)
    stamp(x, z, 0.095 * scale, 0.62)
  }
  const texture = new T.DataTexture(pixels, width, height, T.RedFormat)
  texture.magFilter = T.LinearFilter
  texture.minFilter = T.LinearMipmapLinearFilter
  texture.generateMipmaps = true
  texture.needsUpdate = true
  return { texture, rect: new T.Vector4(min.x, min.y, density / width, density / height) }
}

export function groundcover(beds, material, compact) {
  // Each pair is the distance along a blade and its relative half-width.
  const detailed = clump([
    [0, 0.28],
    [0.21, 0.91],
    [0.39, 1],
    [0.54, 0.96],
    [0.68, 0.85],
    [0.83, 0.54],
    [1, 0],
  ])
  const middle = clump([
    [0, 0.32],
    [0.36, 1],
    [0.67, 1.06],
    [1, 0],
  ])
  const coarse = clump(
    [
      [0, 0.58],
      [0.55, 1.92],
      [1, 0],
    ],
    2,
  )
  const meshes = []
  const roots = []
  // The positions, orientation and tint must survive a route or quality change.
  let seed = 827
  const random = () => (seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 4294967296
  const obj = new T.Object3D(),
    color = new T.Color()
  for (const [, x, y, z, width, depth] of beds) {
    const first = roots.length
    const spanX = width - 0.39,
      spanZ = depth - 0.39
    const cols = Math.floor(spanX / 0.207),
      rows = Math.floor(spanZ / 0.207)
    for (let i = 0; i < cols; i++) {
      for (let j = 0; j < rows; j++) {
        const dx = ((i + random()) / cols - 0.5) * spanX
        const dz = ((j + random()) / rows - 0.5) * spanZ
        const r = Math.hypot(dx, dz)
        if (r < 0.31) continue
        // A full clump reaches 28 cm. Taper it beside the coping and
        // keep the innermost leaves outside the tree's flared base.
        const edge = Math.min(width * 0.5 - Math.abs(dx), depth * 0.5 - Math.abs(dz))
        const patch = Math.sin(3.4 * (x + dx)) * Math.cos(3.3 * dz)
        const scale = Math.min(0.99 + 0.39 * random() + 0.13 * patch, Math.min(edge - 0.01, r - 0.23) / 0.28)
        const tone = 0.88 + 0.25 * patch + 0.34 * (random() - 0.5)
        roots.push([x + dx, y, z + dz, scale, tone])
      }
    }
    // One draw per visible bed. A close-up should not force the other
    // two beds to render all their leaf segments.
    const mesh = new T.InstancedMesh(detailed, material, roots.length - first)
    roots.slice(first).forEach(([x, y, z, scale, tone], i) => {
      obj.position.set(x, y, z)
      obj.rotation.y = random() * Math.PI * 2
      obj.scale.set(scale, scale * (0.62 + 0.45 * random()), scale)
      obj.updateMatrix()
      mesh.setMatrixAt(i, obj.matrix)
      mesh.setColorAt(i, color.setRGB(tone * (0.82 + random() * 0.42), tone, tone * (0.9 + random() * 0.51)))
    })
    mesh.computeBoundingSphere()
    mesh.matrixAutoUpdate = false
    mesh.name = 'library-groundcover'
    meshes.push(mesh)
  }
  return {
    meshes,
    shade: soilShade(beds, roots),
    update(p) {
      for (const mesh of meshes) {
        const distance = mesh.boundingSphere.distanceToPoint(p)
        const near = (compact ? 5 : 7) + (mesh.geometry === detailed ? 2 : 0)
        const far = (compact ? 15 : 23) + (mesh.geometry === coarse ? 0 : 3)
        mesh.geometry = distance < near ? detailed : distance < far ? middle : coarse
      }
    },
  }
}
