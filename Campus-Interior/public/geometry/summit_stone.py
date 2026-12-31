# SPDX-License-Identifier: GPL-3.0-or-later
"""The lower approach from the fourth floor to the barred threshold."""
from math import pi, sin, cos, sqrt, hypot
from mathutils import Vector
from random import Random
from kit import Shape
from survey_parts import beam, ball, place, transform, cuboid, section, require
from summit_parts import (F4, BASE, MID1, MID2, NX, NY, RISE, STONE, UPRIGHT,
                          TOP, fastener, globe, pipe, smooth)
import summit_lounge as lounge
from summit_joinery import moulding

# Each run starts on a lower landing. The last riser meets the upper landing.
# (x,y,dx,dy,full width,going,starting elevation)
RUNS=((2.311,.788,0,-1,1.488,.356,F4),
      (1.56,-1.993,-1,0,1.864,3.12/11,MID1),
      (-2.311,-1.348,0,1,1.488,.317,MID2))
END_Y=RUNS[-1][1]+(STONE[-1]-1)*RUNS[-1][5]

def _plant_z(x,y):
    # Place each baluster on a tread or landing, including both returns.
    if y>=END_Y and (x<0 or y>.94):
        return BASE
    if -1.56<x<1.582 and y<-1.06:
        return MID1+min(12,1+int((1.582-x)/RUNS[1][5]))*RISE
    if x<-1.56 and y>=-1.37:
        return MID2+min(7,1+int((y+1.37)/RUNS[2][5]))*RISE
    if y<-1.348:
        return MID1 if x>0 else MID2
    if x>0:
        return F4+max(0,1+int((.788-y)/RUNS[0][5]))*RISE if y<=.788 else F4
    return MID2+max(0,1+int((y+1.348)/RUNS[2][5]))*RISE

def _infill(g,p,pillars,a,b,count,*,triplets=False):
    """Balusters and tie bars. A timber mitre need not lie over a steel foot."""
    a,b=Vector(a),Vector(b)
    z=Vector(UPRIGHT)
    run=b-a
    u=run.cross(z).normalized()
    if triplets:
        # Eleven groups of three, counted across the stairwell window.
        pos=[(i+t)/11 for i in range(11) for t in (.169,.454,.803)]
    else:
        pos=[j/count for j in range(count+1)]
    for j,t in enumerate(pos):
        r=a+run*t
        # A mitre falls just over a nosing on both turns. Move the shoe
        # instead of moving the cap back onto the tread.
        if abs(r.x-1.611)<.001 and abs(r.y+.995)<.001:
            r.y=-1.012
        elif abs(r.x+1.611)<.001 and abs(r.y+1.365)<.001:
            r.y=-1.327
            r.z+=.038*(BASE-15.483)/2.145
        elif 0<t<1 and not triplets:
            if run.x<-1.:
                along,depth=1.582-r.x,RUNS[1][5]
            elif run.y>1.:
                along,depth=r.y+1.370,RUNS[2][5]
            elif run.y<-1.:
                along,depth=.810-r.y,RUNS[0][5]
            else:
                along=depth=None
            if depth:
                edge=along%depth
                pad=.029 if j%9 else .034
                r+=run*((max(pad,min(edge,depth-pad))-edge)/hypot(run.x,run.y))
        key=(round(r.x,4),round(r.y,4))
        if key in pillars:
            continue
        pillars.add(key)
        w=.018 if triplets else (.044 if j in (0,count) else (.029 if j%9==0 else .018))
        foot=_plant_z(r.x,r.y)
        top=r.z+.849
        require(.52<top-foot<1.25,f'Baluster at {r}')
        g.box(r.x,r.y,(top+foot)*.5,w,w,top-foot+.009,p['post'])
        g.box(r.x,r.y,foot+.012,w+.022,w+.022,.027,p['edge'])
    for lift in (.093,.602):
        beam(g,a+z*lift,b+z*lift,.014,.018,p['edge'],across=u)


