# SPDX-License-Identifier: GPL-3.0-or-later
"""原游泳馆现况，独立于旧池。仅 31 的副本挖空，其余场景共享的原件不动。

长边大窗外有树，短边另一侧临教师公寓。暂按东南向西北核对。
场上白线和移动球架用于估算可见区域，背面未见的分区不做满。
"""
from math import cos, sin, pi, radians
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from kit import Shape, activate, scene, d, bpy, material
from pool_seam import _mesh_parts, _Copy, _bounds
from natatorium import _CENTRES

PREFIX = 'J3·馆内·'
ORIGINAL = '游泳馆'
OUTER = 'J0·31 | 现况外壳与接缝'
HULL = 'J3·31 | 原泳馆可进入外壳'
INSIDE = 'J3·31 | 原泳馆现况球场'
WALL = 'J3·泳馆接缝·外墙和东南低翼'
ENTRY = 'J3·泳馆·西侧玻璃入口'
ROOF = 'J3·泳馆·浅拱金属屋面与檐沟'
GLASS = 'J3·泳馆·八道弧形天窗'
VIEW = PREFIX+'球场与上部风管'
# 双打边线和两排网柱投影约束。排距和中心坐标为估值。
LANES = (67.35, 74.67, 81.99)
ROWS = (197.46, 213.12)
DECK = .222
MAT = .230
CORNERS = (60.245, 184.83, 85.245, 234.83)
TRUSS = (182.46, *((a+b)/2 for a,b in zip(_CENTRES, _CENTRES[1:])), 236.84)
WEST = tuple('铝合金窗组.'+str(n) for n in range(1645,1657))
NORTH = tuple('铝合金窗组.'+str(n) for n in range(1640,1645))
INSPECT = 156
OBSERVED = '按现况内景的地胶、球网、窗帘、风管及桁架建模。'
LIMIT = '机位、水平位置和高度按透视估计。移动器材仅表示拍摄时布置。'


def _palette():
    colours = {
        '米灰内墙':(.69,.715,.696), '暖灰墙脚':(.52,.46,.39),
        '石面':(.32,.30,.276), '灰缝':(.195,.174,.15),
        '孔隙':(.028,.035,.043), '面胶':(.024,.23,.213),
        '拼缝':(.015,.13,.12), '界线':(.85,.884,.846), '格栅':(.78,.445,.096),
        '网柱':(.945,.455,.017), '配重':(.825,.41,.018),
        '球网':(.041,.046,.043), '包边':(.843,.842,.802), '蓝架':(.028,.07,.255),
        '银管':(.56,.58,.597), '接口':(.175,.198,.222), '钢架':(.755,.75,.72),
        '灯盘':(.88,.837,.74), '布帘':(.367,.198,.153), '深褶':(.245,.119,.086),
        '屏面':(.015,.018,.021), '灰框':(.078,.085,.091),
    }
    return {key:material('原泳馆·'+key, rgb, .54,
                         .38 if key in ('银管','接口','钢架','灰框') else 0.)
            for key,rgb in colours.items()}


def _block(shape, x, X, y, Y, z, Z, m):
    shape.box((x+X)*.5,(y+Y)*.5,(z+Z)*.5,X-x,Y-y,Z-z,m)


class _Build:
    def __init__(self, s):
        self.scene = s
        self.main = s.collection.children[OUTER]
        self.old = self.main.children[ORIGINAL]
        self.hull = self.old.copy()
        self.hull.name = HULL
        self.inside = d.collections.new(INSIDE)
        self.main.children.link(self.hull)
        self.main.children.unlink(self.old)
        s.collection.children.link(self.inside)
        self.col = _palette()
        self.labels = {}
        self.ref = None

    def record(self, section, obj, old=None, note=LIMIT):
        group = self.labels.setdefault(section, dict(before=[], after=[]))
        if old:
            group['before'].append(old.name)
        group['after'].append(obj.name)
        obj['HZ2_来源'] = OBSERVED
        obj['推定'] = note
        return obj

    def replace(self, section, src, obj):
        self.hull.objects.link(obj)
        self.hull.objects.unlink(src)
        obj['HZ2_基准'] = src.name
        return self.record(section, obj, src)

    def add(self, section, name, shape, origin=(74.,210.,.222), outer=False, note=LIMIT):
        obj = shape.finish(PREFIX+name, self.ref, origin)
        if not outer:
            self.hull.objects.unlink(obj)
            self.inside.objects.link(obj)
        return self.record(section, obj, note=note)


