# SPDX-License-Identifier: GPL-3.0-or-later
"""第二学生公寓东栋南面与屋顶。01 激活后在 entrance.apply() 之后执行。"""
import math
import bpy
from mathutils import Matrix, Vector

KIT = None
_ROOT = '◎ 第二学生公寓'
_ORIG = ('公寓围合与内庭.001','露台 · 飘窗与遮阳板.001','灰瓦屋顶 · 构架与天面管网.001','后立面 · 端部楼梯.001')
_ENTRY = ('门扇与拉手.066','J2·公寓东栋·斜篷与波边','J2·公寓东栋·石阶与侧台')
_NEW = ('J3·二公寓·阳台与挑檐','J3·二公寓·梯塔与拱口','J3·二公寓·灰瓦折坡',
        'J3·二公寓·天面梁架','J3·二公寓·梯塔附属构件')
_ARCHIVE = 'J0 · 存档 | 外观校正前'
_ORIGINAL_X, _X = 8.2725496, 9.82
_DX = _X - _ORIGINAL_X
_BAYS = (-4.60, 2.66, _X, 17.15, 24.41, 31.67, 36.86)
_STOREY = 3.305
_PARAPET, _LANDING = 5.04, 4.48
_L, _R = _X-2.61, _X+2.61
_W, _E = _X-3.47, _X+3.47
_WALL = 203.15
_TILE, _RIDGE, _ALU = '挂瓦·青灰','深灰·瓦脊','铝合金'
_BRICK, _PIER, _STONE = '面砖·浅红','面砖·赤陶','石灰岩·浅米'
_WHITE, _CAP, _FLASH = '象牙白·窗框','预制混凝土·压顶','泛水·粉白'
_PLASTER, _DARK, _DECK = '白灰泥','窗框·石墨灰','屋面防水卷材'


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
            raise ValueError('二公寓构件尺寸无效')
        p = [self.vertex((a,b,c)) for c in (z,Z) for a,b in ((x,y),(X,y),(X,Y),(x,Y))]
        self.face([p[3],p[2],p[1],p[0]],mat)
        self.face(p[4:],mat)
        for j in range(4):
            k = (j+1)%4
            self.face((p[j],p[k],p[k+4],p[j+4]),mat)

    def tube(self, p, q, r, mat, sides):
        p,q = Vector(p),Vector(q)
        w = (q-p).normalized()
        u = w.orthogonal().normalized()
        v = w.cross(u)
        if u.length < .99:
            raise ValueError('构件方向错误')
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
            raise ValueError('二公寓新增构件存在坏面')
        return data

def _stretch(value,src0,src1,dst0,dst1):
    return dst0+(value-src0)*(dst1-dst0)/(src1-src0)


def _body(i,x,y,z):
    # 保留首层、屋面以下内庭和北面门窗。天面横梁另按两列骨架重排。
    if 256<=i<280 or 296<=i<352 or 176<=i<240:
        return None
    if x < -8.5:
        x += .36
    if 144<=i<176 and y>219.75:
        y += 1.515
    if y<203.0:
        y += .728
    if 4.8<x<5.1 or 11.4<x<11.8 or 7.9<x<8.6:
        x += _DX
    if i in range(144,176):
        z = _stretch(z,21.427294,22.195349,20.942,21.098)
    elif z>21.2:
        z = _stretch(z,21.228,21.421,20.814,20.953)
    return x,y,z


