# SPDX-License-Identifier: GPL-3.0-or-later
"""Create sixteen pairs of vector diagrams from the chosen model meshes."""
from pathlib import Path
import json
import math
import sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import shapely as shp
import lines as cad
W, H = (1100, 500)
SELECTION = json.loads(Path(__file__).with_name('selection.json').read_text('utf-8'))


def source(k):
    """Read only the preselected public model components."""
    with np.load(mesh_dir / (k + '.npz'), allow_pickle=False) as mesh:
        for ix, label in SELECTION[k]['parts'].items():
            yield (int(ix), label, mesh['v' + ix], mesh['f' + ix], mesh['s' + ix])


def props(k):
    specs = {
        'stand': [1, 0.77, 0.37],
        'canopy': [1, 0.6, 0.42],
        'zhongyun': [-0.9, -1, 0.25],
        'pool': [-1, -0.49, 0.34],
        'music-hall': [1, 0.18, 0.33],
        'gate': [0.95, -1, 0.47],
        'gym': [0.97, -1, 0.21],
        'dafu': [0.6, -1, 0.19],
    }
    return specs[k]


def parts(k):
    """Select material slots, open the classroom cutaway and weld duplicate mesh vertices."""
    for ix, n, x, t, m in source(k):
        if k == 'gate' and ix == 12:
            keep = m == 0
            t = t[keep]
            m = m[keep]
        if k == 'zhongyun' and ix == 2:
            keep = x[t, 0].mean(1) > 3
            t = t[keep]
            m = m[keep]
        if k == 'stand' and ix == 44:
            keep = np.isin(m, [0, 2])
            t = t[keep]
            m = m[keep]
        if k == 'pool' and ix == 24:
            keep = m != 3
            t = t[keep]
            m = m[keep]
        if k == 'zhongyun' and ix in range(24, 120):
            keep = np.isin(m, [0, 1, 4] if ix < 72 else [0, 1, 2])
            t = t[keep]
            m = m[keep]
        if not len(t):
            continue
        v, ix1, inv = np.unique(np.rint(x[t.flat] * 100000.0).astype('i4'), axis=0, return_index=True, return_inverse=True)
        x = x[t.flatten()[ix1]]
        t = inv.reshape((-1, 3))
        mask = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])
        t = t[mask]
        m = m[mask]
        if len(t):
            yield (ix, n, x, t, m)


def project(k):
    """Project into 1100 by 500 drawing units and keep visible line intervals."""
    objs = list(parts(k))
    view = cad.view(props(k))
    pp = [x @ view for _, _, x, *_ in objs]
    lo = np.min([a.min(0) for a in pp], 0)
    hi = np.max([a.max(0) for a in pp], 0)
    gain = min(0.882 * W / (hi - lo)[0], 0.872 * H / (hi - lo)[1])
    offset = np.array([W / 2, H / 2, 0]) - (lo + hi) * gain / 2
    nd = []
    groups = []
    S = []
    L = []
    T = []
    for (ix, n, x, f, mat), q in zip(objs, pp):
        p = q * gain + offset
        e, typ = cad.edges(p, f, mat, crease=33)
        S.append(p[e])
        L.append(typ + 10 * ix)
        T.append(p[f])
        nd.append((ix, n, p, f, mat, x))
    table = cad.triangles(np.concatenate(T))
    s = np.ascontiguousarray(np.concatenate(S))
    l = np.ascontiguousarray(np.concatenate(L))
    vis = cad.visible(s, l, table, 12, 1.3)
    lines = np.array(vis).reshape((-1, 5))
    print(k, 'geometry', len(objs), 'triangles', len(table), 'visible', len(lines), flush=True)
    return (nd, lines, np.c_[s[:, 0, :2], s[:, 1, :2], l], view * gain, offset)


