# SPDX-License-Identifier: GPL-3.0-or-later
"""Dafu, lower landing. Measurements from I19 / V35 / V36 in the south portal frame.

Six rises are the scale reference. The existing south glazing, west doorway and
floor/ceiling elevations are retained. A short plain return absorbs the difference
in west-wall position. Both north pairs are shown shut at the survey limit.
"""
from math import cos, sin, asin, tau, pi, radians
from random import Random

from mathutils import Vector
from kit import Shape
from garden_furnishings import _pot, _skin
from survey_parts import (ball, beam, colour, cuboid, grain, nearby, require, section, tree)


# Local metres, north positive. The two straight tangent lines stay at 3.15 and -5.20.
X, Y, R, STEP = -7.900, 5.850, 2.700, .325
HI, LO, RISE = 2.840, 1.928, .152
RETURN, WEST, EAST, NORTH = 7.480, -14.350, -7.016, 13.150
TOP, DROP = 5.476, 5.217
# Outer back, three fronts, plinth. The cheeks are offset planes, not radial cuts.
RADII = (2.840, 2.214, 1.726, 1.341, .985)
CAPS = (HI+.328, HI+.002, HI-.298, HI-.595)
BACKS = (2.676, 2.028, 1.704)
LAMPS = ((-8.505, 3.635), (-3.824, 3.717), (-.998, 3.729))
POTS = ((1.962, 54.35), (1.532, 52.6))
CASE_X, CASE_START, BAY = -7.464, 7.504, 1.343
CASE_END = CASE_START + 4*BAY
CASE_BASE, CASE_TOP = 1.996, 3.974
WIDTH = EAST - WEST
JAMBS = tuple(WEST + WIDTH * i/644. for i in (0, 69, 247, 323, 405, 576, 644))
DOORS = (1, 4)


def palette(key, p):
    q = dict(p)
    for name, args in {
            '旧书页': ((.546, .462, .323), .68), '暗边': ((.102, .073, .049), .75),
            '绯红': ((.264, .017, .026), .52),
            '白蜡木': ((.607, .374, .178), .37), '弧边': ((.495, .281, .118), .48),
            '背衬': ((.294, .147, .071), .64), '旧红': ((.364, .036, .038), .53),
            '封蓝': ((.042, .085, .148), .48), '书脊青': ((.043, .184, .184), .48),
            '深书皮': ((.141, .063, .045), .43), '书脊黄': ((.654, .394, .153), .51),
            '书脊灰': ((.453, .473, .463), .58), '书页': ((.717, .666, .534), .71),
            '软白': ((.856, .83, .741), .37), '翠叶': ((.046, .135, .029), .36),
            '釉面': ((.86, .838, .747), .21), '灯架铜': ((.21, .126, .062), .29, .71),
            '乳白罩': ((.852, .773, .632), .29, .0, 1., .23),
            '乳白灯': ((.856, .918, .962), .26, .0, 1., 2.35),
            '框灰': ((.243, .324, .339), .27, .20), '柜体': ((.685, .714, .675), .34, .12),
            '灯箱': ((.355, .681, .921), .33, .0, 1., .75),
            '透窗': ((.318, .523, .765), .13, .08, .097),
            '冷屏': ((.612, .721, .933), .22, .0, 1., .92),
            '红字': ((.904, .009, .023), .39, .0, 1., 3.1),
            '指示灯': ((.957, .51, .177), .35, .0, 1., 2.3),
            '玻璃背光': ((.67, .746, .735), .48, .0, 1., 1.26),
            '安全灯': ((.063, .697, .262), .28, .0, 1., 2.1),
            '釉砖': ((.811, .755, .646), .23), '细灰缝': ((.493, .429, .359), .56),
            '栏衬': ((.555, .531, .46), .61, .18), '墨纹': ((.225, .168, .124), .66),
            '铜框深': ((.123, .035, .022), .37, .26), '青框': ((.134, .29, .217), .3),
            '细铜': ((.358, .169, .061), .36, .41)}.items():
        q[name] = colour(key+name, *args)
    for name in ('白蜡木', '弧边', '背衬'):
        grain(q[name], 8.7, .00024, .082, (1.65, 1.65, 6.3))
    return q


def polar(r, a):
    return X+r*sin(a), Y-r*cos(a)


def limits(r, inset=0.):
    return .4890-asin((.1332-inset)/r), 1.0009+asin((.1007-inset)/r)


def stripe(g, lo, hi, z, top, mat, inset=0., side=None):
    """Circular faces are trimmed by the two measured, non-concentric cheeks."""
    def arc(r):
        a, b = limits(r, inset)
        if side is not None:
            i, j = limits(r, .022)
            return [polar(r, t) for t in ((a, i) if not side else (j, b))]
        return [polar(r, a+(b-a)*k/28) for k in range(29)]
    section(g, arc(hi)+arc(lo)[::-1], z, top, mat)


def pile(g, p, r, angle, z, size, count, rng, cool=False):
    """Lightly warped text blocks, projecting covers and short rounded spines."""
    a = radians(angle)
    x, y = polar(r, a)
    for i in range(count):
        w = size[0]*rng.uniform(.903, 1.006)
        d = size[1]*rng.uniform(.936, 1.)
        t = rng.uniform(.014, .023)
        b = a+rng.uniform(-.038, .038)
        cx, cy = x+rng.uniform(-.009, .009), y+rng.uniform(-.006, .006)
        tilt = i/(count-1)*.0014*sin(angle)
        curl = i/(count-1)*.0013
        def point(u, v, dz):
            h = dz+tilt*u/w+curl*(2.*u/w)**2
            return cx+u*cos(b)-v*sin(b), cy+u*sin(b)+v*cos(b), z+h
        def leaf(dx, front, back, bottom, height, mat):
            xx = w*.5-dx
            loop = [(-xx, back), (0., back), (xx, back), (xx, front), (0., front), (-xx, front)]
            verts = [point(u, v, h) for h in (bottom, bottom+height) for u, v in loop]
            faces = [(j, (j+1)%6, (j+1)%6+6, j+6) for j in range(6)]
            faces.extend(((5, 4, 1, 0), (4, 3, 2, 1), (6, 7, 10, 11), (7, 8, 9, 10)))
            g.solid(verts, faces, p[mat])
        cover = (('书脊灰', '封蓝', '书页') if cool else ('绯红', '旧红', '绯红'))[i%3]
        front, back = d*.5, -d*.5
        leaf(0., front, back, .0, .0018, cover)
        leaf(.0024, front-.0034, back+.002, .0019, t-.0037, '旧书页' if i%3 else '书页')
        leaf(0., front, back, t-.0018, .0018, cover)
        if cool and i%3!=1:
            leaf(.0042, front-.0029, front-.0034, t*.59, .0006, '暗边')
        else:
            # A folded cloth spine partially wraps the front of a bound volume.
            leaf(.0003, front+.0004, front-.0026, .0018, t-.0036, cover)
            if i%3:
                beam(g, point(-w*.41, front+.0006, t*.46), point(-w*.18, front+.0006, t*.46),
                     .0008, .0013, p['书脊黄'], (sin(b), -cos(b), 0))
        z += t+.00065


UP = Vector((0., 0., 1.))


def foliage(p):
    if '叶脉' in p:
        return
    from dafu import KEY
    for label, rgb in (
            ('暗叶', (.009, .037, .012)), ('深青叶', (.012, .066, .026)),
            ('墨绿叶', (.02, .088, .021)), ('豆青叶', (.047, .152, .037)),
            ('新芽', (.126, .244, .061)), ('下表皮', (.046, .116, .036)),
            ('叶脉', (.106, .211, .056)), ('细脉', (.062, .131, .039)),
            ('花土', (.028, .018, .012)), ('枝皮', (.118, .068, .031))):
        m = p[label] = colour(KEY+label, rgb, .418 if label!='花土' else .937)
        grain(m, 83. if label!='花土' else 218., .00026, .294)
        if label not in ('花土', '枝皮'):
            bs = next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            bs.inputs['Coat Weight'].default_value = .142
            bs.inputs['Coat Roughness'].default_value = .292


def direction(a):
    return Vector((cos(a), sin(a), 0.))


