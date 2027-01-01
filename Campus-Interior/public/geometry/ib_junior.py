# SPDX-License-Identifier: GPL-3.0-or-later
"""C0 rooms. Soft play equipment, foam tiles and glazing, built as real meshes."""
from math import sin,cos,pi,tau
from random import Random
from kit import Shape
from survey_parts import cuboid,beam,section,ball
from international_parts import frame, pane
from ib_parts import C,Face,wall,lum,text,number,opening,inside_window,ceiling,floor,finish,sink
from ib_north import PLAY,S,N,L,R,W,END

GRP='活动室·网架与软垫'
E=-142.436
P=-151.746
A,D=134.727,147.185
z=C[0]
H=z+.032
Z=3.159


class Vinyl:
    def __init__(self):
        colours=(('柠黄',(.99,.642,.053)),('湖蓝',(.017,.253,.79)),('西瓜红',(.917,.026,.069)),
                 ('鲜绿',(.041,.595,.126)),('明橙',(.917,.23,.029)),('青蓝',(.015,.677,.681)),
                 ('玫红',(.749,.037,.292)),('丁香',(.349,.114,.592)))
        self.ball=[finish('彩球·'+name,c,.274) for name,c in colours]
        self.yellow,self.blue,self.red,self.green,self.orange,self.aqua,self.pink,self.violet=self.ball
        self.cushion=[finish('拼垫·'+str(j),col,.626,detail=91,vary=.176) for j,col in enumerate((
            (.661,.196,.239),(.199,.553,.621),(.126,.552,.309),(.836,.67,.341),(.659,.223,.284)))]
        self.pad=[finish('护墙·'+str(j),col,.424,detail=36) for j,col in enumerate(
            ((.218,.362,.372),(.083,.441,.195),(.21,.385,.393)))]
        self.pipe=finish('防撞包管',(.066,.521,.091),.365,detail=36,vary=.128)
        self.net=finish('金黄织网',(.916,.614,.083),.62)
        self.stitch=finish('蓝垫缝边',(.011,.115,.342),.47)
        self.chute=finish('滑梯红塑',(.771,.013,.043),.235)


def pads(g,v):
    """Interlocking EVA, alternating teeth shared by neighbouring edges."""
    nx,ny=15,20
    sx=(E-P)/nx
    sy=(D-A)/ny
    def edge(i,j,dx,dy):
        pts=[]
        outer=(not dx and i in (0,nx)) or (not dy and j in (0,ny))
        n=1 if outer else 6
        for sub in range(n):
            for f in ((0.,) if outer else (0.,.214,.259,.745,.789)):
                k=(sub+f)/n
                h=.014 if .23<f<.75 else 0.
                x=P+(i+k*dx)*sx+dy*h
                y=A+(j+k*dy)*sy-dx*h
                pts.append((x,y))
        pts.append((P+(i+dx)*sx,A+(j+dy)*sy))
        return pts
    for i in range(nx):
        for j in range(ny):
            q=edge(i,j,1,0)[:-1]+edge(i+1,j,0,1)[:-1]+edge(i,j+1,1,0)[:0:-1]+edge(i,j,0,1)[:0:-1]
            center=P+(i+.5)*sx,A+(j+.5)*sy
            q=[(center[0]+(x-center[0])*.997,center[1]+(y-center[1])*.997) for x,y in q]
            color=(0 if (i+2*j)%9 else 4)
            if j>=11:
                color=1
            if i>=8 and 2<=j<=10:
                color=2 if i in (8,14) or j in (2,10) else 3
            section(g,q,z-.003,H,v.cushion[color])


def padding(g,f,v,a,b,green=False,h=1.143):
    count=round((b-a)/.575)
    for i in range(count):
        w=(b-a)/count
        Y=f.xyz(a+(i+.5)*w,.032,H+h/2)
        ball(g,*Y,w*.501 if f.ns else .045,.045 if f.ns else w*.501,h*.5,
             v.pad[1 if green else (i%2)*2],12,7,power=.122)