def _rails(g,p,ink,pillars):
    # First flight meets a short steeper rise and turns into the middle
    # flight. The wider upper step has a short return under the last run.
    inside=((1.611,.862,F4+.131),(1.611,-.775,13.425),
            (1.611,-.995,13.780),(1.517,-1.111,13.850),
            (-1.401,-1.111,15.483),(-1.401,-1.365,15.483),
            (-1.611,-1.365,15.483),(-1.611,.780,BASE),
            (-1.611,1.043,BASE),(2.94,1.043,BASE))
    window=((1.977,-2.876,MID1+.151),(1.671,-2.876,MID1+.151),
            (-1.645,-2.876,MID2+.051),(-2.122,-2.876,MID2+.051))
    moulding(g,p,ink,inside,range(3,9))
    moulding(g,p,ink,window,(1,2))
    for a,b,n in zip(inside,inside[1:],(16,2,1,34,3,2,19,3,47)):
        _infill(g,p,pillars,a,b,n)
    for a,b,n in zip(window,window[1:],(3,33,5)):
        _infill(g,p,pillars,a,b,n,triplets=n==33)

def stairs(st,p,ink):
    pillars=set()
    concrete,steps,trim,rails=[Shape() for _ in range(4)]
    for k,(x0,y0,dx,dy,width,go,z0) in enumerate(RUNS):
        n=STONE[k]
        x,y=dx*(n-1)*go,dy*(n-1)*go
        def v(a,b,h):
            return (x0+dx*a-dy*b,y0+dy*a+dx*b,z0+h)
        start=.034 if k==1 else -.011
        end=(n-1)*go
        axis=(-dy,dx,0)
        # Inclined central slab, with individual risers, nosings and dark granite shoulders.
        beam(concrete,v(start,0,-.117 if k==1 else -.141),v(end,0,(n-1)*RISE-.141),
             width+.008,.219,p['lime'],across=axis)
        for i in range(n):
            h=i*RISE
            a=i*go
            length=go if i<n-1 else .073
            beam(steps,v(a,0,h+.022),v(a+length,0,h+.022),width,.202,p['base'],across=axis)
            beam(steps,v(a-.014,0,h+.058),v(a+.017,0,h+.058),width-.327,.128,p['step'],across=axis)
            if i==n-1:
                length=.012
            beam(steps,v(a-.023,0,h+RISE-.016),v(a+length,0,h+RISE-.016),
                 width-.327,.032,p['granite'],across=axis)
            for s in (-1,1):
                b=s*(width-.162)/2
                beam(trim,v(a-.022,b,h+RISE-.017),v(a+length,b,h+RISE-.017),
                     .162,.034,p['inlay'],across=axis)
                beam(trim,v(a-.017,b,h+.054),v(a+.009,b,h+.054),
                     .162,.131,p['plinth'],across=axis)
            for inset in (-.017,-.008,.001):
                beam(trim,v(a+inset,-width*.5+.054,h+RISE+.0003),
                     v(a+inset,width*.5-.054,h+RISE+.0003),.004,.0023,p['plinth'])
    _rails(rails,p,ink,pillars)
    for side in (-1,1):
        beam(concrete,(1.558,-1.993+side*.935,MID1+.046),
             (-1.558,-1.993+side*.935,MID2-RISE+.046),.011,.227,p['base'],across=(0,1,0))
    for label,g in (('斜板',concrete),('三段石阶',steps),('磨边与防滑线',trim),('木扶手与钢杆',rails)):
        st.add('四层至五层',label,g)

