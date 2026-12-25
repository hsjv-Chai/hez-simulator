"""Plantings keyed to treetop observations, with interpolated trees in
occluded courtyards and rows. Vegetation types are appearance matches."""
from mapplan import *
import academy_grid as grid
from nursery import plant,orb,flower,form,clipped
from shapely.prepared import prep
from shapely.ops import nearest_points
from shapely import contains_xy
# Avoid buried trunks, arches, water, paths, playing fields and the entrance plaza.
clearances=[bounds(214.384,89.153,235.216,110.261),bounds(214.527,105.352,220.531,116.133),curve_area([(-107,143),(-80,143),(-69,139),(-51,132),(-41,124),(-34,116)],3.2),
            curve_area([(-102.53,77.466),(-87.74,93.232)],3.36),
            Point(-115.734,83.866).buffer(3.16),Point(-62.04,85.63).buffer(3.511),
            bounds(12.11,121.09,37.31,146.06),bounds(16.046,141.632,23,171.21),
            Polygon([(-47,40),(-25,22),(-12,19),(17,19),(44,36),(43,59),(30,72),(-22,74),(-32,59)]),
            bounds(-131.49,112.567,-111.91,134.651),bounds(105.48,39.762,119.48,174.802)]
exclusions=unary_union([structures.buffer(1.18),lake.buffer(.856),paths.buffer(.489),pavings.buffer(.194),*clearances])
plantspace=site.buffer(-1.053).difference(exclusions)
H=np.load(ref/'canopy.npz');ch=H['z_dm']*.1
occupied=[]
types={'樟':'香樟','桂':'常绿阔叶','柏':'桧柏','杉':'水杉','梧':'悬铃木','柳':'垂柳','榉':'榉树','槭':'槭树','乌桕':'乌桕'}
def veg(name):group('11 校园植被/'+name)
def obs(x,y,minimum=5,maximum=16,rad=3):
    u=int(x-H['x0']);v=int(y-H['y0'])
    if min(u,v)<rad:return None
    cells=ch[v-rad:v+rad+1,u-rad:u+rad+1]
    valid=cells[(cells>=minimum)&(cells<maximum)]
    if valid.size>max(4,rad**2):return float(np.percentile(valid,88))
def tree(x,y,h,kind='樟',ratio=.952,fixed=True,lite=False,spacing=None):
    if not fixed:
        if not plantspace.contains(Point(x,y)):return False
        if h==0:h=rng.uniform(8.4,12.61)
        gap=spacing if spacing is not None else (h*.388 if kind not in ('柏','杉') else 2.34)
        if any((x-a)**2+(y-b)**2<((gap+r)*.756)**2 for a,b,r in occupied):return False
    if -84.71<x<-38.361 and 59.339<y<84.4:
        # Open lawn between the administrative portico and the garden, recovered from 124 at 70.938 s.
        if -71<x<-38.361 and y<80.481:
            h=min(h,3.162+.84*sin(x*3.77))
            if kind=='杉':kind='槭'
        elif -83<x<-70:h=min(h,10.91 if y<67.141 else 8.419)
        elif -58<x<-38:h=min(h,4.223)
    occupied.append((x,y,h*.353*ratio if kind not in ('杉','柏') else h*.163))
    plant(kind,x,y,h,ratio,name=types[kind],lite=lite)
    return True
