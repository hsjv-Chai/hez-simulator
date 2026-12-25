"""Five shared meshes in Blender's Z-up coordinates. All distances are metres."""
from math import pi, cos, sin, tau
import numpy as np

from source_mesh import branch_data

# name, donor mesh, texture cells in decreasing order of use
STYLES = {
    'wide': ('低枝宽冠', '樟0', [0, 0, 0, 1, 2]),
    'street': ('高干行道树', '梧2', [2, 2, 1, 0, 2]),
    'garden': ('庭院圆冠', '桂1', [1, 1, 1, 2, 0]),
    'spire': ('塔形杉柏', '杉1', [3]),
    'willow': ('池畔垂柳', '柳0', [1, 0, 1, 0]),
}
UP = np.array([0., 0., 1.])
# Trim empty atlas corners before rasterization, leaving a small gutter at every edge.
OCTAGON = np.float64([[-.44,-1], [.44,-1], [1,-.44], [1,.44],
                      [.44,1], [-.44,1], [-1,.44], [-1,-.44], [0,0]])
FAN = np.array([[i, (i+1) % 8, 8] for i in range(8)])
BARK = {'pine': [.117, .0865, .0612], 'bark': [.089, .058, .0356], 'header': [.753, .68, .558]}


def unit(v):
    return v / np.maximum(1.e-10, np.linalg.norm(v, axis=-1, keepdims=True))


def perpendicular(v):
    return unit(np.cross(UP if abs(v[2]) < .94 else [0, 1, 0], v))


class Part:
    def __init__(self):
        self.xyz, self.faces, self.normal, self.color, self.uv, self.tags = [], [], [], [], [], []

    def add(self, pos, tri, normals, colors, uv, tag):
        self.faces.extend(np.asarray(tri) + len(self.xyz))
        self.xyz.extend(pos)
        self.normal.extend(normals)
        self.color.extend(colors)
        self.uv.extend(uv)
        self.tags.extend([tag] * len(tri))

    def finish(self):
        for attr in ('xyz', 'normal', 'color', 'uv'):
            setattr(self, attr, np.asarray(getattr(self, attr), dtype='f'))
        self.faces = np.asarray(self.faces, dtype=np.int32)
        assert len(self.normal) == len(self.color) == len(self.uv) == len(self.xyz)
        A, B, C = self.xyz[self.faces].transpose(1, 0, 2)
        assert np.linalg.norm(np.cross(B-A, C-A), axis=1).min() > 1.e-8