def floors(st,p,ink):
    decks,tiles,beams=Shape(),Shape(),Shape()
    rng=Random(2671)
    def pave(x0,y0,x1,y1,z,kind):
        cuboid(decks,x0,y0,z-.144,x1,y1,z-.003,p['bed'])
        pitch=.722 if kind=='base' else .674 if kind=='top' else .604
        for i in range(-6,6):
            for j in range(-6,6):
                x,y=max(x0,pitch*i-.085),max(y0,pitch*j-.015)
                X,Y=min(x1,pitch*(i+1)-.085),min(y1,pitch*(j+1)-.015)
                if X-x<.004 or Y-y<.004:
                    continue
                m=rng.choice(('ivory','wax','wax2')) if kind!='landing' else 'granite'
                cuboid(tiles,x+.0012,y+.0012,z-.016,X-.0012,Y-.0012,z,p[m])
                if kind=='top' and min(X-x,Y-y)>.08:
                    ink.patch((x+.002,y+.002,z+.0009),(1,0,0),(0,1,0),X-x-.004,Y-y-.004,'floor',i*12+j)
    pave(-NX,-3.204,NX,2.876,F4,'base')
    pave(1.560,-3.161,NX,-1.348,MID1,'landing')
    pave(-NX,-3.161,-1.56,-1.348,MID2,'landing')
    pave(-NX,END_Y,-1.551,1.009,BASE,'top')
    pave(-NX,1.009,NX,NY,BASE,'top')
    for s,h in ((1,MID1),(-1,MID2)):
        x0,x1=sorted((s*1.56,s*NX))
        for y in (-1.349,-3.088):
            beams.box((x0+x1)*.5,y,h-.014,x1-x0,.068,.029,p['inlay'])
        cuboid(beams,x0,-3.19,h-.214,x1,-1.347,h-.128,p['lime'])
    for x,y,X,Y in ((-NX,-3.2,NX,-3.118),(-NX,-3.118,-NX+.14,.788),(NX-.14,-3.118,NX,.36),
                    (-NX,2.699,NX,2.876)):
        cuboid(beams,x,y,F4-.008,X,Y,F4+.001,p['inlay'])
    cuboid(beams,-NX,1.004,BASE-.266,NX,1.152,BASE-.119,p['plaster'])
    cuboid(beams,-NX,.901,BASE-.052,NX,1.072,BASE-.015,p['inlay'])
    for label,g in (('三层实铺板',decks),('米黄通缝石面',tiles),('楼缘封边',beams)):
        st.add('四层至五层',label,g)