def groups(k):
    """Group numbers are stable references to slots in selection.json."""
    return {
        'stand': {'body': [9, 43, 44, 107, 109, 113, 115, 116, 1, 2], 'roof': [77], 'shade': [44], 'accent': [115], 'screen': [109]},
        'canopy': {'body': [0], 'roof': [], 'shade': []},
        'zhongyun': {'body': [1, 2, 4, 5], 'roof': [1], 'shade': [18, 19, 20, 21], 'accent': [23]},
        'pool': {'body': [20, 21, 22, 23, 28, 29], 'roof': [24], 'shade': [25], 'accent': [21]},
        'music-hall': {'body': [0, 18, 19, 27, 34, 35, 42, 43, 54, 57], 'roof': [55], 'shade': [20, 21, 22, 23, 24, 25, 26], 'accent': [21, 22]},
        'gate': {'body': [0, 1, 12], 'roof': [], 'shade': [2, 3, 4, 5, 6, 7, 8, 9, 10, 11], 'accent': [0, 12]},
        'gym': {'body': [0, 105, 108, 117, 118, 121, 130, 133, 134, 136], 'roof': [133], 'shade': [121], 'accent': [130]},
        'dafu': {'body': [0, 92, 96, 97, 103, 104, 108, 109, 124, 125, 127, 128], 'roof': [96, 103, 125], 'shade': [109], 'accent': [125]},
    }[k]


def ring(v):
    a = np.rint(np.asarray(v)).astype(int)
    return 'M' + ' '.join(('%d %d' % (x, y) for x, y in a[:-1])) + 'Z'


def area(q, eps=1.4, minArea=88):
    if q.is_empty:
        return ''
    out = []
    for s in shp.get_parts(q.simplify(eps)):
        if s.geom_type != 'Polygon' or s.area < minArea:
            continue
        out.append(ring(s.exterior.coords))
    return ''.join(out)


def footprint(p, f):
    """Build the translucent tint from the hull of each connected piece."""
    g = coo_matrix((np.ones(2 * len(f)), (f[:, :2].ravel(), f[:, 1:].ravel())), shape=(len(p), len(p)))
    n, lab = connected_components(g, directed=False)
    j = np.argsort(lab)
    polys = []
    for pts in np.split(p[j, :2], np.nonzero(np.diff(lab[j]))[0] + 1):
        if len(pts) < 3 or np.prod(np.ptp(pts, axis=0)) < 15:
            continue
        hull = shp.convex_hull(shp.multipoints(pts))
        if hull.area > 10:
            polys.append(hull)
    return shp.union_all(polys)


def shapes(k, objs):
    bowls = groups(k)
    if k == 'stand':
        bowls['roof'] = [i for i, n, *_ in objs if '卷边铝板' in n]
    fg = {}
    for ix, n, p, f, m, x in objs:
        if not any((ix in ids for ids in bowls.values())):
            continue
        if k == 'stand' and ix == 115:
            f = f[x[f][:, :, 1].mean(1) > 162]
        if k == 'stand' and ix == 109:
            f = f[m == 1]
        if k == 'gate' and ix == 0:
            f = f[(m == 3) | (m == 4) | (m == 1)]
        if k == 'pool' and ix == 25:
            f = f[m == 1]
        if k == 'pool' and ix == 21:
            f = f[(m == 7) | (m == 8) | (m == 1) | (m == 10)]
        if k == 'gate' and ix == 12:
            fg[ix] = shp.convex_hull(shp.multipoints(p[f.ravel(), :2]))
        else:
            fg[ix] = footprint(p, f)
    marks = {}
    for label, ids in bowls.items():
        u = shp.union_all([fg[ix] for ix in ids if ix in fg])
        marks[label] = area(u, 1.1 if label == 'accent' else 1.5, 38 if label == 'accent' else 72)
    return marks


def thin(lines, cut=4.0, spacing=1.8, maximum=1100):
    """Thin neighboring strokes by screen location and angle, prioritizing long contours."""
    d = lines[:, 2:4] - lines[:, :2]
    lengths = np.linalg.norm(d, axis=1)
    m = (lengths > cut) & (lengths < 1800)
    ids = np.where(m)[0]
    ids = ids[np.argsort(-lengths[ids] * (1 + 0.075 * (lines[ids, 4] % 10)), kind='stable')]
    raster = np.zeros((6, 600, 1400), bool)
    chosen = []
    for i in ids:
        a, b = lines[i, :4].reshape(2, 2)
        L = lengths[i]
        if tuple(a) > tuple(b):
            a, b = (b, a)
        theta = (np.arctan2(*(b - a)[::-1]) + math.pi / 2) / math.pi
        j = round(6 * theta) % 6
        t = np.linspace(0.06, 0.94, int(min(108, max(3, L / (spacing * 1.7)))))
        points = (a + t[:, None] * (b - a)) / spacing
        x, y = np.rint(points).astype(int).T
        clear = ~raster[j, y, x]
        if clear.mean() < 0.4:
            continue
        raster[j, y, x] = True
        chosen.append([*a, *b, lines[i, 4], L])
        if len(chosen) >= maximum:
            break
    return np.array(chosen).reshape((-1, 6))


