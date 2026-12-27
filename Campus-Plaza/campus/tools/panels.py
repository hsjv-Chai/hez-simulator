"""Project dense, essentially flat source artwork to RGBA. All strokes are
from the mesh. Major signs, lettering and sculpted stone stay in 3D."""

import ctypes as ct
import json

import numpy as np
from render import script
from source import load, materials, out, placed, world
from walk import Grid, lib

names = {
    '屏显 14 · 值班与下方信息轮廓': 'duty',
    '屏显 06 · 跑者及飘带光场': 'runners',
    '题字 15 · 侧墙下两行影像轮廓': 'inscription',
}


def make_panel(key, obj):
    tex = script('textures')
    id = names[obj['name']]
    p, _, m = load(key)
    colors, faces = np.unique(m, return_inverse=True)
    assert len(colors) < 255
    lo, hi = p.min((0, 1)), p.max((0, 1))
    assert hi[2] - lo[2] < 0.005
    w, h = (hi - lo)[:2]
    nx = 3072 if id == 'runners' else 2048
    ny = round(nx * h / w)
    supersample = 2
    x, y = nx * supersample, ny * supersample
    size = w / x
    z = np.full((y, x), -0.1, dtype='f')
    tag = np.zeros((y, x), dtype='u1')
    g = Grid(
        x,
        y,
        lo[0] + size * 0.5,
        lo[1] + size * 0.5,
        size,
        -0.1,
        0.1,
        0,
        None,
        z.ctypes.data,
        None,
        tag.ctypes.data,
    )
    rule = np.full(len(m), 2, dtype='u1')
    style = (faces + 1).astype('u1')
    lib.raster(ct.byref(g), len(m), p.ctypes.data, rule.ctypes.data, style.ctypes.data, 0)
    rgba = np.zeros((len(colors) + 1, 4), dtype='u1')
    rgba[1:, :3] = np.clip(np.rint(materials[colors, :3] ** (1 / 2.2) * 255), 0, 255)
    rgba[1:, 3] = 255
    data = rgba[tag[::-1]]
    img = data.reshape(ny, supersample, nx, supersample, 4).mean((1, 3)).astype('f')
    img[:, :, :3] *= 255 / np.maximum(img[:, :, 3:], 1)
    tex.write(out / (id + '.webp'), np.clip(img, 0, 255).astype('u1'), 95)
    corners = world(
        np.array([[u, v, hi[2] + 0.0002] for v in (lo[1], hi[1]) for u in (lo[0], hi[0])], dtype='f'), obj
    )
    points = np.stack([corners[:, 0], corners[:, 2], -corners[:, 1]], axis=-1)
    return dict(id=id, points=np.round(points.astype('d'), 5).ravel().tolist())


if __name__ == '__main__':
    panels = [make_panel(k, o) for k, obs in placed.items() for o in obs if o['name'] in names]
    assert len(panels) == len(names)
    (out / 'panels.json').write_text(json.dumps(panels, separators=(',', ':')))
