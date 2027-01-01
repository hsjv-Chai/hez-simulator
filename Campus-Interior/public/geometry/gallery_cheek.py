# SPDX-License-Identifier: GPL-3.0-or-later
"""Music hall garden return, scene 31 only. The survey uses (x,v,z),
where v points out from the landing, opposite local y in the hall frame.

V53 at 85–121 s resolves the buttresses, joint lines and service vents.
V37 at 160–162 s looks back from the colonnade. Keep the internal hall,
high glazing, old coping and other scenes on the original coordinate grids.
"""
from bisect import bisect_right
from math import ceil, floor, cos, sin, pi, hypot
from random import Random

from mathutils import Vector
from mathutils.bvhtree import BVHTree

from kit import Shape, scene
from survey_parts import beam, grain, require, section
from gallery_fittings import TAG, finish, _brick_colours
from gallery_east import frame

WALL = '园侧弧墙与七组高窗深槽'
BRICK = '弧墙错缝砖与转角立砖'
DADO = '内收灰石墙与挑檐下砖带'
VENT = '底层百叶风机与竖栅窗'
PIER = '花池背面五道斜石柱'
TAP = '柱脚水嘴与砖脚挂环'
VINE = '附墙枯藤和零星秋叶'
GLASS = '29 面园后墙 · 七组高窗与窗间砖墙'
APRON = '面园弧墙 · 高窗与收边'
END = -31.978
ROAD, BED, CROWN = .209, .706, 3.672


def blend(p,start=-18.1,end=-31.5):
    """Return an NE survey point in the fitted garden wall coordinates.

    Between C and the opposite doorway, blend into the southwest datum.
    The latter rotates the old SW survey point (1.611,6.731) by -.11143
    radians about itself, then moves it to (.04,4.449). In this basis v
    is opposite Y, so the equivalent NE rotation has the opposite sign.
    """
    x,v = p[:2]
    f = min(1.,max(0.,(v-start)/(end-start)))
    c,s = .993798098769771,.111199545330057
    return (x+f*((c-1.)*x-s*v-2.483430582483653),
            v+f*(s*x+(c-1.)*v+1.697879073190049))+tuple(p[2:])


# Stone face endpoints ordered from SW to NE. Letter IDs are shared with
# the pavement survey. A and B were first observed from the eastern walk.
FEET = {
    'A':((-3.112,-11.022),(-3.127,-10.450)),
    'B':((-2.847,-3.973),(-2.783,-3.404)),
    'C':((-2.250,-18.092),(-2.360,-17.541)),
    'D':((-.274975,-24.026250),(-.444024,-23.600311)),
    'E':((3.426195,-29.281999),(3.079247,-28.878663)),
}
LEAN = {'A':(.413,.009),'B':(.411,-.045),'C':(.411,.082),
        'D':(.423,.122),'E':(.414,.162)}
LEDGES = {k:tuple((x+LEAN[k][0]*(BED-ROAD)/(CROWN-ROAD),
                   v+LEAN[k][1]*(BED-ROAD)/(CROWN-ROAD))
                  for x,v in ends) for k,ends in FEET.items()}
PIERS = tuple((*FEET[k],LEAN[k]) for k in 'CABDE')

SOFFIT, STEP, PITCH = 2.988, .059, .239
START = 1.045 + 35*STEP
SILL, HEAD, TOP = START + 80*STEP, START + 100*STEP, START + 110*STEP
# Edges of the original high lights. The panes stay on the inner arc.
LIGHTS = ((-27.921,-25.135),(-24.663,-21.839),(-21.369,-18.512),
          (-18.034,-15.155),(-14.656,-11.735),
          (-11.205,-8.243),(-7.669,-4.681))
