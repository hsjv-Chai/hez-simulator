# SPDX-License-Identifier: GPL-3.0-or-later
"""01 现况游泳馆。仅调整室外拱顶、南四跨和西端入口，保留独立 34 旧景。"""
import math
import bpy
from mathutils import Vector

_ROOT = '◎ 游泳馆'
_WALL = '泳馆主体 · 砖墙与檐口'
_ROOF = '浅拱金属屋面与连续排水沟'
_SKY = '八道弧形天窗'
_ARCHIVE = 'J0 · 存档 | 外观校正前'
_NAMES = ('J3·泳馆·外墙和东南低翼','J3·泳馆·四跨深窗与砖带',
          'J3·泳馆·西侧玻璃入口','J3·泳馆·东南侧向凹口',
          'J3·泳馆·拱下玻璃带','J3·泳馆·浅拱金属屋面与檐沟',
          'J3·泳馆·八道弧形天窗')
_BRICK, _WARM = '面砖·浅红', '面砖·暖陶'
_STONE, _SILL, _FLASH = '石灰岩·浅米', '踏步·花岗岩', '压顶·银灰'
_FRAME, _SILVER, _SASH = '窗框·石墨灰', '阳极氧化铝', '窗框·暗部'
_GLASS, _PANE, _SHADE = '幕墙·蓝灰', '推窗·水蓝', '玻璃·暗面'
_DARK, _ALU, _STEEL = '深色烤漆', '铝合金', '不锈钢'
_FLAT = '屋面防水卷材'
# v1.2.0 米制，东南低翼北端止于原教师公寓南墙。
_W, _E, _S, _N = 57.68, 89.966, 180.135, 240.104
_PIER = (66.80,71.60,76.40,81.20,86.00)
_SOUTH, _NORTH = 180.90, 240.18
_LEFT, _RIGHT, _SPRING, _PEAK = 58.16, 89.81, 11.63, 13.46
_CENTRES = (184.79,190.45,197.08,204.42,211.70,218.80,226.11,233.39)
_LOW, _CAP = 10.56,10.69
_JOINT, _TIP = 188.95,94.17

class _Mesh:
    """各构件采用 01 的米制世界坐标。"""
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
            raise ValueError('泳馆构件尺寸无效')
        p = [self.vertex((a,b,c)) for c in (z,Z) for a,b in ((x,y),(X,y),(X,Y),(x,Y))]
        self.face([p[3],p[2],p[1],p[0]],mat)
        self.face(p[4:],mat)
        for j in range(4):
            k = (j+1)%4
            self.face((p[j],p[k],p[k+4],p[j+4]),mat)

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
        # 保持原工程的公制投影层。各面沿主轴投影。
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
            raise ValueError('泳馆新增构件存在坏面')
        return data


def _reuse(wall, out):
    """北墙及西侧保留区的柱带、收边和管线按完整连通件复制。"""
    mesh = wall.data
    parent = list(range(len(mesh.vertices)))
    def find(i):
        while i != parent[i]:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for edge in mesh.edges:
        i,j = edge.vertices
        parent[find(i)] = find(j)
    groups = {}
    for v in mesh.vertices:
        groups.setdefault(find(v.index),[]).append(v.index)
    world = [wall.matrix_world@v.co for v in mesh.vertices]
    keep = {}
    for group in groups.values():
        pts = [world[i] for i in group]
        if min(p.y for p in pts)<195.50:
            continue
        shift = _W-56.587944 if max(p.x for p in pts)<57.80 else 0.
        for i,p in zip(group,pts):
            keep[i] = out.vertex((p.x+shift,p.y,min(p.z,10.54+(p.z-10.54)*.16)))
    for p in mesh.polygons:
        if p.vertices[0] in keep:
            mat = mesh.materials[p.material_index].name
            out.face([keep[j] for j in p.vertices],mat,p.use_smooth)
    # 只封保留的雨管端口，原版没有端盖。相邻折管各自独立。
    edges = {(a,b) for face,(mat,_) in zip(out.faces,out.style) if mat=='雨水管'
             for a,b in zip(face,face[1:]+face[:1])}
    rim = {b:a for a,b in edges if (b,a) not in edges}
    while rim:
        start = next(iter(rim))
        face = [start]
        while True:
            j = rim.pop(face[-1])
            if j==start:
                break
            face.append(j)
        if len(face)!=9:
            raise ValueError('雨管端部与预期断面不同')
        out.face(face,'雨水管')


