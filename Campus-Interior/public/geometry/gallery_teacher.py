# SPDX-License-Identifier: GPL-3.0-or-later
"""The 师魂 stone and lifesaver, on the west side of the lake in scene 31.

V53 at 191.83–196.17, 202.50–204.17 and 224.50–225.83 s. Local +X
is to the right when facing the carving, +Y into the rock. The survey
is tied to the seat rather than either path. Keep the vertical position
adjustable with the soil around the steps. Only the two visible faces,
the split between them and the front of the trunk have survey coverage.
"""
from math import cos, pi, sin, tau
from random import Random

from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

from kit import Shape, bpy, material, scene
from survey_parts import require, tree
from gallery_fittings import TAG
from gallery_surface import Finish
from gallery_marker import UP, radial, stem, stitch
import gallery_scholar as scholar

# Adjustment in the local axes of the seat, in metres.
OFFSET = (0.,.17,0.)
SITE = (3.29,-3.12,0.)
GROUP = '师魂刻石'
STONE = '师魂·双阶凹刻'
BUOY = '师魂·四带救生圈'
ROPE = '师魂·吊索与扣环'
TRUNK = '师魂·白干与锯口'
GRASS = '师魂·沿阶草'
BUSH = '师魂·矮篱'
ROCK = '师魂·脚石'
NOTE = ('V53 的坐像侧景与刻石正面。字形来自可辨的原刻轮廓。'
        '背面形状、槽深和叶丛分布近似。以坐像为基准放置。')


def frame():
    rot = Matrix.Rotation(scholar.ANGLE,4,'Z')
    pivot = Vector((*scholar.CENTRE,scholar.BASE))+rot@(Vector(SITE)+Vector(OFFSET))
    return pivot,scholar.ANGLE-pi*.5


def put(st,name,g):
    pivot,angle = frame()
    ob = st.add(GROUP,name,g,(0.,0.,0.),angle=angle,note=NOTE)
    ob.location = pivot
    return ob


def paint(title,rgb,rough=.68,freq=111.,spread=.47,depth=.0007):
    f = Finish('师魂·'+title,rgb,rough)
    grain = f.noise(freq,3.,.62)
    f.set('Base Color',f.mix(f.tint,f.ramp(grain,.29,.69,1.-spread,1.+spread)))
    f.relief(grain,depth,.54)
    return f.ready()


def finish():
    f = Finish('师魂·绀褐岩壁',(.154,.11,.103),.74)
    p,ang = frame()
    pos = f.node('VectorMath',f.pos,tuple(p))
    pos.operation = 'SUBTRACT'
    local = pos.outputs[0]
    along = f.node('VectorMath',local,(1.,1.,.152))
    along.operation = 'MULTIPLY'
    streak = f.noise(6.83,4.,.639,along.outputs[0])
    cloud = f.noise(4.3,5.,.64)
    pit = f.noise(99.,3.,.64)
    grain = f.noise(565.,2.,.62)
    dot = f.node('VectorMath',local,(cos(ang),sin(ang),.061))
    dot.operation = 'DOT_PRODUCT'
    height = f.node('SeparateXYZ',local).outputs['Z']
    x = f.add(dot.outputs['Value'],f.mul(.141,f.add(streak,-.5)))
    pool = f.ramp(f.add(streak,f.mul(.65,cloud)),.676,.974,.04,1.)
    rock = f.mix((.056,.032,.032,1.),(.177,.148,.131,1.),pool,'MIX')
    red = f.ramp(f.math('ABSOLUTE',f.add(x,-.358)),.009,.284,.95,.0)
    iron = f.ramp(f.add(f.mul(.75,streak),cloud),.588,1.04,.98,.13)
    rock = f.mix(rock,(.104,.04,.037,1.),f.mul(red,iron),'MIX')
    vein = f.ramp(f.math('ABSOLUTE',f.add(x,-.189)),.007,.052,.91,.0)
    low = f.ramp(height,.415,.675,1.,0.)
    chalk = f.ramp(f.add(f.mul(pit,.62),cloud),.612,1.03,.13,1.)
    rock = f.mix(rock,(.392,.36,.32,1.),f.mul(vein,low,chalk),'MIX')
    wet = f.ramp(height,.031,.131,.61,1.)
    shade = f.ramp(f.add(f.mul(pit,.64),grain),.481,1.096,.414,1.55)
    f.set('Base Color',f.mix(rock,f.mul(shade,wet)))
    f.set('Roughness',f.ramp(cloud,.265,.729,.58,.893))
    broad = f.relief(f.add(f.mul(.71,streak),cloud),.032,.81)
    chisel = f.relief(pit,.0072,.73,broad)
    f.relief(grain,.00076,.56,chisel)
    return f.ready()



# Across the wall from left to right. Each row gives the height and
# depth samples in millimetres. A discontinuity follows the upper ledge
# from the left shoulder to just above the second character.
LINE = (-600,-495,-399,-318,-258,-175,-102,-36,31,103,181,256,317,388,459,527,603,666,773)
LIP = (739,744,738,742,745,754,758,774,801,828,853,873,868,815,743,716,694,696,708)
UPPER = (
    (740,179,248,295,316,341,353,366,374,385,394,383,368,331,273,216,190,168,117,55),
    (905,120,216,269,307,334,349,358,367,367,367,369,363,341,279,206,177,141,94,37),
    (998, 98,190,241,313,322,343,352,363,362,353,367,349,317,266,189,146,132,74,26),
    (1106,55,171,221,298,314,319,338,351,345,328,305,292,282,253,164,128,95,62,13),
    (1189,31,145,211,271,302,296,292,312,317,294,272,268,252,241,151,111,63,36,11),
    (1258,12,109,179,232,243,247,257,266,283,268,253,247,225,212,139,100,45,18, 3),
    (1336, 2, 61, 91,138,175,181,214,235,246,227,188,151,149,123, 95, 45,12, 2, 0))
