import assert from 'node:assert/strict'
import { test } from 'node:test'
import { readFileSync } from 'node:fs'
import { Texture, Vector3 } from 'three'
import { makeSurfaces } from '../../src/surfaces.js'
import { waterSystem } from '../src/water.js'
import { decodeGrid, elevation } from '../src/grid.js'
import { glassMaps, siteGrid, sites, groupSize, detailNames, rows, columns } from '../src/glass.js'
import { byId } from '../src/stations.js'

test('all reflection captures lie on the outdoor grid and use east/up/south in the shader', () => {
  const yard = decodeGrid(JSON.parse(readFileSync(new URL('../assets/walk-yard.json', import.meta.url))))
  assert.equal(sites.length, columns * rows)
  assert.equal(sites.length, detailNames.length * groupSize)
  for (const [x, y, eye] of sites) {
    const h = elevation(yard, { x, y })
    assert.notEqual(h, null)
    assert.ok(Math.abs(eye - h - 2.15) < 0.035)
  }
  const { data, width, height } = siteGrid().image
  const used = new Set()
  for (let i = 0; i < data.length; i += 4) {
    const id = data[i + 3]
    used.add(id)
    const [x, y, eye] = sites[id]
    assert.equal(data[i], x)
    assert.equal(data[i + 2], -y)
    assert.ok(Math.abs(data[i + 1] - eye) < 1e-5)
  }
  assert.equal(used.size, sites.length)
  const views = new Set()
  for (const id of [
    'spring',
    'library',
    'classyard',
    'concert',
    'residence',
    'refectory',
    'college',
    'track',
  ]) {
    const { x, y } = byId[id]
    const i = Math.round(((x + 256) * (width - 1)) / 512)
    const j = Math.round((y * (height - 1)) / 256)
    const index = data[(i + j * width) * 4 + 3]
    const [east, north] = sites[index]
    assert.ok(Math.hypot(east - x, north - y) < 25, id)
    views.add(index)
  }
  assert.equal(views.size, 8)
})

test('delayed reflections cannot overwrite another courtyard and at most two HD strips stay live', () => {
  const u = makeSurfaces({}, true).uniforms
  const glass = glassMaps(u, '/')
  const ready = (t) => !t.texture
  const go = (id) => {
    const p = byId[id]
    glass.select(new Vector3(p.x, p.eye, -p.y), true)
  }
  const retained = new Set()
  function install(task) {
    const t = new Texture()
    retained.add(t)
    t.addEventListener('dispose', () => retained.delete(t))
    task.install(t)
    assert.ok(retained.size <= 2)
    return t
  }
  go('classyard')
  assert.ok(!glass.next(ready))
  glass.overview.install(new Texture())
  const late = glass.next(ready)
  assert.ok(late)
  go('concert')
  function finish() {
    let task
    while ((task = glass.next(ready))) {
      install(task)
      glass.apply(true)
      const slot = u.glassNearA.value === task.texture ? 0 : 1
      assert.equal(u.glassBlocks.value.getComponent(slot), task.id)
    }
  }
  finish()
  const original = u.glassBlocks.value.clone()
  assert.equal(retained.size, 2)
  assert.ok(!retained.has(install(late)))
  glass.apply(true)
  assert.ok(original.equals(u.glassBlocks.value))
  glass.apply(false)
  assert.deepEqual(u.glassBlocks.value.toArray().slice(0, 2), [-1, -1])
  for (const id of ['classyard', 'spring', 'lake', 'college', 'track', 'residence', 'library', 'concert']) {
    go(id)
    finish()
  }
  glass.select(new Vector3(), false)
  assert.equal(glass.next(ready), undefined)
})

test('only the pool next to the sculpture may use its plaza environment as water fallback', () => {
  const m = makeSurfaces({}, true)
  const { waters } = waterSystem(false, m)
  assert.equal(waters.pool.material.uniforms.probe, m.uniforms.probe)
  for (const id of ['lake', 'wall']) assert.equal(waters[id].material.uniforms.probe, m.uniforms.campusSky)
})
