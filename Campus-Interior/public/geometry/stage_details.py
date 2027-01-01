# SPDX-License-Identifier: GPL-3.0-or-later
"""箴华音乐厅，现场两个角度支持的舞台细化。场景 32 仍用旧剖面。

定位沿用扇厅坐标，+X 在观众右侧。屏幕和讲台尺寸由主屏四角、
台唇与跨视角的共同轮廓拟合，只表示估计值。保留未通电的中性屏面。
"""
from math import sin,cos,pi
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from kit import Shape,activate,scene,d,bpy,material,park,trim
from pool_seam import _mesh_parts
from auditorium import loc,local,roof,THICK

PREFIX = 'J5·台口·'
ARCHIVE = 'J5 · 存档 | 箴华舞台原陈设'
MOBILE = 'J5·29 | 讲台和台前返听'
FRAME = '29 镜框 · 深木场墙与大屏'
DRAPE = '29 边幕 · 酒红侧帷及绒质天幕'
GRID = '29 前场 · 铝桁架及吊杆'
LAMP = '29 音响与舞台灯'
DECK = '29 台唇 · 木拼板、弧形围板与细铜条'
PIANO = '29 三角钢琴 · 演出示意'
BENCH = '29 琴凳 · 演出示意'
FLOOR = 1.6994
FACE = '室内 · 舞台屏幕'
VELVET = '室内 · 暗红帘'
BLACK = '室内 · 镀黑'
SEAM = '室内 · 透声黑'
METAL = '室内 · 铁灰'
BOARD = '室内 · 面枫z'
STEEL = '室内 · 拉丝钢'
MAIN = (7.12,2.80)
SIDE = (2.40,1.36)
FRONT = 23.938
SIDE_X,SIDE_Y,TILT = 7.56,21.94,.77
TOP = 5.886
VIEW = PREFIX+'侧向核对'
SOURCE = '舞台两角度近景。沿用原台唇高程和扇厅坐标。'
LIMIT = '尺寸、曲率、开口进深、灯具数量和离地高度按可见关系估计，背面构造未实测。'


def _box(mesh,x,X,y,Y,z,Z,mat):
    mesh.box((x+X)/2,(y+Y)/2,(z+Z)/2,X-x,Y-y,Z-z,mat)


def _piece(mesh,plan,z,Z,mat):
    area = sum(x*y1-y*x1 for (x,y),(x1,y1) in zip(plan,plan[1:]+plan[:1]))
    if area<0:
        plan=plan[::-1]
    mesh.shell([(x,y,z) for x,y in plan],[(x,y,Z)for x,y in plan],mat)


def _profile(mesh,poly,y,Y,mat):
    # 给定 XZ 连续截面，正序为从观众厅看逆时针。
    area = sum(x*z1-x1*z for (x,z),(x1,z1) in zip(poly,poly[1:]+poly[:1]))
    if area>0:
        poly=poly[::-1]
    mesh.shell([(x,y,z)for x,z in poly],[(x,Y,z)for x,z in poly],mat)


