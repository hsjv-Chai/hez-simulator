# SPDX-License-Identifier: GPL-3.0-or-later
"""Editable classroom arrangement. Keep the original desk count, books and chair poses."""
from roomkit import *
from lockers import FRONT
import math

def row_index(x):
    return min(7,max(0,round((3.976-x)/.894)))
def delta(i):
    return .211+.038*i

def repaint(o,s,src,r):
    table=o.name.startswith('24 课桌')
    key='桌'if table else '椅'
    if key not in src:
        m=mesh_copy(o)
        src[key]=m
        k=4 if table else 2
        assert m.materials[k].name=='室内 · 聚酯灰'
        m.materials[k]=r.m['墨绿色钢脚']
    else:o.data=src[key]

def slide(r):
    data={};tables=[];chairs=[];books={}
    for o in list(r.s.objects):
        if o.type!='MESH' or not o.name.startswith(('24 课桌 ·','24 课椅 ·','24 书、本与文具 ','24 桌斗 ·')):continue
        W=o.matrix_world.copy()
        r.save_copy(o)
        if o.name.startswith('24 桌斗 ·'):
            # The original leaf inserts are batched, so move by disconnected part.
            m=mesh_copy(o);inv=W.inverted_safe();counter=0
            for inds,polys in component_sets(m):
                p=[W@m.vertices[i].co for i in inds]
                x=sum(v.x for v in p)/len(p)
                shift=Vector((delta(row_index(x)),0,0))
                for i,v in zip(inds,p):m.vertices[i].co=inv@(v+shift)
                counter+=1
            m.update();books['tray_parts']=counter
            continue
        if o.name.startswith('24 书、本与文具 '):
            x=sum((W@Vector(p)).x for p in o.bound_box)/8
            j=row_index(x)
            books['desk_groups']=books.get('desk_groups',0)+1
        else:
            table=o.name.startswith('24 课桌')
            j=row_index(W.translation.x+(0 if table else .322))
            repaint(o,j,data,r)
            (tables if table else chairs).append(o)
        o.location.x+=delta(j)
        o['HZ2_排数']=j+1
        o['HZ2_移量']=delta(j)
    bpy.context.view_layer.update()
    assert len(tables)==len(chairs)==48
    assert all(sum(o['HZ2_排数']==i for o in ts)==6 for i in range(1,9)for ts in [tables,chairs])
    # Worst-case clearance at 90 degrees. We take the full diagonal of every leaf.
    reach=max(max(math.hypot(v.co.x,v.co.y)for v in o.data.vertices)+o.matrix_world.translation.x
              for o in r.items if o.get('格号'))
    back=min(min((o.matrix_world@Vector(c)).x for c in o.bound_box)for o in chairs)
    if back-reach<.035:raise RuntimeError((back,reach))
    return dict(desks=len(tables),chairs=len(chairs),original_array=[8,6],books=books,
                shifts=[round(delta(i),4)for i in range(8)],closed_clearance=back-FRONT-.025,
                full_swing_clearance=back-reach)

def tray(r,index,cx,cy,deep=False):
    m=r.m;z=FLOOR
    main=m['浅灰铁']if deep else m['奶白搪瓷']
    a=Part();dark=m['烟灰钢'];metal=m['反光铝']
    w=.214;depth=.389;top=.681 if deep else .724
    for sign in (-1,1):
        for k in (-1,1):
            x=cx+sign*(depth/2-.025);y=cy+k*(w/2-.023)
            a.rod((x,y-.010,z+.025),(x,y+.010,z+.025),.025,dark,14)
            a.box(x,y,z+.056,.016,.027,.027,metal)
            a.box(x,y,z+(top+.077)/2,.013,.016,top-.063,main)
    for row in range(4):
        h=z+.079+row*(top-.079)/3
        a.tile((cx,cy,h),(1,0,0),(0,1,0),depth,w,.016,main,.011)
        for s in (-1,1):
            a.box(cx,cy+s*(w/2-.005),h+.021,depth-.015,.009,.035,main)
            a.box(cx+s*(depth/2-.005),cy,h+.029,.009,w-.01,.053,main)
        if row==3:break
        if not deep:
            for i in (-1,1):
                a.rod((cx-depth/2+.026,cy+i*(w/2-.02),h+.045),
                      (cx-depth/2+.026,cy-i*(w/2-.02),h+(top-.079)/3-.015),.0074,main,8)
        colors=['纸卡','卡纸蓝','暗银白','公告绿','证书衬底','板面绿']
        h0=h+.008
        for j in range((index+row)%3+2):
            v=.019+.003*((j+index)%3)
            p=colors[(3*index+j*2+row)%len(colors)]
            a.tile((cx-.016+.009*j,cy,h0+v/2),(1,0,0),(0,1,0),.296,.159-.005*j,v,m[p],.005)
            a.box(cx-.016+.009*j,cy,h0+v/2,.297,.145-.005*j,v-.004,m['纸卡'])
            h0+=v+.001
    if deep:
        for s in (-1,1):
            a.box(cx,cy+s*(w/2-.012),z+(top+.063)/2,depth-.032,.008,top-.065,main)
    o=r.emit(a,'课桌侧 | 移动书架 %02d'%index,6,(cx,cy,z),
             tag='根据课堂局部补充可移走的小书架，保留过道。摆位与书本数量为示意。')
    o['HZ2_陈设']=True
    return o.name

def fans(r):
    result=[];m=r.m;ivory=m['奶白搪瓷'];nickel=m['香槟银']
    # Two fans are unambiguous in the same photograph. No assumed second pair.
    for i,(x,y,phase)in enumerate(((-.81,Y-1.393,.61),(-.81,Y+1.393,-.27))):
        h=CEILING-.532
        a=Part()
        def vertical(p,q,R,mat,r2=None,n=22):a.rod((x,y,p),(x,y,q),R,mat,n,r2)
        vertical(CEILING-.076,CEILING,.055,ivory,.093)
        vertical(h+.064,CEILING-.051,.012,nickel,n=12)
        vertical(h+.034,h+.114,.082,ivory,.03)
        vertical(h-.014,h+.055,.132,ivory,.079,n=28)
        vertical(h-.044,h-.014,.132,nickel,n=28)
        vertical(h-.081,h-.044,.085,ivory,.132,n=28)
        vertical(h-.09,h-.081,.048,nickel,.085)
        for j in range(3):
            theta=phase+2*j*pi/3
            direction=Vector((cos(theta),sin(theta),0))
            cross=Vector((-sin(theta),cos(theta),0))
            tangent=cross*math.cos(.119)+Vector((0,0,math.sin(.119)))
            normal=direction.cross(tangent)
            p=Vector((x,y,h-.031))
            a.tile(p+direction*.154,direction,tangent,.115,.051,.016,nickel,.01)
            xy=[(.172,-.032),(.592,-.065),(.646,-.062),(.667,-.047),(.667,.047),(.644,.057),(.180,.039)]
            low=[p+direction*u+tangent*v-normal*.0035 for u,v in xy]
            a.shell(low,[q+normal*.007 for q in low],ivory)
            a.rod(p+direction*.193,p+direction*.193+normal*.013,.006,nickel,8)
        o=r.emit(a,'后区 | 三叶吊扇 %02d'%(i+1),3,(x,y,h),False,
                 '按同框可辨两台建模，保留原灯位。吊杆长度、扇径为配合估计。')
        o['半径']=.670
        result.append(o.name)
    return result

def apply(r):
    return dict(arrangement=slide(r),fans=fans(r),
                caddies=[tray(r,1,3.332,86.396),tray(r,2,.726,88.159,True),tray(r,3,-.972,85.827)])
