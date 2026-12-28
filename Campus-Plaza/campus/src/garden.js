import * as T from 'three'
import { garden, decodeTree } from '../../src/foliage.js'
import { reflectionLayer } from '../../src/reflections.js'
import { groundcover } from './groundcover.js'
import { crownTemplate, sprays, setDetail, leafRelief } from './canopy.js'

// Draw three orthographic silhouettes of each *actual* instanced tree at
// startup. All distant trees share this one GPU atlas.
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
      for (const build of list) {
        const tree = build()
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

// The two rows on the entrance walls were measured including the portion
// inside the masonry. Keep the tops and fit the shoots above the soil.
function plantBounds(plant) {
  if (plant[0] !== 'hedge') return plant
  const [kind, x, y, z, w, h, depth, red] = plant
  const soil = 2.139
  const height = y + h / 2 - soil
  return [kind, x, soil + height / 2, z, w, height, depth, red]
}

export function landscape(renderer, trees, plants, materials, compact) {
  materials.uniforms.leafRelief.value = leafRelief()
  const range = materials.uniforms.leafRange.value
  range.set(compact ? 7.5 : 10, compact ? 14 : 18)
  const shrubs = { bush: sprays('bush'), hedge: sprays('hedge'), flower: sprays('flower') }
  // Batch trunks as before. The original octagons only describe where the
  // new twigs grow. They never enter the scene, even in the reflection pass.
  const trunks = Object.fromEntries(Object.entries(trees).map(([k, [wood]]) => [k, [wood]]))
  const group = garden(
    trunks,
    plants.filter((p) => p[0] !== 'bed').map(plantBounds),
    { leaf: materials.shoot, branch: materials.branch },
    shrubs,
  )
  const woods = [],
    templates = new Map(),
    understory = []
  for (const mesh of group.children) {
    const { foliage, sprig } = mesh.userData
    if (!trees[foliage]) {
      if (sprig) {
        mesh.userData.levels = shrubs[foliage]
        // Allow for the wider blades in the distant level.
        mesh.boundingSphere.radius += 0.62
      } else if (foliage !== 'flower') mesh.layers.set(reflectionLayer)
      understory.push(mesh)
      continue
    }
    mesh.material = materials.trunk
    woods.push(mesh)
    if (!templates.has(foliage)) {
      templates.set(foliage, [
        () => new T.Mesh(mesh.geometry, materials.trunk),
        crownTemplate(foliage, decodeTree(trees[foliage][1]), materials.crown),
      ])
    }
  }
  const indices = new Map([...templates.keys()].map((s, i) => [s, i * 3]))
  const beds = groundcover(
    plants.filter((p) => p[0] === 'bed'),
    materials.herb,
    compact,
  )
  materials.uniforms.bedShade.value = beds.shade.texture
  materials.uniforms.bedRect.value = beds.shade.rect
  group.add(...beds.meshes)
  const count = woods.reduce((n, wood) => n + wood.count, 0)
  const shape = cross()
  const cols = new T.InstancedBufferAttribute(new Float32Array(count), 1)
  shape.setAttribute('column', cols)
  const far = new T.InstancedMesh(shape, silhouettes(renderer, templates, materials), count)
  far.frustumCulled = false
  far.matrixAutoUpdate = false
  group.add(far)
  const pieces = woods.map((wood) => {
    const { foliage, batch } = wood.userData
    const make = templates.get(foliage)[1]
    const sphere = wood.boundingSphere.clone()
    const crowns = batch.map((_, i) => {
      const mesh = make()
      wood.getMatrixAt(i, mesh.matrix)
      mesh.matrixAutoUpdate = false
      mesh.userData.center = new T.Vector3(0, 5.5, 0).applyMatrix4(mesh.matrix)
      sphere.union(mesh.boundingSphere.clone().applyMatrix4(mesh.matrix))
      group.add(mesh)
      return mesh
    })
    return {
      nodes: [wood, ...crowns],
      crowns,
      count: wood.count,
      column: indices.get(foliage),
      sphere,
      detailed: null,
      reflected: null,
    }
  })
  // Distant trees use the same atlas for direct views and reflections.
  const reflected = new T.InstancedMesh(shape.clone(), far.material, count)
  const mirrorCols = reflected.geometry.getAttribute('column')
  reflected.frustumCulled = false
  reflected.layers.set(reflectionLayer)
  reflected.matrixAutoUpdate = false
  group.add(reflected)
  const matrix = new T.Matrix4()
  const dense = []
  // The moving lake reflection is only 576 x 320. Keep the same trees,
  // stems and placement, drawing every third blade for this pass.
  function mirrorDetail(reflecting) {
    for (const mesh of dense) mesh.geometry = mesh.userData.levels[reflecting ? 1 : 0]
  }
  const last = new T.Vector3(0, -999, 0)
  function update(p) {
    materials.uniforms.leafEye.value.copy(p)
    if (last.distanceToSquared(p) < 0.64) return false
    last.copy(p)
    beds.update(p)
    dense.length = 0
    let changed = false
    let mirrorChanged = false
    for (const b of pieces) {
      const cutoff = (compact ? 18 : 25) + (b.detailed ? 5 : 0)
      const d = b.sphere.distanceToPoint(p)
      const near = d < cutoff,
        mirror = d < (b.reflected ? 10 : 7)
      if (near)
        for (const crown of b.crowns) {
          if (setDetail(crown, crown.userData.center.distanceTo(p), range) && mirror) mirrorChanged = true
          if (mirror && crown.geometry === crown.userData.levels[0]) dense.push(crown)
        }
      if (near === b.detailed && mirror === b.reflected) continue
      changed = true
      if (b.reflected !== mirror) mirrorChanged = true
      b.detailed = near
      b.reflected = mirror
      for (const node of b.nodes) {
        node.visible = near
        if (mirror) node.layers.enable(reflectionLayer)
        else node.layers.disable(reflectionLayer)
      }
    }
    if (changed) {
      let at = 0,
        other = 0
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
      const { foliage } = mesh.userData
      mesh.visible = d < (foliage === 'flower' ? 26 : 80)
      if (mesh.visible && mesh.userData.levels) setDetail(mesh, d, range, true)
    }
    return mirrorChanged
  }
  return { group, update, mirrorDetail }
}
