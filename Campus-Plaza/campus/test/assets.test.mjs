// Check the actual generated visitor assets, including the quantized water
// heights used by the reflection cameras, without needing Blender.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { readFileSync, readdirSync, statSync } from 'node:fs'
import { brotliDecompressSync } from 'node:zlib'
import { fileURLToPath } from 'node:url'
import { MeshoptDecoder } from 'meshoptimizer'
import { DoubleSide, Raycaster, Vector3 } from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import studies from '../assets/studies.json' with { type: 'json' }
import chunks from '../assets/chunks.json' with { type: 'json' }
import { insideViews, views } from '../src/stations.js'
import { bundles, walkFile } from '../src/levels.js'
import { columns, rows, tileWidth, tileHeight, detailScale, detailNames, groupSize } from '../src/glass.js'
import { poolLevel, wallLevel } from '../../src/reflections.js'
const dist = fileURLToPath(new URL('../dist/', import.meta.url))
const content = readFileSync(dist + 'index.html', 'utf8')
const root = dist + content.match(/href="\.\/(plaza-[a-f0-9]{12}\/)cover.webp"/)[1]
const dirs = readdirSync(dist)
  .filter((d) => d.startsWith('plaza-'))
  .map((d) => dist + d + '/')
function webp(file, width, height) {
  const bytes = readFileSync(file)
  assert.equal(bytes.toString('ascii', 8, 12), 'WEBP', file)
  assert.equal(bytes.readUInt32LE(4) + 8, bytes.length)
  const start = bytes.indexOf('VP8 ')
  assert.ok(start >= 12, file)
  if (width) assert.equal(bytes.readUInt16LE(start + 14) & 0x3fff, width, file)
  if (height) assert.equal(bytes.readUInt16LE(start + 16) & 0x3fff, height, file)
  return bytes.length
}

test('all 70 walking stations have a real-time thumbnail outside the startup group', () => {
  const files = dirs.flatMap((dir) => readdirSync(dir).map((name) => dir + name))
  assert.doesNotMatch(content, /id="pan"|全景|8K/)
  assert.ok(!files.some((file) => file.endsWith('/pano')))
  const thumbs = files.filter((f) => f.includes('/thumb-'))
  assert.equal(thumbs.length, views.length)
  for (const { id } of views) {
    const matches = thumbs.filter((f) => f.endsWith('/thumb-' + id + '.webp'))
    assert.equal(matches.length, 1, id)
    assert.ok(!matches[0].startsWith(root))
    webp(matches[0], 248, 155)
  }
  webp(root + 'cover.webp', 960, 600)
  webp(root + 'light.webp', 3072, 2048)
  webp(root + 'probe.webp', 1536, 768)
  webp(root + 'field.webp', 2048, 1024)
  webp(root + 'silver.webp', 1536, 768)
  webp(dirs.find((d) => readdirSync(d).includes('field-hd.webp')) + 'field-hd.webp', 4096, 2048)
})

test('the tower keeps all 287 original overlays and six alpha maps outside the startup group', () => {
  const folder = dirs.find((dir) => readdirSync(dir).includes('ink.json'))
  assert.ok(folder && folder !== root)
  const sheets = JSON.parse(readFileSync(folder + 'ink.json'))
  assert.deepEqual(Object.keys(sheets).sort(), ['accent', 'floor', 'panel', 'rail', 'tile', 'window'])
  let count = 0
  assert.ok(statSync(folder + 'ink.json.br').size < 100000)
  for (const [id, { points, small }] of Object.entries(sheets)) {
    const first = Buffer.from(small, 'base64')
    assert.equal(first.toString('ascii', 8, 16), 'WEBPVP8X', id)
    assert.ok(first[20] & 0x10, id)
    assert.equal(first.readUIntLE(24, 3) + 1, 160, id)
    assert.ok(points.length && points.length % 20 === 0 && points.every(Number.isFinite), id)
    count += points.length / 20
    const file = folder + 'ink-' + id + '.webp'
    const bytes = readFileSync(file)
    assert.equal(bytes.toString('ascii', 12, 16), 'VP8X', id)
    assert.ok(bytes[20] & 0x10, id + ' lost its alpha channel')
    assert.ok(webp(file) < 1000000, id)
  }
  assert.equal(count, 287)
})

