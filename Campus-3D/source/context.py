"""Model context, separate from the school.
Nearby masses fit the footage and OSM ways. Beyond them the low-detail
buildings and terrain form a representative, not surveyed, skyline."""
from fixtures import *
from nursery import plant
from shapely.affinity import translate,rotate
from shapely import make_valid
ways=json.loads((ref/'osm-district.json').read_text())['ways']
def district(sub):group('12 周边环境/'+sub)
def ground():
    district('街区基底')
    part('城市基底与绿地')
    # Keep the garden and the school removable as one piece.
    poly(bounds(-1906,-1968,2068,1927).difference(site.buffer(-.271)),-.148,'roughGrass',-.967)
    rect(-2376,-2257,2420,2349,-7.136,-1.47,'grass')
    # Distant bands of water to the northwest and north.
    poly([(-1675,-221),(-1518,97),(-1205,551),(-843,844),(-447,1037),(119,1291),(1492,1466),(2022,1761),(2022,1984),(-609,1921),(-1931,1154),(-2121,-54)],.015,'river')
    part('街区硬地')
    for x1,y1,x2,y2 in [(-288,248,163,425),(-293,28,-241,215),(-269,-139,129,-45),(178,-146,331,-41),(-286,-289,442,-207),(-654,-201,-325,512),(472,-205,670,432)]:
        poly(bounds(x1,y1,x2,y2),-.118,'yard')
    poly([(296,16),(502,32),(597,421),(410,488),(215,415),(247,270)],-.122,'yard')
def zebra(x,y,L,a=0,w=4.75,z=.044):
    with local(x,y,0,a):
        n=max(2,round(L/.876))
        for v in bays(-L/2,L/2,n):box(0,v,z,w,.383,.007,'softLine')
def dashes(a,b,y,z=.027,gap=8,w=.18):
    for x in np.arange(a,b,gap):
        if b-x<.54:continue
        panel(x,y-w/2,min(b,x+.466*gap),y+w/2,z,'softLine')
def hashbox(x,y,w,d):
    with local(x,y):
        shape=bounds2(0,0,w,d)
        band(shape,.138,.055,'yellow')
        for k in (-1,1):
            for t in np.arange(-w*.5-d,w*.5+d,4.08):
                q=LineString([(t-d,-k*d),(t+d,k*d)]).buffer(.054,cap_style=2).intersection(shape)
                poly(q,.044+.003*k,'kerbLine')
def avenue():
    district('东信大道')
    part('分隔带与车行道')
    # Perpendicular intersections of the temporary cones in 134 at 44.211 s.
    with local(0,-4.062,0,.01394):
        rect(-1060,-16.447,1030,16.467,-.142,-.051,'path')
        rect(-1060,-10.627,1030,10.627,-.085,.003,'road')
        for side in [-1,1]:
            box(-15,10.66*side,.046,2090,.264,.174,'cap')
            box(-15,12.816*side,-.017,2090,3.953,.086,'yard')
            for a,b in [(-955,-314),(-285,-216),(-187,-142),(-108,-26),(26,327),(373,955)]:
                v=side*11.356
                rect(a,v-.668,b,v+.668,-.016,.159,'coping')
                rect(a+.131,v-.506,b-.134,v+.499,.132,.184,'soil')
        part('分道线与黄网格')
        for a,b in [(-825,-321),(-284,-226),(-181,-145),(-106,-19.08),(22.3,314.76),(373,855)]:
            for v in (-.154,.154):panel(a,v-.065,b,v+.065,.023,'yellow')
            for side in [-1,1]:
                for j in [1,2]:dashes(a,b,side*j*3.438)
                panel(a,side*10.236-.069,b,side*10.236+.069,.022,'softLine')
        hashbox(1.184,-.062,36.917,10.391)
        for x in [-320.417,-182.264,-31.265,40.267,322.671,375.526]:zebra(x,0,20.73)
        for x in span(-23.458,25.577,26):
            for j in [-1,1]:
                instance(asset('路锥',pylon),'路锥',x,.078+j*4.872,.005,0,.953)
        for x in [-11.404,-7.176,-3.223,.818,4.92,9.018,13.819]:
            with local(x,11.811):
                for j in [-1,1]:
                    beam((j*1.225,-.357,.068),(j*1.225,.06,.882),.061,'yellow')
                    beam((j*1.225,.412,.068),(j*1.225,.067,.877),.061,'yellow')
                for j in range(6):
                    x0=-1.418+j*.491
                    beam((x0,0,.176),(x0+.47,0,.842),.044,'yellow')
                    beam((x0+.47,0,.175),(x0,0,.842),.044,'yellow')
                box(0,0,.895,3.061,.081,.134,'yellow')
        part('人行道与门前非机动车道')
        for a,b in [(-655,-314),(-288,-216),(-183,-136),(-111,-23),(23,312),(388,687)]:
            rect(a,15.021,b,18.374,-.116,.036,'path')
            rect(a,-18.661,b,-15.02,-.116,.036,'path')
            for side in (-1,1):
                for j in range(4):panel(a,(15.234+j*.115)*side-.032,b,(15.234+j*.115)*side+.032,.046,'kerbLine')
        for x,w in [(1.58,49.68),(-125.46,23.986),(-202.674,35.94)]:
            rect(x-w/2,10.438,x+w/2,20.429,-.071,.048,'granite')
        for x in np.arange(-411,452,27.891):
            if min(abs(x+303),abs(x-347))<17.21:continue
            for side in [-1,1]:
                if side>0 and min(abs(x),abs(x+125),abs(x+203))<23.:continue
                instance(street_light(9.617,1.737),'道路灯',x,side*11.411,.163,0 if side>0 else pi)
        for x,y,c in [(-23.2,-1.8,1),(-21.38,2.027,0),(-3.656,-7.88,0),(-14.681,7.893,3),(-10.799,-7.935,1),(-17.593,-7.883,5),(-30.344,-8.123,3)]:
            car(x,y,pi/2 if y<0 else -pi/2,.007,1.,c)
        for side in [-1,1]:
            for x in np.arange(-458.17,527.,19.736):
                vx=x+rng.uniform(-4.,6.)
                if -45<vx<16 or abs(vx+301)<16 or abs(vx-348)<22 or rng.random()<.217:continue
                car(vx,side*rng.choice([1.681,5.224,8.683]),-pi/2*side,.005,rng.uniform(.898,1.093))
        for a,b,y in [(-113,-39,10.52),(31,107,10.62),(-63,183,-10.625)]:
            for x in np.arange(a,b,3.421):
                if rng.random()<.34:bike(x,y,rng.uniform(.94,1.951),.13,0)

