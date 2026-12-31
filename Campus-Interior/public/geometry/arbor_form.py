# SPDX-License-Identifier: GPL-3.0-or-later
"""Native Z-up version of the campus tour's joinTrunk and growBranches.

Keep the original Blender endpoints (including edited crowns) instead of using
the web viewer's quantized five-template geometry. Lengths are in local metres.
No bpy dependencies. All centres, radii and bark UVs are built in float64.
"""
from math import cos, sin, pi, tau, sqrt, atan2, asin
from functools import lru_cache
import numpy as np

UP = np.array((0., 0., 1.))
X = np.array((1., 0., 0.))
# End of each fork interval, from Campus-Plaza/tools/branches.mjs.
COLLARS = {'wide': (.44, .86, 1.32, 1.73), 'garden': (.42, .83, 1.24),
           'street': (.38, .81, 1.22), 'willow': (.44, .87, 1.28)}
SIDES = 16


def norm(v):
    return sqrt(float(v @ v))


def unit(v):
    k = norm(v)
    if k < 1.e-8:
        raise ValueError('Undefined branch direction')
    return v / k


def horizontal(v):
    return np.array((v[0], v[1], 0.))


def perp(v):
    return np.array((-v[1], v[0], 0.))


def mix(a, b, t):
    return a + (b-a)*t


@lru_cache(maxsize=32)
def circle(n):
    angle = (tau/n)*np.arange(n)
    return np.stack((np.cos(angle), np.sin(angle)), axis=1)


class Path:
    """Follow the actual polygonal centreline, including the collar transition."""
    def __init__(self, points, radii):
        self.p = np.asarray(points, dtype=float)
        self.r = np.asarray(radii, dtype=float)
        self.d = np.r_[0., np.cumsum(np.linalg.norm(np.diff(self.p, axis=0), axis=1))]
        self.len = self.d[-1]
        if min(np.diff(self.d)) <= 1.e-5 or len(self.p) != len(self.r):
            raise ValueError('Coincident wood sections')

    def at(self, t, *, height=False):
        span = self.p[:, 2] if height else self.d
        q = np.clip(t if height else self.len*t, span[0], span[-1])
        j = max(0, min(len(span)-2, int(np.searchsorted(span, q))-1))
        u = (q-span[j])/(span[j+1]-span[j])
        return (mix(self.p[j], self.p[j+1], u), mix(self.r[j], self.r[j+1], u),
                unit(self.p[j+1]-self.p[j]))


