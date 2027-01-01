# SPDX-License-Identifier: GPL-3.0-or-later
"""Administration building, lift and return stairs from level 2 to 3."""
from math import pi, sin, cos, tau, sqrt
from kit import Shape
from survey_parts import cuboid, section, transform, beam, require, place, ball
import garden_furnishings as craft

LEVEL=3.8
RISE=LEVEL/24
GO=.301
LANE=1.844
STOP=-5.528
TOP=-.191
LOW=-3.963
WALL=-7.721
MID=-2.064
NORTH=MID+LANE
SOUTH=MID-LANE
TURN=STOP+11*GO
BACK=TURN+2.012


def landing(st,p,h,level):
    z=LEVEL*(level-2)
    word='二层' if level==2 else '三层'
    g=Shape()
    h.terrazzo(g,p,[(WALL,0.),(WALL,LOW),(STOP,LOW),(STOP,MID+.019),(STOP-GO,MID+.019),
                       (STOP-GO,NORTH),(STOP,NORTH),(STOP,0.)],z,.819,-6.6,-2.16)
    h.edge(g,p,(WALL,LOW),(STOP,LOW),z)
    h.edge(g,p,(WALL,0.),(WALL,LOW),z)
    h.edge(g,p,(STOP,TOP),(WALL,TOP),z)
    st.add('电梯前厅',word+'升降厅地坪',g)
    g=Shape()
    h.portal(g,p,openings=(118.,157.))
    h.add(st,'电梯前厅',word+'绿亮窗防火门',g,(-6.47,0.,z))


