// Keep motion and settled views separate. A slow walk must be able to fall
// all the way back to the original moving resolution, even on a large screen.
export function createQuality(compact) {
  let scale = 1,
    cost = 16.7,
    adjusted = 0,
    smooth = 0,
    lastLate = -Infinity,
    retryAfter = 0

  // Called only after a moving frame was drawn. Neither a quiet tab nor the
  // 30 Hz water animation provides evidence of spare capacity while walking.
  function sample(now, elapsed) {
    if (elapsed <= 0) return
    if (elapsed < 120) cost = cost * 0.9 + elapsed * 0.1
    // WebKit may report adjacent 21 ms / 12 ms callbacks at 60 Hz. Count
    // clear misses, or a smaller delay confirmed by the running average.
    if (elapsed >= 25 || (elapsed >= 19 && cost > 19.5)) {
      if (elapsed >= 55 || now - lastLate < 250) {
        smooth = 0
        retryAfter = now + 5000
      } else if (smooth < 2000) smooth = Math.max(0, smooth - 200)
      lastLate = now
    } else if (now >= retryAfter && cost < 18.5 && scale === 1) {
      smooth = Math.min(2000, smooth + elapsed)
    }
    // The original lower gears are shared by both settings.
    if (elapsed >= 120) return
    if (now - adjusted > 660) {
      const previous = scale
      if (cost > 27) scale = Math.max(0.64, scale - 0.12)
      else if (cost < 19) scale = Math.min(1, scale + 0.12)
      if (previous !== scale) {
        adjusted = now
        smooth = 0
      }
    }
  }

  function size(w, h, ratio, moving, hd, photo = false) {
    const boost = hd && smooth >= 2000
    let budget, cap
    if (moving) {
      budget = compact ? (boost ? 920000 : 850000) : boost ? 2400000 : 2100000
      cap = compact ? (boost ? 1.38 : 1.32) : boost ? 1.22 : 1.14
    } else if (compact) {
      budget = boost ? 1850000 : 1700000
      cap = boost ? 2.1 : 2
    } else {
      budget = hd ? 4500000 : 3900000
      cap = hd ? 1.9 : 1.8
    }
    if (photo) budget = 5500000
    const dpr = Math.min(Math.sqrt(budget / (w * h)), Math.min(ratio, cap) * (moving ? scale : 1))
    return [Math.max(1, Math.round(w * dpr)), Math.max(1, Math.round(h * dpr))]
  }

  // A short cooldown removes the resolution boost. The lower scale is
  // entered separately, only when sustained slow frames require it.
  const fullScale = () => scale === 1
  return { sample, size, fullScale, canEnhance: (now) => fullScale() && now >= retryAfter }
}
