# SPDX-License-Identifier: GPL-3.0-or-later
"""The mobile pots on the garden side. Stand only on the extant campus apron."""
from math import sin,cos,tau
from random import Random
from mathutils import Vector,Matrix
from kit import d,Shape,scene,activate,bpy
from survey_parts import Study,require
from gallery_finish import finish

PAD='入口硬地与楼前小径'
NOTE='照片中可见廊外一排盆景。根据羽状叶暂用苏铁，试放在仲云楼南廊外。数量、品种、尺度与位置待核实。可单盆移动或整组隐藏。'
Z=Vector((0,0,1))
GROUP='廊外可移动盆景'
ROW=(-8.54,-7.326,-6.084,-4.829,-3.614,-2.36,-1.114,.13)
def surface(o,x,y):
    mw=o.matrix_world
    inv=mw.inverted()
    down=inv.to_3x3() @ (-Z)
    ok,pt,_,_=o.ray_cast(inv@Vector((x,y,.37)),down.normalized(),distance=.53*down.length)
    require(ok,('Missing pavement',x,y,o.name))
    return (mw@pt).z

def turn(g,sections,m,segments=32,ring=False):
    # Revolved profile with a foot ring, rolled lip and inner wall.
    pts=[];faces=[]
    n=segments
    for j,(r,z) in enumerate(sections):
        for i in range(n):
            a=tau*i/n
            pts.append((r*cos(a),r*sin(a),z))
            if not j:continue
            a,b=(j-1)*n+i,(j-1)*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    if ring:
        k=len(pts)-n
        for i in range(n):
            j=(i+1)%n
            faces.append((k+i,k+j,j,i))
        g.solid(pts,faces,m,range(len(faces)))
    else:g.solid(pts,faces+[tuple(reversed(range(n))),tuple(range(len(pts)-n,len(pts)))],m,range(len(faces)))

def spear(g,a,b,v,w,mt):
    # A narrow, V-folded pinnule has a midrib, a paler ridge and a tapered tip.
    along=b-a
    n=along.normalized().cross(v).normalized()
    t=n.cross(along.normalized())
    u=a+.44*along+n*.007
    g.solid([a,b,u+n*.00115,u+t*w,u-n*.00082,u-t*w],
            [(0,2,3),(0,3,4),(0,4,5),(0,5,2),(1,3,2),(1,4,3),(1,5,4),(1,2,5)],mt)

def growing(seed,materials):
    bowl,band,soil,stem,greens=materials
    rng=Random(seed)
    g=Shape()
    turn(g,[(.154,0),(.154,.032),(.146,.047),(.171,.077),(.228,.166),(.263,.293),
            (.277,.348),(.299,.358),(.304,.384),(.298,.400),(.263,.399),(.254,.384),(.246,.32)],bowl[seed%3])
    for h,w in ((.344,.278),(.372,.305),(.047,.151)):
        turn(g,[(w-.006,h-.007),(w+.002,h-.004),(w+.002,h+.004),(w-.006,h+.007)],band,ring=True)
    g.rod((0,0,.342),(0,0,.364),.259,soil,30,.257)
    top=rng.uniform(.612,.745)
    g.rod((0,0,.351),(0,0,top),.082,stem,12,.061)
    for j in range(34):
        a=j*2.399
        u=Vector((cos(a),sin(a),0))
        p=Z*(.38+(top-.38)*j/34)+u*.062
        g.rod(p,p+u*.027+.025*Z,.020,stem,5,.011)
    for k in range(21):
        # Young inner leaves unfold vertically. Weathered outer leaves turn down.
        growth=(k+.57)/21
        angle=2.39996*k+rng.uniform(-.108,.108)
        u=Vector((cos(angle),sin(angle),0));v=Z.cross(u)
        reach=(.288+.389*growth)*rng.uniform(.89,1.05)
        rise=(.698-.53*growth)*rng.uniform(.81,1.09)
        leaf=greens[min(4,int(5*(1-growth)+rng.uniform(-.49,.43)))]
        def mid(t):
            return (u*(.023+reach*(t**1.218))+
                    Z*(top-.048*growth+t*(rise+.29)-(.225+.32*growth)*(t*t)))
        for j in range(8):
            g.rod(mid(j/8),mid((j+1)/8),.0053-.00053*j,leaf,5,.0053-.00053*(j+1))
        for j in range(21):
            for side in (-1,1):
                t=.177+.038*j+side*.0035
                p=mid(t)
                f=(mid(t+.032)-p).normalized()
                length=(.118+.043*growth)*(.205+.795*sin(t*3.14159)**.67)
                b=p+(side*v*.73+f*(.43+.49*t)+Z*(.06-.076*growth))*length*rng.uniform(.88,1.07)
                spear(g,p,b,f,.0102-.0033*t,leaf)
    return g

def install(full):
    if not full:return {}
    sc=activate('31')
    pad=sc.objects[PAD]
    st=Study(None,'J6·',Matrix.Identity(4),True,NOTE)
    bowl=[finish('陶盆 '+str(j+1),rgb,.43,.08,wear='clay',coat=.21)
          for j,rgb in enumerate([(.166,.079,.048),(.104,.089,.070),(.21,.145,.084)])]
    band=finish('盆口釉边',(.257,.188,.124),.333,.16,wear='stone',coat=.22)
    soil=finish('盆土',(.068,.046,.027),.97,wear='stone')
    stem=finish('褐鳞',(.152,.074,.028),.67,wear='wood')
    leaves=[finish('羽叶 '+str(j+1),rgb,.348,.011,coat=.15)for j,rgb in
            enumerate([(.026,.080,.032),(.043,.137,.035),(.079,.202,.054),(.14,.31,.063),(.28,.43,.076)])]
    variants=[]
    for j,x in enumerate(ROW):
        y=77.87+.052*cos(j*2.58)
        z=surface(pad,x,y)
        name='盆栽 '+str(j+1).zfill(2)
        if j<3:
            g=growing(419+j,(bowl,band,soil,stem,leaves))
            ob=st.add(GROUP,name,g,(0,0,0))
            variants.append(ob)
        else:
            ob=variants[(j+1)%3].copy();ob.name=st.key+name
            st.group(GROUP).objects.link(ob)
            st.objects.append(ob.name)
        ob.location=(x,y,z)
        ob.rotation_euler.z=j*2.32+.14
        k=(.967,1.067,.971,1.15,1.036,1.095,1.023,1.104)[j]
        ob.scale=(k,k,k)
    for n in ('24','25'):
        if PAD in scene(n).objects:scene(n).collection.children.link(st.group(GROUP))
    bpy.context.view_layer.update()
    return dict(objects=st.objects,placement=NOTE)

def check(full,data):
    if not full:
        require(not data,'Only place pots above actual pavement')
        return 0
    s=activate('31')
    pad=s.objects[PAD]
    for x,label in zip(ROW,data['objects'],strict=True):
        ob=s.objects[label]
        require(abs(ob.location.x-x)<.001 and not ob.hide_render,label)
        for j in range(8):
            a=tau*j/8
            h=surface(pad,x+.14*cos(a),ob.location.y+.14*sin(a))
            require(abs(h-ob.location.z)<.002,('Pot off pavement',label))
        require(all(PAD in q.objects for q in ob.users_scene),('No paving',label))
    return len(ROW)
