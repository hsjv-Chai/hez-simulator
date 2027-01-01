# SPDX-License-Identifier: GPL-3.0-or-later
"""Folded red concertina canopy by the pair of windows.

The mobile item is isolated from the architecture and can be hidden.
The crest, lips and projecting legs use the near and oblique views. Folds
and the hidden half of the wheel brackets are an approximation.
"""
from math import cos, pi, sin, sqrt, tau
from random import Random

from kit import Shape, scene
from survey_parts import beam, grain, require
from gallery_arcade import Z
from gallery_fittings import TAG, finish

CLOTH = '双窗折棚·绛红篷布'
STRUTS = '双窗折棚·收拢交叉撑'
WHEELS = '双窗折棚·脚轮'
Y = 145.807
REACH = 1.176
NOSE = -102.641
PITCH = .161
COUNT = 6


def cloth(g,mat,func,n,m,thickness):
    # Rectangular grid, solid backing with an identical diagonal on
    # both skins. No unpaired edges at the folded ends.
    pts = [func(i/n,j/m) for j in range(m+1) for i in range(n+1)]
    size = len(pts)
    a,b,c = thickness
    pts += [(x+a,y+b,z+c) for x,y,z in pts]
    idx = lambda i,j:j*(n+1)+i
    faces = []
    for j in range(m):
        for i in range(n):
            x,y = idx(i,j),idx(i,j+1)
            faces.extend(((x,x+1,y+1),(x,y+1,y)))
    fs = len(faces)
    faces += [tuple(v+size for v in f[::-1]) for f in faces]
    ring = ([idx(i,0) for i in range(n)]+[idx(n,j) for j in range(m)]+
            [idx(n-i,m) for i in range(n)]+[idx(0,m-j) for j in range(m)])
    faces += [(u,u+size,v+size,v) for u,v in zip(ring,ring[1:]+ring[:1])]
    g.solid(pts,faces,mat,range(2*fs))


def crown(t):
    return 3.349+.258*(1.-t*t)


def canvas(st):
    fabric = finish('阴面红帆布',(.425,.017,.041),.684)
    piping = finish('缝线·暗红',(.212,.011,.017),.813)
    welt = finish('绯色包边',(.571,.047,.065),.57)
    for m in (fabric,piping,welt):
        grain(m,426,.00027,.33)
    g = Shape()
    def roof(u,v):
        t = 2*u-1.
        bulge = (.028+.031*sin(pi*u))*sin(5*pi*v)**2
        return (NOSE-PITCH*(COUNT-.66)*v,Y+REACH*t,crown(t)-bulge)
    # Increasing U goes north, V moves back to the glazing, +Z outside.
    cloth(g,fabric,roof,36,40,(0.,0.,-.008))
    def lip(u,v):
        t = 2*u-1.
        line = 3.129+.014*cos(2*pi*t)+.017*sin(8*pi*u)
        x = NOSE+.021+.012*v+.005*sin(t*23+v*6)*v
        return (x,Y+1.197*t,crown(t)*(1.-v)+line*v)
    cloth(g,fabric,lip,64,6,(.006,0.,0.))
    def folds(u,v):
        t = 2.*u-1.
        a = sin(19*pi*u+1.54*v)+.53*cos(53*pi*u-2.45*v)
        wave = .024*sin(15.*pi*u)+.022*cos(44.*pi*u)
        x = NOSE+.014+.028*a*sin(v*pi)-.148*v**3
        y = Y+t*(1.133-.127*v**4)+.014*sin(19.*pi*u)*sin(v*pi)
        z = 3.158+v*(-.337-.327*t**2+wave)+.024*sin(u*39+2*v)*v
        return (x,y,z)
    cloth(g,fabric,folds,128,13,(.005,0.,0.))
    for side in (-1.,1.):
        def curtain(u,v):
            x = NOSE+.018-u*PITCH*(COUNT-.67)
            y = Y+side*(1.201+.131*sin(pi*v)+.17*sin(5.*pi*u+.49*v)**2*v+.025*sin(17.*pi*u))
            z = 3.345-.575*v-.138*sin(pi*u*v)**2+.062*sin(8.*pi*u+.79*v)*v
            return (x,y,z)
        cloth(g,fabric,curtain,54,9,(0.,-side*.006,0.))
        segment(g,[curtain(i/54,1.) for i in range(55)],.009,piping)
        def flap(u,v):
            x = NOSE+.012-u*.114
            y = Y+side*(1.183+u*.324*v)
            z = 3.312-.199*v-.36*v*u
            return x,y,z
        cloth(g,fabric,flap,10,8,(0.,-side*.005,0.))
    segment(g,[lip(i/48,.996) for i in range(49)],.006,piping)
    segment(g,[lip(i/48,.006) for i in range(49)],.007,welt)
    segment(g,[folds(i/105,1.) for i in range(106)],.007,piping)
    ob = st.add('折棚',CLOTH,g,note='拍摄时紧靠双窗收拢。裁片、褶纹、深度为估计，可单独隐藏。')
    ob['HZ2_可变陈设'] = True