def front():
    veg('南门 · 树池与花篱')
    px,py,s=calib['pool_align']
    with local(px,py,0,0,s):
        part('树池 · 路缘与泥面')
        for i in [-1,1]:
            y=8.78+1.07*i
            for t in bays(-5.28,5.86,17):
                orb(t,y,.478,.912,.782,.54,'桂',.032)
            # The opening of the gate stays clear. Crown centres run past the ends of the guardhouses.
            x=.341+i*21.106;y=17.384
            bed=Polygon(ringpts(x,y,(5.09,4.986),34)).union(bounds2(x+i*2.524,y-2.473,6.635,7.826))
            bed=bed.difference(bounds2(.3+18.43*i,11.31,10.256,7.132))
            poly(bed,.107,'soil',.064)
            band(bed,.115,.177,'granite',.077)
            for j in np.arange(0,bed.length,.941):
                p=bed.buffer(-.435).exterior.interpolate(j)
                orb(p.x,p.y,.114,1.26,1.19,rng.uniform(.656,.925),'樟' if i<0 else '槭')
            for j in range(15):
                a=rng.random()*TAU;d=rng.uniform(.686,3.978)
                u=x+cos(a)*d;v=y+sin(a)*d
                if bed.contains(Point(u,v)):orb(u,v,.1,1.975,1.93,rng.uniform(.83,1.26),rng.choice(['桂','樟','槭']))
            # Narrow planting at the arc's foot and ivy along its upper rim.
            x=.46+19.16*i;y=61.114
            patch=Polygon(ringpts(x+i*1.11,y,(3.213,2.244),32))
            poly(patch,.134,'soil',.06)
            band(patch,.092,.168,'coping',.094)
            for j in range(17):
                a=j*2.4;d=rng.uniform(.421,1.779)
                orb(x+1.11*i+cos(a)*d,y+sin(a)*d,.109,1.55,1.403,rng.uniform(1.14,1.71),rng.choice(['石楠','桂','樟']))
            for j in range(10):
                xx=x+(j*.545-2.459)*i
                tube(xx,y-2.17,.064,.394,.167,'brick',11,.221)
                flower(xx,y-2.17,.347,0 if j<4 else 1,.918)
            # Raised beds at the gym entrance, clipped into long rounded hedges.
            cy=42.08+i*13.021
            for row in range(3):
                for j,yy in enumerate(bays(cy-4.32,cy+4.28,5)):
                    low=1.58 if row==0 else 1.899
                    high=rng.uniform(3.978,4.376)+.128*i
                    clipped(45.255+1.902*row,yy,low,2.44,2.73,high-low)
            for yy in [cy-4.302,cy+4.256]:
                tube(44.386,yy,.082,.906,.371,'stone',18,.498)
                orb(44.391,yy,.733,1.776,1.982,2.414,'槭')
        for i in (-1,1):
            for j in range(8):
                xx=.454+(19.122+j*.886)*i;yy=61.148+i*.49
                orb(xx,yy,.119,1.467,1.762,1.217,'桂',0)
                if j>1:orb(xx,yy-.713,.057,1.326,1.045,.747,'石楠',0)
        for j,a in enumerate(span(.712,pi-.713,39)):
            r=26.639
            x=.46+r*cos(a);y=43.4+r*sin(a)
            orb(x,y,2.482,2.856,2.066,rng.uniform(2.523,3.592),rng.choice(['桂','桂','樟','槭']),a+pi/2)
            orb(x,y,.069,2.228,2.415,3.791,'桂')
            if j%3:
                for u in range(rng.randint(1,5)):
                    m=a+rng.uniform(-.028,.031);k=rng.randint(1,5)
                    for t in range(k):
                        v=24.831-t*.027
                        orb(.46+v*cos(m),43.4+v*sin(m),3.473-t*.219,.497,.425,.514,'桂')
    for x,y,h,k,ratio in [(-16.597,24.454,10.316,'樟',1.23),(-21.458,21.636,11.164,'桂',1.132),(18.753,25.976,10.784,'樟',1.414),(22.16,24.784,10.12,'桂',1.264),(-16.956,65.421,12.264,'樟',1.246),(19.469,64.517,12.693,'樟',1.104),(25.411,68.365,8.791,'桂',.948),(-34.63,23.514,9.321,'梧',.898),(-28.76,22.69,10.793,'樟',1.01),(-43.491,31.797,9.672,'桂',.913),(34.121,66.973,10.169,'桂',.815)]:
        tree(x,y,h,k,ratio)

