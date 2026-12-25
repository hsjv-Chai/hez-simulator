"""Northeast campus, track and sports buildings."""
from details import *
import academy_grid as grid
def solar(x,y,z,cols,rows):
    for j in range(rows):
        for i in range(cols):
            with local(x+i*1.14,y+j*2.231,z):
                # Tilt each real module; leave visible mounting feet and busbars.
                for dx in (-.453,.452):
                    for dy,h in [(-.81,.183),(.81,.592)]:box(dx,dy,h*.5,.043,.062,h,'alu')
                def inclined(x,y,z):return (x,y,.403+.241*y+z)
                pts=[inclined(xx,yy,h) for h in (0,.07) for xx,yy in [(-.55,-1.045),(.55,-1.045),(.55,1.045),(-.55,1.045)]]
                raw(pts,BOXF,'alu')
                face([inclined(xx,yy,.077) for xx,yy in [(-.534,-1.024),(.534,-1.024),(.534,1.024),(-.534,1.024)]],'solar')
                for g in [-.27,0,.27]:beam(inclined(g,-1,.085),inclined(g,1,.085),.007,'steel')
                beam(inclined(-.534,0,.084),inclined(.534,0,.084),.014,'steel')
def tower():
    group('06 鹤琴书院/主楼')
    x0=grid.WEST;y0=grid.SOUTH;w=grid.WIDTH;d=grid.DEPTH
    with local(x0,y0):
        part('基座 · 架高门厅')
        rect(.02,.163,w-.02,d,-.014,10.197,'plaster')
        rect(-.48,-.43,w+.48,d+.43,.042,.823,'sandstone')
        rect(-.39,-.35,w+.39,d+.35,9.496,10.291,'stone')
        rect(.19,.37,w-.19,d-.307,10.261,39.86,'redTile')
        rect(-.085,-.1,w+.085,d+.1,38.517,47.67,'stone')
        for side in range(4):
            with plan_edge(w*.5,d*.5,w,d,side) as L:
                n=5 if side%2==0 else 3
                for u in bays(.82,L-.82,n):
                    window(u,-.055,.95,L/n*.552,5.135,6 if not side%2 else 5,'black',.342)
                    window(u,-.055,7.058,L/n*.549,1.771,6 if not side%2 else 5,'smoke',0)
                for u in span(.97,L-.97,n+1):
                    box(u,-.241,4.992,1.86,.916,9.3,'stone')
                    box(u,-.28,9.398,2.221,1.134,.541,'cap')
                    box(u,-.258,1.101,2.154,1.027,1.406,'sandstone')
        L=29.563;cx=w*.5
        box(cx,-1.168,9.604,L,2.883,2.441,'stone')
        box(cx,-1.363,10.829,L+.52,3.121,.348,'cap')
        panel(cx-L*.5+.24,-2.676,cx+L*.5-.21,-.09,11.029,'roof')
        for u in span(cx-13.606,cx+13.606,4):
            box(u,-1.292,4.558,1.803,2.514,8.357,'stone')
            box(u,-1.322,8.367,1.928,2.734,.317,'coping')
            box(u,-1.323,1.031,1.982,2.738,.585,'sandstone')
            for j in range(6):box(u,-2.55,1.623+j*1.188,1.797,.026,.022,'coping')
        sign('鹤  琴  书  院',cx,-2.654,9.571,11.089,1.491,'letter',serif=True,depth=.1)
        window(cx,-.041,.79,6.968,5.241,6,'door',.34)
        rect(12.673,-3.584,w-12.673,.126,.078,.81,'step')
        stairs(cx,-5.632,.087,w-25.16,5,.145,.414)
        box(cx,-1.711,.822,4.024,2.867,.057,'track')
        for u in grid.PLANTERS:
            box(u,-3.491,.423,2.872,1.667,.778,'cap')
            box(u,-3.491,.867,2.657,1.524,.23,'soil')
        part('书院 · 面砖与束柱')
        for side in range(4):
            with plan_edge(w*.5,d*.5,w,d,side) as L:
                long=not side%2
                end=8.30 if long else 7.821
                count=5 if long else 1
                for k in [-1,1]:
                    x=L*.5+k*(L*.5-end*.5)
                    box(x,.013,24.945,end,.756,29.725,'brick')
                    for i in range(8):
                        base=9.792+i*3.767
                        opening_h=2.228 if i<7 else 1.65
                        if long:
                            window(x,-.388,base+.596,3.11,opening_h,3,'smoke',.242,False)
                            box(x,-.411,base+.182,3.259,.193,.92,'sandstone')
                        else:
                            for dx in (-1.76,1.76):
                                window(x+dx,-.372,base+.596,1.892,opening_h,2,'smoke',.261,False)
                                box(x+dx,-.416,base+.181,1.948,.179,.876,'stone')
                    box(x+k*end*.408,-.291,24.976,end*.223,.536,29.785,'redTile')
                for u in span(end,L-end,count+1):
                    box(u,.109,24.931,1.514 if long else 1.12,.837,29.793,'brick')
                    for i in range(3):box(u-.352+.361*i,-.323,24.73,.052,.039,27.327,'redTile')
                ww=(L-2*end)/count
                for j in range(8):
                    zz=9.664+j*3.767
                    if j%2==0:
                        box(L*.5,.152,zz+.143,L-2*end+.41,.499,.389,'brick')
                        box(L*.5,.083,zz-.012,L-2*end+.117,.52,.113,'rose')
                    for i,u in enumerate(bays(end,L-end,count)):
                        box(u,.149,zz+(.132 if j%2 else .309),ww-1.203,.571,.972 if j%2 else .271,'sandstone' if j%2 else 'brick')
                        for e in (-1,1):
                            width=(ww-(2.40 if long else 2.132))*.5
                            winx=u+e*(1.57 if long else (ww-.928)*.25)
                            window(winx,.204 if not long else .32,zz+.724,width,2.226 if j<7 else 1.61,4 if long else 5,'smoke',.276,False,variation=rng.randrange(5))
                            if j%2==1:rail(winx-width*.5,winx+width*.5,.036,zz+.711,.504,'darkMetal','bar')
                for u in span(.131,L-.131,2*(14 if long else 6)+1):
                    for low,high in [(38.542,40.156),(40.321,46.391),(46.614,47.308)]:
                        # Panel joints in the stone veneer run behind windows.
                        box(u,-.113,.5*(low+high),.023,.019,high-low,'seam')
                for z in [40.407,42.726,43.193,45.782,46.117]:
                    box(L*.5,-.116,z,L,.015,.031,'seam')
                # Paired cream upper storeys, continuous fascia and returns
                for j in range(2):
                    n=14 if long else 6
                    offsets=[(i-6.5)*grid.TOP_STEP for i in range(14)] if long else grid.SIDE_OFFSETS
                    for offset in offsets:
                        u=L*.5+offset
                        window(u,-.112,40.531+j*2.867,1.922 if long else 2.09,2.02,3,'smoke',.249,False)
                        if j==1:rail(u-.963,u+.963,-.294,43.443,.42,'alu','bar')
                # Intermediate ribs are midway between surveyed opening centres.
                for dx in [-L*.5+.67]+[(a+b)*.5 for a,b in zip(offsets,offsets[1:])]+[L*.5-.67]:
                    box(L*.5+dx,-.105,43.36,.31,.133,6.196,'header')
                for zz,h,p in [(39.247,1.614,.689),(40.209,.168,.816),(46.483,.201,.498),(46.952,.645,.577),(47.364,.155,.815)]:
                    box(L*.5,-.134,zz,L+p,p,h,'stone' if h>.22 else 'cap')
        with local(0,0,-.582):
            part('檐带与灰瓦')
            flat_roof(w*.5,d*.5,48.273,w+.293,d+.32,.776,'stone')
            for k in [-1,1]:
                hip(w*.5,d*.5+k*(d*.5-.783),48.061,w+.644,2.874,1.372,'tile','ridge',ribs=.236)
                hip(w*.5+k*(w*.5-.914),d*.5,48.114,2.791,d+.238,1.341,'tile','ridge',ribs=.227)
            part('光伏阵列、风冷机组与线槽')
            roof_shed(12.872,15.964,48.32,5.244,8.379,2.934,'stone')
            roof_shed(28.006,11.993,48.322,7.382,6.148,2.249,'whBrick',False)
            roof_shed(35.311,21.241,48.329,9.145,3.529,2.026,'stone',False)
            for j in range(2):
                for i in range(10):
                    roof_unit(23.241+i*1.356,3.772+j*1.215,48.322,1.043)
                    if i<6:roof_unit(22.343+i*1.389,20.111+j*1.3,48.322,.965)
            for i in range(7):roof_unit(5.141+i*1.602,10.198,48.354,.946)
            solar(40.048,4.012,48.322,12,7)
            solar(34.126,7.391,48.336,4,4)
            for y in (6.869,17.847):ducts(4.948,y,48.334,32.2)
            for i in (4.443,17.784,37.559):ducts(i,5.723,48.387,14.745,pi*.5)
            for u in (4.669,51.49):
                for v in (2.714,22.422):mast(u,v,48.358,2.48)
            for v in (4.377,7.568):
                box(8.529,v,48.939,7.511,.889,.908,'alu')
                for u in (4.897,12.159):tube(u,v,48.374,49.469,.428,'alu',12)
