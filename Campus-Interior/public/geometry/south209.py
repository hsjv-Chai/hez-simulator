# SPDX-License-Identifier: GPL-3.0-or-later
"""South 209, a detached photographic comparison in the classroom's local axes.

Only the corrected sample is read. Meshes, pivots, constraints, markers and
cameras stay local to 39. No placement in the campus or occupant data.
"""
from math import cos, sin, pi, hypot, radians
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from kit import d, activate, scene, material, trim
from roomkit import Part, component_sets, slot, X0, Y, FLOOR, CEILING
from frontwall import CY, DECK

TITLE='39  仲云楼 · 南209 教室核对'
KEY='J5·209·'
GROUPS=('围护','前墙与讲台','后墙与储物','帘与窗间墙','照明与吊扇','课桌椅','观察机位')
# Approximate paired files. Keep clear floor behind the window-side desks.
ROWS=(6,6,5)
SPACING=.968
FIRST=4.012
CHAIR_OFFSET=.353
BASKETS={(0,0,0),(1,0,0),(1,1,1),(1,3,1),(2,2,0)}
OPEN={7:84,11:72,23:79,38:76}
# Fit both portrait viewpoints to the wall openings and fixed furniture.
ROLL={1:-1.96,11:-.67}
VIEWS=((1,'前门看后墙',(5.475,83.155,6.301),(-.185,90.129,5.739),13.424),
       (11,'后门看讲台',(-2.535,83.854,5.987),(4.333,89.604,5.111),17.13),
       (21,'窗边看绿帘',(1.71,90.68,6.27),(-3.1,87.28,6.10),20),
       (31,'过道看教具',(3.22,85.99,5.58),(4.99,87.20,5.42),18))

def _check(ok,msg):
    if not ok:raise ValueError(msg)

class Study:
    def __init__(self):
        self.src=activate('24')
        material(KEY+'冷白',(.75,.77,.78),.50,.2)
        _check(not any(s.name.startswith('39 ')for s in d.scenes),'Scene 39 already exists')
        self.s=d.scenes.new(TITLE)
        self.s.use_fake_user=True
        self.s['校核']='南209独立内景，借用仲云楼样板间局部轴线及层高。未配准到整楼。'
        self.s['暂估']='净尺寸、柜体格数、各组桌椅排数、灯距、窗帘开度和讲台进深待量测。'
        self.s.render.resolution_x=1500
        self.s.render.resolution_y=2000
        self.s.frame_start=1
        self.s.frame_end=31
        self.cols={}
        for i,name in enumerate(GROUPS):
            c=d.collections.new('39 · %02d '%(i+1)+name)
            self.s.collection.children.link(c)
            self.cols[i]=c
        self.ref=d.objects.new(KEY+'样板间局部轴线',None)
        self.cols[0].objects.link(self.ref)
        self.ref.empty_display_size=.12
        self.ref.hide_select=True
        self.ref.hide_viewport=True
        self.prototypes={}

    def put(self,o,group):
        for c in list(o.users_collection):c.objects.unlink(o)
        self.cols[group].objects.link(o)
        o.parent=self.ref
        o.matrix_parent_inverse=Matrix.Identity(4)
        return o

    def copy(self,group,name,source,variant=None,exclude=(),cut=None):
        ref=self.src.objects[source]
        o=ref.copy()
        o.name=KEY+name
        for k in list(o.keys()):del o[k]
        self.put(o,group)
        o.matrix_basis=ref.matrix_world.copy()
        if variant and variant in self.prototypes:
            o.data=self.prototypes[variant]
        else:
            # trim() always creates a private mesh and drops entire solids.
            if exclude or cut:
                ids={i for f in ref.data.polygons if ref.data.materials[f.material_index].name in exclude
                     for i in f.vertices}
                if cut:
                    ids.update(v.index for v in ref.data.vertices if cut(ref.matrix_world@v.co))
                trim(o,lambda p,i:i in ids)
            else:o.data=ref.data.copy()
            o.data.name=KEY+(variant or name)
            if variant:self.prototypes[variant]=o.data
        o['依据']='样板间同类构件，独立副本'
        return o

    def emit(self,group,name,sh,origin):
        o=sh.finish(KEY+name,self.ref,origin)
        self.put(o,group)
        o['依据']='南209室内前后两向照片，尺寸暂估'
        return o

    def cameras(self):
        for frame,label,eye,at,lens in VIEWS:
            data=d.cameras.new(KEY+label)
            data.lens=lens
            data.clip_start=.024
            data.clip_end=50
            obj=d.objects.new(KEY+label,data)
            self.put(obj,6)
            obj.location=eye
            axis=(Vector(at)-Vector(eye)).to_track_quat('-Z','Y')
            obj.rotation_euler=(axis.to_matrix()@Matrix.Rotation(radians(ROLL.get(frame,0)),3,'Z')).to_euler()
            self.s.timeline_markers.new(label,frame=frame).camera=obj
            if frame==1:self.s.camera=obj