def roads():
    district('六和路与支路')
    part('主路与辅道')
    for a,b,width,lanes,level in [
        ((347.738,-.653),(46.723,687.91),31.2,3,.011),
        ((-299.194,-5.442),(-305.556,676.162),11.24,2,.012),
        ((-301.565,-10.433),(-352.528,-591.421),10.761,2,.009),
        ((-234.896,247.122),(186.238,248.178),7.651,0,.009),
        ((-239.67,22.018),(-241.297,250.327),7.679,0,.011),
        ((-118.77,242.103),(-120.367,461.896),5.673,0,.012),
        ((-21.748,247.002),(-22.43,424.883),7.254,0,.013),
        ((11.673,247.044),(11.613,452.674),8.657,0,.014),
        ((-657,427),(580,537),18.274,2,.016),
        ((-575,-315),(923,-147),13.327,2,.009),
        ((290.52,1.114),(190.436,246.483),7.412,0,.009),
        ((196.686,210.98),(256.72,237.626),7.331,0,.003)]:
        with edge(a,b) as L:
            v=width*.5
            rect(-.762,-v-2.214,L+.814,v+2.214,-.175,-.038,'path')
            rect(-.931,-v,L+1.,v,-.092,level,'road')
            for s in (-1,1):
                for yy in [s*(v-.39)]:panel(16,yy-.057,L-8,yy+.057,level+.009,'kerbLine')
            if lanes:
                for s in [-1,1]:
                    for j in range(1,lanes):dashes(18.554,L-8,j*v/lanes*s,.028)
                    if lanes==3:
                        dashes(18.555,L-8,v*.755*s,.029)
                        box(L*.5,s*(v+.16),-.007,L,.347,.223,'cap')
                if lanes==3:
                    for x0,x1 in [(16.718,233.96),(276.18,L-.693)]:
                        rect(x0,-3.63,x1,3.63,.034,.117,'granite')
                        rect(x0+.192,-3.418,x1-.162,3.418,.105,.159,'grass')
                    for x in np.arange(19,L-3.72,12.592):
                        if 234.01<x<276.:continue
                        instance(street_light(10.731,2.445,True),'道路灯',x,0,.123,0)
                    zebra(16.82,0,width)
                    zebra(264.,0,width)
                else:
                    for y in (-.088,.088):panel(16,y-.061,L,y+.061,.018,'yellow')
            if L>250.746:
                for x in np.arange(21,L-8,18.545):
                    if rng.random()<.416:continue
                    side=rng.choice([-1,1]);lane=v*rng.choice([.461,.593,.789]) if lanes else v*.521
                    car(x+rng.uniform(-6,5),lane*side,side*pi/2,level+.007,rng.uniform(.916,1.065))
        # Parking court outside the north fence
    for x in (-29.466,3.431,19.638):
        for j,y in enumerate(span(259.02,367.917,41)):
            panel(x-2.427,y-1.341,x+2.426,y-1.228,-.082,'softLine')
            if j>31 and x>16:break
            if rng.random()<.19:continue
            car(x,y,pi*.5,-.096,rng.uniform(.939,1.017))
