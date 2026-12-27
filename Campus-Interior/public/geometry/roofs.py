# SPDX-License-Identifier: GPL-3.0-or-later
"""达夫图书馆的四坡环檐。只修改当前内存场景，入口为 apply()。"""
import math
from collections import defaultdict
import bpy
from mathutils import Vector

_PLATFORM = '上层平台 · 南西相接灰瓦檐'
_SERVICES = '北、东两边的敞开梁架与设备'
_ROOFS = (
    'J3·达夫·四面灰瓦檐',
    'J3·达夫·板瓦与垂脊',
    'J3·达夫·内廊梁柱',
    'J3·达夫·檐底托梁',
)
_TILE, _RIDGE = '挂瓦·青灰', '深灰·瓦脊'
_COLUMN, _STONE, _CAP, _METAL = '石灰岩·浅米', '主席台·洞石', '预制混凝土·压顶', '铝合金'
# v1.2.0 米制。顺序为西南、东南、东北、西北。
_OUTER = ((-15.52,155.16),(6.79,155.16),(6.79,170.00),(-15.52,170.00))
_INNER = ((-12.96,157.74),(4.54,157.74),(4.54,167.91),(-12.96,167.91))
_LOW, _HIGH = 16.196, 17.732
_RIB_STEP = .164


def _filter(source, max_z):
    """只保留最高点不超过给定标高的完整连通块，沿用原有顶点、材质、UV。"""
    m = source.data
    parent = list(range(len(m.vertices)))
    def find(i):
        while i != parent[i]:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for edge in m.edges:
        i,j = edge.vertices
        parent[find(j)] = find(i)
    heights = defaultdict(lambda:-math.inf)
    world = source.matrix_world
    for v in m.vertices:
        i = find(v.index)
        heights[i] = max(heights[i], (world @ v.co).z)
    keep = [v.index for v in m.vertices if heights[find(v.index)] <= max_z]
    remap = {i:j for j,i in enumerate(keep)}
    faces = [p for p in m.polygons if p.vertices[0] in remap]
    if not faces or len(faces) == len(m.polygons):
        raise ValueError('屋顶连通块无法分离，请核对输入版本')
    new = bpy.data.meshes.new('J3·保留构件·' + source.name)
    new.from_pydata([tuple(m.vertices[i].co) for i in keep], [],
                    [[remap[i] for i in p.vertices] for p in faces])
    for mat in m.materials:
        new.materials.append(mat)
    for p, q in zip(faces, new.polygons):
        q.material_index = p.material_index
        q.use_smooth = p.use_smooth
    for layer in m.uv_layers:
        dst = new.uv_layers.new(name=layer.name, do_init=False)
        for p, q in zip(faces, new.polygons):
            for i,j in zip(p.loop_indices,q.loop_indices):
                dst.data[j].uv = layer.data[i].uv
    new.update()
    if new.validate(verbose=False, clean_customdata=False):
        raise ValueError('保留的旧构件几何有误')
    return new