def _shell(r):
    for name,src in (
      ('白墙与踢脚','24 东西白墙 · 蓝灰墙裙与深色踢脚'),
      ('窗下墙','24 北侧 · 窗台、墙裙与柱间墙'),
      ('外窗与栏杆','24 北窗 · 双轨铝框及室外护栏'),
      ('开关电源','24 墙壁开关和电源'),
      ('水磨石楼面','24 本层楼板 · 水磨石及嵌条'),
      ('走廊侧双门','24 本间双门 · 合页、把手和上亮'),
      ('梁板帘盒','24 顶 · 粉刷梁板、窗帘盒和两端下挂')):
        r.copy(0,name,src)

def _teaching(r):
    for label,src in (('音箱','一对壁挂音箱'),('旗面','五星红旗'),('衬墙','绿色衬墙和腰线')):
        r.copy(1,label,'J4·前墙 | '+src)
    r.copy(1,'门侧控制盒','J4·前墙 | 圆钟和门侧控制盒',cut=lambda v:v.z>6.58)
    r.copy(1,'中屏及板轨','J4·前墙 | 中屏、固定板、粉笔槽与双轨',
           exclude=('J4·纸卡','J4·边框红','J4·卡纸蓝','J4·板面绿'))
    for label,offset in (('靠北窗',1.565),('靠门',-.614)):
        panel=r.copy(1,'滑板'+label,'J4·前墙 | 推拉绿板 · '+label)
        panel.location.y=CY+offset
        panel['操作']='沿 Y 在轨内推拉，按后门方向照片留出偏窗一侧的屏幕。'
    r.copy(1,'多媒体讲桌','J4·讲台 | 橙边多媒体机柜与双侧孔板')
    # The pale equipment plinth projects beyond the dark nosing. Truncate
    # the main strip under that plinth to keep the two pieces editable.
    sh=Part()
    x=5.515
    a,b=84.22,90.20
    wall=6.26
    def slab(path,low,high,mat):
        sh.shell([(u,v,low)for u,v in path],[(u,v,high)for u,v in path],mat)
    def footprint(inset):
        t=x+inset
        return [(t,a+.24+inset*.42),(x+.24+inset*.42,a+inset),(wall,a+inset),
                (wall,b-inset),(x+.24+inset*.42,b-inset),(t,b-.24-inset*.42)]
    dark=material(KEY+'深灰嵌边',(.023,.024,.024),.46)
    slab(footprint(0),FLOOR+.0005,DECK-.015,dark)
    slab(footprint(.006),DECK-.015,DECK,'室内 · 水磨石')
    # A dark flush border parallel to the raised step, including its mitres.
    edge=footprint(0)
    outer=footprint(-.137)
    for i in (0,1,3,4,5):
        j=(i+1)%6
        if i==5:
            for y0,y1 in ((edge[0][1],86.72),(88.079,edge[5][1])):
                sh.box(x-.0685,(y0+y1)/2,FLOOR+.0011,.137,y1-y0,.001,dark)
        else:
            slab([outer[i],outer[j],edge[j],edge[i]],FLOOR+.0006,FLOOR+.0016,dark)
    r.emit(1,'切角水磨石台与黑边',sh,(x,Y,FLOOR))
    sh=Part()
    top=DECK-.013
    sh.box(5.116,87.3995,(FLOOR+top)/2,.798,1.359,top-FLOOR,KEY+'冷白')
    sh.box(5.116,87.3995,(top+DECK)/2,.798,1.359,DECK-top,'J4·浅灰铁')
    r.emit(1,'讲桌白底台',sh,(5.116,87.3995,FLOOR))