def _sidewall(g,detail,p,ink,sign):
    # The first and third runs face in opposite directions. Keep the
    # black border on a continuous line as it climbs toward the last landing.
    east=sign>0
    wall=NX*sign
    base=MID1 if east else MID2
    h=TOP-.174
    u=Vector((0,-sign,0))
    n=Vector((-sign,0,0))
    x=wall+sign*.082
    # The transverse corridor is open at both reveals below the fifth floor.
    cuboid(g,x-.074,-3.225,F4-.156,x+.074,.788,h,p['plaster'])
    cuboid(g,x-.074,.788,BASE-.372,x+.074,NY,h,p['plaster'])
    # Return at the lounge corner ends at the fourth-floor passage.
    low_x=wall-(.022 if not east else 0.)*sign
    if not east:
        cuboid(g,wall-.01,-1.313,F4,low_x,.902,MID2-.19,p['plaster'])
        cuboid(g,wall-.019,-1.318,F4,wall+.115,-.744,MID2-.121,p['plaster'])
        cuboid(g,wall-.091,.787,F4,wall+.004,.902,BASE-.321,p['plaster'])
        cuboid(g,wall-.021,-3.115,F4,wall+.022,-1.313,MID2-.19,p['plaster'])
    def line(y):
        a=max(0,min(1,(y+1.348)/(2.136 if east else END_Y+1.348)))
        return base+1.368+(F4-base if east else BASE-base)*a
    def topx(y):
        return wall-sign*(.118 if -1.323<y<-.744 else 0.)
    # Shallow masonry offsets below the last rising panel.
    start=F4 if east else MID2-.23
    g.box(wall-sign*.053,-1.033,(start+h)*.5,.131,.584,h-start,p['lime'])
    for a,b in ((-3.12,-1.348),(-1.348,-1.323),(-1.323,-.744),(-.744,.416),(.416,END_Y),(END_Y,.788),(.788,NY)):
        x=topx((a+b)/2)
        if b<=a+.001:
            continue
        y0,y1=(a,b) if east else (b,a)
        run=b-a
        lo,hi=line(y0),line(y1)
        # Face each strip with square porcelain tiles. Cut the last course at the border.
        if east and a>=.788:
            continue
        start=F4 if east else (BASE-.37 if a>=END_Y else MID2-.026)
        count=max(1,round(run/.204))
        for j in range(count):
            l=y0+(y1-y0)*j/count+sign*.00079
            r=y0+(y1-y0)*(j+1)/count-sign*.00079
            for row in range(22):
                z=start+row*.299+.0008
                if z>=max(line(l),line(r))-.01:
                    break
                L,R=min(z+.297,line(l)-.007),min(z+.297,line(r)-.007)
                if min(L,R)<z+.0005:
                    # Clip a triangular corner if the slope passes through a tile.
                    if max(L,R)<z+.0005:
                        break
                    t=(z+.0071-line(l))/(line(r)-line(l))
                    mid=l+t*(r-l)
                    corners=[(mid,z),(r,z),(r,R)] if L<R else [(l,z),(mid,z),(l,L)]
                else:
                    corners=[(l,z),(r,z),(r,R),(l,L)]
                # Copy from outside towards the room, with outward-facing normals.
                detail.shell([(x+sign*.009,y,zp)for y,zp in reversed(corners)],
                             [(x-sign*.006,y,zp)for y,zp in reversed(corners)],p['porcelain'])
        beam(detail,(x-sign*.009,y0,lo),(x-sign*.009,y1,hi),.017,.029,p['plinth'],across=(1,0,0))
        if not east and run>.025:
            low=max(start,min(lo,hi)-1.46)
            ink.patch((x+.0075,y1,low),u,UPRIGHT,run,min(lo,hi)-low-.025,'tile',int(a*100))
            if a<END_Y and b>-.744:
                h0,h1=lo+.018,hi+.018
                shape=[(y0,h0),(y1,h1),(y1,h1+.735),(y0,h0+.735)]
                detail.shell([(x+.008,y,z)for y,z in reversed(shape)],[(x+.023,y,z)for y,z in reversed(shape)],p['opal'])
                ink.patch((x+.024,y1,h1+.007),u,UPRIGHT,run,.718,'panel',int(42+a*50),rise=h0-h1)
            elif a>=END_Y:
                from summit_room import _panel
                mid=(y1-y0)/2
                for r in range(2):
                    _panel(detail,p,ink,(x+.034,y1-r*mid+.007,lo+.021),u,
                           abs(mid)-.014,.75,'opal',528+r)
                ink.patch((x+.002,y1,lo+.82),u,UPRIGHT,run,.47,'window',28)
            elif b<=-1.32:
                ink.patch((x+.001,y1,lo+.037),u,UPRIGHT,run,.954,'tile',57)
    # Stone skirting following the stair flights, with a small offset at the wall jog.
    for a,b in ((-3.137,-1.348),(-1.347,-.742),(-.742,.416),(.416,END_Y),(END_Y,.788),(.788,NY)):
        if east and a>=.788:
            continue
        x=topx((a+b)*.5)-sign*.015
        beam(detail,(x,a,line(a)-1.284),(x,b,line(b)-1.284),.023,.192,p['plinth'],across=(1,0,0))
    if not east:
        for a,b,di in ((-3.096,-1.318,.022),(-1.318,-.744,.115),(-.744,.902,.022)):
            x=wall+di
            width=(b-a)/max(1,round((b-a)/.207))
            for j in range(round((b-a)/width)):
                for i in range(4):
                    detail.box(x+.006,a+(j+.5)*width,F4+.284+.306*i,.011,width-.0015,.3045,p['porcelain'])
            detail.box(x+.008,(a+b)/2,F4+1.36,.019,b-a,.022,p['plinth'])
            detail.box(x+.006,(a+b)/2,F4+.066,.026,b-a,.132,p['plinth'])
        # Return the wainscot over the stepped pier and into the window reveal.
        for y in (-1.318,-.744):
            detail.box(wall+.072,y,F4+.723,.099,.015,1.25,p['porcelain'])
            detail.box(wall+.072,y,F4+1.36,.102,.019,.022,p['plinth'])
            detail.box(wall+.072,y,F4+.066,.105,.024,.132,p['plinth'])
        for j in range(5):
            for k in range(4):
                detail.box(-3.025+(j+.5)*.203,-3.092,F4+.284+.306*k,.201,.012,.304,p['porcelain'])
        detail.box(-2.510,-3.09,F4+1.36,1.028,.021,.022,p['plinth'])
        detail.box(-2.510,-3.09,F4+.066,1.028,.028,.132,p['plinth'])
        # Smoked fixture in the far corner.
        globe(detail,(-3.064,-2.212,MID2+2.229),(1,0,0),p,.199,stem=.233)

