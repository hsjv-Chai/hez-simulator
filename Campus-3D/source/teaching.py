"""Teaching precinct. Coordinates from the LiDAR-free video bundle:
the oblique rear facade is the plane y-x=126.8; the opposite side follows
the 134 alignment. Classrooms and office interiors are not represented.
"""
from details import *
def eave_roof(x,y,z,w,d,rise=1.94,channels=True):
    rim(x,y,z,w,d)
    box(x,y,z+.554,w+.29,d+.29,.483,'sandstone')
    box(x,y,z+.813,w+.37,d+.37,.091,'gutter')
    box(x,y,z+.921,w+.43,d+.43,.143,'header')
    if channels:
        m=min(d*.44,3.87)
        hip(x,y-.5*d+.5*m,z+1.04,w+.064,m+.05,rise,'tile','ridge',inset=m*.477,ribs=.219)
        hip(x,y+.5*d-.5*m,z+1.04,w+.064,m+.05,rise,'tile','ridge',inset=m*.477,ribs=.219)
        flat_roof(x,y,z+1.205,w-.17,d-2*m,.769,'stone')
        for i in [-1,1]:box(x+i*(w*.5-.48),y,z+1.929,.625,d-2*m+.035,1.604,'redTile')
        for i in np.arange(-w*.5+3.,w*.5,4.75):
            box(x+i,y,z+1.718,.102,d-2*m,.222,'stone')
    else:hip(x,y,z+.995,w+.47,d+.47,rise,'tile','ridge',hip=.5,ribs=.228)
def office_back(L,start=0.):
    # 0124: upper narrow casements alternate with equipment screens.
    for i,u in enumerate(bays(.24,L-.24,15)):
        window(u,0,12.986,1.615,2.231,2,'white',.25,True)
        if i%2==0 or i in [3,4,5]:ac(u+.505,0,12.145,True,True)
    for i,u in enumerate(bays(.36,L-.36,8)):
        window(u,0,8.766,3.839,2.532,5,'white',.29,True)
        box(u,-.094,8.519,3.946,.242,.491,'wall')
        if i<7:ac(u+2.293,0,8.426,True,True);ac(u+2.293,0,9.18,True,True)
        if u<11:window(u,0,4.082,3.66,2.316,5,'white',.218)
