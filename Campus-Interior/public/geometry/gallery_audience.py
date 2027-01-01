# SPDX-License-Identifier: GPL-3.0-or-later
"""箴华音乐厅，12 月 31 日从舞台和观众席两侧补录的前场。

只在整校场景装独立件及侧墙、台板副本，沿用扇厅坐标和中央七段窄桌。
+X 是观众右手。桌面分段、灯带弧度和高度按旧厅净空及透视估计。
"""
from math import asin, atan, cos, sin
from mathutils import Matrix, Vector
from kit import Shape, scene, d
from auditorium import loc, local, O, U, WIDTH, REAR, DEPTH
from stage_details import _arc, _wing, GRID, FLOOR, BLACK, METAL, BOARD, STEEL
from survey_parts import require, place, transform, tree, grain, clone, on_master, cut_components
from gallery_cases import splice
from gallery_fittings import TAG, finish

OLD_DECK = 'J5·台口·浅木台唇和双侧踏步'
PLATFORM = TAG+'台唇及两侧五级踏步'
OLD_WALL = '29 西南 · 放射墙与五扇窄窗'
TARGET_WALL = TAG+'西南五窗内衬和前排木门'
PANELS = '音乐厅波纹墙'
WAVES = ('西南侧墙波浪木带','东北侧墙波浪木带')
DOOR = 19.4
ANGLE = atan((WIDTH-REAR)/DEPTH)
DESKS = '音乐厅首排'
LIGHTS = '音乐厅弧灯'
SLOTS = '音乐厅侧屏'
POTS = '音乐厅临时盆栽'
CENTER = '首排中桌连续浅木面'
SIDES = ('首排左区浅木窄桌','首排右区浅木窄桌')
GLASS = ('左翼弧屏下的反光横槽','右翼弧屏下的反光横槽')
RIG = '前场弧形浅槽和吊点'
FLOODS = '前场十六盏带遮扉方灯'
PLANTS = ('台唇前白盆绿植','右屏下黑盆花叶')
MATTE = '箴华方灯柔光片'
TINT = '箴华槽内反光面'
RIM = '箴华槽口亮边'
GROUND = .8844
HEIGHT = 1.6419
CY = 57.76148
CENTRE_R = 39.75794
END_R = 39.862
STEP = .0290005
PITCH = 1.105
Z_LAMP = 5.56
PETALS = (-1.081,-.863,-.522,-.19,.19,.438,.813,1.17,1.57,1.95)


def _mount(st,group,name,g,note):
    g.verts = [loc(*p) for p in g.verts]
    return st.add(group,name,g,note='12 月 31 日 · 箴华音乐厅。'+note)


def _loft(g,rows,mat,smooth=()):
    # 横截面绕行进方向为正向，端点封闭。亮边和玻璃用连续的曲面。
    n = len(rows[0])
    end = n*(len(rows)-1)
    faces = []
    for i in range(0,end,n):
        for j in range(n):
            a,b = i+j,i+(j+1)%n
            faces.append((a,b,b+n,a+n))
    faces.extend([tuple(reversed(range(n))),tuple(range(end,end+n))])
    g.solid([p for row in rows for p in row],faces,mat,
            {i for i in range(end) if i%n in smooth})


def _band(g,plan,a,b,profile,mat,n=32,smooth=(1,3)):
    rows = [[(*plan(a+(b-a)*i/n,y),z) for y,z in profile] for i in range(n+1)]
    _loft(g,rows,mat,smooth)


def _rect(y,Y,z,Z):
    return [(y,z),(Y,z),(Y,Z),(y,Z)]


