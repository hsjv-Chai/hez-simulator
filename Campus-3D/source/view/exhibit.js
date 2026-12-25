const $ = (id) => document.getElementById(id)
const icons = {
  cube: 'M12 2 3 7v10l9 5 9-5V7Z M3 7l9 5 9-5M12 12v10M7.5 4.5 16.5 9.5',
  folder: 'M2 6a2 2 0 012-2h5l2 2h9a2 2 0 012 2v10a2 2 0 01-2 2H4a2 2 0 01-2-2z M2 9h20',
  east: 'M4 12h16m-6-6 6 6-6 6',
  right: 'm9 6 6 6-6 6',
  left: 'm15 6-6 6 6 6',
  close: 'm6 6 12 12M6 18 18 6',
  plus: 'M5 12h14M12 5v14',
  minus: 'M5 12h14',
  full: 'M3 9V4h5m8 0h5v5m0 6v5h-5m-8 0H3v-5',
  restore: 'M9 3v6H3m18 0h-6V3m0 18v-6h6M3 15h6v6',
  home: 'M4 11 12 4l8 7v9H4v-9M9 20v-6h6v6',
  drag: 'm7 7-5 5 5 5m10-10 5 5-5 5M12 5v14',
  plan: 'm2 5 7-2 6 2 7-2v16l-7 2-6-2-7 2Zm7-2v16M15 5v16',
  leaf: 'M5 18C-2 7 13 4 21 3c0 12-5 21-16 15Zm-2 3L15 9',
  movie: 'M3 6h13v12H3Z m13 4 6-3v10l-6-3Z',
  export: 'M11 4H4v16h16v-7M14 3h7v7m0-7L11 13',
  download: 'M4 16v4h16v-4M12 15V3m-5 7 5 5 5-5',
  pin: 'M12 22c3-4 7-7 7-13A7 7 0 1 0 5 9c0 6 4 9 7 13z M15 9a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
  album: 'M3 4h18v16H3z M3 18l6-6 4 4 3-3 5 5M16 8a1.5 1.5 0 1 1-3 0 1.5 1.5 0 0 1 3 0',
  compare: 'M10 3H4v18h6m4-18h6v18h-6m-2-19v20',
  layers: 'm2 8 10-5 10 5-10 5Zm0 4 10 5 10-5M2 16l10 5 10-5',
  play: 'M7 4v16l13-8z',
  pause: 'M8 5v14M16 5v14',
}
const icon = (k) =>
  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' +
  icons[k] +
  '"/></svg>'
const ico = (k) => '<i>' + icon(k) + '</i>'
document.querySelectorAll('[data-icon]').forEach((i) => {
  i.innerHTML = icon(i.dataset.icon)
})
const { album, matches, places, views, sectors, scans } = window.SURVEY
const names = ['album', 'orbit', 'map', 'compare']
const buttonNames = ['图集', '三维定位', '地图位置', '实景对照']
const findPlace = (k) => places.find((x) => x[0] === k) || places[0]
const pad = (n) => String(n).padStart(2, '0')
const clock = (t) => pad(Math.floor(t / 60)) + ':' + pad(Math.floor(t % 60))
const timestamp = (t) => clock(t) + '.' + String(Math.round(1000 * t) % 1000).padStart(3, '0')
const clamp = (n, l, h) => Math.max(l, Math.min(n, h))
const visible = (x, v) => {
  ;(typeof x === 'string' ? $(x) : x).hidden = !v
}
const pressed = (x, v) => {
  ;(typeof x === 'string' ? $(x) : x).setAttribute('aria-pressed', String(v))
}
const setText = (id, s) => {
  $(id).textContent = s
}
const area = $('window'),
  img = $('picture'),
  photo = $('photo'),
  frame = $('frame'),
  split = $('split'),
  ruler = $('ruler'),
  cards = $('cards')
let mode = '',
  idx = 0,
  where = places[0],
  cut = 48,
  blend = 'both',
  zoom = 1,
  dx = 0,
  dy = 0,
  w = 0,
  h = 0,
  ww = 0,
  wh = 0
let showMarks = true,
  plant = true,
  expanded = false,
  flight = false,
  orbit = null,
  initPromise = null,
  requestId = 0,
  chosenClip = 124
