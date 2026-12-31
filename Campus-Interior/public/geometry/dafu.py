# SPDX-License-Identifier: GPL-3.0-or-later
"""Dafu Library. From the surveyed forecourt to the first interior landing.

Local +X east, +Y away from the glass. Keep the outside stair, portal pitches,
nameplates, canopy and high windows. The plan beyond the west reveal is unknown.
"""
from math import cos,sin,pi,tau,radians,sqrt
from random import Random
from mathutils import Matrix,Vector
from kit import bpy,bmesh,d,Shape,activate,scene
from survey_parts import (Study,nearby,place,require,colour,cuboid,section,radial,ball,beam,
                          clone,cut_components,on_master,tree,check_views,grain)
from dafu_letters import GLYPHS,EM

KEY='J5·达夫厅·'
FACE='横向高窗与铜框门'
SOUTH='钱宁楼 · 第四象限圆弧外廊'
FRAME=place(0,148.,0)
W,E=-16.48,2.35
HI,LO=2.840,1.928
RISE=(HI-LO)/6
STEP=.300
X,Y,R=-9.11,7.06,3.91
BACK=8.98
SWEEP=pi/2
PITCH=pi/96
A0=-pi/2
PORTALS=((-13.32,-11.127,2),(-10.985,-6.385,4),(-6.046,-1.446,4),(-1.198,.896,2))
NOTE='达夫一层 · 南侧四跨依原件。六级下行、转角木座和两边展墙按多向实拍，进深和高差为估计。'
VIEWS=(
    ('南门向内',1,(-7.93,-2.84,4.37),(-10.48,3.65,3.86),22),
    ('校训墙',11,(-7.47,3.44,4.38),(-15.3,2.752,3.33),29),
    ('分段木座',21,(-5.72,6.81,4.18),(-10.33,3.438,3.188),23),
    ('低厅回望',31,(-11.26,7.51,3.751),(-7.67,2.94,3.365),22),
    ('玻璃双扇',41,(-3.61,5.39,4.19),(-3.1,8.76,4.02),24),
    ('东墙与沙发',51,(-4.65,7.821,4.28),(.413,2.51,3.755),25),
    ('石阶内弧',61,(-11.53,5.79,3.25),(-6.08,5.81,2.79),24),
    ('出门看前庭',71,(-3.77,3.04,4.43),(-4.20,-6.13,3.55),26),
    ('从前庭上来',81,(-7.20,-12.35,3.15),(-7.01,.20,4.0),28))
MASTERS=(331,341,351,361,371,381,391,401,411)

def palette():
    data={
        '石面':((.508,.369,.212),.26),'交界':((.323,.212,.123),.56),
        '浅阶':((.545,.423,.257),.34),'立板':((.464,.338,.203),.49),
        '瓷黑':((.046,.039,.033),.32),'暖墙':((.826,.79,.688),.69),
        '顶面':((.874,.854,.787),.64),'槽底':((.268,.235,.195),.66),
        '弧座':((.537,.298,.101),.465),'收口':((.352,.188,.075),.56),
        '褐框':((.147,.047,.017),.30,.18),'铝边':((.469,.508,.509),.24,.75),
        '门框':((.455,.192,.036),.42),'玻璃':((.407,.648,.646),.195,.04,.077),
        '绿条':((.018,.113,.083),.39),'雾面':((.6,.711,.695),.46),
        '湖蓝':((.265,.509,.636),.38),'黄铜':((.661,.397,.137),.28,.61),
        '展板':((.141,.053,.025),.39),'棕赤':((.098,.031,.014),.465),
        '米金':((.884,.685,.393),.36,.17),'深墨':((.072,.039,.023),.47),
        '纸面':((.795,.699,.53),.65),'朱砂':((.427,.032,.012),.63),
        '枫色':((.538,.261,.123),.68),'展牌':((.912,.870,.759),.60),
        '陶盆':((.080,.052,.034),.45),'陶土':((.029,.017,.014),.93),
        '老叶':((.030,.122,.027),.44),'新叶':((.094,.242,.051),.39),
        '叶背':((.053,.166,.047),.54),'橙皮':((.679,.197,.039),.39),
        '坐垫':((.815,.302,.073),.48),'明线':((.362,.076,.009),.47),
        '桌面':((.427,.756,.745),.095,.03,.26),'灯芯':((1.,.839,.612),.41,0.,1.,2.3),
        '墨钢':((.035,.026,.022),.32,.56),'伞布':((.302,.023,.048),.78),
        '伞边':((.451,.057,.087),.73),'桌面木':((.171,.069,.026),.57),
        '絮白':((.864,.877,.864),.67),'消光':((.042,.032,.027),.81),
        '灰石':((.427,.407,.369),.65),'砖面':((.426,.153,.078),.68),
    }
    palette={label:colour(KEY+label,*args)for label,args in data.items()}
    for label in ('石面','浅阶','灰石'):
        grain(palette[label],127.,.00072,.46)
    for label in ('橙皮','坐垫'):
        grain(palette[label],225.,.00047,.18)
    for label in ('弧座','展板','棕赤','枫色'):
        grain(palette[label],9.4,.00036,.13,(4.,4.,.48))
    return palette

