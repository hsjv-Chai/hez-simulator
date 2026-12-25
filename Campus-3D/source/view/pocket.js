import './orbit.js'
const $ = (s) => document.getElementById(s)
const icons = {
  cube: 'M12 2 3 7v10l9 5 9-5V7Z M3 7l9 5 9-5M12 12v10M7.5 4.5 16.5 9.5',
  layers: 'm12 3 10 5-10 5L2 8Z M2 12l10 5 10-5M2 16l10 5 10-5',
  right: 'm9 6 6 6-6 6',
  left: 'm15 6-6 6 6 6',
  close: 'm6 6 12 12M6 18 18 6',
  plus: 'M5 12h14M12 5v14',
  minus: 'M5 12h14',
  down: 'm7 10 5 5 5-5',
  home: 'M4 11 12 4l8 7v9H4v-9M9 20v-6h6v6',
  help: 'M22 12A10 10 0 1 1 2 12a10 10 0 1 1 20 0ZM9 9a3 3 0 0 1 6 0c0 2.8-3 2.1-3 5m0 3v.15',
  plan: 'm2 5 7-2 6 2 7-2v16l-7 2-6-2-7 2Zm7-2v16M15 5v16',
  leaf: 'M5 18C-2 7 13 4 21 3c0 12-5 21-16 15Zm-2 3L15 9',
  movie: 'M3 6h13v12H3Z m13 4 6-3v10l-6-3Z',
  ruler: 'm2 16 14-14 6 6-14 14z M13 5l2.8 2.8M10 8l1.9 1.9M7 11l2.8 2.8M4 14l1.9 1.9',
  sun: 'M17 12A5 5 0 1 1 7 12a5 5 0 1 1 10 0Z M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5',
  play: 'M7 4 20 12 7 20Z',
  pause: 'M8 5v14M16 5v14',
  return: 'M4 5v6h6 M4 11a8 8 0 1 1 2 7',
}
function icon(name) {
  return (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="' +
    icons[name] +
    '"/></svg>'
  )
}
const press = (id, value) => $(id).setAttribute('aria-pressed', String(value))
const on = (id) => $(id).getAttribute('aria-pressed') === 'true'
const message = (s) => {
  $('message').textContent = s
}
const clock = (n) => Math.floor(n / 60) + ':' + String(Math.floor(n % 60)).padStart(2, '0')
document.querySelectorAll('[data-k]').forEach((i) => (i.innerHTML = icon(i.dataset.k)))
$('help').onclick = () => $('notes').showModal()
$('close').onclick = () => $('notes').close()
$('notes').addEventListener('click', (e) => {
  if (e.target !== $('notes')) return
  const r = $('notes').getBoundingClientRect()
  if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) $('notes').close()
})
const { places, sectors } = window.SURVEY
const host = $('scene')
let viewer,
  active = 0,
  film = false,
  running = false,
  elapsed = 0,
  grab = null,
  points = [],
  scalePixels = 0