def faculty():
    group('05 生活区/教师公寓')
    part('沿游泳馆的窄楼')
    with local(87.421,183.776):
        w=12.591;d=44.667
        rect(0,0,w,d,.01,17.529,'rose')
        box(w*.5,d*.5,.241,w+.19,d+.28,.563,'sandstone')
        for side in (0,1,2,3):
            with plan_edge(w*.5,d*.5,w,d,side) as L:
                n=6 if side%2 else 2
                for u in bays(.01,L-.01,n):
                    box(u,.125,9.877,L/n-.518,.673,15.571,'brick')
                    for j in range(5):
                        h=1.086+3.318*j
                        window(u,-.257,h,L/n-1.521,2.187,5 if side%2 else 4,'alu',.135)
                        if side%2:ac(u+L/n*.334,-.481,h-.342,False)
                for u in [.524,L-.526]:downpipe(u,-.26,.044,17.716)
        part('空调平台与端部楼梯间')
        flat_roof(w*.5,d*.5,17.728,w+.212,d+.183,1.011,'rose')
        roof_shed(2.25,4.716,17.756,3.99,4.011,2.566,'rose')
        for y in (8.981,21.778,34.812):
            for j in range(4):roof_unit(4.857,y+1.35*j,17.769,1.125)
        for u in [6.536,8.29]:ducts(u,2.331,17.774,40.031,pi*.5)
        for y in np.arange(4.017,42.9,3.21):roof_unit(11.241,y,17.761,.589)
