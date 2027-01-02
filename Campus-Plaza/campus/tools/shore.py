"""Compact the authored vegetation along the lakeside walk.

Store trees and shrubs once per source mesh. The two levels of detail use
the same placements. Each blade is fitted to one connected source leaf,
so neither edge-on cards nor branches joining adjacent plants are needed.
"""

import base64
import subprocess
from pathlib import Path

import numpy as np
from source import WORK, labels, materials

collections = {'J11·湖廊·' + k for k in ('岸丛', '汀步远景', '绿篱', '近树', '沿阶草', '椅后小院', '岸柳', '可隐藏·落叶')}


def shoreline(obj):
    return obj['col'] in collections


def indexed(p):
    # Vertices are copied from Blender coordinates, so matching positions
    # are exact. Never weld by a distance threshold across overlapping leaves.
    points, index = np.unique(p.reshape(-1, 3), axis=0, return_inverse=True)
    return points, index.reshape(-1, 3).astype('<u4')


def components(faces, n):
    # Label connected triangles by the smallest incident vertex number.
    parent = np.arange(n)
    while True:
        roots = parent[faces]
        if (roots == roots[:, :1]).all():
            return roots[:, 0]
        np.minimum.at(parent, roots.ravel(), np.repeat(roots.min(1), 3))
        parent = parent[parent]


def blades(p, m, budget, far, seed, palette=materials):
    points, faces = indexed(p)
    roots = components(faces, len(points))
    _, start, size = np.unique(roots, return_index=True, return_counts=True)
    order = np.argsort(roots, kind='stable')
    first = np.cumsum(size) - size
    rng = np.random.default_rng(seed)
    rank = rng.permutation(len(size))
    levels = []
    for limit, stretch in ((budget, 1.), (far, 1.35)):
        batch = []
        selected = rank < limit
        # Only a small width compensation is needed for the thinner LOD.
        scale = min(1.62, (max(1., len(size) / budget) ** .23) * stretch)
        for count in np.unique(size[selected]):
            ids = np.flatnonzero(selected & (size == count))
            items = order[first[ids, None] + np.arange(count)]
            pts = points[faces[items]].reshape(len(ids), -1, 3)
            center = pts.mean(1, keepdims=True)
            delta = pts - center
            # Use the actual tips and two opposite shoulders. Folding
            # about this rib retains the original pitch and curvature.
            axes = np.linalg.eigh(delta.transpose(0, 2, 1) @ delta)[1]
            coords = delta @ axes[:, :, 1:]
            width, length = coords.transpose(2, 0, 1)
            take = np.stack((length.argmin(1), width.argmin(1), length.argmax(1), width.argmax(1)), 1)
            rim = delta[np.arange(len(ids))[:, None], take] * scale + center
            tri = rim[:, [[0, 1, 2], [0, 2, 3]]].reshape(-1, 3, 3)
            normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
            ok = np.linalg.norm(normal, axis=1) > 1e-8
            rgb = np.repeat(palette[m[start[ids]]], 2, axis=0)
            rgb[:, 3] = 9
            batch.append((tri[ok], np.repeat(normal[ok, None], 3, 1), rgb[ok]))
        levels.append(combine(batch))
    return levels


def simplified(p, n, m, budgets, white=False, palette=materials):
    points, faces = indexed(p)
    raw = np.array([faces.size, len(points)], dtype='<u4').tobytes() + points.tobytes() + faces.tobytes()
    tool = Path(__file__).with_name('branches.mjs')
    result = subprocess.run(['node', str(tool), *map(str, budgets)], input=raw, capture_output=True, check=True)
    data = np.frombuffer(result.stdout, '<u4')
    normal = np.zeros_like(points)
    np.add.at(normal, faces.ravel(), n.reshape(-1, 3))
    normal /= np.maximum(1e-8, np.linalg.norm(normal, axis=1, keepdims=True))
    material = np.empty(len(points), m.dtype)
    material[faces.ravel()] = np.repeat(m, 3)
    parts = []
    for _ in budgets:
        count = int(data[0])
        indices = data[1:count+1].reshape(-1, 3)
        data = data[count+1:]
        q = points[indices]
        colors = palette[material[indices[:, 0]]]
        if white:
            # Per-vertex weathering keeps a continuous wash through
            # the fork. A per-triangle cutoff leaves sawtooth edges.
            height = q[:, :, 2] - points[:, 2].min()
            coat = np.clip((.92 - height) * 6.5, 0., 1.)[..., None]
            colors = np.repeat(colors[:, None, :], 3, axis=1)
            colors[:, :, :3] += coat * ([.43, .45, .41] - colors[:, :, :3])
        parts.append((q, normal[indices], colors))
    return parts


def combine(parts):
    return tuple(np.concatenate(cols) for cols in zip(*parts))