def _table(g,side):
    center = side==0
    radius = CENTRE_R if center else END_R
    def plan(a,d):
        return (radius-d)*sin(a),CY-(radius-d)*cos(a)
    if center:
        a,b = -3.5*STEP,3.5*STEP
        count = 7
        rear,front = .181,.190
    else:
        # 侧桌比中桌浅，外端让开旧台阶，后缘仍在椅垫之前。
        a,b = sorted(side*asin(x/radius) for x in (5.69,9.56))
        count = 4
        rear,front = .116,.144
    step = (b-a)/count
    for i in range(count):
        angle = a+i*step
        lo,hi = angle+.0014/radius,angle+step-.0014/radius
        _band(g,plan,lo,hi,_rect(rear,front,.918,1.59855),BOARD,8)
        _band(g,plan,lo,hi,_rect(rear-.0002,front-.004,GROUND,.9178),METAL,8)
        if center:
            continue
        # 实拍能看见窄浅木边、下沉踢脚和封闭端板。桌下支承按原桌推定。
        _band(g,plan,lo,hi,[(-.148,1.5989),(.148,1.5989),(.150,1.6009),
                            (.150,HEIGHT-.003),(.147,HEIGHT),(-.147,HEIGHT),
                            (-.150,HEIGHT-.003),(-.150,1.6009)],
              '室内 · 面枫x',8,(2,6))
        for sign in (-1,1):
            foot = angle+step*.5+sign*(step*.5-.105/radius)
            s = Shape()
            s.box(0.,-.009,.9009,.090,.242,.033,METAL)
            s.box(0.,-.009,1.2581,.068,.219,.681,'室内 · 漆桐z')
            splice(g,transform(s,place(*plan(foot,0.),0.,foot)))
    if not center:
        for edge,sign in ((a,1),(b,-1)):
            lo,hi = sorted(edge+sign*x/radius for x in (.004,.029))
            _band(g,plan,lo,hi,_rect(-.143,.1155,.918,1.59855),BOARD,1)
            _band(g,plan,lo,hi,_rect(-.125,.115,GROUND,.9178),METAL,1)


def _screens(g,side):
    # 横槽前沿单独成片，保留原格条。窗框与原有两道银灰嵌条错开深度。
    def plan(t,d0):
        return _wing(side,t*side,d0)
    glass = finish(TINT,(.011,.012,.013),.093,.43)
    rim = finish(RIM,(.695,.613,.474),.255,.34)
    _band(g,plan,-1.177,1.177,_rect(.010,.020,2.683,2.9465),glass,48)
    _band(g,plan,-1.178,1.178,_rect(-.003,.0035,2.965,2.991),BLACK)
    for z in (2.956,3.0):
        _band(g,plan,-1.208,1.208,
              [(-.021,z-.009),(-.008,z-.009),(-.008,z+.009),
               (-.021,z+.009),(-.023,z+.007),(-.023,z-.007)],rim,40,(5,))
    for s in (-1,1):
        a,b = sorted((s*1.166,s*1.177))
        _band(g,plan,a,b,_rect(.002,.0095,2.683,2.9465),BLACK,1)


def _line(x):
    return 14.54+.0305*x*x


def _rig(g):
    # 原斜吊顶底下的白色水平压边止于头道红幕前，拱起的暗缝内布灯。
    white = '室内 · 乳灰'
    def channel(x,y):
        return x,_line(x)+y
    def fascia(x,t):
        a,b = _line(x)+.382,_arc(x,0)-.235
        return x,a+t*(b-a)
    _band(g,channel,-9.014,9.014,
          [(-.694,5.787),(-.589,5.787),(-.589,5.839),(.38,5.839),
           (.38,5.929),(-.694,5.929)],white,88,(1,3,5))
    _band(g,fascia,-9.014,9.014,_rect(0.,1.,5.839,5.929),white,88)
    _band(g,channel,-8.88,8.88,_rect(-.532,-.101,5.809,5.838),white,88)
    _band(g,channel,-8.75,8.75,_rect(-.089,.039,5.813,5.838),BLACK,88)
    # 吊杆上端取原斜顶或反射板下的第一个受力点，避开其下的旧筒灯。
    a,b = U
    basis = Matrix(((a,-b,0.,O[0]),(b,a,0.,O[1]),(0.,0.,1.,0.),(0.,0.,0.,1.)))
    names = (GRID,'29 浅木顶面 · 内嵌铝线与侧光槽','29 平行反射板与白色筒灯')
    ceiling = tree([scene('31').objects[name] for name in names],basis)
    for sign in (-1,1):
        for x in (sign*2.54,sign*5.71,sign*8.52):
            for y in (_line(x)-.161,_arc(x,0)-.91):
                hits = [ceiling.ray_cast((x+i,y+j,5.931),(0.,0.,1.),3.5)[0]
                        for i,j in ((.015,0.),(-.015,0.),(0.,.015),(0.,-.015))]
                require(all(p is not None for p in hits),'箴华灯槽吊点')
                h = min(p.z for p in hits)
                require(h>6.05,'箴华吊顶位置')
                g.rod((x,y,5.929),(x,y,h-.001),.013,METAL,8)
                g.box(x,y,5.943,.098,.079,.026,STEEL)


