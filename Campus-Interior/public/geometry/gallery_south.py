# SPDX-License-Identifier: GPL-3.0-or-later
"""Music hall southwest entry, scene 31. Local +Y climbs the wall stair.

V05, first 9.6 s, gives the proportions of the upper flight. Its rise is
locked to the existing two floors. The five lower nosings use V53 77–78 s,
with their west ends fixed to the planter. All coordinates in metres.
"""
from math import cos, sin, tan, radians, pi
from random import Random

from mathutils import Vector
from kit import Shape, bpy, scene, material
from survey_parts import beam, clone, cut_components, place, require, section
from gallery_fittings import TAG
from gallery_surface import Finish

WEST = '西南侧 · 高侧窗与双层入口'
OLD = '西南侧 · 上行梯及铁栏'
PORCH = '合 · 西南门 · 内凹雨篷和厅名'
HIGH_WINDOWS = '31 箴华 · 五扇高侧窗洞口与外饰面'
DOORS = '门扇与拉手.083'
MOUNTS = 'J0·拉手安装件 | 083'
PANE_X, PANE_W = -129.122, 1.08935
PANE_BASE, PANE_H = .9475, 2.777
STRIPES = ((.205,.279),(.469,.541),(.733,.802))
RED = '门前现状道路衔接 · 旧影双色地坪'
NOTE = '箴华音乐厅西南门。门槛、花池、侧窗洞口和两层标高沿用合模。宽度、踏鼻、缝线和栏杆依连续实拍估计。'
OX, OY, ANG = -116.695496, 114.279152, -2.6247818
AX, AY = cos(ANG), sin(ANG)
LOW, PIAZZA, HIGH = .21518, .8834, 3.44904
RISE, SMALL = (HIGH-PIAZZA)/16, (PIAZZA-LOW)/5
LEFT, INSIDE, OUTSIDE = .104, 3.278, 3.479
FOOT, RUN = -5.19, .336
TOP = FOOT+15*RUN
BASE, TREAD, PITCH, EDGE = 110.4434, .3872, tan(radians(12.5)), -130.0314
RETURN = .631
THICK = .036
# Five lower steps, the old overlapping slab and the intrusive return.
# The consolidation split their top, bottom and perimeter vertices.
CUTS = ((0,340),(707,711),(730,734),(753,756),(775,778),
        (797,807),(821,833),(1045,1085),(1165,1245),(18212,18216),(18235,18238),
        (18257,18260),(18279,18282),(18301,18305),(18307,18311),
        (18315,18317),(18319,18323),(18327,18329))


def world(x,y,z):
    return (OX+AX*x-AY*y, OY+AY*x+AX*y, z)


def xy(x,y):
    return world(x,y,0.)[:2]


def edge(y):
    """Meet the straight retaining wall, even at the ends of the rolled nosing."""
    return (OY+AY*OUTSIDE-y-PITCH*(OX+AX*OUTSIDE-EDGE))/(-AX-PITCH*AY)


def back(x):
    return 4.404-.202*x


def add(st, label, shape, local=True, note=NOTE):
    ob = st.add('音乐厅西南门', label, shape, (0.,0.,0.) if local else None,
                angle=ANG if local else 0., note=note)
    if local:
        ob.location = (OX,OY,0.)
    return ob


def originals():
    """Fork objects shared with 01. Keep the existing merged portal in 31."""
    sc = scene('31')
    sill = clone(WEST,TAG+'西南五窗原台及砖带')
    cut_components(sill,range(48,272),272)
    sill['HZ2_依据'] = '五处原窗台和水平砖带仍用原网格。上下出入口分别复核。'
    plaque = clone(OLD,TAG+'西南门旁原墙字位')
    cut_components(plaque,range(560),752)
    m = plaque.matrix_world
    basis = place(OX,OY,0.,ANG)
    local = basis.inverted()@m
    inv = local.inverted()
    for v in plaque.data.vertices:
        p = local@v.co
        require(-8.52<p.y<-5.89 and .04<p.x<.11,'Check the original wall inscription')
        p.y = -5.41+(p.y+5.9013)*.756
        v.co = inv@p
    plaque.data.update()
    plaque['HZ2_依据'] = '保留原三行八列占位，缩至新露出的门侧砖墙以内，文字不另推断。'
    portal = sc.objects[PORCH]
    require(all(portal.name not in s.objects for s in bpy.data.scenes if s!=sc),
            'The merged southwest entrance must be local to 31')
    if portal.data.users>1:
        portal.data = portal.data.copy()
    cut_components(portal,(i for a,b in CUTS for i in range(a,b)),18329)
    portal['HZ2_西南门'] = '保留门框、题字、顶篷、整座树池，另作五阶、铺石和不穿入楼梯的返墙。'
    # Preserve 01's child studs and their parent as a pair. The four pulls
    # at this particular entrance differ from the generic six-door assembly.
    frame = clone(DOORS,TAG+'西南主门原框及内衬')
    cut_components(frame,range(48,264),264)
    frame['HZ2_依据'] = '门洞和原外框留位。中间四扇带拉手，两侧为固定边幅。'
    return {WEST:sill,OLD:plaque,DOORS:frame,MOUNTS:None}


