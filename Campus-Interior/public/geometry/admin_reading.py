# SPDX-License-Identifier: GPL-3.0-or-later
"""Upper lobby, exhibition corridor and the reading alcove.

V20 crosses two glazed doors. Five bays carry 4 large panels each.
The small panels occupy 4 + 4 + 2 positions. Two similar pillar
transitions in the handheld footage were counted separately. The
additional high window beyond the alcove is visible looking back.
"""
from math import pi, tau, sin, cos, radians, sqrt
from random import Random
from mathutils import Vector, Matrix
from kit import Shape
from survey_parts import colour, grain, section, transform, beam, place, ball, cuboid, require
import garden_furnishings as craft
from admin_flight import LEVEL

NORTH=2.034
SOUTH=-4.112
WEST=.59
EAST=6.167
ROW=-.581
BAY=5.743
PITCH=1.259
WIDTH=.976
TOP=2.269
NOOK=WEST+5.5*BAY
END=WEST+7.*BAY
WIN=-5.995
HIGH=3.25
CEILING='三层门厅和展廊吊顶'
BOARDS='五跨展板和横向小展板'
TRIM='三层展示墙和侧门'
CASE='阅读角两侧书柜'
GLASS='阅读角通窗和横档'
DESK='双层椭圆玻璃几'
CHAIR=('橙色双人沙发','阅读角单椅一','阅读角单椅二')
PUFS=((.423,.606,0.,1.535),(2.076,1.679,pi/2,.731),(1.891,.745,.711,.734))


def palette(p,h):
    for key,rgb,rough in (
        ('暖皮',(.625,.148,.063),.335),('橘皮',(.778,.238,.033),.362),
        ('橙线',(.496,.119,.031),.371),('窗帘',(.261,.194,.181),.743),
        ('帘带',(.256,.154,.111),.786),('软帘',(.442,.283,.217),.712),
        ('桦木',(.346,.174,.095),.429),('书页',(.776,.698,.552),.679),
        ('布蓝',(.061,.135,.242),.662),('黛蓝',(.034,.063,.084),.627),
        ('红布',(.506,.065,.052),.641),('橄榄',(.073,.16,.091),.532),
        ('土黄',(.651,.403,.122),.609),('赭石',(.326,.162,.077),.537),
        ('亚麻',(.693,.485,.284),.446),('浅铜',(.385,.206,.125),.439),
        ('影青',(.176,.245,.276),.568),('浅青',(.212,.431,.406),.511),
        ('铅灰',(.426,.448,.437),.622),('海青',(.141,.453,.524),.477),
        ('红陶',(.364,.169,.108),.751),('奶黄',(.773,.567,.313),.541),
        ('花土',(.073,.044,.019),.83),('叶脉',(.122,.221,.067),.46),
        ('细枝',(.104,.169,.049),.66),('陶蓝',(.027,.053,.211),.264)):
        p[key]=colour(h.KEY+key,rgb,rough)
    for key in ('暖皮','橘皮'):
        grain(p[key],328.,.00013,.051)
        craft._finish(p[key],.199,.332)
    grain(p['桦木'],15.,.00015,.154,(.521,6.4,1.392))
    grain(p['窗帘'],176.,.00017,.131,(1.,1.,.331))
    p['厚玻边']=colour(h.KEY+'厚玻边',(.117,.287,.223),.178,.057,.771)
    p['高窗漫射']=colour(h.KEY+'高窗漫射',(.846,.912,1.),.486,.0,1.,1.427)
    craft._greenery(h.KEY,p)


def lobby(st,p,h):
    z=LEVEL
    g=Shape()
    L=6.842
    width=(.992+1.445)/h.R2
    a=(.992-NORTH,NORTH)
    xend=(a[0]-a[1]-h.FAR)/h.R2
    def u(s,n):
        return (h.END[0]+(n+s)/h.R2,h.END[1]+(n-s)/h.R2)
    perim=[(h.COR,0.),(WEST,0.),(WEST,NORTH),a,u(-L,width),u(-L,0.),h.END,h.BEGIN]
    h.terrazzo(g,p,perim,z,.818,-2.775,1.973)
    for i,(v,w) in enumerate(zip(perim,perim[1:]+perim[:1])):
        if i!=1:
            h.edge(g,p,v,w,z)
    st.add('上层门厅','三层门厅水磨石',g)
    h.safety(st,p,z,True)
    g=Shape()
    for v,w in (((h.COR,0.),(h.FIRE[0],0.)),((h.FIRE[1],0.),(WEST,0.)),
                (h.BEGIN,(h.COR,0.)),(h.END,h.BEGIN),((WEST,NORTH),a)):
        h.lined(g,p,v,w,0.,HIGH)
    cuboid(g,h.FIRE[0],-.192,2.73,h.FIRE[1],0.,HIGH,p['白灰'])
    cuboid(g,.277,0.,2.726,WEST,NORTH,HIGH,p['白灰'])
    q=Shape()
    h.exit_sign(q,p,0.,0.,2.632,True)
    h.append(g,transform(q,place(-6.936,.18,0.)))
    h.add(st,'上层门厅','三层前厅墙身',g,(0.,0.,z))
    q=Shape()
    h.portal(q,p,NORTH,split=True,openings=(91.,92.))
    h.add(st,'上层门厅','对开展厅门与两格亮窗',q,(WEST,NORTH/2,z),-pi/2)
    q=Shape()
    h.lined(q,p,(-L,0.),(0.,0.),0.,2.924)
    h.lined(q,p,(xend,width),(-.728,width),0.,2.924)
    h.lined(q,p,(-1.768,width),(-L,width),0.,2.924)
    q.box(-1.248,width+.068,2.56,1.04,.132,.727,p['白灰'])
    h.clad_door(q,p,-1.248,width,1.04,reverse=True)
    r=Shape()
    h.board(r,p,0.,0.,1.961,1.177,.849,3)
    h.append(q,transform(r,place(1.236,width-.024,0.,pi)))
    for t in (-2.717,-4.844):
        r=Shape()
        h.frame(r,p,0.,.0,1.887,.527,.551)
        h.append(q,transform(r,place(t,width-.014,0.,pi)))
        h.frame(q,p,t-.514,.017,1.865,.459,.505)
    q.box(-L/2,width/2,2.96,L,width,.078,p['顶面'])
    for i in range(3):
        q.box(-.609-2.117*i,width/2,2.908,.594,.584,.026,p['冷光'])
    r=Shape()
    h.exit_sign(r,p,0.,0.,2.601,True)
    h.append(q,transform(r,place(-.055,width/2,0.,-pi/2)))
    h.add(st,'上层门厅','三层斜向来廊',q,(*h.END,z),-pi/4)
    g=Shape()
    section(g,perim[:4]+[u(0.,width)]+perim[6:],HIGH,HIGH+.153,p['顶面'])
    for start,finish in zip(perim,perim[1:]+perim[:1]):
        if start in perim[4:6] or start==perim[3]:
            continue
        h.edge(g,p,start,finish,HIGH-.057,.227,'牙白')
    g.box(-3.158,.932,HIGH-.035,1.454,.528,.072,p['冷光'])
    h.add(st,'上层门厅','上层分配厅吊顶',g,(0.,0.,z))
    h.area(st,'三层斜廊光',(-6.777,6.521,z+2.798),1.687,1.746,69.,(.934,.966,1.))
    h.area(st,'上层转角光',(-5.733,1.994,z+2.965),3.107,1.96,65.)
    h.area(st,'上层门边光',(-1.893,1.054,z+2.981),3.123,1.627,55.)