LOWER = (
    (-85,257,393,411,442,467,489,495,502,513,534,555,587,543,505,432,391,322,245,89),
    (65,264,309,394,449,469,482,500,508,511,537,559,587,553,522,449,391,318,248,94),
    (206,270,314,364,441,466,482,493,504,511,525,553,569,566,519,451,388,312,218,97),
    (371,255,300,352,433,452,475,485,494,505,525,552,565,555,503,462,402,305,215,103),
    (404,263,302,338,416,447,473,484,493,503,526,553,562,558,517,448,369,238,211,97),
    (432,246,299,314,370,426,464,477,492,507,529,551,562,552,508,433,326,232,205,92),
    (552,213,272,304,342,418,451,465,482,510,528,551,558,541,498,427,339,213,178,71),
    (678,203,264,302,336,382,434,458,484,509,539,551,547,521,487,414,286,201,164,62),
    (756,188,254,294,325,365,399,436,477,503,531,541,525,495,457,362,242,178,162,65),
    (829,181,237,273,316,353,382,417,449,476,490,494,479,449,383,291,194,164,129,62))


def interval(xs,x):
    i = 0
    while i+2<len(xs) and x>xs[i+1]:
        i += 1
    return i,max(0.,min(1.,(x-xs[i])/(xs[i+1]-xs[i])))


def section(table,horizontal,z):
    left,t = horizontal
    i,v = interval([row[0] for row in table],z*1000.)
    a,b = table[i],table[i+1]
    top = a[left+1]*(1.-t)+a[left+2]*t
    bottom = b[left+1]*(1.-t)+b[left+2]*t
    return -.001*(top*(1.-v)+bottom*v)


def ledge(x):
    i,t = interval(LINE,x*1000.)
    return (.001*(LIP[i]*(1.-t)+LIP[i+1]*t)
            +.00246*sin(84*x)+.00136*cos(173*x))


def carving_plane(x,z):
    pair = interval(LINE,x*1000.)
    top = section(UPPER,pair,z)
    low = section(LOWER,pair,z)
    h = ledge(x)-z
    # A narrow dark parting, followed by the crumbled lip of the shelf.
    t = max(0.,min(1.,(h+.001)*11.6))
    roll = t**.517
    y = top+(low-top)*roll
    edge = min(1.,max(0.,(.0038-abs(h))/.0038))
    y += (edge*.021-.007*sin(pi*t))*max(0.,min(1.,(top-low)*9.3))
    step = z-.405-.051*x-.0032*cos(41*x)-.0047*sin(87*x)
    y += max(0.,1.-abs(step)*124.)*max(0.,min(1.,(-x-.025)*8.))*.021
    # Lateral cleavage at the upper left, receding toward the outside.
    crack = max(0.,1.-abs(z-1.239-1.32*x-.013*sin(32*x))*19.)
    y += .043*crack*max(0.,min(1.,(-x-.258)*12.))
    h = 1.156+.027*cos(19.*x)+.005*sin(117.*x)
    y += .029*max(0.,1.-abs(z-h)*53.)*max(0.,min(1.,(.047-x)*8.))
    return y


def depth(x,z):
    crown = max(0.,min(1.,(z-1.052)*8.))
    rough = max(crown,min(1.,max(0.,(abs(x)-.194)*6.4)))
    edge = max(0.,1.-abs(ledge(x)-z)*6.2)
    chip = (.653*sin(36.*x+11.*z)*cos(63.*z-13.*x)
            +.435*cos(95.*x+91.*z)*sin(103.*z)
            +.22*cos(176.*z-132.*x)+.36*sin(25.*z-12.*x))
    return carving_plane(x,z)+(.0037+.0133*rough+.009*edge)*chip


HULL = ((-.502,-.085),(-.203,-.085),(.096,-.085),(.458,-.085),(.564,-.043),
        (.645,.075),(.684,.156),(.707,.22),(.751,.327),(.754,.405),(.721,.541),
        (.705,.611),(.693,.734),(.648,.911),(.602,1.073),(.555,1.208),(.524,1.246),
        (.465,1.272),(.411,1.296),(.348,1.306),(.181,1.322),(.067,1.329),
        (-.083,1.325),(-.225,1.304),(-.341,1.288),(-.422,1.263),(-.468,1.225),
        (-.49,1.175),(-.517,1.061),(-.523,.944),(-.543,.807),(-.549,.739),
        (-.551,.657),(-.57,.539),(-.562,.456),(-.55,.338),(-.531,.157))


def contour():
    rng = Random(1683)
    points = []
    for (x,z),(X,Z) in zip(HULL,HULL[1:]+HULL[:1]):
        count = int(max(abs(x-X),abs(z-Z))/.028)+1
        for i in range(count):
            wobble = rng.uniform(-.003,.003) if i and z>-.013 else 0.
            points.append((x+(X-x)*i/count+wobble,z+(Z-z)*i/count+wobble*.563))
    return points


def grid():
    # Unconstrained samples outside the closed perimeter are discarded
    # by the triangulation. Closely spaced rows preserve the two cracks.
    rng = Random(21153)
    for i in range(75):
        x = -.554+i*.0175
        for j in range(80):
            z = -.071+j*.01745+rng.uniform(-.004,.004)
            u = x+rng.uniform(-.004,.004)
            if abs(ledge(u)-z)<.039:
                continue
            if -.53<u<-.05 and abs(z-.405-.051*u)<.021:
                continue
            yield u,z
    for i in range(86):
        u = -.536+.0138*i
        for delta in (-.041,-.018,-.004,.0,.0038,.019,.038):
            yield u,ledge(u)+delta
        if u<-.02:
            h = .405+.051*u+.0032*cos(41.*u)
            for delta in (-.017,-.005,0.,.006,.016):
                yield u,h+delta


