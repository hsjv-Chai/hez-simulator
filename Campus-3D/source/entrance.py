"""South entrance precinct, including a visual-hull reconstruction of the
stone / polished metal centrepiece, the water wall and the gymnasium.
"""
from details import *
import measure
from scipy.spatial import ConvexHull,HalfspaceIntersection
from scipy.optimize import linprog
measure.survey()
contours=[
(0,850,[(305,267),(309,246),(322,227),(351,218),(370,219),(394,232),(406,250),(400,272),(392,283),(371,290),(341,291),(313,282)]),
(12.596,1152,[(457,305),(465,275),(495,243),(519,239),(562,244),(593,281),(601,307),(589,329),(565,342),(499,345),(472,329)]),
(22.94,850,[(342,237),(347,223),(369,202),(399,196),(408,197),(425,214),(438,241),(428,261),(370,269),(350,260)]),
(34.635,1152,[(431,343),(437,328),(458,305),(489,296),(520,304),(537,319),(550,350),(546,368),(518,388),(462,380),(442,363)]),
(37.788,850,[(356,224),(358,212),(369,202),(385,202),(401,200),(416,207),(426,234),(418,246),(382,264),(361,248)]),
(40.04,850,[(394,241),(401,221),(410,208),(424,196),(453,202),(469,224),(465,239),(446,253),(413,258),(395,248)]),
(43.644,1152,[(596,321),(601,306),(618,291),(645,287),(691,293),(707,313),(701,353),(689,361),(661,359),(623,346),(607,338)])]
def sculpture():
    planes=[]
    for sec,w,contour in contours:
        origin,rays=measure.ray(134,sec,contour,w)
        for a,b in zip(rays,np.roll(rays,-1,axis=0)):
            n=np.cross(a,b);n/=np.linalg.norm(n)
            if n@rays.mean(0)>0:n=-n
            planes.append([*n,-n@origin-.028])
    q=np.array(planes)
    fit=linprog([0,0,0,-1],A_ub=np.c_[q[:,:3],np.ones(len(q))],b_ub=-q[:,3],bounds=(None,None))
    if not fit.success:raise ValueError('Silhouette intersection is empty')
    c=fit.x[:3]
    hull=HalfspaceIntersection(q,c).intersections
    print('Sculpture envelope in pool control space',np.round(hull.min(0),3),np.round(hull.max(0),3))
    # For each angular sample, intersect a ray with the silhouette half-spaces.
    # Retain broad planar cuts while gently roughening the cast surface.
    n=147;rows=79
    A=q[:,:3];B=-q[:,3]-A@c
    def surface(a,b):
        u=np.array([cos(a)*cos(b),sin(a)*cos(b),sin(b)])
        d=min(B/np.maximum(1.e-6,A@u))
        p=c+d*u
        x,y,z=p
        perturb=.021*sin(5*x+3*z)*sin(7*y-3*z)+.013*sin(13*x+9*y)*sin(11*z)+.008*cos(21*y)*sin(21*x-6*z)
        blend=max(0,min(1,(1.79-z)/.292))
        perturb+=blend*(.045*sin(11*y+9*z+sin(x*8))+.04*sin(21*x-9*y+4*z)*sin(27*z)+.022*cos(46*y+12*z)*sin(52*x))
        return tuple(p+perturb*u)
    v=[surface(0,-pi/2)]
    for j in range(1,rows):v.extend(surface(TAU*i/n,pi*(j/rows-.5)) for i in range(n))
    v.append(surface(0,pi/2))
    f=[];m=[];sm=[]
    def add(inds):
        f.append(inds)
        x,y,z=np.mean([v[k] for k in inds],axis=0)
        cut=1.67+.068*(y-42)-.065*(x-1.2)+.023*sin(x*4+y*.76)
        m.append('mirrorRock' if z>cut else 'taiRock')
        sm.append(True)
    for i in range(n):
        a=i+1;b=(i+1)%n+1
        add((0,b,a))
        for j in range(1,rows-1):
            add((a,b,b+n,a+n))
            a+=n;b+=n
        add((a,b,len(v)-1))
    raw(v,f,m,sm)
