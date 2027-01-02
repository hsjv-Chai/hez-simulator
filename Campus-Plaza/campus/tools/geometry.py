"""Partition the composite into a campus shell, outdoor details and the selected interiors.

Coordinates in the source are east / north / up in metres. Web output is
east / up / south. The positions of signs, room fixtures and vegetation
come from the same scene as the collision data and walking cameras.
"""

import ctypes as ct
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from finish_rules import tagged
from panels import names as panels
from planters import library_beds
from render import stations
from shore import blades, components, grass_points, grove, indexed, shoreline, simplified, templates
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
regions = {}
fast = '--preview' in sys.argv
fabric = np.isin(labels, ['室内 · 浅灰帘', '室内 · 纱帘', 'J4·杏灰棉帘'])

painted = tagged(labels, materials)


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
    precision = 100000 if group.startswith('sign-') else 2500
    key = np.column_stack(
        [np.rint(p * precision), np.rint(n * 127), np.repeat(color, stride, axis=0)]
    ).astype('<i4')
    _, index, ids = np.unique(key.view('V40').ravel(), return_index=True, return_inverse=True)
    p, n, c = p[index], n[index], c[index // stride].copy()
    if not fast and (group != 'city' and not name.startswith(('mirror', 'glass', 'green', 'inst'))):
        # Large pavement triangles use the independent irradiance map. Use the
        # same contact shading at the boundaries of neighbouring chunks.
        kind = c[:, 3] % 64
        mask = (kind < 32) & ~np.isin(kind, [9, 11, 12, 22, 23])
        if mask.any():
            a = np.ascontiguousarray(p[mask])
            b = np.ascontiguousarray(n[mask])
            occlusion = np.ones(len(a), 'f')
            lib.shade(
                len(a),
                a.ctypes.data,
                b.ctypes.data,
                occlusion.ctypes.data,
                0.88 if group.startswith(('room-', 'detail-')) else 1.75,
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
        if group in regions:
            chunks[group]['bounds'] = regions[group]
        print(group, len(names), chunks[group]['faces'], flush=True)
    groups.clear()


def split_dense_tiles():
    # Subdivide by actual location until each detail request is small.
    # Leaf keys encode successive quadrants, as in stream.bounds().
    def divide(name, parts, x, y, w, h, depth):
        if depth == 6 or sum(len(p) for p, _, _ in parts) <= 64000:
            groups[name][name].extend(parts)
            return
        w /= 2
        h /= 2
        children = defaultdict(list)
        for p, n, c in parts:
            mid = p.mean(1)
            quadrant = (mid[:, 0] >= x+w) + (mid[:, 1] >= y+h)*2
            for k in np.unique(quadrant):
                take = quadrant == k
                children[k].append((p[take], n[take], c[take]))
        for k, values in children.items():
            divide(name+'-'+str(k), values, x+(k%2)*w, y+(k//2)*h, w, h, depth+1)

    for name in list(groups):
        if name.startswith('near-'):
            j = int(name.split('-')[1])
            parts = groups.pop(name)[name]
            divide(name, parts, -246 + 54 * (j % 10), 10 + 50 * (j // 10), 54, 50, 0)


def region(q):
    lo, hi = q.min(axis=(0, 1)), q.max(axis=(0, 1))
    return [round(float(v), 2) for v in (*lo[:2], *hi[:2], lo[2], hi[2])]


def room_details(house, fine, limit=72000):
    # Sort only for the cut. Restore source order within a piece, so the
    # encoder can still share vertices across successive wall panels.
    q, b, c = [np.concatenate(vals) for vals in zip(*fine)]
    centers = q.mean(1)
    centers[:, 2] *= 6  # Prefer storey boundaries over cuts along a corridor.

    def partition(ids, suffix):
        if len(ids) > limit:
            coords = centers[ids]
            axis = coords.std(0).argmax()
            mid = len(ids) // 2
            order = ids[np.argpartition(coords[:, axis], mid)]
            partition(order[:mid], suffix + '0')
            partition(order[mid:], suffix + '1')
            return
        name = 'detail-' + house + '-' + suffix
        ids.sort()
        points = q[ids]
        regions[name] = region(points)
        store(name, 'inside-' + name, points, b[ids], c[ids])

    partition(np.arange(len(q)), '1')


def play_balls(p, n, m):
    # Each coloured ball was modelled independently. Their centre, scale,
    # colour and two original tessellations fit into a few instanced draws.
    _, faces = indexed(p)
    roots = components(faces, int(faces.max()) + 1)
    _, first, counts = np.unique(roots, return_index=True, return_counts=True)
    section = 'detail-international-play'
    regions[section] = region(p)
    for count in np.unique(counts):
        for material in np.unique(m[first[counts == count]]):
            starts = first[(counts == count) & (m[first] == material)]
            ids = starts[:, None] + np.arange(count)
            assert (roots[ids] == roots[starts, None]).all() and (m[ids] == material).all()
            box = p[ids].reshape(len(ids), -1, 3)
            extent = np.ptp(box, axis=1)
            center = (box.min(axis=1) + box.max(axis=1)) / 2
            matrix = np.zeros((len(starts), 3, 4))
            matrix[:, range(3), range(3)] = extent / extent[0]
            matrix[:, :, 3] = center
            name = f'inst-ball-{count}-{material}'
            info[name] = dict(matrices=matrix.round(5).reshape(-1, 12).tolist(), fixed=True)
            keep = ids[0]
            store(section, name, p[keep] - center[0], n[keep], painted[m[keep]])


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


def cast_iron(key, q, b, c, label):
    # The two teaching wings have hundreds of three-lobed castings.
    # Thin details disappear under area filtering. Extract one casting
    # per floor and recover each instance's width and centre from source.
    lobes = label == 'J6·廊材·三瓣铸花'
    veins = label == 'J6·廊材·花脉'
    parts = []
    for data in (q, b, c):
        shape = data.shape[1:]
        a = data[lobes].reshape(-1, 366, *shape)
        d = data[veins].reshape(-1, 72, *shape)
        parts.append(np.concatenate([a, d], axis=1))
    box = parts[0].reshape(len(parts[0]), -1, 3)
    size = np.ptp(box, axis=1)
    center = box.min(axis=1) + size * 0.5
    shape = parts[0][0] - center[0]
    if size.max() > .32 or size.min() < .001:
        raise ValueError('Check trefoil pitch and mesh order')
    matrix = np.zeros((len(center), 3, 4))
    matrix[:, range(3), range(3)] = size / size[0]
    matrix[:, :, 3] = center
    name = 'inst-trefoil-' + str(key)
    group = 'area-' + ('14' if center[0, 1] < 110 else '24')
    info[name] = dict(matrices=matrix.round(5).reshape(-1, 12).tolist(), reach=5.5, limit=29)
    close = (shape, parts[1][0], parts[2][0])
    far = cluster(*close, 0.029)
    store(group, name, *close)
    store(group, name + '-far', *far)
    lod[name] = [len(center), len(shape), len(far[0])]
    return lobes | veins


def tower_foliage(o, p, n, m):
    # Preserve the curve of the potted leaves, without the individual
    # millimetre veins. The narrow exterior camphor spray uses folded leaves.
    name = o['name']
    if name == 'J5·窗外·旧樟侧枝':
        leaves = materials[m, 3] == 9
        wood, _ = simplified(p[~leaves], n[~leaves], m[~leaves], (3700, 1200))
        tips, _ = blades(p[leaves], m[leaves], 3100, 710, 216)
        return (wood, tips)
    if '白盆' in name or '攀缘绿植' in name:
        keep = ~np.char.endswith(labels[m], '叶脉')
        plant, _ = simplified(p[keep], n[keep], m[keep], (5100, 1650), palette=painted)
        return (plant,)
    return ()


def tower_cords(p, m):
    # Keep three evenly spaced points on every third ring. The new binding
    # cord has seven sides, while the net itself still has six.
    points, faces = indexed(p)
    roots = components(faces, len(points))
    _, starts, counts = np.unique(roots, return_index=True, return_counts=True)
    ropes, shading, colors = [], [], []
    sides = [[0, 1, 4], [0, 4, 3], [1, 2, 5], [1, 5, 4], [2, 0, 3], [2, 3, 5]]
    for start, count in zip(starts, counts):
        if count < 32:
            continue
        width = next((s for s in (6, 7) if (count + 4) % (2*s) == 0
                      and faces[start + 2*(s-1), 1] == faces[start, 0]), None)
        if not width:
            continue
        caps = 2 * (width - 2)
        strip = faces[start:start+count-caps].reshape(-1, width, 2, 3)
        lo, hi = strip[:, :, 0, 0], strip[:, :, 1, 2]
        if not np.array_equal(hi[:-1], lo[1:]) or not np.array_equal(strip[:, :, 0, 1], np.roll(lo, -1, axis=1)):
            continue
        ids = np.linspace(0, len(lo), max(2, round(len(lo) / 3) + 1)).round().astype(int)
        rings = points[np.vstack([lo, hi[-1]])[ids]]
        center = rings.mean(axis=1, keepdims=True)
        radial = rings[:, [0, 2, round(2*width/3)]] - center
        for data, output in ((center + radial * 1.2, ropes), (radial, shading)):
            band = np.concatenate([data[:-1], data[1:]], axis=1)
            output.append(band[:, sides].reshape(-1, 3, 3))
        colors.append(np.repeat(materials[m[start]][None, :], len(ropes[-1]), axis=0))
    return np.concatenate(ropes), np.concatenate(shading), np.concatenate(colors)


def tower_outline(o, p, n, m, group):
    # Keep the furniture and guard silhouettes with the walkable floor.
    # Their final meshes arrive separately. An empty room with baked shadows
    # and invisible obstacles is particularly confusing on a slow connection.
    name = o['name']
    if o['col'].endswith('楼梯下休息区'):
        section = 'tower-lounge'
        if '白盆' in name or '攀缘绿植' in name:
            keep = ~np.char.endswith(labels[m], '叶脉')
            p, n, m = p[keep], n[keep], m[keep]
            budget = 1100
        elif name.endswith('展牌'):
            # The thin contrasting lines are part of the illustration.
            return group
        else:
            budget = 600 if name.endswith('茶几') else 1450
        (q, b, c), _ = simplified(p, n, m, (budget, 500), palette=painted)
    elif name.endswith(('柔性绳网', '穿绳与收口', '出口活动网片')):
        section = 'tower-net'
        q, b, c = tower_cords(p, m)
    else:
        return group
    store(group, 'fallback-' + section, world(q, o), normals(b, o), c)
    return section


def indoor(house):
    group = 'room-' + house
    blockers = []
    fine = []
    for key, obs in placed.items():
        if not any(o['house'] == house for o in obs):
            continue
        p, n, m = load(key)
        c = painted[m]
        kind = materials[m, 3]
        obs = [o for o in obs if o['house'] == house]
        a = area(p)
        large = (a > 0.021) & ~np.isin(kind, [11, 12, 21])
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
        usable = (a > 1.0e-8) & (kind != 21)
        if not usable.any():
            continue
        if len(obs) >= 4 and len(obs) * len(p) > 4000 and not np.any(kind == 11):
            instance(key, obs, p[usable], n[usable], c[usable], group)
            continue
        for o in obs:
            section = tower_outline(o, p, n, m, group) if house == 'tower' else group
            if house == 'tower' and (foliage := tower_foliage(o, p, n, m)):
                for points, shading, shade in foliage:
                    store('tower-lounge', 'inside-tower-lounge', world(points, o), normals(shading, o), shade)
                continue
            q, b = world(p, o), normals(n, o)
            if o['name'] == 'J14·C·彩色海洋球':
                play_balls(q, b, m)
                continue
            split(group, 'glass-' + house, q, b, c, usable & (kind == 11))
            # Never remove a fine detail from a sign or a converging frame.
            keep = usable & (kind != 11)
            if house != 'tower' and len(p) > 16000 and not any(x in o['name'] for x in ('字', '标', '案')):
                keep &= a > 0.000054
            if house in ('international', 'concert', 'dafu'):
                small = keep & (a < (0.006 if house == 'international' else 0.001))
                if small.any():
                    fine.append((q[small], b[small], c[small]))
                    keep &= ~small
            suffix = house if section == group else section
            split(section, 'inside-' + suffix, q, b, c, keep)
    setup_occlusion(blockers)
    if fine:
        room_details(house, fine)
    flush()


def plant_region(kind, points, obs):
    # In r17 many templates are unique to a short section of the shore.
    # Bucket by the actual transformed positions and keep the complete
    # footprint, including the crowns and all copies of the same plant.
    name = 'leaves-' + kind
    if kind not in ('orchard', 'pavilion', 'hedges', 'trees'):
        return name
    lo, hi = points.min((0, 1)), points.max((0, 1))
    mat = np.array([o['matrix'] for o in obs])
    mid = mat[:, :, :3] @ ((lo+hi) * .5) + mat[:, :, 3]
    span = np.abs(mat[:, :, :3]) @ ((hi-lo) * .5)
    x, y = np.mean(mid, axis=0)[:2]
    group = name + '-' + str(int((x+246)//24) + 20 * int(y//24))
    low = np.min(mid-span, axis=0)
    high = np.max(mid+span, axis=0)
    if group in regions:
        a,b,c,d = regions[group]
        low[:2] = np.minimum(low[:2], [a,b])
        high[:2] = np.maximum(high[:2], [c,d])
    regions[group] = [round(float(v), 2) for v in (*low[:2], *high[:2])]
    return group


def yard(plants):
    blockers = []
    for key, obs in placed.items():
        obs = [o for o in obs if is_shell(o)]
        if not obs or obs[0]['name'] in panels:
            continue
        p, n, m = load(key)
        variant = grove(obs[0], mesh_names[key], p, n, m)
        if variant or shoreline(obs[0]):
            pairs = [variant] if variant else templates(obs[0], p, n, m)
            for k, (kind, close, far, reach, material) in enumerate(pairs):
                batch = plant_region(kind, p, obs)
                node = 'inst-shore-%d-%d' % (key, k)
                info[node] = dict(matrices=np.round(np.array([o['matrix'] for o in obs]), 5).reshape(-1, 12).tolist(),
                                  reach=reach, surface=material)
                store(batch, node, *close)
                if len(far[0]) < len(close[0]) * 0.9:
                    store(batch, node + '-far', *far)
                lod[node] = [len(obs), len(close[0]), len(far[0])]
            continue
        if obs[0]['col'] == 'J11·湖廊·园石' and len(p) > 12000:
            # A centimetre-scale error bound keeps the silhouettes of the
            # original striated stones without streaming every fissure.
            (p, n, _), _ = simplified(p, n, m, (6000, 1100))
            m = np.full(len(p), m[0], dtype=m.dtype)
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
        artwork = name.startswith(('J9·', 'J11·', 'J13·')) and any(
            phrase in name for phrase in ('家长提示', '提示牌', '导览', '铜牌', '金属牌', '展板题头',
                                        '楹联', '廊柱牌', '金牌之路', '铜匾', '题字', '印字',
                                        '外题', '内题', '西路数字', '檐下金字', '横幅校徽'))
        # Retain roof planes, ridges and eaves. Derive tile roll shading in
        # metric coordinates, instead of streaming a million tiny cylinders.
        tiles = np.isin(label, ['tileMain', 'tileShade', 'tileSun', 'tileCut', 'tileBack'])
        if tiles.any():
            c[label == 'tileShadow'] = [0.128, 0.126, 0.121, 7]
        if any(s in name for s in ('廊后竹丛', '花槽草本', '湖畔修剪花木')):
            group = 'leaves-' + ('south' if '花槽草本' in name else 'lake')
            instance(key, obs, p, n, c, group)
            continue
        if name == 'J0·看台 | 树池球灌':
            # Also used behind the stands and along the north road.
            # Keep plants in the same local tile in a single draw.
            copies = defaultdict(list)
            for o in obs:
                x, y = np.array(o['matrix'])[:2, 3]
                cell = int((x+246)//54) + int((y-10)//50)*10
                copies[cell].append(o)
            for cell, plants_in_cell in copies.items():
                instance(str(key)+'-'+str(cell), plants_in_cell, p, n, c, 'area-'+str(cell))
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
                solids = (size > 0.045) & ~np.isin(kind, [5, 8, 9, 11, 20, 24]) & ~tiles
                if solids.any():
                    blockers.append(q[solids])
            liquid = (kind == 5) | (kind == 20)
            if liquid.any():
                water = 'lake' if (kind == 20).any() else 'wall' if '石壁' in name else 'pool'
                split('core', 'mirror-' + water, q, b, c, liquid)
            keep = ~liquid & ~tiles & (mx[:, 2] > -0.4) & (size > (1.0e-12 if artwork else 1.0e-8))
            if name.startswith('J6·') and name.endswith('三瓣铁花与扶手'):
                keep &= ~cast_iron(key, q, b, painted[m], label)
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
            meadow = name == 'J9·湖廊·长凳下面的起伏草坡'
            if meadow:
                # One material and one light field for the whole hill. A
                # per-triangle altitude cutoff leaves a staircase in sunlight.
                floor[:] = True
                rgb[:, 3] = 16
            rgb[floor, 3] += 32
            rgb[:, 3] += painted[m, 3] - materials[m, 3]
            clear = (kind == 11) & keep
            if clear.any():
                house = o['house'] or ('arena' if '体育馆东门' in name else 'exterior')
                split('core', 'pane-' + house, q, b, rgb, clear)
                keep &= ~clear
            if artwork and keep.any():
                # Keep the fine strokes and their plate together. A separate
                # quantization range avoids welding thin strokes to the wall.
                group = 'sign-' + str(key)
                if len(obs) != 1:
                    raise ValueError('Repeated sign ' + name)
                regions[group] = region(q[keep])
                split(group, group, q, b, rgb, keep)
                continue
            if name == 'J9·湖廊·内收灰石墙与挑檐下砖带':
                # The stone cladding is a separate skin. Keep the structural
                # wall behind it with the seven clerestory windows, including
                # the original openings for the cellar grilles.
                backing = keep & np.isin(label, ['J9·湖廊·园侧石材暗缝', 'J9·湖廊·暖灰缝'])
                split('core', 'outer-dado', q, b, rgb, backing)
                keep &= ~backing
            if name in ('J9·湖廊·梯下门道与石柱脚', 'J9·湖廊·底层百叶风机与竖栅窗'):
                split('core', 'outer-recess', q, b, rgb, keep)
                continue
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
            if o['col'] in ('涌泉池', '滴水壁', '碎心湖 · 拱桥', '广场铺装') or name.startswith('桥面 ·'):
                base |= size > 0.012
            # The fountain can be visible before any detail tiles arrive.
            if name.startswith('泰山石与金属'):
                split('core', 'outer-fountain', q, b, rgb, keep)
                continue
            if name == 'J11·湖廊·东口弧顶与台基':
                # Floor and roof are fans of long, thin triangles sharing a
                # pivot. Separate quantization bounds on neighbouring tiles
                # open radial cracks and can drop the narrowest wedges.
                continuous = keep & np.isin(label, ['J11·湖廊·廊下暖灰火烧面', 'J11·湖廊·廊底粉白灰浆', 'ivory', 'roofLight'])
                split('core', 'outer-arcade', q, b, rgb, continuous)
                keep &= ~continuous
            if name in ('场地基底', '合 · 场地基底'):
                # The lawn is one continuous sheet of 12 large triangles.
                # Keep shared edges on the same quantization grid. Splitting
                # them by centroid lets the sky show through diagonal cracks.
                split('core', 'outer-lawn', q, b, rgb, keep)
                continue
            if '湖面 ·' in name:
                base |= label == 'poolLip'
            mid = (size > 0.017) | ((kind == 2) & (size > 0.007)) | ((kind == 1) & (size > 0.008))
            if meadow:
                mid[:] = True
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
            if name.startswith(('J9·湖廊·', 'J11·湖廊·', 'J8·橱窗', 'J13·国际部·', 'J14·')):
                # Retain handles, scale models, exhibit lettering and
                # stair nosings even when seen on edge.
                # Dense vegetation is filtered as individual sprigs. Keep
                # fine architectural relief and lettering at reading range.
                if not any(t in name for t in ('丛', '麦冬', '绿篱', '花木', '冬草', '掌状叶', '沿阶草')):
                    fine |= size > 0.00001
            for j in np.unique(cell[keep]):
                s = (cell == j) & keep
                suffix = str(j)
                split('area-' + suffix, 'glass-display-' + suffix, q, b, rgb, s & (kind == 24))
                s &= kind != 24
                shell = s & base
                if j % 10 < 2:
                    # Keep roofs, major walls, glazing and road surfaces in
                    # the shadow caster. The remaining western faces form
                    # one small additive layer for western and aerial views.
                    west = shell & (size < 14) & ~floor
                    split('west-shell', 'outer-west-' + suffix, q, b, rgb, west)
                    shell &= ~west
                split('core', 'outer-' + suffix, q, b, rgb, shell)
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
    (out / 'lawn.json').write_text(json.dumps(grass_points(), separators=(',', ':')))
