// Browser contact sheet for reviewing all real-time stations.
import { open, output, engine } from './setup.mjs'
import { views, outsideViews, insideViews, locationName } from '../src/stations.js'
import { readFileSync } from 'node:fs'
const run = await open()
try {
  const page = await run.browser.newPage({
    viewport: { width: 2064, height: 780 },
  })
  const html = views
    .map((v) => {
      const src =
        'data:image/jpeg;base64,' + readFileSync(output + engine + '-' + v.id + '.jpg').toString('base64')
      const list = v.house ? insideViews : outsideViews
      const number = String(list.indexOf(v) + 1).padStart(2, '0')
      return `<figure><img id="${v.id}" src="${src}"><figcaption>
      <span class="${v.house ? 'room' : 'yard'}">${v.house ? '室内' : '室外'} ${number}</span>${locationName(v)}</figcaption></figure>`
    })
    .join('')
  await page.setContent(`<!doctype html><html lang="zh-CN"><meta charset="utf-8">
    <style>
      body{margin:0;padding:30px 32px;background:#f7f6ef;color:#173e37;font-family:system-ui}
      header{display:flex;align-items:baseline;margin:0 0 24px;gap:28px}
      h1{font:600 34px/1.2 'Songti SC',serif;letter-spacing:2px;margin:0}
      p{margin:0;font-size:19px}
      small{margin-left:auto;font-size:17px;color:#4a645d}
      main{display:grid;grid-template-columns:repeat(6,320px);gap:12px 16px}
      figure{margin:0}
      img{width:320px;height:200px;display:block;border-radius:6px}
      figcaption{display:flex;align-items:center;gap:10px;font-size:17px;font-weight:600;height:40px}
      span{font-size:14px;font-weight:500;font-variant-numeric:tabular-nums;padding-right:10px;border-right:1px solid #c2c9ba}
      .yard{color:#376952}.room{color:#94572c}
    </style><header><h1>杭州二中 · 滨江校区</h1><p>全校漫游机位索引</p>
    <small>按 M 打开校园导览　　室外 ${outsideViews.length}　　室内 ${insideViews.length}</small></header>
    <main>${html}</main></html>`)
  await page.evaluate(() => Promise.all([...document.images].map((i) => i.decode())))
  await page.screenshot({ path: output + 'overview.jpg', quality: 93, fullPage: true })
} finally {
  await run.close()
}
