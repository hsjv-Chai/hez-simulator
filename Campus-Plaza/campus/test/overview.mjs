// Browser contact sheet for reviewing all real-time stations.
import { open, output, engine } from './setup.mjs'
import { views } from '../src/stations.js'
import { readFileSync } from 'node:fs'
const run = await open()
try {
  const page = await run.browser.newPage({
    viewport: { width: 1280, height: 220 * Math.ceil(views.length / 4) },
  })
  const html = views
    .map((v) => {
      const src =
        'data:image/jpeg;base64,' + readFileSync(output + engine + '-' + v.id + '.jpg').toString('base64')
      return '<figure><img id="' + v.id + '" src="' + src + '"><figcaption>' + v.name + '</figcaption></figure>'
    })
    .join('')
  await page.setContent(
    '<style>body{margin:0;display:grid;grid-template-columns:repeat(4,320px);font:14px/20px system-ui}figure{margin:0}img{width:100%;display:block}</style>' +
      html,
  )
  await page.screenshot({ path: output + 'overview.jpg', quality: 90 })
} finally {
  await run.close()
}
