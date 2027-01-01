# SPDX-License-Identifier: GPL-3.0-or-later
"""North stair on the independent administrative walk.

The local X axis goes from the third-floor passage to the half landing.
The 22s and 22t sequences constrain opposite runs. Nosing centres,
jamb alignment and walls are checked from the saved meshes.
"""
from math import cos, sin, pi, tau, radians
from mathutils import Vector
from kit import Shape
from survey_parts import cuboid, beam, place, transform, require, ball, section
import garden_furnishings as craft
import admin_hub as h

H=3.90
R=H/24
G=.290
START=3.699
TURN=START+11*G
BACK=8.655
MID=-.095
NORTH=1.585
SOUTH=-1.769
DOOR=1.91
BREAK=6.55
BORDER=.157
STEPS='北梯两跑和铜条'
RETURN='红砖柱间折返平台'
RAILS='上行分格栏杆与回头'
GLASS='十二格窗与短边亮窗'
PORTALS=('三层灰门和上亮','四层灰门和上亮')
STAIR='北端折返楼梯'
BAY='北梯转角窗'


def tread(g,p,x,y0,y1,z,sign,simple=False):
    a,b=sorted((x,x+G*sign))
    c=(y0+y1)/2
    l,r=y0+BORDER,y1-BORDER
    for i,j,m in ((y0,l,'侧麻'),(l,r,'黄阶'),(r,y1,'侧麻')):
        cuboid(g,a,i,z-R-.003,b,j,z-.024,p[m])
        cuboid(g,a-.014*(sign>0),i,z-.024,b+.014*(sign<0),j,z,p[m])
    g.box(x-.015*sign,c,z-.009,.003,r-l,.022,p['托灰'])
    f=x+.025*sign
    g.box(f,c,z+.0006,.073,r-l,.002,p['托灰'])
    if simple:
        return
    for j in (-2,-1,0,1,2):
        g.box(f+j*.014,c,z+.0021,.0048,r-l,.001,p['旧铜'])
    for shift in (-.443,0.,.443):
        u=c+shift
        g.box(f,u,z+.003,.071,.124,.0019,p['深麻'])
        for dy in (-.018,.018):
            ring=[(f+v,u+w+dy,z+.0044) for v,w in ((-.024,0.),(0.,-.035),(.024,0.),(0.,.035))]
            for a,b in zip(ring,ring[1:]+ring[:1]):
                beam(g,a,b,.0033,.0018,p['旧铜'])
        for dy in (-.056,.056):
            h.disk(g,f,u+dy,z+.0046,.003,.0015,p['拉丝'],8)


def fill(g,p,points,y0,y1,key):
    """X,Z outline wound counterclockwise and extruded along -Y."""
    g.shell([(x,y1,z) for x,z in points],[(x,y0,z) for x,z in points],p[key])


def waist(g,p,y0,y1,z,sign):
    x0=START-(G if sign<0 else 0.)
    x1=TURN+(G if sign>0 else 0.)
    base=z-.39+(R if sign<0 else 0.)
    stop=base+12*R*sign
    fill(g,p,[(x0,base),(x1,stop),(x1,stop+.191),(x0,base+.191)],y0,y1,'白灰')
    # Conceal the sawtooth gaps between the string and the tread undersides.
    for i in range(12):
        a=x0+i*G
        t=base+i*R*sign
        mid=t+.161
        lower=a+.012
        upper=a+G-.012
        limit=t+.329-(R if sign<0 else 0.)
        fill(g,p,[(lower,mid),(upper,mid+R*sign),(upper,limit),
                   (lower,limit)],y0+.004,y1-.004,'白灰')