def glazing(st,p,ink):
    wall,metal,pane=Shape(),Shape(),Shape()
    lower=F4+.11
    # Different openings on the two sides of the same tower.
    for x in (-2.531,2.531):
        wall.box(x,-3.244,(F4+TOP-.126)*.5,1.071,.295,TOP-F4-.126,p['plaster'])
    cuboid(wall,-2.014,-3.37,18.161,2.014,-3.112,TOP-.173,p['plaster'])
    cuboid(wall,-2.025,-3.328,F4,2.025,-3.14,lower,p['inlay'])
    # Deep reveals separate the three mullions from the face of the tower.
    for x0,x1 in ((-2.027,-1.945),(1.95,2.027)):
        cuboid(wall,x0,-3.261,F4,x1,-2.997 if x0>0 else -3.085,18.131,p['plaster'])
    for x0,x1 in ((-1.946,-1.722),(1.722,1.951)):
        cuboid(wall,x0,-3.349,MID2 if x0<0 else MID1,x1,-3.228,18.129,p['putty'])
    # Narrow side lights continue beneath the stair, down to the seat level.
    for x in (-1.846,1.846):
        to=MID2 if x<0 else MID1
        pane.box(x,-3.302,(lower+to)/2,.248,.012,to-lower,p['glass'])
        metal.box(x+(.128 if x>0 else -.128),-3.237,(lower+to)/2,.057,.148,to-lower,p['alum'])
    bars=(-1.69,-.66,.57,1.69)
    for j,x in enumerate(bars):
        metal.box(x,-3.258,15.364,.068,.154,5.48,p['alum'])
        metal.box(x,-3.179,15.364,.039,.008,5.48,p['topcoat'])
        if j==3:
            continue
        lo,hi=x+.033,bars[j+1]-.033
        mid,w=(hi+lo)*.5,hi-lo
        grid=(lower,13.96,16.04,16.56,18.027)
        for k,(z,Z) in enumerate(zip(grid,grid[1:])):
            pane.box(mid,-3.302,(z+Z)/2,w,.0115,Z-z,p['glass'])
            for sign in (-1,1):
                metal.box(mid+(w*.5-.007)*sign,-3.286,(z+Z)/2,.015,.028,Z-z,p['seal'])
            if k==2:
                metal.box(mid,-3.244,z+.073,w,.084,.061,p['topcoat'])
                metal.box(mid,-3.263,Z-.074,w,.076,.041,p['alum'])
                metal.box(mid,-3.242,z+.121,w,.056,.009,p['seal'])
                metal.box(mid,-3.158,z+.11,.105,.06,.053,p['cap'])
            if j==1 and k==3:
                metal.box(mid,-3.225,17.30,w,.069,.049,p['alum'])
            if j==1 and k==3:
                ink.patch((.186,-3.293,16.647),(-1,0,0),UPRIGHT,.485,.211,'accent',9)
                ink.patch((-.097,-3.293,16.942),(-1,0,0),UPRIGHT,.202,.104,'accent',10)
            if k>=1 and (k<3 or j==0):
                ink.patch((hi,-3.294,z+.06),(-1,0,0),UPRIGHT,w,Z-z-.144,'window',34*j+k)
    cuboid(wall,-2.018,-3.372,18.067,2.018,-3.112,18.18,p['plaster'])
    # Handwriting continues onto the pocket by the left jamb above the last turn.
    line=MID2+1.37
    for sign in (-1,1):
        x=sign*2.53
        z=MID1+1.37 if sign>0 else line
        metal.box(x,-3.087,z,1.047,.019,.022,p['plinth'])
    for row in range(5):
        for j in range(5):
            wall.box(-2.95+.204*j,-3.091,MID2+.187+.26*row,.202,.015,.258,p['porcelain'])
    for z,h in ((MID2+.09,1.251),(line+.03,1.313)):
        ink.patch((-1.978,-3.079,z),(-1,0,0),UPRIGHT,1.067,h,'tile',round(z*100))
    ink.patch((-1.727,-3.226,MID2+.046),(-1,0,0),UPRIGHT,.211,2.428,'tile',377)
    for z in (lower,13.96,16.04,16.56,18.027):
        metal.box(.002,-3.254,z,3.99,.172,.098,p['alum'])
        metal.box(.002,-3.167,z-.022,3.99,.012,.049,p['edge'])
    for x in (-1.152,.0,1.152):
        metal.box(x,-3.017,F4+.579,.027,.034,1.121,p['post'])
    for h in (.34,.58,.83,1.11):
        for s in (-1,1):
            metal.box(s*2.036,-3.017,F4+h,.03,.105 if h>1 else .055,.124 if h>1 else .055,p['plinth'])
            metal.rod((s*2.043,-3.017,F4+h),(s*2.006,-3.017,F4+h),.032 if h>1 else .017,p['edge'],14)
        metal.box(0,-3.017,F4+h,4.081,.061 if h>1 else .019,.052 if h>1 else .018,p['post'])
    for x,X in ((-NX,-2.7715),(-1.8265,NX)):
        cuboid(wall,x,NY,BASE-.128,X,3.375,TOP-.174,p['plaster'])
    # The narrow tiled cheek next to the collapsible grille. A black
    # waist strip also turns into the jamb. Keep the measured opening clear.
    cuboid(wall,-3.055,2.964,BASE,-2.935,NY,BASE+2.71,p['plaster'])
    for x0,x1,y in ((-3.055,-2.932,2.95),(-2.935,-2.7716,3.067)):
        for j in range(6):
            wall.box((x0+x1)*.5,y+.007,BASE+.153+.2024*j,x1-x0-.001,.014,.201,p['porcelain'])
        wall.box((x0+x1)*.5,y+.001,BASE+1.365,x1-x0,.021,.026,p['plinth'])
        wall.box((x0+x1)*.5,y+.001,BASE+.372,x1-x0,.028,.211,p['plinth'])
        for z,h in ((.495,.848),(1.409,1.081)):
            ink.patch((x0,y-.003,BASE+z),(1,0,0),UPRIGHT,x1-x0,h,'tile',int(h*200))
    wall.box(-2.93,3.021,BASE+1.365,.018,.123,.026,p['plinth'])
    ink.patch((-2.93,3.061,BASE+.485),(0,-1,0),UPRIGHT,.11,1.79,'tile',845)
    cuboid(wall,-2.7715,NY,BASE-.108,-1.8265,3.375,BASE+.288,p['plaster'])
    cuboid(wall,-2.7715,NY,BASE+2.824,-1.8265,3.375,TOP-.174,p['plaster'])
    for name,g in (('两面洞口',wall),('三分格与窗前横栏',metal),('三列亮窗',pane)):
        st.add('梯厅外窗',name,g)