def build():
    tower();faculty();swim();vault()
    lane_marks();training();volleyball();basketball()
def swim():
    group('07 运动区/游泳馆')
    part('泳馆主体 · 砖墙与檐口')
    w,d=32.421,58.811
    with local(54.963,174.398):
        rect(0,0,w,d,.061,10.562,'rose')
        box(w*.5,d*.5,.457,w+.17,d+.24,.794,'sandstone')
        box(w*.5,d*.5,10.673,w+.465,d+.443,.377,'stone')
        box(w*.5,d*.5,10.996,w+.746,d+.681,.272,'alu')
        for side in (0,1,2,3):
            with plan_edge(w*.5,d*.5,w,d,side) as L:
                n=8 if side%2 else 5
                for i,u in enumerate(bays(.64,L-.64,n)):
                    if side%2!=0:
                        window(u,0,1.637,L/n-.915,1.961,7,'alu',.225)
                        window(u,0,5.924,L/n-1.29,3.268,6,'smoke',.314)
                    elif i in (1,2,3):
                        window(u,0,1.139,L/n-2.07,7.758,4,'black',.37,False)
                        box(u,-.156,4.715,L/n-1.697,.382,.445,'sandstone')
                        rail(u-2.12,u+2.12,-.502,5.037,.856,'steel','bar')
                    else:window(u,0,6.454,3.942,2.527,5,'white')
                for u in span(.409,L-.405,n+1):
                    box(u,-.154,5.298,.468,.345,10.145,'brick')
                    if u<2 or u>L-2:downpipe(u,0,.26,10.589)
                for u in span(.311,L-.312,n+1):box(u,-.041,9.808,.261,.152,.717,'cap')
        part('浅拱金属屋面与连续排水沟')
        def ht(x):return 13.625-2.489*((x-w*.5)/(w*.5))**2
        def skin(y0,y1,x0,x1,offset,mat,n=48):
            pts=[(x,y,ht(x)+offset) for y in [y0,y1] for x in span(x0,x1,n+1)]
            raw(pts,[(i,i+1,i+n+2,i+n+1) for i in range(n)],mat,True)
        skin(-.06,d+.04,-.161,w+.161,0,'swimRoof')
        # Cleat joints and perimeter flashing
        for y in (-.042,d+.044):
            p=[(x,y,ht(x)) for x in span(-.16,w+.16,46)]
            q=[(x,y,11.049) for x,_,z in p]
            strip(q,p,'glassB',flip=y>d)
            line(p,.084,'alu',7)
            for x in span(.58,w-.58,34):box(x,y,11.04+(ht(x)-11.04)*.5,.049,.131,ht(x)-11.033,'alu')
        for y in np.arange(.24,d-.09,.454):
            p=[(x,y,ht(x)+.01) for x in span(-.04,w+.04,19)]
            line(p,.018,'swimEdge',4)
        for x in [.084,w-.084]:box(x,d*.5,11.173,.288,d,.158,'gutter')
        part('八道弧形天窗')
        for y in span(4.393,d-4.614,8):
            skin(y-1.076,y+1.076,6.916,w-6.682,.196,'glassD',22)
            skin(y-.812,y+.812,7.003,w-6.764,.258,'roofGlass',22)
            for v in [y-.989,y+.989,y]:
                p=[(x,v,ht(x)+.297) for x in span(6.912,w-6.658,20)]
                line(p,.084 if v!=y else .037,'darkMetal',6)
            for x in span(6.912,w-6.658,13):box(x,y,ht(x)+.302,.069,2.099,.094,'darkMetal')
            for v in [y-1.061,y+1.061]:
                p=[(x,v,ht(x)+.204) for x in span(6.912,w-6.658,22)]
                strip([(x,v,z-.229) for x,v,z in p],p,'darkMetal')
        for x in (10.241,22.302):box(x,d*.5,ht(x)+.076,.142,d-.55,.127,'darkMetal')
        part('游泳馆入口')
        window(w*.5,-.114,.566,6.013,3.453,6,'door')
        box(w*.5,-1.332,4.092,8.355,2.988,.242,'glassB')
        for u in span(12.235,20.398,9):box(u,-1.329,4.22,.094,2.89,.117,'alu')
        stairs(w*.5,-1.417,.082,8.137,4,.133,.35)