def templates(obj, p, n, m):
    name = obj['name']
    key = obj['key']
    willow = '近岸垂柳' in name
    winter = '冬树' in name
    shrub = '岸丛' in name or '篱' in name or obj['col'].endswith('绿篱')
    maple = '院槭' in name
    litter = '风积枯叶' in name or '灌下落叶' in name
    grass = '沿阶草' in name
    if not any((willow, winter, shrub, maple, litter, grass)):
        raise ValueError('Unclassified bank planting ' + name)
    leaf = np.array([s.endswith(('残黄', '晚绿', '深绿', '浅绿', '青绿', '银绿', '枯叶的色斑', '弧路残黄叶', '弧路越冬绿叶'))
                     or any(t in s for t in ('岸丛叶', '绿篱叶', '院槭叶', '沿阶草', '灌下落叶')) for s in labels])[m]
    budget = ((5800, 1470) if willow else (160, 50) if winter else (2800, 625) if maple else
              (230, 46) if grass else (2650, 550) if litter else (1450, 260))
    if not leaf.any():
        raise ValueError('No leaf triangles for ' + name)
    light, distant = blades(p[leaf], m[leaf], *budget, key)
    if grass or litter:
        yield 'floor', light, distant, 6, 'branch'
        return
    wood = ~leaf
    if winter:
        wood &= ~np.isin(labels[m], [s for s in labels if s.endswith(('细芽', '小冬芽'))])
    budget = (8200, 2200) if willow else (5400, 1240) if winter else (2100, 560) if maple else (890, 150)
    trunk, stem = simplified(p[wood], n[wood], m[wood], budget, willow or winter)
    if willow or winter:
        group = 'willows' if willow else 'trees'
        yield group, trunk, stem, 13, 'trunk'
        yield group, light, distant, 13, 'branch'
    else:
        yield 'maples' if maple else 'hedges', combine([light, trunk]), combine([distant, stem]), 8, 'branch'


def grass_points():
    # Nine bytes per clump. XYZ cover the model bounds at millimetre
    # precision, with original heading, width, height and lean.
    src = np.load(WORK / 'lawn.npy')
    lo, hi = src.min(0), src.max(0)
    def encode(i, limit):
        return np.rint((src[:, i] - lo[i]) * limit / max(1.e-6, hi[i] - lo[i])).astype('u2')
    xy = np.column_stack([encode(i, 65535) for i in (0, 1)]).astype('<u2').view('u1')
    other = np.column_stack((encode(2, 255), encode(5, 255), encode(6, 15) * 16 + encode(8, 15),
                             encode(3, 15) * 16 + encode(4, 15))).astype('u1')
    # Two small tufts for the paver joints and two larger ones for open
    # grass. Retain the original bends and angles on each sampled blade.
    templates = []
    ids = np.empty(len(src), dtype='u1')
    with np.load(WORK / 'tufts.npz') as meshes:
        for small in (True, False):
            keys = [k for k in meshes if (len(meshes[k]) < 60) == small]
            for j, key in enumerate(keys):
                ids[src[:, 9] == int(key)] = (0 if small else 2) + j % 2
            for key in keys[:2]:
                mesh = meshes[key]
                count = 5 if small else 38
                sample = mesh[np.linspace(0, len(mesh)-1, count, dtype=int)].copy()
                for a in [0, 2]:
                    half = (sample[:, a] - sample[:, a+1]) * .42
                    sample[:, a] += half
                    sample[:, a+1] -= half
                templates.append(np.rint(sample.reshape(-1, 3)[:, [0, 2, 1]] * [10000, 10000, -10000]).astype(int).tolist())
    data = np.column_stack((xy, other, ids))
    return dict(lo=np.round(lo.astype(float), 5).tolist(), hi=np.round(hi.astype(float), 5).tolist(),
                templates=templates, points=base64.b64encode(data).decode())


def grove(obj, mesh, p, n, m):
    """Fit individual leaves in r17's repeated woodland and bamboo meshes.

    Without instancing the two clusters beside the wooden walk alone
    would duplicate some 35 million triangles into the street tiles.
    """
    name = obj['name']
    key = obj['key']
    orchard = mesh.startswith('J9·湖廊·草坪口叶片·')
    group = 'orchard' if orchard else 'pavilion'
    if orchard or mesh.startswith(('J9·湖廊·廊侧·', 'J9·湖廊·亭径沿阶草')):
        leaves = ~np.isin(labels[m], ['J9·湖廊·木廊细枝', 'J9·湖廊·木廊青梗'])
        budget = (220, 45) if (~leaves).any() else (65, 11)
        close, far = blades(p[leaves], m[leaves], *budget, key)
        if not leaves.all():
            # Keep the actual veins at the centre of the spray. On the
            # longest twigs each end of the branch meets its own leaves.
            stems, _ = simplified(p[~leaves], n[~leaves], m[~leaves], (122, 32))
            close = combine([close, stems])
        return group, close, far, 8, 'branch'
    if name.startswith('J9·湖廊·草坪冬枝') or name in ('J9·湖廊·草坪白干常绿树骨架','J9·湖廊·林下·二次分枝'):
        part = 'orchard' if '草坪' in name else group
        wood = ~np.isin(labels[m], ['J9·湖廊·草坪小芽'])
        high, low = simplified(p[wood], n[wood], m[wood], (4100, 1080))
        return part, high, low, 14, 'trunk'
    if name in ('J9·湖廊·竹梢窄叶', 'J9·湖廊·石阶与汀步边的卷叶'):
        bamboo = '竹梢' in name
        mask = labels[m] != 'J9·湖廊·细小叶梗'
        high, low = blades(p[mask], m[mask], *( (9900, 2800) if bamboo else (4700, 880) ), key)
        return 'orchard', high, low, 12, 'branch'
    if name.startswith('J13·国际部·竹梢与细叶'):
        leaf = np.char.startswith(labels[m], 'J13·竹叶')
        high, low = blades(p[leaf], m[leaf], 6200, 1250, key)
        sticks, twigs = simplified(p[~leaf], n[~leaf], m[~leaf], (5200, 900))
        return 'bamboo', combine([high, sticks]), combine([low, twigs]), 15, 'branch'
    if name == 'J13·国际部·逐节青竹与箨环':
        mask = labels[m] != 'J13·竹节细环'
        high, low = simplified(p[mask], n[mask], m[mask], (21000, 5200))
        return 'bamboo', high, low, 14, 'branch'
    return None
