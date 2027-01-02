import { outsideViews, insideViews, views, locationName } from './stations.js'
import { studyViewer } from './studies.js'

const $ = (id) => document.getElementById(id)
const arrow = (ctx, x, y, r, yaw) => {
  ctx.save()
  ctx.translate(x, y)
  ctx.rotate((yaw * Math.PI) / 180)
  ctx.scale(r, r)
  ctx.beginPath()
  ctx.moveTo(0, 0)
  ctx.arc(0, 0, 4.8, -2.1, -1.05)
  ctx.closePath()
  const gradient = ctx.createRadialGradient(0, 0, 0.3, 0, 0, 4.8)
  gradient.addColorStop(0, '#14605499')
  gradient.addColorStop(1, '#14605400')
  ctx.fillStyle = gradient
  ctx.fill()
  ctx.beginPath()
  ctx.moveTo(0, -1.07)
  ctx.lineTo(-0.77, 0.85)
  ctx.lineTo(0, 0.5)
  ctx.lineTo(0.77, 0.85)
  ctx.closePath()
  ctx.strokeStyle = '#fff'
  ctx.lineWidth = 0.24
  ctx.lineJoin = 'round'
  ctx.stroke()
  ctx.fillStyle = '#c44e2a'
  ctx.fill()
  ctx.restore()
}
function localPlan(g) {
  const canvas = document.createElement('canvas')
  canvas.width = g.w
  canvas.height = g.h
  const ctx = canvas.getContext('2d')
  const pixels = ctx.createImageData(g.w, g.h)
  const view = new Uint32Array(pixels.data.buffer)
  for (let y = 0; y < g.h; y++)
    for (let x = 0; x < g.w; x++) {
      view[(g.h - y - 1) * g.w + x] = g.data[y * g.w + x] ? 0xffd3ebf8 : 0xff889e89
    }
  ctx.putImageData(pixels, 0, 0)
  return canvas
}
function fit(g) {
  return { x: g.x - 0.5 * g.step, y: g.y + (g.h - 0.5) * g.step, w: g.w * g.step, h: g.h * g.step }
}
function routeLine(ctx, p, route, x, y, width) {
  if (!route.length) return
  ctx.beginPath()
  ctx.moveTo(x(p), y(p))
  for (const q of route) ctx.lineTo(x(q), y(q))
  ctx.lineWidth = width + 4
  ctx.strokeStyle = '#fff9e9'
  ctx.lineJoin = 'round'
  ctx.stroke()
  ctx.lineWidth = width
  ctx.strokeStyle = '#a9472f'
  ctx.stroke()
}

