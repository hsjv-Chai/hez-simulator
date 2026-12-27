// Browser contact sheet for positioning cameras before the Cycles render.
import { open, output, engine } from './setup.mjs'
import { views } from '../src/stations.js'
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
const run = await open()
const prefix = process.argv.includes('--photo') ? 'pano-' : ''
try {
  const page = await run.browser.newPage({ viewport: { width: 1280, height: 1760 } })
  const html = views
    .map((v) => {
      const src =
        'data:image/jpeg;base64,' +
        readFileSync(output + prefix + engine + '-' + v.id + '.jpg').toString('base64')
      return '<figure><img id="' + v.id + '" src="' + src + '"><figcaption>' + v.name + '</figcaption></figure>'
    })
    .join('')
  await page.setContent(
    '<style>body{margin:0;display:grid;grid-template-columns:repeat(4,320px);font:14px/20px system-ui}figure{margin:0}img{width:100%;display:block}</style>' +
      html,
  )
  await page.screenshot({ path: output + prefix + 'overview.jpg', quality: 90 })
  if (process.argv.includes('--draft')) {
    const thumbs = await page.evaluate(() => {
      const canvas = document.createElement('canvas')
      canvas.width = 248
      canvas.height = 155
      const ctx = canvas.getContext('2d')
      ctx.imageSmoothingQuality = 'high'
      return Array.from(document.images, (img) => {
        ctx.drawImage(img, 0, 0, 248, 155)
        return [img.id, canvas.toDataURL('image/webp', 0.89).split(',')[1]]
      })
    })
    for (const [id, b] of thumbs) {
      const dir = output + '../draft/pano/' + id + '/'
      mkdirSync(dir, { recursive: true })
      writeFileSync(dir + 'thumb.webp', Buffer.from(b, 'base64'))
    }
  }
} finally {
  await run.close()
}