def _roof(i,x,y,z):
    # 两侧旧四坡和东北小房均有独立的连通边界。原梯塔纹理、主脊和盖瓦沿用。
    if 96<=i<3764:
        return None
    if i<96:
        return x+(.555 if x < -8.1 else 0),y+(1.21 if y<203 else 1.515 if y>219.5 else 0),z-.662
    if i<3772:
        return x+_DX,_stretch(y,201.364,220.124,203.025,223.56),_stretch(z,21.514,23.699,20.81,24.408)
    if i<3868:
        return x+_DX,_stretch(y,200.994,220.495,201.30,223.90),z+1.203
    if i<5956:
        x = _X+(x-_ORIGINAL_X)*(5.72/7.25328)
        if y<=204.635708:
            y = _stretch(y,201.00906,204.635708,202.14,205.27)
        elif y<=216.852516:
            y = _stretch(y,204.635708,216.852516,205.27,220.35)
        else:
            y = _stretch(y,216.852516,220.479148,220.35,223.15)
        z = _stretch(z,23.619237,26.382588,25.12,27.54)
        return x,y,z
    if i<6604:
        return x,y,z-.468
    # 原机房的百叶、把手、散热片保留，移到梯塔西侧的实测位置。
    return (_stretch(x,33.09,37.77,2.60,5.93),y-4.90,
            _stretch(z,21.299,23.529,20.945,24.065))


def _mapped(source, mapping, title):
    """保留完整面与公制 UV。若输入拓扑变化则拒绝套用原索引。"""
    m = source.data
    mat = source.matrix_world.copy()
    inv = mat.inverted()
    vs = []
    remap = {}
    for v in m.vertices:
        pt = mapping(v.index,*(mat@v.co))
        if pt is not None:
            remap[v.index] = len(vs)
            vs.append(tuple(inv@Vector(pt)))
    faces = []
    for f in m.polygons:
        active = [i in remap for i in f.vertices]
        if all(active):
            faces.append(f)
        elif any(active):
            raise ValueError("原始面无法完整拆分 "+source.name)
    if not faces or len(faces)==len(m.polygons):
        raise ValueError("原始连通块未分离 "+source.name)
    new = bpy.data.meshes.new('J3·二公寓·'+title)
    new.from_pydata(vs,[],[[remap[i] for i in f.vertices] for f in faces])
    for s in m.materials:
        new.materials.append(s)
    new.polygons.foreach_set('material_index',[f.material_index for f in faces])
    new.polygons.foreach_set('use_smooth',[f.use_smooth for f in faces])
    for src in m.uv_layers:
        dst = new.uv_layers.new(name=src.name,do_init=False)
        dst.uv.foreach_set('vector',[a for f in faces for i in f.loop_indices for a in src.uv[i].vector])
        dst.active_render = src.active_render
    new.update()
    if new.validate(verbose=False,clean_customdata=False):
        raise ValueError("原始构件出现坏面 "+source.name)
    return new