def notch(shell):
    # The south curtain of the main library is a single 38.5 m quad.
    # Subdivide its interior, keeping the original four perimeter edges,
    # winding, material and interpolated UVs. No Boolean on the curved exterior.
    me=shell.data
    require(len(me.vertices)==3600 and len(me.polygons)==2684,'Dafu south envelope changed')
    bm=bmesh.new()
    try:
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        old=bm.faces[95]
        corners=[v for v in old.verts]
        world=shell.matrix_world
        inv=world.inverted()
        coords=[world@v.co for v in corners]
        expected=[(-21.25948,1.40433),(17.25962,1.40433),(17.25962,13.85691),(-21.25948,13.85691)]
        require(len(old.verts)==4 and all(abs(v.x-x)+abs(v.y-152.65352)+abs(v.z-z)<.001
                for v,(x,z)in zip(coords,expected)),'Dafu wall loop changed')
        inner=[]
        for x,z in ((-18.88,1.78),(2.50,1.78),(2.50,5.536),(-18.88,5.536)):
            inner.append(bm.verts.new(inv@Vector((x,coords[0].y,z))))
        mat=old.material_index
        layers=list(bm.loops.layers.uv.values())
        uv=[[l[k].uv.copy() for l in old.loops] for k in layers]
        bm.faces.remove(old)
        for i in range(4):
            j=(i+1)%4
            f=bm.faces.new((corners[i],corners[j],inner[j],inner[i]))
            f.material_index=mat
            for l in f.loops:
                v=world@l.vert.co
                a=(v.x-coords[0].x)/(coords[1].x-coords[0].x)
                b=(v.z-coords[0].z)/(coords[3].z-coords[0].z)
                for k,(p,q,r,t) in zip(layers,uv):
                    l[k].uv=p.lerp(q,a).lerp(t.lerp(r,a),b)
        bm.to_mesh(me)
    finally:
        bm.free()
    me.update()

def connect():
    facade=clone(FACE,KEY+'原门楣与砖带')
    # Remove the shallow substitute backdrop, false partitions, transom
    # mockups and old door leaves together. Keep every upstairs vertex.
    inv=facade.matrix_world.inverted()
    for i in (0,2,3):
        for v in list(facade.data.vertices)[i*8:i*8+8]:
            p=facade.matrix_world@v.co
            if p.y>151:
                p.y=148.315
                v.co=inv@p
    cut_components(facade,range(32,1396),1772)
    shell=clone(SOUTH,KEY+'主体南墙留口')
    notch(shell)
    return on_master({FACE:facade,SOUTH:shell})

def relief(g,word,origin,right,height,mat,advance=1.12,vertical=True,thick=.006):
    u=Vector(right)
    z=Vector((0,0,1))
    normal=u.cross(z)
    for i,char in enumerate(word):
        center=Vector(origin)+(-z if vertical else u)*i*height*advance
        for points,edges,tris in GLYPHS[char]:
            n=len(points)
            vs=[tuple(center+(u*x+z*y)*height/EM+normal*d)
                for d in (0,thick)for x,y in points]
            fs=[(a,b,n+b,n+a)for a,b in edges]
            fs.extend((c,b,a)for a,b,c in tris)
            fs.extend((n+a,n+b,n+c)for a,b,c in tris)
            g.solid(vs,fs,mat)

def floors(st,p):
    floor,joints,run,trim,seat=[Shape()for _ in range(5)]
    # Higher lobby and lower gallery meet at a straight / quarter circle / straight curve.
    high=[(W,-.12),(E,-.12),(E,BACK),(X+R,BACK)]
    high.extend((X+R*cos(i*PITCH),Y-R*sin(i*PITCH)) for i in range(49))
    high.append((W,Y-R))
    section(floor,high,LO-.021,HI,p['石面'])
    low=[(W,Y-R+5*STEP),(X,Y-R+5*STEP)]
    low.extend((X+(R-5*STEP)*sin(i*PITCH),Y-(R-5*STEP)*cos(i*PITCH)) for i in range(1,49))
    low.extend(((X+R-5*STEP,BACK),(W,BACK)))
    section(floor,low,LO-.161,LO,p['石面'])
    cuboid(floor,W,.31,1.58,E,Y-R,LO-.021,p['立板'])
    # The wall-side skirt follows the rise instead of crossing the treads.
    for k in range(6):
        z=HI-k*RISE
        a=R-k*STEP
        if k:
            cuboid(run,W,Y-a-STEP,LO-.021,X,Y-a,z,p['浅阶'])
            radial(run,X,Y,A0,0,a,a+STEP,LO-.021,z,p['浅阶'],48)
            cuboid(run,X+a,Y,LO-.021,X+a+STEP,BACK,z,p['浅阶'])
        cuboid(trim,W,Y-a,z-.017,X,Y-a+.009,z,p['交界'])
        radial(trim,X,Y,A0,0,a-.009,a,z-.017,z,p['交界'],48)
        cuboid(trim,X+a-.009,Y,z-.017,X+a,BACK,z,p['交界'])
        cuboid(trim,X+a-.009,BACK-.134,z-RISE,X+a+STEP,BACK-.026,z+.007,p['瓷黑'])
        cuboid(trim,X+a-.012,BACK-.034,z-.019,X+a+STEP,BACK,z+.157,p['瓷黑'])
        for u in (-14.99,-13.49,-11.99,-10.49):
            cuboid(joints,u,Y-a-STEP,z,u+.0025,Y-a,z+.00065,p['交界'])
    a,b=A0+10*PITCH,A0+23*PITCH
    for i,(i0,i1,level) in enumerate(((-1,1,HI+.36),(1,3,HI+.014),(3,4,LO+.597),(4,6,LO+.303))):
        # Four continuous timber caps, with stepped returns sitting on the flight.
        r0=R-STEP*i1 if i1!=6 else R-1.626
        r1=R-STEP*i0 if i0!=-1 else R+.168
        radial(seat,X,Y,a,b,r0,r1,level-.042,level,p['弧座'],13)
        for j in range(i0,i1):
            base=HI-RISE*(j+1)
            rr=max(r0,R-STEP*(j+1))
            end=min(r1,R-STEP*j)
            radial(seat,X,Y,a,b,rr+.0006,end-.0006,base,level-.042,p['弧座'],13)
        radial(seat,X,Y,a,b,r0-.001,r0+.001,level-.026,level-.018,p['收口'],13)
    # Grout only on the flats. Curved end pieces are trimmed to the arc.
    for n in range(1,19):
        x=W+n*.99
        if x<X:
            y=Y-R
        elif x<X+R:
            y=Y-sqrt(R**2-(x-X)**2)
        else:
            y=BACK
        cuboid(joints,x,.18,HI,x+.0026,y-.01,HI+.0007,p['交界'])
        r=R-5*STEP
        if x<X+r:
            y0=Y-sqrt(r*r-max(0,x-X)**2)
            cuboid(joints,x,y0+.008,LO,x+.0028,BACK,LO+.0007,p['交界'])
    for n in range(1,9):
        y=.165+.99*n
        x0=W if y<Y-R else X+sqrt(R**2-max(Y-y,0)**2)
        cuboid(joints,x0+.01,y,HI,E,y+.0025,HI+.0006,p['交界'])
        if y>Y-R+1.5:
            x1=X+sqrt((R-1.5)**2-max(Y-y,0)**2)
            cuboid(joints,W,y,LO,x1-.01,y+.003,LO+.0006,p['交界'])
    st.add('地面','门厅与低厅',floor)
    st.add('地面','磨石分仓',joints)
    st.add('地面','六级直段和弧段',run)
    st.add('地面','前沿和黑石踢脚',trim)
    st.add('家具','内弧四段木座',seat)

