# SPDX-License-Identifier: GPL-3.0-or-later
"""Measured continuation of the timber walk and the hill by Zhengxing Pavilion.

Scene 31 only. The V07 return view of the hall ties the entrance post pairs to
V53. V08–10 add the ends of the lattice bays. V06 follows the steps on the hill
and circles the pavilion. Local axes s, d and z are those of gallery_pergola.
The unfilmed parts of the soil, the final returns and the planting are estimates.
"""
from math import atan2, ceil, cos, floor, hypot, pi, sin, sqrt, tau
from random import Random

from mathutils import Matrix, Vector

import gallery_pergola as pg
import gallery_underwood as grove
import gallery_joinery as timber
from gallery_fittings import TAG, finish
from kit import Shape, d, scene
from survey_parts import ball, beam, grain, require, section, tree


NOTE = ('V06 环亭、V07 回望和 V08–10 木格近景。按 V53 旧木廊末柱接榫，'
        '保留旧校道，坡面、草木和两端远接位置依据局部高差估计。展板正文做匿名排版。')
NAME = '林间木廊与正行亭'
POSTS = '木廊折段双柱与通柱'
BEAMS = '转角顺梁与横枨'
EAVES = '木廊弧形挑头与天槽'
SCREENS = '木格屏与交叉条'
TABLETS = '清廉故事金属牌'
FONTS = '展板题头与分栏'
SEATS = '格屏下四条凳'
LAMPS = '廊口灯和明管'
MOUND = '正行亭草坡'
FLOOR = '木廊错缝弯道'
STEPS = '环亭石路与台阶'
FIELD = '林间踏石与点石'
SEDGE = '弯道麦冬与草带'
SHRUB = '亭前灌丛与叶片'
OLD = '林下休憩处'
RETIRED = (('木格花架',568),('长椅',112),(OLD,176),('长椅.005',112),('长椅.006',112))+grove.FORMER
WINTER = '亭下白干与疏枝'
UNDER = '亭径沿阶草'

# Each row runs from the negative to the positive s side of the ascending
# d walk. The first pair is already present. The outer pair carries grilles.
ALONG = (pg.ROWS[-1],
         ((-1.481,19.344),(.839,18.936)),
         ((-1.314,21.604),(1.057,21.051)),
         ((-.819,23.688),(1.565,22.945)),
         ((.287,26.352),(2.547,25.495)),
         ((1.316,28.932),(3.631,28.019)),
         ((2.521,31.489),(4.721,30.375)))
# Across the T, the first point of each pair is on the pavilion side.
# The electrical drop at (12.7, 32.5) belongs to the screen over the bench.
ACROSS = (((-2.287,36.499),(-1.311,38.923)),
          ((1.044,35.334),(1.972,37.729)),
          ((3.65,34.120),(4.536,36.852)),
          ((7.932,32.896),(7.734,35.590)),
          ((10.073,32.157),(10.178,34.578)),
          ((12.745,31.945),(12.471,34.483)),
          ((15.788,32.267),(15.021,34.546)),
          ((18.296,33.494),(17.197,35.688)),
          ((21.579,35.339),(20.472,37.529)),
          ((24.118,36.568),(23.05,38.704)),
          ((25.735,37.385),(24.666,39.515)))
# Points ordered along the arc. Every double row is tied at two heights.
MATES = ((0,0),(0,1),(0,3),(0,4),(1,1),(1,2),(1,3),(1,4),
         (1,5),(1,6),(1,8),(1,9))
# library, row, side, side carrying a bench, plaque faces the walk
GRIDS = ((0,0,0,True,True),(0,0,1,False,True),
         (0,3,0,False,True),(0,3,1,True,True),
         (1,1,0,False,True),(1,1,1,True,True),
         (1,5,0,True,True),(1,5,1,False,True),
         (1,8,0,False,True),(1,8,1,True,True))
# Coordinates are at the centre of the painted timber, not the roof edge.
CROSS = (6.053,34.899)
HILL = (13.180,15.985)
RADIUS = 3.310
PLAZA = 1.947
INNER = 2.068
SIDE_GATE = (-126.45,102.25)


def addxy(a,b,t=1.):
    return a[0]+b[0]*t,a[1]+b[1]*t


def mix(a,b,t):
    return tuple(u+t*(v-u) for u,v in zip(a,b))


def xylen(a,b):
    return hypot(b[0]-a[0],b[1]-a[1])


def axis(p,q):
    h = xylen(p,q)
    return (q[0]-p[0])/h,(q[1]-p[1])/h


def left(v):
    return -v[1],v[0]


def dot(a,b):
    return a[0]*b[0]+a[1]*b[1]


def norm(p):
    return hypot(p[0],p[1])


def minus(p,q):
    return p[0]-q[0],p[1]-q[1]


def plan(s,d):
    return tuple(pg.basis() @ Vector((s,d,0.)))[:2]


def point(x,y):
    return tuple(pg.basis().inverted() @ Vector((x,y,0.)))[:2]


def site(p):
    return tuple(pg.basis() @ Vector(p))


def taper(x,a,b):
    return pg.smooth((x-a)/(b-a))


def timber_side(i,j,k):
    row = (ALONG,ACROSS)[i][j]
    direction = axis(row[1-k],row[k])
    return addxy(row[k],direction,.609)


def curve_knots():
    along = [(pg.centre(pg.PAVERS),pg.PAVERS)]
    along += [mix(a,b,.5) for a,b in ALONG[1:]]
    along += [(4.954,32.956),(5.856,34.077)]
    across = [mix(a,b,.5) for a,b in ACROSS]
    across.insert(3,CROSS)
    return along,across


def wood_materials():
    def tone(key,values):
        return timber.paints('折廊'+key,values)
    return (tone('柱',((.178,.083,.051),(.134,.057,.038),(.198,.101,.071),(.114,.051,.041))),
            tone('眉',((.104,.042,.031),(.155,.081,.062),(.138,.063,.043))),
            tone('瓦片',((.174,.089,.066),(.186,.106,.081),(.119,.066,.052),
                       (.151,.071,.051),(.114,.054,.038))),
            tone('磨白',((.217,.144,.109),(.185,.121,.092),(.181,.107,.077))),
            tone('断面',((.049,.023,.019),(.081,.042,.025))))


def eight(g,p,direction,r,z,h,mat):
    t = left(direction)
    k = r-.006
    outline = [addxy(addxy(p,direction,a),t,b) for a,b in
               ((-k,-r),(k,-r),(r,-k),(r,k),(k,r),(-k,r),(-r,k),(-r,-k))]
    section(g,outline,z,h,mat)


def plate(g,a,b,wood,pale,edge):
    # Each cut is shaped on both real lines of the tapered board. Common
    # end points would leave intersecting soffits on the inside of a turn.
    z = pg.BOARD+.0021
    def profile(line):
        p,q = line
        v = axis(p,q)
        run = xylen(p,q)
        tip = [(.338*(1.-cos(j*pi/16)),.136*(1.-sin(j*pi/16))) for j in range(9)]
        xy = tip+[(run-k,h) for k,h in reversed(tip)]+[(run,.154),(0.,.154)]
        return [(*addxy(p,v,k),z+h) for k,h in xy]
    if dot(minus(a[0],b[0]),left(axis(*a)))<0:
        a,b = b,a
    u,v = profile(a),profile(b)
    n = len(u)
    # Ease both long arrises. The thinner, inward line follows the
    # changing board width at the T instead of widening the next gap.
    rings = []
    for t in (.0,.029,.971,1.):
        w = []
        for i,(p,q) in enumerate(zip(u,v)):
            x,y,z = (a+t*(b-a) for a,b in zip(p,q))
            if t in (.0,1.):
                z += .008 if i<18 else -.004
            w.append((x,y,z))
        rings.extend(w)
    faces = []
    for j in range(3):
        for i in range(n):
            a,b = j*n+i,j*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    faces.extend((tuple(reversed(range(n))),tuple(range(3*n,4*n))))
    first = len(g.faces)
    g.solid(rings,faces,wood)
    for mat in (pale,edge):
        if mat not in g.mats:
            g.mats.append(mat)
    for j in range(3):
        for k in range(n):
            if k!=18:
                m = pale if k==8 and j==1 else edge
                g.indices[first+j*n+k] = g.mats.index(m)


def lerp_row(a,b,t):
    return mix(a[0],b[0],t),mix(a[1],b[1],t)


def crown(row):
    c = mix(*row,.5)
    v = axis(*row)
    extent = max(2.026,xylen(*row)*.5+.679)
    return addxy(c,v,-extent),addxy(c,v,extent)