def _without(source, name, selectors):
    """只移走完整的独立构件。保留其余顶点、面和公制 UV。"""
    buf = _Copy(source)
    found = set()
    for ids,polys in _mesh_parts(source.data):
        points = [buf.world[i] for i in ids]
        bb = tuple(round(v,3) for v in _bounds(points))
        mat = source.data.materials[polys[0].material_index].name
        match = next((k for k,test in selectors.items() if test(mat,bb)), None)
        if match is None:
            buf.old(ids,polys)
        else:
            found.add(match)
    if found!=set(selectors):
        raise ValueError(('泳馆连续件不匹配',source.name,set(selectors)-found))
    return buf.emit(PREFIX+name)


def _windows(b):
    # 沿用原窗框轮廓。旧版玻璃后垫的整块暗色实板不能留在可进入版。
    # 洞口跟随外窗，短边三组大窗的外观不因内景远端的四段帘布而改变。
    windows = {}
    for name in WEST+NORTH:
        source = b.old.objects[name]
        buf = _Copy(source)
        holes = []
        for ids,polys in _mesh_parts(source.data):
            bb = _bounds([buf.world[i] for i in ids])
            m = source.data.materials[polys[0].material_index].name
            if m=='窗框·暗部' and bb[5]-bb[2]>1.8 and max(bb[4]-bb[1],bb[3]-bb[0])>3.:
                holes.append(bb)
                continue
            if m.startswith(('窗帘·','卷帘·','百叶帘·')):
                continue
            buf.old(ids,polys)
        if len(holes)!=1:
            raise ValueError(('泳馆窗洞识别异常',name,len(holes)))
        x,y,z,X,Y,Z = holes[0]
        windows[name] = ((y,Y) if name in WEST else (x,X))+(z,Z)
        obj = buf.emit(PREFIX+'原窗.'+name[-4:])
        _transmit(obj)
        b.replace('窗洞',source,obj)
    return windows


def _transmit(obj):
    materials = obj.data.materials
    for i,m in enumerate(materials):
        if m.name.startswith(('玻璃·','中空玻璃·','推窗·','幕墙·','天窗·')):
            materials[i] = d.materials['室内 · 玻璃']


def _strip(shape, side, inner, outer, a, b, apertures, colour):
    """分带形成真窗洞，窗间墙与窗台均有内壁。"""
    split = sorted({a,b,*(x for p in apertures for x in p[:2])})
    if split[0]!=a or split[-1]!=b:
        raise ValueError((side,a,b,split))
    for u,v in zip(split,split[1:]):
        gaps = sorted((z,Z) for i,j,z,Z in apertures if i<=u and v<=j)
        low = .063
        for z,Z in gaps+[(10.56,10.56)]:
            if z-low>.0001:
                args = (inner,outer,u,v) if side!='N' else (u,v,inner,outer)
                _block(shape,*args,low,z,colour)
            low = Z


def _envelope(b):
    wall = b.old.objects[WALL]
    rem = {
        '实心主体':lambda m,t:t==(57.95,181.625,.063,89.966,240.104,10.56),
        '西侧窗背':lambda m,t:t==(57.68,195.26,.063,57.95,240.104,10.56),
        '拱下封板':lambda m,t:m=='屋面防水卷材' and t[3]-t[0]>30.,
    }
    b.ref = b.replace('空腔',wall,_without(wall,'保留外檐及东南低翼',rem))
    windows = _windows(b)
    a = Shape()
    skin = '面砖·浅红'
    top = '屋面防水卷材'
    # 三面按既有的洞口退空。南面的四跨窗玻璃和砖垛直接沿用。
    east = [(181.785,188.43,1.14,8.17),(236.10,239.12,1.60,3.77),
            (235.85,238.91,6.02,9.52)]
    _strip(a,'W',57.68,57.95,195.26,240.104,[windows[n] for n in WEST],skin)
    _strip(a,'E',89.67,89.966,181.625,240.104,east,skin)
    _strip(a,'N',239.81,240.104,57.95,89.67,[windows[n] for n in NORTH],skin)
    _block(a,58.23,89.966,180.325,180.99,10.56,10.603,top)
    _block(a,89.77,89.966,180.99,239.974,10.56,10.603,top)
    _block(a,58.23,89.77,239.845,239.974,10.56,10.603,top)
    # 西入口以南的实墙上原有高窗为贴面，仍在原件上保留。
    b.add('空腔','窗间墙和拱脚',a,outer=True)
    k = b.col
    a = Shape()
    _strip(a,'W',57.95,58.02,195.26,239.81,[windows[n] for n in WEST],k['米灰内墙'])
    _strip(a,'E',89.6,89.67,181.69,239.81,east,k['米灰内墙'])
    _strip(a,'N',239.74,239.81,58.02,89.60,[windows[n] for n in NORTH],k['米灰内墙'])
    _block(a,57.95,58.02,181.69,190.94,.063,10.56,k['米灰内墙'])
    _block(a,57.95,58.02,190.94,195.26,8.51,10.56,k['米灰内墙'])
    for x,X in [(58.02,67.07),(71.305,71.895),(76.105,76.695),(80.905,81.495),(85.73,89.6)]:
        _block(a,x,X,181.669,181.69,1.105,8.46,k['米灰内墙'])
    _block(a,58.02,89.60,181.669,181.69,8.46,10.56,k['米灰内墙'])
    _block(a,58.02,89.60,181.669,181.69,.063,1.105,k['暖灰墙脚'])
    # 沿内侧低墙增设窄踢脚与短边浅色梁，保留门洞。
    for y,Y in [(181.70,190.93),(195.32,239.73)]:
        _block(a,58.02,58.065,y,Y,.222,1.08,k['暖灰墙脚'])
    _block(a,89.55,89.60,181.70,239.73,.222,1.08,k['暖灰墙脚'])
    _block(a,58.07,89.54,239.67,239.74,.222,1.08,k['暖灰墙脚'])
    b.add('空腔','内墙窗洞及浅色墙脚',a)