def administration():
    group('03 行政与教学/行政楼 · 斜向门廊')
    part('石材大阶与宽台')
    outline=[(-57.8,36.05),(-51,36.05),(-34.36,52.92),(-25.5,60.67),(-19.62,71.5),(-30.15,80.8),(-41.1,71.4),(-65,49.3)]
    base=Polygon(outline)
    for i in range(7):poly(base.buffer((6-i)*.399,join_style=2),.087+.175*(i+1),'step',.07+i*.175)
    band(base,.093,1.325,'stepEdge')
    # Oblique arcade assembly. Local X points north-east.
    with local(-68.234,58.566,0,pi*.25):
        L=41.213;D=18.31
        part('上部主体 · 两层')
        # Unobstructed through-passage underneath.
        rect(-1.05,-D,L,0,6.581,16.18,'brick')
        rect(28.63,-D,L,0,1.26,6.638,'brick')
        rect(-.52,-D,L,-.04,1.22,1.69,'step')
        rect(.015,-D-.125,29.67,.105,6.22,6.641,'stone')
        for y in (-D,-.06):
            box(20.68,y,6.917,41.223,.293,.189,'sandstone')
            box(20.683,y,12.003,41.225,.099,.129,'sandstone')
        for i,x in enumerate([1.92,4.98,6.9,10.14,17.32,20.71,22.63,26.04]):
            for j,y in enumerate((-D+.679,-12.06,-6.256,-.732)):
                if j in (1,2) and i in (0,2,5):continue
                box(x,y,3.988,.857,.904,4.783,'stone')
                box(x,y,2.182,1.048,1.071,1.145,'sandstone')
                box(x,y,6.101,1.06,1.11,.662,'header')
                for z in span(2.902,5.661,6):box(x,y,z,.868,.92,.037,'coping')
                if j==3:box(x,.072,6.264,.69,.366,1.031,'ivory')
        for x in [3.31,13.89,24.05]:box(x,-9.22,5.981,.366,D-.202,.499,'stone')
        part('北立面 · 门洞与窗楣')
        with local(L,0,0,pi):
            office_back(L)
            downpipe(.92,0,1.7,16.23)
            box(7,-1.337,3.198,13.42,2.814,.164,'alu')
            for x in span(.41,13.56,13):beam((x,0,3.379),(x,-2.838,3.14),.093,'pipe')
            box(7,-1.34,3.248,13.29,2.687,.126,'glassB')
        part('东南立面 · 外廊及入口')
        with local(0,-D):
            for u in bays(.42,L-.42,15):
                window(u,0,12.812,1.54,2.281,2,'white')
            for u in bays(.375,L-.375,8):
                window(u,0,8.332,3.781,2.481,5,'white',.287)
            window(34.4,0,1.723,6.75,3.455,6,'door')
            for j in [2.25,28.91]:
                box(j,-.324,3.66,3.602,.572,4.734,'plaster')
                box(j,-.67,3.447,2.824,.13,1.299,'gateText')
            # Gallery base on the forecourt steps
            box(14,-D*.348,1.022,5.861,1.11,.814,'gateStone')
            pts=[(11.27+i*.067,-D*.348,1.643+.266*sin(i*.165)) for i in range(82)]
            line(pts,.068,'brass',8)
        part('檐带 · 凹槽灰瓦坡顶')
        eave_roof(20.04,-D*.5,16.171,42.38,D,1.91)
        ducts(1.52,-9.18,17.465,20.362)
        for u in [3.5,8.1,12.5,17.1]:roof_unit(u,-10.5,17.425,.72)
        # Glazed beacon / stair tower, measured from the NW and NE.
        part('塔冠 · 砖柱、横向百叶与单坡盖板')
        with local(30.617,-11.142):
            box(0,0,19.616,6.052,6.35,6.497,'brick')
            box(0,0,22.68,5.965,6.08,7.453,'wallGlass')
            for x in (-2.931,2.931):
                for y in (-2.966,2.966):
                    box(x,y,20.206,1.08,1.08,5.67,'brick')
                    box(x,y,24.737,.384,.384,3.993,'stone')
            for zz in [18.832,19.962,21.107,22.196,23.214,24.054,24.894,25.72]:
                box(0,0,zz,6.609,6.72,.155,'cap')
                box(0,0,zz+.104,6.41,6.541,.065,'steel')
            for side in range(4):
                with plan_edge(0,0,6.06,6.143,side) as wide:
                    for u in [1.81,3.03,4.25]:box(u,-.031,23.21,.037,.075,5.817,'alu')
            for x in [-1.977,1.977]:
                for y in [-1.918,1.918]:
                    h=1.7+.158*y
                    box(x,y,26.11+.5*h,.27,.284,h,'stone')
            v=[(x,y,27.63+y*.134+z) for z in (0,.18) for x,y in [(-3.54,-3.73),(3.54,-3.73),(3.54,3.73),(-3.54,3.73)]]
            raw(v,BOXF,'cap')
            mast(-2.88,2.88,26.014,2.157)
        part('门廊西阶 · 弧形踏步与草间铺石')
        # Concave tread trace, fitted to the near vertical pass in 0124.
        def shoulder(u):
            return 4.78+.0197*(u-23.838)**2+.00068*max(0,15-u)**3
        us=span(6.911,29.376,75)
        for j in range(8):
            arc1=[(u,shoulder(u)-.348*j) for u in us]
            path=arc1+[(29.376,-.29),(6.911,-.29)]
            poly(path,.311+j*.196,'step',.081+j*.193)
            line([(x,y,.28+j*.196) for x,y in arc1],.019,'stepEdge',4,square=True)
            for u in np.arange(7.257+.491*(j%2),29.3,1.161):
                a=shoulder(u)-.348*j
                panel(u-.005,a-.344,u+.005,a,.312+j*.196,'seam')
        # The two small stone bowls at the edge of the portico.
        for x in (8.728,19.425):
            lathe(x,1.566,[(.327,1.618),(.438,1.701),(.394,1.776),(.295,1.797),(.263,1.938),(.553,2.051),(.675,2.294),(.699,2.328),(.692,2.382),(.621,2.382),(.604,2.299)],'stone',32)
            tube(x,1.566,2.207,2.338,.616,'soil',30)
        step_u=7.034
        while step_u<29.13:
            x=step_u;y=shoulder(x)
            a=atan2(shoulder(x+.1)-y,.1)
            with local(x,y):
                with local(-sin(a)*.958,cos(a)*.958,0,a):
                    box(0,0,.037,.451,1.674,.147,'granite')
            step_u+=.559*cos(a)
        part('回廊下 · 地面拼花与挑檐护角')
        for x in span(.653,28.153,14):
            for y in span(-16.872,-1.234,9):
                with local(x,y,0,.785):
                    box(0,0,1.694,.223,.223,.021,'seam')
    # Main return of the office block, parallel to the avenue.
    group('03 行政与教学/行政楼 · 东西翼')
    part('行政西翼')
    rect(-102.51,43.41,-63.35,58.493,.693,16.183,'brick')
    rect(-108.52,44.13,-97.16,58.08,.423,12.47,'brick')
    box(-84.224,51.183,.428,51.342,14.684,.823,'sandstone')
    for side,y,a in [(1,58.493,pi),(0,43.41,0)]:
        with local(-68.251 if side else -102.51,y,0,a):
            for i,u in enumerate(bays(.119,34.254,12)):
                window(u,0,12.61,1.62,2.464,2,'white',.256)
                ac(u-.627,0,11.724,True,False)
                if i%3==1:downpipe(u+1.291,0,.82,16.311)
            for j in range(3):
                for i,u in enumerate(bays(.16,34.24,7)):
                    window(u,0,1.632+3.56*j,3.679,2.281,5,'white')
                    if i<6:ac(u+2.132,0,1.312+j*3.57,True,True)
            box(17.096,-.066,12.104,34.224,.114,.206,'stone')
    part('西翼坡屋面及设备层')
    eave_roof(-82.929,50.958,16.182,39.53,15.117,1.88)
    roof_shed(-64.415,51.254,17.26,4.242,7.127,3.28,'brick',False)
    eave_roof(-103.97,51.019,12.472,9.384,14.003,1.621,False)
    part('圆窗楼梯间')
    rect(-107.568,50.631,-101.862,59.976,.918,15.38,'brick')
    flat_roof(-104.715,55.304,15.382,5.828,9.49,.414,'stone')
    for j in range(3):
        with local(-104.718,59.975,0,pi):
            window(0,0,1.71+j*3.867,3.978,3.301,5,'white',.45)
        with local(-107.567,52.55,0,-pi*.5):
            window(0,0,2.14+j*3.911,1.41,2.68,2)
    rod((-104.726,59.89,13.95),(-104.726,60.14,13.95),.733,'ivory',32,caps=True)
    rod((-104.726,60.144,13.95),(-104.726,60.166,13.95),.605,'glassB',32,caps=True)
    downpipe(-107.362,60.113,1.061,15.111)
    flat_roof(-74,51.2,17.392,16.39,4.85,.38,'wall',rain=False)
    mast(-104,54,15.75,1.57)