def _lamp(g,index):
    # 从舞台回望，从画面左到右编号。第十盏可见更长的黑色上下遮扉。
    x = (7.5-index)*PITCH
    extra = index==9
    angle = .605 if extra else .259
    pivot = place(x,_line(x),Z_LAMP,atan(.061*x))
    bracket = Shape()
    bracket.box(0.,-.026,.244,.166,.098,.017,METAL)
    bracket.box(0.,-.026,.217,.043,.049,.037,BLACK)
    bracket.box(0.,-.026,.186,.518,.05,.022,METAL)
    for sign in (-1,1):
        bracket.box(sign*.251,-.026,.077,.016,.05,.195,METAL)
        bracket.rod((sign*.231,-.026,0.),(sign*.268,-.026,0.),.016,STEEL,10)
    splice(g,transform(bracket,pivot))
    h = Shape()
    h.box(0.,-.08,0.,.465,.158,.25,BLACK)
    h.box(0.,.004,0.,.441,.009,.224,finish(MATTE,(.72,.715,.646),.338,.07))
    h.box(0.,-.164,0.,.398,.01,.194,METAL)
    for sign in (-1,1):
        # 黑色折边和朝外张开的侧扉。
        h.box(sign*.226,.004,0.,.009,.009,.226,METAL)
        a,b = sorted((sign*.241,sign*.248))
        z = .111
        h.shell([(a,.01,-z),(b,.01,-z),(b+sign*.052,.13,-z-.022),
                 (a+sign*.052,.13,-z-.022)],
                [(a,.01,z),(b,.01,z),(b+sign*.052,.13,z+.022),
                 (a+sign*.052,.13,z+.022)],BLACK)
    for sign in (-1,1):
        edge = .161 if sign<0 else (.125 if extra else .031)
        z = sign*.119
        q = [(0.,z-.004),(edge,z-.004+sign*.017),
             (edge,z+.004+sign*.017),(0.,z+.004)]
        _loft(h,[[(j,y,u) for y,u in q] for j in (-.237,.237)],BLACK)
    splice(g,transform(h,pivot@Matrix.Rotation(-angle,4,'X')))


def _wall(side,t,d0,z):
    # t 从后园沿侧墙向舞台，d0 沿法线向厅内。
    a,b = cos(ANGLE),sin(ANGLE)
    return side*(WIDTH-t*b-d0*a),t*a-d0*b,z


def _station(side,p):
    x,y,z = local(p)
    a,b = cos(ANGLE),sin(ANGLE)
    return y*a-(x*side-WIDTH)*b,-(x*side-WIDTH)*a-y*b,z


def _door(o,side):
    # 只移前门和门标。原来是贴墙的闭门，背后并没有通往门厅的开口。
    # 按旧阶最上一个相邻板缝标高定位。后门、高窗和吸声条不随动。
    m = o.data
    require(len(m.vertices)==8824 and m.users==1,o.name)
    world = o.matrix_world
    inv = world.inverted()
    for k in range(8720,8824):
        v = m.vertices[k]
        t,y,z = _station(side,world@v.co)
        require(14.325<t<16.030 and .395<y<.614 and 1.209<z<3.736,o.name)
        t += DOOR-15.1774
        depth = y
        y = .3496+.281*(y-.3954)
        z -= .2044
        if 8736<=k<8768 or 8776<=k<8808:
            y = .409+.66*(depth-.6014)
            z = 2.105+.29*(z-2.1144)
        v.co = inv@Vector(loc(*_wall(side,t,y,z)))
    # 隔离材质槽，不改共享木饰面的颜色。
    ix = len(m.materials)
    m.materials.append(finish('箴华前门浅榉',(.572,.321,.147),.415))
    for face in m.polygons:
        k = face.vertices[0]
        if 8728<=k<8736 or 8768<=k<8776:
            face.material_index = ix
    m.update()
    o['HZ2_前排门'] = '双侧门据连续回拍移近台阶，内衬保留。门芯合拢，门后去向和踏步连接不作推断。'