const controller = [...document.querySelectorAll('main button,main select,nav button')]
controller.forEach((c) => (c.disabled = true))
for (const [i, p] of places.entries()) {
  let target = $('place')
  if (i) {
    let g = $('zone' + p[2])
    if (!g) {
      g = document.createElement('optgroup')
      g.id = 'zone' + p[2]
      g.label = sectors[p[2]]
      target.append(g)
    }
    target = g
  }
  target.append(new Option(i ? String(i).padStart(2, '0') + '　' + p[1] : '校园全貌', String(i)))
}
function renderLabel() {
  $('number').textContent = active ? String(active).padStart(2, '0') : '全校'
  $('title').textContent = active ? places[active][1] : '校园全貌'
  $('place').value = active
}
function setFilm(yes) {
  film = yes
  document.body.classList.toggle('flying', yes)
  press('orbit', !yes)
  press('movie', yes)
}
function jump(value) {
  if (!viewer) return
  clearPick()
  active = (value + places.length) % places.length
  setFilm(false)
  renderLabel()
  viewer.position(places[active], matchMedia('(prefers-reduced-motion: reduce)').matches)
}
function drawSurvey(camera, w, h) {
  const lines = points.map((p, i) => {
    const q = p.clone().project(camera)
    if (q.z < -1 || q.z > 1) return null
    return [(q.x + 1) * w * 0.5, (1 - q.y) * h * 0.5]
  })
  for (let i = 0; i < 2; i++) {
    let c = $(i ? 'pinB' : 'pinA')
    c.style.display = lines[i] ? 'block' : 'none'
    if (lines[i]) {
      c.setAttribute('cx', lines[i][0])
      c.setAttribute('cy', lines[i][1])
    }
  }
  const line = lines[0] && lines[1] ? 'M' + lines[0].join(' ') + ' L' + lines[1].join(' ') : ''
  $('wire').setAttribute('d', line)
  $('outline').setAttribute('d', line)
}
function onView(cam, distance, flying, width, height) {
  if (flying) return
  const m = cam.matrixWorld.elements
  $('north').firstElementChild.style.transform = 'rotate(' + Math.atan2(-m[2], -m[6]) + 'rad)'
  // Length of a horizontal segment through the orbit target, in its view plane.
  const mpp = (2 * distance * Math.tan((cam.fov * Math.PI) / 360)) / height
  const goal = mpp * (width < 641 || height < 500 ? 84 : 131)
  const step = 10 ** Math.floor(Math.log10(goal))
  const metres = (goal / step >= 5 ? 5 : goal / step >= 2 ? 2 : 1) * step
  if (Math.abs(scalePixels - metres / mpp) > 0.35 || $('scale').dataset.metres !== String(metres)) {
    scalePixels = metres / mpp
    $('scale').style.width = scalePixels + 'px'
    $('scale').dataset.metres = String(metres)
    $('scaleText').textContent = Number(metres.toPrecision(2)) + ' 米'
  }
  if (on('ruler') && points.length) drawSurvey(cam, width, height)
}
function clearPick() {
  points = []
  $('wire').setAttribute('d', '')
  $('outline').setAttribute('d', '')
  $('pinA').style.display = $('pinB').style.display = 'none'
  $('values').textContent = '点选校内地面或建筑，标记起点'
}
function ruler(value) {
  if (!viewer) return
  press('ruler', value)
  viewer.survey(value)
  $('readout').hidden = !value
  host.classList.toggle('measuring', value)
  clearPick()
}
host.addEventListener(
  'pointerdown',
  (e) => {
    grab = on('ruler') && !film && e.button === 0 && e.isPrimary ? [e.pointerId, e.clientX, e.clientY] : null
  },
  true,
)
host.addEventListener(
  'pointermove',
  (e) => {
    if (grab && Math.hypot(e.clientX - grab[1], e.clientY - grab[2]) > 6) grab = null
  },
  true,
)
host.addEventListener('pointercancel', () => (grab = null), true)
host.addEventListener(
  'pointerup',
  (e) => {
    const p = grab
    grab = null
    if (!p || p[0] !== e.pointerId || !viewer || film || !on('ruler')) return
    if (Math.hypot(e.clientX - p[1], e.clientY - p[2]) > 6) return
    const q = viewer.pick(e.clientX, e.clientY)
    if (!q) {
      if (points.length < 2) $('values').textContent = '请在校园范围内选取' + (points.length ? '终点' : '起点')
      return
    }
    if (points.length === 2) clearPick()
    points.push(q)
    if (points.length === 1) $('values').textContent = '已选起点，再点一下标记终点'
    else {
      const [a, b] = points
      const d = Math.hypot(b.x - a.x, b.z - a.z),
        z = Math.abs(b.y - a.y)
      $('values').textContent =
        ['平距 ' + d.toFixed(1), '高差 ' + z.toFixed(1), '直线 ' + a.distanceTo(b).toFixed(1)].join('　') +
        ' 米'
    }
    viewer.mark()
  },
  true,
)

