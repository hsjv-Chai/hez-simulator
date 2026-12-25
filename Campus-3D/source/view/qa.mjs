import { launch } from './browser.mjs'
import { readFileSync as read, writeFileSync as write, existsSync } from 'node:fs'
import { strict as a } from 'node:assert'
import { fileURLToPath } from 'node:url'
const engine = process.env.ENGINE || 'chromium'
const report = { engine, offline: true }
const { browser, page, errors, network, open, shot } = await launch(1430, 913)
page.setDefaultTimeout(12000)
const press = (k) => page.keyboard.press(k)
const at = (s) => page.locator(s).first()
const click = (s) => at(s).click()
const bool = async (s, b = true) => a.equal(await at(s).getAttribute('aria-pressed'), String(b), s)
const title = async (s) => a.equal(await at('#name').textContent(), s)
const mode = async (m) => {
  await click('nav [data-mode=' + m + ']')
  await bool('[data-mode=' + m + ']')
  a.equal(await at('body').getAttribute('data-page'), m)
}
const seek = async (t) => {
  await page.locator('#time').evaluate((el, t) => {
    el.value = t
    el.dispatchEvent(new Event('input'))
  }, t)
  await page.waitForFunction(() => document.querySelector('#play').dataset.running === 'false')
  await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r()))))
}
const pick = (sel) => page.locator(sel).evaluate((el) => el.click())
const silent = () => {
  a.deepEqual(errors, [])
  a.deepEqual(network, [])
}
const decode = async (sel, expect) => {
  const [w, h, src] = await at(sel).evaluate(async (el) => {
    await el.decode()
    return [el.naturalWidth, el.naturalHeight, el.getAttribute('src')]
  })
  a.equal(src, expect)
  a.ok(w >= 1920 && h >= 1010, 'unexpected size ' + w + 'x' + h)
  return [w, h]
}
try {
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await open()
  const db = await page.evaluate(() => window.SURVEY)
  const check = JSON.parse(read('validation/blender.json'))
  report.engineVersion = browser.version()
  const visible = async (s) => a.ok(await at(s).isVisible(), s + ' not visible')
  const zoom = async (t) => a.equal(await at('#home').textContent(), t)
  await title('东南鸟瞰')
  await click('#files')
  await visible('#downloads')
  await shot(engine + '-files')
  a.equal(await page.locator('#downloads .filelinks a').count(), 5)
  a.equal(await page.locator('#mapUI a').count(), 1)
  const links = await page.evaluate(() =>
    [...document.links].filter((a) => a.href.startsWith('file:')).map((a) => a.href),
  )
  for (const l of links) a.ok(existsSync(fileURLToPath(l)), l)
  report.localLinks = links.length
  await click('.dismiss')
  a.ok(!(await at('#downloads').isVisible()))
  await click('#plus')
  await zoom('138%')
  await click('#home')
  await zoom('100%')
  await press('f')
  await visible('#window.enlarged')
  await press('Escape')
  a.ok(!(await at('#window.enlarged').count()))
  await press('ArrowRight')
  await title(db.album[1][1])
  await press('ArrowLeft')
  await title(db.album[0][1])
  const desktop = await at('#window').boundingBox()
  await page.mouse.dblclick(desktop.x + desktop.width * 0.54, desktop.y + desktop.height * 0.53)
  await zoom('245%')
  await press('0')
  await zoom('100%')
  console.log('Links, file menu, keyboard, zoom OK')
  for (const [i, [id, label]] of db.album.entries()) {
    await pick('#cards [data-idx="' + i + '"]')
    await title(label)
    await decode('#picture', 'renders/' + id + '.png')
    a.ok(existsSync('viewer/thumbs/' + id + '.jpg'))
  }
  report.gallery = db.album.length
  await mode('compare')
  const r = await at('#split').boundingBox()
  const y = r.y + r.height * 0.5
  await page.mouse.move(r.x + 0.48 * r.width, y)
  await page.mouse.down()
  await page.mouse.move(r.x + 0.73 * r.width, y, { steps: 5 })
  await page.mouse.up()
  a.equal(await at('#ruler').getAttribute('aria-valuenow'), '73')
  await at('#ruler').focus()
  await press('ArrowRight')
  a.equal(await at('#ruler').getAttribute('aria-valuenow'), '75')
  await click('#before')
  await bool('#before')
  a.equal(await at('#ruler').getAttribute('aria-valuenow'), '100')
  await click('#after')
  await bool('#after')
  a.equal(await at('#ruler').getAttribute('aria-valuenow'), '0')
  await click('#both')
  await visible('#ruler')
  const pairs = []
  let clouds = 0
  for (const [i, [key, label]] of db.matches.entries()) {
    await pick('#cards [data-idx="' + i + '"]')
    await title(label)
    const pose = db.views[key]
    a.equal(key, check.referenceStills[i].key)
    a.equal('原帧 ' + pose.name.slice(0, -4), check.referenceStills[i].source)
    a.equal(db.flights.find((f) => f.id === pose.clip).points[pose.poseIndex][0], pose.t)
    const size = await decode('#picture', 'renders/' + key + '.png')
    a.deepEqual(size, await decode('#frame', 'viewer/frames/' + pose.name))
    a.ok(existsSync('viewer/thumbs/' + key + '.jpg'))
    pairs.push(key)
    if (await at('#cloud').isVisible()) {
      await click('#cloud')
      await bool('#cloud')
      await decode('#frame', 'renders/scan-' + key + '.png')
      await click('#both')
      await bool('#both')
      clouds++
    }
  }
  report.registeredPairs = pairs.length
  report.cloudMatches = clouds
  a.equal(clouds, 8)
  console.log('Image positions OK', report)
  await mode('map')
  await decode('#picture', 'renders/plan.png')
  a.equal(await page.locator('.pin').count(), 23)
  await click('#marks')
  await bool('#marks', false)
  a.ok(!(await at('#pins').isVisible()))
  await click('#marks')
  await bool('#marks')
  for (const [id, label] of db.places.slice(1)) {
    await click('.pin[data-place=' + id + ']')
    await title(label)
    a.equal(await at('.pin.active').getAttribute('data-place'), id)
  }
  report.pins = db.places.length - 1
  await click('.pin[data-place=track]')
  await click('#actions button')
  await page.waitForSelector('#gl canvas', { timeout: 60000 })
  await page.waitForSelector('#wait', { state: 'hidden' })
  await title('田径场')
  await shot(engine + '-track', 400)
  await click('#trees')
  await bool('#trees', false)
  await click('#northUp')
  await shot(engine + '-track-top', 320)
  await click('#home')
  await click('#trees')
  await bool('#trees')
  await click('#district')
  await page.waitForSelector('#district:enabled', { timeout: 48000 })
  await bool('#district')
  await shot(engine + '-track-city', 520)
  await click('#district')
  await bool('#district', false)
  report.webgl = await page.evaluate(() => {
    const c = document.querySelector('#gl canvas')
    return { context: c.getContext('webgl2')?.getParameter(0x1f02), pixels: [c.width, c.height] }
  })
  a.ok(report.webgl.context)
  await mode('map')
  await title('田径场')
  await mode('orbit')
  await title('田径场')
  for (const [i, [id, label]] of db.places.entries()) {
    await pick('#cards [data-idx="' + i + '"]')
    await title(label)
    await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => r())))
  }
  report.all3DViews = db.places.length
  console.log('3D places, trees, district, map OK')
  await mode('compare')
  await pick('#cards [data-idx="0"]')
  await title('君复体育馆')
  await click('#actions button')
  await visible('#take')
  a.equal(await at('#take').inputValue(), '134')
  report.flights = []
  for (const f of db.flights) {
    await page.selectOption('#take', String(f.id))
    await page.waitForFunction(() => document.querySelector('#play').dataset.running === 'true')
    await page.waitForFunction(() => +document.querySelector('#time').value > 0.17)
    await click('#play')
    await page.waitForFunction(() => document.querySelector('#play').dataset.running === 'false')
    const t = f.points.at(-1)[0]
    a.equal(+(await at('#time').getAttribute('max')), t)
    await seek(0.5 * t)
    a.ok(Math.abs(+(await at('#time').inputValue()) - 0.5 * t) < 0.021)
    const keys = Object.keys(db.views).filter((k) => db.views[k].clip === f.id)
    for (const k of keys) {
      await pick('#cards [data-key=' + k + ']')
      a.ok(Math.abs(+(await at('#time').inputValue()) - db.views[k].t) < 0.011)
      a.equal(await at('#cards .selected').getAttribute('data-key'), k)
    }
    await seek(t)
    const pos = await at('#cards .selected').getAttribute('data-key')
    await shot(engine + '-clip-' + f.id, 160)
    report.flights.push({ clip: f.id, poses: f.points.length, verifiedKeys: keys.length, lastMark: pos })
  }
  await click('#actions button')
  await title('两列教学楼')
  await click('#actions button')
  await visible('#fly')
  await click('#next')
  a.equal(await at('#take').inputValue(), '124')
  await click('#prev')
  a.equal(await at('#take').inputValue(), '138')
  await click('#closeFlight')
  await visible('#travel')
  await click('#travel')
  await visible('#fly')
  await at('#window').focus()
  await press('Space')
  await page.waitForFunction(() => document.querySelector('#play').dataset.running === 'false')
  await press('0')
  await visible('#travel')
  await mode('album')
  silent()
  report.requests = network
  report.pageErrors = errors
  report.outcome = 'pass'
  write('validation/browser-' + engine + '.json', JSON.stringify(report, null, 2) + '\n')
  console.log('Passed all checks', report)
} catch (e) {
  await shot(engine + '-error', 0).catch(() => {})
  console.error('At location', await page.evaluate(() => location.hash).catch(() => 'closed'))
  throw e
} finally {
  await browser.close()
}
