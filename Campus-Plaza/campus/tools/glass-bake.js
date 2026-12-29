// Build-only. Capture the actual visitor scene; no indoor models, guide
// overlays, source Blender meshes or downloaded photography enter the map.
import * as T from 'three'
import { createWorld } from '../src/world.js'
import {
  sites,
  columns,
  rows,
  tileWidth as w,
  tileHeight as h,
  inset,
  latitude,
  detailScale,
  groupSize,
  detailNames,
} from '../src/glass.js'

window.bakeGlass = async () => {
  const renderer = new T.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' })
  const width = w * detailScale,
    height = h * detailScale
  renderer.setSize(width, height, false)
  const world = await createWorld(renderer, () => {}, false)
  const atlas = document.createElement('canvas')
  atlas.width = columns * w
  atlas.height = rows * h
  const ctx = atlas.getContext('2d', { alpha: false })
  ctx.imageSmoothingQuality = 'high'
  const strip = document.createElement('canvas')
  strip.width = width
  strip.height = height * groupSize
  const detail = strip.getContext('2d', { alpha: false })
  const result = {}
  const cube = new T.WebGLCubeRenderTarget(512)
  const eyes = new T.CubeCamera(0.18, 720, cube)
  eyes.coordinateSystem = renderer.coordinateSystem
  eyes.updateCoordinateSystem()
  // Detach the six cameras: the visitor's culling uses eye.position.
  const faces = eyes.children.map((c) => c.clone())
  const quad = new T.Mesh(
    new T.PlaneGeometry(2, 2),
    new T.ShaderMaterial({
      uniforms: { capture: { value: cube.texture }, pad: { value: inset }, latitude: { value: latitude } },
      vertexShader: `
      varying vec2 st;
      void main() { st=uv; gl_Position=vec4(position.xy,0.,1.); }`,
      fragmentShader: `
      varying vec2 st;
      uniform samplerCube capture;
      uniform float pad, latitude;
      void main(){
        // Extend both sides of the longitude seam through the padding.
        vec2 a=(st-.5)/(1.-2.*pad)*vec2(6.283185307,2.);
        float t=clamp(a.y,-1.,1.);
        float b=1.570796327*t*latitude/(1.-(1.-latitude)*abs(t));
        vec3 ray=vec3(sin(a.x)*cos(b),sin(b),-cos(a.x)*cos(b));
        gl_FragColor=textureCube(capture,ray);
        #include <colorspace_fragment>
      }`,
    }),
  )
  quad.frustumCulled = false
  const screen = new T.Camera()
  for (const [id, [x, y, eye]] of sites.entries()) {
    const p = { x, y, yaw: 0 }
    for (const c of faces) c.position.set(x, eye, -y)
    world.stream(p, false, false, false, faces[0])
    const start = performance.now()
    while (world.status().pending || world.status().waiting) {
      if (performance.now() - start > 30000) throw Error('Timed out at site ' + id)
      await new Promise(requestAnimationFrame)
    }
    if (world.status().failed) throw Error('Failed tile at site ' + id)
    for (const [side, c] of faces.entries()) {
      renderer.setRenderTarget(cube, side)
      // Use the flat water fallback rather than recursively updating mirrors.
      world.draw(c, 0, false, false, true)
    }
    renderer.setRenderTarget(null)
    renderer.render(quad, screen)
    ctx.drawImage(renderer.domElement, (id % columns) * w, (rows - 1 - Math.floor(id / columns)) * h, w, h)
    detail.drawImage(renderer.domElement, 0, (groupSize - 1 - (id % groupSize)) * height)
    if ((id + 1) % groupSize === 0)
      result[detailNames[Math.floor(id / groupSize)]] = strip.toDataURL('image/webp', 0.85)
    if ((id + 1) % columns === 0) console.log('glass', id + 1, '/', sites.length)
  }
  if (renderer.getContext().isContextLost()) throw Error('Glass bake lost its context')
  result['glass.webp'] = atlas.toDataURL('image/webp', 0.82)
  return result
}
