# SPDX-License-Identifier: GPL-3.0-or-later
"""Recessed bamboo courtyard. The stair and curved room share one fitted centre."""
from math import pi, sin, cos, ceil
from kit import Shape
from survey_parts import beam, cuboid, section, radial
from international_parts import Face, DECK, GROUND, YARD, RAIL, E, partition, doors, frame

GROUP='竹院·弧墙和石梯'
CX,CY,R=-166.96,84.25,10.77
FIRST,LAST=.039,.565
TIP=.807
WIDTH=1.244
BOTTOM=.161
COUNT=20


def point(a,offset,z):
    return CX-(R+offset)*cos(a),CY-(R+offset)*sin(a),z


def sector(g,m,a,b,x,X,z,Z,n=None):
    radial(g,CX,CY,pi+a,pi+b,R+x,R+X,z,Z,m,n or max(1,ceil((b-a)*48)))


def skin(g,m,a,b,x,z,Z,n):
    for i in range(n):
        s=a+(b-a)*i/n
        e=a+(b-a)*(i+1)/n
        g.solid([point(s,x,z),point(e,x,z),point(e,x,Z),point(s,x,Z)],[(0,1,2,3)],m)


def curved_room(st,m):
    g,k,s=Shape(),Shape(),Shape()
    # North-facing slit windows have projecting pale boxes at their sills.
    f=Face('N',YARD)
    ports=[(a,a+.213,4.02,6.451) for a in (-175.16,-174.33,-173.505)]
    door=(-171.98,-171.03,3.328,5.584)
    f.infill(g,CX-R,E,DECK-.022,6.978,ports+[door],m.brick)
    for w in ports:
        partition(k,f,m,w,1,metal=m.green,opaque=True)
        f.box(k,(w[0]+w[1])/2,.097,3.924,.245,.189,.51,m.cream)
    doors(k,f,m,*door,n=1,style='solid',metal=m.teal)
    f.slab(g,CX-R,E,.065,-.302,6.976,7.142,m.band)
    f.slab(g,CX-R,E,.388,-.051,DECK,3.271,m.rise)
    f.slab(g,CX-R,E,.405,-.056,3.271,3.32,m.step)
    f.slab(g,-172.701,-170.929,.745,.384,DECK,3.189,m.step)
    # Flat return to the beginning of the arc.
    ret=Face('W',CX-R)
    ret.slab(g,CY,YARD-.28,0.,-.268,GROUND,3.508,m.dark)
    ret.slab(g,CY,YARD-.28,0.,-.268,3.508,6.992,m.brick)
    ret.slab(g,CY,YARD+.069,.096,-.278,6.971,7.145,m.band)
    ret.slab(g,CY,YARD,.134,-.034,3.358,3.493,m.silver)
    # Structural arc and banded granite skirt. The arc continues a short distance below the last tread.
    sector(g,m.dark,0,TIP,-.35,-.018,.06,3.488)
    for h in (.739,1.57,2.398):
        sector(g,m.silver,0,TIP,-.029,-.008,h,h+.119)
    sector(g,m.silver,0,TIP,-.078,.104,3.35,3.484)
    sector(g,m.brick,0,TIP,-.311,0.,3.482,6.976)
    sector(g,m.band,0,TIP,-.37,.109,6.976,7.139)
    for angle in (.257,.539,.755):
        a,b=angle-.071,min(TIP-.014,angle+.071)
        skin(k,m.cream,a,b,.009,3.875,4.643,8)
        skin(k,m.smoke,a,b,.047,4.65,6.313,8)
        skin(k,m.shadow,a,b,.012,4.64,6.34,9)
        for d in (a,(a+b)/2,b):
            k.rod(point(d,.066,4.635),point(d,.066,6.365),.031,m.green,10)
        for j in range(10):
            z=4.656+j*.187
            sector(k,m.green,a,b,.049,.112,z,z+.034,8)
    x,y,_=point(TIP,0,0)
    cy=Face('S',y)
    cy.slab(g,x,E,.001,-.302,3.508,6.98,m.brick)
    cy.slab(g,x,E,.124,-.345,6.975,7.139,m.band)
    cy.slab(g,x,E,.106,-.1,3.356,3.51,m.silver)
    shell=[point(0,0,0)[:2],(CX-R+.056,YARD-.056),(E-.036,YARD-.056),(E-.036,y+.056)]
    shell.extend(point(TIP*(23-i)/23,0,0)[:2] for i in range(23))
    shell=[(a+.035,b+.04) if b<CY+.001 else (a,b) for a,b in shell]
    section(s,shell,6.831,7.024,m.paving[2])
    section(s,shell,2.91,3.07,m.paving[2])
    # Splayed basement lights below the curve.
    q=.601
    for i,(a,b) in enumerate(((q,.722),(.724,TIP))):
        skin(k,m.brick,a,b,.002,.16,.936,6)
        skin(k,m.smoke,a,b,.019,.944,2.623,8)
        for v in (a,b):
            k.rod(point(v,.04,.947),point(v,.04,2.624),.027,m.green,8)
        for z in (.94,1.368,2.603):
            sector(k,m.green,a,b,.005,.072,z,z+.048,7)
    cy.infill(g,x,E,.04,3.357,[(x+.451,E-.426,.93,2.68)],m.dark)
    cy.slab(g,x+.45,E-.426,.013,-.082,.16,.932,m.brick)
    partition(k,cy,m,(x+.451,E-.426,.93,2.68),2,(1.373,),opaque=True)
    st.add(GROUP,'圆弧砖墙和三道花岗岩带',g)
    st.add(GROUP,'北侧三窄窗与曲面护窗',k)
    st.add(GROUP,'弧墙顶板与下层板',s)


