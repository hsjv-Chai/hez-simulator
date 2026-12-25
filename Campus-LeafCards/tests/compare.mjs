// Render the two unmodified standalone pages using matching cameras, viewport and lights.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { strict as assert } from 'node:assert'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { dirname, resolve } from 'node:path'
const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..')
const local = resolve(root, 'Campus-LeafCards/.test/browser')
const survey = process.argv.includes('--survey')
const qa = resolve(root, '.test/leaf-cards', survey ? 'survey' : 'comparison')
const out = resolve(root, '滨江校区·叶簇优化版')
mkdirSync(local, { recursive: true })
mkdirSync(qa, { recursive: true })
writeFileSync(resolve(local, 'browser.mjs'), readFileSync(resolve(root, 'Campus-3D/source/view/browser.mjs')))
process.env.CAMPUS_QA = qa
const { launch } = await import('../.test/browser/browser.mjs')
const [width, height] = survey ? [768, 405] : [1792, 945]
const { browser, page, open, network, errors } = await launch(width, height, false, 'chromium')
const places = JSON.parse(
  readFileSync(resolve(root, 'Campus-3D/viewer/catalog.js'), 'utf8').split('window.SURVEY=')[1],
).places
const cameras = survey
  ? Object.fromEntries(places.map(([id]) => [id, [id]]))
  : {
      plaza: ['134', 0],
      side: ['134', 13],
      rise: ['134', 40],
      gate: ['gate', 2.35, 17.2, 2, 32, 0, 18],
      crown: ['gate', 19.4, 25.8, 5.45, 20.8, -107, 8],
      court: ['track', 231, 122, 7.2, 49, -121, 14],
      track: ['track'],
      lake: ['lake'],
      pond: ['lake', -65.1, 112, 5.2, 28, 18, 16],
      walk: ['lake', -69, 114, 4.5, 25, 142, 9],
      campus: ['all'],
    }
const done = () =>
  page.evaluate(
    () =>
      new Promise((resolve) => {
        requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(() => resolve())))
      }),
  )
const editions = { before: resolve(root, 'Campus-3D'), after: out }
if (survey) delete editions.before
if (!survey) editions.all = resolve(root, '.test/leaf-cards/reference')
try {
  await page.emulateMedia({ reducedMotion: 'reduce' })
  for (const [edition, folder] of Object.entries(editions)) {
    await open(resolve(folder, '滨江校区·独立沙盘.html'))
    await page.waitForFunction(() => document.getElementById('wait').hidden, null, { timeout: 60000 })
    await page.locator('#city').click()
    await page.waitForFunction(() => !document.getElementById('city').disabled)
    assert.equal(await page.locator('#city').getAttribute('aria-pressed'), 'true')
    await page.addStyleTag({
      content:
        'header,footer,main>:not(#scene){visibility:hidden!important} main,#scene{position:fixed!important;inset:0!important;width:100vw!important;height:100vh!important;} ',
    })
    await done()
    for (const [key, [id, ...coords]] of Object.entries(cameras)) {
      await page.evaluate(
        ({ id, coords }) => {
          const byId = (k) => document.getElementById(k)
          if (id === '134') {
            if (!document.body.classList.contains('flying')) {
              byId('route').value = id
              byId('movie').click()
            }
            byId('seek').value = coords[0]
            byId('seek').dispatchEvent(new Event('input'))
          } else {
            const i = window.SURVEY.places.findIndex((p) => p[0] === id)
            const place = window.SURVEY.places[i],
              prev = place.slice(3, 9)
            if (coords.length) place.splice(3, 6, ...coords)
            byId('place').value = i
            byId('place').dispatchEvent(new Event('change'))
            place.splice(3, 6, ...prev)
          }
        },
        { id, coords },
      )
      await done()
      const box = await page.locator('#scene canvas').boundingBox()
      assert.deepEqual(box, { width, height, x: 0, y: 0 })
      const exact = await page.locator('#scene canvas').evaluate((c) => {
        const gl = c.getContext('webgl2'),
          [x, y, w, h] = gl.getParameter(gl.VIEWPORT)
        return x === 0 && y === 0 && w === c.width && h === c.height
      })
      assert(exact, edition + ' viewport mismatch at ' + key)
      const jpg = await page.screenshot({
        type: 'jpeg',
        quality: 95,
        path: resolve(qa, edition + '-' + key + '.jpg'),
      })
      assert(jpg.length > (survey ? 12000 : 55000), edition + ' ' + key)
      if (edition === 'all')
        assert(jpg.equals(readFileSync(resolve(qa, 'after-' + key + '.jpg'))), 'Culling changed ' + key)
    }
    console.log(edition, Object.keys(cameras).length, 'views')
  }
  assert.deepEqual(network, [])
  assert.deepEqual(errors, [])
  // Review the camera selection at a glance without altering the exported frames.
  const gallery = Object.keys(cameras)
    .map(
      (id) =>
        '<figure><img width="100%" src="after-' + id + '.jpg"><figcaption>' + id + '</figcaption></figure>',
    )
    .join('')
  const path = resolve(qa, 'index.html')
  writeFileSync(
    path,
    '<!doctype html><meta charset="utf-8"><style>body{display:grid;grid-template-columns:repeat(' +
      (survey ? 4 : 3) +
      ',1fr);margin:0;background:#f9f9f9}figure{margin:3px}figcaption{font:14px sans-serif}</style>' +
      gallery,
  )
  await page.setViewportSize({ width: 1440, height: 1100 })
  await page.goto(pathToFileURL(path).href)
  await page.screenshot({ fullPage: true, path: resolve(qa, 'contact.jpg'), quality: 91 })
  const report = {
    engine: browser.version(),
    width,
    height,
    cameras,
    network,
    errors,
    fullPassMatched: Boolean(editions.all),
  }
  writeFileSync(
    survey ? resolve(qa, 'survey.json') : resolve(out, '验证/同机位对照.json'),
    JSON.stringify(report, null, 2) + '\n',
  )
} finally {
  await browser.close()
}