def _shell(wall):
    m = _Mesh()
    _reuse(wall,m)
    # 原北墙、东端和西北窗区未动布局。西墙南段为入口做真实退进。
    m.box((_W+0.27,_S+1.49,.063),(_E,_N,_LOW),_BRICK)
    m.box((_W,_S+1.49,.063),(_W+.27,191.01,_LOW),_BRICK)
    m.box((_W,195.26,.063),(_W+.27,_N,_LOW),_BRICK)
    m.box((_W,191.01,8.49),(_W+.27,195.26,_LOW),_BRICK)
    m.box((_W,_S,.063),(67.07,_S+1.49,_LOW),_BRICK)
    m.box((85.73,_S,.063),(92.12,_S+1.49,_LOW),_BRICK)
    m.box((67.07,_S,8.46),(85.73,_S+1.49,_LOW),_BRICK)
    for x in _PIER[1:-1]:
        m.box((x-.295,_S,.063),(x+.295,_S+1.49,8.46),_BRICK)
    # 南侧深窗下的凹口底面和深灰基座，入口处断开。
    m.box((_W-.036,_S-.033,.062),(92.155,_S+1.523,.94),_DARK)
    m.box((_W-.073,_S-.090,.94),(92.19,_S+1.532,1.026),_FLASH)
    for a,b in ((_S+1.523,191.01),(195.26,_N)):
        m.box((_W-.037,a,.062),(_W+.12,b,.94),_DARK)
        m.box((_W-.075,a,.94),(_W+.116,b,1.026),_FLASH)
    m.box((_W-.034,_N-.15,.061),(_E+.022,_N+.098,.88),'砂岩·米色')
    # 公寓南墙前短翼。下部保留侧向洞口，平屋面到公寓即止。
    m.box((_E,_S+1.49,8.46),(_TIP,_JOINT,10.01),_BRICK)
    m.box((92.12,_S,8.46),(_TIP,_S+1.49,10.01),_BRICK)
    m.box((93.51,_S,.063),(_TIP,_S+1.49,8.46),_BRICK)
    m.box((_E,_JOINT-.415,.063),(_TIP,_JOINT,8.46),_BRICK)
    m.box((93.475,_S-.045,.06),(_TIP+.03,_S+1.52,1.03),_DARK)
    m.box((_E,_S+1.49,.063),(_TIP,_JOINT,.91),_DARK)
    m.box((92.12,_S,.063),(93.51,_S+1.49,.91),_DARK)
    m.box((_E,_S+1.48,.91),(_TIP+.02,_JOINT,1.02),_SILL)
    m.box((92.12,_S,.91),(93.51,_S+1.48,1.02),_SILL)
    # 平屋面排水面低于女儿墙。
    m.box((_E,_S+.145,10.008),(_TIP-.16,_JOINT,10.054),_FLAT)
    m.box((_E,_S,10.01),(_TIP,_S+.145,_LOW),_BRICK)
    m.box((_TIP-.16,_S+.145,10.01),(_TIP,_JOINT,_LOW),_BRICK)
    m.box((_TIP-.19,_S+.145,10.10),(_TIP-.157,_JOINT,10.55),_STONE)
    m.box((_W-.05,_S-.064,_LOW),(_TIP+.052,_S+.19,_CAP),_STONE)
    m.box((_TIP-.20,_S+.19,_LOW),(_TIP+.052,_JOINT,_CAP),_STONE)
    m.box((_W-.045,_S+.19,_LOW),(_W+.55,_N+.04,_CAP),_STONE)
    m.box((_W+.55,_N-.13,_LOW),(_E+.025,_N+.04,_CAP),_STONE)
    m.box((_W+.55,_S+.19,_LOW),(_E,_N-.13,10.603),_FLAT)
    return m


def _skin(m,side,x,X,y,Y,z,Z,mat):
    if side=='s':
        m.box((x,y,z),(X,Y,Z),mat)
    elif side=='w':
        m.box((y,x,z),(Y,X,Z),mat)
    elif side=='e':
        m.box((-Y,x,z),(-y,X,Z),mat)
    else:
        raise ValueError(side)


def _glaze(m,side,x,X,y,z,Z,n,rows=(),sash=_SILVER,glass=_PANE,step=.055):
    """y 为当地墙面，向外为负。每扇设独立片、竖梃和压条。"""
    for i in range(n+1):
        u = x+(X-x)*i/n
        t = step*.5 if i not in (0,n) else step*.78
        _skin(m,side,u-t,u+t,y-.14,y+.028,z-.028,Z+.028,sash)
    for v in (z,*rows,Z):
        _skin(m,side,x,X,y-.151,y-.049,v-.034,v+.034,sash)
    for i in range(n):
        a = x+(X-x)*i/n
        b = x+(X-x)*(i+1)/n
        _skin(m,side,a+.018,b-.018,y-.075,y-.016,z+.016,Z-.016,glass)
    _skin(m,side,x-.043,X+.043,y-.165,y+.012,z-.085,z-.033,_FLASH)


