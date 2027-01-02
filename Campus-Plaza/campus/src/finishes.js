// These modes select the lighting model, never a material loading boundary.
// The same texture stays bound on the open paths and across indoor landings.
const tower = new Set(['lounge', 'stone', 'landing', 'tower'])
export function finishArea(floor, air) {
  return air ? 0 : !floor ? 2 : tower.has(floor) ? 1 : 3
}

// A short WebKit cooldown shouldn't make the floor change appearance.
// Allow the lower-cost motion path until even base scale is unsustainable.
export function finishMode(state, limited) {
  if (!state.hd) return 'off'
  if (!state.finishes) return 'original'
  return limited ? 'limited' : 'enhanced'
}

export function finishFile(compact) {
  return compact ? 'finish-lite.webp' : 'finish.webp'
}

export function finishMaps(u, base, anisotropy, compact) {
  let enabled = false,
    status = 'off'
  const sheet = {
    url: base + finishFile(compact),
    mainOnly: true,
    install(t) {
      if (!enabled) return t.dispose()
      t.anisotropy = Math.min(4, anisotropy)
      this.texture = t
    },
  }
  return {
    status: () => status,
    next: (ready) => (enabled && ready(sheet) ? sheet : null),
    apply(floor, air, mode, saveData) {
      const area = saveData || mode === 'off' ? 0 : finishArea(floor, air)
      enabled = !!area && mode === 'enhanced'
      const map = enabled && sheet.texture
      if (!area) status = 'off'
      else if (!enabled || map) status = mode
      else status = sheet.retry > performance.now() ? 'unavailable' : 'pending'
      u.finishMap.value = map || null
      u.finishZone.value.set(map ? area : 0, map ? 1 : 0)
    },
  }
}
