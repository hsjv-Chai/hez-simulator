# SPDX-License-Identifier: GPL-3.0-or-later
"""East towers and the last opening of Zhongyun's south gallery.

The step pair is under the final classroom and is independent of the tower.
The stair module connects the first three window landings after this
envelope is built. No classroom is inferred from a window. All coordinates in metres.
"""
from math import pi, cos, sin, sqrt
import bpy
from mathutils import Matrix, Vector
from kit import Shape, activate, d, material, park, scene, trim

KEY='J5·东端·'
BASE='24 首层廊道 · 双嵌带与花岗石收边'
LIVE=KEY+'南廊首层与敞口'
OUT='仲云楼 · 石坪、木格顶及教室吊牌'
TOWER='东端玻璃梯厅与侧面圆窗'
RECESS=('铝合金窗组.230','门扇与拉手.008','J0·拉手安装件 | 008')
LEGACY=('东入口与遮阳挑板','门扇与拉手.039','J0·拉手安装件 | 039')
WEST,WEST_END=17.647,21.261
EAST,EAST_END=21.727,25.341
CENTRE=21.494
RUNS=((WEST,WEST_END),(EAST,EAST_END))
GRADE=.065892
TOP=1.096
FRONT=78.930
BACK=80.773
N=6
# Approximate centres of the white bands. Steady step in the two
# photographic sequences, with a complete window above the highest band.
BANDS=(2.77,6.53,10.38,14.23)
X,Y=33.265,83.448
WIDTH=4.04
DEPTH=1.88
NORTH=(-.216206,33.025345,0.)
REFS=('34','36','37')

def check(ok,msg):
    if not ok:raise ValueError(msg)

def span(g,x0,y0,z0,x1,y1,z1,mat):
    g.box((x0+x1)/2,(y0+y1)/2,(z0+z1)/2,x1-x0,y1-y0,z1-z0,mat)

def group(title,ids):
    check(title not in d.collections,'Repeated gallery collection')
    c=d.collections.new(title)
    for n in sorted(ids):scene(n).collection.children.link(c)
    return c

def displace(o):
    """Keep each earlier object in its own original reference views only."""
    ids=sorted(s.name[:2]for s in o.users_scene if s.name[:2] in REFS)
    park(o,'J5旧 · 东端备份')
    if ids:
        tag='J5旧 · 东端原件 '+' '.join(ids)
        col=d.collections.get(tag)or group(tag,ids)
        col.objects.link(o)

def clipped(src,label,out,remove):
    obj=src.copy()
    obj.name=label
    out.objects.link(obj)
    obj.matrix_world=src.matrix_world.copy()
    count=trim(obj,remove)
    obj['沿用']=src.name
    displace(src)
    return obj,count

def finish(g,name,c,parent,origin,note,offset=(0,0,0)):
    """No parenting to retired geometry. Anchor each system at its own datum."""
    ob=g.finish(KEY+name,parent,origin)
    for col in list(ob.users_collection):col.objects.unlink(ob)
    c.objects.link(ob)
    ob.parent=parent
    ob.matrix_parent_inverse=parent.matrix_world.inverted_safe()
    ob.matrix_basis=Matrix.Translation(Vector(origin)+Vector(offset))
    ob['依据']=note
    return ob

def palette():
    for suffix,col,rough,metal in (
        ('暖灰花岗石',(.47,.445,.415),.5,.03),
        ('石材暗缝',(.112,.102,.095),.62,0.),
        ('深色石台',(.052,.052,.049),.26,.15),
        ('青绿铝框',(.015,.116,.103),.33,.58),
        ('亚光钢',(.43,.47,.47),.31,.67),
        ('陶砖',(.46,.195,.128),.8,0.),
        ('白釉砖',(.71,.714,.678),.28,0.),
        ('细斑米石',(.51,.461,.368),.35,.09),
        ('象牙嵌线',(.73,.71,.634),.65,0.),
        ('哑金',(.54,.401,.182),.36,.69),
        ('篷布',(.59,.401,.337),.83,0.),
        ('篷布包边',(.37,.226,.185),.8,0.)):
        material(KEY+suffix,col,rough,metal)
    pane=material(KEY+'绿灰清玻',(.10,.238,.238),.115,.03)
    pane.diffuse_color=(.115,.278,.279,.30)
    node=next(v for v in pane.node_tree.nodes if v.type=='BSDF_PRINCIPLED')
    node.inputs['Base Color'].default_value=(.79,.925,.932,1)
    node.inputs['IOR'].default_value=1.493
    node.inputs['Transmission Weight'].default_value=.94
    node.inputs['Alpha'].default_value=.41