def _front():
    m = _Mesh()
    # 四个内凹窗洞，低窗上有横向格栅，层间为蓝灰板。
    for left,right in zip(_PIER,_PIER[1:]):
        a,b = left+.301,right-.301
        y = _S+1.49
        _glaze(m,'s',a,b,y,1.139,5.277,5,(2.69,4.56,4.97),_SILVER,_SHADE)
        _glaze(m,'s',a,b,y,6.129,8.136,4,(),_FRAME,_PANE)
        m.box((a,y-.47,5.298),(b,y+.013,6.111),_FRAME)
        m.box((a,y-.501,5.331),(b,y-.467,6.062),_GLASS)
        for k in range(1,4):
            x = a+(b-a)*k/4
            m.box((x-.015,y-.517,5.356),(x+.015,y-.489,6.059),_FRAME)
        for z in (5.307,6.078):
            m.box((a,y-.56,z-.04),(b,y-.44,z+.04),_FRAME)
        m.box((a-.015,_S+.27,8.293),(b+.011,y+.017,8.46),_STONE)
        for k in range(3):
            z = 4.619+.172*k
            m.box((a,y-.222,z),(b,y-.186,z+.026),_SASH)
        for k in range(6):
            x = a+(b-a)*k/5
            m.box((x-.015,y-.208,4.566),(x+.015,y-.137,5.255),_SASH)
    # 有色砖带和高低窗依 01388、01444、01445 分格。
    for i in range(3):
        z = 3.88+1.804*i
        _glaze(m,'s',63.92,66.945,_S,z,z+.919,4,(),_SILVER,_SHADE,.045)
        m.box((63.84,_S-.196,z-.088),(67.027,_S+.012,z-.017),_STONE)
    _glaze(m,'s',86.26,91.94,_S,6.70,8.442,8,(),_SILVER,_PANE,.045)
    m.box((86.117,_S-.30,6.538),(92.092,_S+.013,6.644),_STONE)
    for i in range(3):
        x = 87.92+1.6*i
        m.box((x-.159,_S-.031,4.777),(x+.159,_S,5.004),_FLASH)
        m.box((x-.139,_S-.075,4.785),(x+.139,_S-.029,4.997),'白色氟碳漆')
    m.box((_W,_S-.009,4.556),(63.896,_S+.019,4.764),_WARM)
    m.box((_W,_S-.009,8.495),(_TIP,_S+.018,8.705),_WARM)
    for x in _PIER[1:-1]:
        m.box((x-.026,_S-.035,1.026),(x+.026,_S+.04,8.457),_STONE)
    # A historical panorama shows a number plate. More recent oblique views
    # at this corner show plain brick. Do not carry the plaque into scene 31.
    return m


def _west():
    m = _Mesh()
    _glaze(m,'w',186.48,190.995,_W,6.661,8.442,6,(),_SILVER,_PANE,.056)
    m.box((_W-.178,186.443,6.538),(_W+.006,191.055,6.648),_STONE)
    m.box((_W-.011,_S,4.556),(_W+.019,188.05,4.764),_WARM)
    for y in (188.43,189.90):
        m.box((_W-.047,y-.166,4.697),(_W,y+.166,4.906),_FLASH)
        m.box((_W-.086,y-.143,4.722),(_W-.044,y+.143,4.887),'白色氟碳漆')
    # 西端为窄玻璃门斗及其上部连续窗带，未见外挑雨篷。
    x = _W+.258
    a,b = 191.01,195.26
    _glaze(m,'w',a,b,x,.28,3.678,4,(2.958,),_FRAME,_SHADE,.077)
    _glaze(m,'w',a,b,x,3.773,5.63,4,(4.509,4.985,5.296),_FRAME,_SHADE)
    _glaze(m,'w',a,b,x,6.641,8.473,4,(),_SILVER,_PANE)
    m.box((x-.342,a,5.67),(x+.04,b,6.60),_FRAME)
    m.box((x-.365,a,5.706),(x-.324,b,6.57),_GLASS)
    centre = (a+b)/2
    for j in (-1,1):
        y = centre+j*.127
        m.box((x-.188,y-.018,1.109),(x-.15,y+.018,1.861),_STEEL)
        for z in (1.12,1.838):
            m.box((x-.157,y-.017,z),(x-.066,y+.017,z+.029),_STEEL)
    m.box((_W-.629,a-.052,.078),(x+.02,b+.052,.222),_SILL)
    return m


