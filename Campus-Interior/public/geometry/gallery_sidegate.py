# SPDX-License-Identifier: GPL-3.0-or-later
"""The north entrance between the concert hall and the laboratory.

V37 168–186 s, the reverse view in V39 11–21 s and V40 10–12 s.
From the four-bay gallery the folding awning hides most of a flight of
four risers. A separate sloping walk runs along its west side. Keep the
movable canopy independent of both paths and of the folded one at the
hall's windows. All coordinates here are in the assembled scene 31.
"""
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from mathutils import Matrix, Vector

from kit import Shape, bpy, d, scene
from survey_parts import ball, beam, cuboid, grain, require, tree
from gallery_arcade import Z
from gallery_canopy import cloth
from gallery_fittings import TAG, _brick_colours, finish
from gallery_tablet import trefoil, triangulate
from gallery_terrace import ground_copy

LAND = '北出口·廊外平台与四级踏步'
GRADE = '北出口·斜坡与挡边'
RAIL = '北出口·坡道双排黑栏'
WAY = '北出口·混凝土路面及侧沟'
EDGES = '北出口·路缘及草地'
CANVAS = '北出口·红棚折篷'
FRAME = '北出口·红棚金属撑杆'
ROLLERS = '北出口·红棚万向轮'
MARK = '北出口·棚头印字'
RETURN = '北出口·北端砖墙和高窗'
TWO = '北出口·西侧两联宣传窗'
THREE = '北出口·东侧三联宣传窗'
POSTERS = '北出口·宣传栏画面'
BINS = '北出口·双箱与草侧设施'
TWISTS = '北出口·攀藤老干'
LEAVES = '北出口·攀藤与秋叶'
BORDER = '北出口·白干与树下草'
REAR = ('铝合金窗组.2471','铝合金窗组.2472')
DECK = 152.702
TOP,STEP,RISE = 153.781,.348,.164
FOOT = TOP+3*STEP
LOW = Z-4*RISE
LEFT,WEST,EAST = -98.075,-95.804,-85.595
RAILS = (-97.935,-96.045)
SLOPE,END = 154.758,159.962
TOE = .0751
EXPANSION = 159.165
NORTH = 156.13
HALL = -103.706
NOTE = ('连续影像反拍确认宽四级和西侧独立坡道。路缘、栏片和旧路高差依两侧现有标高折中，'
        '不作为工程放样。')
MOBILE = ('两端均见字样和折线，轮架有疏密。北口活动棚与双窗折棚分别建模。'
          '折数、展开量和折痕为取样时外观，可整组隐藏。')
PLANTS = ('影像可辨柱旁缠绕老藤、稀疏黄叶、白刷树干。种名、细枝和小叶为相近外形，'
          '本次以冬季可见疏密为准。')


def add(st,key,g,note=NOTE,move=False):
    ob = st.add('北出口折棚' if move else '直廊北出口',key,g,note=note)
    if move:
        ob['HZ2_可变陈设'] = True
    return ob


def mat(name,rgb,rough=.63,metal=0.,scale=0.,depth=.00043):
    m = finish('北出口·'+name,rgb,rough,metal)
    if scale:
        grain(m,scale,depth,.34)
    return m