class Wood:
    """Shared cross sections, including the first ring of every scaffold limb."""
    def __init__(self, bark, paint, twig):
        self.bark, self.paint, self.twig = bark, paint, twig
        self.verts, self.faces, self.materials, self.uv = [], [], [], []
        self.meta = {}
        self.paths = []

    def ring(self, coords):
        first = len(self.verts)
        self.verts.extend(coords)
        return list(range(first, len(self.verts)))

    def face(self, ids, mat, uv):
        self.faces.append(tuple(ids))
        self.materials.append(mat)
        self.uv.extend(uv)

    def strip(self, a, b, ra, rb, h1, h2, mat, cut=()):
        # U measures circumference, V follows arclength. Put the seam on
        # the outside of the UV island, not across a textured quad.
        n = len(a)
        da, db = tau*ra/n, tau*rb/n
        for j in range(n):
            if j in cut:
                continue
            k = (j+1) % n
            u = j - n*.5
            if len(b) == 1:
                self.face((a[j], a[k], b[0]), mat,
                          ((da*u,h1), (da*(u+1),h1), (0.,h2)))
            else:
                self.face((a[j], a[k], b[k], b[j]), mat,
                          ((da*u,h1), (da*(u+1),h1), (db*(u+1),h2), (db*u,h2)))

    def cap(self, rim, mat, r, h, bottom=False):
        # Duplicate no positions. The bark seam is per loop in Blender.
        a = list(reversed(rim)) if bottom else rim
        self.face(a, mat, circle(len(a))*r + (0., h))

    def socket(self, lo, hi, p0, p1, r0, r1, end):
        # Four successive quads are replaced by an oval branch collar. Its
        # ten vertices belong to both the limb and the stem. No hidden caps.
        n = len(lo)
        delta = end-(p0+p1)*.5
        j = round(atan2(delta[1], delta[0])*n/tau)
        ids = [(j+k) % n for k in range(-2,3)]
        for k, i in enumerate(ids):
            a = (k-2)*pi/5
            theta = j*tau/n + asin(.736*sin(a))
            lateral = np.array((cos(theta),sin(theta),0.))
            for base, ring, t in ((0,lo,.5-.50*cos(a)), (1,hi,.5+.50*cos(a))):
                self.verts[ring[i]] = mix(p0,p1,t) + mix(r0,r1,t)*lateral
        return [lo[i] for i in ids]+[hi[i] for i in reversed(ids)], ids[:-1]

    def trunk(self, path, holes, paint_end):
        previous, openings = None, []
        for i,(p,r) in enumerate(zip(path.p,path.r)):
            if r:
                xy = circle(SIDES)
                # A fluted ground flare replaces the seven disconnected root caps.
                if i < 3:
                    t = np.arange(SIDES)*tau/SIDES
                    wave = 1. + (.133,.094,.034)[i]*np.cos(7*t + .32)
                    xy = xy*wave[:,None]
                ring = self.ring(np.c_[xy*r, np.zeros(SIDES)]+p)
            else:
                ring = self.ring([p])
            mat = self.paint if p[2] <= paint_end + 1e-6 else self.bark
            if previous is None:
                c = self.ring([p])[0]
                for a,b in zip(ring,ring[1:]+ring[:1]):
                    self.face((b,a,c),mat,[(self.verts[q][0],self.verts[q][1]) for q in (b,a,c)])
            else:
                cut = ()
                if i in holes:
                    opening,cut = self.socket(previous,ring,path.p[i-1],p,path.r[i-1],r,holes[i])
                    openings.append(opening)
                self.strip(previous,ring,path.r[i-1],r,path.d[i-1],path.d[i],mat,cut)
            if abs(p[2]-paint_end)<1e-6:
                self.meta['paint_ring'] = ring[0]
            previous = ring
        if path.r[-1]:
            self.cap(previous,self.bark,path.r[-1],path.d[-1])
        self.meta['outlets'] = openings
        self.meta['stem_faces'] = len(self.faces)
        return openings

    def tube(self, path, n, mat=None, socket=None, origin=0.):
        # Parallel transport prevents the bark from spinning at a bend.
        if mat is None:
            mat = self.bark
        last = socket
        u = None
        for i in range(1 if socket else 0, len(path.p)):
            p, r = path.p[i], path.r[i]
            if r > 0.:
                axis = unit(path.p[min(i+1,len(path.p)-1)]-path.p[max(0,i-1)])
                if u is None:
                    if socket:
                        side = self.verts[socket[4]]-self.verts[socket[0]]
                        left = unit(side-axis*(side@axis))
                        ang = -.9*pi
                        u = left*cos(ang) + np.cross(axis,left)*sin(ang)
                    elif abs(axis[2]) < .95:
                        u = unit(perp(axis))
                    else:
                        u = X
                u = unit(u-axis*(u@axis))
                v = np.cross(axis,u)
                cur = self.ring(p+r*(circle(n)@np.stack((u,v))))
            else:
                cur = self.ring([p])
            if last is not None:
                self.strip(last,cur,path.r[i-1],r,origin+path.d[i-1],origin+path.d[i],mat)
            elif not socket and n >= 5:
                self.cap(cur,mat,r,origin,True)
            last = cur
        if path.r[-1] > 0 and n >= 5:
            self.cap(last,mat,path.r[-1],origin+path.len)

    def arrays(self):
        return (np.asarray(self.verts,'f'), np.concatenate(self.faces).astype('i'),
                np.fromiter(map(len,self.faces),dtype='i'), np.asarray(self.materials,'i'),
                np.asarray(self.uv,'f'))


def lower_trunk(stations):
    """Join former misaligned rims. Preserve foot, paint height, and top."""
    (ground,r0),(foot,r1),(lower,r2),(elbow,r3),(top,r4) = stations
    elbow = elbow.copy()
    t = (r2-r3)/(r2-r4)
    elbow[2] = max(elbow[2], mix(lower[2],top[2],t))
    # Even on pruned variants, centre and taper follow one smooth stem.
    out = [(ground,r0),(mix(ground,foot,.56),mix(r0,r1,.65)),(foot,r1)]
    for z,r in ((mix(foot[2],lower[2],.46),mix(r1,r2,.62)),(lower[2],r2),
                (elbow[2],r3),(mix(elbow[2],top[2],.5),mix(r3,r4,.5))):
        u = (z-foot[2])/(top[2]-foot[2])
        centre = (1-u)**3*foot+3*(1-u)**2*u*lower+3*(1-u)*u*u*elbow+u**3*top
        centre[2] = z
        out.append((centre,r))
    out.append((top,r4))
    return out