def face(g):
    border = contour()
    pts = list(border)
    outlines = [list(range(len(pts)))]
    for stroke in BRUSH:
        q = list(zip(stroke[::2],stroke[1::2]))
        if sum(x*Z-z*X for (x,z),(X,Z) in zip(q,q[1:]+q[:1]))<0:
            q.reverse()
        outlines.append(list(range(len(pts),len(pts)+len(q))))
        pts.extend((x*.0001,z*.0001) for x,z in q)
    n = len(pts)-len(border)
    pts.extend(grid())
    xy,_,faces,source,_,masks = delaunay_2d_cdt(pts,[],outlines,0,.000001,True)
    require(len(xy)==len(pts),'Intersecting contours on 师魂')
    vertices = {}
    edges = set()

    def point(i,cut):
        if (i,cut) not in vertices:
            vertices[i,cut] = len(g.verts)
            x,z = xy[i]
            delta = (.0077 if z>.75 else .0086) if cut else 0.
            g.verts.append((x,depth(x,z)+delta,z))
        return vertices[i,cut]

    for tri,regions in zip(faces,masks):
        if 0 not in regions:
            continue
        cut = (len(regions)-1)%2
        if cut:
            for i,j in zip(tri,tri[1:]+tri[:1]):
                if (j,i) in edges:
                    edges.remove((j,i))
                else:
                    edges.add((i,j))
        g.faces.append(tuple(point(i,cut) for i in tri))
        g.indices.append(cut)
        g.smooth.append(True)
    require(len(edges)==n,'Unresolved stroke boundary in 师魂')
    for a,b in sorted(edges):
        g.faces.append((point(a,0),point(b,0),point(b,1),point(a,1)))
        g.indices.append(2)
        g.smooth.append(False)
    index = {s[0]:point(i,0) for i,s in enumerate(source) if s[0]<len(border)}
    return [index[i] for i in range(len(border))]


def stone(st):
    g = Shape()
    g.mats.extend((finish(),paint('孔雀绿残漆',(.019,.085,.078),.62,163.,.71),
                   paint('字槽边缘',(.028,.034,.031),.79)))
    outer = previous = face(g)
    rng = Random(117)
    # The stone rounds over into the vegetation at the back. Its unseen
    # reverse follows the perimeter with a narrow, battered heel.
    for t,scale,raise_top in ((.087,1.031,.014),(.24,1.047,.026),(.438,1.02,.032),
                              (.698,.972,.024),(.906,.923,-.007),(1.,.838,-.082)):
        loop = []
        for i,j in enumerate(outer):
            x,y,z = g.verts[j]
            chip = .0061*sin(.41*i+7.*t)+.0068*cos(1.39*i)+rng.uniform(-.003,.003)
            if z>1.12:
                chip *= .29
            level = z+raise_top*max(0.,min(1.,(z-.513)*1.32))
            level += min(1.,(z+.085)*6.)*chip
            if t>.883:
                level += (t-.883)*max(0.,min(1.,(.273-z)*4.))*.48
            xx = (x-.052)*(scale+chip)+.052+.022*t
            back = .427+.035*cos(11.*x)+.066*sin(7.8*z)-.155*x
            yy = y+(back-y)*t+chip
            loop.append(len(g.verts))
            g.verts.append((xx,yy,level))
        stitch(g,previous,loop,smooth=True)
        previous = loop
    last = 1.
    for r in (.86,.66,.43,.21):
        loop = []
        for i,j in enumerate(previous):
            x,y,z = g.verts[j]
            k = r/last
            x,z = .062+(x-.062)*k,.581+(z-.581)*k
            y = .532+.032*sin(11.*x+5.1*z)+.041*cos(8.*z)-.121*x+.009*cos(1.4*i)
            loop.append(len(g.verts))
            g.verts.append((x,y,z))
        stitch(g,previous,loop,smooth=True)
        previous,last = loop,r
    g.verts.append((.062,.507,.581))
    for i,p in enumerate(previous):
        g.faces.append((p,previous[i-1],len(g.verts)-1))
        g.indices.append(0)
        g.smooth.append(True)
    return put(st,STONE,g)



# Major and minor radii from the red silhouette in twelve views.
LIFE = Vector((-.1589,1.5246,1.3526))
BAND = .095
MAJOR = .3259
MINOR = .063
U = Vector((cos(-.174),sin(-.174),0.))
V = cos(-.049)*UP+sin(-.049)*UP.cross(U)
FACE = U.cross(V)
EYES = (.898,2.442)


def spoke(a):
    return U*cos(a)+V*sin(a)


def eye(a):
    return LIFE+spoke(a)*.392+FACE*.028


def lug_axis(a):
    s = 1. if a<pi*.5 else -1.
    return (spoke(a+pi*.5)*s*.931-FACE*.365).normalized()