class Tree:
    def __init__(self, style, source):
        self.style = style
        title, donor, self.cells = STYLES[style]
        self.name = '乔木 · ' + title
        self.rng = np.random.default_rng(481 + list(STYLES).index(style)*157)
        self.wood, self.crown = Part(), Part()
        self.seams = []
        self.cards = 0
        self.donor = source.name
        assert source.name == '乔木 · ' + donor
        # Fit low-poly tubes to the existing branch axes. The small side shoots are
        # represented by the baked texture. Do not re-scatter tree origins.
        co, _, _, _, mats, _, tags, wood, quads, sides, starts, ends = branch_data(source)
        radii = np.linalg.norm(co[quads[starts][:, [0, 3]]] - ends, axis=2)
        self.rods = [(a, b, r0, r1, int(n), tag) for (a, b), (r0, r1), n, tag in
                     zip(ends, radii, sides[starts], tags[mats[wood[starts]]])]
        self.center = np.array([0., 0., dict(wide=6.0, street=6.4, garden=6.25,
                                            spire=5.65, willow=5.65)[style]])
        self.trunk()
        if style == 'spire':
            self.conifer()
        else:
            self.broadleaf()
        self.wood.finish()
        self.crown.finish()
        # Nearest points on a smooth enclosing sphere have exactly these unit normals.
        # Bake into the mesh before instancing, independent of card winding or camera.
        self.crown.normal = unit(self.crown.xyz - self.center).astype('f')
        self.height = self.crown.xyz[:, 2].max().item()
        self.diameter = np.ptp(self.crown.xyz[:, :2], axis=0).mean().item()
        self.triangles = len(self.wood.faces) + len(self.crown.faces)
        assert 800 <= self.triangles <= 2500, (self.name, self.triangles)
        assert self.cards*len(FAN) == len(self.crown.faces)

    def summary(self):
        return dict(name=self.name, donor=self.donor, cards=self.cards, wood=len(self.wood.faces),
                    foliage=len(self.crown.faces), triangles=self.triangles,
                    height=round(self.height, 3), width=round(self.diameter, 3),
                    sphereCenter=self.center.tolist())

    def tube(self, a, b, r0, r1, n, tag='pine'):
        # Longitudinal seam only in UV space. Extend thin tubes slightly into the fork.
        axis = unit(b - a)
        u = perpendicular(axis)
        v = np.cross(axis, u)
        t = np.arange(n)*tau/n
        ring = np.outer(np.cos(t), u) + np.outer(np.sin(t), v)
        length = np.linalg.norm(b - a)
        normals = unit(ring + axis*(r0-r1)/length)
        x = np.arange(n)
        y = (x+1) % n
        tri = np.stack([x, y, y+n, x, y+n, x+n], axis=1).reshape(-1, 3)
        pos = np.vstack([a + ring*r0, b + ring*r1])
        value = np.array(BARK[tag]) * self.rng.uniform(.88, 1.075, (n, 1))
        uv = np.column_stack([np.tile(t*r0, 2), np.repeat([0., length], n)])
        self.wood.add(pos, tri, np.tile(normals, (2, 1)), np.tile(value, (2, 1)), uv, tag)
        self.seams.append((len(self.wood.faces)-2, tau*r0))

    def trunk(self):
        for i, (a, b, ra, rb, n, tag) in enumerate(self.rods[:11]):
            assert n == (11 if i < 4 else 6)
            steps = (7 if i < 4 else 3) if self.style == 'street' else (10 if i < 4 else 4)
            self.tube(a, b, ra, rb, steps, tag)

    def card(self, center, u, v, cell=None, gain=1.):
        # A bowed eight-sided fan, with a small asymmetrical twist near the tips.
        # Card pairs intersect in 3D. Their UVs are fixed to the tree, never billboards.
        rand = self.rng.uniform
        x, y = OCTAGON.T
        normal = unit(np.cross(u, v))
        if np.dot(normal, center-self.center) < 0:
            u = -u
            normal = -normal
        depth = min(np.linalg.norm(u), np.linalg.norm(v))
        bend = rand(.17, .31)*(1 - .82*(x*x + y*y)) + rand(-.19, .19)*x*y
        pos = center + np.outer(x, u) + np.outer(y, v) + np.outer(bend*depth, normal)
        if cell is None:
            cell = self.rng.choice(self.cells)
        uv = (.5 + OCTAGON*.492 + [cell % 2, 1-cell//2])*.5
        height = pos[:, 2] - self.center[2]
        dist = np.linalg.norm(pos-self.center, axis=1)
        # Darker near the trunk and on the underside. Keep per-leaf contrast from the bake.
        light = np.clip(.77 + .051*height + .056*(dist-2.), .44, 1.)
        color = np.clip((light*gain*rand(.88, 1.12))[:, None] * [1., 1.06, .99], 0, 1)
        self.crown.add(pos, FAN, np.tile(normal, (len(pos), 1)), color, uv, 'crown')
        self.cards += 1

    def spray(self, center, radius, count=2):
        rand = self.rng.uniform
        radial = unit(center - self.center)
        n = unit(.7*radial + self.rng.normal(size=3)*.47)
        u = perpendicular(n)
        v = np.cross(n, u)
        a = rand(0, tau)
        stem = u*cos(a) + v*sin(a)
        side = v*cos(a) - u*sin(a)
        for i in range(count):
            turn = i*rand(1.12, 1.77)
            cross = cos(turn)*side + sin(turn)*n
            phi = rand(0, tau)
            X = cos(phi)*stem + sin(phi)*cross
            Y = -sin(phi)*stem + cos(phi)*cross
            self.card(center + stem*rand(-.11, .11)*radius, X*radius*rand(.87, 1.12),
                      Y*radius*rand(.84, 1.12))

    def broadleaf(self):
        k = self.style
        rand = self.rng.uniform
        axes = [i for i, rod in enumerate(self.rods) if rod[4] == 7]
        forks = [i for i, rod in enumerate(self.rods) if rod[4] == 5]
        for i, idx in enumerate(axes):
            # First-order limbs retain the two bends of the high model.
            start, mid, ra, rb, _, _ = self.rods[idx]
            _, tip, rc, rd, _, _ = self.rods[idx+1]
            lower = k == 'wide' and i >= 13
            narrow = lower or k == 'street'
            self.tube(start, mid, ra, rb, 4 if narrow else 6)
            self.tube(mid, tip, rc, rd, 3 if k == 'street' else 4 if lower else 5)
            if lower:
                self.spray(tip, rand(.96, 1.28), 2)
                continue
            limit = axes[i+1] if i+1 < len(axes) else len(self.rods)
            branches = [self.rods[j] for j in forks if idx < j < limit]
            # Farthest-point thinning preserves the lobes and the gaps between boughs.
            count = dict(wide=4, garden=5, street=3, willow=5)[k]
            points = [tip]
            for j in range(count):
                a, b, r0, r1, _, _ = max(branches, key=lambda x:
                    min(np.sum((x[1]-p)**2) for p in points))
                points.append(b)
                self.tube(a, b, r0, r1, 3 if k == 'street' else 4, 'bark')
                size = dict(wide=1.53, garden=1.59, street=1.83, willow=1.42)[k]
                self.spray(b, rand(.91, 1.13)*size)
                if k == 'willow' and np.linalg.norm(b[:2]) > 2.15:
                    self.pendant(b)
            self.spray(tip, 1.64 if k != 'street' else 1.97, 2 if k == 'street' else 1)

    def pendant(self, start):
        # Long, narrow falling sprays, with a short return at the end of each twig.
        rand = self.rng.uniform
        outward = unit(start * [1., 1., 0.])
        along = np.cross(UP, outward)
        for sign in (-1, 1):
            end = start + outward*rand(.27, .88) + sign*along*.34
            end[2] = max(1.33, start[2] - rand(1.92, 3.9))
            self.tube(start, end, .022, .008, 3, 'bark')
            self.card((start+end)*.5, (along*.67 + outward*sign*.43)*rand(.68, 1.04),
                      (start-end)*.66, 1 if sign > 0 else 0)

    def conifer(self):
        a, b, r0, r1, _, _ = self.rods[11]
        self.tube(a, b, r0, r1, 7)
        for j, idx in enumerate(i for i, rod in enumerate(self.rods) if rod[4] == 5):
            if (j+j//6) % 3 == 0:
                continue
            start, bend, ra, _, _, _ = self.rods[idx]
            _, tip, _, rb, _, _ = self.rods[idx+1]
            self.tube(start, bend, ra, .018, 4)
            self.tube(bend, tip, .019, rb, 3, 'bark')
            # Inclined horizontal whorls taper up towards the live leader.
            along = unit((tip - start)*[1., 1., 0.])
            side = np.cross(UP, along)
            width = .53 + np.linalg.norm(tip[:2])*.29
            mid = (start+tip)*.5 + UP*.12
            u = (tip-start)*.56 + along*.51 + UP*.12
            self.card(mid, u, side*width, 3)
            self.card(mid+UP*.14, u, (UP*.79 + side*self.rng.uniform(-.6, .6))*width)
        self.spray(b, .62)
