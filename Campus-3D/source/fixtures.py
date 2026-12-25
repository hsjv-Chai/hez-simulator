"""Small-scale detailing, outdoor furniture and transport, all original geometry."""
from mapplan import *
from nursery import orb
from mobility import sedan
def street_light(h=5.274,arm=.734,both=False,finish='pole'):
    def make():
        tube(0,0,-.073,.158,.216,'iron',8)
        tube(0,0,.159,.786,.126,finish,10,.104)
        tube(0,0,.782,h,.089 if h<6 else .107,finish,9,.046)
        for dy in ([-1,1] if both else [-1]):
            pts=[(0,0,h-.412),(0,dy*arm*.19,h-.139),(0,dy*arm*.748,h),(0,dy*arm,h)]
            line(pts,.044,finish,7)
            ext=.497 if h>7 else .342
            ball(0,dy*(arm+.123),h-.058,(.166,ext,.089),'darkMetal',9,5)
            ball(0,dy*(arm+.125),h-.099,(.146,ext*.944,.061),'lamp',8,4)
    return asset('路灯 · %.2f · %s'%(h,'双' if both else '单'),make)
def bench():
    for side in [-1,1]:
        x=side*.697
        box(x,0,.229,.166,.489,.423,'granite')
        box(x,0,.418,.193,.512,.045,'iron')
        beam((x,.186,.376),(x,.301,.895),.058,'iron')
        if side<0:
            for i in range(3):box(0,.239+i*.032,.591+i*.113,1.874,.065,.091,'wood')
    for i in range(5):box(0,-.204+i*.102,.459,1.877,.086,.061,'wood')
def waste():
    box(0,0,.1,.916,.46,.182,'darkMetal')
    for i,m in [(-1,'bluePanel'),(1,'fence')]:
        x=i*.224
        box(x,0,.436,.419,.424,.661,'iron')
        for j in range(7):box(x+(j-3)*.056,-.217,.438,.047,.032,.56,'wood')
        box(x,-.243,.531,.246,.027,.21,m)
        box(x,0,.789,.397,.375,.145,'recess')
        box(x,0,.907,.427,.413,.104,'darkMetal')
    box(0,0,.962,.963,.496,.076,'steel')
def bollard():
    tube(0,0,-.017,.105,.152,'steel',10,.093)
    tube(0,0,.066,.71,.086,'steel',12)
    tube(0,0,.527,.608,.087,'scarlet',12)
    ball(0,0,.713,(.088,.088,.057),'steel',11,4)
def pylon():
    box(0,0,.061,.348,.35,.092,'rubber')
    tube(0,0,.08,.417,.151,'scarlet',10,.093)
    tube(0,0,.417,.604,.093,'softLine',10,.055)
    tube(0,0,.604,.78,.055,'scarlet',10,.027)
def cycle(tone=0):
    m=['yellow','darkMetal','bluePanel','scarlet'][tone]
    for y in [-.552,.552]:
        for rad,r,mat in [(.313,.03,'rubber'),(.293,.014,'steel')]:
            line([(0,u,v) for u,v in ringpts(y,.341,rad,24)],r,mat,5,True)
        for u,v in ringpts(y,.341,.29,6):
            rod((0,y,.341),(0,u,v),.006,'alu',4)
        rod((-.069,y,.341),(.069,y,.341),.034,'iron',8,caps=True)
    a=(0,.19,.82);b=(0,-.008,.291);c=(0,-.408,.743);d=(0,.552,.341)
    line([d,a,b,d],.024,m,7)
    line([a,c,b],.031,m,6)
    line([(0,-.552,.341),(0,-.331,.992),(.051,-.352,1.076)],.022,'steel',7)
    rod((-.264,-.352,1.076),(.264,-.352,1.076),.016,'steel',6)
    for i in (-1,1):
        line([(i*.195,-.352,1.076),(i*.264,-.352,1.076),(i*.267,-.266,1.084)],.024,'rubber',6)
        box(i*.142,.019+.1*i,.315,.119,.063,.031,'black')
        rod((i*.103,0,.307),(i*.098,.019+.1*i,.315),.014,'steel',6)
    for u,v in [(0,-.52),(0,.198)]:
        rod((0,v,.43),(0,v,.829),.018,'alu',6)
    ball(0,.198,.858,(.102,.156,.04),'black',10,5)
    if tone==0:
        box(0,-.566,.736,.326,.265,.044,'iron')
        for i in [-1,1]:
            for x in span(-.158,.158,7):rod((x,-.562+i*.121,.751),(x,-.562+i*.142,.901),.009,'iron',5)
            box(0,-.562+i*.142,.901,.332,.018,.017,'iron')
def car(x,y,a,z=.015,s=1.,tone=None):
    q=rng.choice([0,0,0,1,1,1,2,3,5,6,6,7,7,4]) if tone is None else tone
    suv=rng.random()<.263
    instance(asset('城市车辆 · '+str(q)+('高' if suv else '低'),lambda:sedan(q,suv)),'小客车',x,y,z,a,s)
