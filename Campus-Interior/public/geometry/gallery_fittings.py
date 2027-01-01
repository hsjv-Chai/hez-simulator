# SPDX-License-Identifier: GPL-3.0-or-later
"""Solid reliefs for the lakeside walk. Local x runs right, -y comes out of the wall."""
from math import cos, pi, sin, tau
from random import Random

from kit import Shape, Vector
from lake_letters import LETTERS
from survey_parts import colour, grain, require

TAG = 'J9·湖廊·'


def finish(name, rgb, rough=.51, metal=0., alpha=1., glow=0.):
    return colour(TAG+name, rgb, rough, metal, alpha, glow)


def face(g, outline, rear, front, mat):
    """A solid in the XZ plane. Positive depth faces the visitor."""
    require(front>rear, 'relief thickness')
    if sum(a*d-c*b for (a,b),(c,d) in zip(outline,outline[1:]+outline[:1])) < 0:
        outline = outline[::-1]
    g.shell([(x,-rear,z) for x,z in outline], [(x,-front,z) for x,z in outline], mat)


def letter(g, ch, x, z, side, start, depth, mat):
    for rings, pts, caps in LETTERS[ch]:
        n = len(pts)
        vs = [(x+a*side/970,-y,z+b*side/970) for y in (start,start+depth) for a,b in pts]
        fs = [t[::-1] for t in caps]+[tuple(n+i for i in t) for t in caps]
        j = 0
        for count in rings:
            for i in range(count):
                a,b = j+i,j+(i+1)%count
                fs.append((a,b,b+n,a+n))
            j += count
        g.solid(vs, fs, mat)


def _brick_colours():
    joint = finish('暖灰缝',(.344,.218,.155))
    mats = [finish('陶砖'+str(i),c,.78) for i,c in enumerate([
        (.495,.183,.092),(.596,.242,.121),(.529,.201,.098),
        (.536,.219,.128),(.419,.138,.074),(.578,.209,.096)])]
    return joint,mats


def masonry(g, x0, x1, bottom, top, front, step=.059, pitch=.239, seed=17):
    """Running bond with half closures and a shallow recessed joint."""
    joint,mats = _brick_colours()
    r = Random(seed)
    g.box((x0+x1)/2,-front+.012,(bottom+top)/2,x1-x0,.014,top-bottom,joint)
    count = max(1,round((top-bottom)/step))
    h = (top-bottom)/count
    for j in range(count):
        z = bottom+(j+.5)*h
        a = x0-.5*pitch*(j%2)
        while a<x1-.015:
            l,t = max(x0,a),min(x1,a+pitch)
            if t-l>.014:
                g.box((l+t)/2,-front+.003,z,t-l-.004,.006+r.uniform(0,.002),
                      h-.004,r.choice(mats))
            a += pitch


def convex_leaf(g, x, z, size, a, rear, front, mat):
    # Rounded lobes taper down towards the stem.
    outline = [(0,0),(-.27,.18),(-.38,.49),(-.31,.74),(-.13,.91),
               (0,1),(.17,.88),(.328,.68),(.36,.45),(.27,.18)]
    face(g,[(x+size*(u*cos(a)-v*sin(a)),z+size*(u*sin(a)+v*cos(a)))
            for u,v in outline],rear,front,mat)


def disc(g, x, z, r, start, end, mat, n=24):
    g.rod((x,-start,z),(x,-end,z),r,mat,n)


def seal(g, x, z, r, start, green, white):
    disc(g,x,z,r,start,start+.026,white,40)
    disc(g,x,z,r*.793,start+.025,start+.03,green,40)
    for angle in (0,2*pi/3,-2*pi/3):
        convex_leaf(g,x-r*.031*sin(angle),z+r*.031*cos(angle),r*.65,
                    angle,start+.029,start+.035,white)
    for i in range(22):
        a = tau*i/22
        disc(g,x+.897*r*cos(a),z+.897*r*sin(a),.022*r,start+.025,start+.028,green,7)


def band(g, knots, w0, w1, start, end, mat, count=12):
    """A tapered, closed quadratic stroke with a continuous silhouette."""
    a,b,c = map(Vector,knots)
    left,right = [],[]
    for i in range(count+1):
        t = i/count
        p = a*(1-t)**2+b*2*t*(1-t)+c*t*t
        u = ((b-a)*(1-t)+(c-b)*t).normalized()
        v = Vector((-u.y,u.x))*(w0+(w1-w0)*t)*.5
        left.append(tuple(p+v))
        right.append(tuple(p-v))
    face(g,left+right[::-1],start,end,mat)


# Coordinates in the front elevation. Use the skirting fold at the foot of
# the steps as datum. The scale of a brick is about 104 by 25.5 units.
_UNIT = .00230
_FOOT = 9.0977
_SILL = 1.0615


def _xz(u, v):
    """Undo radial distortion and map each measured point onto the plaque face."""
    x,y = u-1920,v-1080
    r = 1.03577e-9*(x*x+y*y)
    w = 1+r/(1+r)**2
    d = w-.00000834149*x+.00001239793*y
    return ((11.2150558*w+.00220154923*x+.00015167718*y)/d,
            (2.9947599*w-.00000986871*x-.00225899617*y)/d)