def _front():
    """首层双扇平窗。阳台外裙始于二层，顶层东端越过低翼。"""
    wall,b = _Mesh(),_Mesh()
    for a,c in ((-8.356,_W+.02),(_E-.02,38.855)):
        wall.box((a,_WALL,.19),(c,203.452,20.94),_BRICK)
        wall.box((a,_WALL-.036,.018),(c,203.374,3.751),_STONE)
    for col in (0,1,3,4,5):
        x = _BAYS[col]
        a,c = x-2.74,min(x+2.74,34.275)
        wall.box((x-.755,202.885,1.774),(x+.635,203.174,3.82),_BRICK)
        for s in (-1,1):
            t = x-.067+s*1.49
            wall.box((t-.769,202.970,1.808),(t+.769,203.18,1.91),_WHITE)
        wall.tube((x-.28,202.863,.87),(x-.28,202.863,3.80),.048,'雨水管',10)
        for level in range(5):
            z = _PARAPET+level*_STOREY
            extended = col==5 and level==4
            end = 38.69 if extended else c
            # 与现有东侧低翼相接，低翼屋面高 18.27。
            b.box((a,201.958,z-1.280),(c,203.18,z-1.105),_CAP)
            b.box((a,201.970,z-1.271),(c,202.113,z-.130),_FLASH)
            b.box((a-.039,201.916,z-.164),(c+.039,202.156,z),_WHITE)
            if extended:
                b.box((c-.13,201.966,18.278),(end,203.18,18.370),_WHITE)
                b.box((c-.10,201.925,18.132),(c+.20,202.143,18.343),_WHITE)
                b.box((c-.17,202.003,18.493),(c+.958,202.054,18.538),_ALU)
            for t in (a+.06,end-.06):
                low = 18.30 if t>34.51 else z-1.232
                top = 18.47 if t>34.51 else z-.152
                b.box((t-.059,202.101,low),(t+.059,203.162,top),_FLASH)
                b.box((t-.075,202.084,top-.013),(t+.075,203.175,top+.102),_WHITE)
                for d in (202.22,203.02):
                    b.box((t-.022,d-.02,top+.08),(t+.022,d+.02,top+.365),_DARK)
                b.box((t-.027,202.012,top+.330),(t+.027,203.128,top+.370),_DARK)
            # 窗面中部的墙垛、立管和分户间隙，遮断旧连续窗带。
            b.box((x-2.492,202.871,z-1.112),(x+2.251,203.183,z+1.462),_BRICK)
            b.box((x-.57,202.544,z-1.138),(x+.57,203.188,z+1.465),_BRICK)
            b.tube((x+.10,202.57,z-1.12),(x+.10,202.57,min(z+2.068,20.260)),.245,_PLASTER,16)
            b.tube((x-.479,202.73,z-1.118),(x-.479,202.73,min(z+2.051,20.260)),.045,'雨水管',10)
            for t in (x-.647,x-.228):
                b.box((t-.023,201.721,z+.217),(t+.023,202.904,z+.254),_ALU)
            for dz in (-.47,1.68):
                b.tube((x-.479,202.73,z+dz),(x-.479,202.73,z+dz+.046),.056,'不锈钢',10)
        shade_end = 38.66 if col==5 else x+2.585
        b.box((x-2.585,201.673,20.218),(shade_end,203.185,20.625),_CAP)
        b.box((x-2.595,201.655,20.583),(shade_end+.01,203.169,20.672),_DECK)
        for t in (x-2.531,shade_end-.054):
            b.box((t-.060,201.677,20.05),(t+.060,203.167,20.639),_WHITE)
    return wall,b


def _arch(m):
    # 拱口为实心弓形过梁，开口中间如实留空。
    a,b = _L-.018,_R+.018
    curve = []
    count = 32
    for j in range(count+1):
        s = 2*j/count-1
        p = (a+b)/2+(b-a)/2*s,22.585+.608*(1-s*s)
        curve.append(p)
    rings = []
    for y in (201.524,203.102):
        rings.append([(m.vertex((x,y,z)),m.vertex((x,y,24.33))) for x,z in curve])
    front,back = rings
    for j in range(count):
        a,b = front[j],front[j+1]
        c,d = back[j],back[j+1]
        m.face((a[0],b[0],b[1],a[1]),_PIER)
        m.face((c[1],d[1],d[0],c[0]),_PIER)
        m.face((a[0],c[0],d[0],b[0]),_PLASTER,True)
        m.face((a[1],b[1],d[1],c[1]),_BRICK)
    m.face((front[0][0],front[0][1],back[0][1],back[0][0]),_BRICK)
    m.face((front[-1][0],back[-1][0],back[-1][1],front[-1][1]),_BRICK)