def stone(x,y,z,sx,sy,sz,mat='stoneRock',seed=17):
    R=random.Random(seed)
    if seed in (34,59,60,61):
        # Four larger rocks in the pool have chipped sides and uneven crowns.
        n=62;l=31;V=[];F=[]
        def p(a,b):
            def signed(t,f):return math.copysign(abs(t)**f,t)
            h=signed(sin(b),.807)
            u=signed(cos(a)*cos(b),.812);v=signed(sin(a)*cos(b),.763)
            d=1.+.081*sin(u*3.73+v*4.8+seed)+.066*sin(seed*.361+v*7.944)*sin(9.021*u+h*5.153)
            d+=.043*sin(u*13.64-v*12.6+2*h+seed)*sin(15*h)+.025*cos(u*28+7*v+4.*h)*sin(23.*v+12*h)+R.uniform(-.019,.019)
            if seed==60:d=.635+.365*d
            return x+(u+.173*h)*sx*d,y+(v-.124*h)*sy*d,z+sz*(h*d+.164*u-.105*v)
        V.append(p(0,-pi/2))
        for j in range(1,l):
            V.extend(p(TAU*i/n,pi*(j/l-.5)) for i in range(n))
        V.append(p(0,pi/2))
        for i in range(n):
            a=i+1;b=(i+1)%n+1;F.append((0,b,a))
            for j in range(1,l-1):
                F.append((a,b,b+n,a+n));a+=n;b+=n
            F.append((a,b,len(V)-1))
        raw(V,F,mat,True)
        return
    V=[]
    for j in range(164):
        a=R.random()*TAU;t=R.uniform(-.85,1.)
        r=(1-abs(t)**2.7)**.4*R.uniform(.87,1.105)
        V.append([x+sx*(cos(a)*r+.19*t),y+sy*(sin(a)*r-.11*t),z+sz*t])
    hull=ConvexHull(V);F=[]
    for f,eq in zip(hull.simplices,hull.equations):
        a,b,c=np.array(V)[f]
        if np.dot(eq[:3],np.cross(b-a,c-a))<0:f=f[::-1]
        F.append(f.tolist())
    raw(V,F,mat,True)
def spring():
    group('01 南门与水景/涌泉池')
    part('池座 · 叠水花岗石')
    cx=.305;cy=42.055;w=17.69
    box(cx,cy,.055,w+1.03,w+1.03,.15,'poolGutter')
    box(cx,cy,.285,w,w,.367,'poolEdge')
    box(cx,cy,.448,w-.47,w-.47,.055,'water')
    band(bounds2(cx,cy,w-.228,w-.228),.24,.49,'poolLip',.452)
    band(bounds2(cx,cy,w+1.07,w+1.07),.24,.16,'granite',.06)
    for i in (-1,1):
        for j in (-1,1):
            ball(cx+i*9.95,cy+j*9.95,.151,(.316,.316,.294),'stoneRock',18,11)
    for side in range(4):
        with local(cx,cy,0,side*pi/2):
            for x in span(-8.1,8.1,18):
                box(x,-w*.5,.301,.015,.025,.366,'poolGutter')
            for i in range(72):
                x=rng.uniform(-8.7,8.7)
                h=rng.uniform(.02,.335)
                box(x,-8.853,.448-h/2,rng.uniform(.009,.056),.008,h,'drip')
    part('水下喷头环与卵石')
    circle(cx,cy,5.22,.48,.048,'poolLip',96)
    for i in range(24):
        a=TAU*i/24;x,y=cx+5.22*cos(a),cy+5.22*sin(a)
        tube(x,y,.435,.504,.068,'nozzle',10)
        tube(x,y,.502,.529,.03,'steel',8)
        tube(x+.17*cos(a),y+.17*sin(a),.448,.488,.105,'poolLip',10)
    for i,(x,y,w,d,h,mat) in enumerate([(-6.65,43.62,1.104,.96,.465,'stoneRock'),(-2.423,37.69,1.128,.698,.474,'paleRock'),(4.85,46.391,1.081,.676,.641,'stoneRock')]):
        stone(x,y,.377,w,d,h,mat,59+i)
    part('泰山石与金属 · 七向轮廓拟合')
    stone(1.25,41.95,.51,1.39,1.29,.52,'taiRock',34)
    sculpture()