def buoy(st):
    g = Shape()
    red = paint('救生朱红',(.562,.018,.022),.435,264.,.19,.00036)
    tape = paint('四道反光带',(.485,.454,.428),.338,434.,.169,.00021)
    # The four straps are slight ridges in the shell, not overlapping
    # white hoops. Keep the side seam out of the painted lettering.
    arc = (-.098,-.088,-.082,-.023,.035,.082,.088,.098)
    ring = [(BAND+k*pi*.5+t,abs(t)<=.088)
            for k in range(4)
            for t in arc+tuple(.098+(pi*.5-.196)*u/27 for u in range(1,27))]
    mesh = []
    for a,bright in ring:
        rim = spoke(a)
        row = []
        for i in range(28):
            t = i*tau/28
            seam = .00086 if i in (7,21) else 0.
            r = MINOR+seam+(.00213 if bright else 0.)
            row.append(LIFE+rim*(MAJOR+r*sin(t))+FACE*(r*cos(t)))
        mesh.append(row)
    scholar.skin(g,mesh,red,True,True)
    g.mats.append(tape)
    for k,(_,bright) in enumerate(ring):
        if bright and ring[(k+1)%len(ring)][1]:
            g.indices[28*k:28*(k+1)] = [1]*28
    for a in EYES:
        r = spoke(a)
        side = lug_axis(a).cross(r)
        mesh = []
        for k in range(22):
            t = tau*k/22
            p = r*cos(t)+side*sin(t)
            normal = r.cross(side)
            mesh.append([eye(a)+p*(.019+.0069*cos(u*tau/10))
                         -normal*(.0069*sin(u*tau/10)) for u in range(10)])
        scholar.skin(g,mesh,red,True,True)
    school(g)
    return put(st,BUOY,g)


# Hand-drawn strokes in the small white arc. The original paint follows
# the curvature of the tube in both directions. No external font.
SCHOOL = (
    '0011 0314 0816 2252 404938 2645 6180 616649 6494 8489',     # 浙
    '1021 0314 0816 3191 6168 2898',                               # 江
    '505342 3113 7293 7305 2474 7479 2429 2676 2878 2979',         # 省
    '0232 2029 2306 2435 6061 4292 545649 5484 848998',            # 杭
    '0305 202509 3345 5058 6375 9099',                             # 州
    '1002 1141 2132 6052 6191 7182 138385 1585 1527 279798 4349 4709', # 第
    '1272 0898',                                                   # 二
    '1216 1282 8286 1686 5059',                                    # 中
    '1022 4052 8172 05039395 2575 7556 565948 1797')              # 学


def school(g):
    m = paint('弧形校名',(.771,.632,.481),.644,281.,.32,.00022)
    for k,letter in enumerate(SCHOOL):
        def p(x,z):
            r = (4.5-z)*.00321-.0086+.0011*k
            a = 2.862-.121*k-.0094*(x-4.5)
            return LIFE+spoke(a)*(MAJOR+r)+FACE*(MINOR*MINOR-r*r)**.5
        for line in letter.split():
            pts = [p(int(x),int(z)) for x,z in zip(line[::2],line[1::2])]
            for a,b in zip(pts,pts[1:]):
                g.rod(a,b,.00163,m,6,.00142)



def trunk_finish():
    f = Finish('师魂·涂白树皮',(.104,.076,.048),.785)
    stretch = f.node('VectorMath',f.pos,(1.,1.,.142))
    stretch.operation = 'MULTIPLY'
    crack = f.noise(26.,5.,.61,stretch.outputs[0])
    bark = f.noise(102.,3.7,.65,stretch.outputs[0])
    grain = f.noise(448.,3.,.64)
    spot = f.noise(34.,4.,.68)
    shade = f.add(crack,f.mul(.358,bark))
    cut = f.ramp(shade,.57,.79,.03,.951)
    brown = f.mix((.024,.012,.009,1.),(.119,.069,.043,1.),cut,'MIX')
    z = f.node('SeparateXYZ',f.pos).outputs['Z']
    h = f.add(f.add(z,-frame()[0].z),f.mul(.147,spot))
    white = f.mul(f.ramp(h,1.132,1.163,1.,0.),f.ramp(f.add(shade,spot),.83,.996,.0,1.))
    paint = f.mix(brown,(.478,.433,.399,1.),white,'MIX')
    f.set('Base Color',f.mix(paint,f.ramp(f.add(bark,grain),.707,1.265,.47,1.296)))
    relief = f.relief(cut,.023,.8)
    relief = f.relief(bark,.009,.692,relief)
    f.relief(grain,.00112,.58,relief)
    return f.ready()


def cut_end(g,ring,wood,heart):
    p = sum(ring,Vector())/len(ring)
    a = len(g.verts)-len(ring)
    g.faces.pop()
    g.indices.pop()
    g.smooth.pop()
    for m in (wood,heart):
        if m not in g.mats:
            g.mats.append(m)
    g.verts.extend(tuple(p+(v-p)*.86) for v in ring)
    n = len(ring)
    for i in range(n):
        j = (i+1)%n
        g.faces.append((a+i,a+j,a+n+j,a+n+i))
        g.indices.append(g.mats.index(wood))
        g.smooth.append(False)
    g.faces.append(tuple(range(a+n,a+2*n)))
    g.indices.append(g.mats.index(heart))
    g.smooth.append(False)


