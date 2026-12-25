"""North precinct. Derived dimensions are in pre-track survey coordinates."""
from details import *
from teaching import eave_roof
def laboratory():
    group('04 钱宁楼与中庭/实验楼')
    part('实验楼 · 五层组团')
    rect(-68.35,139.495,-19.193,160.346,.31,19.612,'rose')
    rect(-72.241,140.514,-66.436,159.16,.042,16.008,'rose')
    rect(-77.113,139.784,-71.693,160.121,.043,10.028,'rose')
    box(-44.15,149.923,.333,50.92,21.492,.584,'sandstone')
    for j in range(5):
        z=.735+3.722*j
        for i,u in enumerate(bays(-64.446,-22.61,14)):
            window(u,139.494,z+.824,1.87 if j==4 else 2.38,2.07,2 if j==4 else 3,'white',.295)
            if (i+j)%3==0:ac(u-1.23,139.485,z+.676,False)
            if i%2==0 and j in (1,2,3):ac(u+.909,139.483,z+1.059,False,False)
        if j in (1,2,3):
            box(-43.512,139.257,z+.412,41.978,.481,.923,'shutter')
            box(-43.506,138.988,z+.841,42.239,.17,.129,'steel')
            for x in span(-64.277,-22.762,58):box(x,139.019,z+.363,.031,.052,.781,'alu')
        box(-43.611,139.379,z-.147,43.137,.24,.125,'header')
        window(-66.229,139.487,z+1.354,.944,1.01,2,'white',.28)
        window(-21.19,139.486,z+.936,1.96,1.983,2)
    for i in [0,1]:
        x=-74.871+i*5.334
        for j in range(2+i*2):
            for u in [-1.035,1.035]:window(x+u,139.766 if not i else 140.451,1.16+3.944*j,1.49,1.971,2)
    for side in [1,2,3]:
        with plan_edge(-43.7715,149.9205,49.157,20.851,side) as L:
            n=12 if side==2 else 5
            for j in range(5):
                for u in bays(.28,L-.28,n):window(u,0,1.543+3.712*j,min(3.264,L/n-.675),2.134,4,'white')
            for u in [1.217,L-1.217]:downpipe(u,0,.538,19.391)
    part('坡顶 · 通风长廊')
    flat_roof(-43.7715,149.9205,19.647,49.31,21.01,.83,'rose')
    flat_roof(-69.381,149.84,16.026,5.708,18.88,.764,'rose')
    flat_roof(-74.526,149.952,10.037,5.675,20.42,.763,'rose')
    rim(-43.701,149.87,19.687,49.327,21.008)
    hip(-44.584,141.76,20.58,47.263,4.294,1.567,'tile','ridge',ribs=.219)
    hip(-45.74,158.23,20.393,45.349,4.223,1.36,'tile','ridge',ribs=.22)
    for k in range(7):
        x=-64.697+k*5.311
        box(x,148.132,20.892,.338,.501,2.366,'wall')
        box(x,148.132,22.068,.41,1.103,.261,'stone')
    box(-48.524,148.122,22.247,33.911,.747,.294,'stone')
    ducts(-64.334,150.134,19.727,37.832)
    for xx in span(-62.31,-29.5,6):roof_unit(xx,153.116,19.726)
    roof_shed(-28.794,153.627,19.702,4.246,10.162,3.914,'rose')
    mast(-64.436,153.584,19.744,2.8)
    for xx in (-65.31,-32.31):
        for a in (0,.62):tube(xx+a,152.683,19.734,21.711,.152,'pipe')
