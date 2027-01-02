import { featured, nearby, byId, closest, outsideViews, locationName } from './stations.js'
import { internationalFloor } from './levels.js'
export const $ = (id) => document.getElementById(id)
const icon = (id) => '<svg aria-hidden="true"><use href="#i-' + id + '"/></svg>'
export function thumb(v) {
  return THUMBS[v.id]
}
let timer
export function toast(message, ms = 1900) {
  clearTimeout(timer)
  $('toast').textContent = message
  $('toast').classList.toggle('show', !!message)
  timer = setTimeout(() => $('toast').classList.remove('show'), ms)
}
export function failure(message) {
  document.body.setAttribute('aria-busy', 'true')
  $('loading').hidden = false
  $('loading').classList.remove('done')
  document.querySelector('.spinner').hidden = true
  $('loadText').textContent = message
  $('retry').hidden = false
}
export function hud(state, actions, compact) {
  const body = document.body,
    canvas = $('tour')
  const all = document.createElement('button')
  all.className = 'spot all'
  all.id = 'all'
  all.title = '校园导览 (M)'
  all.innerHTML = icon('pin') + '<span>全部地点</span>'
  all.onclick = actions.directory
  $('views').append(all)
  const spots = featured.map((v, i) => {
    const b = document.createElement('button')
    b.className = 'spot'
    b.title = v.name + ' (' + (i + 1) + ')'
    b.dataset.view = v.id
    const pic = thumb(v)
    b.innerHTML =
      (pic ? '<img alt="" draggable="false" src="' + pic + '">' : '') + '<span>' + v.name + '</span>'
    b.onclick = () => actions.choose(v)
    $('views').append(b)
    return b
  })
  let lastDoor, helpTimer
  function updateLocation() {
    const { p } = state
    const current = state.current >= 0 ? byId[p.id] : null
    const title = state.air
      ? '全校俯瞰'
      : p.tripod && Math.hypot(p.x - p.tripod.x, p.y - p.tripod.y) < 0.2
        ? p.tripod.name
        : p.house === 'international' && !current
          ? internationalFloor(state.grid.level, p)
          : state.grid.level === 'stone'
            ? '方塔石梯'
            : state.grid.level?.startsWith('flight')
              ? '仲云楼东梯'
              : current || p.house
                ? locationName(byId[p.id])
                : closest(p, outsideViews).zone
    if ($('location').textContent !== title) $('location').textContent = title
    const to = state.air || state.loading ? null : nearby(p)
    if (lastDoor === to) return
    lastDoor = to
    $('door').hidden = !to
    if (to) {
      $('door').innerHTML = icon('walk') + (p.house ? '回到室外' : '进入' + locationName(to))
      $('door').onclick = () => actions.choose(to)
    }
  }
  function update() {
    const { air, loading, current, p } = state
    body.dataset.mode = loading ? 'loading' : air ? 'air' : 'walk'
    body.dataset.view = p.id
    body.dataset.room = p.house ? p.id : ''
    $('walk').setAttribute('aria-pressed', String(!air))
    $('air').setAttribute('aria-pressed', String(air))
    spots.forEach((b, i) => b.setAttribute('aria-current', String(!air && current === featured[i].i)))
    updateLocation()
    actions.redraw()
  }
  function hint() {
    const items = state.air
      ? [
          [icon('hand'), '拖动环绕'],
          [icon('pin'), '点击空地落地'],
        ]
      : [
          [compact ? icon('walk') : '<kbd>WASD</kbd>', compact ? '摇杆行走' : '移动'],
          [icon('hand'), '拖动环视'],
          ...(compact ? [] : [[icon('arrow'), '点击地面前往']]),
        ]
    $('hint').innerHTML = items.map((p) => p.join('')).join('<i></i>')
    $('hint').classList.remove('gone')
    clearTimeout(helpTimer)
    helpTimer = setTimeout(() => $('hint').classList.add('gone'), 6000)
  }
  const pref = 'campus.quality'
  const query = new URLSearchParams(location.search)
  try {
    state.hd = localStorage.getItem(pref) !== 'standard'
  } catch {}
  if (query.has('hd')) state.hd = query.get('hd') !== '0'
  state.finishes = query.get('materials') !== '0'
  // Compare the exact same camera and resolution. The existing G preference
  // remains independent, including when moving between buildings.
  const finish = $('finish')
  let lastFinish
  function showFinish(status, moving) {
    const mode = moving && status === 'pending' ? 'waiting' : status
    if (lastFinish === mode) return
    lastFinish = mode
    body.dataset.finish = mode
    finish.hidden = mode === 'off'
    finish.disabled = mode !== 'enhanced' && mode !== 'original'
    finish.setAttribute('aria-pressed', String(mode === 'enhanced'))
    finish.textContent = {
      off: '增强材质',
      original: '原版材质',
      enhanced: '增强材质',
      waiting: '停下后加载',
      limited: '自动简化中',
      pending: '材质加载中',
      unavailable: '原版材质',
    }[mode]
    if (mode === 'unavailable') finish.title = '增强材质暂不可用，已保留原版'
    else if (finish.disabled) finish.title = finish.textContent
    else finish.title = mode === 'enhanced' ? '保持高清，切回原版材质 (B)' : '保持高清，查看增强材质 (B)'
  }
  finish.onclick = () => {
    state.finishes = !state.finishes
    actions.redraw()
  }
  function quality() {
    $('qualityName').textContent = state.hd ? '高清' : '标准'
    $('quality').setAttribute('aria-pressed', String(state.hd))
    $('quality').title = state.hd ? '自适应高清 · 切换到标准画质 (G)' : '标准画质 · 切换到自适应高清 (G)'
    body.dataset.quality = state.hd ? 'hd' : 'standard'
    actions.redraw()
  }
  quality()
  $('quality').onclick = () => {
    state.hd = !state.hd
    quality()
    try {
      localStorage.setItem(pref, body.dataset.quality)
    } catch {}
  }
  function hide() {
    const hidden = body.classList.toggle('clean')
    $('restore').hidden = !hidden
    $('performance').hidden = hidden || !state.meter
    canvas.focus({ preventScroll: true })
  }
  function meter() {
    state.meter = !state.meter
    $('meter').checked = state.meter
    $('performance').hidden = !state.meter || body.classList.contains('clean')
    actions.redraw()
  }
  $('in').onclick = () => actions.zoom(-7)
  $('out').onclick = () => actions.zoom(7)
  $('help').onclick = actions.help
  $('map').onclick = actions.directory
  $('restore').onclick = hide
  $('meter').onchange = meter
  $('air').onclick = actions.air
  $('walk').onclick = actions.resume
  $('reset').onclick = () => actions.choose(byId.spring)
  $('retry').onclick = () => location.reload()
  $('full').hidden = !document.fullscreenEnabled
  $('full').onclick = async () => {
    try {
      if (document.fullscreenElement) await document.exitFullscreen()
      else await document.documentElement.requestFullscreen()
    } catch {
      toast('浏览器未允许全屏')
    }
  }
  document.addEventListener('fullscreenchange', () => {
    const full = !!document.fullscreenElement
    $('full').innerHTML = icon(full ? 'shrink' : 'expand')
    $('full').title = full ? '退出全屏' : '进入全屏'
    $('full').setAttribute('aria-label', $('full').title)
  })
  $('photo').onclick = () => {
    if (!state.ready || state.loading) return
    actions.capture()
    canvas.toBlob((blob) => {
      if (!blob) return toast('未能保存画面')
      const url = URL.createObjectURL(blob),
        a = document.createElement('a')
      a.href = url
      a.download = '杭州二中 · ' + $('location').textContent + '.png'
      a.click()
      setTimeout(() => URL.revokeObjectURL(url), 5000)
      toast('已生成无界面的 PNG 照片')
    }, 'image/png')
  }
  for (const dialog of document.querySelectorAll('dialog')) {
    dialog.addEventListener('click', (e) => {
      if (e.target !== dialog) return
      const r = dialog.getBoundingClientRect()
      if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) dialog.close()
    })
    dialog.addEventListener('close', () => {
      actions.redraw()
      canvas.focus({ preventScroll: true })
    })
  }
  return {
    update,
    showFinish,
    updateLocation,
    hint,
    shortcut(key) {
      if (key === 'hide') hide()
      else if (key === 'meter') meter()
      else if (key === 'escape') {
        if (body.classList.contains('clean')) hide()
        else actions.escape()
      } else $(key)?.click()
    },
  }
}