def _entrance(b):
    door = b.old.objects[ENTRY]
    omits = {
        '双扇':lambda m,t:m=='玻璃·暗面' and t[2]<.3 and 192.<t[1]<194.,
        '中梃':lambda m,t:m=='窗框·石墨灰' and t[2]<.3 and 193.<t[1]<193.11,
        '拉手':lambda m,t:m=='不锈钢',
        '下框':lambda m,t:m=='窗框·石墨灰' and t[5]<.32,
    }
    frame = _without(door,'西门框及固定扇',omits)
    b.replace('西门',door,frame)
    k = b.col
    a = Shape()
    for y,Y in [(191.01,192.11),(194.16,195.26)]:
        _block(a,57.787,57.889,y,Y,.246,.314,k['灰框'])
    _block(a,57.863,57.922,192.111,194.159,2.992,3.644,'玻璃·暗面')
    _block(a,57.798,57.966,193.0965,193.1735,2.992,3.644,k['灰框'])
    for s in (-1,1):
        for z in (.48,1.51,2.62):
            a.box(57.978,193.135+s*1.018,z,.067,.079,.081,k['灰框'])
            p = 193.135+s*.989
            a.rod((58.006,p,z-.047),(58.006,p,z+.047),.018,'不锈钢')
    b.add('西门','门头和两侧嵌条',a,outer=True)
    for s,label in [(-1,'南'),(1,'北')]:
        # 可编辑铰链轴在侧框。只示意一对开启扇，转回局部 Z=0 即为关闭姿态。
        x,y = 58.006,193.135+s*.989
        a = Shape()
        y0,y1 = sorted((y-.049*s,y-.934*s))
        _block(a,x-.014,x+.014,y0,y1,.344,2.867,'室内 · 玻璃')
        for t in (.025,.96):
            a.box(x,y-s*t,1.592,.068,.048,2.652,k['灰框'])
        a.box(x,(y0+y1)/2,.305,.063,y1-y0,.078,k['灰框'])
        a.box(x,(y0+y1)/2,2.8925,.063,y1-y0,.051,k['灰框'])
        for dX in (-1,1):
            p = x+dX*.132
            u = y-.863*s
            a.rod((p,u,1.102),(p,u,1.857),.019,'不锈钢')
            for z in (1.119,1.84):
                a.rod((x+dX*.013,u,z),(p,u,z),.014,'不锈钢')
        leaf = b.add('西门','西门'+label+'扇',a,(x,y,.222),outer=True,
                     note='室内核对时示意开启，局部 Z 轴归零可闭合。实际开启方向待核。')
        leaf.rotation_euler.z = s*radians(82.)
    bpy.context.view_layer.update()