def trunk(st):
    g = Shape()
    bark = trunk_finish()
    wood = paint('断口边材',(.394,.217,.091),.822,149.,.493)
    heart = paint('断口心材',(.254,.123,.047),.859,90.,.642)
    # The crook in front of the upright fork has the newer saw cut.
    sections = ((-.432,1.863,-.085,.278),(-.431,1.859,.075,.263),
                (-.402,1.85,.246,.242),(-.37,1.833,.424,.222),
                (-.338,1.814,.643,.206),(-.305,1.80,.822,.182),
                (-.269,1.791,1.024,.163),(-.244,1.789,1.197,.154),
                (-.214,1.773,1.379,.153),(-.186,1.76,1.564,.141),
                (-.177,1.736,1.68,.131),(-.179,1.708,1.753,.114),
                (-.185,1.674,1.826,.101),(-.19,1.653,1.918,.093))
    rows = []
    for k,(x,y,z,r) in enumerate(sections):
        section = []
        for j in range(44):
            theta = tau*j/44
            size = 1.+.043*sin(2.1*j+k*.42)+.062*cos(5.*theta-1.23*z)
            size += .036*sin(2.8*j-.34*k)+.045*sin(theta*3.+z)
            p = Vector((x,y,z))+radial(theta)*(size*r)
            if k==len(sections)-1:
                p.z += .517*(p.y-y)-.205*(p.x-x)
            section.append(p)
        rows.append(section)
    scholar.skin(g,rows,bark,True)
    cut_end(g,rows[-1],wood,heart)
    posts = (((-.211,1.772,1.452,.101),(-.151,1.786,1.727,.12),
              (-.098,1.787,1.919,.109),(-.011,1.775,2.158,.081),
              (.033,1.758,2.356,.06),(.046,1.754,2.505,.056)),
             ((-.372,1.895,.65,.086),(-.423,1.934,1.082,.095),
              (-.493,1.955,1.539,.085),(-.57,1.964,1.907,.076),
              (-.642,1.976,2.231,.057),(-.717,1.944,2.57,.036)))
    for data in posts:
        scholar.cord(g,data,bark,14,3)
    # Short winter offshoots and dormant buds at the cut ends. Keep the
    # branches local, leaving the upper foliage to the existing canopy.
    twig = paint('休眠枝',(.092,.052,.027),.714,131.,.479)
    leaders = (((.019,1.741,2.301,.039),(.125,1.731,2.533,.032),
                (.23,1.756,2.836,.02),(.256,1.81,3.038,.012),(.198,1.892,3.441,.007)),
               ((.007,1.734,2.148,.024),(.177,1.696,2.335,.018),
                (.384,1.723,2.505,.012),(.623,1.778,2.669,.009),(.792,1.789,2.941,.004)),
               ((-.625,1.958,2.18,.037),(-.766,1.919,2.431,.023),
                (-.884,1.82,2.719,.014),(-1.047,1.724,2.98,.009),(-1.156,1.816,3.17,.004)),
               ((-.675,1.947,2.383,.026),(-.622,1.823,2.681,.019),
                (-.642,1.758,2.889,.015),(-.55,1.69,3.063,.009),(-.46,1.715,3.316,.005)))
    rng = Random(169)
    for data in leaders:
        scholar.cord(g,data,bark,9,3)
        for j in range(1,5):
            p = Vector(data[j][:3])
            for k in range(3):
                v = radial(2.4*k+j)*rng.uniform(.212,.356)+UP*rng.uniform(.135,.372)
                # Guide this fork below the old dawn redwood branch.
                if p.x<-.5:
                    v.y = -.076-.78*abs(v.y)
                if .204<p.x<.243 and p.z>2.71:
                    v.y = min(v.y,.023)
                q = p+v*.4+UP*rng.uniform(-.046,.036)
                tip = p+v
                w = q.lerp(tip,.58)+radial(3.*j-k)*.044
                stem(g,[p,q,w,tip],[.0057,.0043,.0026,.00094],twig,5)
                for node in (q,w):
                    a = node+v*.23+radial(1.7*j+.53*k)*.094
                    if p.x<-.5:
                        a.y = min(a.y,node.y-.018)
                    b = a+v*.186+UP*.058
                    stem(g,[node,a,b],[.00248,.0016,.00061],twig,4)
    return put(st,TRUNK,g)



def rope(st):
    g = Shape()
    cord = paint('旧编织绳',(.54,.487,.397),.734,469.,.46,.00067)
    braid = paint('侧绳',(.327,.294,.227),.761,312.,.559)
    bamboo = paint('圈后斜竿',(.186,.178,.053),.597,135.,.476)
    band = paint('斜竿红带',(.329,.015,.016),.54,218.,.371)
    # The hanging rope passes through the eyes. A shortened knot returns
    # over the outboard edge, away from the face of the red shell.
    for a in EYES:
        c = eye(a)
        axis,r = lug_axis(a),spoke(a)
        k = c+axis*.027
        lower = [k+r*.025,c+r*.035,c-axis*.023+r*.029,c-axis*.027+r*.012,
                 c-axis*.019+r*.004,c+r*.0069,k]
        upper = ([(-.076,1.645,1.87),(-.087,1.73,1.86),(-.194,1.823,1.81)]
                 if a<pi*.5 else
                 [(-.386,1.583,1.702),(-.292,1.645,1.851),(-.281,1.72,1.84)])
        stem(g,lower+[Vector(p) for p in upper],[.0059]*10,cord,9)
        v = r.cross(axis)
        wrap = []
        for i in range(49):
            t = i*tau/14
            wrap.append(c+axis*(.019+.00066*i)+r*(.016+.018*cos(t))+v*(.009*sin(t)))
        stem(g,wrap,[.0036]*len(wrap),cord,7)
    # Hitch over the front of the cut trunk and turns around its base.
    path = [(-.297,1.712,1.862),(-.29,1.609,1.797),(-.236,1.568,1.778),
            (-.151,1.566,1.786),(-.09,1.608,1.815),(-.076,1.66,1.871)]
    scholar.cord(g,[(*p,.00547) for p in path],cord,9,5)
    wrap = []
    for i in range(175):
        t = tau*i/36.
        wrap.append(Vector((-.186,1.768,1.519+.00038*i+.002*sin(t)))
                    +Vector((.151*cos(t),.152*sin(t),0.)))
    stem(g,wrap,[.00642]*len(wrap),braid,7)
    bundle = [(-.437,1.652,1.533),(-.422,1.634,1.634),(-.351,1.617,1.774),
              (-.299,1.676,1.805),(-.299,1.758,1.706),(-.339,1.774,1.581)]
    for j in range(4):
        scholar.cord(g,[(x-.007*j,y+.005*j,z+.003*j,.0065) for x,y,z in bundle],cord,8,4)
    path = []
    for i in range(69):
        a = tau*i/14
        x = -.399+i*.000388
        path.append(Vector((x+.031*cos(a),1.622+.031*sin(a),1.675+.000802*i-.011*cos(a))))
    stem(g,path,[.00484]*len(path),braid,7)

    def pole(z):
        return Vector((-.779+.253*z,1.75-.012*z,z))

    g.rod(pole(-.081),pole(3.51),.016,bamboo,10,.0101)
    for z in (.624,1.316,2.207,2.83,3.327):
        r = .01735-.0016*z
        g.rod(pole(z-.024),pole(z+.024),r,band,10)
    return put(st,ROPE,g)