def blade(g, p, start, angle, run, dz, arch, half, phase, mat, heart=False, veins=False):
    """A twisted blade with two skins, a bowed midrib and tapering side veins."""
    along, side = direction(angle), direction(angle+pi*.5)
    n = 8 if veins else 5
    rows = []
    for j in range(n+1):
        t = j/n
        mid = start + along*(t*run) + UP*(t*dz+4.*t*(1.-t)*arch)
        mid += side*half*(.148*sin(3.7*t)*sin(phase))
        tangent = (along*run+UP*(dz+(4.-8.*t)*arch)).normalized()
        turn = .38*sin(phase)+.53*sin(phase+1.24)*(t-.39)
        cross = side*cos(turn)+tangent.cross(side)*sin(turn)
        normal = tangent.cross(cross)
        if heart:
            width = (.62, .943, 1., .976, .806, .643, .476, .216, .034)[j]
            lobe = .236*run*max(0., 1.-3.2*t)**1.5
        else:
            width = .035+.965*sin(pi*t)**.735*(1.085-.124*t)
            lobe = 0.
        row = []
        for v in ((-1., -.48, 0., .48, 1.) if veins else (-1., 0., 1.)):
            a = abs(v)
            ripple = sin(t*13.4+phase+v*.93)
            h = half*width
            point = mid + cross*(h*v*(1.+.055*ripple))
            point += normal*(h*a*(-.352+.177*a+.087*ripple))
            point -= tangent*(lobe*a*width)
            row.append(point)
        rows.append(row)
    _skin(g, rows, mat, p['下表皮'], .00051 if veins else .00037)
    if veins:
        for i in range(6):
            a, b = rows[i][2], rows[i+1][2]
            g.rod(a, b, half*(.021-.0022*i), p['叶脉'], 5, half*(.0188-.0022*i))
        for i in (1, 3, 5):
            for sign in (-1, 1):
                v, w = 2+sign, 2+2*sign
                a = rows[i][2]
                b = rows[i][v].lerp(rows[i+1][v], .77)
                c = rows[i+1][v].lerp(rows[i+1][w], .852)
                g.rod(a, b, half*.0094, p['细脉'], 4, half*.0072)
                g.rod(b, c, half*.0072, p['细脉'], 4, half*.0043)


def shade_leaf(p, rng, fresh=False):
    return p[rng.choice(('豆青叶', '新芽', '墨绿叶') if fresh else
                        ('暗叶', '深青叶', '墨绿叶', '深青叶', '豆青叶', '墨绿叶'))]


def small_pot(g, p, x, y, z, rng):
    foliage(p)
    soil = _pot(g, p, x, y, z, .087, .119, p['釉面'])
    # Heart-shaped leaves rise from four separate nodes. The outermost
    # shoots fall over the rim. Keep the rear leaves below the next shelf.
    for stem in range(4):
        az = stem*tau/4.
        last = soil+direction(az)*.023
        for j in range(6):
            a = az+2.32*j+rng.uniform(-.31, .35)
            t = (j+.7)/6.
            node = soil+UP*(.012+.075*t)+direction(az)*(.024+.014*t)
            petiole = node+direction(a)*rng.uniform(.026,.047)+UP*(.023+.015*t)
            g.rod(last, node, .0027, p['深青叶'], 6, .002)
            g.rod(node, petiole, .0019, p['墨绿叶'], 5, .0013)
            blade(g, p, petiole, a, rng.uniform(.081,.112),
                  rng.uniform(-.138,-.087)+.112*t, .021, rng.uniform(.035,.049),
                  a+stem, shade_leaf(p, rng, j==5), heart=True, veins=True)
            last = node


def landing_pot(g, p, x, y, z, rng):
    soil = _pot(g, p, x, y, z, .166, .268, p['陶盆'])
    # The upright centre and outer arching blades differ from the trailing
    # leaves on the shelves. Compress only the narrow side facing the steps.
    for i in range(33):
        t = i/32.
        a = 2.4*i+.21+rng.uniform(-.22,.22)
        u = direction(a)
        span = 1.-.315*max(0., u.dot(direction(-1.708)))**2
        foot = soil+u*rng.uniform(.028,.094)
        node = soil+u*(.087*span)+UP*(.082+.176*t)
        point = soil+u*((.205-.137*t)*span)+UP*(.184+.339*t+rng.uniform(-.038,.041))
        g.rod(foot, node, .0054, p['深青叶'], 6, .0047)
        g.rod(node, point, .0047, p['墨绿叶'], 6, .0033)
        reach = (.277-.133*t)*rng.uniform(.82,1.058)*span
        rise = -.193+.314*t*t+rng.uniform(-.035,.042)
        reach *= 1.-.167*max(0., u.dot(direction(2.84)))**3
        rise += .085*max(0., u.dot(direction(2.84)))**3
        tip = point + u*reach
        if (tip.x-X)**2+(tip.y-Y)**2>(RADII[-1]-.027)**2:
            rise = max(rise, CAPS[-1]+.012-point.z)
        blade(g, p, point, a, reach, rise, .093-.022*t, rng.uniform(.052,.077),
              a+1.93*t, shade_leaf(p, rng, i>28), veins=True)

    for shoot in range(4):
        az = 1.46*shoot+.316
        u = direction(az)
        root = soil+u*.062
        for j in range(8):
            a = az+j*2.411+.104
            t = (j+.5)/8.
            v = direction(a)
            span = 1.-.39*max(0., v.dot(direction(-1.708)))**2
            node = root + u*(.047-.024*t) + UP*(.162+.315*t)
            stem = node+v*.062+UP*(.071-.042*t)
            g.rod(root, node, .0045, p['深青叶'], 6, .0033)
            g.rod(node, stem, .0034, p['墨绿叶'], 5, .0026)
            run = span*rng.uniform(.166,.279)
            rise = -.184+.208*t+rng.uniform(-.029,.026)
            tip = stem+v*run
            if (tip.x-X)**2+(tip.y-Y)**2>(RADII[-1]-.058)**2:
                rise = max(rise, CAPS[-1]+.023-stem.z)
            blade(g, p, stem, a, run, rise, .069, rng.uniform(.039,.066),
                  az+j, shade_leaf(p, rng), veins=(j%4==3))


def tuft(g, p, x, y, z, r, height, rng):
    soil = _pot(g, p, x, y, z, r, r*1.68, p['陶盆'])
    # Fine spear-like sprays flanking the northern door.
    for i in range(72):
        t = i/71.
        a = i*2.401+rng.uniform(-.235,.281)
        u = direction(a)
        foot = soil+u*(.043+.021*(i%4))
        node = soil+UP*(height*(.173+.306*t))+u*(.169-.085*t)
        g.rod(foot, node, .005, p['深青叶'], 6, .0028)
        blade(g, p, node, a, rng.uniform(.213,.329)-.066*t,
              -.194+.369*t, rng.uniform(.037,.127), rng.uniform(.024,.041),
              a-2.*t, shade_leaf(p, rng, i>25))


def plant(g, p, index, x, y, z, r, h, rng):
    foliage(p)
    if index==9:
        landing_pot(g, p, x, y, z, rng)
    elif index==10:
        tuft(g, p, x, y, z, r, h, rng)
    elif index in (2, 3):
        soil = _pot(g, p, x, y, z, r, .407, p['陶盆'])
        trunk = soil+UP*(.421*h)
        g.rod(soil, trunk, .027, p['枝皮'], 10, .017)
        for i in range(16):
            a = 2.4*i+rng.uniform(-.37, .37)
            root = trunk-UP*(.022*i)
            point = trunk+direction(a)*(.232+.047*(i%4))+UP*(.572-.044*i)
            elbow = root.lerp(point, .58)+UP*.118
            g.rod(root, elbow, .011, p['枝皮'], 6, .007)
            g.rod(elbow, point, .007, p['枝皮'], 6, .004)
            for j in range(11):
                b = a+2.415*j
                tip = elbow.lerp(point, j/10.)+direction(b)*.093
                g.rod(elbow.lerp(point, j/10.), tip, .0031, p['枝皮'], 5, .0017)
                blade(g, p, tip, b, .108, -.156+.015*j, .039, .041,
                      b+.443, shade_leaf(p, rng, not i))
    else:
        soil = _pot(g, p, x, y, z, r, h*.306, p['陶盆'])
        for i in range(38):
            t = i/37.
            a = 2.4*i+rng.uniform(-.28,.28)
            distance = min(.316, h*.445)
            start = soil+direction(a)*.047
            point = soil+UP*h*(.191+.373*t)+direction(a)*(distance*(.472-.236*t))
            g.rod(start, point, .0042, p['深青叶'], 6, .0023)
            blade(g, p, point, a, distance*(.88-.233*t), h*(-.17+.208*t),
                  h*.103, h*rng.uniform(.064,.082), a+.58*t, shade_leaf(p, rng, i>18))