def shell(st,m,v):
    g,k,s=Shape(),Shape(),Shape()
    # The double door and the dark green sidelights face down the short access corridor.
    f=Face('N',S+.016)
    door=opening(k,f,m,-153.833,z,1.928,2.226,.279,'green',leaves=2)
    wall(g,f,m,R,END+.044,z,Z,[door])
    f=Face('W',P-.15)
    slots=[opening(k,f,m,u,z,1.493,2.142,.0,'library',leaves=2,angle=angle)
           for u,angle in ((145.348,85),(135.986,0))]
    for a,b in ((136.978,139.782),(141.012,144.232)):
        slots.append(inside_window(k,f,m,a,b,z,.994,2.442,3,False))
    wall(g,f,m,A,D,z,Z,slots)
    # White beams form a grid, padded columns stand at the edges of the play zones.
    floor(g,m,P,A,E,D,z,m.shadow)
    g.box((P+E)/2,(A+D)/2,3.162,E-P,D-A,.072,m.white)
    for i,x in enumerate((-150.231,-147.113,-143.986)):
        g.box(x,(A+D)/2,2.994,.219,D-A,.289,m.white)
    for j,y in enumerate((137.809,140.963,144.111)):
        g.box((P+E)/2,y,3.031,E-P,.219,.235,m.white)
    for x,y in ((-147.128,141.017),(-147.128,146.871),(-142.746,141.017)):
        g.box(x,y,1.534,.436,.437,2.816,m.white)
        g.box(x,y,H+.593,.469,.472,1.193,v.pad[1])
    for x,y in ((-149.131,142.148),(-144.457,136.094),(-146.341,139.361)):
        g.rod((x,y,2.842),(x,y,3.187),.026,m.alloy)
        g.box(x,y,2.786,.364,.278,.141,m.band)
        g.rod((x-.093,y-.175,2.794),(x-.093,y-.127,2.794),.043,m.iron,12)
    padding(k,Face('S',147.175),v,P,E,True)
    padding(k,Face('N',134.735),v,P,E)
    padding(k,Face('E',P+.017),v,136.79,144.546,h=.982)
    padding(k,Face('W',E-.012),v,A,140.998)
    padding(k,Face('W',E-.012),v,141.012,D,True)
    # Blue-white close blinds and square extractor plates appear along the two outer elevations.
    for f,centres in ((Face('N',A),(-150.357,-147.249,-144.055)),
                      (Face('W',E),(136.239,139.446,142.645,145.633))):
        for u in centres:
            for j in range(11):
                f.box(k,u,.034,1.406+j*.118,1.281,.023,.052,m.frost)
            f.box(k,u+.966,.051,2.613,.352,.103,.334,m.china)
            f.rod(k,(u+.966,.098,2.603),(u+.966,.113,2.603),.137,m.alloy,16)
            for j in range(6):
                f.box(k,u+.966,.122,2.497+.043*j,.198,.018,.012,m.band)
    for i,x in enumerate((-149.738,-146.336,-143.947)):
        for j,y in enumerate((137.742,142.771,145.622)):
            lum(st,'童室%d%d'%(i,j),(x,y,2.788),67 if j==0 else 52,2.11,2.49)
    pads(s,v)
    st.add(PLAY,'活动室井格梁和包柱',g)
    st.add(PLAY,'内窗与拼色软护墙',k)
    st.add(GRP,'咬合地垫四区',s)


def mesh(g,v,a,b,h,H,axis,at):
    """Netted sides, interrupted at the climb-in gap and at the slide."""
    hcount=max(2,round((b-a)/.067))
    vcount=max(2,round((H-h)/.067))
    def p(u,z):
        return (u,at,z) if axis==0 else (at,u,z)
    for j in range(hcount):
        u=a+(b-a)*(j+.5)/hcount
        g.rod(p(u,h),p(u,H),.0026,v.net,4)
    for j in range(vcount):
        z=h+(H-h)*(j+.5)/vcount
        g.rod(p(a,z),p(b,z),.0027,v.net,4)


