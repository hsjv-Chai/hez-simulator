# SPDX-License-Identifier: GPL-3.0-or-later
"""Folded stairs. Flight axis points from the corridor towards the daylight landing."""
from math import pi, cos, sin, ceil
from mathutils import Vector
from kit import Shape
from survey_parts import cuboid, beam, ball, transform, place
from ib_parts import B,C,lum,Face,text

# Origin is the first nosing, then angle, clear width, run, half landing, first side.
# The end wells are mirrored. The C stair turns under the projecting north window.
WELLS={
    '中梯':((-154.615,79.916),0.,3.455,3.216,1.842,-1,B),
    '南梯':((-146.039,62.961),pi/2,3.234,3.228,2.02,-1,B),
    '北梯':((-146.071,98.17),-pi/2,3.298,3.289,2.06,1,B),
    '窗梯':((-154.064,150.21),pi/2,3.988,3.769,2.356,1,C),
}


def turn(x,y,theta,u,v,h):
    return (x+u*cos(theta)-v*sin(theta),y+u*sin(theta)+v*cos(theta),h)


def curl(g,m,p,u,z,w=.067,h=.43):
    """An open diamond and paired volutes, repeated between every other pair of posts."""
    for s in (-1,1):
        xyz=[p(u+s*w*r,z+h*v) for r,v in ((.0,-.52),(.87,-.17),(1.,0),(.87,.17),(.0,.52))]
        for a,b in zip(xyz,xyz[1:]):
            g.rod(a,b,.0074,m.wrought,5)
        for k in (-1,1):
            prev=xyz[1 if k<0 else 3]
            for j in range(1,9):
                ang=pi*(.48+1.81*j/8)
                q=p(u+s*(.056+.034*cos(ang)),z+k*(.115-.039*sin(ang)))
                g.rod(prev,q,.0065,m.wrought,5)
                prev=q
    for side in (-1,1):
        a=p(u,z+side*.243)
        b=p(u,z+side*.271)
        g.rod(a,b,.018,m.wrought,8,r2=.008)


def iron(g,m,a,b,count,height=.946):
    x,y,z=a
    X,Y,Z=b
    def pt(t,h):
        return (x+t*(X-x),y+t*(Y-y),z+t*(Z-z)+h)
    for h,w,t,col in ((.162,.028,.033,m.wrought),(.812,.038,.041,m.wrought),
                       (height-.045,.039,.042,m.wrought),(height,.084,.048,m.handrail)):
        beam(g,pt(0,h),pt(1,h),w,t,col)
    g.rod(pt(0,height+.019),pt(1,height+.019),.032,m.handrail,10)
    for j in range(count+1):
        t=j/count
        side=.032 if j in (0,count) else .019
        beam(g,pt(t,.0),pt(t,height-.026),side,side,m.wrought)
        if j in (0,count):
            g.rod(pt(t,-.005),pt(t,.049),.034,m.wrought,8)
        if j<count:
            u=(j+.5)/count
            size=((X-x)**2+(Y-y)**2)**.5
            def project(off,h):
                return pt(u+off/size,h)
            curl(g,m,project,0.,.479,w=min(.068,.37*size/count))
            g.rod(pt(u,.156),pt(u,.246),.006,m.wrought,6)
            g.rod(pt(u,.703),pt(u,.821),.006,m.wrought,6)


def stepspec(name,offset=0.):
    """All tread centres and both cross landings also used for open-file contact tests."""
    (x,y),theta,w,L,P,start,levels=WELLS[name]
    for i,(z,Z) in enumerate(zip(levels,levels[1:])):
        n=round((Z-z)/.319)
        half=(z+Z)/2
        for j,side in enumerate((start,-start)):
            for k in range(n-1):
                u=L*(k+.5)/(n-1)
                H=z+(k+1)*(half-z)/n
                yield turn(x,y,theta,u,side*w*.25+offset,H if not j else Z-H+z)
        for side in (-.28,0,.28):
            yield turn(x,y,theta,L+P*.51+offset,w*side,half)
            yield turn(x,y,theta,-.672+offset,w*side,Z)


