"""Build bounded, height-aware walk grids and the visitor plan from the delivered scene."""

import base64
import ctypes as ct
import json
import math
import sys

import numpy as np
import OpenImageIO as oiio
from render import stations
from source import WORK, is_shell, labels, load, manifest, materials, out, placed, world

lib = ct.CDLL(str(WORK / 'raster.dylib'))
ptr = ct.c_void_p


class Grid(ct.Structure):
    _fields_ = (
        [('nx', ct.c_int), ('ny', ct.c_int)]
        + [(k, ct.c_float) for k in ['x', 'y', 'step', 'floorMin', 'floorMax', 'clearance']]
        + [(k, ptr) for k in ['ground', 'height', 'barrier', 'category']]
    )


lib.raster.argtypes = (ct.POINTER(Grid), ct.c_int, ptr, ptr, ptr, ct.c_int)
lib.raster.restype = None
lib.flood.argtypes = (ct.c_int, ct.c_int, ptr, ptr, ct.c_int, ct.c_float)
lib.flood.restype = ct.c_int

# X/Y bounds, plausible floor heights, body radius, floor meshes. Upper
# floor and stage entrances are separate and never snap down to the street.
rooms = {
    'classroom': (-9, 83, 10, 94, 4.48, 4.65, 0.165, ('24 本层楼板',)),
    'gallery': (-38, 76, 36, 87, 4.48, 4.65, 0.21, ('24 外廊挑板',)),
    'foyer': (120, 206, 170, 226, 0.71, 0.95, 0.21, ('26 进厅',)),
    'lecture': (
        122,
        211,
        169,
        241,
        0.75,
        6.6,
        0.165,
        ('26 三步台口', '26 报告厅 · 前厅地坪', '26 中央与两侧过道'),
    ),
    'studio': (152, 206, 175, 226, 0.73, 0.95, 0.17, ('26 乐室',)),
    'dining': (-136, 165, -77, 232, 0.52, 0.67, 0.19, ('27 水磨石',)),
    'court': (47, 26, 103, 68, 1.88, 2.03, 0.23, ('28 界外', '28 分色长拼地板', '28 球场')),
    'grandstand': (50, 29, 99, 45, 6.1, 9.9, 0.18, ('28 悬挑平台',)),
    'hall': (-137, 104, -85, 156, 0.82, 3.6, 0.18, ('29 舞台前平区', '29 踏步')),
}
categories = np.array(
    [
        0
        if k in ('grass', 'roughGrass', 'soil')
        else 2
        if k in ('water', 'pond', '室内 · 池水与波纹')
        else 3
        if k.startswith('pitch')
        else 4
        if k in ('track', 'trackUnder', 'courtR')
        else 5
        if k in ('courtB', 'court', 'courtG')
        else 6
        if k == 'road'
        else 7
        if k.startswith(('leaf', 'shrub'))
        else 1
        for k in labels
    ],
    dtype='u1',
)


def image(path, a):
    a = np.ascontiguousarray(a, dtype='u1')
    f = oiio.ImageOutput.create(str(path))
    s = oiio.ImageSpec(a.shape[1], a.shape[0], a.shape[2], oiio.UINT8)
    s.attribute('compression', 'webp:88')
    assert f.open(str(path), s) and f.write_image(a) and f.close()


def rle(a):
    data = a.astype('<u2').ravel()
    i = np.flatnonzero(np.r_[True, data[1:] != data[:-1]] | (np.arange(data.size) % 60000 == 0))
    tokens = np.column_stack((np.diff(np.r_[i, len(data)]), data[i])).astype('<u2')
    return base64.b64encode(tokens.tobytes()).decode()