class _Build:
    def __init__(self):
        self.s = activate('29')
        self.anchor = self.s.objects[FRAME]
        self.room = self.s.collection.children['内景 29 · 箴华音乐厅']
        self.hall = next(iter(self.anchor.users_collection))
        self.mobile = d.collections.new(MOBILE)
        self.room.children.link(self.mobile)
        self.groups = {}
        self.archived = {}

    def tag(self, key, obj, old=None, note=LIMIT):
        group = self.groups.setdefault(key,dict(before=[],after=[]))
        if old:
            group['before'].append(old)
        group['after'].append(obj.name)
        obj['HZ2_来源'] = SOURCE
        obj['推定'] = note
        return obj

    def retire(self, name):
        # 保留现有舞台对象名，以沿用灯架、外壳和净空校验。
        old = self.s.objects[name]
        old.name = 'J5·旧·'+name[3:].split(' · ')[0]
        self.archived[name] = old.name
        park(old,ARCHIVE)
        return old

    def build(self, key, name, shape, *, replace=False, mobile=False, note=LIMIT):
        shape.verts = [loc(*p) for p in shape.verts]
        # 先沿原舞台集合链接，再切换旧件。后续构件使用替换后的锚点。
        target = PREFIX+name if not replace else PREFIX+'待装'
        obj = shape.finish(target,self.anchor,loc(0.,21.6,FLOOR))
        if replace:
            self.retire(name)
            obj.name=name
            obj.data.name=PREFIX+name[3:].split(' · ')[0]
            if name==FRAME:
                self.anchor = obj
        if mobile:
            self.hall.objects.unlink(obj)
            self.mobile.objects.link(obj)
        return self.tag(key,obj,name if replace else None,note)

    def substitute(self,key,name,tag):
        # 钢琴、琴凳和弧形台板还在场景 32。保留其对象和原数据不动。
        old = self.s.objects[name]
        obj = old.copy()
        obj.data = old.data.copy()
        obj.name = obj.data.name = PREFIX+tag
        group = next(g for g in old.users_collection if g.name in self.room.children)
        group.objects.link(obj)
        group.objects.unlink(old)
        self.archived[name] = old.name
        self.tag(key,obj,name)
        return obj


def _facade(b):
    a = Shape()
    # 后墙厚度沿用底模。浅木板包覆主屏，侧部改为可进入的暗色窄翼。
    _box(a,-10.4755,10.4755,24.207,24.526,.6884,8.1935,SEAM)
    _box(a,-9.81,9.81,24.155,24.207,FLOOR,TOP,BLACK)
    for i in range(10):
        x = -4.35+.87*i
        _box(a,x+.003,x+.867,24.020,24.155,FLOOR,TOP,BOARD)
    _box(a,-4.35,4.35,24.02,24.155,TOP,7.912,SEAM)
    w,h = MAIN
    low = FLOOR+.22
    _box(a,-w/2-.059,w/2+.059,FRONT+.014,24.020,low-.059,low+h+.059,BLACK)
    _box(a,-w/2,w/2,FRONT,FRONT+.014,low,low+h,FACE)
    _box(a,-4.34,4.34,23.987,24.02,FLOOR,FLOOR+.089,'室内 · 米白铝')
    for s in (-1,1):
        a.box(s*4.338,23.876,(TOP+FLOOR)/2,.116,.341,TOP-FLOOR,BLACK)
        a.box(s*6.471,23.667,(TOP+FLOOR)/2,.128,.976,TOP-FLOOR,SEAM)
        a.box(s*5.39,24.131,(TOP+FLOOR)/2,1.979,.048,TOP-FLOOR,SEAM)
        # 门洞内侧可见浅木门套和暗色后场，止于原后墙。
        for x in (4.47,6.34):
            a.box(s*x,23.772,2.822,.079,.058,2.245,BOARD)
        a.box(s*5.405,23.772,3.985,1.948,.058,.081,BOARD)
    b.build('主屏和侧台开口',FRAME,a,replace=True)


def _wing(s,t,d0):
    # 两侧屏面对观众内收，在平面上保留很浅的弯度。
    p = d0+.047*t*t
    return (s*(SIDE_X+t*cos(TILT)+p*sin(TILT)),SIDE_Y-t*sin(TILT)+p*cos(TILT))


def _fan(a,s,t,T,depth,D,z,Z,mat,n=1):
    for j in range(n):
        one,two = t+(T-t)*j/n,t+(T-t)*(j+1)/n
        _piece(a,[_wing(s,i,k) for i,k in ((one,depth),(two,depth),(two,D),(one,D))],z,Z,mat)