# The bend in the existing model comes closer than in the photograph.
# Keep the foreground tufts, the small grey footstone and the shrubs
# entirely on the soil side of both paving edges.
LEFT,RIGHT = -1.19,.829
NEAR = -.776
FOOT = Vector((.711,-.431,.041))
AXES = (.105,.107,.123)


def rock(st):
    g = Shape()
    tint = paint('圆石',(.13,.122,.113),.827,91.,.574,.0041)
    rows = []
    for i in range(1,13):
        angle = i*pi/13.-pi*.5
        row = []
        for j in range(24):
            t = tau*j/24
            r = 1.+.064*sin(3.*t-1.14*angle)+.057*cos(5.*t+.96*angle)
            x,y,z = AXES
            row.append(FOOT+Vector((x*r*cos(t)*cos(angle),y*r*sin(t)*cos(angle),
                                    z*(sin(angle)+.065*cos(3.*t)*cos(angle)))))
        rows.append(row)
    scholar.skin(g,rows,tint,True)
    return put(st,ROCK,g)


def palette(label,rgb,rough=.62):
    return [material(TAG+'师魂·'+label+str(k),v,rough) for k,v in enumerate(rgb)]


def grass(st):
    rng = Random(231196)
    u = rng.uniform
    greens = palette('青叶',((.028,.073,.016),(.043,.115,.028),(.069,.154,.025),
                            (.082,.184,.041),(.101,.192,.032),(.125,.192,.041),
                            (.141,.226,.057),(.184,.241,.063)))
    dry = palette('枯叶',((.112,.091,.037),(.122,.073,.027),(.183,.138,.053),
                          (.243,.206,.112),(.178,.155,.074)),.79)
    # x, y, blade height, reach, fraction of dried blades, count
    crowns = ((-1.041,-.428,.307,.239,.119,146),(-1.008,-.274,.311,.223,.083,139),
              (-.879,-.446,.254,.213,.153,124),(-.72,-.37,.316,.218,.169,132),
              (-.633,-.493,.405,.249,.124,176),(-.526,-.511,.383,.235,.072,175),
              (-.396,-.572,.342,.202,.107,139),(-.673,-.106,.331,.227,.084,140),
              (-.745,.145,.294,.226,.12,137),(-.834,.416,.236,.177,.157,113),
              (.52,-.611,.279,.181,.38,128),(.623,-.567,.321,.172,.247,146),
              (.722,-.537,.232,.135,.252,102),(.774,-.151,.262,.127,.188,81))
    g = Shape()
    # Triangular sections retain the folded midrib and are closed even
    # on the underside. Extend the lowest blade segment below the soil.
    steps = (0.,.196,.334,.442,.527,.625,.754,.891)
    faces = []
    for i in range(0,len(steps)*3-3,3):
        for j in range(3):
            k = (j+1)%3
            faces.append((i+j,i+k,i+k+3,i+j+3))
    i = (len(steps)-1)*3
    faces.extend(((i,i+1,i+3),(i+1,i+2,i+3),(i+2,i,i+3),(2,1,0)))
    for x,y,h,spread,age,count in crowns:
        for _ in range(count):
            forward = radial(u(0.,tau))
            across = UP.cross(forward)
            p = Vector((x,y,-.068))+forward*u(-.019,.049)+across*u(-.066,.066)
            sweep = spread*u(.632,1.347)
            height = h*u(.598,.979)
            tip = u(.002,h*.671)
            is_dry = rng.random()<age
            if is_dry:
                height *= .734
                tip *= .523
            twist = u(-1.04,1.04)
            drift = u(-.263,.263)
            width = u(.00397,.0072)
            path = []
            for t in (*steps,1.):
                v = p+forward*(sweep*t*(.137+.863*(3.-2.*t)*t))
                v += across*(drift*sweep*t*t)+UP*(4.*height*t*(1.-t)+t*(tip-p.z))
                path.append(v)
            if any(v.x<LEFT+.007 or v.x>RIGHT-.007 or v.y<NEAR+.007 for v in path):
                continue
            if any(-.595<v.x<.763 and v.y>depth(v.x,v.z)-.028 for v in path):
                continue
            if any(sum(((q-c)/(r+.023))**2 for q,c,r in zip(v,FOOT,AXES))<1.
                   for v in path):
                continue
            verts = []
            for k,t in enumerate(steps):
                tangent = (path[k+1]-path[max(0,k-1)]).normalized()
                side = (across-tangent*tangent.dot(across)).normalized()
                normal = tangent.cross(side)
                w = width*(1.-.861*t**2.73)
                axis = (side*cos(twist*t)+normal*sin(twist*t))*w
                ridge = tangent.cross(axis)*.296
                verts.extend(tuple(v) for v in (path[k]-axis,path[k]+axis,path[k]+ridge))
            verts.append(tuple(path[-1]))
            mat = rng.choice(dry if is_dry else greens)
            g.solid(verts,faces,mat)
    return put(st,GRASS,g)



