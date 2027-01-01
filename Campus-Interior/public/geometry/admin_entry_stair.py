# SPDX-License-Identifier: GPL-3.0-or-later
"""Lower two storeys of the entrance walk. The first two flights are
observed from both ends in V16. On the second storey the ascending half
is partially visible through the stair door; it meets the measured lower
window of V22 with a 1.85 m rise, leaving the upper run unchanged.
"""
from math import pi
from kit import Shape
from survey_parts import cuboid, beam, place, transform, ball, require
import garden_furnishings as craft
import admin_hub as h
import admin_north as north
import admin_north_stair as s

START,TURN,BACK=s.START,s.TURN,s.BACK
DOOR,MID,NORTH,SOUTH=s.DOOR,s.MID,s.NORTH,s.SOUTH
R,G,H=s.R,s.G,s.H
UP=h.flights.LEVEL
UPPER=UP-H/2
W=north.END_W
BAY='首层转角窗'
GROUP='北梯首层与二层'
TREADS=('门厅至二层踏步','接三层两跑踏步')
MIDPOINTS=('首层窗台与转台','二层窗台与转台')
FLOORS=('首层楼梯间和储藏门','二层梯前平台')
GATES=('首层梯口门套及门扇','二层梯口门套及门扇')
RAIL='首层起步至三层下行扶手'
PANE='砖柱和十二格落地窗'


def first_treads(st,p,n,level):
    g=Shape()
    q=Shape()
    ceiling=H if level==1 else UP
    for i in range(12):
        x=START+i*G
        s.tread(q,p,x,MID+.015,NORTH,(i+1)*R,1)
        s.tread(g,p,x,SOUTH,MID-.015,ceiling-i*R,-1)
    s.waist(g,p,SOUTH,MID-.015,ceiling,-1)
    s.waist(q,p,MID+.015,NORTH,R,1)
    if level==2:
        q.verts=[(x,y,z*UPPER/(H/2)) for x,y,z in q.verts]
    h.append(g,q)
    n.add(st,GROUP,TREADS[level-1],g,level,note=(
        'V16 下跑和上跑各十二级，沿用北梯的踏步前缘、围边和铜条。' if level==1 else
        '二至三楼下半跑只局部可见。按上层窗台和平台的约束，暂取下段 1.85 米、上段 1.95 米。'))
    g=Shape()
    z=ceiling-H/2
    poly=[(TURN,SOUTH),(BACK,SOUTH),(BACK,NORTH),(TURN+G,NORTH),
          (TURN+G,MID-.015),(TURN,MID-.015)]
    h.terrazzo(g,p,poly,z,.804,TURN+.63,NORTH-1.032)
    for a,b in (((TURN,SOUTH),(BACK,SOUTH)),((BACK,SOUTH),(BACK,NORTH)),
                ((BACK,NORTH),(TURN+G,NORTH))):
        h.edge(g,p,a,b,z,.158)
    cuboid(g,TURN,SOUTH,z-.373,TURN+.194,MID-.012,z-.148,p['顶面'])
    cuboid(g,TURN+G,MID-.012,z-.373,TURN+G+.194,NORTH,z-.148,p['顶面'])
    n.add(st,GROUP,MIDPOINTS[level-1],g,level)
    g=Shape()
    stop=6.733 if level==1 else START-G
    poly=[(DOOR,SOUTH),(stop,SOUTH),(stop,MID-.015),(START,MID-.015),
          (START,NORTH),(DOOR,NORTH)]
    h.terrazzo(g,p,poly,0.,.818,START-.639,NORTH-1.032)
    for a,b in (((DOOR,SOUTH),(stop,SOUTH)),((START,NORTH),(DOOR,NORTH)),
                ((DOOR,NORTH),(DOOR,SOUTH))):
        h.edge(g,p,a,b,0.,.157,'深麻')
    if level==1:
        # V16 56.5 s, closed low door and a painted beam under the return.
        a,b=-1.652,-.724
        for l,r in ((SOUTH,a),(b,MID-.015)):
            cuboid(g,stop,l,0.,stop+.118,r,1.638,p['白灰'])
        cuboid(g,stop,SOUTH,1.536,stop+.139,MID-.015,1.936,p['顶面'])
        cuboid(g,stop+.036,a,.002,stop+.087,b,1.536,p['门灰'])
        for y in (a+.029,b-.029):
            g.box(stop+.021,y,.763,.042,.057,1.526,p['扣灰'])
        g.box(stop+.023,(a+b)/2,1.511,.044,b-a,.048,p['扣灰'])
        g.rod((stop+.046,b-.116,.732),(stop-.033,b-.116,.732),.019,p['拉丝'],16)
        g.rod((stop-.033,b-.116,.732),(stop-.046,b-.219,.753),.016,p['拉丝'],16)
        g.rod((stop+.041,b-.116,.651),(stop+.026,b-.116,.651),.022,p['旧铜'],16)
        # Beneath the first run is a painted closed string. Do not put
        # bicycles, boxes or other short-lived obstructions into this bay.
        s.fill(g,p,[(START+.27,0.),(stop+.046,0.),(stop+.046,1.508),
                    (START+.27,.061)],MID-.017,MID+.033,'白灰')
    else:
        cuboid(g,START-.155,MID-.015,-.365,START,NORTH,-.148,p['灰沿'])
    n.add(st,GROUP,FLOORS[level-1],g,level)


