# SPDX-License-Identifier: GPL-3.0-or-later
"""Lake-facing teaching arcade, scene 31 only.

The ground-floor windows and stepped plinth are a return of the 45-degree
wing. Coordinates follow its existing masonry. Ground-floor door leaves are
closed surface studies, without room numbers or inferred interiors.
"""
from math import pi
from mathutils import Vector
from kit import Shape, material, scene
from lake_details import _WALL
from hall_current import OUTER
from survey_parts import clone, cut_components, on_master, place, require, transform
from gallery_surface import PREFIX, stone

LOGGIA = PREFIX+'教学翼五开间'
# Along the window wall, inward normal, height. The horizontal origin is
# the north corner of 架空主梁与背墙 at its existing wall face.
RETURN = place(-40.2477,90.301,0.,-3*pi/4)


def finishes():
    class Mats:
        plaster = stone('廊下浅灰抹面',(.694,.669,.588),1.79,.105,.00042,
                        tile='concrete_wall_004',avg=.185)
        white = material(PREFIX+'方柱返白',(.771,.748,.673),.71)
        ochre = stone('廊顶暖灰板',(.481,.423,.333),1.62,.075,.00035)
        black = material(PREFIX+'深色门框',(.033,.024,.019),.43,.13)
        leaf = stone('门扇旧漆',(.051,.033,.024),.93,.173,.00042,roughness=.46)
        green = material(PREFIX+'暗绿小门',(.027,.067,.045),.54)
        glass = material(PREFIX+'廊门上亮',(.028,.031,.033),.26,.16)
        brass = material(PREFIX+'旧门拉手',(.227,.179,.112),.4,.46)
        edge = material(PREFIX+'地砖黑边',(.051,.038,.031),.31)
        line = material(PREFIX+'廊下线管',(.382,.344,.275),.59)
        frame = material(PREFIX+'乳白窗料',(.661,.652,.557),.37,.16)
        shade = material(PREFIX+'转角窗洞',(.027,.038,.037),.63)
        pane = material(PREFIX+'窗面青灰',(.058,.087,.083),.255,.18)
        weave = material(PREFIX+'折帘背光',(.213,.228,.194),.67)
        hem = material(PREFIX+'折帘压褶',(.136,.151,.131),.67)
        aluminium = material(PREFIX+'百叶浅银',(.295,.291,.261),.39,.53)
        zinc = stone('雨棚压边',(.268,.266,.232),.58,.325,.00086,.16)
        stem = material(PREFIX+'砖墙明管',(.159,.072,.046),.63,.18)
        seam = material(PREFIX+'窗裙嵌缝',(.141,.129,.112),.84)
        sill = stone('窗下洗石',(.395,.366,.314),1.35,.193,.0011,
                     tile='concrete_wall_004',avg=.185)
    return Mats


def teaching(m):
    """Fork only in 31. Retain the measured six piers and the floor elevation."""
    ob = clone(_WALL,LOGGIA)
    me = ob.data
    require(len(me.vertices)==20912,'Check teaching arcade source')
    points = [ob.matrix_world@v.co for v in me.vertices[:488]]
    require(abs(points[456].x+37.053)<.002 and abs(points[448].z-.9009)<.002,
            'Check teaching wing wall and floor')
    # The first door group is partly obscured by the gallery.
    # The exposed pairs at the next two door stations and the ceiling fins
    # are replaced locally. Leave light fixtures and upper floors intact.
    for start,mat in ((456,m.plaster),(1624,m.ochre)):
        slot = len(me.materials)
        me.materials.append(mat)
        fs = [p for p in me.polygons if start<=p.vertices[0]<start+8]
        require(len(fs)==6 and all(start<=i<start+8 for f in fs for i in f.vertices),
                'Check plaster component')
        for f in fs:
            f.material_index = slot
    removed = set(range(888,1160))|set(range(1288,1560))|set(range(1632,2976))
    cut_components(ob,removed,20912)
    ob['HZ2_依据'] = '沿用柱网、楼面与上层外廊。首层见明管、浅灰粉墙与砖裙。门序和凹进深度待复测。'
    return ob,points