# Local centre x,z in metres, nominal radius in drawing units, enamel,
# ground and simplified centre motif.
# The three size groups belong to the crown only. The school seal stands apart.
CROWN = (
    ( 9.64482,4.75979,53,'绛红','粉','小盾'), ( 9.89964,4.89596,53,'松绿','粉','双山'),
    (10.07649,4.67050,52,'青灰','线','层峰'), (10.18157,4.94431,53,'墨青','线','飞翼'),
    (10.35157,4.73005,52,'银灰','线','盾'), (10.48526,4.96735,53,'宝蓝','线','经纬'),
    (10.63245,4.73848,52,'紫藤','粉','碑'), (10.77106,5.01816,52,'深蓝','心','星'),
    (10.90214,4.78639,52,'藕紫','环','竖纹'), (11.09755,4.97833,52,'藕紫','心','秤'),
    (11.16633,4.69880,53,'绛红','粉','并栅'), (11.38085,4.88625,53,'宝蓝','环','双弧'),
    (11.44244,4.59954,52,'藏蓝','心','书盾'), (11.66217,4.78461,53,'紫藤','淡','塔'),
    (11.94132,4.73428,65,'砖红','线','三角'), ( 9.23427,4.43448,53,'紫藤','淡','飞鸟'),
    ( 9.50871,4.51675,53,'湖蓝','环','飞翼'), ( 9.79858,4.53447,53,'琥珀','粉','火'),
    (10.07059,4.37099,66,'墨青','环','重檐'), (10.51543,4.41819,78,'藕紫','线','篆纹'),
    (10.89269,4.48558,65,'宝蓝','线','盾'), (11.21180,4.42654,52,'青灰','线','门'),
    (11.50153,4.32273,52,'青灰','素','门'), (11.70491,4.49296,52,'青灰','线','栅'),
    (11.98139,4.45646,53,'藏蓝','粉','圆顶'), (12.25821,4.46896,52,'紫藤','淡','门'),
    ( 9.13148,4.17469,52,'深蓝','心','树'), ( 9.41025,4.22417,53,'松绿','粉','盾十'),
    ( 9.69887,4.28542,52,'藕紫','心','竖纹'), ( 9.87535,4.04712,65,'银灰','素','盾'),
    (10.21562,4.09016,53,'松绿','心','麦穗'), (10.48621,4.08850,52,'深蓝','线','轨道'),
    (10.84923,4.11562,78,'绛红','心','弧枝'), (11.21129,4.09861,65,'墨青','线','兰'),
    (11.84270,4.15876,78,'青灰','线','川'), (12.18633,4.08777,53,'莓红','淡','塔'),
    (12.41421,4.23703,52,'天青','心','城'), ( 9.03356,3.92042,53,'藏蓝','淡','飞鸟'),
    ( 9.29435,3.91403,52,'天青','心','栅'), ( 9.56352,4.00677,53,'琥珀','粉','银杏'),
    (10.12067,3.77049,78,'宝蓝','线','帆'), (10.45895,3.81072,52,'宝蓝','环','轨道'),
    (11.45529,3.76705,52,'藏蓝','粉','书盾'), (11.51893,4.02284,52,'绛红','心','麦穗'),
    (11.75785,3.82553,52,'深蓝','线','双弧'), (12.09142,3.80310,65,'墨青','线','双纹'),
    (12.48152,3.96258,52,'宝蓝','心','涡'), ( 8.99494,3.65840,53,'绛红','粉','书盾'),
    ( 9.27599,3.63128,53,'墨青','素','旋纹'), ( 9.51295,3.71851,52,'湖蓝','心','飞鸟'),
    ( 9.77008,3.71181,52,'松绿','心','蕨'), (10.47768,3.52035,52,'朱红','心','山水'),
    (10.73973,3.70026,65,'湖蓝','线','书'), (11.10987,3.69674,78,'青灰','线','八瓣星'),
    (11.37345,3.50262,52,'藕紫','线','川'), (11.69166,3.53303,65,'深蓝','素','盾'),
    (12.39304,3.70828,52,'琥珀','淡','火'), ( 9.13244,3.40780,53,'宝蓝','线','盾'),
    ( 9.41969,3.26835,52,'湖蓝','线','碑'), ( 9.69000,3.40105,66,'宝蓝','线','书'),
    (10.04243,3.42465,65,'藕紫','线','盾'), (10.35224,3.25494,65,'宝蓝','环','花'),
    (10.64927,3.27100,52,'藕紫','线','层峰'), (11.12120,3.34139,65,'松绿','线','三角'),
    (11.48278,3.25661,52,'湖蓝','素','飞翼'), (11.82171,3.24299,52,'松绿','心','双弧'),
    (12.14270,3.43262,65,'宝蓝','线','电'), (12.45086,3.45593,52,'琥珀','粉','盾十'),
    ( 9.18199,3.14093,53,'宝蓝','淡','碑'), ( 9.39524,2.94176,53,'墨青','素','书'),
    ( 9.69189,3.09435,53,'莓红','淡','碑'), (10.01704,3.06690,78,'深蓝','线','羽'),
    (10.48083,2.94185,65,'墨青','线','星'), (11.35732,3.01867,52,'深蓝','心','瓶'),
    (11.70712,2.97730,65,'湖蓝','心','环扣'), (12.09436,3.12270,52,'青灰','线','盾'),
    (12.36723,3.17771,52,'天青','素','圆顶'), ( 9.48729,2.68287,53,'紫藤','淡','双塔'),
    ( 9.69078,2.52031,53,'湖蓝','心','双弧'), ( 9.77999,2.78232,65,'砖红','线','山门'),
    ( 9.93983,2.51464,53,'绛红','粉','盾十'), (10.20722,2.74599,65,'墨青','素','经纬'),
    (10.31926,2.47544,52,'湖蓝','心','波'), (10.65930,2.63206,78,'藏蓝','素','饰盾'),
    (11.45294,2.69118,78,'砖红','线','轮塔'), (11.81405,2.54195,65,'湖蓝','线','川'),
    (12.00464,2.83663,65,'砖红','线','碑'), (12.11778,2.57099,52,'藏蓝','线','飞鸟'),
    (12.34159,2.86858,65,'砖红','素','星羽'),
)


def _glazes():
    palette = {
        '绛红':(.33,.028,.053), '砖红':(.469,.056,.041), '朱红':(.719,.07,.044),
        '莓红':(.437,.045,.17), '琥珀':(.696,.285,.053), '紫藤':(.289,.162,.398),
        '藕紫':(.259,.113,.172), '松绿':(.018,.198,.161), '墨青':(.016,.039,.053),
        '深蓝':(.014,.077,.154), '宝蓝':(.014,.127,.304), '湖蓝':(.018,.225,.37),
        '藏蓝':(.024,.033,.108), '青灰':(.207,.25,.273), '银灰':(.51,.535,.547),
        '天青':(.167,.558,.71), '瓷白':(.874,.86,.805), '粉瓷':(.758,.691,.893),
    }
    return {k:finish('徽釉'+k,c,.34,.06) for k,c in palette.items()}


