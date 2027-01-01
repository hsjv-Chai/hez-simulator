# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent walk from the lounge to the administrative north stair.

All dimensions are local estimates. The 56 origin is unchanged. In the north
stair frame X points toward the window and positive Y continues the long
passage. No registration to the campus, original studies or master is changed.
"""
from math import pi, tau, cos, sin, sqrt, radians
from random import Random
import sys

from mathutils import Vector, Matrix
from kit import Shape, scene, activate, bpy
from survey_parts import (Study, colour, grain, section, beam, ball, cuboid, place, transform,
                          check_views, tree, require, cut_components, radial)
import garden_canopy as garden
import garden_furnishings as craft
import admin_meeting as meeting
import admin_hub as h
import admin_north_stair as stair

KEY='J6·北梯·'
NAME='58  行政楼 · 共享厅经北梯至花园和会议室'
NOTE=('行政楼连续局部。V22 的上行顺序及 V23 门套用于对齐既有三景。以三楼银框口为起点，按走道墙距校正纵向漂移。'
      '层高、两景共墙厚度、楼梯转角和窗口借景均为近似。未套入校区坐标。')
I=Matrix.Identity(4)
L=47.22
WIDE=1.678
RIGHT=1.59
LEFT=-.506
END=1.5
H=stair.H
P=place(h.END[0]-L/sqrt(2),h.END[1]+L/sqrt(2),h.flights.LEVEL,pi/4)
GARDEN=place(-.640,-3.44,H,-pi/2)
MEETING=place(-.465,35.24-L,H,-pi/2)
SOURCES={'56':(h.KEY,I),'47':(garden.KEY,P@GARDEN),'55':(meeting.KEY,P@MEETING)}
OMIT={'56':{'三层斜向来廊','三层斜廊光'},'47':{'室内短墙和嵌柜','门内石材及黑色过门石','短墙返光'},'55':{'木门返光'}}
WALL='错缝红砖及门洞'
LEAF='至花园木门的短廊'
HALL='三层门厅水磨石'
PRIVATE={('47',WALL),('55',LEAF),('56',HALL)}
COL='三层北向长廊'
TOP='四层花园侧廊'
EXTERIOR='北窗借景 · 可关闭'
CAPTION='按窗内能见的树影、红砖和远楼分层，只提供本场景中的视差，位置不作校区定位依据。'
STONE='三楼北廊水磨石'
WOOD='十四樘榉木门'
THRESHOLD='花园黑石过门和基层'
LED='长廊吊顶及十格灯'
# Station measurements along each wall. No room numbers are inferred.
LOPEN=(1.05,11.541,13.233,23.696,25.374,35.85,41.894,43.554)
ROPEN=(5.58,11.644,17.683,23.687,29.814,36.001)
LIGHT_MODULES=(0,9,17,25,33,41,50,56,65,75)
SEAM=.60778
EDGE=.170
GATE=35.24-L+.537
END_W=(.992+1.445)/sqrt(2)


def materials(prefix):
    return {m.name[len(prefix):]:m for m in bpy.data.materials if m.name.startswith(prefix)}


def palette():
    p=materials(h.KEY)
    for key,params in (
            ('绿底',((.002,.092,.033),.283,.013,1.,.455)),
            ('青纹',((.002,.137,.058),.312,0.,1.,.461)),
            ('浅纹',((.017,.219,.071),.372,0.,1.,.514)),
            ('清玻',((.13,.275,.178),.266,.01,.052)),
            ('门灰',((.117,.128,.146),.377,.46)),('窗外天空',((.91,.946,1.),.62,.0,1.,5.68)),
            ('廊白',((.654,.676,.736),.77)),('廊砖',((.608,.658,.711),.177)),
            ('灰沿',((.352,.362,.376),.568)),('侧麻',((.186,.186,.191),.297)),
            ('扶手红木',((.102,.025,.018),.197)),('白缝',((.551,.551,.548),.674)),
            ('铝白',((.738,.729,.692),.291,.34)),('球罩',((.681,.776,.761),.339,.028,.98,.194)),
            ('红砖0',((.479,.167,.093),.733)),('红砖1',((.589,.195,.114),.755)),
            ('红砖2',((.412,.127,.071),.682)),('红砖3',((.542,.181,.121),.751)),
            ('砖缝',((.173,.087,.066),.809)),('书写板',((.033,.118,.093),.537)),
            ('白板',((.638,.649,.597),.326)),('搪白',((.779,.766,.705),.167)),
            ('钛黑',((.026,.027,.041),.165,.298)),('饮水屏',((.029,.041,.081),.13,.307)),
            ('饮水柜',((.051,.052,.059),.403,.19)),('雾面',((.428,.522,.526),.352,.066,.953)),
            ('哑银',((.363,.373,.383),.311,.521)),('灯栅',((1.,.981,.932),.247,0.,1.,4.18))):
        p[key]=colour(KEY+key,*params)
    for name,level,rough in (('黄石',.686,.159),('黄阶',.915,.238)):
        mat=p[name].copy()
        mat.name=KEY+name
        for node in mat.node_tree.nodes:
            if node.type=='BSDF_PRINCIPLED':
                node.inputs['Roughness'].default_value=rough
            if node.type=='VALTORGB':
                for e in node.color_ramp.elements:
                    e.color=(*(v*level for v in e.color[:3]),1.)
        p[name]=mat
    grain(p['侧麻'],178.,.00016,.72)
    grain(p['扶手红木'],12.,.00012,.113,(.43,4.56,2.9))
    craft._finish(p['黄石'],.257,.157)
    grain(p['饮水柜'],226.,.00008,.147)
    for key in ('红砖0','红砖1','红砖2','红砖3'):
        grain(p[key],76.,.00035,.122,(.35,.97,.98))
    for key in ('扶手红木','钛黑','饮水屏'):
        craft._finish(p[key],.333,.159)
    return p


def add(st,group,label,g,at=(0.,0.,0.),angle=0.,note=''):
    return st.add(group,label,transform(g,P@place(*at,angle)),local=True,note=note)


def light(st,name,at,w,d,power,rgb=(1.,.967,.929),direction=(0.,0.,-1.)):
    key=KEY+name
    require(key not in bpy.data.objects,key)
    q=bpy.data.lights.new(key,'AREA')
    q.shape='RECTANGLE'
    q.size,q.size_y=w,d
    q.color,q.energy=rgb,power
    q.specular_factor=.18 if name.startswith('长廊') else .38
    ob=bpy.data.objects.new(key,q)
    st.group('北端预览光',local=True).objects.link(ob)
    ob.matrix_world=P@Matrix.Translation(at)@Vector(direction).to_track_quat('-Z','Y').to_matrix().to_4x4()
    ob['HZ2_依据']='局部漫射估算。仅在本场景预览，室内光照未作现场测量。'
    st.objects.append(key)


def adapt(ob,src,code,label):
    # Only three single-user mesh copies. All unchanged components, including
    # every plant, chair, luminaire and door detail, keep their source data.
    ob.data=src.data.copy()
    ob.data.name=ob.name
    me=ob.data
    m=src.matrix_world
    inv=m.inverted()
    if code=='47':
        # The old terminating brick backing duplicated 55's west wall.
        # Leave the garden brick face and the soffit unmoved.
        for v in me.vertices:
            q=m@v.co
            if q.x>garden.E+.016:
                q.x=garden.E+.016+(q.x-garden.E-.016)*.281
                v.co=inv@q
        ob['HZ2_接缝']='只收薄会议室一侧被遮挡的填充墙背。'
    elif code=='55':
        # Rotate complete disconnected leaf and handle solids. Never cut
        # the assembly by a plane through the jamb.
        west=meeting.GATE-.264
        pivot=Vector((west-.009,1.522,0.))
        rot=Matrix.Rotation(-radians(24.8),3,'Z')
        selected={v.index for v in me.vertices if (m@v.co).x<west-.11}
        while True:
            more={j for e in me.edges if any(i in selected for i in e.vertices) for j in e.vertices}
            if more<=selected:
                break
            selected.update(more)
        require(60<len(selected)<270,'Timber gate inventory')
        for j in selected:
            v=me.vertices[j]
            v.co=inv@(rot@(m@v.co-pivot)+pivot)
        ob['HZ2_接缝']='V23 开头能看见门板正面与白窗。依旧铰点将门叶与锁具同时转开约 25 度。'
    else:
        # Discard the crosswise end trim at the old study cut, not the
        # terrazzo floor or any of the diagonal vestibule joins.
        basis=P.inverted()@m
        ids=[v.index for v in me.vertices if -L+6.70<(basis@v.co).y<-L+6.844
             and (basis@v.co).z>.00049]
        require(len(ids)>=8,'Upper floor edge')
        keep=[]
        selected=set(ids)
        for f in me.polygons:
            if all(i in selected for i in f.vertices):
                xs=[(basis@me.vertices[i].co).x for i in f.vertices]
                if max(xs)-min(xs)>1.55:
                    keep.extend(f.vertices)
        require(len(set(keep))==8,'Cross strip')
        cut_components(ob,sorted(set(keep)),len(me.vertices))
        for i,mat in enumerate(me.materials):
            if mat.name==h.KEY+'黄石':
                me.materials[i]=bpy.data.materials[KEY+'黄石']
        ob['HZ2_接缝']='移去独立门厅地坪尽端的横向收边。'
    me.update()
    require(not me.validate(verbose=False),'Invalid adaptation '+label)


def sources(st):
    for code,(prefix,base) in SOURCES.items():
        for old in scene(code).objects:
            if old.type not in {'MESH','LIGHT'}:
                continue
            require(old.name.startswith(prefix),old.name)
            label=old.name[len(prefix):]
            if label in OMIT[code]:
                continue
            ob=old.copy()
            name=KEY+code+'·'+label
            require(len(name.encode())<=63 and name not in bpy.data.objects,name)
            ob.name=name
            first=next((c.name[len(prefix):] for c in old.users_collection if c.name.startswith(prefix)),'构件')
            st.group(code+'·'+first,local=True).objects.link(ob)
            ob['HZ2_原场景']=code
            ob['HZ2_原物件']=old.name
            ob.matrix_world=base@old.matrix_world
            if (code,label) in PRIVATE:
                adapt(ob,old,code,label)
            st.objects.append(name)


def cctv(g,p,x,y,z,angle=0.):
    a=Shape()
    a.box(.012,0.,-.076,.024,.086,.136,p['牙白'])
    a.rod((.012,0.,-.092),(.132,0.,-.092),.013,p['拉丝'],12)
    a.rod((.132,0.,-.101),(.159,0.,-.041),.013,p['拉丝'],12)
    ball(a,.144,0.,-.078,.022,.022,.022,p['铝灰'])
    a.rod((.058,0.,.02),(.234,0.,-.022),.05,p['牙白'],20)
    a.rod((.234,0.,-.022),(.249,0.,-.025),.045,p['缎墨'],20)
    a.rod((.248,0.,-.025),(.251,0.,-.026),.017,p['饮水屏'],16)
    h.append(g,transform(a,place(x,y,z,angle)))


def wall_switch(g,p,x,y,z=1.449):
    g.box(x,y,z,.086,.023,.086,p['牙白'])
    for t in (-.017,.017):
        g.box(x+t,y+.013,z,.031,.009,.061,p['釉白'])
        g.box(x+t,y+.018,z+.016,.015,.002,.004,p['哑银'])


def open_wall(g,p,start,end,side,cap,height):
    # Directed edges use the same visible side as admin_hub.lined.
    if height>0.:
        off=.13 if side else -.13
        cuboid(g,min(cap,cap+off),start,height,max(cap,cap+off),end,2.937,p['白灰'])
    else:
        a,b=((cap,start),(cap,end)) if side else ((cap,end),(cap,start))
        h.lined(g,p,a,b,0.,2.937)


def timber(g,p,side,s,width,height):
    x=WIDE if side else 0.
    angle=pi/2 if side else -pi/2
    q=Shape()
    h.clad_door(q,p,0.,0.,width,height)
    for u in (-1,1):
        q.box(u*(width/2-.084),.021,height/2,.009,.007,height-.025,p['榉芯'])
        q.box(u*(width/2-.033),.023,height/2,.018,.007,height-.024,p['浅木'])
        q.box(u*(width/2-.108),-.085,1.018,.01,.185,2.035,p['榉芯'])
    q.box(0.,.022,height-.074,width-.168,.009,.012,p['榉芯'])
    h.append(g,transform(q,place(x,s,0.,angle)))


def boards(g,p):
    for side,pos,w,high in (
            (0,3.116,1.713,.562),(0,10.004,.477,.693),(0,14.59,.506,.701),
            (0,15.865,.526,.688),(0,28.941,1.48,.511),(0,31.797,1.224,.506),
            (0,39.763,1.643,.562),(0,47.031,.549,.746),
            (1,3.252,.527,.621),(1,8.314,.524,.69),(1,13.073,.524,.68),
            (1,16.097,.532,.697),(1,20.703,1.387,.599),(1,26.641,.541,.703),
            (1,28.187,.552,.699),(1,32.771,.568,.681),(1,39.353,.551,.713),
            (1,43.691,.573,.726)):
        q=Shape()
        h.frame(q,p,0.,0.,1.814,w,high,.036,'枣红','灰卡' if high>.6 else '白卡',.015)
        h.append(g,transform(q,place(WIDE if side else 0.,pos,0.,pi/2 if side else -pi/2)))
    for a,b in ((4.579,7.602),(19.581,22.786)):
        c=(a+b)/2
        for l,r,key in ((a,c,'白板'),(c,b,'书写板')):
            g.box(.021,(l+r)/2,1.913,.03,r-l,1.034,p['浅缝'])
            g.box(.039,(l+r)/2,1.913,.009,r-l-.01,1.026,p[key])
            for v in (1.393,2.433):
                g.box(.033,(l+r)/2,v,.044,r-l,.022,p['拉丝'])
            for u in (l+.006,r-.006):
                g.box(.033,u,1.913,.044,.012,1.024,p['拉丝'])
            g.box(.062,(l+r)/2,1.399,.059,r-l-.04,.009,p['铝灰'])
    for side,s in ((0,3.291),(0,9.61),(0,15.313),(0,39.85),(0,45.886),
                   (1,4.711),(1,12.446),(1,23.012),(1,35.189),(1,L-.919)):
        q=Shape()
        wall_switch(q,p,0.,.025)
        h.append(g,transform(q,place(WIDE if side else 0.,s,0.,pi/2 if side else -pi/2)))
    for side,s in ((1,6.72),(0,18.519),(1,30.889)):
        q=Shape()
        h.exit_sign(q,p,0.,.031,.537)
        h.append(g,transform(q,place(WIDE if side else 0.,s,0.,pi/2 if side else -pi/2)))
    # The level directory faces the stair lobby. The three-dimensional
    # lettering is limited to the public floor designation.
    q=Shape()
    h.board(q,p,0.,0.,1.941,1.329,.833,3)
    h.append(g,transform(q,place(END_W-.019,-.793,0.,pi/2)))
    for x in (.032,WIDE-.032):
        g.box(x,-.017,1.435,.064,.148,2.87,p['铝白'])
        g.box(x,-.017,1.43,.069,.013,2.86,p['扣灰'])
        g.box(x,-.058,1.432,.071,.043,2.864,p['釉白'])
    g.box(WIDE/2,-.017,2.882,WIDE+.03,.149,.062,p['铝白'])
    g.box(WIDE/2,-.008,3.079,WIDE+.053,.164,.343,p['白灰'])


def long_hall(st,p):
    p=dict(p)
    p['白灰'],p['釉白']=p['廊白'],p['廊砖']
    g=Shape()
    end=L+END
    start=6.842
    h.terrazzo(g,p,[(0.,start),(WIDE,start),(WIDE,end),(0.,end)],0.,.667,WIDE/2,.121)
    for x in (0.,WIDE-EDGE):
        cuboid(g,x,0.,.00252,x+EDGE,end,.00362,p['深麻'])
        for i in range(74):
            t=.121+i*.667
            if t<end:
                g.box(x+EDGE/2,t,.00384,EDGE,.002,.00045,p['墨石'])
    cuboid(g,EDGE,end-EDGE,.0007,WIDE-EDGE,end,.0034,p['深麻'])
    add(st,COL,STONE,g,(0.,-L,0.))
    g=Shape()
    q=Shape()
    for side,entries in enumerate((LOPEN,ROPEN)):
        x=WIDE if side else 0.
        a=0.
        for j,s in enumerate(entries):
            w=1.092 if not side and j in (0,1,4,7) else 1.122
            bottom=s-w/2
            open_wall(g,p,a,bottom,side,x,0.)
            open_wall(g,p,bottom,s+w/2,side,x,2.183)
            timber(q,p,side,s,w,2.183)
            a=s+w/2
        b=L-.764 if side else end
        open_wall(g,p,a,b,side,x,0.)
        if side:
            open_wall(g,p,L-.764,L+.764,side,x,2.701)
            open_wall(g,p,L+.764,end,side,x,0.)
    # Rejoin the measured straight wall of the upper lounge. The difference
    # between that width and the corridor width is taken up by the jamb.
    base=(.992-2*h.library.NORTH-h.FAR)/sqrt(2)
    h.lined(g,p,(END_W,-base),(END_W,0.),0.,h.library.HIGH)
    cuboid(g,WIDE,-.056,0.,END_W+.129,.061,3.166,p['白灰'])
    add(st,COL,'两列白釉砖和黑线',g,(0.,-L,0.))
    add(st,COL,WOOD,q,(0.,-L,0.))
    g=Shape()
    boards(g,p)
    add(st,COL,'相框与两对书写板',g,(0.,-L,0.),note='保留书写板、玻璃、装裱和层次。画作和表格内容留白。')
    g=Shape()
    h0=2.864
    cuboid(g,0.,0.,h0,WIDE,end,h0+.116,p['顶面'])
    for x in ((WIDE-SEAM)/2,(WIDE+SEAM)/2):
        g.box(x,end/2,h0-.0009,.0021,end,.0018,p['白缝'])
    for i in range(-1,79):
        s=1.11209+SEAM*i
        if 0.<s-SEAM/2<end:
            g.box(WIDE/2,s-SEAM/2,h0-.0011,WIDE,.002,.0022,p['白缝'])
        if i in LIGHT_MODULES:
            g.box(WIDE/2,s,h0-.006,.606,.606,.012,p['铝白'])
            g.box(WIDE/2,s,h0-.015,.575,.574,.006,p['灯栅'])
            light(st,'长廊方灯 '+str(i),(WIDE/2,s-L,h0-.041),1.239,1.391,29. if i in (0,75) else 47.,(.879,.946,1.))
        elif i in (7,19,35,46,61,69):
            h.disk(g,WIDE/2,s,h0-.011,.085,.019,p['釉白'],24)
            h.disk(g,WIDE/2,s,h0-.023,.069,.009,p['浅缝'],24)
            for j in range(3):
                h.disk(g,WIDE/2,s,h0-.028-j*.003,.057-.012*j,.003,p['釉白'],24)
    for x,y in ((1.044,.081),(.851,L-.225)):
        q=Shape()
        h.exit_sign(q,p,0.,0.,2.491,True)
        h.append(g,transform(q,place(x,y,0.,pi)))
    for s in (14.526,28.694):
        x=WIDE/2
        g.rod((x,s,h0-.016),(x,s,h0-.235),.026,p['铝白'])
        h.disk(g,x,s,h0-.012,.062,.024,p['牙白'])
        g.rod((x,s+.103,h0-.198),(x,s-.106,h0-.272),.046,p['托灰'],18)
        g.rod((x,s-.106,h0-.272),(x,s-.117,h0-.276),.037,p['缎墨'],18)
    add(st,COL,LED,g,(0.,-L,0.))


def drinking_fountain(p):
    """Wall dispenser and cabinet. Front faces -Y, foot plane is Z=0."""
    q=Shape()
    craft._slab(q,0.,.224,.442,.489,.438,.858,.018,p['饮水柜'],.012)
    craft._slab(q,0.,.23,.027,.471,.407,.054,.011,p['缎墨'])
    q.box(0.,.001,.439,.459,.013,.795,p['钛黑'])
    q.box(0.,.35,1.24,.486,.181,.721,p['拉丝'])
    for z,w,d,height,key in ((.901,.498,.471,.072,'拉丝'),(.946,.464,.427,.019,'托灰')):
        craft._slab(q,0.,.224,z,w,d,height,.023,p[key],.005)
    # Twin slotted drip wells with radial separators and a polished rim.
    for i in (-1,1):
        x=.121*i
        h.disk(q,x,.123,.957,.084,.008,p['缎墨'])
        for radius in (.018,.04,.063,.083):
            radial(q,x,.123,0.,tau-.00017,radius-.005,radius,.961,.967,p['拉丝'],24)
        for j in range(4):
            a=j*pi/2+.293
            beam(q,(x,.123,.962),(x+.083*cos(a),.123+.083*sin(a),.962),.005,.007,p['拉丝'])
        for j in range(8):
            y=.047+.021*j
            for direction in (-1,1):
                a=.005+sqrt(max(0.,.084**2-(y-.123)**2))
                w=.108-a
                q.box(x+direction*(a+w/2),y,.963,w,.012,.008,p['拉丝'])
        h.disk(q,x,.134,1.268,.019,.039,p['铬'],16)
        h.disk(q,x,.134,1.248,.013,.009,p['扣灰'],16)
    craft._slab(q,0.,.212,1.468,.481,.406,.354,.016,p['钛黑'],.008)
    q.box(0.,.009,1.385,.466,.01,.161,p['饮水屏'])
    q.box(0.,.004,1.449,.451,.004,.008,p['缎墨'])
    for s in (-1,1):
        q.rod((.067*s,.002,1.349),(.067*s,-.002,1.349),.029,p['哑银'],22)
        q.rod((.067*s,-.002,1.349),(.067*s,-.004,1.349),.027,p['饮水屏'],22)
        q.rod((.067*s,-.004,1.349),(.067*s,-.006,1.349),.003,p['蓝光'],8)
        for i in range(6):
            q.box(.241*s,.25,1.474+.019*i,.003,.205,.006,p['缎墨'])
    q.box(0.,.264,1.119,.113,.026,.107,p['哑银'])
    q.box(0.,.248,1.119,.076,.011,.079,p['拉丝'])
    return q


def safety_box(p):
    g=Shape()
    craft._slab(g,0.,.126,.316,.342,.231,.546,.008,p['朱红'])
    g.box(0.,.009,.317,.299,.009,.464,p['赤棕'])
    g.box(0.,.001,.316,.288,.008,.453,p['朱红'])
    for t in (.446,.482):
        g.box(0.,-.004,t,.233,.002,.009,p['白卡'])
    for s in (-1,1):
        g.box(0.,-.004,.216+s*.047,.172,.002,.005,p['灰卡'])
        g.box(s*.084,-.004,.216,.005,.002,.094,p['灰卡'])
    craft._slab(g,0.,.126,.598,.353,.252,.032,.011,p['朱红'])
    for s in (-1,1):
        g.box(s*.151,.126,.026,.038,.218,.052,p['赤棕'])
        g.box(s*.173,.107,.476,.005,.087,.023,p['浅金'])
        g.box(s*.174,.107,.476,.005,.069,.016,p['扣灰'])
    return g


def extinguisher(g,p,x,y,z):
    g.box(x,y,z,.067,.627,.89,p['铝白'])
    g.box(x-.034,y,z,.012,.549,.796,p['灰卡'])
    g.box(x-.042,y,z,.004,.498,.753,p['雾面'])
    for t in (-1,1):
        g.box(x-.053,y+t*.277,z,.049,.034,.808,p['铝白'])
        g.box(x-.053,y,z+t*.413,.049,.589,.024,p['铝白'])
    g.box(x-.063,y,z+.505,.027,.258,.113,p['深绿'])
    g.box(x-.055,y,z-.528,.031,.416,.112,p['赤棕'])
    for u in (-.231,.231):
        g.rod((x-.059,y+u,z+.424),(x-.059,y+u,z+.461),.009,p['铬'],8)


def end_bay(st,p,upper):
    z=H if upper else 0.
    group=TOP if upper else COL
    label='四层' if upper else '三层'
    lo,hi=(LEFT,RIGHT) if upper else (0.,WIDE)
    x0=lo+(.229 if upper else .035)
    x1=hi-.035
    y=END+(.143 if upper else 0.)
    g=Shape()
    cuboid(g,lo,END,-.022,x0,y+.157,2.868,p['白灰'])
    cuboid(g,x1,END,-.022,hi,y+.157,2.868,p['白灰'])
    cuboid(g,x0,y,-.013,x1,y+.129,.962,p['白灰'])
    cuboid(g,x0,y,2.291,x1,y+.129,2.589,p['顶面'])
    cuboid(g,x0,y,2.802,x1,y+.129,2.879,p['白灰'])
    if upper:
        cuboid(g,lo,END+.036,0.,x0,y,2.865,p['白灰'])
        g.box((lo+x0)/2,END-.006,.071,x0-lo,.018,.142,p['墨石'])
        g.box((lo+x0)/2,END-.006,h.TILE,x0-lo,.018,.021,p['墨石'])
    cuboid(g,x0,y-.018,0.,x1,y,.145,p['墨石'])
    width=x1-x0
    for j in range(10):
        for i in range(3):
            g.box(x0+width*(j+.5)/10,y-.007,.149+(i+.5)*.269,width/10-.0018,.014,.267,p['釉白'])
    g.box((x0+x1)/2,y-.016,.969,width,.144,.031,p['铝白'])
    for a,b in ((.986,2.291),(2.589,2.802)):
        g.box((x0+x1)/2,y+.058,(a+b)/2,width,.014,b-a,p['玻璃'])
        for u in (x0+.023,x1-.023):
            g.box(u,y+.034,(a+b)/2,.046,.082,b-a,p['铝白'])
            g.box(u,y-.008,(a+b)/2,.011,.007,b-a,p['釉白'])
        for t in (a+.023,b-.023):
            g.box((x0+x1)/2,y+.034,t,width-.092,.082,.046,p['铝白'])
    for i,u in enumerate((.162,.504,.616)):
        g.box(x0+width*u,y+.013,1.634,.048,.052,1.234,p['铝白'])
        g.box(x0+width*u-.029,y+.008,1.632,.011,.027,1.221,p['扣灰'])
        if i>0:
            g.box(x0+width*u,y-.024,1.57,.027,.022,.086,p['拉丝'])
    add(st,group,label+'北向端窗与上亮',g,(0.,0.,z))
    g=Shape()
    if upper:
        h.append(g,transform(drinking_fountain(p),place(1.226,.932,0.)))
        for v in (-.381,-.009):
            h.append(g,transform(safety_box(p),place(-.123,v,0.,pi/2)))
        extinguisher(g,p,RIGHT-.046,-1.433,1.237)
    else:
        h.append(g,transform(drinking_fountain(p),place(1.278,.933,0.)))
        for v in (.524,.897):
            h.append(g,transform(safety_box(p),place(.268,v,0.,pi/2)))
        extinguisher(g,p,WIDE-.044,-1.431,1.256)
    add(st,group,label+'饮水机和红箱',g,(0.,0.,z))
    light(st,label+'端窗漫射',((x0+x1)/2,END-.023,z+1.782),1.391,1.284,23. if not upper else 39.,
          (.847,.933,1.),(0.,-1.,-.147))


def inner_glazing(g,p,a,b):
    h0,h1=1.181,2.344
    c=(a+b)/2
    cuboid(g,RIGHT,a,0.,RIGHT+.152,b,h0,p['白灰'])
    cuboid(g,RIGHT,a,h1,RIGHT+.152,b,2.8,p['白灰'])
    # Only the frosted window and sill are visible, not the rooms behind.
    for j in range(4):
        z=.151+(h0-.151)*(j+.5)/4
        for k in range(12):
            y=a+(b-a)*(k+.5)/12
            g.box(RIGHT-.006,y,z,.012,(b-a)/12-.0019,(h0-.151)/4-.0018,p['釉白'])
    g.box(RIGHT-.009,c,.075,.018,b-a,.149,p['墨石'])
    g.box(RIGHT+.028,c,h0,.202,b-a,.039,p['搪白'])
    g.box(RIGHT+.144,c,(h0+h1)*.5,.022,b-a,h1-h0,p['夹灰'])
    for d in (h0+.039,h1-.023):
        g.box(RIGHT+.043,c,d,.109,b-a,.046,p['铝灰'])
    for t in (a+.024,b-.024):
        g.box(RIGHT+.043,t,(h0+h1)/2,.109,.048,h1-h0-.044,p['铝白'])
    for k in range(4):
        w=(b-a-.097)/4
        y=a+.047+(k+.5)*w
        x=RIGHT+.057-(k%2)*.039
        g.box(x,y,1.773,.009,w-.043,h1-h0-.174,p['雾面'])
        for side in (-1,1):
            g.box(x,y+side*(w-.047)/2,1.773,.043,.047,h1-h0-.098,p['铝白'])
            g.box(x,y,1.773+side*.509,.047,w-.092,.062,p['铝白'])
            g.box(x-.02,y+side*(w-.105)/2,1.773,.008,.009,1.003,p['扣灰'])


def opening(st,p):
    m=materials(garden.KEY)
    w,s,e,a,b=garden.W,garden.S,garden.E,garden.A,garden.B
    g=Shape()
    cuboid(g,w,s,-.143,e,.006,-.012,m['底灰'])
    cuboid(g,w,.006,-.143,e,.326,-.006,m['石缝'])
    for x,u in ((w,a),(b,e)):
        cuboid(g,x,.006,-.006,u,.326,0.,m['墨边'])
    for i in range(4):
        g.box((a+b)/2,-.088+i*.118,-.006,b-a,.116,.012,m['墨边'])
    # The ledge is on the passage side, leaving bookcase and screen intact.
    l,r=garden.WIN[0],garden.WIN[-1]
    cuboid(g,l,.182,0.,r,.316,.147,m['墨边'])
    cuboid(g,l,.174,.147,r,.331,.166,m['墨边'])
    st.add(TOP,THRESHOLD,transform(g,P@GARDEN),local=True)
    g=Shape()
    for lo,hi in ((w,a),(b,l),(r,e)):
        h.lined(g,p,(lo,.24),(hi,.24),0.,2.265,.012)
    for x,sign in ((a,1),(b,-1)):
        g.box(x+.011*sign,.29,1.121,.036,.113,2.243,p['白灰'])
        for j in range(4):
            g.box(x+.03*sign,.299,.293+.305*j,.01,.116,.302,p['釉白'])
        g.box(x+.03*sign,.29,1.364,.014,.144,.022,p['墨石'])
    g.box((a+b)/2,.268,2.252,b-a,.14,.052,p['白灰'])
    cuboid(g,w,.237,2.266,e,.298,2.79,p['白灰'])
    cuboid(g,a,.009,2.217,b,.262,2.264,p['白灰'])
    h.lined(g,p,(a-.395,.354),(a+.019,.354),0.,2.266,.11)
    h.lined(g,p,(a-.395,.24),(a-.395,.354),0.,2.266,.047)
    wall_switch(g,p,a-.72,.269)
    st.add(TOP,'花园门内转角白砖',transform(g,P@GARDEN),local=True)



def escutcheon(st,p):
    # The narrow side-on key plate in V23 now faces the camera. Follow
    # the same hinge rotation as the privately adapted leaf.
    west=meeting.GATE-.264
    axis=Vector((west-.009,1.522,0.))
    hinge=Matrix.Translation(axis)@Matrix.Rotation(-radians(24.8),4,'Z')@Matrix.Translation(-axis)
    g=Shape()
    x=west-.756
    for sign in (-1,1):
        y=1.547+sign*.039
        for w,d,a,b,key in ((.083,.471,-.013,.009,'旧铜'),(.069,.452,.009,.014,'钛黑')):
            outline=craft._round(w,d,w*.47,5)
            lo,hi=sorted((y+sign*a,y+sign*b))
            g.shell([(x+v,hi,1.033+z) for v,z in outline],
                    [(x+v,lo,1.033+z) for v,z in outline],p[key])
        for z in (.914,1.007):
            g.rod((x,y+.014*sign,z),(x,y+.023*sign,z),.029,p['浅金'],20)
            g.rod((x,y+.023*sign,z),(x,y+.028*sign,z),.02,p['缎墨'],20)
        g.rod((x+.006,y+.063*sign,1.007),(x+.129,y+.063*sign,1.007),.016,p['旧铜'],14)
        g.rod((x+.025,y+.076*sign,1.011),(x+.117,y+.076*sign,1.011),.009,p['钛黑'],12)
        g.box(x,y+.029*sign,.914,.006,.002,.019,p['铬'])
    st.add(TOP,'侧门长锁与面板',transform(g,P@MEETING@hinge),local=True)


def garden_hall(st,p):
    opening(st,p)
    escutcheon(st,p)
    g=Shape()
    left=-.314
    stop=35.24-L+1.456
    # The existing 55 tile mesh includes the centre strip between stop and
    # the timber gate. Fill only the two flanks to retain a single surface.
    h.terrazzo(g,p,[(left,stop),(RIGHT,stop),(RIGHT,END),(left,END)],0.,.63,.646,-.221)
    for x0,x1 in ((left,meeting.DEPTH-.465),(meeting.EDGE-.465,RIGHT)):
        cuboid(g,x0,GATE,-.14,x1,stop,.0,p['墨石'])
    cuboid(g,RIGHT-.163,stop,.0007,RIGHT,END,.0023,p['深麻'])
    cuboid(g,left,END-.156,.0007,RIGHT-.163,END,.0023,p['深麻'])
    cuboid(g,LEFT,GATE,-.141,left,-11.429,.0,p['墨石'])
    add(st,TOP,'花园通廊水磨石',g,(0.,0.,H))
    g=Shape()
    # Two high internal windows and a flush cabinet recur through the glass.
    for a,b in ((GATE,-11.038),(-8.472,-7.331),(-6.332,-6.258),
                (-4.272,-.764),(.764,END)):
        h.lined(g,p,(RIGHT,a),(RIGHT,b),0.,2.79)
    for a,b in ((-11.038,-8.472),(-6.258,-4.272)):
        inner_glazing(g,p,a,b)
    cuboid(g,RIGHT,-7.331,2.136,RIGHT+.153,-6.332,2.788,p['白灰'])
    g.box(RIGHT+.054,-6.8315,1.068,.071,.999,2.136,p['扣灰'])
    g.box(RIGHT+.008,-6.8315,1.076,.038,.91,2.031,p['灰沿'])
    g.box(RIGHT-.021,-6.471,1.14,.023,.034,.173,p['拉丝'])
    cuboid(g,RIGHT,-.764,2.7,RIGHT+.087,.764,2.818,p['白灰'])
    for a,b in ((LEFT,meeting.DEPTH-.465),(meeting.EDGE-.465,RIGHT)):
        h.lined(g,p,(a,GATE),(b,GATE),0.,2.758,.122)
    cuboid(g,LEFT,GATE,2.757,RIGHT,GATE+.156,2.791,p['白灰'])
    g.box(-.243,GATE+.034,2.609,.326,.133,.122,p['牙白'])
    g.box(-.306,GATE+.034,2.414,.122,.133,.289,p['牙白'])
    g.box(-.405,GATE+.034,2.276,.129,.135,.122,p['牙白'])
    cctv(g,p,-.096,GATE+.101,2.56,pi/2)
    add(st,TOP,'两处磨砂窗与木门回墙',g,(0.,0.,H))
    g=Shape()
    cuboid(g,LEFT,GATE,2.77,RIGHT,END,2.909,p['顶面'])
    for y in (-8.067,-3.547,.801):
        g.box(.548,y,2.757,.607,.607,.026,p['铝白'])
        g.box(.548,y,2.74,.576,.576,.011,p['乳罩'])
        light(st,'花园内廊 '+str(y),(.552,y,H+2.67),1.317,1.944,26.,(.953,.966,1.))
    light(st,'木门上返光',(.531,-10.413,H+2.621),1.309,1.491,17.,(.927,.963,1.))
    add(st,TOP,'侧廊天花与方灯',g,(0.,0.,H))


def refresh_sources():
    # On file reload, inactive scenes may not have evaluated matrix_world.
    initial=bpy.context.scene
    try:
        for code in SOURCES:
            activate(code)
    finally:
        bpy.context.window.scene=initial


def apply(full):
    refresh_sources()
    st=Study(NAME,KEY,I,False,NOTE)
    p=palette()
    sources(st)
    long_hall(st,p)
    end_bay(st,p,False)
    end_bay(st,p,True)
    garden_hall(st,p)
    stair.install(st,p,sys.modules[__name__])
    outside(st,p)
    views(st)
    st.s.render.resolution_x,st.s.render.resolution_y=1920,1080
    result=st.record()
    result['checks']=verify(full)
    return result


def vista_tower(g,p,x,y,width,top,panels,red=False):
    face='浅砖' if red else '楼灰'
    g.box(x,y+.837,(top-7.)/2,width,1.674,top+7.,p[face])
    g.box(x,y-.047,top-.146,width+.092,.176,.137,p['浅框'])
    rows=6 if red else 18
    for j in range(rows):
        hgt=(top+6.65)/rows
        z=top-.33-(j+.5)*hgt
        for i in range(panels):
            u=x+(i+.5-panels*.5)*width/panels
            w=width/panels*(.564 if red else .792)
            g.box(u,y-.012,z,w,.032,hgt*.627,p['窗影' if red else '远玻'])
            if not red and i%3==1:
                g.box(u,y-.086,z-hgt*.14,w,.152,hgt*.15,p['楼白'])
            g.box(u,y-.042,z,.047,.053,hgt*.637,p['浅框'])
    if red:
        for j in range(83):
            g.box(x,y-.005,top-.246*j,width,.011,.018,p['墙影'])


def tree_shadow(g,p,x,y,height,rng,bare):
    q=Shape()
    start=Vector((x,y,-7.42))
    def limb(a,b,w,k):
        g0=(b-a)
        q.rod(a,b,w,p['枝褐'],5,w*.59)
        if k:
            # Tangent continuity creates a load-bearing main branch and a
            # finer lateral at each fork. The deciduous silhouettes remain open.
            for j in range(2):
                angle=rng.uniform(-pi,pi)
                t=(.788 if j==0 else .564)*rng.uniform(.919,1.091)
                stem=g0.normalized()*(1.08 if j==0 else .75)
                delta=stem+Vector((cos(angle),sin(angle),rng.uniform(.083,.694)))
                limb(b,b+g0.length*t*delta.normalized(),w*(.713 if j==0 else .473),k-1)
        elif bare:
            u=g0.normalized()
            for j in range(2):
                a=rng.uniform(0.,tau)
                end=b+.55*(u+Vector((cos(a),sin(a),.5)))
                q.rod(b,end,.008,p['枝褐'],4,.001)
        else:
            for j in range(8):
                pt=b+Vector((rng.uniform(-.694,.694),rng.uniform(-.695,.695),rng.uniform(-.634,.605)))
                sz=rng.uniform(.21,.52)
                ball(q,*pt,sz*1.029,sz,sz*.957,p['外叶'+rng.choice('一二三四')],6,3,.771)
    foot=start+Vector((.29,.08,(height+7.42)*.42))
    q.rod(start,foot,.178,p['枝褐'],8,.122)
    for j in range(5):
        a=tau*j/5
        stop=foot+Vector((1.128*cos(a),1.134*sin(a),rng.uniform(.131,.192)*(height+7.42)))
        limb(foot,stop,.056,4 if bare else 2)
    distance=max(0.,9.164-min(pt[0] for pt in q.verts)) if x>9. else 0.
    h.append(g,transform(q,place(distance,0.,0.)))


def outside(st,p):
    # Reference V22 52–54 s, 63–73 s and 93 s. These angular silhouettes do
    # not continue into either source scene or the master.
    g=Shape()
    g.box(10.3,4.,-7.52,29.,46.,.212,p['池绿'])
    g.box(.249,13.,-7.364,2.471,19.831,.122,p['路灰'])
    vista_tower(g,p,2.461,24.557,5.164,10.91,5,True)
    for j in range(4):
        vista_tower(g,p,-31.+j*8.2,36.+j*.76,7.523,15.037+cos(j)*2.992,6)
    rear=Shape()
    for u,d,w,t in ((-18.,31.,7.791,8.18),(-10.,33.,5.98,8.141),(12.275,29.,6.911,10.164),
                    (19.17,32.,5.672,11.87)):
        vista_tower(rear,p,u,d,w,t,7)
    vista_tower(rear,p,11.614,21.775,9.26,4.061,7,True)
    h.append(g,transform(rear,place(0.,0.,0.,-pi/2)))
    # Low horizon beyond the half-landing. Keep open sky over the roof line.
    g.box(23.562,.12,-3.973,.18,36.179,9.182,p['池绿'])
    g.box(1.473,23.672,-3.76,13.325,.12,9.111,p['外叶二'])
    add(st,EXTERIOR,'北窗远楼和红墙',g,note=CAPTION)
    rng=Random(5822)
    g=Shape()
    for x,y,z in ((6.741,14.11,8.646),(-7.14,18.003,6.424),(-9.9,14.6,6.584),
            (14.408,-6.424,4.938),(16.127,-1.168,4.152),(17.8,3.846,5.211),
            (21.281,-8.894,5.176),(14.793,-11.446,4.868)):
        tree_shadow(g,p,x,y,z,rng,False)
    for x,y,z in ((13.684,1.397,6.113),(14.319,-3.926,6.26),(15.152,-7.197,5.214),
                  (17.726,.057,5.884),(18.125,-5.235,6.827)):
        tree_shadow(g,p,x,y,z,rng,True)
    q=Shape()
    tree_shadow(q,p,0.,0.,7.971,rng,False)
    for x,y,z in ((3.217,12.416,.418),(15.517,1.63,.732),(17.649,-3.244,.793)):
        crown=Shape()
        h.append(crown,q)
        h.append(g,transform(crown,place(x,y,0.)@Matrix.Diagonal((z,z,1.,1.))))
    add(st,EXTERIOR,'平台外树梢与枝影',g,note=CAPTION)
    g=Shape()
    for point,size in (((40.,1.,11.),(.027,63.,54.)),((1.,43.,11.),(66.,.027,54.))):
        g.box(*point,*size,p['窗外天空'])
    ob=add(st,EXTERIOR,'两面远空',g,note=CAPTION)
    ob.visible_diffuse=False
    ob.visible_shadow=False
    ob.visible_volume_scatter=False


# From the preceding survey views, in walking order. Six-element records
# reuse the source camera and its optics. Full records have world-space
# eyes, targets, roll in radians and focal length in mm at a 36 mm gate.
VIEWS=(
    ('转角望圆桌',1,'56',1,'V17',17.55),
    ('五把围椅',11,'56',51,'V17',80.4167),
    ('电梯门楣和扶手',21,'56',81,'V17',107.9167),
    ('二层抬头望平台',31,'56',101,'V17',126.25),
    ('从三层望下行梯',41,'56',131,'V20',44.7833),
    ('三层望展厅门',51,'56',141,'V20',69.25),
    ('沿廊望阅读角',61,'56',201,'V20',94.375),
    ('窗框和横档',71,'56',241,'V20',151.125),
    ('橙色沙发和玻璃几',81,'56',281,'V21',21.32),
    ('阅读角外回望展廊',91,'56',311,'V20',171.625),
    ('银框下看北廊',101,(-3.6893,2.8788,5.5143),(-5.2503,6.0133,6.1565),-0.06895,21.244852,'V22',6.16),
    ('三楼斜廊口',111,(-3.6952,3.0057,5.3788),(-5.7128,5.9367,5.2672),-0.03103,21.244852,'V22',7.41),
    ('第一幅长框',121,(-5.6006,5.3999,5.3807),(-8.1192,7.9092,5.1965),-0.00924,21.244852,'V22',11.16),
    ('白板与绿板',131,(-7.2018,6.9975,5.3803),(-9.7309,9.4986,5.2341),-0.01396,21.244852,'V22',13.66),
    ('北行第一组对门',141,(-9.7093,9.6261,5.3532),(-12.303,12.0642,5.3077),-0.00804,21.244852,'V22',17.66),
    ('门框与铜锁',151,(-12.1241,12.0885,5.3328),(-14.6249,14.6162,5.1582),-0.00927,21.244852,'V22',21.16),
    ('走廊中段',161,(-14.3908,14.2767,5.3115),(-16.884,16.8073,5.0802),-0.0173,21.244852,'V22',24.16),
    ('第二对书写板',171,(-19.1279,19.093,5.2962),(-21.5727,21.6608,4.9751),-0.01179,21.244852,'V22',30.66),
    ('长廊后半段',181,(-22.8205,22.8273,5.2545),(-25.283,25.3727,4.893),-0.00592,21.244852,'V22',35.41),
    ('北端成对木门',191,(-31.1109,31.062,5.2477),(-33.6231,33.581,5.1164),-0.0131,21.244852,'V22',46.16),
    ('端窗和饮水机',201,(-35.555,35.4402,5.2666),(-38.0685,37.9586,5.1497),-0.02403,21.244852,'V22',51.91),
    ('楼梯门前右转',211,(-36.6955,36.5468,5.2555),(-39.1492,39.1228,5.1255),-0.01709,21.244852,'V22',53.41),
    ('转入北梯',221,(-37.1966,38.1253,5.2643),(-36.4237,41.5947,5.0664),-0.01344,20.6948469,'V22',55.4),
    ('北梯下跑',231,(-36.9063,38.5656,5.2966),(-34.5511,41.2011,4.8715),-0.02546,20.6948469,'V22',56.2),
    ('仰看砖柱通窗',241,(-36.3754,39.3719,5.4254),(-34.0829,41.8064,6.6466),0.00565,20.6948469,'V22',58.4),
    ('折返平台采光',251,(-35.4803,41.1788,6.2129),(-32.5453,42.7614,7.4598),-0.03967,20.6948469,'V22',63.0),
    ('木扶手转头',261,(-34.7223,41.732,6.6774),(-31.3186,42.6051,7.2489),0.01727,20.6948469,'V22',65.2),
    ('通窗下护栏',271,(-34.1566,42.0019,6.9572),(-30.6242,42.2376,6.5831),-0.02065,20.6948469,'V22',67.0),
    ('回身看两层灰门',281,(-33.1552,42.9345,7.2932),(-34.1822,39.578,6.6991),0.01767,20.7644664,'V22',81.4),
    ('上行第二跑',291,(-33.0936,42.5521,7.4221),(-34.7823,39.4339,7.1084),0.03371,20.7644664,'V22',81.9),
    ('四楼平台护栏',301,(-33.1038,41.8474,7.4104),(-35.4982,39.2137,7.4724),-0.01687,20.7644664,'V22',82.7333),
    ('四层窗光和红管',311,(-33.5884,40.9649,7.6773),(-36.445,38.8579,7.9485),-0.03062,20.7644664,'V22',84.2333),
    ('四楼层牌',321,(-34.4355,40.2537,8.4347),(-37.5156,38.5608,9.0012),-0.03984,20.7644664,'V22',86.7333),
    ('穿过灰门望侧廊',331,(-34.9406,39.77,8.7376),(-38.2192,38.3869,8.8453),-0.03686,20.7644664,'V22',88.2333),
    ('饮水机与窗台',341,(-37.2112,38.5477,9.2888),(-40.74,38.5164,8.8194),-0.01667,20.7644664,'V22',93.2333),
    ('穿过花园门洞',351,(-37.0118,36.099,9.2765),(-37.5489,32.6163,8.7703),-0.11306,20.8445831,'V22',96.2333),
    ('从入口看餐桌',361,'47',61,'V22',103.4),
    ('门洞与书架',371,'47',101,'V22',118.7),
    ('木椅和茶几',381,'47',111,'V22',121.4),
    ('隔断和餐桌',391,'47',91,'V22',138.9),
    ('六跨采光顶',401,'47',81,'V22',152.1),
    ('隔断内看木门',411,(-32.1908,31.8037,9.2255),(-29.8147,29.1527,9.2134),0.00192,20.83198,'V23',0.0825),
    ('从内窗过会议室廊',421,(-31.5826,31.2005,9.215),(-29.235,28.5243,9.1953),-0.00522,20.83198,'V23',0.8325),
    ('短廊右转',431,'55',131,'V23',5.44),
    ('四窗与长桌',441,'55',1,'V23',13.36),
    ('挂钟和两排椅',451,'55',41,'V23',45.01),
    ('打开的门扇',461,'55',61,'V23',53.89),
    ('沿廊望两室',471,'55',151,'V23',4.2075),
    ('为公与展板',481,'55',161,'V24',0.125),
    ('二室门口',491,'55',181,'V24',18.5167),
    ('二室门扇与窗',501,'55',201,'V24',22.1833),
    ('二室环桌',511,'55',221,'V24',25.0167),
    ('二室移动屏',521,'55',241,'V24',27.1833),
    ('展板廊尽端',531,'55',271,'V25',2.875),
    ('第一处玻璃隔断',541,'55',291,'V25',17.875),
    ('穿过玻璃门',551,'55',331,'V25',36.15),
    ('高远正气自主求实',561,'55',361,'V25',39.65),
    ('大厅回望长廊',571,'55',381,'V25',52.55))


def views(st):
    for source in VIEWS:
        label,frame=source[:2]
        clip,t=source[-2:]
        if len(source)==6:
            code,i=source[2:4]
            old=next(m.camera for m in scene(code).timeline_markers if m.frame==i)
            ob=old.copy()
            ob.name=KEY+'视角·'+label
            ob.matrix_world=SOURCES[code][1]@old.matrix_world
            st.group('机位',local=True).objects.link(ob)
            st.s.timeline_markers.new(label,frame=frame).camera=ob
            st.s.frame_end=max(frame,st.s.frame_end)
            if frame==1:
                st.s.camera=ob
            ob['HZ2_原场景']=code
            ob['HZ2_原物件']=old.name
            st.views.append(ob.name)
        else:
            eye,target,roll,lens=source[2:6]
            ob=st.view(label,frame,eye,target,lens)
            ob.matrix_world=ob.matrix_world@Matrix.Rotation(roll,4,'Z')
        ob['HZ2_画幅']='16:9'
        ob['HZ2_参考编号']=clip
        ob['HZ2_参考秒']=t


def route58():
    h0=stair.H
    s,t=stair.START,stair.TURN
    r=stair.R
    return (
        ('北廊前厅',(.846,-L-1.662,0.)),
        ('银框北侧',(.846,-L+.413,0.)),
        ('长廊中央',(.852,-L+23.,0.)),
        ('三层梯门前',(.85,-.068,0.)),
        ('穿三层灰门',(2.614,-.068,0.)),
        ('北梯下跑前',(3.134,.698,0.)),
        ('下跑第一阶',(s,.704,r/2)),
        ('下跑第十二阶',(t,.704,h0/2-r/2)),
        ('北窗下',(7.618,.704,h0/2)),
        ('转角窗下',(7.618,-.892,h0/2)),
        ('上跑第一阶',(t,-.892,h0/2+r/2)),
        ('上跑第十二阶',(s,-.892,h0-r/2)),
        ('四层平台',(3.028,-.84,h0)),
        ('门内缓冲',(2.653,-.137,h0)),
        ('穿四层灰门',(.572,-.137,h0)),
        ('四楼花园前',(.572,-3.417,h0)),
        ('穿过花园门口',(-1.916,-3.417,h0)),
        ('木地板中间',(-2.743,-3.89,h0)),
        ('退回花园门内',(-1.916,-3.417,h0)),
        ('转向会议室',(.572,-3.417,h0)),
        ('内窗前',(.651,-9.80,h0)),
        ('木门前',(.658,-10.644,h0)),
        ('穿过木门',(.659,-12.379,h0)),
        ('第一会议室门内',(-1.822,-12.379,h0)))


def changed(a,b):
    return max(abs(x) for row in a-b for x in row)>.00016


def verify_sources(sc):
    shared=modified=0
    expected=set()
    for code,(prefix,basis) in SOURCES.items():
        for src in scene(code).objects:
            if src.type not in {'MESH','LIGHT'}:
                continue
            label=src.name[len(prefix):]
            key=KEY+code+'·'+label
            if label in OMIT[code]:
                require(key not in sc.objects,'Retained old cap '+label)
                continue
            expected.add(key)
            ob=sc.objects[key]
            require(ob!=src and ob.get('HZ2_原物件')==src.name and ob.get('HZ2_原场景')==code,key)
            require(not changed(ob.matrix_world,basis@src.matrix_world),'Moved source '+key)
            if (code,label) in PRIVATE:
                require(ob.data!=src.data and ob.get('HZ2_接缝'),key)
                modified+=1
            else:
                require(ob.data==src.data,'Unshared copy '+key)
                shared+=1
        require(not any(ob.name.startswith(KEY) for ob in scene(code).objects),'Source study '+code)
    require(modified==3 and expected=={ob.name for ob in sc.objects
            if ob.type!='CAMERA' and ob.get('HZ2_原场景')},'Source copies')
    return dict(shared=shared,private=modified)


def survey_views(sc):
    check_views(sc,KEY,[row[1] for row in VIEWS])
    require(sc.render.resolution_x*9==sc.render.resolution_y*16,'Walk aspect')
    require(len(sc.timeline_markers)==len(VIEWS)==58,'Walk timeline')
    for row in VIEWS:
        name,frame=row[:2]
        ob=next(m.camera for m in sc.timeline_markers if m.frame==frame)
        require(ob.name==KEY+'视角·'+name and row[-2]==ob['HZ2_参考编号']
                and abs(row[-1]-ob['HZ2_参考秒'])<.0002,name)
        if len(row)==6:
            code,i=row[2:4]
            old=next(m.camera for m in scene(code).timeline_markers if m.frame==i)
            matrix=SOURCES[code][1]@old.matrix_world
            require(ob.data==old.data and ob!=old,'Camera data '+name)
        else:
            eye,target,roll,lens=row[2:6]
            require(abs(ob.data.lens-lens)<.0002 and abs(ob.data.sensor_width-36.)<.001,name)
            rot=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y')
            matrix=Matrix.Translation(eye)@rot.to_matrix().to_4x4()@Matrix.Rotation(roll,4,'Z')
        require(not changed(ob.matrix_world,matrix),'Changed camera '+name)


def local_mesh(sc,*labels):
    return tree([sc.objects[KEY+label] for label in labels],P)


def verify_junctions(sc):
    # The backs of the two walls must not overlap the first conference room,
    # and no outside branch may enter the stair window or passage.
    west=local_mesh(sc,'47·'+WALL,'47·'+garden.DECK,'47·白色下挂梁与两侧斜墙')
    first=local_mesh(sc,*['55·'+k for k in (meeting.FLOOR,meeting.WALL,meeting.BEVEL,
                                         meeting.SWING,'两处凹顶与周边筒灯')])
    require(not west.overlap(first),'Shared garden and meeting wall')
    branch=local_mesh(sc,'平台外树梢与枝影')
    frames=local_mesh(sc,stair.GLASS,'三层北向端窗与上亮','四层北向端窗与上亮','斜墙砖与上层红管')
    require(not branch.overlap(frames),'Branch in window')
    aisle=local_mesh(sc,'55·'+LEAF,'侧门长锁与面板')
    upper=local_mesh(sc,'两处磨砂窗与木门回墙')
    # A short horizontal probe at the outer lock must still meet air
    # before it reaches the frosted sill.
    gate=MEETING@Vector(meeting.GARDEN_PORTAL)
    require((gate-Vector((.662,35.24-L+.406,H))).length<.0001,'Gate offset')
    near=h.hit(aisle,gate+h.U*.874,h.X,.592,'Right gate jamb')
    far=h.hit(aisle,gate+h.U*.874,-h.X,.592,'Left gate jamb')
    require(.807<near.x-far.x<.84,'Gate width')
    q=h.hit(upper,(.604,GATE+.752,H+1.071),h.X,1.151,'Return depth')
    require(abs(q.x-RIGHT)<.026,'Frosted window return')
    probes=[]
    for x,u,v in ((.139,(583,159),(611,112)),(1.184,(383,157),(345,110))):
        tip=h.hit(aisle,(x,GATE+.012,H+2.251),-h.U,.191,'Timber head')
        probes.extend(((411,1000,P@tip,u,12.),(421,1000,P@tip,v,13.)))
    return dict(width=round(near.x-far.x,4),projection=h.pixels(sc,probes))


def verify_hall(sc):
    doors=local_mesh(sc,WOOD)
    lights=local_mesh(sc,LED)
    probes=[]
    for side,entries in enumerate((LOPEN,ROPEN)):
        for s in entries:
            d=h.X if side else -h.X
            q=h.hit(doors,(WIDE/2,s-L,.72),d,1.063,'Office door')
            require(abs(q.x-(WIDE if side else 0.))<.198,'Door depth')
            top=h.hit(doors,(WIDE-.017 if side else .017,s-L,2.215),-h.U,.106,'Door trim')
            require(abs(top.z-2.183)<.001,'Door head')
    for j in LIGHT_MODULES:
        s=1.11209+j*SEAM
        q=h.hit(lights,(WIDE/2,s-L,2.707),h.U,.199,'Square light')
        require(abs(q.z-2.846)<.001,'Lamp height')
        if j==9:
            probes.append((111,815,P@q,(334,139),8.))
    for x,s,u in ((.017,1.05-.538,(177,66)),(.017,1.05+.538,(230,122))):
        q=h.hit(doors,(x,s-L,2.215),-h.U,.106,'First door')
        probes.append((111,815,P@q,u,14.))
    return dict(doors=len(LOPEN)+len(ROPEN),panels=len(LIGHT_MODULES),
                projection=h.pixels(sc,probes))


def verify_risers(sc):
    steps=local_mesh(sc,stair.STEPS)
    probes=[]
    # Selected observations in the source decodes, in pixel coordinates.
    refs=(
        (221,1008,1,((0,434,536),(3,530,391),(6,590,295),(9,633,231),(11,652,194))),
        (231,1008,1,((2,138,486),(5,241,319),(7,283,252),(9,315,202),(11,335,160))),
        (281,920,-1,((0,498,120),(2,464,159),(5,399,232),(7,341,301),(10,203,457))),
        (291,920,-1,((0,413,176),(2,382,216),(4,339,269),(7,243,397))),
        (301,920,-1,((0,320,228),(3,265,311),(6,161,475))),
        (311,920,-1,((0,196,302),(2,134,401),(3,80,478))))
    for sign in (1,-1):
        for j in range(12):
            x=stair.START+j*stair.G
            y=stair.MID+.827*sign
            z=stair.R*(j+1) if sign==1 else H-j*stair.R
            q=h.hit(steps,(x+.156*sign,y,z+.102),-h.U,.141,'Tread level')
            require(abs(q.z-z)<.001,'Riser spacing '+str(j))
    for frame,width,sign,targets in refs:
        y=stair.NORTH-stair.BORDER-.003 if sign>0 else stair.SOUTH+stair.BORDER+.003
        for j,u,v in targets:
            x=stair.START+j*stair.G
            z=stair.R*(j+1) if sign==1 else H-j*stair.R
            face=h.hit(steps,(x-.055*sign,y,z-.006),sign*h.X,.09,'Nosing')
            require(abs(face.x-x+.0165*sign)<.001,'Lip position')
            probes.append((frame,width,P@face,(u,v),7.6))
    return dict(risers=24,level=H,projection=h.pixels(sc,probes))


def join_probes(sc):
    # The full room aisles are checked in the parent studies. Here test both
    # sides of each joined boundary, including the original floor behind it.
    transfer={
        '47':(garden.DECK,WALL,'四格白框和中间双竖料','短木桩花池'),
        '55':(LEAF,meeting.WALL,meeting.FLOOR,meeting.LEAVES,meeting.SWING,meeting.CLOSED,
              '黑边地砖及门槛','分缝吊顶和方灯'),
        '56':(HALL,'三层前厅墙身','三层四只分类箱','三层消防柜和地面标识','上层分配厅吊顶')}
    parts=[]
    for ob in sc.objects:
        if ob.type!='MESH':
            continue
        code=ob.get('HZ2_原场景')
        if code:
            label=ob.name[len(KEY+code+'·'):]
            if not label.startswith(transfer[code]):
                continue
        elif ob.name[len(KEY):] in ('平台外树梢与枝影','北窗远楼和红墙','两面远空'):
            continue
        parts.append(ob)
    bvh=tree(parts,P)
    route=[Vector(pt) for name,pt in route58()]
    samples=0
    for j,(a,b) in enumerate(zip(route,route[1:])):
        slope=j in (5,6,7,9,10,11)
        error=.174 if slope else .016
        cross=h.U.cross(b-a).normalized()
        count=1+int((b-a).length/.092)
        for i in range(count+1):
            pt=a.lerp(b,i/count)
            for t in (-.30,-.15,0.,.15,.30):
                centre=pt+t*cross
                foot=h.hit(bvh,centre+error*h.U,-h.U,error*2.,'Walk surface')
                require(bvh.ray_cast(foot+.023*h.U,h.U,1.962)[0] is None,'Passage '+str(centre))
                samples+=1
            # A walking step can span two risers. Check the horizontal
            # body above them and use the actual support under both feet.
            for z in ((.35 if slope else .053),.713,1.076,1.54,1.875):
                for v in (h.X,-h.X,h.Y,-h.Y):
                    require(bvh.ray_cast(pt+z*h.U,v,.30)[0] is None,'Body '+str(pt))
    return samples


def verify(full):
    orig=bpy.context.scene
    try:
        refresh_sources()
        sc=activate('58')
        require(all(ob.name.startswith(KEY) for ob in sc.objects),'North study')
        if full:
            require(not any(ob.name.startswith(KEY) for ob in scene('31').objects),'Unregistered walk')
        survey_views(sc)
        return dict(views=len(VIEWS),sources=verify_sources(sc),hall=verify_hall(sc),
                    stairs=verify_risers(sc),gate=verify_junctions(sc),walk=join_probes(sc),
                    lights=sum(o.type=='LIGHT' for o in sc.objects))
    finally:
        bpy.context.window.scene=orig