def slide(g,v,x,y):
    """Rounded flanges follow a smooth cubic descent. Landing lip rests above the balls."""
    pts,faces=[],[]
    sections=36
    for i in range(sections+1):
        t=i/sections
        h=H+1.438-1.041*t*t*(3-2*t)
        u=y-2.263*t
        for a,z in ((-.364,-.046),(.364,-.046),(.392,.152),(.37,.194),(.322,.192),(.302,.028),
                    (.27,0),(-.27,0),(-.302,.028),(-.322,.192),(-.37,.194),(-.392,.152)):
            pts.append((x+a,u,h+z))
    for i in range(sections):
        for j in range(12):
            a=i*12+j
            b=i*12+(j+1)%12
            faces.append((a,b,b+12,a+12))
    faces.extend((tuple(reversed(range(12))),tuple(range(12*sections,len(pts)))))
    g.solid(pts,faces,v.chute,range(len(faces)-2))
    for sign in (-1,1):
        g.rod((x+sign*.424,y,H+1.378),(x+sign*.424,y,H+2.111),.073,v.yellow,12)
    for j in range(16):
        def pt(i):
            a=pi*i/16
            return (x+.424*cos(a),y,H+2.102+.306*sin(a))
        g.rod(pt(j),pt(j+1),.074,v.yellow,10)
    g.box(x,y+.065,H+1.424,.921,.272,.072,v.red)


def pit(st,m,v):
    g,k,s,b=Shape(),Shape(),Shape(),Shape()
    x,X=-149.97,-143.094
    y,Y=141.425,146.392
    # The raised play deck occupies the rear strip. The front remains open above the balls.
    line=144.739
    height=H+2.522
    low=H+1.434
    slide_x=-144.311
    xs=(x,-148.213,-146.532,-144.828,X)
    ys=(y,143.056,line,Y)
    for a in xs:
        for u in ys:
            if a not in (x,X) and u==143.056:
                continue
            if u==line and abs(a-slide_x)<.53:
                continue
            tip=height if u>=line or a==x else H+1.886
            g.rod((a,u,H),(a,u,tip),.063,v.pipe,12)
            for t in (H+.537,tip-.146):
                g.rod((a,u,t),(a,u,t+.027),.066,m.green,12)
            if u>y and u<Y and a not in (x,X):
                g.rod((a,u,H),(a,u,H+.571),.076,v.blue,12)
    for u in (line,Y):
        g.rod((x,u,height),(X,u,height),.061,v.pipe,12)
        g.rod((x,u,low),(X,u,low),.071,v.pipe,12)
    for a in xs:
        g.rod((a,line,height),(a,Y,height),.059,v.pipe,12)
    for a in (x,X):
        if a==x:
            g.rod((a,y,height),(a,line,height),.057,v.pipe,12)
        g.rod((a,y,H+1.885),(a,line,H+1.885),.054,v.pipe,12)
        g.rod((a,y,low),(a,Y,low),.052,v.pipe,12)
        g.box(a,(line+y)/2,H+.168,.17,line-y,.336,v.blue)
        g.box(a,(line+Y)/2,H+.169,.18,Y-line,.338,v.blue)
    g.rod((x,y,H+1.888),(X,y,H+1.888),.059,v.pipe,12)
    g.box((x+X)/2,Y,H+.161,X-x,.166,.322,v.blue)
    for a,u in ((x,-148.269),(-147.423,X)):
        g.box((a+u)/2,y,H+.163,u-a,.172,.325,v.blue)
        mesh(k,v,a,u,H+.241,H+1.887,0,y)
    for a,u in ((x,slide_x-.51),(slide_x+.507,X)):
        mesh(k,v,a,u,low,height,0,line)
    for a in (x,X):
        mesh(k,v,y,line,H+.277,H+1.882,1,a)
        mesh(k,v,line,Y,H+.279,height,1,a)
    mesh(k,v,x,X,H+.316,height,0,Y)
    g.box((x+X)/2,(line+Y)/2,low-.052,X-x,Y-line,.128,v.orange)
    for j in range(3):
        g.box(-147.837,y-.687+.241*j,H+.058+j*.057,.833,.246,.115+j*.114,v.aqua)
        g.box(-147.837,y-.687+.241*j,H+.118+j*.114,.842,.21,.017,v.blue)
    # West-facing red round porthole on the upper deck.
    for j in range(28):
        def pt(t):
            a=t*tau/28
            return (x-.083,145.532+.431*cos(a),low+.545+.432*sin(a))
        s.rod(pt(j),pt(j+1),.079,v.chute,10)
    slide(s,v,slide_x,line+.048)
    # Deterministic staggered packing. Omit the volume below the opaque perimeter pads.
    rng=Random(2481)
    count=0
    for layer in range(2):
        for j in range(52):
            for i in range(65):
                a=-149.798+.101*i+.047*(j%2)+.034*layer+rng.uniform(-.004,.004)
                u=141.578+j*.089+.032*layer+rng.uniform(-.003,.003)
                if a>X-.139 or u>Y-.142:
                    continue
                if u>line and i%2 and not layer:
                    continue
                r=rng.uniform(.046,.049)
                h=H+.189+layer*.084+.024*cos(i*.5)*sin(j*.38)+rng.uniform(-.013,.013)
                ball(b,a,u,h,r,r,r,rng.choice(v.ball[:7]),8,5)
                count+=1
    for i in range(18):
        a,u=rng.uniform(-149.615,-143.272),rng.uniform(139.486,141.14)
        ball(b,a,u,H+.051,.051,.051,.051,rng.choice(v.ball),10,6)
    st.add(GRP,'绿色两层软包管架',g)
    st.add(GRP,'黄绳围网与入口',k)
    st.add(GRP,'圆形舷窗与曲面滑梯',s)
    ob=st.add(GRP,'彩色海洋球',b,note='依据滑梯与球池的相对位置排列可见表层球，数量和颜色分布仅供表现。')
    ob['球池可见球数']=count


