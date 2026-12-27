"""Top-down visitor map in the exact coordinate grid used for walking."""

import numpy as np
from render import script
from source import WORK, manifest, out

a = np.load(WORK / 'yard.npz')
z = a['heights']
s = a['style']
step = float(a['step'])
h, w = z.shape
outside = z < -2
palette = np.array(
    [
        [195, 213, 172],
        [243, 233, 209],
        [105, 172, 179],
        [140, 183, 126],
        [201, 124, 102],
        [125, 173, 165],
        [241, 229, 205],
        [116, 153, 100],
    ],
    dtype='u1',
)
rgb = palette[s]
rgb[outside] = [231, 225, 208]
# Flat roofs, arcs, bridges and raised concourses. Narrow railings and
# flags are not buildings, so require some local width before shading them.
mass = z > 3.6
mass &= sum(np.roll(mass.astype('u1'), (i, j), (0, 1)) for i, j in [(0, 5), (5, 0), (0, -5), (-5, 0)]) >= 2
shade = np.zeros((h, w), dtype='f')
for i in range(1, 13):
    shade += np.roll(mass, (-i, i), (0, 1)) * 0.012
rgb = (rgb * (1 - shade[:, :, None])).astype('u1')
rgb[mass] = [177, 132, 107]
rgb[mass & (z > 13)] = [182, 120, 92]
rgb[mass & (z > 23)] = [151, 92, 78]
rim = mass & ~(np.roll(mass, 3, axis=1) & np.roll(mass, -3, axis=0))
rgb[rim] = [234, 183, 143]
rgb[mass & ~(np.roll(mass, -3, axis=1) & np.roll(mass, 3, axis=0))] = [135, 98, 76]
rgb[(s == 2) & (z < 0.1)] = [93, 157, 167]
# Canopy symbols projected from the surveyed tree positions.
for species, x, base, y, height, *rest in manifest['plants']:
    if rest or base > 1.5 or species == 'avenue':
        continue
    ix = round((x - float(a['x'])) / step)
    iy = round((-y - float(a['y'])) / step)
    r = min(21, max(5, round(height * (0.105 if species == 'spire' else 0.205) / step)))
    if not (r < ix < w - r and r < iy < h - r):
        continue
    sy, sx = np.ogrid[-r : r + 1, -r : r + 1]
    patch = rgb[iy - r : iy + r + 1, ix - r : ix + r + 1]
    local = mass[iy - r : iy + r + 1, ix - r : ix + r + 1]
    mask = (sy**2 + sx**2 < r * r) & ~local
    patch[mask] = [115, 150, 99]
    patch[mask & ((sy - 2) ** 2 + (sx + 2) ** 2 < r * r * 0.72)] = [144, 175, 114]
tex = script('textures')
tex.write(out / 'plan.webp', tex.resize(rgb[::-1], 2000), 92)
tex.write(WORK / 'plan-preview.png', tex.resize(rgb[::-1], 950))
