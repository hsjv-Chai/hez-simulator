// Read the two released front ends, assemble the fork in a separate directory.
// Photography, panoramas, the roof mask and all survey cameras remain unchanged.
import { buildSync } from 'esbuild'
import { pack } from './pack.mjs'
import { unpack } from './web/stream.js'
import { cpSync, existsSync, mkdirSync, readFileSync, writeFileSync, realpathSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { gunzipSync, gzipSync } from 'node:zlib'
import { strict as assert } from 'node:assert'

const here = dirname(fileURLToPath(import.meta.url))
const root = resolve(here, '..')
const model = resolve(root, 'Campus-3D')
const released = resolve(root, '滨江校区·离线查看器')
const out = resolve(root, '滨江校区·叶簇优化版')
const viewer = resolve(out, '离线查看器')
const previewOnly = process.argv.includes('--preview')
const reference = process.argv.includes('--reference')
const full = !previewOnly && !reference && !process.argv.includes('--solo')
const codeOnly = reference || process.argv.includes('--code-only')
const read = (dir, name) => readFileSync(resolve(dir, name), 'utf8')
const input = (name) => read(model, name)
const src = (name) => read(root, 'campus-viewer/src/' + name)
const pocket = (name) => input('source/view/' + name)
const safe = (js) => js.replaceAll(/<\/script/gi, '<\\/script')
const script = (js) => '<script>' + safe(js) + '</script>'
assert.equal(realpathSync(out), out)
const js = (contents, resolveDir) =>
  buildSync({
    stdin: { contents, resolveDir, loader: 'js' },
    define: { 'process.env.TEST_NO_CULLING': JSON.stringify(reference) },
    // Resolve the legacy modules and the two new views to the very same Three.
    alias: {
      'three/addons': resolve(here, 'node_modules/three/examples/jsm'),
      three: resolve(here, 'node_modules/three/build/three.module.js'),
    },
    nodePaths: [resolve(here, 'node_modules')],
    format: 'iife',
    bundle: true,
    write: false,
    minify: true,
    target: 'es2020',
    charset: 'utf8',
    legalComments: 'eof',
  }).outputFiles[0].text
const encode = (tag, buf) => 'window.' + tag + '="' + gzipSync(buf, { level: 9 }).toString('base64') + '";\n'
const images = new Map(),
  decoded = new Map()
const encodeModel = (file, name, tag) => {
  const path = resolve(viewer, 'assets', name + '.js')
  const raw = readFileSync(resolve(out, file))
  const cached = codeOnly && existsSync(path)
  if (codeOnly && !cached) throw Error('需要先运行完整构建')
  const content = cached ? readFileSync(path, 'utf8') : encode(tag, pack(raw, images, name === 'district'))
  const restored = gunzipSync(Buffer.from(content.split('"')[1], 'base64'))
  unpack(restored, decoded)
  assert(raw.equals(restored), '网页资源与模型不同，请完整构建。')
  if (full && !cached) writeFileSync(path, content)
  return content
}
if (full) {
  mkdirSync(resolve(viewer, 'assets'), { recursive: true })
  assert.equal(realpathSync(viewer), viewer)
}
const campus = !previewOnly && encodeModel('滨江校区.glb', 'mesh', 'BINJIANG_GLB')
const district = !previewOnly && encodeModel('reference/街区环境.glb', 'district', 'DISTRICT_GLB')
function frameGate(places) {
  // The original free-orbit preset puts the camera inside a street tree when
  // the district is visible. Move only the orbit eye. Keep the target, roots,
  // scale, fitted aerial tracks and all native cameras unchanged.
  const gate = places.find((p) => p[0] === 'gate')
  assert.deepEqual(gate.slice(6, 9), [39, 15, 14])
  gate.splice(6, 3, 32, 0, 18)
}
const notices = () =>
  ['Three', 'fflate']
    .map((k) => k + '\n\n' + input('viewer/' + k + '.LICENSE.txt'))
    .join('\n\n')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
const wordmark = () => input('校园模型.html').match(/<svg class="mark"[^>]*>[\s\S]+?<\/svg>/)[0]
function solo() {
  const { places, scale, sectors, daylight, flights } = JSON.parse(
    input('viewer/catalog.js').split('window.SURVEY=')[1],
  )
  assert(places.length === 24 && flights.length === 4)
  const data = { scale, sectors, places: places.map((p) => p.slice(0, 9)), daylight, flights }
  frameGate(data.places)
  const code = js(pocket('pocket.js'), resolve(here, 'web'))
  const html = pocket('pocket.html')
    .replace('独立沙盘 | 杭州二中', '叶簇优化沙盘 | 杭州二中')
    .replace('独立三维沙盘', '叶簇优化版')
    .replace(
      '这个文件已包含校园和街区模型',
      '叶簇优化版保留原树位和树高。可在南门、碎心湖和田径场观察树形，切换斜阳查看树影。这个文件已包含校园和街区模型',
    )
    .replace('/*__STYLE__*/', () => pocket('pocket.css'))
    .replace('<!--__MARK__-->', () => wordmark())
    .replace('<!--__LICENSE__-->', () => notices())
    .replace('<!--__PAYLOAD__-->', () =>
      ['window.SURVEY=' + JSON.stringify(data), campus, district, code].map(script).join('\n'),
    )
  const dest = reference ? resolve(root, '.test/leaf-cards/reference') : out
  mkdirSync(dest, { recursive: true })
  writeFileSync(resolve(dest, '滨江校区·独立沙盘.html'), html)
  console.log('单文件沙盘', Buffer.byteLength(html), 'bytes')
}

// Repack only non-tree high-poly groups. Do not ship, decompress or resubmit
// any original individual-blade tree mesh after the user stops dragging.
function understory() {
  const prev = gunzipSync(Buffer.from(read(released, 'assets/native.js').split('"')[1], 'base64'))
  const start = prev.readUInt32LE(0) + 4
  const entries = JSON.parse(prev.toString('utf8', 4, start))
  const table = {},
    chunks = []
  let size = 0,
    count = 0
  for (const [name, obj] of Object.entries(entries)) {
    if (!/^(绿篱|花丛)/.test(name)) continue
    const entry = (table[name] = { ...obj })
    for (const [key, length] of Object.entries({
      pos: 12 * obj.n,
      norm: 3 * obj.n,
      color: 4 * obj.n,
      indices: 3 * obj.nt * (obj.n < 65536 ? 2 : 4),
    })) {
      const padding = (4 - (size % 4)) % 4
      chunks.push(Buffer.alloc(padding))
      size += padding
      entry[key] = size
      chunks.push(prev.subarray(start + obj[key], start + obj[key] + length))
      size += length
    }
    count += obj.count
  }
  assert(count === 1347 && Object.keys(table).length === 17)
  const header = Buffer.from(JSON.stringify(table))
  const aligned = Buffer.alloc(Math.ceil(header.length / 4) * 4 + 4, 32)
  aligned.writeUInt32LE(aligned.length - 4)
  header.copy(aligned, 4)
  return encode('CAMPUS_GARDEN', Buffer.concat([aligned, ...chunks]))
}
function integrated() {
  const data = JSON.parse(read(released, '打开校园.html').match(/const CAMPUS=([^\n]+);\n/)[1])
  frameGate(data.places.map((p) => p.raw))
  assert(data.panoramas.length === 10 && data.places.length === 24 && data.prints.length === 45)
  if (!codeOnly) {
    for (const key of ['licenses', 'pano', 'prints', 'thumbs']) {
      cpSync(resolve(released, 'assets', key), resolve(viewer, 'assets', key), { recursive: true })
    }
    writeFileSync(resolve(viewer, 'assets/garden.js'), understory())
  }
  const app = src('app.js')
    .replace("from './model.js'", 'from ' + JSON.stringify(resolve(here, 'web/model.js')))
    .replace("go(m||'pano',id)", "go(m||'model',id)")
    .replace("native:'原版枝叶'", "native:'叶簇优化版'")
    .replace("preparing:'加载原版枝叶'", "preparing:'加载花丛与绿篱'")
    .replace("lite:'轻量植被'", "lite:'叶簇优化版'")
  assert(!app.includes('原版枝叶') && !app.includes("from './model.js'"))
  const code = js(app, resolve(root, 'campus-viewer/src'))
  const html = src('index.html')
    .replace('滨江校区</title>', '滨江校区 · 叶簇优化版</title>')
    .replace('停稳后显示原版枝叶', '精细花丛与绿篱')
    .replace(
      /移动时使用轻量树冠[^<]+/,
      '乔木全程采用叶簇模型。停稳后显示精细花丛与绿篱，可在「图层」中关闭。全景和高清原图来自原版工程。',
    )
    .replace('/*CSS*/', () => src('style.css'))
    .replace('/*CODE*/', () => safe('const CAMPUS=' + JSON.stringify(data) + ';\n' + code))
  writeFileSync(resolve(viewer, '打开校园.html'), html)
  const notes = read(released, '使用说明.txt')
    .replace('离线查看器', '离线查看器 · 叶簇优化版')
    .replace(
      /第一次看，建议从「全景环视」开始[^]+?\n\n全景环视/,
      '打开后直接进入「三维沙盘」。选择君复体育馆、碎心湖或田径场，拖动旋转，滚轮缩放。按 H 隐藏界面，再按一次恢复。\n\n全景环视',
    )
    .replace(
      /拖动时显示轻量模型。[^\n]+/,
      '乔木全程采用叶簇优化模型。停稳后自动提高清晰度，并显示原版花丛与绿篱。全景和高清原图仍来自原工程。',
    )
    .replaceAll('停稳后显示原版枝叶', '精细花丛与绿篱')
  writeFileSync(resolve(viewer, '使用说明.txt'), notes)
  console.log(
    '离线查看器',
    data.places.length,
    '个地点',
    data.panoramas.length,
    '张全景',
    data.prints.length,
    '张原图',
  )
}
if (previewOnly) preview()
else solo()
if (full) integrated()

// Export a self-contained comparison. The captures are genuine rendered frames
// from both standalone viewers and the interactive meshes are the separate kit.
function preview() {
  const qa = resolve(root, '.test/leaf-cards/comparison')
  const names = {
    crown: '宽冠近景',
    plaza: '君复体育馆',
    gate: '南门',
    pond: '碎心湖',
    court: '田径场',
    campus: '全校鸟瞰',
  }
  const photo = (id, key) =>
    'data:image/jpeg;base64,' + readFileSync(resolve(qa, key + '-' + id + '.jpg')).toString('base64')
  const views = Object.entries(names).map(([id, title]) => ({
    title,
    before: photo(id, 'before'),
    after: photo(id, 'after'),
  }))
  const { templates, instances } = JSON.parse(read(out, '模型统计.json'))
  const data = { styles: templates, counts: instances.campus, views }
  const code = js(read(here, 'web/preview.js'), resolve(here, 'web'))
  const kit = encode('KIT', readFileSync(resolve(out, '五种乔木.glb')))
  const html = read(here, 'web/preview.html')
    .replace('/*STYLES*/', () => read(here, 'web/preview.css'))
    .replace('<!--MARK-->', () => wordmark())
    .replace('<!--LICENSE-->', () => notices())
    .replace('<!--PAYLOAD-->', () => [kit, 'window.GROVE=' + JSON.stringify(data), code].map(script).join('\n'))
  writeFileSync(resolve(out, '树木对照.html'), html)
  console.log('同机位对照', Buffer.byteLength(html), 'bytes')
}