def _side_panels(b):
    a = Shape()
    for s in (-1,1):
        w,h = SIDE
        mid = 3.791
        lo,hi = mid-h/2,mid+h/2
        # 预留屏下深色长槽，亮边与格条单做。
        _fan(a,s,-1.56,2.23,.135,.26,FLOOR,TOP,BLACK,38)
        for i in range(5):
            t = -1.56+i*.758
            for z,Z in ((FLOOR,2.677),(2.976,TOP)):
                _fan(a,s,t+.003,t+.755,.005,.135,z,Z,BOARD,8)
        _fan(a,s,-w/2-.043,w/2+.043,-.036,.005,lo-.038,hi+.038,BLACK,28)
        _fan(a,s,-w/2,w/2,-.048,-.036,lo,hi,FACE,28)
        _fan(a,s,-1.18,1.18,.104,.135,2.677,2.976,SEAM,24)
        for z in (2.666,2.948,2.992):
            _fan(a,s,-1.212,1.212,-.007,.004,z,z+.016,STEEL,24)
        for t,T in ((-1.56,-1.18),(1.18,2.23)):
            _fan(a,s,t,T,.005,.135,2.677,2.976,BOARD,10)
        for j in range(19):
            t=-1.156+j*.1278
            _fan(a,s,t,t+.012,.024,.104,2.678,2.975,METAL)
        _fan(a,s,-1.56,2.23,-.013,.005,FLOOR,FLOOR+.083,'室内 · 米白铝',38)
        # 折返墙落在弧形台板边界内。暗翼留在后墙与内侧帘之间。
        ax,ay = _wing(s,2.23,.005)
        bx,by = _wing(s,2.23,.26)
        _piece(a,[(ax,ay),(9.775*s,ay),(9.775*s,24.154),(bx,by)],FLOOR,TOP,BOARD)
        ix,iy = _wing(s,-1.56,.045)
        _piece(a,[(ix,iy),(ix+s*.12,iy),(6.532*s,23.178),(6.414*s,23.178)],FLOOR,TOP,SEAM)
    b.build('两翼转角屏','弯折侧墙及两块弧屏',a)


def _arc(x,band):
    a,k,_,_ = _BANDS[band]
    return a+k*x*x


_BANDS = ((18.10,.0255,9.31,5.283),(20.38,.038,6.59,5.094),(22.39,.032,5.10,4.949))


def _curtain(a,start,end,line,low,high,period,amp):
    # 闭合褶面，上缘与下缘共用同一折线，保持真实厚度。
    count = max(1,round((end-start)/period))*10
    vs=[]
    fs=[]
    for i in range(count+1):
        x=start+(end-start)*i/count
        w=2*pi*i/10
        y=line(x)+amp*(cos(w)+.18*sin(2*w))
        z=low+.007*(1+cos(w))+.002*(1+sin(i*.33))
        vs.extend([(x,y,z),(x,y+.014,z),(x,y+.014,high),(x,y,high)])
    for i in range(0,count*4,4):
        for k in range(4):
            j=(k+1)%4
            fs.append((i+k,i+j,i+j+4,i+k+4))
    fs.extend([(3,2,1,0),(4*count,4*count+1,4*count+2,4*count+3)])
    a.solid(vs,fs,VELVET,[i for i in range(4*count) if i%2==1])


def _velvet(b):
    a = Shape()
    for i,(_,_,size,lo) in enumerate(_BANDS):
        _curtain(a,-size,size,lambda x:_arc(x,i),lo,TOP,.115,.036)
        # 帘面上方独立轨道和吊点跨过台口，避开原吊顶三条反射板。
        for j in range(42):
            x,X = size*(j/21-1),size*((j+1)/21-1)
            a.rod((x,_arc(x,i),TOP-.015),(X,_arc(X,i),TOP-.015),.025,BLACK,8)
        for x in (-size*.88,0.,size*.88):
            y = _arc(x,i)
            a.rod((x,y,TOP-.028),(x,y,8.198),.012,METAL,8)
            a.box(x,y,8.207,.26,.114,.019,BLACK)
    # 侧帷错列，沿观众视角左侧留出可见的上场口。
    for s in (-1,1):
        for x,X,y,amp in [(3.91,4.82,23.527,.106),(4.57,5.033,22.951,.082),
                          (6.194,6.578,22.808,.075)]:
            u,v = sorted((x*s,X*s))
            _curtain(a,u,v,lambda t:y+.032*(abs(t)-x),FLOOR,TOP,.194,amp)
    b.build('弧形前帘和侧帷',DRAPE,a,replace=True)