def _drape(sh,base,along,normal,w,z0,z1,waves,depth,cloth,phase):
    """A thin closed pleated fabric with small variations in the lower hem."""
    prev=None
    n=waves*10
    A,N=Vector(along),Vector(normal)
    up=Vector((0,0,1))
    zbase=Vector(base)
    # Horizontal section swept along A. N x up points along A.
    _check(N.cross(up).dot(A)>.99,'Pleat section')
    vertices=[]
    faces=[(3,2,1,0)]
    smooth=[]
    for i in range(n+1):
        u=i/n
        t=2*pi*waves*u+phase+.34*sin(7*pi*u)
        y=depth*(.81*sin(t)+.13*sin(2*t)+.12*cos(6*pi*u))
        edge=zbase+u*w*A+y*N
        bottom=edge+(z0+.005*cos(t)+.009*sin(5*pi*u))*up
        top=edge-.18*y*N+z1*up
        if i%10==5:
            hook=zbase+u*w*A+(z1+(.025 if along[0] else .012))*up
            sh.rod(hook,top-.004*up,.004,'J4·反光铝',7)
        vertices.extend((bottom,bottom+.003*N,top+.003*N,top))
        if prev is not None:
            for j in range(4):
                a,b=prev+j,prev+(j+1)%4
                if j in (1,3):smooth.append(len(faces))
                faces.append((a,b,b+4,a+4))
        prev=i*4
    faces.append(tuple(range(prev,prev+4)))
    sh.solid(vertices,faces,cloth,smooth)

def _fabric(r):
    cloth=material(KEY+'茶杏色窗帘',(.413,.292,.218),.91)
    green=material(KEY+'深绿绒帘',(.013,.057,.035),.925)
    steel='J4·反光铝'
    sh=Part()
    for i,(a,b) in enumerate(((-2.926,.841),(1.928,5.708))):
        sh.box((a+b)/2,91.18,7.7965,b-a,.038,.035,steel)
        for side in range(2):
            start=a+side*((b-a)/2+.008)
            w=(b-a)/2-.008
            curtain=Part()
            _drape(curtain,(start,91.179,0),(1,0,0),(0,1,0),
                   w,5.485,7.761,13,.057,cloth,.4+side)
            r.emit(3,'窗帘 %d%s'%(i+1,'左右'[side]),curtain,(start,91.179,7.761))
    sh.box(1.386,91.328,6.650,1.065,.044,2.296,'J4·公告绿')
    for x in (.858,1.914):
        sh.box(x,91.300,6.650,.014,.035,2.296,'J4·烟灰钢')
    for z in (5.509,7.791):
        sh.box(1.386,91.300,z,1.043,.035,.014,'J4·烟灰钢')
    # Only the outline and colour blocks of the notice are represented.
    for z,h,mat in ((6.657,.827,'J4·纸卡'),(6.37,.184,'J4·卡纸蓝'),(5.873,.695,KEY+'冷白')):
        sh.box(1.375,91.305 if mat!='J4·卡纸蓝' else 91.303,z,.002,1.0,h,mat)
    r.emit(3,'双窗吊轨与窗间展板',sh,(1.386,91.18,7.796))
    sh=Part()
    x=X0+.14
    a,b=84.926,89.724
    sh.rod((x,a-.057,7.788),(x,b+.057,7.788),.016,steel,14)
    for y in (a+.025,(a+b)/2,b-.025):
        sh.box(x-.067,y,7.788,.146,.029,.029,steel)
    for y in (84.39,90.10):
        sh.plate(X0+.020,y,6.271,.928,1.118,.04,'J4·公告绿')
        sh.edge(X0+.043,y,6.271,.934,1.126,.021,.02,'J4·烟灰钢')
    r.emit(2,'后墙帘杆和侧板',sh,(x,Y,7.788))
    sh=Part()
    _drape(sh,(x,a,0),(0,1,0),(-1,0,0),b-a,5.716,7.776,28,.061,green,1.15)
    r.emit(2,'柜上墨绿帘',sh,(x,Y,7.776))