def stone(title, colour, *, metal=False):
    f = Finish('箴华南·'+title,colour,.72 if not metal else .49,.49 if metal else 0.)
    stain = f.noise(2.32,4.2,.69)
    grain = f.noise(87.,2.62,.57)
    sand = f.noise(246.,1.26)
    if metal:
        rust = f.ramp(f.add(stain,f.mul(grain,.191)),.733,.826,.0,.93)
        tint = f.mix(f.tint,(.195,.048,.013,1.),rust,'MIX')
        f.set('Metallic',f.ramp(rust,.1,.81,.54,.128))
        f.set('Roughness',f.ramp(rust,.1,.81,.484,.796))
    else:
        ores = f.ramp(f.add(grain,f.mul(sand,.45)),.475,.898,.34,1.28)
        streaks = f.ramp(stain,.215,.775,.743,1.124)
        tint = f.mix(f.tint,f.mul(ores,streaks))
        f.set('Roughness',f.ramp(grain,.16,.8,.69,.894))
    f.set('Base Color',tint)
    f.relief(f.add(sand,f.mul(grain,.77)),.00065 if metal else .00195,.43)
    return f.ready()


class Palette:
    def __init__(self):
        self.treads = [stone('麻面踏石'+str(i+1),tuple(c*v for c in (.433,.376,.316)))
                       for i,v in enumerate((.941,1.,1.04))]
        self.riser = stone('踏鼻下深石',(.361,.303,.241))
        self.cap = stone('浅色花岗石压顶',(.484,.389,.293))
        self.panel = stone('挡墙磨砂板',(.36,.318,.27))
        self.slab = stone('平台方石',(.329,.295,.256))
        self.iron = stone('旧铁露锈',(.023,.021,.024),metal=True)
        self.joint = material(TAG+'西南台阶深缝',(.045,.034,.028),.918)
        self.trim = material(TAG+'南门浅金边',(.526,.494,.396),.57,.172)
        self.screw = material(TAG+'南门旧不锈钢',(.361,.368,.359),.325,.771)


def extrude(g, profile, section_a, section_b, mat, smooth=()):
    """Counterclockwise YZ profile. Both ends can be cut obliquely in plan."""
    g.shell([section_a(y,z) for y,z in profile],
            [section_b(y,z) for y,z in profile],mat,smooth)


def yz(g, x,X, profile, mat):
    extrude(g,profile,lambda y,z:(x,y,z),lambda y,z:(X,y,z),mat)


def clip(poly,a,b,c):
    """Half plane a*x+b*y>=c, retaining the winding of the supplied outline."""
    result = []
    for (x,y),(X,Y) in zip(poly,poly[1:]+poly[:1]):
        u,v = a*x+b*y-c,a*X+b*Y-c
        if u>=0:
            result.append((x,y))
        if u*v<0:
            t = u/(u-v)
            result.append((x+t*(X-x),y+t*(Y-y)))
    return result


def area(poly):
    return .5*abs(sum(x*Y-X*y for (x,y),(X,Y) in zip(poly,poly[1:]+poly[:1])))