def shelf(st, p):
    g, books, pots = Shape(), Shape(), Shape()
    # A separate back to every bay stops the sight line before the next stone riser.
    for i, front in enumerate(RADII[1:]):
        outer, top = RADII[i], CAPS[i]
        base = top-(.022 if i<3 else .012)
        stripe(g, front, outer, base, top, p['白蜡木'])
        stripe(g, front-.0009, front, base+.001, base+.004, p['弧边'])
        if i:
            stripe(g, outer, BACKS[i-1], base, top, p['白蜡木'], .022)
        if i<3:
            stripe(g, BACKS[i], BACKS[i]+.017, CAPS[i+1], base, p['背衬'], .022)
        for j in range(7):
            r1 = min(outer, R-(j-1)*STEP) if j else outer
            r0 = max(front, R-j*STEP)
            if r1-r0 < .0001:
                continue
            bottom = HI-j*RISE
            if i==3:
                stripe(g, r0, r1, bottom, base, p['白蜡木'])
            else:
                for side in (0, 1):
                    stripe(g, r0, r1, bottom, base, p['白蜡木'], side=side)
    stripe(g, RADII[0]-.022, RADII[0], HI, CAPS[0]-.022, p['白蜡木'], .022)
    rng = Random(241219)
    pile(books, p, 2.383, 29.66, CAPS[1], (.244, .299), 8, rng)
    pile(books, p, 1.869, 36.77, CAPS[2], (.236, .233), 9, rng)
    pile(books, p, 1.843, 28.52, CAPS[2], (.219, .213), 7, rng, True)
    for i, (r, a, z) in enumerate(((2.453, 52.4, CAPS[1]), (1.533, 54.1, CAPS[3]))):
        alpha = radians(a)
        for j in range(7 if i else 5):
            a0 = alpha+j*.014
            h = .202+.011*((i+j*3)%4)
            section(books, [polar(t, u) for t, u in ((r-.123, a0), (r+.111, a0),
                                                     (r+.111, a0+.013), (r-.123, a0+.013))],
                    z, z+h, p['旧红' if j%4 else '深书皮'])
    for i, (r, a) in enumerate(POTS):
        small_pot(pots, p, *polar(r, radians(a)), CAPS[i+1], rng)
    st.add('家具', '三层开格弧书架', g,
           note='石阶高差沿用旧案。四块圆弧板和两条斜侧板按近照与反向多视角拟合。')
    st.add('家具', '弧架立书与叠刊', books, note='据实拍分组和色块近似，未复制书名与原图。')
    st.add('绿植', '两只白釉盆', pots)


def shade(g, x, y, z, r, h, mat, rim, n=20):
    # Shallow opal-glass bowl, rolled rim and narrow metal finial.
    for u, v, a, b in ((0., .11, .13, .46), (.11, .4, .46, .78), (.4, .96, .78, 1.)):
        g.rod((x, y, z+h*u), (x, y, z+h*v), a*r, mat, n, b*r)
    g.rod((x, y, z+.96*h), (x, y, z+h), r*1.005, rim, n)
    ball(g, x, y, z-.008, .016, .016, .02, rim, 10, 6)


def chandelier(g, p, x, y):
    brass, opal = p['灯架铜'], p['乳白罩']
    g.rod((x, y, TOP-.029), (x, y, TOP), .047, brass, 18, .075)
    g.rod((x, y, TOP-.253), (x, y, TOP-.027), .013, brass, 12)
    g.rod((x, y, TOP-.265), (x, y, TOP-.222), .146, brass, 24)
    shade(g, x, y, TOP-.357, .177, .112, opal, brass, 26)
    for j in range(6):
        a = j*tau/6
        def arm(r, h, offset=0.):
            return x+r*cos(a+offset), y+r*sin(a+offset), TOP-h
        line = [arm(.122, .228), arm(.174, .237), arm(.226, .267), arm(.266, .278),
                arm(.308, .261), arm(.328, .232), arm(.332, .189)]
        for u, v in zip(line, line[1:]):
            g.rod(u, v, .008, brass, 8)
        if not j%2:
            g.rod(arm(.022, .029), arm(.148, .226), .006, brass, 7)
        ball(g, *arm(.331, .196), .032, .032, .023, brass, 10, 6)
        shade(g, *arm(.332, .182), .091, .081, opal, brass, 14)


def high_ceiling(st, p):
    g, lights = Shape(), Shape()
    y0, y1 = 1.317, 5.973
    # The measured suspension points sit under a higher slab on site.
    # Follow the inherited section in the master instead of cutting through it.
    left, mid, right = -10.711, -5.906, 1.303
    for y in (y0, y1):
        g.box((left+right)/2, y, 5.389, right-left, .264, .174, p['顶面'])
    for x in (left, mid, right):
        g.box(x, (y0+y1)/2, 5.357, .206, y1-y0+.427, .075, p['顶面'])
    for a, b in ((left, mid), (mid, right)):
        x = (a+b)*.5
        for sign in (-1, 1):
            y = (y0+y1)*.5 + sign*1.839
            g.box(x, y, 5.439, b-a-.201, .227, .072, p['槽底'])
            count = round((b-a-.265)/.073)
            for j in range(count):
                g.box(a+.147+j*(b-a-.296)/(count-1), y, 5.386, .029, .214, .034, p['收口'])
            for offset, width in ((.244, .244), (-.306, .39)):
                g.box(x, y+sign*offset, 5.392, b-a-.212, width, .166, p['顶面'])
            g.box(x, y-sign*.514, 5.454, b-a-.212, .053, .044, p['槽底'])
            for i in range(1, 7):
                sx = a+.32+(b-a-.64)*(i-.5)/6
                sy = y-sign*.278
                g.rod((sx, sy, 5.302), (sx, sy, 5.309), .054, p['铝边'], 12)
                g.rod((sx, sy, 5.3), (sx, sy, 5.302), .042, p['软白'], 12)
        for xx in (a+.247, b-.247):
            g.box(xx, (y0+y1)/2, 5.391, .287, 2.669, .169, p['顶面'])
            g.box(xx+(.162 if xx<x else -.162), (y0+y1)/2, 5.454, .035, 2.633, .044, p['槽底'])
    for x, y in LAMPS:
        chandelier(lights, p, x, y)
    st.add('顶棚', '高厅双框木格灯槽', g)
    st.add('顶棚', '高厅六臂乳白吊灯', lights,
           note='三处挂点按多向实拍。保留旧结构顶标高，缩短悬杆。')


def tile_plane(g, p, fixed, start, end, xwall, sign, z0, z1):
    """Thin glazed wall facing with recessed joints. sign points into the room."""
    count = max(1, round((end-start)/.463))
    rows = max(1, round((z1-z0)/.323))
    width, height = (end-start)/count, (z1-z0)/rows
    def body(u, z, w, h, depth, t, mat):
        d = fixed+sign*depth
        if xwall:
            g.box(d, u, z, t, w, h, p[mat])
        else:
            g.box(u, d, z, w, t, h, p[mat])
    body((start+end)/2, (z0+z1)/2, end-start, z1-z0, .002, .004, '细灰缝')
    for i in range(count):
        for j in range(rows):
            body(start+width*(i+.5), z0+height*(j+.5), width-.002, height-.002, .007, .006, '釉砖')