def _tower():
    m = _Mesh()
    m.box((_W+.017,203.026,.18),(_E-.017,203.556,20.819),_BRICK)
    m.box((_W+.013,201.678,.037),(_E-.013,203.281,4.39),_STONE)
    # J2 雨篷顶端原 Y=200.829。两块石材收边跨到第一道平台。
    m.box((_W+.05,200.769,4.295),(_E-.05,201.805,4.473),_CAP)
    for a,b in ((_W,_L),(_R,_E)):
        m.box((a,201.508,4.377),(b,203.225,24.319),_PIER)
        m.box((a-.004,201.467,4.140),(b+.004,203.14,4.474),_CAP)
    m.box((_W-.124,201.681,4.35),(_W+.012,203.544,24.289),_PIER)
    m.box((_W-.124,203.518,20.876),(_W+.012,223.532,24.289),_PIER)
    _arch(m)
    for level in range(6):
        z = _LANDING+level*_STOREY
        # 首道挡板藏在雨篷背后，上五道与房间阳台错层。
        if level:
            m.box((_L-.014,201.487,z-.96),(_R+.014,203.18,z-.79),_CAP)
            m.box((_L-.02,201.474,z-.951),(_R+.02,201.701,z-.04),_FLASH)
        m.box((_L-.02,201.422,z-.086),(_R+.02,201.723,z),_WHITE)
        for dz in (.238,.470,.689):
            m.box((_L-.035,201.477,z+dz-.021),(_R+.035,201.532,z+dz+.021),_DARK)
        for t in (_L+.085,_X,_R-.085):
            m.box((t-.033,201.468,z-.02),(t+.033,201.549,z+.72),_DARK)
        base = z-.778 if level else z-.07
        # 回廊背墙上的门窗。开闭状态和分格按可见轮廓推定。
        for sign in (-1,1):
            x = _X+sign*1.66
            w = .76
            m.box((x-w,202.908,base),(x+w,203.075,z+1.79),_WHITE)
            m.box((x-w+.092,202.829,z+.092),(x+w-.092,202.922,z+1.673),'幕墙·蓝灰')
            for off in (-w+.036,0,w-.036):
                m.box((x+off-.032,202.784,base),(x+off+.032,202.94,z+1.77),_WHITE)
            for dz in (.051,1.35,1.70):
                m.box((x-w,202.776,z+dz-.034),(x+w,202.932,z+dz+.034),_WHITE)
        if level<5:
            for off in (-.94,-.47):
                m.box((_X+off-.021,201.975,z+.373),(_X+off+.021,203.067,z+.416),_ALU)
        m.tube((_X,202.592,base-.031),(_X,202.592,z+2.382),.282,_PLASTER,20)
    # 顶层青灰瓦下方的白色一圈围板。正面和两侧深色小窗的节距按片中大致分布。
    m.box((_W+.674,202.167,24.306),(_E-.674,223.136,25.114),_PLASTER)
    for s in (-1,1):
        x = _X+s*2.817
        for y in (206.75,211.77,216.79):
            for dy in (-.21,.21):
                m.box((x-.045,y+dy-.166,24.733),(x+.045,y+dy+.166,24.994),_DARK)
    # 后缘以下未见连续正立面，只支撑实测塔顶的悬出段。
    m.box((_W-.027,219.906,20.61),(_E+.027,223.603,20.862),_CAP)
    return m


def _pitched(m,vertices,axis):
    """沿两条平行边对应铺设瓦楞，遇转角截短，保留同一坡面节距。"""
    low0,low1,high1,high0 = [Vector(p) for p in vertices]
    rings = [[m.vertex(p-Vector((0,0,h))) for p in (low0,low1,high1,high0)] for h in (0,.116)]
    a,b = rings
    normal = (low1-low0).cross(high0-low0)
    if normal.z<0:
        a,b = a[::-1],b[::-1]
    m.face(a,_TILE)
    m.face(reversed(b),_TILE)
    for j in range(4):
        k = (j+1)%4
        m.face((a[j],b[j],b[k],a[k]),_TILE)
    count = max(round((low1[axis]-low0[axis])/.167),1)
    for i in range(1,count):
        p = low0.lerp(low1,i/count)
        v = p[axis]
        if v<high0[axis]:
            u = _stretch(v,low0[axis],high0[axis],0,1)
            q = low0.lerp(high0,u)
        elif v>high1[axis]:
            u = _stretch(v,low1[axis],high1[axis],0,1)
            q = low1.lerp(high1,u)
        else:
            q = high0.lerp(high1,_stretch(v,high0[axis],high1[axis],0,1))
        if (q-p).length>.055:
            m.tube(p,q,.030,_RIDGE,7)
    m.tube(low0,low1,.066,_RIDGE,10)
    m.tube(high0,high1,.071,_RIDGE,10)