def surround(st,p):
    walls,returns,ceiling,rails=[Shape()for _ in range(4)]
    # Above the older full-width lintel, preserve the original model unchanged.
    cuboid(walls,W-.12,.295,LO-.06,W,5.47,5.536,p['暖墙'])
    cuboid(walls,W-.12,5.47,4.19,W,7.59,5.536,p['暖墙'])
    cuboid(walls,W-.12,7.59,LO-.06,W,BACK,5.536,p['暖墙'])
    cuboid(walls,W-.12,BACK,LO-.06,E+.12,BACK+.12,5.536,p['暖墙'])
    cuboid(walls,E,.292,LO-.06,E+.12,BACK,5.536,p['暖墙'])
    for x0,x1 in ((W,-13.314),(.877,E)):
        cuboid(walls,x0,.309,HI,x1,.365,5.536,p['暖墙'])
    # Short measurable reveal only, not a speculative network of rooms.
    cuboid(returns,W-2.17,5.423,LO-.16,W,7.632,LO,p['石面'])
    for y in (5.428,7.634):
        returns.box(W-1.085,y,LO+1.69,2.17,.092,3.38,p['暖墙'])
        returns.box(W-1.085,y,LO+.12,2.17,.117,.24,p['瓷黑'])
        returns.box(W-1.085,y,LO+1.27,2.17,.121,.025,p['收口'])
    returns.box(W-2.185,6.526,LO+1.20,.06,2.25,2.45,p['雾面'])
    for i in range(4):
        returns.box(W-2.14,5.474+i*.69,LO+1.15,.035,.046,2.3,p['褐框'])
    returns.box(W-1.08,6.526,4.255,2.16,2.16,.13,p['顶面'])
    for y in (5.478,7.58):
        returns.box(W+.004,y,LO+1.127,.13,.064,2.254,p['褐框'])
        returns.box(W-.748,6.53+(y-6.53)*.91,LO+1.038,1.215,.022,2.076,p['玻璃'])
        returns.box(W-.144,6.53+(y-6.53)*.91,LO+1.038,.045,.044,2.076,p['褐框'])
    returns.box(W,6.53,4.175,.132,2.16,.06,p['褐框'])
    returns.box(W+.018,6.53,LO+.003,.13,2.11,.006,p['瓷黑'])
    returns.box(W-1.02,6.53,4.184,.37,.37,.018,p['灯芯'])
    # Raised centre, double reveal and flush-beam track heads.
    cuboid(ceiling,W,.26,5.476,E,BACK,5.533,p['顶面'])
    for x in (W+.404,-5.068,E-.441):
        ceiling.box(x,4.62,5.403,.235,8.72,.146,p['顶面'])
        ceiling.box(x+.15,4.62,5.456,.062,8.72,.039,p['槽底'])
    for y in (.59,8.63):
        ceiling.box((E+W)/2,y,5.398,E-W,.298,.156,p['顶面'])
    for j,(x,y,dx,dy,count) in enumerate(((W+.75,.74,0.,4.37,8),(-16.14,1.01,2.57,0.,4),
                    (E-.77,.87,0.,7.64,11),(W+.58,BACK-.74,17.7,0.,16))):
        rails.box(x+dx*.5,y+dy*.5,5.298,dx+.038,dy+.038,.048,p['暖墙'])
        for n in range(count):
            u=x+dx*(n+.5)/count
            v=y+dy*(n+.5)/count
            tip=Vector(((-.076,0,-.159),(0,-.075,-.162),(.075,0,-.162),(0,.08,-.166))[j])
            top=Vector((u,v,5.256))
            rails.rod((u,v,5.296),top,.012,p['铝边'])
            rails.rod(top,top+tip,.049,p['顶面'],16)
            rails.rod(top+tip,top+tip*1.02,.042,p['灯芯'],16)
    st.add('围合','展厅墙面',walls)
    st.add('围合','西侧门套和短廊',returns,note='门洞与开扇可见。西侧遮挡，短廊末为可拆分界，不表示房间布局。')
    st.add('顶棚','叠级吊顶与收边',ceiling)
    st.add('顶棚','四道轨灯',rails)