def _storage(r):
    # Clear the cover plate projecting from the wall by two millimetres.
    ac=r.copy(2,'后窗柜机','J4·北窗后角 | 柜式空调及七道风叶')
    ac.location.x+=.002
    cabinet=r.copy(2,'后墙钢柜','J4·后墙 | 十三列钢柜与底座')
    cabinet['暂估']='借用同楼样板间钢柜的列数和格高，顶面临时堆放物略去。'
    for i in range(1,40):
        door=r.copy(2,'后柜门 %02d'%i,'J4·后墙 | 储物柜门 %03d'%i,
                    variant='无字柜门',exclude=('J4·小黑字',))
        door.rotation_euler.z=radians(OPEN.get(i,0))
        door['操作']='局部 Z 轴开合，0 至 90 度。开度作示意。'
    # Four tiers near the front window. A few green leaves are still visible.
    sh=Part()
    x0,y0,z=4.319,90.554,FLOOR
    pitch=.399
    w=4*pitch
    c=x0+w/2
    m='J4·浅灰铁'
    sh.box(c,y0+.439,z+.721,w,.013,1.442,m)
    sh.box(c,y0+.248,z+.041,w-.02,.383,.082,'J4·烟灰钢')
    for j in range(5):
        sh.box(x0+j*pitch,y0+.229,z+.762,.012,.411,1.36,m)
    for k in range(5):
        for i in range(4):
            u=x0+(i+.5)*pitch
            v=z+.088+k*.337
            sh.box(u,y0+.224,v,pitch-.012,.416,.012,m)
            if (i,k) in ((0,3),(1,2)):
                sh.box(x0+(i+.21)*pitch,y0-.012,v+.17,.032,.018,.058,'J4·反光铝')
                sh.box(u,y0+.006,v+.169,pitch-.009,.019,.328,'J4·薄荷柜门')
                sh.box(u-.114,y0-.006,v+.231,.062,.005,.03,'J4·纸卡')
    r.emit(2,'窗前四层格架',sh,(c,y0,z))

def _fixtures(r):
    for i,(x,y) in enumerate(((-.810,Y-1.393),(-.810,Y+1.393),(3.51,Y-1.393),(3.51,Y+1.393))):
        o=r.copy(4,'三叶吊扇 %d'%(i+1),'J4·后区 | 三叶吊扇 %02d'%(i%2+1),variant='吊扇 %d'%(i%2+1))
        o.location.xy=(x,y)
        if i>1:o.rotation_euler.z=.702
    def panel(x,y,z,label,wide,length):
        sh=Part()
        rail='J4·暗银白'
        sh.tile((x,y,z),(1,0,0),(0,1,0),wide,length,.024,rail,.013)
        sh.tile((x,y,z-.0135),(1,0,0),(0,1,0),wide-.031,length-.029,.004,
                KEY+'冷白',.009)
        for side in (-1,1):
            u=y+side*length*.34
            sh.box(x,u,z+.016,wide*.875,.033,.012,'J4·奶白搪瓷')
            sh.rod((x,u,z+.021),(x,u,CEILING-.020),.007,rail)
            sh.rod((x,u,CEILING-.026),(x,u,CEILING),.037,'J4·奶白搪瓷',14)
        r.emit(4,label,sh,(x,y,z))
    for i,x in enumerate((-1.943,.256,2.515,4.519)):
        for j,offset in enumerate((-2.512,0.,2.512)):
            panel(x,Y+offset,7.669,'矩形吊灯 %02d'%(i*3+j+1),.301,1.318)
    for i,y in enumerate((CY-1.885,CY,CY+1.885)):
        panel(5.653,y,7.616,'板前条灯 %d'%(i+1),.119,1.602)