def landing(st, p):
    import dafu as h
    g, join, walls, base = Shape(), Shape(), Shape(), Shape()
    cuboid(g, WEST-.07, h.BACK, LO-.161, EAST+.065, NORTH+.074, LO, p['石面'])
    for i in range(1, 15):
        x = h.W+i*.99
        if WEST < x < EAST:
            cuboid(join, x, h.BACK, LO, x+.0028, NORTH, LO+.0007, p['交界'])
    for i in range(9, 14):
        y = .165+.99*i
        cuboid(join, WEST, y, LO, EAST, y+.003, LO+.0006, p['交界'])
    # Retain the measured width of the north vestibule. The west corridor
    # entrance remains in place, connected with a short plain return.
    y0 = 7.806
    cuboid(walls, h.W, y0, LO-.062, WEST, y0+.122, 5.536, p['暖墙'])
    cuboid(walls, WEST-.116, y0+.122, LO-.062, WEST, NORTH+.092, 5.536, p['暖墙'])
    cuboid(walls, EAST, RETURN, LO-.062, -5.009, h.BACK, 5.476, p['暖墙'])
    cuboid(walls, EAST, h.BACK+.12, LO-.062, EAST+.112, NORTH+.092, 5.536, p['暖墙'])
    cuboid(walls, WEST, NORTH, LO+3.033, EAST, NORTH+.092, 5.536, p['暖墙'])
    # Return side trims near the six noses. No panels continue behind the flight.
    zband = LO+1.496
    for x, start, sign in ((WEST, y0, 1), (EAST, RETURN, -1)):
        y1 = NORTH if sign==1 else h.BACK
        tile_plane(walls, p, x, start, y1, True, sign, LO+.139, zband)
        base.box(x+sign*.016, (start+y1)/2, LO+.0695, .032, y1-start, .139, p['瓷黑'])
        base.box(x+sign*.007, (start+y1)/2, zband+.012, .014, y1-start, .024, p['瓷黑'])
    tile_plane(walls, p, y0, h.W, WEST, False, -1, LO+.139, zband)
    base.box((WEST+h.W)/2, y0-.016, LO+.0695, WEST-h.W, .032, .139, p['瓷黑'])
    base.box((WEST+h.W)/2, y0-.007, zband+.012, WEST-h.W, .014, .024, p['瓷黑'])
    xe, xw = X+R, X+R-5*STEP
    for j in range(7):
        u = max(EAST, xe-j*STEP)
        v = min(-5.009, xe-(j-1)*STEP)
        z = HI-j*RISE
        if j:
            cuboid(base, u, RETURN-.135, z, v, RETURN-.023, z+.007, p['瓷黑'])
        cuboid(base, u, RETURN-.032, z, v, RETURN, z+.157, p['瓷黑'])
        if j and j<6:
            cuboid(base, u-.011, RETURN-.133, z-RISE, u, RETURN-.031, z+.007, p['瓷黑'])
    # A black tapered line runs across the tiled slope and returns level at both ends.
    finish = zband+6*RISE
    def slope(x):
        return zband+(finish-zband)*min(1., max(0., (x-xw)/(xe-xw)))
    for j in range(7):
        u, v = max(EAST, xe-j*STEP), min(-5.009, xe-(j-1)*STEP)
        foot = HI-j*RISE+.157
        for row in range(5):
            x0, x1 = u+.001, v-.001
            high = lambda x: min(slope(x), foot+(row+1)*.305)
            z = foot+row*.305+.001
            pts = [(x0, z), (x1, z), (x1, high(x1)-.001), (x0, high(x0)-.001)]
            walls.shell([(x, RETURN, zz) for x, zz in pts],
                        [(x, RETURN-.01, zz) for x, zz in pts], p['釉砖'])
    for a, b, z, zz in ((EAST, xw, zband, zband), (xw, xe, zband, finish),
                       (xe, -5.009, finish, finish)):
        beam(base, (a, RETURN-.014, z+.012), (b, RETURN-.014, zz+.012),
             .009, .024, p['瓷黑'], (0, 1, 0))
    # The moulded reveal at the old west end changes height where each riser meets it.
    for j in range(7):
        y = Y-R+(j-1)*STEP
        z = HI-j*RISE
        for k in range(3, 6):
            lo, hi = .42+k*.708, .42+k*.708+.692
            stop = HI-(k-3)*2*RISE
            start, end = max(y, lo), min(y+STEP, hi)
            if end>start:
                if z<stop-.001:
                    cuboid(base, h.W+.083, start, z, h.W+.118, end, stop,
                           p['展板' if k%2 else '棕赤'])
                    if end==hi:
                        cuboid(base, h.W+.116, hi-.005, z, h.W+.126, hi+.007, stop, p['米金'])
                cuboid(base, h.W+.118, start, z, h.W+.121, end, z+.015, p['收口'])
    cuboid(base, h.W+.008, Y-R+5*STEP, LO, h.W+.084, 5.302, LO+.019, p['展牌'])
    st.add('地面', '低厅至北门磨石', g)
    st.add('地面', '低厅石面分缝', join)
    st.add('围合', '低厅白砖与两处转角', walls,
           note='柜后与北门按实拍回推。西侧用短白墙衔接既有廊门，保留原厅宽。')
    st.add('围合', '低厅阶脚与坡向黑线', base)


def vestibule_top(st, p):
    import dafu as h
    g, fixtures = Shape(), Shape()
    cuboid(g, WEST-.116, h.BACK, TOP, EAST+.112, NORTH+.092, 5.536, p['顶面'])
    # The left strip has four ribs. Two broader coffers carry suspended glass bowls.
    x0, x1, x2, x3 = -13.82, -10.584, -9.925, -7.51
    a, b = 7.943, 12.791
    for u, v in ((WEST, x0), (x1, x2), (x3, EAST)):
        cuboid(g, u, a, DROP, v, b, TOP, p['顶面'])
    for ya, yb in ((7.814, a), (b, NORTH)):
        cuboid(g, WEST, ya, DROP, EAST, yb, TOP, p['顶面'])
    for i in range(1, 5):
        y = a+(b-a)*i/5
        g.box((x0+x1)/2, y, (TOP+DROP)/2, x1-x0, .188, TOP-DROP, p['顶面'])
    g.box((x2+x3)/2, (a+b)/2, (TOP+DROP)/2, x3-x2, .226, TOP-DROP, p['顶面'])
    for x in ((WEST+x0)/2, (x1+x2)/2, (x3+EAST)/2):
        for j in range(5):
            y = a+(b-a)*(j+.5)/5.
            fixtures.rod((x, y, DROP-.008), (x, y, DROP), .057, p['铝边'], 14)
            fixtures.rod((x, y, DROP-.01), (x, y, DROP-.008), .044, p['乳白罩'], 14)
    for y in ((3*a+b)/4, (a+3*b)/4):
        x = (x2+x3)/2
        fixtures.rod((x, y, TOP-.037), (x, y, TOP), .079, p['铝边'], 14)
        for j in range(3):
            t = tau*j/3
            fixtures.rod((x+.032*cos(t), y+.032*sin(t), TOP-.032),
                         (x+.266*cos(t), y+.266*sin(t), TOP-.336), .006, p['铝边'], 7)
        shade(fixtures, x, y, TOP-.462, .313, .154, p['乳白灯'], p['铝边'], 26)
    st.add('顶棚', '低厅肋条与方槽', g)
    st.add('顶棚', '低厅双碗垂灯', fixtures)


