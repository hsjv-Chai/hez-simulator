// Verify the *shipped* compressed meshes, not the intermediate Blender arrays.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { MeshoptDecoder } from 'meshoptimizer'
import { walkable } from '../src/navigation.js'
import views from '../src/views.json' with { type: 'json' }
const asset = (name) => readFileSync(new URL('../assets/' + name, import.meta.url))

function glb(name) {
  const data = asset(name + '.glb')
  assert.equal(data.toString('ascii', 0, 4), 'glTF')
  assert.equal(data.readUInt32LE(4), 2)
  assert.equal(data.readUInt32LE(8), data.length)
  const n = data.readUInt32LE(12)
  const doc = JSON.parse(data.toString('utf8', 20, 20 + n))
  assert.ok(!doc.buffers.some((b) => b.uri), 'no external files allowed')
  const raw = data.subarray(28 + n)
  return doc.nodes.map((node) => {
    const prim = doc.meshes[node.mesh].primitives[0]
    const decode = (i) => {
      const a = doc.accessors[i]
      const { byteOffset, byteLength, count, byteStride, mode } =
        doc.bufferViews[a.bufferView].extensions.EXT_meshopt_compression
      const dst = new Uint8Array(count * byteStride)
      MeshoptDecoder.decodeGltfBuffer(
        dst,
        count,
        byteStride,
        raw.subarray(byteOffset, byteOffset + byteLength),
        mode,
      )
      return { dst, count, byteStride }
    }
    const { dst, count, byteStride } = decode(prim.attributes.POSITION)
    const positions = new Float32Array(count * 3)
    const v = new DataView(dst.buffer)
    for (let i = 0; i < count; i++)
      for (let c = 0; c < 3; c++) {
        positions[3 * i + c] =
          node.translation[c] + (node.scale[c] * v.getUint16(i * byteStride + c * 2, true)) / 65535
      }
    const f = decode(prim.indices)
    const indices = f.byteStride === 2 ? new Uint16Array(f.dst.buffer) : new Uint32Array(f.dst.buffer)
    assert.equal(indices.length % 3, 0)
    assert.ok(indices.every((i) => i < count))
    return { name: node.name, positions, indices }
  })
}

test('obstacles in the delivered GLBs do not intrude into accessible space', async () => {
  await MeshoptDecoder.ready
  const groups = ['plaza', 'skyline', 'fountain', 'inscriptions', 'terrace'].flatMap(glb)
  assert.deepEqual(groups.map((m) => m.name).sort(), [
    'border',
    'east',
    'facade',
    'floor',
    'gate',
    'gate-detail',
    'horizon',
    'pool',
    'spray',
    'water',
    'west-detail',
  ])
  let checked = 0
  for (const { positions: p, indices: f, name } of groups) {
    const sample = (m, n) => {
      const steps = Math.max(1, Math.ceil(Math.hypot(p[m] - p[n], p[m + 2] - p[n + 2]) / 0.2))
      for (let t = 0; t < steps; t++) {
        const z = p[m + 1] + ((p[n + 1] - p[m + 1]) * t) / steps
        if (z < 0.135 || z > 2.04) continue
        const x = p[m] + ((p[n] - p[m]) * t) / steps,
          y = -(p[m + 2] + ((p[n + 2] - p[m + 2]) * t) / steps)
        checked++
        if (walkable(x, y)) assert.fail(name + ' intersects the path at ' + [x, y, z])
      }
    }
    for (let i = 0; i < f.length; i += 3) {
      const a = f[i] * 3,
        b = f[i + 1] * 3,
        c = f[i + 2] * 3
      if (Math.max(p[a + 1], p[b + 1], p[c + 1]) < 0.135 || Math.min(p[a + 1], p[b + 1], p[c + 1]) > 2.04)
        continue
      sample(a, b)
      sample(b, c)
      sample(c, a)
    }
  }
  assert.ok(checked > 10000)
  console.log('plaza obstacle samples', checked)
})
test('trunks, bushes and planting beds have clearance', () => {
  for (const [style, x, z, q, w, h, d] of JSON.parse(asset('plants.json'))) {
    assert.ok(Math.abs(x) + Math.abs(q) > 0.1, 'unplaced tree at zero')
    if ((h && z - h / 2 >= 1.78) || z + (h ?? w) / 2 < 0.2) continue
    for (let i = 0; i <= 24; i++) {
      const theta = (i / 12) * Math.PI
      const dx = i === 24 ? 0 : (d ? w * 0.4 : 0.45) * Math.sin(theta),
        dy = i === 24 ? 0 : (d ? d * 0.4 : 0.45) * Math.cos(theta)
      assert.equal(walkable(x + dx, -q + dy), false, style + ' ' + [x, -q])
    }
  }
})
test('optional masonry textures retain the original 1K detail within an 800 KB budget', () => {
  let bytes = 0
  for (const key of ['brick', 'grain']) {
    const image = asset(key + '-hd.webp')
    bytes += image.byteLength
    const start = image.indexOf(Buffer.from('VP8 '))
    assert.ok(start >= 12)
    assert.equal(image.readUInt16LE(start + 14) & 0x3fff, 1024)
    assert.equal(image.readUInt16LE(start + 16) & 0x3fff, 1024)
  }
  assert.ok(bytes < 800000)
})
test('five panoramas have a preview and a complete padded 8×4 WebP pyramid', () => {
  assert.equal(views.length, 5)
  for (const v of views) {
    const path = 'pano/' + v.id + '/'
    assert.ok(asset(path + 'thumb.webp').byteLength > 100)
    assert.ok(asset(path + 'preview.webp').byteLength > 5000)
    for (let row = 0; row < 4; row++)
      for (let col = 0; col < 8; col++) {
        const image = asset(path + col + '-' + row + '.webp')
        assert.equal(image.toString('ascii', 8, 12), 'WEBP')
        const start = image.indexOf(Buffer.from('VP8 '))
        assert.ok(start >= 12)
        assert.equal(image.readUInt16LE(start + 14) & 0x3fff, 1028)
        assert.equal(image.readUInt16LE(start + 16) & 0x3fff, 1028)
      }
  }
})