def _basket():
    """Open wire tray suspended between the two desk standards."""
    sh=Part()
    steel='J4·反光铝'
    lo,hi=.109,.239
    a,b=-.093,.149
    w=.235
    for z in (lo,hi):
        path=[]
        for k,(x,y) in enumerate(((b-.027,w-.027),(a+.027,w-.027),(a+.027,-w+.027),(b-.027,-w+.027))):
            for j in range(5):
                t=(k+j/4)*pi/2
                path.append((x+.027*cos(t),y+.027*sin(t),z))
        sh.line(path+[path[0]],.008,steel,8)
    for sign in (-1,1):
        for i in range(6):
            x=a+.028+i*(b-a-.056)/5
            sh.rod((x,sign*w,lo),(x,sign*w,hi),.0029,steel,6)
        for z in (lo,hi):
            sh.box(.027,sign*.242,z,.038,.006,.015,steel)
        for j in range(1,3):
            z=lo+(hi-lo)*j/3
            sh.rod((a+.026,sign*w,z),(b-.026,sign*w,z),.0026,steel,6)
    for i in range(5):
        x=a+.028+i*(b-a-.056)/4
        sh.rod((x,-w,lo),(x,w,lo),.0026,steel,6)
    for x in (a,b):
        for j in range(3):
            z=lo+(j+1)*(hi-lo)/4
            sh.rod((x,-w+.024,z),(x,w-.024,z),.0023,steel,6)
    for j in range(12):
        y=-w+.028+j*(w*2-.056)/11
        sh.line([(a,y,hi),(a,y,lo),(b,y,lo),(b,y,hi)],.0029,steel,6)
    return sh

def _seats(r):
    green='J4·墨绿色钢脚'
    grey='J4·浅灰铁'
    wire=None
    for pair,n in enumerate(ROWS):
        # Three paired columns, each with its own unobstructed rear approach.
        for row in range(n):
            for side in (0,1):
                code='%d-%d%s'%(pair+1,row+1,'AB'[side])
                x=FIRST-SPACING*row
                y=Y+(pair-1)*2.34+(side-.5)*.721
                basket=(pair,row,side) in BASKETS
                grey_leg=basket or (row+2*side+pair)%5==0
                desk=r.copy(5,'课桌 '+code,'24 课桌 · 托仓、伸缩钢脚、弯钩',
                            variant='银脚桌'if grey_leg else '绿脚桌')
                desk.location=(x,y,FLOOR)
                desk.rotation_euler.z=-pi/2
                if grey_leg:
                    for i,m in enumerate(desk.data.materials):
                        if m.name==green:desk.data.materials[i]=material(grey)
                chair=r.copy(5,'课椅 '+code,'24 课椅 · 弧背、封边与调节孔',
                             variant='银脚椅'if (row+side+pair)%5==3 else '绿脚椅')
                chair.location=(x-CHAIR_OFFSET,y,FLOOR)
                chair.rotation_euler.z=-pi/2
                if not chair.data.get('调色'):
                    m=chair.data
                    neutral=slot(m,material(grey))
                    for verts,faces in component_sets(m):
                        if min(m.vertices[i].co.z for i in verts)<.35 and m.name.endswith('绿脚椅'):continue
                        for f in faces:
                            p=m.polygons[f]
                            if m.materials[p.material_index].name==green:p.material_index=neutral
                    m['调色']=True
                if basket:
                    if wire is None:
                        wire=r.emit(5,'网篮 '+code,_basket(),(0,0,0))
                        o=wire
                    else:
                        o=wire.copy()
                        o.name=KEY+'网篮 '+code
                        r.cols[5].objects.link(o)
                    o.parent=desk
                    o.matrix_parent_inverse=Matrix.Identity(4)
                    o.matrix_basis=Matrix.Rotation(pi/2,4,'Z')