def _local_copies():
    import gallery_east as east
    sc = scene('31')
    inner = sc.objects[east.INNER]
    require(list(inner.users_scene)==[sc] and east.LINING not in sc.objects,
            '请在东北内衬分离后安装前场')
    for name in (OLD_DECK,OLD_WALL):
        require(all(scene(k).objects[name]==sc.objects[name] for k in ('29','33')),name)
    west = clone(OLD_WALL,TARGET_WALL)
    deck = clone(OLD_DECK,PLATFORM)
    # 两侧各为两根立柱、一根扶手。保持原平台、五级踏步、铜鼻和走道灯。
    cut_components(deck,[*range(6156,6248),*range(6376,6468)],6468)
    deck['HZ2_依据'] = '两侧木门前未见高扶手。保留原台阶级数和连接面，移除原试排立柱和长杆。'
    on_master({OLD_WALL:west,OLD_DECK:deck},source_scene='29')
    _door(west,-1)
    _door(inner,1)


def _crossing(g,side,a,b,y,Y,z,Z,mat):
    ts = (a,b) if side>0 else (b,a)
    _loft(g,[[_wall(side,t,u,v) for u,v in _rect(y,Y,z,Z)] for t in ts],mat)


# 上、下轮廓分开描，不把投影中的窄腰平移成等宽。标尺为侧屏和门肩。
MAIN_WAVE = (
    (6.31,4.006,4.047),(6.526,3.59,4.19),(7.52,3.31,3.89),(8.33,3.524,4.287),
    (9.48,3.995,5.018),(10.46,4.192,5.291),(11.31,4.045,5.041),
    (12.64,3.344,4.147),(13.76,2.79,3.513),(14.68,2.594,3.301),
    (15.61,2.756,3.362),(16.824,3.349,3.844),(17.911,3.635,4.102),
    (18.603,3.546,3.989),(19.114,3.428,3.802),(19.199,3.557,3.753),(19.212,3.632,3.692),
)
LOW_WAVE = (
    (11.117,2.152,2.357),(11.73,2.109,2.695),(12.27,1.997,2.753),
    (13.13,1.876,2.439),(14.65,1.641,1.976),(15.425,1.533,2.085),
    (16.202,1.428,2.471),(17.014,1.639,3.024),(17.956,2.294,3.418),
    (18.378,2.342,3.346),(18.758,2.225,3.15),
)
CROWN = (
    (13.26,5.781,5.819),(13.978,5.547,5.819),(15.231,4.689,5.819),
    (16.289,4.35,5.819),(17.25,4.386,5.819),(18.625,4.938,5.819),
    (19.422,5.542,5.819),(19.631,5.785,5.819),
)
TAIL = (
    (20.276,2.855,3.027),(20.634,2.476,2.618),
    (21.09,2.057,2.162),(21.632,1.799,1.882),
)


def _spline(values,i,u,j):
    def slope(k):
        a,b = values[k:k+2]
        return (b[j]-a[j])/(b[0]-a[0])
    def derivative(k):
        if not k or k==len(values)-1:
            return slope(0 if not k else k-1)
        a,b = slope(k-1),slope(k)
        return 0. if a*b<=0 else 2.*a*b/(a+b)
    p,q = values[i:i+2]
    w = q[0]-p[0]
    a = p[j]+w*derivative(i)*u
    b = q[j]-w*derivative(i+1)*(1.-u)
    return (1.-u)**2*(a+2.*p[j]*u)+u*u*(b+2.*q[j]*(1.-u))


