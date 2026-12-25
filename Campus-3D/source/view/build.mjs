import {
  existsSync as exists,
  mkdirSync,
  writeFileSync as write,
  statSync,
  readFileSync as read,
  copyFileSync,
} from 'node:fs'
import { execFileSync } from 'node:child_process'
import { resolve, dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { gzipSync } from 'node:zlib'
import { buildSync } from 'esbuild'
import { sectors, places, album, matches, scans } from './catalog.mjs'
import { createRequire } from 'node:module'

const src = dirname(fileURLToPath(import.meta.url))
process.chdir(resolve(src, '../..'))
for (const k of ['viewer', 'viewer/thumbs', 'viewer/frames']) mkdirSync(k, { recursive: true })
const framesDir = process.argv.find((a) => a.startsWith('--frames='))?.slice(9)
const getJson = (f) => JSON.parse(read('reference/' + f + '.json', 'utf8'))
const { units_to_m: S, pool_align: offset } = getJson('calibration')
const all = { ...getJson('metric0').cameras, ...getJson('metric1').cameras }
const time = (n) => Number(n.slice(4, 9)) * 0.001
const shots = (id) =>
  Object.keys(all)
    .filter((n) => n.startsWith(id + '_'))
    .sort()
const selected = {}
const studio = read('source/studio.py', 'utf8')
for (const [, id, clip, t] of studio.matchAll(/\('([a-z0-9]+)','[^']+',(124|130|134|138),([\d.]+)\)/g))
  selected[id] = shots(clip).sort((a, b) => Math.abs(time(a) - t) - Math.abs(time(b) - t))[0]
const round = (n) => Math.round(+n * 1e6) / 1e6
const flights = [124, 130, 134, 138].map((id) => {
  const keys = shots(id),
    focal = all[keys[0]].f[0]
  const points = keys.map((k) => {
    const cam = all[k]
    const [x, y, z] = cam.c.map((q, i) => S * (id === 134 ? q * offset[2] + (i == 2 ? 0 : offset[i]) : q))
    const [a, b, c] = cam.r
    // columns of the c2w matrix in Y-up Three.js space
    return [time(k), x, z, -y, a[0], a[2], -a[1], -b[0], -b[2], b[1], -c[0], -c[2], c[1]].map(round)
  })
  return { id, focal, points }
})
const views = {}
for (const [k, label, place] of matches) {
  const name = selected[k]
  if (!name) throw new Error('No shot for key ' + k)
  const target = 'viewer/frames/' + name
  if (framesDir) copyFileSync(join(framesDir, name), target)
  if (!exists(target)) throw new Error('Missing flight frame ' + target + ' — use --frames=/path/to/frames')
  const clip = Number(name.slice(0, 3))
  views[k] = { name, clip, t: round(time(name)), place, label, poseIndex: shots(clip).indexOf(name) }
}
const archive = {
  sectors,
  places,
  album,
  matches,
  scans,
  scale: S,
  views,
  flights,
  daylight: getJson('daylight').shadowPerHeight,
}
write('viewer/catalog.js', 'window.SURVEY=' + JSON.stringify(archive) + '\n')
const files = [
  ...new Set([
    ...album.map((o) => o[0]),
    ...matches.map((o) => o[0]),
    'plan',
    ...scans.map((o) => 'scan-' + o),
  ]),
]
const missing = []
for (const file of files) {
  const source = 'renders/' + file + '.png',
    thumb = 'viewer/thumbs/' + file + '.jpg'
  if (!exists(source)) {
    missing.push(file)
    continue
  }
  if (exists(thumb) && statSync(thumb).mtimeMs >= statSync(source).mtimeMs) continue
  execFileSync(
    'sips',
    ['--resampleWidth', '322', '-s', 'format', 'jpeg', '-s', 'formatOptions', '86', source, '--out', thumb],
    { stdio: 'ignore' },
  )
}
for (const [model, dest, variable] of [
  ['滨江校区.glb', 'viewer/mesh.js', 'BINJIANG_GLB'],
  ['reference/街区环境.glb', 'viewer/district.js', 'DISTRICT_GLB'],
]) {
  if (!exists(dest) || statSync(dest).mtimeMs < statSync(model).mtimeMs || process.argv.includes('--mesh')) {
    const gz = gzipSync(read(model), { level: 8 })
    write(dest, 'window.' + variable + '="' + gz.toString('base64') + '";\n')
    console.log('WebGL payload compressed to', Math.round((gz.length / 1024 ** 2) * 10) / 10, 'MB')
  }
}
for (const name of ['orbit', 'exhibit']) {
  const source = 'source/view/' + name + '.js'
  if (exists(source))
    buildSync({
      entryPoints: [source],
      format: 'iife',
      target: 'es2020',
      minify: true,
      legalComments: 'eof',
      bundle: true,
      outfile: 'viewer/' + name + '.js',
      charset: 'utf8',
    })
}
const require = createRequire(import.meta.url)
copyFileSync(resolve(dirname(require.resolve('three')), '../LICENSE'), 'viewer/Three.LICENSE.txt')
copyFileSync(resolve(dirname(require.resolve('fflate')), '../LICENSE'), 'viewer/fflate.LICENSE.txt')
console.log(
  'Catalogue entries',
  album.length,
  matches.length,
  places.length - 1,
  'Available full images',
  files.length - missing.length,
  'of',
  files.length,
)
if (missing.length) console.log('Pending renders', missing.join(' '))
if (missing.length && process.argv.includes('--strict')) process.exitCode = 2
