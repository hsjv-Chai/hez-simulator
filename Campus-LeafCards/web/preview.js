import * as T from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { assemble, decompress, rendererForCampus, sky } from './assets.js'

const get = (id) => document.getElementById(id)
const { views, styles, counts } = window.GROVE
const mark = (button, on) => button.setAttribute('aria-pressed', String(on))
const pressed = (el) => el.getAttribute('aria-pressed') === 'true'
const label = (n) => n.toLocaleString('en-US')
const range = get('slider')
function reveal() {
  get('split').style.setProperty('--reveal', range.value + '%')
  const width = get('split').clientWidth
  get('leftLabel').hidden = (range.value * width) / 100 < 106
  get('rightLabel').hidden = ((100 - range.value) * width) / 100 < 120
  range.setAttribute(
    'aria-valuetext',
    '原版 ' + Math.round(range.value) + '%，叶簇优化版 ' + (100 - Math.round(range.value)) + '%',
  )
}
range.oninput = reveal
range.ondblclick = () => {
  range.value = 50
  reveal()
}
new ResizeObserver(reveal).observe(get('split'))

function options(parent, items, callback) {
  const buttons = items.map(({ title, after }, i) => {
    const btn = document.createElement('button')
    if (after) {
      const img = new Image()
      img.alt = ''
      img.src = after
      btn.appendChild(img)
    }
    const text = document.createElement('span')
    text.textContent = title
    btn.appendChild(text)
    mark(btn, i === 0)
    btn.onclick = () => {
      buttons.forEach((b) => mark(b, b === btn))
      callback(i)
    }
    parent.appendChild(btn)
    return btn
  })
  buttons[0].click()
}
options(get('places'), views, (i) => {
  const shot = views[i]
  get('place').textContent = shot.title
  get('after').src = shot.after
  get('before').src = shot.before
  get('after').alt = shot.title + ' · 叶簇优化版'
  get('before').alt = shot.title + ' · 原网页沙盘'
})
document.addEventListener('keydown', (event) => {
  if (get('licenses').open || event.target.matches('input') || !['ArrowLeft', 'ArrowRight'].includes(event.key))
    return
  const items = Array.from(get(pressed(get('pair')) ? 'places' : 'types').children)
  const i = items.findIndex(pressed)
  const next = items[(i + items.length + (event.key === 'ArrowLeft' ? -1 : 1)) % items.length]
  next.click()
  if (items.includes(event.target)) next.focus()
})
get('credit').onclick = () => get('licenses').showModal()
get('pair').onclick = () => mode(false)
get('kit').onclick = () => mode(true)
const styleList = [
  ...Object.entries(styles).map(([key, data]) => ({ key, ...data, title: data.name.split(' · ')[1] })),
  { title: '并排观察' },
]
let style = styleList[0],
  loading = false,
  mounted
function mode(trees) {
  mark(get('pair'), !trees)
  mark(get('kit'), trees)
  get('photos').hidden = trees
  get('trees').hidden = !trees
  if (!trees || loading) return
  loading = true
  mount()
    .then((update) => {
      mounted = update
      mounted(true)
      get('hint').hidden = true
      get('trees').dataset.ready = 'true'
    })
    .catch(() => {
      get('settings').hidden = true
      get('hint').textContent = '这里需要 WebGL 2。可切回同机位对照，或在 Blender 中打开「五种乔木.glb」。'
    })
}
options(get('types'), styleList, (i) => {
  style = styleList[i]
  get('specimen').textContent = style.name ? style.title : '五种乔木'
  get('stats').textContent = style.name
    ? '校内 ' +
      counts[style.key] +
      ' 株　·　' +
      style.cards +
      ' 张叶簇面片　·　单株 ' +
      label(style.triangles) +
      ' 个三角面'
    : '按原始模板比例排列，未叠加逐株缩放与色差'
  mounted?.(true)
})