def vault():
    group('07 运动区/球场与看台')
    part('白色大跨膜顶 · 抛物线主拱')
    # Shape samples from transverse stereo sections at the north end.
    x0=59.757;x1=97.736
    y0=68.128;y1=162.456
    def roof(x):
        u=(x-79.213)/19.417
        return 16.097-5.442*u**2-2.041*u**4
    def surface(x0,x1,y0,y1,fun,mat,th=.092,subs=64):
        base=[(x,fun(x)) for x in span(x0,x1,subs+1)]
        a=[(x,y0,z) for x,z in base];b=[(x,y1,z) for x,z in base]
        strip(a,b,mat,smooth=True)
        at=[(x,y0,z-th) for x,z in base];bt=[(x,y1,z-th) for x,z in base]
        strip(at,bt,'canvasD',smooth=True,flip=True)
        strip(at,a,'canvasEdge');strip(b,bt,'canvasEdge')
        for x in [x0,x1]:box(x,(y0+y1)*.5,fun(x)-.5*th,.1,y1-y0,th+.08,'truss')
    surface(x0,x1,y0,y1,roof,'canvas')
    for y in span(y0+.017,y1-.017,31):
        q=[(x,y,roof(x)+.022) for x in span(x0,x1,37)]
        line(q,.022,'canvasEdge',5)
    # Repeated tensile scallops along the west edge.
    yspan=(y1-y0)/15
    for i in range(15):
        y=y0+(i+.5)*yspan
        ps=[]
        for j in range(21):
            a=j*pi/20
            x=x0+2.031*sin(a)
            ps.append((x,y-yspan*.499*cos(a),roof(x)+.046))
        qs=[(x0-.014,yy,roof(x0)+.022) for _,yy,z in ps]
        strip(qs,ps,'canvasL',smooth=True,flip=True)
        line(ps,.029,'canvasEdge',5)
    part('白色钢桁架 · 斜撑与拉杆')
    def truss(x0,x1,y,fun,delta=1.138,n=22,second=False):
        outer=[(x,y,fun(x)-.197) for x in span(x0,x1,n+1)]
        inner=[(x,y,fun(x)-delta) for x in span(x0,x1,n+1)]
        line(outer,.125 if not second else .089,'truss',8)
        line(inner,.109 if not second else .071,'truss',8)
        for j in range(n):
            rod(outer[j],inner[j],.048,'truss',6)
            rod(outer[j+(j%2)],inner[j+1-(j%2)],.059,'truss',6)
    for i,y in enumerate(span(y0+.233,y1-.238,16)):
        truss(x0,x1,y,roof)
        for x in [x0+.47,x1-.536]:
            h=roof(x)-1
            tube(x,y,.002,.735,.393,'concrete',12)
            tube(x,y,.669,1.038,.37,'truss',10,.242)
            tube(x,y,.98,h*.75,.203,'truss',10)
            for k in [-1,1]:
                dy=2.757 if (y>y0+3.463 and k<0) or (y<y1-3.463 and k>0) else .083
                rod((x,y,h*.41),(x,y+dy*k,h+.433),.137,'truss',8)
            rod((x,y,h*.64),(x,y,h+.537),.151,'truss',10)
    for x in span(x0+.49,x1-.49,9):
        rod((x,y0,roof(x)-.349),(x,y1,roof(x)-.349),.073,'truss',8)
    part('东侧悬臂看台顶棚')
    a=95.328;b=112.153;v0=69.862;v1=161.263
    def second(x):
        t=(x-a)/(b-a)
        return 12.261+3.326*sqrt(max(0,1-(t-1.)**2))-.958*t*t
    surface(a,b,v0,v1,second,'canvasL',.261,48)
    for y in span(v0+.088,v1-.083,23):line([(x,y,second(x)+.025) for x in span(a,b,40)],.023,'canvasEdge',5)
    for y in span(v0+.29,v1-.29,13):
        truss(a,b,y,second,.779,15,True)
        tube(100.917,y,.397,13.483,.261,'truss',12)
        rod((100.917,y,7.238),(110.958,y,13.548),.139,'truss',8)
    part('阶梯看台 · 座椅与通道')
    rect(97.978,v0,102.781,v1,.021,5.704,'concrete')
    for i in range(10):
        x=102.727+i*.821
        h=5.745-i*.503
        rect(x,v0,x+.838,v1,.052,h,'step')
        for j in range(8):
            y=v0+11.409*j+1.416
            for v in span(y,y+8.468,14):
                instance(asset('看台座椅 · '+str(j%2),lambda:seat(j%2)),'座椅',x+.314,v,h,angle=pi*.5)
    for i in range(8):
        y=v0+11.414*i+.343
        with local(111.208,y,0,pi*.5):stairs(0,0,.324,.926,30,.179,.278)
    with local(102.355,v0,0,pi*.5):rail(0,v1-v0,0,5.82,1.121,'steel','bar')