STONE=KEY+'暖灰花岗石'
JOINT=KEY+'石材暗缝'
DARK=KEY+'深色石台'
GREEN=KEY+'青绿铝框'
GLASS=KEY+'绿灰清玻'
METAL=KEY+'亚光钢'
BRICK=KEY+'陶砖'
WHITE=KEY+'象牙嵌线'

def open_last(src,out,inside):
    # The original linked meshes are from the locked v1.2.0 release. Check
    # both spatial extents and disjoint faces before omitting the two rails.
    count,start,end=(71676,69388,71660)if inside else(11952,10608,11952)
    check(len(src.data.vertices)==count,'Review south gallery revision')
    def obsolete(p,i):
        in_recess=(64092<=i<68476 or 71660<=i<71676) if inside else (10272<=i<10360)
        if in_recess:
            check(16.46<p.x<26.53 and 82.734<p.y<83.31 and 1.06<p.z<4.18,
                  ('Review last door set',src.name,i))
            return True
        if not start<=i<end:return False
        check(17.59<p.x<25.39 and 78.91<p.y<81.18 and .08<p.z<2.25,
              ('Unexpected stair or rail',src.name,i))
        return True
    return clipped(src,LIVE if inside else KEY+'室外石坪与末跨敞口',out,obsolete)

def threshold(c,parent):
    # The two narrow side doors flank paired four-light windows. Only the
    # gallery side of the wall is known. The leaves are closed in this study.
    g=Shape()
    stone='室内 · 浅花岗石'
    frame='室内 · 米白铝'
    door='室内 · 胡桃z'
    aim=(CENTRE,82.88,1.096)
    note='末跨实景显示两组四格窗和两端深色门洞。门扇、帘、砖模数暂估，未接室内。'
    def skirt(a,b,z1):
        span(g,a,82.871,1.10,b,83.012,z1,'室内 · 砖缝')
        g.box((a+b)/2,82.853,1.166,b-a,.052,.133,DARK)
        for j in range(16):
            z=1.236+j*.085
            if z>=z1-.004:break
            u=a-.148*(j%2)
            while u<b-.004:
                lo,hi=max(a,u)+.002,min(b,u+.296)-.002
                if hi>lo:
                    mat=('砖褐','砖赭','砖红','砖粉','砖红','砖浅')[(int(u*31)+j*19)%6]
                    span(g,lo,82.856,z,hi,82.874,min(z1-.002,z+.080),'室内 · '+mat)
                u+=.296
    for a,b in ((16.4674,16.834),(17.914,18.295),(21.02,21.968),(24.693,25.074),(26.154,26.5211)):
        skirt(a,b,2.366)
        span(g,a,82.875,2.366,b,83.016,4.173,'室内 · 白灰')
        span(g,a,82.834,2.366,b,82.926,2.392,stone)
    for a,b in ((18.295,21.02),(21.968,24.693)):
        skirt(a,b,1.931)
        span(g,a,82.82,1.931,b,83.006,1.981,stone)
        span(g,a,82.958,1.981,b,83.003,3.819,'室内 · 深青灰')
        span(g,a,82.875,3.819,b,83.014,4.173,'室内 · 白灰')
        for j in range(5):
            x=a+(b-a)*j/4
            g.box(x,82.872,2.9,.057,.101,1.846,frame)
            if j<4:
                w=(b-a)/4-.050
                for k in range(5):
                    g.box(x+.025+w*(k+.5)/5,82.941-(k%2)*.008,2.9,w*.196,.013,1.802,'室内 · 浅灰帘')
                for z,h in ((2.209,.417),(3.115,1.319)):
                    g.box(x+(b-a)/8,82.90,z,w,.01,h,GLASS)
        for z,h in ((2.006,.051),(2.445,.082),(3.795,.055)):
            g.box((a+b)/2,82.87,z,b-a,.105,h,frame)
    finish(g,'末跨·两组四格窗与砖裙',c,parent,aim,note)
    g=Shape()
    for x in (17.374,25.614):
        for s in (-1,1):
            g.box(x+s*.507,82.894,2.475,.066,.187,2.758,door)
        g.box(x,82.876,2.199,.954,.074,2.167,door)
        g.box(x,82.919,3.561,.951,.031,.524,DARK)
        for z in (3.308,3.822):g.box(x,82.885,z,.95,.158,.067,door)
        g.box(x,82.927,4.013,1.08,.150,.32,'室内 · 白灰')
        g.box(x,82.851,1.117,1.06,.191,.037,stone)
        g.rod((x+.387,82.844,2.101),(x+.387,82.786,2.101),.023,METAL)
        g.rod((x+.387,82.786,2.101),(x+.254,82.786,2.101),.013,METAL)
    g.box(24.886,82.822,2.697,.321,.072,.416,DARK)
    g.box(24.886,82.781,2.697,.285,.014,.382,GREEN)
    finish(g,'末跨·两端门扇与牌框',c,parent,aim,note)

