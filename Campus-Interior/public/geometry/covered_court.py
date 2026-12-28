# SPDX-License-Identifier: GPL-3.0-or-later
"""Interior of the membrane courts. Preserve slab, gate gaps and six court axes."""
from math import pi, cos, sin
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import bpy
import canopy
from kit import Shape, d, material, activate, scene

FLOOR = '棚下篮球场 · 篮筐与界线'
PREFIX = 'J0·棚下 | '
EDGE = PREFIX+'砖红缓冲区和中圈'
LINES = PREFIX+'中缝训练格及弧线接头'
POSTS = PREFIX+'围网上缘白色圆饰'
FIXTURES = PREFIX+'边梁灯座与线槽'
TRAINING = [PREFIX+'横向移动架 · 西', PREFIX+'横向移动架 · 东']
STEEL = '包塑围网'
RED = '球场·砖红'
WHITE = '场地线·白'
X = (71.61548,90.43388)
Y = (87.28750,118.92500,150.55835)
BASE = .1205
PAINT = .12165


def ensure(ok, why):
    if not ok:
        raise ValueError(why)


def floor(ref):
    # Source vertices are local. Retain the real footprint, the walkway seam at
    # x=101.005 and every white line in plan. Only alter the surface stack.
    old = ref.data
    M = ref.matrix_world
    inv = M.inverted()
    materials = [m.name for m in old.materials]
    slots = {m:set() for m in materials}
    for poly in old.polygons:
        slots[materials[poly.material_index]].update(poly.vertices)
    ensure(len(slots['球场·松绿'])==8 and len(slots['球场·墨绿'])==48
           and len(slots[RED])==48,'Unexpected original court')
    count = [0,0,0]
    mesh = old.copy()
    mesh.name = PREFIX+'球场面层与既有白线'
    # Red insets were inferred before the interior views. The new floor close-up
    # shows a green key. Drop the separate red rectangles entirely.
    import bmesh
    for role, ids in slots.items():
        for i in ids:
            q = M @ old.vertices[i].co
            if role == '球场·墨绿':
                if q.z < .13:
                    continue
                q.z = BASE + .00045
                count[0] += 1
            elif role==WHITE:
                # Keep linework in its existing stacking order, within 1.6 mm
                # of the bonded playing surface. The previous paint floated.
                q.z = PAINT + (q.z-.153)*.076
                count[1] += 1
            else:
                continue
            mesh.vertices[i].co = inv @ q
    bm=bmesh.new()
    try:
        bm.from_mesh(mesh)
        bm.verts.ensure_lookup_table()
        count[2] = len(slots[RED])
        bmesh.ops.delete(bm,geom=[bm.verts[i] for i in slots[RED]],context='VERTS')
        bm.to_mesh(mesh)
    finally:
        bm.free()
    mesh.update()
    ref.data = mesh
    ref['HZ2_面层']='保留原场地及白线平面位置。棚下近景可见绿地、砖红中圈及场外红带。'
    return count


def paint(ref):
    red,lines = Shape(),Shape()
    # Infill the gaps between green rectangles, not the north-south walkway.
    def fill(x0,x1,y0,y1):
        red.box((x0+x1)/2,(y0+y1)/2,BASE-.0004,x1-x0,y1-y0,.00146,RED)
    for a,b in [(63.385,63.7353),(79.4957,82.5537),(98.314,99.845)]:
        fill(a,b,70.25,167.51)
    for x in X:
        a,b=x-7.8804,x+7.8804
        for lo,hi in [(70.25,72.6256),(101.9494,104.2631),
                      (133.5869,135.8964),(165.2203,167.51)]:
            fill(a,b,lo,hi)
        for y in Y:
            red.rod((x,y,BASE+.0002),(x,y,BASE+.00090),1.868,RED,88)
            # The lateral ends of the source three-point arc stop in the
            # painted area. Connect the two stubs back to each baseline.
            for side in (-1,1):
                for end in (-1,1):
                    px = x + side*6.914
                    lo,hi = 12.841,14.496
                    lines.box(px, y+end*(lo+hi)/2, PAINT-.00032, .078,hi-lo,.00155, WHITE)
    # The two observations show a row of ladder marks in the central red lane.
    # No assumption of identical training ladders on the other courts.
    x = (X[0]+X[1])/2
    y = Y[1]+1.58
    for sign in (-1,1):
        lines.box(x+sign*.259,y,PAINT-.00051,.032,9.34,.00145,WHITE)
    for i in range(19):
        lines.box(x,y+(i-9)*.517,PAINT-.0005,.488,.031,.00148,WHITE)
    a=red.finish(EDGE,ref,(81.,119.,BASE))
    b=lines.finish(LINES,ref,(81.,119.,BASE))
    a['HZ2_推定']='红带按现有绿场边界铺设，红圈半径按原白圈内缘。'
    b['HZ2_推定']='中缝可见训练格，长度与格数推定，仅复原一段。'
    return [a.name,b.name]

