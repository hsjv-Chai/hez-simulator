# SPDX-License-Identifier: GPL-3.0-or-later
"""Upper galleries. Use the campus shell as-is in scene 31.

Scenes 24 and 25 lack the upper storeys of the campus. Give those views a
matching, removable strip of the shell. The joint view receives only the
walk finishes. No classroom, door number or western stair is inferred.
"""
from kit import Shape, material, scene
from east_bays import group, span, check, METAL, STONE, GREEN, GLASS, WHITE, BRICK, DARK, JOINT
from zhongyun_stair import KEY, add, LEVELS, SOFFIT, LOW, TILE, CAP, STONEWALL

WEST, EAST = -23.568, 26.52
BAYS = tuple(1.38685 + j*10.0537 for j in range(-2,3))
SOFFITS = (12.14886, SOFFIT)
LOUVRES = (-21.39, -5.99, -1.29, 14.11, 18.82)
WOOD, LEAF, LIGHT, FRAME = (KEY+t for t in ('格栅木','门扇','灯罩','窗框'))
COMMON = ('地坪','格栅与灯')
LOCAL = ('外侧','教室侧','楼板')
LABELS = ('三廊·','四廊·')

def surfaces(parent, c, i, z, top):
    g=Shape()
    span(g,WEST,81.034,z-.009,EAST,82.816,z+.002,LOW)
    for y in (81.376,82.47):
        if i:
            span(g,WEST,y-.054,z+.001,EAST,y+.054,z+.004,CAP)
            span(g,WEST,y+.07,z+.001,EAST,y+.081,z+.004,DARK)
        elif y<82.:
            span(g,WEST,81.034,z+.001,EAST,81.309,z+.005,CAP)
            span(g,WEST,81.309,z+.001,EAST,81.34,z+.004,DARK)
        else:
            span(g,WEST,82.519,z+.001,EAST,82.816,z+.005,CAP)
            span(g,WEST,82.488,z+.001,EAST,82.519,z+.004,DARK)
    for j in range(1,50):
        x=WEST+j*1.00537
        span(g,x-.003,81.128,z+.001,x+.003,82.684,z+.003,JOINT)
    add(g,LABELS[i]+COMMON[0],c,parent,'原楼板标高与南廊收边。拼缝、嵌带按下层近似。',(1.38,82,z))
    g=Shape()
    # Third floor photo shows slats and lights across the passage.
    # Keep the previous longitudinal approximation on the fourth.
    span(g,WEST,81.039,top-.025,25.64,82.791,top+.004,CAP)
    if i:
        for j in range(19):
            y=81.075+j*.093
            span(g,WEST,y-.032,top-.073,25.64,y+.032,top-.023,WOOD)
    else:
        for j in range(512):
            x=WEST+(25.64-WEST)*(j+.5)/512
            span(g,x-.0265,81.049,top-.073,x+.0265,82.782,top-.023,WOOD)
        for y in (81.05,82.781):
            g.box(1.036,y,top-.053,49.208,.033,.058,STONEWALL)
    for x in BAYS:
        for u in (x-2.51,x+2.51):
            a,b=(1.225,.122) if i else (.122,1.225)
            g.box(u,81.922,top-.094,a,b,.05,METAL)
            g.box(u,81.922,top-.124,a-.037,b-.037,.018,LIGHT)
    note='四层沿用此前纵向试排，待复核。' if i else '三层格栅和长灯横过南廊。间距按现有柱网试排。'
    add(g,LABELS[i]+COMMON[1],c,parent,note,(1.38,82,top))

def outer(g,i,z,top):
    for j in range(6):
        x=BAYS[0]+(j-.5)*10.0537
        span(g,x-.447,80.736,z,x+.447,81.448,top,BRICK)
        span(g,x-.45,80.732,z+.032,x+.45,81.451,z+.19,STONE)
    for x in BAYS:
        if not i:
            g.box(x,81.2575,(top+z)/2,.590,.6596,top-z,BRICK)
            g.box(x,81.251,(top+z)/2,.152,.675,top-z,WHITE)
            for m in (-1,1):
                u=x+2.325*m
                for dz,w in ((.19,.038),(.968,.037),(1.077,.068)):
                    g.box(u,81.106,z+dz,4.51,.062,w,METAL)
                for j in range(33):
                    g.box(u+(j-16)*.137,81.106,z+.602,.019,.029,.893,METAL)
                for a in (-1.15,1.15):
                    g.box(u+a,81.098,z+.53,.061,.061,1.06,METAL)
                g.box(u,80.917,z+.813,4.331,.327,.268,BRICK)
                g.box(u,80.917,z+.953,4.361,.36,.062,STONE)
        else:
            # Two actual openings per structural bay, not a glass curtain wall.
            for offset,w in ((0,.774),(-4.249,.724),(4.249,.724)):
                g.box(x+offset,81.,(z+top)/2,w,.436,top-z,BRICK)
            for u in (x-2.137,x+2.137):
                g.box(u,81.,z+.178,3.50,.436,.356,BRICK)
                g.box(u,81.,z+.391,3.53,.50,.072,STONE)
                g.box(u,81.,top-.032,3.50,.436,.065,WHITE)
                for j in range(5):
                    g.box(u,81.074,z+.513+j*.155,3.51,.045,.035,METAL)
                for a in (-1.71,0,1.71):
                    g.box(u+a,81.074,z+.778,.047,.058,.737,METAL)