def arches(add,mats):
    g,frame,cover = Shape(),Shape(),Shape()
    vertical,ties,boards,pale,edge = mats
    iron = finish('柱脚旧铜钉',(.095,.077,.055),.54,.37)
    count = doubles = panels = 0
    junction = (mix(ACROSS[2][0],ACROSS[3][0],.235),
                mix(ACROSS[2][0],ACROSS[3][0],.80))
    for i,run in enumerate((ALONG,ACROSS)):
        for j,pair in enumerate(run):
            for k,p in enumerate(pair):
                direction = axis(*pair)
                pts = [p]
                if (i,j) in MATES:
                    q = timber_side(i,j,k)
                    pts.append(q)
                    doubles += 1
                    for z in (1.412,3.158):
                        beam(frame,(*p,z),(*q,z),.102,.134,ties[(j+k)%3])
                    for a in (p,q):
                        for sign in (-1,1):
                            h = left(direction)
                            u = addxy(a,h,.095*sign)
                            v = addxy(a,h,.103*sign)
                            for z in (1.412,3.158):
                                g.rod((*u,z),(*v,z),.0124,iron,8)
                for a in pts:
                    if i==0 and j==0 and a==p:
                        continue
                    count += 1
                    eight(g,a,direction,.097,-.126,pg.BEAR,vertical[(3*j+k+count)%4])
        for k in (0,1):
            row = [p[k] for p in run]
            if i==0:
                row.append(junction[k])
            for j,(u,v) in enumerate(zip(row,row[1:])):
                t = axis(u,v)
                # On the existing pair the old profiled projecting end
                # remains visible beside the narrower painted splice.
                start = .317 if i==j==0 else -.264 if not j else -.018
                last = .333 if i==1 and j==len(row)-2 else .012
                a = addxy(u,t,start)
                b = addxy(v,t,last)
                dz = .0011*((j+2*k)%4+1)
                pg.dressed(frame,a,b,pg.BEAR-dz,.148,pg.BOARD-pg.BEAR+.0022+dz,
                           ties[(j+k)%3],.204 if start<-.12 else .0,
                           .217 if last>.12 else .0)
                if i==j==0:
                    beam(frame,(*u,3.512),(*addxy(u,t,.506),3.512),.139,.116,ties[k])
                # The secondary beam stops either side of the T opening.
                if i==1 and k==0 and j==2:
                    continue
                if (i,j) in MATES and (i,j+1) in MATES:
                    # The outer runner also bridges the unscreened bays.
                    # A single lower rail joins the outer pair at this side.
                    a,b = (timber_side(i,j+step,k) for step in (0,1))
                    t = axis(a,b)
                    start = -.117 if (i,j-1) not in MATES or (i,k,j)==(1,0,3) else -.019
                    end = .117 if (i,j+2) not in MATES or (i,k,j)==(1,0,1) else .019
                    pg.dressed(frame,addxy(a,t,start),addxy(b,t,end),pg.BEAR-dz,
                               .124,pg.BOARD-pg.BEAR+.0022+dz,ties[(k+j)%3])
                    beam(frame,(*a,3.159),(*b,3.159),.094,.114,ties[(k+j+1)%3])
                else:
                    beam(frame,(*u,3.202+dz),(*v,3.202+dz),.101,.129,ties[(j+k+1)%3])
        caps = [crown(row) for row in run]
        if i==0:
            mid = pg.centre(17.)
            caps[0] = ((mid-2.026,16.982),(mid+2.026,16.982))
            e,f = crown(ACROSS[2])[0],crown(ACROSS[3])[0]
            caps.append((addxy(e,(0.,-.053)),addxy(f,(0.,-.053))))
        else:
            t = axis(mix(*run[0],.5),mix(*run[1],.5))
            caps[0] = tuple(addxy(p,t,-.22) for p in caps[0])
            t = axis(mix(*run[-2],.5),mix(*run[-1],.5))
            caps[-1] = tuple(addxy(p,t,.235) for p in caps[-1])
        for j,(u,v) in enumerate(zip(caps,caps[1:])):
            length = (xylen(u[0],v[0])+xylen(u[1],v[1]))*.5
            n = max(2,round(length/.412))
            gap = .497 if i==1 and j==2 else .109
            for t in range(n):
                a = lerp_row(u,v,(t+gap*.5)/n)
                b = lerp_row(u,v,(t+1.-gap*.5)/n)
                q = panels
                plate(cover,a,b,boards[(2*q+q//3)%5],pale[q%3],edge[q%2])
                panels += 1
    ob = add(POSTS,g)
    ob['续柱数'],ob['双柱组'] = count,doubles
    add(BEAMS,frame)
    add(EAVES,cover)['续横片数'] = panels


def frame_line(i,j,k):
    a,b = (timber_side(i,j+h,k) for h in (0,1))
    c = mix(a,b,.5)
    walk = mix((ALONG,ACROSS)[i][j][1-k],(ALONG,ACROSS)[i][j+1][1-k],.5)
    normal = left(axis(a,b))
    if dot(minus(walk,c),normal)<0.:
        normal = (-normal[0],-normal[1])
    right = left(normal)
    return c,right,normal,xylen(a,b)


def signboard(board,text,c,n,e,width,h,rng):
    from gallery_paneltype import letters
    alloy = finish('清廉牌素钛',(.521,.478,.422),.482,.462)
    rim = finish('清廉牌收边',(.145,.134,.123),.517,.466)
    ink = finish('清廉牌深墨',(.039,.029,.036),.692)
    body = [finish('清廉牌版心'+str(i),rgb,.723) for i,rgb in enumerate((
        (.146,.128,.12),(.097,.091,.095),(.214,.184,.164)))]
    scale = min(.534,width/2.775)
    y0 = h-.5*scale
    w = 2.775*scale
    def q(a,b,t):
        return *addxy(addxy(c,e,(a-.5)*w),n,t),y0+b*scale
    def corners(margin):
        r = .043
        out = []
        for j,(a,b) in enumerate(((1,1),(0,1),(0,0),(1,0))):
            for k in range(5):
                u = .5*pi*(j+k*.25)
                out.append((a+((1.-2.*a)*(r+margin)+r*cos(u))/2.775,
                            b+(1.-2.*b)*(r+margin)+r*sin(u)))
        return out
    ring = corners(0.)
    board.shell([q(a,b,.052) for a,b in ring],[q(a,b,.062) for a,b in ring],alloy)
    for a in (.119,.881):
        for b in (.102,.898):
            board.rod(q(a,b,.006),q(a,b,.052),.011,rim,9)
    ring = corners(.025)
    for (a,b),(u,v) in zip(ring,ring[1:]+ring[:1]):
        beam(board,q(a,b,.0623),q(u,v,.0623),.00095,.0027,rim,(*n,0.))
    for offset,row in ((.948,'杭州二中校友'),(.89,'清廉故事')):
        for j,key in enumerate(row):
            letters(text,key,q(offset,.861-.13*j,.0618),n,scale*.111,.0011,ink)
    board.rod(q(.819,.835,.0616),q(.819,.835,.063),.062*scale,ink,20)
    for (a,b),(x,y) in zip(((.814,.875),(.791,.849),(.832,.849),(.796,.808),(.804,.818)),
                           ((.821,.862),(.832,.849),(.796,.808),(.804,.818),(.837,.8))):
        beam(board,q(a,b,.0634),q(x,y,.0634),.0011,.0031,alloy,(*n,0.))
    # The outlines flare out from a common stem behind the two title columns.
    def sweep(p,q1,q2,q3):
        def calc(f):
            return mix(mix(mix(p,q1,f),mix(q1,q2,f),f),
                       mix(mix(q1,q2,f),mix(q2,q3,f),f),f)
        for k in range(15):
            a,b = calc(k/15),calc((k+1)/15)
            beam(board,q(*a,.06207),q(*b,.06207),.00041,.0018,body[2],(*n,0.))
    sweep((.804,.028),(.816,.317),(.751,.134),(.691,.339))
    sweep((.846,.028),(.794,.24),(.914,.093),(.981,.264))
    sweep((.694,.473),(.737,1.18),(.878,1.082),(.889,.692))
    # Abstract printed runs retain the rhythm of the columns at walking scale.
    # There is no readable name, individual portrait or code on the model.
    cols = rng.randrange(19,25)
    for i in range(cols+3):
        a = .816-i*.031 if i<3 else .677-(i-3)*.628/cols
        b = .553 if i==0 else .875 if i<3 else .909
        end = .199 if i<3 else rng.uniform(.101,.263)
        while b>end+.035:
            y = max(end,b-rng.uniform(.024,.108))
            span = rng.uniform(.005,.009) if i>=3 else rng.uniform(.010,.016)
            beam(text,q(a,b,.06242),q(a,y,.06242),.001,span,ink if i<3 else rng.choice(body),
                 (*n,0.))
            b = y-rng.uniform(.006,.026)


def slatted_bench(g,c,n,e,length,z,mats):
    foot = pg.mineral('石凳脚',(.278,.247,.196),155.)
    iron = finish('凳面乌铁钉',(.063,.052,.045),.451,.57)
    h = z+.442
    run = min(1.991,length-.409)
    def point(a,b,h):
        return *addxy(addxy(c,e,a),n,b),h
    for sign in (-1,1):
        end = sign*(run/2.-.025)
        for a,b,y in ((end-.016*sign,end+.075*sign,h+.022),
                      (end-.082*sign,end-.016*sign,h-.065)):
            centre = (z-.121+y)*.5
            beam(g,point(a,.349,centre),point(b,.349,centre),.451,y-z+.121,foot)
        for j in range(4):
            p = point(end-.076*sign,.181+.111*j,h)
            g.rod((*p[:2],h-.003),(*p[:2],h+.0023),.0056,iron,7)
    for j in range(4):
        shift = .183+.111*j
        # One eased plank, including its darker lower arris. Two overlapping
        # square strips would leave coincident ends on both stone cheeks.
        def ring(x):
            return [point(x,shift+y,h+z) for y,z in (
                (-.039,-.072),(.039,-.072),(.044,-.067),(.044,-.006),
                (.038,.0),(-.038,.0),(-.044,-.006),(-.044,-.067))]
        k = len(g.faces)
        g.shell(ring(run*.5-.039),ring(-run*.5+.039),mats[3][j%3])
        dark = mats[2][j%5]
        if dark not in g.mats:
            g.mats.append(dark)
        for i in (1,7):
            g.indices[k+i] = g.mats.index(dark)


def grilles(add,mats):
    slats,boards,writing,bench = Shape(),Shape(),Shape(),Shape()
    rng = Random(71218)
    count = seats = 0
    low,high = 1.547,2.714
    for idx,(i,j,k,has_bench,has_plaque) in enumerate(GRIDS):
        c,e,n,length = frame_line(i,j,k)
        w = length*.5-.086
        def cut(x,z,h):
            return *addxy(addxy(c,e,x),n,h),z
        for z in (low,high):
            beam(slats,cut(-w,z,0.),cut(w,z,0.),.081,.051,mats[1][(idx+k)%3])
        for side in (-1,1):
            # Two physical layers, bevel-to-bevel. Crop each diagonal to the
            # timber frame, including the short end pieces in the top corners.
            angle = 1.012*side
            pitch = .284
            for t in range(-15,16):
                shift = t*pitch+(low+high)/2.
                a,b = sorted(((low-shift)/angle,(high-shift)/angle))
                a,b = max(a,-w),min(b,w)
                if b-a<.047:
                    continue
                mat = mats[2][(idx+t+side)%5]
                beam(slats,cut(a,shift+a*angle,.0138*side),cut(b,shift+b*angle,.0138*side),
                     .0272,.042,mat,(*n,.0))
                count += 1
        if has_plaque:
            signboard(boards,writing,c,n,e,2*w-.132,2.131,rng)
        if has_bench:
            slatted_bench(bench,c,n,e,length,walklevel(*c),mats)
            seats += 1
    ob = add(SCREENS,slats)
    ob['透空格屏'],ob['斜格数量'] = len(GRIDS),count
    add(TABLETS,boards)['展板'] = len(GRIDS)
    add(FONTS,writing)['题头字数'] = 10*len(GRIDS)
    add(SEATS,bench)['木凳'] = seats


def centre_row(c,axis,width):
    return addxy(c,axis,-width),addxy(c,axis,width)


def cross_level(x):
    if x<1.5:
        return .272+.273*taper(x,-4.6565,1.50)
    if x>20.:
        return .462-.181*taper(x,20.,25.2)
    return .545-.083*taper(x,1.5,20.)


def walklevel(s,d):
    if d>31.745:
        return cross_level(s)
    return pg.grade(pg.PAVERS)+.015*taper(d,pg.PAVERS,32.)


def portal(x):
    u,v = SIDE_GATE
    return point(x,v+.132*(x-u))


def circle_point(a,r):
    return addxy(HILL,(cos(a),sin(a)),r)


def cross_rows():
    along,across = curve_knots()
    toward = axis(across[2],across[4])
    across[2] = addxy(CROSS,toward,-1.932)
    across[4] = addxy(CROSS,toward,1.881)
    other = axis(across[5],across[6])
    side = mix(across[5],across[6],.5)
    along[-1] = addxy(CROSS,left(toward),-.813)
    # The exit faces the long bench on the lawn in V11.
    tip = -4.6565,37.6361
    across[:0] = [tip,(-3.734,37.6015),(-2.7722,37.5733)]
    # Below the last visible bay take the shortest smooth return to
    # the retained stone path at y=59.40. The concealed bend is estimated.
    across.extend(((26.034,39.281),(26.287,40.556),(26.346,42.064),
                   (26.295,43.389),(26.625,44.351),(27.297,45.373)))
    centre0 = [(x,y,walklevel(x,y)) for x,y in along]
    centre0[-1] = (*along[-1],cross_level(CROSS[0]))
    centre1 = [(x,y,cross_level(x)) for x,y in across]
    centre1[0] = (*tip,cross_level(tip[0]))
    for i,h in enumerate((.268,.254,.241,.231,.219,.201)):
        centre1[i-6] = (*across[i-6],h)
    return centre0,centre1,toward,side,other


# A fourth number gives the level just before a riser. Points 1–3 at the
# forecourt stay inside the opening in the existing turf. The two landings
# at the far end connect to the T through the gap beside the wired post.
def stairs():
    entry = portal(SIDE_GATE[0])
    lo = circle_point(-1.339,RADIUS+.003)
    hi = circle_point(1.746,RADIUS+.003)
    _,_,_,side,v = cross_rows()
    join = addxy(side,left(v),-.812)
    a = [(*entry,.303),(14.647,-2.122,.326),(14.716,-1.339,.382),
         (14.948,-.545,.404),(15.019,.653,.431),(14.564,1.873,.453),
         (14.019,3.009,.551),(13.901,3.688,.712,.571),
         (13.932,4.915,.763),(14.057,5.382,.932,.784),
         (14.194,5.846,1.076,.947),(14.462,6.835,1.137),
         (14.551,8.101,1.195),(14.478,9.214,1.352,1.238),
         (14.349,9.776,1.492,1.383),(14.232,10.195,1.633,1.505),
         (14.145,10.617,1.751,1.649),(14.046,11.782,1.768),
         (*lo,1.790)]
    b = [(*hi,1.806),(12.576,19.782,1.687,1.792),
         (12.619,20.229,1.583,1.671),(12.664,20.649,1.509,1.569),
         (12.877,21.126,1.496),(13.994,22.508,1.465),
         (14.644,24.004,1.323,1.441),(14.773,24.426,1.181,1.298),
         (14.895,24.862,1.062,1.166),(14.872,25.979,1.025),
         (14.697,26.816,.990),(13.846,28.094,.978),
         (12.715,29.424,.962),(12.035,30.285,.833,.941),
         (11.733,30.836,.693,.818),(11.505,31.191,.560,.675),
         (*join,cross_level(side[0]))]
    return a,b


def ribbons():
    main,arm,t,side,v = cross_rows()
    front,back = stairs()
    lanes = []
    for j,run in enumerate((main,arm,front,back)):
        width = (.814,.812,.787,.80)[j]
        lines = []
        for k,q in enumerate(run):
            a,b = run[max(k-1,0)],run[min(k+1,len(run)-1)]
            vec = left(axis(a,b))
            if j==0 and k==0:
                vec = -1.,.0
            if j==0 and k==len(run)-1:
                vec = -t[0],-t[1]
            if j==1 and k==0:
                vec = axis((0.,0.),(-.0346,.9225))
            if j==1 and k==len(run)-1:
                vec = axis((0.,0.),(-.8126,.2993))
            if j==1 and k in (5,6,7):
                vec = left(t)
            if j==1 and k in (8,9):
                vec = left(v)
            if j==3 and k==len(run)-1:
                vec = -v[0],-v[1]
            extent = width
            if j==1 and k>=len(run)-3:
                extent = (1.036,1.359,1.775)[k-len(run)]
            x,y = centre_row(q,vec,extent)
            if j==2 and k==0:
                x,y = portal(SIDE_GATE[0]-.684),portal(SIDE_GATE[0]+.684)
            if (j==2 and k==len(run)-1) or (j==3 and k==0):
                a = -1.339 if j==2 else 1.746
                vec = (sin(a),-cos(a)) if j==2 else (-sin(a),cos(a))
                # The curved end cuts themselves are generated on the last
                # stone, not by letting the whole rectangular bed overlap.
                x,y = centre_row(q,vec,width)
            lines.append((x,y))
        pieces = []
        for k,(p,q) in enumerate(zip(run,run[1:])):
            length = xylen(p,q)
            cells = max(1,round(length/(.514 if j<2 else .481)))
            for i in range(cells):
                u,w = i/cells,(i+1)/cells
                row = lerp_row(lines[k],lines[k+1],u)
                nxt = lerp_row(lines[k],lines[k+1],w)
                lo,hi = p[2],q[-1]
                zi,zo = lo+u*(hi-lo),lo+w*(hi-lo)
                cut = (-1 if j==2 and k==len(run)-2 and i==cells-1 else
                       1 if j==3 and i==k==0 else
                       2 if j==1 and i==k==0 else
                       -2 if j==1 and k==len(run)-2 and i==cells-1 else 0)
                pieces.append((row,nxt,zi,zo,cut))
        lanes.append(pieces)
    return lanes


def stone_strip(g,course,mat,slot,rng,special=False,gate=False):
    a,b,h0,h1,cut = course
    # Carry the bedding through the local fall across both edges.
    # Keep the surveyed walking surface and open joints unchanged.
    step = .371 if special or cut else .228
    if gate:
        # Two downhill corners meet the dropped forecourt, across the seam.
        step = .454
    length = .5*(xylen(a[0],b[0])+xylen(a[1],b[1]))
    def arc(p,pair,bed):
        v = minus(p,HILL)
        unit = axis(HILL,mix(*pair,.5))
        r = RADIUS+(-.024 if bed else .004)
        h = sqrt(r*r-dot(v,left(unit))**2)
        return addxy(p,unit,h-dot(v,unit))
    def point(t,w,bed=False):
        p,q = mix(*a,t),mix(*b,t)
        if cut==1:
            p = arc(p,a,bed)
        if cut==-1:
            q = arc(q,b,bed)
        if bed and cut==2:
            p = addxy(p,(.28572,.95831),.017)
        if bed and cut==-2:
            q = addxy(q,(.96050,-.27829),.016)
        return mix(p,q,w)
    # The continuous lower bed shows in the open seams. The last stone on
    # each stair follows the pavilion perimeter with ten short chords.
    def z(w):
        return h0+(h1-h0)*w
    def skin(face,material):
        count = len(face)
        vs = [(*point(t,w,True),z(w)-step) for t,w in face]
        vs.extend((*point(t,w,True),z(w)-.021) for t,w in face)
        fs = [tuple(reversed(range(count)))]
        m = count//2
        for k in range(m-1):
            l = count-1-k
            fs.append((l+count,k+count,k+count+1,l+count-1))
        for k in range(count):
            j = (k+1)%count
            fs.append((k,j,j+count,k+count))
        g.solid(vs,fs,material)
    parts = 12 if abs(cut)==1 else 1
    vals = [k/parts for k in range(parts+1)]
    skin([(t,1.) for t in vals]+[(t,0.) for t in vals[::-1]],slot)
    ratio = rng.choice((.0,.0,.0,.264,.341,.389,.578,.618,.772))
    runs = [(.003,.997)] if not ratio else [(.003,ratio-.009),(ratio+.009,.997)]
    for lo,hi in runs:
        start = (.003 if special else .015)/length
        finish = 1.-start
        shape = ((.018,.0),(.314,.003),(.713,.0),(.982,.002),(1.,.055),
                 (.998,.465),(1.,.957),(.976,1.),(.676,.996),(.352,1.),
                 (.022,.997),(.003,.951),(.0,.351),(.002,.051))
        rings = []
        for width,inset,dh in ((0.,0.,-.054),(0.,0.,-.006),(.004,.011,0.)):
            for t,w in shape:
                u = lo+width+t*(hi-lo-2.*width)
                v = start+inset+w*(finish-start-2.*inset)
                rings.append((*point(u,v),z(v)+dh))
        n = len(shape)
        fs = [tuple(range(n)),tuple(reversed(range(2*n,3*n)))]
        for k in range(n):
            j = (k+1)%n
            fs.extend(((j,k,k+n,j+n),(j+n,k+n,k+n*2,j+n*2)))
        g.solid(rings,fs,rng.choice(mat))
    return len(runs)


def paving(add):
    from gallery_meadow import stone_palette
    shade,moss = stone_palette()
    rng = Random(68027)
    g,h = Shape(),Shape()
    counts = []
    for j,lane in enumerate(ribbons()):
        total = 0
        for i,row in enumerate(lane):
            change = ((i>0 and abs(lane[i-1][3]-row[2])>.039) or
                      (i<len(lane)-1 and abs(lane[i+1][2]-row[3])>.039))
            total += stone_strip(g if j<2 else h,row,shade,rng.choice(moss),rng,change,
                                 gate=(j==2 and i==0))
        counts.append(total)
    add(FLOOR,g)['石板'] = counts[:2]
    add(STEPS,h)['石板'] = counts[2:]


# A low mossy track with a row of round stones climbs across the grass.
# V06 at 17.1 s shows the stones at its side. They are not a second stair.
TRACE = ((1.190,13.567,.573),(2.518,13.443,.669),(3.477,13.274,.827),
         (4.329,13.113,.988),(5.073,13.162,1.115),(5.835,13.801,1.217),
         (6.647,14.672,1.379),(7.652,15.391,1.523),(8.429,15.821,1.62),
         (9.327,16.227,1.721),(10.048,16.673,1.799))
# Lower-quartile ground samples from the approach orbit, in centimetres.
# Rows are one metre apart from d=11 to 17, columns at s=1 through 10.
SHOULDER = ((61,65,72,81,91,108,124,145,167,173),
            (58,61,68,85,103,124,132,163,174,180),
            (57,63,73,94,110,128,137,168,181,185),
            (59,74,85,109,124,131,138,162,181,185),
            (64,91,99,113,132,135,142,164,178,184),
            (73,86,95,117,132,141,143,158,167,179),
            (79,91,104,114,132,138,150,164,169,178))


def shoulder(s,d):
    x = min(9.999,max(1.,s))-1.
    y = min(16.999,max(11.,d))-11.
    a,b = int(x),int(y)
    near,far = SHOULDER[b:b+2]
    def row(values):
        return values[a]+(x-a)*(values[a+1]-values[a])
    return .01*(row(near)+(y-b)*(row(far)-row(near)))


def survey():
    main,arm = cross_rows()[:2]
    up,down = stairs()
    out = []
    for j,line in enumerate((main,arm,up,down,TRACE)):
        for p,q in zip(line,line[1:]):
            x,y = minus(q,p)
            lo,hi = min(p[2],p[-1]),min(q[2],q[-1])
            out.append((p[0],p[1],x,y,1./(x*x+y*y),lo,hi-lo,j))
    return out


def closest(s,d,segments):
    dist,height,index = 1.e6,.0,0
    for x,y,u,v,inv,z,rise,j in segments:
        a,b = s-x,d-y
        t = (a*u+b*v)*inv
        if t<0.:
            t = .0
        elif t>1.:
            t = 1.
        dx,dy = a-u*t,b-v*t
        r = dx*dx+dy*dy
        if r<dist:
            dist,height,index = r,z+rise*t,j
    return sqrt(dist),height,index


def profile(s,d,segments):
    near,grade,idx = closest(s,d,segments)
    r = xylen((s,d),HILL)
    a = .5+.5*sin(.586*s+.329*d)
    hum = .038*sin(1.84*s-.77*d)+.034*sin(1.402*d+s*.521)
    hum += .020*sin(3.64*s+1.53*d)+.012*cos(5.421*d-2.162*s)
    # The grass below the old grass-and-stone path must obscure its earlier
    # turn to the former seat, but leave both adjoining paths undisturbed.
    bank = .412+.149*a+hum
    top = PLAZA-.074+hum*.65
    main = bank+(top-bank)*(1.-taper(r,2.744,10.059))
    # The natural shoulder on either side of the higher stair softens toward
    # the older turf. Let the mortar surface be continuous under all joints.
    width = .443 if idx==4 else .915
    target = grade-(.0 if idx==4 else .083 if idx<2 else .110)
    rise = (.164+hum)*taper(near,width,width+1.03)
    rise *= .41+.59*taper(r,3.48,6.9)
    if idx==4:
        rise += .012*sin(d*16.-s*2.7)
    main += (target+rise-main)*(1.-taper(near,width,width+(3.06 if idx>=2 else 2.26)))
    main += (min(main,PLAZA-.093)-main)*(1.-taper(r,3.322,3.71))
    # Fade below the known edge lines, in particular the neighbouring
    # classroom apron, the west sidewalk and the earlier pergola segment.
    east = 39.329222-.298151*(s-6.56928)
    west = 30.264+.152*(d-33.115)
    left = -2.98+.049*(d-20.)-.076*max(.0,d-26.)
    left -= 2.515*taper(d,32.4,37.99)
    right = 31.0
    west_blend = 1.425+3.49*taper(d,5.3,14.8)*(1.-taper(d,17.9,29.1))
    start = 3.918+12.824*taper(s,4.19,.094)
    start -= 4.972*taper(s,6.10,11.437)
    stop = 42.976+4.48*taper(s,16.,22.)
    body = taper(s,left,left+1.38)*taper(right-s,.0,1.293)
    body *= taper(d,start,start+1.706)*taper(stop-d,.0,1.127)
    # Continue the bank over the obsolete masked turn, including its east
    # leg. The corner below the blue line belongs to gallery_forecourt.
    body = max(body,taper(s,-2.962,-1.964)*(1.-taper(s,2.521,4.52))*
               taper(d,15.906,17.453)*(1.-taper(d,27.806,29.121)))
    if idx!=4:
        body = max(body,1.-taper(near,.862,1.612))
    edge = taper(west-s,.078,west_blend)
    approach = max(east-d,(s-6.56928)-.298151*(d-39.329222))
    if d>36.:
        edge *= taper(approach,.067,1.52)
    if d<1.64:
        edge *= taper(d,-2.099,.77)
    if d<17.93 and s<2.981:
        edge *= max(taper(d,15.623,17.334),taper(s,.926,2.981))
    if s>15. and d>40.:
        edge *= 1.-taper(d,44.312,46.76)*taper(s,15.,18.)
    edge += (1.-edge)*taper(d,32.3,37.7)*(1.-taper(near,.72,2.01))
    edge *= taper(west-s,.055,.358)*taper(approach,.055,.338)
    if 1.074<s<11.336 and 8.535<d<21.46:
        w = taper(s,1.074,2.12)*taper(d,8.535,11.15)
        w *= (1.-taper(d,17.1,21.46))*(1.-taper(s,10.1,11.336))
        body = max(body,w)
        edge = max(edge,w)
        base = shoulder(s,d)+.26*hum
        if idx==4:
            base += (target-base)*(1.-taper(near,.196,.823))
        main += (base-main)*w
    if s>20. and d>38.:
        # Match the tip to the retained road without covering its lip.
        f = taper(s,20.,23.58)*taper(d,38.,41.)
        north = 45.373-d-.368268*(s-27.297)
        edge = (1.-f)*edge+f*taper(north,-.555,1.781)
        main = min(main,.125+.266*taper(north,.55,2.86)+.335*(1.-f))
    z = -.119+(main+.119)*body*edge
    if -3.15<s<-.716 and 6.3<d<10.16:
        # The old stone walk just outside the first pergola fixes the
        # lateral limit of the grass below the lamp seen on the return.
        t = taper(s,-2.931,-2.329)*(1.-taper(s,-1.695,-.716))
        t *= 1.-taper(abs(d-8.25),.311,1.81)
        z = max(z,-.118+(.673+hum*.33)*t)
    return grove.bank(s,d,z,near,idx)


def terrain(add):
    from gallery_surface import Finish
    mat = Finish('正行亭草坡',(.136,.161,.072),.923)
    broad = mat.noise(1.327,4.,.669)
    patches = mat.noise(4.8,3.,.642)
    detail = mat.noise(165.,2.,.665)
    tint = mat.mix((.048,.079,.023,1.),(.213,.229,.071,1.),
                   mat.ramp(mat.add(broad,mat.mul(.37,patches)),.429,.941,.0,1.),'MIX')
    mask = mat.node('Attribute')
    mask.attribute_name = '登亭苔面'
    edge = mat.add(mask.outputs['Fac'],mat.mul(.52,patches))
    wet = mat.ramp(edge,.351,.887,.0,1.)
    soil = mat.mix((.101,.077,.039,1.),(.27,.215,.114,1.),
                   mat.ramp(patches,.272,.672,.0,1.),'MIX')
    worn = mat.ramp(mat.add(mask.outputs['Fac'],mat.mul(.36,broad)),.209,.058,.0,1.)
    moss = mat.mix((.065,.092,.021,1.),(.271,.257,.044,1.),
                   mat.ramp(mat.add(broad,mat.mul(.53,patches)),.519,1.03,.0,1.),'MIX')
    base = mat.mix(mat.mix(tint,soil,worn,'MIX'),moss,wet,'MIX')
    flecks = mat.noise(368.,2.7,.639)
    base = mat.mix(base,mat.ramp(detail,.268,.698,.27,1.633))
    mat.set('Base Color',mat.mix(grove.stipple(mat,base),mat.ramp(flecks,.32,.692,.573,1.351)))
    bias = mat.relief(patches,.045,.617)
    mat.relief(detail,.013,.78,bias)
    grass = mat.ready()
    segments = survey()
    path = [row for row in segments if row[-1]==4]
    n,m = 144,211
    dx,dy = 35.16/n,50.957/m
    vs,fs,weights = [],[],[]
    for j in range(m+1):
        d = -3.16+j*dy
        for i in range(n+1):
            s = grove.outer_edge(-5.96+i*dx,d)
            z = profile(s,d,segments)
            vs.append((s,d,z))
            value = .12
            if .96<s<11.163 and 7.249<d<18.34:
                # The exposed side of the slope and the old moss strip
                # blend continuously. Do not draw the soil by grid cell.
                dist = closest(s,d,path)[0]
                soil = hypot((s-4.916)/3.18,(d-11.384)/2.129)
                value -= .319*(1.-taper(soil,.648,1.156))
                amount = (1.-taper(dist,.263,.739))*taper(s,2.061,4.066)
                value += (.882-value)*amount
            weights.append(value)
            if not (i and j):
                continue
            k = len(vs)-1
            a,b,c,f = k-n-2,k-n-1,k,k-1
            fs.extend(((a,b,c),(a,c,f)) if (i+j)%2 else ((a,b,f),(b,c,f)))
    k = len(fs)
    boundary = (list(range(n))+[j*(n+1)+n for j in range(m)]+
                [m*(n+1)+n-i for i in range(n)]+[j*(n+1) for j in range(m,0,-1)])
    count = len(vs)
    for t,u in enumerate(boundary):
        vs.append((*vs[u][:2],-.299))
        a,b = (t-1)%len(boundary),t
        fs.append((boundary[a],count+a,count+b,u))
    # Triangulate the underside as a fan to avoid a long collinear n-gon.
    vs.append((10.,20.,-.299))
    fs.extend((len(vs)-1,count+t,count+(t-1)%len(boundary)) for t in range(len(boundary)))
    g = Shape()
    g.solid(vs,fs,grass,range(k))
    ob = add(MOUND,g)
    ob['坡面格'] = n*m
    att = ob.data.attributes.new('登亭苔面','FLOAT','POINT')
    weights += [.12]*(len(vs)-len(weights))
    att.data.foreach_set('value',weights)
    ob.data.update()


def ground_detail(add,segments,rng):
    g = Shape()
    field = [pg.mineral('登亭浅卵石'+str(j),rgb,87.) for j,rgb in enumerate((
        (.177,.126,.107),(.231,.176,.146),(.269,.199,.182),(.153,.122,.113)))]
    # V06 at 17.1 s. Edge stones rise through moss. Their exposed height
    # is much less than their radius. No person-sized tread is implied.
    stones = ((4.797,13.481,1.186,.214,.168),(5.185,13.741,1.285,.194,.157),
              (5.764,14.421,1.409,.254,.198),(6.313,14.918,1.472,.274,.175),
              (6.779,15.313,1.530,.222,.177),(7.264,15.768,1.586,.278,.195),
              (7.814,16.088,1.648,.274,.227),(8.368,16.143,1.687,.233,.162),
              (8.957,16.431,1.764,.259,.177),(9.559,16.791,1.824,.243,.170))
    for j,(x,y,z,a,b) in enumerate(stones):
        h = profile(x,y,segments)
        z = max(z,h+.083)
        angle = 1.52+.396*sin(j*1.67)
        verts,faces = [],[]
        count = 11
        rx = [rng.uniform(.941,1.176) for k in range(count)]
        for i,(r,u) in enumerate(((.611,-.23),(.968,-.142),(1.,-.067),(.836,-.017),
                                   (.406,.0))):
            for k in range(count):
                t = tau*k/count+.039*sin(i*1.2+j)
                p = addxy((x,y),(cos(angle),sin(angle)),rx[k]*r*a*cos(t))
                p = addxy(p,(-sin(angle),cos(angle)),rx[k]*r*b*sin(t))
                verts.append((*p,z+u+rng.uniform(-.008,.006)))
                if i:
                    a0 = (i-1)*count+k
                    b0 = (i-1)*count+(k+1)%count
                    faces.append((a0,b0,b0+count,a0+count))
        faces.extend((tuple(reversed(range(count))),tuple(range(count*4,count*5))))
        g.solid(verts,faces,rng.choice(field),range(len(faces)-2))
    ob = add(FIELD,g)
    ob['侧石'] = len(stones)


def blade(g,p,a,r,h,bend,width,mat,broad=False):
    # A folded tapered strip with an independent curved centreline. Side
    # edges have finite thickness, even on the small straw-coloured tips.
    x,y,z = p
    m = 12 if broad else 4
    vs,fs = [],[]
    for k in range(m):
        t = k/m
        run = r*t*(.253+.747*t)
        height = h*t+bend*t*(1.-t)
        dr,dh = r*(.253+1.494*t),h+bend*(1.-2.*t)
        l = max(.0001,hypot(dr,dh))
        vx,vy = cos(a),sin(a)
        w = width*(.128+.91*sin(pi*t)**.872) if broad else width*(1.-.51*t*t)
        if broad and k%2:
            w *= .641
        for lateral,fold in ((-.51,.0),(.51,.0),(-.021,.163)):
            u = fold*w
            v = lateral*w
            vs.append((x+run*vx-v*vy-u*dh*vx/l,y+run*vy+v*vx-u*dh*vy/l,
                       z+height+u*dr/l))
        if k:
            for j in range(3):
                i,o = (k-1)*3+j,(k-1)*3+(j+1)%3
                fs.append((i,o,o+3,i+3))
    end = len(vs)
    vs.append((x+r*cos(a),y+r*sin(a),z+h))
    fs.extend(((end-3,end-2,end),(end-2,end-1,end),(end-1,end-3,end),(2,1,0)))
    g.solid(vs,fs,mat,range(len(fs)-1))


def borders(g,segments,rng):
    greens = [finish('折廊麦冬'+str(j),rgb,.887) for j,rgb in enumerate((
        (.064,.126,.052),(.084,.165,.081),(.043,.088,.042),(.113,.182,.067),
        (.063,.138,.086),(.163,.232,.096),(.242,.164,.062)))]
    count = 0
    def tuft(x,y,r,n):
        nonlocal count
        if xylen((x,y),HILL)<3.473:
            return
        dist,_,j = closest(x,y,segments)
        if dist<(.282 if j==4 else .924):
            return
        z = profile(x,y,segments)
        if z<.111:
            return
        count += 1
        seed = rng.uniform(.0,tau)
        for k in range(n):
            t = rng.uniform(.0,1.)
            a = seed+2.4*k
            u,v = addxy((x,y),(cos(a),sin(a)),rng.uniform(.0,.37)*r)
            radius = r*(.479+.883*t)
            height = r*(1.46-1.26*t)+.035
            material = greens[-1] if rng.random()<.048 else rng.choice(greens[:-1])
            blade(g,(u,v,z-.046),a,radius,height,.426*r+2.78*r*t,
                  rng.uniform(.0103,.0187),material)
    # Soft borders on both sides of the T and the climbing track. Keep
    # benches, treads and the little gap to the pavilion free of brush.
    for j,(line,offset) in enumerate(((cross_rows()[0],1.067),(cross_rows()[1],1.047),
                                      (TRACE,.549))):
        for k,(p,q) in enumerate(zip(line,line[1:])):
            for side in (-1,1):
                if j==0 and side>0 and k in (0,1,2,5):
                    continue
                if j==0 and side<0 and k in (3,5):
                    continue
                if j==1 and (k<3 or k in (6,10,12,13,14,15) or
                             (side<0 and k in (8,9)) or (side>0 and k==4)):
                    continue
                if j==2 and (k<1 or side<0 and k<6):
                    continue
                h = left(axis(p,q))
                num = max(1,round(xylen(p,q)/(.275 if j==2 else .316)))
                for i in range(num):
                    a = mix(p,q,(i+rng.uniform(.143,.859))/num)
                    x,y = addxy(a,h,(offset+rng.uniform(-.121,.143))*side)
                    tuft(x,y,rng.uniform(.134,.205),17 if j!=2 else 22)
    for j in range(58):
        a = -4.13+.042*j
        p = circle_point(a,rng.uniform(3.56,4.079))
        tuft(*p,rng.uniform(.128,.231),17)
    return count


def rosettes(g,segments,rng):
    mats = [finish('正行亭鸟巢蕨'+str(j),rgb,.717) for j,rgb in enumerate((
        (.118,.221,.043),(.081,.144,.012),(.173,.263,.039),(.088,.204,.035)))]
    for j,a in enumerate((-.291,-.092,.148,.455,.694)):
        p = circle_point(a,3.766+.072*sin(4.*j))
        z = profile(*p,segments)-.046
        for k in range(24):
            f = (k+rng.random())/24.
            r = (.086+.299*f)*rng.uniform(.823,1.115)
            h = .616-.466*f
            theta = k*2.399+j*.41
            q = addxy(p,(cos(theta),sin(theta)),.061*f)
            blade(g,(*q,z),theta,r,h,.314*f,rng.uniform(.061,.109),rng.choice(mats),True)
    return 5


def border_plants(add,bed,hard):
    rng = Random(53120710)
    segments = survey()
    ground_detail(add,segments,rng)
    meadow,fern = Shape(),Shape()
    total = borders(meadow,segments,rng)
    trimmed = trim_blades(meadow,Matrix.Identity(4),bed,hard)
    ob = add(SEDGE,trimmed)
    ob['草丛'] = total
    ob['叶片'] = len(trimmed.verts)//13
    count = rosettes(fern,segments,rng)
    add(SHRUB,fern)['蕨丛'] = count


def trim_blades(g,local,bed,fixtures):
    # Reject the entire affected blade when a point crosses paving or a
    # post, or its foot misses the slope. Keep the closed folds intact.
    from mathutils.bvhtree import BVHTree
    size = 13
    require(len(g.verts)==len(g.faces) and len(g.faces)%size==0,'Tuft topology')
    points = [local@Vector(p) for p in g.verts]
    vol = BVHTree.FromPolygons(points,g.faces)
    drop = {j//size for _,j in fixtures.overlap(vol)}
    for k,p in enumerate(points[::size]):
        land = bed.ray_cast((p.x,p.y,2.58),(0.,0.,-1.),2.63)[0]
        if land is None or p.z>land.z-.002 or p.z<land.z-.204:
            drop.add(k)
    if not drop:
        return g
    out = Shape()
    out.mats = g.mats
    for i in range(0,len(g.faces),size):
        if i//size in drop:
            continue
        shift = i-len(out.verts)
        out.verts.extend(g.verts[i:i+size])
        out.faces.extend(tuple(v-shift for v in face) for face in g.faces[i:i+size])
        out.indices.extend(g.indices[i:i+size])
        out.smooth.extend(g.smooth[i:i+size])
    return out


def turf_blocks(st,add,bed,hard,segments,rng):
    """Small groups of connected, folded leaves, planted against the actual
    bank triangles. Keep the shared meshes local to the 31 walkable scene.
    """
    mats = [finish('坡地沿阶草'+str(i),rgb,.741)
            for i,rgb in enumerate(((.051,.134,.068),(.074,.171,.091),
                                     (.073,.145,.083),(.107,.203,.109),
                                     (.132,.218,.092),(.187,.247,.113),
                                     (.262,.18,.061)))]
    mx = pg.basis()
    parent = st.group(NAME)
    palette = []
    master = {}
    def patch():
        g = Shape()
        for dx,dy in ((-.193,-.137),(.179,-.102),(-.18,.12),(.19,.149),(.0,.0)):
            phase = rng.random()*tau
            r = rng.uniform(.87,1.08)
            for k in range(21):
                a = k*2.4+phase+rng.uniform(-.27,.27)
                t = rng.uniform(.0,1.)
                mat = mats[-1] if rng.random()<.03 else rng.choice(mats[:-1])
                c = addxy((dx,dy),(cos(a),sin(a)),.064*t)
                blade(g,(*c,-.059),a,(.12+.213*t)*r,(.247-.183*t)*r,.181+.689*t,
                      rng.uniform(.014,.0231),mat)
        return g
    def plant(x,y,a,k):
        nonlocal total
        pos,normal,_,_ = bed.ray_cast((x,y,2.57),(0.,0.,-1.),2.43)
        if pos is None or normal.z<.89 or xylen((x,y),HILL)<3.77:
            return
        dist,_,i = closest(x,y,segments)
        if dist<(.624 if i==4 else 1.108):
            return
        size = k*rng.uniform(.894,1.13)
        heading = a+rng.uniform(-.4,.4)
        scale = Matrix.Diagonal(Vector((size,size,size,1.)))
        rot = Vector((0.,0.,1.)).rotation_difference(normal).to_matrix().to_4x4()
        local = Matrix.Translation(pos)@rot@Matrix.Rotation(heading,4,'Z')@scale
        # A clump spans several faces. Seat all five roots even at a ridge.
        drop = .0
        for u,v in ((-.193,-.137),(.179,-.102),(-.18,.12),(.19,.149)):
            foot = local@Vector((u,v,.0))
            hit = bed.ray_cast((foot.x,foot.y,2.57),(0.,0.,-1.),2.44)[0]
            if hit is None:
                return
            drop = max(drop,foot.z-hit.z)
        if drop>.128:
            return
        local.translation.z -= min(.088,max(.0,drop-.017))
        key = UNDER+f'{total+1:03d}'
        if len(palette)<4:
            palette.append(patch())
            shape = palette[-1]
        else:
            shape = rng.choice(palette)
        trimmed = trim_blades(shape,local,bed,hard)
        if len(trimmed.verts)<13*18:
            return
        if trimmed is not shape or shape not in master:
            ob = add(key,trimmed)
            if trimmed is shape:
                master[shape] = ob
        else:
            ob = master[shape].copy()
            ob.name = TAG+key
            require(ob.name==TAG+key,'Clump key '+key)
            parent.objects.link(ob)
            st.objects.append(ob.name)
        ob.matrix_world = mx@local
        total += 1

    # Reverse views 80–83 s show two continuous beds separated by a worn,
    # gently curving opening. A second, shorter strip follows the lattice.
    total = 0
    for j in range(14):
        y = 13.91+j*.537
        for i in range(13):
            x = 1.239+i*.638+(j%2)*.28
            if x<1.2+max(.0,y-17.4)*.175 or x>9.58-.489*max(.0,y-16.237):
                continue
            if x<3.105 and 17.022<y<18.86:
                continue
            if y<13.24+max(.0,x-5.0)*.748:
                continue
            plant(x+rng.uniform(-.09,.09),y+rng.uniform(-.12,.12),.13,1.06)
    for j in range(11):
        y = 10.63+.507*j
        for i in range(6):
            x = 7.428+.601*i-.089*j
            if x>9.736 or y<11.016-.61*(x-7.431) or y>14.846+.617*(x-7.5):
                continue
            plant(x+rng.uniform(-.13,.13),y+rng.uniform(-.08,.08),.55,.989)
    for x,y in ((-1.756,15.531),(-1.996,15.412),(-1.688,16.072),(-1.526,15.934)):
        plant(x,y,1.15,.804)
    for p,q,num in (((.889,13.636),(.863,18.334),10),
                    ((1.445,17.38),(1.731,19.466),5),
                    ((6.761,15.247),(9.18,16.476),6),
                    ((6.783,14.025),(9.414,15.436),6),
                    ((1.459,19.576),(3.11,24.62),10),
                    ((7.928,36.356),(13.51,35.707),12),
                    ((7.726,36.884),(14.18,36.332),12),
                    ((8.164,37.508),(14.18,36.934),11),
                    ((9.074,38.134),(14.18,37.493),10),
                    ((10.851,32.716),(14.07,32.534),7)):
        for j in range(num):
            x,y = mix(p,q,(j+.5)/num)
            plant(x,y,atan2(q[1]-p[1],q[0]-p[0]),.85)
    scene('31').objects[TAG+UNDER+'001']['草块数'] = total
    return total


def winter_trees(add,bed,rng):
    # Whitewash break heights and stems from the views back down the slope.
    # The unmeasured, partly occluded crowns are deliberately sparse.
    from gallery_surface import Finish
    def bark(key,base,scale,depth):
        mat = Finish('亭侧'+key,base,.859)
        coords = mat.mix(mat.pos,(1.,1.,.157,1.))
        g = mat.noise(scale,3.,.622,coords)
        dot = mat.noise(scale*1.94,2.,.621)
        mat.set('Base Color',mat.mix(mat.tint,mat.ramp(g,.245,.689,.39,1.426)))
        mat.relief(mat.add(g,mat.mul(.37,dot)),depth,.546)
        return mat.ready()
    coat = bark('石灰白',(.516,.541,.511),47.,.0033)
    brown = bark('褐枝',(.091,.064,.046),39.,.0052)
    grey = bark('灰枝',(.123,.104,.085),32.,.0047)
    tawny = [finish('坡林残叶'+str(j),v,.756) for j,v in enumerate((
        (.301,.172,.056),(.391,.231,.069),(.184,.174,.053),(.462,.303,.101),
        (.25,.199,.067),(.269,.116,.041)))]
    g = Shape()
    def limb(a,b,r,R,mat,n=7):
        g.rod(a,b,r,mat,n,R)
    def stem(x,y,r,h,white,phase,mat):
        foot = bed.ray_cast((x,y,2.53),(0.,0.,-1.),2.54)[0]
        def trunk(t):
            return (x+.217*(sin(1.61*t+phase)-sin(phase))*t+.126*t,
                    y-.15*t*t+.129*(cos(1.41*t+phase)-cos(phase))*t,foot.z+t*h)
        for j in range(6):
            a = tau*j/6+.512*phase
            u,v = addxy((x,y),(cos(a),sin(a)),r*rng.uniform(1.65,2.63))
            limb((u,v,foot.z-.095),trunk(.042),r*.31,r*.477,coat,8)
        n = 15
        radii = [rng.uniform(.928,1.078) for j in range(n)]
        vs,faces = [],[]
        for i,(z,m) in enumerate(((-.205,1.64),(.047,1.293),(.172,1.152),
                                   (white-.113,1.),(white,.984),(white+.084,.981),
                                   (h*.367,.85),(h*.545,.648),(h*.766,.385),(h,.027))):
            cx,cy,cz = trunk(z/h)
            for j in range(n):
                ang = tau*j/n+.021*i
                a = m*r*radii[j]
                vs.append((cx+a*cos(ang),cy+a*sin(ang),cz+rng.uniform(-.013,.013)))
                if i:
                    k,u = n*(i-1)+j,n*(i-1)+(j+1)%n
                    faces.append((k,u,u+n,k+n))
        faces.extend((tuple(reversed(range(n))),tuple(range(9*n,10*n))))
        g.solid(vs,faces,mat,range(len(faces)-2))
        if coat not in g.mats:
            g.mats.append(coat)
        k = len(g.indices)-len(faces)
        g.indices[k:k+4*n] = [g.mats.index(coat)]*(4*n)
        for j in range(11):
            f = .338+.049*j
            p = trunk(f)
            a = phase+2.398*j
            L = rng.uniform(.789,1.207)*(1.-(f-.57)**2)
            if x<4. and cos(a)<-.42:
                L *= .683
            prev = p
            for t in range(3):
                s = (t+1)/3.
                A = a+.198*sin(j*.928+2.*s)
                b = (*addxy(p,(cos(A),sin(A)),L*s),p[2]+L*s*(1.394-.316*s))
                limb(prev,b,r*(.35-.101*t),r*(.259-.106*t),mat)
                prev = b
                if not t:
                    continue
                for sign in (-1.,1.):
                    u = A+sign*rng.uniform(.439,1.246)
                    part = .317+.212*rng.random()
                    q = (*addxy(b,(cos(u),sin(u)),part),b[2]+rng.uniform(.16,.56))
                    limb(b,q,r*.097,.0033,mat,6)
                    v = u+.751*sign
                    bud = (*addxy(q,(cos(v),sin(v)),.168),q[2]+.191)
                    limb(q,bud,.0036,.0016,mat,5)
                    for k in range(rng.randrange(2 if j%2 else 6)):
                        base = mix(q,bud,rng.uniform(.1,1.))
                        blade(g,base,v+2.399*k,.079,rng.uniform(-.057,.03),.069,
                              rng.uniform(.029,.057),rng.choice(tawny))
    trees = ((5.664,9.818,.069,5.119,.886,.225,grey),
             (5.622,5.735,.036,3.762,.596,1.886,brown),
             (3.288,17.747,.059,4.536,.967,2.504,grey),
             (5.492,17.717,.051,4.972,1.041,-1.271,brown))
    for entry in trees:
        stem(*entry)
    add(WINTER,g)['白干'] = len(trees)


LITTER = '苔径零落秋叶'


def fallen_leaves(add,bed,hard):
    # Isolated curled leaves on the exposed soil and beside the stones.
    rng = Random(60303)
    mats = [finish('苔径落叶'+str(i),v,.782)
            for i,v in enumerate(((.36,.201,.109),(.183,.102,.054),
                                   (.166,.107,.034),(.289,.158,.062),
                                   (.402,.271,.129),(.271,.112,.047)))]
    stones = tree([scene('31').objects[TAG+FIELD]],pg.basis())
    g = Shape()
    count = 0
    for j in range(460):
        if j<258:
            i = rng.randrange(1,len(TRACE)-1)
            a,b = TRACE[i:i+2]
            p = mix(a,b,rng.random())
            dist = rng.uniform(-.714,.656) if j%4==0 else rng.choice((-.45,.36))+.092*sin(j)
            x,y = addxy(p,left(axis(a,b)),dist)
        else:
            x,y = rng.uniform(1.84,7.231),rng.uniform(9.061,13.051)
        if xylen((x,y),HILL)<3.521:
            continue
        p,n,_,_ = bed.ray_cast((x,y,2.53),(0.,0.,-1.),2.34)
        if (p is None or n.z<.868 or hard.find_nearest(p,.079)[0] is not None or
                stones.find_nearest(p,.057)[0] is not None):
            continue
        t = rng.uniform(.0,tau)
        r = rng.uniform(.022,.062)
        u = n.cross(Vector((cos(t),sin(t),0.))).normalized()
        v = n.cross(u)
        m = 16
        vs,fs = [],[]
        for k in range(m):
            a = tau*k/m
            h = .661 if k%2 else rng.uniform(.948,1.192)
            curl = .0025+.131*r*(sin(a)*sin(a)+.261*cos(a*3.+j))
            q = p+u*(cos(a)*r*h)+v*(sin(a)*(.621 if j%3 else .853)*r*h)
            vs.extend((tuple(q+n*(curl-.00115)),tuple(q+n*curl)))
        low,high = m*2,m*2+1
        vs.extend((tuple(p-n*.00091),tuple(p+n*.00083)))
        for k in range(m):
            a,b = k*2,(k+1)%m*2
            fs.extend(((b,a,low),(a+1,b+1,high),(a,b,b+1,a+1)))
        g.solid(vs,fs,rng.choice(mats))
        count += 1
    add(LITTER,g)['卷叶'] = count


PAINT = '水杉.009'
PAINT_COAT = TAG+'木廊白漆水杉'


def whitewash():
    # Keep the actual linked trunk and its bark above the paint line. Use a
    # material override on the new object, not the mesh shared with scene 01.
    src = scene('01').objects[PAINT]
    ob = scene('31').objects[TAG+'木廊旁'+PAINT]
    require(ob.data==src.data and src!=ob and ob.material_slots and
            '树皮' in src.material_slots[0].material.name,'Pavilion bark slot')
    slot = ob.material_slots[0]
    mat = slot.material.copy()
    mat.name = PAINT_COAT
    if not mat.node_tree:
        mat.use_nodes = True
    t = mat.node_tree
    out = next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    old = out.inputs['Surface'].links[0].from_socket
    def node(key,x,y,*inputs):
        n = t.nodes.new('ShaderNode'+key)
        n.location = out.location+Vector((x,y))
        for socket,v in zip(n.inputs,inputs):
            if hasattr(v,'is_output'):
                t.links.new(v,socket)
            else:
                socket.default_value = v
        return n
    z = ob.matrix_world.translation.z+.999
    pos = node('NewGeometry',-1190,-1690).outputs['Position']
    height = node('SeparateXYZ',-951,-1680,pos).outputs['Z']
    noise = node('TexNoise',-956,-1970,pos)
    noise.inputs['Scale'].default_value = 32.
    noise.inputs['Detail'].default_value = 3.
    fac = noise.outputs['Fac']
    limit = node('MapRange',-703,-1666,fac,.0,1.,z-.036,z+.036).outputs[0]
    amount = node('Math',-438,-1712,height,limit)
    amount.operation = 'LESS_THAN'
    tint = node('MixRGB',-693,-2080,fac,(.251,.236,.208,1.),(.792,.814,.749,1.))
    bump = node('Bump',-691,-2421)
    bump.inputs['Distance'].default_value = .004
    bump.inputs['Strength'].default_value = .713
    t.links.new(fac,bump.inputs['Height'])
    paint = node('BsdfPrincipled',-371,-2061,tint.outputs[0])
    paint.inputs['Roughness'].default_value = .861
    t.links.new(bump.outputs[0],paint.inputs['Normal'])
    mix = node('MixShader',132,-537,amount.outputs[0],old,paint.outputs[0])
    out.location.x += 426.
    t.links.new(mix.outputs[0],out.inputs['Surface'])
    ob['白漆上沿'] = z
    slot.link = 'OBJECT'
    slot.material = mat


# Source and adjusted centres in the pergola frame. Other scenes keep the originals.
MOVES = (
    ('悬铃木.091', 25.0040,34.7220,0.7611,0.430, 23.9316,36.6042),
    ('悬铃木.014', 8.0380,30.1160,0.5207,1.860, 11.0614,33.9724),
    ('水杉.001', 6.6700,23.9010,0.3700,1.030, 4.8300,23.8722),
    ('榉树.005', 6.1690,12.0230,1.2483,0.401, 6.2736,6.3679),
    ('水杉.003', -6.2000,32.4600,-0.0803,1.270, -1.2598,39.9456),
    ('水杉.005', 18.6000,10.5500,1.6046,0.750, 17.4687,13.6441),
    ('香樟.042', 16.6940,6.5300,0.8845,0.630, 15.9093,6.2851),
    ('常绿阔叶.023', 22.8910,16.9870,1.5219,0.650, 17.7611,19.6421),
    ('槭树.003', 2.2370,15.1300,0.8857,1.620, 10.0004,13.0581),
    ('香樟.050', -2.8130,23.1820,0.6161,2.010, -1.1093,22.3777),
    ('常绿阔叶.024', 22.0306,24.2265,1.4548,0.000, 22.0306,24.2265),
    ('水杉.015', 8.3300,26.2480,0.5734,2.312, 4.2078,27.8091),
    ('水杉.016', 8.1530,21.2950,0.8312,1.591, 10.4384,20.3535),
    ('灌木 · 金叶', 1.1030,39.1410,0.4899,0.000, 2.1187,37.8725),
    ('灌木 · 金叶.001', 3.0850,39.0080,0.5571,0.000, 2.7066,37.9482),
    ('灌木 · 金叶.002', 1.6580,39.6660,0.3725,0.000, 1.5754,39.1954),
    ('灌木 · 桂.361', 23.1461,33.5317,1.1756,0.000, 23.1461,33.5317),
    ('灌木 · 桂.362', 23.1287,32.1172,1.3977,0.000, 23.1287,32.1172),
    ('灌木 · 桂.363', 23.1076,31.7663,1.4207,0.000, 23.1076,31.7663),
    ('灌木 · 桂.364', 24.0545,32.7408,1.2180,0.000, 24.0545,32.7408),
    ('灌木 · 樟.162', 10.4332,23.7545,0.8288,0.000, 10.4332,23.7545),
    ('灌木 · 樟.163', 9.9308,25.4076,0.4842,0.000, 9.9308,25.4076),
    ('灌木 · 槭.084', 9.0254,22.2273,0.8056,0.000, 9.0254,22.2273),
    ('灌木 · 樟.195', 7.1950,30.8320,0.5652,0.000, 6.9300,31.4556),
    ('灌木 · 樟.196', 6.4180,30.3720,0.6239,0.000, 5.7584,31.8869),
    ('灌木 · 樟.197', 6.9150,29.9360,0.6075,0.000, 6.1848,31.9076),
    ('灌木 · 樟.198', 7.4290,30.9110,0.5313,0.000, 7.4973,31.6141),
)


def fixtures(add):
    from gallery_cases import splice
    from gallery_iron import light_body
    from survey_parts import place, transform
    g = Shape()
    pipe = finish('格屏白漆套管',(.579,.554,.473),.61)
    black = finish('木格黑线夹',(.021,.019,.014),.677)
    opal = finish('格廊方灯磨砂',(.616,.631,.583),.438)
    wire = finish('格屏线皮',(.017,.015,.013),.686)
    c = timber_side(1,5,0)
    direction = axis(ACROSS[5][1],ACROSS[5][0])
    # Both drops are visible from the side in V07 at 17.27 s. The near
    # clamp triangulates to z=2.335. The lower straps repeat at about .40 m.
    for j,post in enumerate((c,ACROSS[5][0])):
        end = addxy(post,left(direction),.066 if j else .047)
        pole = addxy(end,direction,.113)
        g.rod((*pole,.251),(*pole,3.407),.0121,pipe,10)
        for i in range(7):
            h = 2.335+.403*(i-4)-.226*j
            g.rod((*pole,h-.009),(*pole,h+.009),.0186,pipe,10)
            beam(g,(*pole,h),(*addxy(end,direction,.081),h),.029,.016,pipe)
        path = [(*pole,3.402),(*addxy(pole,direction,-.021),3.475),
                (*post,3.512 if j else 3.529)]
        if not j:
            path.append((*ACROSS[5][0],3.512))
        for a,b in zip(path,path[1:]):
            g.rod(a,b,.0124,pipe,10)
    segments = survey()
    # The bent conduit is continuous under the timber over the T.
    a,b = ACROSS[2][0],ACROSS[3][0]
    junction = mix(a,b,.18)
    route = [(*p,3.501) for p in (ACROSS[5][0],ACROSS[4][0],b,junction)]
    route += [(4.1,34.102,3.569),(3.995,34.293,3.462)]
    for a,b in zip(route,route[1:]):
        g.rod(a,b,.008,wire,8)
    p = 3.990,34.301
    g.box(*p,3.503,.109,.112,.189,black)
    beam(g,(3.948,34.283,3.316),(4.002,34.312,3.479),.192,.066,black,(.28,-.96,0.))
    beam(g,(3.976,34.297,3.334),(4.020,34.325,3.45),.149,.026,opal,(.28,-.96,0.))
    for x,y,a,ext in ((-2.277,8.246,.011,.068),(12.347,32.057,1.345,.123),
                      (.322,38.277,-.432,.068)):
        h = profile(x,y,segments)-.016
        splice(g,transform(light_body(ext,a),place(x,y,h)))
    ob = add(LAMPS,g)
    ob['绿漆灯'] = 3
    ob['明管箍'] = 14


def originals():
    """Regrade only shared scene-31 garden copies. Do not alter the road network."""
    sc,src = scene('31'),scene('01')
    result = {}
    mx = pg.basis()
    inv = mx.inverted()
    earlier = {m[0] for m in pg.SHIFTS}
    # Both directions of V06 show bare trunks and a planted verge here.
    # The 01 benches and simplified shelter remain in all other scenes.
    for key,count in RETIRED:
        require(key not in earlier and sc.objects[key]==src.objects[key] and
                grove.intact(sc.objects[key],count),'Earlier site object '+key)
        result[key] = None
    for key,x,y,z,turn,u,v in MOVES:
        ob = sc.objects[key]
        require(key not in result and key not in earlier and not ob.parent and
                src.objects[key]==ob,'Garden copy '+key)
        old = pg.baseline().inverted()@ob.matrix_world
        require(hypot(old.translation.x-u,old.translation.y-v)<.009,
                'Garden origin '+key)
        moved = Matrix.Rotation(turn,4,'Z')@old
        moved.translation = Vector((x,y,z))
        copy = ob.copy()
        copy.name = TAG+'亭边'+key
        copy.matrix_world = mx@moved
        copy['HZ2_基准'] = key
        copy['HZ2_依据'] = '正行亭、台阶与木廊避让。沿旧树群和坡面估计位置。'
        result[key] = copy
    return result


def install(st):
    import gallery_pavilion
    mx = pg.basis()
    def add(key,g):
        ob = st.add(NAME,key,g,(0.,0.,0.),note=NOTE)
        ob.matrix_world = mx
        return ob
    whitewash()
    gallery_pavilion.build(add,HILL,RADIUS,PLAZA,INNER,pg.mineral)
    mats = wood_materials()
    arches(add,mats)
    grilles(add,mats)
    paving(add)
    terrain(add)
    fixtures(add)
    obs = scene('31').objects
    bed = tree([obs[TAG+MOUND],obs[TAG+pg.EDGE]],mx)
    timber.fit(obs,bed)
    boundaries = (pg.POSTS,pg.TREADS,POSTS,STEPS,SEATS,LAMPS,FLOOR,gallery_pavilion.BASE)
    hard = tree([obs[TAG+key] for key in boundaries],mx)
    border_plants(add,bed,hard)
    rng = Random(607331)
    fallen_leaves(add,bed,hard)
    winter_trees(add,bed,rng)
    turf_blocks(st,add,bed,hard,survey(),rng)
    grove.install(st,add,bed,hard)


def local_routes():
    import gallery_pavilion as pav
    lines = []
    for lane in ribbons():
        values = []
        for a,b,h0,h1,cut in lane:
            pos = mix(mix(*a,.5),mix(*b,.5),.5)
            values.append((*pos,.5*(h0+h1)))
        lines.append(values)
    main,arm,south,north = lines
    route = [(*circle_point(a,2.752),PLAZA) for a in
             [-1.339+(-tau+1.746+1.339)*j/28 for j in range(29)]]
    radial = [(*circle_point(pav.PHASE+5*pi/6,r),h) for r,h in
              ((2.752,PLAZA),(2.332,PLAZA),(2.015,INNER),(1.528,INNER),(.696,INNER),(.0,INNER))]
    main = [(pg.centre(16.81),16.81,pg.grade(16.81))]+main+[(*CROSS,cross_level(CROSS[0]))]
    side = cross_rows()[3]
    north = north+[(*side,cross_level(side[0]))]
    return dict(timber_run=main,timber_turn=arm,stone_climb=south+route+north,
                pavilion_entry=radial)


def routes():
    ways = {name:[site(p) for p in path] for name,path in local_routes().items()}
    ways['timber_turn'].insert(0,site((-4.589,37.633,.285)))
    ways['timber_turn'].append(site((27.6693,45.6221,.1919)))
    x,y = SIDE_GATE
    ways['stone_climb'][:0] = [(x,y+.437,.215),(x,y+.056,.284)]
    return ways


def check_planting(get,sc,src,mx):
    inv = mx.inverted()
    for name,count in RETIRED:
        require(name not in sc.objects and grove.intact(src.objects[name],count),
                'Timber route former furniture '+name)
    for name,x,y,z,turn,u,v in MOVES:
        ob,orig = sc.objects[TAG+'亭边'+name],src.objects[name]
        p = pg.baseline().inverted()@orig.location
        require(name not in sc.objects and ob.data==orig.data and orig.parent is None and
                list(ob.users_scene)==[sc] and hypot(p.x-u,p.y-v)<.009 and
                (inv@ob.matrix_world.translation-Vector((x,y,z))).length<.002,
                'Retained tree '+name)
    ob,old = sc.objects[TAG+'木廊旁'+PAINT],src.objects[PAINT]
    slot = ob.material_slots[0]
    require(slot.link=='OBJECT' and slot.material.name==PAINT_COAT and
            slot.material!=old.material_slots[0].material and
            old.data.materials[0]!=slot.material and
            abs(ob['白漆上沿']-ob.matrix_world.translation.z-.999)<.001,
            'Bark override must be local to scene 31')
    bed = tree([get(MOUND),get(pg.EDGE)],mx)
    bases = set()
    total = sc.objects[TAG+UNDER+'001']['草块数']
    for j in range(total):
        ob = sc.objects[TAG+UNDER+f'{j+1:03d}']
        local = inv@ob.matrix_world
        bases.add(ob.data)
        require(list(ob.users_scene)==[sc] and local.to_3x3().determinant()>.193,
                'Grass instance '+ob.name)
        for x,y in ((.0,.0),(-.193,-.137),(.179,-.102),(-.18,.12),(.19,.149)):
            p = local@Vector((x,y,-.059))
            land = bed.ray_cast((p.x,p.y,2.57),(0.,0.,-1.),2.55)[0]
            require(land is not None and -.31< p.z-land.z<.008,'Floating clump '+ob.name)
    require(sum(ob.users>1 for ob in bases)==4 and total>112,'Pavilion planting')
    return total


def check_frames(get,mx):
    posts,slats,plaques,benches = map(get,(POSTS,SCREENS,TABLETS,SEATS))
    require(posts['续柱数']==58 and posts['双柱组']==24 and get(EAVES)['续横片数']==115 and
            slats['透空格屏']==10 and slats['斜格数量']==260 and plaques['展板']==10 and
            get(FONTS)['题头字数']==100 and benches['木凳']==5,'Timber continuation')
    frame = tree([posts,get(pg.POSTS)],mx)
    crown = tree([get(EAVES),get(pg.SHADE)],mx)
    for i,run in enumerate((ALONG,ACROSS)):
        for j,row in enumerate(run):
            direct = axis(*row)
            for k,p in enumerate(row):
                pts = [p,timber_side(i,j,k)] if (i,j) in MATES else [p]
                for q in pts:
                    src = (*addxy(q,direct,-.20),2.185)
                    hit = frame.ray_cast(src,(*direct,.0),.204)[0]
                    half = pg.WOOD*.5 if i==j==0 and q==p else .097
                    require(hit is not None and abs(xylen(hit,q)-half)<.0011,'Timber post')
    screen = tree([plaques],mx)
    seats = tree([benches],mx)
    for i,j,k,bench,_ in GRIDS:
        c,e,n,w = frame_line(i,j,k)
        hit = screen.ray_cast((*addxy(c,n,.213),2.152),(-n[0],-n[1],0.),.236)[0]
        require(hit is not None and abs(xylen(hit,c)-.062)<.0011,'Plaque face')
        for a in range(4):
            p = addxy(c,n,.183+.111*a)
            hit = seats.ray_cast((*p,1.62),(0.,0.,-1.),1.356)[0]
            require((hit is not None and abs(hit.z-walklevel(*c)-.442)<.002)
                    if bench else hit is None,'Seat under grille')
    require(not tree([get(WINTER)],mx).overlap(crown),'Branches crossing slats')


def old_returns(mx):
    # The s-positive curb turns through the outside of the last step. Include
    # the original road faces even when their vertices are outside the walk.
    import numpy as np
    from gallery_walk import array
    from mathutils.bvhtree import BVHTree
    points,tris = [],[]
    for name in ('校园路 · 沥青与花岗石路缘','入口硬地与楼前小径',TAG+'木廊外保留石板路'):
        ob = scene('31').objects[name]
        tr = np.asarray(mx.inverted()@ob.matrix_world)
        pos = array(ob.data.vertices,'co','f')@tr[:3,:3].T+tr[:3,3]
        t = array(ob.data.loop_triangles,'vertices','i')
        v = pos[t]
        lo,hi = v.min(1),v.max(1)
        reach = ((lo[:,0]<-.6)|(hi[:,0]>24.992)) & (hi[:,1]>37.) & (lo[:,1]<47.5)
        reach &= (lo[:,0]<29.4) & (hi[:,0]>-4.)
        unique,idx = np.unique(t[reach].ravel(),return_inverse=True)
        tris.extend((idx.reshape(-1,3)+len(points)).tolist())
        points.extend(pos[unique].tolist())
    return BVHTree.FromPolygons(points,tris,all_triangles=True)


def check_roads(get,mx):
    from gallery_walk import run
    import gallery_pavilion as pv
    # Exact built surfaces of the module in s,d space, including the old
    # first pair and the overlapping return at the T. routes() extends both
    # ends onto other campus paths for the independent all-scene sweep.
    keys = (MOUND,FLOOR,STEPS,pg.TREADS,pg.EDGE,FIELD,POSTS,pg.POSTS,SCREENS,
            TABLETS,SEATS,LAMPS,WINTER,pv.BASE,pv.DISC,pv.FRAME,pv.RAILS)
    terrain = tree([get(key) for key in keys],mx)
    old = old_returns(mx)
    def cast(x,y,z,up,distance):
        p = terrain.ray_cast((x,y,z),(0.,0.,up),distance)[0]
        if y>37.:
            q = old.ray_cast((x,y,z),(0.,0.,up),distance)[0]
            if q is not None and (p is None or (p.z-q.z)*up>0.):
                p = q
        return (None,None) if p is None else (p.z,None)
    checks = {}
    lines = local_routes()
    lines['timber_turn'] = [(-4.589,37.633,.285)]+lines['timber_turn']+[(27.6693,45.6221,.1919)]
    for key,path in lines.items():
        total,jump,issues = run(cast,path,.54,.049)
        require(not issues and jump<(.042 if key.startswith('timber') else .182),
                'Walkway '+key+' '+str(issues[:2]))
        checks[key] = (total,round(jump,4))
    return checks


def verify():
    import gallery_pavilion as pv
    sc,src = scene('31'),scene('01')
    mx = pg.basis()
    def get(key):
        ob = sc.objects[TAG+key]
        require(list(ob.users_scene)==[sc] and
                (ob.matrix_world.translation-mx.translation).length<.001,
                'Pavilion or timber walk moved '+key)
        return ob
    require(get(MOUND)['坡面格']==144*211 and get(WINTER)['白干']==4 and
            get(FIELD)['侧石']==10 and get(SHRUB)['蕨丛']==5 and
            get(SEDGE)['草丛']>150 and get(LAMPS)['绿漆灯']==3 and
            get(LAMPS)['明管箍']==14,'Walkside planting and fittings')
    require(get(LITTER)['卷叶']>=260 and '登亭苔面' in get(MOUND).data.attributes,
            'Pavilion slope finish')
    clumps = check_planting(get,sc,src,mx)
    check_frames(get,mx)
    wood = timber.verify(get,tree([get(MOUND),get(pg.EDGE)],mx))
    pavilion = pv.verify(get,HILL,RADIUS,PLAZA,INNER,mx)
    counts = list(get(FLOOR)['石板'])+list(get(STEPS)['石板'])
    rows = [len(lane) for lane in ribbons()]
    require(rows==[35,78,33,31] and all(n>=v for n,v in zip(counts,rows)),
            'Paver courses')
    return dict(wood=wood,continuation=58,grilles=10,seats=5,slats=115,pavers=counts,
                courses=rows,clumps=clumps,existing_copies=len(MOVES),
                removed_in_31=len(RETIRED),grove=grove.verify(),
                pavilion=pavilion,walk=check_roads(get,mx))