def flags(g, polygon, z, x0,y0,dx,dy, mat):
    """Real slab edges at the landing, retaining wall and diagonal staircase cut."""
    from math import floor
    def cells(origin,pitch,coords):
        for i in range(floor((min(coords)-origin)/pitch),1+floor((max(coords)-origin)/pitch)):
            yield origin+i*pitch
    n = 0
    for x in cells(x0,dx,[p[0] for p in polygon]):
        a = clip(clip(polygon,1,0,x+.0018),-1,0,-x-dx+.0018)
        if not a:
            continue
        for y in cells(y0,dy,[p[1] for p in a]):
            p = clip(clip(a,0,1,y+.0018),0,-1,-y-dy+.0018)
            if area(p)<.000046:
                continue
            section(g,p,z-.004,z,mat)
            n += 1
    return n


def flights(st,p):
    """Five oblique + sixteen straight nosings. The sixteenth is the landing lip."""
    for uphill in (False,True):
        n, width, rise = (16,2,RISE) if uphill else (5,5,SMALL)
        base, run = (FOOT,RUN) if uphill else (BASE,TREAD)
        rng = Random(132+int(uphill))
        stones,bed = Shape(),Shape()
        for j in range(n):
            y = base+j*run
            z = (PIAZZA if uphill else LOW)+(j+1)*rise
            x0 = LEFT if uphill else EDGE
            def end(t,gap=0.):
                def section_at(v,h):
                    frontier = y+v
                    right = INSIDE if uphill else xy(OUTSIDE,edge(frontier))[0]
                    x = x0+t*(right-x0)+gap
                    return (x,frontier if uphill else frontier+PITCH*(x-EDGE),z+h)
                return section_at
            # Visible joints are recessed, including the split down the middle
            # of the climbing flight. Under each lip the stone face steps back.
            if not uphill or j<n-1:
                fill = ((.038,.108-z),(run+.038,.108-z),(run+.038,-THICK),(.038,-THICK))
                extrude(bed,fill,end(0),end(1),p.joint)
            for col in range(width):
                a = end(col/width,.0017)
                b = end((col+1)/width,-.0017)
                profile = ((.012,-THICK),(run+.018,-THICK),(run+.018,0.),
                           (.012,0.),(.006,-.0016),(.0016,-.006),(0.,-.012),
                           (0.,-.024),(.0016,-.030),(.006,-.0344))
                extrude(stones,profile,a,b,rng.choice(p.treads),(3,4,5,6,7,8,9))
                panel = ((.020,-rise+.005),(.038,-rise+.005),(.038,-THICK),(.020,-THICK))
                extrude(stones,panel,a,b,p.riser)
                if col:
                    grout = ((.012,-THICK),(run+.018,-THICK),(run+.018,-.004),(.012,-.004))
                    extrude(bed,grout,end(col/width,-.0017),a,p.joint)
        label = '贴墙十六级' if uphill else '主门五级宽阶'
        ob = add(st,label,stones,uphill,
                 'V05 第一帧可数十六个踏鼻，每级两块。' if uphill else
                 'V53 远景五道踏鼻。按门廊横竖线校正透视，向右收约 12.5 度，依花池和护墙斜切。')
        ob['踏鼻数'] = n
        add(st,label+'座浆',bed,uphill)