def _ribbon(g,side,values,mat):
    rows = []
    for i,(p,q) in enumerate(zip(values,values[1:])):
        n = max(4,round((q[0]-p[0])/.09))
        for k in range(0 if not i else 1,n+1):
            u = k/n
            t = p[0]+u*(q[0]-p[0])
            z,Z = (_spline(values,i,u,j) for j in (1,2))
            require(Z-z>.018,'波浪木带厚度')
            rows.append([_wall(side,t,v,h) for v,h in _rect(.337,.348,z,Z)])
    _loft(g,rows if side>0 else rows[::-1],mat,(0,2))


# 取两侧原阶顶的较高值，避开踏鼻。侧窗帘及分格沿用各侧现状。
RISERS = (
    (6.523,2.62),(7.18,2.49),(8.075,2.361),(8.97,2.233),(9.87,2.106),
    (11.2,1.98),(12.093,1.855),(12.99,1.731),(13.89,1.608),
    (14.78,1.486),(15.68,1.365),(16.578,1.245),(17.473,1.126),
    (18.37,1.008),(19.274,.889),
)


def _cornice(g,side):
    # 弧灯的侧向白色回边贴到上片木饰面，压低至旧侧顶板下方。
    a,b = cos(ANGLE),sin(ANGLE)
    def plan(y,u):
        outer = WIDTH-(.349+y*b)/a
        inner = 9.016+.272*max(0.,16.325-y)**2
        return side*(outer+u*(inner-outer)),y
    white = '室内 · 乳灰'
    _band(g,plan,*(12.73,19.946)[::side],_rect(0.,1.,5.821,5.876),white,64)
    _band(g,plan,*(12.756,16.431)[::side],_rect(.895,1.,5.787,5.82),white,33)


def _wavewall(g,side):
    _cornice(g,side)
    gray = finish('箴华象牙白吸声面',(.618,.621,.584),.763)
    wood = finish('箴华波浪木饰面',(.308,.148,.078),.51)
    grain(wood,scale=61.,depth=.00045,strength=.079,stretch=(1.4,1.4,.154))
    if side<0:
        sills = ((6.523,4.684),(8.472,5.324),(10.843,6.305),(13.423,7.761))
    else:
        sills = ((6.523,4.956),(8.322,6.026),(10.435,6.871),(12.562,7.761))
    stations = sorted({t for t,h in RISERS+sills}|{24.641})
    for a,b in zip(stations,stations[1:]):
        z = next(h for t,h in reversed(RISERS) if t<=a)
        Z = next(h for t,h in reversed(sills) if t<=a)
        _crossing(g,side,a,b,.331,.3365,z,Z,gray)
    for values in (MAIN_WAVE,LOW_WAVE,CROWN):
        _ribbon(g,side,values,wood)
    _ribbon(g,side,TAIL,finish('箴华门旁白嵌边',(.838,.823,.781),.415))

    # 旧门的正面保持关闭，附加浅色门套、灯牌托和中缝。另一侧未作假通道。
    def trim(a,b,y,Y,z,Z,mat):
        _crossing(g,side,DOOR+a,DOOR+b,y,Y,z,Z,mat)
    casing = finish('箴华门楣亮木边',(.513,.307,.149),.454)
    for s in (-1,1):
        a,b = sorted((s*.797,s*.853))
        trim(a,b,.3867,.396,1.006,3.207,casing)
    trim(-.853,.853,.3867,.396,3.208,3.298,casing)
    trim(-.173,.173,.337,.377,3.408,3.504,METAL)
    trim(-.152,.152,.396,.399,3.432,3.49,
         finish('箴华前门绿灯',(.013,.720,.276),.28,glow=3.7))
    # 两处门端均能看到短把手。旧竖把手压短后用两个圆座接回门芯。
    for t in (DOOR-.0546,DOOR+.0547):
        for z in (2.052,2.158):
            g.rod(_wall(side,t,.3956,z),_wall(side,t,.4008,z),.011,STEEL,10)
    if side<0:
        trim(.462,.738,.3963,.399,2.835,3.035,
             finish('箴华门角浅色标贴',(.606,.396,.332),.695))