def glazing(st,p):
    # Side panes, operable pairs, clear transoms and continuous safety stripes.
    outer,pillars=Shape(),Shape()
    for i,x in enumerate((-11.063,-6.215,-1.368)):
        pillars.box(x,.04,4.188,.369,.371,2.712,p['暖墙'])
        pillars.box(x,.099,2.951,.394,.297,.231,p['瓷黑'])
    y=-.01
    for j,(a,b,count) in enumerate(PORTALS):
        w=(b-a)/count
        mid=(a+b)/2
        for i in range(count+1):
            x=a+w*i
            outer.box(x,y,5.235,.048,.111,.582,p['褐框'])
            if not(count==4 and i==2):
                outer.box(x,y,3.894,.052,.12,2.132,p['褐框'])
        for z in (4.977,5.504):
            outer.box(mid,y,z,b-a,.116,.06,p['褐框'])
        for i in range(count):
            x=a+i*w
            outer.box(x+w*.5,y,5.239,w-.048,.013,.464,p['玻璃'])
            movable=count==4 and i in (1,2)
            sign=1 if i==1 else -1
            pivot=x+.032 if sign>0 else x+w-.032
            leaf=Shape() if movable else outer
            m=x+w*.5
            leaf.box(m,y,3.901,w-.112,.012,1.974,p['玻璃'])
            for z in (2.888,4.913):
                leaf.box(m,y,z,w-.055,.072,.065,p['褐框'])
            for u in (x+.046,x+w-.046):
                leaf.box(u,y,3.899,.038,.069,2.006,p['褐框'])
            leaf.box(m,y,3.835,w-.095,.023,.107,p['绿条'])
            for side in (-1,1):
                leaf.rod((m-.135,y+side*.011,3.835),(m-.135,y+side*.014,3.835),.033,p['米金'],16)
                for l in range(8):
                    leaf.box(m-.073+l*.032,y+side*.013,3.835,.019,.002,.028,p['米金'])
            if movable:
                u=pivot+sign*(w-.126)
                for side in (-1,1):
                    v=y+.105*side
                    leaf.rod((u,v,3.426),(u,v,4.29),.015,p['黄铜'],12)
                    for z in (3.501,4.214):
                        leaf.rod((u,y,z),(u,v,z),.014,p['黄铜'])
                for z in (3.046,4.578):
                    outer.rod((pivot,y,z),(pivot,y,z+.127),.018,p['黄铜'])
                # Open inwards; the clear axis remains between the two leaves.
                ob=st.add('玻璃门',('西' if j==1 else '东')+'门·'+('左扇' if i==1 else '右扇'),
                          leaf,(pivot,y,HI+.015),angle=radians(sign*76.))
                ob['开启']='绕局部 Z 轴，0° 闭合。开启角度按照片估算。'
        outer.box(mid,-.21,HI-.003,b-a+.06,.433,.011,p['铝边'])
    st.add('玻璃门','柱内抹面',pillars)
    st.add('玻璃门','通长玻璃和分窗',outer)
    # Frosted side door with two mirrored blue leaves and a brass lock.
    g=Shape()
    mx=-2.965
    g.box(mx,BACK-.027,HI+1.123,1.984,.051,2.246,p['收口'])
    g.box(mx,BACK-.064,HI+1.131,1.893,.053,2.262,p['门框'])
    for side in (-1,1):
        x=mx+.414*side
        g.box(x,BACK-.095,HI+1.059,.818,.036,2.118,p['收口'])
        g.box(x,BACK-.122,HI+1.054,.793,.031,2.090,p['门框'])
        g.box(x,BACK-.143,HI+1.069,.548,.015,1.815,p['雾面'])
        pts=[]
        for i in range(18):
            t=i/17
            u=mx+side*(.144+.088+.222*t**2.86)
            z=HI+.162+1.814*t
            pts.append((u,BACK-.154,z))
        vs=[(mx+side*.142,BACK-.154,HI+.162),*pts,(mx+side*.142,BACK-.154,HI+1.976)]
        if side<0: vs.reverse()
        g.shell([(u,v+.002,w)for u,v,w in vs],vs,p['湖蓝'])
        for a,b in zip(pts,pts[1:]):
            g.rod(a,b,.006,p['黄铜'],8)
        for z in (HI+.749,HI+1.384):
            g.box(x,BACK-.159,z,.558,.009,.014,p['收口'])
        x=mx+.075*side
        g.rod((x,BACK-.218,HI+.948),(x,BACK-.218,HI+1.245),.014,p['黄铜'],12)
        for z in (HI+.968,HI+1.225):
            g.rod((x,BACK-.135,z),(x,BACK-.218,z),.023,p['黄铜'],12)
    g.box(mx,BACK-.122,HI+.013,1.9,.252,.026,p['瓷黑'])
    st.add('围合','北墙双扇弧纹磨砂门',g)

