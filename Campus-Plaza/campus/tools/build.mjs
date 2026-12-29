// Strict export allow-list. Source meshes, camera research and the composite
// never enter the web directory. Hash panoramas separately so new stations
// and camera tweaks don't invalidate existing geometry and texture caches.
import { build } from 'esbuild'
import { createHash } from 'node:crypto'
import { readFileSync, writeFileSync, cpSync, mkdirSync, existsSync, readdirSync, rmSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { brotliCompressSync, gzipSync, constants } from 'node:zlib'
import { views, insideViews, outsideViews } from '../src/stations.js'
import { decodeGrid, nearest } from '../src/grid.js'
import chunks from '../assets/chunks.json' with { type: 'json' }
import panels from '../assets/panels.json' with { type: 'json' }
import { detailNames } from '../src/glass.js'

const draft = process.argv.includes('--draft')
const root = fileURLToPath(new URL('../', import.meta.url))
const dest = root + 'dist/'
const assets = root + 'assets/',
  plaza = root + '../assets/'
const unfinished = root + '../../.test/campus/draft/'
const text = (path) => readFileSync(root + path, 'utf8')
const hash = (v) => createHash('sha256').update(v).digest('hex').slice(0, 12)
const keep = new Set()
mkdirSync(dest, { recursive: true })
function compress(dest) {
  const source = readFileSync(dest)
  // Spend the extra offline CPU only on startup assets. The rest of the
  // scene is fetched in small pieces as the visitor moves.
  const critical = /(?:\/core\.glb|\.(?:html|js|json))$/.test(dest)
  writeFileSync(
    dest + '.br',
    brotliCompressSync(source, {
      params: { [constants.BROTLI_PARAM_QUALITY]: critical ? 11 : 6 },
    }),
  )
  // WebKit's plain-HTTP loopback client may only advertise gzip.
  writeFileSync(dest + '.gz', gzipSync(source, { level: critical ? 9 : 6 }))
}
function complete(path) {
  return existsSync(path) && (path.endsWith('.webp') || (existsSync(path + '.gz') && existsSync(path + '.br')))
}
function group(items) {
  const files = Object.entries(items).sort(([a], [b]) => a.localeCompare(b))
  const digest = hash(files.map(([n, p]) => n + hash(readFileSync(p))).join('|'))
  const sub = 'plaza-' + digest
  keep.add(sub)
  const dir = dest + sub + '/'
  const ready = digest + '-br11'
  if (
    !existsSync(dir + 'ready.txt') ||
    readFileSync(dir + 'ready.txt', 'utf8') !== ready ||
    files.some(([n]) => !complete(dir + n))
  ) {
    for (const [n, p] of files) {
      if (!/^(?:pano\/[a-z]+\/)?[a-z0-9-]+\.(webp|glb|json)$/.test(n)) throw Error('Unlisted path ' + n)
      cpSync(p, dir + n)
      if (!n.endsWith('.webp')) compress(dir + n)
    }
    writeFileSync(dir + 'ready.txt', ready)
  }
  return './' + sub + '/'
}
const scene = {},
  details = {},
  photos = {},
  thumbs = {}
for (const n of ['fountain.glb', 'brick.webp', 'light.webp', 'grain.webp', 'probe.webp']) scene[n] = plaza + n
for (const n of ['brick-hd.webp', 'grain-hd.webp']) details[n] = plaza + n
for (const n of ['bark-hd.webp', 'grass-hd.webp']) details[n] = assets + n
for (const n of ['plants.json', 'trees.json', 'plan.webp', 'walk-yard.json', 'cover.webp', 'sky.webp'])
  scene[n] = assets + n
for (const { id } of panels) scene[id + '.webp'] = assets + id + '.webp'
const openRooms = new Set(insideViews.map((v) => 'room-' + v.house))
for (const name of Object.keys(chunks)) {
  if (name.startsWith('room-') && !openRooms.has(name)) throw Error('Unlisted interior ' + name)
  scene[name + '.glb'] = assets + name + '.glb'
}
const lit = existsSync(assets + 'light.webp') && existsSync(assets + 'light-hd.webp')
const silver = existsSync(assets + 'silver.webp')
const reflections = ['glass.webp', ...detailNames]
const glass = reflections.every((name) => existsSync(assets + name))
if (!draft || glass) for (const name of reflections) details[name] = assets + name
if (!draft || silver) scene['silver.webp'] = assets + 'silver.webp'
if (!draft || lit) {
  scene['field.webp'] = assets + 'light.webp'
  details['field-hd.webp'] = assets + 'light-hd.webp'
}
const yard = decodeGrid(JSON.parse(readFileSync(scene['walk-yard.json'])))
const seen = new Set()
for (const v of views) {
  const { id, house } = v
  if (!/^[a-z]+$/.test(id) || seen.has(id)) throw Error('Bad camera id ' + id)
  seen.add(id)
  if (house) {
    if (!chunks['room-' + house]) throw Error('No model for ' + house)
    scene['walk-' + id + '.json'] = assets + 'walk-' + id + '.json'
    scene['contact-' + id + '.webp'] = assets + 'contact-' + id + '.webp'
  }
  const g = house ? decodeGrid(JSON.parse(readFileSync(assets + 'walk-' + id + '.json'))) : yard
  if (!nearest(g, v, house ? 1.3 : 0.01)) throw Error('Invalid walking camera ' + id)
  const source = v.zone === '校前广场' ? plaza : assets
  const dir = 'pano/' + id + '/'
  if (draft && !existsSync(source + dir + '7-3.webp')) {
    if (existsSync(unfinished + dir + 'thumb.webp'))
      thumbs[id] = group({ [dir + 'thumb.webp']: unfinished + dir + 'thumb.webp' })
    continue
  }
  const files = {}
  for (const item of ['thumb', 'preview', ...Array.from({ length: 32 }, (_, i) => (i % 8) + '-' + (i >> 3))]) {
    const path = dir + item + '.webp'
    files[path] = source + path
  }
  photos[id] = thumbs[id] = group(files)
}
const base = group(scene),
  extra = group(details)
async function bundle(name, define = {}) {
  const data = (
    await build({
      entryPoints: [root + 'src/' + name + '.js'],
      bundle: true,
      minify: true,
      format: 'iife',
      write: false,
      target: ['safari16', 'chrome107', 'firefox115'],
      legalComments: 'none',
      tsconfigRaw: { compilerOptions: { alwaysStrict: true } },
      define: Object.fromEntries(Object.entries(define).map(([k, v]) => [k, JSON.stringify(v)])),
    })
  ).outputFiles[0].contents
  const path = 'tour-' + hash(data) + '.js'
  if (!complete(dest + path) || !readFileSync(dest + path).equals(data)) {
    writeFileSync(dest + path, data)
    compress(dest + path)
  }
  keep.add(path)
  keep.add(path + '.br')
  keep.add(path + '.gz')
  return path
}
const worker = await bundle('paths')
const { x, y, w, h, step } = yard
const app = await bundle('app', {
  ASSETS: base,
  YARD: { x, y, w, h, step },
  DETAILS: extra,
  PHOTOS: photos,
  THUMBS: thumbs,
  ROUTER: './' + worker,
  FIELD: lit,
  SILVER: silver,
  GLASS: glass,
})

// Share the tested input controls, icons, quality switch and accessible
// loading state with the smaller plaza viewer.
const html = text('../src/index.html')
  // Direct panorama visits never need the scene textures. Let createWorld
  // request these in parallel with the model when a 3D view is requested.
  .replace(/^ *<link rel="preload" href="__ASSETS__(?:leaves|sky|grain)\.webp".*\n/gm, '')
  .replace('校前广场 · 杭州二中滨江校区', '全校漫游 · 杭州二中滨江校区')
  .replace('校前广场三维漫游', '滨江校区三维漫游')
  .replace('正在载入校前广场', '正在载入滨江校区')
  .replace('<h1>校前广场</h1>', '<h1 id="location">涌泉池</h1>')
  .replaceAll('自由漫游', '漫游')
  .replace(
    '<button id="pan"',
    '<button id="air" title="全校俯瞰 (V)" aria-keyshortcuts="V" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m3 8 9-5 9 5-9 5zM3 12l9 5 9-5M3 16l9 5 9-5"/></svg>俯瞰</button><button id="pan"',
  )
  .replace('打开广场地图', '打开校园导览')
  .replace('广场地图 (M)', '校园导览 (M)')
  .replace('<div id="hint"', '<button id="door" hidden></button><div id="hint"')
  .replace('广场机位', '快速访问')
  .replace(
    /<p>游览范围.*?<\/p>/,
    '<p>从涌泉池出发，游览校园。在导览图上选择室外机位或已建模的室内空间。室内按场馆载入，部分楼层和房间未开放。</p>',
  )
  .replace('点击石板路自动前往', '点击地面自动前往')
  .replace('按 Home 复位', '按 Home 回涌泉池')
  .replace('1–5 选机位，M 打开地图', '1–5 选机位，M 打开导览，V 俯瞰全校，点击俯瞰图中的空地落地')
  .replace(/<dialog id="atlas"[\s\S]*?<\/dialog>/, text('src/atlas.html'))
  .replace('__ROOMS__', String(insideViews.length))
  .replace('__OUTDOORS__', String(outsideViews.length))
  .replace('__STYLE__', text('../src/style.css') + '\n' + text('src/style.css'))
  .replaceAll('__ASSETS__', base)
  .replace('__BUNDLE__', app)
if (!html.includes('id="yardTab"') || !html.includes('id="air"') || !html.includes('id="door"'))
  throw Error('Check shared controls')
writeFileSync(dest + 'index.html', html)
compress(dest + 'index.html')
writeFileSync(
  dest + 'credits.txt',
  text('CREDITS.txt') +
    '\n' +
    text('../node_modules/three/LICENSE') +
    '\n' +
    text('../node_modules/meshoptimizer/LICENSE.md'),
)
for (const path of readdirSync(dest)) {
  if (keep.has(path)) continue
  if (
    (/^plaza-[a-f0-9]{12}$/.test(path) && existsSync(dest + path + '/ready.txt')) ||
    /^tour-[a-f0-9]{12}\.js(\.br|\.gz)?$/.test(path)
  )
    rmSync(dest + path, { recursive: true })
}
console.log(
  'Campus-Plaza/campus/dist',
  draft ? 'draft' : 'release',
  base,
  app,
  'views',
  views.length,
  'panoramas',
  Object.keys(photos).length,
)