def library():
    group('04 钱宁楼与中庭/达夫图书馆')
    part('钱宁楼 · 第四象限圆弧外廊')
    # Rounded NE return, radial window bays. Upper reading room above the arcade.
    cx=-.66;cy=149.087;radius=21.31
    outline=[(-18.919,141.624),(16.764,141.624),(16.764,cy)]+arc(cx,cy,radius,0,pi/2,42)+[(-11.856,170.396),(-11.856,160.4),(-20.649,160.4),(-20.649,144.1)]
    geom=Polygon(outline)
    poly(geom,13.459,'redTile',1.364)
    poly(geom.buffer(.551,join_style=2),1.532,'step',.03)
    poly(geom.buffer(.364,join_style=2),13.677,'stone',13.142)
    poly(geom.buffer(.18),13.731,'roof',13.677)
    loop_wall(geom,13.644,.914,'brick',.295)
    ring=arc(cx,cy,radius+.417,-.0157,pi/2,29)
    for i,(a,b) in enumerate(zip(ring,ring[1:])):
        with edge(a,b) as d:
            if i%4 in (0,1,2):
                for j in range(2):window(d*.5,0,2.562+j*4.011,d-.123,2.792,2,'alu',.24,False)
            window(d*.5,0,10.417,d-.261,1.757,1,'white',0,False)
            box(0,.202,7.54,.11,.529,11.978,'redTile')
    for z in (5.874,9.619,12.677,14.432):
        p=arc(cx,cy,radius+.432,0,pi/2,53)
        line([(x,y,z) for x,y in p],.088,'stone',6,square=True)
    rect(-14.327,159.659,-.591,169.984,1.434,13.2,'brick')
    with local(.04,170.447,0,pi):
        for j in range(3):
            for u in bays(.275,12.002,6):window(u,0,2.284+j*3.78,1.147,2.352,2)
    # South-facing entrance with curved return to the east.
    part('二层入口与横向窗')
    rect(-17.42,142.37,10.617,163.537,1.433,17.98,'brick')
    for x in bays(-16.843,10.04,8):
        for j in range(4):
            window(x,141.555,2.223+j*4.05,2.292,2.147,3,'white',.244)
    for k in range(5):
        xx=-2.583+k*2.397
        box(xx,140.116,3.586,.465,.496,4.343,'stone')
    box(2.21,140.651,6.046,12.178,3.788,.878,'plaster')
    sign('达  夫  图  书  馆',2.223,138.704,6.058,7.378,.609,'letter',serif=True)
    window(2.217,141.372,1.528,8.345,3.655,8,'door')
    for k in range(4):
        x=16.77
        with local(x,142.122+k*1.782,0,pi/2):window(.692,0,7.98,.995,3.374,1,'alu',.411)
    for k in range(3):
        with local(10.639,144.012+k*1.594,0,pi/2):
            for j in range(3):window(.71,0,14.141+j*.888,.482,.666,1,'white',0,False)
    part('钱宁楼屋顶与天井')
    flat_roof(-3.756,152.907,18.042,28.127,21.245,.889,'brick')
    rim(-3.814,153.,18.006,28.16,21.223)
    for i in [-1,1]:
        hip(-3.87,153.04+8.35*i,18.887,27.829,4.671,1.738,'tile','ridge',ribs=.223)
        hip(-3.85+11.906*i,153.04,18.879,4.192,19.62,1.683,'tile','ridge',ribs=.226)
    box(-3.597,152.986,18.143,22.663,13.251,.151,'roofLight')
    skylight(-4.912,153.36,18.29,5.394,1.163)
    roof_shed(-15.01,144.112,18.44,8.123,5.15,4.41,'brick',False)
    mast(-10.03,156,18.293,1.711)