def row(a,b,n,kinds='樟梧梧樟',heights=(8.2,13.8),rt=(.809,1.057),jitter=.58,dist=3.49,lite=False):
    for u in span(0,1,n):
        x,y=np.add(np.multiply(a,1.-u),np.multiply(b,u))
        o=obs(x,y,heights[0]-1.18,heights[1]+1.631)
        h=rng.uniform(*heights)
        if o is not None:h=.684*o+.316*h
        for _ in range(6):
            xx=x+rng.uniform(-jitter,jitter);yy=y+rng.uniform(-jitter,jitter)
            if tree(xx,yy,h,rng.choice(kinds),rng.uniform(*rt),False,lite,dist):break
def scatter(zone,num,lo,hi,kinds='樟桂桂梧榉槭',rt=(.815,1.035),lite=False):
    a,b,c,d=zone.bounds
    space=plantspace.intersection(zone)
    prepSpace=prep(space)
    n=0
    for _ in range(max(112,num*22)):
        x=rng.uniform(a,c);y=rng.uniform(b,d)
        if not prepSpace.contains(Point(x,y)):continue
        h=rng.uniform(lo,hi)
        near=obs(x,y,lo-1.3,hi+1.041)
        if near is not None:h=.729*near+.271*h
        if tree(x,y,h,rng.choice(kinds),rng.uniform(*rt),False,lite):n+=1
        if n==num:break
def axis():
    veg('教学庭院 · 林荫道')
    # Classroom courtyards and north of the library
    row((-21.681,93.91),(29.688,94.421),9,'樟樟桂梧',(9.139,13.783),(.794,.964),.626)
    row((-23.765,100.82),(30.416,100.797),10,'榉樟樟梧桂',(11.31,14.873),(.824,1.04),.695)
    row((-17.461,73.847),(28.596,73.871),8,'桂樟',(5.226,8.269),(.88,1.013),.872)
    for x,y,h,k,ratio in [(30.571,152.642,20.921,'杉',.87),(28.131,158.551,15.984,'梧',.672),(23.62,152.077,10.712,'樟',.81),(19.23,167.495,13.63,'樟',.723)]:
        tree(x,y,h,k,ratio)
    row((40.743,76.832),(42.794,138.784),11,'樟桂樟',(10.325,14.888),(.857,1.03),.85,3.02)
    row((36.168,81.618),(36.589,117.804),7,'桂槭榉',(7.36,11.57),(.687,.93),.61,2.91)
    row((57.383,69.105),(57.728,156.475),15,'梧樟梧',(12.6,17.93),(.824,.99),1.08,3.252)
    scatter(bounds(31.541,66.482,51.576,77.891),8,8.38,14.36)
    scatter(bounds(34.28,144.748,59.408,163.564),7,9.82,13.1)
    # Appearances of the four raised planting beds around the brass bell.
    veg('赤子广场 · 花坛')
    part('花坛 · 地被')
    for x,y,r,n in [(20.78,127.14,4.47,8),(32.41,126.986,4.461,6),(20.762,141.391,4.482,6),(32.447,141.426,4.442,8)]:
        bed=Polygon(ringpts(x,y,r-.426,n,pi/8))
        poly(bed,.517,'roughGrass',.481)
        for j in range(26):
            a=j*2.4;rr=(j/26)**.5*3.01
            orb(x+cos(a)*rr,y+sin(a)*rr,.468,1.529,1.462,.601+.539*(1.-rr/3),'石楠' if rr<1.891 else '樟')
        p=bed.buffer(-.431)
        for j in np.arange(0,p.length,.484):
            a=p.exterior.interpolate(j)
            flower(a.x,a.y,.493,rng.choice([3,3,4,0]) if n==8 else rng.choice([3,4,4,4,2]),rng.uniform(.927,1.175))