# v bounds, sill, head, reveal depth and insert. A square extract fan
# separates the two grilles in the bay with the clearest frontal view.
# Behind the east bay the old room wall projects beyond the surveyed
# lower plane. Retain a shallower reveal and fit the oblique sightline.
SLATS, BARS, FAN = 0, 1, 2
LOW = ((-27.915,-27.252,1.995,2.681,.092,BARS),
       (-26.337,-25.894,2.143,2.681,.121,SLATS),
       (-24.961,-24.277,1.995,2.681,.102,BARS),
       (-22.694,-21.904,1.995,2.681,.107,BARS),
       (-20.827,-20.307,2.127,2.681,.142,FAN),
       (-19.245,-18.502,1.995,2.681,.119,BARS),
       (-14.419,-13.855,2.143,2.681,.156,SLATS),
       (-12.488,-11.582,1.995,2.681,.111,BARS),
       (-7.723,-7.193,2.133,2.681,.116,SLATS),
       (-6.129,-5.293,1.998,2.681,.061,BARS))


def brick(v):
    # Fit the upper courses from two V53 passes, excluding the buttresses.
    # Keep both tangent and position at the join. Ease the face over the
    # pipe straps retained from the earlier exterior at either end.
    if v< -17.58:
        t = -17.58-v
        p = -1.7641959932+t*(.17704892+t*(.00684491+t*(.00363604-.00016403*t)))
        rise = max(0.,1.-((v+29.023)/.963)**2)
        bump = max(0.,1.-((v+31.139)/.833)**2)
        return p+.102*rise*rise-.134*bump*bump
    bump = max(0.,1.-((v+1.101)/1.094)**2)
    return -1.682+v*(.1864+.010337*v)-.078*bump*bump-.024*max(0.,1.+v/.457)


def old(v):
    # Best fit to the original wall at 97 mm intervals (max error 12 mm).
    return -1.68795424+v*(.062394332+v*(.008070478+v*(-.00004149668+.000000103251*v)))


def lower(v):
    cover = .131+.062*max(0.,1.-((v+6.07)/1.181)**2)
    cover += .075*max(0.,1.-((v+1.099)/.682)**2)
    cover += .126*max(0.,1.-((v+31.101)/.608)**2)
    cover += .074*max(0.,1.-((v+26.543)/.739)**2)
    return max(brick(v)+.012,min(brick(v)+.808,old(v)-cover))


def rear(v):
    return max(old(v)+.019,lower(v)+.017)+.010*max(0.,1.-abs(v-END)/.065)


def span(a,b,holes):
    for l,r in holes:
        if a<l:
            yield a,l
        a = r
    if a<b:
        yield a,b


def strip(g,a,b,lo,hi,front,back,m,step=.08):
    # Closed plan strip. Split long arcs so end caps stay well conditioned
    # when a 4 mm joint runs across several metres of curved brickwork.
    n = max(1,ceil((b-a)/step))
    vs = [a+(b-a)*j/n for j in range(n+1)]
    for j in range(0,n,7):
        seq = vs[j:j+8]
        require(all(back(v)>front(v)+.0004 for v in seq),'Garden wall return')
        section(g,[(front(v),-v) for v in seq]+
                  [(back(v),-v) for v in reversed(seq)],lo,hi,m)


def band(g,a,b,lo,hi,fn,x,y,mat,step=.191):
    strip(g,a,b,lo,hi,lambda v:fn(v)+x,lambda v:fn(v)+y,mat,step)


def block(g,a,b,lo,hi,fn,x,y,mat):
    if abs(fn((a+b)*.5)-(fn(a)+fn(b))*.5)>.00092:
        band(g,a,b,lo,hi,fn,x,y,mat,.06)
        return
    section(g,[(fn(a)+x,-a),(fn(b)+x,-b),
               (fn(b)+y,-b),(fn(a)+y,-a)],lo,hi,mat)


def joint_lines(fn,pitch=PITCH):
    """Half closures follow distance along the finished face, not v."""
    n = ceil(-END/.021)
    dv = END/n
    samples = [fn(dv*i) for i in range(n+1)]
    chain = [0.]
    for a,b in zip(samples,samples[1:]):
        chain.append(chain[-1]+hypot(b-a,dv))
    def at(s):
        j = min(n-1,bisect_right(chain,s)-1)
        return dv*(j+(s-chain[j])/(chain[j+1]-chain[j]))
    count = round(chain[-1]/pitch)
    upright = [at(j*chain[-1]/count) for j in range(count+1)]
    even = [at(j*pitch) for j in range(ceil(chain[-1]/pitch))]
    odd = [0.]+[at((j+.5)*pitch) for j in range(len(even)) if (j+.5)*pitch<chain[-1]]
    require(abs(upright[-1]-END)<.00001 and min(even+odd)>=END,
            'Garden wall termination')
    return upright,(even+[END],odd+[END])