def handrail(st,p,n):
    g=Shape()
    a,b=s.slope_rail(g,p,R,1,True)
    c,d=s.slope_rail(g,p,H,-1,True)
    q=Shape()
    e,f=s.slope_rail(q,p,R,1,True)
    frac=UPPER/(H/2)
    # Only the vertical component due to slope changes. Retain the crown
    # profile and its height above the nosings on both return flights.
    def lower(pt):
        x,y,z=pt
        dz=(1-frac)*min(max(0.,R+(x-START)*R/G),H/2)
        return (x,y,z+H-dz)
    q.verts=[lower(v) for v in q.verts]
    h.append(g,q)
    e,f=lower(e),lower(f)
    # Previous rail's lower endpoint in the entrance system. Its original
    # object and mesh remain shared with 58.
    tip=(TURN+.118,MID-.081,H+UP+.973-(11*G+.118)*R/G)
    s.cap(g,p,[(a[0]-.194,a[1],a[2]-.104),a,b,d,c,e,f,tip])
    for pt in (b,c,f):
        craft._slab(g,pt[0],MID,pt[2]-.106,.081,.202,.052,.01,p['枣红'])
    craft._slab(g,a[0],a[1],.058,.099,.087,.115,.019,p['托灰'])
    n.add(st,GROUP,RAIL,g)