def panel(p,x,y,z,w,ht,small=False):
    q=Shape()
    craft._slab(q,0.,0.,0.,w,ht,.027,.024 if not small else .014,
                p['浅铜' if small else '亚麻'],.003)
    for i,key in enumerate(('影青','灰卡')):
        q.box((.383-i*.239)*w,0.,.0146,.223*w,.807*ht,.0022,p[key])
    # Neutral fields mark photographs and captions. No figures, words
    # or award recipients are reproduced in this public mesh.
    for i in range(2):
        q.box(-.24*w,(.102-i*.236)*ht,.0146,(.161+.1*i)*w,.012*ht,.0013,p['浅铜' if not small else '枣红'])
    q.box(0.,0.,-.021,w*.705,ht*.81,.021,p['铝灰'])
    transform(q,place(x,y,z)@Matrix.Rotation(-pi/2,4,'X'))
    return q


def high_window(g,p,h,a,b):
    z0,z1=2.404,3.034
    mid=(a+b)/2
    w=b-a
    for x in (a+.018,b-.018,mid):
        g.box(x,SOUTH-.061,(z0+z1)/2,.036,.07,z1-z0,p['釉白'])
    for z in (z0+.016,z1-.018):
        g.box(mid,SOUTH-.062,z,w,.073,.034,p['釉白'])
    g.box(mid,SOUTH-.087,(z0+z1)/2,w-.056,.013,z1-z0-.039,p['玻璃'])
    if a>NOOK:
        g.box(mid,SOUTH-.501,(z0+z1)/2,w+.935,.048,z1-z0+.537,p['红陶'])
        for n in range(11):
            g.box(mid,SOUTH-.475,z0-.144+n*.091,w+.924,.011,.003,p['灰卡'])
    else:
        g.box(mid,SOUTH-.203,(z0+z1)/2,w+.277,.052,z1-z0+.287,p['高窗漫射'])
    g.box(mid,SOUTH-.045,z0-.013,w+.064,.204,.031,p['牙白'])
    for sign in (-1,1):
        g.box(mid+.044*sign,SOUTH-.012,2.684,.013,.035,.062,p['拉丝'])