def _east():
    m = _Mesh()
    # 仅在短翼范围做内凹，屋面沿通高公寓西侧继续。
    y,Y = _S+1.65,_JOINT-.52
    _glaze(m,'e',y,Y,-_E,1.173,5.541,6,(2.725,4.452),_FRAME,_SHADE)
    _glaze(m,'e',y,Y,-_E,5.975,8.15,6,(),_SILVER,_PANE)
    m.box((_E-.021,y,5.581),(_E+.344,Y,5.929),_WARM)
    for i in range(4):
        p = y+(Y-y)*i/3
        m.box((_E-.02,p-.092,1.027),(_E+.31,p+.092,8.452),_BRICK)
    for i in range(4):
        z = 8.654+i*.387
        m.box((_TIP-.18,_S+.043,z),(_TIP+.011,_JOINT-.026,z+.04),_WARM)
    return m


def _clerestory():
    m = _Mesh()
    # 原弧形端窗最低边略高于压顶。补其下连续玻璃带和竖梃。
    for y,s in ((_SOUTH,1),(_NORTH,-1)):
        a,b = sorted((y+.012*s,y+.06*s))
        m.box((_LEFT,a,10.581),(_RIGHT,b,_SPRING-.022),_PANE)
        for i in range(46):
            x = _LEFT+(_RIGHT-_LEFT)*i/45
            m.box((x-.024,y-.049,10.586),(x+.024,y+.084,_SPRING+.007),_ALU)
        for z in (10.658,_SPRING-.034):
            m.box((_LEFT-.014,y-.068,z-.045),(_RIGHT+.014,y+.088,z+.045),_FRAME)
    for x in (_LEFT,_RIGHT):
        m.box((x-.055,_SOUTH,10.59),(x+.055,_NORTH,_SPRING+.036),_PANE)
        for i in range(73):
            y = _SOUTH+(_NORTH-_SOUTH)*i/72
            m.box((x-.09,y-.023,10.601),(x+.09,y+.023,_SPRING-.004),_ALU)
        for z in (10.682,_SPRING-.022):
            m.box((x-.112,_SOUTH,z-.049),(x+.112,_NORTH,z+.049),_FLASH)
    return m


def _conform(source,ref,name,skylight):
    """旧件数据单独复制，天窗保留八组玻璃和分格，仅调坐标。"""
    mesh = source.data.copy()
    mesh.name = name
    src,dst = source.matrix_world,ref.matrix_world.inverted()
    def span(x):
        return (x-56.422188)/33.711025
    for v in mesh.vertices:
        x,y,z = src@v.co
        if not skylight:
            X = _LEFT+(_RIGHT-_LEFT)*span(x)
            Y = _SOUTH+(_NORTH-_SOUTH)*(y-179.492197)/60.652664
            Z = _SPRING+(_PEAK-_SPRING)*(z-11.414074)/2.613741
        else:
            X = 64.48+(83.35-64.48)*(x-63.797987)/19.205485
            if y < 181.:
                Y = _SOUTH+.27
            elif y > 238.:
                Y = _NORTH-.27
            else:
                i = round((y-184.076851)/7.325204)
                if not 0<=i<8:
                    raise ValueError('无法识别天窗组')
                Y = _CENTRES[i]+.804*(y-(184.076851+7.325204*i))
            original = 11.414074+2.613741*(1-(span(x)*2-1)**2)
            fitted = _SPRING+(_PEAK-_SPRING)*(1-(2*(X-_LEFT)/(_RIGHT-_LEFT)-1)**2)
            Z = fitted+(z-original)
        v.co = dst@Vector((X,Y,Z))
    mesh.update()
    if len(mesh.polygons)!=len(source.data.polygons) or mesh.validate(verbose=False,clean_customdata=False):
        raise ValueError('改形后屋顶拓扑有变化')
    return mesh


def _park(obj,archive):
    obj['HZ2_旧集合'] = ' | '.join(sorted(c.name for c in obj.users_collection))
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    archive.objects.link(obj)


