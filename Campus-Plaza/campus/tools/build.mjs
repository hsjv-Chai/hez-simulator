// Strict export allow-list. Source meshes, camera research and the composite
// never enter the web directory. Hash station thumbnails independently of the scene.
import { build } from 'esbuild'
import { createHash } from 'node:crypto'
import { readFileSync, writeFileSync, cpSync, mkdirSync, existsSync, readdirSync, rmSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { brotliCompressSync, gzipSync, constants } from 'node:zlib'
import { views, insideViews, outsideViews } from '../src/stations.js'
import { decodeGrid, nearest } from '../src/grid.js'
import { bundles, walkFile } from '../src/levels.js'
import chunks from '../assets/chunks.json' with { type: 'json' }
import panels from '../assets/panels.json' with { type: 'json' }
import catalog from '../assets/studies.json' with { type: 'json' }
import { detailNames } from '../src/glass.js'
import { FINISH_IDS } from './finish-ids.mjs'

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
      if (!/^[a-z0-9-]+\.(webp|glb|json)$/.test(n)) throw Error('Unlisted path ' + n)
      cpSync(p, dir + n)
      if (!n.endsWith('.webp')) compress(dir + n)
    }
    writeFileSync(dir + 'ready.txt', ready)
  }
  return './' + sub + '/'
}
const scene = {},
  details = {},
  thumbs = {}
for (const n of ['fountain.glb', 'brick.webp', 'grain.webp']) scene[n] = plaza + n
for (const n of ['light.webp', 'probe.webp']) {
  const path = assets + 'entry-' + n
  scene[n] = draft && !existsSync(path) ? plaza + n : path
}
for (const n of ['brick-hd.webp', 'grain-hd.webp']) details[n] = plaza + n
for (const n of ['bark-hd.webp', 'grass-hd.webp', 'finish.webp', 'finish-lite.webp']) details[n] = assets + n
for (const n of ['plants.json', 'trees.json', 'lawn.json', 'plan.webp', 'walk-yard.json', 'sky.webp'])
  scene[n] = assets + n
scene['cover.webp'] = draft && !existsSync(assets + 'cover.webp') ? plaza + 'cover.webp' : assets + 'cover.webp'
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
mkdirSync(unfinished, { recursive: true })
for (const [name, ids] of Object.entries(bundles)) {
  const grids = {}
  for (const id of ids) {
    grids[id] = JSON.parse(readFileSync(assets + 'walk-' + id + '.json'))
    decodeGrid(grids[id])
    scene['contact-' + id + '.webp'] = assets + 'contact-' + id + '.webp'
  }
  const file = 'walk-' + name + '.json'
  writeFileSync(unfinished + file, JSON.stringify(grids))
  scene[file] = unfinished + file
}
const seen = new Set()
for (const v of views) {
  const { id, house } = v
  if (!/^[a-z]+$/.test(id) || seen.has(id)) throw Error('Bad camera id ' + id)
  seen.add(id)
  if (house) {
    if (!chunks['room-' + house]) throw Error('No model for ' + house)
    if (walkFile(id) === id) scene['walk-' + id + '.json'] = assets + 'walk-' + id + '.json'
    scene['contact-' + id + '.webp'] = assets + 'contact-' + id + '.webp'
  }
  const g = house ? decodeGrid(JSON.parse(readFileSync(assets + 'walk-' + id + '.json'))) : yard
  if (!nearest(g, v, house ? 1.3 : 0.01)) throw Error('Invalid walking camera ' + id)
  const file = 'thumb-' + id + '.webp'
  if (!draft || existsSync(assets + file)) thumbs[id] = group({ [file]: assets + file }) + file
}
// Only opening the tower should transfer its ink sheets or per-quad UVs.
const ink = { 'ink.json': assets + 'ink.json' }
for (const key of ['panel', 'tile', 'floor', 'window', 'accent', 'rail']) {
  const file = 'ink-' + key + '.webp'
  ink[file] = assets + file
}
const base = group(scene),
  extra = group(details)