def _rig(b):
    a = Shape()
    # 与旧听众席顶面衔接，在红色弧边内侧留下黑色格架带。
    for i in range(66):
        x,X = -9.31+18.62*i/66,-9.31+18.62*(i+1)/66
        y,Y = _arc(x,0),_arc(X,0)
        apron = [(x,16.66,7.117),(X,16.66,7.117),(X,Y,TOP),(x,y,TOP)]
        a.shell(apron,[(u,v,h+.094) for u,v,h in apron],'室内 · 乳灰')
        _piece(a,[(x,y),(X,Y),(X,24.151),(x,24.151)],TOP,TOP+.080,SEAM)
    for s in (-1,1):
        _piece(a,[(s*9.31,16.66),(s*10.808,16.66),(s*9.87,24.151),(s*9.31,24.151)],
               TOP,TOP+.08,'室内 · 乳灰')
    for i in range(33):
        x = -9.28+i*.58
        start = _arc(x,0)+.067
        end = min(23.89,29.126-abs(x)) if abs(x)>6.2 else 23.89
        if end>start+.08:
            _box(a,x-.019,x+.019,start,end,TOP-.083,TOP,BLACK)
    for k in range(10):
        y=18.61+k*.565
        u=min(9.27,((y-18.19)/.0255)**.5,max(6.12,29.125-y))
        a.box(0,y,TOP-.105,2*u,.046,.044,METAL)
    # 两道随台口弯折的挂灯横杆。全套构件均低于旧声学反射板下缘。
    for bank,span in ((0,8.10),(1,5.94)):
        for j in range(36):
            x=span*(j/18-1)
            X=span*((j+1)/18-1)
            y,Y=_track(x,bank),_track(X,bank)
            a.rod((x,y,TOP-.192),(X,Y,TOP-.192),.024,METAL,10)
            if j%2==0:
                a.rod((x,y,TOP-.192),(x,y,TOP),.012,BLACK,8)
    for x in (-8.,-5.,-2.,2.,5.,8.):
        for y in (20.36,22.84):
            a.rod((x,y,TOP+.08),(x,y,8.216),.016,METAL,8)
    b.build('黑色格架和挂灯杆',GRID,a,replace=True)


def _track(x,bank):
    return _arc(x,bank)+(1.164 if bank==0 else .867)


def _lamps(b):
    a = Shape()
    diffuser = material('箴华·灯具乳白镜面',(.665,.745,.796),.25,.09)
    for bank,span,n in [(0,7.94,21),(1,5.67,11)]:
        # 每列吊灯通过独立吊点固定于原顶板下缘，绕开反射板。
        for t in (-.906,-.55,.55,.906):
            x = t*span
            y = _track(x,bank)
            a.rod((x,y,TOP-.192),(x,y,8.198),.013,BLACK,8)
            a.box(x,y,8.207,.23,.144,.019,BLACK)
        for i in range(n):
            x = -span+2*span*i/(n-1)
            y = _track(x,bank)
            a.box(x,y,TOP-.221,.044,.079,.102,BLACK)
            if i%3==1:
                a.box(x,y,TOP-.344,.552,.313,.185,BLACK)
                a.box(x,y-.014,TOP-.442,.491,.262,.017,diffuser)
                # 前后遮扉和两片侧扉，底面保留灯口。
                for t in (-1,1):
                    _profile(a,[(x+t*u,TOP-z)for u,z in
                                [(.268,.419),(.351,.561),(.338,.568),(.257,.428)]],
                             y-.157,y+.157,METAL)
                    a.box(x,y+t*.174,TOP-.493,.541,.011,.15,BLACK)
            else:
                for t in (-1,1):
                    a.box(x+t*.113,y,TOP-.363,.017,.05,.204,METAL)
                a.box(x,y,TOP-.268,.237,.05,.017,METAL)
                a.rod((x,y,TOP-.548),(x,y,TOP-.316),.102,BLACK,16)
                a.rod((x,y,TOP-.561),(x,y,TOP-.537),.111,METAL,16)
                for j in range(7):
                    u = x+(.062*cos(pi*j/3) if j<6 else 0.)
                    v = y+(.062*sin(pi*j/3) if j<6 else 0.)
                    a.rod((u,v,TOP-.567),(u,v,TOP-.561),.021,diffuser,8)
    b.build('圆筒灯和带遮扉面灯',LAMP,a,replace=True)


