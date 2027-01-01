# SPDX-License-Identifier: GPL-3.0-or-later
"""Unlocated pair of low halls. Coordinates are local, with no campus transform."""
from kit import Shape
from survey_parts import beam,cuboid,ball
from ib_parts import Face,wall,finish,lum,panel,floor
from international_signs import inscription
from international_parts import frame
from math import sin,cos,pi

A='前厅·低梁与双扇门'
B='后厅·方柱和侧门'
VIEWS=[
    ('暗厅低梁',(-1.223,1.819,1.531),(1.316,19.378,1.611),21.112),
    ('木门后方柱',(3.521,18.302,1.479),(2.651,24.946,1.616),16.425),
    ('侧门与拉字贴',(4.681,22.217,1.54),(6.043,23.352,1.496),24.692),
    ('回看入口',(3.203,16.391,1.583),(.813,1.006,1.472),19.722),
    ('双扇木门',(2.918,13.716,1.563),(3.634,18.462,1.514),21.174),
]
split=17.693
end=26.514
height=2.914
z=.011
side=6.132


def leaf(g,m,f,u,h,w,sign,angle,applied=None):
    """Solid leaves with cut-through viewing lights and U-shaped brushed pulls."""
    a=pi*angle/180
    def p(x,y,z):
        return f.xyz(u+sign*(x*cos(a)+y*sin(a)),x*sin(a)-y*cos(a),z)
    def skin(x,X,h,H,t,c):
        beam(g,p(x,0,(h+H)*.5),p(X,0,(h+H)*.5),t,H-h,c)
    oak=finish('素木双开门',(.473,.267,.127),.392,detail=9,vary=.262,stretch=(2.4,2.4,.152))
    left,right=w-.411,w-.176
    if applied=='paper':
        skin(0,w,z+.017,h,.048,oak)
        g.solid([p(.44+x,.028,1.714+y) for x,y in ((-.101,-.086),(.101,-.086),(.101,.086),(-.101,.086))],
                [(0,1,2,3)],m.china)
    elif applied=='diamond':
        skin(0,w,z+.017,h,.048,oak)
        # Square red paper at 45 degrees. No legible text at this distance.
        g.solid([p(.406+x,.028,1.778+y) for x,y in ((0,-.205),(.211,0),(0,.205),(-.211,0))],
                [(0,1,2,3)],m.red)
    else:
        skin(0,w,z+.017,1.033,.048,oak)
        skin(0,w,1.921,h,.048,oak)
        skin(0,left,1.033,1.921,.048,oak)
        skin(right,w,1.033,1.921,.048,oak)
        skin(left,right,1.033,1.921,.009,m.blackglass)
        for i in (left,right):
            skin(i-.017,i+.017,1.028,1.924,.066,m.walnut)
        for j in (1.037,1.918):
            skin(left,right,j-.016,j+.016,.065,m.walnut)
    for s in (-1,1):
        v=w-.086
        beam(g,p(v,s*.029,1.081),p(v,s*.029,1.456),.091,.014,m.steel)
        g.rod(p(v,s*.033,1.104),p(v,s*.097,1.104),.012,m.steel)
        g.rod(p(v,s*.033,1.439),p(v,s*.097,1.439),.012,m.steel)
        g.rod(p(v,s*.095,1.104),p(v,s*.095,1.439),.015,m.steel)
        g.rod(p(v,0,.951),p(v,s*.047,.951),.019,m.steel)
        ball(g,*p(v,s*.057,.951),.028,.028,.028,m.steel,10,6)
    for h0 in (.331,1.117,1.957):
        g.rod(p(0,-.022,h0-.074),p(0,-.022,h0+.074),.012,m.steel,12)


def entry(g,m,f,x,ang1,ang2,diamond=False):
    w,h=1.972,2.211
    lo,hi=x-w/2,x+w/2
    for i,u in enumerate((lo,hi)):
        sign=1 if not i else -1
        f.box(g,u,-.069,h/2,.077,.233,h,m.walnut)
        leaf(g,m,f,u+.042*sign,h-.047,w/2-.046,sign,(ang1,ang2)[i],
             ('diamond' if not i else 'paper') if diamond else None)
    f.box(g,x,-.066,h-.026,w+.065,.225,.072,m.oak)
    return (lo,hi,0.,h)