def displays(st,p):
    g,t,e=Shape(),Shape(),Shape()
    g.box(W+.041,2.835,3.641,.086,4.934,3.388,p['展牌'])
    titles=('办学愿景','育人目标','办学理念','文化精神','核心品质','校训')
    for j,title in enumerate(titles):
        y=.42+j*.708
        bottom=HI if j<4 else HI-(2 if j==4 else 4)*RISE
        cuboid(g,W+.083,y,bottom,W+.118,y+.692,5.073,p['展板'if j%2 else'棕赤'])
        g.box(W+.121,y+.693,(bottom+5.073)/2,.01,.013,5.073-bottom,p['米金'])
        relief(t,title,(W+.12,y+.106,4.92),(0,1,0),.090,p['米金'],1.23)
        if j<3:
            lines=(('创示范表率型名校','育专家型学习者','做教育家型教师'),
                   ('追求卓越引领未来的时代青年','培育有家国情怀与人文精神'),
                   ('为教师的职业幸福铺路','为学生的卓越发展奠基'))[j]
            for k,line in enumerate(lines):
                relief(t,line,(W+.121,y+.294+.144*k,4.54),(0,1,0),.079,p['米金'],1.278,thick=.003)
        elif j==3:
            for q,line in enumerate(('高品质生活','高水平学习','高境界做人')):
                relief(t,line,(W+.121,y+.267+.157*q,4.385),(0,1,0),.126,p['米金'],1.135)
        elif j==4:
            for k,line in enumerate(('高远','正气','自主','务实')):
                relief(t,line,(W+.121,y+.393,4.651-k*.401),(0,1,0),.134,p['米金'])
        else:
            for k,line in enumerate(('立志','努力','为公')):
                relief(t,line,(W+.121,y+(.478 if k!=1 else .254),4.597-.578*k),(0,1,0),.210,p['米金'])
    relief(t,'浙江省杭州第二中学',(W+.104,4.966,4.525),(0,1,0),.166,p['深墨'])
    g.rod((W+.08,4.966,4.884),(W+.118,4.966,4.884),.14,p['黄铜'],32)
    g.rod((W+.118,4.966,4.884),(W+.121,4.966,4.884),.114,p['绿条'],32)
    for a in (0,tau/3,2*tau/3):
        ball(g,W+.125,4.966+.05*sin(a),4.884+.05*cos(a),.005,.037,.037,p['米金'],10,6)
    for x,y,z,a,b,c in ((W+.087,2.826,5.226,.009,4.848,.017),
                          (W+.087,5.231,3.693,.009,.022,3.086)):
        g.box(x,y,z,a,b,c,p['黄铜'])
    # Opposite timeline and north gallery. Generic shapes stand in for
    # unrecorded exhibit content rather than reproducing people or notices.
    e.box(W+1.494,.401,4.073,2.965,.063,2.414,p['枫色'])
    for j in range(3):
        e.box(W+.563+j*.921,.452,4.146,.881,.032,1.362,p['纸面'])
        for k in range(3):
            e.box(W+.563+j*.921,.472,4.577-.424*k,.749,.012,.363,p['展板' if (j+k)%2 else '收口'])
            for l in range(4):
                e.box(W+.326+j*.921+.15*l,.481,4.561-.424*k,.116,.006,.113+.05*((l+j)%4),p['枫色'])
    e.box(E-.034,4.83,4.109,.061,6.34,2.23,p['纸面'])
    e.box(E-.087,4.83,4.165,.038,6.3,.021,p['黄铜'])
    for i in range(11):
        y=2.052+i*.554
        e.box(E-.082,y,4.354,.028,.018,.39,p['朱砂'])
        e.box(E-.111,y,4.543,.026,.327,.133,p['朱砂'])
        for j in range(4):
            e.box(E-.090,y,3.946-j*.087,.011,.381-j*.027,.024,p['枫色'])
    for x,w,fill in ((-5.65,3.1,'朱砂'),(-.08,3.15,'纸面')):
        e.box(x,BACK-.045,4.096,w,.081,2.1,p[fill])
        for j in range(3):
            e.box(x-.14,BACK-.093,4.47-j*.303,w*.56-j*.13,.022,.046,p['纸面' if fill=='朱砂' else '朱砂'])
    # Simple abstract, framed exhibits in the unphotographed return.
    e.box(-12.,BACK-.048,3.562,7.632,.09,2.836,p['展牌'])
    for i in range(4):
        e.box(-14.774+i*1.86,BACK-.11,3.597,1.656,.038,2.113,p['枫色'])
        e.box(-14.774+i*1.86,BACK-.137,3.597,1.605,.023,2.062,p['纸面'])
        xx=-14.774+i*1.86
        yy=BACK-.153
        for k in range(8):
            length=.586-.044*((k*11+i)%3)
            e.box(xx+.098+length/2,yy,3.494-k*.087,length,.009,.010,p['收口'])
        for k in range(3):
            e.box(xx-.31,yy,4.22-k*.125,.612-.052*k,.009,.024,p['朱砂'])
        for k in range(6):
            h=.662+.203*sin(i+k*.79)
            e.box(xx-.61+k*.11,yy,2.75+h/2,.08,.009,h,p['展板' if k%3 else '枫色'])
        e.box(xx+.369,yy,3.966,.593,.012,.694,p['枫色'])
        for k in range(5):
            e.box(xx+.139+k*.114,yy-.008,3.895,.086,.006,.262+(k%2)*.182,p['纸面'])
    st.add('展陈','校训六屏与金边',g)
    st.add('展陈','校训与校名浮字',t,note='照片可辨的校训、校名、分栏标题与主要短句。开源书体近似，未复刻原版书法。')
    st.add('展陈','两侧展墙示意',e,note='展板外形和相对位置按现场拟合，内图、长文和不可读段落省略。')