test('each indoor floor and stair has a lossless contact map aligned to its grid', () => {
  const levels = new Set([...insideViews.map((v) => v.id), ...Object.values(bundles).flat()])
  for (const id of levels) {
    const file = walkFile(id)
    const data = JSON.parse(readFileSync(root + 'walk-' + file + '.json'))
    const { w, h } = file === id ? data : data[id]
    const bytes = readFileSync(root + 'contact-' + id + '.webp')
    assert.equal(bytes.toString('ascii', 8, 16), 'WEBPVP8L', id)
    assert.equal(bytes.readUInt32LE(4) + 8, bytes.length, id)
    assert.equal(bytes[20], 0x2f, id)
    const dimensions = bytes.readUInt32LE(21)
    assert.equal((dimensions & 0x3fff) + 1, w, id)
    assert.equal(((dimensions >> 14) & 0x3fff) + 1, h, id)
  }
})

test('model studies are independent from the campus grid and carry their authored views', async () => {
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
  assert.equal(studies.length, 18)
  let shots = 0
  for (const { id, cameras, details } of studies) {
    const name = 'study-' + id
    assert.ok(!views.some((v) => v.id === id))
    assert.ok(!chunks[name])
    const folders = dirs.filter((dir) => readdirSync(dir).includes(name + '.glb'))
    assert.equal(folders.length, 1, id)
    const file = folders[0] + name
    assert.notEqual(folders[0], root)
    webp(file + '.webp', 231, 147)
    const packed = readFileSync(file + '.glb.br')
    assert.ok(packed.length < 1200000, id)
    const bytes = brotliDecompressSync(packed)
    assert.ok(bytes.equals(readFileSync(file + '.glb')))
    const { scene } = await loader.parseAsync(
      bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.length),
      '',
    )
    assert.deepEqual(scene.children[0].userData.cameras, cameras)
    assert.deepEqual(scene.children[0].userData.details, details)
    for (const { file: part, bounds, faces } of details) {
      assert.ok(part.startsWith('detail-study-' + id + '-'))
      assert.ok(bounds.length === 6 && bounds.every(Number.isFinite))
      assert.ok(faces > 0 && faces <= 48000)
      const bin = folders[0] + part + '.glb'
      const encoded = readFileSync(bin + '.br')
      assert.ok(encoded.length < 1200000, bin)
      assert.ok(brotliDecompressSync(encoded).equals(readFileSync(bin)), bin)
    }
    assert.ok(scene.children.every((part) => part.name.endsWith(name)))
    assert.ok(scene.children.some((part) => part.name === 'masonry-' + name))
    for (const [title, ...pose] of cameras) {
      assert.ok(title && pose.length === 9 && pose.every(Number.isFinite))
      assert.ok(pose[5] > 0 && pose[5] < Math.PI && pose[6] > 0 && pose[7] > 0)
    }
    shots += cameras.length
  }
  assert.equal(shots, 333)
})

test('bark and grass use the optional HD directory and fit within 420 KB together', () => {
  const optional = dirs.find((d) => readdirSync(d).includes('field-hd.webp'))
  assert.ok(optional && optional !== root)
  const bark = webp(optional + 'bark-hd.webp', 1024, 1024)
  const grass = webp(optional + 'grass-hd.webp', 768, 768)
  assert.ok(bark + grass < 420000, bark + grass)
  assert.doesNotMatch(content, /(?:grass|bark)-hd\.webp/)
})