def runs(st,p,n):
    g=Shape()
    down=Shape()
    for i in range(12):
        x=START+i*G
        tread(g,p,x,MID+.015,NORTH,(i+1)*R,1)
        tread(g,p,x,SOUTH,MID-.015,H-i*R,-1)
        tread(down,p,x,SOUTH,MID-.015,-i*R,-1,True)
    waist(g,p,MID+.015,NORTH,R,1)
    waist(g,p,SOUTH,MID-.015,H,-1)
    waist(down,p,SOUTH,MID-.015,0.,-1)
    n.add(st,STAIR,STEPS,g)
    g=Shape()
    poly=[(TURN,SOUTH),(BACK,SOUTH),(BACK,NORTH),(TURN+G,NORTH),
          (TURN+G,MID-.015),(TURN,MID-.015)]
    h.terrazzo(g,p,poly,H*.5,.804,TURN+.63,NORTH-1.032)
    for a,b in (((TURN,SOUTH),(BACK,SOUTH)),((BACK,SOUTH),(BACK,NORTH)),
                ((BACK,NORTH),(TURN+G,NORTH))):
        h.edge(g,p,a,b,H*.5,.158)
    # A continuous beam and stone fascia under the turn are visible from below.
    cuboid(g,TURN,SOUTH,H*.5-.373,TURN+.194,MID-.012,H*.5-.148,p['顶面'])
    cuboid(g,TURN+G,MID-.012,H*.5-.373,TURN+G+.194,NORTH,H*.5-.148,p['顶面'])
    n.add(st,STAIR,RETURN,g)
    for z in (0.,H):
        f=Shape()
        poly=[(DOOR,SOUTH),(START-G,SOUTH),(START-G,MID-.015),(START,MID-.015),
              (START,NORTH),(DOOR,NORTH)]
        h.terrazzo(f,p,poly,z,.818,START-.639,NORTH-1.032)
        for a,b in (((DOOR,SOUTH),(START-G,SOUTH)),((START,NORTH),(DOOR,NORTH)),
                    ((DOOR,NORTH),(DOOR,SOUTH))):
            h.edge(f,p,a,b,z,.157,'深麻')
        cuboid(f,START-.155,MID-.015,z-.365,START,NORTH,z-.148,p['灰沿'])
        n.add(st,STAIR,'三层梯口平台' if z==0. else '四层梯口平台',f)
    # V22s includes a clear view down to an earlier landing. Its window
    # repeats the visible mullion layout. No lower storey is connected here.
    h.terrazzo(down,p,[(TURN,SOUTH),(BACK,SOUTH),(BACK,NORTH),(TURN,NORTH)],
                 -H*.5,.804,TURN+.63,NORTH-1.032)
    for a,b in (((TURN,SOUTH),(BACK,SOUTH)),((BACK,SOUTH),(BACK,NORTH)),((BACK,NORTH),(TURN,NORTH))):
        h.edge(down,p,a,b,-H*.5,.158)
    n.add(st,STAIR,'下探半跑和窗下平台',down,
          note='从三楼上行时可看见下方一段楼梯、平台和窗。向下只保留这段借景。')


def cap(g,p,knots):
    # One continuous section follows every bend. The skirt widens at the
    # base of the crown and narrows again at the underside of the rail.
    right=[(.046,-.102),(.047,-.099),(.047,-.062),(.049,-.059),
           (.058,-.055),(.061,-.052),(.061,-.043),(.057,-.038),
           (.052,-.034),(.049,-.03),(.047,-.022),(.046,-.009),
           (.043,-.001),(.038,.006),(.031,.011),(.022,.014),(.011,.017)]
    profile=right+[(0.,.018)]+[(-u,v) for u,v in reversed(right)]
    pts=[Vector(pt) for pt in knots]
    path=[pts[0]]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        left=b+(a-b).normalized()*.078
        tip=b+(c-b).normalized()*.078
        for j in range(13):
            t=j/12
            path.append(left*(1-t)**2+2*t*(1-t)*b+tip*t*t)
    path.append(pts[-1])
    rings=[]
    for j,pt in enumerate(path):
        a=(pt-path[j-1]).normalized() if j else (path[1]-pt).normalized()
        b=(path[j+1]-pt).normalized() if j+1<len(path) else a
        tangent=(a+b).normalized()
        across=h.U.cross(tangent).normalized()
        up=tangent.cross(across)
        rings.append([pt+across*x+up*z for x,z in profile])
    craft._loft(g,rings,p['扶手红木'])


