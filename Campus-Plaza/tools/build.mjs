import { build } from 'esbuild'
import { createHash } from 'node:crypto'
import { readFileSync, writeFileSync, mkdirSync, cpSync, readdirSync, existsSync, rmSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { brotliCompressSync, constants } from 'node:zlib'
import { walkable } from '../src/navigation.js'
import views from '../src/views.json' with { type: 'json' }

const root = fileURLToPath(new URL('../', import.meta.url))
const text = (path) => readFileSync(root + path, 'utf8')
const hash = (input) => createHash('sha256').update(input).digest('hex').slice(0, 12)
// This list is also the export boundary. A model or a render copied beside
// these files for comparison must never silently become part of the site.
const files = [
  'plaza.glb',
  'fountain.glb',
  'inscriptions.glb',
  'terrace.glb',
  'skyline.glb',
  'trees.json',
  'plants.json',
  'cover.webp',
  'light.webp',
  'sky.webp',
  'horizon.webp',
  'leaves.webp',
  'probe.webp',
  'brick.webp',
  'grain.webp',
]
for (const { id, x, y } of views) {
  if (!/^[a-z]+$/.test(id) || !walkable(x, y)) throw Error('Invalid plaza station: ' + id)
  const prefix = 'pano/' + id + '/'
  files.push(prefix + 'preview.webp', prefix + 'thumb.webp')
  for (let i = 0; i < 8; i++) for (let j = 0; j < 4; j++) files.push(prefix + i + '-' + j + '.webp')
}
// Keep the existing scene and panorama URLs cached when tuning optional maps.
function bundle(names) {
  const paths = names.map((name) => root + 'assets/' + name).sort()
  const revision = hash(paths.map((path) => path.slice(root.length) + hash(readFileSync(path))).join('|'))
  return { paths, revision, folder: 'plaza-' + revision }
}
const scene = bundle(files)
const details = bundle(['brick-hd.webp', 'grain-hd.webp'])
const { folder } = scene
const out = root + 'dist/'
mkdirSync(out, { recursive: true })
const js = (
  await build({
    entryPoints: [root + 'src/app.js'],
    // Keep content hashes stable when this directory is built on its own,
    // or under a separate modelling workspace with its own tsconfig.
    tsconfigRaw: { compilerOptions: { alwaysStrict: true } },
    minify: true,
    bundle: true,
    format: 'iife',
    write: false,
    target: ['safari16', 'chrome107', 'firefox115'],
    legalComments: 'none',
    define: {
      ASSETS: JSON.stringify('./' + folder + '/'),
      DETAILS: JSON.stringify('./' + details.folder + '/'),
    },
  })
).outputFiles[0].contents
const name = 'tour-' + hash(js) + '.js'
function compress(path) {
  writeFileSync(
    path + '.br',
    brotliCompressSync(readFileSync(path), { params: { [constants.BROTLI_PARAM_QUALITY]: 6 } }),
  )
}
writeFileSync(out + name, js)
compress(out + name)
for (const { paths, folder, revision } of [scene, details]) {
  if (existsSync(out + folder + '/ready.txt')) continue
  for (const path of paths) {
    const rel = path.slice((root + 'assets/').length)
    const dest = out + folder + '/' + rel
    cpSync(path, dest)
    if (!rel.endsWith('.webp')) compress(dest)
  }
  writeFileSync(out + folder + '/ready.txt', revision)
}
const page = text('src/index.html')
  .replace('__STYLE__', text('src/style.css'))
  .replaceAll('__ASSETS__', './' + folder + '/')
  .replace('__BUNDLE__', name)
writeFileSync(out + 'index.html', page)
compress(out + 'index.html')
writeFileSync(
  out + 'credits.txt',
  text('CREDITS.txt') +
    '\n\n' +
    text('node_modules/three/LICENSE') +
    '\n' +
    text('node_modules/meshoptimizer/LICENSE.md'),
)
// Only prune generated versions, after writing a complete new entry point.
for (const f of readdirSync(out)) {
  if (
    (/^plaza-[0-9a-f]{12}$/.test(f) &&
      f !== folder &&
      f !== details.folder &&
      existsSync(out + f + '/ready.txt')) ||
    (/^tour-[0-9a-f]{12}\.js(\.br)?$/.test(f) && !f.startsWith(name))
  ) {
    rmSync(out + f, { recursive: true })
  }
}
console.log('Campus-Plaza/dist', folder, name)