// Separate labels by their measured size. Sharing the displacement keeps
// two nearby destinations close to the right building even on a narrow map.
function arrange(labels, width, height, size) {
  const gap = size + 3
  const pad = size * 0.5 + 1
  for (const p of labels) {
    p.left = p.u * width
    p.top = p.v * height
  }
  for (let n = 0; n < 32; n++) {
    let stable = true
    for (let i = 0; i < labels.length; i++) {
      const a = labels[i]
      for (let j = 0; j < i; j++) {
        const b = labels[j]
        // A third marker can push two labels past each other. Swap their
        // offsets only if that shortens the total squared leader length.
        if ((a.u - b.u) * width * (a.left - b.left) + (a.v - b.v) * height * (a.top - b.top) < 0) {
          ;[a.left, b.left] = [b.left, a.left]
          ;[a.top, b.top] = [b.top, a.top]
          stable = false
        }
        const dx = a.left - b.left,
          dy = a.top - b.top
        const d = Math.hypot(dx, dy)
        if (d >= gap - 0.1) continue
        stable = false
        const amount = (gap - d) * 0.5
        const x = d ? (dx * amount) / d : amount,
          y = d ? (dy * amount) / d : 0
        a.left += x
        a.top += y
        b.left -= x
        b.top -= y
      }
    }
    for (const p of labels) {
      const x = Math.min(width - pad, Math.max(pad, p.left))
      const y = Math.min(height - pad, Math.max(pad, p.top))
      if (p.left !== x || p.top !== y) stable = false
      p.left = x
      p.top = y
    }
    if (stable) break
  }
  for (const p of labels) {
    p.link = Math.hypot(p.left - p.u * width, p.top - p.v * height) > size * 0.5
    p.left /= width
    p.top /= height
    p.marker.style.left = p.left * 100 + '%'
    p.marker.style.top = p.top * 100 + '%'
  }
}
export function setupMap(yard, state, choose, locate, thumb, requestDraw) {
  const mini = $('mini'),
    map = $('large'),
    plan = $('plan')
  const atlas = $('atlas'),
    list = $('places')
  const study = studyViewer(state, requestDraw)
  atlas.addEventListener('close', study.hide)
  const image = new Image()
  image.onload = () => {
    requestDraw()
    render()
  }
  image.src = ASSETS + 'plan.webp'
  const full = fit(yard)
  const labels = []
  function layout() {
    if (!atlas.open || !labels.length || !plan.clientWidth) return
    arrange(labels, plan.clientWidth, plan.clientHeight, labels[0].marker.offsetWidth)
    render()
  }
  new ResizeObserver(layout).observe(plan)
  let indoors = false,
    local,
    currentGrid
  function render() {
    const p = state.p
    const grid = state.grid
    const inside = p.house && grid !== yard
    const range = state.air ? 530 : inside ? Math.min(32, Math.max(13, grid.w * grid.step * 0.45)) : 123
    const w = mini.width,
      scale = w / range
    const ctx = mini.getContext('2d')
    ctx.fillStyle = inside ? '#899e88' : '#d7d6bd'
    ctx.fillRect(0, 0, w, w)
    const x = (q) => w * 0.5 + (q.x - p.x) * scale,
      y = (q) => w * 0.5 - (q.y - p.y) * scale
    const field = inside ? fit(grid) : full
    if (inside && currentGrid !== grid) {
      local = localPlan(grid)
      currentGrid = grid
    }
    if (inside || image.naturalWidth)
      ctx.drawImage(inside ? local : image, x(field), y(field), field.w * scale, field.h * scale)
    routeLine(ctx, p, state.route, x, y, 7)
    if (!inside && !state.air) {
      for (const v of outsideViews) {
        if (Math.hypot(v.x - p.x, v.y - p.y) < 4) continue
        ctx.fillStyle = '#204b41'
        ctx.strokeStyle = '#fff'
        ctx.lineWidth = 3
        ctx.beginPath()
        ctx.arc(x(v), y(v), 9, 0, Math.PI * 2)
        ctx.fill()
        ctx.stroke()
      }
    }
    arrow(ctx, w * 0.5, w * 0.5, 31, p.yaw)
    if (!atlas.open) return
    const big = map.getContext('2d')
    big.clearRect(0, 0, map.width, map.height)
    if (image.naturalWidth) big.drawImage(image, 0, 0, map.width, map.height)
    const u = (q) => ((q.x - full.x) * map.width) / full.w,
      v = (q) => ((full.y - q.y) * map.height) / full.h
    if (!inside) routeLine(big, p, state.route, u, v, 6)
    for (const label of labels) {
      if (!label.link) continue
      big.beginPath()
      big.moveTo(label.left * map.width, label.top * map.height)
      big.lineTo(label.u * map.width, label.v * map.height)
      big.lineCap = 'round'
      big.lineWidth = 12
      big.strokeStyle = '#fffdf2'
      big.stroke()
      big.lineWidth = 5
      big.strokeStyle = '#204b41'
      big.stroke()
    }
    arrow(big, u(p), v(p), 23, p.yaw)
  }
  function hint() {
    $('mapHint').textContent = indoors
      ? '选择室内地点。报告厅和音乐实践室为推定布局。'
      : $('route').checked
        ? '点击室外机位或空地开始步行，按 Esc 停止。'
        : '选择机位，或点击校园空地直接到达。'
  }
  function visit(view) {
    if (!indoors && $('route').checked) {
      if (!locate(view, true)) return
    } else choose(view)
    atlas.close()
  }
  function show(rooms, local = null) {
    indoors = rooms
    $('yardTab').setAttribute('aria-pressed', String(!rooms && !local))
    $('roomTab').setAttribute('aria-pressed', String(rooms))
    $('studyTab').setAttribute('aria-pressed', String(!!local))
    plan.hidden = $('mapFoot').hidden = !!local
    if (!local) study.hide()
    $('routeOption').hidden = rooms || !!state.p.house || state.air
    if ($('routeOption').hidden) $('route').checked = false
    hint()
    list.replaceChildren()
    plan.querySelectorAll('button').forEach((b) => b.remove())
    const spots = local ? STUDIES : rooms ? insideViews : outsideViews
    labels.length = 0
    for (let i = 0; i < spots.length; i++) {
      const v = spots[i],
        current = local ? local.id === v.id : v.i === state.current && !state.air
      const item = document.createElement('button')
      item.className = 'place'
      item.dataset[local ? 'study' : 'view'] = v.id
      item.setAttribute('aria-current', String(current))
      const pic = document.createElement('img')
      pic.alt = ''
      pic.loading = 'lazy'
      const url = local ? v.thumb && v.url + '.webp' : thumb(v)
      if (url) pic.src = url
      else pic.hidden = true
      const name = document.createElement('strong'),
        zone = document.createElement('small')
      name.textContent = v.name
      zone.textContent = (v.inferred ? '推定布局' : v.zone) + ' · ' + String(i + 1).padStart(2, '0')
      const text = document.createElement('span')
      text.append(name, zone)
      item.append(pic, text)
      list.append(item)
      if (local) {
        item.onclick = () => {
          list.querySelector('[aria-current="true"]')?.setAttribute('aria-current', 'false')
          item.setAttribute('aria-current', 'true')
          study.show(v)
        }
        continue
      }
      item.onclick = () => visit(v)

      const marker = document.createElement('button')
      labels.push({ marker, u: (v.x - full.x) / full.w, v: (full.y - v.y) / full.h })
      marker.title = locationName(v)
      marker.setAttribute('aria-label', locationName(v))
      marker.textContent = i + 1
      marker.setAttribute('aria-current', String(current))
      marker.onclick = item.onclick
      for (const [a, b] of [
        [item, marker],
        [marker, item],
      ]) {
        a.onmouseenter = a.onfocus = () => {
          b.classList.add('over')
          if (a === marker && list.clientHeight < list.scrollHeight) item.scrollIntoView({ block: 'nearest' })
        }
        a.onmouseleave = a.onblur = () => b.classList.remove('over')
      }
      plan.append(marker)
    }
    if (local) study.show(local)
    const current = list.querySelector('[aria-current="true"]')
    list.scrollTop = current
      ? current.offsetTop - list.offsetTop - (list.clientHeight - current.offsetHeight) / 2
      : 0
    if (!local) layout()
  }
  $('yardTab').onclick = () => show(false)
  $('roomTab').onclick = () => show(true)
  $('studyTab').onclick = () => show(false, STUDIES[0])
  $('route').onchange = hint
  map.onclick = (e) => {
    if (indoors) return
    const box = map.getBoundingClientRect()
    const target = {
      x: full.x + (full.w * (e.clientX - box.left)) / box.width,
      y: full.y - (full.h * (e.clientY - box.top)) / box.height,
    }
    if (locate(target, $('route').checked)) atlas.close()
    else $('mapHint').textContent = '这处没有可站立的地面，请选择附近道路或机位。'
  }
  return {
    render,
    open(local) {
      atlas.showModal()
      if (local) show(false, local)
      else show(!!views[state.current]?.house || !!state.p.house)
    },
  }
}
