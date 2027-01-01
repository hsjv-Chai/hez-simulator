# SPDX-License-Identifier: GPL-3.0-or-later
"""Four measured openings between the music hall portal and the art case.

Exterior world coordinates in metres. Positive Y is the road side.
The two successive camera passes have independent scale and drift. Meet
the original sill elevation and fit a single line to the five pairs of piers.
"""
from math import cos, pi, sin, tau
from random import Random

import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from kit import Shape, scene
from survey_parts import beam, colour, cuboid, grain, require, section
from gallery_surface import stone
from gallery_fittings import TAG, finish

ANNEX = '合 · 音乐厅附翼与背台'
OLD_DOOR = ('门扇与拉手.084','J0·拉手安装件 | 084')
PAIR = ('铝合金窗组.2501','铝合金窗组.2502')
Z = .88543
AXES = (-103.152,-97.36,-91.57,-85.78,-79.99)
SOUTH,NORTH = 147.87,152.407
WIDTH = .553
FACE = -103.578
EAST = -79.253
FLOOR = '直廊四跨石地和压边'
POSTS = '五对方柱与磨石踢脚'
ROOF = '廊顶分仓梁与挑檐'
FRIEZE = '南北横梁与短竖梃'
LAMPS = '廊顶四盏环形灯'
RAIL = '路侧栏片及小门收口'


def originals():
    ob = scene('31').objects[ANNEX]
    require(list(ob.users_scene)==[scene('31')] and len(ob.data.vertices)==528,
            'The portal needs the joined wing')
    # This imported building represents each face with its own perimeter.
    # The entrance was a painted rectangle on face 278. Keep the flanks,
    # the gutter and the capping. The new wall leaves a real through-opening.
    ob.data = ob.data.copy()
    M,inv = ob.matrix_world,ob.matrix_world.inverted()
    bm = bmesh.new()
    try:
        bm.from_mesh(ob.data)
        bm.faces.ensure_lookup_table()
        old = bm.faces[278]
        require({v.index for v in old.verts}=={455,458,452,451},'Annex face numbering')
        for v in bm.verts:
            p = M@v.co
            if p.x < -102.92 or p.y < 142.5:
                continue
            # The existing coping overhangs its wall by 95 mm along X.
            x = -102.536-.02594*(p.y-142.871)
            p.x += FACE-.021-x
            if p.y < 143.25:
                p.y = 141.408+(p.y-142.871)
            v.co = inv@p
        bmesh.ops.delete(bm,geom=[old],context='FACES_ONLY')
        bm.to_mesh(ob.data)
    finally:
        bm.free()
    ob.data.update()
    ob['HZ2_改造'] = '以门套和双窗为准收进附翼东墙，保留北墙、台口与原压顶。'
    return {key:None for key in (*OLD_DOOR,*PAIR)}


def deck(st):
    core = stone('柱脚磨石·深沿',(.283,.236,.207),1.22,.20,.0018)
    bed = stone('压顶米石·灰底',(.322,.293,.267),1.24,.114,.0016)
    grout = finish('廊砖背缝',(.108,.102,.079),.87)
    palette = [stone('直廊花岗'+str(j),tuple(v*f for v in (.392,.346,.313)),
                     1.27+j*.062,.14,.00072,0.,.57) for j,f in enumerate((.956,.977,1.,1.032,1.065))]
    g = Shape()
    x0,x1,y0,y1 = FACE-.204,EAST,147.604,152.702
    cuboid(g,x0,y0,.014,x1,y1,Z-.081,core)
    cuboid(g,x0,y0,Z-.082,x1,y1,Z-.032,bed)
    cuboid(g,x0,y0,Z-.033,x1,y1,Z-.016,grout)
    rng = Random(311)
    for j in range(35):
        a = x0+j*(x1-x0)/35
        b = a+(x1-x0)/35
        for k in range(7):
            c = y0+k*(y1-y0)/7
            d = c+(y1-y0)/7
            top = Z+rng.uniform(-.00048,.00048)
            cuboid(g,a+.0012,c+.0011,Z-.017,b-.0012,d-.0011,top,rng.choice(palette))
    for x in AXES[:-1]:
        g.box(x+2.89,y0-.004,Z-.003,5.783,.014,.011,grout)
    for y in (y0+.044,y1-.05):
        g.box((x0+x1)/2,y,Z-.041,x1-x0,.105,.046,core)
    st.add('直廊',FLOOR,g,note='四跨廊内外铺装分界清楚。分格、外侧收边厚度及坡度待测。')


