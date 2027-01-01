# SPDX-License-Identifier: GPL-3.0-or-later
"""Raised forecourt, return walk and westbound flight, all on one continuous datum."""
from random import Random
from international_green import palette, litter
from kit import Shape
from survey_parts import cuboid, section, beam
from international_parts import (Face, GROUND, DECK, W, E, RAIL, YARD, NORTH, bench, gutter, paving,
                                 rail, frame, doors)

HEAD=52.278
LEFT,RIGHT=-194.72,-182.798
TOP,HALF,END,TOE=-185.03,-181.42,-179.93,-176.36
NSTEP=(DECK-GROUND)/20
OUTER=96.11
N_EDGE=-188.31
SOUTH_ZONE='前庭·石台'
BACK_ZONE='北梯·坡脚与平台'


def apron(st,m):
    # The high pavement stops at the bamboo void. No hidden court slab below it.
    g,t=Shape(),Shape()
    pieces=((LEFT,HEAD,-156.06,60.24), (W,60.24,E,67.927),
            (W,67.927,RAIL,YARD), (N_EDGE,YARD,E,NORTH),
            (N_EDGE,NORTH,TOP,OUTER), (-179.565,67.927,E,69.332))
    for x,y,X,Y in pieces:
        start=x
        if x==N_EDGE:
            x+=.621  # Recess for the green screened window on the west side.
        if Y==NORTH:
            cuboid(g,x,y,-.001,X,89.64,DECK-.081,m.dark)
            cuboid(g,x,89.64,-.001,-176.32,Y,DECK-.081,m.dark)
            cuboid(g,-172.23,89.64,-.001,X,Y,DECK-.081,m.dark)
            cuboid(g,-176.32,89.64,2.406,-172.23,Y,DECK-.081,m.dark)
        elif y==67.927 and X==E:
            cuboid(g,x,y,-.001,X,Y-.921,DECK-.081,m.back)
            cuboid(g,x,Y-.921,2.652,X,Y,DECK-.081,m.cream)
        elif y==60.24:
            cuboid(g,x,y,-.001,X,Y-.451,DECK-.081,m.dark)
            cuboid(g,x,Y-.451,2.652,X,Y,DECK-.081,m.cream)
        elif X==RAIL:
            cuboid(g,x,y,-.001,X-.236,Y,DECK-.081,m.dark)
            cuboid(g,X-.236,y,2.786,X,Y,DECK-.081,m.cream)
        else:
            cuboid(g,x,y,GROUND-.116,X,Y,DECK-.081,m.dark)
        paving(t,m,start,y,X,Y,DECK,.6,start=(-185.48,52.31),seam=.0067)
    # Trapezoidal threshold apron at the diagonal book-tower, bounded by the old brick wing.
    section(g,[(LEFT,60.24),(W,60.24),(W,65.64),(-190.46,65.64),
               (-190.46,63.7),(LEFT,59.44+1.0)],GROUND-.11,DECK-.003,m.paving[0])
    for x in (RAIL,-179.565):
        g.box(x,68.294,DECK-.133,.262,.718,.266,m.cream)
    s=Shape()
    for x,y,X,Y in ((-182.59,67.93,-181.82,YARD),(-179.58,69.316,E,69.56)):
        cuboid(s,x,y,DECK-.357,X,Y,DECK-.092,m.cream)
    cuboid(s,RAIL,YARD-.246,DECK-.369,-177.728,YARD,DECK-.071,m.cream)
    cuboid(s,-188.302,95.94,.013,-185.034,96.147,3.046,m.dark)
    for h in (.741,1.59,2.44):
        s.box(-186.687,96.157,h,3.296,.035,.121,m.silver)
    st.add(SOUTH_ZONE,'南台至北台连续基座',g)
    st.add(SOUTH_ZONE,'逐块花岗石与水泥拼缝',t)
    st.add(BACK_ZONE,'下沉庭院板边及台基腰线',s)
    g=Shape()
    gutter(g,m,Face('W',RAIL),68.048,85.657,.47,DECK+.004,.175)
    gutter(g,m,Face('S',YARD),W+.72,RAIL-.52,.329,DECK+.004,.149)
    # Thin paired joints in the open court. Board and door steps straddle these courses.
    for y in (54.302,55.757,57.938,59.537):
        for delta in (0,.144):
            g.box(-174.49,y+delta,DECK+.0008,27.76,.012,.0009,m.joint)
    for x in (-180.162,-174.73,-169.096):
        for delta in (0,.14):
            g.box(x+delta,56.047,DECK+.0009,.008,7.51,.0011,m.joint)
    st.add(SOUTH_ZONE,'排水箅与双道石拼线',g)
    g=Shape()
    for y in (70.29,74.53,78.99,83.086):
        bench(g,m,Face('W',RAIL),y,1.029,DECK,1.638)
    for x in (-180.25,-176.256,-172.45,-168.613):
        bench(g,m,Face('N',HEAD),x,1.169,DECK,1.702)
    st.add(SOUTH_ZONE,'临竹与花池旁八张三拼条凳',g)
    g=Shape()
    for x in (-181.756,-178.453,-175.148):
        bench(g,m,Face('S',NORTH),x,.907,DECK)
    bench(g,m,Face('N',YARD),-180.325,.595,DECK)
    st.add(BACK_ZONE,'北平台及竹院转角条凳',g)
    g=Shape()
    rail(g,m,Face('W',RAIL),67.88,85.59,0.,DECK,frost=True,n=14)
    rail(g,m,Face('S',85.59),RAIL,-178.984,0.,DECK,frost=True,n=3,omit=(0,))
    rail(g,m,Face('W',N_EDGE),85.979,96.0,-.109,DECK,n=9)
    rail(g,m,Face('N',OUTER),N_EDGE+.109,TOP,-.11,DECK,n=3,omit=(0,3))
    rail(g,m,Face('N',NORTH),TOP,E,-.135,DECK,n=12)
    st.add(BACK_ZONE,'横纹夹胶栏板与不锈钢横杆',g)