def north(st, p):
    fixed = Shape()
    y, z = NORTH-.034, LO+2.29
    metal = p['铜框深']
    for x in JAMBS:
        fixed.box(x, y, LO+1.5165, .055, .082, 3.033, metal)
    for h, t in ((LO+.023, .046), (z, .063), (LO+3.008, .05)):
        fixed.box((WEST+EAST)/2, y, h, WIDTH, .083, t, metal)
    # The translucent rear sheet closes the unmeasured continuation. Leave
    # both pairs separately pivoted in their closed position on this level.
    fixed.box((WEST+EAST)/2, NORTH+.077, LO+1.516, WIDTH, .017, 3.032, p['玻璃背光'])
    for i, (u, v) in enumerate(zip(JAMBS, JAMBS[1:])):
        x = (u+v)/2
        fixed.box(x, y, (z+LO+3.014)/2, v-u-.052, .014, LO+3.014-z-.036, p['玻璃'])
        if i not in DOORS:
            fixed.box(x, y, LO+1.145, v-u-.052, .014, 2.217, p['玻璃'])
            fixed.box(x, y-.012, LO+1.024, v-u-.054, .007, .126, p['绿条'])
            for zz in (.975, 1.073):
                fixed.box(x, y-.016, LO+zz, v-u-.054, .002, .004, p['米金'])
            continue
        for side, tag in ((1, '西'), (-1, '东')):
            hinge, lock = ((u+.031, x-.004) if side==1 else (v-.031, x+.004))
            cx = (hinge+lock)*.5
            w = abs(lock-hinge)
            leaf = Shape()
            for xx in (hinge+side*.028, lock-side*.028):
                leaf.box(xx, y, LO+1.151, .056, .066, 2.203, metal)
            for zz in (.088, 2.219):
                leaf.box(cx, y, LO+zz, w-.112, .066, .067, metal)
            leaf.box(cx, y, LO+1.154, w-.112, .012, 2.068, p['玻璃'])
            leaf.box(cx, y-.011, LO+1.024, w-.112, .008, .126, p['绿条'])
            for zz in (.975, 1.073):
                leaf.box(cx, y-.016, LO+zz, w-.112, .002, .004, p['米金'])
            leaf.rod((cx, y-.019, LO+1.024), (cx, y-.015, LO+1.024), .036, p['米金'], 14)
            leaf.rod((cx, y-.020, LO+1.024), (cx, y-.019, LO+1.024), .028, p['绿条'], 14)
            xx = lock-side*.102
            for sy in (-1., 1.):
                yy = y+.073*sy
                leaf.rod((xx, yy, LO+.493), (xx, yy, LO+1.872), .014, metal, 12)
                for zz in (.614, 1.753):
                    leaf.rod((xx, y, LO+zz), (xx, yy, LO+zz), .015, metal, 10)
            for h in (.197, 1.956):
                leaf.rod((hinge, y, LO+h), (hinge, y, LO+h+.123), .015, p['细铜'], 10)
            ob = st.add('玻璃门', '低厅北门'+str(DOORS.index(i)+1)+tag+'扇',
                        leaf, (hinge, y, LO+.047),
                        note='北端两对红铜框玻璃扇。近西一对实拍敞开，门外动线未核，模型合扇展示。')
            ob['北门转轴'] = '本地 Z 轴'
    x = (JAMBS[1]+JAMBS[2])/2
    fixed.box(x, NORTH-.045, LO+3.143, .344, .047, .146, p['墨钢'])
    fixed.box(x, NORTH-.071, LO+3.143, .298, .006, .092, p['绿条'])
    fixed.box(x, NORTH-.076, LO+3.143, .19, .006, .013, p['安全灯'])
    for sign in (-1., 1.):
        beam(fixed, (x-.101, NORTH-.076, LO+3.143), (x-.068, NORTH-.076, LO+3.143+.029*sign),
             .005, .012, p['安全灯'], (0, 1, 0))
    st.add('玻璃门', '低厅北门上亮与格框', fixed,
           note='立面分格据北向镜头。门后设独立浅色透光衬片，不代表院内实物。')
    pot = Shape()
    tuft(pot, p, -9.58, 12.56, LO, .174, 1.049, Random(122418))
    st.add('绿植', '北门右盆', pot)


# Thin applied bronze characters above the west cases. Each hexadecimal
# coordinate pair describes one pen position in a 16 by 16 local square.
BRONZE = {
    '诚': '1133 15353b5a 63e3 636a5d 67878a7b a0a6bcdefb b0d2 d6bb8e',
    '信': '512618 343f 8192 63f3 75d5 77d7 69e9ee6e69',
    '友': '13f3 71574a1d 66c6aa7c5e 688abcee',
    '善': '3243 b293 13d3 8388 35c5 16e6 4758 b7a8 09f9 3bcbce3e3b',
    '爱': 'd122 2344 6485 d3b5 1816e6d8 28e8 685a3d1e 6aca9d6e 7badee',
    '国': '11e1ee1e11 34c4 848c 47b7 a9bb 3ccc',
    '敬': '1383 2124 6164 342617 26868d7e 38585b3b38 a29186 a4f4 d5bc8e 98bcfe',
    '业': '515e a1ae 244a d3ba 1efe',
    '公': '623514 92c5e6 773cce b9ee',
    '正': '12e2 828d 87d7 484d 1dfd',
    '法': '1234 0638 2e5a a1a7 64e4 47f7 a75ddd c9ee',
    '治': '1133 1638 2e5a a166d5 c3e6 79d9dd7d79',
    '自': '9173 33d3de3e33 36d6 39d9',
    '由': '24d4de2e24 818e 29d9',
    '平': '22d2 828f 3457 d4b7 19f9',
    '等': '2114 2262 3244 a184 92e2 a2b4 8589 36c6 18f8 1afa b8beae 4b6d',
    '文': '7192 13e3 c58a5c1e 468abdee',
    '明': '12525c1c12 1757 82d2dece 828a6e 86d6 8ada',
    '和': '6122 434e 1565 351a 4668 95d5dd9d95',
    '谐': '1133 05353d5b 6167a6 6393 b1b7e7f5 b5e2 998a 6aeaef6f6a 6cec',
    '富': '7182 1513d3d5 35b5 46b6b84846 2adade2e2a 2cdc 8a8e',
    '强': '1151552528585d3d 72d2d57572 78d8db7b78 a5ae 6ede cced',
    '民': '1d12c2c616 18e8 1d5b 86aaceedfa',
    '主': '6192 24d4 848d 38c8 1ded',
    '社': '2133 14542718 363e 3658 76e6 b1be 6efe',
    '会': '713515 71b5e6 46b6 18e8 783dcd a9ee',
    '义': '7193 c28a5d1e 328abdee',
    '核': '1555 313e 3519 3658 91a2 63e3 a47a99 c67b5d e9bc7e abde',
    '心': '281c 454d6eaececb 6195 b5e9',
    '价': '513518 343f 928570 92c5e6 877b6e c7ce',
    '值': '513518 343e 62e2 a1a5 75d5de7e75 77d7 79d9 7bdb 5efe',
    '观': '1262472c1d 156c 81e1ea 818a b5b99c7e bbceeeec',
    '士': '13e3 818d 3dcd',
}


def bronze(g, p):
    for col, y0 in zip(('诚信友善', '爱国敬业', '公正法治', '自由平等',
                        '文明和谐', '富强民主', '核心价值观', '社会主义'),
                       (9.36, 9.62, 10.01, 10.27, 10.66, 10.92, 11.262, 11.448)):
        unit = .0096 if len(col)==4 else .0082
        for i, ch in enumerate(col):
            top = 4.889-i*(.186 if len(col)==4 else .151)-(0 if i<2 or len(col)>4 else .062)
            for line in BRONZE[ch].split():
                dots = [(WEST+.0065, y0+(int(u, 16)-7.5)*unit, top-int(v, 16)*unit)
                        for u, v in zip(line[::2], line[1::2])]
                for a, b in zip(dots, dots[1:]):
                    beam(g, a, b, .013, 1.13*unit, p['细铜'], (1, 0, 0))
    g.box(WEST+.006, 11.09, 4.497, .012, .012, .771, p['细铜'])


def west_panels(st, p):
    g = Shape()
    bronze(g, p)
    rng = Random(357)
    for i, centre in enumerate((9.584, 11.654)):
        z = LO+1.517
        # Rounded aluminium return profiles, inset behind a continuous front pane.
        for inset, d, surface, mat in ((0., .069, .054, '细铜'), (.055, .108, .038, '青框'),
                                      (.082, .122, .014, '青框')):
            r = .128-inset
            w, h = .974-inset, .608-inset
            loop = []
            for j, (cy, cz) in enumerate(((w-r, h-r), (-w+r, h-r), (-w+r, -h+r), (w-r, -h+r))):
                if j%2!=i:
                    loop.append((centre+(w if cy>0 else -w), z+(h if cz>0 else -h)))
                    continue
                for k in range(6):
                    a = pi*.5*(j+k/5.)
                    loop.append((centre+cy+r*cos(a), z+cz+r*sin(a)))
            g.shell([(WEST+d-surface, y, v) for y, v in loop],
                    [(WEST+d, y, v) for y, v in loop], p[mat])
        if not i:
            g.box(WEST+.126, centre, z, .008, 1.715, .98, p['灯箱'])
            g.box(WEST+.131, centre, z-.108, .002, 1.675, .692, p['展牌'])
            g.box(WEST+.132, centre+.288, z+.307, .005, 1.018, .128, p['软白'])
            for j in range(12):
                g.box(WEST+.133, centre+.28, z+.148-j*.049, .005, rng.uniform(.739, .964),
                      .008, p['墨纹'])
            for j in range(3):
                g.box(WEST+.132, centre-.514, z+.316-.132*j, .003, .47, .098, p['软白'])
            for n, mat in enumerate(('朱砂', '书脊青', '书脊灰')):
                g.box(WEST+.136, centre-.474+.102*n, z-.035-.132*n, .003, .20, .157, p[mat])
        else:
            g.box(WEST+.126, centre-.225, z, .008, 1.058, .973, p['湖蓝'])
            g.box(WEST+.132, centre-.225, z+.395, .005, .724, .032, p['墨纹'])
            for j, mat in enumerate(('封蓝', '旧红', '书脊青', '深墨')):
                u = centre-.643
                zz = z+.222-.156*j
                g.box(WEST+.134, u, zz, .006, .119, .127, p[mat])
                for n in range(6):
                    g.box(WEST+.133, u+.147+.143*n, zz, .005, .131, .127, p['纸面'])
                    for k in range(2):
                        g.box(WEST+.138, u+.119+.057*k+.143*n, zz, .003, .038,
                              rng.uniform(.046, .087), p[('书脊黄','书脊灰','墨纹')[(n+k+j)%3]])
            g.box(WEST+.126, centre+.615, z, .008, .477, .975, p['深墨'])
            for j in range(8):
                g.box(WEST+.134, centre+.610, z+.301-.071*j, .004, rng.uniform(.286, .411),
                      .019, p['米金' if j%2 else '书脊黄'])
        g.box(WEST+.147, centre, z, .009, 1.738, .995, p['玻璃'])
    st.add('展陈', '低厅西墙双橱窗', g,
           note='双窗铜色圆角边和青色衬底据实拍，内图及通知仅示意版式。')


