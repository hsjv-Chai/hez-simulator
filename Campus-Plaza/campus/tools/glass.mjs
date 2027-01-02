// Run after building the campus, and again after changes to the
// surroundings. The glass shader uses only sky while baking, so the
// result never depends on a previous reflection atlas.
import { build } from 'esbuild'
import { readFileSync, writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { launch } from '../../test/launch.mjs'
import { detailNames } from '../src/glass.js'
import { FINISH_IDS } from './finish-ids.mjs'

const root = fileURLToPath(new URL('../', import.meta.url))
const dist = root + 'dist/'
const base = readFileSync(dist + 'index.html', 'utf8').match(/href="\.\/(plaza-[a-f0-9]{12}\/)cover.webp"/)[1]
const bundle = await build({
  entryPoints: [root + 'tools/glass-bake.js'],
  bundle: true,
  write: false,
  format: 'iife',
  define: {
    FINISH_IDS: JSON.stringify(FINISH_IDS),
    ASSETS: JSON.stringify('./' + base),
    DETAILS: '""',
    FIELD: 'true',
    SILVER: 'true',
    GLASS: 'false',
  },
})
const run = await launch('chromium', dist)
try {
  const page = await run.browser.newPage()
  const errors = []
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text())
    if (m.type() === 'log') console.log(m.text())
  })
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('response', (r) => {
    if (!r.ok() || /room-|aquatic|swim|glass\.webp/.test(r.url())) errors.push(r.url())
  })
  await page.route(run.url + 'bake.html', (r) =>
    r.fulfill({ contentType: 'text/html', body: '<!doctype html><html lang="en"></html>' }),
  )
  await page.goto(run.url + 'bake.html')
  await page.addScriptTag({ content: bundle.outputFiles[0].text })
  const data = await page.evaluate(() => window.bakeGlass())
  if (errors.length) throw Error(errors.join('\n'))
  const files = ['glass.webp', ...detailNames]
  if (files.some((name) => !data[name]?.startsWith('data:image/webp;base64,')))
    throw Error('WebP encoding failed')
  for (const name of files) {
    const bytes = Buffer.from(data[name].split(',')[1], 'base64')
    writeFileSync(root + 'assets/' + name, bytes)
    console.log(name, bytes.length, 'bytes')
  }
} finally {
  await run.close()
}