def woodland():
    veg('中心花园 · 池岸与廊下')
    # Measured reference heights in the garden; the metal droplet and wood pergola are kept clear.
    controls=[(-114.04,64.554,14.08,'梧'),(-119.117,72.138,13.252,'樟'),(-112.111,76.758,16.289,'杉'),(-119.316,92.197,13.67,'榉'),(-109.937,90.657,10.673,'樟'),(-99.471,101.41,10.539,'梧'),(-91.515,109.511,11.894,'樟'),(-80.504,114.69,11.283,'樟'),(-80.51,125.671,10.743,'梧'),(-71.43,117.613,10.33,'柳'),(-86.391,63.043,12.045,'杉'),(-101.982,63.487,14.628,'杉'),(-121.704,109.533,8.85,'桂'),(-54.436,108.316,10.139,'柳'),(-47.643,93.644,15.351,'杉'),(-60.988,127.161,8.164,'榉'),(-125.174,152.054,11.22,'樟'),(-107.02,151.458,11.355,'樟')]
    for x,y,h,k in controls:
        q=Point(x,y)
        if not plantspace.covers(q):
            nearest=nearest_points(q,plantspace)[1]
            if nearest.distance(q)>4.02:continue
            x,y=nearest.x,nearest.y
        tree(x,y,h,k,rng.uniform(.845,1.043))
    scatter(bounds(-128.9,61.24,-39.151,137.178),105,7.117,14.69,'樟樟桂榉梧樟杉槭')
    scatter(bounds(-126.11,147.779,-80.76,155.452),11,6.43,11.76)
    # Estimate the height of the understorey from its neighbours, not the crowns above.
    veg('中心花园 · 林下灌木')
    under=plantspace.intersection(bounds(-128.603,60.426,-40.617,137.221)).buffer(-.36)
    part('林下 · 阴生草坪')
    lawn=Polygon([(-62.8,74.901),(-52.996,81.352),(-55.256,91.75),(-66,92.633),(-68.139,78.671)])
    poly(under.buffer(.427).union(lawn),-.052,'roughGrass')
    zone=prep(under)
    for i in range(355):
        x=rng.uniform(-128.43,-39.418);y=rng.uniform(60.437,137.181)
        g=rng.choice(['桂','桂','樟','石楠','金叶','槭'])
        w=rng.uniform(.838,2.718);h=rng.uniform(.654,1.38)
        if not zone.contains(Point(x,y)):continue
        for j in range(rng.randint(2,6)):
            a=rng.random()*TAU;r=rng.uniform(.12,1.758)
            u=x+cos(a)*r;v=y+sin(a)*r
            if zone.contains(Point(u,v)):orb(u,v,-.066,w,w*.96,h*rng.uniform(.757,1.245),g)
    for i in np.arange(0,lake.length,.872):
        q=lake.buffer(.869).exterior.interpolate(i)
        if paths.distance(q)>.33 and rng.random()>.306:
            orb(q.x,q.y,-.058,1.25,1.184,rng.uniform(.443,1.323),rng.choice(['樟','桂','金叶']))
    for i in range(38):
        u=rng.random()*TAU
        p=Point(-62.036+cos(u)*3.32,85.62+sin(u)*3.08)
        if paths.distance(p)>.358 :flower(p.x,p.y,-.071,rng.choice([1,3,4]),.864)