def _tiles():
    m = _Mesh()
    sw = (-7.73,203.85,21.20)
    se = (38.28,203.85,21.20)
    sw2 = (-5.10,206.22,22.92)
    se2 = (35.64,206.22,22.92)
    _pitched(m,(sw,(_W-.117,203.85,21.20),(_W-.117,206.22,22.92),sw2),0)
    _pitched(m,((_E-.005,203.85,21.20),se,se2,(_E-.005,206.22,22.92)),0)
    for a,b in ((sw,sw2),(se,se2)):
        _pitched(m,(a,(a[0],220.987,21.20),(b[0],218.92,22.92),b),1)
        m.tube(a,b,.095,_RIDGE,12)
        m.tube((a[0],220.987,21.20),(b[0],218.92,22.92),.077,_RIDGE,12)
    return m



def _frame():
    m = _Mesh()
    m.box((-8.351,219.906,20.855),(38.853,221.654,20.951),_CAP)
    m.box((-8.358,220.092,20.934),(38.854,221.641,20.964),_DECK)
    # 在原内院上方补齐片中连续的黑色防水面，保留下部内庭实体。
    for x,X in ((-6.373,6.526),(13.112,36.611)):
        m.box((x,208.146,20.801),(X,213.721,20.948),_DECK)
    for a,b,columns in ((-5.10,_W,(-1.32,2.46)),(_E,35.64,(16.36,20.15,23.94,27.73,31.52))):
        for y in (206.22,218.90):
            m.box((a,y-.138,22.596),(b,y+.138,22.889),_CAP)
        for x in columns:
            for y,Y in ((206.19,209.87),(215.74,218.95)):
                m.box((x-.124,y-.121,22.525),(x+.124,Y+.121,22.843),_PLASTER)
                for t in (y,Y):
                    m.box((x-.119,t-.119,20.925),(x+.119,t+.119,22.575),_PLASTER)
    for x in (-5.10,35.64):
        m.box((x-.156,206.15,22.566),(x+.156,219.02,22.902),_CAP)
        for y in (206.22,208.33,210.44,212.55,214.66,216.77,218.88):
            m.box((x-.118,y-.118,20.924),(x+.118,y+.118,22.620),_PLASTER)
    # 管架处仍保留原机组和管网。内天面可见第二排细管。
    for x,X in ((-5.24,2.63),(16.97,35.83)):
        m.tube((x,210.988,21.252),(X,210.988,21.252),.073,'雨水管',12)
        for n in range(round((X-x)/3.76)):
            t = x+.56+3.76*n
            m.tube((t,210.978,21.248),(t,214.943,21.248),.058,'雨水管',10)
            for y in (210.98,214.856):
                m.box((t-.108,y-.074,20.936),(t+.108,y+.074,21.202),_CAP)
    return m


def _accessories():
    m = _Mesh()
    # 东侧几乎全被梯塔遮挡，根据顶板两角与西房构架取近似宽度。
    m.box((13.651,210.20,20.943),(17.001,214.122,23.852),_PLASTER)
    m.box((13.553,210.101,23.827),(17.099,214.221,24.040),_CAP)
    m.box((13.627,210.175,24.023),(17.023,214.147,24.061),_DECK)
    for x in (14.95,16.18):
        m.box((x-.19,210.154,22.986),(x+.19,210.207,23.356),_DARK)
        for j in range(5):
            z = 23.013+j*.067
            m.box((x-.18,210.136,z),(x+.18,210.160,z+.030),_ALU)
    for x in (3.52,5.17):
        m.box((x-.19,210.134,22.63),(x+.19,210.219,22.99),_DARK)
    # 实测三节筒的可见长度。仅还原体量，不设定用途。
    for j in range(3):
        start = 209.66+j*2.10
        end = start+2.01
        m.tube((_X,start,28.016),(_X,end,28.016),.219,_ALU,20)
        for y in (start+.041,end-.041):
            m.tube((_X,y-.043,28.016),(_X,y+.043,28.016),.225,_DARK,20)
        for y in (start+.26,end-.26):
            for s in (-1,1):
                m.tube((_X+s*.383,y,27.176),(_X+s*.063,y,27.870),.029,_ALU,8)
            m.tube((_X-.31,y,27.426),(_X+.31,y,27.426),.023,_ALU,8)
    return m