def side_panels(st,p,n):
    g=Shape()
    total=H+UPPER
    for y,side in ((SOUTH,-1),(NORTH,1)):
        low,high=sorted((y,y+side*.136))
        cuboid(g,DOOR,low,0.,7.916,high,total,p['白灰'])
        cuboid(g,7.916,low,0.,8.259,high,H/2,p['白灰'])
        cuboid(g,7.916,low,H/2+3.159,BACK,high,total,p['白灰'])
    cuboid(g,8.519,SOUTH,.0,BACK,NORTH,H/2,p['白灰'])
    cuboid(g,BACK-.192,SOUTH,H/2+3.161,BACK,NORTH,total,p['顶面'])
    # The small downstand conceals the landing soffit from the first run.
    cuboid(g,7.167,SOUTH,total-.213,BACK,NORTH,total-.15,p['顶面'])
    for a,b,y,z,t in (
            (DOOR,3.304,NORTH,0.,0.),(3.304,6.557,NORTH,0.,1.851),
            (6.557,6.739,NORTH,1.851,H/2),(6.739,7.916,NORTH,H/2,H/2),
            (DOOR,6.734,SOUTH,0.,0.),
            (DOOR,START,SOUTH,H,H),(START,TURN+G,SOUTH,H,H/2),
            (TURN+G,7.916,SOUTH,H/2,H/2),
            (DOOR,3.304,NORTH,H,H),(3.304,6.739,NORTH,H,total),
            (6.739,8.259,NORTH,total,total)):
        # Use the stair tile's horizontal courses in a local datum to
        # prevent clipping at the limit of the upper storey.
        q=Shape()
        base=H if min(z,t)>=H else 0.
        s.wainscot(q,p,a,b,y,z-base,t-base)
        h.append(g,transform(q,place(0.,0.,base)))
    for z in (H*.5,total):
        a=s.BREAK
        h.lined(g,p,(a+.224,1.395),(a,1.395),z-.124,3.779,.19)
        h.lined(g,p,(a,1.395),(a,NORTH),z-.124,3.779,.023)
        q=Shape()
        h.exit_sign(q,p,0.,.016,.558)
        h.append(g,transform(q,place(7.236,NORTH-.006,z,pi)))
    for z in (0.,H):
        q=Shape()
        north.wall_switch(q,p,0.,.021,1.456)
        h.append(g,transform(q,place(3.188,NORTH,z,pi)))
    q=Shape()
    q.box(0.,.013,1.516,.297,.022,.089,p['深绿'])
    q.box(0.,.025,1.516,.233,.004,.008,p['牙白'])
    q.rod((-.137,.012,1.85),(-.137,.029,1.85),.101,p['砂黄纸'],32)
    q.rod((-.137,.029,1.85),(-.137,.033,1.85),.082,p['茄灰纸'],32)
    h.append(g,transform(q,place(2.925,NORTH,0.,pi)))
    n.add(st,GROUP,'楼梯斜墙及柱脚',g)
    g=Shape()
    x,y=2.174,-1.657
    g.rod((x,y,0.),(x,y,H+UP-.149),.061,p['朱红'],20)
    for z in (0.,H):
        for zz in (.045,.823,1.851,2.772):
            h.disk(g,x,y,z+zz,.071,.044,p['赤棕'],20)
            g.box(x,(SOUTH+y)/2,z+zz,.046,y-SOUTH,.038,p['赤棕'])
            g.box(x,SOUTH+.016,z+zz,.109,.012,.078,p['赤棕'])
    # V16 at the lower door faces the drinking fountain beside the pipe.
    h.append(g,transform(north.drinking_fountain(p),place(2.687,-1.251,0.,pi)))
    n.add(st,GROUP,'首层饮水机和红管',g)


def disc(g,p,level):
    q=Shape()
    z=2.944
    ball(q,0.,.022,z,.152,.024,.091,p['旧铜'],32,10)
    ball(q,0.,.029,z,.143,.023,.083,p['浅金'],32,10)
    def stroke(a,b,c,d):
        beam(q,(a,.055,z+b),(c,.055,z+d),.006,.015,p['缎墨'],h.Y)
    stroke(-.029,-.049,-.029,.046)
    for dz in (.046,.004):
        stroke(-.029,dz,-.078,dz)
    if level==1:
        stroke(.05,-.05,.05,.048)
        stroke(.069,.027,.05,.048)
        stroke(.064,-.047,.033,-.047)
    else:
        lines=[(.079,.029),(.069,.046),(.038,.046),(.026,.032),(.026,.013),
               (.077,-.034),(.078,-.047),(.021,-.047)]
        for pt,end in zip(lines,lines[1:]):
            stroke(*pt,*end)
    h.append(g,transform(q,place(DOOR if level==2 else DOOR+.001,
                                 .0 if level==2 else 1.053,.0,-pi/2)))


