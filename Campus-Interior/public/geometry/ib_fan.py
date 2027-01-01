# SPDX-License-Identifier: GPL-3.0-or-later
"""B1 small performance room. Use the perimeter of the masonry arc, not a second cylinder."""
from math import cos,sin,pi,acos
from random import Random
from kit import Shape
from survey_parts import cuboid, section, beam
from international_curve import CX,CY,R,TIP,point,sector
from international_parts import E, YARD
from ib_parts import B, Face, finish, opening, wall, lum

GROUP='阶梯厅·弧形看台'
HEIGHT=B[1]
X0,Y0=point(TIP,0.,0.)[:2]
X1=-162.382
Y1=85.574


def interior(g,m,z,lower=False):
    """Dado behind the three original windows. Leave each reveal and the north slits open."""
    stop=2.877 if lower else 6.798
    low,high=(.934,2.64) if lower else (4.65,6.313)
    for h,H in ((z,low),(high,stop)):
        sector(g,m.white,0,TIP,-.371,-.308,h,H)
    if not lower:
        s=0.
        for c in (.257,.539,.755):
            a,b=c-.071,min(c+.071,TIP-.014)
            sector(g,m.white,s,a,-.376,-.306,low,high)
            sector(g,m.edge,a,b,-.422,.039,4.616,4.653)
            for angle in (a,(a+b)*.5,b):
                g.rod(point(angle,-.318,low),point(angle,-.318,high),.028,m.green)
            for h in (low+.724,high-.042):
                sector(g,m.green,a,b,-.345,-.311,h,h+.048)
            s=b
        sector(g,m.white,s,TIP,-.376,-.308,low,high)
    else:
        sector(g,m.white,0,.601,-.374,-.307,low,high)
    cuboid(g,CX-R+.244,CY-.019,z,CX-R+.392,YARD-.226,stop,m.white)


def footprint(x):
    edge=[point(j*TIP/50,-.193,0.)[:2] for j in range(51)]
    return edge+[(x,Y0+.127),(x,Y1),(CX-R+.186,Y1)]


def stage(st,m):
    g,k,h=Shape(),Shape(),Shape()
    z=HEIGHT
    interior(g,m,z)
    wood=[finish('剧场木地板'+str(i),(.296*s,.096*s,.043*s),.297,detail=11,
                 vary=.366,stretch=(.227,4.161,1.)) for i,s in enumerate((.973,1.069,1.18,.879,1.,1.062))]
    section(g,footprint(X1+.091),3.063,z-.013,m.walnut)
    rng=Random(19)
    # Clip each row to the curved wall. Fine running bond on the stage.
    for i in range(86):
        a=Y0+.278+i*.102
        b=min(a+.1013,Y1)
        if b<=a:
            break
        x=CX-((R-.373)**2-min(0.,a-CY)**2)**.5
        end=X1+.093
        while end>x+.003:
            start=max(x,end-rng.uniform(1.216,2.381))
            cuboid(g,start,a,z-.016,end,b,z,rng.choice(wood))
            end=start-.00094
    teal=finish('看台海蓝呢面',(.033,.268,.37),.732,detail=157,vary=.36)
    shade=finish('看台深蓝包边',(.016,.068,.122),.4)
    for i in range(3):
        inside=-2.46+i*.683
        top=z+(i+1)*.165
        # Continue the last tread to the straight return under the three narrow north lights.
        for a,b,low,high,col in ((inside,-.361,z,top-.019,teal),
                                 (inside-.012,inside+.059,top-.023,top+.003,shade),
                                 (inside+.059,-.36,top-.021,top,teal)):
            sector(g,col,0.,TIP,a,b,low,high,60)
            cuboid(g,CX-(R+b),CY,low,CX-(R+a),Y1,high,col)
            p,q=point(TIP,a,0)[:2],point(TIP,b,0)[:2]
            section(g,[p,q,(q[0],Y0+.239),(p[0],Y0+.239)],low,high,col)
    # Dark timber separators between windows and continuous light dado below the glass.
    for a,b in ((0.,.134),(.358,.453),(.634,.669)):
        sector(k,m.walnut,a,b,-.413,-.365,z+.482,6.812)
        for j in range(6):
            t=a+(b-a)*j/6
            sector(k,m.handrail,t,t+.00038,-.419,-.413,z+.485,6.796)
    side=Face('S',YARD-.274)
    ports=[(a,a+.213,4.02,6.451) for a in (-175.16,-174.33,-173.505)]
    side.infill(k,CX-R+.296,E+.204,z,6.839,ports+[(-171.98,-171.03,z,5.584)],m.white,.019,.019)
    side.infill(k,-172.766,E+.104,z,6.793,[(-171.98,-171.03,z,5.584)],m.walnut,.032,.057)
    f=Face('N',Y0+.321)
    hole=opening(k,f,m,-166.76,z,1.726,2.168,.0,'red',leaves=2,angle=0.)
    wall(k,f,m,X0+.096,X1+.197,z,6.845,[hole],m.walnut,.17,False)
    f=Face('W',X1)
    wall(k,f,m,Y0+.293,Y1,z,6.835,[(79.003,80.647,z-.005,5.641)],m.walnut,.161,False)
    # Shallow wall panels separated by negative joints, and a low strip at the foot.
    for j in range(13):
        y=Y0+.417+j*.639
        if not 78.94<y<80.709:
            f.box(k,y,.004,z+1.625,.004,.009,3.243,m.handrail)
    for x in (-173.726,-173.149):
        for h0 in (0.,.39,.785):
            h.box(x,85.155,z+.019+h0,.562,.568,.029,m.birch)
        for v in (-.273,.273):
            h.box(x+v,85.147,z+.405,.026,.566,.79,m.oak)
    st.add(GROUP,'径向三级蓝台与木地板',g,note='沿用竹院石梯同心弧墙的窗洞，三级蓝阶、木地板与窄窗关系取自厅内反打。')
    st.add(GROUP,'弧窗分隔与木护墙',k)
    st.add(GROUP,'上排矮柜',h)