def _piano(b):
    # 母版把演出示意钢琴放在正中。保留 32 的开盖版本，
    # 在新副本上按琴盖平面绕原铰边转平，移除支杆和上翻谱架。
    piano = b.substitute('左侧钢琴与琴凳',PIANO,'侧台钢琴')
    seat = b.substitute('左侧钢琴与琴凳',BENCH,'侧台琴凳')
    bpy.context.view_layer.update()
    m = piano.data
    parts = list(_mesh_parts(m))
    if len(parts)!=328 or len(parts[317][0])!=102:
        raise ValueError('请重新核对钢琴网格')
    a,c,e = [m.vertices[i].co.copy()for i in parts[317][0][:3]]
    n = (c-a).cross(e-a).normalized()
    if n.z<0:
        n.negate()
    if abs(n.z-.829)>.003:
        raise ValueError('请重新核对原琴盖转轴')
    q = n.rotation_difference(Vector((0,0,1)))
    for j in (317,318,319,320):
        for i in parts[j][0]:
            m.vertices[i].co = a+q@(m.vertices[i].co-a)
    m.update()
    discard = {i for j in (321,325,326,327)for i in parts[j][0]}
    trim(piano,lambda p,i:i in discard)
    piano.data.name=piano.name
    pivot = Vector(loc(0.,21.67,FLOOR))
    left = Vector(loc(-6.89,21.15,FLOOR))
    move = Matrix.Translation(left)@Matrix.Rotation(.55,4,'Z')@Matrix.Translation(-pivot)
    for o in (piano,seat):
        o.matrix_world = move@o.matrix_world
        o['推定'] = '观众左侧停放。准确位置、琴盖状态和朝向随活动变化，视作可移动陈设。'
    bpy.context.view_layer.update()