def front(put,stone,grout):
    joint,mats = _brick_colours()
    g = Shape()
    # The return warms the overhang without sealing any high window.
    lip = lambda v:brick(v)+.005
    strip(g,END,0.,SOFFIT,SILL,lip,rear,joint)
    strip(g,END,0.,HEAD,TOP,lip,rear,joint)
    for a,b in span(END,0.,LIGHTS):
        strip(g,a,b,SILL,HEAD,lip,rear,joint)
    reveal = finish('园侧高窗灰白抹面',(.501,.418,.343),.87)
    for a,b in LIGHTS:
        # The old cream sill peaks at 7.933. Fall away from the glass
        # across the reveal. No interior trim or pane is moved.
        for v,dv in ((a,.028),(b,-.028)):
            strip(g,min(v,v+dv),max(v,v+dv),SILL-.009,HEAD+.009,
                  lambda u:brick(u)+.016,rear,reveal)
        strip(g,a,b,HEAD-.034,HEAD+.005,lambda v:brick(v)+.018,rear,reveal)
        for j in range(9):
            def ring(t):
                v = a+(b-a)*t/9
                l,r = brick(v)-.017,rear(v)
                return [(l,-v,SILL-.025),(r,-v,7.908),
                        (r,-v,7.949),(l,-v,SILL+.016)]
            g.shell(ring(j),ring(j+1),stone)
    strip(g,END,0.,TOP,TOP+.057,lambda v:brick(v)-.018,rear,stone)
    # Hold the drip edge below the earlier coping. A weathered dark joint
    # makes the thin ledge separate from the existing roof flashing.
    band(g,END,0.,TOP-.012,TOP+.001,brick,-.003,.013,grout)
    ob = put('弧墙',WALL,g,'原七组高窗保留。深窗台和压边宽度按原礼堂外壳收口，末两跨渐接西南角。')
    ob['高窗组数'] = len(LIGHTS)
    g = Shape()
    rng = Random(5337)
    count = 0
    _,lines = joint_lines(brick)
    for j in range(110):
        z = START+j*STEP
        for a,b in span(END,0.,LIGHTS if 80<=j<100 else ()):
            course = lines[(j+35)%2]
            for top,bottom in zip(course,course[1:]):
                l,r = max(a,bottom),min(b,top)
                if r-l>.013:
                    block(g,l+.002,r-.002,z+.002,z+STEP-.002,
                          brick,-rng.uniform(0.,.0017),.010,rng.choice(mats))
                    count += 1
    # The soldier course wraps the arris. The gallery's side courses above
    # it start at exactly the same height with the same running bond.
    upright = joint_lines(brick,STEP)[0]
    n = len(upright)-1
    for b,a in zip(upright,upright[1:]):
        block(g,a+.002,b-.002,SOFFIT+.001,START-.002,
              brick,-.002,.009,rng.choice(mats))
    lo,hi = brick(0.),-.788
    g.box((lo+hi)*.5,-.005,(SOFFIT+START)*.5,hi-lo,.015,START-SOFFIT,joint)
    for j in range(15):
        unit = (hi-lo)/15
        g.box(lo+(j+.5)*unit,-.015,(SOFFIT+START)*.5,
              unit-.004,.0068,START-SOFFIT-.003,rng.choice(mats))
    ob = put('弧墙',BRICK,g,'V37 和 V53 的水平错缝和竖向收口。砖长、层高沿用同一转角的校徽墙。')
    ob['水平砖数'],ob['下端立砖数'] = count,n+15


