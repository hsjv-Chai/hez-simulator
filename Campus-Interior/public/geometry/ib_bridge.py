# SPDX-License-Identifier: GPL-3.0-or-later
"""Three distinct crossings, from the classroom wing to the northern wing."""
from math import sin,cos,pi
from random import Random
from kit import Shape
from survey_parts import cuboid, ball
from ib_parts import B,C,BR,LANDING,SOFFIT,Face,ceiling,frame,opening,lum,finish
from international_link import LX,RX,A,B as END,GRID

L,R=LX+.292,RX-.277
X=(LX+RX)/2


def grade(g,x,y,X,Y,z,Z,tint,base=.055):
    points=[(x,y,z),(X,y,z),(X,Y,Z),(x,Y,Z)]
    g.shell([(u,v,h-base) for u,v,h in points],points,tint)


def screen(g,m,y,z,Z,north,wide=1.63,style='glass',roof=False):
    f=Face('S' if north else 'N',y)
    cx=X-.087 if north else X
    a,b=(L-.026,R-.136 if north else R)
    lo,hi=cx-wide*.5,cx+wide*.5
    h=2.185
    # At the north end a single leaf stays open to the roof. The door
    # at the opposite end opens toward the interior of B.
    opening(g,f,m,cx,z,wide,h,Z-z-h,style,leaves=2,depth=.104,
            angle=(0.,-87.) if roof and north else 88.)
    for p,q in ((a,lo),(hi,b)):
        if q-p<.112:
            f.slab(g,p,q,.012,-.102,z,Z,m.green)
            continue
        frame(g,f,m,(p,q,z,Z),1,(z+1.054,z+h),d=-.057,rim=.046,metal=m.green,glass=m.blackglass)
        if not roof:
            for j in range(6):
                f.box(g,(p+q)/2,.021,z+.155+.154*j,q-p,.043,.038,m.green)
    f.box(g,cx,.006,z+.005,wide,.16,.012,m.steel)


def passages(st,m):
    for i in (1,2):
        z=BR[i]
        top=SOFFIT[i]
        g,k=Shape(),Shape()
        for a,b,low,high in ((A,END,z,z),(END,LANDING[i],z,C[i])):
            grade(g,LX+.177,a,RX-.175,b,low,high,m.speck,.128)
            if a==END and i==2:
                # Behind the glazed screen the walls shift to the width of the lobby.
                for x in (-158.774,-156.171-.244):
                    grade(g,x,a,x+.244,b,low+.002,high+.002,m.border[i],.004)
                grade(g,-158.78,a,-158.753,b,low+.111,high+.111,m.foot,.113)
            else:
                for x in (L-.125,R-.182):
                    grade(g,x,a,x+.307,b,low+.002,high+.002,m.border[i],.004)
                    u=x+.144 if x<L else x+.166
                    grade(g,u-.01,a,u+.01,b,low+.096,high+.096,m.foot,.098)
        ceiling(g,m,L-.111,A,R+.032,147.254,top,.603,'spot',4)
        # Closure against the slightly higher lobby ceiling.
        cuboid(g,L-.077,147.219,top,R+.021,147.254,C[i]+3.036,m.chalk)
        f=Face('W',LX)
        # Slotted expansion breaks and beaded white pilasters on the court side.
        for j,y in enumerate(GRID):
            if 0<j<5:
                f.box(k,y,-.334,(z+top)/2,.518,.21,top-z,m.white)
                f.box(k,y,-.389,z+.053,.552,.13,.106,m.foot)
            if j in (1,4):
                for s in (-1,1):
                    k.box(X,y+s*.037,z+.003,R-L,.025,.005,m.iron)
                k.box(X,y,z+.003,R-L,.039,.004,m.silver)
        if i==1:
            for j in range(6):
                f.box(k,(GRID[-1]+GRID[-2])/2,-.345,z+.173+.151*j,
                      GRID[-1]-GRID[-2]-.522,.054,.041,m.green)
        screen(k,m,134.858 if i==1 else 140.731,z+.004 if i==1 else z+.031,top,True)
        for j,y in enumerate((114.1,122.68,131.55,140.86)):
            lum(st,'玻廊%d·%d'%(i,j),(X,y,top-.129),43 if i==2 else 24,1.57,4.21)
        st.add('连桥·两层内廊',str(i)+'层·走道与浅色吊顶',g,
               note='红色球场、白拱与侧窗砖墙锁定相对方向。门槛之间的高差按已有外壳分摊。')
        st.add('连桥·两层内廊',str(i)+'层·侧亮门与柱脚',k)