def main_stem(stations, leader, ends, style):
    bottom = lower_trunk(stations)
    base,r = bottom[-1]
    delta = leader-base
    rise = delta[2]
    intervals = (0.,*COLLARS[style])
    if rise <= intervals[-1]+.25:
        raise ValueError('Leader too short')
    holes = {}
    sockets = []
    def upper(h):
        u = h/rise
        p = base + delta*u
        p += np.array((.088*sin(tau*u*1.6),.076*sin(tau*u*1.4+.8),0.))*sin(pi*u)
        return p,r*(1.-.946*u)
    for j,end in enumerate(ends):
        z = mix(intervals[j],intervals[j+1],.49)
        _, rad = upper(z)
        span = min(.157,rad*1.05)
        bottom.append(upper(z-span))
        holes[len(bottom)] = end
        bottom.append(upper(z+span))
        sockets.append(z+base[2])
    for h in np.linspace(sockets[-1]-base[2]+span, rise, 10)[1:-1]:
        bottom.append(upper(h))
    bottom.append((leader,0.))
    return Path(*zip(*bottom)),holes,sockets


def main_branch(base, end, index, willow):
    p,r,_ = base
    delta = end-p
    axis = unit(horizontal(delta))
    side = perp(axis)
    run = norm(horizontal(delta))
    length = norm(delta)
    turn = sin(2.39*index+1.7)
    arch = .11 if willow else .02+.041*cos(4.18*index)
    radius = r*(.664+.075*turn)
    # The collar emerges almost horizontally, turns away from the axis,
    # then curves upwards to meet the original blade-bearing tips.
    a = min(1.56*r,run*.32)
    b = min(2.28*r,run*.43)
    path = [(p,.72*r),
            (p + axis*a + UP*(.29*r),radius*1.035),
            (p + axis*b + side*(.09*r*turn) + UP*(.58*r+.045*delta[2]),radius*.97)]
    start = path[-1][0]
    for t,w,lift,sway in ((.128,.90,-.012,.016),(.265,.79,-.01,.042),
                          (.41,.70,-.026,.064),(.56,.57,-.056,.065),
                          (.72,.45,-.062,.041),(.864,.32,-.039,.012),(.953,.22,-.014,.002)):
        pt = mix(start,end,t) + side*(length*sway*turn)
        pt[2] += length*(lift+arch*sin(t*pi))
        path.append((pt, radius*w))
    path.append((end,0.))
    # Refine the bend beyond the collar while retaining the attachment and
    # the very tip. The first ring must clear the stem, even on a steep arm.
    control = np.column_stack(tuple(zip(*path)))
    left,right = control[1:-2],control[2:-1]
    fillet = np.stack((mix(left,right,.25),mix(left,right,.75)),axis=1)
    result = np.vstack((control[0],fillet.reshape(-1,4),control[-1]))
    return Path(result[:,:3],result[:,3])


def secondary(start, target, id_, willow=False, slender=False):
    """Side arms follow their parent's tangent before turning into the crown."""
    p,r,axis = start
    delta = target-p
    length = norm(delta)
    turn = sin(2.39*id_+1.7)
    side = perp(delta)
    # Slim, low pendants should grow from the lower boughs, never from
    # the original bundle of coincident branch ends at the trunk.
    radius = min(.037 if slender else .087, r*(.48 if slender else .665), length*.080)
    radius = max(.006, radius)
    pull = min(.34, .192*length)
    lift = .12 if willow else .059+.035*cos(4.18*id_)
    path = [(p,radius*1.08)]
    for t,thick in ((.14,.92),(.31,.80),(.53,.61),(.73,.42),(.89,.25)):
        progress = t*(.56+.44*t)
        q = p+delta*progress + axis*(pull*sin(pi*t)*(1.-t))
        q += side*(turn*.061*sin(pi*progress)**2)
        q[2] += length*lift*sin(pi*progress)
        path.append((q,radius*thick))
    path.append((target,0.))
    return Path(*zip(*path))