def square():
    group('04 钱宁楼与中庭/赤子广场')
    part('轴线台阶与花岗石网格')
    poly([(-28.074,119.046),(37.219,119.046),(38.277,155.82),(18.146,168.832),(-26.884,163.231)],.16,'square',.01)
    for x in np.arange(-22.47,37.58,3.75):rect(x,120.69,x+.135,152.949,.16,.175,'granite')
    for y in np.arange(121.421,153.76,3.72):rect(-24.21,y,37.633,y+.134,.175,.187,'granite')
    top=[(-25.553,119.951),(10.37,119.951),(10.37,132.56),(6.762,135.136),(6.76,149.723),(-25.553,153.892)]
    for j in range(8):
        g=Polygon(top).buffer(.317*(7-j),join_style=2)
        poly(g,.341+.165*j,'step',.161+.165*j)
    poly(Polygon(top).buffer(-.087,join_style=2),1.507,'granite')
    for x,y,r,n in [(20.78,127.14,4.47,8),(32.41,126.986,4.461,6),(20.762,141.391,4.482,6),(32.447,141.426,4.442,8)]:
        poly(ringpts(x,y,r,n,pi/8),.446,'cap',.184)
        poly(ringpts(x,y,r-.277,n,pi/8),.482,'soil')
    part('赤子之钟 · 铜钟与支架')
    x=26.243;y=133.696
    tube(x,y,.165,.249,3.177,'granite',64)
    tube(x,y,.243,.328,2.655,'stone',64)
    circle(x,y,2.442,.333,.058,'letter')
    # Photo 138 at 37.654 s. The axis of the top beam is nearly north-south.
    with local(x,y,0,1.338):
        for t in [0,pi]:
            with local(0,0,.318,t):
                box(1.114,0,.109,.544,.611,.218,'gateStone')
                box(1.114,0,1.219,.192,.196,2.375,'wood')
                box(1.114,0,.363,.218,.213,.298,'letter')
                for i in (-1,1):
                    beam((1.114,0,.948),(1.114,i*.476,.141),.079,'letter')
                    box(1.114,i*.465,.088,.153,.158,.127,'letter')
                    beam((1.114,i*.071,1.996),(.709,i*.071,2.303),.043,'brass')
                for j in [.217,.487,2.138,2.216]:
                    box(1.114,0,j,.229,.237,.031,'brass')
                for z in [.382,1.965,2.337]:
                    for e in [-1,1]:
                        rod((1.114,0,z),(1.114,.121*e,z),.029,'gold',12,caps=True)
        box(0,0,2.701,2.632,.254,.235,'wood')
        for a in [-1,1]:
            box(1.309*a,0,2.702,.087,.271,.247,'letter')
            box(.111*a,0,2.666,.036,.292,.346,'letter')
            rod((.11*a,0,2.595),(.084*a,0,2.32),.025,'letter',10)
        # Curved wooden benches with paired metal feet tangent to the ring.
        for a in [.0,pi*.5,pi,pi*1.5]:
            with local(0,0,0,a):
                for i in range(5):
                    r=2.453+.089*i
                    pts=arc(0,0,r,1.219,1.922,12)
                    line([(xp,yp,.661) for xp,yp in pts],.039,'wood',6,square=True)
                for j in [-.224,.224]:
                    with local(2.614*sin(j),2.614*cos(j),.254,-j):
                        box(0,0,.357,.119,.466,.083,'iron')
                        box(0,0,.211,.082,.151,.391,'iron')
                        box(0,0,.052,.138,.342,.073,'letter')
    lathe(x,y,[(.031,2.344),(.098,2.306),(.238,2.246),(.374,2.153),(.459,2.008),(.491,1.679),(.538,1.423),(.577,1.285),(.592,1.131),(.611,1.091),(.654,1.032),(.659,.982),(.609,.948),(.534,.957),(.523,1.006),(.497,1.188),(.447,1.474),(.418,1.94),(.337,2.065),(.168,2.176),(.031,2.197)][::-1],'brass',64)
    for z,r in [(1.043,.649),(1.112,.608),(1.191,.599),(1.91,.475),(1.993,.464),(2.124,.402)]:
        lathe(x,y,[(r-.02,z-.021),(r+.016,z-.013),(r+.016,z+.01),(r-.018,z+.022)],'letter',48)
    tube(x,y,2.207,2.361,.109,'letter',24,.086)
    for h,r in [(1.259,.592),(1.826,.493)]:
        for a in np.arange(0,TAU,TAU/24):
            ball(x+r*cos(a),y+r*sin(a),h,.025,'brass',8,4)
    rod((x,y,2.219),(x,y,.884),.027,'letter',10)
    ball(x,y,.885,(.093,.093,.145),'letter',16,8)
def build():
    laboratory();library();square()
    residence(True);residence(False);dining()
