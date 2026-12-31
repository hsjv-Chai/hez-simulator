// Reduce the source tree's connected wood before duplicating the template.
// Local metres bound the error on thin twigs independently of tree height.
import { MeshoptSimplifier as simplifier } from 'meshoptimizer'
import { readFileSync, writeFileSync } from 'node:fs'

await simplifier.ready
const input = Uint8Array.from(readFileSync(0)).buffer
const [count, vertices] = new Uint32Array(input, 0, 2)
const points = new Float32Array(input, 8, vertices * 3)
const faces = new Uint32Array(input, 8 + points.byteLength, count)
const data = []
for (const [budget, error] of [
  [Number(process.argv[2]), 0.009],
  [Number(process.argv[3]), 0.034],
]) {
  const [indices] = simplifier.simplify(faces, points, 3, 3 * budget, error, ['ErrorAbsolute', 'Prune'])
  data.push(
    Buffer.from(new Uint32Array([indices.length]).buffer),
    Buffer.from(indices.buffer, indices.byteOffset, indices.byteLength),
  )
}
writeFileSync(1, Buffer.concat(data))
