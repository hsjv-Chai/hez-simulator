import { places } from './catalog.mjs'
import { readFileSync as read, writeFileSync as write } from 'node:fs'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'
import { launch, dir } from './browser.mjs'
const { units_to_m: S } = JSON.parse(read('reference/calibration.json'))
const header = read('校园模型.html', 'utf8').match(/<svg class="mark"[^]*?<\/svg>/)[0]
const pad = (n) => String(n).padStart(2, '0')
const W = (553 * S) / 1.5,
  margin = (420 - W) / 2
const dividers = ['校前区', '行政与教学', '中心花园', '运动场馆', '北部楼群', '西侧相邻地块']
const names = places.map((p) => p[1])
names[7] = '钱宁楼 · 达夫图书馆'
const col = (i) => (i <= 3 ? 0 : i <= 9 ? 1 : i <= 12 ? 2 : i <= 17 ? 3 : i <= 21 ? 4 : 5)
const colors = ['#913923', '#783c2c', '#1e604e', '#235372', '#70512e', '#414c50']
const pins = places
  .slice(1)
  .map(([id, name, z, x, y], i) => {
    const xx = ((x - 10) / 553 + 0.5) * 100,
      yy = (0.5 - (y - 121) / (553 * 0.625)) * 100
    return (
      '<span class="dot" style="top:' +
      yy +
      '%;left:' +
      xx +
      '%;--color:' +
      colors[col(i + 1)] +
      '">' +
      pad(i + 1) +
      '</span>'
    )
  })
  .join('')
const legend = dividers
  .map((name, i) => {
    const items = places
      .map((p, j) => (j && col(j) === i ? '<li><b>' + pad(j) + '</b><div>' + names[j] + '</div></li>' : ''))
      .join('')
    return '<section style="--color:' + colors[i] + '"><h3>' + name + '</h3><ul>' + items + '</ul></section>'
  })
  .join('')