def residence(first=True):
    k='第一学生公寓' if first else '第二学生公寓'
    group('05 生活区/'+k)
    west,east=(-65.449,-16.179) if first else (-8.47,37.744)
    by=195.925 if first else 196.138
    L=east-west;D=17.63;l=L/7
    mid=4 if first else 2
    core=l*(mid+.5)
    with local(west,by):
        part('公寓围合与内庭')
        W=bounds(0,.663,L,D)
        open1=bounds(2.31,6.068,core-l*.49,11.404)
        open2=bounds(core+l*.49,6.068,L-2.22,11.404)
        plan=W.difference(unary_union([open1,open2]))
        poly(plan,20.619,'brick',.221)
        poly(plan,.67,'sandstone',.013)
        poly(plan,20.806,'roof',20.618)
        loop_wall(plan,20.812,.746,'brick',.188)
        for shape in (open1,open2):
            poly(shape,.35,'yard',.164)
            for xx in np.arange(shape.bounds[0]+1.374,shape.bounds[2]-.3,3.68):
                box(xx,8.658,21.54,.219,5.495,.286,'wall')
        for i in range(7):
            u=l*(i+.5)
            box(u,8.57,20.211,.431,5.341,.351,'stone')
            box(u,8.584,11.231,.216,5.367,.262,'stone')
        part('露台 · 飘窗与遮阳板')
        for i,u in enumerate(bays(0,L,7)):
            tower=i==mid or first and i==0
            recess=-.48 if i==mid else (-1.94 if first and i==0 else .04)
            rect(u-l*.5,recess+.164,u+l*.5,1.114,.17,21.011 if not tower else 22.531,'rose')
            for signx in [-1,1]:
                xx=u+signx*(l*.5-.301)
                box(xx,recess+.024,11.192,.595,.54,21.227 if tower else 20.147,'redTile')
            for j in range(6):
                zz=1.579+3.212*j
                kind='white' if (i+j)%3 else 'alu'
                window(u,recess+.142,zz+.245,l-.91,2.423,7,kind,.209,False)
                # Distinct white sill panels and aluminium tube rails.
                box(u,recess-.27,zz+.347,l-.697,.844,.737,'ivory')
                box(u,recess-.307,zz+.735,l-.629,.883,.112,'header')
                box(u,recess-.193,zz+2.744,l-.791,.52,.153,'coping')
                for xx in (u-l*.5+.67,u+l*.5-.67):box(xx,recess-.178,zz+1.584,.104,.628,2.078,'ivory')
                rail(u-l*.5+.51,u+l*.5-.516,recess-.612,zz+.769,.554,'alu','bar')
                if i!=mid or j>0:
                    ac(u+l*.5-1.16,recess-.072,zz+.891,False)
                    if (i+2*j)%4==0:ac(u-l*.5+1.171,recess-.075,zz+.891,False)
            if i%2==0:downpipe(u+l*.5-.678,recess,.894,20.988)
            if i==mid:
                window(u,recess-.759,.145,4.867,3.243,4,'door')
                box(u,recess-2.145,3.464,7.744,3.211,.247,'glassB')
                for q in span(-3.767,3.767,10):box(q+u,recess-2.113,3.623,.074,3.309,.163,'alu')
                stairs(u,recess-2.508,.052,6.547,3,.126,.497)
        part('后立面 · 端部楼梯')
        with local(L,D,0,pi):
            for j in range(6):
                for i,u in enumerate(bays(.078,L-.088,14)):
                    window(u,0,2.079+j*3.213,2.4,1.989,3,'alu')
                    if i%3==2:ac(u-1.086,0,1.601+j*3.213,True)
        for orient in [1,-1]:
            with local(L if orient>0 else 0,0 if orient>0 else D,0,orient*pi*.5):
                for j in range(6):
                    window(9.115,0,2.019+j*3.211,1.384,1.763,2)
                for u in [1.571,D-1.673]:downpipe(u,0,.71,20.611)
        part('灰瓦屋顶 · 构架与天面管网')
        rim(L*.5,D*.5+.231,20.913,L,D-.212)
        for a,b in [(0,core-l*.45),(core+l*.45,L)]:
            hip((a+b)*.5,2.379,21.271,b-a+.31,4.977,1.473,'tile','ridge',ribs=.232)
        for i,xx in enumerate(([l*.5,core] if first else [core])):
            yp=-1.873 if first and i==0 else -.521
            box(xx,(D+yp)*.5,21.957,l+.14,D-yp+.07,2.122,'brick')
            rim(xx,(D+yp)*.5,22.451,l+.1,D-yp+.12)
            hip(xx,(D+yp)*.5,22.941,l+.443,D-yp+.76,2.684,'tile','ridge',ribs=.212)
            mast(xx-2.851,8.2,23.258,2.38)
        ducts(2.131,12.538,20.821,L-4.163)
        for x in np.arange(3,L-1,5.6):
            if abs(x-core)>4.82:roof_unit(x,14.178,20.861,.645)
        roof_shed(L-3.331,14.716,20.687,4.467,3.879,1.803)
    if not first:
        part('公寓东侧低翼')
        rect(33.62,179.63,42.634,199.82,.01,17.04,'rose')
        flat_roof(38.127,189.74,17.132,9.124,20.287,.572,'rose')
        for i in (0,1,3):
            with plan_edge(38.127,189.725,9.014,20.19,i) as B:
                for j in range(5):
                    for xx in bays(.61,B-.59,2 if i==0 else 5):window(xx,0,1.377+j*3.155,2.197,1.981,3)
        ducts(38.027,181.468,17.238,14.51,pi/2)
