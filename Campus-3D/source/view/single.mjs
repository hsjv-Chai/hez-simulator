// Bundle just the model and its numeric camera tracks. No rendered images,
// point colours from the flights or reference stills are needed by this file.
import { readFileSync, writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { resolve, dirname } from 'node:path'
import { buildSync } from 'esbuild'
import { gzipSync } from 'node:zlib'
const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..')
const read = (name) => readFileSync(resolve(root, name), 'utf8')
const src = (name) => read('source/view/' + name)
const template = src('pocket.html')
const js = buildSync({
  entryPoints: [resolve(root, 'source/view/pocket.js')],
  format: 'iife',
  target: 'es2020',
  minify: true,
  legalComments: 'eof',
  bundle: true,
  charset: 'utf8',
  write: false,
}).outputFiles[0].text
const style = src('pocket.css')
const license = ['Three', 'fflate']
  .map((x) => x + '\n\n' + read('viewer/' + x + '.LICENSE.txt'))
  .join('\n\n')
  .replaceAll('&', '&amp;')
  .replaceAll('<', '&lt;')
const logo = read('校园模型.html').match(/<svg class="mark"[^>]*>[\s\S]+?<\/svg>/)[0]
const { places, scale, sectors, daylight, flights } = JSON.parse(
  read('viewer/catalog.js').split('window.SURVEY=')[1],
)
const payload = { scale, sectors, places: places.map((row) => row.slice(0, 9)), daylight, flights }
if (places.length !== 24 || flights.length !== 4 || !daylight)
  throw new Error('Refresh viewer/catalog.js by running build.mjs first')
const models = process.argv.find((a) => a.startsWith('--models='))?.slice(9)
function embed(plainName, fileName, globalName) {
  if (!models) return read('viewer/' + plainName)
  const data = readFileSync(resolve(models, fileName))
  return 'window.' + globalName + '="' + gzipSync(data, { level: 6 }).toString('base64') + '";'
}
const script = (text) => '<script>' + text.replaceAll(/<\/script/gi, '<\\/script') + '</script>'
const head = template
  .replace('/*__STYLE__*/', () => style)
  .replace('<!--__LICENSE__-->', () => license)
  .replace('<!--__MARK__-->', () => logo)
const html = head.replace('<!--__PAYLOAD__-->', () =>
  [
    script('window.SURVEY=' + JSON.stringify(payload)),
    script(embed('mesh.js', '滨江校区.glb', 'BINJIANG_GLB')),
    script(embed('district.js', 'reference/街区环境.glb', 'DISTRICT_GLB')),
    script(js),
  ].join('\n'),
)
const out = process.argv.find((a) => a.startsWith('--output='))?.slice(9) || '滨江校区·独立沙盘.html'
writeFileSync(resolve(root, out), html)
console.log(out, Math.ceil(Buffer.byteLength(html) / 1048576) + ' MB')