def seat(k):
    box(0,0,.185,.42,.32,.357,'cap')
    box(0,0,.379,.507,.421,.096,'seatB' if k else 'seatA')
    box(0,.167,.566,.492,.087,.302,'seatB' if k else 'seatA')
def goal(x,y,w=7.14,h=2.352,ang=0):
    key='球门｜%.2fm'%w
    def create():
        d=w*.182
        for k in [-1,1]:
            u=k*w*.5
            rod((u,0,.02),(u,0,h),.049,'ivory',8)
            line([(u,0,h),(u,d*.7,h),(u,d,.059),(u,0,.059)],.032,'net',7)
            rod((u,d*.73,.03),(u,0,1.193),.028,'ivory',6)
            for j in range(7):
                f=(j+1)/8
                rod((u,0,h*f),(u,d*(1-.3*f),h*f),.0065,'net',4)
        rod((-w*.5,0,h),(w*.5,0,h),.053,'ivory',10)
        for z in span(.073,h,14):
            a=d*(1-.3*z/h)
            rod((-w*.5,a,z),(w*.5,a,z),.008,'net',4)
        for u in span(-w*.49,w*.49,max(12,int(w/.215))):
            line([(u,0,h),(u,d*.7,h),(u,d,.042)],.008,'net',4)
    instance(asset(key,create),'训练球门',x,y,.105,angle=ang)
def smallpitch(x,y):
    with local(x,y,.15):
        w=32.36;d=16.826
        ribbon([(-w*.5,-d*.5),(w*.5,-d*.5),(w*.5,d*.5),(-w*.5,d*.5)],.067,.016,'ochre',True)
        ribbon([(0,-d*.5),(0,d*.5)],.055,.02,'ochre')
        circle(0,0,2.991,.027,.063,'ochre',64)
        for k in [-1,1]:
            with local(k*w*.5,0,0,k*pi/2):
                goal(0,0,2.91,1.65,-pi)
                ribbon(arc(0,0,6.661,0,pi,48),.067,.019,'ochre')
                tube(0,5.817,.012,.029,.091,'ochre',10)
def lamp(x,y,angle=0,height=24):
    with local(x,y,0,angle):
        tube(0,0,0,.697,.563,'concrete',10)
        tube(0,0,.682,1.584,.327,'pole',12)
        tube(0,0,1.41,height,.147,'pole',12,.092)
        box(0,0,height+.28,.132,.14,1.06,'steel')
        for z in [height-.82,height-.088]:
            box(0,0,z,3.259,.117,.131,'pole')
            for xx in (-1.151,-.411,.411,1.151):
                box(xx,-.192,z+.142,.618,.327,.432,'darkMetal')
                box(xx,-.37,z+.121,.554,.077,.39,'lamp')
                box(xx,-.333,z+.353,.667,.307,.069,'pole')
                box(xx,-.194,z+.047,.688,.042,.052,'steel')
        for v in [-1.324,1.324]:rod((0,0,height-2.16),(v,0,height-.819),.047,'steel')