def _bounds(obj):
    points = [obj.matrix_world@Vector(corner) for corner in obj.bound_box]
    return (Vector(min(p[i] for p in points) for i in range(3)),
            Vector(max(p[i] for p in points) for i in range(3)))


def _fit(obj,x,y,z,width=None,high=None):
    lo,hi = _bounds(obj)
    p = Vector(((lo.x+hi.x)/2,hi.y,lo.z))
    scale = Matrix.Diagonal(((width/(hi.x-lo.x)) if width else 1,1,
                              (high/(hi.z-lo.z)) if high else 1,1))
    return (Matrix.Translation((x,y,z))@scale@Matrix.Translation(-p)@obj.matrix_world)


def _placement(obj):
    changes = []
    retire = []
    for name in _ENTRY:
        ob = obj(name)
        changes.append((ob,Matrix.Translation((_DX,0.,0.))@ob.matrix_world))
    for i in range(42):
        col,level = divmod(i,6)
        win = obj('铝合金窗组.'+str(860+i))
        rail = obj('护栏.'+str(146+i))
        if col==2 or (col==6 and level<5):
            retire.extend((win,rail))
            continue
        x = _BAYS[col]
        if not level:
            changes.append((win,_fit(win,x-.067,203.182,1.89,4.52,1.79)))
            retire.append(rail)
        else:
            z = _PARAPET+(level-1)*_STOREY
            if col==6:
                changes.append((win,_fit(win,x,203.19,18.39,3.23,1.80)))
                changes.append((rail,_fit(rail,x,202.070,18.36,3.31,.224)))
            else:
                changes.append((win,_fit(win,x-.125,202.901,z-1.098,4.63,2.515)))
                changes.append((rail,_fit(rail,x-(.090 if col==5 else 0),202.086,z-.030,
                                                   5.31 if col==5 else 5.415,.197)))
    # 每处阳台可见的外机贴中柱。弃用原来伸出楼角、贴窗或埋入低翼的重复件。
    allocated = set()
    for n in range(96,149):
        ob = obj('室外机.'+str(n).zfill(3))
        low,high = _bounds(ob)
        centre = (low+high)/2
        col = round((centre.x-_ORIGINAL_X)/6.79718)+2
        level = round((centre.z-2.819)/3.307)
        if not (0<=col<7 and 0<=level<6):
            raise ValueError('外机组坐标异常 '+ob.name)
        if not level or col==6 or (col,level) in allocated:
            retire.append(ob)
            continue
        allocated.add((col,level))
        if col==2:
            z = _LANDING+(level-1)*_STOREY+.356
            x = _X-.716
            y = 202.595
        else:
            z = _PARAPET+(level-1)*_STOREY+.215
            x = _BAYS[col]-.438
            y = 202.312
        changes.append((ob,_fit(ob,x,y,z,.803,.759)))
    for level in range(6):
        ob = obj('铝合金窗组.'+str(992+level))
        lo,hi = _bounds(ob)
        # 西山墙侧窗按上两层同一轴线和原有楼层节距归位。
        p = Vector((lo.x,(lo.y+hi.y)/2,hi.z))
        s = Matrix.Diagonal((.246/(hi.x-lo.x),1.564/(hi.y-lo.y),1.232/(hi.z-lo.z),1))
        q = Vector((-8.55,212.13,19.91-(5-level)*_STOREY))
        changes.append((ob,Matrix.Translation(q)@s@Matrix.Translation(-p)@ob.matrix_world))
    for j in range(17,23):
        ob = obj('风冷机组.'+str(j).zfill(3))
        changes.append((ob,Matrix.Translation((0,0,-.521))@ob.matrix_world))
    return changes,retire


