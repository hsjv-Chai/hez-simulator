import { plaza, pool } from './navigation.js'
import views from './views.json'

const center = { x: 2.4, y: 44 }
const width = 112,
  height = 70
const cyan = '#649fa1'
// Offset only labels, never the geographic anchors. At phone width each
// label has space for a finger without covering the adjacent destination.
const labels = { spring: [26, 30], axis: [0.6, 22], west: [-25, 42.5], wall: [-18, 64.5], gym: [33.5, 50.5] }
function baseMap(canvas, large) {
  const paper = document.createElement('canvas')
  paper.width = canvas.width
  paper.height = canvas.height
  const scale = paper.width / width
  const c = paper.getContext('2d')
  c.fillStyle = '#dae1ca'
  c.fillRect(0, 0, paper.width, paper.height)
  c.translate(paper.width / 2, paper.height / 2)
  c.scale(scale, -scale)
  c.translate(-center.x, -center.y)
  function polygon(coordinates, color, edge = null, line = 0.22) {
    c.beginPath()
    for (const [x, y] of coordinates) c.lineTo(x, y)
    if (color) {
      c.closePath()
      c.fillStyle = color
      c.fill()
    }
    if (edge) {
      c.strokeStyle = edge
      c.lineWidth = line
      c.stroke()
    }
  }
  const rect = (x, y, w, h, col) => {
    c.fillStyle = col
    c.fillRect(x, y, w, h)
  }
  const round = (x, y, r, col) => {
    c.fillStyle = col
    c.beginPath()
    c.arc(x, y, r, 0, 2 * Math.PI)
    c.fill()
  }
  rect(-60, 4, 130, 9, '#c0c3b6')
  for (let x = -50; x < 62; x += 9) rect(x, 7, 5, 0.28, '#eee5d0')
  rect(-58, 12.7, 128, 2, '#e8e5d8')
  rect(-50, 74, 112, 4, '#f2f0df')
  polygon(plaza, '#f9f3df', '#b2b79b', 0.34)
  c.save()
  c.clip()
  for (let x = -130; x < 120; x += 4) {
    polygon(
      [
        [x, 0],
        [x + 85, 85],
      ],
      null,
      '#eae5d3',
      0.09,
    )
    polygon(
      [
        [x, 0],
        [x - 85, 85],
      ],
      null,
      '#eae5d3',
      0.09,
    )
  }
  c.restore()
  rect(-60, 17, 127, 0.8, '#abada1')
  rect(-4, 16, 13, 2.2, '#b99672')
  for (const x of [-18.9, 14.5]) {
    rect(x, 15.5, 9.75, 7.4, '#b9ac98')
    rect(x + 0.55, 16.4, 8.45, 6.3, '#cebeaa')
  }
  rect(42, 27, 19, 39, '#e7e4d4')
  rect(47.3, 28.5, 20, 37.6, '#a78369')
  rect(48, 29.5, 19, 35.6, '#caa58a')
  rect(44.2, 39, 5.2, 16, '#aba29a')
  for (let i = 0; i < 6; i++) rect(41.8 + 0.39 * i, 39, 0.16, 16, '#b7ac9e')
  polygon(
    [
      [-59, 20],
      [-59, 89],
      [-9, 89],
      [-17, 65],
      [-42, 39],
    ],
    '#e4e2d3',
  )
  for (let i = 0; i < 9; i++)
    polygon(
      [
        [-45 - i * 0.45, 36],
        [-20 - i * 0.45, 61],
      ],
      null,
      '#c3b7a6',
      0.2,
    )
  polygon(
    [
      [-60, 46],
      [-59, 93],
      [-17, 86],
      [-32, 68],
    ],
    '#ba9174',
  )
  polygon(
    [
      [-60, 50],
      [-59, 92],
      [-22, 85],
      [-35, 70],
    ],
    '#d4ab8c',
  )
  rect(-29, 80.4, 58, 23, '#c09d81')
  rect(-27, 82.1, 54, 16, '#d8ba9f')
  polygon(
    [
      [-14, 64],
      [-11, 67.2],
      [-5, 70],
      [2, 71],
      [9, 70],
      [16, 67.5],
      [19, 64],
    ],
    cyan,
    '#b7b09e',
    1.3,
  )
  const [x, y, r, t] = pool
  rect(x, y, r - x, t - y, '#b5ab94')
  rect(x + 0.8, y + 0.8, r - x - 1.6, t - y - 1.6, cyan)
  round(3.3, 46.9, 2.3, '#527a77')
  round(3.6, 47.25, 2, '#d7ebe3')
  if (large) {
    c.save()
    c.scale(1, -1)
    c.textAlign = 'center'
    c.font = 'bold 1.64px sans-serif'
    c.fillStyle = '#f4fff2'
    c.fillText('涌泉池', 2.45, -42.15)
    c.fillStyle = '#7a7768'
    c.fillText('南 门', 2.45, -13.2)
    c.fillStyle = '#396458'
    c.fillText('北', -47, -71.6)
    c.restore()
    polygon(
      [
        [-47, 77],
        [-48.2, 73.6],
        [-47, 74.4],
        [-45.8, 73.6],
      ],
      '#396458',
    )
  }
  function tree(x, y, r, i) {
    round(x + 0.3, y - 0.5, r, '#5d805f48')
    round(x, y, r, i % 2 ? '#83a278' : '#8baa81')
    round(x - 0.27 * r, y + 0.19 * r, r * 0.58, i % 2 ? '#95b185' : '#a1be8e')
  }
  for (let x = -65; x < 66; x += 5.5) if (x < -14 || x > 17) tree(x, 18.3, 2.22, Math.floor(x))
  for (let i = 0; i < 25; i++) tree((i - 12) * 1.75 + 2, 71.18 - 0.026 * (i - 12) ** 2 * 1.75 ** 2, 1.47, i)
  for (const [x, y, r] of [
    [-17, 25, 4.7],
    [21.2, 25.7, 4.6],
    [20.8, 65, 3.25],
    [-16, 64.6, 3.24],
  ]) {
    for (let i = 0; i < 8; i++)
      tree(x + Math.sin(0.79 * i) * r * 0.62, y + Math.cos(0.79 * i) * r * 0.62, r * 0.48, i)
    tree(x, y, r * 0.78, 1)
  }
  for (const x of [-47, -41, -36, -29, 31, 38, 45]) {
    tree(x, 23.4, 2.9, x)
    tree(x * 0.86, 72, 3.37, x)
  }
  for (const v of [34, 59]) for (let j = -1; j < 2; j++) tree(43, v + j * 2.34, 1.96, j)
  for (const v of views) {
    if (large) {
      polygon([[v.x, v.y], labels[v.id]], null, '#526c5a', 0.32)
      round(v.x, v.y, 1.43, '#fcfaf2')
      round(v.x, v.y, 1.07, '#b55132')
    } else {
      round(v.x, v.y, 2.55, '#ffffef')
      round(v.x, v.y, 1.85, '#bc653d')
    }
  }
  return paper
}