def _lining_check(sc):
    import gallery_east as east
    import numpy as np

    def points(o):
        vertices = np.empty((len(o.data.vertices),3),'f')
        o.data.vertices.foreach_get('co',vertices.ravel())
        return vertices

    sight_lines = 0
    for original,name in ((OLD_DECK,PLATFORM),(OLD_WALL,TARGET_WALL),
                          (east.LINING,east.INNER)):
        src = scene('29').objects[original]
        dst = sc.objects[name]
        require(src==scene('33').objects[original] and original not in sc.objects
                and list(dst.users_scene)==[sc] and dst.data!=src.data,name)
        # 未激活的原场景重开时，matrix_world 尚未求值。
        require(dst.parent==src.parent and dst.matrix_parent_inverse==src.matrix_parent_inverse
                and dst.matrix_basis==src.matrix_basis,name)
        p,q = points(src),points(dst)
        if name==PLATFORM:
            require(len(p)==6468 and len(q)==6284 and
                    np.array_equal(np.vstack((p[:6156],p[6248:6376])),q),name)
            require(list(dst.data.materials)==list(src.data.materials),name)
            # 复件上的每张面保持原材质，除两组杆件外不丢台板和鼻口。
            source = [f.material_index for f in src.data.polygons
                      if f.vertices[0]<6156 or 6248<=f.vertices[0]<6376]
            require(source==[f.material_index for f in dst.data.polygons],name)
            continue
        side = -1 if name==TARGET_WALL else 1
        k = 0 if side<0 else 7528
        require(len(p)==len(q)==8824 and np.array_equal(p[k:8720],q[k:8720]),name)
        pts = np.array([_station(side,dst.matrix_world@v.co) for v in dst.data.vertices[8720:]])
        require(abs((pts[:,0].max()+pts[:,0].min())*.5-DOOR)<.001
                and abs(pts[:,2].min()-1.0054)<.001 and pts[:,1].max()<.418,name)
        # 高窗按各自内衬的实体窗框和帘布范围取样，含东北侧已改动的窗位。
        wave = sc.objects[TAG+WAVES[1 if side>0 else 0]]
        cover = tree([wave],Matrix.Identity(4))
        model = np.array(dst.matrix_world)
        for i in range(5):
            start = 512+1400*i
            v = q[start:start+1376]@model[:3,:3].T+model[:3,3]
            x,y = (v[:,0]-O[0])*U[0]+(v[:,1]-O[1])*U[1],(v[:,1]-O[1])*U[0]-(v[:,0]-O[0])*U[1]
            t = y*cos(ANGLE)-(x*side-WIDTH)*sin(ANGLE)
            for u in np.linspace(t.min()+.08,t.max()-.08,5):
                for z in np.linspace(v[:,2].min()+.073,v[:,2].max()-.17,8):
                    a,b = (Vector(loc(*_wall(side,u,d0,z))) for d0 in (1.61,-.45))
                    require(cover.ray_cast(a,b-a,(b-a).length)[0] is None,'侧墙内衬挡窗')
                    sight_lines += 1
    return dict(stage_vertices=6284,window_rays=sight_lines,unchanged_stage_steps=10,rail_parts_removed=6,
                door_station_m=DOOR,closed_front_doors=2)


def _leaf(g,origin,a,length,width,rise,arch,mat):
    # 略拱的叶脊连到尖端，两面闭合。相位只由盆号和叶序决定。
    x,y,z = origin
    u,v = cos(a),sin(a)
    rows = []
    for t,spread in ((0.,.14),(.31,.94),(.59,1.),(.82,.61),(1.,.038)):
        h = z+rise*t+arch*4.*t*(1.-t)
        w = width*spread
        rows.append([(x+u*t*length-v*q,y+v*t*length+u*q,h+dh)
                     for q,dh in ((0.,-.002),(w,0.),(0.,.19*w+.001),(-w,0.))])
    _loft(g,rows,mat,(0,1,2,3))