def back(st,p,ink):
    from summit_room import _panel
    detail,g=Shape(),Shape()
    # The writing strip follows the lobby all the way around to the downpipe.
    for i,(a,d,w,n) in enumerate((((-1.8265,NY,BASE),(1,0,0),4.8815,4),
                                  ((NX,NY,BASE),(0,-1,0),2.181,2))):
        u=Vector(d)
        z=Vector(UPRIGHT)
        v=u.cross(z)
        a=Vector(a)
        h=1.37
        for j in range(n):
            _panel(g,p,ink,a+z*(h+.014)+v*.029+u*(w*j/n+.004),
                   u,w/n-.008,.753,'opal',590+i*17+j,faint=True)
        beam(g,a+z*h+v*.01,a+z*h+v*.01+u*w,.021,.028,p['plinth'],across=v)
        beam(g,a+z*.064+v*.01,a+z*.064+v*.01+u*w,.033,.128,p['plinth'],across=v)
        ink.patch(a+z*.155+v*.013,u,z,w,1.181,'tile',260+i)
        if not i:
            ink.patch(a+z*2.236+v*.012,u,z,w,.193,'window',275+i)
        if i==0:
            cols=24
            for j in range(cols):
                for k in range(5):
                    start=a+z*(.123+.246*k)+u*(w/cols*(j+.5))
                    beam(detail,start-v*.002,start+v*.009,w/cols-.0015,.244,p['porcelain'],across=u)
    # Freehand figures on the path by the pipe. No writing is transcribed.
    for x,y,z,w,h,k in ((-1.263,3.048,1.521,1.032,.453,6),(-1.419,3.065,.922,.305,.173,7),
                        (-.547,3.066,.561,.158,.159,0),(-.07,3.048,1.688,.261,.191,3)):
        ink.patch((x,y,BASE+z),(1,0,0),UPRIGHT,w,h,'accent',k)
    # Charcoal skirting rises on the far cheek beside the second tread.
    g.box(-1.652,3.058,BASE+.245,.348,.046,.478,p['plinth'])
    g.box(-1.662,3.051,BASE+.488,.384,.058,.029,p['inlay'])
    # The transverse beam meets the deep return next to the white riser.
    # The underside lines were fitted jointly from three views. Leave
    # open space behind the web and between the two stair cheeks.
    from summit_parts import W,E,N,S
    near,far,low=2.346,2.659,TOP-1.
    cuboid(g,near,-3.109,low,far,NY,TOP-.169,p['plaster'])
    for left,right in ((-NX,near),(far,NX)):
        cuboid(g,left,-2.524,low,right,-2.212,TOP-.169,p['plaster'])
    # Short wall return and inset under the landing.
    cuboid(g,3.004,-3.109,TOP-1.10,NX+.011,NY,TOP-.168,p['plaster'])
    cuboid(g,-2.846,-3.109,TOP-.367,-2.676,NY,TOP-.165,p['plaster'])
    # Level ceiling adjacent to the opening. The short painted header
    # continues over the lock. It does not cross the open stair.
    cuboid(g,-2.676,-2.212,TOP-.358,near,1.095,TOP-.164,p['plaster'])
    cuboid(g,-2.676,1.095,TOP-.588,-.786,NY,TOP-.164,p['plaster'])
    cuboid(g,-.786,1.095,TOP-.333,W,NY,TOP-.164,p['plaster'])
    cuboid(g,-NX,1.052,TOP-.184,-2.644,NY,TOP-.129,p['lime'])
    for x,X,y,Y in ((-NX,-2.64,-3.143,NY),(2.64,NX,-3.143,NY),
                    (-2.64,2.64,-3.143,-2.722),(-2.64,2.64,2.722,NY)):
        cuboid(g,x,y,TOP-.178,X,Y,TOP-.038,p['lime'])
    cuboid(g,W,N-.007,TOP-.895,E,N+.105,TOP-.173,p['plaster'])
    ink.patch((W,N-.008,TOP-.895),(1,0,0),UPRIGHT,E-W,.681,'tile',801)
    # The back face is painted all the way to the underside.
    cuboid(g,W,N-.027,TOP-.91,E,N-.005,TOP-.879,p['plaster'])
    # The two panels stop just short of the gate and its tubular rail.
    x0,x1,seam=W+.033,E-.025,.535
    front,bottom=1.308,TOP-.604
    cuboid(g,x0,S+.021,TOP-.185,x1,front-.024,TOP-.011,p['plaster'])
    cuboid(g,x0,S+.02,TOP-.012,x1,front+.002,TOP+.0063,p['iron'])
    for l,(left,right) in enumerate(((seam+.004,x1),(x0,seam-.004))):
        _panel(g,p,ink,(right,front,bottom),(-1,0,0),right-left,.589,'opal',809+l)
    # The narrow dark strip is on the stair side, below the glass.
    # It does not wrap underneath the light return seen from the landing.
    outer,base=1.078,TOP-.736
    cuboid(g,x0,outer,base,near,front-.003,bottom-.003,p['plaster'])
    cuboid(g,x0,outer,bottom-.003,near,front-.024,TOP-.168,p['plaster'])
    cuboid(g,x1,front-.024,bottom-.003,near,front-.003,TOP-.165,p['plaster'])
    cuboid(g,x0,front-.004,base+.001,x1,front+.005,base+.040,p['plinth'])
    ink.patch((-.189,front+.0057,base+.006),(-1,0,0),UPRIGHT,.348,.028,'rail',817)
    st.add('五层过道','后墙白砖',detail)
    st.add('五层过道','后角板带与顶梁',g)