def flight(g,s,m,w,L,P,y,z,Z,side,n,band,wall_rail=True):
    """A sawtooth over a sloping reinforced soffit. Last rise meets a planar landing."""
    rise=(Z-z)/n
    going=L/(n-1)
    v=side*(w*.5-.025)
    low,high=sorted((side*.09,v))
    for i in range(n-1):
        x=i*going
        H=z+(i+1)*rise
        cuboid(g,x,low,H-rise-.137,x+going+.002,high,H-.021,m.cream)
        cuboid(g,x-.013,low-.002,H-.038,x+going,high+.002,H,m.ash)
        cuboid(g,x-.009,low,H-rise,x+.006,high,H-.036,m.ash)
        g.box(x+.01,y,H-.006,.047,high-low,.013,m.silver)
        for off in (.023,.034):
            g.box(x+off,y,H+.001,.003,high-low,.002,m.foot)
        cuboid(g,x-.004,v-.023,H-rise-.065,x+going+.002,v+.023,H+.087,m.foot)
    beam(g,(0,y,z-.153),(L,y,Z-rise-.153),high-low,.184,m.white)
    a=(0.,side*.114,z+rise*.68)
    b=(L,side*.114,Z-rise*.23)
    iron(s,m,a,b,n-1)
    if wall_rail:
        s.rod((0,v-side*.081,z+.936),(L,v-side*.081,Z+.827),.032,m.handrail,12)
        for j in range(5):
            x=(j+.15)*L/4.3
            t=z+.908+x*(Z-z-.109)/L
            s.rod((x,v-side*.084,t),(x,v+side*.076,t-.065),.009,m.steel,8)
    # The colour follows the ascent. Omit wall rails where there is only a stripe.
    beam(g,(0,v+side*.006,z+1.08),(L,v+side*.006,Z+1.08),.058,.164,band)


def install(st,m,name):
    (x,y),theta,w,L,P,start,levels=WELLS[name]
    basis=place(x,y,0.,theta)
    grp=name+'·折返与花铁'
    end=L+P
    for i,(z,Z) in enumerate(zip(levels,levels[1:])):
        g,s=Shape(),Shape()
        mid=(z+Z)*.5
        n=round((Z-z)/.319)
        band=m.stairband[i]
        for j,side in enumerate((start,-start)):
            y0=side*(w*.25+.033)
            first,last=(z,mid) if j==0 else (Z,mid)
            # Build an ascending run in its own basis, then rotate the return as a unit.
            if not j:
                flight(g,s,m,w,L,P,y0,first,last,side,n,band,name=='窗梯')
            else:
                f,k=Shape(),Shape()
                flight(f,k,m,w,L,P,-y0,last,first,-side,n,band,name=='窗梯')
                for src,dest in ((f,g),(k,s)):
                    transform(src,place(L,0,0,pi))
                    offset=len(dest.verts)
                    lookup=[]
                    for mat in src.mats:
                        if mat not in dest.mats:
                            dest.mats.append(mat)
                        lookup.append(dest.mats.index(mat))
                    dest.verts.extend(src.verts)
                    dest.faces.extend(tuple(offset+v for v in face) for face in src.faces)
                    dest.indices.extend(lookup[idx] for idx in src.indices)
                    dest.smooth.extend(src.smooth)
        cuboid(g,L-.015,-w/2,mid-.213,end,w/2,mid-.032,m.white)
        cuboid(g,L-.019,-w/2,mid-.032,end,w/2,mid,m.speck)
        for side in (-1,1):
            v=side*(w*.5-.011)

            # The landing extends east at the two end wells. The stripe stops at the
            # corner rather than projecting across the guard and into the window.
            extended=(name=='北梯' and side==1) or (name=='南梯' and side==-1)
            if not extended:
                g.box((L+end)/2,v,mid+.054,P,.032,.108,m.foot)
                g.box(L+P*.5,v,mid+1.077,P,.023,.171,band)
            if name in ('南梯','北梯'):
                run=.837 if name=='南梯' else .737
                if side==start:
                    g.box(-run/2,v,z+1.077,run,.021,.171,band)
                # Behind the first tread the opposing flight arrives two half-storeys up.
                if side!=start:
                    g.box(-run/2,v,Z+1.077,run,.021,.171,band)
        s.rod((L,-.114,mid+.962),(L,.114,mid+.962),.039,m.handrail,12)
        if name in ('北梯','南梯'):
            dy=1 if name=='北梯' else -1
            edge=4.27 if dy==1 else 3.117
            a,b=sorted((dy*w*.5,dy*edge))
            cuboid(g,L,a,mid-.213,end,b,mid-.032,m.white)
            cuboid(g,L,a,mid-.032,end,b,mid,m.speck)
            iron(s,m,(L+.196,a,mid),(L+.196,b,mid),max(4,round((b-a)/.241)))
        if name=='窗梯':
            iron(s,m,(end-.257,-w*.42,mid),(end-.257,w*.42,mid),14)
            g.box(L+.233,-w*.5+.033,mid+1.627,.377,.079,.369,m.iron)
            for dt in (.071,.106):
                g.rod((L+dt,-w/2+.037,mid+1.745),(L+dt,-w/2+.037,mid+2.43),.012,m.band)
        if i==len(levels)-2:
            # Guard the open half of the top landing, leaving the returning flight clear.
            iron(s,m,(-.037,start*.126,Z),(-.037,start*(w*.5-.028),Z),7)
        tag=name+str(i)+'–'+str(i+1)
        st.add(grp,tag+'·踏步与平台',transform(g,basis),
               note='折返方向与梯窗依画面；以两层完成面等分，逐级数和进深仍为估计。')
        st.add(grp,tag+'·卷花铁与木扶手',transform(s,basis))
        lum(st,tag,turn(x,y,theta,L+.26,0,mid+2.492),23,1.26)