def paths(lines):
    return ''.join(('M%d %dL%d %d' % tuple(v) for v in np.rint(lines[:, :4]).astype(int)))


def primary(k):
    objects, lines, all_lines, A, z = project(k)
    graphic(k, lines, all_lines, shapes(k, objects), A, z)

# Secondary views: model group, eye, clipping box, bodies, roof, tint and accent.
specs = {
    'west-campus': ('west', [0.86, -1, 0.13], (-209.0, 43.1, -0.25, -184, 66, 7.73), [6899, 6937, 7025, 7037, 7038, 7034, 7036], [7039], [7038], [7034, 7036]),
    'heqin': ('heqin', [0.47, -1, 0.17], (119.0, 204.0, -0.18, 175.0, 215.0, 21.48), [0, 34, 432, 434], [], [1, 3, 5, 7, 9], [433]),
    'dorm-1': ('dorm1', [0.39, -1, 0.188], (-46, 192, -0.25, -23.6, 204, 8.34), [0, 1, 270], [269], [62, 65, 82, 99, 100, 103], [269, 99]),
    'dorm-2': ('dorm2', [0.39, -1, 0.188], (-1.3, 197.5, -0.25, 20.8, 205, 8.34), [0, 1, 280, 281, 282], [279], [18, 19, 39, 40, 41], [279, 39]),
    'canteen': ('canteen_n', [0.86, 1, 0.25], None, [0, 109], [109], [125], [50, 57, 59, 72]),
    'xiwen': ('xw', [0.44, -1, 0.21], None, [0, 176, 181, 185], [181], [176], [185]),
    'qianning': ('laboratory', [0.39, -1, 0.21], None, [0], [], [], [1, 3]),
    'office': ('office', [0.38, -1, 0.21], None, [0, 127, 128], [127], [], [96, 109, 122]),
}


def clipping(X, F, M, box):
    """Clip triangles before projection to avoid stray diagonal strokes at the boundary."""
    a, b = np.array(box, dtype=float).reshape(2, 3)
    T = X[F]
    keep = ((T.max(1) >= a) & (T.min(1) <= b)).all(1)
    F = F[keep]
    M = M[keep]
    T = T[keep]
    inside = ((T.min(1) >= a) & (T.max(1) <= b)).all(1)
    append = []
    labels = []
    for poly, mat in zip(T[~inside], M[~inside]):
        p = list(poly)
        for j in range(3):
            if not p:
                break
            for h, sg in [(a[j], 1), (b[j], -1)]:
                if not p:
                    break
                nxt = []
                for left, right in zip(p, p[1:] + p[:1]):
                    l, r = ((left[j] - h) * sg, (right[j] - h) * sg)
                    if l >= 0:
                        nxt.append(left)
                    if l > 0 and r < 0 or (l < 0 and r > 0):
                        nxt.append(left + (right - left) * l / (l - r))
                p = nxt
        if len(p) >= 3:
            for m in range(1, len(p) - 1):
                append.append([p[0], p[m], p[m + 1]])
                labels.append(mat)
    if append:
        tris = np.concatenate([T[inside], np.array(append)])
        tags = np.r_[M[inside], labels]
    else:
        tris = T[inside]
        tags = M[inside]
    return (tris.reshape(-1, 3), np.arange(tris.size // 3).reshape(-1, 3), tags)


def detail_parts(k):
    """Cut detail views at absolute planes, preserving relative dimensions."""
    box = specs[k][2]
    for ix, n, x, t, m in source(k):
        if box:
            x, t, m = clipping(x, t, m, box)
        if not len(t):
            continue
        v, idx, inv = np.unique(np.rint(x[t.flatten()] * 100000.0).astype(int), axis=0, return_index=True, return_inverse=True)
        x = x[t.flatten()[idx]]
        t = inv.reshape((-1, 3))
        normal = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]])
        keep = np.linalg.norm(normal, axis=1) > 1e-09
        t = t[keep]
        m = m[keep]
        if len(t):
            yield (ix, n, x, t, m)


