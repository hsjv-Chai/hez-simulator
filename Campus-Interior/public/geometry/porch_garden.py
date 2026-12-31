# SPDX-License-Identifier: GPL-3.0-or-later
"""Small planted displays in the two apartment entrance studies.

Use positive Y towards the wall. The ledges are read from the two opposed
entrance views. In the low garden view five blue pots and two pairs face
the lawn. The partly hidden pots, flowers and sizes are approximations.
"""
from math import cos, sin, tau, hypot
from random import Random

from kit import Shape
from survey_parts import ball, colour

_PREFIX = 'J10·植·'
_TURN = 2.399963229728653  # golden angle


class _Palette:
    def __init__(self):
        def m(key, rgb, rough=.63):
            return colour(_PREFIX+key, rgb, rough)
        self.soil = m('盆土', (.059, .03, .016), .89)
        self.clay = m('素陶', (.36, .109, .044), .81)
        self.red = m('红陶沿', (.524, .189, .083), .73)
        self.jade = m('青釉', (.095, .261, .247), .31)
        self.ink = m('深青', (.038, .116, .117), .36)
        self.wash = m('藕灰', (.473, .341, .313), .43)
        self.buff = m('米黄', (.599, .448, .259), .44)
        self.ivory = m('白瓷', (.754, .745, .671), .29)
        self.cobalt = m('靛青', (.075, .142, .255), .33)
        self.stem = m('茎', (.106, .175, .038))
        self.twig = m('嫩枝', (.202, .118, .045))
        self.leaf = [m('绿叶'+str(j), shade, .50) for j, shade in enumerate((
            (.014, .08, .023), (.025, .126, .036), (.035, .185, .046),
            (.073, .235, .044), (.105, .296, .061), (.213, .37, .084)))]
        self.sword = [m('长叶'+str(j), shade, .41) for j, shade in enumerate((
            (.016, .065, .032), (.019, .111, .049), (.038, .159, .071),
            (.074, .219, .077), (.123, .26, .083)))]
        self.bloom = [m('小花'+str(j), shade, .55) for j, shade in enumerate((
            (.957, .452, .677), (.83, .174, .426), (.964, .73, .785),
            (.792, .082, .029), (.936, .181, .026), (.97, .49, .12)))]
        self.pollen = m('花蕊', (.867, .449, .048))


def _slot(g, m):
    if m not in g.mats:
        g.mats.append(m)
    return g.mats.index(m)


def _vessel(g, m, x, y, r, h, style):
    """A turned outer profile with foot, lip, inner wall and a recessed soil cap."""
    if style == 'clay':
        body, rim, band = m.clay, m.red, m.clay
    elif style == 'white':
        body, rim, band = m.ivory, m.ivory, m.cobalt
    else:
        body, rim, band = m.jade, m.ink, m.wash if style == 'pink' else m.buff
    # Each ring is followed by the material up to the next one.
    profile = [
        (.77, 0, rim), (.90, .032, rim), (.935, .096, rim), (.759, .096, body),
        (.846, .436, band), (.897, .645, body), (.95, .873, rim),
        (1., .907, body), (1., .986, body), (.967, 1., rim),
        (.899, .997, rim), (.886, .908, m.soil)]
    if style == 'white':
        profile[4:6] = [(.846, .436, band), (.855, .472, body),
                        (.889, .609, band), (.897, .645, body)]
    n = 20 if r > .14 else 16
    vs = [(x+r*u*cos(tau*j/n), y+r*u*sin(tau*j/n), h*v)
          for u, v, _ in profile for j in range(n)]
    fs = []
    for k in range(len(profile)-1):
        for j in range(n):
            a, b = k*n+j, k*n+(j+1)%n
            fs.append((a, b, b+n, a+n))
    fs += [tuple(reversed(range(n))), tuple(range(len(vs)-n, len(vs)))]
    start = len(g.faces)
    g.solid(vs, fs, body, range(len(fs)-2))
    for i, (_, _, mat) in enumerate(profile[:-1]):
        g.indices[start+i*n:start+(i+1)*n] = [_slot(g, mat)]*n
    g.indices[-1] = _slot(g, m.soil)
    return (x, y, h*.903)