def basement(put,stone,grout):
    g = Shape()
    tint = finish('墙脚灰米石',(.428,.354,.288),.84)
    grain(tint,119.,.0011,.28)
    face = lambda v:lower(v)+.006
    sill,ceiling = 1.995,2.681
    stop = -3.453
    strip(g,END,-29.28,ROAD-.012,BED-.067,face,rear,tint)
    strip(g,END,stop,BED-.067,sill,face,rear,grout)
    # Turn the plinth over the remaining southwest stone corner.
    band(g,END,END+.702,ROAD-.011,.806,lower,-.057,.018,tint,.072)
    for l,r in span(END,stop,[p[:2] for p in LOW]):
        strip(g,l,r,sill,ceiling,face,rear,grout)
    for a,b,z,Z,_,_ in LOW:
        if z>sill:
            strip(g,a,b,sill,z,face,rear,grout)
    # Stone slabs meet the window edges. The panels also return beneath
    # the soldier course, leaving the darker header visible in grazing light.
    rng = Random(963)
    for j in range(7):
        lo = BED-.047+j*(ceiling-BED+.047)/7
        hi = BED-.047+(j+1)*(ceiling-BED+.047)/7
        edges = sorted({lo,hi,*(h for _,_,h,*_ in LOW if lo<h<hi)})
        for z,Z in zip(edges,edges[1:]):
            for l,r in span(END,stop,[(a,b) for a,b,h,*_ in LOW if z>=h]):
                t = -.362*(j%2)
                t -= floor((t-r)/.747)*.747
                while t>l:
                    a,b = max(t-.747,l),min(t,r)
                    if b-a>.018:
                        band(g,a+.0018,b-.0018,z+.001 if z==lo else z,
                             Z-.001 if Z==hi else Z,lower,-.001,.012,
                             rng.choice((tint,tint,stone)),.068)
                    t -= .747
    joint,mats = _brick_colours()
    strip(g,END,stop,ceiling,SOFFIT,face,rear,joint)
    _,lines = joint_lines(lower)
    for j in range(5):
        z = ceiling+(SOFFIT-ceiling)*j/5
        course = lines[j%2]
        for b,a in zip(course,course[1:]):
            b = min(b,stop)
            if b-a>.012:
                block(g,a+.002,b-.002,z+.002,z+(SOFFIT-ceiling)/5-.002,
                      lower,-.001,.010,rng.choice(mats))
    put('弧墙',DADO,g,'下墙以石板分格，挑檐背后留砖带。近端以既有封闭厅墙为限，局部内收深度估计。')
    g = Shape()
    dark = finish('内凹气窗暗面',(.012,.012,.013),.88)
    steel = finish('竖栅旧铅灰',(.203,.204,.192),.56,.56)
    sash = finish('气窗铁边',(.055,.051,.047),.61,.44)
    slat = finish('灰褐风口百叶',(.149,.134,.117),.58,.39)
    shadow = finish('窗侧洞石背光',(.255,.205,.165),.84)
    for a,b,z,Z,d,kind in LOW:
        def panel(l,r,bottom,top,x,y,mat):
            block(g,l,r,bottom,top,lower,x,y,mat)
        panel(a,b,z,Z,d,d+.016,dark)
        for l,r in ((a,a+.022),(b-.022,b)):
            panel(l,r,z,Z,-.003,d+.006,shadow)
        panel(a,b,Z-.025,Z,-.002,d+.009,shadow)
        panel(a,b,z,z+.033,-.012,d+.005,stone)
        if kind==FAN:
            fan(g,a,b,z,Z,d,panel,steel,slat,sash)
            continue
        k = .007 if kind==BARS else d*.53
        for l,r in ((a+.016,a+.042),(b-.042,b-.016)):
            panel(l,r,z+.024,Z-.014,k,k+.027,sash)
        for h in (z+.034,Z-.040):
            panel(a+.026,b-.026,h,h+.021,k,k+.027,sash)
        if kind==BARS:
            for i in range(1,7):
                s = a+.030+(b-a-.060)*i/7
                panel(s-.009,s+.009,z+.046,Z-.034,.009,.028,steel)
            h = (z+Z)*.5
            panel(a+.021,b-.021,h-.012,h+.012,-.002,.022,steel)
        else:
            for i in range(5):
                h = z+.074+(Z-z-.152)*i/4
                # Angle the blades, rather than drawing dark lines on the wall.
                def ring(v):
                    x = lower(v)+k
                    return [(x-.027,-v,h-.023),(x+.026,-v,h+.013),
                            (x+.024,-v,h+.025),(x-.029,-v,h-.011)]
                g.shell(ring(a+.027),ring(b-.027),slat)
    ob = put('弧墙',VENT,g,'V53 两侧四跨竖栅和百叶，109 秒可见方风机。保留暗衬，室内不通地下室。')
    ob['气窗分组'] = [int(w[-1]) for w in LOW]