def classroom(name,y,off=0):
    group('03 行政与教学/'+name)
    L=58.77
    H=17.94
    with local(-27.03+off,y):
        part('教学楼主体与内凹走廊')
        rect(0,2.178,L,10.568,.451,H,'brick')
        rect(0,-.243,L+.289,10.813,.022,.887,'sandstone')
        for j in range(4):
            h=1.038+j*4.195
            rect(0,-.023,L,2.32,h-.354,h,'wall')
            for n,u in enumerate(bays(.306,L-.31,6)):
                window(u-1.276,2.174,h+.85,4.316,2.288,5,'white')
                window(u+2.412,2.172,h,1.919,3.05,2,'door')
                if j>0:rail(u-4.449,u+4.449,.11,h,1.135,'rail')
                if n%2:box(u-3.941,.65,h+3.59,.397,.489,.221,'lamp')
        for i,u in enumerate(span(.22,L-.211,7)):
            w=.586 if i==0 or i==6 else 1.21
            box(u,.643,9.156,w,1.373,H-.53,'brick')
            box(u,.042,9.14,w*.76,.328,H-.5,'redTile')
            if i in [1,3,5]:downpipe(u+.613,.124,.87,17.942)
        part('北立面窗带与防晒百叶')
        with local(L,10.568,0,pi):
            for j in range(4):
                h=1.039+j*4.195
                for i,u in enumerate(bays(.478,L-.53,12)):
                    xw=3.577 if i%2==0 else 3.331
                    window(u,0,h+.922,xw,2.484,4 if i%2 else 5,'white',.29)
                    if i%2==1:
                        ac(u-2.283,0,h+.757,True,False)
                    if j>0:
                        rail(u-xw*.5,u+xw*.5,-.352,h+.886,.71,'alu','bar')
                        box(u,-.227,h+.852,xw+.188,.467,.124,'header')
                    if (i+2*j)%5==3:box(u,-.205,h+2.465,xw-.15,.042,1.316,'shutter')
            for u in (4.821,19.294,38.824,53.921):downpipe(u,0,.58,H)
            for zz in (4.881,9.082,13.259):box(L*.5,-.056,zz,L,.12,.163,'sandstone')
        part('东端玻璃梯厅与侧面圆窗')
        rect(L-6.837,-.372,L+.57,5.571,.94,20.217,'brick')
        flat_roof(L-3.123,2.569,20.202,7.644,6.064,.601,'brick')
        for z in [18.211,18.706,19.281,20.019]:
            box(L-3.156,2.55,z,7.556,6.143,.13,'stone')
        with local(L+.575,0,0,pi*.5):
            for h in range(4):
                zz=.979+h*4.207
                box(2.627,-.419,zz+1.726,4.217,.782,3.534,'glassD')
                window(2.627,-.816,zz+.143,3.995,3.353,5,'curtain',.282,False,0)
                for u in [.481,4.76]:
                    box(u,-.449,zz+1.773,.065,.771,3.56,'alu')
                    box(u,-.761,zz+1.773,.091,.091,3.56,'alu')
                box(2.627,-.484,zz+3.83,4.245,1.06,.615,'stone')
            rod((2.611,-.02,18.589),(2.611,-.161,18.589),.661,'ivory',32,caps=True)
            rod((2.611,-.17,18.589),(2.611,-.189,18.589),.527,'glassG',32,caps=True)
            for k in (-.198,.198):box(2.61+k,-.221,18.589,.044,.053,.976,'ivory')
        part('双坡与屋面管线')
        rim(L*.5,5.267,H,L,10.646)
        flat_roof(L*.5,5.183,H+.367,L+.161,10.74,.795,'brick')
        hip(L*.5,8.541,H+.911,L+.233,4.417,1.523,'tile','ridge',ribs=.208)
        hip((L-6.82)*.5,1.283,H+.884,L-6.74,3.497,1.131,'tile','ridge',ribs=.235)
        ducts(2.28,4.794,18.394,L-10.87)
        for u in span(4.867,L-8.465,8):box(u,4.864,19.249,.172,3.711,.285,'coping')
        mast(1.329,5.929,H+.621,2.09)
        for xx in [8.76,11.58,15.121]:roof_unit(xx,5.923,H+.39,.557)
        part('东入口与遮阳挑板')
        stairs(L-2.809,-2.337,.096,6.81,6,.15,.33)
        window(L-2.807,-.377,.999,3.917,3.057,4,'door')
        box(L-2.804,-1.362,4.42,6.679,2.145,.251,'stone')