def climber(st,m,v):
    """Square foam climbing pyramid, striped ramps, two ranks of holds and low rollers."""
    g,k=Shape(),Shape()
    x,y=-144.686,138.206
    z=H+.099
    a,b=1.254,.379
    h=1.062
    ball(g,x,y,H+.05,1.885,1.884,.052,v.red,16,8,.094)
    for j in range(4):
        angle=j*pi/2
        def pt(u,d,t):
            return (x+u*cos(angle)-d*sin(angle),y+u*sin(angle)+d*cos(angle),z+t)
        def ring(mag,t):
            return [pt(mag*du,mag*dv,t) for du,dv in ((-1,-1),(1,-1),(1,1),(-1,1))]
        if not j:
            g.shell(ring(a,0),ring(b,h),v.blue)
            ball(g,x,y,z+h+.014,b+.014,b+.014,.061,v.red,12,7,.103)
        slope=(h*h+(a-b)**2)**.5
        for sign in (-1,1):
            g.rod(pt(sign*a,a,0),pt(sign*b,b,h),.019,v.stitch)
        g.rod(pt(1.833,1.833,-.051),pt(-1.833,1.833,-.051),.011,v.pink)
        if j%2==0:
            for t in (.13,.317,.507,.697,.882):
                d=a+(b-a)*t
                beam(g,pt(0,d+.054,h*t-.021),pt(0,d-.043,h*t+.106),
                     .708,.095,v.red)
            for sign in (-1,1):
                g.rod(pt(sign*b,a,.02),pt(sign*b,b,h+.02),.014,v.stitch)
        else:
            for t,n in ((.228,3),(.565,2),(.835,1)):
                d=a+(b-a)*t
                for step in range(n):
                    u=(step-(n-1)/2)*.548
                    g.rod(pt(u,d,h*t),pt(u,d+.091*h/slope,h*t+.091*(a-b)/slope),.138,v.yellow,16)
    # Four horizontal rollers held between two triangular yellow cheeks.
    for a in (-149.18,-147.692):
        def triangle(u):
            return [(u,135.011,H),(u,136.301,H),(u,135.044,H+.841)]
        g.shell(triangle(a-.06),triangle(a+.06),v.yellow)
    for j,tint in enumerate((v.pink,v.violet,v.orange,v.green)):
        u,h0=136.142-.284*j,H+.139+.165*j
        g.rod((-149.136,u,h0),(-147.719,u,h0),.132,tint,20)
    for a,b,y0,c,c1 in ((-144.807,-144.018,140.683,v.pink,v.yellow),
                        (-143.737,-143.16,140.463,v.blue,v.aqua)):
        g.rod((a,y0,H+.181),(b,y0,H+.181),.182,c,24)
        g.rod((a-.013,y0,H+.181),(a+.007,y0,H+.181),.177,c1,24)
    for j in range(3):
        a=-150.636+j*.374
        def wedge(u):
            return [(u,138.637,H),(u,140.186,H),(u,140.156,H+.584)]
        g.shell(wedge(a-.183),wedge(a+.183),v.blue)
    for i in range(6):
        a=-150.943+i*.363
        k.box(a,134.988,H+.297,.024,.386,.594,m.oak)
    for i in (0,.296,.607):
        k.box(-150.039,134.988,H+i,1.864,.401,.028,m.birch)
    for i,(a,u,tint) in enumerate(((-151.178,138.516,v.green),(-151.153,137.962,v.yellow),
                                   (-150.791,137.813,v.red),(-151.013,137.417,v.violet),
                                   (-150.646,137.236,v.blue),(-150.796,136.926,v.orange))):
        ball(k,a,u,H+.143,.168,.146,.144,tint,12,6,power=.168)
    st.add(GRP,'四色攀爬垫与软滚筒',g)
    st.add(GRP,'窗边木格柜与积木',k)