def _lectern(b):
    # 两张现场图都可见讲台和两只朝台内倾斜的返听。独立集合可整体隐藏。
    note = '按活动现场摆放。舞台器材能移动，表面不带徽记或活动信息。'
    a = Shape()
    wood = material('箴华·红棕色讲台',(.32,.087,.035),.36)
    lip = material('箴华·讲台边缘',(.229,.049,.022),.39)
    x,y = -5.56,20.77
    a.box(x,y,FLOOR+.044,.765,.542,.088,lip)
    foot = [(x+u,y+v,FLOOR+.088)for u,v in ((-.275,-.211),(.275,-.211),(.275,.211),(-.275,.211))]
    neck = [(x+u,y+v,FLOOR+1.025)for u,v in ((-.321,-.183),(.321,-.183),(.321,.17),(-.321,.17))]
    a.shell(foot,neck,wood)
    a.box(x,y,FLOOR+1.044,.834,.553,.054,lip)
    a.box(x,y,FLOOR+1.099,.814,.529,.056,wood)
    a.box(x,y-.261,FLOOR+1.158,.816,.034,.062,lip)
    a.box(x,y,FLOOR+1.131,.668,.369,.008,SEAM)
    b.build('独立讲台与返听','木讲台',a,mobile=True,note=note)
    for sign,label in ((-1,'左'),(1,'右')):
        a = Shape()
        x,y = sign*6.84,19.978
        poly = [(y-.252,FLOOR+.014),(y+.285,FLOOR+.014),(y+.285,FLOOR+.102),
                (y-.036,FLOOR+.435),(y-.194,FLOOR+.435),(y-.252,FLOOR+.219)]
        a.shell([(x-.344,u,v)for u,v in poly],[(x+.344,u,v)for u,v in poly],BLACK)
        for s in (-1,1):
            a.box(x+s*.214,y,FLOOR+.007,.083,.34,.014,SEAM)
        a.box(x,y-.255,FLOOR+.129,.584,.008,.139,SEAM)
        for i in range(14):
            a.box(x-.274+i*.042,y-.262,FLOOR+.126,.009,.006,.111,METAL)
        for t in (-1,1):
            a.box(x+t*.346,y-.048,FLOOR+.233,.005,.182,.062,SEAM)
        for i in range(19):
            t = (i+.5)/19
            a.box(x,y-.035+.321*t+.003,FLOOR+.435-.333*t,.589,.009,.009,METAL)
        b.build('独立讲台与返听',label+'侧斜面返听',a,mobile=True,note=note)


def _apron(b):
    deck = b.substitute('台唇木饰面',DECK,'浅木台唇和双侧踏步')
    # 沿用原有弧度、台板木纹和走道踏步，仅校正前侧深色饰面。
    mat = deck.data.materials.find('室内 · 漆桐z')
    if mat<0:
        raise ValueError('请重新核对台唇材质')
    deck.data.materials[mat] = d.materials[BOARD]
    deck['推定'] = '台口浅木饰面由正面和侧前方共同核对。板幅与台阶尺寸仍沿用旧模型。'


def _camera(o,p,target,lens):
    xyz = Vector(loc(*p))
    o.location = xyz
    o.rotation_euler = (Vector(loc(*target))-xyz).to_track_quat('-Z','Y').to_euler()
    o.data.lens = lens
    o.data.shift_x = o.data.shift_y = 0.
    o.data.clip_start=.035
    o.data.sensor_width=36.


def _views(b,full):
    current = {m.frame:m for m in b.s.timeline_markers}
    angles = {
        31:((-4.08,18.115,2.861),(-6.937,21.46,2.564),30.),
        61:((-8.91,19.242,2.976),(-7.763,20.669,2.385),34.),
        71:((-8.82,20.689,2.971),(-.75,9.08,2.704),27.),
    }
    for frame,config in angles.items():
        mark = current[frame]
        src = mark.camera
        if not src or src.parent or src.animation_data or src.constraints:
            raise ValueError('原钢琴机位有新约束')
        old = src.name
        o = src.copy()
        o.data = src.data.copy()
        o.name = o.data.name = PREFIX+'侧台机位'+str(frame)
        for c in tuple(src.users_collection):
            c.objects.link(o)
        park(src,ARCHIVE)
        mark.camera=o
        if b.s.camera==src:
            b.s.camera=o
        _camera(o,*config)
        if frame==61:
            mark.name = '侧台钢琴 · 键盘和琴凳'
        b.archived[old]=src.name
        b.tag('舞台机位',o,old)
    view = d.objects.new(VIEW,d.cameras.new(VIEW))
    b.s.collection.children['镜头 29 · 箴华音乐厅'].objects.link(view)
    _camera(view,(8.755,12.774,2.652),(-.74,22.695,3.349),25.)
    b.tag('舞台机位',view)
    if 101 in current:
        raise ValueError('场景 29 的核对帧已占用')
    b.s.frame_end=max(b.s.frame_end,101)
    b.s.timeline_markers.new('101 · 台侧屏幕和弧形灯架',frame=101).camera=view
    if full:
        campus=scene('31')
        if any(m.frame==136 for m in campus.timeline_markers):
            raise ValueError('场景 31 的核对帧已占用')
        campus.collection.children['J0·31 | 校核机位'].objects.link(view)
        campus.timeline_markers.new('136 · 箴华舞台',frame=136).camera=view
        campus['快捷操作'] += ' 136 箴华舞台和转角屏。'


