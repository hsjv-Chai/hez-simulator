import * as T from 'three'
import { garden } from '../../src/foliage.js'
import { reflectionLayer } from '../../src/reflections.js'
import { groundcover } from './groundcover.js'

// Draw three orthographic silhouettes of each *actual* instanced tree at
// startup. Far stands and the peripheral avenue share this one GPU atlas.
// No panorama or additional tree download is needed for an aerial view.
function silhouettes(renderer, templates, materials) {
  const n = templates.size * 3
  const side = Math.min(224, Math.floor(renderer.capabilities.maxTextureSize / n))
  const target = new T.WebGLRenderTarget(side * n, side, {
    generateMipmaps: true,
    minFilter: T.LinearMipmapLinearFilter,
  })
  const scene = new T.Scene()
  const camera = new T.OrthographicCamera(0, n * 12, 11.5, -0.5, 0.2, 60)
  camera.position.z = 24
  let col = 0
  for (const list of templates.values()) {
    for (let pose = 0; pose < 3; pose++) {
      for (const item of list) {
        const tree = new T.Mesh(item.geometry, item.material)
        if (pose === 1) tree.rotation.y = Math.PI / 2
        if (pose === 2) {
          tree.rotation.x = Math.PI / 2
          tree.position.y = 5.5
        }
        tree.position.x = (col + 0.5) * 12
        scene.add(tree)
      }
      col++
    }
  }
  const bg = renderer.getClearColor(new T.Color())
  const alpha = renderer.getClearAlpha()
  renderer.setRenderTarget(target)
  renderer.setClearColor(0, 0)
  renderer.render(scene, camera)
  renderer.setRenderTarget(null)
  renderer.setClearColor(bg, alpha)

  const material = new T.ShaderMaterial({
    side: T.DoubleSide,
    uniforms: { atlas: { value: target.texture }, reflection: materials.uniforms.reflection },
    vertexShader: `
      attribute float column;
      varying vec2 st;
      varying vec3 at;
      void main(){
        at=(instanceMatrix*vec4(position,1.)).xyz;
        st=vec2((uv.x+column)/${n}.0,uv.y);
        gl_Position=projectionMatrix*viewMatrix*vec4(at,1.);
      }`,
    fragmentShader: `
      uniform sampler2D atlas;
      uniform float reflection;
      varying vec2 st;
      varying vec3 at;
      void main(){
        if(reflection>0. && at.y<reflection)discard;
        vec4 c=texture2D(atlas,st);
        if(c.a<.38)discard;
        float haze=smoothstep(56.,330.,length(cameraPosition-at))*mix(.46,.043,smoothstep(18.,125.,cameraPosition.y));
        vec3 rgb=mix(c.rgb/max(.55,c.a),vec3(.72,.809,.885),haze);
        if(cameraPosition.y>50.) {
          vec2 edge=max(abs(at.xz-vec2(15.,-130.))-vec2(241.,111.),vec2(0.));
          rgb=mix(rgb,vec3(.77,.831,.835),smoothstep(0.,100.,length(edge)));
        }
        gl_FragColor=vec4(rgb,1.);
        #include <colorspace_fragment>
      }`,
  })
  return material
}

function cross() {
  const position = [],
    uv = [],
    ids = []
  for (let i = 0; i < 3; i++) {
    for (const [a, b] of [
      [0, 0],
      [1, 0],
      [0, 1],
      [1, 1],
    ]) {
      const u = a * 12 - 6,
        v = b * 12 - 0.5
      if (i === 0) position.push(u, v, 0)
      if (i === 1) position.push(0, v, u)
      if (i === 2) position.push(u, 6.1, 6 - 12 * b)
      uv.push(i + 0.002 + 0.996 * a, b)
    }
    const j = i * 4
    ids.push(j, j + 1, j + 2, j + 1, j + 3, j + 2)
  }
  return new T.BufferGeometry()
    .setIndex(ids)
    .setAttribute('position', new T.Float32BufferAttribute(position, 3))
    .setAttribute('uv', new T.Float32BufferAttribute(uv, 2))
}

