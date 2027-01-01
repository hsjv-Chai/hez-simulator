# SPDX-License-Identifier: GPL-3.0-or-later
"""箴华音乐厅临时装配。仅替换 31 的前场，29、32、33 共用的席位与阶梯不变。

V38 取椅背顶边为定位弧。首排 9+12+9、第二三排可辨的一翼 10 席。
中区后续加座的具体排次、横通道和侧墙收口，依影片可见净宽与原后区插配。
"""
from math import asin, atan2, cos, hypot, sin, sqrt

CENTER_Y = 39.590
RADIUS = 24.250
WIDTH = .558
RUN = 10.000
# 0..7 对应新前区排号 1..8。高差保持原模型，仅调整前场各级进深。
FLOORS = (.8843958, 1.0013603, 1.1193374, 1.2383273, 1.3583298, 1.4793450, 1.6013728,
          1.7244134, 1.8484666, 1.9735324, 2.099611)
MID = (12,12,14,14,14,16,16,16)
WING = (9,10,10,10,10,10,10,10)
ORIGINAL = (32,32,32,34,34,34,34,36,36,36)
DESK = (3.272,4.603,9.232)
DESK_FRONT = (1.296,1.289)
RIM = .115
CHAIR = '29 排 {:02} · 椅 {:02}'
WOOD = '29 前沿窄桌 · 折板与落脚'
LOW = '29 踏步 · 走道低位导光条'
LABEL = 'J9·湖廊·箴华前区'
PLANK = LABEL+'七段浅木桌和落脚'
LUMEN = LABEL+'调整后的低位导光条'
UNIT = LABEL+' {:02} 排 {:02} 席'


def radius(i):
    return RADIUS+(.945+(i-1)*.895 if i else 0.)


def run(i):
    return RUN+(.626+(i-1)*.184 if i else 0.)


def counts(i):
    return WING[i]*2+MID[i]


def ordered(i):
    """局部坐标、朝向、分区和排内序号。负 X 为观众左侧。"""
    r = radius(i)
    n = WING[i]
    w = (run(i)-n*WIDTH)
    cx = r-.2990754
    order = 0
    for sector,extent,number in ((-1,-run(i),n),(0,-MID[i]*WIDTH*.5,MID[i]),(1,w,n)):
        for k in range(number):
            a = (extent+(k+.5)*WIDTH)/r
            order += 1
            yield cx*sin(a), CENTER_Y-cx*cos(a), FLOORS[i]+.003, a, sector, order


def desk(x,y,z,side):
    """按原 7/4/4 段木板结构展开弧长。保留脚座高度、厚度和木饰面。"""
    old = 39.862 if side else 39.75794
    rr = RADIUS-DESK_FRONT[int(bool(side))]
    a = atan2(x,57.76148-y)
    if side:
        lo,hi = (asin(v/old) for v in (5.69,9.56))
        start,end = (asin(v/rr) for v in DESK[1:])
        b = side*(start+(side*a-lo)/(hi-lo)*(end-start))
        offset = .150
    else:
        b = a*asin(DESK[0]/rr)/(3.5*.0290005)
        offset = .190
    span = rr+offset+hypot(x,57.76148-y)-old
    return span*sin(b), CENTER_Y-span*cos(b), z


def _anchor(i):
    return 198 if i==0 else 586+(i-1)*1164


def _edge_ordinate(i,x,outer_x,outer_y):
    r = radius(i)+RIM
    f = CENTER_Y-sqrt(r*r-x*x)
    pin = radius(i)*sin(run(i)/radius(i))+.072
    # 靠墙端点沿用原墙脚各级标高与门的落脚，不改变已安装的波浪木带。
    t = min(1.,max(0.,(abs(x)-pin)/(outer_x-pin)))
    return f+(outer_y-CENTER_Y+sqrt(r*r-outer_x*outer_x))*t*t*(3.-2.*t)