def stair(st,m):
    g,r,k=Shape(),Shape(),Shape()
    # Fixed landing between the transverse walk and the first descending nose.
    left=CX-R-WIDTH
    cuboid(g,left,CY,.081,CX-R,YARD,DECK,m.step)
    sector(g,m.step,0,FIRST,0,WIDTH,.084,DECK-.036,4)
    step=(LAST-FIRST)/(COUNT-1)
    rise=(DECK-BOTTOM)/COUNT
    for j in range(COUNT):
        t=FIRST+j*step
        a=0. if j==0 else t-step
        z=DECK-j*rise
        if j:
            sector(g,m.rise,a,t,0.,WIDTH,.085,z-.034,2)
        sector(g,m.paving[(3+j)%6],max(0,a+.00145),t+.00133,.018,WIDTH,z-.037,z,3)
        beam(g,point(t,.036,z-.087),point(t,WIDTH-.026,z-.087),.049,.104,m.rise)
        g.rod(point(t+.00065,.018,z-.017),point(t+.00065,WIDTH,z-.017),.016,m.edge,10)
    # Smooth sloping curb on the wall side, and a continuous rail with translucent striped panels.
    def level(a):
        return DECK-(a-FIRST)/step*rise
    def slope(a,b,x,X,z,Z,finish):
        k.shell([point(a,x,level(a)+z),point(a,X,level(a)+z),
                 point(b,X,level(b)+z),point(b,x,level(b)+z)],
                [point(a,x,level(a)+Z),point(a,X,level(a)+Z),
                 point(b,X,level(b)+Z),point(b,x,level(b)+Z)],finish)
    for i in range(42):
        a=FIRST+(LAST-FIRST)*i/42
        b=FIRST+(LAST-FIRST)*(i+1)/42
        slope(a,b,-.029,.152,-.201,.031,m.step)
        r.rod(point(a,WIDTH-.056,level(a)+1.022),
              point(b,WIDTH-.056,level(b)+1.022),.037,m.steel,16)
    for i in range(7):
        a=FIRST+(LAST-FIRST)*i/6
        u=WIDTH-.056
        r.rod(point(a,u,level(a)-.111),point(a,u,level(a)+1.016),.027,m.steel,12)
        if i==6:
            break
        b=FIRST+(LAST-FIRST)*(i+1)/6
        for j in range(6):
            z=.085+j*.142
            pts=[point(v,u,level(v)+z+offset) for v,offset in
                 ((a+.003,0),(b-.003,0),(b-.003,.137),(a+.003,.137))]
            r.solid(pts,[(0,1,2,3)],m.fog)
            r.rod(pts[0],pts[1],.005,m.band,7)
    # Short level rail turns the corner into the high walk.
    t=point(FIRST,WIDTH-.056,DECK+1.022)
    post=(t[0],85.59,DECK+1.085)
    r.rod(t,post,.037,m.steel,16)
    r.rod(post,(-178.984,85.59,DECK+1.085),.037,m.steel,16)
    r.rod(post,(*post[:2],DECK),.028,m.steel)
    for i in range(6):
        z=DECK+.148+i*.144
        r.rod((t[0],t[1],z),(t[0],85.591,z),.011,m.steel)
    st.add(GROUP,'竹院弧形扇步和上平台',g,
           note='两次下行和一次上行影像。弯曲方向、起终点有依据，按二十级估计，未现场丈量。')
    st.add(GROUP,'扇步单侧玻璃栏和圆管扶手',r)
    st.add(GROUP,'沿弧墙连续斜压顶',k)