def vestibule(st,m):
    g,k=Shape(),Shape()
    # Between the playroom and C004 the camera turns at the same four green leaves as the
    # exterior north porch. The secondary leaf in the side wall is independently recessed.
    floor(g,m,-155.263,A,P,S,z,m.creamstone,.648)
    floor(g,m,R,140.849,-155.262,S,z,m.creamstone)
    wall(g,Face('E',-155.163),m,A,140.886,z,Z)
    f=Face('E',R)
    holes=[opening(k,f,m,144.403,z,1.104,2.168,0.,'green',angle=31),
           inside_window(k,f,m,145.277,146.997,z,1.037,2.303,2,False)]
    wall(g,f,m,140.823,S-.107,z,Z,holes)
    # Screen by the landing, clear glazed return above three horizontal rails.
    f=Face('E',R)
    hole=opening(k,f,m,148.389,z,1.952,2.316,0.,'glass',leaves=2,angle=89)
    wall(g,f,m,S,150.241,z,Z,[hole])
    f=Face('N',S+.008)
    hole=opening(k,f,m,-157.365,z,1.049,2.15,0.,'green',hinge=-1)
    wall(g,f,m,L,R,z,Z,[hole])
    wall(g,Face('E',L),m,140.842,S,z,Z)
    for j in range(4):
        g.box(-153.561,135.443+3.217*j,2.941,3.302,.232,.361,m.white)
    ceiling(g,m,-155.159,A,P-.127,S,3.116,.605,'none')
    for j in (0,1,2):
        lum(st,'活动廊'+str(j),(-153.629,136.668+4.045*j,2.72),61,2.36,3.24)
    ceiling(g,m,-162.111,N,-156.227,152.381,z+2.734,.607,'none')
    lum(st,'北门厅',(-159.617,150.844,2.743),46,3.86,2.6)
    st.add(PLAY,'内廊和门厅',g)
    st.add(PLAY,'通向窗梯的绿门',k)


def arches(g,m,x,a,b,centres,top):
    """Two semicircular openings, solid intrados at wall depth and skirting under spring line."""
    f=Face('E',x)
    radius=.889
    spring=z+1.436
    holes=[]
    for c in centres:
        holes.append((c-radius,c+radius,z-.001,spring+radius+.038))
        cross=[(c+radius,spring+radius+.038),(c-radius,spring+radius+.038)]
        for j in range(33):
            angle=pi*(1-j/32)
            cross.append((c+radius*cos(angle),spring+radius*sin(angle)))
        g.shell([f.xyz(u,-.273,h) for u,h in cross],[f.xyz(u,0,h) for u,h in cross],m.white)
        for side in (-1,1):
            f.box(g,c+(radius-.008)*side,-.136,z+.053,.017,.271,.106,m.foot)
    wall(g,f,m,a,b,z,top,holes,thick=.273)