def install(st,m):
    g,k,q,t=Shape(),Shape(),Shape(),Shape()
    dust=finish('磨平混凝土',(.241,.233,.208),.593,detail=39,vary=.233)
    gray=finish('暗厅乳胶漆',(.621,.591,.557),.79,detail=81,vary=.096)
    floor(g,m,-side,-.113,side,split,z,dust,1.22)
    floor(q,m,-side,split,side,end,z,dust,1.22)
    for dst,a,b in ((g,0,split),(q,split,end)):
        cuboid(dst,-side,a,height,side,b,height+.119,m.chalk)
        wall(dst,Face('E',-side),m,a,b,z,height,(),gray,paint=False,foot=False)
    wall(g,Face('W',side),m,0,split,z,height,(),gray,paint=False,foot=False)
    f=Face('N',0)
    h1=entry(k,m,f,3.625,85,2)
    wall(g,f,m,-side,side,z,height,[h1,(-1.22,.35,z-.02,2.443),(-4.866,-1.926,z-.02,2.443)],
         gray,paint=False,foot=False)
    for a,b,z0,h in ((-4.866,-1.926,z,2.443),(-1.22,.35,z,2.443),(h1[0],h1[1],z,h1[3])):
        cuboid(g,a,-1.53,z0-.068,b,0,z0,m.ash)
        cuboid(g,a,-1.53,h,b,0,h+.08,m.white)
        for u in (a,b):
            g.box(u,-.755,(z0+h)/2,.127,1.55,h-z0,gray)
        g.box((a+b)/2,-1.587,h*.5,b-a,.146,h,m.back if a>0 else m.shadow)
    f=Face('S',split)
    h2=entry(k,m,f,3.476,165,168,True)
    wall(g,f,m,-side,side,z,height,[h2],gray,paint=False,foot=False)
    for i in range(6):
        y=1.379+3.007*i
        cuboid(g,-side,y-.149,height-.291,side,y+.149,height,m.white)
        if i%2==0:
            for s in (-1,1):
                g.box(s*5.872,y,height*.5,.558,.443,height,m.white)
    for u in (-2.457,2.457):
        cuboid(g,u-.234,0,height-.126,u+.234,split,height,m.white)
        for i in range(5):
            g.box(u,2.906+i*3.007,height-.143,.212,.72,.043,m.alloy)
    wall(q,Face('S',end),m,-side,side,z,height,(),gray,paint=False,foot=False)
    f=Face('W',side)
    x=23.657
    h3=entry(t,m,f,x,0,0)
    wall(q,f,m,split,end,z,height,[h3],gray,paint=False,foot=False)
    # Closed inspection door and the gap of light beyond it. No invented wing or stair.
    cuboid(q,side,x-1.151,-.083,side+.636,x+1.146,z,m.speck)
    q.box(side+.657,x,1.243,.081,2.389,2.522,m.chalk)
    for y in (x-1.092,x+1.092):
        q.box(side+.385,y,1.173,.663,.105,2.442,m.chalk)
    q.box(side+.368,x,2.263,.648,2.159,.119,m.white)
    for i in (-1,1):
        u=x+i*.092
        f.box(t,u,.031,1.605,.127,.011,.165,m.green)
        for letter in ('拉','PULL'):
            inscription(t,f,letter,u,.038,1.605,.114,.156,m.china)
    f.rod(t,(x-1.41,.019,1.488),(x-1.41,.019,2.91),.01,m.grey)
    f.box(t,x-1.41,.043,1.397,.179,.083,.148,m.band)
    for j in range(4):
        f.box(t,x-1.41,.089,1.36+j*.023,.127,.015,.011,m.grey)
    for x in (-3.872,-.423,3.073):
        q.box(x,(end+split)/2,height-.147,.317,end-split,.306,m.white)
        q.box(x,21.946,height/2,.464,.437,height,m.white)
    for y in (19.274,21.95,24.753):
        q.box(0,y,height-.11,2*side,.36,.236,m.white)
    for u in (-4.598,3.461,4.159):
        f=Face('S',end)
        f.box(t,u,.019,2.127,.47,.042,.316,m.dark)
        for j in range(7):
            f.box(t,u,.056,2.004+j*.039,.442,.047,.017,m.grey)
    for x in (-side+.051,side-.051):
        t.rod((x,17.848,.467),(x,22.153,.467),.026,m.silver)
        t.rod((x,17.848,.467),(x,17.848,2.577),.026,m.silver)
    t.rod((-5.814,end-.063,2.468),(5.923,end-.063,2.468),.025,m.red)
    for j,(x,y,power) in enumerate(((2.093,.681,36),(-2.276,3.21,13),(1.47,6.91,9),
                                    (0.,12.711,16),(2.932,16.654,23),(.714,20.582,9),
                                    (3.918,23.587,19),(6.514,23.626,27),(-2.171,24.46,8))):
        lum(st,'检查补光%d'%j,(x,y,2.346 if x<side else 2.13),power,3.42 if x<side else .445,
            color=(.904,.943,1.))
    st.add(A,'低梁与墙垛',g)
    st.add(A,'两端双扇门与菱形红纸',k)
    st.add(B,'方柱与梁架',q)
    st.add(B,'拉字贴与木门五金',t)