def gate(st,p,n,level):
    g=Shape()
    height=H if level==1 else UP
    for a,b in ((SOUTH,-.764),(.764,NORTH)):
        # The backs meet the passage lining at X = W + 0.126 m.
        h.lined(g,p,(DOOR,b),(DOOR,a),0.,height-.148,DOOR-W-.125)
    cuboid(g,W+.14,-.764,2.701,DOOR,.764,height-.148,p['白灰'])
    cuboid(g,W,-.764,2.912,W+.14,.764,height-.148,p['白灰'])
    for side in (-1,1):
        g.box(DOOR-.063,.722*side,1.351,.131,.084,2.702,p['扣灰'])
        g.box(DOOR+.014,.708*side,1.027,.041,.054,2.054,p['门灰'])
        s.leaf(g,p,side)
    s.transom(g,p)
    # Both faces of the upper glazing are visible in the lower hall.
    q=Shape()
    s.transom(q,p)
    h.append(g,transform(q,place(2*(DOOR-.07),0.,0.,pi)))
    disc(g,p,level)
    north.cctv(g,p,DOOR,1.286,2.99)
    if level==1:
        q=Shape()
        h.exit_sign(q,p,0.,.026,2.969)
        h.append(g,transform(q,place(DOOR,0.,0.,-pi/2)))
    cuboid(g,W,-.765,-.141,DOOR,.765,-.005,p['黄石'])
    cuboid(g,W,-.76,-.005,DOOR,.76,0.,p['黄石'])
    cuboid(g,DOOR-.119,-.681,0.,DOOR,.681,.005,p['墨石'])
    n.add(st,GROUP,GATES[level-1],g,level,note='门扇按可见开度估计，保留门轴、拉杆和透视窗。')
    g=Shape()
    cuboid(g,DOOR,SOUTH,height-.358,START-.155,NORTH,height-.148,p['顶面'])
    z=height-.358
    h.disk(g,2.948,-.096,z-.039,.245,.088,p['牙白'])
    h.disk(g,2.948,-.096,z-.109,.212,.052,p['冷光'])
    n.add(st,GROUP,f'{level}F 平台照明',g,level)
    n.light(st,f'{level}F 梯间光',(2.948,-.096,z-.149),1.213,1.931,38.,level)


def window(st,p,n):
    g=Shape()
    z=H/2
    h.append(g,transform(s.window(p,2.846),place(BACK,-1.506,z,pi/2)))
    s.brick(g,p,8.258,1.34,z,.449,NORTH-1.34,3.156,0)
    s.brick(g,p,8.258,SOUTH,z,.449,-1.506-SOUTH,3.156,1)
    h.append(g,transform(s.window(p,.342,True),place(7.916,SOUTH,z)))
    h.append(g,transform(s.window(p,.342,True),place(8.258,NORTH,z,pi)))
    n.add(st,BAY,PANE,g,note='V16 转台下窗，两边转角均能看到短边窗、红砖和钢管。')
    g=Shape()
    x=8.027
    z=H+UPPER-.214
    h.disk(g,x,0.,z-.041,.344,.082,p['牙白'],40)
    h.disk(g,x,0.,z-.091,.321,.025,p['铝灰'],40)
    h.disk(g,x,0.,z-.121,.308,.04,p['冷光'],40)
    ball(g,x,0.,z-.138,.306,.306,.037,p['冷光'],32,8)
    n.add(st,BAY,'转台下灯',g)
    n.light(st,'转台下灯光',(x,0.,z-.182),1.12,1.062,21.)
    n.light(st,'转台下窗光',(8.335,-.079,H/2+1.932),2.48,2.432,77.,1,
            (.835,.911,1.),(-1.,0.,-.37))


def install(st,p,n):
    require(abs(n.RISE-H)<.0001 and 1.81<UPPER<2.,'Unexpected landing height')
    for level in (1,2):
        first_treads(st,p,n,level)
        gate(st,p,n,level)
    handrail(st,p,n)
    side_panels(st,p,n)
    window(st,p,n)