class _Mesh:
    """盒、瓦楞和连续环檐使用同一米制坐标。"""
    def __init__(self):
        self.verts = []
        self.faces = []
        self.style = []

    def vertex(self, p):
        self.verts.append(Vector(p))
        return len(self.verts) - 1

    def face(self, inds, mat, smooth=False):
        self.faces.append(tuple(inds))
        self.style.append((mat,smooth))

    def box(self, lo, hi, mat):
        x,y,z = lo
        X,Y,Z = hi
        if not (x<X and y<Y and z<Z):
            raise ValueError('梁柱几何尺寸无效')
        p = [self.vertex((a,b,c)) for c in (z,Z) for a,b in ((x,y),(X,y),(X,Y),(x,Y))]
        self.face([p[3],p[2],p[1],p[0]],mat)
        self.face(p[4:],mat)
        for j in range(4):
            k = (j+1)%4
            self.face((p[j],p[k],p[k+4],p[j+4]),mat)

    def beam(self, a, b, width, z, Z, mat):
        x,y = a[:2]
        X,Y = b[:2]
        h = width/2
        if abs(x-X) < 1e-6:
            self.box((x-h,min(y,Y),z),(x+h,max(y,Y),Z),mat)
        elif abs(y-Y) < 1e-6:
            self.box((min(x,X),y-h,z),(max(x,X),y+h,Z),mat)
        else:
            raise ValueError('只接受正交梁')

    def tube(self, p, q, r, mat, sides):
        p,q = Vector(p),Vector(q)
        w = (q-p).normalized()
        u = w.cross(Vector((0,0,1))).normalized()
        v = w.cross(u)
        if u.length < .99:
            raise ValueError('瓦脊方向错误')
        rings = []
        for centre in (p,q):
            circle = []
            for j in range(sides):
                t = math.tau*j/sides
                circle.append(self.vertex(centre+(u*math.cos(t)+v*math.sin(t))*r))
            rings.append(circle)
        a,b = rings
        self.face(reversed(a),mat)
        self.face(b,mat)
        for j in range(sides):
            k = (j+1)%sides
            self.face((a[j],a[k],b[k],b[j]),mat,True)

    def bake(self, name, ref, materials):
        inv = ref.matrix_world.inverted()
        data = bpy.data.meshes.new(name)
        data.from_pydata([tuple(inv @ p) for p in self.verts],[],self.faces)
        slots = {}
        for p,(m,smooth) in zip(data.polygons,self.style):
            if m not in slots:
                slots[m] = len(slots)
                data.materials.append(materials[m])
            p.material_index = slots[m]
            p.use_smooth = smooth
        data.update()
        # 保持原工程的公制投影层。坡面用顺坡投影，竖面采用立面投影。
        uv = data.uv_layers.new(name='公制投影',do_init=False)
        for p in data.polygons:
            n = p.normal
            if abs(n.z)>.65:
                axis = Vector((1,0,0)) if abs(n.y)>abs(n.x) else Vector((0,1,0))
            else:
                axis = Vector((0,0,1)).cross(n).normalized()
            up = n.cross(axis).normalized()
            axis = up.cross(n).normalized()
            for j in p.loop_indices:
                xyz = data.vertices[data.loops[j].vertex_index].co
                uv.data[j].uv = (axis.dot(xyz),up.dot(xyz))
        if data.validate(verbose=False, clean_customdata=False) or any(p.area < 1.e-8 for p in data.polygons):
            raise ValueError('新屋檐出现坏面')
        return data


def _ring(shell):
    # 四个坡面共用斜角边，内孔完整贯通，避免叠片。
    outer,inside,below,under = [
        [shell.vertex((x,y,z)) for x,y in ring]
        for ring,z in ((_OUTER,_LOW),(_INNER,_HIGH),(_OUTER,_LOW-.118),(_INNER,_HIGH-.118))]
    for i in range(4):
        j = (i+1)%4
        shell.face((outer[i],outer[j],inside[j],inside[i]),_TILE)
        shell.face((below[i],under[i],under[j],below[j]),_STONE)
        shell.face((below[i],below[j],outer[j],outer[i]),_STONE)
        shell.face((inside[i],inside[j],under[j],under[i]),_COLUMN)


def _cornice():
    shell,ribs,inner,outer = (_Mesh() for _ in range(4))
    _ring(shell)
    nrows = []
    for i in range(4):
        j = (i+1)%4
        p,q = Vector((*_OUTER[i],_LOW)),Vector((*_OUTER[j],_LOW))
        a,b = Vector((*_INNER[i],_HIGH)),Vector((*_INNER[j],_HIGH))
        span = (q-p).length
        e = (q-p).normalized()
        inset = Vector((-e.y,e.x,0))
        rise = (a-p).dot(inset)
        start = (a-p).dot(e)
        end = (q-b).dot(e)
        # 每一楞沿落水方向止于对应斜脊，不在转角处重叠铺满。
        count = round(span/_RIB_STEP)
        nrows.append(count)
        for k in range(count):
            x = (k+.5)*span/count
            t = min(1.,x/start,(span-x)/end)
            low = p+e*x
            high = low+(inset*rise+Vector((0,0,_HIGH-_LOW)))*t
            ribs.tube(low,high,.022,_RIDGE,8)
        ribs.tube(p,a,.068,_RIDGE,12)
        ribs.tube(a,b,.072,_RIDGE,12)
        ribs.tube(p,q,.043,_RIDGE,10)
        # 内圈梁柱。对角共用一根柱，内侧上半部设薄挡板。
        line0,line1 = a-inset*.035,b-inset*.035
        inner.beam(line0,line1,.236,17.394,17.636,_COLUMN)
        inner.beam(line0,line1,.112,16.472,17.410,_STONE)
        inner.beam(line0,line1,.158,16.382,16.476,_METAL)
        n = (8,5,8,5)[i]
        for k in range(n):
            base = a.lerp(b,k/n)
            x,y = base.x,base.y
            inner.box((x-.114,y-.114,15.069),(x+.114,y+.114,17.410),_COLUMN)
            inner.box((x-.139,y-.139,15.076),(x+.139,y+.139,15.184),_CAP)
        # 南、西两面保留老支承及设备，只在北、东两边补外沿矮柱。
        offset = (.333,.334,.328,.332)[i]
        s,t = p+inset*offset,q+inset*offset
        cap_top = _LOW-.118+offset*(_HIGH-_LOW)/rise+.006
        outer.beam(s,t,.150,16.032,cap_top,_STONE)
        if i in (1,2):
            n = 7 if i==1 else 11
            for k in range(n+(1 if i==2 else 0)):
                foot = (s+e*.32).lerp(t-e*.32,k/n)
                x,y = foot.x,foot.y
                outer.box((x-.081,y-.081,15.074),(x+.081,y+.081,16.055),_COLUMN)
    return [shell,ribs,inner,outer],nrows