def _blade(g, base, az, run, lift, arch, half, roll, mat, rings=2):
    """Closed, folded blade along a quadratic centre line. Both tips are welded."""
    x, y, z = base
    ca, sa = cos(az), sin(az)
    vs, fs = [base], []
    for i in range(1, rings+1):
        t = i/(rings+1)
        d = run*t*(.66+.34*t)
        h = lift*t+4*arch*t*(1-t)
        du, dz = run*(.66+.68*t), lift+4*arch*(1-2*t)
        slope = hypot(du, dz)
        du, dz = du/slope, dz/slope
        w = half*sin(tau*t*.5)**.74*(.856+.25*t)
        angle = roll*(.2+t)
        c, s = cos(angle), sin(angle)
        for lateral, normal in ((1., -.09), (0., .185), (-1., -.09), (0., -.226)):
            across = w*(lateral*c-normal*s)
            height = w*(lateral*s+normal*c)
            a = d-dz*height
            vs.append((x+a*ca-across*sa, y+a*sa+across*ca, z+h+du*height))
    end = len(vs)
    vs.append((x+run*ca, y+run*sa, z+lift))
    for j in range(4):
        a, b = 1+j, 1+(j+1)%4
        fs.append((0, b, a))
        for k in range(rings-1):
            fs.extend(((a, b, b+4), (a, b+4, a+4)))
            a, b = a+4, b+4
        fs.append((a, b, end))
    g.solid(vs, fs, mat, range(len(fs)))


def _flower(g, m, tip, angle, size, colour_id):
    for i in range(5):
        a = angle+tau*i/5
        _blade(g, tip, a, size, size*(.34+.275*sin(a)), size*.16,
               size*.56, .16, m.bloom[colour_id], 1)
    x, y, z = tip
    ball(g, x, y, z+size*.26, size*.23, size*.23, size*.26, m.pollen, 5, 3)


def _spray(g, m, rng, soil, r, height, blooms=(), count=11, broad=False):
    """Stems branch out of the soil, with pairs of leaves turning at each node."""
    x, y, z = soil
    start = rng.uniform(0, tau)
    for j in range(count):
        a = start+j*_TURN+rng.uniform(-.14, .14)
        ca, sa = cos(a), sin(a)
        spread = ((j+.7)/count)**.74
        run = r*(.30+1.09*spread)
        tall = height*rng.uniform(.80, 1.13)*(1-.66*spread**2)
        p = (x+ca*r*.43*spread, y+sa*r*.43*spread, z-.001)
        mid = (x+ca*run*.57, y+sa*run*.57, z+tall*(.48+.34*spread))
        tip = (x+ca*run, y+sa*run, z+tall)
        stem = m.twig if broad else m.stem
        g.rod(p, mid, r*.024, stem, 5, r*.015)
        g.rod(mid, tip, r*.016, stem, 5, r*.009)
        for node in range(6):
            t = .14+.158*node
            u, v, f = (p, mid, t*2) if t < .5 else (mid, tip, t*2-1)
            origin = tuple(l+(q-l)*f for l, q in zip(u, v))
            phase = a+node*1.65+rng.uniform(-.32, .32)
            for side in (-1, 1):
                b = phase+side*1.34
                length = r*rng.uniform(.47, .78)*(.99 if not broad else 1.26)
                tone = min(5, rng.randrange(4)+int(t>.59)+int(t>.89))
                rise = length*rng.uniform(-.66+.55*t, .24+.51*t)
                # Let the lowest leaves clear the rolled lip before drooping.
                rise = max(rise, z/.903+r*.16-origin[2])
                _blade(g, origin, b, length, rise, length*.225,
                       length*(.345 if broad else .29), rng.uniform(-.63, .63),
                       m.leaf[tone])
        if j < len(blooms):
            _flower(g, m, tip, a, rng.uniform(.017, .024), blooms[j])


def _lances(g, m, rng, soil, h):
    x, y, z = soil
    for j in range(26):
        a = j*_TURN+rng.uniform(-.18, .18)
        rad = (j+.5)/26
        q = .086*h*rad
        base = (x+q*cos(a), y+q*sin(a), z-.001)
        tip = h*rng.uniform(.77, 1.073)*(1-.499*rad)
        _blade(g, base, a, h*(.051+.354*rad), tip, h*.109*rad,
               h*rng.uniform(.044, .071), rng.uniform(-.84, .84),
               m.sword[rng.randrange(5)], 6)