def dining():
    group('05 生活区/食堂')
    part('餐厅 · 通窗立面')
    shape=Polygon([(-128.13,174.533),(-110.737,174.533),(-110.737,167.816),(-89.917,167.816),(-89.917,195.439),(-81.786,195.439),(-81.786,219.24),(-127.888,219.24)])
    poly(shape,9.335,'rose',.179)
    poly(shape.buffer(.35),.417,'sandstone',.02)
    poly(shape.buffer(.074,join_style=2),9.576,'roof',9.336)
    loop_wall(shape,9.552,.83,'rose',.18)
    for a,b in zip(list(shape.exterior.coords),list(shape.exterior.coords)[1:]):
        with edge(a,b) as L:
            n=max(2,round(L/4.84))
            for j in range(2):
                z=1.351+j*4.367
                for i,u in enumerate(bays(.307,L-.307,n)):
                    window(u,0,z,min(4.01,L/n-.486),2.54,5,'white',.26)
                    if i%3==1:ac(u+L/n*.365,0,z-.428,True)
            for xx in [.31,L-.292]:downpipe(xx,0,.47,9.715)
            box(L*.5,-.118,4.929,L-.245,.265,.282,'coping')
    part('下沉屋面与灰瓦檐口')
    low=bounds(-110.65,167.746,-89.77,203.63)
    poly(low,9.733,'roofLight',9.599)
    for u in [-100.31]:
        hip(u,169.62,9.941,21.099,4.104,1.713,'tile','ridge',ribs=.225)
        hip(u,201.721,9.941,21.099,4.156,1.713,'tile','ridge',ribs=.225)
    for u in [-108.769,-91.649]:
        hip(u,185.594,9.93,4.318,35.538,1.76,'tile','ridge',ribs=.252)
    for j in range(5):
        u=-105.618+j*2.78
        box(u,185.577,9.819,.044,27.329,.156,'joint')
    for j in range(7):
        roof_unit(-113.019,176.51+j*4.118,9.651,.674)
    ducts(-115.612,177.687,9.688,28.829,pi/2)
    for k in range(2):
        x=-119.122+k*3.021
        tube(x,207.673,9.613,13.486,1.181,'alu',22)
        tube(x,207.673,13.432,14.051,1.169,'steel',22,.477)
        tube(x,207.673,14.044,14.151,1.01,'cap',22)
    roof_shed(-89.2,210.03,9.592,9.656,7.718,2.575,'rose')
    for x in span(-123.52,-96.455,7):
        box(x,205.224,10.532,.262,.339,1.913,'wall')
        box(x,208.944,10.532,.262,.339,1.913,'wall')
    for y in [205.224,208.944]:box(-109.931,y,11.535,28.493,.275,.298,'wall')
    windows=[(-89.821,183.881,pi/2,6.821),(-97.684,167.798,0,5.146)]
    for x,y,a,w in windows:
        with local(x,y,0,a):
            window(0,0,.527,w,3.53,6,'door')
            box(0,-1.089,4.312,w+.937,2.376,.146,'glassG')
            for u in span(-w*.5,w*.5,8):box(u,-1.229,4.38,.094,2.368,.098,'steel')
            stairs(0,-1.311,.096,w+.473,3,.148,.388)
    part('食堂北侧 · 设备阳台')
    for q in np.arange(-123,-95,5.061):
        skylight(q,216.025,9.629,3.101,1.136)
        roof_unit(q+1.331,213.72,9.62,.761)