test('optional desktop and touch finish maps carry the contact mask within their transfer budgets', () => {
  const dir = dirs.find((p) => readdirSync(p).includes('finish.webp'))
  assert.ok(dir && dir !== root)
  assert.doesNotMatch(content, /finish(?:-lite)?\.webp/)
  for (const [name, width, budget] of [
    ['finish', 2048, 800000],
    ['finish-lite', 1280, 300000],
  ]) {
    const file = dir + name + '.webp'
    assert.ok(webp(file, width, width / 2) < budget)
    const data = readFileSync(file)
    assert.equal(data.toString('ascii', 12, 16), 'VP8X')
    assert.ok(data[20] & 0x10)
  }
})

test('the glass atlas and two nearest HD strips fit below 1 MB outside the initial transfer', () => {
  const dir = dirs.find((p) => readdirSync(p).includes('glass.webp'))
  assert.ok(dir && dir !== root)
  assert.doesNotMatch(content, /glass(?:-\d+-hd)?\.webp/)
  const overview = webp(dir + 'glass.webp', tileWidth * columns, tileHeight * rows)
  const sizes = detailNames.map((name) =>
    webp(dir + name, tileWidth * detailScale, tileHeight * detailScale * groupSize),
  )
  sizes.sort((a, b) => b - a)
  assert.ok(overview + sizes[0] + sizes[1] < 1_000_000)
})

test('the initial transfer stays below 2.4 MB, with an isolated, immutable resource directory', () => {
  const app = content.match(/src="(tour-[a-f0-9]{12}\.js)"/)[1]
  const bytes = (file) => statSync(file).size
  const files = [
    'cover.webp',
    'sky.webp',
    'grain.webp',
    'light.webp',
    'brick.webp',
    'probe.webp',
    'core.glb.br',
    'trees.json.br',
    'plants.json.br',
    'walk-yard.json.br',
  ]
  const total = files.reduce(
    (n, k) => n + bytes(root + k),
    bytes(dist + app + '.br') + bytes(dist + 'index.html.br'),
  )
  assert.ok(total < 2400000, total)
  assert.ok(!readdirSync(root).includes('leaves.webp'))
  assert.doesNotMatch(content, /leaves\.webp/)
  assert.equal(brotliDecompressSync(readFileSync(dist + 'index.html.br')).toString(), content)
  assert.doesNotMatch(content, /__(?:STYLE|ASSETS|BUNDLE)__|src="https?:|href="https?:/)
  assert.match(content, /全校漫游/)
  for (const path of readdirSync(dist, { recursive: true })) {
    assert.doesNotMatch(path, /swim|aquatic/)
    assert.doesNotMatch(path, /\.(?:blend\d?|npz|png|jpg|py|cpp|ts|dylib|zip|map)$/i)
  }
  console.log('core visitor transfer', total, 'bytes')
})