def lift(st,p,h,level):
    z=(level-2)*LEVEL
    word='二层' if level==2 else '三层'
    g=Shape()
    # Portal, brushed steel returns and recessed lift leaves.
    c=-6.956
    g.box(c,LOW-.163,2.707,2.463,.312,1.019,p['白灰'])
    for x0,x1 in ((-7.958,-7.594),(-6.318,-5.785)):
        cuboid(g,x0,LOW-.317,0.,x1,LOW,2.201,p['白灰'])
        cuboid(g,x0,LOW,0.,x1,LOW+.008,1.373,p['釉白'])
    for sign in (-1,1):
        x=c+sign*.578
        g.box(x,LOW-.152,1.103,.119,.353,2.206,p['拉丝'])
        g.box(c+sign*.257,LOW-.357,1.041,.512,.044,2.078,p['拉丝'])
        g.box(c+sign*.501,LOW-.329,1.034,.014,.012,2.06,p['铬'])
        g.box(c+sign*.059,LOW-.328,1.9,.108,.006,.084,p['赤棕'])
        g.box(c+sign*.062,LOW-.324,1.9,.074,.006,.056,p['白卡'])
    g.box(c,LOW-.383,1.04,1.041,.02,2.08,p['扣灰'])
    g.box(c,LOW-.151,2.15,1.039,.354,.116,p['拉丝'])
    g.box(c,LOW-.169,-.041,1.061,.401,.091,p['深麻'])
    for t in range(3):
        g.box(c,LOW-.308+.012*t,.006,1.024,.006,.004,p['铝灰'])
    x=-7.709
    g.box(x,LOW+.015,1.199,.096,.016,.334,p['铝灰'])
    g.box(x,LOW+.026,1.247,.063,.007,.109,p['缎墨'])
    h.number(g,p,level,x+.008,LOW+.033,1.252,.032,p['蓝光'])
    for i in (0,1):
        g.rod((x,LOW+.021,1.09+.044*i),(x,LOW+.027,1.09+.044*i),.016,p['铬'],16)
    g.box(-6.142,LOW+.024,1.036,.262,.034,.145,p['托灰'])
    g.box(-6.142,LOW+.048,1.062,.243,.009,.074,p['白卡'])
    for s in (-1,1):
        g.box(-6.142+.139*s,LOW+.077,1.008,.008,.121,.084,p['铬'])
    g.box(-6.142,LOW+.071,.968,.286,.137,.009,p['拉丝'])
    g.box(-6.142,LOW+.143,.996,.276,.009,.065,p['玻璃'])
    h.add(st,'电梯前厅',word+'不锈钢门套和呼梯板',g,(0.,0.,z))
    g=Shape()
    h.lined(g,p,(WALL,TOP),(WALL,-3.115),0.,3.474)
    h.lined(g,p,(WALL-.002,-3.115),(WALL-.207,-3.115),0.,3.474,wainscot=False)
    # The grey service door is set back behind the front edge of the
    # elevator, with a fixed dark transom and a yellow-grey upper light.
    x=WALL-.208
    h.lined(g,p,(x,-3.115),(x,LOW),0.,3.451,wainscot=False,face='深灰')
    cuboid(g,x,-3.115-.857,2.669,WALL,-3.115,3.474,p['白灰'])
    cuboid(g,x,LOW,-.109,WALL,-3.111,.001,p['黄石'])
    for b in (LOW+.029,-3.139):
        g.box(x+.057,b,1.331,.086,.044,2.668,p['门灰'])
    d=(LOW-3.115)/2
    for e in (.032,.492,1.565,1.981,2.626):
        g.box(x+.055,d,e,.085,.799,.056,p['门灰'])
    g.box(x+.033,d,2.311,.012,.786,.591,p['暗玻'])
    for b in (-.339,.34):
        g.box(x+.064,d+b,2.312,.034,.036,.584,p['铝灰'])
    g.box(x+.044,d,.798,.048,.746,1.537,p['门灰'])
    g.box(x+.065,d,1.773,.021,.709,.342,p['白卡'])
    g.box(x+.082,d,1.773,.008,.707,.337,p['玻璃'])
    g.box(x+.103,d,1.984,.012,.142,.041,p['深绿'])
    g.rod((x+.066,-3.217,.976),(x+.106,-3.217,.976),.025,p['旧铜'],16)
    # Raw V20 shows the public storey disc and the same framed image on 2F.
    b=Shape()
    h.frame(b,p,0.,.017,2.006,.476,.446,.039,'枣红','夹灰',.017)
    ball(b,-.184,.032,2.606,.155,.027,.106,p['浅金'],32,12)
    h.number(b,p,level,-.16,.061,2.606,.092,p['墨蓝'])
    h.append(g,transform(b,place(WALL,-1.979,0.,-pi/2)))
    cuboid(g,-7.92,LOW,3.452,STOP+.041,TOP,3.604,p['顶面'])
    g.box(-6.61,-2.196,3.404,.624,.558,.103,p['顶面'])
    g.box(-6.61,-2.196,3.337,.521,.513,.036,p['冷光'])
    h.add(st,'电梯前厅',word+'层标和侧门',g,(0.,0.,z))
    h.area(st,word+'电梯上灯',(-6.704,-2.121,z+3.251),1.536,2.54,64.,(.934,.953,1.))


def run(g,p,a,y0,y1,z,sgn,material='黄阶',detail=True):
    # a is the front edge of this step. Positive sgn rises toward +X.
    left,right=(a,a+GO) if sgn==1 else (a-GO,a)
    c=(y0+y1)*.5
    border=.138
    start,end=y0+border,y1-border
    for b,d,m in ((y0,start,'深麻'),(start,end,material),(end,y1,'深麻')):
        cuboid(g,left,b,z-RISE-.003,right,d,z-.022,p[m])
        cuboid(g,left-.013*(sgn>0),b,z-.022,right+.013*(sgn<0),d,z,p[m])
    # Dark bronze lip wraps over the exposed arris in the ascending view.
    g.box(a-.014*sgn,c,z-.008,.003,end-start,.019,p['托灰'])
    f=a+.035*sgn
    cuboid(g,f-.034,start,z-.001,f+.034,end,z+.002,p['托灰'])
    for j in range(4):
        x=f-.024+.016*j
        g.box(x,c,z+.0028,.005,end-start,.0016,p['旧铜'])
    if not detail:
        return
    for i in (-1,0,1):
        y=c+.4775*i
        g.box(f,y,z+.004,.065,.168,.002,p['深麻'])
        # Pair of interlocking diamonds on each of three ferrules.
        for sh in (-.018,.018):
            diamond=[(f+dx,y+sh+dy,z+.006) for dx,dy in ((0.,-.044),(.023,0.),(0.,.044),(-.023,0.))]
            for t,v in zip(diamond,diamond[1:]+diamond[:1]):
                beam(g,t,v,.005,.002,p['浅金'])
        for sh in (-.073,.073):
            hpin=(f,y+sh,z+.006)
            g.rod((hpin[0],hpin[1],z+.005),hpin,.004,p['拉丝'],8)


