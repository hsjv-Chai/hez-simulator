# SPDX-License-Identifier: GPL-3.0-or-later
"""Recognizable fixtures at the turn by the covered courts and in the east garden."""
from math import cos,sin,pi
from kit import Shape,material,bpy,d,scene,Vector

PRE='J1·东园 | '
BED='场地基底'
ROAD='校园路 · 沥青与花岗石路缘'
PATH='入口硬地与楼前小径'
LEVEL=-.083395
# Nearby lawns, not the photographic camera positions. Keep each piece movable.
LIGHTS=((37.8,76.65),(49.2,74.11),(51.25,75.76),
        (48.30,94.8),(48.1,102.31),(48.30,106.4),(48.80,114.03),(48.55,121.06))
SPOTS=((47.04,98.21),(46.32,103.76))
GRATE=(56.12,118.8,.01029)


def marker(ref,origin,index):
    g=Shape()
    green=material(PRE+'墨青筒身',(.014,.083,.074),.35,.29)
    pale=material(PRE+'乳白透光纹',(.751,.783,.696),.26)
    rim=material(PRE+'哑光压盖',(.276,.324,.317),.32,.46)
    base=material(PRE+'压铸灯足',(.045,.051,.052),.48,.33)
    def drum(h0,h1,r,mat,top=None):
        g.rod((0,0,h0),(0,0,h1),r,mat,48,top)
    drum(-.024,.024,.089,base)
    drum(.021,.054,.082,green,.074)
    drum(.053,.552,.074,green)
    drum(.546,.557,.076,base)
    drum(.556,.566,.076,rim,.071)
    drum(.565,.568,.071,rim,.052)
    # Wrap each milky insert around the barrel. A strip mesh follows the
    # curvature instead of placing a flat decal beside the lamp.
    def leaf(a,z,dx,dz,width):
        verts=[]
        for i in range(13):
            f=i/12
            q=.0007+width*sin(pi*f)**.88
            for k in (-1,1):
                u=a+(dx*f+q*k)/.074
                for r in (.071,.075):
                    verts.append((r*cos(u),r*sin(u),z+dz*f))
        fs=[(0,1,3,2),(48,50,51,49)]
        for i in range(0,48,4):
            fs.extend([(i,i+2,i+6,i+4),(i+1,i+5,i+7,i+3),
                       (i,i+4,i+5,i+1),(i+2,i+3,i+7,i+6)])
        # x is radial at the meridian. Point the front normals outwards.
        g.solid(verts,[t[::-1] for t in fs],pale,range(2,len(fs)))
    for i in range(5):
        a=2*pi*i/5
        leaf(a,.458,0,.062,.0137)
        for k in (-1,1):
            leaf(a+k*.078,.445,.032*k,.027,.0084)
    for i in range(2):
        a=pi*(i+.5)
        for u,z,dx,dz,r in ((-.007,.066,.011,.252,.0011),
                            (-.004,.146,-.026,.058,.0037),
                            (.001,.194,.031,.056,.0038),
                            (.003,.264,-.024,.066,.0035),
                            (.005,.312,.018,.064,.0036)):
            leaf(a+u/.074,z,dx,dz,r)
    return build(g,ref,'草坪灯 · 花瓣纹 %02d'%index,origin)


def uplight(ref,origin,index):
    g=Shape()
    m=material(PRE+'灰黑投光灯',(.056,.052,.047),.56,.29)
    cover=material(PRE+'投光镜',(.349,.427,.438),.22,.08)
    g.box(0,0,.039,.203,.195,.094,m)
    for side in (-1,1):
        g.box(0,side*.096,.133,.048,.014,.142,m)
    axis=Vector((.846,.03,.532)).normalized()
    centre=Vector((0,0,.185))
    g.rod((0,-.113,.185),(0,.113,.185),.013,m,14)
    g.rod(centre-axis*.09,centre+axis*.086,.062,m,24,.091)
    g.rod(centre+axis*.085,centre+axis*.094,.079,cover,24)
    return build(g,ref,'地投灯 %02d'%index,origin)


def drain(ref):
    g=Shape()
    iron=material(PRE+'铸铁箅',(.067,.069,.073),.49,.51)
    well=material(PRE+'箅间暗底',(.011,.013,.015),.81)
    g.box(0,0,.0006,.425,.574,.003,well)
    for k in (-1,1):
        g.box(k*.206,0,.006,.018,.578,.012,iron)
        g.box(0,.281*k,.006,.394,.016,.012,iron)
    g.box(0,0,.0054,.024,.546,.011,iron)
    for j in range(11):
        g.box(0,(j-5)*.049,.006,.394,.016,.010,iron)
    return build(g,ref,'主道 · 双排雨水箅',GRATE)


def build(g,ref,name,org):
    o=g.finish(PRE+name,ref,(0,0,0))
    o.location=org
    o['HZ2_范围']='外形据实景，尺寸和植带内落点按路缘相对位置估计。未改动原路网。'
    return o.name


def apply():
    ref=d.objects[BED]
    markers=[marker(ref,(x,y,LEVEL),j+1) for j,(x,y) in enumerate(LIGHTS)]
    spots=[uplight(ref,(x,y,LEVEL),j+1) for j,(x,y) in enumerate(SPOTS)]
    grating=drain(ref)
    bpy.context.view_layer.update()
    return dict(markers=markers,uplights=spots,grate=grating,layout='approximate')


def verify():
    from mathutils.bvhtree import BVHTree
    def tree(o):
        return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
                                    [tuple(p.vertices) for p in o.data.polygons])
    first=scene('01')
    parts=[o for o in first.objects if o.name.startswith(PRE)]
    assert len(parts)==len(LIGHTS)+len(SPOTS)+1
    base,road,path,mark=map(lambda n: tree(first.objects[n]),(BED,ROAD,PATH,'消防标线与井盖'))
    counts=0
    for o in parts:
        assert o.name in scene('31').objects and not o.hide_viewport and not o.hide_render
        here=tree(o)
        if '雨水' in o.name:
            assert road.overlap(here) and not mark.overlap(here)
            for dx in (-.213,.213):
                for dy in (-.284,.284):
                    q=Vector((GRATE[0]+dx,GRATE[1]+dy,.45))
                    point=road.ray_cast(q,(0,0,-1),.55)[0]
                    assert point and abs(point.z-GRATE[2])<.0005
                    counts+=1
        else:
            assert base.overlap(here),o.name
            assert not (path.overlap(here) or road.overlap(here)),o.name
            counts+=1
    return dict(ground_checks=counts,posts=len(LIGHTS),spots=len(SPOTS))
