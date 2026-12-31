# SPDX-License-Identifier: GPL-3.0-or-later
"""Adapted from HZ2-Binjiang/src/sportstiming.py by Loughshinny102.
2026-12-27. New local frames, revised beams, editable fixtures and bevels.
The source geometry is authored independently of the private photographs.
"""
from math import sin,cos,pi
from contextlib import contextmanager
from kit import *
from mathutils import Matrix,Vector

BOXF=((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
T=Matrix.Identity(4)
geo=None

@contextmanager
def local(x,y,theta=0,z=0.):
    global T
    old=T
    T=old@Matrix.Translation((x,y,z))@Matrix.Rotation(theta*pi/180,4,'Z')
    try:yield
    finally:T=old

@contextmanager
def zone(i):
    yield

def palette():
    global lut
    lut={'zinc':'阳极氧化铝','gun':'护栏·深炭','concrete':'灰混凝土','iron':'黑色漆',
        'silver':'不锈钢','white':'白色氟碳漆','glass3':'玻璃·暗面','clearblue':'玻璃·浅中性',
        'offwhite':'象牙白·窗框','soil':'灰混凝土','darkmetal':'深色烤漆'}
    for key,color in {'ledInk':(.009,.017,.031),'ledMist':(.46,.63,.74),
           'ledScroll':(.73,.77,.75),'ledJade':(.12,.65,.43),'ledMoon':(.956,.66,.245),
           'screen':(.18,.39,.565),'ledHill':(.057,.102,.164),'pageLamp':(.93,.895,.70)}.items():
        lut[key]=material('J0·面板 | '+key,color,.4)
def mv(p):
    return tuple(T@Vector(p))
def mesh(v,f,m):
    geo.solid([mv(q)for q in v],f,lut[m])
def b(x,y,z,a,c,h,m):
    mesh([(x+i*a*.5,y+j*c*.5,z+k*h*.5)for k in (-1,1)for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],BOXF,m)
def rod(p,q,r,m,n=10,caps=True):
    geo.rod(mv(p),mv(q),r,lut[m],n)
def cyl(x,y,z,Z,r,m,n=12):
    rod((x,y,z),(x,y,Z),r,m,n)
def strip(x,y,z,w,h,m):
    b(x,y,z,w,.002,h,m)
def Q(a,b0,c,d0,m):
    v=[mv(q)for q in (a,b0,c,d0)]
    back=[mv((q[0],q[1]+.002,q[2]))for q in (a,b0,c,d0)]
    geo.shell(back,v,lut[m])

def _mast(south=False):
    # Tapered white square post. Axis at the foot and the bracket are measured
    # separately. The arm projects towards the centre of the turn.
    x,y,z=129.67,186.76,4.455
    feet=(129.67,186.76)
    if south:
        x,y,z=208.18,43.48,4.07
        feet=(208.18,43.48)
        b(*feet,.052,.378,.378,.302,'concrete')
    # North-west corner of the northern pad sits over the lower grade.
    # Bury all four corners, keeping the surveyed top at z = .272.
    if south:b(*feet,.153,.347,.347,.238,'concrete')
    else:b(*feet,.0865,.347,.347,.371,'concrete')
    b(*feet,.282,.272,.272,.023,'zinc')
    for u in (-.103,.103):
        for v in (-.103,.103):
            cyl(feet[0]+u,feet[1]+v,.29,.322,.014,'gun',6)
    corners=((-1,-1),(1,-1),(1,1),(-1,1))
    vertices=[]
    for px,py,h,r in [(*feet,.29,.084),(x,y,z+.149,.068)]:
        vertices.extend((px+r*u,py+r*v,h)for u,v in corners)
    mesh(vertices,BOXF,'white')
    b(x,y,z+.151,.144,.144,.018,'offwhite')
    with local(x,y,154.208 if south else -54.506,z):
        # Cantilever, gussets and bolted plate. A slight fall toward the tip
        # matches the elevation observed from the two sides of the track.
        length=5.65 if south else 6.092
        def level(d):return (-.06 if south else -.129)*d/length
        def member(x0,x1,dy,dz,w,h,m):
            pts=[(a,dy+c*w*.5,level(a)+dz+s*h*.5)for s in (-1,1)
                 for a,c in [(x0,-1),(x1,-1),(x1,1),(x0,1)]]
            mesh(pts,BOXF,m)
        b(.082,0.,0.,.048,.214,.374,'offwhite')
        member(.095,length,0.,0.,.102,.093,'white')
        member(.125,length-.008,0.,-.048,.097,.009,'offwhite')
        b(length-.003,0.,level(length),.018,.108,.101,'silver')
        for s in (-1.,1.):
            for v in (-1.,1.):
                rod((.101,v*.078,s*.137),(.126,v*.078,s*.137),.016,'gun',6,caps=True)
            # Triangular gusset tapering out onto the top/bottom of the beam.
            pts=[]
            for v in (-.011,.011):
                pts.extend([(.103,v,s*.041),(.339,v,s*.041),(.103,v,s*.147)])
            faces=[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(2,5,3,0)]
            if s<0:faces=[tuple(reversed(f))for f in faces]
            mesh(pts,faces,'white')
        # Five separate dark optical hoods face the straight. Their rear
        # housings stay pale. The final three heads form a much tighter cluster.
        # The short old beam does not match the newer drone footage.
        # Three hoods on the south side remain a provisional count.
        for d in ((4.952,5.201,5.457) if south else (3.476,4.500,5.494,5.674,5.916)):
            h=level(d)
            b(d,0.,h+.059,.106,.079,.025,'zinc')
            for s in (-1.,1.):
                b(d+s*.049,0.,h+.099,.011,.048,.065,'silver')
            b(d,-.023,h+.145,.116,.092,.087,'offwhite')
            b(d,.035,h+.145,.121,.074,.094,'darkmetal')
            b(d,.064,h+.193,.134,.091,.013,'iron')
            rod((d,.069,h+.144),(d,.086,h+.144),.034,'gun',12,caps=True)
            rod((d,.084,h+.144),(d,.091,h+.144),.027,'glass3',12,caps=True)
            with zone(1):
                for s in (-1.,1.):
                    b(d+s*.058,.074,h+.148,.012,.056,.084,'iron')
                b(d,-.074,h+.149,.089,.011,.058,'white')
                rod((d-.007,.091,h+.152),(d-.007,.094,h+.152),.006,'clearblue',8,caps=True)


def _screen_art():
    # Looking at the face, +x is right and +z is up. All marks are original
    # strokes on one fixed screen. No texture, font or external data needed.
    strip(0.,-.008,0.,2.226,1.086,'ledInk')
    def dash(x,z,w,h,m='ledScroll'):
        strip(x,-.012,z,w,h,m)
    def ring(x,z,r,m,amount,phase):
        n=22
        for i in range(n):
            a=phase+2*pi*i/n
            b0=phase+2*pi*(i+1)/n
            def corner(t,rad):return x+rad*cos(t),-.012,z+rad*sin(t)
            Q(corner(a,r),corner(b0,r),corner(b0,.723*r),corner(a,.723*r),
              m if i<amount else 'ledHill')
    # Separate the summary and the three-lane graphic.
    dash(.116,0.,.009,1.018,'ledMist')
    dash(.604,.48,.971,.009,'ledMist')
    dash(.604,-.487,.971,.009,'ledHill')
    dash(1.088,-.004,.009,.976,'ledMist')
    dash(-.835,.47,.448,.031,'ledJade')
    dash(-.501,.47,.151,.027,'ledMist')
    for j,x in enumerate([-.948,-.686,-.424,-.162,.293,.608,.921]):
        col=('ledJade','ledMist','ledMoon','screen','ledJade','ledMoon','screen')[j]
        ring(x,.304,.085,col,[16,13,18,15,16,19,12][j],-.6+j*.61)
        dash(x,.304,.052,.016,'ledScroll')
        dash(x,.172,.129,.019,'ledScroll')
        dash(x,.127,.095,.012,'ledMist')
    # Simple seven-segment time with an independent lower activity trace.
    for x,segments in [(-.894,'bc'),(-.695,'bcfg'),(-.389,'bc'),(-.19,'acdfg')]:
        for k,dx,dz in [('a',0.,.139),('g',0.,0.),('d',0.,-.139),
                        ('b',.066,.07),('c',.066,-.07),('e',-.066,-.07),('f',-.066,.07)]:
            if k in segments:
                horiz=k in 'adg'
                dash(x+dx,-.105+dz,.113 if horiz else .026,
                     .026 if horiz else .111,'pageLamp')
    for h in (-.046,-.159):dash(-.542,h,.032,.036,'ledMoon')
    for i,z in enumerate((.031,.049,.077,.06,.047,.093,.128,.08,.034,.054,
                            .084,.065,.107,.124,.068,.042,.08,.102,.069,.045)):
        dash(-.981+i*.047,-.453+z*.5,.029,z,'ledJade' if i%5 else 'ledMoon')
    for j,x in enumerate((.293,.608,.921)):
        dash(x,.045,.175,.021,'ledMoon')
        for i in range(7):
            z=-.031-i*.064
            dash(x-.085,z,.022,.018,'ledMist')
            w=(.123,.154,.107,.14,.164,.099,.135)[(i+3*j)%7]
            dash(x-.05+w*.5,z,w,.016,'ledMist' if i%2 else 'ledScroll')


def _display(south=False):
    loc=(206.91,41.32,-120.96) if south else (131.22,186.96,35.49)
    with local(*loc):
        z,w,h=(2.812,2.414,1.287) if south else (2.887,2.336,1.187)
        for u in (-.657,.551):
            if south:
                cyl(u,.132,-.106,.022,.284,'soil',16)
            else:
                cyl(u,.132,-.102,.268,.169,'concrete',20)
                cyl(u,.132,.268,.301,.139,'gun',18)
            cyl(u,.132,.017 if south else .295,z-h*.5+.024,.096,'iron',20)
            cyl(u,.132,z-h*.5-.055,z-h*.5+.024,.113,'darkmetal',18)
            b(u,.124,z-h*.5-.01,.276,.235,.05,'iron')
            with zone(1):
                for s in (() if south else (-1.,1.)):
                    cyl(u+s*.116,.132,.3,.319,.012,'silver',6)
        b(0.,.136,z-h*.5-.021,1.48,.158,.055,'darkmetal')
        b(0.,.111,z,w,.212,h,'iron')
        for s in (-1.,1.):
            b(0.,-.004,z+s*(h*.5-.025),w,.053,.05,'darkmetal')
            b(s*(w*.5-.025),-.004,z,.05,.054,h-.103,'darkmetal')
            b(s*.784,.223,z,.047,.043,h-.149,'gun')
            with zone(1):
                for j in range(13):
                    b(s*(w*.5+.002),.113,z+.042*j-.246,.011,.154,.013,'gun')
                for j in range(8):
                    b(s*.55,.221,z+.038*j-.125,.26,.015,.013,'darkmetal')
        with local(0.,0.,0.,z):
            _screen_art()

def apply():
    global geo
    palette()
    src=d.objects['球场照明与升旗台']
    tree=d.objects['榉树.040']
    assert tree.parent is None and abs(tree.location.x-209.513)<.01
    tree['HZ2_移植']='保留树冠与树高，移入原片杆后树丛，避让南弯计时横臂。'
    tree.location+=Vector((1.92,-.58,0))
    new=[]
    for south,label,org in [(False,'北',(129.67,186.76,.135)),(True,'南',(208.18,43.48,.113))]:
        for fn,desc in [(_mast,'计时悬臂'),(_display,'计时屏')]:
            geo=Shape()
            fn(south)
            o=geo.finish('J0·田径场 | '+label+'弯道 · '+desc,src,org)
            o['HZ2_复用']='HZ2-Binjiang | 原创计时设备，按本次航拍定位。屏面为示意图元。'
            new.append(o.name)
    return dict(new=new,north_arm=[[129.67,186.76,4.455],[133.21,181.80,4.326]],
                south_arm=[[208.18,43.48,4.07],[203.09,45.94,4.01]])