const studies = catalog.map(({ id, zone, name, details = [] }) => {
  const file = 'study-' + id
  const files = { [file + '.glb']: assets + file + '.glb' }
  for (const { file: key } of details) files[key + '.glb'] = assets + key + '.glb'
  const thumb = file + '.webp'
  const ready = existsSync(assets + thumb)
  if (!draft || ready) files[thumb] = assets + thumb
  return { id, zone, name, url: group(files) + file, thumb: ready }
})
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
const app = await bundle('app', {
  ASSETS: base,
  DETAILS: extra,
  INK: group(ink),
  STUDIES: studies,
  THUMBS: thumbs,
  ROUTER: './' + worker,
  FIELD: lit,
  SILVER: silver,
  GLASS: glass,
  FINISH_IDS,
})

// Share the tested input controls, icons, quality switch and accessible
// loading state with the smaller plaza viewer.
const html = text('../src/index.html')
  .replace(/^ *<link rel="preload" href="__ASSETS__leaves\.webp".*\n/gm, '')
  .replace('校前广场 · 杭州二中滨江校区', '全校漫游 · 杭州二中滨江校区')
  .replace('校前广场三维漫游', '滨江校区三维漫游')
  .replace('正在载入校前广场', '正在载入滨江校区')
  .replace('<h1>校前广场</h1>', '<h1 id="location">涌泉池</h1>')
  .replaceAll('自由漫游', '漫游')
  .replace(
    /<button id="pan"[\s\S]*?<\/button>/,
    '<button id="air" title="全校俯瞰 (V)" aria-keyshortcuts="V" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m3 8 9-5 9 5-9 5zM3 12l9 5 9-5M3 16l9 5 9-5"/></svg>俯瞰</button>',
  )
  .replace(/<dt>全景<\/dt>\s*<dd>.*?<\/dd>/, '')
  .replace(/<symbol id="i-sphere"[\s\S]*?<\/symbol>/, '')
  .replace('打开广场地图', '打开校园导览')
  .replace(
    '<div class="toolbar">',
    '$&<button class="round glass" id="finish" aria-keyshortcuts="B" aria-pressed="true" hidden>增强材质</button>',
  )
  .replace(
    '停下后显示更多细节。',
    '停下后显示更多细节。高清模式下，全校步行时可点材质按钮或按 B 原地对比原版和增强材质。',
  )
  .replace('广场地图 (M)', '校园导览 (M)')
  .replace('<div id="hint"', '<button id="door" hidden></button><div id="hint"')
  .replace('广场机位', '快速访问')
  .replace(
    /<p>游览范围.*?<\/p>/,
    '<p>按 M 选地点。可从方塔四层休息区沿石梯和钢梯走到二中之巅，也可选择木廊、正行亭和国际部等处的模型机位。</p>',
  )
  .replace('点击石板路自动前往', '点击地面自动前往')
  .replace(
    '<dt>移动</dt>',
    '<dt id="lakeLabel">机位</dt><dd id="lakeOptions"><select id="lakeView" aria-label="选择模型机位"></select><button id="lakeGo">前往</button></dd><dt>移动</dt>',
  )
  .replace('按 Home 复位', '按 Home 回涌泉池')
  .replace('1–5 选机位，M 打开地图', '1–5 选机位，M 打开导览，V 俯瞰全校，点击俯瞰图中的空地落地')
  .replace(/<dialog id="atlas"[\s\S]*?<\/dialog>/, text('src/atlas.html'))
  .replace('__ROOMS__', String(insideViews.length))
  .replace('__STUDIES__', String(studies.length))
  .replace('__OUTDOORS__', String(outsideViews.length))
  .replace(
    '__STYLE__',
    text('../src/style.css').replace('body:not(.panorama) #stick', 'body:not([data-mode="loading"]) #stick') +
      '\n' +
      text('src/style.css'),
  )
  .replaceAll('__ASSETS__', base)
  .replace('__BUNDLE__', app)
if (
  /id="pan"|全景/.test(html) ||
  !html.includes('id="yardTab"') ||
  !html.includes('id="finish"') ||
  !html.includes('id="air"') ||
  !html.includes('id="door"')
)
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
  'thumbnails',
  Object.keys(thumbs).length,
)