def bike(x,y,a,z=.012,tone=None):
    q=rng.randint(0,3) if tone is None else tone
    instance(asset('单车 · '+str(q),lambda:cycle(q)),'自行车',x,y,z,a,rng.uniform(.911,1.057))

def perimeter_fence(points,posts=3.229,style='stone'):
    for a,b in zip(points,points[1:]):
        with edge(a,b) as L:
            n=round(L/posts)
            if n<1:n=1
            h=2.18 if style=='stone' else 2.033
            box(L*.5,0,.267,L,.298,.634,'brick' if style=='stone' else 'sandstone')
            box(L*.5,0,.588,L,.34,.114,'cap')
            for t in span(0,L,n+1):
                box(t,0,h*.5,.356,.36,h,style)
                box(t,0,h+.074,.481,.466,.159,'cap')
                box(t,0,.423,.504,.502,.914,'granite')
            for t in [.716,1.789,1.982]:box(L*.5,0,t,L,.066,.058,'rail')
            for x in bays(0,L,round(L/.182)):box(x,0,1.381,.029,.031,1.467,'iron')
def edges():
    group('09 小品与设施/围栏与出入口')
    part('主校区 · 金属栏杆与砖柱')
    perimeter_fence([(-115.73,14.785),(-53.817,15.826),(-29.492,16.088)])
    perimeter_fence([(34.472,16.633),(113.601,17.314),(272.396,18.415)])
    perimeter_fence([(272.396,18.415),(201.368,206.121)])
    perimeter_fence([(195.586,218.493),(190.664,224.709),(176.561,239.714),(42.454,240.129),(-134.861,237.664)],style='rose')
    part('西片区 · 围栏与绿带边界')
    perimeter_fence([(-232.804,13.082),(-218.377,13.266)])
    perimeter_fence([(-186.011,13.625),(-134.11,14.361)])
    perimeter_fence([(-232.804,13.082),(-234.729,237.363),(-134.889,237.667)],style='rose')
    part('侧门 · 出入路缘')
    with local(198.391,212.181,0,-1.083):
        for side in [-1,1]:
            box(5.751*side,0,1.519,1.276,1.428,3.087,'brick')
            box(5.751*side,0,3.119,1.405,1.586,.211,'cap')
            box(5.752*side,.729,1.731,.846,.062,1.691,'granite')
            for j in range(8):
                x=side*(4.066+.141*j)
                beam((x,0,.153),(x-side*.141,0,1.584),.062,'steel')
                beam((x,0,.155),(x+side*.141,0,1.584),.062,'steel')
                ball(x,0,.105,.083,'rubber',6,4)
        rect(-11.135,-4.73,-6.553,.142,.083,3.207,'brick')
        rect(-11.723,-5.149,-6.024,.584,3.157,3.495,'wall')
        box(-8.83,.15,1.889,3.772,.134,1.572,'glassG')
        box(-6.472,-2.383,1.889,.173,3.938,1.552,'glassP')
        box(-6.536,-2.421,1.121,.315,4.144,.129,'coping')
        for j in [-1,0,1]:box(-6.403,-2.423+1.098*j,1.855,.061,.074,1.611,'alu')
    for x in [-132.874,-117.141]:
        box(x,14.689,1.777,1.748,1.834,3.669,'brick')
        box(x,14.689,3.561,1.966,2.014,.327,'stone')
    for x in [-214.452,-189.712]:
        box(x,14.004,1.841,2.726,1.574,3.736,'stone')
        box(x,14.004,3.717,2.897,1.601,.228,'cap')
    part('校门 · 车行分隔桩')
    for x in [-16.237,-12.388,-7.61,-2.816,2.27,7.342,12.184,17.118,20.556]:
        instance(asset('不锈钢路桩',bollard),'路桩',x,12.442,.073,0,.836)
