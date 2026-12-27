# SPDX-License-Identifier: GPL-3.0-or-later
"""Isolated survey alternative for the auditorium upper outline, scene 38.

It shares scene 01's metre coordinates, not its wall axes. No seating,
unseen wall bases or new openings are extrapolated from the aerial survey.
"""
from kit import d, bpy, Shape, Vector, activate
from math import sqrt,floor

O=(-99.620453515,120.141410380)
U=(.702207750,.711972104)
FRONT_HALF=15.2818
REAR_HALF=10.20174
REAR_SHIFT=.1385
BACK=28.24525
TURN=19.14201
MARGIN=.335
PITCH=.20308
LOW=8.64012
PREFIX='J5·航拍轮廓 | '
SHEET=PREFIX+'双坡与横谷'
RIB=PREFIX+'平行压型肋'
EDGE=PREFIX+'四周压边'
STRIP=PREFIX+'可见弧墙檐带'
TRIM=PREFIX+'左右侧内衬与后檐'
CORNERS=PREFIX+'可见两处高窗上角'


def pos(x,y,z):
    return (O[0]+U[0]*x-U[1]*y,O[1]+U[1]*x+U[0]*y,z)


def arc(x,inner=False):
    xc,y0,r=(.168242,-2.62185,41.16224)if inner else (.146769,-3.05574,41.77800)
    return y0+r-sqrt(r*r-(x-xc)**2)


def side(s,y):
    return s*FRONT_HALF+(s*(REAR_HALF-FRONT_HALF)+REAR_SHIFT)*y/BACK


def height(y):
    if y<TURN:return LOW+(TURN-y)*(11.312-LOW)/TURN
    return LOW+(y-TURN)*(9.477025-LOW)/(27.75727-TURN)


def cap(y):
    if y<TURN:return 9.35+(TURN-y)*(11.744-9.35)/TURN
    return 9.35+(y-TURN)*(10.15-9.35)/(BACK-TURN)


def loft(body,poly,lo,hi,mat):
    a=sum(x*v-y*u for (x,y),(u,v)in zip(poly,poly[1:]+poly[:1]))
    assert abs(a)>1e-8
    if a<0:poly=poly[::-1]
    def row(z):
        return [pos(x,y,z(x,y)if callable(z)else z)for x,y in poly]
    p,q=row(lo),row(hi)
    assert min(b[2]-a[2] for a,b in zip(p,q))>.0001
    body.shell(p,q,mat)


def sheet(body,lines):
    boundary=[(x,arc(x,True)-.012)for x in [(-1+i/35)*(FRONT_HALF-MARGIN)for i in range(71)]]
    a=side(-1,TURN)+MARGIN;b=side(1,TURN)-MARGIN
    front=boundary+[(b,TURN),(a,TURN)]
    rear=[(a,TURN),(b,TURN),(side(1,27.77)-MARGIN,27.77),(side(-1,27.77)+MARGIN,27.77)]
    for outline in (front,rear):
        loft(body,outline,lambda x,y:height(y)-.082,lambda x,y:height(y),'浅灰压型屋面')
    n=0
    for i in range(-floor(FRONT_HALF/PITCH),floor(FRONT_HALF/PITCH)+1):
        x=i*PITCH
        s=1 if x>=0 else -1
        y0=arc(x,True)+.04
        y1=min(27.72,BACK*(FRONT_HALF-MARGIN-.071-abs(x))/(FRONT_HALF-REAR_HALF-s*REAR_SHIFT))
        if y1-y0<.08:continue
        for a0,b0 in ((y0,min(TURN-.069,y1)),(TURN+.069,y1)):
            if b0-a0<.045:continue
            def rib(z):
                return [pos(x+t,z,height(z)+u)for t,u in ((-.021,-.002),(-.01,.026),(.01,.026),(.021,-.002))]
            lines.shell(rib(a0),rib(b0),'铝板·灰线')
        n+=1
    for y0,y1 in [(TURN-.076,TURN),(TURN,TURN+.076)]:
        poly=[(side(t,y)-t*(MARGIN-.014),y) for t,y in [(-1,y0),(1,y0),(1,y1),(-1,y1)]]
        loft(lines,poly,lambda x,y:height(y)-.002,lambda x,y:height(y)+.008,'铝合金')
    return n


