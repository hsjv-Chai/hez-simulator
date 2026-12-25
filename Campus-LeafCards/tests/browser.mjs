// Run the project's UI regression tests on independent copies of the scripts.
// All input and output paths, plus UI assertions changed by this fork, are explicit.
import { readFileSync, writeFileSync, mkdirSync, copyFileSync } from 'node:fs'
import { spawnSync } from 'node:child_process'
import { resolve, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'
import { strict as assert } from 'node:assert'
const here = dirname(fileURLToPath(import.meta.url))
const root = resolve(here, '../..')
const work = resolve(root, '.test/leaf-cards')
const cache = resolve(here, '../.test/browser')
const qa = resolve(work, 'qa')
const output = resolve(root, '滨江校区·叶簇优化版')
const read = (name) => readFileSync(resolve(root, name), 'utf8')
const write = (name, src) => writeFileSync(resolve(cache, name + '.mjs'), src)
const orig = (name) => read('campus-viewer/tests/' + name + '.mjs')
const old = (name) => read('Campus-3D/source/view/' + name + '.mjs')
for (const dir of [cache, qa, resolve(output, '验证')]) mkdirSync(dir, { recursive: true })
write(
  'launch',
  orig('launch')
    .replace("new URL('../../',", "new URL('../../../',")
    .replace("'.test/campus-viewer'", "'.test/leaf-cards'")
    .replace("'滨江校区·离线查看器/打开校园.html'", "'滨江校区·叶簇优化版/离线查看器/打开校园.html'"),
)
write(
  'check',
  orig('check')
    .replace(
      'await open(process.env.PAGE||viewer)',
      `await open(viewer)
  await selected('model/all')
  await stable()
  assert.equal(await attr('#model canvas','data-trees'),'545')
  assert.equal(await attr('#model canvas','data-understory'),'1347')
  await click(button('pano'))`,
    )
    .replace("'data-native'),'1892'", "'data-trees'),'545'"),
)
write(
  'fallback',
  orig('fallback')
    .replace('process.env.PAGE||viewer', 'viewer')
    .replace('print/garden', 'print/hero')
    .replace('print/drop', 'print/city')
    .replace(
      '),3008)',
      '),' + readFileSync(resolve(output, '离线查看器/assets/prints/hero.png')).readUInt32BE(16) + ')',
    ),
)
write(
  'layout',
  orig('layout')
    .replace("await wait('pano/garden')", "await wait('model/all')")
    .replace(
      'assert.deepEqual(errors,[])',
      'assert(report.every(x=>x[3].length===0));assert.deepEqual(errors,[])',
    ),
)
write('movement', orig('movement').replace('await open(viewer)', "await open(viewer,'#pano/garden')"))
write('browser', old('browser'))
write(
  'pocket',
  old('pocket-test')
    .replace("'reference/calibration.json'", "'../Campus-3D/reference/calibration.json'")
    .replace("'validation/standalone-'", "'验证/standalone-'")
    .replace(
      "assert.equal(await page.locator('canvas').count(), 1)",
      `assert.equal(await page.locator('canvas').count(), 1)
  assert.equal(await page.locator('canvas').getAttribute('data-trees'), '545')`,
    ),
)

const jobs = {
  'chromium-pocket': 'pocket',
  'webkit-pocket': 'pocket',
  'chromium-check': 'check',
  'webkit-check': 'check',
  'chromium-fallback': 'fallback',
  'chromium-layout': 'layout',
  'webkit-layout': 'layout',
  'chromium-movement': 'movement',
}
let failures = 0
const wanted = process.argv.slice(2)
for (const name of wanted) assert(name in jobs, 'Unknown test ' + name)
for (const [name, test] of Object.entries(jobs)) {
  if (wanted.length && !wanted.includes(name)) continue
  const engine = name.split('-')[0]
  console.log('Testing', name)
  const result = spawnSync(process.execPath, [resolve(cache, test + '.mjs'), '--full'], {
    cwd: output,
    env: { ...process.env, ENGINE: engine, CAMPUS_QA: qa },
    stdio: 'inherit',
    timeout: 180000,
  })
  if (result.status !== 0) {
    failures++
    console.error(name, 'failed', result.error || result.status)
    continue
  }
  if (['check', 'layout', 'movement'].includes(test)) {
    const suffix = { check: '-qa', layout: '-layout', movement: '-motion' }[test]
    const file = engine + suffix + '.json'
    copyFileSync(resolve(qa, file), resolve(output, '验证', file))
  }
}
process.exitCode = failures ? 1 : 0