def apply(full):
    start=bpy.context.window.scene
    try:
        r=Study()
        for build in (_shell,_teaching,_storage,_fabric,_fixtures,_seats):build(r)
        r.cameras()
        activate('39')
        return dict(scene=TITLE,standalone=True,
                    groups={GROUPS[i]:sorted(o.name for o in c.objects)for i,c in r.cols.items()},
                    cameras={str(k):KEY+label for k,label,*_ in VIEWS},checks=verify(full))
    finally:
        bpy.context.window.scene=start
        bpy.context.view_layer.update()

def _tree(o,world=None):
    if world is None:world=o.matrix_world
    return BVHTree.FromPolygons([world@v.co for v in o.data.vertices],
                                [tuple(f.vertices) for f in o.data.polygons])

def _box(o):
    p=[o.matrix_world@Vector(point)for point in o.bound_box]
    return [(min(v[k]for v in p),max(v[k]for v in p))for k in range(3)]

def _clear(s):
    """Check actual meshes and cabinet arcs in the saved comparison only."""
    def one(label):return s.objects[KEY+label]
    def many(label):return sorted((o for o in s.objects if o.name.startswith(KEY+label)),key=lambda o:o.name)
    desks,chairs,baskets=(many(k)for k in ('课桌 ','课椅 ','网篮 '))
    fans,panels,strips=(many(k)for k in ('三叶吊扇','矩形吊灯','板前条灯'))
    leaves=many('后柜门')
    boards=many('滑板')
    shades=many('窗帘 ')+[one('柜上墨绿帘')]
    _check(len(desks)==len(chairs)==2*sum(ROWS) and len(baskets)==len(BASKETS),'Seating')
    _check((len(fans),len(panels),len(strips),len(shades))==(4,12,3,5),'Ceiling and drapes')
    _check(len(leaves)==39 and len(boards)==2,'Cabinets or board missing')
    cabinet,ac,plinth,deck,rack,console=[one(k)for k in ('后墙钢柜','后窗柜机','讲桌白底台',
                                          '切角水磨石台与黑边','窗前四层格架','多媒体讲桌')]
    tests=desks+chairs+baskets+[cabinet,ac,plinth,deck,rack,console]+shades
    mesh={o:_tree(o)for o in tests+[one('走廊侧双门'),one('外窗与栏杆'),one('开关电源')]}
    bbox={o:_box(o)for o in mesh}
    pairs=0
    for i,o in enumerate(tests):
        for q in tests[:i]+[one('走廊侧双门'),one('外窗与栏杆'),one('开关电源')]:
            if q==o.parent or (o==deck and q==plinth) or (o==console and q==plinth):continue
            pairs+=1
            if any(a[1]<b[0] or b[1]<a[0]for a,b in zip(bbox[o],bbox[q])):continue
            _check(not mesh[o].overlap(mesh[q]),('Furniture overlap',o.name,q.name))
    _check(abs(bbox[console][2][0]-bbox[plinth][2][1])<.0001,'Console support')
    _check(abs(bbox[deck][0][1]-6.26)<.0001,'Step')
    for basket in baskets:
        _check(basket.parent in desks and abs(bbox[basket][2][0]-FLOOR-.101)<.001,basket.name)
    # Sweep about the closed position, not the angles used in the photos.
    closed={o:Matrix.Translation(o.matrix_world.translation)for o in leaves}
    static={o:_tree(o,t)for o,t in closed.items()}
    reach=-1e4
    for i,o in enumerate(leaves):
        con=o.constraints[0]
        _check(con.type=='LIMIT_ROTATION' and con.use_limit_z and con.owner_space=='LOCAL' and
               abs(con.min_z)<1e-6 and abs(con.max_z-pi/2)<1e-6,o.name)
        _check(abs(o.matrix_world.to_euler().z-radians(OPEN.get(i+1,0)))<1e-5,'Door '+o.name)
        _check(not any(o.data.materials[f.material_index].name=='J4·小黑字'for f in o.data.polygons),
               'Unexpected labels on '+o.name)
        verts=[v.co.copy()for v in o.data.vertices]
        faces=[tuple(f.vertices)for f in o.data.polygons]
        reach=max(reach,closed[o].translation.x+max(hypot(v.x,v.y)for v in verts))
        targets=[mesh[cabinet],mesh[ac]]+[static[leaves[j]]for j in (i-3,i+3)if 0<=j<len(leaves)]
        for angle in range(91):
            mv=closed[o]@Matrix.Rotation(radians(angle),4,'Z')
            test=BVHTree.FromPolygons([mv@v for v in verts],faces)
            _check(all(not test.overlap(q)for q in targets),('Cabinet sweep',o.name,angle))
    swing=min(bbox[o][0][0] for o in chairs)-reach
    front=bbox[plinth][0][0]-max(bbox[o][0][1]for o in desks)
    _check(min(front,swing)>.36,'Front or rear clearance')
    # Bound each complete circular blade sweep in plan against every pendant.
    gap=100
    for fan in fans:
        c=fan.matrix_world.translation
        radius=max(hypot(v.x-c.x,v.y-c.y)for v in (fan.matrix_world@p.co for p in fan.data.vertices))
        _check(.62<radius<.72,'Blade radius')
        for lamp in panels+strips:
            dx,dy=[max(lo-u,u-hi,0) for u,(lo,hi)in zip(c,_box(lamp)[:2])]
            gap=min(gap,hypot(dx,dy)-radius)
    _check(gap>.075,'Fan sweep')
    # The moving boards stop short of one another, even at the two inner stops.
    fixed=_tree(one('中屏及板轨'))
    stops=[]
    for board in boards:
        con=board.constraints[0]
        _check(con.type=='LIMIT_LOCATION' and con.use_min_y and con.use_max_y and
               con.owner_space=='LOCAL' and con.min_y<=board.location.y<=con.max_y,board.name)
        poses=[]
        for i in range(17):
            pos=board.matrix_world.copy()
            pos.translation.y=con.min_y+(con.max_y-con.min_y)*i/16
            test=_tree(board,pos)
            _check(not test.overlap(fixed),('Board track',board.name,i))
            poses.append(test)
        stops.append(poses)
    _check(all(not a.overlap(b)for a in stops[0]for b in stops[1]),'Board travel')
    return dict(seats=len(desks),baskets=len(baskets),rear_locker_leaves=len(leaves),fans=len(fans),
                panels=len(panels),board_lights=len(strips),door_poses=91*len(leaves),
                board_pairs=len(stops[0])*len(stops[1]),clearance_pairs=pairs,
                fan_gap_m=round(gap,4),front_gap_m=round(front,4),locker_swing_gap_m=round(swing,4))