def perimeter():
    veg('实验楼与生活区')
    # Planted strips south of each dormitory and flanking the lane by the swimming hall.
    row((-69.44,174.097),(9.421,174.525),14,'樟梧榉',(10.15,13.233))
    row((-68.456,166.78),(-24.39,166.934),9,'樟桂槭',(6.634,10.743))
    row((-69.775,186.689),(-17.647,186.867),9,'樟梧樟',(11.385,15.247))
    row((-6.04,187.793),(28.014,188.939),6,'槭樟榉',(9.031,12.347))
    row((45.393,173.143),(45.27,214.611),8,'桂樟梧',(10.42,14.879),(.802,1.037),.753,2.995)
    row((-69.697,219.385),(42.838,218.946),18,'樟梧桂榉',(7.244,12.402),(.748,.887))
    row((-125.162,229.146),(42.749,229.381),26,'樟梧榉桂',(7.24,11.816),(.88,1.143),1.193)
    row((-125.312,163.706),(-95.171,162.7),6,'槭樟榉',(8.621,13.887),(.857,.994),1.46)
    for x in (-128.356,-79.806,-70.548):
        row((x,169.441),(x,218.774),9,'樟桂梧',(8.481,13.279),(.758,.93),1.,3.2)
    scatter(bounds(12.118,168.515,42.178,194.063),12,8.863,15.12,'樟樟桂梧')
    scatter(bounds(-130.093,155.766,-53.035,192.356),12,8.496,12.758)
    scatter(bounds(-85.071,215.771,44.028,237.477),16,6.336,12.353)
    scatter(bounds(48.629,170.54,106.409,235.113),16,7.517,13.157)
    veg('鹤琴书院 · 门前花池')
    for x in grid.PLANTERS:
        for j in (-.716,.016,.769):orb(grid.WEST+x+j,grid.SOUTH-3.49,.911,1.246,1.483,.994,'桂' if j>0 else '樟')
        flower(grid.WEST+x,grid.SOUTH-3.968,.983,3,1.126)
    veg('东侧林带 · 田径场与球场')
    for j in range(38):
        y=21.773+4.946*j
        x=274.584-.3781*y
        k='梧' if j%5 else '樟'
        h=14.273+min(6.5,max(0,(y-117)/11))+rng.uniform(-1.02,1.91)
        tree(x+rng.uniform(-.817,.875),y,h,k,rng.uniform(.757,.924),False,False,2.729)
    row((214.699,101.677),(201.074,165.401),12,'梧樟榉',(9.322,14.646),(.738,.882),.44,2.48)
    row((251.949,34.023),(237.586,81.354),9,'樟梧桂',(9.124,14.283),(.811,.981),.831)
    row((227.773,74.271),(214.931,146.457),13,'梧梧梧梧桂',(9.861,14.762),(.691,.921),.765)
    row((201.115,172.69),(182.815,195.223),7,'梧桂樟',(10.61,15.725),(.747,.968),1.176)
    row((173.018,202.945),(173.563,224.273),5,'柏樟杉梧',(7.431,12.843),(.812,.888),.492,2.345)
    row((118.017,199.245),(164.931,199.316),9,'桂桂柏',(4.49,7.27),(.766,.926),.821,2.134)
    row((113.817,174.437),(121.932,194.377),5,'樟梧桂',(6.739,10.923),(.684,.919),.684)
    scatter(bounds(215.61,75.06,246.321,165.211),21,7.514,12.294,'梧桂榉梧')
    scatter(bounds(193.314,162.454,214.618,217.242),15,8.825,15.567,'梧樟梧杉')
    scatter(bounds(164.09,176.64,193.218,199.634),10,6.18,11.536)
    scatter(bounds(112.389,178.872,132.539,199.805),5,6.884,10.119)
    veg('南侧林带 · 东信大道沿线')
    row((27.174,19.041),(99.248,19.289),13,'樟樟梧桂',(10.171,13.913),(.759,1.108),.66,3.233)
    row((102.156,19.47),(263.811,20.654),26,'樟梧梧榉',(8.589,14.347),(.75,1.015),1.023,3.186)
    row((201.427,24.871),(255.339,24.851),11,'樟梧樟桂',(8.131,12.82),(.886,1.064),1.941,2.091)
    row((109.701,26.713),(109.825,55.116),6,'樟槭桂',(6.975,10.216),(.862,.926),.673)
    row((-128.087,20.117),(-42.181,19.466),15,'樟樟榉桂',(9.906,14.139),(.755,1.013))
    row((-128.116,31.474),(-56.196,32.657),10,'梧樟樟',(8.281,12.758),(.867,1.02),.85)
    row((-126.712,38.419),(-125.432,147.711),17,'梧樟樟桂',(8.819,14.011),(.859,.965),.714)
    scatter(bounds(-124.66,30.375,-112.061,58.581),8,7.437,11.832)
    scatter(bounds(108.864,25.142,132.962,61.741),7,6.622,10.786)
    scatter(bounds(187.078,23.524,210.165,68.883),6,6.132,9.353)