def paving(st,p):
    """Preserve the height of the red apron. All five step ends terminate on the same wall."""
    y = BASE+5*TREAD+.019
    # Split the re-entrant polygon at the side flight. Slabs on both sides
    # retain the same grid. Keep the western planter and all its soil intact.
    north = (EDGE,119.268)
    wall = xy(.056,-7.56)
    local_x = AX*(north[0]-OX)+AY*(north[1]-OY)
    w = (local_x-OUTSIDE)/(local_x-.056)
    far = tuple(a+w*(b-a) for a,b in zip(north,wall))
    front = xy(OUTSIDE,FOOT+.018)
    terrace = [(EDGE,y),xy(OUTSIDE,edge(y)),far,north]
    corner = [front,xy(.056,FOOT+.018),wall,far]
    g = Shape()
    count = 0
    for poly in (terrace,corner):
        section(g,poly,.089,PIAZZA-.004,p.joint)
        count += flags(g,poly,PIAZZA,-125.854,117.838,.665,.653,p.treads[1])
    section(g,[(-133.708,116.912),(EDGE,116.912),north,(-133.708,119.025)],
            .082,PIAZZA-.022,p.panel)
    ob = add(st,'门前斜切石坪',g,False)
    ob['石坪板数'] = count
    # The legacy triangular cheek crossed the left half of several treads.
    # Close the back against the existing right jamb, inside the old footprint.
    core = Shape()
    side = [(.054,-7.534),(2.674,-6.463),(2.34,-6.896),(.054,-7.645)]
    section(core,side,.858,4.484,scene('31').objects[PORCH].data.materials[2])
    cap = [(.054,-7.644),(2.34,-6.894),(.054,-5.58)]
    section(core,cap,4.439,4.529,p.panel)
    section(core,[(.067,-7.525),(2.71,-6.438),(2.673,-6.468),(.067,-7.561)],
            PIAZZA-.001,PIAZZA+.146,p.cap)
    add(st,'门右返墙及墙裙',core)
    # Landing above the lower doorway. The back edge follows the oblique
    # termination visible at the wall anchors in V05 5.7–7.1.
    g = Shape()
    deck = [(.055,TOP+.038),(OUTSIDE,TOP+.038),
            (OUTSIDE,back(OUTSIDE)),(.055,back(.055))]
    section(g,deck,2.907,HIGH-.036,p.panel)
    top = [(.073,TOP+RUN+.019),(INSIDE,TOP+RUN+.019),
           (INSIDE,back(INSIDE)-.157),(.073,back(.073)-.157)]
    section(g,top,HIGH-.036,HIGH-.004,p.joint)
    flags(g,top,HIGH,LEFT,TOP+RUN+.018,(INSIDE-LEFT)/5,.653,p.slab)
    # Close the jamb and the underside of the upper flight above the arcade.
    section(g,[(.057,TOP+.038),(INSIDE,TOP+.038),(INSIDE,RETURN),(.057,RETURN)],
            .071,2.909,p.panel)
    section(g,[(.056,RETURN),(OUTSIDE,RETURN),(OUTSIDE,back(OUTSIDE)),(.056,back(.056))],
            .047,.263,p.slab)
    cx = OUTSIDE-.328
    cy = back(cx)-.327
    g.rod((cx,cy,.251),(cx,cy,2.915),.251,p.panel,36)
    for h in (.271,1.374,2.495):
        g.rod((cx,cy,h),(cx,cy,h+.005),.252,p.riser,36)
    add(st,'斜边平台与下门圆柱',g)


def wall(st,p):
    height = HIGH+.177
    slope = RISE/RUN
    def cap(y):
        return height+min(0.,(y-TOP)*slope)
    g = Shape()
    # The cap runs through the knee where the climb meets the level landing.
    top = [(FOOT,.117),(RETURN,.117),(RETURN,height-.032),
           (TOP,height-.032),(FOOT,cap(FOOT)-.032)]
    yz(g,INSIDE,OUTSIDE-.026,top,p.panel)
    for a,b,n in ((FOOT,TOP,6),(TOP,back(OUTSIDE),5)):
        for i in range(n):
            y = a+(b-a)*i/n+.001
            Y = a+(b-a)*(i+1)/n-.001
            yz(g,INSIDE-.002,OUTSIDE+.003,[(y,cap(y)-.033),(Y,cap(Y)-.033),
                                           (Y,cap(Y)),(y,cap(y))],p.cap)
    # Stone faces stop at the original drive. A half-block staggering
    # changes the panel boundaries without crossing the nosings.
    for row in range(8):
        z = .159+.463*row
        for k in range(-1,7):
            y = FOOT+.985*(k+.5*(row%2))+.0017
            Y = min(RETURN,y+.9816)
            y = max(FOOT,y)
            if Y<=y:
                continue
            panel = [(y,z),(Y,z),(Y,z+.460),(y,z+.460)]
            panel = clip(clip(panel,0.,-1.,-height+.034),slope,-1.,TOP*slope-height+.034)
            if area(panel)>.00008:
                yz(g,OUTSIDE-.026,OUTSIDE,panel,p.panel)
    # Sloping baseboard next to the brick wall, then the low level return.
    for i in range(6):
        y = FOOT+i*(TOP-FOOT)/6+.001
        Y = y+(TOP-FOOT)/6-.002
        yz(g,.065,LEFT,[(y,cap(y)-.366),(Y,cap(Y)-.366),
                        (Y,cap(Y)),(y,cap(y))],p.treads[2])
    for y,Y in ((TOP,2.272),(3.555,back(.06)),(-7.493,FOOT)):
        z = PIAZZA if Y==FOOT else HIGH
        yz(g,.064,LEFT,[(y,z-.036),(Y,z-.036),(Y,z+.157),(y,z+.157)],p.treads[1])
    # Narrow rear upstand under the anchored horizontal rails.
    section(g,[(.065,back(.065)-.159),(INSIDE,back(INSIDE)-.159),
               (INSIDE,back(INSIDE)),(.065,back(.065))],HIGH-.036,HIGH+.081,p.cap)
    yz(g,INSIDE,OUTSIDE,[(RETURN,HIGH-.036),(back(OUTSIDE),HIGH-.036),
                         (back(OUTSIDE),height-.032),(RETURN,height-.032)],p.riser)
    add(st,'右护墙与砖墙斜裙',g)


