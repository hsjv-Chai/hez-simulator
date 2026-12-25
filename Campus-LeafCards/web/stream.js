// The two HTML pages use a lossless filter before gzip. The three user-facing
// GLB files are ordinary, independent glTF 2.0 assets. No geometry is quantized.
export const bundled = 'LCA1'
export const dependent = 'LCD1'

export function inspect(bytes) {
  const dv = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength)
  const magic = String.fromCharCode(...bytes.subarray(0, 4))
  if (dv.getUint32(4, true) !== 2 || dv.getUint32(8, true) !== bytes.length) throw Error('Invalid model length')
  const size = dv.getUint32(12, true)
  const file = JSON.parse(new TextDecoder().decode(bytes.subarray(20, 20 + size)))
  const start = 28 + size
  return { file, start, magic }
}

// Each attribute in these exported meshes has a single, tightly packed view.
// Group equal byte positions and encode deltas. A browser only needs one
// temporary buffer, bounded by the largest accessor (under 1.6 MB here).
export function filter(bytes, { file, start }, encode) {
  let scratch = new Uint8Array(0)
  for (const a of file.accessors) {
    const n = a.count
    if (n < 64) continue
    const v = file.bufferViews[a.bufferView],
      base = start + v.byteOffset
    const size = v.byteLength,
      stride = size / n
    if (a.byteOffset || v.byteStride || ![2, 4, 8, 12].includes(stride))
      throw Error('Unsupported vertex layout')
    if (scratch.length < size) scratch = new Uint8Array(size)
    scratch.set(bytes.subarray(base, base + size))
    for (let c = 0; c < stride; c++) {
      let previous = 0
      const row = c * n
      if (encode) {
        for (let i = 0; i < n; i++) {
          const b = scratch[stride * i + c]
          bytes[base + row + i] = b - previous
          previous = b
        }
      } else {
        for (let i = 0; i < n; i++) {
          previous = (previous + scratch[row + i]) & 255
          bytes[base + stride * i + c] = previous
        }
      }
    }
  }
}

export function unpack(bytes, library = new Map()) {
  const layout = inspect(bytes)
  const { magic, file, start } = layout
  if (magic !== bundled && magic !== dependent && magic !== 'glTF') throw Error('Invalid geometry stream')
  if (magic !== 'glTF') {
    filter(bytes, layout, false)
    bytes.set([103, 108, 84, 70]) // glTF
  }
  const resources = file.images.map((img) => {
    const v = file.bufferViews[img.bufferView],
      offset = start + v.byteOffset
    const data = bytes.subarray(offset, offset + v.byteLength)
    if (magic === dependent) {
      const shared = library.get(img.name)
      if (!shared || shared.data.length !== v.byteLength || shared.type !== img.mimeType)
        throw Error('Missing shared texture')
      data.set(shared.data)
      return shared
    }
    const item = { data, type: img.mimeType }
    if (magic === bundled) library.set(img.name, item)
    return item
  })
  return { file, start, resources }
}