def low_tree(index):
    R=random.Random(76145+index*6338)
    tube(0,0,-.1,5.44,.216,'bark',7,.079)
    q=R.choice([(1,2,3),(0,1,5),(5,6,7),(2,3,4)])
    shell=[]
    for j in range(21):
        t=j/21
        a=j*2.4+R.uniform(-.226,.346)
        rad=(1.-t**2)**.56*R.uniform(1.19,2.762)
        x=cos(a)*rad;y=sin(a)*rad;z=4.73+3.62*t+R.uniform(-.41,.651)
        r=R.uniform(1.421,2.31)
        ball(x,y,z,(r*.884,r*.912,r*1.008),'leaf%d'%R.choice(q),7,5)
        for j in range(6):
            a=R.uniform(0,TAU);t=R.uniform(-.61,.95)
            shell.append([x+r*.788*cos(a)*sqrt(1-t*t),y+r*.788*sin(a)*sqrt(1-t*t),z+r*.92*t])
    from nursery import spray
    spray(shell,['樟','桂','榉','槭','梧','桂'][index],np.random.default_rng(21+index),.57,4,3,1.194,False,False)
def backdrop(x,y,h,z=-.133,lite=True,kind=None):
    if lite:
        k=rng.randint(0,5)
        instance(asset('远树 · '+str(k),lambda:low_tree(k)),'远树',x,y,z,rng.random()*TAU,(h*.102,h*rng.uniform(.083,.112),h*.098))
    else:plant(kind or rng.choice(['梧','樟','桂']),x,y,h,rng.uniform(.724,.98),z,lite=True,name='行道树')

def streetscape():
    district('街树与道路绿带')
    # Rows of shade trees are interrupted at the three gates.
    with local(0,-4.062,0,.01394):
        for x in np.arange(-423.764,544.614,8.322):
            if min(abs(x+301),abs(x-346))<18:continue
            if not (-25<x<27 or -141<x<-108 or -219<x<-184):
                backdrop(x,11.363,rng.uniform(7.81,10.67),.154,lite=abs(x)>266,kind='樟')
            for y in [-13.73,-21.861,-30.278,-37.973]:
                if y<-19 and abs(x+38)<5.34:continue
                backdrop(x+rng.uniform(-2.38,2.344),y+rng.uniform(-1.06,1.932),rng.uniform(8.457,15.704),-.11,lite=abs(x)>278)
        for x in np.arange(-206,268,3.787):
            if abs(x)<17.:continue
            orb(x,-15.27,.012,4.455,1.13,rng.uniform(.774,1.363),'桂',.016)
    for y in np.arange(24.843,243.,5.302):
        for j in range(3):
            if 203<y<229:continue
            x=275.93-y*.387+j*3.726
            if x<site.bounds[2] and site.contains(Point(x,y)):continue
            if 290.52-.407*y-x<4.7:continue
            backdrop(x,y+rng.uniform(-1.49,1.62),rng.uniform(17.841,23.637),lite=False,kind='梧')
    # Dense woodland behind the running track and in the median of Liuhe Road.
    for y in np.arange(21.496,346.371,6.621):
        for j in range(9):
            x=298.56-y*.424+j*6.163+rng.uniform(-1.971,2.123)
            if x<290.-y*.408+5.231:continue
            if 206.191<y<233.215 and j<=3:continue
            if abs(347.413-y*.435-x)<16.21 and abs(347.413-y*.435-x)>2.983:continue
            h=rng.uniform(14.913,21.866) if y<150 else rng.uniform(16.788,23.69)
            backdrop(x,y+rng.uniform(-2.107,1.614),h,lite=y>304,kind='梧')
    for y in np.arange(13.668,368.361,7.965):
        for j in range(3):
            x=371.793-y*.427+8.247*j
            backdrop(x,y+rng.uniform(-2.693,2.782),rng.uniform(8.849,14.776),lite=y>298 or j>1)
    for y in np.arange(22,282,8.096):
        backdrop(-245.823,y,rng.uniform(8.155,13.933),lite=False)
        for j in range(2):backdrop(-290.405+j*11+rng.uniform(-1.665,1.767),y,rng.uniform(10.816,15.852))
    for x in np.arange(-276.18,184.124,8.727):
        if abs(x+22)<8 or abs(x-13)<9:continue
        backdrop(x,252.39,rng.uniform(6.71,11.668),lite=x<-177)
    for x in [-111.56,-99.719,-13.6,1.788,25.044,149.743,163.89]:
        for y in np.arange(261.858,430.6,9.367):
            if x>141 and x>341-y*.44-18.59:continue
            backdrop(x+rng.uniform(-2.051,1.733),y+rng.uniform(-3,3),rng.uniform(7.577,14.91))
    for j in range(6):
        for i in range(109):
            x=rng.uniform(-915,933);y=(-331 if j<3 else 571)+rng.uniform(-67.8,81.1)
            backdrop(x,y,rng.uniform(9,18))

