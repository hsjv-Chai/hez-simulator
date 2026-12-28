"""Stone surrounds and planting footprints at the three library courtyard trees.

Read the original cap, wall and soil boxes in campus (east, north, up)
coordinates. Only the soil is lowered, keeping the outside of the beds
and tree centres aligned with the walk grid.
"""
import numpy as np


def library_beds(points, labels, colors, plants):
    cap = labels == 'tileSand'
    wall = labels == 'limestone'
    soil = (labels == 'soil') & (points[:, :, 2].max(1) < 2.2)
    replaced = wall | cap | soil | (labels == 'coping')
    if not all(mask.sum() == 36 for mask in (cap, wall, soil)):
        raise ValueError('Unexpected library planter mesh')

    def bounds(mask):
        boxes = points[mask].reshape(3, -1, 3)
        return list(zip(boxes.min(1), boxes.max(1)))

    faces, normals, tints = [], [], []
    rng = np.random.default_rng(731)

    def quad(a, b, c, d, color, kind, lower=1., upper=1.):
        n = np.cross(b - a, d - a)
        n /= np.linalg.norm(n)
        faces.extend(((a, b, c), (a, c, d)))
        normals.extend(((n, n, n), (n, n, n)))
        bottom, top = [*(color * lower), kind], [*(color * upper), kind]
        tints.extend(((bottom, bottom, top), (bottom, top, top)))

    def ring(low, high, z, inset=0.):
        x, y = low + inset
        u, v = high - inset
        return np.array([[x, y, z], [u, y, z], [u, v, z], [x, v, z]])

    def slab(low, high, profile, tint):
        # The narrow sloping faces catch light even from a grazing angle.
        z, inset, prev = profile[0]
        last = ring(low, high, z, inset)
        quad(*last[::-1], tint * .34, 22)
        for z, inset, gain in profile[1:]:
            edge = ring(low, high, z, inset)
            for j in range(4):
                quad(last[j-1], last[j], edge[j], edge[j-1], tint, 22, prev, gain)
            last, prev = edge, gain
        quad(*last, tint, 22)

    def course(lo, hi, width, count, profile, tint):
        # A recessed dark backing closes the hairline joints. The end
        # slabs stop inside the two long runs, so corners never overlap.
        low, high = lo[:2], hi[:2]
        z0, z1 = profile[0][0], profile[-1][0]
        slab(low+.012, high-.012, [(z0, 0, 1), (z1-.05, 0, 1)], tint * .26)
        for axis in range(2):
            across = 1 - axis
            limits = np.linspace(low[axis]+axis*width, high[axis]-axis*width, count[axis]+1)
            for side in (0, 1):
                for j, (a, b) in enumerate(zip(limits, limits[1:])):
                    p, q = low.copy(), high.copy()
                    p[axis] = a + (.0025 if j or axis else 0)
                    q[axis] = b - (.0025 if j+1 < count[axis] or axis else 0)
                    if side:
                        p[across] = q[across] - width
                    else:
                        q[across] = p[across] + width
                    slab(p, q, profile, tint * rng.uniform(.95, 1.05))

    wall_color = colors[wall][0, :3]
    cap_color = colors[cap][0, :3]
    for (a, b), (c, d), (e, f) in zip(bounds(wall), bounds(cap), bounds(soil)):
        center = (e + f) / 2
        if not np.allclose((c[:2]+d[:2])/2, center[:2], atol=.003):
            raise ValueError('Misaligned planter')
        z, h = a[2] - .01, c[2]
        # Fade out the ground contact and the shade under the overhang.
        course(a, b, .18, (6, 5), [
            (z, .009, .26), (z+.022, 0, .55), (z+.112, 0, .97),
            (h-.115, 0, .99), (h-.024, 0, .68), (h, .002, .34),
        ], wall_color * [1.04, 1.06, 1.13])
        width = e[1] - c[1]
        course(c, d, width, (4, 3), [
            (h, .006, .58), (h+.006, 0, .89), (d[2]-.008, 0, .98), (d[2], .008, 1.13),
        ], cap_color * [.97, .98, .99])

        # The original soil was a thin plate above the coping. Recess it
        # and plant into it, preserving the root flare above the surface.
        dirt = d[2] - .038
        quad(*ring(e[:2]-.01, f[:2]+.01, dirt), np.array([.166, .088, .042]), 23)
        shrubs = [p for p in plants if p[0] == 'bush' and e[0] < p[1] < f[0] and e[1] < -p[3] < f[1]
                  and 0 < p[2]-dirt < .2 and p[5] < .25]
        if len(shrubs) != 14:
            raise ValueError('Unexpected library ground cover')
        for shrub in shrubs:
            plants.remove(shrub)
        plants.append(['bed', *[round(float(x), 4) for x in (
            center[0], dirt, -center[1], f[0]-e[0], f[1]-e[1])]])
    mesh = tuple(np.array(v, dtype='f') for v in (faces, normals, tints))
    return replaced, mesh