def pit(st,m):
    g,s,h=Shape(),Shape(),Shape()
    f=Face('E',RAIL)
    ws=[(v,v+2.566,1.052,2.522) for v in (68.754,72.375,78.061,81.818)]
    door=(75.953,76.963,BOTTOM,2.419)
    f.infill(g,67.927,YARD,GROUND,2.82,ws+[door],m.brick,.217)
    for rec in ws:
        partition(s,f,m,rec,2,(),grille=True,opaque=True)
    doors(s,f,m,*door,n=1,style='panel')
    f.slab(g,67.927,YARD,.063,-.322,2.661,DECK-.031,m.cream)
    f=Face('N',67.966)
    ws=[(-181.643,-179.812,1.,2.5)]
    f.infill(g,RAIL,-179.569,.067,2.744,ws,m.brick)
    partition(s,f,m,ws[0],2,grille=True,opaque=True)
    f.slab(g,RAIL,-179.55,.149,-.123,2.648,DECK,m.cream)
    # Textured, individually set glass bricks at the sunny low end.
    for f,a,b,has_door in ((Face('N',69.33),-179.565,E,True),
                           (Face('W',E),69.33,76.476,False)):
        u=-174.856
        holes=[(u,u+1.545,.132,2.438)] if has_door else []
        f.infill(g,a,b,.023,2.729,holes,m.silver,.106)
        if has_door:
            f.slab(s,u,u+1.545,.005,-.024,.158,1.101,m.teal)
        n=round((b-a)/.204)
        for i in range(n):
            v=a+(b-a)*(i+.5)/n
            for j in range(12):
                z=.25+j*.203
                if has_door and u-.097<v<u+1.642 and z<2.549:
                    continue
                f.box(h,v,.013,z,(b-a)/n-.009,.045,.193,m.fog)
                f.box(h,v,.023,z,.156,.034,.152,m.glass)
        if has_door:
            doors(s,f,m,*holes[0],style='panel',d=.026)
            f.slab(s,u+.063,u+1.471,.037,.01,.2,.92,m.teal)
        f.slab(g,a,b,.045,-.312,2.657,DECK,m.cream)
    f=Face('N',69.214)
    frame(s,f,m,(-176.34,E,3.12,6.653),5,(4.16,5.783),d=.0,metal=m.green)
    f.slab(g,-176.44,E,.04,-.215,6.591,6.854,m.cream)
    f.slab(g,-176.44,E,-.13,-1.033,6.524,6.641,m.band)
    st.add(GROUP,'竹院下层浅砖墙与托梁',g)
    st.add(GROUP,'院内防护格窗与绿门',s)
    st.add(GROUP,'折角玻璃砖墙',h)


def install(st,m):
    curved_room(st,m)
    stair(st,m)
    pit(st,m)