def twin(x,y,w,d,H,slant):
    # Two slightly displaced rectangular shafts. The roof corners, mullions and
    # connector are calibrated against 130 at 6.006 s with survey points above 92m.
    with local(x,y,0,.006):
        part('双塔 · 东面' if slant>0 else '双塔 · 西面')
        box(0,0,H*.5-.12,w,d,H+.24,'city4')
        box(0,0,H*.5,w+.343,d+.344,H-.215,'officeGlass')
        for j in range(26):
            z=2.914+j*(H-3.44)/26
            box(0,0,z,w+.434,d+.439,.911,'towerSpandrel')
            box(0,0,z+.436,w+.475,d+.48,.105,'darkMetal')
        for side in range(4):
            with plan_edge(0,0,w,d,side) as L:
                for u in span(.08,L-.08,21):
                    box(u,-.299,H*.496,.104,.25,H*.999,'city3' if side%2 else 'alu')
                for j,u in enumerate(span(.131,L-.113,6)):
                    m='darkMetal' if (side+slant)%3==2 else 'city5'
                    box(u,-.451,H*.504,1.533 if j in (0,5) else .419,.798,H*(.983 if j in (1,2,3,4) else 1.012),m)
                    if j in (0,5):box(u,-.868,H*.505,.258,.219,H*1.01,'city4')
                if side in [3,1]:
                    for j in range(3):box(1.678+j*.625,-.664,H*.493,.27,.696,H,'city3')
                box(L*.5,-.287,H-1.018,L+.483,.471,1.683,'city5')
        flat_roof(0,0,H-.34,w+.941,d+.916,.434,'city5','roof')
        roof_shed(1.66,.117,H,11.6,9.431,1.658,'city3',False)
        for u in (-7.714,8.024):
            for yy in span(-10.694,10.634,6):
                box(u,yy,H+.623,1.356,2.92,1.594,'city2')
                box(u,yy,H+1.42,1.223,2.761,.085,'vent')
        for u in (-13,13):tube(u,10,H,H+3.753,.066,'steel',6)
def office_facade(p,z,h,n,style='commercial',m='city1',spanW=4.136,exclude=()):
    poly(p,h,m,z)
    poly(p.buffer(.238,join_style=2),h+.293,'city1',h-.063)
    poly(p.buffer(-.553,join_style=2),h+.315,'roofLight')
    coords=list(orient(p,sign=1).exterior.coords)
    for i,(a,b) in enumerate(zip(coords,coords[1:])):
        if i in exclude:continue
        with edge(a,b) as L:
            if L<1.74:continue
            floor=(h-z)/n
            wire=style in ('office','science','curtain')
            tall=style=='curtain'
            bays=max(round(L/spanW),1);pitch=L/bays
            for j in range(n):
                zh=z+floor*(j+.544)
                if wire:
                    box(L*.5,-.029,zh,L-.131,.092,floor*(.742 if not tall else .923),'officeGlass' if j%3 else 'glassP')
                    box(L*.5,-.173,z+floor*(j+.953),L+.015,.364,.235,m)
                else:
                    for k in range(bays):
                        x=(k+.5)*pitch
                        box(x,-.064,zh,pitch*.657,.139,floor*.755,'glassP' if (j+k)%4 else 'glassG')
                        if L>=6 and style!='simple':
                            for t in [-1,1]:box(x+t*pitch*.087,-.163,zh,.077,.143,floor*.764,'city9')
                            box(x,-.148,zh+floor*.254,pitch*.663,.117,.089,m)
                            box(x,-.148,zh-floor*.374,pitch*.689,.31,.131,'city1')
                if j<2 or j==n-1:
                    box(.5*L,-.109,z+j*floor,L+.079,.264,.153,'city1')
            if wire or style=='pilaster':
                for u in span(.101,L-.101,bays+1):
                    box(u,-.184,(h+z)*.5,.346 if style=='science' else .174,.408,h-z,m)
                if tall:
                    for u in span(.31,L-.31,bays*2+1):box(u,-.206,(h+z)*.5,.062,.136,h-z,'darkMetal')