def lips(old):
    """每条前鼻 97 点，左右墙脚沿用原值，后两级按未动的后排前脚留空。"""
    lines = []
    for i in range(10):
        ix = _anchor(i)
        line = []
        for j in range(97):
            x,y,_ = old[ix+j]
            if j and j<96:
                if i<8:
                    xe,ye,_ = old[ix+(96 if j>=48 else 0)]
                    y = _edge_ordinate(i,x,abs(xe),ye)
                elif i==9:
                    y -= .482*(1.-((j-48)/48.)**4)
            line.append((x,y))
        lines.append(line)
    for j in range(1,96):
        lines[8][j] = lines[8][j][0], (lines[7][j][1]+lines[9][j][1])*.5
    return lines


def changed(layers):
    """按原带状封闭网格的 388 点顺序修改对应 XY，保留 UV 和板底形状。"""
    for i,line in enumerate(layers):
        ix = _anchor(i)
        nxt = _anchor(i+1)
        for j,(x,y) in enumerate(line):
            for k in (0,194):
                yield ix+j+k,x,y
                yield nxt+193-j+k,x,y
                for d,dy,dt in ((388,.029,.0),(776,.061,.054)):
                    yield nxt+d+j+k,x,y-dy
                    yield nxt+d+193-j+k,x,y-dt


def marker(layers,old):
    """按原导光条的外法向放置，每件选中单段踏鼻，不跨两片折角。"""
    for i,line in enumerate(layers):
        j = min(7,i)
        centerline = (MID[j]*WIDTH*.5+run(j)-WIDTH*WING[j])*.5
        inner = radius(j)*sin(centerline/radius(j))
        if i>=8:
            inner += (i-7)*.17
        for k in range(4):
            side = -1 if k<2 else 1
            target = side*(inner if k%2==0 else abs(line[0][0])-.745)
            p = min(range(96),key=lambda n:abs(.5*(line[n][0]+line[n+1][0])-target))
            (x0,y0),(x1,y1) = line[p:p+2]
            b = atan2(y1-y0,x1-x0)
            x,y = (x0+x1)*.5,(y0+y1)*.5
            a0 = i*160+k*40
            group = old[a0:a0+40]
            u = sum(q[0] for q in group)/40.
            v = sum(q[1] for q in group)/40.
            a = atan2(u,57.76148-v)
            ps = [((X-u)*cos(a)+(Y-v)*sin(a),-(X-u)*sin(a)+(Y-v)*cos(a),Z) for X,Y,Z in group]
            step = .0015-min(t for s,t,z in ps)
            for l,(s,t,z) in enumerate(ps):
                yield a0+l,(x+s*cos(b)-(t+step)*sin(b),y+s*sin(b)+(t+step)*cos(b),z)


def assignments():
    # 按顺序借用原 340 个席位所属的对象链接。摄像机只用新的排内编号。
    slots = iter((i+1,p) for i in range(len(MID)) for p in ordered(i))
    return {CHAIR.format(i+1,j+1):next(slots,(None,None)) for i,n in enumerate(ORIGINAL) for j in range(n)}


def _basis(o):
    # 重开文件时 29 非当前场景，直接读原始变换和父级关联。
    mat = o.matrix_basis.copy()
    if o.parent is not None:
        mat = _basis(o.parent)@o.matrix_parent_inverse@mat
    return mat


def _read(o):
    from auditorium import local
    mat = _basis(o)
    return [local(mat@v.co) for v in o.data.vertices]


def _put(o,points):
    from mathutils import Vector
    from auditorium import loc
    inv = _basis(o).inverted()
    for j,co in points:
        o.data.vertices[j].co = inv@Vector(loc(*co))
    o.data.update()


def _pose(p):
    from mathutils import Matrix
    from auditorium import loc,U
    x,y,z,a,_,_ = p
    return Matrix.Translation(loc(x,y,z))@Matrix.Rotation(a+atan2(U[1],U[0]),4,'Z')