def dripwall():
    group('01 南门与水景/滴水壁')
    part('弧形石壁与跌水槽')
    outer=arc(.46,43.4,25.43,.79,pi-.79,74)
    inner=arc(.46,43.4,24.92,.79,pi-.79,74)
    shape=Polygon(outer+inner[::-1])
    poly(shape,3.49,'waterWall',.025)
    poly(shape.buffer(.108,join_style=2),3.59,'wallEdge',3.48)
    # Thin vertical stone joints and aged streaks
    for i,(x,y) in enumerate(inner):
        if i%2==0:rod((x,y,.32),(x,y,3.49),.018,'joint',5)
        for _ in range(rng.randrange(3)):
            yy=y-.027;xx=x-.04*(x-.46)/18.
            h=rng.uniform(.32,2.64)
            rod((xx,yy,3.48-h),(xx,yy,3.48),.025,'damp',6,.082)
    foot=Polygon(outer)
    poly(foot,.281,'water',.07,'poolEdge')
    b=outer[-1][1]
    box(.46,b-.10,.226,36.27,.24,.28,'granite')
    for j in range(0,74,4):
        x,y=outer[j];box(x,y,3.648,.19,.18,.119,'poolGutter')
def gate():
    group('01 南门与水景/校门')
    part('南门 · 石刻与花台')
    box(.3,8.79,1.38,10.84,1.02,2.76,'gateStone')
    box(.3,8.79,.31,11.11,1.19,.6,'granite')
    box(.3,8.79,2.78,11.01,1.11,.113,'cap')
    sign('浙江省杭州第二中学',.3,8.261,1.66,9.35,1.01,'gateText',depth=.054,bold=True,serif=True)
    sign('立志    努力    为公',.3,9.322,1.58,8.9,.74,'gateText',angle=pi,serif=True)
    for i in (-1,1):
        x=.3+i*5.74
        box(x,8.81,1.36,1.31,1.62,2.73,'wall')
        box(x,8.81,2.79,1.4,1.73,.16,'stone')
        box(.3,8.78+1.07*i,.256,11.49,.72,.405,'coping')
        box(.3,8.78+1.07*i,.49,11.37,.68,.13,'soil')
        with local(.3+i*9.784,8.67):
            for k in [-1,1]:
                xx=k*3.30
                box(xx,0,1.52,.31,.38,3.06,'iron')
                ball(xx,0,3.139,.113,'brass')
            for x1 in span(-3.13,3.13,40):
                h=2.52+.55*cos(x1*.84)**2
                box(x1,0,h*.5+.025,.036,.062,h,'iron')
                tube(x1,0,h,h+.173,.055,'brass',5,.012)
            for z in (.16,.64,2.38):box(0,0,z,6.52,.09,.071,'iron')
            for x1 in span(-2.86,2.86,12):
                pts=[(px,0,1.66+pz) for px,pz in ringpts(x1,0,(.26,.612),16)]
                line(pts,.021,'iron',5,True)
    for k in [-1,1]:
        with local(.3+k*18.43,11.31):
            part('门廊 · 抹灰檐带与值班室')
            box(0,0,.153,10.12,6.9,.29,'step')
            box(0,0,1.935,8.77,4.95,3.34,'wall')
            for orient in [0,pi]:
                with local(angle=orient):
                    window(0,-2.495,.95,5.48,2.34,6,'black',.23,False)
                    window(3.49,-2.49,.32,1.31,2.83,2,'door',.18,False)
                    for x in (-4.34,4.34):
                        box(x,-2.98,1.919,.586,.588,3.465,'stone')
                        box(x,-2.98,.545,.735,.722,.73,'granite')
                    box(0,-3.377,3.72,10.53,.306,.354,'header')
            box(0,0,3.71,10.5,6.91,.38,'cap')
            flat_roof(0,0,3.86,10.48,6.876,.201,'stone')
            box(.69,0,4.11,6.5,4.53,.613,'brick')
            flat_roof(.69,0,4.44,6.64,4.52,.129,'stone')
            # Glazed return of the porch, facing the opening. The blue
            # fascia seen at the start of DJI_0134 runs north-south.
            with local(-4.395*k,0,0,-k*pi/2):
                window(.0,0,.345,4.843,2.919,6,'black',.25,False)
                for sx in [-1.62,1.62]:
                    box(sx,-.211,1.611,.667,.072,.874,'concrete')
                    box(sx,-.265,1.694,.56,.044,.186,'header')
                    for v in range(3):box(sx,-.271,1.508-.084*v,.446,.043,.024,'sandstone')
                for xcol in [-2.918,2.893]:
                    box(xcol,-.196,2.013,.373,.416,3.738,'stone')
                    box(xcol,-.196,.502,.423,.463,.852,'granite')
                box(0,-.568,3.907,7.062,.326,.355,'header')
                if k>0:
                    box(.475,-.923,4.632,7.952,.216,1.48,'bluePanel')
                    box(.475,-.964,5.397,8.05,.206,.064,'cap')
                    box(.475,-.964,3.869,8.05,.206,.064,'cap')
                    for a in [-2.54,3.49]:box(a,-.499,4.529,.067,.849,.069,'darkMetal')
                    sign('公 安',-1.381,-1.059,4.642,1.756,.653,'ivory',depth=.022)
                    sign('POLICE',2.151,-1.059,4.642,2.765,.586,'ivory',depth=.022)
                    # A relief badge at sign scale, no reproduction of the seal.
                    rod((.16,-1.046,4.67),(.16,-1.088,4.67),.344,'gold',18)
                    rod((.16,-1.085,4.67),(.16,-1.108,4.67),.275,'scarlet',18)
            for i in range(5):
                box(rng.uniform(-4,4),rng.uniform(-2,2),4.54,.1,.1,.14,'steel')
    part('入口辅构件')
    for k in (-1,1):
        for x in range(7):
            xx=k*(23.4+x*2.32)
            box(xx,10.36,1.31,.46,.553,2.64,'wall')
            box(xx,10.36,2.68,.58,.71,.18,'cap')
            rail(xx-1.2,xx+1.2,10.34,.21,1.97,'iron')
    with local(-58.951,24.313,0,1.579):
        box(-.811,0,2.106,7.012,.766,4.131,'concrete')
        box(-.481,-.333,.798,6.944,.831,1.466,'sandstone')
        box(0,-.449,3.306,7.267,.297,4.202,'darkMetal')
        box(0,-.638,3.306,7.092,.163,4.026,'bluePanel')
        sign('杭州第二中学',0,-.754,3.421,5.093,.64,'ivory')
