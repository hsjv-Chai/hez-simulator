// Run serially so the movement measurements do not compete with other viewers.
import { execFileSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { readFileSync, writeFileSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
const here = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const out = resolve(here, '../滨江校区·叶簇优化版')
const files = [
  '滨江校区·独立沙盘.html',
  '离线查看器/打开校园.html',
  '离线查看器/assets/mesh.js',
  '离线查看器/assets/district.js',
  '离线查看器/assets/garden.js',
  '树木对照.html',
  '五种乔木.glb',
]
const cases = [
  ['build.mjs', '--reference'],
  ['tests/compare.mjs'],
  ['tests/compare.mjs', '--survey'],
  ['build.mjs', '--preview'],
  ['tests/preview.mjs'],
  ['tests/browser.mjs'],
  ['tests/submissions.mjs'],
]
for (const job of cases) {
  console.log('Running', ...job)
  execFileSync(process.execPath, job, { cwd: here, stdio: 'inherit' })
}
const hashes = Object.fromEntries(
  files.map((name) => [
    name,
    createHash('sha256')
      .update(readFileSync(resolve(out, name)))
      .digest('hex'),
  ]),
)
const report = { completed: cases, sha256: hashes }
writeFileSync(resolve(out, '验证/浏览器总检.json'), JSON.stringify(report, null, 2) + '\n')
console.log('Verified both viewers and the tree inspection page.')