def soffit(g,p,h,y0,y1,z,sgn):
    x0=STOP
    x1=TURN
    bottom=z-.32
    top=bottom+11*RISE*sgn
    # Cross-section in XZ, extruded toward negative Y.
    poly=[(x0,bottom),(x1,top),(x1,top+.165),(x0,bottom+.165)]
    g.shell([(x,y1,t) for x,t in poly],[(x,y0,t) for x,t in poly],p['白灰'])


def stairs(st,p,h):
    steps=Shape()
    for i in range(12):
        a=STOP+GO*i
        run(steps,p,a,SOUTH,MID-.019,RISE*(i+1),1)
        run(steps,p,a,MID+.019,NORTH,LEVEL-RISE*i,-1)
    # The first and last brass treads extend over the adjoining landings.
    soffit(steps,p,h,SOUTH,MID-.019,RISE,1)
    soffit(steps,p,h,MID+.019,NORTH,LEVEL,-1)
    st.add('双跑楼梯','二层至三层两跑踏步',steps)
    mid=Shape()
    h.terrazzo(mid,p,[(TURN+GO,SOUTH),(BACK,SOUTH),(BACK,NORTH),(TURN,NORTH),
                        (TURN,MID-.019),(TURN+GO,MID-.019)],
                LEVEL/2,.823,TURN+.886,NORTH-1.063)
    h.edge(mid,p,(BACK,SOUTH),(BACK,NORTH),LEVEL/2)
    h.edge(mid,p,(BACK,NORTH),(TURN,NORTH),LEVEL/2)
    h.edge(mid,p,(TURN,SOUTH),(BACK,SOUTH),LEVEL/2)
    st.add('双跑楼梯','两跑之间的折返平台',mid)
    # The views also see the backs of the adjacent flights. Stop at the
    # half-landing cut, outside the route. No neighbouring floor is attached.
    context=Shape()
    for i in range(12):
        a=STOP+GO*i
        run(context,p,a,MID+.019,NORTH,-RISE*i,-1,detail=i<4)
        run(context,p,a,SOUTH,MID-.019,LEVEL+RISE*(i+1),1,detail=i<4)
    soffit(context,p,h,MID+.019,NORTH,0.,-1)
    soffit(context,p,h,SOUTH,MID-.019,LEVEL+RISE,1)
    for z in (-LEVEL/2,LEVEL*1.5):
        cuboid(context,TURN,SOUTH,z-.16,BACK,NORTH,z,p['黄石'])
    st.add('双跑楼梯','相邻半跑和楼板断面',context,
           note='只补足二层下行和三层继续上行时所见的半跑与板底，到下一处半平台为止。')