def porch(c,parent):
    aim=(CENTRE,80.0,GRADE)
    info='末跨左右各一跑，中间方柱。既有铺地高差约 1.03 m，暂各六级，实际级数及院坪坡度待查。'
    for (x0,x1),side in zip(RUNS,('西','东')):
        g=Shape()
        for i in range(N):
            y0=FRONT+(BACK-FRONT)*i/N
            y1=FRONT+(BACK-FRONT)*(i+1)/N
            h=GRADE+(TOP-GRADE)*(i+1)/N
            span(g,x0,y0,GRADE,x1,y1,h-.031,STONE)
            span(g,x0-.003,y0-.018,h-.031,x1+.003,y1,h,STONE)
            span(g,x0,y0-.001,h-.043,x1,y0+.003,h-.031,JOINT)
            for j in (1,2):
                g.box(x0+(x1-x0)*j/3,(y0+y1-.016)*.5,h,.005,y1-y0+.016,.0015,JOINT)
        finish(g,'南廊末跨·'+side+'侧石阶',c,parent,aim,info)
    g=Shape()
    for x,w in ((WEST-.203,.408),(CENTRE,.466),(EAST_END+.203,.408)):
        span(g,x-w/2,78.89,GRADE,x+w/2,80.633,1.198,STONE)
        span(g,x-w/2+.01,78.89,1.198,x+w/2-.01,80.633,1.224,JOINT)
        span(g,x-w/2-.052,78.83,1.224,x+w/2+.052,80.633,1.353,STONE)
        for y in (79.46,80.05):
            g.box(x,y,1.353,w+.10,.006,.002,JOINT)
    span(g,CENTRE-.241,80.394,1.096,CENTRE+.241,81.184,4.163,KEY+'白釉砖')
    span(g,CENTRE-.230,80.20,1.353,CENTRE+.230,80.394,4.16,STONE)
    finish(g,'三道矮墙与方中柱',c,parent,aim,info)
    g=Shape()
    y0,y1=78.62,80.785
    z0,z1=3.626,4.094
    for a,b in ((17.07,CENTRE),(CENTRE,25.65)):
        # Two adjoining fabric widths, separate hems and a scalloped valance.
        g.shell([(a,y0,z0),(b,y0,z0),(b,y1,z1),(a,y1,z1)],
                [(a,y0,z0+.027),(b,y0,z0+.027),(b,y1,z1+.027),(a,y1,z1+.027)],KEY+'篷布')
        for x in (a+.046,(a+b)/2,b-.046):
            g.rod((x,y0,z0-.029),(x,y1,z1-.029),.031,METAL)
            g.rod((x,y0+.12,z0-.050),(x,y1,3.48),.022,METAL)
            g.box(x,y1-.04,3.79,.082,.091,.68,METAL)
        g.rod((a,y0,z0-.029),(b,y0,z0-.029),.031,KEY+'篷布包边')
        n=16
        for i in range(n):
            x0=a+(b-a)*i/n
            x1=a+(b-a)*(i+1)/n
            edge=[(x0+(x1-x0)*j/12,z0-.115-.069*sin(j*pi/12))for j in range(13)]
            loop=edge+[(x1,z0+.021),(x0,z0+.021)]
            g.shell([(x,y0-.033,z)for x,z in loop],[(x,y0-.048,z)for x,z in loop],KEY+'篷布')
            for (x,z),(u,h) in zip(edge,edge[1:]):
                g.rod((x,y0-.048,z),(u,y0-.048,h),.007,KEY+'篷布包边',6)
    g.box(21.36,80.741,4.14,8.74,.085,.138,METAL)
    g.box(21.36,80.747,3.475,8.74,.08,.075,METAL)
    finish(g,'末跨·双幅波边雨篷',c,parent,aim,'照片可见两幅波边，出挑、支撑、颜色及波数估计。')