def _west_end(body,pipe):
    # 原端墙名下只有雨水管与箍件，东侧管不动。
    data = pipe.data.copy()
    data.name = 'J3·二公寓·山墙落水'
    mat = pipe.matrix_world
    inv = mat.inverted()
    for v in data.vertices:
        p = mat@v.co
        if p.x < -8.5:
            p.x += .36
            if p.z>21.:
                p.z -= .50
            v.co = inv@p
    data.update()
    body.box((-8.393,203.174,.125),(-8.299,220.09,3.751),_STONE)
    body.box((-8.403,211.288,3.734),(-8.337,212.972,19.883),_STONE)
    # 西侧山墙可辨一处小平台，仅添外形和护栏，内部用途未定。
    body.box((-9.78,210.84,4.395),(-8.355,214.237,4.60),_CAP)
    a = (-8.378,210.878)
    b = (-9.741,210.878)
    c = (-9.741,214.199)
    d = (-8.378,214.199)
    for start,end,count in ((a,b,7),(b,c,16),(c,d,7)):
        for z in (4.743,5.432):
            body.tube((*start,z),(*end,z),.029,_DARK,8)
        for j in range(count+1):
            if start!=a and j==0:
                continue
            x,y = (Vector(start).lerp(Vector(end),j/count))
            body.tube((x,y,4.58),(x,y,5.449),.019 if j%4 else .028,_DARK,7)
    return data


def _park(o):
    if KIT is not None:
        KIT.park(o)
        return
    cabinet = bpy.data.collections.get(_ARCHIVE)
    if not cabinet:
        cabinet = bpy.data.collections.new(_ARCHIVE)
        cabinet.use_fake_user = True
        cabinet.hide_render = True
        cabinet.hide_viewport = True
    o['HZ2_旧集合'] = ' | '.join(sorted(k.name for k in o.users_collection))
    for c in list(o.users_collection):
        c.objects.unlink(o)
    cabinet.objects.link(o)