def draw(id, start):
    yard = id == 'yard'
    u, v, right, top, low, high, radius, allowed = (
        (-246, 10, 286, 252, -0.12, 5.0, 0.35, ()) if yard else rooms[id]
    )
    step = 0.175 if yard else 0.066
    nx = math.ceil((right - u) / step)
    ny = math.ceil((top - v) / step)
    z = np.full((ny, nx), -99, dtype='f')
    topZ = z.copy()
    stop = np.zeros((ny, nx), dtype='u1')
    style = stop.copy()
    space = Grid(
        nx,
        ny,
        u,
        v,
        step,
        low,
        high,
        0.24 if yard else 0.21,
        z.ctypes.data,
        topZ.ctypes.data,
        stop.ctypes.data,
        style.ctypes.data,
    )
    for mode in [0, 1]:
        for key, obs in placed.items():
            ob = obs[0]
            if ob['district']:
                continue
            chosen = [o for o in obs if (is_shell(o) if yard else o['house'] == start['house'])]
            if not chosen:
                continue
            if not yard and mode == 0 and not any(o['name'].startswith(allowed) for o in chosen):
                continue
            p, _, m = load(key)
            kind = materials[m, 3]
            for o in chosen:
                a = world(p, o)
                name = o['name']
                # World-facing surfaces determine support. Every surface,
                # including vertical walls and skinny posts, can obstruct it.
                if mode == 0:
                    n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])
                    flat = np.abs(n[:, 2]) > np.linalg.norm(n[:, :2], axis=1) * 1.3
                    if yard:
                        base = a[:, :, 2].max(1) < 0.298
                        raised = any(
                            s in name
                            for s in (
                                '桥面 ·',
                                '石阶',
                                '花岗石台阶',
                                '广场地坪',
                                '斜阶',
                                '广场硬地',
                                '台阶铺地',
                                '轴线台阶',
                                '拱形半透明顶',
                                '接近球场的台阶',
                            )
                        )
                        flat &= base | raised
                    else:
                        flat &= name.startswith(allowed)
                    rule = np.where(flat, 1, 2).astype('u1')
                else:
                    rule = np.zeros(len(p), dtype='u1')
                rule[np.isin(kind, [5, 20, 21])] = 3
                colors = categories[m]
                lib.raster(ct.byref(space), len(p), a.ctypes.data, rule.ctypes.data, colors.ctypes.data, mode)
    yy, xx = np.ogrid[:ny, :nx]

    def ell(x, y, w, h):
        i = (x - u) / step
        j = (y - v) / step
        left = max(0, int(i - w / step) - 1)
        r = min(nx, int(i + w / step) + 2)
        b = max(0, int(j - h / step) - 1)
        t = min(ny, int(j + h / step) + 2)
        if left >= r or b >= t:
            return
        region = stop[b:t, left:r]
        region[((xx[:, left:r] - i) * step / w) ** 2 + ((yy[b:t] - j) * step / h) ** 2 <= 1] = 1

    if yard:
        # The site perimeter follows the model's angled east edge. Keep
        # pedestrians within the railings even where a gate is open.
        x = xx * step + u
        y = yy * step + v
        # This venue is exterior only. Close the whole footprint before
        # flood fill, including the side doors and the pool deck.
        stop[(x >= 56.2) & (x <= 90.35) & (y >= 176.64) & (y <= 240.66)] = 1
        stop[
            (x < -239.8 + (240 - y) * 0.008)
            | (y < 14.7 + (x + 236) * 0.011)
            | (y > 243.7 + (x + 232) * 0.006)
            | (x > 278.6 - (y - 18) * 0.38)
            | (x > 207.4 - (y - 208) * 0.85)
        ] = 1
        for k, x, h, b, w, *extra in manifest['plants']:
            if k == 'avenue' or h > 2:
                continue
            if not extra:
                ell(x, -b, min(0.39, w * 0.026), min(0.39, w * 0.026))
            else:
                ell(x, -b, w * 0.48, extra[1] * 0.48)
        for left, b, r, t in [
            (-6.08, 38.54, 10.93, 55.57),
            (-13.66, 63.86, 18.8, 71.08),
            (-24, 11, 24, 19.03),
        ]:
            stop[
                (xx * step + u >= left) & (xx * step + u <= r) & (yy * step + v >= b) & (yy * step + v <= t)
            ] = 1
    stop[z < low - 0.01] = 1
    # A single grid stores a height only where a visitor can stand upright.
    clear = np.ones_like(stop)
    radius_px = round(radius / step)
    for dy in range(-radius_px, radius_px + 1):
        for dx in range(-radius_px, radius_px + 1):
            if dx * dx + dy * dy <= (radius / step + 0.13) ** 2:
                clear &= ~np.roll(stop, (dy, dx), axis=(0, 1))
    clear[:, [0, -1]] = 0
    clear[[0, -1], :] = 0
    ix = round((start['x'] - u) / step)
    iy = round((start['y'] - v) / step)
    if not clear[iy, ix]:
        rows, cols = np.nonzero(clear)
        if not len(rows):
            raise ValueError('empty walking region: ' + id)
        index = np.argmin((rows - iy) ** 2 + (cols - ix) ** 2)
        iy, ix = rows[index], cols[index]
        print('adjust', id, 'nearest open', u + ix * step, v + iy * step)
    count = lib.flood(nx, ny, z.ctypes.data, clear.ctypes.data, iy * nx + ix, 0.247)
    if yard:
        # The north-west practice field has a fully enclosed fence. The
        # visitor map can take you to this separate area without cutting a gate.
        field = round((216 - v) / step) * nx + round((-202 - u) / step)
        clear[clear == 2] = 3
        count += lib.flood(nx, ny, z.ctypes.data, clear.ctypes.data, field, 0.247)
    print(
        id,
        round(count * step**2, 2),
        'm2',
        round(float(z[iy, ix]), 3),
        'islands',
        round(float((clear == 1).sum() * step**2), 1),
        flush=True,
    )
    safe = clear >= 2
    field = np.where(safe, np.rint(z * 100) + 128, 0).astype('<u2')
    if yard:
        field[clear == 2] |= 0x8000
    (out / ('walk-' + id + '.json')).write_text(
        json.dumps(dict(x=u, y=v, w=nx, h=ny, step=step, runs=rle(field)), separators=(',', ':'))
    )
    np.savez(WORK / (id + '.npz'), x=u, y=v, step=step, safe=safe, stop=stop, style=style, z=z, heights=topZ)
    colors = np.array(
        [
            [192, 209, 166],
            [247, 239, 212],
            [98, 166, 174],
            [137, 177, 111],
            [204, 123, 93],
            [116, 168, 166],
            [226, 218, 196],
            [121, 157, 98],
        ],
        dtype='u1',
    )
    canvas = colors[style]
    canvas[topZ > 0.8] = [160, 153, 139]
    canvas[topZ > 3.5] = [150, 101, 76]
    canvas[clear == 1] = [218, 150, 191]
    canvas[safe] = 0.34 * canvas[safe] + np.array([30, 131, 112])
    canvas[topZ < -3] = [250, 248, 243]
    image(WORK / (id + '-nav.png'), canvas[::-1])


if __name__ == '__main__':
    ids = sys.argv[1:]
    for start in [dict(id='yard', x=12.9, y=36.15), *[s for s in stations() if s.get('house')]]:
        if not ids or start['id'] in ids:
            draw(start['id'], start)