def detail(k):
    _, view, box, g0, g1, g2, g3 = specs[k]
    objs = list(detail_parts(k))
    print(k, len(objs), flush=True)
    V = cad.view(view)
    pp = [x @ V for ix, n, x, t, m in objs]
    lo = np.min([p.min(0) for p in pp], axis=0)
    hi = np.max([p.max(0) for p in pp], axis=0)
    factor = min(0.88 * W / (hi - lo)[0], 0.865 * H / (hi - lo)[1])
    z = np.array([W / 2, H / 2, 0]) - (lo + hi) * factor / 2
    print(k, 'size', np.round((hi - lo)[:2] * factor, 1), flush=True)
    S = []
    L = []
    T = []
    fills = {}
    evidence = []
    for (ix, n, x, t, m), q in zip(objs, pp):
        p = q * factor + z
        edge, kind = cad.edges(p, t, m, crease=37.0)
        S.append(p[edge])
        L.append(kind + ix * 10)
        T.append(p[t])
        evidence.append([ix, n, len(t)])
        if ix in g0 + g1 + g2 + g3:
            f = t
            if k == 'heqin' and ix == 433:
                centroid = x[t].mean(1)
                f = t[(centroid[:, 0] > 145) & (centroid[:, 0] < 150.8) & (centroid[:, 2] < 14.8)]
            if k == 'qianning' and ix == 0:
                centroid = x[t].mean(1)
                f = t[(centroid[:, 0] < -65) & (centroid[:, 2] < 6)]
            if k == 'office' and ix == 128:
                centroid = x[t].mean(1)
                f = t[centroid[:, 0] < -100]
            if k in ('west-campus', 'dorm-1', 'dorm-2', 'heqin') and ix in [0, 1, 34, 434, 432, 6899, 7034, 7037, 281, 282]:
                P = shp.polygons(p[f, :2])
                P = P[shp.area(P) > 0.023]
                fills[ix] = shp.union_all(P, grid_size=0.2)
            else:
                fills[ix] = footprint(p, f)
    table = cad.triangles(np.concatenate(T))
    s = np.ascontiguousarray(np.concatenate(S))
    l = np.ascontiguousarray(np.concatenate(L))
    lines = np.array(cad.visible(s, l, table, 12, 1.35)).reshape((-1, 5))
    all_lines = np.c_[s[:, 0, :2], s[:, 1, :2], l]
    masks = {}
    for key, group in [('body', g0), ('roof', g1), ('shade', g2), ('accent', g3)]:
        masks[key] = area(shp.union_all([fills[i] for i in group if i in fills]), 1.2, 22)
    graphic(k, lines, all_lines, masks, V * factor, z)


def curve(coords, tol=0.9):
    v = np.asarray(shp.LineString(np.asarray(coords)[:, :2]).simplify(tol).coords)
    q = np.rint(v).astype(int)
    return 'M' + ' '.join(('%d %d' % t for t in map(tuple, q)))