test('the concert hall garden wall and all seven clerestory windows are present before streaming', async () => {
  // Use the visitor's core alone. Loading the room or detail tiles here
  // could hide an opening that is visible from the garden.
  const bytes = readFileSync(root + 'core.glb')
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
  const { scene } = await loader.parseAsync(
    bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.length),
    '',
  )
  scene.updateMatrixWorld(true)
  // Check all opaque shell meshes, even if a future export batches the
  // brickwork differently or adds a second surface across a window.
  const walls = [],
    panes = []
  scene.traverse((node) => {
    if (!node.isMesh) return
    if (node.name.startsWith('outer-')) walls.push(node)
    if (node.name === 'pane-concert') panes.push(node)
    node.material.side = DoubleSide
  })
  // Local axes of room_zhenhua.py in the assembled east/up/south model.
  // The arc is 24–27 m from the stage. Stop before reaching the side walls.
  const inward = new Vector3(-0.68456, 0, -0.728956).normalize()
  const along = new Vector3(-inward.z, 0, inward.x)
  const start = new Vector3(-119.2184, 0, -139.37727).addScaledVector(inward, -30)
  const ray = new Raycaster(start.clone(), inward, 2.8, 6)
  function hit(meshes, offset, height) {
    ray.ray.origin.copy(start).addScaledVector(along, offset).setY(height)
    return meshes.some((mesh) => ray.intersectObject(mesh, false).length > 0)
  }
  // The revised glazing occupies 7.90–8.95 m above the survey datum.
  for (const height of [3.2, 5, 7.1, 7.75, 9.15]) {
    for (let x = -16; x <= 16; x += 0.25) assert.ok(hit(walls, x, height), `gap at ${x}, ${height}`)
  }
  // The lower north-east return steps back below the landing. The
  // original door and stone foot must be visible in the recess.
  assert.ok(walls.some((w) => w.name === 'outer-dado'))
  const recess = walls.filter((w) => w.name === 'outer-recess')
  for (const h of [0.6, 0.72, 1.7, 2]) {
    // The planted bed rises to .706 m just before the stair.
    const end = h < 0.706 ? 11.75 : 12.25
    for (let x = -16; x <= end; x += 0.25) assert.ok(hit(walls, x, h), `plinth at ${x}, ${h}`)
    ray.far = 8
    for (let x = 12.5; x <= 16; x += 0.25) assert.ok(hit(recess, x, h), `stair return at ${x}, ${h}`)
    ray.far = 6
  }
  for (const center of [-10.47, -6.96, -3.47, 0, 3.47, 6.96, 10.47]) {
    // Aim between the aluminium mullions. An opaque patch would also
    // close the opening, but would block the window from inside.
    const x = center + 0.35
    assert.ok(hit(panes, x, 8.4) && !hit(walls, x, 8.4), `window at ${center}`)
  }
})

test('packed trunk rims coincide through every bend and keep the original lime paint', () => {
  const trees = JSON.parse(readFileSync(root + 'trees.json'))
  const plaza = JSON.parse(readFileSync(new URL('../../assets/trees.json', import.meta.url)))
  const painted = ['wide', 'street', 'garden']
  assert.deepEqual(Object.keys(trees).sort(), [...painted, 'spire'].sort())
  // In this revision the shore willows are their own instanced meshes.
  assert.ok(chunks['leaves-willows'])
  for (const kind of Object.keys(trees)) {
    if (painted.includes(kind)) assert.deepEqual(trees[kind], plaza[kind], kind)
    const vertices = Buffer.from(trees[kind][0][0], 'base64')
    const sides = kind === 'street' ? 7 : 10
    // Each 16-byte vertex starts with XYZ and its normal. Separate color
    // records are needed at the paint line but the rim must be identical.
    const vertex = (ring, j) => (ring * sides + j) * 16
    for (let j = 0; j < sides; j++) {
      for (let ring = 0; ring < 8; ring += 2) {
        const a = vertex(ring, j)
        const b = vertex(ring + 1, j)
        const delta = (i) => vertices.readInt16LE(b + i) - vertices.readInt16LE(a + i)
        assert.ok(delta(2) > Math.hypot(delta(0), delta(4)), kind + ' folds back at ' + ring)
        assert.equal(vertices[a + 9] >= 128, ring < 4 && painted.includes(kind), kind)
        if (ring === 6) continue
        const c = vertex(ring + 2, j)
        assert.deepEqual(vertices.subarray(b, b + 9), vertices.subarray(c, c + 9), kind + ' rim ' + ring)
      }
    }
  }
})