def leaf(g,p,d,length,width,bend,twist,m):
    side = UP.cross(d).normalized()
    up = d.cross(side)
    verts = [tuple(p)]
    fs = []
    for k,t in enumerate((.266,.55,.813)):
        centre = p+d*(length*t)+UP*(bend*length*t*(.62-t))
        across = (side*cos(t*twist)+up*sin(t*twist))*width*sin(3.08*t)**.791
        normal = d.cross(across)
        verts.extend(tuple(v) for v in (centre+across,centre+normal*.246,
                                      centre-across,centre-normal*.087))
        for j in range(4):
            i = k*4+1+j
            r = k*4+1+(j+1)%4
            fs.append((i-4,r-4,r,i) if k else (0,r,i))
    verts.append(tuple(p+d*length-UP*(bend*length*.38)))
    fs.extend((9+i,9+(i+1)%4,13) for i in range(4))
    if min(v[0] for v in verts)<LEFT or max(v[0] for v in verts)>RIGHT:
        return
    g.solid(verts,fs,m,range(16))


def bush(st):
    g = Shape()
    rng = Random(384)
    u = rng.uniform
    branch = palette('篱枝',((.058,.032,.016),(.081,.047,.025),(.097,.062,.031)),.801)
    green = palette('常绿',((.009,.034,.012),(.016,.053,.018),(.021,.072,.021),
                           (.029,.092,.031),(.038,.105,.028),(.063,.125,.038),
                           (.092,.145,.028),(.138,.183,.061),(.095,.036,.022)),.529)
    # Light and clipped beside the water. The denser green crown rises
    # behind the right shoulder of the carving.
    for right in (False,True):
        root = Vector((.492,.889,-.076) if right else (-.919,.371,-.077))
        n = 12 if right else 11
        for i in range(n):
            a = 2.39996*i+(.81 if right else -.17)
            r = radial(a)
            side = UP.cross(r)
            reach = (.215 if right else .181)*((i+1)/n)**.57
            tip = root+r*reach+UP*((1.48 if right else 1.194)+u(-.047,.034)-.42*reach)
            path = [root+r*u(.016,.066)]
            for j in range(1,5):
                v = root.lerp(tip,j*.25)
                path.append(v+side*u(-.025,.025)+r*u(-.026,.021))
            stem(g,path,[.0132,.0101,.0073,.0049,.0025],rng.choice(branch),7)
            for k in range(8 if right else 6):
                b = 1.57+(k+.221)*(.339 if right else .441)
                if k==(7 if right else 5):
                    b = 3.989
                j = int(b)
                p = path[j].lerp(path[j+1],b-j)
                v = radial(a+k*2.39)
                q = p+v*u(.089,.161)+UP*u(.027,.151)
                q.x = max(LEFT+.029,min(RIGHT-.037,q.x))
                q.x = max(q.x,.167) if right else min(q.x,-.707)
                q.z = min(q.z,1.412 if right else 1.154)
                if right:
                    q.y = max(q.y,.682)
                mid = p.lerp(q,.48)+UP*.023
                stem(g,[p,mid,q],[.0037,.0024,.00131],rng.choice(branch),5)
                # The lower left branches show sparse stems between the leaves.
                count = 9 if k<3 and not right else (19 if right else 21)
                for j in range(count):
                    t = (j+u(.18,.78))/count
                    origin = p.lerp(mid,t*2.) if t<.5 else mid.lerp(q,t*2.-1.)
                    direction = (radial(a+k*2.39+j*2.162)+v*.31+UP*u(-.453,.432)).normalized()
                    size = u(.065,.112) if right else u(.054,.086)
                    index = rng.randrange(0,6) if right else rng.randrange(1,8)
                    if rng.random()<.036 and not right:
                        index = 8
                    leaf(g,origin,direction,size,size*u(.147,.263),
                         u(-.169,.691),u(-.741,.741),green[index])
    return put(st,BUSH,g)



def install(st):
    for build in (stone,buoy,trunk,rope,rock,grass,bush):
        build(st)