def links():
    group('03 行政与教学/连廊与楼梯间')
    part('教学楼 · 西侧连楼')
    rect(-35.93,81.04,-26.501,120.698,.17,17.217,'brick')
    with local(-26.5,81.88,0,pi*.5):
        for j in range(4):
            for u in bays(.81,28.299,4):
                zz=2.068+4.121*j
                window(u,0,zz,4.8,1.066 if j%2 else 2.069,5,'white',.328)
        for u in [1.12,28.18]:downpipe(u,0,.55,17.262)
    with local(-35.931,120.48,0,-pi*.5):
        for j in range(4):
            for u in bays(1.137,36.538,7):
                window(u,0,1.925+j*4.21,3.54,2.38,4,'white')
                if j>0:ac(u+1.51,0,1.319+j*4.21)
        box(19.427,-1.24,3.83,36.2,2.67,.197,'glassG')
        for x in span(1.26,37.722,12):box(x,-1.243,3.986,.127,2.741,.167,'pipe')
    rim(-31.211,100.84,17.216,9.51,39.189)
    flat_roof(-31.212,100.843,17.511,9.661,39.738,1.337,'brick')
    ducts(-32.043,86.023,17.674,24.925,pi/2)
    for yy in [97.47,103.23,108.18]:skylight(-29.84,yy,17.529,2.126,2.14)
    part('希文楼至钱宁楼 · 高架连廊')
    rect(-24.278,118.93,-14.732,144.102,4.608,17.916,'brick')
    rect(-23.82,122.497,-15.118,139.737,4.166,4.627,'stone')
    for x in (-22.911,-15.788):
        for y in [123.008,129.98,138.857]:box(x,y,2.201,.892,.824,4.285,'stone')
    for side in [-1,1]:
        with local(-14.732 if side>0 else -24.278,121.983 if side>0 else 139.98,0,pi/2*side):
            for j in range(3):
                for u in bays(0,17.91,4):
                    window(u,0,5.68+4.245*j,3.281,2.812,4,'white',.28)
                    box(u,-.116,5.384+4.245*j,3.42,.262,.585,'plaster')
            rim(9.,.13,17.984,18.65,.103,scale=.65)
    flat_roof(-19.535,130.86,17.96,9.957,22.09,.893,'brick')
    ducts(-20.81,123.812,18.1,13.72,pi/2)
def build():
    administration()
    classroom('仲云楼 · 南教学楼',78.452)
    classroom('希文楼 · 北教学楼',110.529,-.21)
    links()