def apply():
    """仅处理东栋第二学生公寓外景。可由上层入口指定全局 KIT。"""
    if all(bpy.data.objects.get(n) for n in _NEW):
        return dict(status='already_applied',objects=list(_NEW),anchor_x=_X)
    if any(bpy.data.objects.get(n) for n in _NEW):
        raise RuntimeError("二公寓局部校正不完整")
    scene = bpy.context.scene
    if not scene.name.startswith('01 '):
        raise RuntimeError("请先选择场景 01")
    bpy.context.view_layer.update()
    def object_named(n):
        o = scene.objects.get(n)
        if (not o or o.type!='MESH' or not o.parent or o.parent.name!=_ROOT
                or not any(c.name=='第二学生公寓' for c in o.users_collection)):
            raise ValueError("第二学生公寓构件不匹配 "+n)
        return o
    body,ref,roof,pipe = [object_named(n) for n in _ORIG]
    if (len(body.data.vertices)!=464 or len(roof.data.vertices)!=6716 or len(roof.data.polygons)!=4963
            or len(ref.data.polygons)!=1626 or not ref.get('J2_original_mesh')):
        raise ValueError("需在 v1.2.0 入口修订后执行")
    if (ref.matrix_world.translation-Vector((15.06973,200.32364,.03295))).length>.01:
        raise ValueError('二公寓坐标与原版本不符')
    changes,retire = _placement(object_named)
    entry = [object_named(n) for n in _ENTRY]
    if any(abs(o.matrix_world.translation.x-_ORIGINAL_X)>.002 for o in entry):
        raise ValueError('入口轴线与原版本不符')
    # 所有新件均使用朋友版已有材质，不改变其参数和共享门窗网格。
    front,balcony = _front()
    west_end = _west_end(front,pipe)
    remapped = [_mapped(body,_body,'内庭与屋面'),
                front.bake('J3·二公寓·南立面底墙',ref,bpy.data.materials),
                _mapped(roof,_roof,'梯塔灰瓦与管网'),west_end]
    packets = (balcony,_tower(),_tiles(),_frame(),_accessories())
    new_mesh = [p.bake(n,ref,bpy.data.materials) for n,p in zip(_NEW,packets)]
    old_mesh = [(o,o.data,o.data.use_fake_user) for o in (body,ref,roof,pipe)]
    placed = [(o,o.matrix_basis.copy()) for o,_ in changes]
    original = [(o,list(o.users_collection),o.get('HZ2_旧集合')) for o in retire]
    added = []
    try:
        for (o,old,_),now in zip(old_mesh,remapped):
            old.use_fake_user = True
            o['J3_original_mesh'] = old.name
            o.data = now
        for n,m in zip(_NEW,new_mesh):
            o = bpy.data.objects.new(n,m)
            added.append(o)
            for c in ref.users_collection:
                c.objects.link(o)
            o.parent = ref.parent
            o.matrix_parent_inverse = ref.matrix_parent_inverse.copy()
            o.matrix_basis = ref.matrix_basis.copy()
            o['HZ2_基准'] = ref.name
            o['HZ2_来源'] = '130、138 航拍多视交会。第二公寓南侧五列挑台，六层梯间和屋面构架。'
            o['推定'] = '背面支撑、东小房、次构件分格与厚度据可见轮廓近似。'
        for o,m in changes:
            o.matrix_world = m
        for o in retire:
            _park(o)
        bpy.context.view_layer.update()
        if (any(o.name in scene.objects for o in retire) or
                any((o.matrix_world.translation-ref.matrix_world.translation).length>.001 for o in added) or
                any(abs(o.matrix_world.translation.x-_X)>.001 for o in entry)):
            raise RuntimeError('二公寓更新不完整')
    except Exception:
        for o,old,flag in old_mesh:
            o.data = old
            old.use_fake_user = flag
            if 'J3_original_mesh' in o:
                del o['J3_original_mesh']
        for o,m in placed:
            o.matrix_basis = m
        for o,cols,note in original:
            for c in list(o.users_collection):
                if c not in cols:
                    c.objects.unlink(o)
            for c in cols:
                if o.name not in c.objects:
                    c.objects.link(o)
            if note is None:
                if 'HZ2_旧集合' in o:
                    del o['HZ2_旧集合']
            else:
                o['HZ2_旧集合'] = note
        for o in added:
            bpy.data.objects.remove(o,do_unlink=True)
        bpy.context.view_layer.update()
        raise
    for o,basis in placed:
        o['J3_original_basis'] = [v for row in basis for v in row]
    return dict(status='ok',objects=list(_NEW),retained_objects=list(_ORIG),anchor_x=_X,
                east_anchor=[round(t,5) for t in entry[1].matrix_world.translation],
                original_anchor_x=round(_ORIGINAL_X,5),entry_shift_x=round(_DX,5),
                relocated=[o.name for o,m in changes],archived=[o.name for o in retire],
                balcony_bays_x=[_BAYS[i] for i in (0,1,3,4,5)],
                balcony_z=[round(_PARAPET+i*_STOREY,3) for i in range(5)],
                landing_z=[round(_LANDING+i*_STOREY,3) for i in range(6)],
                ridge_yz=[205.27,220.35,27.54],new_faces=sum(len(m.polygons) for m in new_mesh),
                remapped_faces=[len(m.polygons) for m in remapped],
                collections=sorted(c.name for c in ref.users_collection),
                scenes=sorted(s.name[:2] for s in ref.users_scene),
                unchanged=['第一学生公寓','公寓东侧低翼','备选门窗','北面窗组'])


def update_report(entrance_result, report):
    """可选。在合并汇总时更新可移动门窗的东侧对位坐标，不改入口模块。"""
    if report.get('status')!='ok':
        return
    anchor = report['east_anchor']
    east = entrance_result.get('dormitories',{}).get('东栋')
    optional = entrance_result.get('optional',{}).get('anchors')
    if east:
        east['anchor'] = list(anchor)
    if optional:
        optional['东栋'] = list(anchor)