def perimeters(trim,edge,face):
    for s in [-1,1]:
        start=arc(s*FRONT_HALF)
        for y0,y1 in ((start,TURN),(TURN,BACK)):
            def strip(a,b):
                return [(side(s,y)-s*margin,y)for margin,y in ((a,y0),(b,y0),(b,y1),(a,y1))]
            loft(edge,strip(0,MARGIN),lambda x,y:cap(y)-.062,lambda x,y:cap(y),'铝合金')
            loft(trim,strip(.04,MARGIN+.03),lambda x,y:height(y)-.122,lambda x,y:cap(y)-.056,'铝板·灰线')
    def cross(y0,y1,w):
        return [(side(s,y)-s*w,y)for s,y in ((-1,y0),(1,y0),(1,y1),(-1,y1))]
    loft(edge,cross(27.93682,BACK,0),10.08,10.142,'铝合金')
    loft(trim,cross(27.75727,28.147,.14),9.372,10.089,'铝板·灰线')
    # A belt observed in the unobstructed portions of the curved facade.
    xs=[(-1+i/35)*FRONT_HALF for i in range(71)]
    for x0,x1 in zip(xs,xs[1:]):
        def band(a,b):
            return [(x,arc(x)+t)for x,t in ((x0,a),(x1,a),(x1,b),(x0,b))]
        lip=[(x0,arc(x0)),(x1,arc(x1)),(x1,arc(x1,True)),(x0,arc(x0,True))]
        loft(edge,lip,11.675,11.75,'铝合金')
        loft(face,band(.012,.27),9.62,11.684,'主席台·洞石')
        loft(face,band(-.019,.032),9.622,9.85,'砂岩·米色')
        loft(face,band(-.009,.036),11.392,11.426,'预制混凝土·压顶')
        loft(face,band(.22,.51),9.78,11.687,'铝板·灰线')
        loft(face,band(.025,.246),9.255,9.625,'面砖·浅红')


def corners(body):
    # Only trace visible L-shaped frame ends. Do not complete hidden windows.
    for s,x,y,z in [(-1,-8.761,-2.067,9.048),(1,8.898,-1.955,8.962)]:
        off=y-arc(x)
        def trace(u,v,lo,hi,material='石灰岩·浅米'):
            a=x-s*u;b=x-s*v
            poly=[(a,arc(a)+off),(b,arc(b)+off),(b,arc(b)+off+.38),(a,arc(a)+off+.38)]
            loft(body,poly,lo,hi,material)
        trace(0,1.54,z-.083,z)
        trace(0,.089,z-.42,z-.079)
        trace(0,1.54,z,9.263,'面砖·浅红')


def apply():
    if any(s.name.startswith('38 ')for s in d.scenes):raise ValueError('Scene 38 exists')
    source=activate('01')
    s=d.scenes.new('38  箴华音乐厅 · 航拍上部轮廓备选')
    s.unit_settings.system='METRIC'
    s.use_fake_user=True
    s.world=source.world
    s['用途']='按俯斜影像定位可见屋面。保留原室内平面的合模另见 31。'
    s['未接入原因']='两版前后弦的进深差接近 3.9 米。树叶遮挡地面，不外推座席、墙脚或窗总数。'
    s['拍摄依据']='形状及位置按多个俯斜机位拟合，摄像机漂移使绝对平面位置存在误差。高窗只示两处上角。'
    s.frame_start=1;s.frame_end=1
    c=d.collections.new('J5 · 航拍备选 | 只在 38 查看')
    s.collection.children.link(c)
    rig=d.objects.new('J5·箴华航拍备选原点',None)
    c.objects.link(rig)
    rig.location=pos(0,TURN,LOW)
    bpy.context.window.scene=s
    bpy.context.view_layer.update()
    groups={n:Shape()for n in (SHEET,RIB,EDGE,STRIP,TRIM,CORNERS)}
    count=sheet(groups[SHEET],groups[RIB])
    perimeters(groups[TRIM],groups[EDGE],groups[STRIP])
    corners(groups[CORNERS])
    for name,body in groups.items():
        o=body.finish(name,rig,pos(0,TURN,LOW))
        o.parent=rig
        o.matrix_parent_inverse=rig.matrix_world.inverted_safe()
        o['HZ2_范围']='航拍上部轮廓校核件，窗角为局部标记，不代表完整立面。保留与校园相同的世界坐标。'
    camera=d.cameras.new('航拍屋面校核')
    camera.type='ORTHO'
    camera.ortho_scale=52.0
    cam=d.objects.new('J5·箴华航拍备选观察机位',camera)
    c.objects.link(cam)
    cam.location=pos(19.,-52.,48.)
    cam.rotation_euler=(Vector(pos(0.,11.,10.))-cam.location).to_track_quat('-Z','Y').to_euler()
    s.camera=cam
    bpy.context.view_layer.update()
    assert all(n not in source.objects and n in s.objects for n in groups)
    activate('01')
    return dict(scene=s.name,objects=list(groups),camera=cam.name,origin=O,cross_axis=U,
                width_m=[2*FRONT_HALF,2*REAR_HALF],depth_m=BACK,fold_depth_m=TURN,
                rim_z_m=[11.75,9.35,10.142],plate_z_m=[11.312,LOW,9.477025],
                rib_spacing_m=PITCH,rib_positions=count)
