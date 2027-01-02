import { readFileSync, writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { packageGLB } from '../../tools/gltf.mjs'
import { brotliCompressSync, constants } from 'node:zlib'

const raw = fileURLToPath(new URL('../../../.test/campus/export/', import.meta.url))
const out = fileURLToPath(new URL('../assets/', import.meta.url))
const studies = JSON.parse(readFileSync(raw + 'studies.json'))
const catalog = []
for (const { parts, details, ...info } of studies) {
  const key = 'study-' + info.id
  // Keep the camera transforms with the optional model. The visitor's
  // first request only needs the short labels shown in the directory.
  info.details = details.map(({ file, bounds, parts, faces }) => {
    packageGLB(file, parts, raw, out, {}, { splitAttributes: true })
    return { file, bounds, faces }
  })
  const extras = { [parts[0]]: { cameras: info.cameras, details: info.details } }
  const bytes = packageGLB(key, parts, raw, out, extras, { splitAttributes: true })
  const { length } = brotliCompressSync(readFileSync(out + key + '.glb'), {
    params: { [constants.BROTLI_PARAM_QUALITY]: 6 },
  })
  console.log(key, info.cameras.length, bytes, length)
  catalog.push(info)
}
writeFileSync(out + 'studies.json', JSON.stringify(catalog))