def columns(st):
    pale = stone('廊柱白砂',(.649,.582,.512),2.11,.085,.00054)
    foot = stone('柱脚磨石·廊柱',(.434,.348,.271),1.623,.22,.00102)
    edge = stone('柱脚磨石·淡边',(.525,.433,.342),1.51,.197,.00118)
    joint = finish('方柱脚暗缝',(.153,.125,.108),.85)
    g = Shape()
    for x in AXES:
        for y in (SOUTH,NORTH):
            g.box(x,y,Z+.077,WIDTH+.022,WIDTH+.022,.158,foot)
            g.box(x,y,Z+.151,WIDTH+.024,WIDTH+.024,.009,edge)
            g.box(x,y,Z+.159,WIDTH+.005,WIDTH+.005,.008,joint)
            cuboid(g,x-WIDTH*.5,y-WIDTH*.5,Z+.161,x+WIDTH*.5,y+WIDTH*.5,4.845,pale)
    st.add('直廊',POSTS,g,note='由连续正拍、反拍恢复四跨，双列五对方柱。两列按同一直线折中定位。')
    g = Shape()
    plaster = stone('廊梁白砂',(.723,.682,.621),1.93,.091,.00054)
    accent = stone('浅灰石·横楣',(.451,.388,.319),1.42,.17,.00096)
    strip = finish('镂空檐滴水',(.229,.194,.158),.84)
    for y in (SOUTH,NORTH):
        for a,b in zip(AXES,AXES[1:]):
            # Rectangular lights over the open edge. The beam is shallower
            # than the pier and has a narrow drip groove on its underside.
            start,end = a+WIDTH*.5-.001,b-WIDTH*.5+.001
            x = (a+b)*.5
            g.box(x,y,3.676,end-start,.293,.255,accent)
            for dy in (-.119,.119):
                g.box(x,y+dy,3.547,end-start,.013,.0045,strip)
            g.box(x,y,4.625,end-start,.433,.453,plaster)
            for j in range(1,4):
                g.box(start+(end-start)*j/4,y,4.102,.121,.21,.599,pale)
    st.add('直廊',FRIEZE,g,note='上窗分隔按正面实拍，柱脚有一圈独立磨石。')
    g = Shape()
    cuboid(g,FACE-.04,147.533,4.824,EAST,152.759,5.076,plaster)
    for i,x in enumerate(AXES):
        g.box(x,(SOUTH+NORTH)*.5,4.665,.352,NORTH-SOUTH,.359,plaster)
    grey = finish('廊面泛水',(.231,.213,.193),.79)
    for j,s in enumerate((-1.,1.)):
        y = (147.515,152.786)[j]
        mid = (FACE+EAST)*.5
        length = EAST-FACE
        g.box(mid,y,5.102,length,.173,.454,pale)
        g.box(mid,y,5.344,length,.214,.068,accent)
        g.box(mid,y+s*.094,5.303,length,.019,.029,strip)
        g.box(mid,y-s*.155,5.113,length,.161,.084,grey)
    g.box((FACE+EAST)*.5,150.15,5.079,EAST-FACE,5.057,.012,grey)
    st.add('直廊',ROOF,g,note='从门口回望可见横梁和分仓。屋面防水及压顶仅为轮廓估计。')
    g = Shape()
    bronze = finish('直廊灯边',(.188,.131,.073),.413,.69)
    glass = finish('直廊灯罩',(.798,.706,.514),.293,glow=.31)
    grommet = finish('直廊灯座',(.086,.074,.053),.52,.36)
    for a,b in zip(AXES,AXES[1:]):
        x,y = (a+b)*.5,(SOUTH+NORTH)*.5
        for z,h,r,m in ((4.789,.049,.267,grommet),(4.752,.042,.344,bronze),
                        (4.719,.057,.331,glass),(4.675,.033,.346,bronze),
                        (4.673,.015,.312,glass)):
            g.rod((x,y,z),(x,y,z+h),r,m,48)
        for i in range(8):
            t = i*tau/8
            g.box(x+.332*cos(t),y+.332*sin(t),4.735,.007,.007,.055,bronze)
    st.add('直廊',LAMPS,g,note='近门一跨可见金属窄箍圆灯，未入画的跨沿用相同构造。')


def fence(st,tablet):
    g = Shape()
    dark = finish('扁栏玄漆',(.031,.027,.034),.45,.47)
    green = finish('铜叶青漆',(.031,.109,.073),.48,.247)
    cap = finish('栏脚底板',(.089,.069,.063),.51,.512)
    y = NORTH
    for k,(a,b) in enumerate(zip(AXES,AXES[1:])):
        if k in (1,2):
            continue
        left,right = a+.272,b-.272
        g.box((a+b)/2,y,2.012,right-left,.059,.055,dark)
        g.box((a+b)/2,y,1.762,right-left,.039,.038,dark)
        n = 21
        for j in range(n):
            x = left+(j+.5)*(right-left)/n
            g.box(x,y,1.328,.029,.036,.891,dark)
            g.box(x,y,.891,.078,.071,.012,cap)
            if j%2==0:
                g.box(x,y,1.881,.029,.033,.215,dark)
            elif tablet:
                tablet.trefoil(g,x,y,1.88275,.279,green)
    st.add('直廊',RAIL,g,note='临路两端栏片有绿色三叶和扁铁。中间两跨保留实拍侧向出口。')


def install(st,tablet):
    deck(st)
    columns(st)
    fence(st,tablet)


def verify():
    sc = scene('31')
    require(all(q in scene('01').objects and q not in sc.objects for q in (*OLD_DOOR,*PAIR)),
            'Independent north doors and frames')
    def bvh(name):
        ob = sc.objects[TAG+name]
        return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],
                                    [tuple(p.vertices) for p in ob.data.polygons])
    pylons,floor = bvh(POSTS),bvh(FLOOR)
    nr = 0
    for y in (SOUTH,NORTH):
        for x in AXES:
            pos = pylons.ray_cast((x,y,5.1),(0,0,-1),1.)[0]
            require(pos and 4.842<pos.z<4.848,'Straight gallery pier')
            for dx,dy in ((0.,0.),(-.197,-.19),(.197,.19)):
                hit = floor.ray_cast((x+dx,y+dy,2.),(0,0,-1),1.5)[0]
                require(hit and abs(hit.z-Z)<.018,'Pier above ground')
                nr += 1
        for a,b in zip(AXES,AXES[1:]):
            require(pylons.ray_cast(((a+b)/2,y+1.,2.3),(0,-1,0),2.)[0] is None,
                    'Column through open bay')
    return dict(spans=4,rows=2,feet=nr)