def lounge_props(st,p):
    m=lounge._palette()
    lounge.lounge(st,p,F4,-NX+.022,-.084,-3.096,.902,split=-1.313)
    # Permanent planting by the first turn. Keep temporary objects off the landing.
    for j,(x,y) in enumerate(((2.766,-1.683),(2.779,-2.78))):
        g=lounge._plant(m,932+7*j,True)
        f=1.112 if j else 1.031
        g.verts=[(max(-.276,min(.268,u)),max(-.304,min(.297,v)),z*f)for u,v,z in g.verts]
        st.add('四层至五层','转角白盆 '+str(j+1),transform(g,place(x,y,MID1)))
    for j,(x,y,h,a) in enumerate(((3.051,.405,F4+1.95,pi),(3.051,-.318,F4+2.36,pi),
                                   (3.049,-2.19,F4+2.55,pi),(2.70,-3.084,F4+2.48,pi/2))):
        g=lounge._plaque(m,.544,.680,j%2)
        st.add('四层至五层','转角墙牌 '+str(j+1),transform(g,place(x,y,h,a)))
    detail=Shape()
    # Small notice on the sloping tile wall. Colour and layout only.
    z=F4+1.895
    detail.box(3.042,-.524,z,.008,.30,.23,p['blush'])
    for i,w in enumerate((.129,.228,.188)):
        detail.box(3.037,-.524,z+.064-i*.049,.002,w,.012,p['mark'])
    st.add('四层至五层','粉色提示牌',detail)
    detail=Shape()
    z=F4+3.47
    for x,X,r,c in ((3.066,2.984,.19,'lower'),(2.984,2.975,.167,'edge'),(2.974,2.964,.151,'base')):
        detail.rod((x,-2.194,z),(X,-2.194,z),r,p[c],36)
    ball(detail,2.962,-2.194,z,.061,.149,.148,p['frost'],28,14)
    detail.rod((2.9,-2.194,z),(2.891,-2.194,z),.016,p['edge'],14)
    st.add('四层至五层','平台圆壁灯',detail)

def make(st,p,ink):
    floors(st,p,ink)
    stairs(st,p,ink)
    glazing(st,p,ink)
    back(st,p,ink)
    walls,tiles=Shape(),Shape()
    for sign in (-1,1):
        _sidewall(walls,tiles,p,ink,sign)
    st.add('四层至五层','两翼墙体与球灯',walls)
    st.add('四层至五层','方砖和斜向窗带',tiles)
    lounge_props(st,p)