def railing(st,p):
    """Six shoes on the incline, two along the return and two on the end."""
    g = Shape()
    x = (INSIDE+OUTSIDE)*.5
    first = FOOT+.161
    knee = TOP+.161
    corner = back(x)-.085
    slope = RISE/RUN
    bars = (.491,.718,.942,1.219)

    def shoe(x,y,z,rate,head):
        lo,hi = y-.044,y+.044
        a,b = z-.044*rate,z+.044*rate
        yz(g,x-.047,x+.047,[(lo,a-.001),(hi,b-.001),(hi,b+.011),(lo,a+.011)],p.iron)
        g.box(x,y,(head+z+.006)*.5,.041,.041,head-z-.006,p.iron)
        for dx in (-.033,.033):
            for dy in (-.031,.031):
                foot = z+rate*dy
                g.rod((x+dx,y+dy,foot+.006),(x+dx,y+dy,foot+.017),.0064,p.iron,6)

    for j in range(6):
        y = first+3*j*RUN
        shoe(x,y,HIGH+.177+min(0.,y-TOP)*slope,slope if j<5 else 0.,
             HIGH+bars[-1]+(y-knee)*slope)
    for j in (1,2,3):
        y = knee+(corner-knee)*j/3
        shoe(x,y,HIGH+.177,0.,HIGH+bars[-1])
    for j in (1,2):
        u = x-(x-.068)*j/3
        shoe(u,back(u)-.085,HIGH+.081,0.,HIGH+bars[-1])
    for j,h in enumerate(bars):
        z = HIGH+h
        w = .053 if j==3 else .023
        a = first-(.112 if j==3 else .011)
        beam(g,(x,a,z+slope*(a-knee)),(x,knee+.016,z+.016*slope),w,w,p.iron)
        beam(g,(x,knee-.014,z),(x,corner+.016,z),w,w,p.iron)
        ey = back(.081)-.085
        beam(g,(x,corner,z),(.081,ey,z),w,w,p.iron)
        g.box(.075,ey,z,.021,w+.042,w+.045,p.iron)
    ob = add(st,'折返铁栏与坡脚锚板',g,
             note='V05 0.1 至 7.1 秒。方管扶手下三根横档，坡段六柱。后栏四道底片接墙。斑锈分布估计。')
    ob['铁栏立柱数'] = 11