def front(g,z,top):
    span(g,WEST,82.937,z,EAST,83.099,top,STONEWALL)
    span(g,WEST,82.895,z,EAST,82.944,z+.854,BRICK)
    span(g,WEST,82.853,z,EAST,82.912,z+.136,DARK)
    for x in BAYS:
        for sign in (-1,1):
            u=x+4.09*sign
            high=min(2.942,top-z-.014)
            g.box(u,82.84,z+1.134,1.075,.116,2.26,LEAF)
            g.box(u,82.85,z+(high+2.27)/2,1.059,.046,high-2.27,GLASS)
            for k in (-1,1):
                g.box(u+k*.551,82.843,z+high/2,.066,.163,high,FRAME)
            for h in (.031,2.264,high-.032):
                g.box(u,82.818,z+h,1.077,.119,.064,FRAME)
            g.box(u,82.808,z+(high+2.27)/2,.037,.051,high-2.27,FRAME)
            g.box(u-sign*.427,82.76,z+.964,.048,.094,.227,METAL)
            a=x+1.98*sign
            high=min(3.013,top-z-.012)
            g.box(a,82.846,z+(high+.854)/2,3.188,.037,high-.854,GLASS)
            for k in range(-2,3):
                g.box(a+k*.79,82.802,z+(high+.854)/2,.058,.10,high-.854,FRAME)
            for h in (.883,2.292,high-.035):
                g.box(a,82.801,z+h,3.214,.108,.07,FRAME)
            g.box(a,82.793,z+.829,3.245,.314,.075,DARK)
    if z==LEVELS[2]:
        for x in LOUVRES:
            g.box(x,82.411,z+.454,1.009,.616,.899,FRAME)
            for j in range(14):
                g.box(x,82.086,z+.074+j*.06,1.083,.068,.029,METAL)
            g.box(x,82.389,z+.903,1.112,.675,.046,STONE)

def apply(full,parent):
    material(WOOD,(.376,.173,.064),.55,.02)
    material(LEAF,(.194,.071,.032),.52,.02)
    material(LIGHT,(.951,.937,.816),.32,.02)
    material(FRAME,(.097,.124,.135),.35,.4)
    c=group('24 · 仲云上层南廊',{'24','25','31'} if full else {'24','25'})
    inner=group('24 · 上层廊侧节选',{'24','25'})
    for i,(z,top) in enumerate(zip(LEVELS[2:],SOFFITS)):
        surfaces(parent,c,i,z,top)
        out,wall,body=Shape(),Shape(),Shape()
        outer(out,i,z,top)
        front(wall,z,top)
        span(body,WEST-.22,80.728,z-.281,26.553,83.097,z,STONE)
        span(body,WEST-.22,80.728,top,26.553,83.097,top+(.132 if i else .096),STONEWALL)
        span(body,WEST-.188,81.111,z,WEST,83.097,top,STONEWALL)
        for key,g in zip(LOCAL,(out,wall,body)):
            add(g,LABELS[i]+key,inner,parent,'室内版由校园版原柱网、开口和楼板推回。仅补廊侧，教室保持关闭。',(1.38,82,z))

def verify(n):
    s=scene(n)
    for i,label in enumerate(LABELS):
        prefix='J6·仲云'+'三四'[i]+'层·'
        if prefix+'横木格栅' in s.objects:
            for item in ('横木格栅','双列水磨石和嵌边','三瓣铁花与扶手','排砖窗台和白窗'):
                check(prefix+item in s.objects,(n,label,item))
            for key in COMMON+LOCAL:
                check((KEY+label+key in s.objects)==(key=='楼板' and n!='31'),(n,label,key))
            continue
        for key in COMMON+LOCAL:
            check((KEY+label+key in s.objects)==(key in COMMON or n!='31'),(n,label,key))
