"""Partition the composite into a campus shell, outdoor details and the selected interiors.

Coordinates in the source are east / north / up in metres. Web output is
east / up / south. The positions of signs, room fixtures and vegetation
come from the same scene as the collision data and panorama cameras.
"""

import ctypes as ct
import json
import sys
from collections import defaultdict

import numpy as np
from panels import names as panels
from planters import library_beds
from render import stations
from source import (
    WORK,
    concert_garden_wall,
    is_shell,
    labels,
    load,
    manifest,
    materials,
    mesh_names,
    out,
    placed,
    world,
)
from walk import lib, ptr

directory = WORK / 'export'
directory.mkdir(parents=True, exist_ok=True)
lib.occluders.argtypes = (ct.c_int, ptr)
lib.occluders.restype = None
lib.shade.argtypes = (ct.c_int, ptr, ptr, ptr, ct.c_float)
lib.shade.restype = None
groups = defaultdict(lambda: defaultdict(list))
info = defaultdict(dict)
chunks = {}
lod = {}
fast = '--preview' in sys.argv
fabric = np.isin(labels, ['室内 · 浅灰帘', '室内 · 纱帘'])


def fitted_curtains(o):
    # These folds share a source mesh with the exterior frame. They sit
    # behind opaque glazing outdoors, but must remain whole at any distance
    # from the visitor inside. Keep neighbouring classrooms in the facade.
    return o['facade'] and (
        o['house'] in ('arena', 'concert')
        or (o['house'] == 'teaching' and o['name'].startswith(('24 北窗', '24 本间双门')))
    )


def folded_sheet(p, n, o):
    # millwork.cloth runs along local X and doubles back 4 mm behind the
    # folds. WebGL draws both sides, so keep the original inward-facing
    # sheet once. The top caps and rolled hems are not part of that sheet.
    inward = -1 if o['name'].startswith('24 北窗') else 1
    normal = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    vertical = (np.ptp(p[:, :, 2], axis=1) > 0.01) & (np.abs(n[:, :, 2]).max(1) < 0.35)
    return vertical & (normal[:, 1] * inward > 1.0e-7)


def web(a):
    return np.stack((a[..., 0], a[..., 2], -a[..., 1]), axis=-1)


def normals(n, o):
    mat = np.asarray(o['matrix'], dtype='f')
    return (n.reshape(-1, 3) @ np.linalg.inv(mat[:, :3])).reshape(n.shape)


def area(p):
    return 0.5 * np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1)


def store(group, part, p, n, c):
    if len(p):
        groups[group][part].append((p, n, c))


def split(group, part, p, n, c, mask):
    if np.any(mask):
        store(group, part, p[mask], n[mask], c[mask])


def setup_occlusion(blockers):
    if not blockers or fast:
        return
    a = np.ascontiguousarray(np.concatenate(blockers), dtype='f')
    lib.occluders(len(a), a.ctypes.data)