# Hand-drawn strokes in a ten-unit grid, limited to visible public labels.
# On a west-facing panel the viewer's right points south.
LETTERS = {
    '2': '13 21 61 82 84 16 18 88',
    '4': '70 15 85|70 79',
    '小': '40 48 39 29|23 16 07|63 86',
    '时': '01 07|01 31 37 07|04 34|42 92|70 78 69 59|44 55',
    '微': '20 01|23 04|14 19|30 32 62 60|41 42|34 64|39 36 56 58 66|80 63|73 93|83 77 69|74 88',
    '型': '00 50|03 53|10 14 05|40 45|61 64|80 85 75|16 76|46 49|09 89',
    '图': '00 09 89 80 00|22 61 52 23|32 54 74|34 55|36 57',
    '书': '12 62 65|05 85 88 79 69|30 39|71 82',
    '馆': '10 02|12 32 23|14 19 27|60 71|42 92 93|43 44 74 75 45 48 88 87 47',
    '杭': '02 32|10 19|12 05|13 34|50 61|42 92|49 57 54 74 78 89 98',
    '州': '12 04|20 27 19|33 44|50 58|63 74|80 89',
    '第': '10 02|11 41|21 32|60 42|61 91|71 82|13 83 85 25 16 86 88 78|43 49|46 18 09',
    '二': '12 82|08 98',
    '中': '02 07 87 82 02|40 49',
    '学': '10 22|40 51|80 62|04 03 93 94|25 65 47 49 39|07 87',
    '院': '09 00 30 13 35 26 16|50 61|32 92 93|44 84|36 96|56 48 39|76 79 99 98',
    '士': '03 93|40 48|18 78',
    '风': '09 15 10 80 86 99 98|22 66|62 26',
    '采': '80 11|13 24|33 44|82 64|05 95|43 49|45 18 08|45 78 88',
}


def letter(g, mat, x, y, z, text, unit, vertical=False, depth=.002):
    for i, ch in enumerate(text):
        y0, z0 = y-(0 if vertical else 11*i)*unit, z-(12*i if vertical else 0)*unit
        for path in LETTERS[ch].split('|'):
            controls = [(x, y0-int(q[0])*unit, z0-int(q[1])*unit) for q in path.split()]
            for a, b in zip(controls, controls[1:]):
                beam(g, a, b, depth, unit*.79, mat, (1, 0, 0))


def panel_grid(st, p):
    g = Shape()
    # Four, four and three plaques. No portraits, names, codes or personal details.
    rng = Random(431)
    for j, cols in enumerate((4, 4, 3)):
        for i in range(cols):
            y, z = 11.887-.886*i, 4.949-.359*j
            g.box(EAST-.025, y, z, .05, .746, .305, p['栏衬'])
            g.box(EAST-.0535, y+.239, z, .007, .247, .287, p[('书脊灰', '封蓝', '墨纹')[(i+j)%3]])
            for k in range(6):
                w = rng.uniform(.226, .389) if k in (0, 5) else rng.uniform(.357, .414)
                g.box(EAST-.053, y+.071-w*.5, z+.084-.034*k, .006, w, .008, p['墨纹'])
    letter(g, p['细铜'], EAST-.005, 8.657, 5.063, '院士风采', .011, True, .010)
    st.add('展陈', '院士风采十一块展牌', g,
           note='按原片四、四、三分组。保留标题，肖像、姓名与小字均抽象为色块。')


def books(g, p, rng, x, y, z, col, row):
    """Loose groups of spines at staggered depths behind a flush glass door."""
    size = rng.randint(8, 13)
    colours = ('深书皮', '旧红', '书页', '封蓝', '书脊青', '深墨', '书脊黄', '书脊灰')
    widths = [rng.uniform(.021, .056) for _ in range(size)]
    factor = min(1., .491/sum(widths))
    lean = .086*sin(col*4.9+row*5.2)
    u = y+sum(widths)*factor*.5
    for i, width in enumerate(widths):
        first = len(g.verts)
        w = width*factor
        h = rng.uniform(.182, .274)
        depth = rng.uniform(.158, .216)
        front = x+.044+rng.uniform(0, .032)
        spine = colours[(i+rng.randint(0, 4)+col*3+row)%8]
        if col in (2, 3) and row==0:
            spine = ('旧红', '书页', '旧红')[i%3]
        g.box(front+depth*.5, u-w*.5, z+h*.5, depth, w-.001, h, p[spine])
        g.box(front+.009+depth*.46, u-w*.5, z+h+.0009,
              depth*.92, w-.006, .0018, p['书页'])
        if (i+row)%3:
            g.box(front-.0011, u-w*.5, z+.044, .0021, w-.002, .026, p['絮白'])
        if not (i+col)%3:
            g.box(front-.0012, u-w*.5, z+h-.032, .0024, w-.003, .009, p['米金'])
        for k in range(first, len(g.verts)):
            xx, yy, zz = g.verts[k]
            g.verts[k] = xx, yy+lean*(zz-z), zz
        u -= w


def terminal(g, p, x, y, z):
    # Only abstract UI strokes and status lights, no functional codes.
    g.box(x+.028, y, z, .058, .638, .693, p['柜体'])
    g.box(x-.006, y+.059, z+.002, .021, .327, .513, p['墨钢'])
    g.box(x-.019, y+.059, z+.004, .005, .29, .471, p['冷屏'])
    g.box(x-.022, y+.059, z+.197, .002, .251, .017, p['框灰'])
    g.box(x-.022, y+.059, z-.154, .002, .149, .041, p['灯箱'])
    for j in range(5):
        g.box(x-.022, y+.056, z+.106-j*.039, .002, .203-.021*(j%3), .008, p['书脊灰'])
    g.rod((x-.015, y+.059, z+.299), (x, y+.059, z+.299), .015, p['墨钢'], 14)
    g.box(x-.004, y-.205, z+.123, .007, .139, .197, p['书脊黄'])
    for i in range(7):
        g.box(x-.009, y-.205, z+.187-.021*i, .003, .104-.013*(i%3), .005, p['墨纹'])
    g.box(x-.006, y-.202, z-.038, .017, .053, .104, p['墨钢'])
    g.box(x-.006, y-.205, z-.188, .016, .084, .048, p['指示灯'])
    for side in (-1, 1):
        g.rod((x-.016, y-.205+side*.02, z-.188),
              (x-.012, y-.205+side*.02, z-.188), .009, p['细铜'], 10)


