// Standard binary glTF with quantized vertices and Meshopt streams.
// Blender's labelled groups become separate, independently cacheable chunks.
import { readFileSync, writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { MeshoptEncoder as encoder } from 'meshoptimizer'

const root = fileURLToPath(new URL('../', import.meta.url))
await encoder.ready
const pad = (n) => (4 - (n % 4)) % 4
const clamp = (v) => Math.min(1, Math.max(0, v))
const meshopt = 'EXT_meshopt_compression'
const extensions = [meshopt, 'KHR_mesh_quantization']
const copyright = '杭州二中 · 滨江校区 | © OpenStreetMap contributors, ODbL 1.0 | Poly Haven, CC0'

export function packageGLB(name, parts, raw, dest, metadata = {}, { splitAttributes = false } = {}) {
  const doc = {
    asset: { version: '2.0', generator: 'Campus-Plaza', copyright },
    extensionsUsed: extensions,
    extensionsRequired: extensions,
    scenes: [{ nodes: [] }],
    scene: 0,
    accessors: [],
    nodes: [],
    meshes: [],
    bufferViews: [],
    buffers: [{ byteLength: 0 }, { byteLength: 0, extensions: { [meshopt]: { fallback: true } } }],
  }
  const chunks = []
  function view(input, count, stride, mode) {
    const data = encoder.encodeGltfBuffer(input, count, stride, mode)
    const [src, dst] = doc.buffers
    const ext = {
      buffer: 0,
      byteOffset: src.byteLength,
      byteLength: data.length,
      byteStride: stride,
      count,
      mode,
    }
    const def = {
      buffer: 1,
      byteOffset: dst.byteLength,
      byteLength: count * stride,
      extensions: { [meshopt]: ext },
      target: mode === 'ATTRIBUTES' ? 34962 : 34963,
    }
    if (mode === 'ATTRIBUTES') def.byteStride = stride
    chunks.push(data, Buffer.alloc(pad(data.length)))
    src.byteLength += data.length + pad(data.length)
    dst.byteLength += def.byteLength + pad(def.byteLength)
    return doc.bufferViews.push(def) - 1
  }
  const attribute = (bufferView, count, byteOffset, componentType, type, options) =>
    doc.accessors.push({ bufferView, count, byteOffset, componentType, type, ...options }) - 1

  function add(part) {
    const vertices = new Float32Array(Uint8Array.from(readFileSync(raw + part + '.vertices')).buffer)
    const indices = new Uint32Array(Uint8Array.from(readFileSync(raw + part + '.indices')).buffer)
    const [remap, count] = encoder.reorderMesh(indices, true, true)
    const lo = [Infinity, Infinity, Infinity],
      hi = lo.map(() => -Infinity)
    for (let i = 0; i < vertices.length; i += 10) {
      for (let j = 0; j < 3; j++) {
        lo[j] = Math.min(lo[j], vertices[i + j])
        hi[j] = Math.max(hi[j], vertices[i + j])
      }
    }
    // Uniform scale preserves the source unit normals, including at hard edges.
    const extent = Math.max(...hi.map((v, j) => v - lo[j]))
    const stride = 20
    const bytes = new Uint8Array(count * stride)
    const v = new DataView(bytes.buffer)
    for (let i = 0; i < remap.length; i++) {
      if (remap[i] === 0xffffffff) continue
      const offset = remap[i] * stride,
        from = i * 10
      for (let j = 0; j < 3; j++) {
        v.setUint16(offset + j * 2, Math.round((65535 * (vertices[from + j] - lo[j])) / extent), true)
        v.setInt8(offset + 8 + j, Math.round(127 * vertices[from + j + 3]))
        v.setUint8(offset + 12 + j, Math.round(clamp(vertices[from + j + 6]) * 255))
      }
      v.setUint8(offset + 16, vertices[from + 9])
    }
    // Three creates an interleaved buffer for each component type. A mixed
    // U16 / I8 / U8 view therefore uploads its full stride three times.
    // Split by type offline, retaining four-byte alignment and identical
    // quantized values. The original plaza uses its existing file layout.
    function stream(first, words) {
      const src = new Uint32Array(bytes.buffer)
      const dst = new Uint32Array(count * words)
      for (let i = 0; i < count; i++)
        for (let j = 0; j < words; j++) dst[i * words + j] = src[i * (stride / 4) + first + j]
      return view(new Uint8Array(dst.buffer), count, words * 4, 'ATTRIBUTES')
    }
    const position = splitAttributes ? stream(0, 2) : view(bytes, count, stride, 'ATTRIBUTES')
    const normal = splitAttributes ? stream(2, 1) : position
    const paint = splitAttributes ? stream(3, 2) : position
    const attributes = {
      POSITION: attribute(position, count, 0, 5123, 'VEC3', {
        min: [0, 0, 0],
        max: hi.map((x, j) => Math.round(((x - lo[j]) * 65535) / extent)),
        normalized: true,
      }),
      NORMAL: attribute(normal, count, splitAttributes ? 0 : 8, 5120, 'VEC3', { normalized: true }),
      COLOR_0: attribute(paint, count, splitAttributes ? 0 : 12, 5121, 'VEC3', { normalized: true }),
      _SURFACE: attribute(paint, count, splitAttributes ? 4 : 16, 5121, 'SCALAR'),
    }
    const ib = count < 65535 ? Uint16Array.from(indices) : indices
    const iv = view(new Uint8Array(ib.buffer), ib.length, ib.BYTES_PER_ELEMENT, 'TRIANGLES')
    const topology = attribute(iv, ib.length, 0, ib.BYTES_PER_ELEMENT === 2 ? 5123 : 5125, 'SCALAR')
    const mesh = doc.meshes.push({ name: part, primitives: [{ attributes, indices: topology }] }) - 1
    doc.scenes[0].nodes.push(
      doc.nodes.push({
        mesh,
        name: part,
        translation: lo,
        scale: [extent, extent, extent],
        extras: metadata[part],
      }) - 1,
    )
  }
  parts.forEach(add)
  const json = Buffer.from(JSON.stringify(doc))
  const size = json.length + pad(json.length)
  const header = Buffer.alloc(20)
  const body = Buffer.concat(chunks)
  header.write('glTF')
  header.writeUInt32LE(2, 4)
  header.writeUInt32LE(28 + size + body.length, 8)
  header.writeUInt32LE(size, 12)
  header.write('JSON', 16)
  const bin = Buffer.alloc(8)
  bin.writeUInt32LE(body.length)
  bin.write('BIN', 4)
  const file = Buffer.concat([header, json, Buffer.alloc(pad(json.length), 32), bin, body])
  writeFileSync(dest + name + '.glb', file)
  return file.length
}

export function treeTemplates(instances, dest) {
  const source = readFileSync(root + '../Campus-LeafCards/demo/trees.glb')
  const offset = source.readUInt32LE(12)
  const trees = JSON.parse(source.toString('utf8', 20, offset + 20))
  const groups = {}
  const data = source.subarray(28 + offset)
  for (const mesh of trees.meshes) {
    const style = mesh.extras.treeType
    if (!instances.some((p) => p[0] === style)) continue
    groups[style] = mesh.primitives.map((part) => {
      function read(index) {
        const acc = trees.accessors[index]
        const view = trees.bufferViews[acc.bufferView]
        const Type = { 5126: Float32Array, 5123: Uint16Array, 5121: Uint8Array }[acc.componentType]
        return new Type(
          data.buffer,
          data.byteOffset + (view.byteOffset || 0),
          view.byteLength / Type.BYTES_PER_ELEMENT,
        )
      }
      const p = read(part.attributes.POSITION)
      const n = read(part.attributes.NORMAL)
      const c = read(part.attributes.COLOR_0)
      const t = part.attributes.TEXCOORD_0 !== undefined && read(part.attributes.TEXCOORD_0)
      const index = read(part.indices)
      const vertices = Buffer.alloc((16 * p.length) / 3)
      for (let i = 0; i < p.length / 3; i++) {
        for (let j = 0; j < 3; j++) {
          vertices.writeInt16LE(Math.round(p[i * 3 + j] * 1600), i * 16 + j * 2)
          vertices.writeInt8(Math.round(n[i * 3 + j] * 127), i * 16 + 6 + j)
          vertices.writeUInt8(c[i * 4 + j], i * 16 + 9 + j)
        }
        if (t)
          for (let j = 0; j < 2; j++)
            vertices.writeUInt16LE(Math.round(clamp(t[i * 2 + j]) * 65535), i * 16 + 12 + j * 2)
      }
      return [
        vertices.toString('base64'),
        Buffer.from(index.buffer, index.byteOffset, index.byteLength).toString('base64'),
      ]
    })
  }
  writeFileSync(dest + 'trees.json', JSON.stringify(groups))
}