def fan(g,a,b,z,Z,d,panel,steel,slat,sash):
    """Square fan casing, circular throat and a stationary impeller."""
    v,h = (a+b)*.5,(z+Z)*.5
    r = min(b-a,Z-z)*.386
    ivory = finish('旧换气扇包边',(.554,.531,.459),.62,.28)
    for s in (-1.,1.):
        t = v+s*r
        panel(t-.015,t+.015,h-r-.012,h+r+.012,.044,.108,ivory)
        panel(v-r,v+r,h+s*r-.012,h+s*r+.012,.045,.109,ivory)
    panel(v-r+.016,v+r-.016,h+r-.043,h+r-.012,.034,.067,steel)
    slope = (lower(b)-lower(a))/(b-a)
    def p(x,u,w):
        return (lower(v)+x-u*slope,-v+u,h+w)
    def polar(x,r,ang):
        return p(x,r*cos(ang),r*sin(ang))
    for j in range(20):
        left,right = j*pi/10,(j+1)*pi/10
        def ring(x):
            return [polar(x,t,a) for t,a in
                    ((.789*r,left),(.868*r,left),(.868*r,right),(.789*r,right))]
        g.shell(ring(.061),ring(.107),sash)
    for j in range(5):
        t = j*2*pi/5
        def blade(x):
            return [polar(x,r*rad,t+angle) for rad,angle in (
                (.148,-.42),(.544,-.43),(.753,-.281),(.735,.19),(.578,.27),(.132,-.11))]
        g.shell(blade(.084),blade(.101),slat)
    g.rod(p(.061,0.,0.),p(.117,0.,0.),r*.258,steel,14)
    g.rod(p(.056,0.,0.),p(.065,0.,0.),r*.129,sash,12)


def post(i,u,z,depth=0.):
    (x,v),(X,V),(dx,dv) = PIERS[i]
    h = (z-ROAD)/(CROWN-ROAD)+depth/dx
    return (x+(X-x)*u+dx*h,-(v+(V-v)*u+dv*h),z)