def door(g,m,y,w,top=3.502):
    # Recessed dark panel, three shallow reveals and a separate transom.
    z = .930
    g.box(-37.135,y,(z+top)/2,.168,w,top-z,m.black)
    g.box(-37.224,y,(z+2.766)/2,.016,w-.097,2.766-z,m.leaf)
    g.box(-37.223,y,(2.796+top-.057)/2,.014,w-.097,top-.057-2.796,m.glass)
    for sign in (-1,1):
        g.box(-37.229,y+sign*(w-.052)/2,(z+top)/2,.035,.052,top-z,m.black)
    for h in (z+.015,2.782,top-.026):
        g.box(-37.237,y,h,.033,w-.096,.033,m.black)
    for i in (-1,0,1):
        g.box(-37.233,y+i*(w-.103)*.245,(2.796+top-.053)/2,.012,.013,top-.053-2.796,m.black)
    g.box(-37.237,y+.38*w,1.91,.014,.058,.159,m.black)
    g.rod((-37.245,y+.38*w,1.92),(-37.286,y+.38*w,1.92),.012,m.brass)
    g.rod((-37.286,y+.38*w,1.92),(-37.286,y+.38*w-.113,1.92),.012,m.brass)


def notice(g,m,y,w):
    # The sheets are behind glazing at the far end. No invented poster text.
    g.box(-37.113,y,2.662,.129,w,.978,m.black)
    g.box(-37.182,y,2.662,.016,w-.052,.918,m.line)
    n = round(w/.48)
    for i in range(n):
        k = y+(i+.5-n/2)*(w-.11)/n
        g.box(-37.192,k,2.667,.007,(w-.19)/n,.816,m.frame)
        g.box(-37.198,k,2.945,.006,(w-.47)/n,.119,(m.pane,m.hem,m.line)[i%3])
        for j in range(3):
            g.box(-37.198,k,2.364+.144*j,.006,(w-.52)/n,.093,m.weave)


def inner(st,m,p):
    g = Shape()
    # Tile stripe and return against the end wall. Rest the stripe on the
    # existing raised glazed tile course, not on the fan landing below.
    g.box(-38.903,102.945,.9291,.085,24.48,.0016,m.edge)
    g.box(-38.02,90.838,.9291,1.679,.086,.0016,m.edge)
    g.box(-38.093,90.745,2.366,2.041,.093,2.874,m.black)
    g.box(-38.1,90.797,2.245,1.901,.04,2.611,m.glass)
    g.box(-38.096,90.789,3.926,2.089,.173,.425,m.white)
    # Brown tile stops at the same dark cap as the old plaster wall.
    g.box(-37.099,102.943,3.981,.143,24.474,.325,m.plaster)
    for z in (3.727,3.792):
        g.rod((-37.093,90.696,z),(-37.093,115.2,z),.019,m.line,12)
    for j in range(24):
        g.box(-37.077,91.285+j,3.759,.071,.022,.123,m.line)
    for i in range(6):
        a,b = p[i*32].y,p[i*32+1].y
        g.box(-39.094,(a+b)/2,3.102,.027,a-b,2.012,m.white)
        for y in (a+.008,b-.008):
            g.box(-39.206,y,3.102,.243,.022,2.012,m.white)
        if i:
            q = p[(i-1)*32+1].y
            g.box(-39.192,(q+a)/2,4.084,.319,q-a,.164,m.white)
            g.box(-38.095,(q+a)/2,4.112,1.145,.166,.064,m.ochre)
    # Dark distant doors and two notice-board sections in the same recess.
    door(g,m,107.098,1.087)
    door(g,m,94.534,1.04,3.476)
    g.box(-37.135,101.19,1.857,.165,.985,1.854,m.black)
    g.box(-37.227,101.19,1.835,.025,.922,1.795,m.green)
    notice(g,m,97.187,3.48)
    notice(g,m,93.045,1.77)
    st.add('教学廊','方柱内侧与教学廊门',g,
           note='首层廊后黑门、绿门、展板色块、白边梁和并行线管。门扇为闭合外观，未定房间用途与编号。')