def lateral(wood, stem, limbs, position, ends, style, high):
    """Connect subsidiary arms to compatible boughs, respecting the azimuth
    of each full-detail Blender crown (up to 30 endpoints in the low skirt).
    """
    roots = [[] for _ in limbs]
    count = len(limbs)
    willow = style == 'willow'
    base = stem.at(position,height=True)[0]
    upper = stem.p[-1,2]-position
    # The highest limbs attach above the scaffold forks, not at their base.
    high_ids = range(max(count,high-(4 if high>=12 else 2)),high)
    parent_map = []
    for i in range(count,len(ends)):
        if i==high:
            limbs.append(stem)
            parent_map.append('leader')
            continue
        end = ends[i]
        if i in high_ids:
            bottom = COLLARS[style][-1]+.27
            ceiling = max(bottom+.45,upper*.726)
            level = mix(bottom,ceiling,(i-high_ids.start)/len(high_ids))
            start = stem.at(position+level,height=True)
            parent_map.append('upper')
        else:
            # Match azimuth, avoid backward growth, and distribute the forks
            # along actual connected wood. Do not reuse a single spoke origin.
            options = []
            for j,limb in enumerate(limbs[:count]):
                cos_a = unit(horizontal(limb.p[-1]-base))@unit(horizontal(end-base))
                for t in (.31,.405,.49,.58,.67,.76):
                    p,r,axis = limb.at(t)
                    delta = end-p
                    pointing = unit(delta)@axis
                    gap = min((abs(t-u)*limb.len for u in roots[j]),default=1.)
                    cost = (norm(delta)+1.06*(1-cos_a) + .34*(1-pointing) +
                            max(0.,.30-gap)*4.8 + .088*len(roots[j]) +
                            2.7*max(0.,-.25-pointing) + 2*max(0.,-.27-float(delta[2])))
                    options.append((cost,j,t))
            _,j,t = min(options)
            roots[j].append(t)
            start = limbs[j].at(t)
            parent_map.append(j)
        path = secondary(start,end,i,willow,i>high)
        wood.tube(path,6 if i>high else 8,origin=start[0][2])
        limbs.append(path)
    wood.meta['parents'] = parent_map


def crown(wood,stations,ends,style,leader_index):
    primaries = len(COLLARS[style])
    stem,holes,heights = main_stem(stations,ends[leader_index],ends[:primaries],style)
    paint = stations[2][0][2] if wood.paint!=wood.bark else -10.
    ports = wood.trunk(stem,holes,paint)
    limbs = []
    wood.meta['fork_z'] = [float(h) for h in heights]
    wood.meta['primary_rings'] = []
    for j,ring in enumerate(ports):
        start = stem.at(heights[j],height=True)
        path = main_branch(start,ends[j],j,style=='willow')
        wood.meta['primary_rings'].append(len(wood.verts))
        wood.tube(path,len(ring),socket=ring,origin=heights[j])
        limbs.append(path)
    wood.meta.update(core_vertices=len(wood.verts),core_faces=len(wood.faces))
    lateral(wood,stem,limbs,stations[-1][0][2],ends,style,leader_index)
    wood.paths = limbs


def shoot(wood, path, t, target, id_, r=.031, head=.013, sides=5):
    p,rad,axis = path.at(t)
    delta = target-p
    length = norm(delta)
    # An arch and a small azimuthal turn instead of two straight cylinders.
    turn = .10*sin(id_*1.94)
    lift = .039+.055*cos(id_*1.35)
    radius = min(r,rad*.59,length*.072)
    if radius<.0001:
        raise ValueError('Collapsed shoot')
    tip = min(head,radius*.71)
    curve = [(p,radius)]
    for a,b in ((.30,.31),(.637,.67)):
        q = mix(p,target,a) + perp(delta)*(turn*sin(a*pi)) + axis*(min(.12,length*.068)*sin(a*pi))
        q[2] += length*lift*sin(a*pi)
        curve.append((q,mix(radius,tip,b)))
    curve.append((target,tip))
    wood.tube(Path(*zip(*curve)),sides,wood.twig,origin=p[2])


def spire(wood,stations,top):
    # Retain each species' tiers, but run one tapered surface through the
    # centre. Previously the swept upper rod cut through the lower trunk.
    bottom = lower_trunk(stations)
    p,r = stations[-1]
    for t in np.linspace(0.,1.,10)[1:]:
        bottom.append((mix(p,top,t),mix(r,.012,t)))
    stem = Path(*zip(*bottom))
    wood.trunk(stem,{},-10.)
    wood.meta.update(core_vertices=len(wood.verts),core_faces=len(wood.faces),fork_z=[])
    return stem