def columns(put,stone,grout):
    g = Shape()
    polished = finish('斜柱迎光磨石',(.462,.383,.309),.729)
    grain(polished,168.,.0016,.34)
    def ring(i,z,a,b):
        def p(u,d):
            if d is None:
                x,y,h = post(i,u,z)
                d = lower(-y)-x+.031
                for _ in range(3):
                    _,y,_ = post(i,u,z,d)
                    d = lower(-y)-x+.031
            return post(i,u,z,d)
        return [p(0.,a),p(1.,a),p(1.,b),p(0.,b)]
    for i in range(len(PIERS)):
        # Nine dressed courses. Keep the line of the sloping face straight
        # from the two ends at grade up to the stone cap in the brickwork.
        lo = ROAD-.012
        pitch = (CROWN-lo)/9
        g.shell(ring(i,lo,.008,.069),ring(i,CROWN-.005,.008,.069),grout)
        for j in range(9):
            z,Z = lo+j*pitch+.0021,lo+(j+1)*pitch-.0021
            g.shell(ring(i,z,.043,None),ring(i,Z,.043,None),stone)
            g.shell(ring(i,z,0.,.045),ring(i,Z,0.,.045),polished)
    ob = put('弧墙',PIER,g,'V53 近景及 V37 反向定位。五处斜柱分别与花池石边相接，柱背厚度推算。')
    ob['柱间分段'] = [9]*len(PIERS)
    g = Shape()
    metal = finish('旧角阀黄铜',(.286,.168,.075),.52,.59)
    stain = finish('沿柱渗色',(.259,.148,.079),.94)
    iron = finish('砖脚棕铁环',(.118,.061,.035),.68,.46)
    for i in (0,1,3):
        z = (.946,.913,0.,.901)[i]
        p = lambda h,d,u=.524:post(i,u,h,d)
        g.rod(p(z,.009),p(z,-.013),.034,iron,12)
        g.rod(p(z,-.009),p(z,-.104),.013,metal,10)
        g.rod(p(z+.009,-.098),p(z-.042,-.098),.012,metal,10)
        g.rod(p(z-.034,-.098),p(z-.043,-.098),.015,iron,10)
        g.rod(p(z+.007,-.053),p(z+.046,-.053),.0078,metal,8)
        g.rod(p(z+.044,-.053,.45),p(z+.044,-.053,.59),.0067,iron,8)
        # A narrow brown run below the bib, on the stone itself.
        beam(g,p(z-.022,-.0003),p(ROAD+.024,-.0003,.528),.010,.0017,
             stain,across=(0.,1.,0.))
    # Small square fitting inset into the return beside the southwest walk.
    # Its two dark bores are visible in V53. Its service is not labelled.
    def mouth(d,h,u):
        return post(4,u,h,d)
    for top,u,m in ((.109,-.015,iron),(.094,-.023,stone)):
        def frame_at(w):
            return [mouth(x,h,w) for x,h in ((.248-top*.48,.931-top*.68),
                    (.248+top*.48,.931-top*.68),(.248+top*.48,.931+top*.68),
                    (.248-top*.48,.931+top*.68))]
        g.shell(frame_at(u),frame_at(u+.019),m)
    for h in (.905,.952):
        g.rod(mouth(.248,h,-.032),mouth(.248,h,.009),.017,iron,10)
    for j in range(19):
        v = -1.041-j*1.62
        if any(l[1]-.061<v<r[1]+.061 for l,r,_ in PIERS):
            continue
        x,z = brick(v)-.023,START-.004
        g.rod((x+.035,-v,z),(x,-v,z),.005,iron,7)
        def eye(t):
            return (x,-v+.031*cos(t),z-.015+.015*sin(t))
        for k in range(8):
            g.rod(eye(k*pi/4),eye((k+1)*pi/4),.0039,iron,6)
    put('弧墙',TAP,g,'V53 柱脚短嘴和砖脚金属小环。阀样、挂点间距与渗色为近似。')