const doc = `<!doctype html>
<html lang="zh-CN"><meta charset="UTF-8"><title>杭州二中 · 滨江校区　正射导览图</title>
<style>
  @page{size:420mm 297mm;margin:0}
  *{box-sizing:border-box}
  html,body{width:420mm;height:297mm;margin:0;padding:0}
  body{background:#fafaf7;print-color-adjust:exact;-webkit-print-color-adjust:exact;color:#202f2c;font-family:"Helvetica Neue","STHeiti","Songti SC","Noto Sans CJK SC",sans-serif;padding:0 ${margin}mm;position:relative}
  header,footer,.project,.scale,.key,li{display:flex;align-items:center}
  header{height:34.3mm;padding:3mm 0 0;justify-content:space-between}
  .project{gap:5mm}
  .mark{color:#913923;width:15mm;height:17mm;display:block}
  h1{font-family:"Songti SC","STSong",serif;font-size:9.7mm;letter-spacing:.45mm;font-weight:700;margin:0}
  .sub{font-size:4mm;letter-spacing:1.6mm;font-weight:500;padding:1mm .3mm 0;color:#5e6b67}
  .scale{gap:7.2mm;align-items:flex-end;color:#2c3b38}
  .den{font-size:3.36mm;letter-spacing:.18mm;margin:0 0 .6mm}
  .bar{width:66.66667mm;font-size:2.84mm;font-family:'SFMono-Regular',monospace}
  .bar div{display:flex;justify-content:space-between;margin-bottom:1.2mm}
  .bar div span{width:0;display:grid;justify-content:center;white-space:nowrap}
  .bar div span:first-child{justify-content:start}
  .bar svg{width:100%;display:block}
  .key{gap:3mm}
  .north{text-align:center;font:bold 4mm/1.25 Arial,sans-serif;color:#273e3a;margin-right:1.5mm}
  .north svg{display:block;width:9.5mm;height:11mm}
  main{height:181.3mm;position:relative;overflow:hidden;background:#cbced1}
  .base{position:absolute;left:0;right:0;top:-24.6mm;width:100%;aspect-ratio:1.6}
  .base img{display:block;width:100%;height:100%}
  .dot{position:absolute;display:grid;place-content:center;width:7.1mm;height:7.1mm;line-height:7mm;transform:translate(-50%,-50%);border-radius:50%;background:var(--color);color:white;border:.525mm solid white;box-shadow:0 .55mm 1.04mm #0f182860;font-weight:700;font-size:3.11mm;font-family:'Helvetica Neue',Arial,sans-serif}
  .road{position:absolute;bottom:3mm;left:40%;width:20%;text-align:center;font-weight:500;font-size:3.34mm;letter-spacing:2.1mm;color:#344344}
  article{display:grid;grid-template-columns:1fr 1.32fr 1fr 1.08fr 1.05fr .96fr;padding-top:6.6mm;height:62.56mm}
  h3{margin:0 0 2.23mm;font-size:4.08mm;color:var(--color);font-weight:600;letter-spacing:.24mm}
  ul,li{list-style:none;padding:0;margin:0}
  li{height:6.62mm;font-size:3.54mm;gap:2.34mm}
  li b{font:600 3.44mm 'Helvetica Neue',Arial,sans-serif;color:var(--color);min-width:4.3mm}
  section{border-left:.29mm solid #d7d9d4;padding-left:7.1mm}
  section:first-of-type{border:none;padding-left:0}
  footer{position:absolute;left:${margin}mm;right:${margin}mm;bottom:7.46mm;line-height:5.4mm; border-top:.29mm solid #bac1bc;justify-content:space-between;padding-top:2.25mm;font-size:2.88mm;color:#52615d}
  footer a{text-decoration:none;color:inherit}
</style>
<header>
 <div class="project">${header}<div><h1>杭州二中 · 滨江校区</h1><div class="sub">校园正射导览图</div></div></div>
 <div class="scale">
   <div class="den">A3 原大打印　约 1∶1 500</div>
   <div class="bar"><div><span>0</span><span>25</span><span>50</span><span>75</span><span>100 m</span></div>
      <svg viewBox="0 0 400 12"><path d="M0 0H400V12H0Z" stroke="currentColor" fill="none" stroke-width="2"/><path d="M0 0h100v12H0ZM200 0h100v12H200Z" fill="currentColor"/></svg>
   </div>
   <div class="north">N<svg viewBox="0 0 32 38"><path d="M16 2v24L4 35Z" fill="currentColor"/><path d="M16 2v24l12 9Z" stroke="currentColor" stroke-width="1.4" fill="none"/></svg></div>
 </div>
</header>
<main>
  <div class="base"><img src="${pathToFileURL(resolve('renders/plan.png')).href}" alt="">${pins}</div>
  <div class="road">东信大道</div>
</main>
<article>${legend}</article>
<footer><span>根据 DJI_0124、0130、0134、0138 航拍影像及公开资料拟合。方位和尺寸为近似值，图幅不代表校界。</span>
 <a href="https://www.openstreetmap.org/copyright">地理数据 © OpenStreetMap 贡献者　·　ODbL 1.0</a></footer>
</html>`
const output = resolve(dir, 'print.html')
write(output, doc)
const { page, browser, open, errors } = await launch(1590, 1125)
try {
  await open(output)
  await page.emulateMedia({ media: 'print' })
  console.log(
    'Print check',
    await page.evaluate(async () => {
      await document.fonts.ready
      await document.images[0].decode()
      const geom = (e) => {
        const { x, y, width, height } = e.getBoundingClientRect()
        return [x, y, width, height].map((v) => Math.round(((v * 25.4) / 96) * 100) / 100)
      }
      return [
        geom(document.querySelector('main')),
        geom(document.querySelector('.base')),
        geom(document.querySelector('article')),
        geom(document.querySelector('footer')),
        document.querySelectorAll('li').length,
      ]
    }),
  )
  if (errors.length) throw errors
  await page.pdf({
    path: '滨江校区·正射导览.pdf',
    preferCSSPageSize: true,
    printBackground: true,
    tagged: true,
  })
} finally {
  await browser.close()
}