def _skylights(b):
    # 浅拱主体原来是一整张无孔的面，天窗在其上方。仅在现况副本分割
    # 该面，分段沿用原来径向折线，孔边封口与上层采光罩衔接。
    source = b.old.objects[ROOF]
    def under_light(mat,t):
        return (mat=='铝板·灰线' and t[0]>=65.2 and t[3]<=82.72
                and min(abs((t[1]+t[4])/2-y) for y in _CENTRES)<.675)
    obj = _without(source,'保留原拱端和金属檐边',{
        '拱面':lambda m,t:m=='拱顶·灰银' and t[4]-t[1]>59.,
        '采光口内横缝':under_light})
    _transmit(obj)
    b.replace('采光顶',source,obj)
    sky = b.old.objects[GLASS]
    cap = sky.copy()
    cap.data = sky.data.copy()
    cap.name = cap.data.name = PREFIX+'八组可透光罩'
    _transmit(cap)
    b.replace('采光顶',sky,cap)
    mat = b.col['钢架']
    a = Shape()
    profile = [source.matrix_world@v.co for v in source.data.vertices[:49]]
    if len(profile)!=49 or abs(profile[0].x-58.16)>.001 or abs(profile[-1].x-89.81)>.001:
        raise ValueError('拱顶分段异常')
    lo,hi = 64.62,83.22
    def h(x):
        return 13.46-1.83*((x-73.985)/15.825)**2
    for i,(p,q) in enumerate(zip(profile,profile[1:])):
        cuts = [p.x,*[xx for xx in (lo,hi) if p.x<xx<q.x],q.x]
        for x,X in zip(cuts,cuts[1:]):
            z = p.z+(q.z-p.z)*(x-p.x)/(q.x-p.x)
            Z = p.z+(q.z-p.z)*(X-p.x)/(q.x-p.x)
            bands = [(180.9,240.18)]
            if lo<=x and X<=hi:
                y = 180.9
                bands = []
                for centre in _CENTRES:
                    bands.append((y,centre-.633))
                    y = centre+.633
                    for edge in (centre-.656,centre+.656):
                        a.rod((x,edge,z+.074),(X,edge,Z+.074),.024,mat,6)
                        _sloped(a,x,X,edge-.018,edge+.018,z-.099,Z-.099,.281,mat)
                bands.append((y,240.18))
            for y,Y in bands:
                _sloped(a,x,X,y,Y,z-.099,Z-.099,.099,'拱顶·灰银')
    for centre in _CENTRES:
        for x in (lo,hi):
            _block(a,x-.024,x+.024,centre-.634,centre+.634,h(x)-.099,h(x)+.176,mat)
    b.add('采光顶','原曲率拱顶和八道采光井',a,(74.,210.,12.),outer=True)


def _sloped(shape, x,X,y,Y,z,Z,height,mat):
    bottom = ((x,y,z),(X,y,Z),(X,Y,Z),(x,Y,z))
    shape.shell(bottom,[(a,b,c+height) for a,b,c in bottom],mat)


def _floor(b):
    k = b.col
    a = Shape()
    # 广义室内地坪与西侧门槛齐平，不挖掉室外校园基底。
    x,y,X,Y = CORNERS
    g = X+.176
    _block(a,57.958,58.02,191.01,195.26,.13,DECK,k['石面'])
    _block(a,58.02,89.60,181.69,239.74,.13,DECK,k['石面'])
    _block(a,x,X,y,Y,DECK,MAT,k['面胶'])
    # 右侧仅复原照片可见地胶段，不向外推完整球场。
    _block(a,g+.20,89.27,203.78,220.7,DECK,MAT,k['面胶'])
    for p,q in [(58.10,x-.05),(g+.31,89.48)]:
        for i in range(1,72):
            cy = 181.70+i*.80
            if p>g and 201.75<cy<220.75:
                continue
            a.box((p+q)*.5,cy,DECK+.0006,q-p,.005,.0012,k['灰缝'])
    for p in (66.88,73.95,81.26):
        a.box(p,(Y+y)/2,MAT+.0005,.007,Y-y,.001,k['拼缝'])
    b.add('地坪','石面步道与孔雀绿地胶',a)
    a = Shape()
    # 旧池周围留存的单侧黄条。另一侧被遮挡，不照搬历史四面排水沟。
    _block(a,g-.119,g+.119,y,Y,DECK,DECK+.002,k['灰缝'])
    for j in range(50):
        mid = y+j+.5
        for dx in (-.109,.109):
            a.box(g+dx,mid,DECK+.005,.018,.996,.006,k['格栅'])
        for i in range(30):
            a.box(g,mid-.5+(i+.5)/30,DECK+.005,.20,.026,.006,k['格栅'])
        a.rod((X-.034,mid,MAT),(X-.034,mid,MAT+.0014),.011,k['孔隙'],8)
    b.add('地坪','东侧黄色格栅与压条',a)
    a = Shape()
    # 线宽 40 mm。按外边界定位，纵线按交点截断避免叠面。
    # https://www.cits.wa.gov.au/sport-and-recreation/sports-dimensions-guide/badminton
    for y in ROWS:
        for x in LANES:
            for s in (-1,1):
                for t in (2.,5.92,6.68):
                    a.box(x,y+s*t,MAT+.0013,6.10,.04,.0026,k['界线'])
                for i,j in ((2.02,5.90),(5.94,6.66)):
                    for dx in (-3.03,-2.57,0.,2.57,3.03):
                        a.box(x+dx,y+s*(i+j)/2,MAT+.0013,.04,j-i,.0026,k['界线'])
            for dx in (-3.03,-2.57,2.57,3.03):
                a.box(x+dx,y,MAT+.0013,.04,3.96,.0026,k['界线'])
    for p in (86.27,86.73):
        a.box(p,211.6,MAT+.0013,.04,13.32,.0026,k['界线'])
    for v in (204.92,218.28):
        a.box(87.67,v,MAT+.0013,2.84,.04,.0026,k['界线'])
    b.add('场线','双打边线和单打发球区',a)