def cover(A, z):
    """Trace the roof lattice and use the support axes in canopy.py for the exposed ends."""
    with np.load(mesh_dir / 'canopy.npz', allow_pickle=False) as data:
        x = data['v13']
    assert len(x) == 2 * 193 * 49
    p = x[:193 * 49].reshape(193, 49, 3)
    q = (p @ A + z)[:, :, :2]
    under = q - 0.92 * A[2, :2]
    assert np.max(q[::16, :, 1]) > 160
    arch = ''.join((curve(a) for a in q[::16]))
    second = ''.join((curve(a) for a in under[::16]))
    roof = ''.join((curve(np.vstack([q[a, :], q[a + 1:a + 16, -1], q[a + 16, ::-1], q[a + 15:a:-1, 0], q[a, 0]]), 0.85) + 'Z' for a in range(0, 192, 16)))
    seam = ''.join((curve(a) for a in q[4::8]))
    apron = curve(q[:, -1]) + curve(q[:, 0])
    edge = curve(q[0], 0.5) + curve(under[0], 0.5)
    webs = ''
    for i in range(0, 48, 2):
        st = q[0, i]
        lo = under[0, i]
        nextp = q[0, i + 2] if i % 4 == 0 else under[0, i + 2]
        webs += curve([lo, st]) + curve([lo if i % 4 == 0 else st, nextp])
    columns = ['', '']
    highlight = ''
    for side, t in enumerate((0, -1)):
        for a in range(0, 192, 16):
            lo, hi = (p[a, t], p[a + 16, t])
            center = (lo + hi) * 0.5
            y, xm = (center[1], center[0])
            for sign, tip in ((1, lo), (-1, hi)):
                j = np.arange(25) / 24
                xx = xm + (-1 if side else 1) * 0.055 * np.sin(j * np.pi)
                yy = y + sign * (0.081 * (1 - j) + 0.5 * 8.122 * j ** 1.54)
                zz = 0.307 + j * (tip[2] - 0.666)
                source = np.c_[xx, yy, zz] @ A + z
                body = curve(source, 0.5)
                columns[side] += body
                if side == 1 and a == 16:
                    highlight += body
    focus = curve(q[16:33, -1]) + highlight
    return (roof, seam, arch, second, apron, edge, webs, columns, focus)