def front_flight(st,m):
    # Top and east cheek are visible in the videos. Lower run follows the earlier approach study.
    g,t,side=Shape(),Shape(),Shape()
    span=RIGHT-LEFT
    rise=(DECK-GROUND)/21
    a=HEAD
    for i in range(21):
        b=a-(.896 if i==10 else .364)
        level=DECK-(i+1)*rise
        g.box((LEFT+RIGHT)*.5,a,level+rise*.5,span,.05,rise,m.rise)
        if i<20:
            cuboid(g,LEFT,b,.001,RIGHT,a,level-.041,m.ground)
            for k in range(12):
                cuboid(t,LEFT+span*k/12+.002,b-.018,level-.041,
                       LEFT+span*(k+1)/12-.002,a-.017,level,m.paving[(2*k+i)%6])
            for d in (.044,.066,.088):
                t.box((LEFT+RIGHT)/2,b+d,level+.0006,span,.006,.0009,m.joint)
        a=b
    for edge in (LEFT-.291,RIGHT+.32):
        for i in range(11):
            x1=a+(HEAD-a)*i/11
            x2=a+(HEAD-a)*(i+1)/11
            z1=.193+(DECK+.143)*i/11
            z2=.193+(DECK+.143)*(i+1)/11
            if edge>RIGHT:
                z1=z2=DECK+.336
            cuboid(side,edge-.281,x1,.01,edge+.281,x2,min(z1,z2)-.093,m.rise)
            section_x=[(edge-.313,x1,z1-.122),(edge-.313,x2-.004,z2-.122),
                       (edge-.313,x2-.004,z2),(edge-.313,x1,z1)]
            side.shell(section_x,[(x+.626,y,z) for x,y,z in section_x],m.step)
    cuboid(g,LEFT-.95,a-1.85,.004,RIGHT+.6,a+.364,GROUND,m.ground)
    t.box((LEFT+RIGHT)/2,HEAD-.009,DECK-.0195,span,.071,.039,m.edge)
    # Small corner return along the eastern cheek of the approach.
    cuboid(side,RIGHT,49.44,GROUND-.1,RIGHT+1.94,HEAD,DECK+.239,m.rise)
    for k in range(3):
        cuboid(side,RIGHT+.61,49.446+k*.943,DECK+.232,RIGHT+1.942,
               49.444+(k+1)*.943,DECK+.328,m.paving[k])
    desc='上端、东侧花台和下行方向按现有影像，底部受遮挡，沿用大阶对照研究的十加十一级推定。'
    st.add(SOUTH_ZONE,'南向大阶基体与接路铺地',g,note=desc)
    st.add(SOUTH_ZONE,'南阶分板及防滑线',t,note=desc)
    st.add(SOUTH_ZONE,'南阶侧石和东侧平台',side,note=desc)


