"""Bake local contact shadows at the height of each actual floor or riser.
The red channel holds receiving height and green holds occlusion.
Lossless encoding keeps short risers separate at the upper floors.
"""

import sys
from collections import defaultdict

import numpy as np
from geometry import area, lib, setup_occlusion
from render import script, stations
from source import WORK, load, materials, out, placed, world
from walk import stairs

tex = script('textures')


def blur(a, r):
    for axis in (0, 1):
        b = np.moveaxis(a, axis, 0)
        s = np.pad(b, ((r + 1, r), (0, 0)), mode='edge').cumsum(axis=0)
        w = r * 2 + 1
        a = np.moveaxis((s[w:] - s[:-w]) / w, 0, axis)
    return a


def contact(v):
    id = v['id']
    a = np.load(WORK / (id + '.npz'))
    z = a['z']
    valid = z > 0.0
    y, x = np.nonzero(valid)
    positions = np.column_stack((x * a['step'] + a['x'], y * a['step'] + a['y'], z[valid] + 0.002)).astype(
        'f'
    )
    normals = np.zeros_like(positions)
    normals[:, 2] = 1
    values = np.ones(len(x), 'f')
    lib.shade(len(x), positions.ctypes.data, normals.ctypes.data, values.ctypes.data, 1.65)
    occlusion = np.ones_like(z)
    occlusion[valid] = values
    occlusion = occlusion * 0.2 + blur(occlusion, 1) * 0.46 + blur(occlusion, 4) * 0.34
    # World height range includes the upper tower landing (20.58 m).
    # Both channels share one RG8 fetch. Quantize only the smooth shadow
    # gradient to 64 levels so the lossless file stays small on mobile.
    height = np.clip(np.rint(z * (255 / 24)), 0, 255)
    assert np.max(np.abs(height[valid] * (24 / 255) - z[valid])) < 0.048
    shade = np.rint(np.rint(np.clip(occlusion, 0, 1) * 63) * (255 / 63))
    pixels = np.stack((height, shade, np.zeros_like(z)), axis=-1)[::-1].astype('u1')
    path = out / ('contact-' + id + '.webp')
    tex.write(path, pixels, 82, lossless=True)
    assert np.array_equal(tex.read(path), pixels), id
    print(id, len(x), np.round(np.quantile(values, [0.02, 0.5, 0.98]), 3), flush=True)


if __name__ == '__main__':
    rooms = defaultdict(list)
    for v in [*stations(), *stairs.values()]:
        if v.get('house') and (len(sys.argv) == 1 or v['id'] in sys.argv):
            rooms[v['house']].append(v)
    for house, places in rooms.items():
        parts = []
        for key, obs in placed.items():
            copies = [o for o in obs if o['house'] == house]
            if not copies:
                continue
            p, n, m = load(key)
            c = materials[m]
            sel = (area(p) > 0.00038) & ~np.isin(c[:, 3], [11, 12, 21])
            if sel.any():
                parts.extend(world(p[sel], o) for o in copies)
        setup_occlusion(parts)
        for room in places:
            contact(room)