def install():
    """前场替换在 31 内进行。阶梯与三段桌饰沿用既有的场景副本。"""
    import bpy
    import gallery_audience as aud
    from gallery_understair import FLOOR
    from survey_parts import clone,on_master,require
    from kit import scene
    sc = scene('31')
    src = scene('29')
    floor = sc.objects[FLOOR]
    desks = [sc.objects[aud.TAG+q] for q in (aud.SIDES[0],aud.CENTER,aud.SIDES[1])]
    for o in [floor]+desks:
        require(list(o.users_scene)==[sc] and o.data.users==1,o.name+' must be local')
    require(len(floor.data.vertices)==23866 and len(sc.objects[WOOD].data.vertices)==616 and
            len(sc.objects[LOW].data.vertices)==3200,'V38 seat grid changed')
    require(len(sc.objects[CHAIR.format(1,1)].data.vertices)==1868,'V38 seat dimensions')
    chair_data = _seat_mesh(sc.objects[CHAIR.format(1,1)])
    changes = {}
    for key,(i,p) in assignments().items():
        old = sc.objects[key]
        require(old==src.objects[key] and not old.constraints and not old.animation_data,key)
        inst = None
        if p is not None:
            inst = old.copy()
            inst.data = chair_data
            inst.parent = None
            inst.name = UNIT.format(i,p[-1])
            inst.matrix_world = _pose(p)
            inst['HZ2_基准'] = key
            inst['HZ2_定位'] = 'V38 首排实数' if i==1 else 'V38 扇区试配，排次与席数待核'
        changes[key] = inst
    monitor = changes[MONITOR_SRC] = clone(MONITOR_SRC,MONITOR)
    plank = changes[WOOD] = clone(WOOD,PLANK)
    lights = changes[LOW] = clone(LOW,LUMEN)
    on_master(changes,source_scene='29')
    _put(monitor,((j,speaker(*p)) for j,p in enumerate(_read(monitor))))
    monitor['HZ2_依据'] = 'V38 三视角右返听外轮廓联合拟合。尺寸估测，支脚贴合现有舞台。'
    flat = _read(floor)
    layers = lips(flat)
    _put(floor,((j,(x,y,flat[j][2])) for j,x,y in changed(layers)))
    _put(lights,marker(layers,_read(lights)))
    for ob,side in zip(desks+[plank],(-1,0,1,0)):
        _put(ob,((j,desk(*p,side)) for j,p in enumerate(_read(ob))))
        ob['HZ2_桌弧'] = 'V38 首排定位，按 7/4/4 分段适配旧桌截面。'
    floor['HZ2_座区'] = '只调 31 前区，保留原梯席高程、侧墙端点、末排退入和后十排座位。'
    bpy.context.view_layer.update()


def _close(a,b,eps=.000065):
    return all(abs(x-y)<eps for x,y in zip(a,b))


def verify():
    """读取场景内对象。核对 29/32/33 未移植、各级仅动规定的 XY、后区原位未动。"""
    import gallery_audience as aud
    from kit import scene
    from survey_parts import require
    sc = scene('31')
    src = scene('29')
    n = 0
    for name,(i,p) in assignments().items():
        old = src.objects[name]
        require(name not in sc.objects and all(scene(no).objects[name]==old for no in ('32','33')),name)
        if p is None:
            continue
        ob = sc.objects[UNIT.format(i,p[-1])]
        M = _pose(p)
        require(ob.data!=old.data and ob.data.name==CAP and len(ob.data.vertices)==1264 and
                list(ob.users_scene)==[sc] and not ob.hide_render and
                all(_close(a,b) for a,b in zip(_basis(ob),M)),ob.name)
        n += 1
    chair = sc.objects[UNIT.format(1,1)].data
    pin = [v.co for v in chair.vertices if v.co.z>1.005 and abs(v.co.x)<.015]
    require(len(pin)==100 and .024<max(p.x for p in pin)-min(p.x for p in pin)<.026 and
            abs(sum(p.z for p in pin)/100-1.0248)<.001,'V38 chair button')
    require(all(len(src.objects[CHAIR.format(i,1)].data.vertices)==1868 for i in range(1,21)),
            'Original chair mesh')
    remaining = [o for o in sc.objects if o.name.startswith('29 排 ')]
    require(chair.users==n and n==272 and len(remaining)==400 and
            all(src.objects[o.name]==o and int(o.name[5:7])>10 for o in remaining),'Rear seat change')
    for original,name in ((WOOD,PLANK),(LOW,LUMEN)):
        ob = sc.objects[name]
        require(ob.data!=src.objects[original].data and list(ob.users_scene)==[sc] and
                original not in sc.objects and all(scene(no).objects[original]==src.objects[original]
                for no in ('32','33')),name)
    layers,count = check_floor()
    original = _read(src.objects[LOW])
    adjusted = _read(sc.objects[LUMEN])
    expected = dict(marker(layers,original))
    require(len(adjusted)==3200 and all(_close(p,expected.get(j,original[j])) for j,p in enumerate(adjusted)),LUMEN)
    base = _read(src.objects[WOOD])
    current = _read(sc.objects[PLANK])
    require(len(base)==len(current)==616 and all(_close(desk(*a,0),b) for a,b in zip(base,current)),PLANK)
    for side,name in zip((-1,0,1),(aud.SIDES[0],aud.CENTER,aud.SIDES[1])):
        points = _read(sc.objects[aud.TAG+name])
        check_desk(side,name,points)
    return dict(front_trial=n,back_untouched=len(remaining),transition=2,recess=count,monitor_probes=check_monitor(),
                tread_depths=[round(layers[i-1][48][1]-layers[i][48][1],4) for i in range(1,10)],
                chairs_first=[9,12,9],low_lights=40,panels=[4,7,4])


