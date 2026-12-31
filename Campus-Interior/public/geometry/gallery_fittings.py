# SPDX-License-Identifier: GPL-3.0-or-later
"""Solid reliefs for the lakeside walk. Local x runs right, -y comes out of the wall."""
from math import cos, pi, sin, sqrt, tau
from random import Random

from kit import Shape, Vector
from lake_letters import LETTERS
from survey_parts import colour, require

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


def masonry(g, x0, x1, bottom, top, front, step=.059, pitch=.239, seed=17):
    """Running bond with half closures and a shallow recessed joint."""
    joint = finish('暖灰缝',(.344,.218,.155))
    mats = [finish('陶砖'+str(i),c,.78) for i,c in enumerate([
        (.495,.183,.092),(.596,.242,.121),(.529,.201,.098),
        (.536,.219,.128),(.419,.138,.074),(.578,.209,.096)])]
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


def badge(g, x, z, r, index, disk, paper, rim):
    """Simplified enamel motifs. No inference of individual university names."""
    depth = .068+.003*(index%3)
    disc(g,x,z,r,.018,depth,rim)
    disc(g,x,z,r*.976,depth-.001,depth+.004,paper)
    disc(g,x,z,r*.862,depth+.003,depth+.006,disk)
    pale = index%3==0
    ink = disk if pale else paper
    if pale:
        disc(g,x,z,r*.793,depth+.005,depth+.008,paper)
    h,k = depth+.007 if pale else depth+.005,depth+.011
    def line(points):
        face(g,[(x+u*r,z+v*r) for u,v in points],h,k,ink)
    style = index%6
    if style in (0,4):
        line([(-.60,.17),(0,.55),(.6,.17),(.6,.108),(-.6,.108)])
        for i in (-1,0,1):
            u = i*.315
            line([(u-.067,-.31),(u+.067,-.31),(u+.067,.06),(u-.067,.06)])
        line([(-.48,-.39),(.48,-.39),(.48,-.48),(-.48,-.48)])
    elif style in (1,3):
        for angle in (0,tau/3,-tau/3):
            convex_leaf(g,x,z,.59*r,angle,h,k,ink)
    elif style==2:
        for sign in (-1,1):
            line([(sign*u,v) for u,v in ((.038,-.39),(.58,-.24),(.58,.26),(.31,.24),(.038,.1))])
        line([(-.26,.45),(0,.19),(.26,.45),(0,.57)])
    else:
        line([((.611 if j%2==0 else .256)*cos(pi*j/5+pi/2),
               (.611 if j%2==0 else .256)*sin(pi*j/5+pi/2)) for j in range(10)])
    for j in range(3):
        disc(g,x+(j-1)*.12*r,z-.644*r,r*.032,h,k,ink,6)