def rail(g,p,h,z,sgn,detail=True):
    y=MID-.071*sgn
    def top(x):
        base=RISE if sgn>0 else 0.
        return z+base+.946+(x-STOP)*sgn*RISE/GO
    start=STOP-.175
    end=TURN+.146
    # Square pickets sit on steel pedestals on every tread. Horizontal
    # stainless rails pass behind them, below a moulded hardwood cap.
    for i in range(12):
        height=z+((i+1) if sgn>0 else -i)*RISE
        for j in (-1,1):
            x=STOP+i*GO+(.148+j*.068)*sgn
            h1=top(x)-.059
            g.box(x,y,(height+h1)*.5,.024,.026,h1-height,p['托灰'])
            if detail:
                g.box(x,y,height+.007,.044,.049,.014,p['铝灰'])
    for rise in (.248,.504,.765):
        beam(g,(STOP,y+sgn*.016,top(STOP)-rise),(TURN,y+sgn*.016,top(TURN)-rise),
             .019,.017,p['铝灰'])
    # First and last pickets return past the landing.
    for x,t in ((start,z),(end,z+12*RISE*sgn)):
        g.rod((x,y,t),(x,y,top(x)-.042),.021,p['铝灰'],16)
        h.disk(g,x,y,t+.012,.043,.024,p['拉丝'],16)
    pts=[(start,y,top(start)),(STOP,y,top(STOP)),(TURN,y,top(TURN)),(end,y,top(end))]
    craft._moulding(g,pts,.102,.069,.019,p['红木'],h.Y)
    beam(g,(start,y,top(start)-.066),(end,y,top(end)-.066),.082,.063,p['枣红'])
    x=start if sgn<0 else end
    t=top(x)
    craft._slab(g,x,MID,t,.134,.277,.071,.02,p['红木'],.015)
    g.box(x,MID,t-.068,.093,.206,.068,p['枣红'])


def guard(st,p,h):
    g=Shape()
    for z,sgn in ((0.,1),(LEVEL,-1),(0.,-1),(LEVEL,1)):
        rail(g,p,h,z,sgn,detail=(z==0.)==(sgn>0))
    st.add('双跑楼梯','木扶手和钢栏杆',g)


def sloping_wall(g,p,h,z,sgn):
    y=SOUTH if sgn>0 else NORTH
    def base(x):
        u=(x-STOP+GO)/GO if sgn>0 else (x-STOP)/GO
        return z+max(0.,min(12.,u))*RISE*sgn
    x0=STOP-.301 if sgn>0 else STOP
    x1=TURN if sgn>0 else TURN+GO
    def tile(l,r,b,t,inset,width,m):
        a,d=base(l),base(r)
        near=y+inset*sgn
        far=near+width*sgn
        ring=[(l,a+b),(r,d+b),(r,d+t),(l,a+t)]
        high,low=max(near,far),min(near,far)
        g.shell([(x,high,v) for x,v in ring],[(x,low,v) for x,v in ring],p[m])
    L=STOP-.306 if sgn>0 else STOP-.215
    for l,r in ((L,x0),(x0,x1),(x1,BACK)):
        if r-l<.012:
            continue
        tile(l,r,-.059,.139,.0,.018,'墨石')
        tile(l,r,.139,h.TILE-.008,.0,.007,'浅缝')
        tile(l,r,h.TILE-.01,h.TILE+.01,0.,.016,'墨石')
        n=max(1,round((r-l)/.153))
        for i in range(n):
            a=l+(r-l)*i/n
            b=a+(r-l)/n
            for j in range(4):
                t=.14+j*(h.TILE-.15)/4
                tile(a+.0008,b-.0008,t+.0009,t+(h.TILE-.15)/4-.0009,.007,.005,'釉白')
    at=(TURN+1.053,STOP+1.52)
    for i,x in enumerate(at):
        q=Shape()
        h.frame(q,p,0.,.008,base(x)+2.021,.454,.429,wall='枣红',edge=.018)
        h.append(g,transform(q,place(x,y,0.,0. if sgn>0 else pi)))