def glazing(g,rail,a,b,origin,direction,count,floor,head):
    # World x/y change at the two returns. Bar depths are measured inwards.
    ox,oy=origin
    dx,dy=direction
    def box(part,u,v,z,w,t,h,m):
        part.box(ox+dx*u-dy*v,oy+dy*u+dx*v,z,
                 w if dx else t,t if dx else w,h,m)
    def rect(u0,u1,h0,h1,v,t,m):
        box(g,(u0+u1)*.5,v,(h0+h1)*.5,u1-u0,t,h1-h0,m)
    low,sill,high=floor+.178,floor+1.293,head-.558
    check(high-sill>1.0 and b-a>1,'Window registration')
    for level in (low,sill,high,head):
        rect(a,b,level-.034,level+.034,0,.080,GREEN)
    for u in (a,b):
        rect(u-.038,u+.038,low,head,0,.08,GREEN)
    for j in range(count+1):
        u=a+(b-a)*j/count
        if 0<j<count:
            rect(u-.033,u+.033,sill,high,.003,.067,GREEN)
            if count==4 and j==2:
                rect(u-.033,u+.033,low,head,.001,.077,GREEN)
        if j<count:
            v=a+(b-a)*(j+1)/count
            dep=.023 if count==4 and j in (1,3) else -.016
            rect(u+.027,v-.027,sill+.017,high-.017,dep,.010,GLASS)
            for edge in (u+.041,v-.041):
                rect(edge-.019,edge+.019,sill+.02,high-.02,dep,.03,GREEN)
        # Four horizontal bars below the broad top rail at the corner.
        box(rail,u,.124,floor+.701,.037,.036,1.053,METAL)
        box(rail,u,.077,floor+1.217,.040,.115,.038,METAL)
        box(rail,u,.12,floor+.184,.085,.087,.015,METAL)
    for i in range(2 if count==4 else 1):
        width=(b-a)/(2 if count==4 else 1)
        for z0,z1 in ((low,sill),(high,head)):
            rect(a+width*i+.015,a+width*(i+1)-.015,z0+.023,z1-.023,0,.012,GLASS)
    for z,thick in ((.293,.023),(.531,.025),(.783,.025),(1.022,.045),(1.242,.062)):
        box(rail,(a+b)*.5,.124,floor+z,b-a+.028,.045 if z<1.20 else .067,thick,METAL)