def window(g,m,u,curtains):
    # Three paired sashes per light, white uprights under a shallow transom.
    w = 4.106
    # Keep transoms below the existing canopy ties at z=3.420.
    z0,rail,z1 = 2.101,3.099,3.382
    g.box(u,-.05,(z0+z1)/2,w,.121,z1-z0,m.shade)
    pitch = (w-.084)/6
    for i in range(6):
        x = u+(i-2.5)*pitch
        g.box(x,-.112,(z0+rail)/2,pitch-.025,.039,rail-z0-.076,m.pane)
        if i in curtains:
            # Pleated curtains behind the sliding lights, interrupted by
            # the opaque frame. Their position is an appearance estimate.
            for j in range(7):
                g.box(x+(j-3)*pitch*.125,-.138,(z0+rail)/2,pitch*.127,
                      .009+(j%2)*.006,rail-z0-.055,m.weave if j%2 else m.hem)
        if i%2==0:
            g.box(x+pitch*.5,-.117,(rail+z1)/2,pitch*2-.056,.025,z1-rail-.08,m.pane)
    for i in range(7):
        x = u+(i-3)*pitch
        top = z1 if i%2==0 else rail
        g.box(x,-.155,(z0+top)/2,.073 if i%2==0 else .046,.088,top-z0,m.frame)
        if i%2:
            g.box(x+.043,-.177,(z0+rail)/2,.021,.042,rail-z0,m.frame)
            g.box(x-.032,-.202,2.605,.014,.027,.149,m.black)
    for z,h in ((z0+.037,.074),(rail,.089),(z1-.036,.072)):
        g.box(u,-.165,z,w,.089,h,m.frame)
    g.box(u,-.117,z0-.011,w+.104,.264,.061,m.sill)


def corner(st,m):
    g = Shape()
    # Stone base. The original concrete slab starts high above grade. Carry
    # the plinth below the existing stair and terminate at the porch return.
    a,b = -.866,12.892
    g.box((a+b)/2,.126,.989,b-a,.403,2.108,m.seam)
    for i in range(6):
        lo = -.062+.351*i
        k = a
        while k<b-.001:
            end = min(b,k+(.513 if i%2 and k==a else 1.026))
            g.box((k+end)/2,-.092,lo+.174,end-k-.005,.074,.346,m.sill)
            k = end
    g.box((a+b)/2,-.086,2.072,b-a,.203,.067,m.sill)
    g.box((a+b)/2,-.107,2.035,b-a,.135,.015,m.seam)
    for i,u in enumerate((3.485,8.695)):
        window(g,m,u,(0,1,4) if i==0 else (0,1,2,4,5))
        g.box(u-.202,-.033,4.596,4.021,.108,.492,m.plaster)
    # Closing cheek behind the last teaching pier, missing on the old base.
    g.box(-.419,.191,2.918,.873,.306,2.323,'钟楼·橘红错缝砖')
    g.rod((6.371,-.254,.104),(6.371,-.254,4.077),.038,m.stem,14)
    for z in (.467,1.963,3.619,4.006):
        g.rod((6.371,-.254,z-.023),(6.371,-.254,z+.023),.047,m.stem,14)
        g.box(6.371,-.113,z,.044,.257,.034,m.stem)
    st.add('教学廊','转角半层窗与石裙',transform(g,RETURN),
           note='转角低窗、分格、窗裙及外露立管。低窗角点与两侧方柱反推标高，窗台高于上平台，窗扇位置与帘褶为近似。')