def creepers(put):
    g = Shape()
    rng = Random(123153)
    bark = [finish('弧墙藤皮'+str(i),c,.88) for i,c in enumerate(
        ((.173,.086,.044),(.273,.173,.109),(.088,.046,.028)))]
    foliage = [finish('弧墙秋藤'+str(i),c,.794) for i,c in enumerate(
        ((.169,.211,.033),(.316,.286,.072),(.464,.324,.063),(.301,.333,.053)))]

    def leaf(x,y,z,scale=1.):
        r = rng.uniform(.035,.076)*scale
        yaw,pitch = rng.uniform(-1.13,1.13),rng.uniform(.19,.93)
        c,s = cos(yaw),sin(yaw)
        a = [(0.,0.),(.29,.12),(.67,.02),(.53,-.14),(.74,-.36),
             (.48,-.45),(.52,-.77),(.24,-.72),(0.,-1.2),
             (-.22,-.76),(-.55,-.78),(-.48,-.43),(-.74,-.37),
             (-.52,-.14),(-.65,.04),(-.34,.09)]
        def end(d):
            return [(x+c*(d+r*pitch*v)-s*r*u,y+s*(d+r*pitch*v)+c*r*u,z+r*v) for u,v in a]
        g.shell(end(0.),end(-.0011),rng.choice(foliage))

    def sprig(a,b,n,r,colour):
        q = Vector(a)
        for i in range(1,n+1):
            t = i/n
            p = Vector(a).lerp(Vector(b),t)
            if i<n:
                p += Vector((rng.uniform(-.013,.013),rng.uniform(-.062,.062),
                             rng.uniform(-.063,.063)))
            g.rod(q,p,max(.0025,r*(1.-.56*t)),colour,6)
            q = p

    for i,(a,_,_) in enumerate(PIERS):
        bottom = BED-.048
        anchor = a[1]-.049
        for branch in range(3):
            n = (21,18,23,19,23)[i]-2*branch
            base = anchor+(.027,-.060,.094)[branch]
            # Trace the first shoot close to the inclined edge. Smaller
            # shoots fork out across the upper bricks from the same root.
            collar = post(i,0.,CROWN,.043)
            for j in range(n+1):
                h = j/n
                z = bottom+h*(CROWN-bottom)
                x,y,_ = post(i,0.,z,.033+.234*(1-h))
                p = (x+rng.uniform(-.024,.024),y+.044+branch*.027+
                     rng.uniform(-.024,.026),z) if j<n else collar
                if j:
                    g.rod(q,p,(.015,.009,.006)[branch],
                          bark[(i+branch)%3],7)
                q = p
            for j in range(18):
                t = (j+1)/18
                z = CROWN+t*((2.61,1.92,2.54,1.74,2.3)[i]-.49*branch)
                v = base+(.051,-.381,.386)[branch]*t+.064*sin(9.*t+i)
                p = (brick(v)-rng.uniform(.017,.046),-v,z)
                g.rod(q,p,(.012-.002*branch)*(1.-.75*t),
                      bark[(i+branch)%3],6)
                if j%3==1:
                    w = v+rng.choice((-.41,-.19,.237,.39))*(1.+.71*t)
                    dest = (brick(w)-.034,-w,z+rng.uniform(-.41,.34))
                    sprig(p,dest,5,.0043,bark[2])
                if j<11 and branch==2 and rng.random()<.83:
                    for side in (-1.,1.):
                        y = p[1]+side*rng.uniform(.067,.155)
                        end = (brick(-y)-.076,y,z+rng.uniform(-.06,.08))
                        sprig(p,end,2,.0034,bark[0])
                        leaf(*end)
                        leaf(*Vector(p).lerp(Vector(end),.6))
                q = p
    # At the west end woody stems split around the stone face. A few
    # leafy runners hang across the hem rather than shading every opening.
    for i in (0,3,4):
        for branch in range(3 if i==4 else 1):
            u = (.944,.641,.367)[branch]
            for j in range(12):
                t = j/11
                h = BED-.056+t*2.962
                p = post(i,u+.067*sin(9*t+i),h,-.019-.021*branch)
                if j:
                    g.rod(q,p,.029-.011*t if i==4 else .017,bark[1],7)
                q = p
    for i,(v,z,n) in enumerate(((-29.05,3.48,5),(-28.24,3.56,3),
            (-25.69,3.27,4),(-24.14,3.64,5),(-23.83,3.26,6),
            (-20.73,3.40,4),(-18.05,3.74,4),(-11.012,4.14,5),
            (-10.591,4.35,4),(-3.95,4.21,3))):
        start = (brick(v)-.006,-v,z)
        for j in range(n):
            w = v+rng.uniform(-.331,.287)
            h = z-rng.uniform(.171,.728)
            q = start
            for k in range(1,5):
                t = k/4
                a = v+(w-v)*t+.038*sin(j+4*t)
                b = z+(h-z)*t
                p = (brick(a)-.074-.12*t,-a,b)
                g.rod(q,p,.0073-.0037*t,bark[i%3],5)
                q = p
                leaf(*p,1.31 if i<7 else .95)
                if k%2:
                    limb = (p[0]-.051,p[1]+(.065 if k==1 else -.065),p[2]+.029)
                    g.rod(p,limb,.0039,bark[0],5)
                    leaf(*limb)
    for v in (-27.61,-26.59,-26.12,-25.17,-22.36,-21.044,-19.35,-17.23,-16.27,-11.73,-9.82,-8.82,-7.93,-6.28,-5.12,-4.71):
        w = v+rng.uniform(-.21,.21)
        a = (brick(v)-.019,-v,START+.143)
        b = (brick(w)-.041,-w,SOFFIT-rng.uniform(.17,.58))
        sprig(a,b,6,.0067,bark[0])
    put('弧墙',VINE,g,'V37 和 V53 冬季藤干的分布，枝梢和留叶为近似。花池内地被单独设置。')


