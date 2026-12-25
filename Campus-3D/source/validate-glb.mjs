import { readFileSync, writeFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { resolve } from 'node:path'
const require = createRequire(resolve(process.argv[2] || '.', 'package.json'))
const { validateBytes } = require('gltf-validator')
const filename = process.argv[3] || '滨江校区.glb'
const bytes = new Uint8Array(readFileSync(filename))
const data = await validateBytes(bytes, { maxIssues: 120, uri: filename })
console.log(
  'Khronos glTF Validator',
  data.validatorVersion,
  'errors',
  data.issues.numErrors,
  'warnings',
  data.issues.numWarnings,
  'infos',
  data.issues.numInfos,
)
console.log(data.issues.messages.slice(0, 5))
console.log(data.info.totalVertexCount, 'vertices', data.info.totalTriangleCount, 'triangles')
writeFileSync(process.argv[4] || 'validation/glTF.json', JSON.stringify(data, null, 2))
if (data.issues.numErrors > 0) process.exitCode = 1
