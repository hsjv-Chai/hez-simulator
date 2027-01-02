import { test } from 'node:test'
import assert from 'node:assert/strict'
import chunks from '../assets/chunks.json' with { type: 'json' }
import lakeside from '../assets/lakeside.json' with { type: 'json' }
import summit from '../assets/summit.json' with { type: 'json' }
import west from '../assets/west.json' with { type: 'json' }
import international from '../assets/international.json' with { type: 'json' }
import { bounds, selection, stream } from '../src/stream.js'
import { byId, views } from '../src/stations.js'

test('selection prioritizes the fountain, avoids interiors, and retains both shells in the air', () => {
  const names = Object.keys(chunks)
    .filter((k) => k !== 'core' && !k.startsWith('room-'))
    .concat('fountain')
  const records = names.map((name) => ({ name, bounds: bounds(name), fine: /^(near-|leaves-)/.test(name) }))
  for (const r of records) assert.ok(r.bounds.every(Number.isFinite), r.name)
  const initial = selection(records, byId.spring, false)
  assert.equal(initial[0].item.name, 'fountain')
  assert.ok(initial.length < names.length / 3)
  assert.ok(initial.some((x) => x.item.name === 'area-4'))
  assert.ok(!initial.some((x) => x.item.name === 'leaves-lake'))
  assert.deepEqual(
    selection(records, byId.spring, true, true).map((x) => x.item.name),
    ['west-shell', 'city'],
  )
  assert.ok(!selection(records, byId.dining, false).some((x) => ['city', 'fountain'].includes(x.item.name)))
  const mobile = selection(records, byId.lake, true)
  assert.ok(mobile.length < selection(records, byId.lake, false).length)
  assert.ok(mobile.some((x) => x.item.name === 'leaves-lake'))
})

test('turning in place retains close vegetation and the current ground tile under the touch budget', async (t) => {
  const previous = globalThis.requestAnimationFrame
  globalThis.requestAnimationFrame = queueMicrotask
  t.after(() => {
    if (previous) globalThis.requestAnimationFrame = previous
    else delete globalThis.requestAnimationFrame
  })
  const blocks = new Map()
  const cache = stream(
    chunks,
    true,
    async (name) => {
      const block = { name, root: {} }
      blocks.set(name, block)
      return block
    },
    (block) => blocks.delete(block.name),
    () => {},
  )
  const foliage = Object.keys(chunks).filter((k) => k.startsWith('leaves-'))
  const spots = [
    ...views,
    ...west,
    ...lakeside,
    ...summit.map((c) => ({ ...c, house: 'tower' })),
    ...international.map((c) => ({ ...c, ...c.footing, house: c.level && 'international' })),
  ]
  for (const p of spots) {
    const near = foliage.filter((name) => {
      const [x, y, r, top] = bounds(name)
      return Math.hypot(Math.max(x - p.x, 0, p.x - r), Math.max(y - p.y, 0, p.y - top)) < 3
    })
    if (!p.house) {
      for (const name of Object.keys(chunks)) {
        if (!name.startsWith('area-')) continue
        const [x, y, r, top] = bounds(name)
        if (p.x >= x && p.x <= r && p.y >= y && p.y <= top) near.push(name)
      }
    }
    if (!near.length) continue
    for (let angle = 0; angle < 360; angle += 45) {
      const position = { ...p, yaw: p.yaw + angle }
      cache.update(position, false, false)
      await new Promise((resolve) => setImmediate(resolve))
      for (const name of near)
        assert.ok(blocks.get(name)?.root.visible, [p.id || p.frame, angle, name].join(' '))
    }
  }
})

test('the play area streams on its own floor, separately from the embossed sign at the entrance', () => {
  const records = Object.keys(chunks)
    .filter((name) => /^(detail-|sign-)/.test(name))
    .map((name) => ({ name, bounds: bounds(name) }))
  const selected = (p, air = false) =>
    selection(records, p, false, air)
      .filter((e) => e.draw)
      .map((e) => e.item.name)
  const play = { ...byId.ibarch, x: -148.38, y: 140.76, eye: 1.507 }
  assert.ok(selected(play).includes('detail-international-play'))
  assert.ok(!selected({ ...play, eye: 8.67 }).includes('detail-international-play'))
  assert.ok(!selected({ ...play, house: undefined }).some((k) => k.startsWith('detail-')))
  assert.deepEqual(selected(play, true), [])
  assert.ok(selected(byId.ibcourt).some((k) => k.startsWith('sign-') && chunks[k][0] === 11112))
  assert.ok(!selected(byId.ibcourt).some((k) => k.startsWith('detail-')))
})