def _racket_court(b, x, y, index):
    k = b.col
    a = Shape()
    for side in (-1,1):
        p = x+side*3.067
        a.rod((p,y,MAT+.043),(p,y,MAT+1.55),.016,k['网柱'],12)
        a.box(p,y,MAT+.117,.045,.04,.147,k['网柱'])
        a.box(p+.212*side,y,MAT+.025,.47,.078,.041,k['网柱'])
        for j in range(2):
            z = MAT+.035+j*.064
            a.box(p+.317*side,y,z+.031,.256,.221,.060,k['配重'])
            for t in (-1,1):
                a.box(p+.317*side,y+.111*t,z+.037,.092,.007,.019,k['孔隙'])
        for t in (-1,1):
            z = MAT+.041
            a.rod((p+.425*side,y+.082*t,z),(p+.425*side,y+.115*t,z),.041,k['孔隙'],12)
        for h in (1.515,.795):
            a.rod((p-side*.014,y,MAT+h),(p+side*.022,y,MAT+h-.047),.0035,k['包边'],6)
    b.add('移动网架','黄色立柱和双层配重 '+index,a,(x,y,MAT))
    a = Shape()
    # 端部 1.55 m，中部 1.524 m。网格采用细条，避免用不透明实面遮盖后排。
    def height(u):
        return MAT+1.524+.026*((u-x)/3.05)**2
    for j in range(305+1):
        p = x-3.05+.02*j
        a.box(p,y,height(p)-.397,.0013,.0013,.723,k['球网'])
    for j in range(12):
        p = x-3.05+6.10*j/12
        q = x-3.05+6.10*(j+1)/12
        top,end = height(p),height(q)
        _sloped(a,p,q,y-.005,y+.005,top-.0375,end-.0375,.0375,k['包边'])
        _sloped(a,p,q,y-.003,y+.003,top-.76,end-.76,.009,k['球网'])
        for n in range(1,37):
            dZ = .0375+.0195*n
            _sloped(a,p,q,y+.00065,y+.0019,top-dZ,end-dZ,.0013,k['球网'])
    b.add('移动网架','白包边和下垂网 '+index,a,(x,y,MAT))


def _fixtures(b):
    for row,y in enumerate(ROWS):
        for i,x in enumerate(LANES):
            # 近排西端网柱在视野外；只保留可见的局部界线对应场格。
            if row==0 and i==0:
                continue
            _racket_court(b,x,y,str(row+1)+'-'+str(i+1))
    k = b.col
    a = Shape()
    # 深处还有一对蓝架。网宽和高度为投影近似，不推断赛事规格。
    y = 233.50
    for s in (-1,1):
        x = 64.96+3.32*s
        a.box(x+s*.31,y,MAT+.067,.76,.31,.134,k['蓝架'])
        a.rod((x,y,MAT+.13),(x,y,MAT+2.18),.038,k['蓝架'],12)
        a.rod((x+s*.47,y,MAT+.13),(x,y,MAT+.83),.017,k['钢架'])
    a.box(64.96,y,MAT+2.141,6.64,.017,.07,k['包边'])
    for i in range(1,83):
        a.box(61.64+6.64*i/83,y,MAT+1.64,.004,.004,.934,k['球网'])
    for i in range(12):
        a.box(64.96,y+.004,MAT+1.17+.08*i,6.64,.003,.004,k['球网'])
    b.add('移动网架','远端蓝架和高网',a,(64.96,y,MAT))
    a = Shape()
    for i in range(9):
        a.box(76.42+i*1.045,239.05,1.491,1.018,.112,2.538,k['灰框'])
        a.box(76.42+i*1.045,238.985,1.491,.975,.018,2.399,k['孔隙'])
    b.add('内墙陈设','远端深色收拢挡板',a,(80.,239.,MAT))


def _drape(shape, k, at, start, end, z, Z, north=False):
    # 褶皱的双层帘布。两面共用竖边，底部略有起伏。
    num = max(8,round((end-start)/.037))
    left = []
    for j in range(num+1):
        u = start+(end-start)*j/num
        d0 = at+.038*cos(j*pi/2)
        height = z+.012*sin(j*1.9)
        def p(d,h):
            return (u,d,h) if north else (d,u,h)
        left.append((p(d0,height),p(d0+.011,height),p(d0+.011,Z),p(d0,Z)))
    for j,(a,b) in enumerate(zip(left,left[1:])):
        # 两个断面依帘面方向统一外法线。
        if not north:
            a,b = a[::-1],b[::-1]
        shape.shell(a,b,k['布帘' if j%4!=1 else '深褶'])