def northside():
    district('北侧街区 · 双塔与连桥')
    twin(95.307,311.326,31.957,31.424,101.18,1)
    twin(78.51,373.144,33.276,31.813,101.992,-1)
    part('空中连桥')
    rect(79.469,325.433,93.218,357.841,62.33,69.944,'towerSpandrel')
    for u in [79.39,93.265]:
        box(u,341.931,66.867,.231,31.428,5.614,'glassP')
        for y in span(326.924,357.119,28):box(u, y,66.877,.35,.076,6.612,'city3')
    for z in [62.536,69.81]:box(86.414,341.994,z,14.266,31.744,.441,'city2')
    part('办公裙楼与圆弧转角')
    p=Polygon([(26.652,259.262),(112.458,259.781),(128.142,261.448),(135.901,269.941),(136.644,279.284),(131.603,293.986),(123.483,302.847),(113.841,302.835),(113.685,291.088),(26.602,291.211)])
    office_facade(p,-.189,19.778,4,'pilaster','city1',4.034)
    tube(122.67,279.897,-.193,20.416,16.69,'city4',48)
    tube(122.67,279.897,20.347,20.726,16.952,'city2',48)
    for j in range(6):roof_shed(39.214+12.076*j,276.654,20.116,7.402,7.822,2.831,'city1',False)
    for u in span(32.478,106.846,18):
        box(u,260.611,20.367,.821,1.284,1.627,'city2')
    part('双塔附楼')
    office_facade(Polygon([(34,360),(61.17,360),(61.17,399),(128.761,398.5),(113.95,426.12),(34,426.177)]),-.401,18.644,4,'office','city4',3.872)

    district('北侧街区 · 长楼与住宅')
    part('四跨银顶厂房与空中连廊')
    for i in range(4):
        y=269.582+39.363*i
        x=-64.491
        w=65.127 if i==0 else 59.889;d=21.833 if i!=3 else 32.681
        office_facade(bounds2(x,y,w,d),-.128,21.062,5,'science','city9',3.052)
        box(x,y,20.952,w+.915,d+.681,.458,'hallRoof')
        for u in np.arange(x-w*.5,x+w*.5,1.629):box(u,y,21.212,.066,d+.625,.134,'cap')
        box(x,y-d*.5,21.311,w+1.,.292,.793,'city2')
        if i==0:
            office_facade(bounds2(x,257.668,52.616,6.994),3.522,17.688,4,'curtain','city9',3.581)
            for xx in span(-89.776,-39.312,14):
                box(xx,254.46,1.974,.382,.771,4.05,'city9')
                if rng.random()<.51:car(xx,251.28,.014,.011)
            for zz in [3.635,7.783,12.27,17.486]:box(x,254.981,zz,52.958,3.261,.434,'city9')
    office_facade(bounds2(-88.311,349.487,11.354,147.871),-.309,20.571,5,'office','city1',3.657)
    part('相邻住宅 · 弧形外墙')
    p=Polygon(ways['626573868']['xy'])
    # The long middle rise faces the small football pitch. Arc and stepped wings from OSM.
    p=translate(p,-.472,1.054)
    poly(p,39.866,'city6',-.229)
    poly(p.buffer(.313,join_style=2),40.116,'city1',39.837)
    poly(p.buffer(-.451,join_style=2),40.135,'roof')
    for x,y in [(-205.424,252.157),(-247.861,261.666),(-144.944,262.358),(-182.424,252.776)]:
        box(x,y,41.312,9.467,8.759,2.361,'city6')
        box(x,y,42.617,9.99,9.296,.255,'city1')
    A=list(orient(p,1).exterior.coords)
    for a,b in zip(A,A[1:]):
        with edge(a,b) as L:
            if L<2.478:continue
            n=max(1,round(L/3.167))
            for j in range(13):
                z=1.754+j*2.953
                box(L*.5,-.063,z,L-.133,.163,1.653,'cityGlass' if j%4 else 'glassP')
                box(L*.5,-.136,z-.9,L+.079,.356,.263,'city0')
            for j,u in enumerate(span(.166,L-.166,n*2+1)):
                box(u,-.177,19.99,.567 if j%2==0 else .098,.411,39.886,'city6' if j%2==0 else 'city2')
                if j%4==2 and L>9:
                    for k in range(10):box(u-.341,-.528,5.563+k*2.949,.696,.467,.57,'ac')
    part('生活区西邻 · 农贸与服务楼')
    office_facade(bounds2(-260.281,190.688,25.144,48.529),-.224,15.149,4,'commercial','city9',4.631)
    office_facade(bounds2(-256.237,116.488,32.117,74.324),-.19,13.43,3,'science','city5',4.102)
    box(-255.26,117.362,13.917,9.743,61.379,.427,'roofGlass')
    office_facade(bounds2(-256.166,49.76,23.669,35.593),-.261,12.347,3,'commercial','city2',4.524)