def north_services():
    group('05 生活区/北侧服务带')
    # Low sheds immediately behind the dormitory buildings. Only the roofs are clearly seen.
    for i,(x,y,a,w,d,z) in enumerate([(-109.361,234.925,.0091,131.647,5.581,3.638),(57.849,238.267,.0021,30.,2.671,2.912),(113.795,238.334,-.004,24.03,2.551,3.192),(142.32,238.499,-.003,11.156,2.364,3.211)]):
        with local(x,y,0,a):
            part('服务带 · '+str(i+1))
            box(w*.5,0,.024,w+.313,d+.427,.276,'granite')
            box(w*.5,d*.5-.363,z*.46,w,.512,z*.92,'brick')
            for k,x in enumerate(span(0,w,max(3,round(w/5.957)+1))):
                for j in [-1,1]:
                    box(x,(d*.5-.343)*j,z*.5,.212,.218,z,'wall')
                box(x,0,z-.212,.134,d+.135,.245,'steel')
                if i==0 and k in [0,1,7,8,9,10,18,21]:
                    box(x+.049,0,z*.459,.134,d-.27,z*.928,'brick')
            for j in (-1,1):
                box(w*.5,j*(d*.5-.281),z-.208,w+.213,.225,.36,'rose')
            flat_roof(w*.5,0,z-.211,w+.529,d+.192,.251,'cap','roofLight')
            for t in span(0,w,round(w/3.5)+1):box(t,0,z+.067,.031,d,.071,'gutter')
    part('铺地与车位')
    rect(-132.224,228.787,36.817,235.962,-.084,.069,'yard')
    for x in span(-104.717,15.212,48):panel(x-.037,228.85,x+.037,233.317,.087,'softLine')
    for x in [-102.06,-82.306,-72.176,-48.218,-43.07,-33.024,-17.539,7.789,12.985]:
        car(x,231.119,.009,.071,.933)
    for x in (-89.21,-60.391,-20.682,-5.016):
        for j in range(9):bike(x+j*.57,233.629,.091+rng.uniform(-.16,.16),.161)
def fieldwork():
    group('07 运动区/田径场')
    part('投掷圈与扇形落地区')
    x=231.927;y=99.823
    poly(Polygon(arc(x,y,27.45,pi*.897,pi*1.095,28)+[(x,y)]),-.039,'pitchL')
    tube(x,y,-.081,.058,1.672,'cap',44)
    tube(x,y,.047,.063,1.404,'gutter',44)
    circle(x,y,1.39,.076,.076,'whiteLine',50)
    ribbon(arc(x,y,1.446,pi-.466,pi+.466,22),.135,.143,'whiteLine')
    for a in (pi*.897,pi*1.095):
        ribbon([(x+r*cos(a),y+r*sin(a)) for r in (1.631,22.389)],.067,.021,'softLine')
    ribbon(arc(x,y,21.39,pi*.897,pi*1.095,26),.067,.023,'softLine')
def public_space():
    group('09 小品与设施/路灯与座椅')
    lamps=street_light()
    for a,b,n,direction in [
        ((56.198,78.6),(55.33,156.618),6,pi/2),((40.813,69.328),(96.243,69.422),4,.012),
        ((45.941,176.699),(45.811,219.713),3,-pi/2),((103.256,170.659),(103.055,231.224),5,-pi/2),
        ((-71.36,177.22),(11.43,176.999),5,pi),((-124.86,219.837),(42.084,222.974),10,pi),
        ((-129.692,38.694),(-129.743,208.124),10,pi/2),((-227.661,29.163),(-138.591,29.213),5,pi),
        ((-118.609,29.661),(-51.335,30.001),5,0),((-69.81,184.811),(-69.598,218.123),3,pi/2),
        ((-224.687,42.689),(-224.704,172.814),7,pi/2),((-185.257,178.313),(-140.441,178.646),3,pi)]:
        for t in span(0,1,n):
            x=a[0]*(1-t)+b[0]*t;y=a[1]*(1-t)+b[1]*t
            p=Point(x,y)
            if structures.distance(p)<.391 or drive.distance(p)<.067:continue
            instance(lamps,'校园灯',x,y,-.048,direction)
    for i,(x,y,a) in enumerate([(-105.132,87.764,1.02),(-107.581,84.756,1.026),(-94.38,91.581,-2.34),(-87.854,94.702,-2.341),
        (-53.114,119.083,-.661),(-54.982,120.379,-.651),(-80.815,79.325,1.774),(-61.531,92.157,-.178),
        (-120.217,89.332,2.715),(-116.256,98.82,.427),(-44.622,108.734,-1.3),(-45.45,105.383,-1.111),
        (26.412,146.751,0),(22.303,146.751,0),(34.823,146.751,0),(35.91,132.382,-pi/2),
        (-10.353,109.333,0),(1.132,109.237,0),(10.897,109.234,0),(-31.371,172.165,-.069),
        (-27.531,172.152,-.044),(43.53,92.853,pi/2),(57.621,121.914,pi/2),(57.643,125.886,pi/2)]):
        z=.199 if paths.distance(Point(x,y))<.07 else (.175 if 12<=i<16 else .076 if pavings.distance(Point(x,y))<.1 else .011 if i in (4,5,8,9,10,11) else -.071)
        instance(asset('花台长椅',bench),'长椅',x,y,z,a)
        if not i%3:instance(asset('分类垃圾桶',waste),'果皮箱',x-1.736*cos(a),y-1.736*sin(a),z,a,.965)
    for x,y,a in [(-23.465,56.533,.816),(31.365,64.525,.27),(-121.665,108.823,.492),(104.63,142.913,-pi/2),(62.837,164.761,pi),(141.423,197.826,.12),(-82.173,185.255,-pi/2)]:
        instance(asset('分类垃圾桶',waste),'果皮箱',x,y,.042,a)
def build():
    edges();north_services();fieldwork();public_space()