def north_flight(st,m):
    g,t,r=Shape(),Shape(),Shape()
    palette(m)
    leaves=Shape()
    rng=Random(130998)
    for start,end,low in ((TOE,END,GROUND),(HALF,TOP,GROUND+10*NSTEP)):
        run=(start-end)/9
        for j in range(10):
            x=start-run*j
            left=x-run if j<9 else (HALF if start==TOE else TOP)
            z=low+NSTEP*(j+1)
            if j<9 or start==TOE:
                cuboid(g,left,NORTH,.014,x,OUTER,z-.044,m.rise)
                for y,n in ((NORTH+.092,5),(OUTER-.371,2)):
                    litter(leaves,m,rng,left+.081,y,x-.106,y+.146,z,n)
            for col in range(3):
                y=NORTH+col*(OUTER-NORTH)/3
                cuboid(t,left if left==TOP else left-.018,y+.001,z-.046,x+.019,y+(OUTER-NORTH)/3-.002,z,m.step)
            t.rod((x+.016,NORTH,z-.017),(x+.016,OUTER,z-.017),.017,m.edge,10)
            if j<9:
                for dx in (.041,.063,.085):
                    t.box(x-dx,(NORTH+OUTER)/2,z+.0006,.0055,OUTER-NORTH,.001,m.silver)
        rail(r,m,Face('N',OUTER),end,start,-.11,low+10*NSTEP,low+NSTEP,n=3)
        beam(r,(start,OUTER-.1,low+.054),(end,OUTER-.1,low+10*NSTEP-.057),.192,.246,m.silver)
    rail(r,m,Face('N',OUTER),HALF,END,-.11,GROUND+10*NSTEP,n=1,omit=(0,1))
    r.box((HALF+END)/2,OUTER-.102,GROUND+10*NSTEP+.062,END-HALF,.204,.141,m.silver)
    rail(r,m,Face('N',OUTER),TOE,TOE+.316,-.11,GROUND+NSTEP,n=1,omit=(0,))
    # Swing gates shown open in the everyday version.
    for side in (1,-1):
        hinge=N_EDGE+.12 if side==1 else TOP-.125
        length=1.19
        x=hinge+side*.255
        y=NORTH+.088
        for h in (.108,1.023):
            r.rod((hinge,y,DECK+h),(x,y+length,DECK+h),.031,m.steel)
        for k in range(10):
            p=k/9
            u=hinge+(x-hinge)*p
            r.rod((u,y+length*p,DECK+.104),(u,y+length*p,DECK+1.026),
                  .021 if k in (0,9) else .011,m.steel)
    note='踏鼻点列可分出两段，每段十级。平台、杆件及开门角度按画面估算。'
    st.add(BACK_ZONE,'北侧沿墙两跑各十级',g,note=note)
    st.add(BACK_ZONE,'北梯石板与圆鼻口',t,note=note)
    st.add(BACK_ZONE,'北梯随坡栏杆与开扇',r,note=note)
    st.add(BACK_ZONE,'北梯靠墙落叶',leaves)


def lower_entry(st,m):
    g,s,b=Shape(),Shape(),Shape()
    f=Face('N',NORTH)
    a,c=-176.32,-172.23
    f.slab(g,a,c,-3.43,-3.525,.102,2.408,m.cream)
    for x in (a+.017,c-.017):
        f.box(g,x,-1.76,1.248,.038,3.515,2.315,m.cream)
    for k in range(20):
        f.box(g,(a+c)/2,-.0875-.175*k,.125,c-a,.175,.051,m.paving[1] if k%2 else m.silver)
    f.box(g,(a+c)/2,-1.76,2.396,c-a,3.52,.035,m.band)
    # Recessed glazed doors and side lights behind the brushed-steel reveal.
    for x in (a,c):
        f.box(g,x,.086,1.299,.134,.18,2.35,m.alloy)
    f.box(g,(a+c)/2,.077,2.432,c-a+.11,.18,.18,m.alloy)
    f.box(g,(a+c)/2,.084,.133,c-a,.201,.057,m.step)
    for x1,x2 in ((a+.067,a+1.015),(c-1.015,c-.067)):
        frame(s,f,m,(x1,x2,.16,2.342),1,d=.087,metal=m.alloy,glass=m.glass,rim=.023)
    doors(s,f,m,a+1.015,c-1.015,.16,2.342,style='plain',metal=m.alloy,d=.096)
    for h in (.836,1.669,2.606):
        for x,X in ((TOP,a-.082),(c+.081,E)):
            f.box(g,(x+X)/2,.019,h,X-x,.052,.127,m.silver)
    f.box(g,(TOP+E)/2,.05,2.971,E-TOP,.139,.112,m.silver)
    for x in (-176.768,-175.598,-174.428,-173.258,-172.088):
        f.box(b,x,.92,2.785,.075,1.873,.107,m.iron)
        f.beam(b,(x,.012,2.49),(x,1.061,2.775),.051,.079,m.iron)
        b.box(x,NORTH+.061,2.651,.165,.111,.464,m.alloy)
    for i in range(4):
        b.box(-176.183+1.17*i,NORTH+.929,2.856,1.164,1.866,.019,m.shed)
    b.box(-174.428,NORTH+1.856,2.803,4.815,.056,.128,m.alloy)
    st.add(BACK_ZONE,'梯脚深灰石墙与门套',g)
    st.add(BACK_ZONE,'下层玻璃门及侧亮',s)
    st.add(BACK_ZONE,'梯脚玻璃篷与斜撑',b)


def install(st,m):
    apron(st,m)
    front_flight(st,m)
    north_flight(st,m)
    lower_entry(st,m)