def gym():
    group('02 君复体育馆/主体')
    # West front in local -Y. Origin at the west wall, aligned to DJI_0134.
    with local(52.732,42.08,0,-pi*.5):
        w=38.81;d=55.96
        part('红砖墙身与檐下腰线')
        # Dense depth sections: the broad brick plane falls around 52.7,
        # the recessed glazed vestibule around 54.65 and the sign around 49.8.
        rect(-w*.5,3.426,w*.5,d,.052,17.343,'brick')
        for side in [-1,1]:
            rect(10.793*side,0,w*.5*side,3.464,.014,17.392,'brick')
            rect(10.793*side,-.062,(w*.5+.122)*side,3.462,.017,2.561,'stone')
        rect(-10.819,0,10.819,3.556,11.441,17.371,'brick')
        rect(-w*.5-.092,3.44,w*.5+.092,d+.097,.082,2.576,'stone')
        for zz,delta,h,m in [(2.61,.21,.214,'stone'),(14.82,.25,.129,'stone'),(16.63,.42,.218,'cap'),(17.13,.83,.47,'stone')]:
            box(0,d*.5,zz,w+delta,d+delta,h,m)
        for side in range(4):
            with plan_edge(0,d*.5,w,d,side) as L:
                n=14 if side%2==0 else 21
                for u in bays(.28,L-.28,n):
                    window(u,0,15.08,L/n-.237,1.304,2,'white',0,False)
                    if side!=0:
                        if side==2: window(u,0,2.95,1.837,1.18,2,'white',.23)
                        elif 5.1<u<L-5:
                            window(u,0,2.94,1.97,1.421,2,'alu')
                    with local(u,-.086,13.75):
                        raw([(-.227,0,0),(0,0,-.244),(.227,0,0),(0,0,.244)],[(0,1,2,3)],'stone')
                for u in span(.22,L-.22,n+1):
                    box(u,-.274,15.79,.241,.321,2.117,'header')
                    box(u,-.323,14.711,.318,.337,.172,'stone')
                for u in [1.3,L-1.3]:downpipe(u,0,.11,17.48)
        part('君复体育馆 · 石材门廊')
        for k in (-1,1):
            box(k*15.024,-.184,3.942,8.468,.433,2.931,'sandstone')
            window(k*15.119,-.411,2.72,7.558,2.142,6,'smoke',.32,False)
            box(k*15.136,-.428,5.572,8.714,.948,.76,'brick')
        part('门厅 · 压顶与荣誉墙')
        rect(-10.798,3.281,10.798,3.507,2.166,11.626,'recess')
        rect(-10.757,3.197,10.757,3.282,2.212,6.795,'officeGlass')
        # Framed panels glimpsed behind the vestibule. No invented text or names.
        for j in range(4):
            for i in range(15):
                x=(i-7)*1.177;z=2.998+j*.907
                box(x,3.147,z,1.092,.083,.821,'rail')
                box(x,3.091,z,.981,.054,.683,'city1' if (i+j)%3 else 'city0')
                box(x-.077,3.05,z,.66,.031,.424,'city4')
        for u in bays(-10.756,10.756,8):
            with local(u,1.936,2.179):
                for s in [-1,1]:
                    x=s*.674
                    for xx in [x-.637,x+.637]:box(xx,0,2.216,.064,.146,4.495,'alBronze')
                    for z in [.093,2.523,3.415,4.384]:box(x,0,z,1.292,.154,.083,'alBronze')
                    if abs(u)>6.063 or abs(u)<2.27 or s<0:
                        box(x,.015,2.223,1.249,.036,4.359,'vestibule')
                    if abs(u)<6.1:rod((x-s*.537,-.154,.737),(x-s*.537,-.154,1.891),.021,'gold',7)
            window(u,1.938,10.125,2.543,1.248,2,'white',0,False)
        box(0,2.072,8.371,21.529,.432,3.419,'rose')
        for u in span(-10.766,10.766,9):
            box(u,1.619,6.841,.303,.648,9.402,'header')
            box(u,1.244,10.024,.482,.144,.254,'stone')
        box(0,1.611,6.813,21.471,.679,.29,'stone')
        box(0,1.611,9.969,21.471,.679,.196,'stone')
        box(0,.924,11.91,22.144,2.416,1.051,'stone')
        box(0,.944,12.473,22.337,2.62,.149,'cap')
        for u in span(-5.74,5.74,5):
            box(u,-2.29,4.608,.619,.787,5.061,'ivory')
            box(u,-2.28,2.382,.702,.858,.375,'stone')
            for j in range(2):
                box(u,-2.316,4.805+j*1.582,.681,.842,.074,'coping')
        box(0,-.337,7.481,14.654,5.069,1.358,'stone')
        box(0,-.342,8.206,14.863,5.165,.118,'cap')
        panel(-7.043,-2.835,7.048,1.62,8.299,'roof')
        sign('君  复  体  育  馆',0,-2.917,7.513,9.827,1.054,'letter',serif=True,depth=.052)
        box(0,.183,1.101,32.935,6.514,2.201,'step')
        stairs(0,-8.077,.074,17.45,13,.164,.391)
        for u in span(-8.41,8.41,8):box(u,-.361,2.222,.018,4.97,.012,'reveal')
        for side in [-1,1]:
            box(side*13.021,-5.593,1.096,8.435,5.024,2.14,'sandstone')
            box(side*13.021,-5.604,2.172,8.72,5.167,.222,'cap')
            box(side*13.021,-5.601,2.319,8.654,5.101,.16,'soil')
        part('坡屋面 · 立边咬合与檐沟')
        # Cornice and ribbed metal panel profile, measured from camera 138.
        box(0,d*.5,17.736,41.36,59.14,1.196,'gutter')
        flat_roof(0,d*.5,18.132,41.42,59.37,1.126,'stone','cap')
        hip(0,d*.5,18.23,38.95,56.912,4.83,'gymRoof','gymRidge',inset=3.48,ribs=.387)
        hip(0,d*.5,23.085,31.99,49.952,.846,'gymRoof','gymRidge',ribs=.387)
        for side in range(4):
            with plan_edge(0,d*.5,41.42,59.37,side) as L:
                for x in np.arange(.662,L,2.951):
                    box(x,-.011,18.064,.031,.022,1.972,'gymRidge')
                box(L*.5,-.012,17.282,L,.019,.042,'seam')
        for k in (-1,1):
            for s in (-1,1):
                x=k*19.967;y=d*.5+s*28.796
                rod((x,y,18.13),(x,y,19.78),.052,'steel')
            box(k*18.71,d*.5-10.7,18.769,1.134,1.36,1.058,'vent')
        # Secondary east entry canopy
        with local(0,d,0,pi):
            box(0,-1.987,4.746,10.794,4.342,.354,'stone')
            for x in span(-5.03,5.03,8):box(x,-2.182,5.06,.123,4.216,.272,'alu')
            box(0,-2.134,4.973,10.365,4.128,.093,'glassG')
            window(0,0,.4,6.72,3.897,6,'door')
def build():
    x,y,s=calib['pool_align']
    with local(x,y,0,0,s):
        spring()
        dripwall()
        gate()
        gym()