def apply(full):
    if d.collections.get(ARCHIVE) or d.collections.get(MOBILE):
        raise ValueError('舞台已经校正，请从原版本重建')
    prior = bpy.context.scene
    b = _Build()
    _facade(b)
    _side_panels(b)
    _velvet(b)
    _rig(b)
    _lamps(b)
    _apron(b)
    _piano(b)
    _lectern(b)
    _views(b,full)
    b.s['复原说明'] = ('弧形台唇、扇形平面和 740 席沿用早期记录。舞台按两处活动近景核对。'
                   '讲台和返听可在独立集合内隐藏。101 帧从右侧看台口。')
    for n in ('29','33'):
        scene(n)['HZ2_箴华'] = ('三屏、转角窄槽、弧形前帘、侧幕出入口与舞台格架见现况近景。'
                              '室内标高、屏幕尺寸和器材位置按透视近似。')
    bpy.context.view_layer.update()
    bpy.context.window.scene=prior
    bpy.context.view_layer.update()
    return dict(groups=b.groups,archived=b.archived,
                before=[n for row in b.groups.values()for n in row['before']],
                after=[n for row in b.groups.values()for n in row['after']],
                retained_in_32=[PIANO,BENCH,DECK],movable_collection=MOBILE,
                archive_collection=ARCHIVE,main_screen_m=MAIN,side_screen_m=SIDE,
                screens=3,curtain_bands=len(_BANDS),stage_z=FLOOR,frame_29=101,
                frame_31=136 if full else None,view=VIEW,uncertainty=LIMIT)


def _bvh(o,mat=None):
    m=o.data
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in m.vertices],
                                [list(f.vertices) for f in m.polygons
                                 if mat is None or m.materials[f.material_index].name==mat])


def _require(ok,*info):
    if not ok:
        raise ValueError(('箴华舞台',*info))


def _check_marker(s,frame,name):
    old=s.frame_current
    try:
        s.frame_set(frame)
        _require(s.camera and s.camera.name==name and name in s.objects,s.name,frame)
    finally:
        s.frame_set(old)