CAP = LABEL+'连续枫木椅背和圆标'


def _seat_mesh(seed):
    """V38 6.66、8.71 秒，圆标直径占枫木背宽约 1/20，保留旧座面与五金。"""
    import bmesh
    from math import pi
    from mathutils import Vector
    from survey_parts import require
    mesh = seed.data.copy()
    mesh.name = CAP
    require(len(mesh.vertices)==1868 and len(mesh.materials)==13 and
            all(q in mesh.materials[i].name for i,q in ((3,'铁灰'),(9,'面枫z'),(10,'面枫x'),(12,'哑金'))),
            'V38 seat material layout')
    coords = [v.co.copy() for v in mesh.vertices]
    # 原靠背本体 760..807，横向十四孔及收边 808..1511，原上缘向上延伸 45mm。
    N = (coords[807]-coords[783]).normalized()
    up = Vector((0.,-N.z,N.y))
    origin = (coords[801]+coords[802])*.5+up*.045
    require(abs(origin.z-1.04913)<.00005 and N.y>.99 and N.z>.12,'V38 seat tilt')
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        bm.verts.ensure_lookup_table()
        remove = {bm.verts[i] for i in range(760,1512)}
        require(all(e.other_vert(v) in remove for v in remove for e in v.link_edges),'V38 open shell')
        bmesh.ops.delete(bm,geom=list(remove),context='VERTS')
        def face(points,mat,smooth=False):
            f = bm.faces.new(points)
            f.material_index = mat
            f.smooth = smooth
        cap = []
        for start in (760,784):
            outline = [bm.verts.new(coords[start+k]+up*(.045 if k>=12 else 0.)) for k in range(24)]
            cap.append(outline)
        A,B = cap
        face(list(reversed(A)),9)
        face(B,9)
        for j in range(24):
            j1 = (j+1)%24
            face((A[j],A[j1],B[j1],B[j]),10 if j>=12 else 9,j not in (5,11,17,23))
        # 圆标中心为暗色，圆边接收高光。片中读不到号码，只保留轮廓。
        center = origin-up*.0247
        rings = []
        for depth,r in ((.00005,.0123),(.0010,.0126),(.00209,.0117),(.00209,.0102),(.00157,.0095)):
            row = []
            for i in range(20):
                a = 2*pi*i/20
                row.append(bm.verts.new(center+N*depth+Vector((r*cos(a),0.,0.))-up*(r*sin(a))))
            rings.append(row)
        face(list(reversed(rings[0])),12)
        face(rings[-1],3)
        for n,(A,B) in enumerate(zip(rings,rings[1:])):
            for j in range(20):
                k = (j+1)%20
                face((A[j],A[k],B[k],B[j]),12,n!=2)
        bm.normal_update()
        bm.to_mesh(mesh)
    finally:
        bm.free()
    mesh.update()
    return mesh



MONITOR_SRC = 'J5·台口·右侧斜面返听'
MONITOR = LABEL+'右侧斜面返听'
MONITOR_FIT = (5.4511,19.7575,.4496,.3899,.3889,.3232)


