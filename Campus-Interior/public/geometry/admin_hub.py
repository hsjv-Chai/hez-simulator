# SPDX-License-Identifier: GPL-3.0-or-later
"""Two-level administrative study, level 2 lounge. Dimensions in metres.

The origin is the right end of the six-panel cupboard as seen from
the lounge. X points toward this cupboard, Z up. Both the approach
and opposite wall fit a 45-degree turn. Campus registration is pending.
"""
from math import sin, cos, pi, tau, sqrt, atan2, radians
import sys

from mathutils import Vector, Matrix
from kit import Shape, scene, activate, bpy
from survey_parts import Study, colour, grain, ball, section, cuboid, beam
from survey_parts import check_views, place, require, transform, tree, radial
import garden_furnishings as craft
import admin_flight as flights
import admin_reading as library

KEY='J6·共享厅·'
NAME='56  行政楼 · 二层共享厅、折返梯与三层阅读角'
NOTE=('行政楼二层至三层连续局部。以二层六格柜右端落地为原点，按门高和墙砖腰线估算尺度。'
      '中间平台、上行踏步、遮挡区及可动家具位置为估计。展板保留分区，不复刻人像、姓名和作品内容。'
      '暂未取得整校和四楼的共同测量基准。')
I=Matrix.Identity(4)
X,Y,U=Vector((1.,0.,0.)),Vector((0.,1.,0.)),Vector((0.,0.,1.))
TILE=1.367
HIGH=3.157
HALL=4.662
R2=sqrt(2)
FAR=-8.887
COR=-7.876
BEGIN=((FAR+COR)/2,(COR-FAR)/2)
END=((FAR-1.445)/2,(-1.445-FAR)/2)
FIRE=(-7.224,-5.716)
FLOOR='二层花岗岩围边水磨石'
SIDE='二层走廊和斜墙'
BASE='二层柜体和高窗洞'
GALLERY='九幅错落画框'
TABLE='圆几和榫接环架'
CAB='六格榉木柜门'
DOOR='二层木门和套线'
LIGHTS='局部采光'
CHAIRS=((-2.708,2.425,-10.),(-1.984,3.237,-113.),(-1.132,2.814,-151.),
        (-1.119,1.929,144.),(-1.887,1.590,102.))
SEATS=tuple(f'围椅 {i+1:02d}' for i in range(len(CHAIRS)))