def verify(full):
    previous=bpy.context.scene
    s=activate('29')
    try:
        stage=[o for o in s.objects if o.type=='MESH' and
               (o.name.startswith(PREFIX) or o.name in (FRAME,DRAPE,GRID,LAMP))]
        _require(len(stage)==11,'对象数量',len(stage))
        for key in (('29','31','33') if full else ('29','33')):
            objects=scene(key).objects
            names={o.name for o in stage}
            if key=='31':
                from gallery_audience import OLD_DECK,PLATFORM
                if PLATFORM in objects:
                    names.remove(OLD_DECK)
                    names.add(PLATFORM)
                    _require(OLD_DECK not in objects and
                             list(objects[PLATFORM].users_scene)==[scene('31')],'31 的台唇副本')
                from gallery_seats import MONITOR_SRC, MONITOR, check_monitor
                if MONITOR in objects:
                    names.remove(MONITOR_SRC)
                    names.add(MONITOR)
                    check_monitor()
            _require(all(n in objects for n in names),'舞台缺件',key)
        _require(all(o.name not in scene('32').objects for o in stage),'剖面混入新件')
        _require(all(n in scene('32').objects and n not in s.objects
                     for n in (PIANO,BENCH,DECK)),'旧件隔离')
        _require(len(d.collections[ARCHIVE].objects)==7 and
                 all(not o.users_scene for o in d.collections[ARCHIVE].objects),'存档')
        _check_marker(s,101,VIEW)
        for i in (31,61,71):
            _check_marker(s,i,PREFIX+'侧台机位'+str(i))
        if full:
            _check_marker(scene('31'),136,VIEW)
        trees={o.name:_bvh(o) for o in stage}
        wall=PREFIX+'弯折侧墙及两块弧屏'
        piano=PREFIX+'侧台钢琴'
        seat=PREFIX+'侧台琴凳'
        lectern=PREFIX+'木讲台'
        monitors=[PREFIX+t+'侧斜面返听'for t in ('左','右')]
        props=[piano,seat,lectern,*monitors]
        for i,n in enumerate(props):
            for name in (FRAME,wall,DRAPE,*props[i+1:]):
                _require(not trees[n].overlap(trees[name]),'活动器材冲突',n,name)
        deck = trees[PREFIX+'浅木台唇和双侧踏步']
        supported=0
        for name in props:
            o = s.objects[name]
            feet = [o.matrix_world@v.co for v in o.data.vertices]
            z = min(p.z for p in feet)
            _require(abs(z-FLOOR)<.005,'活动器材离地',name,z)
            for p in feet:
                if p.z>z+.012:
                    continue
                hit = deck.ray_cast(p+Vector((0,0,.1)),Vector((0,0,-1)),.16)[0]
                _require(hit is not None and abs(hit.z-FLOOR)<.016,'活动器材超出台板',name)
                supported+=1
        _require(not trees[DRAPE].overlap(trees[LAMP]),'帘布穿入灯具')
        _require(not trees[DRAPE].overlap(trees[FRAME]),'帘布穿入门套')
        _require(not trees[wall].overlap(trees[LAMP]),'边灯穿入墙面')
        top = _bvh(s.objects['29 平行反射板与白色筒灯'])
        _require(not any(trees[n].overlap(top)for n in (GRID,LAMP,DRAPE)),'吊点与反射板冲突')
        _require(not trees[DRAPE].overlap(trees[wall]),'帘布穿入转角屏')
        room_clearance=min(roof(local(o.matrix_world@v.co)[1])-THICK-(o.matrix_world@v.co).z
                           for o in stage for v in o.data.vertices)
        _require(room_clearance>.10,'屋面余量',room_clearance)
        panels = {name:_bvh(s.objects[name],FACE) for name in (FRAME,wall)}
        count=0
        for name,points in [
            (FRAME,[(x,FRONT,z)for x in (-3.45,0.,3.45)for z in (2.04,3.4,4.61)]),
            (wall,[(*_wing(sign,t,-.048),z)for sign in (-1,1)
                   for t in (-1.09,.04,1.11)for z in (3.23,3.77,4.36)])]:
            eye = Vector(loc(0.,8.,3.47))
            for target in points:
                u = Vector(loc(*target))-eye
                _require(panels[name].ray_cast(eye,u,u.length+.07)[0] is not None,'缺失屏面',target)
                for other in (DRAPE,GRID,LAMP):
                    _require(trees[other].ray_cast(eye,u,u.length-.06)[0] is None,'挡屏',other,target)
                count+=1
        rays=0
        for sign in (-1,1):
            for u in (5.12,5.42,5.72,6.02):
                for h in (1.96,2.73,3.64):
                    p=Vector(loc(sign*u,21.47,h))
                    direction=Vector(loc(sign*u,23.77,h))-p
                    for name,t in trees.items():
                        _require(t.ray_cast(p,direction,direction.length)[0] is None,'侧台受阻',name,u,h)
                    rays+=1
        return dict(meshes=len(stage),screens=3,sight_lines=count,wing_rays=rays,
                    supported_vertices=supported,
                    minimum_roof_clearance_m=round(room_clearance,5),preserved_cutaway=True)
    finally:
        bpy.context.window.scene=previous
        bpy.context.view_layer.update()