def lane_marks():
    group('07 运动区/田径场')
    part('红跑道 · 8 道')
    a=calib['track'];x=a['x'];y=a['y'];r=a['radius'];D=a['straight'];lane=a['lane']
    low=y-D*.5;high=y+D*.5;out=r+8*lane
    def stadium(rr):
        return arc(x,high,rr,0,pi,104)+arc(x,low,rr,pi,TAU,104)
    outline=Polygon(stadium(out+1.01)).union(bounds(114.671,42.634,143.347,170.048))
    outline=outline.union(bounds(195.936,71.154,215.581,129.874))
    poly(outline,.097,'track',-.036)
    band(outline,.196,.11,'reveal',.06)
    band(Polygon(stadium(r-.203)),.283,.125,'poolEdge',.096)
    for i in range(9):
        ribbon(stadium(r+i*lane),.051 if i not in [0,8] else .077,.131,'whiteLine',True)
    # Flat crossing lines, sprint straights and staggered curved starts.
    for yy in (high,low,low-9.432,165.192):
        panel(x-out,yy-.034,x-r,yy+.034,.142,'whiteLine')
    for k in range(9):
        xx=x-r-k*lane
        panel(xx-.027,high,xx+.027,169.123,.138,'whiteLine')
        panel(xx-.023,43.384,xx+.023,low,.138,'softLine')
    for i in range(8):
        for u,v in [(low,pi),(high,0)]:
            for fac,delay in [(pi,.02),(TAU,.486)]:
                aa=v+(fac*i*lane+delay)/(r+(i+.5)*lane)
                p=[(x+R*cos(aa),u+R*sin(aa)) for R in [r+i*lane,r+(i+1)*lane]]
                ribbon(p,.076,.147,'whiteLine')
    for i in (0,1):
        for yy in (83.22,117.61,134.144,147.124):
            for j in range(8):
                xx=x+(-1 if i else 1)*(r+(j+.5)*lane)
                panel(xx-.257,yy,xx+.257,yy+.066,.146,'softLine')
    # Jump pit and twin approach lines. Edges triangulated from DJI_0138.
    for i in range(3):
        u=211.172+i*1.397
        panel(u,80.313,u+.056,128.288,.139,'softLine')
        if i!=2:
            panel(u,82.73,u+1.393,82.92,.149,'whiteLine')
            panel(u,85.73,u+1.393,85.91,.149,'whiteLine')
    panel(211.172,128.288,214.023,128.361,.135,'softLine')
    rect(210.447,71.472,215.532,80.237,.092,.155,'sandstone')
    band(bounds(210.447,71.472,215.532,80.237),.109,.174,'header')
    for i in (0,1):
        xx=211.182+i*1.396
        for j in range(6):
            panel(xx+1.149,86.703+j*1.82,xx+1.362,86.77+j*1.82,.15,'softLine')
    for i in [0,1]:
        for yy in (34.671,181.534):
            for j in range(21):
                xx=154.36+.327*j+7.394*i
                panel(xx,yy,xx+.03,yy+.521,.172,'softLine')
            for dy in [0,.49]:panel(154.36+7.394*i,yy+dy,160.95+7.394*i,yy+.034+dy,.169,'softLine')
    part('天然草坪 · 训练球门')
    turf=Polygon(stadium(r-.169)).intersection(bounds(127.433,54.453,196.343,161.454))
    poly(turf,.143,'pitch',.097)
    for i in range(7):
        poly(turf.intersection(bounds(126.9,54.56+i*15.287,197,62.21+i*15.287)),.149,'pitchL')
    goal(x,161.609);goal(x,54.331,ang=pi)
    for xx,yy,a0 in [(152,152.1,0),(178.14,144.54,0),(182.116,74.771,pi),(141.83,61.347,pi)]:
        goal(xx,yy,3.315,1.832,a0)
    smallpitch(163.514,170.083);smallpitch(163.229,45.936)
    for px,py,angle in [(171.197,181.36,0),(165.616,182.71,0),(157.144,182.764,0),(165.33,32.828,pi),(174.404,33.509,pi)]:
        goal(px,py,2.737,1.547,angle)
    part('球场照明与升旗台')
    # The northwestern lamp crossarm is visible in both the ascending pass
    # and the orbit. Its surveyed position also checks the afternoon light.
    for X,Y,A,height in [(205.53,43.951,-pi*.413,22.841),(205.733,170.377,-pi*.622,22.741),
                         (108.721,170.193,pi*.718,23.442),(125.572,34.91,pi*.321,22.937)]:
        lamp(X,Y,A,height)
    # Secondary transverse light arm and maintenance brackets.
    with local(108.721,170.193,0,-.213):
        box(0,0,17.224,5.196,.121,.126,'pole')
        for signum in (-1,1):
            rod((0,0,16.418),(signum*1.528,0,17.191),.044,'steel')
            box(signum*2.293,.149,17.279,.508,.614,.134,'darkMetal')
            box(signum*2.293,.155,17.197,.433,.55,.023,'lamp')
    # East side flag stand
    with local(218.124,110.224,0,-pi/2):
        rect(-4.294,-1.516,4.294,1.628,.131,.679,'granite')
        rect(-3.914,-1.313,3.914,1.471,.679,1.094,'stone')
        for i in (-1,0,1):
            u=i*2.271;h=14.873 if not i else 13.774
            tube(u,0,1.04,h,.097,'steel',10,.054)
            ball(u,0,h+.022,.126,'gold')
            if i:
                # Pale flags on either side of the national flag. No unverified markings.
                for j in range(4):
                    def cloth(v,k):
                        return (u+v,.14*sin(v*3.871+k*.77+i)+.028*i,h-.239-.302*k-.114*v*v)
                    strip([cloth(v,j) for v in span(.05,1.724,19)],
                          [cloth(v,j+1) for v in span(.05,1.724,19)],'softLine',smooth=True,flip=True)
                continue
            # Draped cloth with five stitched stars on the hoist side.
            def flag(x,z):
                return (u+x,.115*sin(x*4.15+z*.49)+.103*sin(x*1.948+z*.269),h-.22-z-.087*x*x)
            for j in range(5):
                a=[flag(xx,j*.307) for xx in span(.047,2.325,32)]
                b=[flag(xx,(j+1)*.307) for xx in span(.047,2.325,32)]
                strip(a,b,'red',smooth=True,flip=True)
            for cx,cz,rr,aa in [(.418,.411,.23,0),(.798,.147,.076,.47),(.936,.296,.076,.17),(.936,.538,.076,-.32),(.798,.698,.076,.07)]:
                def g(x,z):
                    X,Y,Z=flag(x,z);return X,Y-.019,Z
                pts=[g(cx,cz)]
                for k in range(10):
                    t=k*pi/5+aa;r0=rr*(1 if k%2==0 else .38)
                    pts.append(g(cx+sin(t)*r0,cz-cos(t)*r0))
                raw(pts,[(0,k+1,(k+1)%10+1) for k in range(10)],'yellow')
        stairs(0,-2.407,.112,5.661,4,.151,.296)
    rect(209.363,129.438,213.173,136.895,.098,3.372,'wall')
    flat_roof(211.273,133.166,3.371,3.936,7.543,.344)
    with local(209.353,136.361,0,-pi/2):
        window(1.214,0,.197,1.467,2.451,1,'door')
        for u in [3.412,4.437,5.62]:window(u,0,1.298,.577,1.456,1,'alu')
    for i in [-1,1]:box(214.131,110.24+5.423*i,.093,.586,3.231,.093,'step')