def tree_panel(put):
    """The crown is a relief sitting on an open book, not a flat roundel."""
    dark = finish('铸褐',(.094,.039,.017),.38,.53)
    bronze = finish('书页',(.248,.125,.067),.42,.47)
    rim = finish('勋章侧边',(.235,.173,.129),.32,.52)
    paper = finish('搪瓷',(.961,.917,.803),.38,.06)
    green = finish('叶绿',(.014,.188,.113),.44,.23)
    jade = finish('孔雀青',(.015,.099,.071),.51,.19)
    glaze = [finish('釉彩'+str(j),col,.39,.093) for j,col in enumerate([
        (.065,.204,.35),(.531,.065,.06),(.059,.082,.124),(.031,.228,.245),
        (.662,.168,.102),(.127,.355,.519),(.195,.088,.085),(.07,.232,.378)])]
    # Coordinates are relative to the first step and the adjacent narrow light.
    g = Shape()
    masonry(g,9.092,15.392,1.056,4.785,.018)
    masonry(g,4.125,9.092,1.056,4.449,.018)
    for a,b,h in ((3.204,5.147,8.057),(5.869,7.611,8.057),(7.611,8.329,4.797),
                  (8.329,9.092,8.057),(9.092,9.976,8.057),
                  (9.976,10.695,5.424),(10.695,12.443,8.057),(12.443,13.23,6.413),
                  (13.23,15.392,8.057)):
        masonry(g,a,b,4.449 if a<9.092 else 4.785,h,.018)
    masonry(g,3.204,4.125,3.445,4.449,.018)
    g.box(12.242,-.022,.974,6.30,.053,.175,finish('墙脚',(.315,.247,.183),.82))
    put('徽墙','窄砖与灰石勒脚',g)
    g = Shape()
    for sign in (-1,1):
        for i in range(6):
            left = 10.97
            bottom = 1.14+i*.079
            w = 1.31-i*.018
            band(g,[(left,bottom),(left+sign*.54,bottom+.206+i*.036),
                    (left+sign*w,bottom+.181+i*.041)],.042,.05,
                 .022+i*.001,.071+i*.001,bronze)
    face(g,[(10.81,1.64),(10.863,2.04),(10.912,2.625),(10.851,3.028),
            (10.928,3.033),(10.997,2.577),(11.008,2.096),(11.099,1.692)],
         .02,.082,dark)
    for sign in (-1,1):
        band(g,[(10.954,2.205-.136*sign),(10.96+.226*sign,2.435),
                (10.976+.217*sign,2.766-.048*sign)],.103,.048,.048,.079,dark)
    put('徽墙','翻书与分叉树干',g)
    # Staggered, irregular rows echo the view past the rail. Left edge is partly occluded.
    points = []
    rows = [
        (263,[44,60,78,96,113,132,149,165,181]),
        (284,[17,35,53,70,88,106,123,141,157,173,187]),
        (305,[7,24,42,60,80,101,123,141,158,177,196]),
        (326,[-1,17,35,55,75,95,117,137,158,177,193,209]),
        (348,[-3,16,37,57,76,96,115,134,155,175,194,211]),
        (369,[-3,16,35,54,73,94,114,134,154,174,194,211]),
        (390,[1,21,40,59,79,99,135,155,175,194,210]),
        (412,[8,27,46,67,88,151,172,191,208]),
        (434,[22,42,63,84,104,153,174,193])]
    for row,(y,xs) in enumerate(rows):
        for j,x in enumerate(xs):
            z = 1.057+(542-y-.00168*(x-105)**2)*.01202
            points.append((10.941+(x-118)*.01314,z))
    g = Shape()
    rng = Random(187)
    for i,(x,z) in enumerate(points):
        step = min(sqrt((x-a)**2+(z-b)**2) for j,(a,b) in enumerate(points) if i!=j)
        r = step*rng.uniform(.373,.476)
        badge(g,x,z,r,i,glaze[rng.randrange(len(glaze))],paper,rim)
    ob = put('徽墙','彩釉校徽树冠',g,'圆章按照片错列近似。颜色及图案用于表达形制，名单和总数待补全景。')
    ob['示意圆章数'] = len(points)
    g = Shape()
    seal(g,12.632,4.132,.198,.022,green,paper)
    for i,ch in enumerate('优秀生源基地'):
        letter(g,ch,12.632,3.708-i*.257,.218,.023,.064,dark)
    put('徽墙','三叶章与优秀生源基地',g)
    g = Shape()
    face(g,[(12.539,1.063),(12.693,1.202),(12.836,1.209),(12.99,1.334),
            (13.181,1.26),(13.214,1.063)],.024,.088,jade)
    for j,(dx,dz,bow) in enumerate([(-.355,1.07,.21),(-.222,.733,.014),(-.369,.405,.098),
                                    (-.084,.989,.057),(.09,.814,.031),(.176,.67,-.08),
                                    (.191,.455,.014),(.041,.722,-.079),(-.256,.57,-.14)]):
        x = 12.828+j*.01
        band(g,[(x,1.205),(x+bow,1.253+dz*.964),(x+dx,1.21+dz)],
             .052,.009,.036,.076+j*.002,jade if j%3==0 else green,14)
    for j in range(4):
        convex_leaf(g,12.729,1.944,.118,j*pi*.5+.2,.061,.099,green)
    put('徽墙','岩脚与兰草',g)


def awning(put,materials):
    """Short scalloped canopy over the two existing lights at the return."""
    hoop = finish('雨棚钢灰',(.099,.092,.118),.4,.54)
    cloth = finish('绛红帆布',(.506,.029,.039),.71)
    piping = finish('折边',(.34,.014,.027),.66)
    g = Shape()
    def curve(t):
        return -1.172*sin(t),3.109+.413*cos(t)
    width = 1.949
    # The low angle shows two separate rectangular fanlights above the hood.
    dark,glass,frame = list(materials)[:3]
    for x in (-.486,.486):
        g.box(x,-.047,3.861,.657,.119,.471,dark)
        g.box(x,-.114,3.861,.595,.026,.413,glass)
        for k in (-1,1):
            g.box(x+k*.303,-.144,3.861,.047,.059,.443,frame)
            g.box(x,-.144,3.861+k*.198,.563,.059,.047,frame)
    for j in range(12):
        y,z = curve(pi*j/24)
        v,h = curve(pi*(j+1)/24)
        g.shell([(-width/2,y,z),(-width/2,v,h),(-width/2,v,h-.018),(-width/2,y,z-.018)],
                [(width/2,y,z),(width/2,v,h),(width/2,v,h-.018),(width/2,y,z-.018)],cloth)
        for x in (-width*.49,0,width*.49):
            g.rod((x,y,z-.029),(x,v,h-.029),.013,hoop,8)
    for i in range(10):
        x = width*(i/10-.5)
        contour = [(x,3.125),(x+width*.1,3.125)]
        contour += [(x+width*.05*(1+cos(pi*k/10)),3.021-.068*sin(pi*k/10)) for k in range(11)]
        face(g,contour,1.164,1.181,cloth if i%2 else piping)
    for s in (-1,1):
        x = s*width*.472
        g.rod((x,-1.115,.884),(x,-1.115,3.161),.037,hoop,16)
        g.box(x,-1.115,.904,.139,.137,.041,hoop)
        for z in (.96,2.781,3.031):
            g.rod((x,-1.115,z),(x,-1.115,z+.032),.043,frame,14)
        g.rod((x,0,2.776),(x,-1.149,3.062),.018,hoop)
        g.rod((x,-.001,2.805),(x,-.001,3.525),.019,hoop)
        g.rod((x,-.007,3.45),(x,-.96,3.062),.012,hoop)
    g.rod((-width/2,-1.144,3.083),(width/2,-1.144,3.083),.019,hoop)
    put('台口','双窗红棚与波形垂边',g,'双窗上方两扇小窗分开。红棚两脚落地，曲率和支撑间距按照片估计。')