def apply():
    """对活动 01 场景的达夫平台改面，操作可重复调用。"""
    if all(bpy.data.objects.get(name) for name in _ROOFS):
        return {'status':'already_applied','library':list(_ROOFS)}
    if any(bpy.data.objects.get(name) for name in _ROOFS):
        raise RuntimeError('已有不完整的图书馆修订')
    scene = bpy.context.scene
    platform = scene.objects.get(_PLATFORM)
    services = scene.objects.get(_SERVICES)
    if any(o is None or o.type!='MESH' for o in (platform,services)):
        raise ValueError('请先选择含达夫图书馆的原版室外场景')
    bpy.context.view_layer.update()
    if (platform.matrix_world.translation-Vector((-4.234598,162.674271,13.689088))).length>.04:
        raise ValueError('平台世界位置与原始 01 场景不同')
    mats = {m.name:m for o in (platform,services) for m in o.data.materials if m}
    for name in (_TILE,_RIDGE,_COLUMN,_STONE,_CAP,_METAL):
        if name not in mats:
            raise ValueError('缺少材料 '+name)
    base = _filter(platform,15.7)
    low = _filter(services,16.15)
    bodies,counts = _cornice()
    meshes = [body.bake(name,platform,mats) for body,name in zip(bodies,_ROOFS)]
    # 先完成所有几何检验，再更换两个原件的数据。保留父级、材质及集合。
    previous = [platform.data,services.data]
    new = []
    try:
        platform.data,services.data = base,low
        for name,mesh in zip(_ROOFS,meshes):
            obj = bpy.data.objects.new(name,mesh)
            new.append(obj)
            for c in platform.users_collection:
                c.objects.link(obj)
            obj.parent = platform.parent
            obj.matrix_parent_inverse = platform.matrix_parent_inverse.copy()
            obj.matrix_basis = platform.matrix_basis.copy()
            obj['依据'] = '130、138 航拍可见四面向内抬升的灰瓦檐，中间露天。'
            obj['推定'] = '遮挡处的柱距、收边和构件厚度沿用现有模数。'
        bpy.context.view_layer.update()
        if any((obj.matrix_world.translation-platform.matrix_world.translation).length>.001 for obj in new):
            raise RuntimeError('新屋檐父级与平台不一致')
    except Exception:
        platform.data,services.data = previous
        for obj in new:
            bpy.data.objects.remove(obj,do_unlink=True)
        raise
    return dict(status='ok',library=list(_ROOFS),new_objects=len(new),new_faces=sum(len(m.polygons) for m in meshes),
                retained_faces=[len(m.polygons) for m in (base,low)],removed_faces=[len(m.polygons)-len(n.polygons) for m,n in zip(previous,(base,low))],
                eave_xy=_OUTER,ridge_xy=_INNER,eave_z_m=_LOW,ridge_z_m=_HIGH,rib_rows=counts,inner_bays=[8,5,8,5],
                collections=sorted(c.name for c in platform.users_collection),
                scenes=sorted(s.name[:2] for s in new[0].users_scene))