def speaker(x,y,z):
    from stage_details import FLOOR
    cx,cy,w,d,h,a = MONITOR_FIT
    u = (x-6.84)*w/.688
    v = (y-19.978)*d/.537
    return cx+u*cos(a)-v*sin(a),cy+u*sin(a)+v*cos(a),FLOOR+(z-FLOOR)*h/.435


def check_monitor():
    from kit import scene
    from stage_details import FLOOR,FRAME,DRAPE
    from gallery_audience import PLATFORM
    from survey_parts import require
    from mathutils.bvhtree import BVHTree
    sc = scene('31')
    old = scene('29').objects[MONITOR_SRC]
    ob = sc.objects[MONITOR]
    require(list(ob.users_scene)==[sc] and ob.data!=old.data and MONITOR_SRC not in sc.objects
            and scene('33').objects[MONITOR_SRC]==old and MONITOR not in scene('32').objects,'Right monitor scene split')
    base,current = _read(old),_read(ob)
    require(len(base)==len(current)==316 and all(_close(speaker(*p),q) for p,q in zip(base,current)),
            'V38 monitor profile')
    def mesh(o):
        return BVHTree.FromPolygons(_read(o),[tuple(f.vertices) for f in o.data.polygons])
    test = mesh(ob)
    for name in (FRAME,DRAPE,'J5·台口·弯折侧墙及两块弧屏','J5·台口·左侧斜面返听',
                 'J5·台口·木讲台','J5·台口·侧台钢琴','J5·台口·侧台琴凳'):
        require(not test.overlap(mesh(sc.objects[name])),'Monitor overlap '+name)
    deck = mesh(sc.objects[PLATFORM])
    feet = [(x,y,z) for x,y,z in current if z<FLOOR+.014]
    require(len(feet)==20 and abs(min(z for x,y,z in feet)-FLOOR)<.0001,'V38 monitor feet')
    for x,y,z in feet:
        hit = deck.ray_cast((x,y,z+.050),(0.,0.,-1.),.092)[0]
        require(hit is not None and abs(hit.z-FLOOR)<.003,'V38 offstage monitor')
    return len(feet)



def check_floor():
    from kit import scene
    from gallery_understair import FLOOR,SEAT
    from survey_parts import require
    sc = scene('31')
    src = scene('29')
    require(list(sc.objects[FLOOR].users_scene)==[sc] and
            sc.objects[FLOOR].data!=src.objects[SEAT].data,'Seat grid scene split')
    baseline = _read(src.objects[SEAT])
    main = _read(sc.objects[FLOOR])
    layers = lips(baseline)
    expected = {j:(x,y,baseline[j][2]) for j,x,y in changed(layers)}
    count = 0
    for j,(a,b) in enumerate(zip(main,baseline)):
        if 22702<=j<23090 and not _close(a,b):
            require(b[2]<1.2 and a[2]<3.001,'Rear plinth')
            count += 1
            continue
        require(_close(a,expected.get(j,b)),'V38 floor profile '+str(j))
    require(len(main)==len(baseline)==23866 and count==sc.objects[FLOOR]['檐下退让']==24,FLOOR)
    return layers,count


def check_desk(side,name,points):
    from survey_parts import require
    import gallery_audience as aud
    require(abs(min(z for x,y,z in points)-FLOORS[0])<.001,name)
    if side:
        xs = [side*x*(RADIUS-DESK_FRONT[1])/hypot(x,CENTER_Y-y)
              for x,y,z in points if abs(z-aud.HEIGHT)<.0002]
        radius0 = RADIUS-DESK_FRONT[1]+.150
        require(len(xs)==4*9*2 and abs(min(xs)-DESK[1])<.003 and abs(max(xs)-DESK[2])<.003 and
                all(abs(hypot(x,CENTER_Y-y)-radius0)<.151 for x,y,z in points),name)
    else:
        require(len(points)==7*2*9*4 and abs(max(x for x,y,z in points)-DESK[0])<.010 and
                all(-.001<hypot(x,CENTER_Y-y)-(RADIUS-DESK_FRONT[0])<.010 for x,y,z in points),name)