def _pot(g,x,y,z,i,dark):
    scale = (.84 if dark else 1.)*(1.+.057*sin(i*2.911))
    h = scale*.189
    body = (finish('箴华盆沿墨釉',(.012,.018,.016),.315) if dark else
            finish('箴华盆沿象牙',(.751,.712,.609),.329))
    # 独立盆沿、土和灰底圈。
    def layer(start,end,r,s,m):
        g.rod((x,y,z+h*start),(x,y,z+h*end),r*scale,m,16,s*scale)
    layer(0.,.061,.075,.076,body)
    layer(.061,.891,.081,.114,body)
    layer(.891,.982,.119,.119,body)
    layer(.982,1.,.109,.109,finish('箴华盆土',(.039,.021,.012),.97))
    if dark:
        layer(.523,.66,.102,.107,finish('箴华盆身灰线',(.174,.142,.106),.39))
    leaf = [finish('箴华叶'+str(j),rgb,.389) for j,rgb in enumerate(
            ((.012,.092,.021),(.043,.206,.038),(.016,.121,.037),(.081,.243,.025)))]
    stem = finish('箴华绿梗',(.047,.155,.027),.543)
    for j in range(12):
        a = 2.39996*j+.8657*i
        rise = .036+.026*(j%4)+.012*cos(a)
        spread = .047-.007*(j%4)
        p = (x+cos(a)*spread,y+sin(a)*spread,z+h+rise)
        g.rod((x+.011*cos(a),y+.011*sin(a),z+h),p,.0037,stem,5,.0021)
        _leaf(g,p,a,.116+.021*sin(3.*a),.034+.011*sin(1.8*a),
              .024+.031*(j%4)+.03*sin(a*i),.032+.014*cos(a),leaf[(i+j)%4])
    if dark or i in (0,22):
        for j in range(3):
            a = 2.0944*j+1.722*i
            p = (x+.051*cos(a),y+.051*sin(a),z+h+.177+.023*cos(a))
            g.rod((x,y,z+h),p,.0027,stem,5)
            _leaf(g,p,a,.054,.023,.051,.013,
                  finish('箴华花苞',(.436,.021,.024),.315))
            g.rod(p,(p[0]-.012*cos(a),p[1]-.012*sin(a),p[2]+.038),.0037,
                  finish('箴华花芯',(.784,.456,.079),.45),6,.002)


def install(st):
    _local_copies()
    for side,name in zip((-1,1),WAVES):
        g = Shape()
        _wavewall(g,side)
        _mount(st,PANELS,name,g,'两侧起伏木饰带、前门门套与灯牌。轮廓据回拍估位，后段按窗下净高收头。')
    for side,name in zip((-1,0,1),(SIDES[0],CENTER,SIDES[1])):
        g = Shape()
        _table(g,side)
        _mount(st,DESKS,name,g,'首排三段木桌。中段沿用原桌，仅补朝台的封面。两侧宽深、落脚和分格按原座位与台阶估计。')
    for side,name in zip((-1,1),GLASS):
        g = Shape()
        _screens(g,side)
        _mount(st,SLOTS,name,g,'侧屏下反光深槽、上侧两道亮边。沿用既有墙面曲率，遮盖旧格条，槽内构造未实测。')
    g = Shape()
    _rig(g)
    _mount(st,LIGHTS,RIG,g,'头道帘前白色浅槽。吊杆按现有顶板位置衔接，断面与构造推定。')
    g = Shape()
    for j in range(16):
        _lamp(g,j)
    _mount(st,LIGHTS,FLOODS,g,'回拍连续计数十六盏，第十盏下倾。灯距、曲率和安装高度按原厅近似。保留未通电的面灯。')
    for j,name in enumerate(PLANTS):
        g = Shape()
        if j:
            for i,t in enumerate(PETALS):
                _pot(g,*_wing(1,t,-.224),FLOOR,i,True)
        else:
            for i in range(23):
                x = .379*(i-11)
                _pot(g,x,19.119+.00628*x*x,GROUND,i,False)
        _mount(st,POTS,name,g,'台唇前白盆和右屏下黑盆。可整组隐藏，数量、品种和间距为当次布置示意。')