def _walls(b):
    k = b.col
    a = Shape()
    for i in range(6):
        y = 198.723+7.40395*i
        # 左侧为六组既有外窗。不移动采样不足的现有窗框。
        for t in (-1,1):
            for z,span in ((9.51,3.19),(3.79,3.33)):
                a.rod((58.02,y+t*span,z),(58.147,y+t*span,z),.013,k['灰框'],8)
        a.rod((58.147,y-3.23,9.51),(58.147,y+3.23,9.51),.021,k['灰框'])
        _drape(a,k,58.154,y-3.12,y+3.12,6.25,9.50)
        a.rod((58.147,y-3.40,3.79),(58.147,y+3.40,3.79),.021,k['灰框'])
        _drape(a,k,58.154,y-3.31,y-2.08+.41*(i%3),1.684,3.78)
        _drape(a,k,58.154,y+2.17-.43*(i%2),y+3.31,1.684,3.78)
    # 四段高位帘布作为内饰独立保留。背后的外墙仍沿用三组旧北窗。
    for x in (68.75,73.55,78.35,83.15):
        for t in (-1,1):
            a.rod((x+t*2.16,239.55,8.185),(x+t*2.16,239.74,8.185),.013,k['灰框'],8)
        a.rod((x-2.21,239.55,8.185),(x+2.21,239.55,8.185),.023,k['灰框'])
        _drape(a,k,239.55,x-2.03,x+2.03,6.22,8.17,True)
    for x in (66.865,73.278,79.69):
        for t in (-1,1):
            a.rod((x+t*2.26,239.55,5.31),(x+t*2.26,239.82,5.31),.013,k['灰框'],8)
        a.rod((x-2.28,239.55,5.31),(x+2.28,239.55,5.31),.021,k['灰框'])
        for u,v in ((-2.23,-1.41),(1.46,2.23)):
            _drape(a,k,239.55,x+u,x+v,1.14,5.29,True)
    b.add('内墙陈设','双层褶帘与帘杆',a,(58.,218.,1.))
    a = Shape()
    for y in (211.9,217.20,219.3):
        for z in (4.07,5.82):
            a.box(58.18,y,z,.32,.079,.086,k['接口'])
    a.box(58.424,215.54,4.925,.168,8.23,3.534,k['灰框'])
    a.box(58.518,215.54,4.925,.020,8.092,3.409,k['屏面'])
    b.add('内墙陈设','长边黑屏和背撑',a,(58.4,215.54,4.925))


def _roof_bracing(b):
    k = b.col
    a = Shape()
    def height(x):
        return 13.46-1.83*((x-73.985)/15.825)**2
    xs = [58.36+31.25*i/12 for i in range(13)]
    for y in TRUSS:
        for x,X in zip(xs,xs[1:]):
            # 下弦正下方发挥吊挂作用，桁架两侧上弦向内收于屋面内。
            m = (x+X)/2
            for u in (-.33,.33):
                a.rod((x,y+u,height(x)-.235),(X,y+u,height(X)-.235),.062,k['钢架'])
                for p in (x,X):
                    a.rod((p,y,height(p)-1.361),(m,y+u,height(m)-.247),.036,k['钢架'],8)
            a.rod((x,y,height(x)-1.361),(X,y,height(X)-1.361),.067,k['钢架'])
        for x in xs:
            a.rod((x,y-.33,height(x)-.235),(x,y+.33,height(x)-.235),.046,k['钢架'],8)
        for x,X in [(58.02,58.68),(89.29,89.6)]:
            a.box((x+X)/2,y,10.37,X-x,.65,.19,k['钢架'])
    for x,X in [(58.02,58.68),(89.29,89.6)]:
        _block(a,x,X,181.7,239.70,9.78,10.275,k['米灰内墙'])
    for x in xs:
        z = height(x)-.322
        # 横跨采光井的上部系杆按井口中断。
        lo = TRUSS[0]-.33
        for y in _CENTRES:
            if 64.62<x<83.22:
                a.rod((x,lo,z),(x,y-.659,z),.032,k['接口'],8)
                lo = y+.659
        a.rod((x,lo,z),(x,TRUSS[-1]+.33,z),.032,k['接口'],8)
    b.add('拱下结构','弧形双上弦桁架与系杆',a,(74.,210.,11.))