def slope_rail(g,p,base,sign,detail):
    y=MID+.081*sign
    def top(x):
        return base+.973+sign*(x-START)*R/G
    start=START-.157
    stop=TURN+.118
    for j in range(24):
        x=START+G*(j/2+.25-(sign<0))
        if not start+.034<x<stop-.029:
            continue
        z=base+(j//2)*sign*R
        a=top(x)-.078
        g.box(x,y,(z+a)/2,.023,.021,a-z,p['托灰'])
        if detail:
            g.box(x,y,z+.008,.043,.042,.016,p['拉丝'])
            g.box(x,y,a+.004,.031,.029,.009,p['托灰'])
    for x in (start,stop):
        lo=base-(R if sign>0 else 0.) if x==start else base+sign*(11+(sign<0))*R
        a=top(x)-.086
        g.box(x,y,(lo+a)/2,.035,.034,a-lo,p['托灰'])
        g.box(x,y,lo+.007,.061,.057,.014,p['托灰'])
    for dz in (.258,.511,.768):
        beam(g,(start,y,top(start)-dz),(stop,y,top(stop)-dz),.016,.014,p['铝灰'])
    return (start,y,top(start)),(stop,y,top(stop))


def railings(st,p,n):
    g=Shape()
    lower0,lower1=slope_rail(g,p,R,1,True)
    upper0,upper1=slope_rail(g,p,H,-1,True)
    earlier0,earlier1=slope_rail(g,p,0.,-1,False)
    cap(g,p,[earlier1,earlier0,lower0,lower1,upper1,upper0,(upper0[0],NORTH-.008,H+1.028)])
    for (x,y,z),(a,b,t) in ((lower0,earlier0),(lower1,upper1)):
        craft._slab(g,x,MID,min(z,t)-.104,.081,.202,.052,.01,p['枣红'])
    x=upper0[0]
    y0=MID+.056
    y1=NORTH-.023
    for i in range(12):
        y=y0+(y1-y0)*i/11
        g.box(x,y,H+.466,.025,.023,.932,p['托灰'])
        g.box(x,y,H+.009,.049,.047,.018,p['拉丝'])
    for dz in (.326,.625):
        g.box(x,(y1+upper0[1])/2,H+dz,.016,y1-upper0[1],.014,p['托灰'])
    n.add(st,STAIR,RAILS,g)


def clip(poly,k,above):
    sign=1. if above else -1.
    out=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        x=(a[1]-k)*sign
        y=(b[1]-k)*sign
        if x>0.:
            out.append(a)
        if (x<0.<y) or (y<0.<x):
            out.append((a[0]+(b[0]-a[0])*x/(x-y),k))
    return out


def wainscot(g,p,a,b,y,z0,z1):
    sign=1 if y<0 else -1
    base=lambda x:z0+(z1-z0)*(x-a)/(b-a)
    def strip(low,high,depth,key):
        poly=[(a,z0+low),(b,z1+low),(b,z1+high),(a,z0+high)]
        fill(g,p,poly,*sorted((y,y+sign*depth)),key)
    strip(-.088,.146,.016,'墨石')
    strip(.146,h.TILE-.01,.007,'浅缝')
    strip(h.TILE-.011,h.TILE+.01,.014,'墨石')
    count=max(1,round((b-a)/.153))
    y0,y1=sorted((y+sign*.007,y+sign*.012))
    for j in range(count):
        l=a+(b-a)*j/count+.0009
        r=a+(b-a)*(j+1)/count-.0009
        poly=[(l,base(l)+.146),(r,base(r)+.146),
              (r,base(r)+h.TILE-.01),(l,base(l)+h.TILE-.01)]
        for i in range(-8,19):
            z=.146+.304*i
            if z+.304<min(base(l),base(r))+.146 or z>max(base(l),base(r))+h.TILE:
                continue
            part=clip(clip(poly,z+.0009,True),z+.3031,False)
            if len(part)>2:
                fill(g,p,part,y0,y1,'釉白')


def surfaces(st,p,n):
    g=Shape()
    # Concealed wall backings stop at the small return light on the south wall.
    cuboid(g,DOOR,NORTH,-H*.5,BACK,NORTH+.136,H+3.425,p['白灰'])
    cuboid(g,DOOR,SOUTH-.136,-H*.5,7.916,SOUTH,H+3.425,p['白灰'])
    cuboid(g,7.916,SOUTH-.136,-H*.5,8.259,SOUTH,H*.5+.143,p['白灰'])
    cuboid(g,7.916,SOUTH-.136,H*.5+3.164,8.259,SOUTH,H+3.425,p['白灰'])
    cuboid(g,DOOR,SOUTH,H+3.384,BACK,NORTH,H+3.52,p['顶面'])
    # The ceiling drops over the window recess, above the round fitting.
    cuboid(g,7.165,SOUTH,5.796,BACK,NORTH,5.954,p['顶面'])
    cuboid(g,BACK-.202,SOUTH,5.097,BACK,NORTH,5.811,p['顶面'])
    cuboid(g,BACK-.202,SOUTH,5.805,BACK,NORTH,H+3.384,p['白灰'])
    cuboid(g,BACK-.194,SOUTH,1.222,BACK,NORTH,H*.5+.144,p['顶面'])
    for a,b,y,z,t in (
            (DOOR,3.302,NORTH,0.,0.),(3.302,BREAK,NORTH,0.,1.847),
            (BREAK,6.739,NORTH,1.847,H*.5),(6.739,8.261,NORTH,H*.5,H*.5),
            (DOOR,3.58,NORTH,H,H),
            (DOOR,START,SOUTH,0.,0.),(START,TURN+G,SOUTH,0.,-H*.5),
            (TURN+G,8.259,SOUTH,-H*.5,-H*.5),
            (DOOR,START,SOUTH,H,H),(START,TURN+G,SOUTH,H,H*.5),
            (TURN+G,7.916,SOUTH,H*.5,H*.5)):
        wainscot(g,p,a,b,y,z,t)
    # A tiled pilaster at the head of the first run.
    a=BREAK
    h.lined(g,p,(a+.224,1.395),(a,1.395),H*.5-.124,3.979,.19)
    h.lined(g,p,(a,1.395),(a,NORTH),H*.5-.124,3.956,.023)
    q=Shape()
    h.exit_sign(q,p,0.,.016,.558)
    h.append(g,transform(q,place(7.236,NORTH-.006,H*.5,pi)))
    # A red vertical pipe runs behind the upper leaf.
    x,y=2.174,-1.657
    g.rod((x,y,H),(x,y,H+3.386),.061,p['朱红'],20)
    for zz in (.045,.823,1.851,2.772):
        h.disk(g,x,y,H+zz,.071,.044,p['赤棕'],20)
        g.box(x,(SOUTH+y)/2,H+zz,.046,y-SOUTH,.038,p['赤棕'])
        g.box(x,SOUTH+.016,H+zz,.109,.012,.078,p['赤棕'])
    g.box(2.389,SOUTH+.018,H+.384,.957,.031,.026,p['釉白'])
    g.box(3.207,NORTH-.018,1.452,.086,.023,.086,p['牙白'])
    g.box(3.207,NORTH-.032,1.452,.058,.012,.056,p['釉白'])
    n.add(st,STAIR,'斜墙砖与上层红管',g)


def disc(g,p,level):
    q=Shape()
    ball(q,0.,.022,2.944,.152,.024,.091,p['旧铜'],32,10)
    ball(q,0.,.029,2.944,.143,.023,.083,p['浅金'],32,10)
    # Viewed toward -Y, local positive X points to screen left.
    x,z=.044,2.944
    def stroke(x0,z0,x1,z1):
        beam(q,(x+x0,.055,z+z0),(x+x1,.055,z+z1),.005,.017,p['缎墨'],h.Y)
    for dz in (.046,.004):
        stroke(-.082,dz,-.124,dz)
    stroke(-.082,-.047,-.082,.049)
    if level==4:
        stroke(-.015,-.048,-.015,.054)
        stroke(.041,-.009,-.039,-.009)
        stroke(.041,-.009,-.013,.054)
    else:
        for dz in (-.046,0.,.046):
            stroke(.031,dz,-.021,dz)
        stroke(-.023,-.046,-.023,.047)
    h.append(g,transform(q,place(DOOR,0.,0.,-pi/2)))


def leaf(g,p,side):
    q=Shape()
    w=.704
    for a,b in ((.0,.231),(.475,w)):
        cuboid(q,a,-.024,.009,b,.024,2.043,p['门灰'])
    for a,b in ((.009,.993),(1.798,2.043)):
        cuboid(q,.231,-.024,a,.475,.024,b,p['门灰'])
    q.box(.353,0.,1.395,.243,.017,.805,p['翠绿'])
    for t in (.229,.477):
        q.box(t,0.,1.395,.021,.057,.841,p['铝灰'])
    for z in (.991,1.8):
        q.box(.353,0.,z,.234,.057,.02,p['铝灰'])
    for f in (-1,1):
        # The inspection plates intentionally contain no source lettering.
        q.box(.476,.031*f,1.885,.374,.013,.142,p['赤棕'])
        q.box(.476,.039*f,1.902,.319,.003,.058,p['灰卡'])
        for j in range(5):
            q.box(.334+.069*j,.039*f,1.851,.055,.004,.019,p['白卡'])
        for u in (.312,.642):
            q.rod((u,.04*f,1.843),(u,.042*f,1.843),.005,p['拉丝'])
        for z in (.881,1.04):
            q.rod((.628,.023*f,z),(.628,.035*f,z),.03,p['扣灰'],16)
            q.rod((.628,.035*f,z),(.628,.038*f,z),.018,p['铝灰'],16)
        q.rod((.628,.038*f,.881),(.628,.089*f,.881),.014,p['拉丝'],16)
        q.rod((.628,.089*f,.881),(.52,.089*f,.881),.011,p['拉丝'],16)
        q.box(.628,.039*f,1.04,.005,.003,.019,p['缎墨'])
    angle=radians(46.7)*side
    x,y=DOOR+.036,side*.683
    h.append(g,transform(q,place(x,y,0.,angle)))
    for t in (.212,1.055,1.832):
        g.rod((x,y,t-.054),(x,y,t+.054),.016,p['拉丝'],12)
        for v in (t-.028,t+.028):
            h.disk(g,x,y,v,.017,.004,p['扣灰'],12)
    g.box(DOOR-.043,side*.472,2.046,.054,.192,.042,p['门灰'])
    a=(DOOR-.012,side*.413,2.041)
    b=(DOOR+.243,side*.671,2.044)
    c=(x+.212*cos(angle),y+.212*sin(angle),2.048)
    for start,stop in ((a,b),(b,c)):
        beam(g,start,stop,.012,.01,p['托灰'])
    h.disk(g,*b,.012,.025,p['拉丝'],12)


def transom(g,p):
    # A green geometric panel under the oval storey sign. Details are
    # procedural inlays, with no words or reproduction of the source print.
    x=DOOR-.061
    cuboid(g,x-.018,-.683,2.079,x,.683,2.651,p['绿底'])
    for i in range(7):
        y=(i-3)*.185
        for j,z in enumerate((2.182,2.438,2.602)):
            if (i+j)%3:
                g.box(x+.002,y,z,.004,.184,.161 if j<2 else .079,
                      p[('浅纹','绿底','深绿','青纹')[(i+2*j)%4]])
    for j in range(8):
        y=-.642+j*.025
        beam(g,(x+.006,y,2.262),(x+.006,y+.112,2.39),.007,.009,p['浅纹'])
    g.rod((x+.006,.437,2.461),(x+.011,.437,2.461),.058,p['旧铜'],20)
    g.box(x+.005,-.229,2.601,.006,.177,.045,p['旧铜'])
    g.box(x+.014,0.,2.351,.006,1.354,.536,p['清玻'])
    for y in (-.669,.669):
        g.box(x+.013,y,2.366,.046,.019,.593,p['铝灰'])
    for z in (2.068,2.676):
        g.box(x,0.,z,.084,1.492,.057,p['扣灰'])



def portals(st,p,n):
    for level,edge,name in ((3,n.WIDE,PORTALS[0]),(4,n.RIGHT,PORTALS[1])):
        z=H*(level-3)
        g=Shape()
        for a,b in ((SOUTH,-.764),(.764,NORTH)):
            h.lined(g,p,(DOOR,b),(DOOR,a),0.,3.4,DOOR-edge)
        cuboid(g,edge,-.764,2.701,DOOR,.764,3.40,p['白灰'])
        for s in (-1,1):
            g.box(DOOR-.063,.722*s,1.351,.131,.084,2.702,p['扣灰'])
            g.box(DOOR+.014,.708*s,1.027,.041,.054,2.054,p['门灰'])
            leaf(g,p,s)
        transom(g,p)
        disc(g,p,level)
        n.cctv(g,p,DOOR,1.286,2.99)
        # Interior return from the corridor out to both wider jambs.
        cuboid(g,edge,-.765,-.141,DOOR,.765,-.005,p['黄石'])
        cuboid(g,edge,-.76,-.005,DOOR,.76,0.,p['黄石'])
        cuboid(g,DOOR-.119,-.681,0.,DOOR,.681,.005,p['墨石'])
        n.add(st,STAIR,name,g,(0.,0.,z))
        centre=2.479 if level==3 else 2.972
        dz=.151 if level==3 else 0.
        n.light(st,'北梯照明'+str(level),(centre,-.096,z+3.242+dz),1.226,1.941,12. if level==3 else 37.)
        g=Shape()
        h.disk(g,centre,-.096,z+3.332+dz,.245,.104,p['牙白'])
        h.disk(g,centre,-.096,z+3.262+dz,.213,.052,p['冷光'])
        n.add(st,STAIR,'北梯圆灯'+str(level),g)
    # The high landing stops over the third-floor stairwell.
    g=Shape()
    cuboid(g,DOOR,SOUTH,3.542,START-.155,NORTH,H-.148,p['顶面'])
    n.add(st,STAIR,'平台下吊顶',g)


def brick(g,p,x,y,z,w,d,height,column=0):
    # Stretcher bond around the window returns. The brick colour sequence is
    # keyed to course and column so the two reveals do not have identical seams.
    cuboid(g,x+.004,y+.004,z,x+w-.004,y+d-.004,z+height,p['砖缝'])
    count=round(height/.059)
    for j in range(count):
        lo=z+(j+.034)*height/count
        hi=z+(j+.966)*height/count
        e=(j+column)%2
        for i in range(5):
            a=max(0.,i*.114-e*.057)
            b=min(w,(i+1)*.114-e*.057)
            if b-a>.003:
                key='红砖'+str((i+j*7+column*5+j//4)%4)
                cuboid(g,x+a+.001,y,lo,x+b-.001,y+d,hi,p[key])
        for i in range(4):
            a=max(0.,i*.114-(1-e)*.057)
            b=min(d,(i+1)*.114-(1-e)*.057)
            if b-a>.003:
                key='红砖'+str((i+3*j+column*3+j//4)%4)
                cuboid(g,x-.002,y+a+.001,lo,x+.003,y+b-.001,hi,p[key])
        g.box(x-.0025,y+d/2,hi+.0019,.002,d,.0038,p['砖缝'])


def window(p,width,small=False):
    """Aluminium frame, recessed sliding pairs, gaskets and a steel guard."""
    q=Shape()
    count=1 if small else 4
    period=width/count
    cuboid(q,0.,-.123,-.03,width,.153,.142,p['墨石'])
    for u in (.029,width-.029):
        q.box(u,0.,1.642,.058,.112,3.0,p['铝白'])
        q.box(u,.052,1.643,.014,.014,2.954,p['釉白'])
    for t,w in ((.176,.064),(1.183,.116),(2.644,.066),(3.118,.061)):
        q.box(width/2,0.,t,width-.116,.112,w,p['铝白'])
        q.box(width/2,.052,t,width-.11,.014,.017,p['釉白'])
    q.box(width/2,0.,3.157,width,.126,.018,p['扣灰'])
    for i in range(1,count):
        a=i*period
        dual=i==2
        q.box(a,0.,1.644,.095 if dual else .056,.099,2.92,p['铝白'])
        if dual:
            q.box(a,.052,1.644,.009,.012,2.927,p['深缝'])
    for i in range(count):
        a=i*period
        x0=a+(.058 if i==0 else .0475 if i==2 else .028)
        x1=a+period-(.058 if i==count-1 else .0475 if i==1 else .028)
        for l,r in ((.208,1.125),(1.241,2.611),(2.677,3.087)):
            q.box((x0+x1)/2,-.018,(l+r)/2,x1-x0,.009,r-l,p['玻璃'])
            for x in (x0+.004,x1-.004):
                q.box(x,-.01,(l+r)/2,.009,.025,r-l,p['扣灰'])
            for t in (l+.004,r-.004):
                q.box((x0+x1)/2,-.01,t,x1-x0,.025,.009,p['扣灰'])
        if not small:
            side=1 if i%2==0 else -1
            u=(x0+x1)*.5+side*.102
            s=.035 if i%2 else .01
            q.box(u,s,1.921,.045,.037,1.365,p['铝白'])
            q.box(u+side*.023,s+.012,1.919,.005,.006,1.362,p['扣灰'])
            q.box(u,s+.022,1.796,.028,.009,.079,p['铝灰'])
            beam(q,(u,s+.03,1.797),(u+side*.044,s+.054,1.811),.012,.013,p['拉丝'])
    for i in range(count+1):
        x=.042+(width-.084)*i/count
        q.box(x,.104,.549,.034,.037,.821,p['铝灰'])
        q.box(x,.104,.151,.063,.066,.018,p['拉丝'])
    q.box(width/2,.104,.97,width,.042,.053,p['托灰'])
    for t in (.294,.526,.751):
        q.rod((.0,.107,t),(width,.107,t),.012,p['铝灰'],12)
        for x in (.009,width-.009):
            q.box(x,.107,t,.018,.054,.049,p['托灰'])
    return q


def glazing(st,p,n):
    g=Shape()
    for i,z in enumerate((-H/2,H/2)):
        h.append(g,transform(window(p,2.846),place(BACK,-1.506,z,pi/2)))
        brick(g,p,8.258,1.34,z,.449,NORTH-1.34,3.156,2*i)
        brick(g,p,8.258,SOUTH,z,.449,-1.506-SOUTH,3.156,2*i+1)
    h.append(g,transform(window(p,.342,True),place(7.916,SOUTH,H/2)))
    n.add(st,BAY,GLASS,g)
    g=Shape()
    for z in (-H/2,H/2):
        x=8.027
        h.disk(g,x,0.,z+3.803,.344,.082,p['牙白'],40)
        h.disk(g,x,0.,z+3.754,.321,.025,p['铝灰'],40)
        h.disk(g,x,0.,z+3.724,.308,.04,p['冷光'],40)
        ball(g,x,0.,z+3.708,.306,.306,.037,p['冷光'],32,8)
        name='上' if z>0. else '下'
        n.light(st,name+'转台顶灯',(x,0.,z+3.66),1.12,1.062,21.)
        n.light(st,name+'通窗天光',(8.335,-.079,z+1.932),2.48,2.432,81. if z>0. else 44.,
                (.835,.911,1.),(-1.,0.,-.37))
    x=7.393
    g.box(x,SOUTH+.026,4.073,.071,.025,.193,p['托灰'])
    arm=[(x,SOUTH+.043,4.011),(x,SOUTH+.043,4.159),(x,SOUTH+.074,4.206),
         (x,SOUTH+.125,4.233),(x,-1.341,4.237)]
    for a,b in zip(arm,arm[1:]):
        g.rod(a,b,.034,p['扣灰'],16)
        ball(g,*b,.034,.034,.034,p['扣灰'])
    ball(g,x,-1.287,4.242,.223,.182,.216,p['球罩'],24,12)
    g.rod((x-.178,-1.256,4.257),(x-.207,-1.238,4.257),.013,p['铝灰'],12)
    n.add(st,BAY,'两盏扁圆灯和侧壁球罩',g)


def install(st,p,n):
    runs(st,p,n)
    railings(st,p,n)
    surfaces(st,p,n)
    portals(st,p,n)
    glazing(st,p,n)