let description = '',
  activeHash = '',
  contextOn = false,
  nearbyKey = null,
  clipsForTake = []
const state = { album: 0, orbit: 0, map: 0, compare: 0 }
const list = (m) => (m === 'album' ? album : m === 'compare' ? matches : places)
const pic = (k) => 'renders/' + k + '.png'
const tabButtons = [...document.querySelectorAll('[data-mode]')]
const markerHTML = places
  .slice(1)
  .map(
    ([id, name, zone, x, y], index) =>
      '<button class="pin" aria-label="' +
      name +
      '" data-place="' +
      id +
      '" style="left:' +
      ((x - 10) / 553 + 0.5) * 100 +
      '%;top:' +
      (0.5 - (y - 121) / (553 * 0.625)) * 100 +
      '%">' +
      pad(index + 1) +
      '<span>' +
      name +
      '</span></button>',
  )
  .join('')
$('pins').innerHTML = markerHTML
const pins = [...document.querySelectorAll('.pin')]
pins.forEach((p, i) => p.addEventListener('click', () => go('map', i + 1)))
function rebuildList() {
  const series = mode === 'album' || mode === 'compare'
  cards.innerHTML = list(mode)
    .map(([id, name, x, y], i) => {
      if (series) {
        const subtitle = mode === 'album' ? y : 'DJI_0' + views[id].clip + ' · ' + clock(views[id].t)
        return (
          '<button class="card" title="' +
          name +
          '" data-idx="' +
          i +
          '"><img loading="lazy" src="viewer/thumbs/' +
          id +
          '.jpg" alt=""><div class="cb"><div class="ct">' +
          name +
          '</div><small>' +
          subtitle +
          '</small></div><div class="ordinal">' +
          pad(i + 1) +
          '</div></button>'
        )
      }
      return (
        '<button class="card placecard" data-idx="' +
        i +
        '"><span class="tag">' +
        (i ? pad(i) : icon('home')) +
        '</span><span class="ct">' +
        (i ? name : '校园全貌') +
        '</span><small>' +
        (i ? sectors[x] : '') +
        '</small></button>'
      )
    })
    .join('')
  setText('listTitle', mode === 'album' ? '图集目录' : mode === 'compare' ? '航拍机位' : '地点索引')
  for (const button of cards.children) button.onclick = () => go(mode, +button.dataset.idx, { force: true })
  cards.scrollTo({ left: 0, top: 0, behavior: 'instant' })
}
function highlight() {
  for (let i = 0; i < cards.children.length; i++) {
    const btn = cards.children[i]
    btn.classList.toggle('selected', i === idx)
    btn.setAttribute('aria-current', i === idx ? 'true' : 'false')
  }
  pins.forEach((el, i) => el.classList.toggle('active', idx === i + 1))
  const item = cards.children[idx]
  const c = cards.getBoundingClientRect(),
    b = item.getBoundingClientRect()
  const centred = { behavior: 'instant' }
  if (b.top < c.top || b.bottom > c.bottom)
    centred.top = cards.scrollTop + b.top - c.top - (c.height - b.height) * 0.5
  if (b.left < c.left || b.right > c.right)
    centred.left = cards.scrollLeft + b.left - c.left - (c.width - b.width) * 0.5
  if (centred.left != null || centred.top != null) cards.scrollTo(centred)
}
function action(label, k, fn) {
  const button = document.createElement('button')
  button.innerHTML = ico(k) + label
  button.onclick = fn
  $('actions').append(button)
}
function moveTo(m) {
  const p = where
  if (m === 'orbit' || m === 'map') go(m, places.indexOf(p))
  if (m === 'album')
    go(
      m,
      Math.max(
        0,
        album.findIndex((x) => x[0] === p[9]),
      ),
    )
  if (m === 'compare')
    go(
      m,
      Math.max(
        0,
        matches.findIndex((x) => x[0] === p[10]),
      ),
    )
}
function loadScript(src) {
  return new Promise((resolve, reject) => {
    const el = document.createElement('script')
    el.onload = resolve
    el.onerror = () => reject(Error('找不到 ' + src))
    el.src = src
    document.body.append(el)
  })
}
function init() {
  if (!initPromise) {
    initPromise = Promise.all(['orbit', 'mesh'].map((f) => loadScript('viewer/' + f + '.js')))
      .then(() =>
        window.loadCampus({
          host: $('gl'),
          message: (t) => {
            $('wait').querySelector('span').textContent = t
          },
          progress,
          arrival: (id) => go('orbit', places.indexOf(findPlace(id))),
          getDistrict: () => loadScript('viewer/district.js'),
        }),
      )
      .then((o) => {
        orbit = o
        return o
      })
  }
  return initPromise
}
function trajectoryMenu(id) {
  const choices = [...$('take').options]
  const sel = choices.findIndex((k) => +k.value === +id)
  clipsForTake = matches.filter((x) => views[x[0]].clip === +id).sort((a, b) => views[a[0]].t - views[b[0]].t)
  nearbyKey = null
  const titles = ['花园与西侧连桥', '向东飞越运动区', '涌泉池与广场', '环顾校园']
  const notes = [
    '镜头从中心花园转向西侧连桥，再沿楼群飞回行政楼。注意草坪上的金属水滴与花格连桥。',
    '从高处经过白色球场顶棚，向田径场北端的鹤琴书院靠近。',
    '视角围绕涌泉池变化，可以依次观察体育馆、滴水壁、行政楼门厅和南门。',
    '沿校园北部转向运动场，再回看教学楼。片尾转动段按共同相机中心近似。',
  ]
  setText('category', '航线 · DJI_0' + id)
  setText('index', pad(sel + 1) + ' / 04')
  setText('name', titles[sel])
  setText('description', notes[sel])
  $('actions').replaceChildren()
  action('对照最近机位', 'compare', () => {
    go(
      'compare',
      Math.max(
        0,
        matches.findIndex((x) => x[0] === nearbyKey),
      ),
    )
  })
  action('退出航线', 'close', stopTake)
  setText('listTitle', '本段机位')
  cards.innerHTML = clipsForTake
    .map(([k, title], i) => {
      return (
        '<button class="card" data-key="' +
        k +
        '"><img src="viewer/thumbs/' +
        k +
        '.jpg" alt=""><div class="cb"><div class="ct">' +
        title +
        '</div><small>' +
        timestamp(views[k].t) +
        '</small></div><span class="ordinal">' +
        pad(i + 1) +
        '</span></button>'
      )
    })
    .join('')
  cards.scrollTo({ top: 0, left: 0, behavior: 'instant' })
  for (const el of cards.children) el.onclick = () => orbit.take(id, views[el.dataset.key].t, false)
  setText('ledgerRight', '航线回放')
}
function progress(route, t, running) {
  if (flight && clipsForTake.length) {
    const nearest = clipsForTake.reduce((a, b) =>
      Math.abs(t - views[a[0]].t) < Math.abs(t - views[b[0]].t) ? a : b,
    )[0]
    if (nearest !== nearbyKey) {
      nearbyKey = nearest
      for (const el of cards.children) {
        const selected = el.dataset.key === nearest
        el.classList.toggle('selected', selected)
        el.setAttribute('aria-current', String(selected))
        if (selected)
          cards.scrollTo({
            top: el.offsetTop - cards.offsetTop - (cards.clientHeight - el.offsetHeight) * 0.5,
            left: el.offsetLeft - cards.offsetLeft - (cards.clientWidth - el.offsetWidth) * 0.5,
            behavior: 'instant',
          })
      }
    }
  }
  $('take').value = route.id
  const end = route.points.at(-1).t
  $('time').max = end
  $('time').value = t
  setText('clock', clock(t))
  if ($('play').dataset.running !== String(running)) {
    $('play').dataset.running = String(running)
    $('play').innerHTML = ico(running ? 'pause' : 'play')
    $('play').title = running ? '暂停' : '播放'
  }
}
function toggleTake(enabled) {
  flight = enabled
  visible('fly', enabled)
  visible('orbitUI', mode === 'orbit' && !enabled)
  visible('minus', !enabled)
  visible('plus', !enabled)
  $('home').innerHTML = ico('home')
  $('home').title = enabled ? '退出航线' : '恢复视角'
  if (mode === 'orbit')
    setText(
      'hint',
      enabled ? '拖动进度条查看航拍轨迹 · 空格播放或暂停' : '拖动旋转 · 右键平移 · 双击定位 · 滚轮缩放',
    )
}
function startTake(id, at = 0, playing = true) {
  if (!orbit || mode !== 'orbit') return
  chosenClip = id
  toggleTake(true)
  trajectoryMenu(id)
  orbit.take(id, at, playing)
}
function stopTake() {
  go('orbit', idx, { force: true })
}
function requestOrbit(first, pt) {
  first = first || !orbit
  const task = ++requestId
  if (!orbit) visible('wait', true)
  init()
    .then((o) => {
      if (task !== requestId || mode !== 'orbit') return
      visible('wait', false)
      if (first) {
        o.show(where)
        o.plants(plant)
      } else o.position(where)
      if (pt) startTake(pt.clip, pt.t, false)
    })
    .catch((err) => {
      if (task !== requestId || mode !== 'orbit') return
      $('wait').classList.add('failed')
      $('wait').querySelector('span').textContent =
        '此浏览器无法打开三维视图。请用支持 WebGL 2 的浏览器打开，或直接查看 Blender 工程和图集。'
      visible('wait', true)
      console.error(err)
    })
}
function go(m, i = 0, opt = {}) {
  if (!names.includes(m)) m = 'album'
  const change = m !== mode,
    seq = list(m)
  const n = (((Number(i) || 0) % seq.length) + seq.length) % seq.length
  if (!change && n === idx && !opt.force && !opt.pose) return
  const leftFlight = flight
  if (mode === 'orbit' && change) {
    orbit?.hide()
    requestId++
  }
  if (change || m === 'compare' || m === 'album' || (opt.force && n === 0)) {
    zoom = 1
    dx = dy = 0
  }
  if (m === 'compare' && change) {
    blend = 'both'
    cut = 48
  }
  mode = m
  idx = n
  state[mode] = n
  document.body.dataset.page = m
  const row = seq[idx],
    k = row[0],
    isMap = m === 'map',
    isPair = m === 'compare',
    isOrbit = m === 'orbit',
    entry = m === 'album'
  where = entry || isPair ? findPlace(row[2]) : row
  if (!isOrbit) {
    visible('wait', false)
    visible('fly', false)
    flight = false
    visible('minus', true)
    visible('plus', true)
  } else toggleTake(false)
  visible('gl', isOrbit)
  visible('photo', !isOrbit)
  visible('split', isPair)
  visible('frame', isPair)
  visible('pins', isMap && showMarks)
  visible('mapUI', isMap)
  visible('pairUI', isPair)
  visible('orbitUI', isOrbit)
  visible(document.querySelector('.compass'), isMap)
  visible('enter', entry && k === 'hero')
  setText('caption', '')
  area.setAttribute(
    'aria-label',
    isOrbit ? '三维模型，拖动旋转或右键平移' : isPair ? '左右拖动对照航拍和模型' : '滚轮缩放，放大后可拖动',
  )
  tabButtons.forEach((b) => pressed(b, b.dataset.mode === m))
  area.classList.toggle('paper', isMap || (entry && ['hero', 'oblique'].includes(k)))
  area.classList.toggle('ink', entry && k === 'scan-hero')
  const key = isMap ? 'plan' : k
  setText(
    'index',
    isOrbit || isMap
      ? n
        ? pad(n) + ' / ' + pad(seq.length - 1)
        : pad(seq.length - 1) + ' 个地点'
      : pad(n + 1) + ' / ' + pad(seq.length),
  )
  setText(
    'category',
    isPair ? '同机位对照' : entry ? row[3] : n ? sectors[row[2]] : isMap ? '正射总图' : '独立沙盘',
  )
  setText('name', isMap && idx === 0 ? '总平面图' : row[1])
  description = where[11]
  if (isMap && idx === 0)
    description = '点选地图上的编号查看地点，或从下方索引选择。图上方近似为北，西侧相邻楼群也收入模型。'
  if (isOrbit && idx === 0)
    description = '拖动旋转，右键平移，滚轮调整远近。双击模型可跳到附近的地点，也可以隐藏植被查看林下空间。'
  if (entry && ['city', 'northbound'].includes(k))
    description = '把独立沙盘放回滨江街区。东信大道位于校园南侧，远处高楼只作背景，轮廓和高度含推定。'
  if (entry && k === 'scan-hero')
    description = '这组彩色点来自四段航拍影像。视角很少或被树木遮挡的地方会留白，可与图集第一张对看。'
  if (entry && k === 'oblique')
    description = '换到西南角，能看清斜向行政楼、中心花园和两列教学楼相互连接的位置。'
  if (isPair && views[k].clip === 138 && views[k].t > 31.39)
    description += ' 片尾转动段的相机位置按共同中心近似。'
  setText('description', description)
  $('actions').replaceChildren()
  if (!isOrbit)
    action(isPair ? '进入此机位' : '三维定位', 'cube', () => {
      if (isPair) go('orbit', places.indexOf(where), { pose: views[k], force: true })
      else moveTo('orbit')
    })
  if (!isPair) action('实景对照', 'compare', () => moveTo('compare'))
  if (isPair || isOrbit) action('地图位置', 'pin', () => moveTo('map'))
  if (isMap && idx > 0) action('图集', 'album', () => moveTo('album'))
  $('ledgerRight').replaceChildren()
  if (!isOrbit) {
    img.src = pic(key)
    img.alt = row[1] + ' · 校园模型'
    const link = document.createElement('a')
    link.href = pic(key)
    link.download = '滨江校区 · ' + (isMap ? '正射总图' : row[1]) + '.png'
    link.innerHTML = ico('download') + '原图'
    if (isPair) {
      frame.src = 'viewer/frames/' + views[k].name
      frame.alt = 'DJI_0' + views[k].clip + ' 航拍画面'
      setText('hint', 'DJI_0' + views[k].clip + '　' + timestamp(views[k].t))
      if (!scans.includes(k) && blend === 'cloud') blend = 'both'
      visible('cloud', scans.includes(k))
      $('ledgerRight').innerHTML = '<span class="code">拖动竖线对照</span>'
      setBlend(blend)
    } else setText('hint', isMap ? '点选编号 · 滚轮缩放 · 放大后拖动' : '滚轮或双击缩放 · 方向键切换')
    $('ledgerRight').append(link)
  } else {
    $('ledgerRight').innerHTML = '<span>轻量模型</span>'
    requestOrbit(change, opt.pose)
  }
  if (change || leftFlight) rebuildList()
  highlight()
  if (!isOrbit) {
    if (isMap && zoom > 1 && idx !== 0) panToPoint()
    else if (isMap && idx === 0) resetView()
    fit()
  }
  const address = '#' + m + '/' + k
  if (location.hash !== address) {
    activeHash = address
    try {
      history.replaceState(null, '', address)
    } catch {
      location.hash = address
    }
  }
}