test('Meshopt streams decode, indices stay in bounds and water heights match the cameras', async () => {
  await MeshoptDecoder.ready
  const water = new Map([
    ['mirror-pool', poolLevel],
    ['mirror-wall', wallLevel],
    ['mirror-lake', 0.0803],
  ])
  // Drapes must keep the original folds, be a single double-sided skin
  // and travel with their room even if the outside street tile is evicted.
  const drapes = new Map([
    ['room-concert', 11881],
    ['room-arena', 37026],
    ['room-teaching', 16632],
  ])
  let arcades = 0
  let faces = 0,
    instances = 0
  for (const [name, [expected, br]] of Object.entries(chunks)) {
    const path = root + name + '.glb'
    const bytes = readFileSync(path)
    const encoded = readFileSync(path + '.br')
    assert.ok(encoded.length < br * 1.06 + 200)
    assert.ok(encoded.length < (name === 'core' ? 1300000 : 1000000), name)
    assert.ok(brotliDecompressSync(encoded).equals(bytes))
    assert.equal(bytes.toString('ascii', 0, 4), 'glTF')
    assert.equal(bytes.readUInt32LE(4), 2)
    assert.equal(bytes.readUInt32LE(8), bytes.length)
    const n = bytes.readUInt32LE(12)
    const doc = JSON.parse(bytes.toString('utf8', 20, 20 + n))
    assert.ok(!doc.buffers.some((b) => b.uri))
    if (name === 'detail-international-play') {
      assert.ok(doc.nodes.every((node) => node.extras.fixed))
      assert.equal(
        doc.nodes.reduce((sum, node) => sum + node.extras.matrices.length, 0),
        6266,
      )
    }
    if (name === 'core') {
      for (const part of ['outer-lawn', 'outer-planters']) {
        assert.equal(doc.nodes.filter((node) => node.name === part).length, 1, part)
      }
    }
    const buffer = bytes.subarray(28 + n)
    const decode = (id) => {
      const attr = doc.accessors[id]
      const { count, byteOffset, byteLength, byteStride, mode } =
        doc.bufferViews[attr.bufferView].extensions.EXT_meshopt_compression
      const dst = new Uint8Array(count * byteStride)
      MeshoptDecoder.decodeGltfBuffer(
        dst,
        count,
        byteStride,
        buffer.subarray(byteOffset, byteOffset + byteLength),
        mode,
      )
      return { count, buffer: dst.buffer, byteStride }
    }
    let sum = 0
    for (const node of doc.nodes) {
      const p = doc.meshes[node.mesh].primitives[0]
      const v = decode(p.attributes.POSITION),
        f = decode(p.indices)
      // GLTFLoader creates one WebGL buffer per (view, component type).
      // A mixed interleaved layout can silently triple a mesh's footprint.
      const layouts = new Map()
      for (const index of Object.values(p.attributes)) {
        const a = doc.accessors[index]
        assert.equal(a.count, v.count)
        assert.equal(a.byteOffset % 4, 0)
        layouts.set(a.bufferView + '/' + a.componentType, doc.bufferViews[a.bufferView].byteStride)
      }
      assert.ok([...layouts.values()].reduce((sum, n) => sum + n, 0) <= 20, name + ' vertex upload')
      assert.equal(decode(p.attributes.NORMAL).count, v.count)
      assert.equal(decode(p.attributes.COLOR_0).count, v.count)
      assert.equal(
        doc.accessors[p.attributes.COLOR_0].bufferView,
        doc.accessors[p.attributes._SURFACE].bufferView,
      )
      const ids = f.byteStride === 2 ? new Uint16Array(f.buffer) : new Uint32Array(f.buffer)
      assert.equal(ids.length % 3, 0)
      assert.ok(ids.every((i) => i < v.count))
      if (node.name === 'outer-arcade') {
        // Splitting the fans between tiles can reveal the sky through
        // the roof or the ground through the floor as the camera moves.
        assert.equal(name, 'core')
        const data = new DataView(v.buffer)
        const y = (i) =>
          node.translation[1] + (node.scale[1] * data.getUint16(i * v.byteStride + 2, true)) / 65535
        // The north end of the new canopy rises by 484 mm. Verify
        // both ends and the sloping faces in a single precision grid.
        const normals = decode(p.attributes.NORMAL)
        const vertical = new Int8Array(normals.buffer)
        for (const [lo, hi, sign, total] of [
          [0.88543, 0.88543, 1, 296],
          [4.2923, 4.7763, -1, 296],
          [4.6897, 5.1788, 1, 302],
        ]) {
          let count = 0,
            low = Infinity,
            high = -Infinity
          for (let j = 0; j < ids.length; j += 3) {
            if (vertical[ids[j] * normals.byteStride + 1] * sign < 105) continue
            const ys = [y(ids[j]), y(ids[j + 1]), y(ids[j + 2])]
            if (!ys.every((v) => v >= lo - 0.0006 && v <= hi + 0.0006)) continue
            count++
            low = Math.min(low, ...ys)
            high = Math.max(high, ...ys)
          }
          assert.equal(count, total, String(lo))
          assert.ok(Math.abs(low - lo) < 0.0006 && Math.abs(high - hi) < 0.0006)
        }
        arcades++
      }
      if (node.name === 'outer-lawn') {
        // Quantizing long edges in separate meshes creates visible cracks.
        // All 12 top faces should share one transform. The sides are soil.
        const surface = decode(p.attributes._SURFACE)
        const bytes = new Uint8Array(surface.buffer)
        const offset = doc.accessors[p.attributes._SURFACE].byteOffset
        assert.equal(ids.filter((i) => bytes[i * surface.byteStride + offset] === 32 + 16).length, 12 * 3)
      }
      if (node.name === 'outer-planters') {
        const beds = JSON.parse(readFileSync(root + 'plants.json')).filter(([kind]) => kind === 'bed')
        const surface = decode(p.attributes._SURFACE)
        const kind = new Uint8Array(surface.buffer, doc.accessors[p.attributes._SURFACE].byteOffset)
        const data = new DataView(v.buffer)
        const position = (i, axis) =>
          node.translation[axis] +
          (node.scale[axis] * data.getUint16(i * v.byteStride + 2 * axis, true)) / 65535
        let rim = -Infinity
        const soil = []
        for (let i = 0; i < v.count; i++) {
          const type = kind[i * surface.byteStride]
          if (type === 22) rim = Math.max(rim, position(i, 1))
          else {
            assert.equal(type, 23)
            soil.push([position(i, 0), position(i, 1), position(i, 2)])
          }
        }
        assert.equal(beds.length, 3)
        assert.equal(soil.length, beds.length * 4)
        for (const [, x, y, z, w, d] of beds) {
          // Each edge extends 1 cm into the stone to avoid a visible crack.
          for (const dx of [-1, 1]) {
            for (const dz of [-1, 1]) {
              const u = x + dx * (w / 2 + 0.01)
              const v = z + dz * (d / 2 + 0.01)
              assert.ok(soil.some(([a, h, b]) => Math.hypot(a - u, h - y, b - v) < 0.001))
            }
          }
          assert.ok(Math.abs(rim - y - 0.038) < 0.001)
        }
      }
      if (node.extras?.matrices) {
        for (const mat of node.extras.matrices) assert.ok(mat.length === 12 && mat.every(Number.isFinite))
        instances += node.extras.matrices.length
      }
      if (node.name.startsWith('curtain-')) {
        assert.equal(node.name, name.replace('room-', 'curtain-'))
        assert.equal(f.count / 3, drapes.get(name), node.name)
        drapes.delete(name)
      }
      if (node.name.startsWith('mirror-')) {
        assert.ok(water.has(node.name), node.name)
        const data = new DataView(v.buffer)
        let top = -Infinity
        for (let i = 0; i < v.count; i++) {
          const h = node.translation[1] + (node.scale[1] * data.getUint16(i * v.byteStride + 2, true)) / 65535
          top = Math.max(top, h)
        }
        assert.ok(Math.abs(top - water.get(node.name)) < 0.002, node.name + ' ' + top)
        water.delete(node.name)
      }
      sum += f.count / 3
    }
    assert.equal(sum, expected, name)
    faces += sum
  }
  assert.equal(arcades, 1)
  assert.deepEqual([...water], [])
  assert.deepEqual([...drapes], [])
  assert.ok(instances > 1000)
  assert.equal(Object.keys(chunks).filter((key) => key.startsWith('room-')).length, 10)
  console.log(
    Object.keys(chunks).length,
    'chunks',
    faces,
    'triangles before instancing',
    instances,
    'instances',
  )
})
