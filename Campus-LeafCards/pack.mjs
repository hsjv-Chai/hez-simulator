import { strict as assert } from 'node:assert'
import { inspect, filter, bundled, dependent } from './web/stream.js'

// Verify actual bytes, not just names, before sharing campus textures with the
// optional district. Keeping offsets fixed makes the entire stream reversible.
export function pack(source, library, link) {
  const bytes = Buffer.from(source)
  const layout = inspect(bytes)
  const { magic, file, start } = layout
  assert.equal(magic, 'glTF')
  assert.equal(new Set(file.accessors.map((a) => a.bufferView)).size, file.accessors.length)
  for (const img of file.images) {
    const v = file.bufferViews[img.bufferView]
    const offset = start + v.byteOffset
    const data = bytes.subarray(offset, offset + v.byteLength)
    assert(img.name)
    if (link) {
      assert(data.equals(library.get(img.name)), img.name)
      data.fill(0)
    } else {
      assert(!library.has(img.name))
      library.set(img.name, data)
    }
  }
  filter(bytes, layout, true)
  bytes.write(link ? dependent : bundled, 0, 4, 'ascii')
  return bytes
}
