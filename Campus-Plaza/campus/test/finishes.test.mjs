import assert from 'node:assert/strict'
import { test } from 'node:test'
import { readFileSync } from 'node:fs'
import { Texture } from 'three'
import { MeshoptDecoder } from 'meshoptimizer'
import { makeSurfaces } from '../../src/surfaces.js'
import { createQuality } from '../../src/quality.js'
import { finishArea, finishMaps, finishMode } from '../src/finishes.js'
import { views } from '../src/stations.js'
import { bundles } from '../src/levels.js'
import studies from '../assets/studies.json' with { type: 'json' }
import finishes from '../tools/finishes.json' with { type: 'json' }
import chunks from '../assets/chunks.json' with { type: 'json' }

test('every station and connecting stair has the correct material lighting mode', () => {
  for (const v of views) {
    const floor = v.house && v.id
    assert.equal(finishArea(floor, false), v.house === 'tower' ? 1 : !v.house ? 2 : 3, v.id)
    assert.equal(finishArea(floor, true), 0)
  }
  for (const [house, levels] of Object.entries(bundles))
    for (const floor of levels) assert.equal(finishArea(floor, false), house === 'summit' ? 1 : 3)
})

test('brief resolution cooldowns keep the finish, sustained overload sheds it until recovery', () => {
  const u = makeSurfaces({}, true).uniforms
  const sheets = finishMaps(u, '/', 4, false)
  const q = createQuality(false)
  const state = { hd: true, finishes: true }
  let time = 0
  function run(n, interval) {
    for (let i = 0; i < n; i++) q.sample((time += interval), interval)
    const mode = finishMode(state, !q.fullScale())
    sheets.apply('', false, mode, false)
  }
  run(130, 16.67)
  const map = new Texture()
  sheets.next(() => true).install(map)
  run(2, 30)
  assert.equal(q.canEnhance(time), false)
  assert.equal(u.finishMap.value, map)
  assert.equal(sheets.status(), 'enhanced')
  run(140, 34)
  assert.equal(sheets.status(), 'limited')
  assert.equal(u.finishMap.value, null)
  run(400, 16.67)
  assert.equal(u.finishMap.value, map)
})

test('one atlas serves the whole walk and late responses cannot re-enable a disabled finish', () => {
  for (const compact of [true, false]) {
    const u = makeSurfaces({}, true).uniforms
    const sheets = finishMaps(u, '/', 16, compact)
    const go = (floor = '', mode = 'enhanced', save = false) => sheets.apply(floor, false, mode, save)
    const next = () => sheets.next((task) => !task.texture)
    go()
    const stale = next()
    assert.equal(stale.url, compact ? '/finish-lite.webp' : '/finish.webp')
    assert.equal(sheets.status(), 'pending')
    go('lounge', 'original')
    let disposed = false
    const old = new Texture()
    old.addEventListener('dispose', () => (disposed = true))
    stale.install(old)
    assert.ok(disposed)
    assert.equal(sheets.status(), 'original')
    assert.equal(next(), null)
    go('gallery', 'enhanced', true)
    assert.equal(sheets.status(), 'off')
    assert.equal(next(), null)
    go('ibglass')
    const tex = new Texture()
    next().install(tex)
    for (const view of views) {
      go(view.house && view.id)
      assert.equal(sheets.status(), 'enhanced')
      assert.equal(u.finishMap.value, tex)
      assert.equal(tex.anisotropy, 4)
      assert.equal(next(), null)
    }
    for (const mode of ['off', 'original', 'limited']) {
      go('', mode)
      assert.equal(u.finishMap.value, null)
      assert.deepEqual(u.finishZone.value.toArray(), [0, 0])
    }
    go('lounge')
    assert.equal(u.finishMap.value, tex)
    assert.deepEqual(u.finishZone.value.toArray(), [1, 1])
  }
})

test('the paint byte for every tagged face is constant, in range and in the existing buffer', async () => {
  await MeshoptDecoder.ready
  const ids = Object.keys(finishes)
  const all = Object.values(finishes).flat()
  assert.equal(new Set(all).size, all.length)
  const seen = new Set()
  const marked = new Set()
  const files = [
    ...Object.keys(chunks),
    ...studies.flatMap((v) => ['study-' + v.id, ...v.details.map((d) => d.file)]),
  ]
  for (const name of files) {
    const bytes = readFileSync(new URL('../assets/' + name + '.glb', import.meta.url))
    const n = bytes.readUInt32LE(12)
    const doc = JSON.parse(bytes.toString('utf8', 20, 20 + n))
    const read = (a) => {
      const view = doc.bufferViews[a.bufferView].extensions.EXT_meshopt_compression
      const { count, byteStride, byteOffset, byteLength, mode } = view
      const raw = new Uint8Array(count * byteStride)
      const start = 28 + n + byteOffset
      MeshoptDecoder.decodeGltfBuffer(raw, count, byteStride, bytes.subarray(start, start + byteLength), mode)
      return { raw, byteStride }
    }
    for (const mesh of doc.meshes) {
      const { attributes, indices } = mesh.primitives[0]
      const a = doc.accessors[attributes._SURFACE]
      if (a.type === 'SCALAR') continue
      assert.equal(a.type, 'VEC2')
      marked.add(name)
      assert.equal(a.bufferView, doc.accessors[attributes.COLOR_0].bufferView)
      const paint = read(a)
      assert.equal(paint.byteStride, 8)
      const faces = read(doc.accessors[indices])
      const order =
        faces.byteStride === 2 ? new Uint16Array(faces.raw.buffer) : new Uint32Array(faces.raw.buffer)
      const tag = (j) => paint.raw[order[j] * 8 + a.byteOffset + 1]
      for (let i = 0; i < order.length; i += 3) {
        const id = tag(i)
        assert.ok(id <= ids.length && id === tag(i + 1) && id === tag(i + 2), mesh.name)
        if (id) seen.add(ids[id - 1])
      }
    }
  }
  for (const house of new Set(views.map((v) => v.house).filter(Boolean)))
    assert.ok(marked.has('room-' + house), house)
  for (const v of studies) assert.ok(marked.has('study-' + v.id), v.id)
  assert.deepEqual(seen, new Set(ids))
})