def training():
    group('07 运动区/田径场')
    part('投掷圈 · 扇形草地与白线')
    # A ring and two converging throw lines are visible behind the flags.
    cx,cy=230.757,100.654
    poly([(215.616,70.504),(243.832,70.504),(233.04,104.664),(215.662,104.664)],.053,'pitch',-.066)
    tube(cx,cy,-.02,.098,1.398,'step',64)
    tube(cx,cy,.094,.109,1.102,'yard',64)
    circle(cx,cy,1.121,.117,.066,'softLine')
    for signum in (-1,1):
        ribbon([(cx+signum*1.092,cy),(cx+signum*1.92,cy)],.067,.122,'softLine')
    tip1=(224.61,82.096);tip2=(238.293,82.063)
    for x,y in [tip1,tip2]:
        ribbon([(cx+(x-cx)*.075,cy+(y-cy)*.075),(x,y)],.092,.079,'softLine')
    ribbon(arc(cx,cy,19.424,-1.898,-1.172,45),.093,.08,'softLine')
    for offset in np.arange(-.088,.091,.045):
        ribbon(arc(cx,cy,1.111+offset,-2.115,-1.028,19),.053,.196,'ivory')
    # Turquoise L-shaped apron beside the gymnasium, two different pavement
    # heights and a separate metal channel running along the west edge.
    part('体育馆东 · 助跑区与排水沟')
    strip_poly=[(110.928,36.391),(122.712,36.391),(122.712,42.609),(114.672,42.609),
                (114.672,63.142),(110.928,63.142)]
    poly(strip_poly,.127,'courtB',.082)
    band(Polygon(strip_poly),.09,.132,'poolEdge',.117)
    rect(103.09,25.873,111.012,62.784,.059,.109,'road')
    for j in range(17):
        y=36.41+j*1.564
        box(110.846,y+.75,.127,.152,1.492,.041,'darkMetal')
        for k in range(8):box(110.846,y+.103+.183*k,.151,.178,.037,.033,'alu')
    for j in range(6):
        x=112.12+j*1.817
        tube(x,36.531,.103,1.356,.054,'steel',8)
        tube(x,36.531,.097,.274,.077,'darkMetal',8)
        if j:rod((x-1.815,36.531,.964),(x,36.531,.964),.024,'steel')
def fence(a,b,h=4.8,screen=True):
    with edge(a,b) as L:
        n=math.ceil(L/3.94)
        for i in span(0,L,n+1):
            tube(i,0,.059,h,.052,'fence',8)
            tube(i,0,h,h+.065,.078,'fence',8)
        for zz in (.17,h,h*.51):box(L*.5,0,zz,L,.069,.063,'fence')
        if screen:
            for xx in np.arange(.167,L,.233):box(xx,0,(h+.151)*.5,.009,.007,h-.15,'fence')
            for zz in np.arange(.345,h,.215):box(L*.5,0,zz,L,.009,.009,'fence')
