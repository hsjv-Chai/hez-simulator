# SPDX-License-Identifier: GPL-3.0-or-later
"""Permanent sports-court frame. Five padded standards, asymmetric transverse arch and wall shoes."""
from math import sin, cos, pi, tau
from mathutils import Vector
from kit import Shape
from survey_parts import require
from international_parts import Face, mat
from international_link import LX

GROUP='北院·球场拱架'
SURFACE=.196
# Paired wide and low views establish the five bases and the offset end of the glass foyer.
A=(-169.936,119.052,5.079)
B=(-170.044,129.136,8.167)
C=(-174.688,129.136,5.812)
D=(-174.635,136.93,5.089)
E=(-168.809,136.906,5.031)
POSTS=(A,B,C,D,E)
WEST_TIP=(-176.110,129.136,4.514)
DIAGONAL_TIP=(-171.302,117.896,5.082)
SHOES=((LX-.112,119.134,6.883),(LX-.112,129.136,6.883),(LX-.112,139.559,6.883))
NOTE='依球场多角度影像复位。场上固定白架和蓝色柱套按现场保留，拱高、杆径、漆面及节点为拟合。'


def aged():
    m=mat('球场钢架旧漆',(.643,.585,.47),.558,.24,detail=84,variation=.197)
    t=m.node_tree
    if t.nodes.get('ib_paint'):
        return m
    p=t.nodes.new('ShaderNodeNewGeometry')
    p.location=(-1060,-476)
    mul=t.nodes.new('ShaderNodeVectorMath')
    mul.location=(-860,-476)
    mul.operation='MULTIPLY'
    mul.inputs[1].default_value=(4.7,4.7,.826)
    t.links.new(p.outputs['Position'],mul.inputs[0])
    oxide=t.nodes.new('ShaderNodeTexNoise')
    oxide.name='ib_paint'
    oxide.location=(-665,-486)
    oxide.inputs['Scale'].default_value=6.264
    oxide.inputs['Detail'].default_value=4.
    oxide.inputs['Roughness'].default_value=.78
    t.links.new(mul.outputs[0],oxide.inputs[0])
    ramp=t.nodes.new('ShaderNodeValToRGB')
    ramp.location=(-384,-505)
    ramp.color_ramp.elements[0].position=.253
    ramp.color_ramp.elements[0].color=(.109,.045,.017,1.)
    ramp.color_ramp.elements[1].position=.432
    ramp.color_ramp.elements[1].color=(1.,1.,1.,1.)
    ramp.color_ramp.elements.new(.366).color=(.326,.178,.093,1.)
    t.links.new(oxide.outputs['Fac'],ramp.inputs[0])
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    old=bs.inputs['Base Color'].links[0].from_socket
    mix=t.nodes.new('ShaderNodeMixRGB')
    mix.location=(-33,-265)
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=.96
    t.links.new(old,mix.inputs[1])
    t.links.new(ramp.outputs[0],mix.inputs[2])
    t.links.new(mix.outputs[0],bs.inputs['Base Color'])
    return m


def tube(g,path,r,finish,n=12):
    """Closed bent tube with continuous shading along an open centreline."""
    pts=list(map(Vector,path))
    vs,faces=[],[]
    u=(pts[1]-pts[0]).orthogonal().normalized()
    for i,p in enumerate(pts):
        t=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        v=t.cross(u).normalized()
        u=v.cross(t).normalized()
        for j in range(n):
            vs.append(tuple(p+r*(cos(tau*j/n)*u+sin(tau*j/n)*v)))
            if i:
                k=(i-1)*n+j
                a=(i-1)*n+(j+1)%n
                faces.append((k,a,a+n,k+n))
    k=n*(len(pts)-1)
    faces.extend((tuple(reversed(range(n))),tuple(range(k,k+n))))
    g.solid(vs,faces,finish,range(k))


def arch_height(x):
    # Cubic Hermite through observed end, two columns and east anchorage, in world metres.
    keys=((WEST_TIP[0],WEST_TIP[2],1.019),(C[0],C[2],.789),(B[0],B[2],.31),
          (-166.061,8.776,.0),(-162.324,8.299,-.288),(SHOES[1][0],SHOES[1][2],-.581))
    for (a,z,d),(b,Z,D) in zip(keys,keys[1:]):
        if x<b+.0001:
            t=(x-a)/(b-a)
            return z+(Z-z)*t*t*(3-2*t)+(b-a)*t*(1-t)*(d*(1-t)-D*t)
    raise ValueError(x)


def ladder(g,p,q,n,finish,drop=.529,sag=0.,r=.059):
    a,b=Vector(p),Vector(q)
    def at(t,below=0.):
        return a.lerp(b,t)-Vector((0,0,below+sag*4.*t*(1.-t)))
    if sag:
        for dz,rad in ((0.,r),(drop,r*.8)):
            tube(g,[at(j/28,dz) for j in range(29)],rad,finish)
    else:
        for dz,rad in ((0.,r),(drop,r*.8)):
            g.rod(at(0,dz),at(1,dz),rad,finish,12)
    for i in range(n):
        t=(i+.5)/n
        g.rod(at(t),at(t,drop),.019,finish,8)