def slab(g,edge,mat,base=None,thickness=None):
    """Convex XY footprint in CCW order, with a graded or pitched top."""
    if thickness is None:
        bottom = [(x,y,base) for x,y,z in edge]
    else:
        bottom = [(x,y,z-thickness) for x,y,z in edge]
    n = len(edge)
    fs = [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    fs += [(0,i+1,i) for i in range(1,n-1)]
    fs += [(n,n+i,n+i+1) for i in range(1,n-1)]
    g.solid(bottom+list(edge),fs,mat)


def course(g,a,b,y0,y1,z0,z1,m,base=None,thickness=None):
    slab(g,[(a,y0,z0),(b,y0,z0),(b,y1,z1),(a,y1,z1)],m,base,thickness)


# The original scatter includes trees on the old path and right in the
# footprint of the stair, mobile canopy and north return. Retain a local
# rear canopy on either side. The visible saplings and climbers below are
# independent close-view geometry. No source mesh or material is edited.
TREES = (
    ('香樟.033',-110.184,155.936,(-101.395,157.846,.178),.647,1.083),
    ('香樟.070',-99.307,153.874,None,0.,0.),
    ('香樟.071',-89.519,157.721,(-82.633,155.254,.232),.699,1.696),
    ('悬铃木.024',-104.239,157.781,None,0.,0.),
    ('悬铃木.025',-83.365,155.052,(-82.04,162.741,.167),.667,1.602),
    ('槭树.008',-86.965,152.640,None,0.,0.),
    ('悬铃木.027',-85.238,159.637,None,0.,0.),
    ('榉树.014',-93.850,153.601,None,0.,0.),
)


def originals():
    sc,old = scene('31'),scene('01')
    out = {}
    for name,nv in zip(REAR,(200,168)):
        ob = sc.objects[name]
        require(ob.name in old.objects and len(ob.data.vertices)==nv,
                'North return window variant '+name)
        out[name] = None
    for name,x,y,dst,size,heading in TREES:
        ob = sc.objects[name]
        q = ob.matrix_world.translation
        require(ob.name in old.objects and abs(q.x-x)<.004 and abs(q.y-y)<.004,
                'North tree moved '+name)
        out[name] = None
        if dst:
            moved = ground_copy(ob,dst,size,heading)
            moved.name = TAG+'北出口·树冠·'+name
            moved['HZ2_依据'] = PLANTS
            out[name] = moved
    name = '常绿阔叶.027'
    if name in sc.objects:
        ob = sc.objects[name]
        # The alternate crown detail levels have different vertex counts.
        p = sum((ob.matrix_world@Vector(q) for q in ob.bound_box),Vector((0.,0.,0.)))/8.
        require(name in old.objects and abs(p.x+96.06)<.32 and abs(p.y-159.59)<.32,
                'Evergreen at the foot of the ramp')
        out[name] = None
    return out



def stair(st):
    g = Shape()
    grout = mat('石板缝',(.137,.129,.118),.89)
    bed = mat('踏步芯',(.251,.212,.188),.83,scale=89.)
    riser = mat('深粉麻立面',(.246,.201,.188),.72,scale=174.,depth=.00097)
    colours = [mat('淡粉麻'+str(i),tuple(a*v for a in (.418,.363,.329)),.76,
                   scale=196.,depth=.00086) for i,v in enumerate((1.,.934,1.036,.962))]
    lip = mat('磨光小圆边',(.493,.436,.413),.52,scale=284.)
    strip = mat('踏面浅槽',(.249,.214,.193),.81)
    rng = Random(328)
    # Four rises, three intermediate treads. A short landing separates
    # the first edge from the line of the three gallery columns.
    cuboid(g,LEFT,DECK,.043,EAST,TOP,Z-.044,bed)
    for j in range(2):
        a,b = DECK+j*(TOP-DECK)/2,DECK+(j+1)*(TOP-DECK)/2
        for k in range(17):
            x0 = LEFT+k*(EAST-LEFT)/17
            x1 = LEFT+(k+1)*(EAST-LEFT)/17
            cuboid(g,x0+.0012,a+.001,Z-.044,x1-.0012,b-.001,Z,rng.choice(colours))
    for i in range(4):
        y = TOP+i*STEP
        z = Z-i*RISE
        if i:
            cuboid(g,WEST,y-STEP,.043,EAST,y,z-.044,bed)
        n = 12
        for k in range(n):
            x0 = WEST+k*(EAST-WEST)/n
            x1 = WEST+(k+1)*(EAST-WEST)/n
            a,b = x0+.0011,x1-.0011
            if i:
                cuboid(g,a,y-STEP+.001,z-.044,b,y-.001,z,rng.choice(colours))
                # Twin bush-hammered bands, slightly proud of the sawn slab.
                for gap in (.047,.063):
                    cuboid(g,a,y-gap-.003,z,b,y-gap+.003,z+.00038,strip)
            cuboid(g,a,y,z-RISE,b,y+.014,z-.044,riser)
            cuboid(g,a,y-.001,z-.044,b,y+.024,z-.003,rng.choice(colours))
            g.rod((a,y+.024,z-.006),(b,y+.024,z-.006),.006,lip,8)
            g.rod((a,y+.024,z-.041),(b,y+.024,z-.041),.003,lip,8)
            cuboid(g,a,y-.001,z-.003,b,y+.024,z,lip)
        cuboid(g,WEST,y-.001,z-RISE,EAST,y+.001,z-.044,grout)
    # Solid stone return on the garden side, with a shallow undercut foot.
    stone = mat('平阶边石',(.348,.292,.267),.762,scale=126.,depth=.0013)
    cuboid(g,EAST,TOP,.076,EAST+.524,FOOT+.137,Z-.037,stone)
    cuboid(g,EAST,TOP,Z-.037,EAST+.524,FOOT+.137,Z-.001,lip)
    cuboid(g,EAST-.013,FOOT+.137,LOW+.022,EAST+.53,FOOT+.17,Z-.004,stone)
    add(st,LAND,g)


def road_z(y):
    return LOW-(y-FOOT)*(LOW-.151)/(EXPANSION-FOOT)


# The older road turns obliquely here. Stop at its cement edging or
# expose the original narrow path, including its north continuation.
FLARE = (
    (WEST,159.707,.091),(-95.476,159.846,.09),(-95.2,159.982,.09),
    (-94.9,160.181,.09),(-94.43,160.537,.09),(-93.78,161.09,.09),
    (-92.752,161.952,.09),(-92.23,162.384,.09),(-91.46,163.012,.09),
    (-90.785,163.552,.09),(-90.442,163.824,.109),
)
# The 2.1 m existing walk, measured at y 161.13.
THROAT = 161.13
EDGE_E = -88.379
EAST_END = (EAST,167.756,.091)


def paving(st):
    g = Shape()
    grey = mat('路板灰',(.308,.291,.269),.768,scale=141.,depth=.00083)
    band = mat('路板扫纹',(.272,.256,.233),.783,scale=124.)
    base = mat('路板分缝',(.087,.082,.071),.944)
    slab_base = .041
    # Maintain a continuous substrate below all saw cuts.
    course(g,WEST,EAST,FOOT,EXPANSION,LOW-.011,.14,base,base=slab_base)
    for i in range(3):
        x0 = WEST+(EAST-WEST)*i/3
        x1 = WEST+(EAST-WEST)*(i+1)/3
        course(g,x0+.001,x1-.001,FOOT,EXPANSION-.001,LOW,road_z(EXPANSION-.001),
               grey if i!=1 else band,thickness=.011)
    def patch(*pts):
        slab(g,pts,grey,base=slab_base)
    def join(x):
        return (x,EXPANSION,.151)
    # Each tip touches the first curb by about 2 cm in plan. The top of
    # the old walk and its buried edge are retained, with no long overlay.
    for a,b in zip(FLARE,FLARE[1:]):
        patch(join(a[0]),join(b[0]),b,a)
    patch(join(FLARE[-1][0]),join(EDGE_E),(EDGE_E,THROAT,.108),
          (FLARE[-1][0],THROAT,.108))
    patch(join(EDGE_E),join(EAST),(EAST,160.211,.14),
          (EDGE_E,THROAT,.108))
    sweep = ((EAST,160.211,.14),EAST_END,(-86.01,167.32,.088),
             (-86.45,166.877,.088),(-86.91,166.483,.088),
             (-87.52,166.05,.088),(-88.022,165.68,.088),(-88.357,165.443,.11))
    for a,b in zip(sweep,sweep[1:]):
        patch((EDGE_E,THROAT,.108),a,b)
    add(st,WAY,g)


def turf(x,y):
    if x<WEST:
        return .231-.011*(y-153.)
    if y<EXPANSION:
        return road_z(y)+.066
    return .217-.0089*(y-EXPANSION)


def landscape(st):
    g = Shape()
    m = mat('冬草',(.148,.161,.067),.93,scale=103.,depth=.0026)
    n = mat('土壤',(.094,.067,.043),.95,scale=74.,depth=.0031)
    side = mat('草侧路缘',(.219,.207,.181),.82,scale=161.,depth=.0011)
    def lawn(a,b,c,h,l=None,r=None):
        a1,b1 = l if l is not None else a,r if r is not None else b
        pts = [(x,y,turf(x,y)) for x,y in ((a,c),(b,c),(b1,h),(a1,h))]
        slab(g,pts,m,base=-.086)
    # Edges in contact with the old road are set back from its first curb.
    lawn(HALL,LEFT,DECK,NORTH)
    limit = ((-111.6,157.532),(-105.74,157.786),(-105.32,157.814),
             (-100.36,158.439),(-99.84,158.51),(-99.27,158.64),(LEFT,158.994))
    for (x,a),(u,b) in zip(limit,limit[1:]):
        def turf_row(p,q):
            return [(v,y,turf(v,y)) for v,y in ((x,p),(u,q))]
        y = turf_row(a-.282,b-.282)
        slab(g,turf_row(NORTH,NORTH)+y[::-1],m,base=-.086)
        slab(g,y+[(u,b,.087),(x,a,.087)],m,base=-.086)
    lawn(EAST,-79.502,DECK,EXPANSION)
    lawn(EAST,-79.502,EXPANSION,160.211)
    lawn(EAST,-79.502,160.211,EAST_END[1])
    for a,b,start,last in ((EAST,EAST,FOOT+.17,160.211),
                           (EAST,EAST_END[0],160.211,EAST_END[1])):
        count = round((last-start)/.721)
        def edge(u):
            x,y = a+(b-a)*u,start+(last-start)*u
            return x,y,turf(x,y)+.018
        for k in range(count):
            left = edge((k+.001)/count)
            right = edge((k+.999)/count)
            x,y,z = left
            u,v,w = right
            slab(g,[(x-.002,y,z),(x+.127,y,z),(u+.127,v,w),(u-.002,v,w)],side,base=.054)
    # Small dark soil circles are inset into the moss beneath each tree.
    for _,_,_,dst,_,_ in TREES:
        if dst:
            x,y,_ = dst
            z = turf(x,y)
            g.rod((x,y,z-.028),(x,y,z+.004),.339,n,22,.318)
    add(st,EDGES,g,PLANTS)



def grade(y):
    return Z+(TOE-Z)*max(0.,min(1.,(y-SLOPE)/(END-SLOPE)))


def slope(st):
    g = Shape()
    sand = mat('坡面浅砾',(.374,.329,.292),.821,scale=229.,depth=.00121)
    broken = mat('坡缝',(.136,.118,.102),.818)
    bank = mat('坡墙',(.307,.257,.224),.752,scale=122.,depth=.00079)
    quartz = mat('压顶石',(.466,.428,.396),.683,scale=163.,depth=.00064)
    lines = (TOP,SLOPE,155.937,157.236,158.503,END)
    for i,(a,b) in enumerate(zip(lines,lines[1:])):
        z,w = grade(a),grade(b)
        course(g,LEFT+.117,WEST-.117,a,b,z-.012,w-.012,broken,base=.013)
        u = a if not i else a+.001
        v = b if b==END else b-.001
        course(g,LEFT+.151,WEST-.151,u,v,grade(u),grade(v),sand,thickness=.0121)
        for x,side in ((WEST,1.),(LEFT,-1.)):
            # The outer walls remain visible above the adjoining paving.
            l,r = sorted((x,x-side*.117))
            course(g,l,r,a,b,z-.041,w-.041,bank,base=.009)
            l,r = sorted((x+.013*side,x-side*.151))
            course(g,l,r,u,v,grade(u)+.002,grade(v)+.002,quartz,thickness=.043)
    add(st,GRADE,g)


def railing(st):
    g = Shape()
    iron = mat('黑漆栏片',(.019,.018,.026),.468,.469)
    foot = mat('黑漆底板',(.046,.038,.041),.582,.299)
    bolt = mat('底脚钉',(.227,.203,.193),.343,.56)
    leaf = mat('绿叶纹',(.028,.109,.071),.526,.224)
    axes = (153.642,SLOPE,156.058,157.35,158.65,159.879)
    for row,x in enumerate(RAILS):
        for y in axes:
            z = grade(y)
            g.box(x,y,z+.615,.095,.095,1.24,iron)
            g.box(x,y,z+1.243,.104,.104,.022,foot)
            g.box(x,y,z+1.259,.088,.088,.011,iron)
            course(g,x-.079,x+.079,y-.083,y+.083,grade(y-.083)+.016,
                   grade(y+.083)+.016,foot,thickness=.015)
            for s in (-1.,1.):
                for t in (-1.,1.):
                    p,q = x+s*.054,y+t*.056
                    a = grade(q)+.014
                    g.rod((p,q,a),(p,q,a+.009),.008,bolt,6)
        for i,(a,b) in enumerate(zip(axes,axes[1:])):
            for h,w,v in ((.108,.034,.034),(.878,.046,.036),
                          (1.106,.053,.044),(.807,.032,.028)):
                l = x+(.061 if row==0 else -.061) if h==.807 else x
                beam(g,(l,a,grade(a)+h),(l,b,grade(b)+h),w,v,iron,across=(1.,0.,0.))
            for y in (a+.055,b-.055):
                g.box(x+(.043 if row==0 else -.043),y,grade(y)+.807,.08,.034,.028,foot)
            n = 7 if i==0 else 8
            for k in range(1,n+1):
                y = a+(b-a)*k/(n+1)
                g.box(x,y,grade(y)+.49,.028,.027,.766,iron)
            # In the side view the triple leaves fit between the two
            # upper flats. Rotate the cast relief along the Y axis.
            for t in (.29,.71):
                y = a+t*(b-a)
                z = grade(y)+.991
                start = len(g.verts)
                trefoil(g,0.,0.,0.,.26,leaf)
                for k in range(start,len(g.verts)):
                    u,v,w = g.verts[k]
                    g.verts[k] = (x-v,y+u,z+w+grade(y+u)-grade(y))
                g.box(x,y,z-.088,.016,.036,.026,iron)
    add(st,RAIL,g,'反拍可见单独的西侧斜坡，双扶栏有内侧附加横杆和三叶栏花。净距和折坡点据两端影像拟合。')



# V37 168.6, 180.85, 181.35 s. The collars are closer together at
# both ends than in the stretched middle. No constant accordion pitch.
BAYS = (0.,.135,.269,.517,.749,1.026,1.286,1.563,1.843,2.171,2.493,
        2.817,3.172,3.538,3.914,4.257,4.609,4.971,5.282,5.504,5.662,5.819)
FRONT = 154.936
SPAN = 1.734
WIDTH = SPAN+.067


def wing(y):
    a = (y-FRONT)/BAYS[-1]
    return -93.727+.093*sin(tau*a*.763)-.092*a


def wheel_z(x,y):
    if y<EXPANSION:
        return road_z(y)
    for a,b in zip(FLARE,FLARE[1:]):
        if a[0]<=x<=b[0]:
            limit = a[1]+(x-a[0])*(b[1]-a[1])/(b[0]-a[0])
            if y>=limit:
                # Last wheels on the original northern sidewalk.
                return .074
            u = (x-a[0])/(b[0]-a[0])
            t = y-EXPANSION-u*(b[1]-EXPANSION)
            if t<=0:
                return .151+(b[2]-.151)*(y-EXPANSION)/(b[1]-EXPANSION)
            return .151+u*(b[2]-.151)+t*(a[2]-.151)/(a[1]-EXPANSION)
    raise ValueError('Folding canopy outside the apron')


def crest(y,t):
    a = wheel_z(wing(y)+SPAN,y)
    b = wheel_z(wing(y)-SPAN,y)
    return a*(.5+t*.5)+b*(.5-t*.5)+2.951+.405*(1.-t*t)


def tent_y(v):
    u = v*(len(BAYS)-1)
    i = min(int(u),len(BAYS)-2)
    return FRONT+BAYS[i]+(u-i)*(BAYS[i+1]-BAYS[i])


def canvas(st):
    g = Shape()
    red = mat('正红折篷',(.459,.013,.029),.638,scale=399.,depth=.00024)
    deep = mat('暗红帘',(.331,.007,.019),.678,scale=416.,depth=.00027)
    edge = mat('篷布包带',(.548,.035,.047),.604,scale=374.,depth=.00024)
    n = len(BAYS)-1
    def roof(u,v):
        t,y = 2.*u-1.,tent_y(v)
        p = n*v
        drape = sin(pi*p)**2
        z = crest(y,t)-(.102+.106*(1.-t*t)+.036*sin(17.*t+8.*p))*drape
        return wing(y)+WIDTH*t,y,z
    cloth(g,red,roof,30,6*n,(0.,0.,-.009))
    for sign in (-1.,1.):
        def skirt(u,v,side=sign):
            r = u if side<0 else 1.-u
            ox,y,oz = roof((side+1.)*.5,r)
            k = n*r
            ridges = sin(pi*k+.53*sin(k*1.83)*v)**2
            x = ox+side*(.057*v+.144*ridges*sin(v*1.72)+.025*sin(14.*k+v)*v)
            sag = .466+.061*sin(2.41*k)+.038*cos(12.*k)+.082*ridges
            z = oz-v*sag-.032*sin(7.*k+3.*v)*v
            return x,y,z
        cloth(g,red,skirt,n*6,6,(-.007*sign,0.,0.))
        y = FRONT+(BAYS[-1] if sign>0 else 0.)
        a = wing(y)
        line = crest(y,0.)-.648
        def header(u,v):
            t = sign*(2.*u-1.)
            z = crest(y,t)
            return a+t*WIDTH,y+sign*.073,(1.-v)*z+v*line
        cloth(g,deep,header,52,4,(0.,-sign*.008,0.))
        def pelmet(u,v):
            t = sign*(2.*u-1.)
            fold = sin(19.*pi*u+v)+.56*cos(37.*pi*u-3.*v)
            x = a+WIDTH*t*(1.-.022*v**4)
            q = y+sign*(.05-.147*v**3+.045*fold*sin(v*pi))
            return x,q,line+.027-v*(.284+.109*t*t+.045*fold)
        cloth(g,red,pelmet,98,7,(0.,-sign*.007,0.))
        g.rod((a-WIDTH,y+sign*.073,line),(a+WIDTH,y+sign*.073,line),.009,edge,10)
        for v in range(30):
            l,r = (2.*k/30-1. for k in (v,v+1))
            g.rod((a+l*WIDTH,y+sign*.073,crest(y,l)),
                  (a+r*WIDTH,y+sign*.073,crest(y,r)),.0085,edge,7)
        # Fascia turns back to the first rib instead of leaving a slit.
        def seam(u,v):
            t = sign*(2.*u-1.)
            return a+t*WIDTH,y+sign*.073*v,crest(y,t)
        cloth(g,red,seam,40,1,(0.,0.,-.009))
        for side in (-1.,1.):
            def turn(u,v):
                start = 1. if sign*side<0. else 0.
                p = Vector(skirt(start,v,side))
                end = Vector((a+side*WIDTH,y+sign*.073,
                              (1.-v)*crest(y,side)+v*(line-.19)))
                return p.lerp(end,u if start else 1.-u)
            cloth(g,red,turn,2,6,(-.006*side,0.,0.))
    for i in range(n+1):
        y = FRONT+BAYS[i]
        for s in (-1.,1.):
            g.rod((wing(y)+s*(WIDTH+.054),y,crest(y,s)-.425),
                  (wing(y)+s*WIDTH,y,crest(y,s)),.0067,edge,8)
    add(st,CANVAS,g,MOBILE,True)


def structure(st):
    main,shoe = Shape(),Shape()
    alloy = mat('篷杆银漆',(.261,.274,.291),.43,.58)
    dark = mat('销轴旧铁',(.167,.132,.106),.471,.53)
    lip = mat('包箍',(.356,.376,.397),.342,.65)
    rim = mat('轮毂',(.279,.202,.091),.49,.57)
    rust = mat('轮架',(.214,.102,.052),.57,.49,183.)
    rubber = mat('米灰轮',(.392,.319,.218),.704)
    last = {}
    for i,offset in enumerate(BAYS):
        y = FRONT+offset
        mid = wing(y)
        for sign in (-1.,1.):
            x = mid+SPAN*sign
            z = wheel_z(x,y)
            main.rod((x,y,z+.127),(x,y,crest(y,sign)-.019),.038,alloy,12)
            for h in (.151,.774,1.598,2.371):
                main.rod((x,y,z+h-.007),(x,y,z+h+.011),.044,lip,14)
                main.rod((x,y,z+h-.009),(x,y,z+h-.006),.044,dark,14)
            if i:
                l,b,c = last[sign]
                for k,(a,h) in enumerate(((.795,2.431),(2.431,.795))):
                    shift = (.048+.018*k)*sign*(-1 if i%2 else 1)
                    beam(main,(l+shift,b,c+a),(x+shift,y,z+h),.016,.032,alloy,across=(1.,0.,0.))
                q = (l+x)*.5+sign*.057*(-1 if i%2 else 1)
                p = (b+y)*.5
                v = (z+c)*.5+1.613
                main.rod((q-.022,p,v),(q+.022,p,v),.016,dark,8)
                for q,v in ((x,z+.795),(x,z+2.431)):
                    main.rod((q-.075,y,v),(q+.075,y,v),.012,dark,8)
            last[sign]=(x,y,z)
            # Individual swivel cages. Their contact patches follow both
            # the pitched apron and the last stretch of the old sidewalk.
            dy = .024*cos(1.22*i+sign*.74)
            # The lowest facet of the 20-sided tyre is a chord.
            z0 = wheel_z(x,y+dy)+.05716
            shoe.rod((x,y,z+.089),(x,y,z+.156),.027,rust,12)
            shoe.rod((x,y,z+.109),(x,y,z+.124),.058,lip,14)
            for side in (-1,1):
                q = x+side*.027
                beam(shoe,(q,y+dy,z0),(q,y,z+.119),.011,.044,rust,across=(1.,0.,0.))
                shoe.rod((q-.009,y+dy,z0),(q+.009,y+dy,z0),.014,dark,8)
            for r,w,m in ((.058,.019,rubber),(.039,.022,rim)):
                shoe.rod((x-w,y+dy,z0),(x+w,y+dy,z0),r,m,20)
        for k in range(16):
            a,b = k/8.-1.,(k+1)/8.-1.
            main.rod((mid+SPAN*a,y,crest(y,a)-.027),
                     (mid+SPAN*b,y,crest(y,b)-.027),.018,alloy,8)
    add(st,FRAME,main,MOBILE,True)
    add(st,ROLLERS,shoe,MOBILE,True)


def imprint(st):
    g = Shape()
    pale = mat('绢印旧白',(.668,.571,.533),.681)
    pts,rings = [],[]
    for row in STAMP:
        rings.append(list(range(len(pts),len(pts)+len(row)//2)))
        pts.extend(zip(row[::2],row[1::2]))
    n = len(pts)
    fs = []
    for tri,mask in triangulate(pts,rings):
        if len(mask)%2:
            fs.extend((tri,tuple(n+j for j in reversed(tri))))
    for row in rings:
        fs.extend((v,k,n+k,n+v) for k,v in zip(row,row[1:]+row[:1]))
    for s in (-1.,1.):
        y = FRONT+(BAYS[-1] if s>0 else 0.)
        top = crest(y,0.)
        vs = [(wing(y)-s*(u/4.-379.)/348.,y+s*a,top-.051-v/1392.)
              for a in (.073,.074) for u,v in pts]
        g.solid(vs,fs,pale)
    add(st,MARK,g,'两面校名、徽形沿可见轮廓提取。小号副行仅留风化墨迹。',True)


def tent(st):
    canvas(st)
    structure(st)
    imprint(st)



WALL_W = -111.60
SLOTS = (-109.869,-108.782,-106.184,-105.104)
SLOT_W = .326
SLOT_LO,SLOT_HI = 3.957,4.434


def return_wall(st):
    g = Shape()
    joint,bricks = _brick_colours()
    rng = Random(1601)
    plinth = mat('砖墙基座',(.294,.239,.215),.724,scale=141.)
    band = mat('腰线深灰',(.164,.141,.118),.661,scale=161.)
    edge = mat('腰线亮沿',(.447,.376,.322),.591,scale=153.)
    plaster = mat('压顶白砂',(.504,.456,.402),.748,scale=101.)
    membrane = mat('附翼灰顶',(.234,.224,.204),.79,scale=111.)
    void = mat('高窗暗腔',(.026,.03,.031),.819)
    rim = mat('百叶灰框',(.303,.305,.306),.372,.491)
    metal = mat('百叶片',(.111,.125,.133),.571,.414)
    glass = mat('磨砂小窗',(.062,.092,.11),.287,.369)
    # Fit to the north face of the old wing and leave the lobby behind
    # it clear. The end of the four-bay brick skin is at y = 152.621.
    for x0,x1,y0,y1 in ((HALL-.22,HALL,152.702,NORTH),
                         (WALL_W,HALL-.22,NORTH-.22,NORTH),
                         (WALL_W,WALL_W+.22,151.8813,NORTH-.22)):
        cuboid(g,x0,y0,.061,x1,y1,1.041,plinth)
    cuboid(g,HALL-.22,151.8813,.061,HALL-.078,152.702,.769,plinth)
    cuboid(g,HALL-.22,151.8813,.769,HALL-.118,152.621,5.69,joint)
    cuboid(g,HALL-.22,152.621,.769,HALL-.078,152.702,1.041,plinth)
    cuboid(g,WALL_W,151.8813,1.041,WALL_W+.22,NORTH-.22,5.69,joint)
    for z,h,q,m in ((.907,.031,.038,band),(.943,.035,.025,edge),
                    (.983,.014,.034,band),(1.012,.029,.045,edge)):
        cuboid(g,HALL,152.621,z,HALL+q,NORTH+q,z+h,m)
        cuboid(g,WALL_W-q,NORTH,z,HALL,NORTH+q,z+h,m)
        cuboid(g,WALL_W-q,151.8813,z,WALL_W,NORTH,z+h,m)

    # Use real returns and the same bond and firing colours as the
    # entrance. Divide the backing at the four measured high openings.
    def brick(a,b,z,h,north):
        if north:
            cuboid(g,a,NORTH-.22,z,b,NORTH-.006,h,joint)
        else:
            cuboid(g,HALL-.22,a,z,HALL-.006,b,h,joint)
        count = max(1,round((h-z)/.059))
        dt = (h-z)/count
        for row in range(count):
            height = z+(row+.5)*dt
            pin = WALL_W if north else 147.873
            pitch = .237
            k = a-(a-pin)%pitch-.5*pitch*(round((height-1.041)/.059)%2)
            while k<b-.008:
                l,r = max(a,k),min(b,k+pitch)
                if r-l>.011:
                    depth = rng.uniform(.011,.013)
                    if north:
                        g.box((l+r)*.5,NORTH-.001,height,r-l-.0046,depth,
                              dt-.0045,rng.choice(bricks))
                    else:
                        g.box(HALL-.001,(l+r)*.5,height,depth,r-l-.0046,
                              dt-.0045,rng.choice(bricks))
                k += pitch
    brick(152.621,NORTH-.22,1.041,5.69,False)
    # Continue the east face around the 22 cm north corner.
    for i in range(79):
        h = (5.69-1.041)/79.
        g.box(HALL+.0005,NORTH-.111,1.041+(i+.5)*h,.009,.215,h-.0045,rng.choice(bricks))
    brick(WALL_W,HALL,1.041,SLOT_LO,True)
    brick(WALL_W,HALL,SLOT_HI,5.69,True)
    left = WALL_W
    for x in SLOTS:
        l,r = x-SLOT_W,x+SLOT_W
        brick(left,l,SLOT_LO,SLOT_HI,True)
        left = r
        mid = (SLOT_LO+SLOT_HI)*.5
        cuboid(g,l,NORTH-.211,SLOT_LO,r,NORTH-.204,SLOT_HI,void)
        for k in (l+.018,x,r-.018):
            g.box(k,NORTH-.063,mid,.036,.083,SLOT_HI-SLOT_LO,rim)
        for z in (SLOT_LO+.018,SLOT_HI-.018):
            g.box(x,NORTH-.063,z,.579,.081,.036,rim)
        cuboid(g,x+.018,NORTH-.069,SLOT_LO+.036,r-.036,NORTH-.063,SLOT_HI-.036,glass)
        for j in range(6):
            z = SLOT_LO+.062+j*.068
            beam(g,(l+.036,NORTH-.044,z),(x-.02,NORTH-.044,z),.058,.021,
                 metal,across=(0,.558,-.83))
        cuboid(g,l-.012,NORTH-.19,SLOT_LO-.021,r+.012,NORTH+.029,SLOT_LO,edge)
    brick(left,HALL,SLOT_LO,SLOT_HI,True)
    # A single return across the old fascia. No second north wall or
    # copy of the existing hall is made.
    cuboid(g,WALL_W,151.9761,5.69,HALL,NORTH,5.822,membrane)
    for z,h,out,m in ((5.677,.106,.087,plaster),(5.811,.039,.051,band),
                      (5.85,.474,.019,plaster),(6.324,.078,.072,edge)):
        cuboid(g,WALL_W-out,NORTH-.152,z,HALL+out,NORTH+out,z+h,m)
        for x in (WALL_W-out,HALL-.152):
            cuboid(g,x,151.9761,z,x+.152+out,NORTH-.152,z+h,m)
    add(st,RETURN,g,'V37 门右可见红砖返墙，V40 反向可辨两对高位百叶。北端按旧路让位，'
                  '原墙内侧、门厅和邻楼不随此处外墙改动。')



NOTICES = TAG+'北出口·宣传栏排版'
DISPLAY_UV = '宣传窗图幅'
# Facing sign, post line, first post, pitch, bay count, bottom and top.
BOARDS = ((1.,-98.714,153.452,2.561,2,1.176,2.632),
          (-1.,-84.521,158.638,3.021,3,1.162,2.818))


def poster_material():
    """Five newly laid-out exhibits. No photo, portrait or third-party font."""
    from gallery_surface import Finish
    data = np.ones((432,4040,4),dtype='f')
    red = (.481,.021,.046)
    dark = (.075,.063,.057)
    cream = (.784,.732,.636)
    rng = Random(2197)
    v,u = np.mgrid[:424,:800].astype('f')+.5

    def title(rows,tint,dx=0.,dy=0.,scale=1.):
        # Odd/even rasterisation of measured display lettering.
        spans = {}
        for row in rows:
            pts = [(x*scale+dx,y*scale+dy) for x,y in zip(row[::2],row[1::2])]
            for (x,y),(a,b) in zip(pts,pts[1:]+pts[:1]):
                if y==b:
                    continue
                if y>b:
                    x,y,a,b = a,b,x,y
                for k in range(round(y),round(b)):
                    spans.setdefault(k,[]).append(x+(a-x)*(k+.5-y)/(b-y))
        for k,positions in spans.items():
            positions.sort()
            if 0<=k<424:
                for l,r in zip(positions[::2],positions[1::2]):
                    card[k,max(0,round(l-.35)):max(0,round(r+.35))] = tint

    def lines(x,y,w,n,step=8):
        for k in range(n):
            if k%6==5:
                y += 3
            right = x+w-rng.randint(0,w//4 if k%5==4 else w//10)
            for i in range(x,right-4,6):
                ink = rng.uniform(.154,.399)
                card[y:y+rng.randint(2,4),i:i+rng.randint(3,5)] = (ink,ink*.92,ink*.899)
            y += step

    def disk(x,y,r,tint,squash=1.):
        card[(u-x)**2+((v-y)*squash)**2<r*r] = tint

    for j in range(5):
        card = data[4:-4,4+808*j:804+808*j,:3][::-1]
        card[:] = cream
        if j==0:
            # Warm leaf sprays framing the large red slogan.
            for x,y in ((-.027,1.018),(.113,-.15),(.965,1.137),(1.08,.23)):
                for k in range(9):
                    r = rng.uniform(.096,.255)
                    t = rng.uniform(0.,tau)
                    dx,dy = u/800.-x,v/424.-y
                    a,b = dx*cos(t)+dy*sin(t),-dx*sin(t)+dy*cos(t)
                    mask = ((a-r)**2/(r*.796)**2+b*b/.00151<1.)
                    card[mask] = rng.choice(((.755,.453,.194),(.739,.371,.261),(.686,.529,.234)))
            title(RELAX,(.465,.117,.091),2.,4.)
            title(RELAX,red)
            lines(485,47,135,2,14)
        elif j==1:
            # Ranks of coloured pictograms separated by gold rules.
            title(HEALTH,dark,7.,0.,.974)
            blue = (.122,.353,.395)
            shades = ((.41,.564,.241),(.197,.506,.574),(.708,.296,.159),
                      (.702,.507,.167),(.187,.405,.587))
            for x in (77,133):
                disk(x,54,24,blue)
                disk(x,54,19,cream)
            card[51:56,100:111] = blue
            lines(32,154,128,7)
            lines(29,340,133,5)
            for k,y in enumerate((136,241)):
                card[y-16:y-7,185:767] = (.677,.397,.073)
                card[y+63:y+69,178:778] = (.671,.433,.124)
                for b in range(5):
                    x = 201+b*111
                    card[y:y+60,x:x+100] = shades[(k+b)%5]
                    disk(x+50,y+20,14,cream)
                    disk(x+50,y+20,8,blue)
                    lines(x+16,y+42,75,1)
                lines(253,y+76,474,1)
            for i in range(7):
                disk(221+79*i,367,30,shades[(i+1)%5])
                disk(221+79*i,367,23,cream)
            lines(229,362,473,2)
        else:
            stream = v>378.+13.*np.sin(u*.011)+6.*np.cos(u*.023)
            card[stream] = red
            card[v>407.+7.*np.sin(u*.021)] = (.563,.036,.045)
            card[v<44.+23.*np.sin(u*.028+1.379)] = (.563,.039,.063)
            for k in range(5):
                disk(698,43,119-k*21,((.719,.317,.118),(.8,.531,.222))[k%2],2.16)
            if j==4:
                card[:69,174:] = np.where((u[:69,174:]>611.)[:,:,None],
                                          card[:69,174:],cream)
                title(EDUCATION,red)
                lines(147,284,502,4,12)
            else:
                card[41:83,77:728] = cream
                offset = 199
                for i,(x,y,w) in enumerate(((280,76,274),(101,134,603),(313,195,207))):
                    shift = (8.,18.,16.)[i]
                    sub = [loop for loop in EDUCATION if y<=loop[1]<=y+56]
                    title(sub,red,offset-x*.44,52-y*.44,.44)
                    offset += w*.44+shift
                for k in range(3):
                    x = 43+243*k
                    if j==2 and k==1:
                        disk(391,243,63,(.715,.236,.124),1.64)
                        disk(353,255,42,cream,1.61)
                        continue
                    card[102:112,x:x+185] = red
                    lines(x,126,216,22,10)
        data[:,808*j:808*j+4,:3] = data[:,808*j+4:808*j+5,:3]
        data[:,808*j+804:808*j+808,:3] = data[:,808*j+803:808*j+804,:3]
    require(NOTICES not in d.images,'Duplicate notice image')
    image = d.images.new(NOTICES,width=4040,height=432,alpha=False,float_buffer=False)
    image.colorspace_settings.name = 'Non-Color'
    image.pixels.foreach_set(data.ravel())
    image.update()
    image.pack()
    f = Finish('北出口·栏内纸张',(.633,.571,.528),.699)
    tex = f.node('TexImage')
    tex.image = image
    coord = f.node('UVMap')
    coord.uv_map = DISPLAY_UV
    f.t.links.new(coord.outputs[0],tex.inputs[0])
    f.set('Base Color',tex.outputs[0])
    return f.ready()


def windows(st):
    paper = Shape()
    art = poster_material()
    coords = []
    steel = mat('栏柱孔雀绿',(.012,.233,.197),.449,.346,214.)
    amber = mat('宣传窗包边',(.619,.288,.082),.483,.312,114.)
    edge = mat('宣传窗白边',(.646,.527,.384),.468,.228)
    lip = mat('宣传窗内压边',(.084,.057,.034),.593)
    sign = mat('单面栏底',(.013,.126,.088),.63)
    chrome = mat('栏窗支耳',(.289,.318,.268),.41,.391)
    glass = finish('北出口·透明展窗',(.379,.51,.519),.132,.118,.034)
    roof = finish('北出口·绿棚半透顶',(.454,.532,.483),.456,.154,.548)
    note = ('两联、三联宣传窗按反打影像定向。保留标题轮廓、色块与栏线。'
            '细读内容和人物图版用匿名图示代替，不记录原始展品。')
    idx = 0
    for s,x,a,step,n,lo,hi in BOARDS:
        g = Shape()
        top = hi+.469
        for k in range(n+1):
            y = a+k*step
            z = turf(x,y)-.02
            cuboid(g,x-.044,y-.041,z,x+.044,y+.041,top-.198,steel)
            if k==n:
                g.box(x-s*.072,y,z+.153,.081,.126,.334,steel)
            points = [(x+s*.23*(1.-cos(t*pi/16)),y,top-.198+.198*sin(t*pi/16))
                      for t in range(9)]
            points.append((x+s*.778,y,top+.046))
            for l,r in zip(points,points[1:]):
                beam(g,l,r,.082,.094,steel,across=(0.,1.,0.))
            for dz in (lo+.142,hi-.141):
                g.rod((x,y-.086,dz),(x,y+.086,dz),.019,chrome,12)
        for xx,zz in ((.74,.046),(.294,.002)):
            g.box(x+s*xx,a+.5*n*step,top+zz,.064,n*step+.102,.098,steel)
        for k in range(n):
            y = a+k*step
            pts = [(x+s*u,h,top+.045+u*.058)
                   for u,h in ((-.081,y-.043),(.816,y-.043),(.816,y+step+.043),(-.081,y+step+.043))]
            slab(g,pts if s>0 else pts[::-1],roof,thickness=.018)
            mid = y+.5*step
            half = .5*step-.058
            def corners(inset):
                l,r,b,t = -half+inset,half-inset,lo+inset,hi-inset
                radius = max(.007,.116-inset)
                points = [(r,b)]
                points.extend((r-radius+radius*cos(i*pi/16),t-radius+radius*sin(i*pi/16))
                              for i in range(9))
                points.append((l,t))
                points.extend((l+radius-radius*cos(i*pi/16),b+radius-radius*sin(i*pi/16))
                              for i in range(9))
                return points
            def ring(coords,depth):
                return [(x+s*depth,mid+s*u,z) for u,z in coords]
            def mould(i,j,b,f,m):
                outer,inner = corners(i),corners(j)
                count = len(outer)
                points = ring(outer,b)+ring(outer,f)+ring(inner,f)+ring(inner,b)
                fs = []
                for h in range(4):
                    p,q = count*h,count*((h+1)%4)
                    for r in range(count):
                        t = (r+1)%count
                        fs.append((p+r,p+t,q+t,q+r))
                g.solid(points,fs,m)
            c = corners(.0)
            g.shell(ring(c,-.045),ring(c,-.033),sign)
            mould(.0,.062,-.033,.062,amber)
            mould(.062,.068,-.031,.03,lip)
            mould(.059,.062,.062,.064,edge)
            c = corners(.068)
            g.shell(ring(c,.008),ring(c,.013),glass)
            paper.shell(ring(c,-.033),ring(c,-.030),art)
            for _ in range(2):
                for u,z in c:
                    coords.append(((idx*808+4.+800.*(.5+.5*u/(half-.068)))/4040.,
                                   (4.+424.*(z-lo-.068)/(hi-lo-.136))/432.))
            idx += 1
        add(st,TWO if n==2 else THREE,g,note)
    ob = add(st,POSTERS,paper,note)
    uv = ob.data.uv_layers.new(name=DISPLAY_UV)
    uv.data.foreach_set('uv',[v for loop in ob.data.loops for v in coords[loop.vertex_index]])



BIN_X,BIN_Y = -98.382,158.276
GRATE_X,GRATE_Y = -97.934,161.224


def bins(st):
    from gallery_iron import grate
    g = Shape()
    x,y = BIN_X,BIN_Y
    z = turf(x,y)-.009
    steel = mat('灰钢双箱',(.025,.032,.049),.429,.338,238.)
    edge = mat('灰钢折边',(.058,.067,.089),.379,.456)
    blue = mat('可回收桶',(.021,.107,.391),.521,.284)
    ash = mat('其他垃圾桶',(.06,.072,.091),.536,.352)
    void = mat('投放口衬',(.008,.009,.011),.97)
    legend = mat('分类标白',(.632,.657,.684),.632)
    pair = mat('阀箱漆绿',(.047,.094,.057),.618,.196)
    # One sloped rain lip, two independent metal liners and doors.
    g.box(x,y,z+.052,.45,.797,.081,steel)
    g.box(x-.211,y,z+.564,.031,.783,1.017,steel)
    for s in (-1,1):
        strip = [(x-.224,z+.02),(x+.226,z+.02),(x+.226,z+1.019),
                 (x-.126,z+1.128),(x-.224,z+1.128)]
        cy = y+s*.393
        g.shell([(p,cy+.011,w) for p,w in strip],[(p,cy-.011,w) for p,w in strip],steel)
        k = y+s*.191
        paint = blue if s<0 else ash
        g.box(x-.018,k,z+.447,.341,.365,.698,void)
        g.box(x-.004,k,z+.799,.356,.355,.022,edge)
        g.box(x+.006,k,z+.811,.305,.323,.009,void)
        g.box(x+.212,k,z+.431,.024,.362,.712,paint)
        for i in (-1,1):
            g.box(x+.227,k+i*.124,z+.171,.005,.028,.021,edge)
        # White collection symbols and the blocks of small print.
        def stroke(a,b,h=.008):
            beam(g,(x+.226,k+a[0],z+a[1]),(x+.226,k+b[0],z+b[1]),.003,h,
                 legend,across=(1.,0.,0.))
        if s<0:
            for i in range(3):
                a = tau*i/3.+pi/2.
                def rot(u,v):
                    return u*cos(a)-v*sin(a),.647+u*sin(a)+v*cos(a)
                stroke(rot(.055,.037),rot(.055,-.059),.013)
                stroke(rot(.055,-.059),rot(.037,-.026),.011)
                stroke(rot(.055,-.059),rot(.074,-.027),.011)
        else:
            for a,b in (((-.044,.689),(-.028,.595)),((.044,.689),(.028,.595)),
                        ((-.028,.595),(.028,.595)),((-.052,.703),(.052,.703)),
                        ((-.021,.716),(.021,.716))):
                stroke(a,b)
        for a in range(4):
            g.box(x+.226,k+(a-1.5)*.045,z+.523,.003,.026,.012,legend)
        for a in range(3):
            u = k+.09*(a-1)
            for h in (.326,.411):
                stroke((u-.023,h-.021),(u+.023,h-.021),.004)
                stroke((u-.023,h+.021),(u+.023,h+.021),.004)
                stroke((u-.023,h-.021),(u-.023,h+.021),.004)
                stroke((u+.023,h-.021),(u+.023,h+.021),.004)
        g.box(x+.226,k,z+.228,.003,.196,.006,legend)
    g.box(x+.211,y,z+.438,.025,.018,.741,steel)
    g.box(x+.206,y,z+.792,.039,.779,.024,steel)
    beam(g,(x-.142,y,z+1.105),(x+.242,y,z+1.003),.768,.026,edge,across=(0.,1.,0.))
    g.box(x+.223,y,z+.996,.048,.801,.038,steel)
    g.box(x-.177,y,z+1.102,.091,.777,.024,steel)
    # Round cap and the small hose point on the lawn in the reverse view.
    u,v = -99.858,157.978
    b = turf(u,v)
    g.rod((u,v,b-.011),(u,v,b+.379),.099,pair,22)
    for h in (.297,.374):
        g.rod((u,v,b+h),(u,v,b+h+.019),.118,pair,22)
    u,v = -100.562,158.069
    b = turf(u,v)
    g.rod((u,v,b-.027),(u,v,b+.18),.024,steel,12)
    g.rod((u,v,b+.184),(u+.122,v,b+.184),.019,pair,12)
    g.rod((u+.122,v,b+.139),(u+.122,v,b+.192),.018,pair,10)
    g.box(u+.02,v,b+.216,.088,.024,.013,edge)
    # Reuse the casting along the first unpainted strip of the old road.
    start = len(g.verts)
    grate(g)
    for k in range(start,len(g.verts)):
        a,b,c = g.verts[k]
        g.verts[k] = (GRATE_X+.958*a-.287*b,GRATE_Y+.287*a+.958*b,.0101+c)
    add(st,BINS,g,'V39 近景双投口、蓝灰箱门和黑色雨帽。V40 反拍可见草地小立管与路篦。'
                  '分类标为简化符号，井位按旧路标线向车道内调整。')



UP = Vector((0.,0.,1.))


def azimuth(angle):
    return Vector((cos(angle),sin(angle),0.))


def stalk(g,nodes,r0,r1,tint,sides=7,steps=3,chalk=None,twist=0.):
    """A tapered sweep with a parallel-transport frame on the winding stem."""
    points = list(map(Vector,nodes))
    if r0<=.013 and len(points)<=5:
        # A clipped young shoot can turn back almost parallel to itself.
        # Trim the elbow before sweeping its radius through the turn.
        k = 1
        while k+1<len(points):
            a,b = points[k]-points[k-1],points[k+1]-points[k]
            if min(a.length,b.length)<.063 or a.normalized().dot(b.normalized())<-.185:
                points.pop(k)
                k = max(1,k-1)
            else:
                k += 1
        if (points[0]-points[-1]).length<.014:
            return points
    knots = [points[0],*points,points[-1]]
    path = []
    for a,b,c,d in zip(knots,knots[1:],knots[2:],knots[3:]):
        for j in range(steps):
            t = j/steps
            p = (2.*b+(c-a)*t+(2.*a-5.*b+4.*c-d)*t*t+
                 (-a+3.*b-3.*c+d)*t*t*t)*.5
            path.append(p)
    path.append(points[-1])
    count = len(path)
    edge = Vector((.37,.91,.11))
    vertices,faces,white = [],[],[]
    for j,p in enumerate(path):
        axis = (path[min(count-1,j+1)]-path[max(0,j-1)]).normalized()
        edge -= edge.dot(axis)*axis
        if edge.length<1.e-5:
            edge = axis.orthogonal()
        edge.normalize()
        local = axis.cross(edge)
        u = j/(count-1)
        r = r1+(r0-r1)*(1.-u)**.787
        for k in range(sides):
            turn = k*tau/sides
            angle = turn+twist*u
            width = r*(1.+.091*sin(3.*turn+5.3*u)+.071*cos(5.*turn-2.7*u)+.042*cos(17.*u))
            vertices.append(tuple(p+width*(cos(angle)*edge+sin(angle)*local)))
            if j<count-1:
                a,b = j*sides+k,j*sides+(k+1)%sides
                if chalk and (p.z+path[j+1].z)*.5<1.187+.028*sin(3.*turn):
                    white.append(len(faces))
                faces.append((a,b,b+sides,a+sides))
    faces.extend((tuple(reversed(range(sides))),tuple(range((count-1)*sides,count*sides))))
    start = len(g.faces)
    g.solid(vertices,faces,tint,range(len(faces)-2))
    if white:
        if chalk not in g.mats:
            g.mats.append(chalk)
        idx = g.mats.index(chalk)
        for k in white:
            g.indices[start+k] = idx
    return path


def blade(g,p,u,length,width,tint,sag,roll):
    """Lanceolate leaf, two bowed halves meeting along the raised midrib."""
    lateral = UP.cross(u).normalized()
    face = u.cross(lateral).normalized()
    side = lateral*cos(roll)+face*sin(roll)
    n = u.cross(side)
    # Ring order as seen from the sunlit side. A closed underside keeps
    # distant silhouettes and contact shadows consistent from the walk.
    outline = [p]
    for k in (1,2,3):
        a = k*.25
        outline.append(p+u*(a*length)-side*width*(.831 if k==1 else 1. if k==2 else .696)
                       +UP*(length*sag*a*a)-n*(.2*width))
    outline.append(p+u*length+UP*(sag*length))
    for k in (3,2,1):
        a = k*.25
        outline.append(p+u*(a*length)+side*width*(.787 if k==1 else .942 if k==2 else .737)
                       +UP*(length*sag*a*a)-n*(.189*width))
    centre = p+u*(.491*length)+UP*(.237*sag*length)+n*(width*.11)
    verts = [tuple(x) for x in (*outline,centre)]
    verts += [tuple(centre-n*min(.121*width,.00174))]
    fs = []
    for i in range(8):
        fs.extend(((i,(i+1)%8,8),((i+1)%8,i,9)))
    g.solid(verts,fs,tint)


def pea_leaves(g,rng,p,angle,colours,petiole):
    if p.y<153.11:
        angle = pi*.5+.481*cos(angle)
    axis = azimuth(angle)
    side = azimuth(angle+pi*.5)
    delta = rng.uniform(.145,.264)
    up = rng.uniform(.01,.19)
    count = rng.randrange(3,6)
    def loc(t):
        return p+axis*(t*delta)+UP*(up*t-.143*t*t)
    prev = p
    for k in range(count):
        t = .25+.65*k/(count-1)
        a = loc(t)
        g.rod(prev,a,.002,petiole,5,.0016)
        for s in (-1.,1.):
            u = (axis*.36+side*s+UP*rng.uniform(-.54,.27)).normalized()
            blade(g,a,u,rng.uniform(.056,.105),rng.uniform(.014,.027),
                  rng.choice(colours),rng.uniform(-.27,-.075),rng.uniform(-.78,.52))
        prev = a
    blade(g,prev,(axis-UP*.403).normalized(),.082,.022,rng.choice(colours),-.26,.31)


def vines(st):
    g,h = Shape(),Shape()
    bark = mat('老藤棕',(.078,.037,.023),.824,scale=121.,depth=.0011)
    dark = mat('绞枝',(.042,.019,.015),.857,scale=137.,depth=.00087)
    shoots = mat('蔓梢',(.133,.081,.043),.674)
    chalk = mat('藤根石灰',(.571,.578,.532),.83,scale=96.,depth=.00121)
    hook = mat('牵藤线',(.081,.071,.059),.589,.323)
    leaf = [mat('攀藤叶'+str(k),c,.711,scale=267.,depth=.00017)
            for k,c in enumerate(((.065,.143,.018),(.112,.194,.024),(.138,.199,.027),
                                  (.194,.224,.033),(.304,.299,.027),(.171,.182,.014)))]
    rng = Random(71632)
    # Thin training wires on the outside of the old piers. The open beam
    # and upright divisions are furnished separately by gallery_arcade.
    for x in (-97.36,-91.57,-85.78,-79.99):
        g.box(x,152.694,3.932,.128,.021,.118,hook)
        g.rod((x,152.696,3.934),(x,153.063,3.934),.011,hook,8)
        g.rod((x,152.692,3.885),(x,152.976,3.931),.007,hook,7)
    for a,b in ((-97.36,-91.57),(-91.57,-85.78),(-85.78,-79.99)):
        for y in (152.816,153.041):
            g.rod((a,y,3.935),(b,y,3.935),.0041,hook,6)
    # The white forks below the west beam and the darker twisting stem
    # behind the eastern railing are independently constrained in V37.
    roots = (
        ((-98.28,153.071,.191),(-98.197,153.029,.615),(-98.216,152.942,1.196),
         (-98.107,152.901,1.664),(-98.024,153.127,2.07),(-98.255,153.05,2.483),
         (-98.189,152.881,3.183),(-98.003,153.032,3.749),(-97.361,153.013,3.967)),
        ((-98.233,153.182,.198),(-98.19,153.275,.821),(-98.14,153.292,1.17),
         (-98.159,153.315,1.478),(-98.135,153.39,1.655),(-98.157,153.387,1.976),
         (-98.177,153.415,2.519),(-98.203,153.334,2.832),(-98.148,153.024,3.144),
         (-97.996,152.982,3.576),(-97.571,152.891,3.939)),
        ((-84.972,153.196,.304),(-85.149,153.119,.879),(-85.049,153.102,1.118),
         (-85.177,153.031,1.526),(-85.577,152.984,1.683),(-85.891,152.945,2.099),
         (-85.329,152.986,2.226),(-85.114,153.117,2.725),(-85.253,153.024,3.219),
         (-85.202,152.874,3.684),(-85.724,152.84,3.962)),
        ((-84.914,153.257,.299),(-84.704,153.142,.971),(-84.901,153.124,1.308),
         (-85.187,153.164,1.545),(-85.345,153.098,1.738),(-85.172,153.046,2.226),
         (-85.04,153.142,2.461),(-85.15,153.138,2.91),(-85.13,153.152,3.085),
         (-84.44,153.136,3.388),(-83.62,153.074,3.725),(-83.22,153.037,3.989)),
    )
    for index,nodes in enumerate(roots):
        path = stalk(g,nodes,.073 if index%2==0 else .047,.018,
                     bark if index%2 else dark,11,4,chalk,1.92)
        for k in range(3):
            coils = []
            start = rng.randrange(1,5)
            phase = k*tau/3.
            for j,p in enumerate(path[start:]):
                t = j/(len(path)-start-1)
                r = .049+.048*sin(t*pi)+.022*sin(16.*t)
                a = phase+(16.4+2.4*k)*t
                coils.append(p+r*azimuth(a)+UP*(r*.32*sin(a+.19)))
            stalk(g,coils,.021 if not k else .016,.006,dark if k else bark,7,1,
                  chalk if k<2 else None,1.34)
        for k in range(9):
            p = path[rng.randrange(len(path)//3,len(path)-3)]
            turn = rng.uniform(0.,tau)
            branch = [p]
            for i in range(4):
                turn += rng.uniform(-.707,.782)
                q = branch[-1]+azimuth(turn)*rng.uniform(.066,.218)
                q.z += rng.uniform(-.162,.174)
                q.y = min(153.337,max(152.812,q.y))
                if q.z<2.664:
                    if index<2:q.x = min(-98.123,q.x)
                    else:q.x = max(-85.436,q.x)
                branch.append(q)
            stalk(g,branch,.012,.0026,shoots,6,2)
            if k==4:
                pea_leaves(h,rng,branch[-1],turn,leaf,shoots)

    def festoon(nodes,size,groups):
        path = stalk(g,nodes,size,.0048,dark if size>.013 else shoots,7,5)
        for i in range(groups):
            p = path[rng.randrange(2,len(path)-1)]
            a = rng.uniform(0.,tau)
            mid = p+azimuth(a)*rng.uniform(.082,.261)+UP*rng.uniform(-.14,.214)
            end = mid+azimuth(a+.435)*rng.uniform(.083,.24)-UP*rng.uniform(.037,.278)
            mid.y,end.y = max(mid.y,152.754),max(end.y,152.73)
            stalk(g,[p,mid,end],.0056,.0016,shoots,5,3)
            if rng.random()<.507:
                pea_leaves(h,rng,end,a,leaf,shoots)
    for anchor,sign,reach in ((-97.36,-1.,1.862),(-97.36,1.,6.728),
                              (-85.78,-1.,6.249),(-85.78,1.,5.186)):
        for i in range(5):
            extent = reach*rng.uniform(.619,1.)
            run = []
            for j in range(11):
                t = j*.1
                x = anchor+sign*t*extent
                y = 152.96+(.088+i*.062)*sin(14.*t+i*.73)+.105*t
                z = 3.95+(.147+i*.056)*sin(9.44*t+i*.612)+.258*sin(17.*t)*t
                if x<-97.9 and y>153.238:
                    z = max(z,3.59)
                run.append((x,y,z))
            festoon(run,.024 if i<2 else .012,8 if i<2 else 6)
    # Slack cane below the last east panel and dangling tips at the piers.
    festoon([(-83.208,153.041,3.968),(-82.18,153.118,3.695),
             (-81.208,153.143,3.077),(-80.979,153.119,3.558),
             (-80.924,153.041,3.945)],.009,2)
    for x in (-98.104,-97.921,-97.737,-85.351,-84.309):
        path = [(x+.109*sin(9.*u),152.95+.083*sin(11.*u),3.96-1.18*u)
                for u in (0.,.14,.27,.42,.56,.71,.86,1.)]
        festoon(path,.009,3)
    add(st,TWISTS,g,PLANTS)
    add(st,LEAVES,h,PLANTS)



def winter_sapling(g,x,y,h,lean,seed,stem,white):
    rng = Random(seed)
    base = Vector((x,y,turf(x,y)-.041))
    contour = [base+Vector((lean*t+.087*sin(8.*t)*t,.081*sin(6.*t),h*t))
               for t in (0.,.123,.31,.56,.763,1.)]
    path = stalk(g,contour,.073,.023,stem,9,4,white,.634)
    for k in range(8):
        start = path[9+k]
        turn = 2.456*k+rng.uniform(-.312,.348)
        lateral = azimuth(turn)
        up = (UP+lateral*rng.uniform(.61,1.133)).normalized()
        length = rng.uniform(.289,.486)*h
        def bound(p):
            if x<-104.:
                # Trim at the brick facade. Crowns rise above the path.
                p.y = max(p.y,NORTH+.192)
            elif x<-98.:
                p.x = min(p.x,-98.989)
            return p
        nodes = (start,bound(start+up*.348*length),
                 bound(start+up*.62*length+lateral*.13),
                 bound(start+(up*.764+UP*.343)*length))
        tips = stalk(g,nodes,.023-.001*k,.004,stem,6,2)
        for j in range(2,6):
            p = tips[j]
            direction = azimuth(turn+(1 if j%2 else -1)*rng.uniform(.6,1.2))
            end = bound(p+(direction*.256+UP*.391)*rng.uniform(.716,1.362))
            mid = bound(p.lerp(end,.541)+azimuth(turn)*.077)
            stalk(g,(p,mid,end),.0053,.0016,stem,5,2)
            q = bound(mid+azimuth(turn+.731)*.112+UP*.187)
            if (q-mid).length>.061:
                g.rod(mid,q,.0038,stem,5,.0012)


def shrub(g,x,y,size,num,wood,colours,rng,autumn):
    root = Vector((x,y,turf(x,y)-.033))
    for k in range(num):
        a = k*2.39996+rng.uniform(-.34,.34)
        direction = azimuth(a)
        s = rng.uniform(.49,1.)*size
        top = root+UP*(size*1.23+s*.692)+direction*s
        joints = stalk(g,(root,root+UP*.712*size+direction*(.42*s),
                        top-UP*(.457*size),top),.016 if autumn else .013,.0039,
                       wood,5,2)
        for j in range(3,7):
            p = joints[j]
            u = (a+pi*(j%2)+rng.uniform(-.337,.337))
            heading = azimuth(u)
            length = rng.uniform(.138,.275)*size
            end = p+length*(heading+UP*.325)
            g.rod(p,end,.0031,wood,5,.0019)
            for b in range(4 if autumn else 7):
                ang = u+2.378*b
                pos = p.lerp(end,1.-.066*b)
                vec = (azimuth(ang)+UP*rng.uniform(-.593,.567)).normalized()
                width = rng.uniform(.028,.058) if autumn else rng.uniform(.011,.029)
                blade(g,pos,vec,width*rng.uniform(2.387,3.28),width,rng.choice(colours),
                      rng.uniform(-.391,-.226),rng.uniform(-.743,.687))


def liriope(g,p,u,length,width,tint,sag,roll):
    # Independent sections follow the full arc of a narrow strap leaf.
    lateral = UP.cross(u).normalized()
    pts,fs = [],[]
    for j in range(6):
        t = j*.2
        a = p+length*(u*t+UP*(sag*t*t*.679))
        axis = (u+UP*(1.358*sag*t)).normalized()
        side = lateral*cos(roll)+axis.cross(lateral)*sin(roll)
        n = axis.cross(side)
        w = width*(1.-.937*t**3)
        pts.extend(tuple(a+w*s*side+.00048*m*n)
                   for s,m in ((-1,-1),(1,-1),(1,1),(-1,1)))
        if j:
            for k in range(4):
                a,b = 4*j+k,4*j+(k+1)%4
                fs.append((a-4,b-4,b,a))
    if min(v[1] for v in pts)<152.716:
        return
    if p.x<WEST and (min(v[0] for v in pts)<-103.632 or
                     any(v[0]>-98.83 and v[1]>153.351 for v in pts)):
        return
    fs.extend(((3,2,1,0),(20,21,22,23)))
    g.solid(pts,fs,tint)


def plants(st):
    g = Shape()
    rng = Random(1178)
    bark = mat('细木',(.206,.14,.094),.758,scale=136.)
    white = mat('树干浅灰',(.695,.696,.627),.894,scale=165.,depth=.0014)
    wood = mat('灌丛枝柄',(.17,.086,.032),.804)
    herb = [mat('黄叶'+str(i),rgb,.684,scale=241.,depth=.00013)
            for i,rgb in enumerate(((.219,.284,.039),(.399,.364,.043),(.324,.28,.047),
                                    (.139,.206,.021),(.442,.467,.068),(.459,.339,.033)))]
    hedge = [mat('常青小叶'+str(i),rgb,.627,scale=231.,depth=.00017)
             for i,rgb in enumerate(((.046,.095,.032),(.064,.149,.042),(.108,.188,.051),
                                     (.046,.108,.038),(.026,.075,.018)))]
    # Lower winter stems in V39, whitewashed saplings in the reverse
    # view from the road. Existing canopy crowns are provided by originals.
    for k,(x,y,h,a) in enumerate(((-106.728,156.966,3.838,.286),
                                  (-99.502,158.036,3.13,-.314),
                                  (-99.246,155.445,3.556,.111),
                                  (-83.96,157.287,3.654,.26))):
        winter_sapling(g,x,y,h,a,531+k,bark,white)
    for x,y,s,n in ((-84.601,153.548,.575,12),(-84.17,153.472,.438,8),
                    (-83.71,153.527,.469,9),(-82.628,153.469,.497,8),
                    (-81.872,153.476,.504,8),(-99.235,153.179,.276,7)):
        shrub(g,x,y,s,n,wood,herb,rng,True)
    for x,y,s,n in ((-81.209,155.988,.713,17),(-80.932,157.17,.558,13),
                    (-81.633,157.16,.591,16),(-81.56,165.52,.463,13),
                    (-99.254,153.617,.399,11)):
        shrub(g,x,y,s,n,wood,hedge,rng,False)
    grass = [mat('麦冬'+str(i),rgb,.722) for i,rgb in enumerate(
        ((.04,.093,.027),(.083,.142,.044),(.081,.13,.038),(.124,.173,.036)))]
    # Ground-cover tufts at the masonry and training roots. Each blade
    # springs from the grass instead of following the global z=0 ground.
    for x,y,wz,hy,n in ((-81.288,153.39,1.017,.34,14),
                         (-98.978,153.147,.303,.134,9),
                         (-103.1,153.97,.239,.913,11),
                         (-84.543,153.442,.174,.31,9)):
        for k in range(n):
            a,b = x+rng.uniform(-wz,wz),y+rng.uniform(-hy,hy)
            root = Vector((a,b,turf(a,b)-.027))
            for j in range(14):
                delta = azimuth(rng.uniform(0.,tau))
                vec = (delta*rng.uniform(.283,1.11)+UP).normalized()
                liriope(g,root+.032*delta,vec,rng.uniform(.197,.398),rng.uniform(.005,.012),
                         rng.choice(grass),rng.uniform(-.78,-.312),rng.uniform(-.37,.42))
    add(st,BORDER,g,PLANTS)



def install(st):
    stair(st)
    paving(st)
    landscape(st)
    slope(st)
    railing(st)
    tent(st)
    return_wall(st)
    windows(st)
    bins(st)
    vines(st)
    plants(st)


def routes():
    """Ground heights along the steps, the tent aisle and the ramp."""
    def flight(x):
        line = [(x,150.214,Z),(x,TOP-.18,Z)]
        line.extend((x,TOP+(i-.5)*STEP,Z-i*RISE) for i in range(1,4))
        line.extend(((x,FOOT+.166,road_z(FOOT+.166)),(x,EXPANSION,.151)))
        return line
    red = flight(-93.738)
    red.extend(((-93.673,160.21,.114),(-92.566,161.68,.103),
                (-92.566,162.881,.074),(-92.566,164.751,.011)))
    open_air = flight(-89.453)
    open_air.extend(((-89.442,161.526,.1),(-89.421,165.089,.1),
                     (-89.411,166.968,.01)))
    ramp = [(-96.241,150.27,Z),(-96.241,152.718,Z),(-96.989,153.537,Z),
            (-96.989,SLOPE,Z),(-96.989,END,TOE),(-96.989,161.67,.01)]
    return {'north_awning':red,'north_steps':open_air,'north_grade':ramp}


def _path_check(sc):
    from gallery_arcade import POSTS as PILLARS
    from gallery_walk import run, surface
    cast = surface(((-98.462,149.6,-.28),(-88.204,167.711,4.112)))
    flank = tree([sc.objects[TAG+k] for k in (PILLARS,RAIL,FRAME,ROLLERS,CANVAS)],
                 Matrix.Identity(4))
    vertical = lateral = 0
    jump = 0.
    for key,line in routes().items():
        for path in (line,line[::-1]):
            for width in (.29,.53):
                n,high,failures = run(cast,path,width=width,interval=.037)
                require(not failures,key+' north exit '+str(failures[:2]))
                vertical += n
                jump = max(jump,high)
        # A ray already inside a pillar may miss its top. Test across
        # both shoulders as well as down to the tread and up to the roof.
        for a,b in zip(line,line[1:]):
            p,q = Vector(a),Vector(b)
            direction = q-p
            normal = Vector((-direction.y,direction.x,0.)).normalized()
            n = int(direction.length/.047)+1
            for i in range(n+1):
                eye = p.lerp(q,i/n)
                for h in (.17,.891,1.64):
                    point = eye+UP*h-.53*normal
                    hit = flank.ray_cast(point,normal,1.06)[0]
                    require(hit is None,key+' side clearance '+str(hit))
                    lateral += 1
    return vertical,lateral,round(jump,5)


def verify():
    bpy.context.view_layer.update()
    sc,old = scene('31'),scene('01')
    keys = (LAND,WAY,EDGES,GRADE,RAIL,CANVAS,FRAME,ROLLERS,MARK,RETURN,TWO,THREE,
            POSTERS,BINS,TWISTS,LEAVES,BORDER)
    own = {key:sc.objects[TAG+key] for key in keys}
    require(not any(o.name in old.objects for o in own.values()),'Shared northern fixture')
    for name in (*REAR,*(row[0] for row in TREES)):
        require(name in old.objects and name not in sc.objects,'Shared northern source '+name)
    require('常绿阔叶.027' not in sc.objects,'Evergreen through ramp')
    for name,_,_,dst,_,_ in TREES:
        if dst:
            ob = sc.objects[TAG+'北出口·树冠·'+name]
            require((ob.matrix_world.translation-Vector(dst)).length<.001 and
                    ob.name not in old.objects,'North canopy source position')
    for k in (CANVAS,FRAME,ROLLERS,MARK):
        require(own[k].get('HZ2_可变陈设'),'Static awning '+k)
    require(len(own[MARK].data.vertices)==3560 and
            len(own[POSTERS].data.vertices)==200 and
            own[POSTERS].data.uv_layers.get(DISPLAY_UV) and d.images[NOTICES].packed_file,
            'Missing printed surfaces')
    def volume(*keys):
        return tree([own[k] for k in keys],Matrix.Identity(4))
    def hit(bv,p,d,axis,level,eps=.0014):
        v = bv.ray_cast(p,d,3.)[0]
        require(v and abs(v[axis]-level)<eps,'North detail '+str((p,v,level)))
    deck = volume(LAND)
    for x in (-95.026,-93.739,-91.402,-89.514,-86.264):
        for k in range(4):
            hit(deck,(x,TOP+(k-.49)*STEP,1.5),(0.,0.,-1.),2,Z-k*RISE)
    grade_mesh = volume(GRADE)
    for x in (-97.62,-96.98,-96.37):
        for y in (154.478,155.473,156.917,157.661,158.995,159.947):
            hit(grade_mesh,(x,y,1.57),(0.,0.,-1.),2,grade(y))
    wheel,canvas,rail = volume(ROLLERS),volume(CANVAS),volume(RAIL)
    require(not rail.overlap(volume(FRAME)) and not rail.overlap(canvas)
            and not rail.overlap(wheel),'Ramp obstructed by folding tent')
    cast = volume(WAY)
    total = 0
    for i,r in enumerate(BAYS):
        y = FRONT+r
        for s in (-1.,1.):
            x = wing(y)+s*SPAN
            p = y+.024*cos(i*1.22+s*.74)
            z = wheel_z(x,p)
            hit(wheel,(x,p,-.09),(0.,0.,1.),2,z,.0011)
            if z>.075:
                hit(cast,(x,p,.66),(0.,0.,-1.),2,z,.0014)
            total += 1
    require(total==44,'North awning rib count')
    for s in (-1.,1.):
        y = FRONT+(.0 if s<0 else BAYS[-1])
        for t in (-.76,-.47,.0,.521,.761):
            p = (wing(y)+t*SPAN,y+(.033*s),.677)
            q = canvas.ray_cast(p,(0.,0.,1.),3.65)[0]
            require(q and q.z-wheel_z(p[0],y)>2.185,'Low north awning')
    wall = volume(RETURN)
    for x in SLOTS:
        hit(wall,(x+.154,NORTH+.39,4.21),(0.,-1.,0.),1,NORTH-.063)
        hit(wall,(x-.154,NORTH+.39,4.21),(0.,-1.,0.),1,NORTH-.023,.006)
        hit(wall,(x-.386,NORTH+.39,4.21),(0.,-1.,0.),1,NORTH+.005,.013)
    art = volume(POSTERS)
    for sign,x,y,step,count,b,t in BOARDS:
        for i in range(count):
            hit(art,(x+sign*.386,y+step*(i+.5),(b+t)*.5),
                (-sign,0.,0.),0,x-sign*.030)
    require(not volume(TWISTS,LEAVES,BORDER).overlap(volume(TWO,THREE,RETURN)),
            'Northern planting crosses case or wall')
    n,h,dz = _path_check(sc)
    return dict(risers=4,railings=2,rollers=total,boards=5,high_windows=4,
                routes=3,steps=n,lateral=h,max_jump=dz)



# Quarter-pixel contours of the permanent imprint on the folding awning.
STAMP = (
    (2868,45,2863,40,2881,39,2881,45),
    (2664,195,2692,187,2699,180,2679,115,2704,119,2707,112,2703,103,2716,103,2724,115,2732,115,2748,99,
     2757,104,2753,112,2756,120,2768,123,2787,115,2784,109,2776,109,2767,100,2796,95,2805,104,2785,164,
     2792,171,2821,175,2821,185,2756,185,2704,193,2676,201,2660,225,2647,220),
    (2779,136,2768,133,2762,139,2762,140,2776,143),
    (2757,152,2768,163,2775,160,2764,149),
    (2752,165,2746,171,2760,175,2763,172),
    (2732,137,2726,143,2740,147,2743,144),
    (2724,163,2735,159,2732,153,2721,157),
    (2791,404,2787,392,2801,387,2801,429,2787,429),
    (2716,243,2739,224,2736,217,2716,221,2711,211,2732,211,2760,199,2773,199,2773,204,2749,228,2756,235,
     2788,231,2797,236,2797,244,2760,253,2753,260,2753,276,2740,305,2724,309,2719,300,2739,280,2739,260,
     2732,253,2704,261,2687,256),
    (2749,420,2757,429,2739,424,2739,400,2748,391),
    (2663,408,2671,400,2667,383,2704,387,2729,425,2716,425,2688,389,2680,389,2673,400,2673,420,2685,429,
     2663,429),
    (2641,415,2636,425,2623,420,2623,403,2633,403,2632,415),
    (2591,429,2595,399,2605,399,2605,416),
    (2467,152,2476,143,2516,143,2527,132,2523,92,2528,87,2549,92,2549,132,2552,135,2596,135,2605,144,
     2605,164,2593,188,2589,213,2552,213,2541,220,2533,304,2519,313,2519,228,2523,224,2516,217,2488,225,
     2475,220),
    (2545,156,2541,192,2556,199,2571,184,2579,156,2572,149),
    (2489,164,2489,196,2496,203,2512,203,2523,196,2527,160,2524,157,2500,157),
    (2573,400,2572,421,2563,412,2563,395),
    (2519,403,2541,403,2541,412,2553,424,2536,421,2528,429,2515,429),
    (2493,383,2540,383,2545,388,2492,385,2481,396,2484,403,2496,395,2509,400,2489,416,2493,424,2488,429,
     2475,429,2475,388),
    (2453,416,2435,425,2440,412,2453,407),
    (2400,245,2396,241,2348,241,2312,249,2248,253,2239,240,2248,231,2272,227,2344,227,2384,219,2412,223,
     2417,240),
    (2405,421,2384,421,2375,412,2380,407,2400,411),
    (2359,383,2368,383,2381,396,2373,400,2377,405,2359,396),
    (2377,164,2372,169,2292,169,2287,164,2292,155,2372,151),
    (2333,415,2356,419,2361,424,2356,429,2327,424,2331,420,2319,396,2324,383,2337,388),
    (2259,404,2255,392,2260,387,2265,419,2288,415,2317,424,2284,429,2247,425),
    (2292,383,2297,392,2288,409,2287,396,2279,388),
    (2091,424,2095,416,2115,392,2103,384,2108,379,2133,384,2105,412,2112,423,2143,416,2139,400,2144,395,
     2153,404,2145,416,2152,423,2188,423,2204,391,2209,400,2201,419,2221,424,2221,429,2096,429),
    (2184,115,2189,120,2160,125,2157,132,2161,136,2144,149,2120,145,2099,149,2123,128,2136,95,2149,100,
     2152,115),
    (2146,132,2136,129,2125,140,2136,143),
    (2043,272,2080,248,2095,229,2084,225,2068,233,2052,233,2047,224,2060,195,2088,191,2103,184,2100,177,
     2063,181,2063,176,2080,167,2124,159,2149,164,2136,189,2116,193,2108,205,2084,201,2072,204,2069,216,
     2076,219,2100,211,2172,207,2181,212,2181,224,2156,260,2144,269,2127,264,2155,240,2163,220,2160,217,
     2128,217,2113,228,2105,260,2109,304,2100,313,2092,313,2087,300,2095,276,2092,253,2064,273,2043,277),
    (2109,180,2112,183,2120,183,2126,177,2116,173),
    (2040,136,2064,107,2084,115,2104,115,2109,124,2088,132,2076,153,2056,153,2048,145,2040,145,2011,161,
     2016,148),
    (2043,399,2073,404,2043,409),
    (2039,388,2048,379,2069,384),
    (2044,415,2057,424,2048,429,2035,420),
    (1853,176,1860,183,1868,183,1879,172,1887,136,1900,127,1913,136,1905,171,1920,175,1932,168,1943,136,
     1943,120,1956,107,1964,107,1973,116,1969,196,1961,224,1965,288,1944,293,1931,284,1939,252,1939,208,
     1943,204,1939,182,1928,193,1916,193,1901,204,1901,240,1884,269,1867,264,1879,240,1883,216,1883,204,
     1876,193,1864,201,1852,201,1845,208,1841,224,1820,245,1803,245,1827,216,1824,209,1807,204,1811,180,
     1824,175,1833,194,1839,184,1831,144,1836,135,1844,135,1853,144),
    (1949,379,1941,392,1941,412,1953,420,1948,429,1927,424,1935,392,1927,384),
    (1880,391,1888,383,1893,388,1881,400,1892,419,1921,420,1916,425,1883,425,1884,417,1868,413,1860,425,
     1851,425,1859,408,1871,404,1867,387),
    (1729,379,1694,389,1708,399,1724,399,1733,391,1729,404,1740,419,1768,419,1780,403,1785,408,1781,416,
     1797,425,1719,420,1727,412,1688,401,1683,383),
    (1803,416,1791,400,1808,395,1813,400,1809,412,1821,424,1799,425),
    (1580,233,1567,233,1596,208,1611,180,1608,173,1588,173,1583,160,1611,148,1619,95,1632,95,1641,108,
     1637,140,1640,143,1660,147,1680,140,1691,120,1687,108,1692,103,1700,108,1705,120,1701,124,1708,131,
     1740,135,1745,144,1740,149,1636,161,1633,164,1633,192,1653,204,1632,209,1625,216,1621,252,1633,260,
     1616,281,1600,285,1591,276,1603,264,1607,224,1596,221),
    (1652,248,1663,224,1667,184,1708,171,1721,184,1717,252,1720,260,1728,267,1744,267,1752,255,1760,255,
     1765,276,1732,285,1716,281,1699,268,1691,220,1695,204,1688,197,1681,200,1669,240,1648,261,1635,260),
    (1612,375,1669,384,1660,389,1583,380),
    (1496,395,1505,400,1497,408,1500,420,1513,425,1483,425,1495,408,1487,400),
    (1524,415,1576,415,1585,424,1556,417,1540,425,1515,424),
    (1599,412,1595,403,1628,419,1656,415,1665,420,1660,425,1587,424),
    (1661,395,1661,405,1652,405,1647,400),
    (1491,385,1491,379,1524,379,1529,385),
    (1432,135,1439,128,1439,96,1460,91,1469,100,1461,112,1464,123,1512,119,1521,128,1512,137,1504,137,
     1488,156,1461,172,1464,179,1500,175,1513,188,1501,293,1476,293,1460,281,1440,281,1420,293,1407,288,
     1403,268,1407,264,1407,208,1392,205,1367,208,1428,180,1439,168,1435,149,1404,165,1387,148),
    (1432,197,1425,204,1456,207,1480,203,1487,196,1480,189,1456,189),
    (1480,213,1452,213,1424,221,1421,228,1428,235,1436,235,1487,223),
    (1480,244,1464,241,1460,245,1432,245,1421,256,1432,271,1456,271,1483,260),
    (1479,140,1476,133,1461,136,1465,151),
    (1468,375,1473,385,1448,385,1443,380),
    (1469,425,1424,425,1419,420,1419,419,1464,415),
    (1368,411,1381,421,1372,421,1359,411),
    (1197,264,1188,289,1167,289,1171,216,1167,212,1167,188,1172,179,1184,179,1193,188,1193,208,1177,228,
     1184,243,1196,243,1212,219,1209,240,1212,243,1248,243,1263,232,1263,180,1243,160,1252,151,1272,147,
     1309,151,1309,168,1285,184,1277,232,1288,239,1316,239,1333,256,1316,261,1312,257,1268,257,1264,261,
     1212,265,1204,257),
    (1277,416,1272,421,1263,416,1268,407),
    (1115,419,1156,419,1168,411,1184,419,1216,411,1253,416,1200,425,1120,425),
    (1213,148,1192,153,1187,148,1191,119,1200,119,1213,132),
    (1143,379,1173,380,1168,385,1143,385),
    (976,167,983,160,987,103,1005,108,1001,151,1020,155,1027,148,1023,128,1028,123,1060,115,1080,99,
     1100,99,1105,108,1092,117,1060,125,1045,140,1045,164,1056,171,1080,163,1108,163,1113,168,1089,184,
     1085,196,1077,304,1059,309,1067,272,1067,188,1064,185,1048,185,1041,192,1045,208,1037,244,1020,265,
     1000,269,993,276,993,297,984,297,975,288,979,268,968,261,948,265,936,281,911,277,911,256,
     919,236,919,188,915,180,928,171,945,196,929,224,929,232,936,239,948,235,979,208,983,188,
     980,185,956,185,951,176),
    (1016,193,1004,200,997,216,997,248,1000,251,1012,244,1023,200),
    (1032,399,1044,411,1056,411,1064,403,1073,417,1023,413),
    (1025,384,1025,388,1012,393,1003,388,1003,379),
    (1013,421,975,421,982,412,967,408,967,403,988,403,1000,415,1013,415),
    (980,379,985,388,972,393,967,379),
    (961,120,956,137,935,132,935,120,948,111),
    (900,407,916,415,940,411,957,420,900,421,895,416),
    (936,385,931,380,949,379,949,385),
    (584,19,648,19,688,31,732,56,776,100,805,148,821,204,821,284,809,328,784,376,736,428,
     676,461,644,469,568,465,512,441,464,400,435,360,415,312,411,276,407,272,411,192,423,152,
     448,108,488,64,540,31),
    (568,29,520,49,492,68,453,112,421,180,417,216,413,220,413,268,417,272,421,308,445,364,
     488,416,516,435,572,459,636,463,672,455,708,439,732,424,780,372,799,336,811,300,811,284,
     815,280,815,208,807,172,787,128,772,104,728,60,660,29,588,25,584,29),
    (496,364,467,304,463,240,483,176,495,164,499,152,520,132,540,120,552,103,568,99,592,83,
     612,83,616,79,672,83,696,95,732,128,757,160,769,188,773,272,744,340,724,356,704,385,
     696,385,664,409,644,417,588,421,532,396),
    (501,276,501,284,524,308,540,315,556,315,592,295,608,303,624,303,636,295,668,315,688,315,
     704,308,735,276,712,248,704,245,675,245,691,224,691,216,684,209,659,209,671,164,663,140,
     640,121,620,121,585,148,581,188,589,204,584,209,560,209,553,216,553,232,573,249,564,245,
     536,245),
    (612,85,609,88,612,91,648,91,651,88,648,85),
    (628,265,616,265,583,252,583,251,641,256),
    (540,75,548,75,557,89,535,89),
)


# Fixed display headlines, V39. Only silhouettes of the headings.
EDUCATION = (
    (429,233,432,230,442,230,444,232,439,235),
    (348,231,351,229,361,229,363,232,360,235,351,235),
    (346,227,345,238,349,239,351,237,360,237,366,239,365,227),
    (429,226,431,224,443,224,445,226,440,229,434,229),
    (350,220,354,217,360,219,358,222,352,222),
    (341,222,341,224,370,224,371,220,361,218,356,213,350,212,352,215,348,219),
    (409,205,407,204,393,206,394,208,404,208,406,210,406,216,401,218,395,217,395,225,391,228,
     387,226,388,216,379,216,384,220,384,232,382,234,383,237,386,236,390,231,394,230,395,236,
     398,238,411,237,411,231,405,234,400,234,397,232,398,221,410,220),
    (384,204,382,206,384,209,386,209,387,205),
    (465,204,466,206,461,210,461,237,463,238,466,236,464,234,466,229,481,230,480,221,483,215,
     480,214,469,215,470,219,476,217,478,218,480,223,479,225,473,226,470,221,470,227,468,229,
     465,228,464,215,467,215,465,213,465,210,469,207,485,208,487,210,487,232,482,235,486,238,
     490,237,491,206,489,204),
    (342,206,342,211,357,209,364,210,365,212,367,209,371,209,371,207,363,206,361,204,359,204,
     357,207,350,207,346,203),
    (434,202,432,203,432,207,425,207,425,210,441,210,442,212,432,216,420,216,422,218,434,219,
     421,227,428,229,428,239,432,237,447,238,448,235,446,231,446,225,448,223,436,222,435,220,
     440,217,449,218,451,216,442,214,448,209,447,207,437,207,436,203),
    (345,178,338,176,336,179,336,183,344,180),
    (348,175,347,177,355,183,358,183,360,181,360,179,354,177,357,174),
    (251,173,266,172,268,174,265,176,254,176),
    (251,169,252,167,256,166,268,168,262,171,255,171),
    (633,172,637,167,643,165,643,173,648,172,648,170,650,169,651,176,649,178,643,179,639,176,
     634,175),
    (511,164,518,164,520,166,519,176,508,176,508,169),
    (469,164,475,164,478,167,478,175,476,177,469,178,465,176,466,169),
    (248,164,247,183,253,183,251,180,257,177,266,178,267,179,264,182,267,184,272,182,271,164),
    (644,160,643,164,637,164,633,167,629,163,631,160,642,158),
    (603,156,605,157,605,163,607,164,604,167,601,165,600,162),
    (587,158,589,156,597,156,598,161,601,163,598,165,595,162,591,163,587,160),
    (649,155,651,157,649,169,646,164,646,160,648,159),
    (210,156,221,155,223,158,216,159,215,157),
    (388,156,389,160,402,160,402,157,399,155),
    (266,156,262,159,255,159,253,157,257,154,262,153),
    (597,155,599,151,607,151,609,153,604,156),
    (333,153,336,151,352,151,355,154,351,156,338,156),
    (527,149,499,150,499,152,505,152,508,154,508,160,500,163,507,166,505,169,504,176,497,177,
     496,180,530,179,530,177,523,174,523,161,520,160,514,162,510,160,512,153,526,152),
    (485,150,456,150,456,153,465,153,466,159,463,162,458,163,464,166,463,175,461,177,455,177,
     453,179,456,181,487,180,487,177,480,174,481,165,483,163,480,161,470,162,468,160,468,155,
     470,153,483,153,485,152),
    (123,149,123,153,118,154,116,156,117,157,136,156,137,158,134,160,117,160,117,169,123,170,
     125,172,120,173,116,176,116,178,124,178,122,181,119,182,122,184,131,183,125,180,129,176,
     127,171,131,169,129,167,123,168,120,164,123,162,129,163,131,161,136,161,139,163,137,173,
     132,174,131,176,134,178,136,174,137,177,141,177,141,183,150,183,150,180,143,176,143,166,
     139,163,143,161,148,161,147,158,142,159,139,157,140,154,148,154,147,152,138,149,136,150,
     137,153,133,155,128,154),
    (667,148,666,149,675,165,666,183,667,184,677,166),
    (660,148,659,149,668,165,659,183,660,184,670,166),
    (538,150,540,154,552,154,551,149,540,148),
    (330,149,331,164,328,178,330,178,331,174,336,171,338,173,341,171,360,171,360,169,335,169,
     332,167,335,164,358,164,352,161,346,163,333,161,333,159,337,157,358,158,358,149),
    (290,149,286,158,288,160,295,159,297,161,288,174,287,180,288,181,293,173,299,169,299,166,
     307,166,308,169,306,171,301,171,303,175,293,182,296,183,302,179,307,179,311,182,317,182,
     316,181,318,179,316,177,311,177,307,174,313,167,313,165,310,163,300,164,298,162,300,159,
     317,159,318,157,314,155,307,157,301,155,304,150,307,150,310,153,313,153,313,150,300,148,
     298,150,299,154,297,156,293,156,293,150),
    (244,152,245,154,252,155,247,158,246,161,271,161,273,160,273,158,267,155,269,153,276,153,
     273,150,262,151,260,148,257,148,257,151),
    (202,154,207,155,209,158,207,160,201,160,201,162,217,161,221,164,216,166,209,164,204,166,
     203,170,207,167,222,167,221,163,223,159,228,159,230,164,224,168,225,175,218,182,214,183,
     212,180,212,176,217,173,211,171,207,174,202,174,200,176,208,177,210,179,205,182,207,184,
     221,183,224,180,228,180,231,183,233,183,235,180,228,175,228,173,231,168,231,160,234,158,
     234,156,226,156,224,154,227,151,227,149,223,149,221,152,212,152,209,148),
    (185,148,175,166,185,184,186,183,177,167,186,149),
    (178,148,168,166,178,184,179,183,170,167,179,149),
    (626,147,627,157,621,159,621,161,627,163,630,172,624,176,624,178,630,176,637,182,643,179,
     646,179,650,182,654,181,654,147,651,147,649,150,644,151,643,155,636,157,630,157,628,155,
     631,151,639,151,631,147),
    (584,148,585,152,581,155,586,157,587,161,580,164,585,167,585,170,580,178,583,179,584,176,
     588,173,594,175,587,167,589,165,597,164,597,169,601,172,598,176,594,178,593,181,596,181,
     601,177,606,182,613,181,614,177,606,177,604,175,605,170,612,169,612,148,595,148,596,151,
     594,153,590,153,588,151,588,147),
    (427,147,425,149,426,160,424,162,413,162,412,164,427,166,426,183,430,183,431,179,429,167,
     431,165,443,165,445,164,445,162,443,160,437,162,430,161,429,159,431,149),
    (340,112,342,110,357,111,355,114,343,114),
    (381,111,383,109,387,109,390,111,390,115,384,117,381,115),
    (340,106,342,104,355,104,358,106,355,108,343,108),
    (400,103,403,103,406,106,407,112,405,114,399,112),
    (469,103,468,115,472,115,474,117,467,120,468,122,473,121,479,117,483,117,492,122,495,120,
     494,117,482,115,482,109,480,109,476,115,472,113,472,107,477,105,488,106,489,113,492,113,
     491,103),
    (337,102,337,122,341,122,342,116,355,116,357,118,353,120,358,123,361,121,359,107,361,102),
    (289,108,294,105,309,105,310,102,297,101,289,106),
    (464,100,495,100,497,98,478,97,464,98),
    (404,96,399,96,396,100,375,101,378,103,395,102,399,104,398,119,395,121,392,120,391,111,
     393,107,377,106,377,122,381,122,382,120,387,119,390,122,395,121,399,123,401,122,401,117,
     408,117,410,109,409,106,404,102),
    (379,94,382,97,382,94),
    (468,92,469,94,493,93,481,91),
    (342,93,346,90,353,90,355,92,354,95,343,95),
    (520,84,520,101,514,113,508,119,512,120,518,114,523,104,528,107,534,119,539,119,541,116,
     531,107,526,99,526,86,524,84),
    (376,89,378,92,404,89,408,97,406,100,409,94,410,86,397,85,394,88,389,88,386,84,
     382,84,382,88),
    (294,84,295,87,291,88,291,91,309,91,310,95,304,96,298,94,296,96,289,96,288,98,
     308,99,310,96,314,95,317,97,317,99,311,107,313,113,305,121,301,121,299,116,300,113,
     305,111,298,109,295,112,289,112,288,115,294,115,297,117,292,121,294,123,300,123,304,121,
     307,122,312,118,321,121,323,118,316,114,315,111,319,101,318,97,322,93,320,91,313,92,
     312,89,315,86,313,84,310,84,310,86,307,88,300,88,298,84),
    (467,87,468,89,494,88,494,86,492,85,484,86,482,83,478,83,477,86),
    (431,83,421,98,426,101,425,112,431,113,432,115,429,118,423,120,423,122,427,122,435,116,
     441,116,447,121,450,121,451,117,438,112,437,102,435,105,435,112,431,113,429,111,429,100,
     433,98,444,99,445,112,449,111,449,96,430,96,427,94,432,89,439,89,442,92,447,88,
     445,86,436,86,435,83),
    (333,87,334,90,342,91,336,95,337,98,352,96,362,97,363,94,356,91,365,89,364,86,
     352,87,349,83,345,83,347,85,346,87),
)
RELAX = (
    (676,314,670,319,676,319),
    (298,295,302,292,335,291,340,294,340,296,336,298,301,298),
    (636,284,638,286,636,293,630,295,629,291,631,285),
    (430,287,432,284,443,284,445,286,445,293,441,296,433,295,430,292),
    (411,284,414,290,410,295,402,296,398,293,398,287,400,285,406,283),
    (339,274,339,276,334,279,304,279,298,276,301,273,334,272),
    (649,265,652,267,651,271,648,271,646,269),
    (430,261,434,257,442,257,445,260,445,264,442,268,436,269,431,266),
    (399,261,404,257,409,257,413,260,413,265,410,268,401,268,399,266),
    (515,255,520,259,520,265,517,267,513,264,513,257),
    (497,252,500,255,501,275,498,279,496,278,495,273,495,254),
    (339,255,334,259,324,260,300,259,298,257,298,255,302,252,333,251),
    (601,250,604,253,604,271,602,274,599,273,599,254),
    (532,246,537,247,536,254,534,254,531,251),
    (645,240,648,242,648,245,645,253,642,256,640,256,638,253,638,243,640,241),
    (618,237,624,243,622,269,619,272,617,271,616,241),
    (515,234,520,240,520,246,516,249,512,246,512,240),
    (276,240,276,268,278,275,278,288,275,308,277,314,295,314,301,312,314,311,354,314,359,313,
     361,311,360,238,335,238,331,237,326,229,309,228,306,230,306,234,303,237,281,237),
    (382,243,382,285,380,311,386,313,399,311,441,310,447,313,465,312,466,263,464,241,436,241,
     431,238,430,227,414,227,413,238,411,241),
    (566,227,555,226,539,230,517,230,514,234,512,232,482,231,480,233,480,254,483,262,481,268,
     482,303,492,304,497,298,509,298,512,292,512,286,516,283,533,283,536,284,538,287,537,293,
     533,297,522,298,522,311,524,313,550,312,552,287,557,283,568,283,572,279,573,270,567,264,
     571,253,571,249,567,246,562,245,559,247,557,251,554,250,554,245,556,243,570,239),
    (586,231,585,245,587,264,585,274,584,295,586,299,595,299,599,294,605,293,608,296,608,303,
     615,308,619,308,624,303,626,303,632,309,639,309,647,304,653,304,660,309,667,310,676,298,
     675,295,667,293,662,288,672,256,671,251,664,248,668,232,667,226,623,225,620,229,618,237,
     617,231,614,230),
    (285,164,288,162,305,162,307,165,286,166),
    (282,152,284,150,305,151,304,153,300,154,286,154),
    (400,145,408,153,416,150,421,150,423,152,430,173,429,176,426,178,416,178,415,186,411,190,
     400,190,397,186,397,150),
    (282,140,288,138,302,138,306,140,292,142,284,142),
    (208,121,195,120,192,123,193,171,192,188,189,191,184,190,182,180,174,175,173,147,171,144,
     174,138,173,133,163,123,160,122,156,123,149,129,150,133,157,140,157,144,154,147,143,148,
     144,160,146,162,154,162,156,164,159,178,157,187,147,194,148,199,152,204,158,205,167,199,
     170,199,173,202,173,204,177,207,232,206,234,204,235,199,233,193,224,191,213,191,209,188,
     208,166,212,163,228,163,230,161,230,148,211,147,209,145),
    (401,119,396,121,389,127,389,129,395,134,394,139,381,141,380,146,377,149,367,147,362,149,
     358,185,365,190,367,190,372,183,375,163,377,160,379,160,381,163,382,170,381,200,383,204,
     427,204,429,197,432,194,438,193,445,188,446,176,442,157,437,144,423,147,410,129,406,121),
    (261,127,259,130,259,161,254,166,249,167,248,178,250,180,277,180,280,183,268,188,253,190,
     249,192,249,196,257,204,265,204,291,195,294,195,298,198,298,203,300,206,330,204,331,180,
     339,175,343,161,330,153,328,150,328,128,325,126,308,127,305,126,302,120,298,118,284,119,
     278,126),
)
HEALTH = (
    (596,92,600,96,603,96,603,94),
    (657,91,665,97,667,95,664,92),
    (551,89,554,91,552,95,550,94),
    (722,90,724,88,730,89,728,94,724,94),
    (626,87,608,88,608,90,626,89),
    (521,85,522,87,517,91,515,87,517,85),
    (550,87,551,84,554,86,552,88),
    (547,84,549,86,548,88,545,87),
    (748,94,767,95,768,92,760,91,760,87,764,86,764,84,751,85,756,88,756,91,754,93),
    (720,85,725,82,728,82,731,85,724,87),
    (696,81,698,83,698,86,695,88,694,83),
    (587,81,588,83,590,83,589,81),
    (559,82,558,86,561,85,563,89,557,90,562,91,563,97,565,97,565,92,571,90,565,88,
     565,86,569,83,563,81,562,83),
    (551,79,553,80,552,83,549,81),
    (547,79,549,81,548,83,545,82),
    (723,79,723,81,718,84,714,84,712,82,717,77,721,77),
    (646,78,648,80,651,80,650,78),
    (495,77,500,78,498,85,493,81),
    (677,78,679,76,684,76,687,79,687,82,684,84),
    (747,76,745,76,739,84,743,87,743,96,746,95,745,81,748,78),
    (668,87,658,86,657,77,654,76,654,84,651,87,649,87,648,83,646,82,644,83,647,86,
     641,87,641,89,650,90,642,97,651,94,658,88),
    (545,77,547,74,551,75,548,78),
    (524,77,527,74,530,74,533,77,531,79,526,79),
    (722,76,724,73,729,74,726,78),
    (708,73,713,72,714,76,710,78,708,76),
    (576,71,579,75,581,74,579,71),
    (570,71,558,71,561,75,558,79,555,79,552,77,554,72,549,72,548,70,546,70,542,77,
     544,81,544,89,542,96,544,95,545,90,549,91,549,95,554,96,555,80,559,79,565,72,
     567,73,567,77,565,78,568,79),
    (537,71,527,70,524,76,520,79,512,79,512,81,520,80,522,82,519,84,513,83,513,90,
     516,90,517,92,511,96,516,95,520,92,522,93,522,97,525,97,526,92,536,96,538,94,
     529,91,525,88,526,84,530,84,532,86,530,88,534,89,535,84,525,82,527,80,536,80,
     533,78,532,74,536,73),
    (510,77,515,74,519,77,518,74,523,72,517,72,516,70,514,70),
    (505,75,497,75,497,71,494,70,492,79,490,81,487,81,485,79,485,75,489,74,490,72,
     476,73,478,75,483,76,484,88,482,91,480,90,480,80,478,80,478,91,476,92,477,95,
     488,92,490,90,487,90,485,85,488,82,492,82,496,90,490,96,491,97,498,92,504,97,
     506,94,500,89,503,77),
    (765,70,751,70,751,72,758,72,759,74,749,82,752,82,759,78,767,82,768,80,761,76,
     765,72),
    (748,70,744,69,739,77,742,76),
    (733,72,726,71,725,69,723,69,719,76,716,77,715,70,707,70,706,76,707,80,711,81,
     711,90,707,90,707,83,707,91,705,94,707,95,717,91,712,89,712,87,717,84,720,87,
     721,96,732,95,732,86,735,82,731,81,729,78),
    (676,69,678,73,676,75,672,75,675,78,675,88,672,95,673,96,675,93,677,83,680,82,
     681,92,678,94,680,96,682,94,682,88,684,84,687,86,687,94,689,96,700,96,702,94,
     701,91,698,94,690,94,688,92,689,84,691,83,693,85,693,90,695,88,698,89,700,80,
     696,80,694,77,692,77,693,80,690,82,687,78,690,74,699,74,700,72,692,72,691,69,
     688,69,687,75,684,76,683,74,679,73,681,71),
    (613,69,612,83,628,82,630,84,630,91,628,94,622,94,630,97,633,94,634,82,632,80,
     616,80,615,77,633,75,634,73,617,74,616,70),
    (600,71,597,72,594,69,592,69,590,72,585,73,592,75,591,77,584,77,585,79,593,80,
     593,85,591,88,589,88,588,85,585,84,587,87,581,90,580,79,574,79,578,83,578,95,
     586,89,589,89,590,91,584,96,589,95,595,89,603,89,602,87,596,87,595,81,593,79,
     599,78,601,82,603,77,596,77,594,75,596,73,600,73),
    (640,78,642,79,643,76,647,74,662,74,663,77,666,77,667,73,664,71,657,72,655,69,
     651,68,652,71,649,73,641,72),
    (430,57,431,60,427,62,426,60),
    (701,56,702,60,706,63,720,62,717,57,715,61,707,60,704,56),
    (698,56,696,56,693,61,696,62),
    (633,57,635,55,641,55,642,59,634,60),
    (269,55,273,56,271,60,267,58),
    (388,56,390,54,396,56,397,58,392,59),
    (310,55,314,54,316,58,312,60,310,58),
    (720,55,724,60,727,59,726,56,722,54),
    (709,54,709,56,712,58,713,56),
    (435,53,436,50,443,51,439,55),
    (425,51,428,50,432,54,428,57),
    (632,51,635,49,641,49,642,53,634,54),
    (267,51,269,49,273,50,272,53,268,53),
    (589,50,590,48,597,47,599,49,596,53,593,53),
    (310,51,311,47,315,47,317,49,315,52),
    (646,47,628,47,629,62,645,63),
    (435,46,439,45,440,47,436,48),
    (430,46,430,49,424,49,425,51,423,53,427,57,419,60,418,57,420,47,422,45),
    (391,45,396,47,395,49,392,49,397,52,395,54,389,53),
    (702,50,704,48,714,47,703,47,703,45,717,45,717,48,714,51),
    (586,46,592,56,586,61,584,61,584,63,596,59,605,64,609,60,602,58,599,55,603,51,
     605,46),
    (260,44,264,45,265,58,263,60,260,59),
    (267,44,271,43,273,46,270,48,267,46),
    (453,53,455,56,468,55,469,59,467,61,462,61,468,65,471,65,473,62,473,56,475,54,
     487,54,488,51,474,51,473,50,478,44,467,43,460,44,461,46,471,47,467,52),
    (277,42,281,45,281,56,279,59,276,58,275,46),
    (332,43,336,47,337,56,332,61,334,63,336,63,339,60,357,65,366,65,369,60,356,61,
     341,58,341,44,339,42),
    (573,41,572,43,577,45,577,56,575,59,579,61,584,55,580,53,581,42),
    (435,41,439,40,440,42,436,43),
    (310,41,315,40,316,44,311,45),
    (557,41,559,39,562,41),
    (386,43,389,39,391,41,396,42,392,45,388,45),
    (355,39,358,41,358,44,356,46,352,46,352,41),
    (509,38,511,40,507,46,504,46,501,42,504,41,506,38),
    (221,44,228,37,233,38,239,43,234,45),
    (421,37,430,36,431,37,429,39,423,40,431,42,429,44,422,44,420,42),
    (389,39,390,36,394,36,396,38,390,40),
    (382,36,385,38,382,46,386,47,387,51,385,54,382,53,384,59,380,62,379,39),
    (732,62,734,63,739,61,747,54,749,55,750,60,753,62,766,62,768,58,765,52,765,55,
     762,59,754,58,752,55,753,49,750,47,751,37,746,36,747,41,744,51,737,59),
    (402,35,403,37,401,38,400,37),
    (557,36,559,34,562,36),
    (545,34,553,36,551,38,546,38,547,40,553,41,548,44,554,46,548,49,554,51,551,53,
     546,53,552,55,554,57,552,59,546,58,542,55,544,44,541,44,540,42),
    (705,34,712,33,713,35,708,38),
    (660,35,661,32,676,33,674,36),
    (334,32,334,34,339,39,341,37,341,34),
    (314,31,317,34,316,37,311,36),
    (286,31,253,33,255,37,266,37,264,41,255,41,256,61,258,64,269,62,278,62,282,64,
     284,63,284,40,271,41,269,39,272,35,285,34),
    (206,31,197,48,207,64,208,61,200,49,200,46,208,33),
    (585,44,590,41,593,33,598,34,598,40,602,43,605,43,608,39,605,40,602,38,602,30,
     587,30,588,37),
    (575,30,574,31,580,37,582,33),
    (309,30,304,43,302,44,306,46,306,64,310,64,311,62,328,61,328,59,320,58,321,54,
     326,53,326,51,320,50,321,47,325,46,325,44,321,44,320,41,322,39,326,39,327,37,
     321,37,321,33,318,31),
    (295,30,296,36,291,39,292,41,296,42,296,47,291,51,296,54,296,58,292,61,295,64,
     298,64,299,51,302,48,299,43,303,38,300,36,300,31),
    (227,30,225,34,212,46,218,45,221,48,226,48,228,50,226,53,219,54,222,56,226,55,
     228,59,226,61,214,63,246,64,248,61,247,60,235,61,233,59,234,55,242,54,241,52,
     234,52,233,48,239,47,241,45,245,46,249,42,237,37,232,33,232,31),
    (199,30,190,44,189,49,197,63,201,64,192,48,201,33,201,31),
    (774,29,772,31,781,45,773,60,775,62,782,51,784,44,778,33),
    (762,31,760,29,735,30,737,38,737,51,740,51,741,35,743,33,750,32,756,33,757,50,
     760,50),
    (656,29,656,44,659,46,673,46,674,48,672,50,652,50,652,52,660,53,661,58,664,60,
     667,57,663,55,663,53,673,52,675,54,675,59,669,60,675,64,678,64,679,54,681,52,
     687,52,688,50,680,49,677,46,686,44,684,38,681,42,662,43,660,40,665,38,680,38,
     681,30),
    (628,29,630,44,642,44,647,42,646,37,644,40,634,41,632,39,634,37,644,34,645,32,
     643,30,634,35,633,30),
    (617,29,618,36,613,38,613,40,618,42,618,47,612,49,614,52,618,53,618,57,616,59,
     613,59,616,62,621,63,622,49,626,46,622,44,622,41,626,38,622,35,622,30),
    (497,29,497,37,495,39,492,39,496,43,492,54,494,54,496,51,498,52,497,64,501,64,
     502,62,501,50,507,47,511,49,514,55,505,63,512,62,516,59,526,64,528,63,529,60,
     520,55,522,48,526,46,528,43,520,40,523,45,520,45,517,51,515,51,511,46,514,42,
     512,39,513,38,527,37,528,34,520,34,520,31,512,29,515,34,507,35,505,38,503,38,
     501,36,501,30),
    (453,44,454,46,457,46,457,43,459,41,473,39,481,39,481,43,485,44,487,38,485,36,
     479,35,483,31,480,29,478,29,473,37,470,36,472,32,469,29,466,29,465,30,470,36,
     463,38,462,36,464,33,460,30,457,32,461,37,455,37),
    (405,33,401,33,397,29,395,29,396,32,391,35,383,34,382,31,378,30,377,36,371,46,
     374,46,376,48,375,64,384,63,388,60,397,64,406,65,409,61,401,61,399,59,402,55,
     407,55,407,53,400,52,406,49,400,47,405,45,409,39),
    (347,31,348,36,344,38,349,43,347,47,344,47,347,51,345,56,348,57,352,49,357,49,
     358,58,360,59,361,50,363,48,368,47,367,45,364,46,361,44,362,40,365,39,366,36,
     362,36,361,30,357,29,356,37,352,35,351,31),
    (781,28,780,31,789,44,789,47,780,61,783,63,790,52,793,44,783,28),
    (566,33,559,32,555,28,553,28,550,33,533,33,535,36,539,37,535,46,538,46,540,48,
     539,53,535,52,537,57,534,63,536,63,540,59,543,59,554,63,566,64,569,60,556,59,
     558,54,567,53,557,51,558,49,565,48,557,46,559,44,565,43,565,41,568,38),
    (447,32,436,32,430,28,428,29,428,33,415,33,416,53,412,63,414,64,419,60,422,62,
     426,61,431,65,434,65,436,58,446,63,449,60,441,56,445,53,443,49,444,46,448,43,
     443,38,436,38,435,36,441,34,445,35),
    (695,32,696,34,700,34,702,36,701,38,692,38,693,41,697,42,699,53,719,52,721,49,
     720,42,701,43,699,41,700,40,727,38,727,36,717,36,718,33,721,33,723,31,722,30,
     713,30,709,27,706,27,705,31),
)