def palette():
    p={}
    data={
        '白灰':((.813,.785,.731),.81),'顶面':((.893,.874,.847),.82),
        '釉白':((.774,.762,.729),.172),'牙白':((.856,.831,.762),.42),
        '浅缝':((.51,.479,.418),.5),'深缝':((.163,.146,.122),.55),
        '深灰':((.054,.061,.067),.42),'墨石':((.023,.021,.026),.22),
        '缎墨':((.012,.014,.016),.45),'铝灰':((.178,.182,.178),.31,.71),
        '拉丝':((.482,.476,.439),.258,.844),'铬':((.662,.7,.712),.145,.88),
        '门灰':((.189,.196,.197),.365,.38),'扣灰':((.083,.077,.082),.32,.56),
        '浅金':((.617,.39,.13),.265,.66),'旧铜':((.305,.202,.079),.43,.61),
        '乳罩':((1.,.972,.893),.31,0.,1.,1.88),'冷光':((.916,.942,1.),.23,0.,1.,2.72),
        '缥青':((.364,.571,.542),.215,.05,.22),
        '玻璃':((.697,.79,.743),.11,.078,.114),'暗玻':((.099,.136,.149),.216,.17,.405),
        '天光':((.902,.926,1.),.86,0.,1.,1.426),
        '落影':((.216,.149,.09),.535),'槽影':((.083,.037,.017),.627),
        '白卡':((.813,.745,.582),.82),'灰卡':((.491,.478,.428),.83),
        '榉芯':((.483,.272,.121),.379),'门芯':((.336,.125,.052),.329),
        '松石':((.009,.076,.067),.39),'皮线':((.012,.059,.047),.51),
        '嫩绿':((.013,.338,.134),.471),'青绿':((.007,.242,.079),.282,.0,1.,.214),
        '翠绿':((.009,.102,.075),.257),'深绿':((.007,.092,.039),.435),
        '荧绿':((.047,.745,.211),.39,0.,1.,1.21),
        '朱红':((.527,.019,.021),.39,.14),'赤棕':((.284,.014,.013),.38,.08),
        '警黄':((.693,.458,.027),.412),'墨蓝':((.011,.042,.152),.381),
        '洁蓝':((.029,.064,.305),.424,.1),'分类红':((.431,.021,.025),.411,.124),
        '分类灰':((.179,.195,.194),.412,.143),'分类绿':((.014,.157,.048),.423,.081),
        '蓝光':((.198,.533,1.),.242,0.,1.,1.54),
        '夹灰':((.276,.266,.251),.435),'托灰':((.124,.128,.124),.398,.579),
    }
    for key,params in data.items():
        p[key]=colour(KEY+key,*params)
    for key,rgb,rough,spec in (
            ('榉门',(.423,.253,.123),.32,(12.,.00014,.085,(2.,8.,.384))),
            ('黄榉',(.345,.132,.039),.27,(17.,.00007,.116,(4.,2.4,.461))),
            ('浅木',(.263,.099,.036),.428,(11.,.0001,.103,(.55,7.,2.))),
            ('红木',(.143,.042,.018),.226,(17.,.00013,.137,(.51,4.,1.12))),
            ('柚木',(.298,.115,.048),.313,(9.,.00012,.122,(5.,7.,.37))),
            ('枣红',(.128,.032,.022),.269,(15.,.00009,.131,(1.,8.,.89))),
            ('石套',(.587,.451,.322),.354,(15.,.00021,.125,(1.,1.,3.))),
            ('浅麻',(.278,.282,.282),.311,(213.,.00026,.54)),
            ('深麻',(.076,.074,.073),.32,(188.,.00024,.62))):
        p[key]=colour(KEY+key,rgb,rough)
        grain(p[key],*spec)
    for key in ('黄榉','浅木','红木','枣红','松石','釉白','赤棕'):
        craft._finish(p[key],.268,.193)
    craft._finish(p['浅木'],.042,.412)
    next(n for n in p['浅木'].node_tree.nodes
         if n.type=='BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value=.153
    grain(p['松石'],368.,.000098,.048)
    for key,rgb,scale in (('黄石',(.556,.409,.231),195.),('黄阶',(.582,.405,.195),154.)):
        m=p[key]=colour(KEY+key,rgb,.265)
        # Procedural stone chips in object metres keep their scale on the steps.
        graph=m.node_tree
        bs=next(n for n in graph.nodes if n.type=='BSDF_PRINCIPLED')
        uv=graph.nodes.new('ShaderNodeTexCoord')
        chip=graph.nodes.new('ShaderNodeTexVoronoi')
        chip.inputs['Scale'].default_value=scale
        ramp=graph.nodes.new('ShaderNodeValToRGB')
        c=ramp.color_ramp
        c.elements[0].position=.132
        c.elements[0].color=(.254,.185,.117,1.)
        c.elements[1].position=.778
        c.elements[1].color=(.72,.662,.54,1.)
        for t,k in ((.307,.7),(.482,1.),(.612,1.21)):
            c.elements.new(t).color=(*[min(q*k,.994) for q in rgb],1.)
        graph.links.new(uv.outputs['Object'],chip.inputs['Vector'])
        graph.links.new(chip.outputs['Color'],ramp.inputs[0])
        graph.links.new(ramp.outputs[0],bs.inputs['Base Color'])
    return p


def add(st,key,name,g,at=(0.,0.,0.),angle=0.,note=''):
    return st.add(key,name,transform(g,place(*at,angle)),note=note)


def area(st,name,pos,w,h,energy,colour_rgb=(1.,.956,.917),toward=(0.,0.,-1.),spot=None):
    ident=KEY+name
    require(ident not in bpy.data.objects,ident)
    light=bpy.data.lights.new(ident,'SPOT' if spot else 'AREA')
    if spot:
        light.shadow_soft_size=.043
        light.spot_size,light.spot_blend=spot,.754
    else:
        light.shape='RECTANGLE'
        light.size,light.size_y=w,h
    light.energy,light.color=energy,colour_rgb
    ob=bpy.data.objects.new(ident,light)
    st.group(LIGHTS,local=True).objects.link(ob)
    ob.location=pos
    ob.rotation_euler=Vector(toward).to_track_quat('-Z','Y').to_euler()
    ob['HZ2_依据']='仅为局部预览估计室内返光和洗墙光。'
    st.objects.append(ident)


def disk(g,x,y,z,r,h,m,n=32):
    g.rod((x,y,z-h/2),(x,y,z+h/2),r,m,n)


def datum(g,x,y,dx,dy,z=0.):
    transform(g,place(x,y,z,atan2(dy,dx)))


def append(g,other):
    n=len(g.verts)
    lookup=[]
    for material in other.mats:
        if material not in g.mats:
            g.mats.append(material)
        lookup.append(g.mats.index(material))
    g.verts.extend(other.verts)
    g.faces.extend(tuple(j+n for j in f) for f in other.faces)
    g.indices.extend(lookup[i] for i in other.indices)
    g.smooth.extend(other.smooth)


def lined(g,p,a,b,z,high,w=.126,wainscot=True,crown=True,face='白灰'):
    """Panel runs from a to b. Visible side is to the left."""
    dx,dy=b[0]-a[0],b[1]-a[1]
    length=sqrt(dx*dx+dy*dy)
    require(length>.002,'Wall length')
    part=Shape()
    cuboid(part,.00073,-w,0.,length-.00073,0.,high,p[face])
    if wainscot:
        cuboid(part,0.,0.,0.,length,.016,.141,p['墨石'])
        cuboid(part,0.,0.,.141,length,.0075,TILE-.01,p['浅缝'])
        n=max(1,round(length/.153))
        for i in range(n):
            for r in range(4):
                zz=.141+(TILE-.151)*r/4
                cuboid(part,length*i/n+.0009,.0075,zz+.00086,length*(i+1)/n-.0009,.012,
                       zz+(TILE-.151)/4-.00086,p['釉白'])
        if crown:
            cuboid(part,0.,0.,TILE-.011,length,.014,TILE+.011,p['墨石'])
    datum(part,*a,dx,dy,z)
    append(g,part)


def frame(g,p,x,y,z,w,h,depth=.039,wall='枣红',art='灰卡',edge=.021):
    """Frame, glass and empty mount facing local +Y."""
    m=p[wall]
    g.box(x,y+.009,z,w,.018,h,p['夹灰'])
    g.box(x,y+.02,z,w-.02,.004,h-.02,p['白卡'])
    g.box(x,y+.0225,z,w*.686,.001,h*.608,p[art])
    g.box(x,y+.025,z,w-.036,.002,h-.036,p['玻璃'])
    for s in (-1,1):
        a=x+s*(w-edge)*.5
        b=z+s*(h-edge)*.5
        g.box(a,y+(depth+.011)*.5,z,edge,depth-.011,h,m)
        g.box(x,y+(depth+.011)*.5,b,w-2*edge,depth-.011,edge,m)
        g.box(a-s*edge*.46,y+depth-.004,z,edge*.093,.003,h-edge,p['浅金'])
        g.box(x,y+depth-.004,b,w-2*edge,.003,edge*.093,p['浅金'])


def clad_door(g,p,x,y,width=1.045,h=2.198,reverse=False,ajar=False):
    a=Shape()
    for s in (-1,1):
        for t,v,d,k in ((.054,.021,.257,'柚木'),(.011,.029,.018,'门芯')):
            a.box(s*(width/2-t),v-d/2,h*.5,t*2,d,h,p[k])
    a.box(0.,-.102,h-.053,width-.216,.247,.106,p['柚木'])
    a.box(0.,.016,h-.013,width-.024,.024,.026,p['门芯'])
    a.box(0.,-.207,(h-.108)/2,width-.213,.054,h-.112,p['门芯'])
    a.box(0.,-.172,(h-.108)/2,width-.241,.016,h-.134,p['柚木'])
    a.box(0.,-.092,.009,width-.218,.228,.018,p['石套'])
    a.box(0.,.026,h-.056,.194,.012,.055,p['深绿'])
    for e in (-.089,.089):
        a.rod((e,.03,h-.056),(e,.035,h-.056),.003,p['铬'])
    u=width*.5-.179
    a.box(u,-.158,1.04,.041,.016,.196,p['拉丝'])
    a.rod((u,-.156,1.067),(u,-.1,1.067),.015,p['拉丝'])
    a.rod((u,-.1,1.067),(u-.112,-.1,1.067),.011,p['铬'],12)
    if ajar:
        a.box(u-.082,-.079,1.,.022,.019,h-.145,p['槽影'])
    append(g,transform(a,place(x,y,0.,pi if reverse else 0.)))


def board(g,p,x,y,z,w,h,level):
    g.box(x,y,z,w,.022,h,p['拉丝'])
    g.box(x,y+.013,z,w-.017,.006,h-.017,p['深绿'])
    for i in range(7):
        t=x-w*.394+i*w*.131
        g.box(t,y+.017,z-.047,w*.109,.002,h*.741,p['翠绿'])
        for n in range(9):
            g.box(t,y+.0185,z-.047+h*.08*(n-4),w*.104,.001,.0018,p['青绿'])
    for i in (-1,1):
        for j in (-1,1):
            a=x+i*(w*.5-.023)
            b=z+j*(h*.5-.022)
            g.rod((a,y+.013,b),(a,y+.028,b),.008,p['铬'])
    number(g,p,level,x+.408*w,y+.022,z+.412*h,.069,p['牙白'])


def number(g,p,level,x,y,z,h,m):
    # Only public storey numbers. Directory cells remain unlettered.
    for j in range(3):
        g.box(x,y,z+(.5-j*.5)*h,h*.626,.003,h*.1,m)
    for j in (1,-1):
        k=-1 if j>0 or level==3 else 1
        g.box(x+.262*k*h,y,z+j*.25*h,.1*h,.003,h*.49,m)
    g.box(x-.627*h,y,z,h*.1,.003,h*1.09,m)
    for j in range(2):
        g.box(x-.842*h,y,z+(.5-j*.5)*h,h*.465,.003,h*.1,m)


def exit_sign(g,p,x,y,z,hanging=False):
    g.box(x,y,z,.358,.027,.15,p['铝灰'])
    g.box(x,y+.014,z,.33,.005,.12,p['缎墨'])
    if hanging:
        for s in (-1,1):
            g.rod((x+s*.151,y,z+.073),(x+s*.151,y,z+.423),.0032,p['托灰'])
        beam(g,(x+.063,y,z+.061),(x+.077,y,z+.436),.013,.008,p['缎墨'])
    for s in (-1,1):
        g.box(x+s*.046,y+.018,z,.009,.003,.091,p['荧绿'])
        g.box(x,y+.018,z+s*.046,.098,.003,.008,p['荧绿'])
        beam(g,(x-.143,y+.018,z),(x-.113,y+.018,z+s*.024),.004,.008,p['荧绿'])
    g.box(x-.107,y+.018,z,.082,.003,.009,p['荧绿'])


def spans(poly,axis,start,step):
    run=poly if not axis else [(b,a) for a,b in poly]
    x=start+int((min(a for a,b in run)-start)//step)*step
    while x<max(a for a,b in run):
        yy=sorted(b+(x-a)*(d-b)/(c-a) for (a,b),(c,d) in zip(run,run[1:]+run[:1])
                  if min(a,c)<=x<max(a,c))
        for l,r in zip(yy[::2],yy[1::2]):
            if r-l>.006:
                yield x,(l+r)/2,r-l
        x+=step


def terrazzo(g,p,poly,z,grid=.817,dx=.01,dy=.3):
    section(g,poly,z-.148,z,p['黄石'])
    for axis,start in enumerate((dx,dy)):
        for a,b,length in spans(poly,axis,start,grid):
            if not axis:
                g.box(a,b,z+.00024,.0032,length,.00048,p['深缝'])
            else:
                g.box(b,a,z+.00024,length,.0032,.00048,p['深缝'])


def edge(g,p,a,b,z=0.,w=.137,material='浅麻'):
    x,y=a
    dx,dy=b[0]-x,b[1]-y
    part=Shape()
    cuboid(part,0.,0.,.0005,sqrt(dx*dx+dy*dy),w,.0023+atan2(dy,dx)*.000053,p[material])
    datum(part,x,y,dx,dy,z)
    append(g,part)


def shell(st,p):
    width=(1.445+.992)/R2
    d=.992-HALL
    dist=(d-HALL-FAR)/R2
    depth=8.24
    def point(dx,dy):
        return (END[0]+(dx+dy)/R2,END[1]+(dy-dx)/R2)
    c=(d,HALL)
    poly=[(0.,0.),(0.,HALL),c,point(-depth,width),point(-depth,0.),END,BEGIN,(COR,0.)]
    floor=Shape()
    terrazzo(floor,p,poly,0.,.819,-2.775,1.97)
    for a,b in zip(poly,poly[1:]+poly[:1]):
        edge(floor,p,a,b)
    for y in (.012,width-.155):
        edge(floor,p,point(-depth,y),point(-.018,y),.00051,.145,'深麻')
    edge(floor,p,point(-.182,0.),point(-.182,width),.00084,.139,'深麻')
    st.add('下层楼面',FLOOR,floor)
    w=Shape()
    for l,r in ((-depth,-1.827),(-.782,.0)):
        lined(w,p,(l,0.),(r,0.),0.,2.913)
    for l,r in ((-depth,-6.14),(-5.095,dist)):
        lined(w,p,(r,width),(l,width),0.,2.913)
    for l in (-1.827,-6.14):
        h=0. if l>-4. else width
        w.box(l+.5225,h-.062*(1. if l>-4. else -1.),2.5555,1.045,.124,.715,p['白灰'])
        clad_door(w,p,l+.5225,h,reverse=l<-4.,ajar=l<-4.)
    frame(w,p,-3.486,.014,1.907,.56,.528)
    q=Shape()
    frame(q,p,0.,.0,1.98,.526,.572)
    append(w,transform(q,place(-3.992,width-.014,0.,pi)))
    w.box(-3.395,.024,1.488,.089,.024,.094,p['牙白'])
    w.box(-3.395,.041,1.49,.062,.017,.058,p['釉白'])
    for y in (0.,width):
        w.box(-.064,y,1.442,.185,.041,2.884,p['拉丝'])
    w.box(-.063,width/2,2.889,.185,width,.042,p['拉丝'])
    w.box(-depth/2,width/2,2.954,depth,width,.084,p['顶面'])
    for j in range(13):
        w.box(-.05-j*.6,width/2,2.91,.002,width,.004,p['浅缝'])
    for j in (1,2):
        w.box(-depth/2,width*j/3,2.91,depth,.002,.004,p['浅缝'])
    for j in (1,6,11):
        w.box(-.356-j*.6,width/2,2.903,.571,.555,.018,p['冷光'])
    q=Shape()
    exit_sign(q,p,0.,0.,2.612,True)
    append(w,transform(q,place(-.047,width/2,0.,pi/2)))
    add(st,'下层围护','共享厅入口走道',w,(*END,0.),-pi/4)
    w=Shape()
    for a,b in (((COR,0.),(FIRE[0],0.)),((FIRE[1],0.),(.0,0.)),(BEGIN,(COR,0.)),
                (END,BEGIN),((0.,HALL),(-.307,HALL)),((-1.352,HALL),c)):
        lined(w,p,a,b,0.,HIGH)
    cuboid(w,FIRE[0],-.192,2.73,FIRE[1],0.,HIGH,p['白灰'])
    cuboid(w,-1.352,HALL,2.198,-.307,HALL+.124,HIGH,p['白灰'])
    st.add('下层围护',SIDE,w)
    q=Shape()
    clad_door(q,p,-.8295,HALL,reverse=True)
    b=Shape()
    board(b,p,0.,0.,2.013,1.227,.934,2)
    append(q,transform(b,place(-2.523,HALL-.024,0.,pi)))
    st.add('下层围护',DOOR,q)
    panels=Shape()
    for i in range(9):
        frame(panels,p,-.9104-i*.5317,.008,(2.309 if not i%2 else 2.104)-.246,.492,.492,
              .037,'枣红','灰卡' if i%3 else '夹灰',.022)
    panels.box(-.27,.022,1.454,.086,.019,.082,p['牙白'])
    panels.box(-.27,.036,1.454,.053,.011,.027,p['釉白'])
    st.add('下层围护',GALLERY,panels)
    roof(st,p,poly[:3]+[point(0.,width)]+poly[5:])


def roof(st,p,poly):
    g=Shape()
    section(g,poly,HIGH+.084,HIGH+.211,p['顶面'])
    for j in range(2):
        for a,b,length in spans(poly,j,.039,.104):
            if length<.18:
                continue
            if j==0:
                g.box(a,b,HIGH+.039,.008,length-.117,.076,p['顶面'])
            else:
                g.box(b,a,HIGH+.04,length-.117,.008,.076,p['顶面'])
    for a,b in zip(poly,poly[1:]+poly[:1]):
        k=Shape()
        dx,dy=b[0]-a[0],b[1]-a[1]
        cuboid(k,-.006,-.034,HIGH-.048,sqrt(dx*dx+dy*dy)+.006,.152,HIGH+.05,p['顶面'])
        datum(k,*a,dx,dy)
        append(g,k)
    for cx,cy in ((-1.856,2.344),(-5.991,1.457)):
        g.box(cx,cy,HIGH-.012,.786,.786,.043,p['顶面'])
        g.box(cx,cy,HIGH-.037,.691,.691,.013,p['浅缝'])
        disk(g,cx,cy,HIGH-.064,.281,.049,p['牙白'],48)
        ball(g,cx,cy,HIGH-.086,.264,.264,.054,p['乳罩'],40,10,.768)
    g.box(-3.11,.128,HIGH-.066,5.666,.312,.153,p['顶面'])
    for j in range(5):
        x=-.91-1.0634*j
        disk(g,x,.184,HIGH-.147,.051,.012,p['拉丝'])
        disk(g,x,.184,HIGH-.154,.038,.005,p['冷光'])
        area(st,f'下层画框洗墙 {j+1}',(x,.201,HIGH-.167),0.,0.,21.,
             (.902,.95,1.),(0.,-.208,-1.),.87)
    st.add('下层围护','下层格栅顶和两盏圆灯',g)
    area(st,'二层长廊',(-7.63,7.415,2.791),1.88,1.576,61.,(.912,.961,1.))
    area(st,'二层吊顶漫反射',(-2.313,2.452,2.947),3.85,3.213,65.)
    area(st,'二层门边返光',(-5.738,1.76,2.867),2.664,2.357,39.)
    area(st,'二层引光',(-.206,2.247,1.579),1.627,3.59,16.,(1.,.921,.848),(-1.,0.,-.16))


def cupboard(st,p):
    g=Shape()
    for a,b in ((0.,.037),(.634,HALL-.634),(HALL-.037,HALL)):
        cuboid(g,0.,a,0.,.311,b,HIGH,p['白灰'])
    for y in (.3355,HALL-.3355):
        for l,u in ((0.,.166),(2.209,HIGH)):
            cuboid(g,0.,y-.2985,l,.311,y+.2985,u,p['白灰'])
        g.box(.148,y,.161,.312,.597,.028,p['石套'])
        for s in (-1,1):
            g.box(.154,y+s*.294,1.187,.312,.011,2.046,p['石套'])
        cuboid(g,.114,y-.292,1.043,.176,y+.292,1.082,p['红木'])
        for s in (-1,1):
            t=y+s*.037
            g.box(.138,t,.602,.014,.014,.888,p['扣灰'])
            disk(g,.138,t,.18,.024,.019,p['托灰'])
            g.box(.138,y+s*.079,.599,.013,.012,.546,p['扣灰'])
        for z in (.327,.872):
            g.box(.138,y,z,.014,.169,.011,p['扣灰'])
        g.box(.77,y,1.227,.034,1.647,3.034,p['天光'])
    g.box(-.009,HALL/2,.071,.024,HALL,.142,p['墨石'])
    g.box(-.016,HALL/2,.156,.091,HALL,.032,p['墨石'])
    st.add('下层围护',BASE,g)
    q=Shape()
    a=.825
    span=HALL-2*a
    for s in (-1,1):
        q.box(-.014,HALL/2+s*(span/2+.018),1.003,.051,.036,1.733,p['铝灰'])
        q.box(-.014,HALL/2,1.008+s*.858,.051,span,.033,p['铝灰'])
    q.box(-.007,HALL/2,1.008,.023,span,1.682,p['槽影'])
    for i in range(6):
        y=a+span*(i+.5)/6
        w=span/6-.004
        q.box(-.022,y,1.008,.023,w,1.674,p['榉门'])
        for s in (-1,1):
            q.box(-.036,y+s*(w-.065)/2,1.008,.013,.065,1.674,p['榉门'])
            q.box(-.036,y,1.008+s*.805,.013,w-.13,.064,p['榉门'])
            q.box(-.036,y+s*(w/2-.068),1.008,.008,.008,1.548,p['榉芯'])
            q.box(-.036,y,1.008+s*.77,.008,w-.127,.008,p['榉芯'])
        q.box(-.036,y,1.008,.008,w-.159,1.515,p['榉门'])
    st.add('下层围护',CAB,q)


def chair(g,p):
    m=p['黄榉']
    for s in (-1,1):
        for t in (-1,1):
            x=.213*t
            y=(.198 if t<0 else .227)*s
            path=[(x,y,.004),(.201*t,y,.181),(.192*t,y,.302)]
            if t<0:
                path.extend([(-.195,y,.482),(-.211,y,.654)])
            craft._moulding(g,path,.033,.036,.006,m,X)
            disk(g,x,y,.004,.016,.008,p['托灰'],10)
    rings=[]
    for j in range(24):
        u=(j/23-.5)*2
        x=-.269+.065*u*u
        y=.188*u
        rings.append([(x+.034+a-.064*b,y,.477-b+.008*u*u)
                      for a,b in craft._round(.042,.307,.017,3)])
    craft._loft(g,rings,p['松石'])
    path=[]
    for s in (-1,1):
        side=[(.192,.227*s,.268),(.19,.229*s,.46),(.187,.235*s,.488),
              (.17,.243*s,.52),(.139,.252*s,.546),(.086,.262*s,.565),
              (.012,.27*s,.581),(-.064,.267*s,.603),(-.145,.249*s,.622),
              (-.199,.218*s,.633)]
        if s<0:
            path.extend(side)
            path.extend([(-.261+.049*u*u,.196*u,.653-.016*u*u)
                         for u in [(k-11)/11 for k in range(23)]])
        else:
            path.extend(side[::-1])
    # Parallel transport keeps the rounded section smooth through both bends.
    rings=[]
    pts=[Vector(pt) for pt in path]
    n=Vector((1.,0.,0.))
    for j,q in enumerate(pts):
        t=(pts[min(len(pts)-1,j+1)]-pts[max(0,j-1)]).normalized()
        n=(n-t*n.dot(t)).normalized()
        v=t.cross(n)
        rings.append([q+n*a+v*b for a,b in craft._round(.034,.036,.011,3)])
    craft._loft(g,rings,m)
    craft._slab(g,0.,0.,.279,.447,.477,.044,.095,m,.003)
    craft._slab(g,.006,0.,.321,.434,.461,.066,.102,p['松石'],.024)
    ball(g,.004,0.,.337,.213,.224,.025,p['松石'],24,8,.656)
    for s in (-1,1):
        for y in (-.199,.199):
            disk(g,s*.182,y,.252,.011,.007,p['旧铜'],10)


def seating(st,p):
    g=Shape()
    wood=p['黄榉']
    rings=[]
    for r,z in ((.316,.551),(.328,.553),(.331,.56),(.331,.573),(.326,.581),
                (.322,.582)):
        rings.append([(r*cos(tau*j/64),r*sin(tau*j/64),z) for j in range(64)])
    craft._loft(g,rings,p['浅木'])
    radial(g,0.,0.,0.,tau-.00013,.293,.312,.431,.453,wood,64)
    for j in range(4):
        a=j*pi/2+.075
        x,y=cos(a),sin(a)
        path=[(.326*x,.326*y,.004),(.304*x,.304*y,.432),(.298*x,.298*y,.552)]
        craft._moulding(g,path,.026,.028,.006,wood,X)
        disk(g,path[0][0],path[0][1],.004,.012,.008,p['托灰'],12)
    add(st,'圆桌与围椅',TABLE,g,(-1.788,2.362,0.))
    for label,(x,y,a) in zip(SEATS,CHAIRS):
        g=Shape()
        chair(g,p)
        add(st,'圆桌与围椅',label,g,(x,y,0.),radians(a))


def transom(g,p,x,y,w,h,split=False):
    g.box(x,y,h,w,.036,.059,p['扣灰'])
    g.box(x,y,2.067,w,.056,.062,p['扣灰'])
    g.box(x,y-.018,(2.076+h)/2,w-.046,.014,h-2.076,p['青绿'])
    for i in range(int(w/.209)):
        u=x-w/2+.133+i*.207
        for j in range(2):
            if (j==1 or i%3) and u+.106<x+w/2:
                g.box(u,y-.008,2.206+j*.282,.199,.008,.194,
                      p[('青绿','嫩绿','深绿','翠绿')[(j*2+i)%4]])
        if i in (0,4,7):
            g.rod((u,y-.006,2.367),(u,y+.001,2.367),.075,p['青绿'],16)
    if split:
        g.box(x,y-.007,(2.066+h)/2,.048,.069,h-2.066,p['扣灰'])
    g.box(x,y+.008,(2.074+h)/2,w-.051,.009,h-2.079,p['玻璃'])


def portal(g,p,w=1.508,split=False,openings=(166.,173.),closer=True):
    """Jamb at y=0. Directions allow the leaves to rest by the walls."""
    width=(w-.098)/2
    transom(g,p,0.,-.111,w,2.683,split)
    for j,s in enumerate((-1,1)):
        x=s*(w/2-.047)
        g.box(s*(w/2-.023),-.106,1.358,.046,.118,2.717,p['扣灰'])
        g.box(s*(w/2-.052),-.106,1.026,.021,.049,2.052,p['铝灰'])
        hinge=(x,-.19,0.)
        a=Shape()
        stile=.313*width if split else .159
        pane=width-2*stile
        for u in (stile/2,width-stile/2):
            a.box(u,0.,1.02,stile,.046,2.023,p['门灰'])
        for lo,hi in ((.009,.995),(1.793,2.031)):
            a.box(width/2,0.,(lo+hi)/2,pane,.046,hi-lo,p['门灰'])
        a.box(width/2,0.,1.394,pane-.001,.014,.797,p['翠绿'])
        for v in (stile-.001,width-stile+.001):
            a.box(v,0.,1.393,.021,.061,.81,p['铝灰'])
        for z in (.994,1.798):
            a.box(width/2,0.,z,pane+.012,.059,.021,p['铝灰'])
        for sign in (-1,1):
            a.box(width*.55,sign*.024,1.915,.185,.004,.096,p['赤棕'])
            a.box(width*.55,sign*.0265,1.915,.165,.002,.077,p['白卡'])
            u=width-.073
            for z in (.884,1.036):
                a.rod((u,.023*sign,z),(u,.036*sign,z),.034,p['铬'],16)
            a.rod((u,.031*sign,.884),(u,.086*sign,.884),.016,p['拉丝'],14)
            a.rod((u,.086*sign,.884),(u-.106,.086*sign,.879),.012,p['拉丝'],12)
        angle=-radians(openings[j]) if s<0 else -pi+radians(openings[j])
        transform(a,place(*hinge,angle))
        append(g,a)
        for z in (.238,1.018,1.824):
            g.rod((x,-.172,z-.078),(x,-.172,z+.078),.014,p['铝灰'])
        if closer:
            g.box(x,-.153,2.045,.167,.057,.039,p['门灰'])
            p1=(x,-.195,2.059)
            p2=(x+.233*cos(angle),-.19+.233*sin(angle),2.047)
            p3=(p2[0],p2[1]-.141,2.051)
            beam(g,p1,p3,.011,.013,p['拉丝'])
            beam(g,p2,p3,.013,.012,p['拉丝'])


def safety(st,p,z=0.,upper=False):
    length=(END[0]+END[1]-COR)/R2
    bins=Shape()
    for j,key in enumerate(('洁蓝','分类红','分类绿','分类灰')):
        x=length-.197-.31*j
        craft._slab(bins,x,.168,.231,.293,.282,.438,.057,p[key],.006)
        craft._slab(bins,x,.17,.458,.298,.285,.031,.063,p['拉丝'],.005)
        craft._slab(bins,x,.174,.027,.285,.271,.051,.059,p['缎墨'],.004)
        bins.box(x,.311,.084,.132,.049,.082,p['深灰'])
        craft._slab(bins,x,.335,.036,.118,.076,.017,.01,p['托灰'],.003)
        bins.box(x,.021,.812,.142,.013,.221,p[key])
        for h in (.784,.862):
            bins.box(x,.028,h,.113,.002,.004,p['浅缝'])
    level='三层' if upper else '二层'
    group=level+'设备和消防'
    add(st,group,level+'四只分类箱',bins,(*END,z),-pi*.75)
    g=Shape()
    for x in (length-2.437,length-2.810):
        g.box(x,.155,.306,.361,.276,.541,p['朱红'])
        g.box(x,.149,.59,.366,.279,.028,p['朱红'])
        g.box(x,.302,.293,.315,.026,.421,p['赤棕'])
        g.box(x,.317,.294,.304,.014,.405,p['朱红'])
        for s in (-1,1):
            g.box(x+.14*s,.157,.025,.034,.208,.048,p['赤棕'])
    x=length-3.336
    g.box(x,.159,.396,.673,.277,.764,p['朱红'])
    g.box(x,.3,.396,.618,.015,.671,p['赤棕'])
    for i in (-1,1):
        g.box(x+i*.282,.328,.396,.041,.056,.642,p['朱红'])
        g.box(x,.328,.396+i*.308,.524,.056,.038,p['朱红'])
        disk(g,x+.125*i,.32,.306,.065,.404,p['赤棕'],12)
    g.box(x,.389,.396,.532,.012,.567,p['暗玻'])
    g.box(x+.27,.365,.421,.017,.033,.105,p['拉丝'])
    g.box(x,.035,1.419,.692,.074,.855,p['釉白'])
    g.box(x,.075,1.422,.615,.015,.756,p['深灰'])
    for r in (.234,.196,.158,.12):
        q=Shape()
        radial(q,0.,0.,.0,tau-.001,r-.031,r,-.009,.009,p['白卡'],32)
        transform(q,place(x,.102,1.437)@Matrix.Rotation(pi/2,4,'X'))
        append(g,q)
    g.box(x,.121,1.422,.604,.016,.751,p['暗玻'])
    g.box(x,.021,1.914,.304,.034,.106,p['深绿'])
    for j in range(25):
        g.box(length-3.803+j*.071,.419,.0037,.071,.052,.002,
              p['警黄' if j%2 else '缎墨'])
    add(st,group,level+'消防柜和地面标识',g,(*END,z),-pi*.75)


# Each tuple stores focal length at 1536 px and optical roll. All named
# sources refer to the local field index. No frame data is embedded.
VIEWS=(
    ('转角望圆桌',1,(-5.1036,4.7857,1.5239),(-2.6101,2.2585,1.2606),-.01092,1291.11,'V17',17.55),
    ('从走廊入厅',11,(-8.0411,7.7703,1.5854),(-5.54,5.245,1.3835),-.00889,1266.44,'V17',12.7167),
    ('六扇木柜',21,(-3.9477,3.2351,1.518),(-.4136,2.893,1.2594),-.0067,1291.11,'V17',26.8833),
    ('左侧高窗',31,(-4.0515,2.708,1.5649),(-1.1978,4.8107,1.2348),-.02389,1291.11,'V17',28.3833),
    ('双排相框与门楣',41,(-3.2391,2.653,1.6406),(-5.8227,.3204,2.3877),-.01416,1291.11,'V17',41.95),
    ('五把围椅',51,(-5.046,2.0376,1.3638),(-1.6247,2.3333,.4253),-.02187,1291.11,'V17',80.4167),
    ('二层斜墙',61,(-4.2213,.9169,1.4572),(-7.6296,1.4486,.5768),.00179,1308.34,'V17',99.4167),
    ('二层电梯厅',71,(-6.4565,.664,1.588),(-6.5767,-2.7947,.7533),-.00482,1308.34,'V17',107.0833),
    ('电梯门楣和扶手',81,(-6.4707,.6746,1.7655),(-6.5864,-2.8828,1.836),.00791,1308.34,'V17',107.9167),
    ('近看电梯',91,(-6.4657,-1.0044,1.5433),(-6.6289,-4.5281,1.0629),.00121,1308.34,'V17',112.4167))


def apply(full):
    st=Study(NAME,KEY,I,False,NOTE)
    p=palette()
    shell(st,p)
    cupboard(st,p)
    seating(st,p)
    safety(st,p)
    h=sys.modules[__name__]
    flights.install(st,p,h)
    library.install(st,p,h)
    for label,t,eye,target,roll,focal,src,seconds in VIEWS+flights.VIEWS+library.VIEWS:
        ob=st.view(label,t,eye,target,focal*36./1536)
        ob.matrix_world=ob.matrix_world@Matrix.Rotation(roll,4,'Z')
        ob['HZ2_画幅']='16:9'
        ob['HZ2_参考编号']=src
        ob['HZ2_参考秒']=seconds
    st.s.render.resolution_x,st.s.render.resolution_y=1920,1080
    result=st.record()
    result['checks']=verify(full)
    return result


def probe(sc,*keys):
    return tree([sc.objects[KEY+k] for k in keys],I)


def hit(obj,start,direction,length,name):
    q=obj.ray_cast(start,direction,length)[0]
    require(q is not None,name+' '+str(start))
    return q


def route(bvh,paths,r=.229):
    """Sweep a body along straight segments with floor heights interpolated."""
    n=0
    for a,b in zip(paths,paths[1:]):
        t=Vector(b)-Vector(a)
        span=t.length
        steps=max(1,int(span/.111))
        for j in range(steps+1):
            q=Vector(a)+t*(j/steps)
            support=hit(bvh,q+U*.163,-U,.343,'Floor support')
            require(-.153<support.z-q.z<.153,'Gap at '+str(q))
            free=bvh.ray_cast(q+.181*U,U,1.627)[0]
            require(free is None,'Headspace '+str(q))
            for high in (.244,.592,.977,1.429,1.725):
                c=q+high*U
                for dx,dy in ((0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1)):
                    require(bvh.ray_cast(c,Vector((dx,dy,0.)).normalized(),r)[0] is None,
                            'Clearance '+str(c))
            n+=1
    return n


def pixels(sc,targets):
    res=[]
    for frame,w,xyz,uv,limit in targets:
        ob=next(m.camera for m in sc.timeline_markers if m.frame==frame)
        x,y,z=ob.matrix_world.inverted()@Vector(xyz)
        require(z<0.,'Facing '+str(frame))
        f=w*ob.data.lens/ob.data.sensor_width
        e=sqrt((w*.5-f*x/z-uv[0])**2+(w*9/32+f*y/z-uv[1])**2)
        require(e<limit,f'Image {frame} {uv} {e:.2f}px')
        res.append(e)
    return dict(count=len(res),maximum=round(max(res),3),
                rms=round(sqrt(sum(a*a for a in res)/len(res)),3))


def check_room(sc,bvh):
    table=probe(sc,TABLE)
    roof=probe(sc,'下层格栅顶和两盏圆灯')
    require(abs(hit(table,(-1.788,2.362,.81),-U,.31,'Table').z-.582)<.001,'Table height')
    require(hit(roof,(-1.856,2.344,2.677),U,.571,'Shade').z>2.976,'Main light')
    for i,key in enumerate(SEATS):
        q=probe(sc,key)
        for other in ([table]+[probe(sc,name) for name in SEATS[:i]]):
            require(not other.overlap(q),'Chair overlap '+key)
        x,y,_=CHAIRS[i]
        height=hit(q,(x,y,.637),-U,.37,key).z
        require(.341<height<.389,key+' seat')
        require(bvh.ray_cast((x,y,height+.014),U,.88)[0] is None,key+' occupied')
    cabinet=probe(sc,CAB)
    pictures=probe(sc,GALLERY)
    anchors=[]
    for j in range(6):
        y=.825+(HALL-1.65)*(j+.5)/6
        require(abs(hit(cabinet,(-.2,y,1.04),X,.199,'Cabinet').x+.04)<.002,'Infill')
    for j in range(9):
        x=-.91-j*.5317
        z=hit(pictures,(x,.036,2.408),-U,.44,'Picture '+str(j)).z
        require(abs(z-(2.104 if j%2 else 2.309))<.001,'Frame row')
        if j<3:
            for s in (-1,1):
                u=hit(pictures,(x+s*.492,.039,z-.012),-X*s,.293,'Picture edge')
                left=((525,116),(580,138),(642,101))
                right=((575,110),(637,133),(706,94))
                anchors.append((1,1010,u,(left if s==1 else right)[j],10.))
    for j,y in enumerate((.827,HALL-.827)):
        q=hit(cabinet,(-.035,y,2.04),-U,.256,'Door top')
        anchors.append((21,1010,q,((920,150),(285,150))[j],12.))
    for j,s in enumerate((1.,-1.)):
        q=hit(table,(-1.788,2.362+s*.5,.574),-Y*s,.259,'Table edge')
        anchors.append((51,1010,q,((410,261),(577,261))[j],12.))
    walked=route(bvh,[(-9.91,9.762,0.),(-4.619,4.372,0.),(-3.55,3.437,0.),
                      (-3.609,1.206,0.),(-5.581,1.116,0.),(-6.477,.414,0.),(-6.477,-.47,0.)])
    return dict(chairs=len(SEATS),cabinet_doors=6,pictures=9,positions=walked,reference=pixels(sc,anchors))


def verify(full):
    orig=bpy.context.scene
    try:
        sc=activate('56')
        check_views(sc,KEY,[v[1] for v in VIEWS+flights.VIEWS+library.VIEWS])
        require(sc.render.resolution_x*9==sc.render.resolution_y*16,'Aspect 16:9')
        if full:
            require(not any(o.name.startswith(KEY) for o in scene('31').objects),'Unlocated hub')
        bvh=tree(sc.objects,I)
        h=sys.modules[__name__]
        return dict(landing=check_room(sc,bvh),stairs=flights.verify(sc,bvh,h),
                    reading=library.verify(sc,bvh,h),lights=sum(o.type=='LIGHT' for o in sc.objects))
    finally:
        bpy.context.window.scene=orig