def install(st):
    from lakeside import writer
    put = writer(st,frame())
    stone = finish('园侧灰黄凿石',(.365,.301,.249),.85)
    grain(stone,144.,.0017,.31)
    grout = finish('园侧石材暗缝',(.176,.139,.112),.82)
    front(put,stone,grout)
    basement(put,stone,grout)
    columns(put,stone,grout)
    creepers(put)


def verify():
    sc = scene('31')
    parts = {k:sc.objects[TAG+k] for k in (WALL,BRICK,DADO,VENT,PIER,TAP,VINE)}
    require(all(list(ob.users_scene)==[sc] for ob in parts.values()),'Garden wall shared')
    from gallery_understair import BACK, ARC
    require(len(sc.objects[BACK].data.vertices)==976 and
            len(sc.objects[ARC].data.vertices)==1744,'Garden wall source changed')
    require(parts[WALL]['高窗组数']==7 and list(parts[PIER]['柱间分段'])==[9]*len(PIERS) and
            list(parts[VENT]['气窗分组'])==[p[-1] for p in LOW],'Garden wall details')
    bonds = parts[BRICK]['水平砖数']
    soldiers = parts[BRICK]['下端立砖数']
    require(bonds>13000 and soldiers==len(joint_lines(brick,STEP)[0])+14 and
            len(parts[BRICK].data.vertices)>=8*(bonds+soldiers+1),'Garden brickwork')
    inv = frame().inverted()
    for key in (WALL,BRICK,DADO,VENT):
        ob = parts[key]
        mx = inv@ob.matrix_world
        require(max((mx@v.co).y for v in ob.data.vertices)<=-END+.00008,
                'Masonry crossed southwest corner')
    def bvh(key):
        verts,faces = [],[]
        for ob in key:
            start = len(verts)
            mx = inv@ob.matrix_world
            verts.extend(mx@p.co for p in ob.data.vertices)
            faces.extend(tuple(start+i for i in p.vertices) for p in ob.data.polygons)
        return BVHTree.FromPolygons(verts,faces)
    wall = bvh([parts[WALL],parts[BRICK]])
    glazing = bvh([sc.objects[BACK]])
    openings = 0
    for a,b in LIGHTS:
        for t in (.09,.21,.32,.44,.57,.68,.79,.91):
            v = a+(b-a)*t
            for z in (7.99,8.513,8.882):
                at = (-3.5,-v,z)
                ray = (1.,0.,0.)
                require(wall.ray_cast(at,ray,8.)[0] is None and
                        glazing.ray_cast(at,ray,8.)[0] is not None,'High pane obstructed')
                openings += 1
            for z in (7.802,9.046):
                hit = wall.ray_cast((-3.5,-v,z),(1.,0.,0.))[0]
                require(hit is not None and abs(hit.x-brick(v))<.026,'Detached reveal')
    feet = bvh([parts[PIER]])
    for i in range(len(PIERS)):
        for u in (.04,.52,.95):
            for z in (ROAD+.016,BED-.023,2.415,CROWN-.051):
                x,y,_ = post(i,u,z)
                p = feet.ray_cast((x-.18,y,z),(1.,0.,0.),.25)[0]
                require(p is not None and abs(p.x-x)<.002,'Stone face or foot moved')
    low = bvh([parts[DADO]])
    bars = bvh([parts[VENT]])
    for a,b,z,Z,d,_ in LOW:
        for t in (.18,.42,.68,.87):
            v = a+t*(b-a)
            h = z+.54*(Z-z)
            at = (lower(v)-.5,-v,h)
            p = bars.ray_cast(at,(1.,0.,0.))[0]
            require(p is not None and -.018<p.x-lower(v)<d+.034 and
                    low.ray_cast(at,(1.,0.,0.))[0] is None,'Cellar bay closed')
    return dict(buttresses=len(PIERS),foot_checks=12*len(PIERS),lights=len(LIGHTS),
                through_checks=openings,vents=len(LOW),grilles=6,fans=1,
                brick=bonds,soldiers=soldiers,bed=BED,soffit=SOFFIT)