def doors(st,p):
    g = Shape()
    def panel(x,a,b,z,Z,w,m):
        g.box(x,(a+b)*.5,(z+Z)*.5,w,b-a,Z-z,m)
    f = Finish('箴华上门浅黄漆',(.697,.623,.309),.584)
    q = f.node('VectorMath',f.pos,(13.,13.,1.))
    q.operation = 'MULTIPLY'
    streak = f.noise(1.42,2.21,.62,q.outputs[0])
    f.set('Base Color',f.mix(f.tint,f.ramp(streak,.235,.813,.836,1.056)))
    f.relief(streak,.00052,.27)
    pale = f.ready()
    glass = material(TAG+'上门磨砂亮窗',(.405,.482,.487),.356,.13)
    a,b = 2.281,3.549
    # The translucent head reads as an exterior panel. It does not alter
    # the existing internal rough opening or cut the upper window reveal.
    panel(.058,a,b,HIGH-.017,5.656,.029,p.joint)
    for u in (a+.033,b-.033):
        panel(.089,u-.033,u+.033,HIGH-.02,5.666,.036,pale)
    panel(.088,a+.069,b-.069,HIGH+.011,5.593,.043,pale)
    panel(.088,a+.065,b-.065,5.598,5.659,.046,pale)
    panel(.081,a,b,5.659,6.205,.024,p.riser)
    panel(.101,a+.053,b-.053,5.713,6.148,.022,glass)
    for u in (a+.026,b-.026):
        panel(.106,u-.026,u+.026,5.661,6.205,.033,p.trim)
    for h in (5.662,6.151):
        panel(.106,a+.052,b-.052,h,h+.052,.033,p.trim)
    for h in (3.687,4.582,5.329):
        g.rod((.115,b-.067,h),(.115,b-.067,h+.104),.0097,p.screw,10)
        g.box(.113,b-.084,h+.052,.008,.034,.066,p.screw)
    lever = a+.104
    for h,r in ((4.443,.033),(4.537,.023)):
        g.rod((.107,lever,h),(.132,lever,h),r,p.screw,18)
    g.rod((.129,lever,4.443),(.19,lever,4.443),.014,p.screw,12)
    g.rod((.19,lever-.009,4.443),(.19,lever+.123,4.443),.013,p.screw,12)
    g.box(.14,b-.19,5.526,.064,.195,.057,p.screw)
    g.rod((.151,b-.258,5.551),(.151,b-.258,5.599),.012,p.screw,12)
    beam(g,(.151,b-.258,5.599),(.293,b-.139,5.623),.014,.01,p.screw)
    beam(g,(.293,b-.139,5.623),(.108,b-.404,5.627),.016,.01,p.screw)
    add(st,'黄门亮窗与闭门器',g,
        note='V05 5.7、7.1 秒。单扇浅黄门左执手、右合页，门楣闭门器。亮窗依外观另作磨砂板，原墙洞不切。')
    # V53 looking back from the wooden walk shows the different lower pair.
    g = Shape()
    red = material(TAG+'下门棕红漆',(.199,.047,.028),.614)
    a,b = 1.399,2.723
    panel(.094,a,b,.25,2.395,.055,p.joint)
    for u in (a+.033,b-.033):
        panel(.127,u-.033,u+.033,.25,2.395,.066,p.trim)
    panel(.127,a+.066,b-.066,2.334,2.395,.066,p.trim)
    for j in (-1,1):
        u = .5*(a+b)
        c = u+.297*j
        panel(.126,c-.294,c+.294,.275,2.328,.042,red)
        y = u+.047*j
        g.rod((.145,y,1.213),(.183,y,1.213),.022,p.screw,12)
        g.rod((.183,y,1.213),(.183,y+j*.068,1.213),.008,p.screw,10)
    add(st,'圆柱后红棕双扇门',g,
        note='V53 从木廊回看，下层红棕双扇和浅色门框。维持原门中心，门前临时堆放物不入模。')


def main_doors(st,p):
    """Six glazed lights, four moving leaves, three vision bands in the film."""
    tint = Finish('箴华入口通带',(.153,.194,.202),.098)
    tint.set('Transmission Weight',.786)
    tint.set('IOR',1.498)
    glass = tint.ready()
    film = Finish('箴华入口磨砂膜',(.197,.266,.275),.478)
    cloud = film.noise(3.8,2.81)
    film.set('Base Color',film.mix(film.tint,film.ramp(cloud,.3,.69,.94,1.033)))
    film.set('Transmission Weight',.113)
    film.set('Roughness',film.ramp(cloud,.3,.69,.475,.622))
    matte = film.ready()
    g,hardware = Shape(),Shape()
    pulls = []
    bottom,top = PANE_BASE,PANE_BASE+PANE_H
    for i in range(6):
        x = PANE_X+(i+.5)*PANE_W
        w = PANE_W-.005
        g.box(x,118.555,(top+bottom)*.5,w,.022,PANE_H,glass)
        # The strips end a little before the outside edges of the sidelights.
        def frost(x,w,low,high):
            g.box(x,118.543,bottom+(low+high)*.5*PANE_H,w,.002,
                  (high-low)*PANE_H,matte)
        last = 0.
        for lo,hi in STRIPES:
            frost(x,w,last,lo)
            if i in (0,5):
                frost(x+(-1 if i==0 else 1)*(w-.154)*.5,.154,lo,hi)
            last = hi
        frost(x,w,last,1.)
        if i not in (0,5):
            # Hinges and shoe locks are fitted to the four leaves only.
            side = (1 if i in (1,3) else -1)
            lock = x+side*(w*.5-.097)
            hinge = x-side*(w*.5-.091)
            for z in (bottom+.034,top-.034):
                hardware.box(hinge,118.537,z,.174,.075,.069,p.screw)
            hardware.box(lock,118.525,bottom+.036,.156,.064,.074,p.screw)
            hardware.rod((lock,118.485,bottom+.036),(lock,118.495,bottom+.036),.014,p.joint,12)
            pulls.append(x+side*(w*.5-.11))
    for x in pulls:
        hardware.rod((x,118.431,1.961),(x,118.431,2.717),.0177,p.screw,20)
        for z in (2.046,2.632):
            hardware.rod((x,118.431,z),(x,118.537,z),.011,p.screw,12)
            hardware.rod((x,118.532,z),(x,118.556,z),.022,p.screw,16)
    ob = add(st,'六幅玻璃及三道通带',g,False,
             'V04 1.79、8 秒。磨砂膜断开三道，留深色内衬，不推测玻璃后方未拍摄的室内。')
    ob['玻璃幅数'] = 6
    ob = add(st,'中四扇门五金',hardware,False,'仅中四幅设拉手和天地轴，两边固定幅无拉手。')
    ob['拉手数'] = len(pulls)