def _place(g, x0, x1, y0, y1, z, width, depth):
    # Keep the footprint and the height proportional to the smaller dimension.
    xs, ys, _ = zip(*g.verts)
    xmin, xmax = min(0., min(xs)-.006), max(width, max(xs)+.006)
    ymin, ymax = min(0., min(ys)-.006), max(depth, max(ys)+.006)
    factor = min((x1-x0)/(xmax-xmin), (y1-y0)/(ymax-ymin))
    if factor <= 0:
        raise ValueError('Expected a positive planting area')
    left = (x0+x1-(xmin+xmax)*factor)*.5
    front = y0-factor*ymin
    g.verts = [(left+factor*x, front+factor*y, z+factor*h) for x, y, h in g.verts]
    return g


def ledge(x0, x1, y0, y1, z, side):
    """One stone ledge viewed from the entrance steps. Left is -1, right is 1."""
    if side not in (-1, 1):
        raise ValueError('Expected -1 (left) or 1 (right)')
    g, m, rng = Shape(), _Palette(), Random(1947+side)
    left = side < 0
    # The left row is lower, pink and cream. The right row has red flowers.
    xs = (.139, .415, .691, .957, 1.19) if left else (.142, .461, .79, 1.159)
    for i, x in enumerate(xs):
        r = (.114 if i < 3 else .103) if left else .127
        h = (.166 if left else .207)*rng.uniform(.94, 1.04)
        soil = _vessel(g, m, x, .201+rng.uniform(-.036, .028), r, h, 'cream' if left else 'pink')
        hues = (0, 1, 2, 0, 1, 0, 2, 0) if left else (3, 4, 3, 3, 4)
        _spray(g, m, rng, soil, r, .201 if left else .279, hues, count=12)
    for i, x in enumerate((.273, .59, .971)):
        soil = _vessel(g, m, x, .443, .121, .183, 'clay')
        _spray(g, m, rng, soil, .121, .281+.084*(i==1), (2, 0) if left else (4, 3))
    soil = _vessel(g, m, .672, .779, .153, .244, 'clay')
    _lances(g, m, rng, soil, .783 if left else .82)
    return _place(g, x0, x1, y0, y1, z, 1.32, 1.08)


def pots(x0, x1, y0, y1, z):
    """The visible low row and taller pots tucked along the wooden door wall."""
    g, m, rng = Shape(), _Palette(), Random(1402)
    soil = _vessel(g, m, .226, .326, .181, .294, 'white')
    _lances(g, m, rng, soil, .693)
    for i, x in enumerate((.456, .823, 1.162, 2.031, 3.172)):
        r = (.141, .184, .136, .156, .17)[i]
        style = ('clay', 'white', 'white', 'clay', 'clay')[i]
        soil = _vessel(g, m, x, .628, r, 1.77*r, style)
        _spray(g, m, rng, soil, r, (.588, .777, .566, .503, .602)[i], count=10, broad=True)
    for i in range(9):
        x = .918+.248*i+.215*(i>=5)+.167*(i>=7)
        soil = _vessel(g, m, x, .204+rng.uniform(-.037, .027), .107, .196, 'cream')
        _spray(g, m, rng, soil, .107, rng.uniform(.348, .473),
               ((3, 5, 2), (), (5,), (0,), ())[i%5], count=10)
    return _place(g, x0, x1, y0, y1, z, 3.5, .9)


def border(x, y, z):
    """A receding row at the left edge of the lawn."""
    g, m, rng = Shape(), _Palette(), Random(1395)
    for j in range(7):
        q = x + j*.046 + rng.uniform(-.042, .024)
        w = y + j*.55 + rng.uniform(-.044, .052)
        r = rng.uniform(.148, .214)
        style = 'white' if j not in (2, 5) else 'clay'
        soil = _vessel(g, m, q, w, r, r*1.86, style)
        if j % 3 == 0:
            _lances(g, m, rng, soil, .799 + j*.015)
        else:
            _spray(g, m, rng, soil, r, rng.uniform(.53,.833), count=12, broad=True)
    g.verts = [(u, v, h+z) for u, v, h in g.verts]
    return g