def ground(st,m):
    g,k=Shape(),Shape()
    h=z+2.657
    a,b=140.836,154.299
    # The court end door lies just to the west of the partition. Preserve the hinge clearance.
    start=-162.027
    floor(g,m,W,a,start,S,z,m.creamstone)
    floor(g,m,W,N,-163.189,b,z,m.creamstone)
    floor(g,m,-163.19,N,-161.922,152.349,z,m.speck)
    floor(g,m,start,a,L,S,z,m.speck)
    floor(g,m,W,S,start,N,z,m.creamstone)
    # North exit is east of the partition. South exit lies on its other side. Offset the
    # partition between its two arches so that the jambs miss both exterior door openings.
    xs,xn=-170.466,-171.997
    arches(g,m,xs,a,147.811,(142.087,),h+.043)
    arches(g,m,xn,147.647,b,(152.971,),h+.043)
    wall(g,Face('N',147.811),m,xn,xs-.273,z,h+.031)
    pillar=-170.607
    g.box(pillar,147.378,z+1.307,.613,.717,2.645,m.white)
    g.box(pillar,147.378,z+.053,.648,.752,.106,m.foot)
    for f,u in ((Face('E',xs),143.582),(Face('W',xn-.273),151.729)):
        f.box(k,u,.057,z+.914,.206,.118,.22,m.gold)
        f.box(k,u,.089,z+.787,.096,.068,.068,m.china)
    f=Face('E',xs)
    number(k,f,'C004',143.571,z+1.775,m.foot,.078,.066)
    for t in (1.686,1.291):
        f.box(k,143.627,.009,z+t,.516,.013,.027,m.alloy)
    for x in (-181.46,-177.06):
        g.box(x,154.063,z+1.302,.486,.446,2.658,m.white)
        g.box(x,154.063,z+.053,.523,.487,.109,m.foot)
    f=Face('E',start)
    hole=opening(k,f,m,148.411,z,1.831,2.198,0.,'green',leaves=2,angle=90)
    wall(g,f,m,a,152.379,z,h+.145,[hole])
    # Plain oak door on the right entering the large room. The sink wall faces the north slit door.
    f=Face('S',150.601)
    holes=[opening(k,f,m,-163.611,z,1.057,2.151,0.,'timber',angle=0)]
    wall(g,f,m,-165.312,start,z,h+.139,holes)
    wall(g,Face('W',-165.341),m,150.596,b,z,h+.113)
    sink(k,Face('W',-165.344),m,150.764,154.202,z,3,True)
    f=Face('W',start-.167)
    for j in range(2):
        u=142.069+2.518*j
        f.box(k,u,.122,z+.942,.331,.176,.351,m.band)
        f.box(k,u,.212,z+.97,.271,.013,.248,m.chalk)
    f=Face('W',-162.891)
    wall(g,f,m,152.367,154.304,z,h+.186)
    floor(g,m,-163.345,152.349,-162.913,b,z,m.speck)
    ceiling(g,m,W,a,-165.268,b,h,.592,'panel',5)
    ceiling(g,m,-165.253,a,L,S,h,.592,'panel',5)
    ceiling(g,m,-165.259,S,-162.107,152.429,h,.592,'panel',5)
    # Dark blue-gray perimeter laid into a warmer centre; returns through both archways.
    for u in (a+.102,b-.113):
        g.box(-175.621,u,z+.005,20.901,.207,.01,m.ash)
    for x in (W+.108,xs-.39,xs+.11,xn-.39,xn+.11,start-.259):
        y,Y=(a,b)
        if x in (xs-.39,xs+.11):
            Y=147.689
        if x in (xn-.39,xn+.11):
            y=147.694
        g.box(x,(y+Y)*.5,z+.005,.213,Y-y,.01,m.ash)
    for i,x in enumerate((-182.542,-175.811,-167.49,-163.251)):
        for j,y in enumerate((144.016,149.321,152.57)):
            if i==3 and j==2:
                continue
            lum(st,'双拱%d%d'%(i,j),(x,y,h-.151),88 if i<3 else 31,3.872 if i<3 else 1.84,3.91)
    st.add(PLAY,'C004双拱与转折隔墙',g,note='门与两端的外墙相符。中间错位由两扇实际外门推得，非实测隔墙。')
    st.add(PLAY,'C004小镜与低水槽',k)


def install(st,m):
    v=Vinyl()
    shell(st,m,v)
    pit(st,m,v)
    climber(st,m,v)
    vestibule(st,m)
    ground(st,m)