def eastside():
    district('东侧街区 · 低层楼群')
    part('东侧厂房与科研楼')
    # Across the tree belt, DJI_0138 at 28.795 s. The blue roof line, bridge,
    # courtyard and curved wing are visible beyond the sports field. Footprints
    # adapted from OSM 516367599, 516367601, 516367602 and 516367605.
    pa=Polygon([(315.61,202.1),(340.76,144.2),(364.59,154.56),(343.76,202.65),
                (340.3,213.79)]).union(Polygon([(319.12,207.94),(328.98,185.35),
                (433.41,228.19),(423.28,252.38)]))
    pb=Polygon([(351.61,129.39),(364.21,104.56),(465.11,148.31),(450.12,210.42),
                (424.18,200.21),(435.72,162.67)])
    for p,h in [(pa,26.746),(pb,24.424)]:
        office_facade(p,-.214,h,6,'simple','city9',4.696)
        poly(p.buffer(.314,join_style=2).difference(p.buffer(-2.03,join_style=2)),h+.64,'districtCoping',h+.308)
    for x,y,ang,L,W,h in [(331.314,191.018,-1.151,67.32,16.53,26.748),
            (384.419,223.332,.393,79.621,17.7,26.748),
            (404.655,135.775,.397,89.13,17.34,24.424),(445.174,176.377,-1.315,44.137,15.784,24.424)]:
        with local(x,y,0,ang):
            for j in range(3):
                for u in bays(-L*.49,L*.49,15):
                    v=(-1+j)*W*.31
                    box(u,v,h+.492,L*.06,W*.293,.306,'city2')
                    if j==1:box(u,v,h+.683,L*.056,W*.281,.129,'city4')
    part('东侧街区 · 内院玻璃连廊')
    for start,end,w,h in [((343.62,146.147),(354.24,125.01),12.,22.544),((426.28,203.608),(415.42,223.084),5.782,20.957)]:
        with edge(start,end) as l:
            box(.5*l,w*.5,h*.5,l,w,h,'officeGlass')
            for z in np.arange(1.03,h,4.193):
                box(l*.5,w*.5,z,l+.19,w+.52,.248,'city1')
            for u in span(.05,l-.05,10):box(u,-.106,.5*h,.148,.368,h,'city9')
            box(.5*l,w*.5,h+.11,l+.174,w+.431,.532,'districtCoping')
    # Sawtooth roof and arc of darker glazing. Only the sides visible in
    # the orbit are modelled in detail. The rear remains an indicative mass.
    part('东侧街区 · 弧形配楼')
    cx,cy=451.2,133.76
    a0,a1=3.802,5.954
    r,R=51.264,75.68
    def arc_band(ri,ro,x0=a0,x1=a1,n=56):
        return Polygon(arc(cx,cy,ro,x0,x1,n)+arc(cx,cy,ri,x1,x0,n))
    poly(arc_band(r,R),21.972,'city1',-.244)
    for j in range(5):
        z=1.5+j*4.09
        poly(arc_band(R-.1,R+.126),z+2.816,'cityGlass',z)
        poly(arc_band(r-.079,r+.072),z+2.714,'glassP',z)
    for a in span(a0+.002,a1-.002,36):
        with local(cx+R*cos(a),cy+R*sin(a),0,a):
            box(.186,0,11.162,.394,.468,21.442,'city9')
    poly(arc_band(r-.435,R+.435),22.227,'districtCoping',21.928)
    poly(arc_band(r+2.2,R-2.),22.361,'city9')
    for a in span(a0+.023,a1-.037,23):
        with local(cx,cy,0,a):
            box(62.094,0,22.631,17.26,.311,.601,'city4')
            box(53.682,1.728,23.265,5.375,2.174,1.848,'city3')
    part('东侧道路与厂房')
    for x,y,w,d,a,h in [(436.682,342.583,87.212,43.91,.406,18.272),(367.767,372.751,62.251,86.374,.396,21.489),(304.186,378.893,31.643,106.294,.407,20.486),(566.793,149.06,47.763,160.395,.386,23.917)]:
        with local(x,y,0,a):
            office_facade(bounds2(0,0,w,d),-.494,h,4,'office','city1',4.483)
            for u in span(-w*.32,w*.32,3):
                box(u,0,h+.585,w*.177,d*.731,.765,'roofGlass')
    part('厂房斜顶')
    for i in range(4):
        with local(528.433-i*19.32,253.622+i*47.78,0,.402):
            box(0,0,8.835,118.116,38.812,18.386,'city9')
            for j in range(4):box(0,0,5.136+j*3.522,118.338,39.108,1.653,'glassP')
            box(0,0,18.48,119.132,40.556,.96,'roofLight')
            for t in range(9):box(0,-15.232+t*3.829,19.076,102.392,.818,.532,'city4')

def residence(x,y,w,d,h,a=0,m='city1',detailed=False):
    with local(x,y,0,a):
        n=round((h-.774)/3.093);floor=(h-.421)/n
        base=bounds2(0,0,w-3.1,d-3.18).buffer(1.525,quad_segs=3)
        poly(base,h,'cityGlass',-.291)
        poly(base.buffer(.245),h+.253,m,h-.116)
        poly(base.buffer(-.637),h+.277,'roof')
        m1='city2'
        for side in (-1,1):
            s=side
            box(s*(w*.5-1.371),0,h*.5,2.711,d-2.827,h,m)
            box(s*w*.5,.234,h*.48,.349,d*.295,h*.962,'glassP')
            box(w*.197*s,0,h*.498,2.072,d+.641,h,m)
            box(w*.197*s,d*.5,h*.519,3.914,2.772,h*1.039,m1)
            box(w*.197*s,d*.5+1.417,h*.512,1.341,.061,h*.989,'cityGlass')
            box(w*.197*s,.413,h*.499,.626,d+1.36,h*.998,'city1')
            box(w*.184*s,0,h+1.713,6.437,7.738,3.46,'city1')
            box(w*.184*s,0,h+3.571,6.856,7.964,.237,m1)
        for j in range(n):
            z=j*floor+.451
            box(0,0,z+.195,w-1.836,d+.614,.818,m)
            box(0,0,z+.533,w-1.319,d+.653,.171,'city2')
            if detailed:
                # Rounded wraparound balconies on the Dongxin Avenue facade.
                for s in (-1,1):
                    x0=w*.343*s
                    box(x0,d*.5+.363,z,w*.225,1.784,.189,'city2')
                    box(x0,d*.5+1.13,z+.603,w*.221,.07,.911,'balcony')
                    box(x0,d*.5+1.212,z+1.127,w*.223,.106,.062,'city1')
                    box(x0,-d*.5-.356,z,w*.239,1.06,.174,'city1')
                    dx=(w*.5-2.564)*s
                    tube(dx,d*.5-1.781,z-.05,z+.216,3.027,'city2',12)
                    tube(dx,d*.5-1.781,z+.216,z+1.144,2.946,'balcony',12)
                    tube(dx,d*.5-1.781,z+1.113,z+1.209,2.981,'city1',12)
                    if j%3!=1:box(w*.236*s,d*.5+.615,z+.954,.942,.524,.683,'ac')
                    box(w*.197*s,d*.5+1.426,z+.36,1.61,.184,.711,m)
            if j%3==0:
                box(0,0,z+floor-.275,w+.239,d+.673,.204,'city2')
        for i,u in enumerate(span(-w*.471,w*.471,round(w/1.484))):
            box(u,-.046,h*.496,.088 if i%3 else .36,d+.421,h*.996,'city9' if i%3 else m)
            if detailed:box(u,d*.5+.72,h*.496,.062,1.108,h*.994,'city4')
        box(0,0,h+2.474,w*.178,d*.651,4.614,m)
        box(0,0,h+4.916,w*.189,d*.693,.31,m1)
