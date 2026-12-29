import * as T from 'three'

// Outdoor capture centres [east, north, elevation], in metres. Each row
// covers a walk through the campus. The same order is used by the baker.
export const sites = [
  [-223, 31, 2.16],
  [-192, 34, 2.16],
  [-161, 32, 2.16],
  [-157, 47, 2.22],
  [-175, 53, 2.27],
  [-211, 53, 2.07],
  [-233, 67, 2.22],
  [-204, 89, 2.16],
  [-180, 90, 4.12],
  [-192, 101, 2.16],
  [-233, 125, 2.16],
  [-200, 129, 2.16],
  [-146, 118, 2.28],
  [-148, 152, 2.22],
  [-197, 161, 2.07],
  [-224, 174, 2.07],
  [-170, 177, 2.07],
  [-141, 201, 2.22],
  [-195, 208, 2.28],
  [-228, 224, 2.28],
  [-147, 73, 2.22],
  [-121, 30, 2.29],
  [-103, 29, 2.16],
  [-75, 30, 2.22],
  [-49, 38, 2.07],
  [-65, 76, 2.26],
  [-88, 72, 2.1],
  [-112, 72, 2.34],
  [-122, 92, 2.34],
  [-126, 104, 2.35],
  [-104, 101, 2.1],
  [-100, 115, 2.35],
  [-82, 94, 2.3],
  [-67, 97, 2.07],
  [-56, 87, 2.1],
  [-61, 116, 3.83],
  [-79, 138, 2.07],
  [-97, 152, 2.22],
  [-125, 158, 2.22],
  [-112, 164, 2.16],
  [-83, 167, 2.22],
  [-68, 182, 2.23],
  [-69, 197, 2.22],
  [-74, 223, 2.16],
  [-91, 231, 2.16],
  [-121, 233, 2.16],
  [-139, 183, 2.16],
  [-38, 188, 2.16],
  [-32, 175, 2.07],
  [-5, 183, 2.16],
  [26, 179, 2.16],
  [45, 181, 2.07],
  [55, 158, 2.07],
  [17, 137, 2.31],
  [-8, 130, 3.7],
  [-34, 127, 2.22],
  [-20, 111, 2.07],
  [8, 107, 2.23],
  [29, 107, 2.22],
  [38, 81, 2.07],
  [5, 77, 2.07],
  [-22, 76, 3.23],
  [-39, 62, 3.76],
  [-15, 53, 2.22],
  [3, 38, 2.22],
  [5, 29, 2.22],
  [26, 38, 2.22],
  [35, 61, 2.22],
  [59, 69, 2.16],
  [90, 68, 2.16],
  [121, 44, 2.28],
  [165, 49, 2.28],
  [55, 83, 2.22],
  [55, 107, 2.16],
  [55, 140, 2.16],
  [81, 172, 2.16],
  [54, 193, 2.16],
  [51, 212, 2.16],
  [31, 229, 2.22],
  [2, 233, 2.16],
  [-25, 233, 2.16],
  [-51, 231, 2.16],
  [86, 244, 2.32],
  [113, 227, 2.16],
  [115, 199, 2.07],
  [111, 181, 2.16],
  [135, 198, 2.16],
  [161, 194, 2.28],
  [161, 169, 2.28],
  [192, 183, 2.28],
  [196, 211, 2.07],
  [181, 236, 2.16],
  [136, 241, 2.16],
  [128, 118, 2.28],
  [127, 79, 2.28],
  [221, 88, 2.28],
]
export const columns = 8
export const rows = sites.length / columns
export const tileWidth = 320
export const tileHeight = 60
export const detailScale = 4
export const groupSize = 4
export const detailNames = Array.from({ length: sites.length / groupSize }, (_, i) => `glass-${i}-hd.webp`)
export const inset = 1 / 32
// Concentrate vertical detail at the horizon. Equal angular sampling on
// both axes there, progressively less near the sky and ground poles.
export const latitude = (2 * tileHeight) / tileWidth

// A small lookup, built once. Store the nearest capture at each corner of
// an 8 m ground grid. Adjacent cells therefore agree on both shared corners.
// The shader only needs three reads, independent of the number of cameras.
const cellSize = 8
export function siteGrid() {
  const width = 512 / cellSize + 1,
    height = 256 / cellSize + 1
  const data = new Float32Array(width * height * 4)
  for (let j = 0; j < height; j++) {
    for (let i = 0; i < width; i++) {
      const x = i * cellSize - 256,
        y = j * cellSize
      let best = Infinity,
        id = 0
      for (let k = 0; k < sites.length; k++) {
        const [east, north] = sites[k]
        const d = (x - east) ** 2 + (y - north) ** 2
        if (d < best) {
          best = d
          id = k
        }
      }
      const [east, north, h] = sites[id]
      data.set([east, h, -north, id], 4 * (i + j * width))
    }
  }
  const grid = new T.DataTexture(data, width, height, T.RGBAFormat, T.FloatType)
  grid.needsUpdate = true
  return grid
}

// The base map covers the entire tour. Only two nearby strips can be
// resident at full resolution, and each is always bound to its own site IDs.
// Keep this cache separate from the model tiles and from the water mirrors.
export function glassMaps(u, base) {
  const overview = {
    url: base + 'glass.webp',
    install(t) {
      t.colorSpace = T.SRGBColorSpace
      this.texture = t
      u.glassGrid.value = siteGrid()
      u.glassViews.value = t
      u.glassLayout.value.set(columns, rows, inset, latitude)
    },
  }
  const slots = [u.glassNearA, u.glassNearB]
  const current = [null, null]
  let selected = []
  const groups = detailNames.map((name, id) => ({
    id,
    mainOnly: true,
    url: base + name,
    install(t) {
      // Even a delayed response after a teleport must never evict the new
      // neighbourhood or be sampled using a previous strip's indices.
      if (!selected.includes(this)) {
        t.dispose()
        return
      }
      const i = current.findIndex((g) => !selected.includes(g))
      if (current[i]) {
        current[i].texture.dispose()
        current[i].texture = null
      }
      t.colorSpace = T.SRGBColorSpace
      current[i] = this
      this.texture = slots[i].value = t
    },
  }))
  let lastX = Infinity,
    lastZ = Infinity
  function select(p, enabled) {
    if (!enabled) {
      selected = []
      lastX = Infinity
      return
    }
    if (Math.abs(lastX - p.x) + Math.abs(lastZ - p.z) < 1) return
    lastX = p.x
    lastZ = p.z
    for (const group of groups) group.distance = Infinity
    for (const [index, [x, y]] of sites.entries()) {
      const group = groups[Math.floor(index / groupSize)]
      group.distance = Math.min(group.distance, (p.x - x) ** 2 + (p.z + y) ** 2)
    }
    selected = groups
      .filter((g) => g.distance < 34 ** 2)
      .sort((a, b) => a.distance - b.distance)
      .slice(0, slots.length)
  }
  function apply(hd) {
    const id = (i) => (hd && current[i] ? current[i].id : -1)
    u.glassBlocks.value.set(id(0), id(1), groupSize, detailScale)
  }
  return { overview, select, next: (ready) => overview.texture && selected.find(ready), apply }
}