def _ceiling(b):
    k = b.col
    tubes,outlets,lighting = Shape(),Shape(),Shape()
    for side in (-1,1):
        x = 73.985+side*14.36
        tubes.box(x,210.10,9.774,1.037,56.54,.812,k['银管'])
        for i in range(19):
            y = 183.10+i*3.
            tubes.box(x,y,9.774,1.059,.042,.839,k['接口'])
            tubes.box(x-side*.52,y+.46,9.756,.019,.67,.177,k['孔隙'])
    n = 0
    for y in TRUSS:
        tubes.box(73.985,y,9.568,27.70,.653,.483,k['银管'])
        for i in range(17):
            x = 60.80+i*1.648
            tubes.box(x,y,9.568,.038,.672,.505,k['接口'])
            for delta in (-.22,.22):
                for side in (-1,1):
                    tubes.rod((x+delta,y+side*.3265,9.568),(x+delta,y+side*.333,9.568),
                              .034,k['接口'],8)
            if i%2==0:
                arch = 13.46-1.83*((x-73.985)/15.825)**2
                tubes.rod((x,y,9.8095),(x,y,arch-1.366),.014,k['接口'],8)
        # 风管上下错列短支管。圆口含颈管、收放边、内圈与中心格栅。
        for j,x in enumerate((61.89,66.59,71.29,76.68,81.38,86.08)):
            v = y+(-.886 if j%2 and y>183. else .886)
            tubes.box(x,(v+y)/2+.026*(1 if v>y else -1),9.556,.57,.285,.23,k['银管'])
            tubes.box(x,v,9.556,.573,.549,.23,k['银管'])
            outlets.rod((x,v,9.347),(x,v,9.441),.228,k['灰框'],16)
            outlets.rod((x,v,9.055),(x,v,9.347),.199,k['灯盘'],20)
            outlets.rod((x,v,9.012),(x,v,9.055),.277,k['灯盘'],20,.201)
            outlets.rod((x,v,8.997),(x,v,9.012),.217,k['接口'],20)
            outlets.rod((x,v,8.983),(x,v,8.997),.154,k['灯盘'],20)
            outlets.rod((x,v,8.973),(x,v,8.983),.095,k['孔隙'],16)
            for off in (-.06,-.03,0,.03,.06):
                h = (.095**2-off**2)**.5
                outlets.box(x,v+off,8.967,h*2,.007,.012,k['钢架'])
            n += 1
        for x in (60.67,87.30):
            for u in (-.083,.083):
                lighting.rod((x+u,y,9.3265),(x+u,y,8.989),.008,k['接口'],6)
            lighting.box(x,y,8.934,.273,.337,.11,k['接口'])
            for u in (-.105,0.,.105):
                lighting.box(x,y+u,8.872,.218,.076,.014,k['灯盘'])
    for name,a in [('两侧干管和横向支管',tubes),('吊式散流口与内格栅',outlets),
                   ('两侧悬吊矩形灯盘',lighting)]:
        b.add('拱下结构',name,a,(74.,210.,9.))
    return n


def _view(b):
    s = b.scene
    if any(m.frame==INSPECT for m in s.timeline_markers):
        raise ValueError('请先复核室内机位占用')
    # 只添加检查视角，不更改照明、输出设置、旧外景机位或历史内景。
    data = d.cameras.new(VIEW)
    o = d.objects.new(VIEW,data)
    s.collection.children['J0·31 | 校核机位'].objects.link(o)
    o.location = (86.2,189.2,MAT+1.68)
    o.rotation_euler = Vector((-.447,.894,.031)).to_track_quat('-Z','Y').to_euler()
    data.lens = 27.1
    data.sensor_width = 36.
    data.clip_end = 600.
    old = {m.frame:m.camera.name for m in s.timeline_markers if m.camera and m.frame in (151,161)}
    s.timeline_markers.new('156 · 原泳馆现况球场',frame=INSPECT).camera = o
    s['复原说明'] = ('五处原室内按原点衔接，另补原游泳馆现况的活动球场。'
                  '场线相对位置按透视估计。历史池见 34、36 和 32 的历史剖面。')
    s['快捷操作'] = s['快捷操作'].replace('151 为泳馆南立面，161 屋顶。','151 为泳馆南立面，156 室内场地，161 屋顶。')
    s['场馆沿革'] = '原泳馆可见羽毛球场和其他活动网架。地面以下的原池处理与未入镜的分区待核。'
    s['HZ2_选择'] = '仅 31 可进入现况球场。短边四段高位帘布与背后三组原北窗的对应关系待复核。'
    b.record('机位',o)
    return old


def apply():
    if bpy.context.scene!=scene('01') or d.collections.get(HULL):
        raise RuntimeError('请在现况 31 外景完成后，从 01 执行一次')
    b = _Build(activate('31'))
    _envelope(b)
    _entrance(b)
    _skylights(b)
    _floor(b)
    _fixtures(b)
    _walls(b)
    _roof_bracing(b)
    outlets = _ceiling(b)
    retained = _view(b)
    bpy.context.view_layer.update()
    result = dict(groups=b.labels,collections=[HULL,INSIDE],retained_views=retained,
                  removed_from_31=[n for g in b.labels.values() for n in g['before']],
                  added_to_31=[n for g in b.labels.values() for n in g['after']],
                  centres={'x':LANES,'y':ROWS},deck=DECK,mat=MAT,
                  mobile_double_nets=5,far_net=1,estimated_diffusers=outlets,
                  estimated_truss_y=TRUSS,skylight_y=_CENTRES,view=VIEW,frame=INSPECT,
                  caveat='六片场线按网柱与可见白线补齐。近排西端网具未见，不添加。其他区域保持可复核。')
    activate('01')
    return result