def outdoor(m,st,swaps):
    # Keep the upper storeys intact. Only the second tier had
    # its sill behind the return canopy. Its own sill and transom
    # travel with the existing window as one mesh.
    for i in (145,147):
        key = '铝合金窗组.'+str(i)
        ob = clone(key,PREFIX+'转角二层窗'+str(i))
        require(len(ob.data.vertices) in (200,232),'Check return lights')
        ob.matrix_world.translation += RETURN.to_3x3()@Vector((.307,0.,.751))
        ob['HZ2_依据'] = '按檐顶与灰泥窗裙恢复二楼两窗高度，保留原有窗台窗框和分格，未动高层。'
        swaps[key] = ob
    # Each pair of old shields overlapped by 38 cm in height.
    # Move complete units, including their supports, onto clear brick piers.
    g = Shape()
    for i,(x,factor) in enumerate(((5.874,.74),(10.931,.51))):
        for row,z in enumerate((4.372,7.321)):
            key = '空调百叶.%03d'%(10+i*2+row)
            ob = clone(key,PREFIX+'转角百叶%d%d'%(i+1,row+1))
            require(len(ob.data.vertices)==224,'Check return louvre source')
            local = RETURN.inverted()@ob.matrix_world
            inv = local.inverted()
            xs = [local@v.co for v in ob.data.vertices]
            mid = (min(p.x for p in xs)+max(p.x for p in xs))*.5
            bottom = min(p.z for p in xs)
            require(abs(mid-(5.337+5.212*i))<.02,'Check shield station')
            for v,p in zip(ob.data.vertices,xs):
                v.co = inv@Vector((x+factor*(p.x-mid),p.y,p.z+z-bottom))
            ob.data.update()
            ob['HZ2_依据'] = '按檐口和窗间墙分开原先叠在一起的两只百叶。保留罩内实体和支架，宽度与进深估计。'
            swaps[key] = ob
            for dx in (-.446,.446):
                g.box(x+dx*factor,-.083,z+.078,.076,.209,.122,m.aluminium)
    # A pair of screens is visible to the left of the near lights.
    for low,high in ((2.897,3.874),(8.086,9.226)):
        x,w = .46,.772
        g.box(x,-.239,(high+low)/2,w-.074,.49,high-low-.069,m.hem)
        for h in (low+.022,high-.022):
            g.box(x,-.288,h,w,.589,.045,m.aluminium)
        for sign in (-1,1):
            g.box(x+sign*(w-.042)/2,-.292,(high+low)/2,.043,.562,high-low,m.aluminium)
        for j in range(12):
            g.box(x,-.557,low+(high-low)*(j+.5)/12,w-.079,.069,.04,m.aluminium)
    st.add('教学廊','转角百叶与墙托',transform(g,RETURN),
           note='两幅斜向照片可见窗旁凸出的百叶箱体和上下收边。内机规格与用途未核。')


GLASS_ROOF = '现状航拍 · 半透灰顶雨棚'


def roof_point(p):
    # The old eave passed just below head height at the outer half of
    # the new top step. Retain the high wall flashing, ease the rafter
    # pitch over just the return, and carry the scalloped fringe with it.
    from gallery_return import local
    s,t,z = local(p)
    progress = max(0.,min(1.,(s+7.165)/14.30))
    weight = min(1.,max(0.,(4.259-z)/.682))
    return Vector((p[0],p[1],z+.548*progress*weight))


def return_roof():
    roof = clone(GLASS_ROOF,PREFIX+'转角遮棚')
    require(len(roof.data.vertices)==2555,'Return canopy changed')
    to_local = roof.matrix_world.inverted()
    for v in roof.data.vertices:
        p = roof.matrix_world@v.co
        q = roof_point(p)
        if q.z>p.z+.00001:
            v.co = to_local@q
    roof.data.update()
    roof['HZ2_依据'] = '转角棚近石阶一头微抬，檐口与折边共用坡度。依据现有墙根、上层百叶及踏面净空估算。'
    return roof


def trim(st,m):
    # Scalloped return on the two existing gutter edges. Trace each section
    # in the horizontal direction of its eave, with a sloping lip below.
    g = Shape()
    def fringe(a,b,n,corner=False):
        u = Vector(b)-Vector(a)
        v = Vector((-u.y,u.x,0.)).normalized()*.018
        for i in range(n):
            p = Vector(a)+u*(i/n)
            q = Vector(a)+u*((i+1)/n)
            poly = [p,p-Vector((0.,0.,.071)),(p+q)*.5-Vector((0.,0.,.127)),
                    q-Vector((0.,0.,.071)),q]
            if corner:
                poly = [roof_point(vtx) for vtx in poly]
            g.shell([tuple(t) for t in poly],[tuple(t-v) for t in poly],m.zinc)
    fringe((-41.719,114.849,3.558),(-41.719,91.976,3.558),89)
    fringe((-41.71,91.997,3.471),(-51.974,81.805,3.471),56,True)
    st.add('教学廊','檐外折边',g,note='沿现有两边雨棚檐沟补波齿折边，节距估计。')


def install(st,arc):
    m = finishes()
    wall,points = teaching(m)
    swaps = {_WALL:wall,GLASS_ROOF:return_roof()}
    inner(st,m,points)
    corner(st,m)
    outdoor(m,st,swaps)
    trim(st,m)
    on_master(swaps,local_roots=(OUTER,))
    return wall