def library(st, p):
    shell, panels, doors, stock, screen, led = [Shape() for _ in range(6)]
    x, rear = CASE_X, EAST-.043
    rng = Random(1631)
    bottom, height = CASE_BASE+.028, .358
    front_top = bottom+height*5
    for i in range(4):
        v = CASE_END-i*BAY
        y = v-BAY/2
        # Floor button feet, shared vertical side cheeks and header cassettes.
        for dy in (.072, BAY-.072):
            for dx in (.063, .318):
                shell.rod((x+dx, v-dy, LO), (x+dx, v-dy, CASE_BASE), .025, p['墨钢'], 10)
                shell.rod((x+dx, v-dy, LO), (x+dx, v-dy, LO+.015), .034, p['铝边'], 10)
        cuboid(shell, x, v-BAY+.002, CASE_BASE, rear, v-.002, bottom, p['柜体'])
        cuboid(shell, x, v-BAY+.002, front_top, rear, v-.002, CASE_TOP, p['柜体'])
        shell.box(x-.004, y, CASE_TOP-.078, .012, BAY-.081, .084, p['墨钢'])
        text = ('杭州第二中学', '24小时微型图书馆', '杭州第二中学24小时微型图书馆', '24小时微型图书馆')[i]
        label_x = v-.073-(.467 if i==3 else 0.)
        letter(led, p['红字'], x-.011, label_x, CASE_TOP-.046, text, .0071)
        for dy in (.014, BAY/2, BAY-.014):
            shell.box((x+rear)/2, v-dy, (bottom+front_top)/2, rear-x, .024,
                      front_top-bottom, p['柜体'])
        for half in (0, 1):
            col = 2*i+half
            u = v-BAY*(.25+.5*half)
            if col in (1, 5):
                terminal(screen, p, x, u, front_top-height)
            for j in range(2 if col in (1, 5) else 0, 5):
                z = front_top-height*(j+.5)
                shell.box((x+rear)/2, u, z-height*.5+.009, rear-x, .634, .018, p['柜体'])
                panels.box(x+.318, u, z+.009, .014, .632, height-.018, p['灯箱'])
                panels.box(x+.138, u, z+height*.5-.007, .252, .56, .01, p['灯箱'])
                for t in (-1, 1):
                    panels.box(x+.168, u+t*.292, z+.009, .288, .018, height-.018, p['灯箱'])
                    doors.box(x+.005, u+t*.296, z, .027, .041, height-.004, p['框灰'])
                    doors.box(x+.005, u, z+t*.158, .027, .551, .038, p['框灰'])
                doors.box(x+.011, u, z, .01, .552, .279, p['透窗'])
                doors.rod((x-.012, u-.294, z+.12), (x-.008, u-.294, z+.12), .006, p['铝边'], 8)
                books(stock, p, rng, x, u, z-height*.5+.018, col, j)
    for y in (CASE_END-.071, CASE_START+.071):
        shell.box(x+.146, y, CASE_TOP+.047, .065, .077, .094, p['柜体'])
        shell.box(x+.056, y, CASE_TOP+.099, .241, .087, .034, p['柜体'])
        ball(shell, x-.044, y, CASE_TOP+.066, .026, .026, .026, p['消光'], 10, 6)
    st.add('展陈', '微型图书馆四组柜体', shell)
    st.add('展陈', '微型图书馆冷光衬板', panels)
    st.add('展陈', '微型图书馆三十六窗', doors)
    st.add('展陈', '微型图书馆书列', stock, note='按每格实拍色系与陈列密度近似，无封面细节。')
    st.add('展陈', '微型图书馆双触屏', screen, note='保留触屏位置、刷卡口、状态灯。界面不含个人信息与二维码。')
    st.add('展陈', '微型图书馆红色横显', led,
           note='从横显可见片段提取校名与功能名。静态手拟字，省略滚动和临时提示。')


# Upper north wall. The second return measured farther east lies beyond the
# existing room limit. The west opening is closed, with the old handle geometry.
OPENING = (-1.774, .312)
PLASTER, FRAME_FRONT = 7.241, 7.645
RED = (-4.125, -2.38, 7.540)


def high_door(st, p, g, old_mid, old_y):
    a, b = OPENING
    mid = (a+b)*.5
    choices = {p['雾面']: colour(st.key+'烟色磨砂', (.087, .103, .092), .327, .16),
               p['湖蓝']: colour(st.key+'浅蓝弧膜', (.221, .367, .504), .27, .09),
               p['黄铜']: colour(st.key+'门柄铜', (.196, .081, .032), .29, .64)}
    g.mats = [choices.get(mat, mat) for mat in g.mats]
    g.verts = [(mid+(x-old_mid)*2.064/1.984, min(y-old_y+FRAME_FRONT+.143, FRAME_FRONT+.144),
                HI+.012+(z-HI)*2.481/2.262) for x, y, z in g.verts]
    # The timber subframe is set back from the wall face. A continuous stone
    # threshold connects it to the terrazzo. The sign carries no small text.
    cuboid(g, a, PLASTER, HI, b, FRAME_FRONT+.145, HI+.012, p['瓷黑'])
    g.box(mid, FRAME_FRONT+.043, 5.239, .291, .014, .097, p['绿条'])
    for u in (-.033, .033):
        g.box(mid+u, FRAME_FRONT+.035, 5.239, .054, .002, .012, p['米金'])
    g.rod((mid+.056, FRAME_FRONT-.047, HI+.961), (mid+.056, FRAME_FRONT-.022, HI+.961),
          .026, p['黄铜'], 14)
    for sign in (-1., 1.):
        x = mid+.431*sign
        for level in (.839, 1.539):
            for dz in (-.064, .064):
                g.box(x, FRAME_FRONT-.016, HI+level+dz, .573, .002, .003, p['铝边'])
    st.add('围合', '北墙双扇弧纹磨砂门', g,
           note='保留原弧纹与把手。门洞、门框深度取多向实拍，闭合展示，不推演门内空间。')


def upper(st, p):
    import dafu as h
    walls, panels = Shape(), Shape()
    a, b = OPENING
    u, v, y = RED
    for x0, x1, y0 in ((-5.009, -4.806, 7.083), (-4.806, u, 7.500),
                       (u, v, y+.024), (v, a, PLASTER), (b, h.E, PLASTER)):
        cuboid(walls, x0, y0, HI, x1, h.BACK, TOP, p['暖墙'])
        if (x0, x1)!=(u, v):
            cuboid(walls, x0, y0-.012, HI, x1, y0, HI+.061, p['灰石'])
    cuboid(walls, a, PLASTER, HI+2.506, b, h.BACK, TOP, p['暖墙'])
    cuboid(walls, a, FRAME_FRONT+.145, HI, b, h.BACK, HI+2.506, p['暖墙'])
    for xc in (a+.0055, b-.0055):
        walls.box(xc, FRAME_FRONT+.0725, HI+1.253, .011, .145, 2.506, p['暖墙'])
    for i in range(3):
        walls.box(v+.065+.157*i, PLASTER-.039, HI+1.249, .046, .078, 2.498, p['展牌'])
    # The plaster height follows the existing slab. Gold lettering and the
    # notice content are only arranged as blocks. No portrait or copied text.
    cuboid(panels, u, y, HI+.053, v, y+.024, TOP-.146, p['朱砂'])
    for z in (HI+.038, TOP-.128):
        panels.box((u+v)/2, y-.002, z, v-u, .033, .031, p['细铜'])
    for i in range(2):
        x = (u+v)/2+(i-.5)*.278
        z = 4.673-.687*i
        for j in range(2):
            panels.box(x+.076*j, y-.007, z-.190*j, .662+.193*j, .014, .105-.059*j, p['米金'])
    # The original east return truncates the last part of the display.
    x, z = 1.446, 4.270
    panels.box(x, PLASTER-.025, z, 1.418, .049, 2.112, p['朱砂'])
    panels.box(x, PLASTER-.052, z, 1.302, .012, 1.974, p['米金'])
    panels.box(x, PLASTER-.062, z, 1.277, .012, 1.949, p['纸面'])
    for j, width in enumerate((.464, .553, .622, .581, .604, .487)):
        panels.box(x-.568+width*.5, PLASTER-.071, z+.641-.157*j,
                   width, .006, .036, p['朱砂'])
    for j in range(3):
        panels.box(x-.068, PLASTER-.071, z-.712-.036*j, .938-.116*j, .006, .011, p['枫色'])
    st.add('围合', '弧阶上口门套与收墙', walls)
    st.add('展陈', '上口红墙与右侧图板', panels,
           note='红墙宽度按落地边线估计，顶缘顺接旧顶。右侧图板缩至既有东墙，图文均为简化色块。')


def install(st, p):
    import dafu as h
    require((h.X, h.Y, h.R, h.STEP, h.HI, h.LO)==(X, Y, R, STEP, HI, LO)
            and abs(h.RISE-RISE)<.0001, 'Dafu stair scale')
    stonework(st, p)
    q = palette(st.key, p)
    for make in (shelf, high_ceiling, landing, vestibule_top, north, west_panels, panel_grid, library, upper):
        make(st, q)


