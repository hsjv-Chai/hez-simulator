# SPDX-License-Identifier: GPL-3.0-or-later
"""B010's second entrance below the north terrace, tied to the existing exterior door."""
from math import cos, sin
from kit import Shape
from survey_parts import cuboid, radial, beam
from international_deck import (LIB_LEFT, LIB_RIGHT, LIB_CENTER as X, LIB_GLASS as Y,
                                LIB_PORTAL as JAMB, LIB_END as END, YARD)
from international_parts import E, Face, pane
from ib_parts import B, finish, floor, ceiling, wall, text, lum

GROUP='B010·北阶与还书台'
Z=B[0]
SILL=.161
LEAVES=('图书馆外门·西扇','图书馆外门·东扇')
THROAT=85.776
HATCH=(X-1.084,X+1.107)
HINGE=LIB_RIGHT-X-1.015


def book(g,f,x,h,w,d,ink):
    """Silhouette of the small open book on the etched horizontal strip."""
    for sign in (-1,1):
        def p(a,z):
            return f.xyz(x+sign*w*a,d,h+w*z)
        nodes=[p(0,-.28),p(.214,-.096),p(.471,-.056),p(.471,.324)]
        for a,b in zip(nodes,nodes[1:]):
            beam(g,a,b,.004,w*.073,ink)
        beam(g,p(.398,.383),p(.191,.318),.004,w*.042,ink)
        beam(g,p(.191,.318),p(.026,.193),.004,w*.042,ink)


def film(g,f,m,a,b):
    f.box(g,(a+b)/2,.006,1.081,b-a,.005,.198,m.frost)
    for i in range(2):
        x=a+(b-a)*(.25+.5*i)
        book(g,f,x+.101,1.081,.16,.011,m.iron)
        text(g,f,'HIS',x-.084,.011,1.088,.178,.106,m.iron)


def library_glazing(st,g,m):
    f=Face('N',Y)
    for j,sign in enumerate((-1,1)):
        hinge=X+sign*HINGE
        a,b=sorted((X+sign*.004,hinge-sign*.006))
        lo,hi=sorted((hinge+sign*.008,X+sign*1.978))
        film(g,f,m,lo,hi)
        k=Shape()
        pane(k,f,a,b,.174,2.331,0.,m.blackglass)
        film(k,f,m,a+.004,b-.004)
        for h in (.18,2.312):
            f.box(k,hinge-sign*.091,0,h,.166,.049,.036,m.alloy)
            f.rod(k,(hinge,0,h-.019),(hinge,0,h+.037),.011,m.iron)
        handle=X+sign*.052
        for side in (-1,1):
            for h in (.811,1.377):
                f.rod(k,(handle,0,h),(handle,.063*side,h),.012,m.steel)
            f.rod(k,(handle,.063*side,.807),(handle,.063*side,1.381),.015,m.steel)
        # In the reference the leaves meet at the middle. The hinge is the local origin.
        o=st.add(GROUP,LEAVES[j],k,(hinge,Y,SILL),note='实拍为关闭状态。绕局部 Z 轴向内旋转可查看连接，开启角度供检查。')
        o['检查开启角度']=sign*86.
        o.lock_location=(True,True,True)
        o.lock_rotation=(True,True,False)
    blue=finish('图书馆外门·孔雀蓝牌',(.003,.304,.477),.417)
    for j,lines in enumerate((('HIS','LIBRARY','HOURS','7:30 AM - 4:30 PM'),
                              ('HIS','COMMUNITY','LIBRARY'))):
        x=X-1.457-.027*j
        h=2.011-j*.369
        f.box(g,x,.009,h,.462,.008,.343,m.band)
        f.box(g,x,.014,h,.445,.006,.329,blue)
        for i,line in enumerate(lines):
            ht=h+.156-.309*(i+.5)/len(lines)
            text(g,f,line,x+.026*(i==0),.018,ht,.404,.252/len(lines),m.letter)
            if i==0:book(g,f,x-.089,ht,.061,.02,m.letter)