def verify():
    sc,old = scene('31'),scene('01')
    bpy.context.view_layer.update()
    origin,theta = frame()
    basis = Matrix.Translation(origin)@Matrix.Rotation(theta,4,'Z')
    counts = {STONE:1,BUOY:82,TRUNK:151,ROPE:17,ROCK:1,GRASS:1256,BUSH:2996}
    own = {k:sc.objects[TAG+k] for k in counts}
    edge = stone_edge = 10.
    for k,ob in own.items():
        m = ob.data
        require(ob.name not in old.objects and not ob.hide_render and
                max(abs(v) for row in ob.matrix_world-basis for v in row)<.00015,
                'Changed terrace registration '+k)
        # One through-ring and two hollow rope eyes. The strap leaves
        # and the small shrub leaves are closed volumes as well.
        euler = len(m.vertices)-len(m.edges)+len(m.polygons)
        require(euler==2*(counts[k]-(3 if k==BUOY else 0)),'Open surface '+k)
        if k in (STONE,ROCK,GRASS,BUSH):
            for v in m.vertices:
                x,y,z = v.co
                d = min(SITE[0]+OFFSET[0]+y-2.36,3.86+SITE[1]+OFFSET[1]-x)
                edge = min(edge,d)
                if k==STONE:
                    stone_edge = min(stone_edge,d)
            require(min(v.co.z for v in m.vertices)<-.059,'Unseated '+k)
    require(edge>.069 and stone_edge>.11,'Paving clash by 师魂')
    volumes = {k:tree([ob],basis) for k,ob in own.items()}
    for k in (GRASS,BUSH,ROCK,BUOY,ROPE,TRUNK):
        require(not volumes[k].overlap(volumes[STONE]),'Crossed stone '+k)
    require(volumes[ROPE].overlap(volumes[TRUNK]),'Missing trunk hitch')
    contact = volumes[ROPE].overlap(volumes[BUOY])
    body = 136*28
    require({(q-body)//220 for p,q in contact}=={0,1},'Rope must touch only the eyes')
    for i in range(4):
        v = spoke(BAND+i*pi*.5)
        hit,_,p,_ = volumes[BUOY].ray_cast(LIFE+MAJOR*v+FACE*.22,-FACE,.3)
        require(hit and own[BUOY].data.polygons[p].material_index==1,'Reflective band')
    require(not volumes[BUOY].ray_cast(LIFE+FACE*.27,-FACE,.56)[0],'Blocked ring')
    # Both recessed letters and the two small uncut islands of 魂.
    samples = ((-.2139,.9385),(-.1377,.9309),(-.0206,.9911),(-.0049,.6292),
               (.022,.4987),(.1294,.5979),(.1639,.6385),(.2442,.4154),(.2181,.4323))
    for i,(x,z) in enumerate(samples):
        cut = i not in (6,8)
        q,_,j,_ = volumes[STONE].ray_cast((x,-1.,z),(0.,1.,0.),1.1)
        require(q and own[STONE].data.polygons[j].material_index==int(cut),
                'Damaged stone contour '+str(i))
        if cut:
            require(.003<q.y-depth(x,z)<.014,'Missing groove depth '+str(i))
    return dict(objects=len(own),surfaces=sum(counts.values()),
                brush_points=sum(len(line)//2 for line in BRUSH),
                ring=round(2.*(MAJOR+MINOR),4),grass=counts[GRASS],
                stone_edge=round(stone_edge,4),verge_edge=round(edge,4))


# Millimetres × 10 in the XZ projection, including the open islands in 魂.
BRUSH = (
    (-2126,10013,-2110,9961,-2128,9853,-2131,9755,-2050,9605,-2020,9404,-2041,9231,-2095,9100,
     -2182,9016,-2232,9047,-2263,9182,-2255,9458,-2234,9663,-2197,9819),
    (-1233,10520,-1166,10488,-1136,10355,-1140,10170,-1162,9931,-1170,9592,-1210,9269,-1265,9028,
     -1370,8912,-1455,8860,-1522,8907,-1551,9127,-1547,9316,-1507,9608,-1483,9911,-1444,10148,
     -1424,10300,-1335,10450),
    (-519,10724,-470,10800,-368,10868,-227,10943,-103,11053,-13,11061,72,11042,140,11058,
     208,11022,310,10880,287,10820,181,10705,91,10557,22,10419,-69,10257,-142,10128,
     12,10176,200,10187,355,10162,529,10100,680,10012,798,9890,845,9790,788,9643,
     668,9488,545,9391,425,9360,306,9378,291,9429,413,9527,483,9628,483,9734,
     419,9887,351,9942,246,9985,142,9990,21,9944,3,9823,54,9714,102,9453,
     93,9156,71,8917,17,8693,-51,8513,-141,8441,-327,8349,-500,8272,-413,8373,
     -330,8450,-260,8533,-202,8727,-165,8988,-142,9222,-120,9478,-118,9634,-203,9690,
     -304,9707,-372,9690,-477,9576,-617,9409,-738,9291,-805,9254,-786,9357,-732,9472,
     -628,9644,-506,9830,-400,10014,-347,10117,-239,10260,-132,10442,-76,10625,-4,10757,
     13,10829,-74,10833,-178,10804,-283,10777,-418,10726),
    (-403,6371,-339,6377,-176,6351,0,6316,80,6270,49,6248,-48,6257,-241,6312),
    (-649,5226,-582,5279,-466,5320,-334,5356,-234,5412,-120,5527,-22,5587,57,5617,
     184,5637,313,5612,376,5565,392,5516,377,5369,375,5161,424,5055,567,4932,
     596,4839,467,4847,354,4819,256,4763,92,4634,-58,4490,-205,4409,-404,4393,
     -420,4443,-286,4618,-135,4831,-1,5023,99,5215,183,5426,119,5435,6,5388,
     -155,5317,-320,5280,-452,5240,-616,5212),
    (804,6213,929,6213,1024,6237,1124,6354,1306,6572,1450,6715,1563,6786,1673,6827,
     1787,6811,1939,6747,2040,6655,2060,6595,1992,6430,2006,6299,2034,6121,1996,6029,
     1913,5912,1781,5779,1651,5587,1571,5479,1453,5264,1294,4988,1132,4721,1046,4573,
     934,4388,871,4272,790,4250,674,4285,610,4387,673,4450,788,4505,869,4599,
     951,4755,1066,4844,1119,5044,1198,5140,1296,5280,1359,5408,1348,5532,1319,5575,
     1255,5555,1187,5473,1153,5372,1074,5380,1027,5462,1059,5604,1062,5684,949,5749,
     898,5858,898,5979,835,6044),
    (1500,6455,1611,6530,1691,6533,1741,6427,1758,6272,1753,6130,1705,6076,1656,6092,
     1625,6174,1576,6278,1528,6362),
    (1583,5370,1695,5289,1825,5205,1923,5084,1906,4878,1890,4721,1868,4509,1868,4388,
     1935,4332,2000,4351,2066,4489,2147,4646,2183,4794,2161,4963,2097,5044,2004,5137,
     2071,5201,2137,5252,2284,5251,2347,5238,2394,5122,2392,4955,2346,4793,2405,4702,
     2455,4631,2500,4501,2583,4360,2617,4206,2614,4075,2550,4002,2438,3963,2226,3978,
     2017,3984,1901,4022,1819,3970,1771,3878,1693,3815,1722,3913,1786,4004,1787,4073,
     1740,4155,1656,4282,1645,4441,1645,4633,1683,4827,1680,4992,1665,5162),
    (2032,4352,2133,4448,2221,4520,2289,4499,2318,4387,2299,4253,2251,4164,2166,4154,
     2097,4197),
)