def volleyball():
    group('07 运动区/东南球场')
    part('六片排球场')
    rect(211.236,23.736,250.416,69.83,-.017,.109,'courtR')
    for i,u in enumerate([217.638,230.611,243.645]):
        for j,v in enumerate([35.56,58.211]):
            with local(u,v):
                rect(-4.581,-9.097,4.581,9.097,.109,.129,'court')
                for y in [-9,-3,0,3,9]:panel(-4.573,y-.037,4.573,y+.037,.141,'whiteLine')
                for x in (-4.5,4.5):panel(x-.037,-9,x+.037,9,.142,'whiteLine')
                for x in (-5.27,5.27):
                    tube(x,0,.112,2.767,.051,'fence',8)
                    tube(x,0,.098,.644,.093,'fence',8)
                if i==1 or (i==2 and j==0):
                    for x in span(-4.778,4.778,50):box(x,0,2.008,.008,.009,.987,'net')
                    for z in span(1.519,2.466,6):box(0,0,z,9.64,.01,.009,'net')
                    box(0,0,2.512,10.54,.031,.069,'whiteLine')
                for x in (-4.2,4.2):panel(x-.048,-9.426,x+.048,-9.163,.144,'whiteLine')
    for x in [217.638,243.645]:
        panel(x-3.301,46.961,x+3.31,47.039,.14,'softLine')
        panel(x-3.301,46.334,x+3.31,46.403,.14,'softLine')
        for dx in span(-3.299,3.299,21):box(x+dx,46.681,.142,.044,.679,.012,'softLine')
    part('防护围网 · 浅色挡墙')
    for a,b in [((211.246,23.73),(250.419,23.73)),((211.24,23.73),(211.24,59.085)),((211.24,61.799),(211.24,69.838)),((211.24,69.838),(250.414,69.838))]:fence(a,b,4.273)
    fence((250.409,23.729),(250.409,69.829),7.258)
    rect(249.987,24.242,250.58,66.981,.102,4.618,'paleBlue')
    for y in span(24.48,66.624,13):box(250.621,y,2.338,.346,.367,4.66,'stone')
    box(249.981,45.263,2.126,.078,42.565,.07,'ivory')
def hoop():
    box(0,1.696,.377,.773,1.76,.552,'fence')
    beam((0,1.106,.682),(0,.782,3.104),.139,'fence')
    for x in [-.497,.497]:
        beam((0,1.493,.646),(x,.141,3.54),.081,'fence')
        rod((0,.689,2.772),(x,.145,3.427),.035,'truss')
    box(0,.051,3.488,1.801,.114,1.031,'ivory')
    for x in [-.313,.313]:box(x,-.017,3.271,.045,.027,.45,'scarlet')
    for z in [3.049,3.487]:box(0,-.016,z,.63,.032,.047,'scarlet')
    line([(x,y,3.051) for x,y in ringpts(0,-.342,.226,18)],.018,'scarlet',6,True)
    for i in range(10):
        a=TAU*i/10
        rod((.223*cos(a),-.342+.223*sin(a),3.043),(.143*cos(a+.46),-.342+.143*sin(a+.46),2.667),.006,'ivory',4)
def basketball():
    group('07 运动区/球场与看台')
    part('棚下篮球场 · 篮筐与界线')
    rect(59.05,67.607,98.34,163.065,-.025,.117,'courtB')
    for x in [69.559,87.837]:
        for y in [84.781,115.51,146.235]:
            with local(x,y):
                rect(-7.654,-14.241,7.654,14.241,.115,.136,'court')
                ribbon([(-7.481,-14.08),(7.481,-14.08),(7.481,14.08),(-7.481,14.08)],.063,.149,'whiteLine',True)
                panel(-7.498,-.052,7.498,.052,.15,'whiteLine')
                circle(0,0,1.841,.153,.063,'whiteLine')
                for a in (0,pi):
                    with local(0,0,0,a):
                        instance(asset('篮架 · 标准',hoop),'篮架',0,12.93,.134)
                        ribbon(arc(0,12.496,6.717,pi,TAU,45),.064,.158,'whiteLine')
                        panel(-2.458,8.229,2.458,14.008,.148,'courtR')
                        circle(0,8.226,1.824,.154,.065,'whiteLine')
                        ribbon([(-2.448,14.082),(-2.448,8.232),(2.448,8.232),(2.448,14.082)],.064,.156,'whiteLine')
    for x in [59.305,97.755]:
        for y1,y2 in [(68,96.53),(101.4,128.43),(132.38,162.729)]:fence((x,y1),(x,y2),3.742)
    for y in [68.258,162.681]:fence((59.26,y),(96.821,y),3.641)