def cracks(st):
    """A few blades below the first nose and in the left joint, as seen in V05."""
    rng = Random(5082)
    g = Shape()
    mats = [material(TAG+'踏缝薄叶'+str(i+1),col,.79) for i,col in enumerate(
        ((.063,.119,.024),(.098,.181,.029),(.132,.216,.041),(.143,.117,.037)))]
    roots = [(x,FOOT-.009,PIAZZA) for x in (.365,1.04,1.31,1.44,2.513,2.768,3.021,3.14)]
    roots.extend((LEFT+.014,FOOT+i*RUN-.007,PIAZZA+i*RISE)
                 for i in (3,4,6,7,8,10,12,13))
    for x,y,z in roots:
        for j in range(rng.randint(6,13)):
            phi = rng.uniform(-.456*pi,.018*pi) if x<.2 else rng.uniform(-1.05*pi,.05*pi)
            dx,dy = cos(phi),sin(phi)
            size = rng.uniform(.028,.081)
            axis = max(x,LEFT+.016)
            verts,faces = [],[]
            for row in range(6):
                t = row/5
                a = size*(.21*t+.57*t*t)
                h = size*(1.48*t-1.02*t*t)-.001
                width = size*(.008+.148*sin(pi*t)**.82)
                for col in (-1,0,1):
                    verts.append((max(LEFT+.001,axis+dx*a-col*dy*width),
                                  y+dy*a+col*dx*width,z+h+.002*abs(col)))
                if row:
                    q = 3*row
                    faces.extend(((q-3,q-2,q+1,q),(q-2,q-1,q+2,q+1)))
            # A folded lamina, closed round the cuticle and stem end.
            n = len(verts)
            verts += [(a,b,c-.00046) for a,b,c in verts]
            faces = [f[::-1] for f in faces]
            faces += [tuple(i+n for i in f[::-1]) for f in faces]
            rim = (0,3,6,9,12,15,16,17,14,11,8,5,2,1)
            faces.extend((v,u,u+n,v+n) for u,v in zip(rim,rim[1:]+rim[:1]))
            g.solid(verts,faces,rng.choice(mats),range(20))
    add(st,'墙根踏缝细草',g,note='V05 0 秒和 20 秒槽边零星小草，季节密度及具体根位估计。')


def routes():
    """World-space approach, turn and tread centres for the continuous walk."""
    def main(i):
        x = -125.854+(4-i)*TREAD*PITCH/(1+PITCH*PITCH)
        y = BASE+(i+.5)*TREAD+PITCH*(x-EDGE)
        return (x,y,LOW+max(0.,i+1)*SMALL)
    def wall(x,y,z=PIAZZA):
        return world(x,y,z)
    levels = [main(-2),main(-1)]+[main(i) for i in range(5)]
    inner = (-125.854,113.571,PIAZZA)
    approach = levels+[inner,(-125.854,116.58,PIAZZA),(-125.854,117.51,PIAZZA)]
    turn = [inner,wall(4.176,-5.626),wall(3.831,-5.813),wall(3.429,-5.982),
            wall(2.881,-6.021),wall(2.114,-5.971),wall(1.814,-5.813),
            wall(1.691,-5.589),wall(1.691,FOOT-.5*RUN)]
    turn.extend(wall(1.691,FOOT+RUN*(i+.5),PIAZZA+(i+1)*RISE) for i in range(16))
    turn.extend(wall(x,y,HIGH) for x,y in
                ((1.691,1.63),(1.627,2.536),(1.359,2.883),(.691,2.913)))
    return dict(south_main=approach,south_turn=turn)