def _tree(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
                                [tuple(f.vertices) for f in o.data.polygons])


def verify():
    """检查重开后的场地、投影洞口、通行和场景隔离。"""
    current = bpy.context.scene
    s = activate('31')
    try:
        roots = s.collection.children[OUTER].children
        if HULL not in roots or ORIGINAL in roots or INSIDE not in s.collection.children:
            raise ValueError('现况场地集合不独立')
        for name in (WALL,ENTRY,ROOF,GLASS,*WEST,*NORTH):
            if name in s.objects or name not in scene('01').objects:
                raise ValueError('外景切换错误 '+name)
        for n in ('01','32','34','36'):
            if any(o.name.startswith(PREFIX) for o in scene(n).objects):
                raise ValueError('现况误入非本场景 '+n)
        items = [o for o in d.objects if o.name.startswith(PREFIX)]
        if not items or any(set(o.users_scene)!={s} for o in items):
            raise ValueError('检查新物体的场景归属')
        saved = s.frame_current
        for frame in (151,156,161):
            cameras = [m.camera for m in s.timeline_markers if m.frame==frame and m.camera]
            s.frame_set(frame)
            if len(cameras)!=1 or s.camera!=cameras[0] or (frame==156 and s.camera.name!=VIEW):
                raise ValueError(('机位错误',frame))
        s.frame_set(saved)
        surfaces = {o.name:_tree(o) for o in (*d.collections[HULL].all_objects,*d.collections[INSIDE].all_objects)
                    if o.type=='MESH'}
        def clear(origin, direction, dist, ignore=()):
            for name,tree in surfaces.items():
                if name in ignore:
                    continue
                hit = tree.ray_cast(Vector(origin),Vector(direction),dist)
                if hit[0] is not None:
                    raise ValueError(('泳馆净空不足',name,origin,direction,dist,round(hit[-1],5)))
        entries = 0
        for i in range(7):
            for z in (.32,.88,1.41,1.94,2.31):
                clear((57.1,192.475+.22*i,z),(1,0,0),4.2)
                entries += 1
        # 右侧的黄条及平地应连续，另从南端检查横向通道。
        for z in (.34,1.08,1.96):
            clear((86.2,186.5,z),(0,1,0),50.)
            clear((59.2,188.6,z),(1,0,0),28.)
        floor = surfaces[PREFIX+'石面步道与孔雀绿地胶']
        paint = surfaces[PREFIX+'双打边线和单打发球区']
        marks = 0
        for x in LANES:
            for y in ROWS:
                for dx in (-3.03,-2.57,2.57,3.03):
                    for dy in (-6.68,-5.92,-2.,.24,2.,5.92,6.68):
                        p = Vector((x+dx,y+dy,1.))
                        for tree,h in ((floor,MAT),(paint,MAT+.0026)):
                            hit = tree.ray_cast(p,Vector((0,0,-1)),1.)[0]
                            if hit is None or abs(hit.z-h)>.0001:
                                raise ValueError(('场地标线或地坪断开',x,y,dx,dy))
                        clear((x+dx,y+dy,1.94),(0,0,1),6.5)
                        marks += 1
        lights = 0
        for y in _CENTRES:
            for x in (65.11,70.06,73.89,78.79,82.35):
                ray = (x,y,12.5)
                cover = PREFIX+'八组可透光罩'
                clear(ray,(0,0,1),2.,(cover,))
                if surfaces[cover].ray_cast(Vector(ray),Vector((0,0,1)),2.)[0] is None:
                    raise ValueError(('缺采光罩',x,y))
                lights += 1
        roof = surfaces[PREFIX+'原曲率拱顶和八道采光井']
        outside = _tree(s.objects['J3·泳馆接缝·教师公寓外壳'])
        wall = surfaces[PREFIX+'内墙窗洞及浅色墙脚']
        if any(wall.overlap(surfaces[PREFIX+n]) for n in
                ['吊式散流口与内格栅','两侧干管和横向支管','两侧悬吊矩形灯盘']):
            raise ValueError('吊装设备与内墙相交')
        for o in d.collections[INSIDE].objects:
            if o.type=='MESH' and (surfaces[o.name].overlap(roof) or surfaces[o.name].overlap(outside)):
                raise ValueError(('室内物件触及拱面或教师公寓',o.name))
        return dict(scene='31',new_objects=len(items),entrance_rays=entries,aisle_rays=6,
                    paint_samples=marks,skylight_samples=lights,views=[151,156,161],
                    isolated_to_31=True)
    finally:
        if current!=s:
            bpy.context.window.scene = current
            bpy.context.view_layer.update()