async function mount() {
  const renderer = rendererForCampus()
  const host = get('mount')
  const canvas = renderer.domElement
  canvas.setAttribute('aria-label', '拖动旋转树木，滚轮或双指缩放')
  host.appendChild(canvas)
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = T.PCFSoftShadowMap
  renderer.shadowMap.autoUpdate = false
  const scene = new T.Scene()
  const camera = new T.PerspectiveCamera(32, 1, 0.1, 900)
  scene.background = new T.Color(0xeff2ec)
  scene.fog = new T.Fog(0xeff2ec, 45, 100)
  scene.environment = sky()
  scene.environmentIntensity = 0.49
  const hemi = new T.HemisphereLight(0xf4f8ff, 0xf2e6ce, 1.16)
  const sun = new T.DirectionalLight(0xffefdc, 2.75)
  sun.castShadow = true
  sun.shadow.mapSize.set(2048, 2048)
  sun.shadow.normalBias = 0.026
  sun.shadow.bias = -0.00008
  sun.target.position.set(0, 4, 0)
  const floor = new T.Mesh(
    new T.PlaneGeometry(800, 800),
    new T.MeshStandardMaterial({ color: 0xe4e4d9, roughness: 1 }),
  )
  floor.rotation.x = -Math.PI / 2
  floor.receiveShadow = true
  scene.add(floor, hemi, sun, sun.target)
  const kit = await decompress(window.KIT)
  delete window.KIT
  const [group] = await assemble(kit, scene)
  const items = group.children.map((mesh) => {
    const matrix = new T.Matrix4()
    mesh.getMatrixAt(0, matrix)
    const leaf = !!mesh.material.userData.leafCard
    const wire = new T.MeshBasicMaterial({ color: leaf ? 0x36765b : 0x604433, wireframe: true })
    return { mesh, leaf, matrix, material: mesh.material, wire }
  })
  if (items.length !== 10 || items.filter((i) => i.leaf).length !== 5) throw Error('Missing meshes')
  const orbit = new OrbitControls(camera, canvas)
  orbit.maxPolarAngle = Math.PI * 0.492
  orbit.minDistance = 2.6
  orbit.enablePan = false
  orbit.rotateSpeed = 0.73
  const identity = new T.Matrix4()
  let queued = false
  function draw() {
    if (queued || get('trees').hidden) return
    queued = true
    requestAnimationFrame(() => {
      queued = false
      const d = orbit.getDistance()
      scene.fog.near = d + (style.name ? 8 : 34)
      scene.fog.far = scene.fog.near + (style.name ? 40 : 90)
      renderer.render(scene, camera)
    })
  }
  orbit.addEventListener('change', draw)
  const azimuth = get('azimuth')
  function light() {
    const a = T.MathUtils.degToRad(Number(azimuth.value))
    sun.position.set(49 * Math.sin(a), 64, 49 * Math.cos(a))
    renderer.shadowMap.needsUpdate = true
    draw()
  }
  function resize() {
    if (!host.clientWidth || !host.clientHeight) return
    const { clientWidth: w, clientHeight: h } = host
    const ratio = Math.min(2, devicePixelRatio, Math.sqrt(3400000 / w / h))
    renderer.setSize(Math.floor(w * ratio), Math.floor(h * ratio), false)
    camera.aspect = w / h
    camera.updateProjectionMatrix()
    frame()
  }
  function frame() {
    const one = !!style.name
    const half = one ? 15 : 38
    const c = sun.shadow.camera
    Object.assign(c, { left: -half, right: half, bottom: -half, top: half, near: 10, far: 166 })
    c.updateProjectionMatrix()
    const margin = host.clientWidth < 740 ? 1.28 : 1.2
    const d =
      (Math.max(11.6, (one ? 11.4 : 54.2) / camera.aspect) * margin * 0.5) /
      Math.tan(T.MathUtils.degToRad(camera.fov * 0.5))
    orbit.maxDistance = d * 1.85
    orbit.target.set(0, host.clientWidth < 740 ? 5.86 : 5.2, 0)
    camera.position.set(0, orbit.target.y + d * 0.13, d)
    orbit.update()
    light()
  }
  function configure(reset = false) {
    for (const { mesh, matrix, leaf, material, wire } of items) {
      mesh.visible = (!style.name || mesh.name === style.name) && !(leaf && pressed(get('bare')))
      mesh.material = pressed(get('wire')) ? wire : material
      mesh.castShadow = !pressed(get('wire'))
      mesh.setMatrixAt(0, style.name ? identity : matrix)
      mesh.instanceMatrix.needsUpdate = true
      mesh.computeBoundingSphere()
    }
    if (reset) resize()
    else light()
  }
  azimuth.oninput = light
  for (const key of ['bare', 'wire']) {
    const button = get(key)
    button.onclick = () => {
      mark(button, !pressed(button))
      configure()
    }
  }
  get('reset').onclick = () => {
    for (const key of ['bare', 'wire']) mark(get(key), false)
    azimuth.value = -42
    configure(true)
  }
  new ResizeObserver(resize).observe(host)
  canvas.addEventListener('webglcontextrestored', light)
  return configure
}