def planter(g,m,x,y,h,j):
    soil=m.earth
    tint=finish('青黑花盆',(.037,.042,.039),.39,detail=31)
    g.rod((x,y,h),(x,y,h+.339),.183,tint,20,r2=.249)
    g.rod((x,y,h+.313),(x,y,h+.371),.256,tint,20)
    g.rod((x,y,h+.369),(x,y,h+.377),.23,soil,20)
    rng=Random(171+j)
    for i in range(24):
        a=rng.random()*pi*2
        D=rng.uniform(.12,.341)
        H=rng.uniform(.191,.483)
        vs=[]
        for n in range(7):
            t=n/6
            R=.073+D*t
            z=h+.372+H*(t*1.72-1.34*t*t)
            for s in (-1,0,1):
                w=s*.018*sin(pi*(.052+.9*t))
                vs.append((x+R*cos(a)-w*sin(a),y+R*sin(a)+w*cos(a),z+.015*abs(s)))
        g.solid(vs,[(n,n+3,n+4,n+1) for n in range(18) if n%3!=2],
                finish('冬叶'+str(i%3),((.096,.175,.028),(.069,.109,.016),(.238,.222,.088))[i%3],.7))


def rooftop(st,m):
    g,k,h=Shape(),Shape(),Shape()
    X0,X1=LX+.219,RX-.209
    z=BR[3]
    gray=finish('桥面微露骨料',(.326,.282,.223),.84,detail=88,vary=.517)
    blush=finish('露台暖砖',(.435,.327,.228),.71,detail=43,vary=.783)
    finishes=[finish('桥砖'+str(j),(.407*s,.282*s,.184*s),.763,detail=74,vary=.435)
              for j,s in enumerate((.87,1.,1.123,.936))]
    rng=Random(773)
    y0=A-2.912
    y1=145.038
    # Two raised expansion joints. The video goes up, over a pale strip and
    # back down at each end. Widths and falls are fitted to the existing slabs.
    stops=((y0,B[3]),(A-1.51,B[3]),(A-.185,11.528),(A+.204,11.528),
           (A+1.638,z),(END-1.638,z),(END-.204,11.554),(END+.185,11.554),
           (END+1.51,C[3]),(y1,C[3]))
    lip=finish('接缝白石',(.724,.706,.645),.748,detail=83,vary=.27)
    dark=finish('接缝黑胶',(.022,.021,.024),.84)
    skirt=finish('桥沿劈开砖',(.273,.154,.091),.762,detail=33,vary=.685)
    grout=finish('桥面勾缝',(.073,.051,.047),.863)
    for j,((a,lo),(b,hi)) in enumerate(zip(stops,stops[1:])):
        grade(g,X0,a,X1,b,lo-.008,hi-.008,grout,.172)
        if j in (1,3,5,7):
            grade(g,X0,a,X1,b,lo,hi,gray,.015)
            for i in range(27):
                v=(i+.5)/27
                g.box(X,a+(b-a)*v,lo+(hi-lo)*v+.0005,X1-X0,.007,.0014,m.rise)
        elif j in (2,6):
            grade(g,X0,a,X1,b,lo,hi,lip,.015)
            for y in (a+.028,b-.028):
                g.box(X,y,lo+.001,X1-X0,.009,.002,dark)
        else:
            count=round((b-a)/.334)
            for ix in range(8):
                for iy in range(count):
                    p,q=iy/count,(iy+1)/count
                    grade(g,X0+(X1-X0)*ix/8+.0026,a+p*(b-a)+.0026,
                          X0+(X1-X0)*(ix+1)/8-.0026,a+q*(b-a)-.0026,lo,hi,
                          rng.choice(finishes) if j!=8 else blush,.014)
        for u in (X0-.006,X1-.136):
            # The curb tapers to the expansion strips. Keep the posts visible in front of the rail.
            uz=z+.217 if j not in (0,8) else lo+.219
            vz=z+.217 if j not in (0,8) else hi+.219
            if j==1:uz=lo+.219
            if j==7:vz=hi+.219
            if j in (2,6):continue
            uz=max(uz,lo+.015)
            vz=max(vz,hi+.015)
            grade(g,u,a,u+.142,b,uz,vz,skirt,.277)
            grade(g,u-.005,a,u+.147,b,uz+.016,vz+.016,m.rise,.017)
            count=round((b-a)/.38)
            for n in range(1,count):
                t=n/count
                floor=lo+(hi-lo)*t
                cap=uz+(vz-uz)*t
                g.box(u+.071,a+(b-a)*t,(floor+cap)/2,.146,.007,cap-floor,grout)
    for x in (LX+.314,RX-.314):
        for i in range(11):
            y=A+.078+(END-A-.156)*i/10
            for side in (-1,1):
                if (side<0 and i==0) or (side>0 and i==10):
                    continue
                k.rod((x,y,13.625),(x,y+.39*side,13.984),.014,m.lacquer,8)
            if i not in (0,10):
                k.box(x,y,11.636,.26,.278,.373,skirt)
                k.box(x,y,11.813,.274,.294,.036,m.rise)
        for n in range(3):
            k.rod((x,A,13.93-.087*n),(x,END,13.93-.087*n),.009,m.rafter,8)
    # A pair of dark pots flanks the long span, with dormant vines reaching the red frame.
    twig=finish('冬藤',(.081,.041,.023),.693,detail=61,vary=.58)
    for j,(a,b) in enumerate(((117.923,121.358),(130.657,136.931))):
        for side in (-1,1):
            y=a if side<0 else b
            x=X+side*.937
            planter(h,m,x,y,z,j+(3 if side<0 else 0))
            p=(x,y,z+.372)
            for i in range(1,14):
                u=i/13
                q=(x+side*(.285*u+.064*sin(u*17+j)),y+.176*sin(i*.63+side),z+.373+u*2.314)
                k.rod(p,q,.018-.01*u,twig,8,r2=.017-.01*u)
                if i%3==0:
                    r=q
                    for t in range(4):
                        w=(r[0]+rng.uniform(-.051,.057),r[1]+.126*side,r[2]+rng.uniform(.032,.143))
                        k.rod(r,w,.0058-t*.001,twig,6)
                        r=w
                p=q
    # Return the grille across the short B threshold as far as the door.
    for x in (LX+.314,RX-.314):
        k.box(x,(A+y0)/2,13.995,.088,A-y0,.117,m.rafter)
    for i in range(7):
        k.box(X,y0+.193+i*.392,14.081,RX-LX-.293,.064,.062,m.lacquer)

    # Setback at C. The continuous wall is on the west here. At B it is on the east.
    f=Face('E',LX+.275)
    f.slab(k,END+.024,y1,.003,-.249,C[3]-.358,14.459,m.brick)
    f.slab(k,END+.051,y1,.036,-.024,C[3]-.012,C[3]+.098,m.foot)
    for side in (-1,1):
        planter(h,m,X+side*.989,END+1.97,C[3],6+side)
        a=(X+side*.989,END+1.97,C[3]+.372)
        for n in range(12):
            p=(X+side*(.989+n*.019+.034*sin(n)),END+1.97+.21*sin(n*.67),a[2]+.172)
            k.rod(a,p,.013-.0007*n,twig,8)
            a=p
    f=Face('W',RX-.18)
    f.slab(k,END,y1,0.,-.177,C[3]-.364,C[3]+.763,m.white)
    f.slab(k,END,y1,.019,-.198,C[3]+.749,C[3]+.832,m.edge)
    for j in range(3):
        f.rod(k,(END,-.076,12.374+.148*j),(y1,-.076,12.374+.148*j),.021,m.steel)
    for y in (END+.065,(END+y1)/2,y1-.073):
        f.box(k,y,-.076,12.456,.037,.042,.422,m.steel)
    for y in (END+.063,END+2.23,y1-.059):
        for x in (LX+.331,RX-.292):
            k.box(x,y,12.769,.088,.088,2.602,m.lacquer)
        k.box(X,y,13.995,RX-LX-.318,.099,.118,m.lacquer)
    for i in range(11):
        k.box(X,END+.363+.396*i,14.081,RX-LX-.263,.064,.062,m.lacquer)
    screen(k,m,y1,C[3],14.206,True,1.59,'green',True)
    screen(k,m,y0,B[3],14.092,False,1.596,'glass',True)
    st.add('连桥·露台','防滑坡道与分缝砖',g,note='桥头两端见白色压条和短坡。两侧坡长与坡顶标高按三层门槛及桥下板底关系拟合。')
    st.add('连桥·露台','红架斜撑与端门侧亮',k)
    st.add('连桥·露台','槛边盆栽',h,note='依据桥面植盆与攀缘架，植株形态和数量近似。')


def install(st,m):
    passages(st,m)
    rooftop(st,m)