def corner(c,parent,building,offset):
    aim=(X,Y,0)
    a,b=Y-WIDTH/2,Y+WIDTH/2
    xt=X+DEPTH
    note='东侧凸窗及四条浅带依航拍，南返面和栏杆依转角近照。分格、尺寸、平台标高暂估。'
    for i,z in enumerate(BANDS):
        name=building+str(i+1)+'·'
        floor=z+.164
        head=BANDS[i+1]-.374 if i<3 else 17.456
        # Exposed edges on three sides, short tiled returns inside the bay.
        g=Shape()
        span(g,X-.032,a-.03,z-.347,xt+.041,b+.03,z+.134,STONE)
        span(g,xt+.041,a-.03,z-.347,xt+.056,b+.03,z+.344,WHITE)
        for y in (a-.033,b+.033):
            g.box((X+xt)/2,y,z,DEPTH+.076,.026,.69,WHITE)
        span(g,X-.018,a,z+.134,xt-.195,b,floor,KEY+'细斑米石')
        for j in range(1,6):
            g.box(X+(DEPTH-.195)*.5,a+WIDTH*j/6,floor,.001+DEPTH-.195,.006,.0015,JOINT)
        g.box(X+.775,Y,floor,.006,WIDTH,.0015,JOINT)
        span(g,xt-.195,a,z+.134,xt+.041,b,floor+.178,DARK)
        for s in (-1,1):
            edge=Y+s*WIDTH/2
            g.box((X+xt-.195)/2,edge-s*.09,floor+.081,DEPTH-.195,.210,.194,DARK)
            g.box(X+.041,edge-s*.104,(head+floor)/2,.164,.244,head-floor,BRICK)
            for j in range(5):
                g.box(X+.047,edge-s*.235,floor+.257+j*.219,.15,.024,.217,KEY+'白釉砖')
            g.box(X+.051,edge-s*.235,floor+1.254,.154,.025,.029,DARK)
        # The limit of the survey sits against the existing solid stair core.
        g.box(X+.001,Y,(floor+head)*.5,.024,WIDTH-.2,head-floor,WHITE)
        for j in range(12):
            for k in range(5):
                g.box(X+.021,Y+(j-5.5)*.31,floor+.257+k*.219,.018,.306,.215,KEY+'白釉砖')
        for h in (.083,1.252):
            g.box(X+.028,Y,floor+h,.031,WIDTH-.42,.166 if h<1 else .031,DARK)
        if i==3:span(g,X-.018,a-.04,head+.029,xt+.075,b+.04,head+.186,STONE)
        finish(g,name+'带下平台与石窗台',c,parent,aim,note,offset)
        panes,rails=Shape(),Shape()
        glazing(panes,rails,a,b,(xt,0),(0,1),4,floor,head)
        glazing(panes,rails,X+.12,xt,(0,a),(1,0),2,floor,head)
        glazing(panes,rails,-xt,-X-.12,(0,b),(-1,0),2,floor,head)
        finish(panes,name+'东窗和两侧转角',c,parent,aim,note,offset)
        finish(rails,name+'三面扶手和四道横栏',c,parent,aim,note,offset)

def isolate(old,out,part):
    # Keep the surveyed tower's main masonry, roof tray, gutters and parapet.
    drop={'石灰岩·浅米','玻璃·暗面','铝合金','象牙白·窗框','推窗·绿灰'}
    mesh=old.data
    cut={i for p in mesh.polygons if mesh.materials[p.material_index].name in drop for i in p.vertices}
    check(330<len(cut)<500,('Review tower surface',old.name,len(cut)))
    return clipped(old,KEY+part+'原砖体与天沟',out,lambda _,i:i in cut)

def ornaments(c,parent,name,offset):
    g=Shape()
    # Circular union of a glazed disk, the projecting rim and two cross bars.
    zc=19.186
    def point(i,r,x):
        t=2*pi*i/64
        return (x,Y+r*cos(t),zc+r*sin(t))
    g.rod((X-.008,Y,zc),(X+.044,Y,zc),.861,GREEN,64)
    g.rod((X+.042,Y,zc),(X+.061,Y,zc),.791,GLASS,64)
    for i in range(64):
        def edge(x):
            return [point(j,r,x)for j,r in ((i,.789),(i,.919),(i+1,.919),(i+1,.789))]
        g.shell(edge(X+.035),edge(X+.145),WHITE,(1,3))
    g.box(X+.119,Y,zc,.109,1.601,.081,WHITE)
    g.box(X+.119,Y,zc,.112,.083,1.603,WHITE)
    for z in (18.057,18.624,19.191):
        d0=sqrt(max(0.,.917**2-(z-zc)**2))
        if d0:
            for a,b in ((Y-3.104,Y-d0+.008),(Y+d0-.008,Y+3.104)):
                span(g,X-.008,a,z-.049,X+.098,b,z+.049,WHITE)
        else:g.box(X+.045,Y,z,.106,6.208,.098,WHITE)
        for y in (80.350,86.547):
            g.box(X-.794,y,z,1.788,.122,.098,WHITE)
    g.box(29.458,80.306,20.923,7.708,.201,.409,STONE)
    g.box(29.458,80.286,21.255,7.742,.203,.214,WHITE)
    g.box(33.322,Y,20.923,.215,6.30,.409,STONE)
    g.box(33.332,Y,21.255,.218,6.30,.214,WHITE)
    for y in (80.385,86.512):
        for z in (3.198,7.001,10.844,14.69):
            for i in (-1,1):
                for j in (-1,1):g.box(X-1.312+i*.189,y,z+j*.169,.369,.04,.329,WHITE)
    finish(g,name+'十字圆窗、三道回纹与嵌片',c,parent,(X,Y,zc),
           '两楼同一航拍可读十字和三道浅线，圆窗直径及嵌片高度估计。',offset)

