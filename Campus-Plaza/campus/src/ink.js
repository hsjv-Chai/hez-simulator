import * as T from 'three'

// The source has 287 thin overlays on real walls, windows and rails.
// Keep the source UVs and the blank border inside every individual patch.
function sheet(kind, points, texture) {
  const geometry = new T.BufferGeometry()
  const buffer = new T.InterleavedBuffer(new Float32Array(points), 5)
  geometry.setAttribute('position', new T.InterleavedBufferAttribute(buffer, 3, 0))
  geometry.setAttribute('uv', new T.InterleavedBufferAttribute(buffer, 2, 3))
  const edges = [],
    faces = []
  for (let i = 0; i < buffer.count; i += 4) {
    edges.push(0, 0, 1, 0, 1, 1, 0, 1)
    faces.push(i, i + 1, i + 2, i, i + 2, i + 3)
  }
  geometry.setAttribute('edge', new T.Float32BufferAttribute(edges, 2))
  geometry.setIndex(faces)
  const material = new T.ShaderMaterial({
    uniforms: {
      pigment: { value: texture },
      density: { value: { panel: 1.067, window: 1.038, rail: 0.871 }[kind] || 1 },
    },
    transparent: true,
    depthWrite: false,
    polygonOffset: true,
    polygonOffsetFactor: -1,
    polygonOffsetUnits: -1,
    vertexShader: `
      attribute vec2 edge;
      varying vec2 coords, border;
      void main(){
        coords=uv;
        border=edge;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader: `
      uniform sampler2D pigment;
      uniform float density;
      varying vec2 coords, border;
      void main(){
        vec2 margin=sin(3.14159265*border);
        vec4 c=texture2D(pigment,coords);
        c.a*=density*clamp(min(margin.x,margin.y)*32.,0.,1.);
        gl_FragColor=vec4(c.rgb,min(c.a,1.));
        #include <colorspace_fragment>
      }`,
  })
  const mesh = new T.Mesh(geometry, material)
  mesh.renderOrder = kind === 'accent' ? 3 : 2
  mesh.name = 'ink-' + kind
  return mesh
}

export function towerInk(scene, redraw, aniso) {
  const group = new T.Group()
  group.visible = false
  scene.add(group)
  const loader = new T.TextureLoader()
  const layers = new Set()
  let controller,
    atlas,
    pending = 0,
    failed = 0
  // Each surface has a single set of quads. The full image replaces the
  // small one in the same shader, including when they decode out of order.
  function apply(kind, texture, signal, small = false) {
    if (signal.aborted) return texture.dispose()
    const mesh = group.getObjectByName('ink-' + kind)
    if (small && mesh) return texture.dispose()
    texture.wrapS = texture.wrapT = T.RepeatWrapping
    texture.colorSpace = T.SRGBColorSpace
    texture.anisotropy = Math.min(4, aniso)
    if (mesh) {
      const uniform = mesh.material.uniforms.pigment
      uniform.value.dispose()
      uniform.value = texture
    } else group.add(sheet(kind, atlas[kind].points, texture))
    redraw()
  }
  async function load(kind, signal) {
    pending++
    layers.add(kind)
    try {
      const path = kind === 'atlas' ? 'ink.json' : 'ink-' + kind + '.webp'
      const response = await fetch(INK + path, { signal })
      if (!response.ok) throw Error(path)
      if (kind === 'atlas') {
        const data = await response.json()
        if (!signal.aborted) atlas = data
        return
      }
      const url = URL.createObjectURL(await response.blob())
      try {
        apply(kind, await loader.loadAsync(url), signal)
      } finally {
        URL.revokeObjectURL(url)
      }
    } catch {
      // Markings are optional. The walk and all physical surfaces remain usable.
      if (!signal.aborted) failed++
    } finally {
      if (!signal.aborted) pending--
    }
  }
  function activate(house, retained) {
    group.visible = house === 'tower'
    if (group.visible || retained === 'tower' || !controller) return
    controller.abort()
    controller = atlas = null
    layers.clear()
    pending = failed = 0
    for (const mesh of group.children) {
      mesh.geometry.dispose()
      mesh.material.uniforms.pigment.value.dispose()
      mesh.material.dispose()
    }
    group.clear()
  }
  let waiting = 0
  function update(eye) {
    waiting = 0
    if (!group.visible || navigator.connection?.saveData) return
    controller ??= new AbortController()
    // At the lounge only the window and lower rail are visible.
    const visible = !atlas ? ['atlas'] : eye < 15.1 ? ['window', 'rail'] : Object.keys(atlas)
    for (const key of visible) {
      if (layers.has(key)) continue
      const { signal } = controller
      const entry = atlas?.[key]
      if (entry?.small) {
        loader.load('data:image/webp;base64,' + entry.small, (t) => apply(key, t, signal, true))
        entry.small = null
      }
      if (pending < 2) load(key, signal)
      else waiting++
    }
  }
  function status(totals) {
    if (group.visible) {
      totals.pending += pending
      totals.waiting += waiting
      totals.failed += failed
    }
    return totals
  }
  return { activate, update, status }
}