def exhibits(st,p,h):
    g=Shape()
    windows=Shape()
    for i in (*range(5),6):
        x0=WEST+BAY*i
        x1=x0+BAY
        h.lined(g,p,(x0,SOUTH),(x1,SOUTH),0.,2.404)
        cuboid(g,x0,SOUTH-.129,3.034,x1,SOUTH,HIGH,p['白灰'])
        for j in range(2):
            mid=x0+BAY*(j+.5)/2
            width=2.182 if i!=6 else 1.987
            a,b=mid-width/2,mid+width/2
            for l,r in ((x0+BAY*j/2,a),(b,x0+BAY*(j+1)/2)):
                cuboid(g,l,SOUTH-.126,2.404,r,SOUTH,3.034,p['白灰'])
            high_window(windows,p,h,a,b)
    for x in [WEST+j*BAY for j in range(1,7)]:
        for y,sign in ((SOUTH,1.),(ROW,-1.)):
            if sign<0 and x<EAST+.322:
                continue
            width=.45
            front=y+.191*sign
            cuboid(g,x-width*.5,min(y,front),0.,x+width*.5,max(y,front),HIGH,p['白灰'])
            for z,d,m in ((.071,.142,'墨石'),(h.TILE,.021,'墨石')):
                g.box(x,front+.008*sign,z,width+.015,.022,d,p[m])
                for side in (-1,1):
                    g.box(x+side*(width*.5+.006),y+.093*sign,z,.012,.208,d,p[m])
            g.box(x,front+.006*sign,.75,width,.012,1.207,p['釉白'])
            for k in (1,2,3):
                g.box(x,front+.0126*sign,.143+.303*k,width,.0013,.0013,p['浅缝'])
    h.add(st,'展廊围护','五跨高窗墙和成对短柱',g,(0.,0.,LEVEL))
    h.add(st,'展廊围护','十二樘高窗',windows,(0.,0.,LEVEL))
    g=Shape()
    for j in range(20):
        x=WEST+BAY*(j//4+.5)+PITCH*(j%4-1.5)
        h.append(g,panel(p,x,SOUTH+.041,TOP-.196,WIDTH,.392))
        if j<10:
            h.append(g,panel(p,x,SOUTH+.041,1.676,WIDTH*.5,.197,True))
    h.append(g,panel(p,36.298,SOUTH+.041,1.999,.939,.328))
    h.add(st,'展廊陈设',BOARDS,g,(0.,0.,LEVEL))


def hall(st,p,h):
    poly=[(WEST,SOUTH),(NOOK-BAY/2,SOUTH),(NOOK-BAY/2,WIN),
          (NOOK+BAY/2,WIN),(NOOK+BAY/2,SOUTH),(END,SOUTH),(END,ROW),
          (EAST,ROW),(EAST,NORTH),(WEST,NORTH)]
    g=Shape()
    h.terrazzo(g,p,poly,0.,.819,.998,-.476)
    for i,(a,b) in enumerate(zip(poly,poly[1:]+poly[:1])):
        if i not in (5,9):
            h.edge(g,p,a,b)
    h.edge(g,p,(WEST,0.),(WEST,SOUTH))
    h.add(st,'展廊围护','展廊转角和阅读角地面',g,(0.,0.,LEVEL))
    g=Shape()
    h.lined(g,p,(WEST,.0),(WEST,SOUTH),0.,HIGH,wainscot=False)
    g.box(WEST+.012,SOUTH/2,.071,.024,-SOUTH,.142,p['墨石'])
    # Short return, projecting pilaster and the narrow door near the corner.
    h.lined(g,p,(EAST,ROW),(EAST,.007),0.,HIGH)
    h.lined(g,p,(EAST+.085,.007),(EAST+.085,NORTH),0.,HIGH)
    h.lined(g,p,(EAST+.083,NORTH),(6.073,NORTH),0.,HIGH)
    h.lined(g,p,(5.204,NORTH),(WEST,NORTH),0.,HIGH)
    g.box(EAST+.054,.002,HIGH*.5,.105,.029,HIGH,p['白灰'])
    cuboid(g,5.204,NORTH,2.687,6.073,NORTH+.13,HIGH,p['白灰'])
    h.clad_door(g,p,5.6385,NORTH,.869,2.136,reverse=True)
    g.box(5.6385,NORTH+.061,2.412,.869,.157,.551,p['门芯'])
    for x in (5.467,5.81):
        g.box(x,NORTH-.027,2.42,.271,.024,.186,p['柚木'])
    for z in (2.199,2.66):
        g.box(5.639,NORTH-.023,z,.879,.037,.051,p['柚木'])
    g.box(EAST-.018,.064,1.464,.029,.102,.089,p['牙白'])
    # The blank wall has repeated hanging brackets. Personal items omitted.
    doors=((6.603,7.594),(END-1.898,END-.914))
    a=EAST
    for left,right in doors:
        h.lined(g,p,(left,ROW),(a,ROW),0.,HIGH)
        g.box((left+right)/2,ROW+.067,2.725,right-left,.132,1.05,p['白灰'])
        q=Shape()
        h.clad_door(q,p,(left+right)/2,ROW,right-left,reverse=True)
        for i,index in enumerate(q.indices):
            if q.mats[index] in (p['门芯'],p['柚木']):
                if p['奶黄'] not in q.mats:
                    q.mats.append(p['奶黄'])
                q.indices[i]=q.mats.index(p['奶黄'])
        h.append(g,q)
        a=right
    h.lined(g,p,(END,ROW),(a,ROW),0.,HIGH)
    for i in range(14):
        x=7.848+2.034*i
        g.box(x,ROW-.021,2.632,.042,.042,.429,p['白灰'])
        beam(g,(x,ROW-.035,2.484),(x,ROW-.341,2.808),.029,.024,p['铝灰'])
        g.box(x,ROW-.226,2.807,.033,.462,.031,p['釉白'])
    for i in range(5):
        x=7.828+i*BAY
        g.rod((x,ROW-.423,2.83),(x+BAY,ROW-.423,2.83),.014,p['拉丝'])
    for x in (WEST+BAY*3+.362,33.211):
        g.box(x,ROW-.014,2.076,.151,.026,.317,p['深绿'])
        g.box(x,ROW-.023,1.611,.39,.027,.351,p['深绿'])
        g.box(x,ROW-.041,1.625,.326,.011,.048,p['白卡'])
    u=NOOK-BAY/2-.387
    g.rod((u,SOUTH+.087,.0),(u,SOUTH+.087,HIGH),.045,p['牙白'],14)
    for z in (.271,1.495,2.503):
        h.disk(g,u,SOUTH+.087,z,.058,.054,p['釉白'],14)
    h.add(st,'展廊围护',TRIM,g,(0.,0.,LEVEL))
    # The heading, rule, paragraph and five colour accents are indicated
    # as layout only, without reproducing lettering, logos or photographs.
    g=Shape()
    g.box(WEST+.011,-2.836,2.747,.022,1.224,.134,p['浅铜'])
    g.box(WEST+.008,-2.781,2.56,.016,1.844,.009,p['浅金'])
    for i in range(13):
        length=1.711-.099*(i%4)-(.435 if i in (0,5,12) else 0.)
        g.box(WEST+.008,-3.691+length/2,2.439-i*.059,.016,length,.012,p['铅灰'])
    for i,color in enumerate(('布蓝','土黄','缎墨','青绿','红布')):
        g.box(WEST+.012,-1.601+.298*i,2.218-.154*(i%2),.024,.171,.153,p[color])
    h.add(st,'展廊陈设','入口序言留白',g,(0.,0.,LEVEL))
    g=Shape()
    section(g,poly,HIGH,HIGH+.142,p['顶面'])
    for j in range(8):
        x=WEST+j*BAY
        g.box(x,(SOUTH+ROW)/2,HIGH-.101,.319,ROW-SOUTH,.202,p['顶面'])
        if j<7:
            xc=x+BAY/2
            g.box(xc,(SOUTH+ROW)/2,HIGH-.09,.138,ROW-SOUTH,.18,p['顶面'])
            for dz in (.0,BAY/2):
                u=x+BAY/4+dz
                h.disk(g,u,-2.143,HIGH-.036,.105,.072,p['牙白'],16)
                ball(g,u,-2.143,HIGH-.085,.096,.096,.078,p['乳罩'],16,6)
        if j<5:
            for k in range(2):
                u=x+(k+.5)*BAY/2
                g.box(u,SOUTH+.504,3.014,BAY/2,.052,.073,p['顶面'])
                for t in (-.238,.237):
                    g.box(u+t,SOUTH+.497,2.952,.049,.042,.098,p['铝灰'])
                    g.rod((u+t,SOUTH+.493,2.937),(u+t,SOUTH+.411,2.832),.041,p['牙白'],14)
                    g.rod((u+t,SOUTH+.411,2.832),(u+t,SOUTH+.402,2.821),.039,p['冷光'],14)
    h.add(st,'展廊围护',CEILING,g,(0.,0.,LEVEL))
    for i in range(7):
        x=WEST+(i+.5)*BAY
        h.area(st,'展廊采光 '+str(i+1),(x,-2.521,LEVEL+2.846),
               4.716,2.367,92. if i!=5 else 71.,(.949,.966,1.))
    h.area(st,'入口顶光',(3.21,.778,LEVEL+2.95),4.217,1.688,87.)


def threshold(st,p,h):
    # The opposite blue board, red cabinet and timber ceiling are visible
    # through the opening from the reading zone. Keep the side passages open.
    g=Shape()
    wall=END+3.217
    lo,hi=SOUTH-1.307,ROW+1.908
    h.terrazzo(g,p,[(END,lo),(wall,lo),(wall,hi),(END,hi)],0.,.82,END+.437,ROW-.122)
    h.lined(g,p,(wall,lo),(wall,hi),0.,2.913)
    h.lined(g,p,(END,SOUTH),(END,lo),0.,2.913)
    h.lined(g,p,(END,hi),(END,ROW),0.,2.913)
    h.edge(g,p,(wall,lo),(wall,hi))
    g.box(END,(ROW+SOUTH)/2,3.051,.244,ROW-SOUTH,.398,p['白灰'])
    g.box((END+wall)/2,(lo+hi)/2,2.951,wall-END,hi-lo,.124,p['落影'])
    for i in range(85):
        g.box((END+wall)/2,lo+.04+.079*i,2.852,wall-END,.038,.082,p['桦木'])
    for y in (-3.18,-.903):
        g.box((END+wall)/2,y,2.805,1.246,.073,.026,p['乳罩'])
    g.box(wall-.019,-1.289,1.899,.039,3.568,1.131,p['墨蓝'])
    for i in range(8):
        for j in range(2):
            t=('布蓝','影青','海青','铅灰','黛蓝','青绿')[(i+j*3)%6]
            g.box(wall-.042,-2.792+i*.424,1.659+j*.472,.011,.367,.392,p[t])
    g.box(wall-.013,-3.722,.791,.051,.818,1.58,p['红陶'])
    for i in range(18):
        g.box(wall-.046,-3.722,.037+.085*i,.021,.823,.012,p['浅铜'])
    g.box(wall-.044,-3.722,1.402,.091,.717,.902,p['牙白'])
    g.box(wall-.095,-3.722,1.402,.019,.625,.801,p['暗玻'])
    g.box(wall-.084,-3.722,1.382,.005,.571,.711,p['赤棕'])
    g.box(wall-.06,-3.722,1.974,.057,.266,.102,p['深绿'])
    x=END-.047
    g.rod((x,SOUTH+.136,.0),(x,SOUTH+.136,3.307),.063,p['牙白'],16)
    for z in (.133,1.604,2.963):
        h.disk(g,x,SOUTH+.136,z,.073,.059,p['釉白'])
    h.add(st,'展廊围护','横廊开口和对面展板',g,(0.,0.,LEVEL),
          note='V20 转入横廊并回望展廊。收至近侧格栅顶及对面蓝板，进深及两侧截断处为估计。')
    h.area(st,'横廊返光',((wall+END)/2,-1.839,LEVEL+2.693),1.915,3.029,58.)


def pothos(g,p,h,stem,a,scale,slope,twist,m,vein):
    # Curved lamina with a notched heart base, central fold and pointed tip.
    u=Vector((cos(a),sin(a),0.))
    across=Vector((-sin(a),cos(a),0.))
    rows=[]
    for j in range(9):
        t=j/8
        half=scale*(.049+.347*sin(pi*t)**.694*(1.2-.53*t))
        mid=stem+scale*(u*(t*.69-.15*t*t)+h.U*(.241*sin(pi*t)-slope*t))
        row=[]
        for v in (-1.,-.54,0.,.54,1.):
            b=t*twist
            edge=half*v*(across*cos(b)+h.U*sin(b))
            sag=h.U*half*(abs(v)*.244+.116*v*v)
            notch=u*scale*max(0.,1.-3.6*t)*.133*v*v
            row.append(mid+edge-sag-notch)
        rows.append(row)
    craft._skin(g,rows,m,p['背绿'],.00061)
    if vein:
        for i in range(7):
            g.rod(rows[i][2],rows[i+1][2],.00136,p['叶脉'],5,.00097)
            if i in (1,3,5):
                for k in (1,3):
                    g.rod(rows[i][2],rows[i+1][k],.00084,p['叶脉'],5,.00037)


def planting(st,p,h):
    g=Shape()
    rng=Random(202701)
    for j,(y,r,height,m) in enumerate(((-3.821,.143,1.199,'釉白'),(-3.441,.094,.331,'牙白'),
                                       (-3.122,.118,.319,'深灰'),(-2.911,.073,.194,'牙白'),
                                       (-2.658,.139,1.308,'釉白'))):
        x=WEST+.263+(.079 if j==2 else 0.)
        root=craft._pot(g,p,x,y,0.,r,r*1.523,p[m])
        if j in (0,4):
            for z0 in (.058,.176):
                g.rod((x,y,z0),(x,y,z0+.009),r*(.799 if z0<.1 else 1.015),p['陶蓝'],24)
            tip=root+Vector((.012,.044 if not j else -.03,height))
            g.rod(root,tip,.019,p['细枝'],10,.009)
            for n in range(62):
                a=2.399*n+rng.uniform(-.526,.546)
                t=(n+rng.uniform(.002,.999))/62
                v=root+(tip-root)*t
                reach=rng.uniform(.051,.116)
                stem=v+Vector((reach*cos(a),reach*sin(a),rng.uniform(-.014,.091)))
                g.rod(v,stem,.0037,p['细枝'],6,.0024)
                ink=rng.choice(('深叶','阴叶','深叶','透叶','透叶','新叶'))
                length=rng.uniform(.139,.231)*(.791+.213*sin(t*pi))
                pothos(g,p,h,stem,a+rng.uniform(-.33,.33),length,.846-.751*t+rng.uniform(-.192,.296),
                       rng.uniform(-.64,.67),p[ink],n%5==1)
            if j==0:
                prev=root
                for n in range(12):
                    c=root+Vector((.071*(n+1),-.047*sin(n*.84),-.159*min(1.,n/4)))
                    g.rod(prev,c,.003,p['细枝'],6)
                    pothos(g,p,h,c,.894*(-1)**n,.075,.182,.26,p['深叶'],False)
                    prev=c
        else:
            craft._tuft(g,p,rng,root,1.639*r,height,14)
    h.add(st,'展廊陈设','序言墙前两高三低盆栽',g,(0.,0.,LEVEL))


REFLECTION='窗外借景 · 可关闭'
OUTDOOR=('借景远楼','借景红墙和步道','借景行道树','借景近树枝叶')
OUTNOTE=('V20、V21 阅读角窗内所见的立面色块、树冠与铺地。为保持视差沿视线压缩纵深，'
         '仅供此局部的透窗和反射效果。无整校定位含义。')


def outside(st,p,h):
    # V20 looks across a blue-glass block and two paler groups beyond
    # the trees. V21 sees the red return across the edge of the courtyard.
    # These are angular silhouettes at three depths, in their own collection.
    for name,rgb,emission in (
            ('楼灰',(.408,.452,.487),.34),('楼白',(.743,.713,.643),.23),
            ('楼玻',(.212,.332,.427),.31),('楼影',(.16,.211,.239),.26),
            ('远玻',(.314,.488,.657),.22),('浅框',(.471,.55,.551),.267),
            ('浅砖',(.647,.261,.142),.253),('墙影',(.281,.091,.047),.25),
            ('窗影',(.179,.214,.253),.111),('路灰',(.457,.424,.384),.269),
            ('池绿',(.11,.143,.099),.168),('枝褐',(.083,.052,.041),.278),
            ('外叶一',(.116,.193,.044),.364),('外叶二',(.198,.266,.079),.46),
            ('外叶三',(.077,.148,.048),.439),('外叶四',(.323,.391,.115),.327)):
        p[name]=colour(h.KEY+name,rgb,.73,.0,1.,emission)
    for i in ('一','二','三','四'):
        grain(p['外叶'+i],21.,.009,.86,(1.1,1.21,.811))
    rng=Random(52024)
    g=Shape()
    for i,(x,y,w,top) in enumerate(((48.91,-38.,6.6,15.63),(42.,-38.6,6.39,19.284),
                         (37.04,-40.81,3.987,13.807),(31.405,-35.,7.39,17.924),
                         (24.811,-38.807,3.876,13.564),(20.262,-40.,4.052,13.219))):
        glass=i==3
        wall=p['楼白' if i!=5 else '楼灰']
        g.box(x,y-1.,top*.5,w,2.,top,wall)
        g.box(x,y+.021,top*.5,w*.818,.051,top-.68,p['远玻' if glass else '楼影'])
        n=12 if glass else 7
        for j in range(n+1):
            u=x+w*.818*(j/n-.5)
            g.box(u,y+.059,top*.5,.061 if glass else .095,.065,top-.452,p['楼玻' if glass else '浅框'])
        q=22 if glass else 19
        for j in range(q):
            z=(j+.5)*(top-.561)/q+.338
            g.box(x,y+.066,z,w*.835,.067,.095 if glass else .123,p['楼玻' if glass else '楼白'])
            if not glass:
                for sign in (-1,1):
                    u=x+sign*w*.249
                    g.box(u,y+.173,z+.16,w*.232,.329,.062,p['楼白'])
                    g.box(u,y+.345,z+.281,w*.232,.037,.166,p['楼玻'])
        if glass:
            g.box(x-w*.212,y+.136,top-4.441,w*.392,.162,1.272,p['楼玻'])
            g.box(x-w*.212,y+.241,top-5.108,w*.411,.332,.093,p['楼灰'])
        else:
            g.box(x+.047,y-.616,top+.109,w*.813,.912,.319,p['楼灰'])
    st.add(REFLECTION,OUTDOOR[0],g,local=True,note=OUTNOTE)
    g=Shape()
    # A return at right angles to the glazing. Broken sill and jamb lines
    # remain visible in the oblique view; no raw field texture is used.
    g.box(41.,-8.891,4.343,.342,5.883,9.01,p['浅砖'])
    for j in range(46):
        g.box(40.827,-8.891,j*.186,.005,5.883,.011,p['墙影'])
    for i in range(4):
        for j in range(4):
            z,y=1.156+2.082*i,-10.992+1.391*j
            g.box(40.812,y,z,.041,.956,1.203,p['窗影'])
            for sign in (-1,1):
                g.box(40.791,y+.468*sign,z,.038,.045,1.244,p['楼白'])
                g.box(40.783,y,z+.591*sign,.071,.971,.053,p['楼白'])
            g.box(40.788,y,z,.041,.024,1.197,p['楼白'])
    g.box(43.529,-31.137,2.013,8.873,4.143,4.295,p['浅砖'])
    g.box(43.529,-31.102,4.177,8.941,4.342,.154,p['楼灰'])
    g.box(31.,-24.05,-2.567,39.335,35.06,.167,p['路灰'])
    for i in range(11):
        g.box(31.,-9.604-i*2.86,-2.477,39.33,.041,.013,p['楼灰'])
    for j in range(15):
        g.box(13.814+2.417*j,-24.051,-2.466,.041,35.06,.016,p['楼灰'])
    section(g,[(30.732,-39.512),(37.534,-39.512),(43.361,-30.511),
               (40.619,-24.705),(35.936,-23.51),(31.072,-25.827)],-2.456,-2.405,p['池绿'])
    st.add(REFLECTION,OUTDOOR[1],g,local=True,note=OUTNOTE)
    leaves=[p['外叶'+i] for i in ('一','二','三','四')]
    def crown(g,centre,r,tips):
        # Unequal twig lengths and jagged peripheral clusters prevent a
        # hard outline against the pale openings in the crown.
        a,b,c=centre
        mat=rng.choice(leaves)
        ball(g,a,b,c,r*.714,r*.729,r*.535,mat,8,5)
        for i in range(tips):
            angle=2.414*i+rng.uniform(-.31,.31)
            t=(i+.5)/tips
            d=r*(.73+.34*rng.random())*sin(t*pi)
            x=a+d*cos(angle)
            y=b+d*sin(angle)
            z=c+r*.546*cos(pi*t)
            k=r*rng.uniform(.194,.435)
            ink=rng.choice(leaves)
            ball(g,x,y,z,k,k*.826,k*.69,ink,6,4)
            for j in range(2):
                q=Vector((x,y,z))+Vector((cos(angle+j),sin(angle+j),.09))*k*1.14
                ball(g,*q,.568*k,.422*k,.291*k,leaves[(i+j+1)%4],5,3)
    g=Shape()
    for i in range(10):
        x=17.728+i*2.976
        y=-33.512+rng.uniform(-.587,.811)
        z=rng.uniform(4.186,5.375)
        g.rod((x,y,-2.484),(x+.173,y,z),.155,p['枝褐'],7,.084)
        for j in (-1,1):
            tip=(x+j*.831,y+j*.213,z+rng.uniform(-1.081,.48))
            g.rod((x+.117,y,z-1.853),tip,.065,p['枝褐'],6,.028)
            crown(g,tip,rng.uniform(1.317,1.889),9)
    st.add(REFLECTION,OUTDOOR[2],g,local=True,note=OUTNOTE)
    g=Shape()
    trunk=[(36.768,-11.53,-2.474),(36.63,-11.51,2.542),(36.537,-11.352,4.31),
           (36.587,-11.238,5.728),(36.252,-11.077,7.51)]
    for i,(a,b) in enumerate(zip(trunk,trunk[1:])):
        g.rod(a,b,.18-i*.036,p['枝褐'],10,.144-i*.036)
    for i in range(15):
        a=2.399*i
        base=Vector(trunk[1+i//5])
        length=(2.057-.386*(i//5))*rng.uniform(.795,1.216)
        lift=rng.uniform(1.136,2.186)
        mid=base+Vector((.417*length*cos(a),.417*length*sin(a),lift*.591))
        tip=base+Vector((length*cos(a),length*sin(a),lift))
        g.rod(base,mid,.061,p['枝褐'],7,.047)
        g.rod(mid,tip,.047,p['枝褐'],6,.015)
        for j in (-1,1):
            t=tip+Vector((.512*cos(a+.912*j),.514*sin(a+.912*j),rng.uniform(-.25,.45)))
            g.rod(mid.lerp(tip,.667),t,.026,p['枝褐'],6,.008)
            crown(g,t,rng.uniform(.645,1.016),12)
    for j in range(9):
        tip=Vector((34.629+rng.uniform(-.084,3.98),rng.uniform(-12.81,-11.517),
                    rng.uniform(1.909,3.19)))
        g.rod(trunk[1],tip,.051,p['枝褐'],6,.018)
        crown(g,tip,rng.uniform(.862,1.177),9)
    st.add(REFLECTION,OUTDOOR[3],g,local=True,note=OUTNOTE)


def curtains(g,p,h,sign):
    # Sweep the cloth vertically. Vary pleat depth and distance from the wall
    # down the drop and widen the weighted hem.
    rings=[]
    n=42
    for z in (.016,.051,.083,.254,1.096,2.169,2.716,2.805,2.931):
        band=[]
        for i in range(n+1):
            t=i/n
            a=tau*(6.25*t+.076*sin(8*t)+.029*z)
            x=sign*(1.062+.667*t+.061*cos(z*1.96)*(.56-t))
            y=.209+(.036+.028*min(1.,z*.61))*sin(a)+.004*cos(11.*t+z*5.)
            band.append((x,y,z))
        if sign<0:
            band.reverse()
        rings.append([(x,y-.006,z) for x,y,z in band]+list(reversed(band)))
    craft._loft(g,rings,p['窗帘'])
    for i in range(n):
        t1,t2=rings[-3][n+1+i:n+3+i]
        beam(g,(t1[0],t1[1]+.003,2.728),(t2[0],t2[1]+.003,2.728),.007,.019,p['帘带'])
    for j in range(7):
        x=sign*(1.098+.096*j)
        g.rod((x,.159,2.941),(x,.159,2.997),.009,p['铝灰'],8)
    g.box(sign*1.397,.168,3.001,.959,.106,.057,p['釉白'])


def window(st,p,h):
    g=Shape()
    half=BAY/2
    d=SOUTH-WIN
    for sign in (-1,1):
        x=sign*half
        # Wall and short cheek at the window beyond the display piers.
        if sign>0:
            h.lined(g,p,(x,0.),(x,d),0.,HIGH)
            h.lined(g,p,(1.675,0.),(x,0.),0.,HIGH)
        else:
            h.lined(g,p,(x,d),(x,0.),0.,HIGH)
            h.lined(g,p,(x,0.),(-1.675,0.),0.,HIGH)
        curtains(g,p,h,sign)
        g.box(sign*2.044,.017,1.53,.309,.024,.102,p['深绿'])
    g.box(0.,-.089,3.095,3.39,.196,.311,p['顶面'])
    for x in (-1.674,-.504,.585,1.679):
        g.box(x,.022,1.463,.056,.074,2.926,p['釉白'])
        g.box(x-.012,.061,1.463,.008,.008,2.926,p['拉丝'])
    for z in (.057,2.069,2.944):
        g.box(0.,.022,z,3.359,.071,.058,p['釉白'])
        g.box(0.,.059,z-.022,3.33,.005,.009,p['铝灰'])
    for z in (1.142,1.621,2.561):
        g.box(.039,.039,z,1.078,.046,.046,p['拉丝'])
    # Two small opening vents, slightly tilted out around their top rails.
    for x in (-1.088,1.132):
        q=Shape()
        for j in (-1,1):
            q.box(.515*j,0.,-.425,.034,.036,.843,p['釉白'])
            q.box(0.,0.,-.423+.414*j,1.025,.034,.032,p['釉白'])
        q.box(0.,0.,-.425,.994,.007,.789,p['玻璃'])
        h.append(g,transform(q,place(x,.012,2.032)@Matrix.Rotation(-.136,4,'X')))
    for a,b in ((.083,1.12),(2.084,2.904)):
        g.box(0.,-.015,(a+b)/2,3.362,.008,b-a,p['缥青'])
    g.box(.039,-.015,1.596,1.045,.009,.932,p['玻璃'])
    for x in (-1.375,-.751,0.,.751,1.375):
        g.box(x,.107,.575,.023,.025,1.118,p['红木'])
        h.disk(g,x,.107,.015,.033,.03,p['铝灰'],12)
    for z in (.181,.423,.657,.896,1.139):
        g.box(0.,.121,z,3.452,.031,.024,p['红木'])
    g.box(0.,.117,1.145,3.454,.076,.049,p['红木'])
    g.box(0.,.144,1.166,3.455,.024,.015,p['拉丝'])
    g.rod((-2.765,.157,.0),(-2.765,.157,HIGH),.065,p['牙白'],18)
    for z in (.271,1.495,2.503):
        h.disk(g,-2.765,.157,z,.076,.056,p['釉白'],18)
    h.add(st,'阅读角',GLASS,g,(NOOK,WIN,LEVEL))
    h.area(st,'通窗天光',(NOOK,WIN+.028,1.689+LEVEL),3.09,2.317,77.,
           (.92,.962,1.),(.0,1.,-.11))


def shelf(p,h,w,d,height,rows,columns,rng,distributed=False):
    g=Shape()
    m=p['桦木'] if columns>1 else p['榉门']
    stroke=p['门芯'] if columns>1 else p['奶黄']
    g.box(0.,.006,height/2,w-.052,.012,height,m)
    dz=(height-.028)/rows
    for j in range(rows+1):
        z=.014+dz*j
        g.box(0.,d*.5+.004,z,w-.048,d-.012,.028,m)
        g.box(0.,d+.003,z,w-.048,.006,.026,stroke)
    for j in range(columns+1):
        x=-w/2+.012+(w-.024)*j/columns
        g.box(x,d*.5,height/2,.024,d,height,m)
        g.box(x,d+.003,height/2,.022,.006,height,stroke)
    inks=('黛蓝','布蓝','浅青','红布','布蓝','书页','书页','奶黄','影青','土黄','橄榄','亚麻')
    for j in range(columns):
        x0=-w/2+.031+(w-.024)*j/columns
        x1=-w/2-.009+(w-.024)*(j+1)/columns
        for row in range(max(1,rows-3),rows):
            z=.029+dz*row
            if columns>1 and (row==1 and j%2 or row==2 and j==0):
                continue
            if columns==1 and row==rows-1 and not distributed:
                continue
            x=x0
            index=0
            streak=False
            while x<x1-.028:
                width=rng.uniform(.012,.033)
                k=rng.uniform(.61,.898)*dz
                depth=rng.uniform(.159,.218)
                if x+width>x1:
                    break
                tilt=0.
                if distributed and row==rows-1:
                    if x>x1-.106:
                        break
                    if index>3:
                        streak=True
                    if streak:
                        tilt=.247
                ink=p[rng.choice(inks)]
                book=Shape()
                book.box(0.,-.5*depth,k*.5,width-.003,depth-.005,k-.006,p['书页'])
                book.box(0.,0.,k*.5,width,.007,k,ink)
                for side in (-1,1):
                    book.box(side*(width-.002)*.5,-depth*.5,k*.5,.002,depth,k,ink)
                for t in (.077,.903):
                    book.box(0.,.0046,t*k,width-.003,.002,.005,p['奶黄' if index%3 else '黛蓝'])
                mat=place(x+width*.5,d-rng.uniform(.013,.048),z+.004)
                h.append(g,transform(book,mat@Matrix.Rotation(tilt,4,'Y')))
                x+=width+.002
                index+=1
    return g


def shelves(st,p,h):
    g=Shape()
    rng=Random(156)
    for spec,loc in (
            ((1.296,.292,1.464,4,4,False),(2.774,1.01,0.,pi/2)),
            ((.836,.281,1.119,3,1,False),(-2.182,.046,0.,0.)),
            ((1.201,.292,1.104,3,1,True),(-2.791,1.084,0.,-pi/2))):
        q=shelf(p,h,*spec[:5],rng,spec[5])
        h.append(g,transform(q,place(*loc)))
    g.box(2.85,1.021,2.037,.025,.554,.322,p['浅铜'])
    h.add(st,'阅读角',CASE,g,(NOOK,WIN,LEVEL))


def couch(g,p,h,w):
    # Rolled orange leather backs, rounded arms and bent metal leg loops.
    long=w>1.
    inner=w-.155
    craft._slab(g,0.,-.012,.158,w-.045,.649,.141,.065,p['暖皮'],.026)
    craft._slab(g,0.,.022,.311,inner,.619,.202,.099,p['橘皮'],.068)
    ball(g,0.,.049,.38,.498*inner,.276,.049,p['橘皮'],30,9,.61)
    craft._slab(g,0.,-.261,.476,w-.018,.151,.57,.071,p['暖皮'],.046)
    for sign in (-1,1):
        x=sign*(w/2-.047)
        rings=[]
        for j in range(13):
            t=j/12
            z=.723-.116*sin(.498*pi*t)
            centroid=(.103+z)/2
            y=-.283+.593*t
            pivot=x+sign*.01*cos(pi*t)
            rings.append([(pivot+dx,y,centroid-dz)
                          for dx,dz in craft._round(.094,z-.103,.038,3)])
        craft._loft(g,rings,p['暖皮'])
        # A bright teardrop inset on the outside face stays open.
        outer=sign*(w/2+.011)
        points=[(outer,.334,.008),(outer,.334,.473),(outer,.331,.535),
                (outer,.318,.572),(outer,.289,.593),(outer,.233,.601),
                (outer,.129,.605),(outer,.158,.553),(outer,.202,.493),
                (outer,.268,.464),(outer,.331,.458)]
        craft._moulding(g,points,.041,.017,.004,p['铬'],h.X)
        g.rod((outer,.334,.0),(outer,.334,.017),.021,p['托灰'],12)
        g.rod((x,-.251,.002),(x,-.251,.122),.021,p['铝灰'],14)
        for z in (.152,.336):
            g.rod((outer+.007*sign,-.233,z),(outer+.007*sign,.276,z),.0024,p['橙线'],6)
    if long:
        g.box(0.,-.193,.255,.003,.014,.088,p['橙线'])


def furnishings(st,p,h):
    for label,(x,y,a,w) in zip(CHAIR,PUFS):
        g=Shape()
        couch(g,p,h,w)
        h.add(st,'阅读角',label,g,(NOOK+x,WIN+y,LEVEL),a)
    g=Shape()
    for z,w,d in ((.186,.514,.255),(.437,.571,.316)):
        def ring(a,b,z):
            return [(a*cos(i*tau/48),b*sin(i*tau/48),z) for i in range(48)]
        g.shell(ring(w,d,z-.009),ring(w,d,z+.003),p['厚玻边'] if z<.2 else p['缥青'])
        for i in range(48):
            a=i*tau/48
            b=a+tau/48
            g.rod((w*cos(a),d*sin(a),z),(w*cos(b),d*sin(b),z),.0046,p['厚玻边'],6)
    for x,y in ((-.448,0.),(.448,0.),(0.,-.224),(0.,.224)):
        h.disk(g,x,y,.098,.042,.191,p['牙白'],18)
        h.disk(g,x,y,.012,.049,.019,p['托灰'],18)
        h.disk(g,x,y,.194,.035,.014,p['铬'],16)
        h.disk(g,x,y,.313,.019,.229,p['拉丝'],16)
        h.disk(g,x,y,.422,.031,.018,p['铬'],18)
    h.add(st,'阅读角',DESK,g,(NOOK+.46,WIN+1.733,LEVEL),-.069)


VIEWS=(
    ('三层望展厅门',141,(-3.0655,1.4116,5.3487),(.4344,.9397,4.8995),.01007,1315.34,'V20',69.25),
    ('展厅门前',151,(-2.2885,1.3097,5.3068),(1.1048,.3222,4.8775),-.01597,1315.34,'V20',71.25),
    ('展廊起点',161,(-.2492,1.0215,5.2764),(3.1733,.1697,4.7919),-.02034,1315.34,'V20',73.75),
    ('上排大板与下排小板',171,(1.6976,.4024,5.264),(3.833,-2.4294,4.9562),.01857,1315.34,'V20',76.25),
    ('首跨展墙',181,(2.004,.2857,5.2704),(2.7641,-3.1668,4.8508),-.00162,1315.34,'V20',76.9167),
    ('转角花盆',191,(2.4435,.0128,5.2379),(.8854,-3.1244,4.6026),-.04007,1315.34,'V20',78.0833),
    ('沿廊望阅读角',201,(3.7747,-1.7045,5.4887),(7.2621,-1.0073,5.3289),.00032,1303.44,'V20',94.375),
    ('高窗和白梁',211,(3.8064,-1.8219,5.478),(7.2404,-2.7502,5.3392),-.00112,1303.44,'V20',95.625),
    ('阅读角近侧书柜',221,(29.5847,-2.4279,5.5251),(30.3247,-5.9098,5.5784),-.00003,1228.03,'V20',148.625),
    ('帘间通窗',231,(30.8642,-2.4066,5.5079),(31.5508,-5.8998,5.5006),.00253,1228.03,'V20',150.125),
    ('窗框和横档',241,(31.6134,-2.4077,5.466),(32.3926,-5.8813,5.455),-.00029,1228.03,'V20',151.125),
    ('阅读角远侧书柜',251,(32.7282,-2.4464,5.3082),(33.7443,-5.8548,5.461),-.00705,1228.03,'V20',152.625),
    ('端柱与书格',261,(33.6519,-2.7519,5.2068),(34.7642,-6.1276,5.4085),-.01617,1228.03,'V20',153.625),
    ('双人沙发扶手',271,(30.63,-4.046,5.2089),(32.9638,-6.5114,4.137),-.0043,897.05,'V21',19.72),
    ('橙色沙发和玻璃几',281,(30.5338,-4.0718,5.2938),(33.4567,-5.7131,4.0952),.0059,897.05,'V21',21.32),
    ('阅读角全景',291,(30.5763,-4.0831,5.2624),(33.6577,-5.4238,4.0873),.0052,897.05,'V21',23.12),
    ('扶手与茶几',301,(31.0252,-4.3559,5.2495),(33.9408,-6.1156,4.2117),.0048,897.05,'V21',24.32),
    ('阅读角外回望展廊',311,(41.1357,-2.0838,5.3826),(37.5896,-2.3167,5.1723),.00336,1325.65,'V20',171.625),
    ('沿阅读角原路返回',321,(40.259,-2.0267,5.3841),(36.7015,-2.0871,5.2641),.01758,1325.65,'V20',174.875))


def install(st,p,h):
    palette(p,h)
    lobby(st,p,h)
    exhibits(st,p,h)
    hall(st,p,h)
    planting(st,p,h)
    window(st,p,h)
    shelves(st,p,h)
    furnishings(st,p,h)
    threshold(st,p,h)
    outside(st,p,h)


def verify(sc,bvh,h):
    tables=h.probe(sc,DESK)
    shelves=h.probe(sc,CASE)
    windows=h.probe(sc,GLASS)
    require(not shelves.overlap(windows),'Window and shelf collision')
    outside_group=sc.collection.children.get(h.KEY+REFLECTION)
    require(outside_group is not None and all(h.KEY+n in outside_group.objects for n in OUTDOOR),
            'Borrowed view layer')
    other=[tables,shelves,windows]
    targets=[]
    for label,(x,y,a,w) in zip(CHAIR,PUFS):
        sofa=h.probe(sc,label)
        seat=h.hit(sofa,(NOOK+x,WIN+y,LEVEL+.647),-h.U,.316,label)
        require(.4<seat.z-LEVEL<.458,label+' seat')
        require(bvh.ray_cast(seat+.018*h.U,h.U,.961)[0] is None,label+' blocked')
        for q in other:
            require(not sofa.overlap(q),label+' overlap')
        other.append(sofa)
    require(not tables.overlap(shelves) and not tables.overlap(windows),'Glass table')
    wall=h.probe(sc,BOARDS)
    # A narrow ray through the card centre must leave air below the
    # eleventh through twentieth card. The unprinted fields remain distinct.
    for i in range(20):
        x=WEST+BAY*(.5+i//4)+PITCH*(i%4-1.5)
        for ht,present in ((TOP-.18,True),(1.667,i<10)):
            q=wall.ray_cast((x,SOUTH+.138,LEVEL+ht),-h.Y,.168)[0]
            require((q is not None)==present,'Panel '+str((i,ht)))
    for i,uv in enumerate(((502,9),(320,16),(155,22),(9,30))):
        x=WEST+BAY/2+PITCH*(i-1.5)+.46
        q=h.hit(wall,(x,SOUTH+.042,LEVEL+TOP+.105),-h.U,.163,'Card')
        targets.append((181,737,q,uv,11.))
    for x,uv in ((.585,(281,191)),(-.504,(439,193))):
        q=h.hit(windows,(NOOK+x,WIN+.178,LEVEL+1.621),-h.Y,.165,'Mullion')
        targets.append((241,660,q,uv,9.))
    for frame,uv in ((281,((200,77),(400,74))),(291,((273,74),(465,76)))):
        for y,t in zip((1.645,.377),uv):
            q=h.hit(shelves,(NOOK+2.492,WIN+y,LEVEL+1.634),-h.U,.214,'Bookcase top')
            targets.append((frame,980,q,t,11.))
    pts=[(-6.48,.461,LEVEL),(-5.771,1.036,LEVEL),(-2.921,1.066,LEVEL),
         (2.788,1.103,LEVEL),(3.678,-1.89,LEVEL),(7.916,-2.191,LEVEL),
         (NOOK+.262,-2.256,LEVEL),(NOOK+.262,-3.375,LEVEL)]
    n=h.route(bvh,pts)
    return dict(positions=n,large_cards=20,small_cards=10,alcove_sofas=3,
                reference=h.pixels(sc,targets))