def _motif(g, x, z, radius, kind, ink, field, glaze, start):
    """Small relief marks on a 200-unit grid. No university names or lettering."""
    scale = radius*.01
    front = start

    def stamp(points, mat=ink):
        nonlocal front
        front += .00012
        face(g,[(x+u*scale,z+v*scale) for u,v in points],start-.0003,front,mat)

    def bar(u,v,w,h,mat=ink):
        stamp([(u-w,v-h),(u+w,v-h),(u+w,v+h),(u-w,v+h)],mat)

    def dot(r,mat=ink,u=0,v=0):
        nonlocal front
        front += .00012
        disc(g,x+u*scale,z+v*scale,r*scale,start-.0003,front,mat,20)

    def star(n,r,h,mat=ink):
        stamp([((r if j%2==0 else h)*sin(pi*j/n),
                (r if j%2==0 else h)*cos(pi*j/n)) for j in range(n*2)],mat)

    def orbit(n,offset,shape,mat=ink):
        nonlocal front
        level = front
        for j in range(n):
            front = level
            a = offset+tau*j/n
            stamp([(u*cos(a)-v*sin(a),u*sin(a)+v*cos(a)) for u,v in shape],mat)

    sides = (-1,1)
    if kind in ('小盾','盾','书盾','盾十','饰盾'):
        stamp([(-50,49),(-19,47),(0,56),(19,47),(50,49),(45,-18),
               (32,-39),(0,-59),(-32,-39),(-45,-18)])
        if kind=='盾十':
            bar(0,4,7,47,field)
            bar(0,12,48,8,field)
            for s in sides:
                bar(25*s,31,8,6,glaze['琥珀'])
                bar(25*s,-11,8,6,glaze['琥珀'])
        elif kind=='书盾':
            for s in sides:
                stamp([(s*u,v) for u,v in ((3,-19),(34,-9),(33,24),(3,16))],field)
            bar(0,33,13,4,glaze['琥珀'])
        elif kind=='饰盾':
            stamp([(-43,43),(0,51),(43,43),(39,-16),(25,-34),
                   (0,-51),(-25,-34),(-39,-16)],field)
            for s in sides:
                stamp([(s*u,v) for u,v in ((6,9),(23,31),(31,13),(37,-2),
                       (12,-26),(4,-19),(21,-3),(25,9),(13,1))])
                stamp([(s*u,v) for u,v in ((8,-50),(41,-43),(64,-48),(60,-35),
                       (73,-30),(42,-29),(20,-35))])
            star(4,17,8)
        elif kind=='小盾':
            bar(0,25,43,7,field)
            for u in (-24,0,24):
                bar(u,-2,6,13,field)
        else:
            star(5,26,12,field)
    elif kind=='八瓣星':
        dot(60)
        dot(57,field)
        orbit(8,pi/8,((-5,51),(-5,29),(4,25),(4,46),(12,42),(14,49)))
        dot(24)
        dot(21,field)
        star(5,18,8)
    elif kind=='篆纹':
        dot(60)
        dot(57,field)
        bar(0,0,2,55)
        for s in sides:
            stamp([(s*u,v) for u,v in ((9,37),(22,43),(42,32),(41,0),
                   (20,-5),(19,17),(32,19),(33,9),(27,8),(26,3),
                   (35,6),(35,27),(21,34),(15,31),(15,-32),(9,-38))])
            stamp([(s*u,v) for u,v in ((19,-12),(42,-7),(39,-18),
                   (27,-19),(26,-28),(37,-24),(29,-34),(19,-37))])
    elif kind=='弧枝':
        bar(0,28,4,26)
        for s in sides:
            for y,w in ((30,42),(7,49),(-15,39)):
                stamp([(s*u,y+v) for u,v in ((3,8),(w*.52,1),(w,-15),
                       (w-1,-29),(w*.42,-7),(3,-2))])
        stamp([(-8,-35),(0,-15),(8,-35),(0,-51)])
    elif kind=='重檐':
        for h,w in ((11,54),(22,37),(31,23)):
            stamp([(-w,h+5),(-w*.52,h+4),(0,h+13),(w*.52,h+4),(w,h+5),
                   (w*.76,h-2),(-w*.76,h-2)])
        bar(0,45,2,9)
        bar(0,5,48,3)
        bar(0,-32,54,4)
        for u in (-38,-22,-6,6,22,38):
            bar(u,-13,3,15)
    elif kind=='羽':
        for s in sides:
            for j in range(3):
                h,w = 23-j*15,53-10*j
                stamp([(s*u,h+v) for u,v in ((1,-2),(w,7),(w-7,-4),
                       (8,-18),(0,-16))])
        stamp([(-17,-23),(17,-23),(0,-56)])
        stamp([(-8,20),(-2,33),(-11,37),(7,42),(10,31),(3,23)])
    elif kind=='星羽':
        for s in sides:
            for j in range(3):
                bar((48-j*4)*s,20-j*13,18,3,glaze['湖蓝'])
            for u in (0,12,24,36):
                bar(s*u,-47,3,9 if u else 20,glaze['湖蓝'])
        star(5,53,24)
        star(5,27,11,field)
    elif kind=='轮塔':
        orbit(32,0,((-2,52),(2,52),(2,60),(-2,60)))
        dot(54)
        dot(50,field)
        for j in range(3):
            h,w = -15+j*14,42-8*j
            stamp([(-w,h),(-w*.6,h+4),(0,h+15),(w*.6,h+4),(w,h)])
            bar(0,h-3,w*.9,1)
            for u in (-.55,0,.55):
                bar(w*u,h-7,2,4)
        bar(0,31,2,8)
        bar(0,-28,34,3)
    elif kind=='并栅':
        for u,h in ((-50,25),(-31,47),(-11,32),(9,47),(29,21),(49,33)):
            bar(u,32-h,6,h)
        bar(39,26,19,6)
    elif kind in ('门','山门','城'):
        bar(0,-35,59,5)
        bar(0,18,56,5)
        if kind=='山门':
            stamp([(-56,21),(-28,31),(0,51),(28,31),(56,21)])
            for s in sides:
                bar(s*48,-4,12,23)
        for u in (-31,-12,12,31):
            bar(u,-9,5,23)
        if kind=='城':
            for s in sides:
                bar(47*s,2,7,31)
                bar(21*s,35,6,8)
    elif kind in ('双塔','碑','圆顶','塔'):
        if kind=='圆顶':
            dot(32,ink,0,5)
            bar(0,40,4,11)
            bar(0,4,48,5)
            bar(0,-15,39,14,field)
            for u in (-28,0,28):
                bar(u,-15,4,14)
        elif kind=='塔':
            for k in range(4):
                h = -26+18*k
                w = 53-9*k
                stamp([(-w,h),(-w*.65,h+5),(0,h+15),(w*.65,h+5),(w,h)])
                bar(0,h-2,w*.83,2)
                for s in sides:
                    bar(s*w*.45,h-6,3,5)
            bar(0,9,4,47)
        else:
            for u in ((-23,23) if kind=='双塔' else (0,)):
                stamp([(u-15,-34),(u-15,21),(u,60),(u+15,21),(u+15,-34)])
                bar(u,0,4,30,field)
        bar(0,-36,51,5)
        bar(0,-48,29,3)
    elif kind=='三角':
        stamp([(-62,35),(62,35),(0,-67)])
        stamp([(-38,24),(38,24),(0,-43)],field)
        star(3,20,12,glaze['琥珀'])
    elif kind in ('麦穗','树'):
        bar(0,-3,5,54)
        for s in sides:
            for v in (-25,-1,23):
                w = 44 if v<20 else 32
                stamp([(s*4,v-10),(s*w,v+13),(s*w,v+27),(s*4,v+6)])
    elif kind=='花':
        orbit(6,0,((0,10),(-11,23),(-17,37),(-14,49),(-5,59),
                   (5,59),(14,49),(17,37),(11,23)))
        dot(11)
        dot(5,field)
    elif kind=='兰':
        for s in sides:
            stamp([(s*u,v) for u,v in ((3,-29),(9,-13),(24,0),(44,6),
                   (54,6),(48,-10),(36,-24),(16,-32))])
            stamp([(s*u,v) for u,v in ((9,-26),(34,-11),(38,-10),(27,-20))],field)
        stamp([(-2,-42),(-2,-9),(-13,8),(-17,29),(0,57),
               (17,29),(13,8),(2,-9),(2,-42)])
        stamp([(0,2),(-9,23),(0,46),(9,23)],field)
        bar(0,-45,21,3)
    elif kind=='银杏':
        for s in sides:
            stamp([(s*u,v) for u,v in ((1,0),(5,41),(22,51),(40,44),(53,22),
                   (36,24),(18,17),(8,-4),(6,-34),(2,-37))],
                  ink if s<0 else glaze['湖蓝'])
        dot(14,glaze['青灰'],-20,-24)
        dot(10,field,-20,-24)
    elif kind=='蕨':
        bar(0,-7,3,47)
        for j in range(5):
            for s in sides:
                z0,w = 30-12*j,22+6*j
                stamp([(s*u,z0+v) for u,v in ((1,3),(w*.4,8),(w,15),
                       (w*.75,6),(w*.4,1),(1,-7))])
        bar(0,-45,22,3)
    elif kind=='旋纹':
        for j in range(2):
            turn = j*pi
            for i in range(3):
                d = 54-i*11
                ring = [(d*cos(turn+a*.195),d*sin(turn+a*.195)) for a in range(-1,14)]
                ring += [((d-6)*cos(turn+a*.195),(d-6)*sin(turn+a*.195))
                         for a in range(13,-2,-1)]
                stamp(ring)
        dot(20)
    elif kind in ('书','帆'):
        for s in sides:
            stamp([(s*u,v) for u,v in ((2,-43),(26,-29),(53,-27),(53,20),(27,19),(2,7))])
            bar(s*29,-6,15,3,field)
        if kind=='帆':
            stamp([(-20,18),(-5,54),(21,29),(25,18)])
    elif kind in ('双山','层峰','山水'):
        for h in ((22,-4,-30) if kind=='层峰' else (0,)):
            stamp([(-60,h-17),(0,h+27),(60,h-17),(36,h-17),(0,h+7),(-36,h-17)])
        if kind=='山水':
            bar(0,-32,47,4)
            bar(0,-45,28,4)
        elif kind=='双山':
            star(4,15,7)
    elif kind=='星':
        star(5,56,24)
        star(5,27,11,field)
    elif kind=='电':
        stamp([(-12,46),(37,59),(7,10),(27,15),(-30,-60),(-10,-8),(-38,-15)])
    elif kind=='经纬':
        dot(53)
        dot(47,field)
        bar(0,0,4,51)
        for v in (-23,0,23):
            bar(0,v,43 if v else 53,3)
    elif kind=='火':
        stamp([(-20,-28),(-41,-2),(-35,27),(-16,13),(8,59),(21,23),
               (34,32),(43,0),(17,-30)])
        bar(0,-42,20,6)
    elif kind=='涡':
        for i in range(3):
            a = i*tau/3
            stamp([(u*cos(a)-v*sin(a),u*sin(a)+v*cos(a))
                   for u,v in ((0,3),(-13,21),(-11,42),(1,53),(28,56),(44,46),(21,44),(8,31))])
    elif kind in ('飞翼','飞鸟'):
        stamp([(-64,13),(-15,6),(61,40),(-8,-19)])
        stamp([(-19,-16),(20,-23),(46,0),(16,-39),(-30,-30)],
              glaze['琥珀'] if kind=='飞翼' else ink)
    elif kind in ('竖纹','双纹','川','栅'):
        for u in (-29,0,29):
            if kind=='川':
                stamp([(u-6,46),(u+2,43),(u+10,8),(u-2,-14),(u+4,-47),
                       (u-5,-46),(u-12,-14),(u,9)])
            else:
                bar(u,0,6 if u else 8,38 if u else 53)
        if kind!='川':
            bar(0,24,45,4)
            bar(0,-17,45,4)
    elif kind in ('轨道','双弧','瓶','环扣','秤'):
        if kind=='轨道':
            dot(48)
            dot(37,field)
            bar(0,0,56,5)
            dot(14)
        elif kind=='秤':
            bar(0,3,4,52)
            bar(0,27,43,4)
            bar(0,-41,27,4)
            for s in sides:
                stamp([(34*s-22,-8),(34*s,20),(34*s+22,-8),(34*s,-25)])
        elif kind=='环扣':
            for u in (-18,18):
                for r,col in ((40,ink),(27,field)):
                    stamp([(u-r,0),(u,r),(u+r,0),(u,-r)],col)
        else:
            for s in sides:
                stamp([(s*u,v) for u,v in ((11,-50),(34,-35),(42,-8),(42,38),
                       (27,27),(27,-16),(11,-33))])
            bar(0,4,5,49)
            if kind=='瓶':
                bar(0,42,21,4)
    elif kind=='波':
        for v in (-28,0,28):
            stamp([(-52,v-7),(-30,v+11),(19,v-2),(49,v+9),(31,v-12),(-29,v)])
    else:
        raise ValueError(kind)