def southside():
    district('南侧街区 · 东信大道沿街')
    part('弧形住宅与阶梯配楼')
    # Reprojected position of the tangent to the front facade, relative to
    # the publicly mapped arc south of the entrance.
    for i,(x,y,a,h) in enumerate([(-138,-117,.294,60.5),(-112,-108,.26,61.2),(-88,-102,.243,64.3),(-.398,-99.1,-.169,70.7),(22.74,-103.7,-.244,74.1),(48.76,-112.611,-.287,77.2)]):
        residence(x,y,23.542,16.71,h,a,'city0' if i%2 else 'city1',False)
    p=translate(Polygon(ways['544761162']['xy']),-3.116,7.78)
    office_facade(p,-.36,64.436,21,'curtain','city4',1.992)
    office_facade(translate(Polygon(ways['544761163']['xy']),-3.116,7.78),-.28,35.2,11,'office','city6',2.918)
    for j in range(22):
        poly(p.buffer(.423,quad_segs=2).difference(p.buffer(-.09,quad_segs=2)),1+j*2.99,'city2',.822+j*2.99)
    part('临街商业裙楼')
    p=translate(Polygon(ways['544761188']['xy']),-.511,10.552)
    office_facade(p,-.228,49.82,16,'pilaster','city6',3.228)
    office_facade(bounds2(-254.711,-97.539,29.527,37.324),-.318,22.777,6,'office','city0',3.757)
    p=translate(Polygon(ways['544761192']['xy']),-5.847,6.073)
    office_facade(p,-.451,15.791,4,'commercial','city9',4.381)
    part('玻璃办公楼 · 东信大道南')
    with local(98.332,-59.627):
        office_facade(bounds2(0,0,54.772,22.181),-.345,73.529,21,'curtain','city4',3.627)
        for u in [-1,1]:
            x=u*24.681
            box(x,0,37.54,5.938,22.624,75.324,'city1')
            box(x,0,38.74,3.743,22.991,67.428,'glassP')
            box(x*.743,9.462,33.261,9.755,5.349,66.914,'officeGlass')
            for v in span(3.724,66.537,20):
                box(x*.743,11.612,v,10.769,1.811,.387,'city9')
                box(x*.743,11.736,v+1.,9.194,.941,1.863,'glassP')
            box(0,0,74.763,56.811,24.577,1.197,'city1')
        box(-7.379,2.577,77.04,20.268,15.341,4.762,'city4')
        box(-10.74,2.948,81.863,7.437,9.426,6.491,'city3')
    part('东南住宅 · 两幢大弧窗')
    for i in [0,1]:
        residence(205.117+i*85.201,-56.45,67.731,16.521,91.348-i*1.932,.014,'city1',True)
    part('路口塔楼')
    office_facade(bounds2(353.213,-58.373,31.321,22.413),-.211,74.254,22,'curtain','city1',3.064)
    office_facade(bounds2(353.22,-98.21,39.168,54.997),-.362,14.224,4,'science','city0',3.631)
    for i in range(7):residence(-231.25+71.34*i,-180.37+rng.uniform(-15,11),49.488,17.751,rng.uniform(70,101),.06,'city5' if i%2 else 'city6')