export function setupMap(choose, go) {
  const mini = document.querySelector('#mini')
  const big = document.querySelector('#large')
  const dialog = document.querySelector('#atlas')
  const maps = new Map([
    [mini, baseMap(mini, false)],
    [big, baseMap(big, true)],
  ])
  const pins = views.map((v, i) => {
    const button = document.createElement('button')
    button.textContent = v.name
    const [x, y] = labels[v.id]
    button.style.left = ((x - center.x) / width + 0.5) * 100 + '%'
    button.style.top = (0.5 - (y - center.y) / height) * 100 + '%'
    button.onclick = () => {
      dialog.close()
      choose(i)
    }
    document.querySelector('#plan').append(button)
    return button
  })
  big.addEventListener('click', (e) => {
    const b = big.getBoundingClientRect()
    const x = center.x + width * ((e.clientX - b.left) / b.width - 0.5),
      y = center.y - height * ((e.clientY - b.top) / b.height - 0.5)
    const matched = views.findIndex((v) => Math.hypot(v.x - x, v.y - y) < Math.max(1.6, (11 * width) / b.width))
    if (matched >= 0) {
      dialog.close()
      choose(matched)
      return
    }
    if (go({ x, y }, true)) dialog.close()
    else document.querySelector('#mapHint').textContent = '这里暂未开放，请选择广场上的浅色铺装。'
  })
  return function draw(p, route, index) {
    for (const [canvas, paper] of maps) {
      const large = canvas === big
      if (large && !dialog.open) continue
      const scale = paper.width / width
      const c = canvas.getContext('2d')
      c.drawImage(paper, 0, 0)
      c.save()
      c.translate(paper.width / 2, paper.height / 2)
      c.scale(scale, scale)
      c.translate(p.x - center.x, center.y - p.y)
      if (route.length > 0) {
        c.beginPath()
        c.moveTo(0, 0)
        route.forEach((q) => c.lineTo(q.x - p.x, p.y - q.y))
        c.lineWidth = large ? 0.55 : 1.25
        c.strokeStyle = '#bb4f2e'
        c.setLineDash([1.12, 0.87])
        c.stroke()
        c.setLineDash([])
      }
      c.rotate((p.yaw * Math.PI) / 180)
      const len = large ? 12 : 21
      const grad = c.createLinearGradient(0, 0, 0, -len)
      grad.addColorStop(0, '#106359aa')
      grad.addColorStop(1, '#11615800')
      c.beginPath()
      c.moveTo(0, 0)
      c.arc(0, 0, len, -2.26, -0.88)
      c.closePath()
      c.fillStyle = grad
      c.fill()
      c.scale(large ? 0.49 : 1, large ? 0.49 : 1)
      c.beginPath()
      c.moveTo(0, -7.6)
      c.lineTo(5.6, 5)
      c.lineTo(0, 3)
      c.lineTo(-5.6, 5)
      c.closePath()
      c.fillStyle = '#123d37'
      c.fill()
      c.strokeStyle = '#fff'
      c.lineWidth = 1.45
      c.lineJoin = 'round'
      c.stroke()
      c.restore()
    }
    if (dialog.open) pins.forEach((pin, i) => pin.setAttribute('aria-current', String(index === i)))
  }
}