def canopy(st,m):
    g,t,s=Shape(),Shape(),Shape()
    black=finish('黑色敞顶',(.017,.019,.024),.81)
    section(g,footprint(X1+.13),6.742,6.812,black)
    # Two banks of acoustic panels over the wood floor and cut-back panels at the arc.
    for i in range(24):
        x=X1-.304-i*.597
        if i in (7,8,9):
            continue
        for j in range(14):
            y=Y0+.647+j*.603
            if (x-.292-CX)**2+min(y-.298-CY,0)**2 > (R-.31)**2 and x<CX:
                continue
            z=6.425+.013*abs(i-8)
            g.box(x,y,z,.592,.598,.056,m.chalk)
            if i in (2,6,12,16,20) and j in (2,6,11):
                g.box(x,y,z-.034,.517,.52,.027,m.alloy)
                g.box(x,y,z-.056,.49,.493,.018,m.cream)
                for a in range(-3,4):
                    g.box(x,y+a*.065,z-.078,.508,.015,.037,m.band)
                for a in (-.078,.078):
                    g.box(x+a,y,z-.078,.019,.498,.028,m.iron)
            elif i%5==0 and j in (3,10):
                g.rod((x,y,z-.022),(x,y,z-.048),.116,m.silver,16)
                g.rod((x,y,z-.047),(x,y,z-.051),.087,m.cream,16)
    for dx in (-.331,.331):
        x=X1-5.064+dx
        t.rod((x,76.963,6.29),(x,85.577,6.29),.037,m.wrought,10)
        for j in range(13):
            y=77.547+.613*j
            t.rod((x,y,6.29),(x, y,6.772),.013,m.wrought,6)
            t.rod((x,y,6.29),(x-dx*2,y,6.29),.014,m.iron,6)
            if j%3!=1:
                continue
            t.rod((x,y,6.29),(x,y,6.106),.017,m.steel)
            t.rod((x,y,6.144),(x+dx*.437,y,5.89),.098,black,16,.077)
            t.rod((x+dx*.436,y,5.899),(x+dx*.455,y,5.875),.059,m.cream,16)
    for j in range(8):
        x=X1-4.52-j*.147
        t.rod((x,77.02,6.37),(x,85.34,6.567),.011,m.iron,6)
    for j in range(3):
        x=-170.757-j*.034
        s.rod((x,85.387,4.699),(x,85.387,6.521),.011,m.cream,7)
    st.add(GROUP,'分片吊顶与格栅风口',g)
    st.add(GROUP,'黑色吊杆与可调筒灯',t)
    st.add(GROUP,'窄窗侧竖管',s)
    lum(st,"弧窗漫射",(-175.738,81.857,5.962),97,1.25,3.731,(.784,.897,1.))
    for i,x in enumerate((-164.377,-168.772,-172.714)):
        lum(st,'阶梯厅%d'%i,(x,81.563,6.201),[86,126,57][i],3.659,5.629)


def install(st,m):
    stage(st,m)
    canopy(st,m)