def install(st):
    p = Palette()
    flights(st,p)
    paving(st,p)
    wall(st,p)
    railing(st,p)
    doors(st,p)
    main_doors(st,p)
    cracks(st)


def verify():
    from mathutils import Matrix
    from survey_parts import tree
    sc,src = scene('31'),scene('01')
    bpy.context.view_layer.update()
    for name,n in ((OLD,752),(WEST,272),(DOORS,264),(MOUNTS,720)):
        require(name not in sc.objects and len(src.objects[name].data.vertices)==n,
                'Original southwest entrance '+name)
    def obj(k):
        return sc.objects[TAG+k]
    require(len(sc.objects[PORCH].data.vertices)==17804,'Porch or planter changed')
    require(len(obj('西南门旁原墙字位').data.vertices)==192 and
            len(obj('西南五窗原台及砖带').data.vertices)==48,'West wall retained parts')
    faces = [obj(n) for n in ('贴墙十六级','主门五级宽阶','贴墙十六级座浆',
             '主门五级宽阶座浆','门前斜切石坪','门右返墙及墙裙','斜边平台与下门圆柱',
             '右护墙与砖墙斜裙','折返铁栏与坡脚锚板','黄门亮窗与闭门器',
             '圆柱后红棕双扇门','墙根踏缝细草','西南门旁原墙字位','西南五窗原台及砖带',
             '六幅玻璃及三道通带','中四扇门五金','西南主门原框及内衬')]
    require(all(o.name not in src.objects for o in faces),'South landing in source')
    require(faces[0]['踏鼻数']==16 and faces[1]['踏鼻数']==5 and
            obj('折返铁栏与坡脚锚板')['铁栏立柱数']==11,'South nosings or ironwork')
    require(obj('中四扇门五金')['拉手数']==4 and
            len(obj('西南主门原框及内衬').data.vertices)==48,'South entrance frame')
    from gallery_forecourt import FLOOR
    bvh = tree(faces+[sc.objects[k] for k in (PORCH,HIGH_WINDOWS,TAG+FLOOR)],Matrix.Identity(4))
    for i in range(6):
        x = PANE_X+(i+.5)*PANE_W
        for j in range(7):
            z = PANE_BASE+PANE_H*(.108+j*.133)
            hit = bvh.ray_cast((x,118.35,z),(0.,1.,0.),.25)[0]
            require(hit and abs(hit.y-(118.544 if j%2 else 118.542))<.0003,
                    'South door film or glass '+str((i,j)))
    samples = []
    for i in range(16):
        samples.extend(world(x,FOOT+RUN*(i+.5),PIAZZA+(i+1)*RISE)
                       for x in (.255,1.035,2.097,3.096))
    for i in range(5):
        y = BASE+TREAD*(i+.5)
        for x in (EDGE+.183,-127.151,-124.611,xy(OUTSIDE,edge(y))[0]-.193):
            samples.append((x,y+PITCH*(x-EDGE),LOW+(i+1)*SMALL))
    samples.extend(world(x,y,z) for x,y,z in ((.414,2.893,HIGH),(.511,2.069,.263),
                                             (1.024,1.337,.263),(2.482,2.747,.263)))
    for x,y,z in samples:
        hit = bvh.ray_cast((x,y,z+.114),(0.,0.,-1.),.226)[0]
        require(hit is not None and abs(z-hit.z)<.008,'South floor '+str((x,y,z,hit)))
        head = bvh.ray_cast((x,y,z+.041),(0.,0.,1.),1.964)[0]
        require(head is None,'South clearance '+str((x,y,z,head)))
    return dict(wall=16,apron=5,posts=11,checks=len(samples),glass=6,pulls=4,
                slab_count=obj('门前斜切石坪')['石坪板数'])