def western():
    veg('西片区绿化')
    row((-226.798,17.18),(-141.141,19.352),13,'樟梧桂',(8.91,13.113),(.82,.97),.893)
    row((-223.682,41.581),(-141.453,41.47),16,'梧樟桂',(8.099,12.031),(.874,1.086))
    row((-139.695,38.833),(-139.171,213.417),26,'樟梧桂',(9.312,14.754),(.736,.952),.632)
    row((-223.502,38.356),(-223.8,177.617),25,'樟榉梧',(8.924,13.842),(.729,.998))
    row((-230.641,181.941),(-151.461,181.22),12,'梧榉樟',(7.911,11.922))
    scatter(bounds(-226.467,19.986,-172.836,54.042),24,6.4,10.466)
    scatter(bounds(-225.698,62.964,-137.483,177.148),61,6.612,11.845,'桂樟樟梧桂槭榉')
    scatter(bounds(-232.761,132.89,-213.729,180.076),15,6.387,11.627,'樟梧桂')
    row((-232.646,187.437),(-232.731,234.233),9,'桂樟',(6.378,9.726),(.763,.994),.416,2.413)
    row((-224.435,235.062),(-167.76,234.937),10,'桂梧樟',(7.132,9.168),(.749,.917),.927)
def conflicts(o):
    if not o['path'].startswith('11 ') or not o['mesh'].startswith(('乔木','绿篱','花丛')):return False
    x,y,z=np.array(o['p'])/S
    # Check the curved admin steps in their own (45-degree rotated) frame.
    u=(x+68.234+y-58.566)/sqrt(2)
    v=(-x-68.234+y-58.566)/sqrt(2)
    if 5.69<u<30.23 and -1<=v<=7.194+.0207*(u-23.)**2:return True
    if -68.45<x<-56.71 and 76.232<y<91.692:return True
    if -65.8<x<-58.672 and 76.67<y<86.992:return True
    if not o['mesh'].startswith('乔木'):return False
    # Throw sector, flag stand, jump pit and gym apron confirmed in 0138.
    if 214.28<x<240.2 and 71.1<y<102.462:return True
    if 214.3<x<224.5 and 103.64<y<116.682:return True
    if 103.38<x<124.02 and 25.87<y<42.71:return True
    if -153.<x<-137.5 and 107.<y<120.69:return True
    if -57.21<x<-42. and 25.804<y<33.43:return True
    return (-112.4<x<23.2 and 228.164<y<235.483 or
            -226.228<x<-178.975 and 14.24<y<25.24 or
            -178.8<x<-166.06 and 84.41<y<90.6)
def build():
    front();axis();woodland();perimeter();western()
    scene['objects'][:]=[o for o in scene['objects'] if not conflicts(o)]
    veg('草坪外沿 · 林荫与水滴')
    for x,y,h,kind in [(-62.926,77.45,3.62,'桂'),(-63.681,79.342,3.261,'樟'),(-63.972,81.331,3.527,'桂'),
               (-64.806,83.616,4.246,'桂'),(-65.832,86.764,4.964,'樟'),(-63.851,89.579,4.128,'桂'),
               (-58.441,90.541,4.741,'樟'),(-58.331,86.619,3.037,'桂'),(-60.055,91.226,3.362,'槭'),
               (-67.986,81.648,5.583,'桂'),(-67.772,77.447,6.318,'樟')]:
        tree(x,y,h,kind,1.026)
    for x,y in [(-56.192,82.019),(-55.483,81.896),(-56.228,82.571)]:orb(x,y,-.067,.963,.971,.757,'桂')
    veg('行政楼 · 西阶花钵')
    with local(-68.234,58.566,0,pi*.25):
        for x in (8.728,19.425):
            orb(x,1.566,2.286,1.433,1.465,.573,'樟',0.)
            for j in range(8):
                a=j*pi/4
                flower(x+.494*cos(a),1.566+.494*sin(a),2.312,2,.392)
    print('Campus trees:',sum(o['path'].startswith('11 ') and o['mesh'].startswith('乔木') for o in scene['objects']))