def foot(c,parent):
    g=Shape()
    # Flat wall in the available south elevations, with framed plaque.
    # Leave the text blank. No invented lettering from distant originals.
    span(g,25.64,80.301,.046,33.271,80.531,1.343,STONE)
    span(g,32.955,80.406,.046,33.306,86.51,1.345,STONE)
    span(g,25.64,80.261,1.343,33.303,80.412,1.405,DARK)
    span(g,25.64,80.231,1.405,33.311,80.409,1.456,STONE)
    for z in (.456,.898):
        g.box(29.45,80.301,z,7.607,.008,.009,JOINT)
    for j in range(8):
        g.box(26.35+.917*j,80.301,.693,.008,.008,1.29,JOINT)
    g.box(27.5,80.352,2.971,.89,.087,.382,DARK)
    for s in (-1,1):
        g.box(27.5+s*.409,80.303,2.971,.011,.013,.323,KEY+'哑金')
        g.box(27.5,80.303,2.971+s*.153,.822,.013,.011,KEY+'哑金')
    finish(g,'仲云·南墙石脚与无字牌',c,parent,(29.46,80.31,.046),
           '校方广场旧照及末跨地面视角均见砖墙和石脚。只还原牌框，近年修缮后待复核。')

def inspect_views(full):
    markers={}
    for n,frames in (('24',(71,81)),('31',(191,201))):
        if n=='31' and not full:continue
        s=activate(n)
        for f,(label,pos,target,lens)in zip(frames,(
            ('末跨双阶和东墙',(21.59,69.4,2.88),(24.23,80.848,2.54),24),
            ('窗角和低栏',(33.523,84.501,8.26),(34.235,80.952,7.53),24))):
            check(not any(m.frame==f for m in s.timeline_markers),'Camera occupied')
            tag=KEY+n+'·'+label
            cam=d.objects.new(tag,d.cameras.new(tag))
            s.collection.objects.link(cam)
            cam.location=pos
            cam.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
            cam.data.lens=lens
            cam.data.clip_start=.025
            cam.data.clip_end=350
            s.timeline_markers.new(label,frame=f).camera=cam
            s.frame_end=max(s.frame_end,f)
            markers[n+'_'+str(f)]=cam.name
    return markers


TREE='常绿阔叶.011'
CROWN=KEY+'西阶·树冠让行'