def mobile(ref):
    # A transverse pair is visible at only one of the crossings. Keep each
    # stand individually selectable and moveable rather than bake it into a slab.
    frames=[]
    for side,label in zip((-1,1),TRAINING):
        g=Shape()
        canopy.backboard(g)
        steel=STEEL
        g.box(0,1.932,.224,1.116,1.184,.39,steel)
        for s in (-1,1):
            for y in (1.476,2.380):
                g.rod((s*.424-.044,y,.038),(s*.424+.044,y,.038),.056,'深色烤漆',16)
            g.box(s*.526,1.967,.319,.063,1.176,.574,steel)
            g.rod((s*.445,2.377,.421),(s*.178,1.55,2.04),.044,'不锈钢',10)
            g.rod((s*.385,1.61,.42),(s*.155,1.567,2.27),.046,steel)
            g.box(s*.097,1.564,1.536,.172,.205,2.334,steel)
        g.box(0,.47,3.285,.225,.856,.197,steel)
        g.box(0,.143,3.25,1.556,.155,.139,steel)
        canopy.sweep(g,[(0,1.58,2.544),(0,1.58,2.726),(0,1.54,2.898),(0,1.46,3.041),
                        (0,1.28,3.183),(0,1.09,3.260),(0,.806,3.293)],.121,steel,16)
        for s in (-1,1):
            g.rod((s*.076,1.11,3.216),(s*.625,.099,3.766),.033,steel,10)
            g.box(s*.625,.095,3.766,.106,.079,.088,steel)
        # A short vertical projection above each board and its longitudinal
        # steelwork are a separate family from the usual straight hoop poles.
        g.box(0,.266,3.739,.057,.455,.075,steel)
        g.rod((0,.36,3.244),(0,.36,3.744),.031,steel,8)
        g.box(0,.088,3.743,.096,.059,.091,steel)
        # Photo scales put the two wheeled bases just clear of the centre line.
        a=g.finish(label,ref,(0,0,0))
        a.matrix_basis=Matrix.Translation((81.146+side*2.753,134.742,.138)) @ Matrix.Rotation(side*pi/2,4,'Z')
        a['HZ2_估值']='棚下可见一对横向带底箱器材。近似位置，可单独移动或隐藏。不作为固定点位。'
        frames.append(a.name)
    return frames


def perimeter(ref):
    # Small opaque globe tops on the west fence were absent in the prior mesh.
    caps=Shape()
    white=material(PREFIX+'乳白球罩',(.75,.738,.684),.42)
    poles=[]
    for a,b in [(70.276,99.384),(104.398,132.227),(136.294,167.492)]:
        import math
        n=math.ceil((b-a)/3.32)
        for j in range(0,n+1,2):
            cy=a+(b-a)*j/n
            poles.append(cy)
            caps.rod((63.40,cy,3.614),(63.40,cy,3.702),.057,STEEL,12)
            vs=[];fs=[];k=14
            for i in range(1,10):
                t=pi*i/10
                for r in range(k):
                    ang=2*pi*r/k
                    vs.append((63.40+.112*sin(t)*cos(ang),cy+.112*sin(t)*sin(ang),3.761-.112*cos(t)))
                    if i>1:
                        l=(i-2)*k+r;u=(i-2)*k+(r+1)%k
                        fs.append((l,u,u+k,l+k))
            fs.extend([tuple(reversed(range(k))),tuple(range(8*k,9*k))])
            caps.solid(vs,fs,white,range(len(fs)-2))
    ob=caps.finish(POSTS,ref,(63.40,120,3.60))
    ob['HZ2_推定']='西侧上缘可见间隔式乳白球罩，按原网柱位置隔柱复现，数目估计。'
    # West floodlights sit on the upper face of the edge beam. The old
    # underslung lights on that side were based on the east stand elevation.
    import bmesh
    holder=d.objects['J0·风雨球场 | 柱头及顶灯']
    verts=holder.data.vertices
    drop={i for p in holder.data.polygons
          if holder.data.materials[p.material_index].name in ('深色烤漆','灯罩')
          and (holder.matrix_world@p.center).x<63.15 for i in p.vertices}
    ensure(len(drop)==12*16,'West eave light fittings')
    for f in holder.data.polygons:
        ensure(len(set(f.vertices)&drop) in (0,len(f.vertices)), 'Split eave block')
    m=holder.data.copy()
    bm=bmesh.new()
    try:
        bm.from_mesh(m)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm,geom=[bm.verts[i] for i in drop],context='VERTS')
        bm.to_mesh(m)
    finally:
        bm.free()
    m.update()
    holder.data=m
    pack=Shape()
    for i in range(canopy.NB):
        x=canopy.W+.189
        y=canopy.YN-(i+.5)*canopy.PITCH
        z=canopy.profile(-1)-.117
        pack.box(x,y,z,.073,.226,.142,STEEL)
        pack.box(x+.088,y,z+.033,.168,.086,.064,'压顶·银灰')
        for sign in (-1,1):
            pack.rod((x+.12,y+sign*.117,z+.027),(x+.218,y+sign*.117,z+.164),.016,STEEL,8)
        a=Vector((x+.214,y,z+.178))
        s=Vector((0,1,0)); t=Vector((.574,0,.819)); N=s.cross(t)
        def rect(center,w,h,th,mt):
            pts=[center+s*r*w/2+t*q*h/2 for r,q in ((-1,-1),(1,-1),(1,1),(-1,1))]
            pack.shell([p-N*th/2 for p in pts],[p+N*th/2 for p in pts],mt)
        rect(a,.341,.234,.086,'深色烤漆')
        rect(a+N*.044,.288,.183,.012,'灯罩')
    pack.rod((canopy.W+.19,canopy.YS,7.892),(canopy.W+.19,canopy.YN,7.892),.014,'深色烤漆',8)
    lamps=pack.finish(FIXTURES,ref,(63,119,8))
    lamps['HZ2_推定']='从场内可见的西缘梁朝场内斜灯。东侧梁下灯不变，安装节点为估计。'
    return [ob.name,lamps.name],poles