test('only the occupied tower requests its furniture and guard detail', () => {
  const records = ['tower-lounge', 'tower-net', 'city'].map((name) => ({ name, bounds: bounds(name) }))
  const visible = (v, air = false) =>
    selection(records, v, false, air)
      .map((e) => e.item.name)
      .sort()
  assert.deepEqual(visible(byId.spring), ['city'])
  assert.deepEqual(visible(byId.drop), ['city'])
  assert.deepEqual(visible(byId.lounge), ['city', 'tower-lounge'])
  assert.deepEqual(visible(byId.landing), ['city', 'tower-lounge', 'tower-net'])
  assert.deepEqual(visible(byId.tower), ['city', 'tower-net'])
  assert.deepEqual(visible({ ...byId.tower, house: null }, true), ['city'])
})

test('closed halls skip hidden exterior detail while retaining tiles seen through the doors', () => {
  const records = Object.keys(chunks)
    .filter((name) => name !== 'core' && !name.startsWith('room-'))
    .map((name) => ({ name, bounds: bounds(name), fine: /^(near-|leaves-)/.test(name) }))
  function turnAt(id) {
    const seen = new Set()
    for (let yaw = 0; yaw < 360; yaw += 10)
      for (const { item } of selection(records, { ...byId[id], yaw }, false)) seen.add(item.name)
    return seen
  }
  const lecture = turnAt('lecture')
  assert.ok(lecture.has('area-36') && lecture.has('near-37') && lecture.has('near-47'))
  assert.ok(!lecture.has('near-46') && !lecture.has('area-46'))
  const hall = turnAt('hall')
  assert.ok(hall.has('area-33') && [...hall].some((key) => key.startsWith('near-22-3')))
  assert.ok(
    !hall.has('leaves-lake') && ![...hall].some((key) => key.startsWith('near-23-0')) && !hall.has('area-13'),
  )
  assert.ok(turnAt('foyer').has('near-46'))
  assert.ok(turnAt('lake').has('leaves-lake'))
})

test('eviction keeps a bounded set of geometry and releases inactive chunks during a campus circuit', async (t) => {
  const before = globalThis.requestAnimationFrame
  globalThis.requestAnimationFrame = (fn) => queueMicrotask(fn)
  t.after(() => {
    if (before) globalThis.requestAnimationFrame = before
    else delete globalThis.requestAnimationFrame
  })
  const drain = () => new Promise((r) => setTimeout(r, 0))
  for (const compact of [true, false]) {
    const loaded = new Set(),
      seen = new Set()
    let disposed = 0,
      high = 0
    const cache = stream(
      chunks,
      compact,
      async (name) => {
        assert.ok(!loaded.has(name), name)
        assert.ok(!name.startsWith('room-'))
        loaded.add(name)
        seen.add(name)
        return { name, root: {} }
      },
      (block) => {
        assert.equal(block.root.visible, false)
        assert.ok(loaded.delete(block.name))
        disposed++
      },
      () => {},
    )
    for (const v of [...views, byId.spring]) {
      cache.update(v, false, false)
      assert.ok(cache.status().pending <= (compact ? 1 : 2))
      await drain()
      const s = cache.status()
      high = Math.max(high, s.cached)
      assert.equal(s.failed, 0)
      assert.equal(s.loaded, loaded.size)
      assert.equal(s.waiting + s.pending, 0)
    }
    assert.ok(disposed > 0)
    assert.ok(high <= (compact ? 750000 : 1320000), 'cache peak ' + high)
    console.log(compact ? 'touch' : 'desktop', seen.size, 'chunks streamed, peak', high, 'triangles')
  }
})

test('a late response after leaving a region is never displayed in the next region', async (t) => {
  const old = globalThis.requestAnimationFrame
  globalThis.requestAnimationFrame = (fn) => queueMicrotask(fn)
  t.after(() => {
    if (old) globalThis.requestAnimationFrame = old
    else delete globalThis.requestAnimationFrame
  })
  let resolve, signal
  const late = new Promise((r) => {
    resolve = r
  })
  const cache = stream(
    chunks,
    true,
    async (name, request) => {
      if (name !== 'fountain') return { root: {} }
      signal = request
      return late
    },
    () => {},
    () => {},
  )
  cache.update(byId.spring, false, false)
  assert.equal(cache.status().pending, 1)
  assert.equal(signal.aborted, false)
  cache.pause()
  assert.equal(signal.aborted, true)
  cache.update(byId.practice, false, false)
  const block = { root: { visible: true } }
  resolve(block)
  await new Promise((r) => setTimeout(r, 0))
  assert.equal(block.root.visible, false)
  assert.equal(cache.status().failed, 0)
})