def verify():
    """读取保存后的网格。核对位置、灯具俯角、条数、落地和场景隔离。"""
    sc = scene('31')

    def points(group,name,mat=None):
        ob = sc.objects[TAG+name]
        col = d.collections[TAG+group]
        require(list(ob.users_scene)==[sc] and list(ob.users_collection)==[col],name)
        require(ob.parent is None and not ob.constraints,name)
        if group!=POTS:
            require(not (ob.hide_render or ob.hide_viewport or col.hide_render or col.hide_viewport),name)
        mesh = ob.data
        ix = range(len(mesh.vertices))
        if mat:
            slot = mesh.materials.find(TAG+mat)
            require(slot>=0,mat)
            ix = sorted({i for p in mesh.polygons if p.material_index==slot for i in p.vertices})
        return [local(ob.matrix_basis@mesh.vertices[i].co) for i in ix]

    for side,name in zip((-1,0,1),(SIDES[0],CENTER,SIDES[1])):
        q = points(DESKS,name)
        if sc.objects[TAG+name].get('HZ2_桌弧'):
            from gallery_seats import check_desk
            check_desk(side,name,q)
            continue
        require(abs(min(z for x,y,z in q)-GROUND)<.001,name)
        if side:
            top = [side*x for x,y,z in q if abs(z-HEIGHT)<.0002]
            require(len(top)==4*9*2 and abs(min(top)-5.69)<.033
                    and abs(max(top)-9.56)<.043,name)
            require(all(abs(((y-CY)**2+x*x)**.5-END_R)<.151 for x,y,z in q),name)
        else:
            require(len(q)==7*2*9*4 and abs(max(x for x,y,z in q)-4.01)<.023,name)
            require(all(.180<CENTRE_R-((y-CY)**2+x*x)**.5<.191 for x,y,z in q),name)
    for side,name in zip((-1,1),GLASS):
        q = points(SLOTS,name,TINT)
        trim = points(SLOTS,name,RIM)
        require(len(q)==49*4 and len(trim)==2*41*6,name)
        for z in (2.956,3.):
            require(sum(abs(h-z)<.010 for x,y,h in trim)==41*6,name)
        for i in range(49):
            a,b = _wing(side,side*1.177*(i/24.-1.),.010)
            require((Vector(q[4*i])-Vector((a,b,2.683))).length<.001,name)

    lamps = points(LIGHTS,FLOODS,MATTE)
    require(len(lamps)==16*8,FLOODS)
    for i in range(16):
        q = lamps[8*i:8*i+8]
        x = PITCH*(7.5-i)
        mid = sum((Vector(p) for p in q),Vector())/8
        require((mid-Vector((x,_line(x),Z_LAMP))).length<.006,FLOODS)
        span = max(p[2] for p in q)-min(p[2] for p in q)
        require(abs(span-(.189 if i==9 else .219))<.002,FLOODS)
    rig = points(LIGHTS,RIG)
    require(abs(min(h for x,y,h in rig)-5.787)<.001 and
            sum(h>6.04 for x,y,h in rig)==12*8,RIG)
    for name,n,z in zip(PLANTS,(23,len(PETALS)),(GROUND,FLOOR)):
        bases = points(POTS,name)
        require(sum(abs(h-z)<.001 for x,y,h in bases)==16*n,name)
    for side,name in zip((-1,1),WAVES):
        q = points(PANELS,name,'箴华波浪木饰面')
        for p in (MAIN_WAVE[4],MAIN_WAVE[8],LOW_WAVE[7],CROWN[3]):
            mark = Vector(_wall(side,p[0],.348,p[2]))
            require(min((mark-Vector(v)).length for v in q)<.001,name)
    return dict(forks=_lining_check(sc),side_tables=2,center_panels=7,luminaires=16,tilted_from_stage_left=10,
                screen_slots=2,metal_strips=4,estimated_planters=[23,len(PETALS)])
