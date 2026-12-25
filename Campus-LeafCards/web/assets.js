// Local GLB decoding adapted from Campus-3D/source/view/orbit.js.
// Local WebGL viewer. Decodes only the packed, non-interleaved glTF layout
// created by portable.py. The public GLB itself uses standard glTF 2.0.
import * as T from 'three'
import { unpack } from './stream.js'
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js'
import { gunzipSync } from 'three/addons/libs/fflate.module.js'

const V = T.Vector3
export function rendererForCampus() {
  // Check on the actual drawing surface before Three installs its context error
  // listener. The full viewer can then fall back to a local print quietly.
  const canvas = document.createElement('canvas')
  const settings = { antialias: true, alpha: false, powerPreference: 'high-performance' }
  const context = canvas.getContext('webgl2', settings)
  if (!context) throw Error('WebGL 2 unavailable')
  return new T.WebGLRenderer({ ...settings, canvas, context })
}

export async function decompress(text) {
  let compressed
  if (Uint8Array.fromBase64) compressed = Uint8Array.fromBase64(text)
  else {
    const raw = atob(text)
    compressed = new Uint8Array(raw.length)
    for (let i = 0; i < raw.length; i++) compressed[i] = raw.charCodeAt(i)
  }
  if ('DecompressionStream' in window) {
    try {
      const stream = new Blob([compressed]).stream().pipeThrough(new DecompressionStream('gzip'))
      return await new Response(stream).arrayBuffer()
    } catch {}
  }
  return gunzipSync(compressed).buffer
}
async function imageTexture(blob) {
  let image
  try {
    image = await createImageBitmap(blob, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' })
  } catch {
    image = new Image()
    const src = URL.createObjectURL(blob)
    try {
      image.src = src
      await image.decode()
    } finally {
      URL.revokeObjectURL(src)
    }
  }
  const t = new T.Texture(image)
  t.colorSpace = T.SRGBColorSpace
  t.flipY = false
  t.wrapS = t.wrapT = T.RepeatWrapping
  t.anisotropy = 4
  t.needsUpdate = true
  return t
}
export async function assemble(buf, into, placement, library) {
  const { file, start, resources } = unpack(new Uint8Array(buf), library)
  const { nodes, bufferViews, accessors, meshes, materials, scenes } = file
  const pics = await Promise.all(
    resources.map((resource) => {
      // Reuse decoded CPU pixels and GPU textures for the optional surroundings.
      if (!resource.texture) resource.texture = imageTexture(new Blob([resource.data], { type: resource.type }))
      return resource.texture
    }),
  )
  const palette = materials.map((def) => {
    const pbr = def.pbrMetallicRoughness
    const tex = pbr.baseColorTexture
    const material = new T.MeshStandardMaterial({
      name: def.name,
      map: tex ? pics[file.textures[tex.index].source] : null,
      vertexColors: true,
      metalness: pbr.metallicFactor,
      roughness: pbr.roughnessFactor,
      side: T.DoubleSide,
      alphaTest: def.alphaMode === 'MASK' ? (def.alphaCutoff ?? 0.5) : 0,
      shadowSide: T.DoubleSide,
    })
    if (def.extras?.key === 'foliage' || def.extras?.key === 'spray') {
      material.color.setRGB(0.84, 0.93, 0.92)
      material.roughness = 0.76
    }
    if (def.extras?.key === 'leafCard') {
      // Outward normals describe the canopy as a whole. Three's usual double-sided
      // lighting reverses them on back faces, producing a dark seam at each crossing.
      material.userData.leafCard = true
      material.alphaTest = 0.5
      material.transparent = false
      material.depthWrite = true
      material.metalness = 0
      material.roughness = 0.87
      material.customProgramCacheKey = () => 'spherical-leaves-v1'
      material.onBeforeCompile = (shader) => {
        shader.fragmentShader = shader.fragmentShader.replace(
          '#include <normal_fragment_begin>',
          `#undef DOUBLE_SIDED
          #include <normal_fragment_begin>
          #define DOUBLE_SIDED`,
        )
      }
    }
    if (def.extras?.key === 'liquid') {
      material.userData.water = true
      material.envMapIntensity = 0.5
      material.metalness = 0.092
      material.roughness = 0.31
    }
    if (def.extras?.key === 'glazing') material.envMapIntensity = 1.2
    if (def.extras?.key === 'metal') material.envMapIntensity = 1.46
    return material
  })
  const types = { 5126: Float32Array, 5125: Uint32Array, 5123: Uint16Array, 5121: Uint8Array }
  const attrs = { POSITION: 'position', NORMAL: 'normal', COLOR_0: 'color', TEXCOORD_0: 'uv' }
  const data = (index) => {
    const a = accessors[index],
      v = bufferViews[a.bufferView]
    const span = { VEC2: 2, VEC3: 3, VEC4: 4, SCALAR: 1 }[a.type]
    return new T.BufferAttribute(
      new types[a.componentType](buf, start + v.byteOffset + (a.byteOffset || 0), a.count * span),
      span,
      !!a.normalized,
    )
  }
  const instances = new Map()
  function collect(i, parent, layer) {
    const node = nodes[i]
    if (node.extras?.zone?.startsWith('11 ') || node.extras?.zone?.includes('街树')) layer = 1
    if (node.extras?.zone?.startsWith('13 ')) layer = 2
    const m = new T.Matrix4()
      .compose(
        new V(...(node.translation || [0, 0, 0])),
        new T.Quaternion(...(node.rotation || [0, 0, 0, 1])),
        new V(...(node.scale || [1, 1, 1])),
      )
      .premultiply(parent)
    if (node.mesh != null) {
      const key = node.mesh + '_' + layer
      if (!instances.has(key)) instances.set(key, { layer, list: [], tints: [], index: node.mesh })
      const group = instances.get(key)
      group.list.push(m)
      if (node.extras?.leafTint) group.tints.push(node.extras.leafTint)
    }
    node.children?.forEach((k) => collect(k, m, layer))
  }
  const layers = Array.from({ length: 4 }, () => new T.Group())
  into.add(...layers)
  scenes[0].nodes.forEach((i) => collect(i, new T.Matrix4(), 0))
  const singles = new Map()
  function add(mesh, layer) {
    mesh.receiveShadow = mesh.castShadow = true
    mesh.matrixAutoUpdate = false
    mesh.updateMatrix()
    layers[layer].add(mesh)
  }
  for (const { index, list, tints, layer: category } of instances.values()) {
    // Only flowers and hedges have an optional high-detail pass. Trees do not
    // switch geometry between camera movement and rest.
    const name = meshes[index].name
    const substitute = placement && category === 1 && /^(花丛|绿篱)/.test(name)
    const layer = substitute ? 3 : category
    if (substitute) placement.set(name, list)
    for (const p of meshes[index].primitives) {
      const geometry = new T.BufferGeometry()
      for (const [name, ac] of Object.entries(p.attributes)) geometry.setAttribute(attrs[name], data(ac))
      // A pre-bake test export can have a texture but no vertex tint yet.
      if (!geometry.hasAttribute('color')) {
        const c = new Uint8Array(geometry.getAttribute('position').count * 4)
        geometry.setAttribute('color', new T.BufferAttribute(c.fill(255), 4, true))
      }
      geometry.setIndex(data(p.indices))
      const m = palette[p.material]
      if (list.length > 1 || tints.length) {
        const model = new T.InstancedMesh(geometry, m, list.length)
        list.forEach((world, i) => model.setMatrixAt(i, world))
        if (tints.length) {
          model.name = name
          model.userData.tree = true
          if (m.userData.leafCard) {
            if (list.length !== tints.length) throw Error('树冠颜色与树位不匹配')
            const tint = new T.Color()
            tints.forEach((rgb, i) => model.setColorAt(i, tint.fromArray(rgb)))
            model.instanceColor.needsUpdate = true
          }
        }
        model.computeBoundingSphere()
        add(model, layer)
      } else {
        const key = p.material + '_' + layer
        if (!singles.has(key)) singles.set(key, { layer, m, geos: [] })
        singles.get(key).geos.push(geometry.applyMatrix4(list[0]))
      }
    }
  }
  for (const { layer, m, geos } of singles.values()) {
    const merged = geos.length === 1 ? geos[0] : mergeGeometries(geos)
    merged.computeBoundingSphere()
    add(new T.Mesh(merged, m), layer)
  }
  return layers
}
export function sky() {
  const w = 256,
    h = 128,
    d = new Float32Array(w * h * 4)
  for (let j = 0; j < h; j++)
    for (let i = 0; i < w; i++) {
      const a = (i * Math.PI * 2) / w,
        lat = (j / h - 0.5) * Math.PI
      const y = Math.sin(lat)
      const c =
        y < -0.01 ? new T.Color('#949087') : new T.Color('#ecf3f6').lerp(new T.Color('#76abd2'), Math.max(0, y))
      if (y < 0.16 + 0.021 * Math.sin(a * 82) && y > -0.06) c.lerp(new T.Color('#9da59c'), 0.53)
      if (y > 0.13 && Math.cos(a - 1.02) > 0.972) c.addScalar(1.36 * Math.max(0, 1 - Math.abs(y - 0.52) * 4))
      d.set([c.r, c.g, c.b, 1], 4 * (j * w + i))
    }
  const tex = new T.DataTexture(d, w, h, T.RGBAFormat, T.FloatType)
  tex.mapping = T.EquirectangularReflectionMapping
  tex.needsUpdate = true
  return tex
}
// file:// does not allow fetch() for sibling files on all browsers. Read each private
// script once and release its string as soon as decoding starts. Never contact a server.
export function readLocal(src, globalName) {
  return new Promise((resolve, reject) => {
    const js = document.createElement('script')
    js.src = 'assets/' + src + '.js'
    js.onload = () => {
      const result = window[globalName]
      delete window[globalName]
      js.remove()
      if (typeof result === 'string' && result.length > 16) resolve(result)
      else reject(new Error('资源不完整 · ' + src))
    }
    js.onerror = () => {
      js.remove()
      reject(new Error('无法读取 ' + src))
    }
    document.head.append(js)
  })
}
export async function readModel(name, tag) {
  return decompress(await readLocal(name, tag))
}
export function makeNative(buffer, placement) {
  const dv = new DataView(buffer)
  const size = dv.getUint32(0, true),
    start = size + 4
  const table = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 4, size)))
  const group = new T.Group()
  const mat = new T.MeshStandardMaterial({
    name: '绿篱与花丛',
    vertexColors: true,
    side: T.DoubleSide,
    shadowSide: T.DoubleSide,
    roughness: 0.85,
    metalness: 0,
    flatShading: true,
    color: new T.Color().setRGB(1.05, 1.13, 1.04),
  })
  const total = { plants: 0, faces: 0, triangles: 0 }
  for (const [name, a] of Object.entries(table)) {
    if (!/^(花丛|绿篱)/.test(name)) throw Error('副本只允许加载花丛和绿篱')
    const list = placement.get(name)
    if (!list || list.length !== a.count) throw Error('植被实例不匹配')
    const geometry = new T.BufferGeometry()
    geometry.setAttribute(
      'position',
      new T.BufferAttribute(new Float32Array(buffer, start + a.pos, a.n * 3), 3),
    )
    geometry.setAttribute(
      'normal',
      new T.BufferAttribute(new Int8Array(buffer, start + a.norm, a.n * 3), 3, true),
    )
    geometry.setAttribute(
      'color',
      new T.BufferAttribute(new Uint8Array(buffer, start + a.color, a.n * 4), 4, true),
    )
    const Index = a.n < 65536 ? Uint16Array : Uint32Array
    geometry.setIndex(new T.BufferAttribute(new Index(buffer, start + a.indices, a.nt * 3), 1))
    geometry.computeBoundingSphere()
    const mesh = new T.InstancedMesh(geometry, mat, a.count)
    mesh.name = name
    mesh.castShadow = mesh.receiveShadow = true
    mesh.matrixAutoUpdate = false
    mesh.frustumCulled = false
    mesh.userData.instances = list.map((m) => ({ m, sphere: geometry.boundingSphere.clone().applyMatrix4(m) }))
    list.forEach((m, i) => mesh.setMatrixAt(i, m))
    mesh.instanceMatrix.setUsage(T.DynamicDrawUsage)
    group.add(mesh)
    total.plants += list.length
    total.faces += a.count * a.faces
    total.triangles += a.count * a.nt
  }
  if (total.plants !== 1347 || group.children.length !== placement.size) throw Error('花丛与绿篱数量不完整')
  group.userData = total
  return group
}

// Only cull outside the camera after the cached sun pass. Off-screen trees cast shadows too.
const frustum = new T.Frustum(),
  vp = new T.Matrix4()
export function cullPlants(group, camera, shadows) {
  frustum.setFromProjectionMatrix(vp.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse))
  for (const obj of group.children) {
    let i = 0
    for (const p of obj.userData.instances)
      if (shadows || frustum.intersectsSphere(p.sphere)) obj.setMatrixAt(i++, p.m)
    obj.count = i
    obj.instanceMatrix.needsUpdate = true
  }
}
