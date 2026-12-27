// The plaza and the campus use the same quantized Meshopt vertex stream.
import { readFileSync, writeFileSync } from 'node:fs'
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
  const { faces } = chunk
  const bytes = packageGLB(name, chunk.parts, raw, out, info, { splitAttributes: true })
  const compressed = brotliCompressSync(readFileSync(out + name + '.glb'), {
    params: { [constants.BROTLI_PARAM_QUALITY]: 6 },
  })
  index[name] = [faces, compressed.length]
  console.log(name, faces, bytes, compressed.length)
}
writeFileSync(out + 'chunks.json', JSON.stringify(index))
for (const [name, [n, a, b]] of Object.entries(lod)) console.log(name, n + ' × ' + a + ' / ' + b)