export function landscape(renderer, trees, plants, materials, compact) {
  const group = garden(
    trees,
    plants.filter((p) => p[0] !== 'avenue' && p[0] !== 'bed'),
    materials,
  )
  const batches = new Map(),
    templates = new Map(),
    understory = []
  for (const mesh of group.children) {
    const { foliage, sprig, batch } = mesh.userData
    if (!trees[foliage]) {
      understory.push(mesh)
      if (!sprig && foliage !== 'flower') mesh.layers.enable(reflectionLayer)
      continue
    }
    if (!sprig) mesh.material = materials.trunk
    if (!batches.has(batch)) batches.set(batch, [])
    const list = batches.get(batch)
    list.push(mesh)
    mesh.layers.enable(reflectionLayer)
    if (!templates.has(foliage)) templates.set(foliage, list)
  }
  const indices = new Map([...templates.keys()].map((s, i) => [s, i * 3]))
  const avenue = plants.filter((p) => p[0] === 'avenue')
  const beds = groundcover(
    plants.filter((p) => p[0] === 'bed'),
    materials.herb,
    compact,
  )
  materials.uniforms.bedShade.value = beds.shade.texture
  materials.uniforms.bedRect.value = beds.shade.rect
  group.add(...beds.meshes)
  const count = avenue.length + [...batches.keys()].reduce((n, p) => n + p.length, 0)
  const shape = cross()
  const cols = new T.InstancedBufferAttribute(new Float32Array(count), 1)
  shape.setAttribute('column', cols)
  const far = new T.InstancedMesh(shape, silhouettes(renderer, templates, materials), count)
  far.frustumCulled = false
  far.matrixAutoUpdate = false
  group.add(far)
  const obj = new T.Object3D()
  let fixed = 0
  for (const [, x, y, z, height] of avenue) {
    obj.position.set(x, y, z)
    obj.rotation.y = Math.sin(x * 34 + z) * 3
    obj.scale.setScalar(height / 11.06)
    obj.updateMatrix()
    cols.setX(fixed, indices.get('street'))
    far.setMatrixAt(fixed++, obj.matrix)
  }
  const pieces = [...batches].map(([batch, nodes]) => ({
    nodes,
    count: batch.length,
    column: indices.get(batch[0][0]),
    sphere: nodes[1].boundingSphere,
    detailed: null,
    reflected: null,
  }))
  // Render a separate low-cost tree set into the water. Nearby canopies
  // retain their real cards in both views. The two passes share an atlas.
  const reflected = new T.InstancedMesh(shape.clone(), far.material, count)
  const mirrorCols = reflected.geometry.getAttribute('column')
  reflected.instanceMatrix.copy(far.instanceMatrix)
  reflected.frustumCulled = false
  reflected.layers.set(reflectionLayer)
  reflected.matrixAutoUpdate = false
  group.add(reflected)
  const matrix = new T.Matrix4()
  let last = new T.Vector3(0, -999, 0)
  function update(p) {
    if (last.distanceToSquared(p) < 0.64) return false
    last.copy(p)
    beds.update(p)
    let changed = false
    for (const b of pieces) {
      const cutoff = (compact ? 26 : 38) + (b.detailed ? 6 : 0)
      const d = b.sphere.distanceToPoint(p)
      const near = d < cutoff,
        mirror = d < (b.reflected ? 15 : 11)
      if (near === b.detailed && mirror === b.reflected) continue
      changed = true
      b.detailed = near
      b.reflected = mirror
      for (const node of b.nodes) {
        node.visible = near
        if (mirror) node.layers.enable(reflectionLayer)
        else node.layers.disable(reflectionLayer)
      }
    }
    if (changed) {
      let at = fixed,
        other = fixed
      for (const b of pieces) {
        if (b.reflected) continue
        for (let i = 0; i < b.count; i++) {
          b.nodes[0].getMatrixAt(i, matrix)
          if (!b.detailed) {
            cols.setX(at, b.column)
            far.setMatrixAt(at++, matrix)
          }
          mirrorCols.setX(other, b.column)
          reflected.setMatrixAt(other++, matrix)
        }
      }
      far.count = at
      far.instanceMatrix.needsUpdate = cols.needsUpdate = true
      reflected.count = other
      reflected.instanceMatrix.needsUpdate = mirrorCols.needsUpdate = true
    }
    for (const mesh of understory) {
      const d = mesh.boundingSphere.distanceToPoint(p)
      const { foliage, sprig } = mesh.userData
      mesh.visible = d < (foliage === 'flower' ? 26 : sprig ? 44 : 80)
    }
    return changed
  }
  return { group, update }
}