function progress(route, time, isPlaying) {
  elapsed = time
  const end = route.points.at(-1).t
  $('total').textContent = clock(end)
  $('elapsed').textContent = clock(time)
  $('seek').max = end
  $('seek').value = time
  $('seek').setAttribute('aria-valuetext', clock(time) + ' / ' + clock(end))
  if (running !== isPlaying) {
    running = isPlaying
    const action = isPlaying ? '暂停' : '播放'
    $('play').setAttribute('aria-label', action)
    $('play').title = action
    $('play').firstElementChild.innerHTML = icon(isPlaying ? 'pause' : 'play')
  }
}
function replay() {
  if (!viewer) return
  ruler(false)
  setFilm(true)
  viewer.take(+$('route').value, 0, !matchMedia('(prefers-reduced-motion: reduce)').matches)
}
$('route').onchange = replay
$('movie').onclick = () => {
  if (!film) replay()
}
$('orbit').onclick = () => {
  if (film) jump(active)
}
$('play').onclick = () => viewer.toggle()
$('seek').oninput = (e) => viewer.scrub(e.target.value)
$('ruler').onclick = () => ruler(!on('ruler'))
$('redo').onclick = clearPick
$('previous').onclick = () => jump(active - 1)
$('next').onclick = () => jump(active + 1)
$('place').onchange = (e) => jump(+e.target.value)
$('plant').onclick = () => {
  press('plant', !on('plant'))
  viewer.plants(on('plant'))
}
$('city').onclick = async () => {
  const btn = $('city')
  btn.disabled = true
  press('city', !on('city'))
  try {
    await viewer.district(on('city'))
  } catch (e) {
    press('city', false)
    await viewer.district(false)
    btn.textContent = '街区不可用'
    return
  } finally {
    btn.disabled = false
  }
}
$('sun').onclick = () => {
  press('sun', !on('sun'))
  viewer.late(on('sun'))
}
$('north').onclick = () => viewer.north()
$('plan').onclick = () => viewer.top()
$('home').onclick = () => jump(0)
$('plus').onclick = () => viewer.scale(1)
$('minus').onclick = () => viewer.scale(-1)
document.addEventListener('keydown', (e) => {
  if (!viewer || e.altKey || e.metaKey || e.ctrlKey || $('notes').open || /SELECT|INPUT/.test(e.target.tagName))
    return
  if (film) {
    if (e.key === 'Escape') jump(active)
    else if (e.key === 'ArrowRight' || e.key === 'ArrowLeft')
      viewer.scrub(elapsed + (e.key === 'ArrowLeft' ? -1 : 1))
    else if (e.key === ' ' && e.target.tagName !== 'BUTTON') viewer.toggle()
    else return
  } else {
    if (e.key === '0') jump(0)
    else if (e.key === 'Escape') ruler(false)
    else if (e.key === '+' || e.key === '=') viewer.scale(1)
    else if (e.key === '-') viewer.scale(-1)
    else if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') jump(active + (e.key === 'ArrowLeft' ? -1 : 1))
    else return
  }
  e.preventDefault()
})
function unlock() {
  requestAnimationFrame(() => {
    $('wait').hidden = true
    controller.forEach((c) => (c.disabled = false))
  })
}
async function boot() {
  try {
    viewer = await window.loadCampus({
      host,
      onView,
      message,
      progress,
      arrival: (id) => jump(places.findIndex((p) => p[0] === id)),
      getDistrict: () => Promise.resolve(),
    })
    message('正在绘制校园')
    viewer.show(places[0])
    renderLabel()
    const canvas = host.querySelector('canvas')
    canvas.addEventListener('webglcontextlost', (e) => {
      e.preventDefault()
      $('wait').hidden = false
      message('图形资源不足，请关闭占用显存的页面后重新打开沙盘。')
    })
    canvas.addEventListener('webglcontextrestored', unlock)
    unlock()
  } catch (e) {
    console.error(e)
    $('wait').classList.add('error')
    message('无法启动三维视图。请在支持 WebGL 2 的桌面浏览器打开完整文件，并启用图形加速。')
  }
}
boot()
