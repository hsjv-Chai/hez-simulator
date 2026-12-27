import { test } from 'node:test'
import assert from 'node:assert/strict'
import { createQuality } from '../src/quality.js'

function device(compact = false) {
  const q = createQuality(compact)
  const display = compact ? [390, 844, 3] : [1440, 900, 2]
  let now = 0
  return {
    size: (moving, hd = true) => q.size(...display, moving, hd),
    frames(n, interval = 16.67) {
      for (let i = 0; i < n; i++) q.sample((now += interval), interval)
    },
    healthy: () => q.canEnhance(now),
  }
}

test('original desktop and touch resolutions remain available after the 2 s ramp', () => {
  for (const [compact, normal, still, high, settled] of [
    [false, [1642, 1026], [2498, 1561], [1757, 1098], [2683, 1677]],
    [true, [515, 1114], [780, 1688], [538, 1165], [819, 1772]],
  ]) {
    const d = device(compact)
    d.frames(119)
    assert.deepEqual(d.size(true), normal)
    assert.deepEqual(d.size(false), compact ? still : settled)
    d.frames(2)
    assert.deepEqual(d.size(true), high)
    assert.deepEqual(d.size(false), settled)
    assert.deepEqual(d.size(true, false), normal)
    assert.deepEqual(d.size(false, false), still)
  }
})

test('isolated jitter is tolerated, repeated misses fall back and require cooldown and fresh headroom', () => {
  const d = device()
  d.frames(130)
  const high = d.size(true)
  d.frames(1, 33)
  assert.deepEqual(d.size(true), high)
  d.frames(3)
  d.frames(1, 33)
  assert.equal(d.healthy(), false)
  assert.deepEqual(d.size(true), [1642, 1026])
  d.frames(299)
  assert.equal(d.healthy(), false)
  d.frames(100)
  assert.equal(d.healthy(), true)
  assert.deepEqual(d.size(true), [1642, 1026])
  d.frames(25)
  assert.deepEqual(d.size(true), high)
  d.frames(1, 75)
  assert.equal(d.healthy(), false)
})

test('sustained slow frames use the original emergency scale in either mode', () => {
  const d = device()
  d.frames(145, 34)
  assert.deepEqual(d.size(true), [1051, 657])
  assert.deepEqual(d.size(true, false), d.size(true))
  d.frames(500)
  assert.deepEqual(d.size(true), [1757, 1098])
})

test('alternating WebKit callback jitter is distinct from sustained 48 fps', () => {
  const d = device()
  for (let i = 0; i < 20; i++) {
    for (const ms of [16, 17, 16, 17, 21, 12, 16, 17, 22, 11]) d.frames(1, ms)
  }
  assert.deepEqual(d.size(true), [1757, 1098])
  d.frames(24, 1000 / 48)
  assert.deepEqual(d.size(true), [1642, 1026])
  assert.equal(d.healthy(), false)
})

test('pixel caps, 1× displays and PNG capture stay bounded', () => {
  const q = createQuality(false)
  for (let i = 1; i <= 250; i++) q.sample(i * 9, 9)
  for (const hd of [false, true]) {
    for (const moving of [true, false]) {
      assert.deepEqual(q.size(1440, 900, 1, moving, hd), [1440, 900])
      const [x, y] = q.size(3840, 2160, 2, moving, hd)
      const cap = moving ? (hd ? 2400000 : 2100000) : hd ? 4500000 : 3900000
      assert.ok(Math.abs(x * y - cap) < 3000)
    }
    assert.deepEqual(q.size(1440, 900, 1, false, hd, true), [1440, 900])
  }
})