def graphic(k, lines, all_lines, marks, A, z):
    """Emit both palettes from identical SVG paths. Highlights name the requested detail."""
    sparse = {'music-hall': (56, 8.5), 'gym': (135, 11.0), 'dafu': (126, 5.0)}
    hatching = ''
    if k in sparse:
        ix, spacing = sparse[k]
        h = lines[lines[:, 4] // 10 == ix]
        lines = lines[lines[:, 4] // 10 != ix]
        all_lines = all_lines[all_lines[:, 4] // 10 != ix]
        D = h[:, 2:4] - h[:, :2]
        L = np.linalg.norm(D, axis=1)
        keep = []
        records = {}
        for j in np.argsort(-L):
            if L[j] < (0.22 * L.max() if k != 'gym' else 17.0):
                break
            p0 = h[j, :2]
            p1 = h[j, 2:4]
            x, y = D[j] / L[j]
            if x < 0:
                x = -x
                y = -y
            pos = np.dot(p0, [-y, x])
            ang = round(np.arctan2(y, x) * 180 / np.pi)
            prior = records.setdefault(ang, [])
            if any((abs(v - pos) < spacing for v in prior)):
                continue
            prior.append(pos)
            keep.append(j)
        hatching = paths(h[keep])
    if k == 'pool':
        lines = lines[lines[:, 4] // 10 != 25]
        all_lines = all_lines[all_lines[:, 4] // 10 != 25]
    if k == 'gate':
        lines = lines[lines[:, 4] // 10 != 12]
        all_lines = all_lines[all_lines[:, 4] // 10 != 12]
    if k == 'west-campus':
        ix = lines[:, 4] // 10
        steps = lines[ix == 7034]
        vectors = steps[:, 2:4] - steps[:, :2]
        ranks = np.linalg.norm(vectors, axis=1)
        selected = []
        for j in np.argsort(-ranks):
            a = steps[j, :2]
            b = steps[j, 2:4]
            if ranks[j] < 5:
                break
            if ranks[j] < 130:
                continue
            mid = (a + b) / 2
            if any((np.linalg.norm(mid - p) < 5.1 for p, _ in selected)):
                continue
            selected.append((mid, j))
        lines = np.vstack([lines[ix != 7034], steps[[j for _, j in selected]]])
        all_lines = all_lines[all_lines[:, 4] // 10 != 7034]
    if k == 'dafu':
        step = lines[lines[:, 4] // 10 == 108]
        h = step[np.linalg.norm(step[:, :2] - step[:, 2:4], axis=1) > 8]
        lines = lines[lines[:, 4] // 10 != 108]
        all_lines = all_lines[all_lines[:, 4] // 10 != 108]
        hatching += paths(thin(h, 8, 3.5, 260))
    if k == 'stand':
        ix = lines[:, 4] // 10
        lines = lines[(ix != 44) & (ix != 45)]
        ix = all_lines[:, 4] // 10
        all_lines = all_lines[(ix != 44) & (ix != 45)]
    if k == 'canopy':
        lines = lines[(lines[:, 4] // 10 < 13) | (lines[:, 4] // 10 == 19)]
        all_lines = all_lines[all_lines[:, 4] // 10 <= 12]
    if k == 'zhongyun':
        ii = lines[:, 4] // 10
        v = np.vstack([
            thin(lines[(ii < 24) & (ii != 7)], 3.0, 1.85, 530),
            thin(lines[ii == 7], 14.0, 3.3, 170),
            thin(lines[(ii >= 24) & (ii < 72)], 5.0, 2.6, 1150),
            thin(lines[ii >= 72], 7.0, 2.4, 660),
        ])
        all_lines = all_lines[(all_lines[:, 4] // 10 < 24) & (all_lines[:, 4] // 10 != 7)]
    else:
        v = thin(lines, 3.7, 2.25, 2250) if k in ['xiwen', 'qianning', 'office', 'canteen'] else thin(lines, 4.0, 2.35, 1320)
    main = (v[:, 5] > 60) & (v[:, 4] % 10 > 0)
    second = ~main & (v[:, 5] > 21)
    s = thin(all_lines, 28.0, 4.5, 225)
    for dark in [True, False]:
        a, b, c, d = ('#d5f4ff', '#6da6ca', '#69c4ea', '#ffb56d') if dark else ('#20364a', '#4f7890', '#7cb1c5', '#cc7338')
        tint = '#83ceef' if dark else '#79a8c0'
        buf = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 500" width="1100" height="500"><g stroke-linecap="round" stroke-linejoin="round" fill="none">']

        def line(path, color, width, opacity=1, fill='none', alpha=0, other=''):
            if path:
                buf.append(f'<path stroke="{color}" stroke-width="{width}" stroke-opacity="{opacity}" fill="{fill}" fill-opacity="{alpha}" {other} d="{path}"/>')
        line(marks.get('body'), b, 1.8, 0.74, tint, 0.14 if dark else 0.08)
        line(marks.get('shade'), a, 1.6, 0.72, c, 0.26 if dark else 0.24)
        line(paths(s), b, 1, 0.28 if dark else 0.17)
        line(marks.get('roof'), a, 2.2, 0.86, tint, 0.25 if dark else 0.14)
        line(hatching, b, 1.28, 0.68)
        line(paths(v[~main & ~second]), b, 1.32, 0.8)
        line(paths(v[second]), a, 1.5, 0.62)
        line(paths(v[main]), a, 2.1, 0.95)
        if k == 'stand':
            line(marks.get('screen'), a, 2.1, 0.89, a, 0.22)
        if k == 'canopy':
            roof, seam, arch, second0, apron, edge, webs, cols, focus = cover(A, z)
            line(cols[0], b, 2.8, 0.6)
            line(roof, a, 1, 0.41, tint, 0.22 if dark else 0.15)
            line(seam, b, 1, 0.53 if dark else 0.42)
            line(second0, b, 1.5, 0.6)
            line(arch, a, 2.35, 0.9)
            line(apron, a, 2.5, 0.85)
            line(cols[1], a, 3.2, 0.96)
            line(edge, a, 3.25, 0.98)
            line(webs, a, 1.8, 0.95)
            line(focus, d, 4.4)
        line(marks.get('accent'), d, 2.9, 0.95, d, 0.23)
        buf.append('</g></svg>')
        data = ''.join(buf)
        (output_dir / (k + ('-dark' if dark else '-light') + '.svg')).write_text(data, 'utf8')
    print(k, 'strokes', len(v), 'bytes per theme', len(data))


if __name__ == '__main__':
    if len(sys.argv) < 3:
        raise SystemExit('Usage: python build_svg.py mesh-directory new-output-directory [stand canopy ...]')
    mesh_dir = Path(sys.argv[1])
    output_dir = Path(sys.argv[2])
    output_dir.mkdir(exist_ok=True, parents=True)
    for key in sys.argv[3:] or SELECTION:
        if key not in SELECTION:
            raise SystemExit(f'Unknown place key {key}')
        if any(((output_dir / (key + '-' + theme + '.svg')).exists() for theme in ('light', 'dark'))):
            raise FileExistsError(f'Existing files for {key}. Use an empty output folder.')
        (detail if key in specs else primary)(key)