def segment(g,pts,r,m):
    for p,q in zip(pts,pts[1:]):
        g.rod(p,q,r,m,7)


def frame(st):
    tube = finish('伸缩管银灰',(.323,.339,.373),.37,.662)
    shade = finish('折撑背面',(.145,.138,.136),.463,.53)
    rubber = finish('轮面旧胶',(.072,.059,.044),.812)
    hub = finish('脚轮铸铁',(.293,.189,.092),.532,.598)
    head = finish('螺母镀锌',(.613,.554,.419),.315,.63)
    g,c = Shape(),Shape()
    for i in range(COUNT):
        x = NOSE-PITCH*i
        for side in (-1.,1.):
            y = Y+REACH*side
            g.rod((x,y,Z+.137),(x,y,3.332),.031,tube,16)
            for z in (Z+.16,2.086,2.866,3.081):
                g.rod((x,y,z),(x,y,z+.036),.034,shade,14)
                g.rod((x,y,z+.003),(x,y,z+.031),.035,tube,14)
            if i>0:
                for s in (-1.,1.):
                    u = y+.052*side*s
                    beam(g,(x,u,1.015),(x+PITCH,u,2.986),.026,.02,tube)
                    beam(g,(x,u+.016,2.986),(x+PITCH,u+.016,1.015),.024,.021,tube)
                    g.rod((x+PITCH/2,u-.021,2.),(x+PITCH/2,u+.037,2.),.019,head,12)
            # Vertical swivel, two cheeks and a proper rolling tyre.
            z = Z+.067
            c.rod((x,y,z+.048),(x,y,z+.102),.026,shade,12)
            c.rod((x,y,z+.068),(x,y,z+.089),.044,tube,12)
            xx = x+.026
            c.rod((xx,y-.018,z),(xx,y+.018,z),.067,rubber,24)
            for s in (-1.,1.):
                c.rod((xx,y+.018*s,z),(xx,y+.022*s,z),.041,hub,18)
                beam(c,(xx,y+s*.026,z),(x,y+s*.026,z+.073),.012,.041,tube,across=(0,1,0))
                c.rod((xx,y+s*.02,z),(xx,y+s*.036,z),.014,head,8)
        segment(g,[(x,Y+REACH*(k/14-1),crown(k/14-1)-.025) for k in range(29)],.018,tube)
    for k in (-1.,0.,1.):
        y = Y+k*REACH
        z = crown(k)-(.228 if not k else .036)
        g.rod((NOSE+.025,y,z),(NOSE+.047,y,z),.023,head,14)
        g.rod((NOSE+.042,y,z),(NOSE+.048,y,z),.012,shade,12)
    for name,obj in ((STRUTS,g),(WHEELS,c)):
        ob = st.add('折棚',name,obj,note='按实拍重建收纳状态的拱条、斜撑与脚轮。折数和背面连接方式为估计。')
        ob['HZ2_可变陈设'] = True


def install(st):
    canvas(st)
    frame(st)


def verify():
    sc = scene('31')
    for key in (CLOTH,STRUTS,WHEELS):
        require(bool(sc.objects[TAG+key].get('HZ2_可变陈设')),'Missing canopy group')
    wheels = sc.objects[TAG+WHEELS]
    low = min((wheels.matrix_world@v.co).z for v in wheels.data.vertices)
    require(abs(low-Z)<.002,'Floating folding awning')
    return dict(arches=COUNT,rollers=2*COUNT,low=round(low,4))