function fit() {
  if (mode === 'orbit') return
  ww = area.clientWidth
  wh = area.clientHeight
  const ratio = mode === 'compare' ? 2304 / 1215 : 1.6
  const fill = mode === 'album' && ['hero', 'oblique'].includes(album[idx][0]) && !expanded ? 1.14 : 1
  w = Math.min(ww, wh * ratio * fill)
  h = w / ratio
  photo.style.width = w + 'px'
  photo.style.height = h + 'px'
  apply()
}
let markerSize = ''
function layoutMarkers(width, height) {
  const d = pins[0].offsetWidth
  const key = [Math.round(width), Math.round(height), d].join('-')
  if (markerSize === key || !d) return
  markerSize = key
  const dots = places.slice(1).map((p, i) => {
    const x = ((p[3] - 10) / 553 + 0.5) * width,
      y = (0.5 - (p[4] - 121) / (553 * 0.625)) * height
    return { x, y, left: x, top: y, id: i }
  })
  const gap = d + 3
  for (let n = 0; n < 37; n++) {
    for (const a of dots) {
      for (const b of dots) {
        if (a.id >= b.id) continue
        const x = a.left - b.left,
          y = a.top - b.top
        const r = Math.hypot(x, y) || 0.01
        if (r > gap) continue
        const shift = (gap - r) * 0.501
        const m = Math.abs(x) < 0.19 * gap && Math.abs(y) < 0.9 * gap ? Math.sign(x || 1) * shift * 0.636 : 0
        a.left += (shift * x) / r + m
        b.left -= (shift * x) / r + m
        a.top += (shift * y) / r
        b.top -= (shift * y) / r
      }
      a.left = clamp(a.left, gap * 0.55, width - gap * 0.55)
      a.top = clamp(a.top, gap * 0.55, height - gap * 0.55)
    }
  }
  for (const p of dots) {
    const el = pins[p.id]
    el.style.left = (p.left * 100) / width + '%'
    el.style.top = (p.top * 100) / height + '%'
    el.style.setProperty('--length', Math.hypot(p.y - p.top, p.x - p.left) + 'px')
    el.style.setProperty('--angle', Math.atan2(p.y - p.top, p.x - p.left) + 'rad')
    el.classList.toggle('leader', Math.hypot(p.y - p.top, p.x - p.left) > d * 0.45)
    el.classList.toggle('westtag', p.left / width < 0.18)
  }
}
function bounds() {
  const maxX = Math.max(0, (w * zoom - ww) * 0.5),
    maxY = Math.max(0, (h * zoom - wh) * 0.5)
  dx = clamp(dx, -maxX, maxX)
  dy = clamp(dy, -maxY, maxY)
}
function apply() {
  bounds()
  const left = (ww - w * zoom) * 0.5 + dx,
    top = (wh - h * zoom) * 0.5 + dy
  photo.style.transform = 'translate(-50%,-50%) translate(' + dx + 'px,' + dy + 'px) scale(' + zoom + ')'
  photo.style.setProperty('--inv', 1 / zoom)
  if (mode === 'map') layoutMarkers(w * zoom, h * zoom)
  area.dataset.scale = zoom > 1.003 ? 'zoomed' : 'fit'
  if (mode === 'compare') {
    const l = Math.max(0, left),
      t = Math.max(0, top)
    const sw = Math.min(ww, left + w * zoom) - l,
      sh = Math.min(wh, top + h * zoom) - t
    Object.assign(split.style, { left: l + 'px', top: t + 'px', width: sw + 'px', height: sh + 'px' })
    const k = blend === 'before' ? 100 : blend === 'after' ? 0 : cut
    const rel = clamp((l + (sw * k) / 100 - left) / (w * zoom), 0, 1)
    photo.style.setProperty('--cut', 100 * rel + '%')
    ruler.style.left = k + '%'
    ruler.setAttribute('aria-valuenow', Math.round(k))
    visible(ruler, k !== 0 && k !== 100)
  }
  if (mode !== 'orbit') $('home').innerHTML = '<span>' + Math.round(zoom * 100) + '%</span>'
}
function panToPoint() {
  dx = (-(where[3] - 10) / 553) * w * zoom
  dy = ((where[4] - 121) / (553 * 0.625)) * h * zoom
  apply()
}
function zoomBy(f, px = 0, py = 0) {
  if (mode === 'orbit') {
    orbit?.scale(f > 1 ? 1 : -1)
    return
  }
  const next = clamp(zoom * f, 1, 8),
    s = next / zoom
  dx = px - (px - dx) * s
  dy = py - (py - dy) * s
  zoom = next
  if (zoom <= 1.001) {
    zoom = 1
    dx = dy = 0
  }
  apply()
}
function resetView() {
  if (mode === 'orbit') {
    if (flight) stopTake()
    else orbit?.home()
    return
  }
  zoom = 1
  dx = dy = 0
  if (mode === 'compare') {
    cut = 48
    setBlend('both')
  }
  apply()
}
function setBlend(kind) {
  blend = kind
  const cloud = kind === 'cloud'
  const k = matches[idx][0]
  const src = cloud ? pic('scan-' + k) : 'viewer/frames/' + views[k].name
  if (frame.getAttribute('src') !== src) frame.src = src
  setText('lhs', cloud ? '点云' : '航拍')
  visible('lhs', kind !== 'after')
  visible(document.querySelector('.tags span:last-child'), kind !== 'before')
  for (const id of ['both', 'before', 'after', 'cloud']) pressed(id, id === kind)
  if (kind === 'both' && (cut <= 4 || cut >= 96)) cut = 48
  apply()
}
function slide(x) {
  if (blend !== 'cloud' && blend !== 'both') setBlend('both')
  const rect = split.getBoundingClientRect()
  cut = clamp(((x - rect.left) / Math.max(1, rect.width)) * 100, 0.6, 99.4)
  apply()
}
function toggleFull() {
  expanded = !expanded
  area.classList.toggle('enlarged', expanded)
  document.documentElement.style.overflow = expanded ? 'hidden' : ''
  document.body.style.overflow = expanded ? 'hidden' : ''
  $('full').innerHTML = ico(expanded ? 'restore' : 'full')
  $('full').title = expanded ? '退出放大' : '放大画面'
  $('full').setAttribute('aria-label', $('full').title)
  if (mode === 'orbit') orbit?.resize()
  else fit()
}
const touch = new Map()
let drag = null,
  pinch = null