# Top / bottom arcs. Small clusters represent separated broad strokes; dense
# runs (negative counts) are finer and split into words. No inferred names.
_ARCS = (
    (0,0), (0,0), (7,4), (-19,3), (4,-15), (6,-24), (0,0), (5,-14), (-21,4), (5,-14),
    (0,0), (-18,3), (-20,0), (-18,4), (4,-19), (5,-16), (4,-16), (0,0), (-15,3), (-16,4),
    (-22,4), (4,-20), (0,0), (-21,-17), (0,0), (5,-19), (4,-15), (0,0), (4,-15), (0,0),
    (7,-21), (6,-18), (-16,4), (4,-18), (-21,4), (5,-16), (4,-16), (4,-21), (0,4), (0,0),
    (8,-20), (5,4), (0,0), (-19,-15), (4,-16), (-17,4), (-19,4), (0,0), (0,0), (4,-15),
    (4,-17), (4,-17), (-21,4), (4,-20), (4,-16), (0,0), (6,-14), (6,-17), (4,-18), (0,0),
    (-18,-16), (5,-20), (-18,-15), (-18,4), (0,0), (5,-18), (7,-19), (0,0), (5,-15), (0,0),
    (7,4), (4,-18), (7,-18), (7,-19), (-17,4), (4,-19), (0,0), (-18,4), (4,-17), (6,-18),
    (0,0), (0,0), (4,-18), (0,0), (6,-21), (4,-18), (4,-18), (-21,3), (0,0),
)


# Each block is a few separate pen marks, lightened and tilted in the denser
# runs. The gaps and the short angular accents are deliberate.
_STROKES = (
    (((-4,3),(-3,5),(4,2),(3,0)), ((-2,1),(0,0),(-2,-4),(-4,-5)),
     ((1,-1),(3,-2),(4,-5),(1,-4))),
    (((-4,-5),(-3,4),(-1,2),(-1,-2)), ((0,5),(4,4),(2,2),(0,3)),
     ((0,1),(4,-1),(2,-4),(0,-5),(1,-2))),
    (((-4,3),(-2,5),(-1,3),(-3,1)), ((1,5),(4,4),(2,0),(1,1)),
     ((-4,-2),(1,-1),(4,-3),(2,-5),(-1,-3),(-4,-4))),
    (((-4,5),(-2,4),(-1,0),(-3,1)), ((-4,-1),(-1,-2),(-2,-5),(-4,-3)),
     ((0,4),(4,2),(0,-5),(1,1))),
)
_HATCH = (
    ((-4,4),(0,5),(0,1),(4,3),(4,-2),(-3,-5)),
    ((-4,5),(-1,4),(4,0),(3,-5),(-1,-3),(0,-1),(-3,0)),
    ((-4,3),(-1,5),(3,4),(1,0),(4,-5),(-2,-4)),
    ((-4,3),(-2,1),(0,5),(4,4),(0,-4),(-3,-5)),
)


