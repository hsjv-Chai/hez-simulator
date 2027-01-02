// The plaza and the campus use the same quantized Meshopt vertex stream.
import { readFileSync, writeFileSync, statSync } from 'node:fs'
import { insideViews } from '../src/stations.js'
import { fileURLToPath } from 'node:url'
import { packageGLB, treeTemplates } from '../../tools/gltf.mjs'
import { brotliCompressSync, constants } from 'node:zlib'

const raw = fileURLToPath(new URL('../../../.test/campus/export/', import.meta.url))
const out = fileURLToPath(new URL('../assets/', import.meta.url))
const get = (name) => JSON.parse(readFileSync(name))
const { chunks, info, lod } = get(raw + 'groups.json')
const plants = get(out + 'plants.json')
treeTemplates(plants, out)
const index = {}
const rooms = new Set(insideViews.map((v) => 'room-' + v.house))
for (const [name, chunk] of Object.entries(chunks)) {
  if (name.startsWith('room-') && !rooms.has(name)) continue
  let next = 0
  function emit(parts) {
    const file = next ? name + '-part-' + next : name
    const bytes = packageGLB(file, parts, raw, out, info, { splitAttributes: true })
    const compressed = brotliCompressSync(readFileSync(out + file + '.glb'), {
      params: { [constants.BROTLI_PARAM_QUALITY]: 6 },
    })
    const counts = parts.map((part) => statSync(raw + part + '.indices').size / 12)
    const faces = counts.reduce((a, b) => a + b, 0)
    if (compressed.length > 980000 && /^(leaves-|area-|near-)/.test(name)) {
      // A template and its far LOD must always arrive together. Cut near
      // the median triangle, respecting those pairs and spatial batches.
      let mid = 0,
        sum = 0
      for (let i = 1; i < parts.length; i++) {
        sum += counts[i - 1]
        if (parts[i].endsWith('-far')) continue
        mid = i
        if (sum >= faces / 2) break
      }
      if (mid) {
        emit(parts.slice(0, mid))
        emit(parts.slice(mid))
        return
      }
    }
    index[file] = [faces, compressed.length]
    if (chunk.bounds) index[file].push(chunk.bounds)
    console.log(file, faces, bytes, compressed.length)
    next++
  }
  emit(chunk.parts)
}
writeFileSync(out + 'chunks.json', JSON.stringify(index))
for (const [name, [n, a, b]] of Object.entries(lod)) console.log(name, n + ' × ' + a + ' / ' + b)