def sidewalls(st,p,h):
    g=Shape()
    for y,sign in ((NORTH,1),(SOUTH,-1)):
        g.box((STOP+BACK-.305)/2,y+sign*.064,2.721,BACK-STOP+.305,.128,9.652,p['白灰'])
    for z,sgn in ((0.,1),(LEVEL,-1),(0.,-1),(LEVEL,1)):
        sloping_wall(g,p,h,z,sgn)
    for i in range(3):
        z=LEVEL*(i-.5)
        a,b=BACK-.191,NORTH-.346
        for a1,b1,a2,b2 in ((BACK,SOUTH,BACK,b),(BACK,b,a+.002,b),(a,b,a,NORTH)):
            h.lined(g,p,(a1,b1),(a2,b2),z,LEVEL)
        q=Shape()
        h.exit_sign(q,p,0.,.022,.541)
        h.frame(q,p,.941,.02,2.021,.437,.412,wall='枣红',edge=.017)
        h.append(g,transform(q,place(BACK,NORTH-1.114,z,pi/2)))
        for k in (.193,1.71,3.31):
            h.disk(g,BACK-.081,SOUTH+.265,z+k,.061,.067,p['浅缝'],14)
        g.rod((BACK-.081,SOUTH+.265,z),(BACK-.081,SOUTH+.265,z+LEVEL),.052,p['牙白'],18)
    cuboid(g,STOP-.312,SOUTH,7.553,BACK,NORTH,7.703,p['顶面'])
    st.add('双跑楼梯','斜向墙砖与中间平台',g)
    g=Shape()
    for j,z in enumerate((-.29,1.867,3.62,5.634,7.553)):
        x,y=(-1.074,MID) if j%2 else (-3.626,MID-.373)
        if j in (1,3):
            h.disk(g,x,y,z-.029,.221,.058,p['顶面'])
            ball(g,x,y,z-.057,.211,.211,.049,p['乳罩'],28,8,.767)
        h.area(st,'梯间照明 '+str(j+1),(x,y,z-.171),1.347,1.261,42. if j%2 else 21.)
    st.add('双跑楼梯','中间平台圆灯',g)


VIEWS=(
    ('二层抬头望平台',101,(-6.6963,-2.079,1.7064),(-3.2286,-2.4924,2.3978),-.02566,1336.,'V17',126.25),
    ('二层下行梯口',111,(-7.3381,-1.5097,1.5084),(-4.1709,-1.5106,-.1172),.01498,1323.81,'V18',23.65),
    ('回看层标和灰门',121,(-4.3653,-3.3097,2.6205),(-7.6123,-1.9216,2.1693),.01557,1063.33,'V20',.21),
    ('从三层望下行梯',131,(-6.9742,-1.3308,5.3052),(-3.9215,-1.2008,3.4782),-.04322,1306.16,'V20',44.7833))


def install(st,p,h):
    for level in (2,3):
        landing(st,p,h,level)
        lift(st,p,h,level)
    stairs(st,p,h)
    guard(st,p,h)
    sidewalls(st,p,h)


def verify(sc,bvh,h):
    stair=h.probe(sc,'二层至三层两跑踏步')
    elevator=h.probe(sc,'二层不锈钢门套和呼梯板')
    markers=[]
    targets=((0,540,631),(3,577,511),(6,591,453),(9,602,418),(11,606,404))
    for sgn in (-1,1):
        for i in range(12):
            z=LEVEL-RISE*i if sgn<0 else RISE*(i+1)
            y=MID-.922*sgn
            x=STOP+GO*i+.151*sgn
            v=h.hit(stair,(x,y,z+.14),-h.U,.186,'Tread')
            require(abs(v.z-z)<.002,'Tread level')
            if sgn<0 and i in [q[0] for q in targets]:
                u,v=next((a,b) for j,a,b in targets if i==j)
                pt=h.hit(stair,(x+.116,y,z+.081),-h.U,.112,'Anti-slip centre')
                markers.append((131,1200,pt,(u,v),11.))
    for x,uv in ((-6.335,(349,170)),(-7.571,(532,172))):
        q=h.hit(elevator,(x,LOW+.012,2.351),-h.U,.183,'Lift trim')
        markers.append((81,785,q,uv,9.))
    via=[(-6.477,-.47,0.),(-6.56,-2.939,0.),(STOP,-2.939,RISE/2),
         (TURN,-2.939,LEVEL/2-RISE/2),(TURN+.784,-2.939,LEVEL/2),
         (TURN+.784,-1.164,LEVEL/2),(TURN,-1.164,LEVEL/2+RISE/2),
         (STOP,-1.164,LEVEL-RISE/2),(-6.548,-1.164,LEVEL),(-6.48,.461,LEVEL)]
    count=h.route(bvh,via)
    return dict(step_levels=24,positions=count,height_m=LEVEL,reference=h.pixels(sc,markers))