function finger() {
  const [a, b] = [...touch.values()],
    box = area.getBoundingClientRect()
  return {
    length: Math.hypot(a.x - b.x, a.y - b.y),
    x: (a.x + b.x - ww) * 0.5 - box.left,
    y: (a.y + b.y - wh) * 0.5 - box.top,
  }
}
function interactive(e) {
  return !!e.target.closest('button, a, input, select, .pointui, #fly, .controls, #gl')
}
area.addEventListener('pointerdown', (e) => {
  if (mode === 'orbit' || interactive(e) || e.button !== 0) return
  touch.set(e.pointerId, { x: e.clientX, y: e.clientY })
  area.setPointerCapture(e.pointerId)
  if (touch.size === 2) {
    pinch = finger()
    drag = null
    return
  }
  if (touch.size > 2) return
  const adjust = mode === 'compare' && (e.target.closest('#ruler') || zoom <= 1.001)
  drag = { x: e.clientX, y: e.clientY, dx, dy, adjust, at: performance.now() }
  if (adjust) slide(e.clientX)
  else area.classList.add('panning')
})
area.addEventListener('pointermove', (e) => {
  if (!touch.has(e.pointerId)) return
  touch.set(e.pointerId, { x: e.clientX, y: e.clientY })
  if (pinch && touch.size >= 2) {
    const now = finger()
    zoomBy(now.length / Math.max(2, pinch.length), now.x, now.y)
    pinch = now
    return
  }
  if (!drag) return
  if (drag.adjust) {
    slide(e.clientX)
    return
  }
  dx = drag.dx + e.clientX - drag.x
  dy = drag.dy + e.clientY - drag.y
  apply()
})
function release(e) {
  if (!touch.has(e.pointerId)) return
  touch.delete(e.pointerId)
  if (touch.size < 2) pinch = null
  area.classList.remove('panning')
  if (
    drag &&
    mode === 'album' &&
    zoom === 1 &&
    e.type === 'pointerup' &&
    Math.abs(e.clientX - drag.x) > 55 &&
    Math.abs(e.clientY - drag.y) < 65 &&
    performance.now() - drag.at < 720
  )
    go(mode, idx + (e.clientX < drag.x ? 1 : -1))
  drag = null
}
for (const event of ['pointerup', 'pointercancel', 'lostpointercapture']) area.addEventListener(event, release)
function local(e) {
  const r = area.getBoundingClientRect()
  return [e.clientX - r.left - r.width * 0.5, e.clientY - r.top - r.height * 0.5]
}
area.addEventListener(
  'wheel',
  (e) => {
    if (mode === 'orbit' || interactive(e)) return
    e.preventDefault()
    const m = e.deltaMode === 1 ? 16 : 1
    zoomBy(Math.exp(-clamp(e.deltaY * m, -120, 120) * (e.ctrlKey ? 0.009 : 0.0032)), ...local(e))
  },
  { passive: false },
)
area.addEventListener('dblclick', (e) => {
  if (mode === 'orbit' || interactive(e) || e.target.closest('#ruler')) return
  if (zoom > 1) resetView()
  else zoomBy(2.45, ...local(e))
})
ruler.onkeydown = (e) => {
  const action = ['ArrowLeft', 'ArrowRight', 'Home', 'End']
  if (!action.includes(e.key)) return
  e.preventDefault()
  e.stopPropagation()
  cut = clamp(
    e.key === 'Home'
      ? 1
      : e.key === 'End'
        ? 99
        : cut + (e.key === 'ArrowLeft' ? -1 : 1) * (e.shiftKey ? 10 : 2),
    1,
    99,
  )
  apply()
}
for (const id of ['before', 'both', 'after', 'cloud']) $(id).onclick = () => setBlend(id)
$('minus').onclick = () => zoomBy(0.725)
$('plus').onclick = () => zoomBy(1 / 0.725)
$('home').onclick = resetView
$('full').onclick = toggleFull
function pageStep(dir) {
  if (flight) {
    const loc = ($('take').selectedIndex + 4 + dir) % 4
    startTake(+$('take').options[loc].value, 0, false)
  } else go(mode, idx + dir)
}
$('prev').onclick = () => pageStep(-1)
$('next').onclick = () => pageStep(1)
$('enter').onclick = () => go('orbit', 0)
$('files').onclick = () => $('downloads').showModal()
document.querySelector('.dismiss').onclick = () => $('downloads').close()
$('downloads').addEventListener('click', (e) => {
  const r = e.target.getBoundingClientRect()
  if (
    e.target === $('downloads') &&
    (e.clientX < r.left || e.clientY < r.top || e.clientX > r.right || e.clientY > r.bottom)
  )
    $('downloads').close()
})
$('marks').onclick = () => {
  showMarks = !showMarks
  visible('pins', showMarks)
  pressed('marks', showMarks)
  fit()
}
$('trees').onclick = () => {
  plant = !plant
  pressed('trees', plant)
  orbit?.plants(plant)
}
$('district').onclick = async () => {
  if (!orbit) return
  const button = $('district')
  contextOn = !contextOn
  pressed(button, contextOn)
  button.disabled = true
  try {
    await orbit.district(contextOn)
  } catch {
    contextOn = false
    pressed(button, false)
    orbit.district(false)
    setText('hint', '无法读取街区图层，请检查文件夹是否完整。')
  } finally {
    button.disabled = false
  }
}
$('northUp').onclick = () => orbit?.top()
$('travel').onclick = () => startTake(chosenClip)
$('closeFlight').onclick = stopTake
$('take').onchange = (e) => startTake(+e.target.value)
$('play').onclick = () => orbit?.toggle()
$('time').oninput = (e) => orbit?.scrub(+e.target.value)
for (const b of tabButtons)
  b.onclick = () => {
    const m = b.dataset.mode
    if (m === mode) return
    const shared = ['orbit', 'map'].includes(m) && ['orbit', 'map'].includes(mode)
    go(m, shared ? idx : state[m])
  }
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && !$('downloads').open) {
    if (expanded) toggleFull()
    else resetView()
    return
  }
  if (e.altKey || e.ctrlKey || e.metaKey || $('downloads').open || e.target.closest('select,input')) return
  if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
    e.preventDefault()
    if (flight) orbit?.scrub(+$('time').value + (e.key === 'ArrowLeft' ? -1 : 1))
    else go(mode, idx + (e.key === 'ArrowLeft' ? -1 : 1))
  }
  if (e.key === ' ' && flight && !e.target.closest('button')) {
    e.preventDefault()
    orbit.toggle()
  }
  if (e.key === '+' || e.key === '=') zoomBy(1.25)
  if (e.key === '-') zoomBy(0.8)
  if (e.key === '0') resetView()
  if (e.key === 'f' || e.key === 'F') toggleFull()
  if (['1', '2', '3', '4'].includes(e.key)) tabButtons[+e.key - 1].click()
})
function fromHash() {
  const [m, id] = decodeURI(location.hash.slice(1)).split('/')
  if (names.includes(m))
    go(
      m,
      Math.max(
        0,
        list(m).findIndex((p) => p[0] === id),
      ),
    )
  else go('album')
}
window.addEventListener('hashchange', () => {
  if (activeHash !== location.hash) fromHash()
})
new ResizeObserver(fit).observe(area)
fromHash()