def apply():
    ref=d.objects[FLOOR]
    count=floor(ref)
    new=paint(ref)
    frames=mobile(ref)
    objs,globe_y=perimeter(ref)
    bpy.context.view_layer.update()
    return dict(surface_changes=count,base=FLOOR,added=new+objs+frames,
                hoop_positions='原十二个板心',portable_hoops=frames,globe_y=globe_y,
                survey='从棚下纵向与横向视图确认。板后立柱形制参照侧视，仅附一对可移训练架。')


def verify():
    from court_seats import _SOURCES
    checks={}
    for code in ('01','31'):
        s=activate(code)
        for label in [EDGE,LINES,POSTS,FIXTURES,*TRAINING]:
            ensure(label in s.objects and not s.objects[label].hide_render,'Missing '+label)
        def world(o):
            return [o.matrix_world@v.co for v in o.data.vertices]
        def tree(o):
            return BVHTree.FromPolygons(world(o),[tuple(p.vertices) for p in o.data.polygons])
        ref=s.objects[FLOOR]
        mats=ref.data.materials
        paint_idx={v for p in ref.data.polygons if mats[p.material_index].name==WHITE for v in p.vertices}
        vv=world(ref)
        ensure(len(paint_idx)>3000 and all(BASE+.001<vv[k].z<BASE+.002 for k in paint_idx),
               'Paint layer still elevated')
        top=tree(s.objects[EDGE])
        ground=tree(ref)
        discs=0
        for x in X:
            for y in Y:
                for dx,dy in ((.38,.42),(-.65,-1.04),(1.51,-.52)):
                    point=(x+dx,y+dy,.25)
                    hit=top.ray_cast(point,(0,0,-1),.22)[0]
                    ensure(hit and abs(hit.z-BASE-.0009)<.00008,'Unbonded centre disk')
                    discs+=1
        frame_tests=0
        racks=[s.objects[n] for n in (*_SOURCES,*TRAINING)]
        moving=[]
        foot_gap=0.
        for i,o in enumerate(racks):
            vertices=world(o)
            h=min(t.z for t in vertices)
            touches=0
            for p in vertices:
                if p.z>h+.0002:
                    continue
                hits=[z.ray_cast(p+Vector((0,0,.06)),(0,0,-1),.098)[0] for z in (ground,top)]
                hits=[z.z for z in hits if z is not None]
                ensure(hits and -.0029<p.z-max(hits)<.0002,'Rack misses court '+o.name)
                touches+=1
                foot_gap=max(foot_gap,abs(p.z-max(hits)))
            if i<12:
                ensure(touches==32,'Missing round base '+o.name)
            else:
                ensure(touches==8,'Wheels '+o.name)
                moving.append(tree(o))
            frame_tests+=touches
        for i,t in enumerate(moving):
            for o in racks[:12]:
                ensure(not t.overlap(tree(o)),'Practice stand clips a fixed rack')
            ensure(not t.overlap(tree(s.objects[POSTS])),'Globe intersection')
        ensure(not moving[0].overlap(moving[1]),'Portable bases cross')
        ensure(not tree(s.objects[FIXTURES]).overlap(tree(s.objects['J0·风雨球场 | 十二跨张拉膜 · 双侧弧口'])),
               'Luminaire clips fabric')
        checks[code]=dict(court_disks=6,paint_vertices=len(paint_idx),disk_samples=discs,
                          fixed_racks=12,portable_racks=2,floor_samples=frame_tests,
                          max_inset_mm=round(1000*foot_gap,3))
    return checks