def _scribe(g, x, z, r, count, top, seed, end, mat, edge=.795, cap=.893):
    if not count:
        return
    rng = Random(seed+17*count)
    narrow = count<0
    n = abs(count)
    blocks = max(1,n//5) if narrow else 1
    capacity = n+.65*(blocks-1)
    sweep = min((.141 if narrow else .327)*capacity,pi*cap)
    size = .094 if narrow else .153
    direction = 1 if top else -1
    for j in range(n):
        a = sweep*((j+.5+.65*(j*blocks//n))/capacity-.5)*direction
        c,s = cos(a),sin(a)
        w = min(size,sweep/capacity*.79)*rng.uniform(.72,1.)
        h = size*rng.uniform(.71,1.)
        off = edge+rng.uniform(-.007,.007)
        if rng.randrange(2):
            w *= -1
        for stroke in ((rng.choice(_HATCH),) if narrow else rng.choice(_STROKES)):
            outline = []
            for u,v in stroke:
                t = off+v*h*.1*direction
                outline.append((x+r*(s*t+c*w*u*.1),z+direction*r*(c*t-s*w*u*.1)))
            face(g,outline,end-.00089,end,mat)


def _lip(g, x, z, r, rim, white, count):
    """Rolled metal can with a narrow glint and a shallow bevel in the enamel."""
    profile = ((.995,.015),(1.,.018),(1.,.05),(.995,.052),(.98,.053))
    circle = [(cos(tau*i/count),sin(tau*i/count)) for i in range(count)]
    vs = [(x+r*a*u,-d,z+r*a*v) for a,d in profile for u,v in circle]
    fs = []
    for j in range(len(profile)-1):
        for i in range(count):
            a,b = j*count+i,j*count+(i+1)%count
            fs.append((a,b,b+count,a+count))
    fs.extend((tuple(reversed(range(count))),tuple(range(len(vs)-count,len(vs)))))
    g.solid(vs,fs,rim,range(len(fs)-2))
    g.rod((x,-.0526,z),(x,-.054,z),r*.982,white,count,r*.968)


def _badge(g, index, x, z, radius, colour, ground, motif, glaze, rim):
    r = radius*_UNIT
    paint = glaze[colour]
    white = glaze['粉瓷' if ground in ('粉','淡') else '瓷白']
    seg = 36 if radius<60 else 44
    _lip(g,x,z,r,rim,white,seg)
    seed = 503*index+radius
    upper,lower = _ARCS[index]
    if ground in ('粉','素'):
        # Free-standing crest or plaque with a short line or two beneath it.
        rows = 2 if motif in ('双山','小盾','并栅') else int(motif in ('火','银杏','旋纹','圆顶'))
        _motif(g,x,z+r*.24*bool(rows),r*(.695 if rows else 1.175),
               motif,paint,white,glaze,.054)
        for row in range(rows):
            n = (6+seed%3) if not row else 12
            h = .155 if not row else .078
            for j in range(n):
                a = (j-(n-1)/2)*1.34/n
                glyph = _HATCH[(seed+j*5)%len(_HATCH)]
                face(g,[(x+r*(a+i*.119/n),z+r*(k*h*.1-.356-.181*row)) for i,k in glyph],
                     .0538,.05493,paint)
        return

    # The wider seals leave room for a second keyline inside the inscription.
    inner = .638 if radius>=65 else .604
    if ground=='环':
        disc(g,x,z,r*.932,.0537,.05463,paint,seg)
        disc(g,x,z,r*(inner+.036),.0543,.0551,white,seg)
    else:
        disc(g,x,z,r*.929,.0537,.05455,paint,seg)
        disc(g,x,z,r*(.899 if radius>=65 else .912),.0542,.05495,white,seg)
    if ground=='心':
        disc(g,x,z,r*(inner+.023),.0547,.05545,paint,seg)
        if radius>=65:
            disc(g,x,z,r*inner,.0551,.05578,white,seg)
            disc(g,x,z,r*(inner-.025),.0556,.0561,paint,seg)
        _motif(g,x,z,r*.901,motif,white,paint,glaze,.0561 if radius>=65 else .05545)
    else:
        disc(g,x,z,r*(inner+.019),.0548,.05555,paint,seg)
        disc(g,x,z,r*inner,.05525,.05595,white,seg)
        _motif(g,x,z,r*(.945 if radius>=65 else .892),motif,paint,white,glaze,.05595)
    ink = white if ground=='环' else paint
    for top,n in ((True,upper),(False,lower)):
        _scribe(g,x,z,r,n,top,seed+int(top)*5,.05549,ink,.785 if radius>=65 else .765)


def _stair_bricks(g):
    """Running bond from the short return above the doorway up to the sloping cap."""
    from gallery_east import DELTA, SLOTS, TOP
    joint,mats = _brick_colours()
    rng = Random(17)
    low = -DELTA
    end = 13.834
    # To the left of the turn the bare brick starts under the cantilever.
    # The built-in room door in the other scene keeps its own dimensions.
    def spans(z):
        here = low if z>3.103 else 3.41
        if z<TOP-.04 and z>3.103:
            yield here,-.788
            here = 3.41
        stop = min(end,(11.69-z)/.142-DELTA)
        holes = [(-.681,.53,TOP-.04,6.653)]
        holes += [(x-w,x+w,b,t) for x,w,b,t,_,_ in SLOTS]
        for a,b,lo,hi in holes:
            if z>=hi or z<lo or b<=here or a>=stop:
                continue
            if a>here:
                yield here,min(stop,a)
            here = max(b,here)
        if here<stop:
            yield here,stop
    # Face joints between courses sit in front of the existing skin, and
    # maintain the same tile pitch to either side of the yellow door.
    pitch = .239
    step = .059
    start = 1.045
    for j in range(181):
        z = start+(j+.5)*step
        for a,b in spans(z):
            if b-a<.011:
                continue
            g.box((a+b)*.5,-.006,z,b-a,.014,step+.00015,joint)
            x = low+((a-low)//pitch)*pitch-.5*pitch*(j%2)
            while x<b:
                lo,hi = max(a,x),min(b,x+pitch)
                if hi-lo>.014:
                    g.box((lo+hi)*.5,-.015,z,hi-lo-.004,
                          .006+rng.uniform(0,.002),step-.004,rng.choice(mats))
                x += pitch


def _plinth(g):
    stone = finish('墙脚',(.315,.247,.183),.82)
    grain(stone,156.,.0013,.39)
    gap = finish('墙脚勾缝',(.135,.108,.085),.87)
    floor = .88543
    run,rise = .348,.169
    start = 8.759-15*run
    slope = rise/run

    def rake(x):
        return _SILL+(_FOOT-x)*slope

    def flat(a,b,top,base):
        g.box((a+b)*.5,-.028,(top+base)*.5,b-a,.028,top-base,gap)
        g.box((a+b)*.5,-.045,(top+base)*.5,b-a-.005,.006,top-base,stone)

    flat(3.204,start,rake(start),floor+16*rise)
    joints = (_FOOT,9.629,10.938,12.391,13.102,13.834)
    for a,b in zip(joints,joints[1:]):
        flat(a,b,_SILL,floor)

    # The visible joints are normal to the rake. Trim the last slab at grade.
    height = .35
    inset = height*slope/(1+slope*slope)
    toe = _FOOT-(height-(_SILL-floor))/slope

    def panel(a,b,rear,front,mat):
        l = a if a<start+.01 else a-inset
        r = b if b>_FOOT-.01 else b-inset
        edge = [(a,rake(a)),(b,rake(b)),(r,max(floor,rake(r)-height))]
        if l<toe<r:
            edge.append((toe,floor))
        face(g,edge+[(l,rake(l)-height)],rear,front,mat)

    panel(start,_FOOT,.014,.042,gap)
    joints = (start,4.184,4.831,5.478,6.125,6.772,7.419,8.066,_FOOT)
    for a,b in zip(joints,joints[1:]):
        panel(a+.0025,b-.0025,.042,.048,stone)


def _page(g, knots, material):
    """Smooth the measured centreline and round each end of the strip."""
    knots = [Vector(p) for p in knots]
    pts = []
    controls = [knots[0],*knots,knots[-1]]
    for a,b,c,d in zip(controls,controls[1:],controls[2:],controls[3:]):
        # Clamp tangents at the two tight turns where a flat leaf meets its spine.
        length = (c-b).length
        m = (c-a)*min(.5,length/(c-a).length)
        n = (d-b)*min(.5,length/(d-b).length)
        for i in range(6):
            t = i/6
            pts.append(b+m*t+(3*(c-b)-2*m-n)*t*t+(2*(b-c)+m+n)*t*t*t)
    pts.append(knots[-1])
    left,right = [],[]
    for i,p in enumerate(pts):
        u = (pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        n = Vector((-u.y,u.x))*7.6
        left.append(p+n)
        right.append(p-n)

    def cap(a,b):
        u = (a-b).normalized()*7.6
        n = Vector((-u.y,u.x))
        return [a+n*cos(i*pi/6)+u*sin(i*pi/6) for i in range(1,6)]
    path = left+cap(pts[-1],pts[-2])+right[::-1]+cap(pts[0],pts[1])
    face(g,[_xz(1000+x,1520+y) for x,y in path],.016,.057,material)


def _book(g):
    metal = finish('书页浅铜',(.408,.334,.238),.44,.45)
    grain(metal,43.,.00026,.095,(.18,1.,1.))
    # Four lines converge on the spine. The other two pairs stop short of it.
    strokes = (
        ((126,110),(227,102),(363,106),(528,130),(661,169),(745,213),
         (775,222),(806,211),(914,161),(1055,122),(1216,102),(1321,99),(1412,109)),
        ((129,162),(252,155),(371,157),(508,171),(620,197)),
        ((925,186),(1051,156),(1187,144),(1307,144),(1410,153)),
        ((128,205),(249,191),(358,189),(493,199),(631,220),(710,247),(775,269),
         (856,238),(966,208),(1103,189),(1264,183),(1414,197)),
        ((126,237),(251,232),(374,233),(530,242),(654,262)),
        ((891,254),(1019,233),(1162,225),(1304,224),(1413,229)),
        ((122,278),(339,276),(523,277),(648,284),(744,312),(793,312),
         (900,283),(1019,276),(1242,274),(1407,275)),
        ((87,326),(433,326),(668,326),(707,328),(745,351),(777,357),
         (807,351),(849,327),(903,324),(1150,322),(1451,321)),
    )
    for stroke in strokes:
        _page(g,stroke,metal)

    # Two separate short branches emerge at different heights behind the trunk.
    trunk = finish('树身锻铜',(.226,.181,.139),.41,.51)
    grain(trunk,27.,.00045,.13,(1.,1.,.21))
    for branch in (
        ((86,256),(91,238),(120,252),(149,274),(190,309),(190,375),
         (165,330),(134,294),(109,270)),
        ((233,438),(263,402),(284,360),(299,317),(305,271),(324,272),
         (324,323),(314,381),(296,433),(273,476),(232,527)),
    ):
        face(g,[_xz(x+1590,y+800) for x,y in branch],.016,.056,trunk)

    # Horizontal slices give a slightly crowned casting, wider towards the foot.
    slices = ((68,149,169),(82,153,180),(135,162,207),(193,172,225),
              (269,180,238),(334,183,244),(435,183,246),(533,177,243),
              (639,164,241),(723,151,243),(801,132,253),(868,112,269))
    vertices,faces = [],[]
    profile = ((1,.016),(1,.059),(.81,.064),(.48,.067),(.18,.063),(0,.059),(0,.016))
    n = len(profile)
    for j,(v,l,r) in enumerate(slices):
        for k,(t,depth) in enumerate(profile):
            x,z = _xz(1590+l+t*(r-l),800+v)
            vertices.append((x,-depth,z))
            if j:
                h = (j-1)*n
                a,b = h+k,h+(k+1)%n
                faces.append((a,b,b+n,a+n))
    faces += [tuple(reversed(range(n))),tuple(range(len(vertices)-n,len(vertices)))]
    g.solid(vertices,faces,trunk)


def _school(g, green, white):
    """Three leaves, two buds and the date set between two short rules."""
    x,z = _xz(2720,321)
    r = 101*_UNIT
    _lip(g,x,z,r,green,white,60)
    for rad,a,b,m in ((76,.0537,.0546,green),(74,.0543,.0551,white),(71,.0548,.0557,green)):
        disc(g,x,z,rad*_UNIT,a,b,m,60)
    leaf = ((0,1),(-9,8),(-18,22),(-23,35),(-20,45),(-13,51),(-5,55),
            (0,62),(5,55),(13,51),(20,45),(23,35),(18,22),(9,8))
    face(g,[(x+u*_UNIT,z+v*_UNIT) for u,v in leaf],.0554,.058,white)
    for s in (-1,1):
        for blade in (((2,-4),(18,0),(33,3),(45,1),(54,-6),(60,-10),
                       (54,-15),(45,-23),(34,-27),(20,-24),(11,-18)),
                      ((5,1),(14,3),(27,8),(35,15),(34,21),(26,21),(20,17))):
            face(g,[(x+s*u*_UNIT,z+v*_UNIT) for u,v in blade],.0554,.058,white)
        g.box(x+s*24*_UNIT,-.0563,z-45*_UNIT,19*_UNIT,.0017,1.4*_UNIT,white)
        disc(g,x+s*.827*r,z+.134*r,1.46*_UNIT,.0538,.05491,green,12)
    face(g,[(x+u*_UNIT,z-v*_UNIT) for u,v in ((-7,19),(0,5),(7,19),(4,21),(-4,21))],
         .0554,.058,white)
    _scribe(g,x,z,r,9,True,3,.05491,green,.856,.726)
    _scribe(g,x,z,r,-38,False,4,.05491,green,.851,1.02)

    def digit(c,shape,mat=white,end=.0577):
        face(g,[(x+(u+c)*_UNIT,z+(v-45)*_UNIT) for u,v in shape],.0554,end,mat)

    def oval(c,a,b,h,mat,end):
        digit(c,[(a*cos(j*pi/7),h+b*sin(j*pi/7)) for j in range(14)],mat,end)

    digit(-10,((-2,3),(.2,5),(1.2,5),(1.2,-5),(-.8,-5),(-.8,2),(-2,1)))
    for c in (-3,3.5,10):
        if c<0:
            oval(c,3.,3.,-2.18,white,.05741)
            oval(c,1.2,1.32,-2.18,green,.05796)
        else:
            digit(c,((2.8,2),(2.8,-1),(1.6,-3.9),(-.4,-5.1),(-2.4,-4.7),
                     (-2.4,-3),(-.7,-3.3),(.8,-2.1),(1.1,.8)),white,.0574)
        oval(c,2.9,3.,2.13,white,.05771)
        oval(c,1.1,1.46,2.13,green,.05796)


# Each entry is a set of hand-shaped strokes. The second column starts lower.
_RIGHT = (
    ('从',(
        (217,326,229,329,237,336,228,351,213,389,209,391,202,383,207,361),
        (223,348,235,354,246,373,239,382,227,363),
        (247,316,258,315,273,321,279,330,270,347,254,373,244,392,
         235,394,235,384,245,362,254,335,253,324),
        (263,359,282,366,300,375,306,383,300,390,287,382,267,390,279,378,262,367),
    )),
    ('这',(
        (242,416,257,414,273,423,277,433,270,436,260,430,235,434,247,425),
        (217,453,242,453,266,445,282,437,300,445,302,452,295,456,
         282,453,253,463,236,464,220,459),
        (265,454,282,463,281,470,251,503,234,515,225,510,226,501,238,502),
        (226,473,250,474,276,485,290,500,291,509,278,511,258,489,234,480),
        (187,427,200,427,214,431,215,439,203,437,193,448,195,438),
        (184,473,200,459,211,460,221,470,212,484,220,498,207,516,196,518,
         204,501,194,496,191,488,202,470,192,479),
        (188,526,201,516,218,516,260,521,280,521,293,515,322,500,
         313,526,309,539,300,545,288,547,255,540,213,525,204,526,196,540),
    )),
    ('里',(
        (208,568,221,573,221,604,226,630,219,632,211,622),
        (214,579,239,574,276,562,298,568,302,578,292,583,284,598,278,621,
         265,626,267,605,274,577,237,585,221,588),
        (219,601,253,589,278,589,275,596,248,599,222,609),
        (218,624,245,612,279,608,277,618,242,623,226,632),
        (241,579,258,587,259,594,252,657,240,664,242,627),
        (210,647,244,636,271,625,278,631,271,641,252,641,217,650),
        (202,667,237,657,281,651,297,651,301,660,298,666,278,665,
         254,673,261,665,224,672,207,671),
    )),
    ('出',(
        (213,726,225,717,229,733,243,723,265,710,281,712,288,718,
         271,744,266,742,264,728,245,738,219,756,209,752),
        (234,690,245,692,261,700,259,720,249,778,238,775,240,717),
        (212,781,222,757,230,764,229,778,269,768,277,759,272,748,284,749,
         298,766,293,787,284,796,279,794,276,775,247,784,222,798,207,791),
    )),
    ('发',(
        (219,827,230,839,227,851,270,838,283,839,283,848,248,858,
         213,866,202,858,201,851),
        (268,821,283,826,294,834,290,840,281,839,266,828),
        (243,823,254,818,260,831,247,860,224,900,207,907,218,885),
        (221,873,257,857,273,862,276,874,257,895,230,911,207,911,
         229,901,252,882,258,870,230,881),
        (216,874,235,880,267,898,282,905,304,885,297,919,288,928,
         277,925,252,901,222,886),
    )),
)
_LEFT = (
    ('与',(
        (80,439,89,442,95,451,85,471,81,482,123,468,143,479,146,485,
         135,500,130,520,125,532,119,535,91,528,112,524,117,511,119,482,
         85,496,76,496,70,489),
        (87,455,103,453,120,449,128,453,125,459,101,464,84,461),
        (59,515,73,514,94,504,103,499,120,503,118,510,99,509,74,521,65,521),
    )),
    ('未',(
        (60,573,84,571,112,564,125,571,119,580,87,588,73,583),
        (40,613,70,612,93,603,127,587,140,590,142,597,130,603,108,611,
         83,621,62,622,45,619),
        (79,553,88,551,109,561,111,573,106,610,107,665,103,681,92,684,
         84,675,60,663,86,665,91,658,92,571),
        (85,616,100,619,81,633,58,653,55,662,47,661,49,649,68,633),
        (102,623,125,632,149,638,161,627,159,659,151,670,140,668,112,650,99,640),
    )),
    ('来',(
        (62,722,89,721,117,715,128,720,130,727,105,731,87,738,71,733),
        (70,753,78,739,89,745,80,759,80,774,73,776),
        (119,733,132,732,138,745,112,764,106,757),
        (37,782,66,782,101,770,134,762,146,768,145,774,122,778,
         77,791,54,795,40,791),
        (83,707,93,705,111,711,115,722,107,764,111,828,105,838,95,840,
         79,832,57,831,78,826,94,817,94,722),
        (88,783,106,784,77,803,56,821,45,821,50,811),
        (103,790,139,791,160,809,163,818,151,816,126,806,103,802),
    )),
    ('对',(
        (52,886,78,873,82,869,96,873,99,881,82,905,69,932,61,939,
         53,934,51,922,60,922,78,887,63,894),
        (56,896,72,901,95,924,90,933,68,916),
        (98,886,111,889,139,877,148,883,146,890,112,897,104,895),
        (118,857,131,859,144,866,140,883,138,915,141,943,133,951,
         126,951,103,939,123,943,127,927,127,873),
        (98,907,109,904,122,910,115,918,105,916),
    )),
    ('话',(
        (58,978,77,980,84,989,76,995,58,1002,68,991),
        (45,1016,61,1012,76,1001,87,1009,82,1037,92,1025,
         77,1056,68,1064,58,1057,68,1022,55,1029),
        (98,980,118,974,128,975,135,983,129,991,107,997,93,1002,109,987),
        (90,1011,119,1001,134,1000,140,1008,133,1013,112,1016,95,1021),
        (111,991,124,995,121,1008,111,1031,101,1032,108,1010),
        (91,1033,101,1035,103,1058,98,1065,89,1056),
        (99,1033,131,1020,145,1026,151,1034,134,1051,122,1051,129,1037,
         102,1043),
        (98,1054,124,1045,137,1048,137,1056,119,1055,99,1061),
    )),
)


def _caption(g):
    metal = finish('铸字灰铜',(.214,.192,.171),.39,.46)
    for name,strokes in _RIGHT+_LEFT:
        for i,s in enumerate(strokes):
            points = [_xz(2540+u,180+v) for u,v in zip(s[::2],s[1::2])]
            face(g,points,.016,.062+i*.00025,metal)


def _orchid(g, green):
    stone = finish('壁饰绿石',(.009,.116,.051),.52,.29)
    dark = finish('石缝深绿',(.006,.046,.026),.51,.21)

    def outline(coords, end, mat):
        face(g,[_xz(2510+u,1290+v) for u,v in zip(coords[::2],coords[1::2])],
             .016,end,mat)

    # A split rock right of the spine, leaves spreading from the same crevice.
    outline((136,639,184,593,311,559,343,555,385,519,439,493,549,536,
             549,639),.036,dark)
    for pts in (
        (138,638,170,611,186,593,228,590,270,574,304,556,313,561,306,574,
         331,581,306,597,262,608,258,637),
        (263,639,267,611,301,602,331,584,316,606,298,621,300,638),
        (303,639,301,627,318,607,336,615,356,638),
        (358,605,380,584,411,543,458,553,477,572,513,577,551,593,551,638,377,638),
        (375,552,375,538,398,517,443,494,465,502,492,506,516,526,534,526,
         550,540,551,580,525,567,491,564,466,548,415,536,394,551),
    ):
        outline(pts,.045,stone)
    for i,(a,b,c,root,tip) in enumerate((
        ((348,551),(265,494),(204,333),9,1),
        ((309,545),(249,493),(195,482),8,1),
        ((331,535),(299,459),(261,431),7,2),
        ((270,406),(260,316),(252,284),16,1),
        ((292,441),(202,365),(102,386),9,1),
        ((347,515),(308,382),(295,226),7,2),
        ((320,462),(302,373),(335,279),13,1),
        ((342,544),(247,386),(321,194),13,1),
        ((342,485),(336,362),(385,303),7,1),
        ((354,449),(366,365),(332,207),10,2),
        ((345,537),(351,401),(431,314),16,1),
        ((357,552),(383,462),(414,444),10,2),
        ((376,293),(381,171),(415,127),8,1),
        ((348,252),(405,155),(417,121),13,1),
        ((309,156),(238,31),(53,26),13,1),
        ((258,191),(251,235),(218,264),8,2),
    )):
        band(g,[_xz(2510+u,1290+v) for u,v in (a,b,c)],root*_UNIT,tip*_UNIT,
             .016,.046+i*.00039,green if i%4 else stone,16)
    for i,pts in enumerate((
        (187,222,207,210,248,208,240,225,215,226),
        (225,186,204,186,192,170,194,155,207,149,207,166),
        (224,150,242,148,250,155,249,171),
        (270,183,272,146,277,134,290,153,285,173),
        (269,196,307,163,322,153,321,173,303,190,286,198),
        (381,164,379,90,386,102,394,148,391,158),
        (379,301,393,281,424,261,442,240,436,263,421,274),
    )):
        outline(pts,.053+i*.00017,green)


def tree_panel(put):
    """The current inscription and crown on the stair side of the music hall."""
    g = Shape()
    _stair_bricks(g)
    _plinth(g)
    put('徽墙','窄砖与灰石勒脚',g,'梯侧斜石脚在梯脚折平，沿东北梯十六级上行。')
    g = Shape()
    _book(g)
    put('徽墙','翻书与分叉树干',g,'书页每侧六线，四线折入书脊。树身厚度和弧度估算。')

    glaze = _glazes()
    rim = finish('勋章侧边',(.235,.173,.129),.32,.52)
    g = Shape()
    require(len(_ARCS)==len(CROWN),'Music hall rim layout')
    for i,item in enumerate(CROWN):
        _badge(g,i,*item,glaze,rim)
    ob = put('徽墙','彩釉校徽树冠',g,'树冠按正面逐枚定位。色系和圆心取近似值，边圈与中心图案为示意。')
    ob['示意圆章数'] = len(CROWN)
    ob['小中大圆章数'] = [sum(r in sizes for _,_,r,*_ in CROWN)
                          for sizes in ((52,53),(65,66),(78,))]
    require(list(ob['小中大圆章数'])==[61,20,8] and len(CROWN)==89,'Music hall medallions')
    g = Shape()
    green = finish('徽墙青绿',(.012,.207,.111),.44,.23)
    _school(g,finish('三叶青瓷',(.026,.246,.207),.37,.14),glaze['瓷白'])
    _caption(g)
    ob = put('徽墙','三叶章与双列题字',g,'右起竖读，按现况手拟铸字。右上校徽另计一枚。')
    for side,column in (('右列',_RIGHT),('左列',_LEFT)):
        ob[side] = ''.join(name for name,strokes in column)
    g = Shape()
    _orchid(g,green)
    put('徽墙','岩脚与兰草',g,'岩脚贴石勒脚。位置按徽墙和外梯估算，保留原附翼折角。')


def verify(frame=None):
    """Read back the five relief meshes, including the backs of all rolled rims."""
    from kit import scene
    if frame is None:
        from gallery_east import frame as measured_frame
        frame = measured_frame()
    objects = scene('31').objects
    local = frame.inverted()
    crown = objects[TAG+'彩釉校徽树冠']
    caption = objects[TAG+'三叶章与双列题字']
    book = objects[TAG+'翻书与分叉树干']
    apron = objects[TAG+'窄砖与灰石勒脚']
    rock = objects[TAG+'岩脚与兰草']

    def caps(ob, name, depth, n=3):
        mesh = ob.data
        idx = mesh.materials.find(TAG+name)
        require(idx>=0,'Missing plaque material '+name)
        matrix = local@ob.matrix_world
        for polygon in mesh.polygons:
            if polygon.material_index!=idx or polygon.loop_total<n:
                continue
            pts = [matrix@mesh.vertices[i].co for i in polygon.vertices]
            if all(abs(a.y+depth)<.00008 for a in pts):
                yield polygon.index,pts

    def check_circle(pts,x,z,r):
        require(max(abs(((a.x-x)**2+(a.z-z)**2)**.5-r*.995) for a in pts)<.00011,
                'Music hall rim position or radius')

    rolled = list(caps(crown,'勋章侧边',.015,36))
    sizes = [sum(len(line)==36 for _,line in rolled)]
    require(len(rolled)==len(CROWN)==crown['示意圆章数']==89,'Music hall crown count')
    mesh = crown.data
    limits = [idx for idx,_ in rolled[1:]]+[len(mesh.polygons)]
    radii = []
    for (idx,points),end,(x,z,r,ink,_,_) in zip(rolled,limits,CROWN):
        check_circle(points,x,z,r*_UNIT)
        slot = mesh.materials.find(TAG+'徽釉'+ink)
        require(slot>=0 and any(mesh.polygons[j].material_index==slot
                                 for j in range(idx,end)),'Music hall glaze '+ink)
        radii.append(r)
    sizes += [radii.count(65)+radii.count(66),radii.count(78)]
    require(sizes==list(crown['小中大圆章数'])==[61,20,8],'Music hall sizes')
    gap = min(((x-u)**2+(z-v)**2)**.5-(r+s)*_UNIT
              for i,(x,z,r,*_) in enumerate(CROWN) for u,v,s,*_ in CROWN[:i])
    require(gap>.003,'Music hall rim clearance')

    school = list(caps(caption,'三叶青瓷',.015,60))
    require(len(school)==1,'Music hall school seal')
    check_circle(school[0][1],*_xz(2720,321),101*_UNIT)
    columns = [caption['右列'],caption['左列']]
    strokes = sum(len(parts) for _,parts in _RIGHT+_LEFT)
    require(columns==['从这里出发','与未来对话'] and
            sum(1 for _ in caps(caption,'铸字灰铜',.016))==strokes,'Music hall inscription')
    leaves = [0,0,0]
    for _,line in caps(book,'书页浅铜',.016,12):
        lo,hi = min(a.x for a in line),max(a.x for a in line)
        leaves[0 if hi<10.8 else 2 if lo>10.9 else 1] += 1
    branches = sum(1 for _ in caps(book,'树身锻铜',.016,8))
    require(leaves==[2,4,2] and branches==2,'Music hall leaves and branches')
    base = min(a.z for _,pts in caps(rock,'壁饰绿石',.016) for a in pts)
    require(_SILL<base<_SILL+.012,'Music hall orchid base')

    shoes = [pt for _,line in caps(apron,'墙脚勾缝',.014,4) for pt in line]
    for x,z in ((3.539,3.761),(_FOOT,_SILL),(_FOOT,.88543),(13.834,_SILL)):
        require(any(abs(a.x-x)<.001 and abs(a.z-z)<.002 for a in shoes),
                'Music hall plinth fold')
    return dict(crown=len(rolled),sizes=sizes,school=len(school),gap_mm=round(gap*1000,2),
                enamels=len({a[3] for a in CROWN}),motifs=len({a[5] for a in CROWN}),
                columns=columns,strokes=strokes,book=leaves,branches=branches,
                rock_base=round(base,4),plinth=[_FOOT,_SILL])