def verify(full):
    start=bpy.context.window.scene
    try:
        s=activate('39')
        original=scene('24')
        _check(s.name==TITLE and s.use_fake_user and len(s.collection.children)==len(GROUPS),'Study scene')
        _check(all(o.name.startswith(KEY) and len(o.users_scene)==1 for o in s.objects),'Study leaked')
        _check(any(t.name.startswith('31 ')for t in d.scenes)==bool(full),'Unexpected baseline')
        sample={o.data for o in original.objects if o.type=='MESH'}
        meshes=[o for o in s.objects if o.type=='MESH']
        _check(all(o.data not in sample and o.visible_get()for o in meshes),'Borrowed sample mesh')
        _check(len(s.timeline_markers)==len(VIEWS),'Study cameras')
        prior=s.frame_current
        try:
            for frame,label,eye,at,lens in VIEWS:
                s.frame_set(frame)
                cam=s.camera
                _check(cam and cam.name==KEY+label,'Bookmark '+label)
                _check((cam.matrix_world.translation-Vector(eye)).length<.0001 and
                       abs(cam.data.lens-lens)<1e-4,'Camera '+label)
                direction=cam.matrix_world.to_quaternion()@Vector((0.,0.,-1.))
                hit,point,*_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector(eye),direction,distance=20.)
                _check(hit and (point-Vector(eye)).length>1.,'Camera blocked '+label)
        finally:s.frame_set(prior)
        return dict(scene=s.name,objects=len(s.objects),meshes=len(meshes),cameras=len(VIEWS),**_clear(s))
    finally:
        bpy.context.window.scene=start
        bpy.context.view_layer.update()