def apply():
    """在原 01 室外场景执行。不会将旧室内 34 写进现况，31 由合模入口接入。"""
    if all(bpy.data.objects.get(n) for n in _NAMES):
        return dict(status='already_applied',pool=list(_NAMES))
    if any(bpy.data.objects.get(n) for n in _NAMES):
        raise RuntimeError('已有未完成的游泳馆局部修订')
    scene = bpy.context.scene
    if not scene.name.startswith('01 '):
        raise RuntimeError('请先选择场景 01')
    bpy.context.view_layer.update()
    def obj(n):
        o = scene.objects.get(n)
        if not o or o.type!='MESH' or not o.parent or o.parent.name!=_ROOT:
            raise ValueError('泳馆对象与原版不符 '+n)
        if any(s.name.startswith('34 ') for s in o.users_scene):
            raise ValueError('对象连入历史室内，拒绝替换 '+n)
        return o
    ref,roof,sky = [obj(n) for n in (_WALL,_ROOF,_SKY)]
    if (ref.matrix_world.translation-Vector((73.277702,209.828827,.061774))).length>.01:
        raise ValueError('原始 01 主体位置不符')
    off = ['游泳馆入口','门扇与拉手.069']
    off += ['铝合金窗组.'+str(i) for i in (*range(1619,1626),*range(1657,1661))]
    off += ['护栏.'+str(i) for i in range(324,327)]
    park = [obj(n) for n in off]+[roof,sky,ref]
    shift = [obj('铝合金窗组.'+str(i)) for i in range(1645,1657)]
    original = [(o,list(o.users_collection),o.get('HZ2_旧集合')) for o in park]
    placements = [(o,o.matrix_world.copy()) for o in shift]
    refs = list(ref.users_collection)
    if not any(c.name=='游泳馆' for c in refs):
        raise RuntimeError('缺失 01 泳馆外景集合')
    packets = (_shell(ref),_front(),_west(),_east(),_clerestory())
    meshes = [p.bake(n,ref,bpy.data.materials) for n,p in zip(_NAMES,packets)]
    meshes += [_conform(roof,ref,_NAMES[-2],False),_conform(sky,ref,_NAMES[-1],True)]
    archive = bpy.data.collections.get(_ARCHIVE)
    if not archive:
        archive = bpy.data.collections.new(_ARCHIVE)
        archive.use_fake_user=True
        archive.hide_render=True
        archive.hide_viewport=True
    fresh = []
    try:
        for n,m in zip(_NAMES,meshes):
            o = bpy.data.objects.new(n,m)
            fresh.append(o)
            for c in refs:
                c.objects.link(o)
            o.parent = ref.parent
            o.matrix_parent_inverse = ref.matrix_parent_inverse.copy()
            o.matrix_basis = ref.matrix_basis.copy()
            o['HZ2_来源'] = '130、138 航拍和地面近照。南向四跨高窗，东南短翼，八道非等距天窗。'
            o['HZ2_基准'] = ref.name
            o['推定'] = '西侧玻璃门扇、侧凹口内部、遮挡处与各构件厚度保守推定。'
        bpy.context.view_layer.update()
        if any((o.matrix_world.translation-ref.matrix_world.translation).length>.001 for o in fresh):
            raise ValueError('新旧坐标系不一致')
        for o,old in placements:
            changed = old.copy()
            changed.translation.x += _W-56.587944
            o.matrix_world = changed
        for o in park:
            _park(o,archive)
        bpy.context.view_layer.update()
        if any(o.name not in scene.objects for o in fresh) or any(o.name in scene.objects for o in park):
            raise RuntimeError('新旧集合未完整切换')
    except Exception:
        for o,cols,note in original:
            if o.name in archive.objects:
                archive.objects.unlink(o)
            for c in cols:
                if o.name not in c.objects:
                    c.objects.link(o)
            if note is None:
                if 'HZ2_旧集合' in o: del o['HZ2_旧集合']
            else:
                o['HZ2_旧集合'] = note
        for o,old in placements:
            o.matrix_world = old
        for o in fresh:
            bpy.data.objects.remove(o,do_unlink=True)
        raise
    return dict(status='ok',pool=list(_NAMES),new_objects=len(fresh),new_faces=sum(len(m.polygons) for m in meshes),
                archived=[o.name for o in park],shifted_west_windows=[o.name for o in shift],
                roof_xy=[_LEFT,_SOUTH,_RIGHT,_NORTH],spring_peak=[_SPRING,_PEAK],
                south_piers_x=_PIER,flat_wing_xy=[_E,_S,_TIP,_JOINT],
                skylight_y=_CENTRES,collections=sorted(c.name for c in refs),
                scenes=sorted(s.name[:2] for s in fresh[0].users_scene),historical_34_unchanged=True)