def lift_tree():
    """Adjust only the overhanging branch. No translation of the root or trunk."""
    src=activate('31').objects[TREE]
    ids={s.name[:2]for s in src.users_scene}-set(REFS)
    col=group('仲云楼 · 西阶净空',ids)
    ob=src.copy()
    ob.name=CROWN
    ob.data=src.data.copy()
    ob.data.name=CROWN
    col.objects.link(ob)
    M=src.matrix_world.copy()
    inv=M.inverted_safe()
    check(abs(M.translation.x+18.22255)<.001 and abs(M.translation.y-76.79003)<.001,'Review west tree')
    def ramp(x):
        t=min(1.,max(0.,x))
        return t*t*(3.-2.*t)
    moved=0
    for v in ob.data.vertices:
        p=M@v.co
        f=ramp((p.y-77.05)/1.55)*ramp((4.74-p.z)/3.50)
        if f>0:
            v.co=inv@(p+Vector((0,-.25*f,1.0*f)))
            moved+=1
    check(0<moved<len(ob.data.vertices)//2,'Tree registration has changed')
    ob.data.update()
    ob['依据']='为模型西侧短阶让出净空，树干原位。树冠变化是通行修正。'
    displace(src)
    return moved

def west_clearance():
    old=activate('36').objects[TREE]
    before=old.matrix_world.copy()
    s=activate('31')
    ob=s.objects[CROWN]
    check(ob.data!=old.data and ob.matrix_world==before and ob.matrix_basis==old.matrix_basis and TREE not in s.objects
          and len(ob.data.vertices)==len(old.data.vertices),'West tree replacement')
    low=100.
    for v in ob.data.vertices:
        p=ob.matrix_world@v.co
        if -19.81<p.x<-17.63 and 78.05<p.y<81.45:
            top=.2857+.162*min(5,max(-1,(p.y-78.9299)//.307))
            low=min(low,p.z-top)
    check(2.1<low<5.,('Check foliage',low))
    hits=0
    for i in range(45):
        for j in range(81):
            x=-19.666+1.89*i/44
            y=78.06+2.67*j/80
            floor=.2857+.162*min(5,max(-1,(y-78.9299)//.307))
            check(cast(ob,x,y,floor,(0,0,1),2.1)is None,('Low branch',x,y))
            hits+=1
    return dict(probes=hits,checked_height_m=2.1)

def apply(full):
    prev=bpy.context.scene
    try:
        active=activate('24')
        palette()
        live={'24','25'}|({'31'}if full else set())
        outer={s.name[:2]for s in d.objects[TOWER].users_scene}if full else set()
        link=group('24 · 12  仲云楼首层末跨',live)
        copy,n=open_last(active.objects[BASE],link,True)
        # The common geometry is attached to a registered, zero-offset datum.
        where=live|outer
        env=group('仲云楼 · 廊下双阶与东窗',where)
        parent=copy.parent
        if full:
            s=activate('01')
            parent=d.objects[TOWER].parent
            outside=group('仲云楼 · 室外版末跨',outer)
            open_last(s.objects[OUT],outside,False)
            isolate(s.objects[TOWER],outside,'仲云外·')
            ns=group('希文楼 · 玻璃梯窗',where)
            obj=s.objects[TOWER+'.001']
            np=obj.parent
            isolate(obj,ns,'希文·')
            ornaments(ns,np,'希文·',NORTH)
            corner(ns,np,'希文窗',NORTH)
            for num in (309,310,311,312,385,386,387,388):
                displace(d.objects['铝合金窗组.'+str(num)])
            for label in LEGACY+RECESS:displace(d.objects[label])
            lift_tree()
            activate('31')
            isolate(d.objects['合 · '+TOWER],link,'仲云合·')
        else:
            # Only a return in the room edition. Leave the historic component
            # crop unaltered and give the new landings a backing.
            g=Shape()
            span(g,26.45,80.388,.965,33.265,86.507,20.816,BRICK)
            span(g,25.639,80.388,.965,26.45,81.424,20.816,BRICK)
            span(g,25.639,80.335,20.816,33.375,86.534,21.409,BRICK)
            span(g,25.555,80.264,21.409,33.439,86.575,21.463,STONE)
            span(g,25.64,80.488,.023,33.19,86.51,.965,STONE)
            finish(g,'室内版·梯窗背衬范围',env,parent,(29.5,83.4,0),
                   '仅补室内版窗台后墙和砖体，西侧衔接以整校版为准。')
        porch(env,parent)
        threshold(env,parent)
        foot(env,parent)
        ornaments(env,parent,'仲云·',(0,0,0))
        corner(env,parent,'仲云窗',(0,0,0))
        marks=inspect_views(full)
        bpy.context.view_layer.update()
        return dict(objects=sorted(o.name for o in d.objects if o.name.startswith(KEY)),
                    groups=[link.name,env.name]+([outside.name,ns.name]if full else []),
                    markers=marks,retired=[BASE]+([OUT,TREE,TOWER,'合 · '+TOWER,TOWER+'.001',*LEGACY,*RECESS]+['铝合金窗组.'+str(k) for k in (309,310,311,312,385,386,387,388)]if full else []),
                    removed_vertices=n,estimated_band_centers_m=BANDS,estimated_risers=N,
                    projected_depth_m=DEPTH,glazing_width_m=WIDTH,checks=verify(full))
    finally:
        bpy.context.window.scene=prev
        bpy.context.view_layer.update()

def cast(o,x,y,z,direction=(0,0,-1),distance=2.1):
    inv=o.matrix_world.inverted_safe()
    hit,v,_,_=o.ray_cast(inv@Vector((x,y,z)),inv.to_3x3()@Vector(direction),distance=distance)
    if hit:return o.matrix_world@v

def verify(full):
    s=activate('31'if full else'24')
    check(LIVE in s.objects and BASE not in s.objects,'Live porch not isolated')
    check(BASE in scene('37').objects and LIVE not in scene('37').objects,'Lost original room gallery')
    if full:
        check(BASE in scene('36').objects and LIVE not in scene('36').objects,'Lost original joint gallery')
        for a in LEGACY:
            check(a in scene('36').objects and all(a not in scene(n).objects for n in ('01','31','24','25')),
                  'Legacy entrance exposure '+a)
        for n in ('01','31','24','25'):
            for o in ('仲云·南墙石脚与无字牌','希文窗4·东窗和两侧转角','仲云窗4·东窗和两侧转角'):
                check(KEY+o in scene(n).objects,('Missing bay',n,o))
        check(all(OUT not in scene(n).objects for n in ('01','31')),'Outdoor railing survived')
    walk=total=bearings=0
    for (a,b),side in zip(RUNS,('西','东')):
        ob=s.objects[KEY+'南廊末跨·'+side+'侧石阶']
        for i in range(15):
            x=a+.12+(b-a-.24)*i/14
            for j in range(N):
                y=FRONT+(j+.5)*(BACK-FRONT)/N
                h=GRADE+(TOP-GRADE)*(j+1)/N
                pt=cast(ob,x,y,1.24)
                check(pt and abs(pt.z-h)<.002,('Step profile',x,y,h))
                low=cast(ob,x,y,.01,(0,0,1))
                check(low and abs(low.z-GRADE)<.00003,'Missing stone')
                if full:
                    a0=cast(s.objects['入口硬地与楼前小径'],x,y,.18)
                    check(a0 and low.z<=a0.z+.00003,('Floating stone',x,y,low,a0))
                    bearings+=1
                total+=1
            for h in (1.26,1.7,2.19,2.74,3.06):
                for item in (s.objects[LIVE],s.objects[KEY+'三道矮墙与方中柱'],s.objects[KEY+'末跨·双幅波边雨篷']):
                    check(cast(item,x,80.18,h,(0,1,0),1.4)is None,('Blocked run',x,h,item.name))
                walk+=1
    for x in (18.58,19.30,19.98,20.66,22.27,22.96,23.66,24.35):
        for z in (2.22,3.14):
            panel=cast(s.objects[KEY+'末跨·两组四格窗与砖裙'],x,82.32,z,(0,1,0))
            check(panel and 82.88<panel.y<82.91,('Recess glazing',x,z,panel))
    for x in (17.374,25.614):
        leaf=cast(s.objects[KEY+'末跨·两端门扇与牌框'],x,82.32,2.1,(0,1,0))
        check(leaf and 82.83<leaf.y<82.85,'Recess door')
    from zhongyun_stair import BAY, BAYS, MIDS
    connected=BAY in s.objects
    cores=0
    for name,q in [('仲云窗',(0,0,0))]+([('希文窗',NORTH)]if full else []):
        dx,dy,_=q
        for i,z in enumerate(BANDS):
            t=KEY+name+str(i+1)+'·'
            adjusted=connected and name=='仲云窗' and i<len(MIDS)
            floor=s.objects[BAYS[i] if adjusted else t+'带下平台与石窗台']
            surface=MIDS[i] if adjusted else z+.164
            glass=s.objects[t+'东窗和两侧转角']
            bars=s.objects[t+'三面扶手和四道横栏']
            for offset in (-1.,0.,1.):
                v=cast(floor,X+dx+.762,Y+dy+offset,z+1.)
                check(v and abs(v.z-surface)<.002,'Platform contact')
            for dh in (.293,.531,.783,1.022,1.242):
                v=cast(bars,X+dx+.3,Y+dy+.314,z+.164+dh,(1,0,0))
                check(v and 1.67<v.x-X-dx<1.80,'Railing')
            v=cast(glass,X+dx+.3,Y+dy+.314,z+1.84,(1,0,0))
            check(v and abs(v.x-X-dx-DEPTH)<.04,'Bay glass')
            cores+=1
    for n,frames in [('24',(71,81))]+([('31',(191,201))]if full else []):
        for frame in frames:
            m=next(m for m in scene(n).timeline_markers if m.frame==frame)
            check(m.camera and m.camera.name.startswith(KEY+n) and m.camera.name in scene(n).objects,'Inspection camera')
    return dict(runs=2,step_rays=total,support_rays=bearings,clear_rays=walk,
                bay_levels=cores,west=west_clearance()if full else {},south_opening='last bay',vertical_connection=connected)