def verify(sc):
    """Read back actual geometry in either the local room or the joined scene."""
    import dafu as h
    def objects(*labels):
        return [sc.objects[h.KEY+label] for label in labels]
    def bvh(*labels):
        return tree(objects(*labels), h.FRAME)
    def face_count(label, mat):
        me = objects(label)[0].data
        slot = me.materials.find(h.KEY+mat)
        return sum(f.material_index==slot for f in me.polygons)
    run = bvh('门厅与低厅', '六级直段和弧段', '低厅至北门磨石')
    trim = bvh('低厅阶脚与坡向黑线', '校训六屏与金边')
    all_geom = tree(nearby(sc, h.FRAME, (h.W, 2.67, LO-.01), (h.E, NORTH, 5.18)), h.FRAME)
    down, up = Vector((0, 0, -1)), Vector((0, 0, 1))
    samples = 0
    def clear(x, y, z):
        nonlocal samples
        pt = Vector((x, y, z+.012))
        floor = run.ray_cast(pt, down, .024)[0]
        require(floor and abs(floor.z-z)<.0005, f'Dafu lower contact {x} {y} {z}')
        hit = all_geom.ray_cast(pt, up, 2.046)[0]
        require(not hit, f'Dafu lower clearance {x} {y} {z} {hit}')
        samples += 1
    for j in range(7):
        z, a = HI-j*RISE, R+(.5-j)*STEP
        for offset in (-.295, -.1475, 0., .1475, .295):
            clear(-9.87+offset, Y-a, z)
            clear(X+a, 6.496+offset, z)
        for i in range(8):
            clear(X-.052-.212*i, Y-a, z)
        clear(h.W+.178, Y-a, z)
        clear(X+a, RETURN-.157, z)
        west = trim.ray_cast(Vector((h.W+.382, Y-a, z+.012)), Vector((-1, 0, 0)), .387)[0]
        north_hit = trim.ray_cast(Vector((X+a, RETURN-.225, z+.08)), Vector((0, 1, 0)), .23)[0]
        require(west and h.W+.08<west.x<h.W+.132, f'Dafu west end {j}')
        require(north_hit and abs(north_hit.y-RETURN+.032)<.0001, f'Dafu skirt {j}')
    # Two crossing routes from the landing to the closed north pair and the kiosk.
    for offset in (-.285, 0., .285):
        for i in range(35):
            t = i/34.
            clear(-9.87+offset-2.694*min(1., t*2.), 5.143+7.586*t, LO)
        for i in range(17):
            clear(-7.056-.103*i, 6.496+offset, LO)
        for i in range(33):
            clear(-8.556+offset, 6.563+.186*i, LO)
    # The measured upper surround must leave both the door approach and
    # the transverse route behind the top stair clear of cases and plants.
    for i in range(29):
        for offset in (-.292, .0, .292):
            clear(-4.966+.191*i, 5.77+offset, HI)
    for i in range(10):
        for offset in (-.376, .0, .376):
            clear(-.731+offset, 6.12+.111*i, HI)
    timber = bvh('北墙双扇弧纹磨砂门')
    upper_wall = bvh('弧阶上口门套与收墙')
    for x in (-1.23, -.235):
        start = Vector((x, 7., 4.114))
        hit = timber.ray_cast(start, Vector((0, 1, 0)), .77)[0]
        require(hit and abs(hit.y-FRAME_FRONT)<.022, 'Dafu closed leaf')
        require(not upper_wall.ray_cast(start, Vector((0, 1, 0)), .715)[0], 'Dafu reveal')
    for x in (OPENING[0]-.036, OPENING[1]+.038):
        hit = upper_wall.ray_cast(Vector((x, 7., 4.175)), Vector((0, 1, 0)), .31)[0]
        require(hit and abs(hit.y-PLASTER)<.001, 'Dafu upper facing')
    wood = bvh('三层开格弧书架')
    for i in range(3):
        for deg in (33., 43., 53.):
            a = radians(deg)
            x, y = polar(RADII[i+1]-.057, a)
            z = (CAPS[i]+CAPS[i+1])*.5
            hit = wood.ray_cast(Vector((x, y, z)), Vector((sin(a), -cos(a), 0.)), .81)[0]
            require(hit and abs((hit.x-X)*sin(a)-(hit.y-Y)*cos(a)-BACKS[i])<.002,
                    f'Dafu open shelf {i} {deg}')
    lamps = bvh('高厅六臂乳白吊灯')
    for x, y in LAMPS:
        hit = lamps.ray_cast(Vector((x, y, TOP-.46)), up, .51)[0]
        require(hit and TOP-.406<hit.z<TOP-.335, 'Dafu chandelier')
    windows = bvh('微型图书馆三十六窗')
    screens = bvh('微型图书馆双触屏')
    panes = 0
    for i in range(8):
        y = CASE_END-(i+.5)*BAY*.5
        for j in range(5):
            z = CASE_BASE+.028+(4.5-j)*.358
            sensor = i in (1, 5) and j<2
            probe = Vector((CASE_X-.162, y, z))
            ray = Vector((1, 0, 0))
            cell = windows.ray_cast(probe, ray, .221)[0]
            screen = screens.ray_cast(probe, ray, .221)[0]
            require((cell is None)==sensor and (screen is not None)==sensor, f'Dafu kiosk {i} {j}')
            panes += int(cell is not None)
    require(panes==36 and face_count('微型图书馆三十六窗', '透窗')==216, 'Dafu library glazing')
    require(face_count('院士风采十一块展牌', '栏衬')==66, 'Dafu wall plaques')
    require(sum('北门转轴' in ob for ob in sc.objects if ob.name.startswith(h.KEY))==4, 'Dafu north leaves')
    return dict(radius_m=R, tread_m=STEP, shelf_openings=3, skirts=14, path_samples=samples,
                chandeliers=3, bowl_lights=2, library_windows=panes, terminals=2,
                wall_plaques=11, north_pairs=2, north_open=False,
                upper_opening_m=list(OPENING), reveal_m=round(FRAME_FRONT-PLASTER, 3))


def stonework(st, p):
    """Only the two freshly generated stair objects share the upright finish."""
    for label in ('门厅与低厅', '六级直段和弧段'):
        me = st.s.objects[st.key+label].data
        if me.materials.find(p['立板'].name)<0:
            me.materials.append(p['立板'])
        slot = me.materials.find(p['立板'].name)
        for f in me.polygons:
            if abs(f.normal.z)<.01:
                f.material_index = slot
    for name in ('石面', '浅阶', '立板'):
        mat = p[name]
        if name=='立板':
            grain(mat, 91., .00061, .36)
        nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
        if nodes.get('Dafu chips'):
            continue
        bs = next(q for q in nodes if q.type=='BSDF_PRINCIPLED')
        uv = next(q for q in nodes if q.type=='TEX_COORD')
        chip = nodes.new('ShaderNodeTexVoronoi')
        chip.name = 'Dafu chips'
        chip.location = (-544, 662)
        chip.inputs['Scale'].default_value = 226. if name=='石面' else 204.
        link(uv.outputs['Object'], chip.inputs['Vector'])
        tint = nodes.new('ShaderNodeValToRGB')
        tint.location = (-311, 591)
        ramp = tint.color_ramp
        ramp.elements[0].position = .15
        ramp.elements[0].color = (.276, .237, .209, 1.)
        ramp.elements[1].position = .648
        ramp.elements[1].color = (.874, .815, .776, 1.)
        for t, rgb in ((.251, (.959, .895, .876)), (.47, (1.196, 1.183, 1.17))):
            ramp.elements.new(t).color = (*rgb, 1.)
        link(chip.outputs['Distance'], tint.inputs[0])
        mix = nodes.new('ShaderNodeMixRGB')
        mix.location = (39, 497)
        mix.blend_type = 'MULTIPLY'
        mix.inputs[0].default_value = .752
        base = bs.inputs['Base Color']
        link(base.links[0].from_socket, mix.inputs[1])
        link(tint.outputs[0], mix.inputs[2])
        link(mix.outputs[0], base)
        bs.location = (313, 228)
        bs.inputs['Roughness'].default_value = .304 if name!='立板' else .503