def write(group, name, parts):
    p, n, c = [np.concatenate(vals) for vals in zip(*parts)]
    p = p.reshape(-1, 3)
    n = n.reshape(-1, 3)
    n /= np.maximum(1.0e-8, np.linalg.norm(n, axis=1, keepdims=True))
    # Most meshes have flat face colours. The planter profiles carry
    # per-vertex shading across the stones and their bevels.
    stride = 3 if c.ndim == 2 else 1
    c = c.reshape(-1, 4)
    color = np.rint(c * [255, 255, 255, 1])
    key = np.column_stack(
        [np.rint(p * 2500), np.rint(n * 127), np.repeat(color, stride, axis=0)]
    ).astype('<i4')
    _, index, ids = np.unique(key.view('V40').ravel(), return_index=True, return_inverse=True)
    p, n, c = p[index], n[index], c[index // stride].copy()
    if not fast and (group != 'city' and not name.startswith(('mirror', 'glass', 'green', 'inst'))):
        # Large pavement triangles use the independent irradiance map. Use the
        # same contact shading at the boundaries of neighbouring chunks.
        mask = (c[:, 3] < 32) & ~np.isin(c[:, 3], [9, 11, 12, 22, 23])
        if mask.any():
            a = np.ascontiguousarray(p[mask])
            b = np.ascontiguousarray(n[mask])
            occlusion = np.ones(len(a), 'f')
            lib.shade(
                len(a),
                a.ctypes.data,
                b.ctypes.data,
                occlusion.ctypes.data,
                0.88 if group.startswith('room') else 1.75,
            )
            c[mask, :3] *= occlusion[:, None]
    if name.startswith('inst'):
        # In the local coordinate frame, darken the feet of a chair or table.
        t = (p[:, 2] - p[:, 2].min()) / max(0.01, float(np.ptp(p[:, 2])))
        c[:, :3] *= (0.76 + 0.24 * np.sqrt(t))[:, None]
    np.column_stack((web(p), web(n), c)).astype('<f4').tofile(directory / (name + '.vertices'))
    ids.astype('<u4').tofile(directory / (name + '.indices'))
    if not np.all(np.isfinite(c)) or not np.all(np.isfinite(p)):
        raise ValueError(name)
    return len(index), len(ids.ravel()) // 3


def spatial_parts(name, items):
    # Files remain the units of transfer and caching. Inside a dense file
    # allow the GPU to skip an entire bank of seats or the far side of a
    # building. Split by triangle centre, leaving the triangle itself intact.
    # Indoor surfaces share a much smaller footprint and are visible
    # together more often. Keep longer runs of repeated faces for Meshopt.
    limit = 150000 if name.startswith('inside-') else 33000
    if (
        not name.startswith(('inside-', 'area-', 'near-', 'district-buildings'))
        or sum(len(t[0]) for t in items) <= limit
    ):
        yield name, items
        return
    p, n, c = [np.concatenate(vals) for vals in zip(*items)]
    centers = p.mean(1)

    def pieces(ids):
        if len(ids) > limit:
            coords = centers[ids]
            spread = coords.std(0)
            if spread.max() > 0.85:
                mid = len(ids) // 2
                order = ids[np.argpartition(coords[:, np.argmax(spread)], mid)]
                yield from pieces(order[:mid])
                yield from pieces(order[mid:])
                return
        # Preserve neighbouring faces and repeated source parts for Meshopt.
        yield np.sort(ids)

    for i, ids in enumerate(pieces(np.arange(len(p)))):
        yield name + '-bin-' + str(i), [(p[ids], n[ids], c[ids])]


def flush():
    for group, parts in groups.items():
        names, counts = [], []
        for name, items in parts.items():
            for key, batch in spatial_parts(name, items):
                names.append(key)
                counts.append(write(group, key, batch))
        chunks[group] = dict(parts=names, vertices=sum(c[0] for c in counts), faces=sum(c[1] for c in counts))
        print(group, len(names), chunks[group]['faces'], flush=True)
    groups.clear()


def split_dense_tiles():
    # Destination keys are stable on the ground. Only oversize near-field
    # chunks are split again, so walking past a quiet lawn takes one request.
    for name, parts in list(groups.items()):
        if not name.startswith('near-') or sum(len(p) for p, _, _ in parts[name]) < 72000:
            continue
        j = int(name.split('-')[1])
        for q, b, rgb in parts[name]:
            mid = q.mean(1)
            col = mid[:, 0] >= -246 + 54 * (j % 10) + 27
            row = mid[:, 1] >= 10 + 50 * (j // 10) + 25
            half = col + row * 2
            for k in np.unique(half):
                sub = name + '-' + str(k)
                split(sub, sub, q, b, rgb, half == k)
        del groups[name]


# Vertex clustering keeps whole surfaces on curved, repeated furniture.
# Merged triangles are removed together with duplicate faces. Static frames
# retain their authored normals and lettering.
def cluster(p, n, c, step):
    key = np.rint(p.reshape(-1, 3) / step).astype('i')
    _, inv = np.unique(key.view('V12').ravel(), return_inverse=True)
    inv = inv.ravel()
    count = np.bincount(inv)
    mean = np.column_stack([np.bincount(inv, weights=v) / count for v in p.reshape(-1, 3).T]).astype('f')
    f = inv.reshape(-1, 3)
    a = np.sort(f, axis=1)
    mask = (a[:, 0] != a[:, 1]) & (a[:, 1] != a[:, 2])
    unique, take = np.unique(a[mask], axis=0, return_index=True)
    use = np.flatnonzero(mask)[take]
    q = mean[f[use]]
    keep = area(q) > step**2 * 0.02
    return q[keep], n[use][keep], c[use][keep]


def instance(key, obs, p, n, c, group):
    # Matrix rows stay in source coordinates until the loader constructs the
    # WebGL instance buffer. No per-copy geometry in the network payload.
    name = 'inst-' + str(key)
    longest = float(np.ptp(p.reshape(-1, 3), axis=0).max())
    steps = [0.025, 0.04, 0.055, 0.075, 0.1, 0.13, 0.18]
    limit = 124 if len(obs) > 400 else 230 if len(obs) > 150 else 360 if len(obs) > 30 else 820
    for step in steps:
        reduced = cluster(p, n, c, step)
        if len(reduced[0]) <= limit:
            break
    if len(reduced[0]) < 6:
        reduced = (p, n, c)
    lod[name] = [len(obs), len(p), len(reduced[0])]
    info[name] = dict(
        matrices=np.round(np.array([o['matrix'] for o in obs]), 5).reshape(-1, 12).tolist(),
        reach=round(max(4, min(14, longest * 7)), 2),
    )
    store(group, name, p, n, c)
    if len(reduced[0]) < 0.85 * len(p):
        store(group, name + '-far', *reduced)


def indoor(house):
    group = 'room-' + house
    blockers = []
    for key, obs in placed.items():
        if not any(o['house'] == house for o in obs):
            continue
        p, n, m = load(key)
        c = materials[m]
        obs = [o for o in obs if o['house'] == house]
        a = area(p)
        large = (a > 0.021) & ~np.isin(c[:, 3], [11, 12, 21])
        if large.any():
            blockers.extend(world(p[large], o) for o in obs)
        for o in obs:
            if fitted_curtains(o) and (mask := fabric[m]).any():
                cloth, shading = p[mask], n[mask]
                sheet = folded_sheet(cloth, shading, o)
                store(group, 'curtain-' + house, world(cloth[sheet], o), normals(shading[sheet], o), c[mask][sheet])
        obs = [o for o in obs if not is_shell(o)]
        if not obs:
            continue
        usable = (a > 1.0e-8) & (c[:, 3] != 21)
        if not usable.any():
            continue
        if len(obs) >= 4 and len(obs) * len(p) > 4000 and not np.any(c[:, 3] == 11):
            instance(key, obs, p[usable], n[usable], c[usable], group)
            continue
        for o in obs:
            q, b = world(p, o), normals(n, o)
            split(group, 'glass-' + house, q, b, c, usable & (c[:, 3] == 11))
            # Never remove a fine detail from a sign or a converging frame.
            keep = usable & (c[:, 3] != 11)
            if len(p) > 16000 and not any(x in o['name'] for x in ('字', '标', '案')):
                keep &= a > 0.000054
            split(group, 'inside-' + house, q, b, c, keep)
    setup_occlusion(blockers)
    flush()


def yard(plants):
    blockers = []
    for key, obs in placed.items():
        obs = [o for o in obs if is_shell(o)]
        if not obs or obs[0]['name'] in panels:
            continue
        p, n, m = load(key)
        c = materials[m].copy()
        label = labels[m]
        c[label == 'polished', 3] = 18
        kind = c[:, 3].copy()
        if obs[0]['district']:
            # Actual surrounding city blocks are a single independent stream.
            for o in obs:
                if o['name'].startswith('城市轮廓'):
                    continue
                q = world(p, o)
                mn, mx = q.min(1), q.max(1)
                sel = (
                    (mn[:, 0] < 380)
                    & (mx[:, 0] > -340)
                    & (mn[:, 1] < 348)
                    & (mx[:, 1] > -90)
                    & (area(q) > 0.55)
                    & (mx[:, 2] > -0.35)
                )
                # The city base extends for kilometres. Quantize it apart
                # from the road markings and the neighbouring buildings.
                district = 'district-' + (str(key) if np.ptp(q[:, :, 0]) > 900 else 'buildings')
                split('city', district, q, normals(n, o), c, sel)
            continue
        name = obs[0]['name']
        # Retain roof planes, ridges and eaves. Derive tile roll shading in
        # metric coordinates, instead of streaming a million tiny cylinders.
        tiles = np.isin(label, ['tileMain', 'tileShade', 'tileSun', 'tileCut', 'tileBack'])
        if tiles.any():
            c[label == 'tileShadow'] = [0.128, 0.126, 0.121, 7]
        if any(s in name for s in ('廊后竹丛', '花槽草本', '湖畔修剪花木')):
            group = 'leaves-' + ('south' if '花槽草本' in name else 'lake')
            instance(key, obs, p, n, c, group)
            continue
        # The plaza spray is pre-encoded separately with its original stones.
        if name.startswith(('落水弧', '石下薄水帘', '水下喷头')):
            continue
        words = any(x in name for x in ('石刻', '题字', '标识', '刻字', '屏显', '校名', '铭文', '钟面'))
        for o in obs:
            q, b = world(p, o), normals(n, o)
            if mesh_names[key].startswith('字形'):
                b = np.repeat(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, None, :], 3, axis=1)
            mx = q.max(1)
            size = area(q)
            if (size > 0.01).any():
                solids = (size > 0.045) & ~np.isin(kind, [5, 8, 9, 11, 20]) & ~tiles
                if solids.any():
                    blockers.append(q[solids])
            liquid = (kind == 5) | (kind == 20)
            if liquid.any():
                water = 'lake' if (kind == 20).any() else 'wall' if '石壁' in name else 'pool'
                split('core', 'mirror-' + water, q, b, c, liquid)
            keep = ~liquid & ~tiles & (mx[:, 2] > -0.4) & (size > 1.0e-8)
            if name == '红色盆花与树池':
                # Keep the source volume in the neighbourhood shadow bake.
                # Give the inset soil and dressed stones a shared precision grid.
                replaced, beds = library_beds(q, label, c, plants)
                keep &= ~replaced
                store('core', 'outer-planters', *beds)
            if fitted_curtains(o):
                keep &= ~fabric[m]
            if not keep.any():
                continue
            # Long strips and roofs are partitioned by triangle, never clipped.
            center = q.mean(1)
            ix = np.clip(((center[:, 0] + 246) // 54).astype('i'), 0, 9)
            iy = np.clip(((center[:, 1] - 10) // 50).astype('i'), 0, 4)
            cell = ix + iy * 10
            rgb = c.copy()
            floor = (mx[:, 2] < 0.35) & (kind != 9)
            rgb[floor, 3] += 32
            clear = (kind == 11) & keep
            if clear.any():
                house = o['house'] or ('arena' if '体育馆东门' in name else 'exterior')
                split('core', 'pane-' + house, q, b, rgb, clear)
                keep &= ~clear
            if concert_garden_wall(o):
                # Keep the curved brickwork, sills and frames on one precision
                # grid, even before local details arrive. The glass above uses
                # the same indoor/outdoor material switch as the side windows.
                rgb[label == '室内 · 砖浅', 3] = 1
                split('core', 'outer-concert', q, b, rgb, keep)
                continue
            # Long ground strips and the entire water's edge protect against
            # holes on the first frame. Fine cladding is purely additive.
            base = (size > 0.55) | ((kind == 2) & (size > 0.22))
            base |= floor & (
                (size > 0.14)
                | np.isin(
                    label,
                    [
                        'road',
                        'path',
                        'track',
                        'pitch',
                        'pitchL',
                        'pitchWear',
                        'courtB',
                        'courtR',
                        'court',
                        'softLine',
                        'whiteLine',
                    ],
                )
            )
            if o['col'] in ('涌泉池', '滴水壁', '碎心湖 · 拱桥', '广场铺装'):
                base |= size > 0.012
            # The fountain can be visible before any detail tiles arrive.
            if name.startswith('泰山石与金属'):
                split('core', 'outer-fountain', q, b, rgb, keep)
                continue
            if name == '合 · 场地基底':
                # The lawn is one continuous sheet of just 42 large triangles.
                # Keep shared edges on the same quantization grid. Splitting
                # them by centroid lets the sky show through diagonal cracks.
                split('core', 'outer-lawn', q, b, rgb, keep)
                continue
            if '湖面 ·' in name:
                base |= label == 'poolLip'
            mid = (size > 0.017) | ((kind == 2) & (size > 0.007)) | ((kind == 1) & (size > 0.008))
            if '田径场' == o['col'] or '球场' in name:
                mid |= size > 0.002
            if '石阶' in name or '道路' in o['col']:
                mid |= size > 0.002
            if words:
                mid |= (size > 0.001) if '屏显' not in name else False
            fine = (size > 0.00038) | ((size > 0.000064) & (mx[:, 2] < 4.5)) | words
            if '树冠' in name:
                fine &= size > 0.003
            if '筒瓦' in name or '斜瓦' in name:
                fine &= size > 0.003
            if '涌泉池' in o['col']:
                fine[:] = True
            for j in np.unique(cell[keep]):
                s = (cell == j) & keep
                suffix = str(j)
                split('core', 'outer-' + suffix, q, b, rgb, s & base)
                split('area-' + suffix, 'area-' + suffix, q, b, rgb, s & ~base & mid)
                split('near-' + suffix, 'near-' + suffix, q, b, rgb, s & ~base & ~mid & fine)
    setup_occlusion(blockers)
    split_dense_tiles()
    flush()


if __name__ == '__main__':
    plants = manifest['plants'].copy()
    yard(plants)
    for house in sorted({v['house'] for v in stations() if v.get('house')}):
        indoor(house)
    (directory / 'groups.json').write_text(
        json.dumps(dict(chunks=chunks, info=info, lod=lod), separators=(',', ':'))
    )
    (out / 'plants.json').write_text(json.dumps(plants, separators=(',', ':')))