def entrance(st,m,tone):
    g=Shape()
    library_glazing(st,g,m)
    # An independent opening through the undercroft, aligned with the centre of the
    # glass front, the concave side of the counter and the rectangular return hatch.
    f=Face('S',JAMB)
    a,b=X-1.517,X+1.517
    wall(g,f,m,END,E-.01,Z,2.797,[(a,b,Z-.021,2.392)])
    for v in (a,b):
        f.box(g,v,-.074,1.287,.066,.245,2.253,m.oak)
    f.box(g,X,-.074,2.365,b-a,.242,.063,m.oak)
    f.box(g,X,.028,2.529,.336,.043,.125,m.green)
    f.box(g,X-.106,.054,2.529,.061,.012,.094,m.letter)
    for side in (-1,1):
        f.rod(g,(X+.032,.053,2.548),(X+.046*side+.032,.053,2.513),.006,m.letter)
    f.box(g,b-.28,.025,2.579,.088,.052,.119,m.red)
    for x in (a-.164,b+.184):
        f.box(g,x,-.188,1.447,.069,.043,.149,m.iron)
        f.box(g,x,-.212,1.471,.042,.007,.048,m.steel)
        f.box(g,x,-.216,1.418,.015,.004,.01,m.green)
    floor(g,m,END,YARD,-177.495,JAMB+.152,Z,tone)
    floor(g,m,-177.495,85.563,E+.125,JAMB+.152,Z,tone)
    # Low metal transition, then the parallel strips of the outside entrance mat.
    f.box(g,X,-.129,.164,b-a,.115,.035,m.alloy)
    cuboid(g,LIB_LEFT-.013,Y+.004,.078,LIB_RIGHT+.017,94.925,.135,m.ground)
    for x in (LIB_LEFT+.206,X,LIB_RIGHT-.207):
        cuboid(g,x-.003,Y+.19,.131,x+.003,94.923,.136,m.line)
    cuboid(g,LIB_LEFT+.02,Y+.082,.107,LIB_RIGHT-.016,Y+.167,.149,m.step)
    ceiling(g,m,END,YARD,-177.495,JAMB,2.717,.583,'panel',5)
    ceiling(g,m,-177.495,85.604,E+.125,JAMB,2.717,.583,'panel',5)
    # The column and structural beam replace the old solid wall between the two doors.
    cuboid(g,E-.151,85.808,2.449,E+.426,91.13,2.778,m.white)
    for x in (-177.473,-170.688):
        cuboid(g,x-.172,85.767,2.524,x+.172,JAMB+.01,2.764,m.white)
        for y in (86.139,91.238):
            g.box(x,y,1.459,.461,.423,2.583,m.foot)
            g.box(x,y,.241,.476,.438,.12,m.iron)
    cuboid(g,E-.425,91.062,.163,E+.317,JAMB+.01,2.779,m.white)
    # The striped apron and stair stay in their exterior collections. Both door leaves
    # are also present on the interior side and share the same transforms in 31.
    ob=st.add(GROUP,'梯脚入口与双牌',g,note='室外两块牌的馆名和时段均与走廊相符。以玻璃门、弧台背面及操作窗相对位置定位。')
    ob['版面']='HIS LIBRARY HOURS / 7:30 AM - 4:30 PM / HIS COMMUNITY LIBRARY'
    for j,(x,y,w) in enumerate(((X,92.331,36),(X,90.123,84),(-179.482,89.867,68),
                                 (X,87.355,63),(-171.765,87.511,39))):
        lum(st,'北门%d'%j,(x,y,2.196 if not j else 2.388),w,2.225,1.573)


def counter(st,m):
    from ib_lower import chinese
    g,h=Shape(),Shape()
    gray=finish('还书台·亚光灰',(.293,.268,.229),.533,detail=44)
    top=finish('还书台·圆口榉木',(.477,.226,.107),.344,detail=14,stretch=(.51,.517,3.21))
    # The return sign looks east, towards B010, while the long arc faces the glass entry.
    x,y=X,86.729
    for i,(a,b) in enumerate(((-.153,.418),(.418,1.245),(1.245,2.903))):
        high=Z+(.793 if i==1 else 1.093)
        n=max(17,round((b-a)*34))
        radial(g,x,y,a,b,1.961,2.053,Z+.038,high,gray,n)
        radial(g,x,y,a,b,1.973,2.039,Z,Z+.078,m.foot,n)
        radial(g,x,y,a,b,1.854,2.082,high-.023,high+.018,top,n)
        radial(g,x,y,a,b,1.337,2.002,Z+.721,Z+.766,top,n)
        for j in range(1 if i==0 else 2 if i==1 else 4):
            t=a+.08+j*.425
            beam(g,(x+1.356*cos(t),y+1.356*sin(t),Z+.376),
                 (x+1.98*cos(t),y+1.98*sin(t),Z+.376),.027,.721,gray)
    f=Face('E',x+2.084)
    f.box(h,86.932,-.049,Z+.829,.281,.105,.081,m.iron)
    f.box(h,86.932,.016,Z+.829,.546,.045,.342,m.navy)
    for j,(s,w) in enumerate((('HIS',.222),('BOOK RETURN',.505))):
        text(h,f,s,86.932,.041,Z+.937-.104*j,w,.075,m.letter)
    chinese(h,f,86.932,.042,Z+.733,.087,m)
    # Looking through the pass-through one sees the reverse of the arc, never its sign.
    f=Face('S',THROAT)
    a,b=HATCH
    wall(g,f,m,-177.526,-170.519,Z,2.885,[(a,b,Z+.911,Z+2.039)])
    for u in (a,b):
        f.box(g,u,-.101,Z+1.481,.046,.243,1.16,m.oak)
    for topz in (.918,2.031):
        f.box(g,X,-.093,Z+topz,b-a+.076,.233,.036,m.oak)
    f.box(g,X,-.313,Z+.894,b-a+.233,.791,.065,top)
    for u in (a,b,X):
        f.box(g,u,-.28,Z+.461,.05,.538,.884,gray)
    f.box(g,X,-.643,Z+.431,b-a,.059,.854,m.band)
    # Sightline across the return desk to the door by the foot of the two flights.
    st.add(GROUP,'弧形双高还书台与传递窗',g)
    ob=st.add(GROUP,'还书处标牌',h)
    ob['版面']='HIS / BOOK RETURN / 还书处'