def install(st,m):
    g,s,p,k=Shape(),Shape(),Shape(),Shape()
    paint=aged()
    rings=mat('缠束旧箍',(.139,.087,.041),.614,.183)
    blue=mat('孔蓝防撞包柱',(.006,.071,.115),.353,detail=28,variation=.194,stretch=(4.,2.7,.871))
    deep=mat('蓝色立柱包布',(.009,.058,.178),.456,detail=67,variation=.31)
    cyan=mat('蓝绿立柱包布',(.012,.163,.23),.383,detail=43,variation=.219)
    flake=mat('立柱氧化斑',(.221,.079,.024),.736,.124,detail=64)
    selvedge=mat('护套包边',(.016,.082,.167),.454)
    for i,(x,y,h) in enumerate(POSTS):
        sleeve=(blue,deep,cyan,cyan,deep)[i]
        radius=.084 if i!=1 else .093
        base=SURFACE+.004
        g.rod((x,y,base-.09),(x,y,h),radius,paint,20)
        g.rod((x,y,base),(x,y,base+.025),.146,m.iron,24)
        # Compliant vinyl sleeves with narrow rolled edges, cinching lines and longitudinal seams.
        top=base+(1.489,1.469,1.514,1.47,1.479)[i]
        change=.0034*(i%3)
        profile=((base,.127),(base+.03,.136),(base+.143,.139),(base+.265,.134),
                 (top-.305,.14),(top-.113,.135),(top-.031,.139),(top,.132))
        for (u,r),(v,R) in zip(profile,profile[1:]):
            p.rod((x,y,u),(x,y,v),r+change,sleeve,24,R+change)
        p.box(x+.036,y-.132,(base+top)/2,.027,.009,top-base,selvedge)
        # A gathering of the vinyl around the lower tie and flaking paint near the top.
        for j in range(6):
            v=.271+j*.036+.061*sin(j*2.198)
            phi=2.88*j
            arc=[(x+(.138+change)*cos(t*.129+phi),y+(.138+change)*sin(t*.129+phi),
                  base+v+.043*sin(t*.108+phi)) for t in range(18)]
            tube(p,arc,.0047,sleeve,5)
        for j in range(19):
            ang=j*2.378+i*.474
            a=radius+.0005
            z=top+.002+.064*(1+sin(j*2.4))
            g.rod((x+a*cos(ang),y+a*sin(ang),z),
                  (x+a*cos(ang+.05),y+a*sin(ang+.05),z+.013+.064*(.51+.49*sin(j))),
                  .0025+.002*(j%3),flake,5,.0004)
        for z in (base+.033,top-.029):
            p.rod((x,y,z),(x,y,z+.008),.139+change,selvedge,28)
        for j in range(4):
            a=tau*j/4
            u,v=x+.12*cos(a),y+.12*sin(a)
            g.rod((u,v,base+.012),(u,v,base+.042),.012,m.steel,6)
        for z in (h-.56,h-.05,2.981):
            g.rod((x,y,z),(x,y,z+.022),radius+.006,rings,18)
    st.add(GROUP,'场上五根白色圆管柱',g,note=NOTE)
    st.add(GROUP,'五根蓝色防撞柱套',p,note=NOTE)
    # The main arch crosses the paired beams. Both free ends can be seen in the oblique views.
    x0,x1=WEST_TIP[0],SHOES[1][0]
    xs=sorted({x0+(x1-x0)*i/54 for i in range(55)}|{C[0],B[0],-162.324})
    tube(s,[(x,129.136,arch_height(x)) for x in xs],.078,paint,18)
    for x,y,h in (B,C):
        require(abs(h-arch_height(x))<.001,'Court arch support')
    g=Shape()
    # Chords on the two boundaries, on the diagonal and between the middle standards.
    ladder(g,A,SHOES[0],15,paint)
    ladder(g,(C[0],C[1],5.083),A,13,paint)
    ladder(g,(C[0],C[1],5.083),D,9,paint)
    ladder(g,D,E,8,paint)
    ladder(g,E,SHOES[2],12,paint)
    ladder(g,A,B,11,paint,.611,.735,.067)
    ladder(g,E,B,10,paint,.527,.537,.067)
    s.rod(A,DIAGONAL_TIP,.082,paint,16)
    # Curved ties returning from the crown to the two side trusses.
    for left,right,t in ((A,SHOES[0],.677),(E,SHOES[2],.622)):
        p=Vector(left).lerp(Vector(right),t)
        q=Vector((-162.324,129.136,8.299))
        tube(s,[p.lerp(q,i/29)-Vector((0,0,.523*sin(pi*i/29))) for i in range(30)],.057,paint)
    f=Face('W',LX)
    for x,y,h in SHOES:
        if y!=SHOES[1][1]:
            f.box(k,y,.02,h-.228,.206,.051,.738,m.band)
        for level in (h,h-.529) if y!=SHOES[1][1] else (h,):
            f.box(k,y,.025,level,.477,.081,.19,m.band)
            f.rod(k,(y,.038,level),(y,.146,level),.077,paint,16)
            for du in (-.175,.175):
                f.rod(k,(y+du,.065,level),(y+du,.08,level),.019,m.iron,6)
    st.add(GROUP,'场地横拱与两侧弯撑',s,note=NOTE)
    st.add(GROUP,'双道横撑及腹杆',g,note=NOTE)
    st.add(GROUP,'连廊墙面锚座',k,note=NOTE)