def pot(g,p,x,y,z,r,h,rng):
    g.rod((x,y,z),(x,y,z+h*.284),r*.71,p['陶盆'],22,r)
    g.rod((x,y,z+h*.267),(x,y,z+h*.296),r*1.055,p['陶盆'],22)
    g.rod((x,y,z+h*.296),(x,y,z+h*.30),r*.95,p['陶土'],22)
    for k in range(24):
        a=k*2.40+rng.random()*.25
        reach=(.18+.30*(1-k/24))*h*rng.uniform(.78,1.06)
        rise=h*(.269+.38*k/24)*rng.uniform(.84,1.08)
        u=Vector((cos(a),sin(a),0))
        v=Vector((-u.y,u.x,0))
        root=Vector((x,y,z+h*.29))+u*r*.28
        mid=root+u*reach*.36+Vector((0,0,rise*.77))
        g.rod(root,mid,r*.036,p['老叶'],6,r*.018)
        pts=[]
        for i in range(7):
            t=i/6
            s=mid+u*(reach*.68*t)+Vector((0,0,h*(.13*sin(t*pi)-.04*t)))
            w=(.002+sin(t*pi)**.78)*r*.49
            pts.extend((tuple(s-v*w),tuple(s+Vector((0.,0.,w*.22))),tuple(s+v*w)))
        faces=[]
        for i in range(6):
            for j in (3*i,3*i+1):
                faces.append((j,j+3,j+4,j+1))
        g.solid(pts,faces,p[('老叶','叶背','新叶')[(k*7+k//7)%3]],range(len(faces)))

def salon(p,x,y,z):
    # The upholstered seat and back are continuous. Round over the top edge,
    # taper both side panels, wrap brushed metal around the open handles.
    g,q=Shape(),Shape()
    ball(g,x,y,z+.253,.872,.385,.121,p['橙皮'],28,16,.226)
    ball(g,x,y+.048,z+.407,.801,.312,.092,p['坐垫'],28,16,.30)
    ball(g,x,y-.287,z+.572,.879,.133,.280,p['橙皮'],28,16,.235)
    g.rod((x-.731,y+.36,z+.38),(x+.731,y+.36,z+.38),.003,p['明线'],8)
    for sign in (-1,1):
        a=x+.827*sign
        coords=[(-.31,.237),(.362,.237),(.362,.598),(.27,.604),(.189,.637),(.142,.692),
                (.108,.758),(-.175,.827),(-.299,.834)]
        g.shell([(a-.067,y+t,z+u)for t,u in coords],[(a+.067,y+t,z+u)for t,u in coords],p['橙皮'])
        g.box(a,y+.371,z+.279,.078,.034,.558,p['铝边'])
        for j in range(9):
            def point(k):
                return (a,y+.236+.135*cos(k*pi/18),z+.558+.139*sin(k*pi/18))
            beam(g,point(j),point(j+1),.075,.021,p['铝边'],(1,0,0))
        g.box(a,y+.18,z+.697,.075,.116,.021,p['铝边'])
        g.rod((a,y-.274,z),(a,y-.274,z+.223),.026,p['铝边'])
        g.box(a,y+.37,z+.006,.082,.047,.012,p['瓷黑'])
    cy=y+1.284
    q.box(x,cy,z+.437,1.13,.631,.017,p['桌面'])
    for s in (-1,1):
        b=cy+.247*s
        for i in range(24):
            def knot(j):
                u=j/12-1
                return x+.483*u,b,z+.196+.211*u*u
            q.rod(knot(i),knot(i+1),.018,p['铝边'],10)
        for t in (-1,1):
            q.rod((x+t*.483,b,z+.397),(x+t*.483,b,z+.429),.032,p['铝边'],14)
            q.rod((x+t*.426,b,z+.008),(x+t*.243,b,z+.247),.021,p['铝边'],12)
            q.rod((x+t*.426,b,z),(x+t*.426,b,z+.015),.023,p['瓷黑'])
        q.rod((x+s*.314,cy-.245,z+.154),(x+s*.314,cy+.245,z+.154),.013,p['铝边'])
    return g,q

def furniture(st,p):
    for a,x in zip(('西','东'),(-12.203,-.133)):
        sofa,table=salon(p,x,.772,HI)
        st.add('家具',a+'窗·橙色双人沙发',sofa)
        st.add('家具',a+'窗·弧架茶几',table)
    rng=Random(1369)
    for i,(x,y,z,r,h)in enumerate((
        (W+.54,.891,HI,.194,.925),(-14.81,.77,HI,.173,.714),
        (-10.54,.69,HI,.233,1.76),(-1.79,.951,HI,.205,1.64),
        (.874,1.35,HI,.158,.664),(1.731,2.273,HI,.196,1.03),
        (-4.159,BACK-.49,HI,.171,.62),(-1.698,BACK-.49,HI,.171,.62),
        (1.64,BACK-.481,HI,.226,1.18),(-8.237,5.407,LO,.153,.65),
        (W+.434,8.35,LO,.185,1.07))):
        g=Shape()
        pot(g,p,x,y,z,r,h,rng)
        st.add('绿植','花盆和叶片%02d'%(i+1),g)

def forecourt(st,p):
    # Aligned to the three existing tree planters. Keep the walk along their
    # north edge clear. Placement and the number of movable chairs are approximate.
    for i,(x,y) in enumerate(((-11.29,-13.39),(-4.37,-13.482),(2.57,-13.548))):
        z=1.552
        shade,table,seats=Shape(),Shape(),Shape()
        shade.rod((x,y,z),(x,y,z+.081),.299,p['墨钢'],20,.23)
        shade.rod((x,y,z+.08),(x,y,z+2.534),.023,p['墨钢'],12)
        shade.rod((x,y,z+2.475),(x,y,z+2.555),.043,p['铝边'],16,.027)
        for j in range(8):
            a=j*tau/8
            b=a+tau/8
            def v(t,r,h):
                return (x+r*cos(t),y+r*sin(t),z+h)
            top=[v(a,.028,2.498),v(a,1.427,2.109),v((a+b)/2,1.284,2.074),
                 v(b,1.427,2.109),v(b,.028,2.498)]
            bottom=[(u,vv,w-.016)for u,vv,w in top]
            shade.shell(bottom,top,p['伞布' if j%2 else '伞边'])
            shade.rod(v(a,.01,2.476),v(a,1.418,2.081),.012,p['墨钢'],8)
            shade.rod(v(a,.01,1.84),v(a,.758,2.27),.011,p['墨钢'],8)
        table.rod((x,y,z+.709),(x,y,z+.765),.492,p['桌面木'],32)
        for j in range(4):
            a=j*tau/4+.217
            u=Vector((cos(a),sin(a),0))
            v2=Vector((-sin(a),cos(a),0))
            def c(r,s,h):
                return tuple(Vector((x,y,z+h))+u*r+v2*s)
            table.rod(c(.342,0,0),c(.289,0,.719),.021,p['墨钢'])
            pts=[c(r,s,.433)for r,s in ((.615,-.208),(1.037,-.208),(1.037,.208),(.615,.208))]
            seats.shell(pts,[(q,w,e+.033)for q,w,e in pts],p['桌面木'])
            for s in (-.194,.194):
                seats.rod(c(.612,s,0),c(.66,s,.639),.016,p['墨钢'])
                seats.rod(c(1.062,s,0),c(1.042,s,.881),.016,p['墨钢'])
                seats.rod(c(.655,s,.636),c(1.043,s,.634),.016,p['墨钢'])
            seats.rod(c(1.042,-.194,.881),c(1.042,.194,.881),.016,p['墨钢'])
            for k in range(-3,4):
                s=k*.049
                seats.rod(c(1.041,s,.463),c(1.041,s,.873),.008,p['墨钢'],7)
        for item,label in ((shade,'折面红伞'),(table,'圆桌'),(seats,'铁艺座椅')):
            st.add('前庭',label+str(i+1),item,(x,y,z),
                   note='三组红伞依既有树池对齐。伞沿、桌椅数量和角度按照片近似，可整组移动。')

def context(st,p):
    # This reference apron is only in the room view. 31 uses the real apron.
    g,h=Shape(),Shape()
    cuboid(g,-15.20,-5.746,1.53,3.224,.19,2.82821,p['灰石'])
    for i in range(8):
        end=-5.746-(7-i)*.361
        z=1.55155+(i+1)*.15958
        cuboid(g,-15.17,end-.361,1.37,2.854,end,z,p['灰石'])
        cuboid(g,-15.17,end-.367,z-.019,2.854,end-.361,z,p['交界'])
    cuboid(g,-17.,-22.2,1.26,6.1,-8.63,1.55155,p['灰石'])
    for x,y in ((-11.20,-17.04),(-4.29,-17.13),(2.62,-17.21)):
        g.box(x,y,1.82,5.28,4.36,.55,p['灰石'])
        g.box(x,y,2.1,4.71,3.80,.078,p['陶土'])
        h.rod((x,y,2.129),(x,y,5.534),.177,p['收口'],14,.104)
        for j in range(7):
            a=tau*j/7
            dx,dy=cos(a),sin(a)
            h.rod((x,y,3.765),(x+dx*1.04,y+dy*1.04,5.173),.082,p['收口'],9,.041)
            ball(h,x+dx*1.13,y+dy*1.13,5.17+.27*cos(a*5),1.32,1.28,1.39,p['新叶' if j%3 else '老叶'])
        ball(h,x,y,6.63,1.73,1.64,1.85,p['叶背'])
    for x in (-11.063,-6.215,-1.368):
        g.box(x,-.082,4.175,.338,.183,2.75,p['砖面'])
    for x,w in ((-15.04,3.285),(1.716,1.51)):
        g.box(x,.202,4.128,w,.209,2.805,p['砖面'])
    g.box(-6.31,.212,6.121,19.24,.234,1.175,p['砖面'])
    g.box(-6.08,-1.493,5.727,15.32,3.153,.142,p['顶面'])
    for x in range(-13,2,2):
        g.rod((x,-.028,6.552),(x,-2.94,5.798),.028,p['铝边'])
    st.add('独立场景窗外','前庭尺度参照',g,local=True,note='仅用于独立观察。整校保留原宽阶、上层与雨篷。')
    st.add('独立场景窗外','树池方位参照',h,local=True,note='仅用于独立观察。整校保留原树。')

def apply(full):
    st=Study('42  达夫图书馆 · 校训展厅',KEY,FRAME,full,NOTE)
    st.s['说明']='南门起步。11 帧校训墙，21 帧弧座，31 帧低厅回望，81 帧前庭。'
    p=palette()
    replaced=connect() if full else []
    for make in (floors,surround,glazing,displays,furniture,forecourt,context):
        make(st,p)
    for (label,f,a,b,lens),k in zip(VIEWS,MASTERS,strict=True):
        st.view(label,f,a,b,lens,k)
    record=st.record()
    record.update(replaced=replaced,checks=verify(full))
    return record

def approach(x=-8.685,offset=0.):
    # Coordinates are in the portal frame, including the existing outdoor flight.
    for i in range(6):
        yield x+offset,-9.51+i*.149,1.55155
    for i in range(8):
        yield x+offset,-5.746-(7.5-i)*.361,1.55155+(i+1)*.15958
    for i in range(35):
        yield x+offset,-5.679+i*.162,2.82821
    for i in range(16):
        yield x+offset,-.048+i*.155,HI
    if x<-6:
        for i in range(1,9):
            yield x+offset+(-9.87-x)*i/8,2.278,HI
        for i in range(5):
            yield -9.87+offset,2.432+i*.153,HI
        for i in range(6):
            yield -9.87+offset,Y-R+(.5+i)*STEP,HI-(i+1)*RISE
        for i in range(11):
            yield -9.87+offset,4.973+i*.147,LO
    else:
        for i in range(25):
            yield x+offset,2.433+i*.167,HI

def verify(full):
    before=bpy.context.scene
    try:
        s=activate('42')
        check_views(s,KEY,[el[1] for el in VIEWS])
        geom=[o for o in s.objects if o.type=='MESH']
        require(all(o.name.startswith(KEY) for o in geom),'Unexpected room asset')
        if full:
            sc=activate('31')
            check_views(sc,KEY,MASTERS)
            require(all((o.name in sc.objects)==('参照' not in o.name) for o in geom),'Dafu room membership')
            for name in (FACE,SOUTH):
                require(name in scene('01').objects and name not in sc.objects,'Original facade isolation')
        else:
            sc=s
        # Test actual edited surfaces and furniture, including the master shell.
        slab=tree([sc.objects[KEY+n] for n in ('门厅与低厅','六级直段和弧段')],FRAME)
        candidates=nearby(sc,FRAME,(W,-10.,1.35),(E,BACK,5.18))
        unpaved=tree(candidates,FRAME)
        samples=0
        def clear(x,y,z):
            nonlocal samples
            start=Vector((x,y,z+.012))
            pos=slab.ray_cast(start,Vector((0,0,-1)),.02)[0]
            require(pos and abs(pos.z-z)<.001,f'Step contact {x} {y} {z}')
            require(unpaved.ray_cast(start,Vector((0,0,1)),2.046)[0] is None,f'Headroom {x} {y} {z}')
            samples+=1
        for j in range(13):
            for i in range(7):
                a=R+STEP*(.5-i)
                level=HI-i*RISE
                clear(W+.8+.512*j,Y-a,level)
                clear(X+a,Y+.076+j*.132,level)
                for shift in (0,25):
                    t=(shift+j*.67+.3)*PITCH
                    clear(X+a*sin(t),Y-a*cos(t),level)
        for xc in (-8.685,-3.746):
            for j in range(7):
                for i in range(23):
                    clear(xc+(j-3)*.144,.062+i*.113,HI)
        for j in range(8):
            for i in range(34):
                clear(W+.12+i*.196,5.582+j*.146,LO)
        walk=0
        for x0 in (-8.685,-3.746):
            for offset in (-.277,-.153,0.,.153,.277):
                prev=None
                for x,y,z in approach(x0,offset):
                    foot=Vector((x,y,z+.028))
                    hit=unpaved.ray_cast(foot,Vector((0,0,-1)),.061)[0]
                    require(hit and abs(hit.z-z)<.015,f'Dafu ground {x} {y} {z} {hit}')
                    cap=unpaved.ray_cast(foot,Vector((0,0,1)),2.022)[0]
                    require(not cap,f'Dafu clearance {x} {y} {z} {cap}')
                    eye=Vector((x,y,z+1.61))
                    if prev:
                        a=eye-prev
                        require(not unpaved.ray_cast(prev,a.normalized(),a.length)[0],f'Dafu walk {x} {y} {z}')
                    prev=eye
                    walk+=1
        require(len([o for o in geom if '开启' in o])==4,'Missing hinged door')
        require(len([o for o in geom if '折面红伞' in o.name])==3,'Missing parasol')
        return dict(surfaces=samples,approach=walk,risers=6,rise_m=round(RISE,3),clearance_m=2.046,
                    meshes=len(geom),door_pairs=2,parasols=3,glass_tables=2)
    finally:
        bpy.context.window.scene=before
