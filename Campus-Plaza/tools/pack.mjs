// Standard binary glTF with quantized interleaved vertices and Meshopt streams.
import { readFileSync, writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { packageGLB, treeTemplates } from './gltf.mjs'
const root = fileURLToPath(new URL('../', import.meta.url))
const raw = root + '../.test/plaza/export/'
const dest = root + 'assets/'

function pack(name, parts) {
  console.log(name, packageGLB(name, parts, raw, dest))
}

pack('plaza', ['pool', 'water', 'floor', 'border', 'gate', 'east', 'facade'])
pack('skyline', ['horizon'])
pack('fountain', ['spray'])
pack('inscriptions', ['gate-detail'])
pack('terrace', ['west-detail'])
const instances = JSON.parse(readFileSync(raw + 'plants.json'))
if (instances.some((a) => Math.abs(a[1]) + Math.abs(a[3]) < 0.1)) throw Error('Missing instance coordinates')
writeFileSync(dest + 'plants.json', JSON.stringify(instances))

// Keep just the plaza's instancing templates. The foliage atlas is fetched once.
treeTemplates(instances, dest)