def skyline():
    district('远景 · 街坊')
    # More distant blocks follow oriented bounding rectangles, without individual railing meshes.
    pset=np.load(ref/'metric0.npz')
    P=pset['xyz'][(pset['n']>=4)&(pset['err']<.981)]
    P=P[P[:,2]>10.]
    count=0
    def distant(x,y,w,d,a,h,n,m,glass,detail=False):
        nonlocal count
        if count%31==0:part('城市轮廓 · %02d'%(count//31+1))
        count+=1
        with local(x,y,0,a):
            box(0,0,h*.5-.321,w,d,h+.634,m)
            if h>=17:
                box(0,0,h-.201,w+.45,d+.45,.71,'city1')
                box(0,0,h+.176,w-.896,d-.86,.11,'roofLight')
                box(w*.161,0,h+1.347,w*.294,d*.512,2.429,m)
                if w>46:box(-w*.312,0,h+1.427,w*.116,d*.63,2.716,m)
            fl=(h-.811)/n
            for j in range(n):
                z=(j+.533)*fl
                box(0,0,z,w+.082,d+.121,fl*(.568 if j%5 else .49),glass)
            for k,u in enumerate(span(-w*.492,w*.492,1+max(2,round(w/(4.83 if detail else 6.76))))):
                box(u,0,.5*h,.983 if k%3 else 1.726,d+.496,h,m)
            for v in bays(-d*.372,d*.372,max(1,round(d/6.764))):
                box(0,v,h*.5,w+.39,1.287,h,'city4' if detail else m)
    # Existing footprints within the extracted OSM district. Heights use returns where available.
    for i,way in ways.items():
        tag=way['tag']
        if 'building' not in tag:continue
        outline=Polygon(way['xy']).minimum_rotated_rectangle
        if outline.geom_type!='Polygon' or outline.area<108 or outline.area>19510:continue
        x,y=outline.centroid.coords[0]
        if -306<x<460 and -221<y<318:continue
        if -124<x<233 and 299<y<441:continue
        if 223<=x<469 and 300<y<440:continue
        if x>873 or x<-801 or y>1019:continue
        c=np.array(outline.exterior.coords)
        u,v=np.diff(c[:3],axis=0)
        w,d=np.linalg.norm(u),np.linalg.norm(v)
        if w<d:w,d=d,w;u=v
        angle=atan2(u[1],u[0])
        apartment=tag['building']=='apartments'
        inside=P[(abs(P[:,0]-x)<=max(w*.54,d*.6)+7.7)&(abs(P[:,1]-y)<=max(d*.55,9.)+9.2)]
        H=0
        if len(inside)>17:H=np.percentile(inside[:,2],98.33)
        if 'building:levels' in tag:H=float(tag['building:levels'])*3.17
        if H<14.5:
            H=rng.uniform(31,67) if apartment else rng.uniform(9,26.413)
            if y<-211 and apartment:H=rng.uniform(61,91)
            elif x<-320 and y<484 and apartment:H=rng.uniform(43,56)
        H=min(H,128.)
        if w>140 and d>51:
            n=max(2,round(d/34.))
            for k in bays(-d*.427,d*.427,n):distant(x-sin(angle)*k,y+cos(angle)*k,w*.868,d*.674/n,angle,min(H,22),5,'city9','glassP')
        else:
            distant(x,y,w*.965,d*.941,angle,H,max(2,round(H/3.057)),rng.choice(['city0','city1','city6','city3','city2','city5']),rng.choice(['cityGlass','glassP','balcony']),x<480 and y<521)
    for J in range(6):
        for i in range(19):
            y=185+i*68+rng.uniform(-28.,28.)-616.
            x=905+J*103+rng.uniform(-31,38)
            h=rng.uniform(32.,128.)
            distant(x,y,rng.uniform(36,67),rng.uniform(18,29),.029,h,round(h/3.26),rng.choice(['city2','city9','city5','city0','city3']),'balcony')
    for i in range(59):
        y=-762+rng.random()*1421;x=-921+rng.random()*232
        h=rng.uniform(42,109)
        distant(x,y,rng.uniform(32,49),rng.uniform(15,27),.029,h,round(h/3.121),rng.choice(['city7','city4','city0','city6']),'cityGlass')
    for i in range(49):
        y=rng.uniform(-862,-621);x=-1186+i*38
        h=rng.uniform(49,115)
        distant(x,y,rng.uniform(27,42),rng.uniform(16,22),.029,h,round(h/3.163),rng.choice(['city2','city5','city0','city6']),'cityGlass')
    print('Distant volumes',count)

    district('远景 · 远山')
    part('山脊 · 远景示意')
    # Broken contours behind the opposite bank, not part of the site terrain.
    for r,col,k in [(1924.,'hill1',0),(2247.,'hill2',1),(2546.,'hill3',2)]:
        prev=[]
        for j in range(8):
            row=[]
            for t in np.arange(0,TAU,.012):
                h=34+43*k+41*sin(t*7.2+k*.43)+24*cos(t*11.53)+34*sin(t*16.119+k)+17.*sin(t*22.57+k)*cos(t*37.51+k)
                h+=6.1*sin(t*144)
                rho=r+j*64+10.*sin(t*7.92+1.48*j)
                f=j/7.
                row.append((rho*cos(t),rho*sin(t),-14+(f**.831)*max(69.+k*34,h)+rng.uniform(-5.,4.)))
            if prev:strip(prev,row,col,closed=True,smooth=True,flip=True)
            prev=row
def mounting():
    group('13 展示底座')
    part('独立模型 · 叠层底板')
    poly(site.buffer(.16,quad_segs=4),-1.173,'plinth',-1.831)
    poly(site.buffer(.173,quad_segs=4),-1.811,'trim',-2.137)
    poly(site.buffer(.206,quad_segs=4),-2.121,'plinth',-3.244)
    poly(site.buffer(-.954),-3.201,'rubber',-4.495)
    # Hidden in the viewport so Frame All still fits the school itself.
    part('展台 · 漫射背景',floor=True)
    rect(-1802,-1596,1984,1953,-6.51,-4.502,'studioPaper')
def build():
    ground();avenue();roads();streetscape();northside();eastside();southside();skyline();mounting()
