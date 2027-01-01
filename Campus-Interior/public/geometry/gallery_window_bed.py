# SPDX-License-Identifier: GPL-3.0-or-later
"""Small run of grass and fluted planter beside the classroom steps."""
from math import sin, cos, tau
from random import Random

from kit import Shape, material, scene
from gallery_return import CAP, START, WIDTH, TOE, world, slope
from gallery_surface import PREFIX, stone
from survey_parts import ball


def grade(s,t,low,foot):
    # Meet the long rectangular stones and hide the soil below the cheeks.
    # Ease the new grade down to the old lawn well before the tree roots.
    h = slope(s,low,foot)-.018
    u = min(1.,max(0.,(t-WIDTH-.42)/4.35))
    v = min(1.,max(0.,(s-1.61)/2.55))
    w = max(0.,min(1.,(s-TOE+2.33)/2.31))
    return .034+(h-.034)*w*(1.-u*u*(3.-2.*u)*(.93-.20*v))


def field(g,low,foot,rng):
    earth = material(PREFIX+'短草与裸土',(.048,.134,.029),.91)
    tones = [material(PREFIX+'窗边短叶'+str(i),rgb,.81) for i,rgb in enumerate(
        ((.132,.234,.052),(.111,.193,.041),(.174,.263,.062),(.218,.261,.071)))]
    xs = [TOE-2.33,TOE-1.4,TOE-.56,TOE,TOE+.93,START-.81,START-.281,
          START+.325,START+1.02,START+1.82,START+2.52,4.985]
    ts = [WIDTH-.11,WIDTH,WIDTH+.42,2.795,3.514,4.391,5.188,6.075,6.756,7.945]
    v = [world(s,t,grade(s,t,low,foot) if t<7.9 else -.06) for s in xs for t in ts]
    # Soil has volume at its thin edges. Keep non-planar cells triangulated.
    n,m = len(v),len(ts)
    f = []
    for i in range(len(xs)-1):
        for j in range(m-1):
            a = i*m+j
            f.extend(((a,a+1,a+m),(a+1,a+m+1,a+m)))
    rim = list(range(m))+list(range(2*m-1,n,m))+list(range(n-2,n-m-1,-1))
    rim += list(range(n-2*m,0,-m))
    fs = f+[tuple(k+n for k in face[::-1]) for face in f]
    fs.extend((b,a,a+n,b+n) for a,b in zip(rim,rim[1:]+rim[:1]))
    g.solid(v+[(x,y,-.108) for x,y,z in v],fs,earth,range(len(f)))
    for _ in range(1540):
        s = rng.uniform(TOE+.029,4.36)
        t = rng.uniform(WIDTH+.008 if s<START-.84 else WIDTH+CAP+.052,5.48)
        if s>3.51 and t<4.21:
            continue
        z = grade(s,t,low,foot)
        if z<.125:
            continue
        m = rng.choice(tones)
        for _ in range(3):
            a = rng.uniform(0.,tau)
            h = rng.uniform(.026,.067)
            b = rng.uniform(.0022,.0046)
            r = rng.uniform(.014,.037)
            u,w = sin(a),cos(a)
            p = [world(s+i*r*u+j*b*w,t+i*r*w-j*b*u,z+dz)
                 for i,j,dz in ((.0,-1,-.012),(.0,1,-.012),(.0,0,.001),
                                (.4,-.8,.60*h),(.4,.8,.60*h),(.38,0,.64*h),(1,0,h))]
            g.solid(p,[(0,2,5,3),(2,1,4,5),(3,5,6),(5,4,6),
                       (0,3,4,1),(3,6,4),(0,1,2)],m)


def urn(g,s,t,base,clay):
    # Revolved flutes with a scalloped edge and a recessed soil bed.
    ring = [(0,.194,0),(.019,.194,0),(.025,.184,0),(.045,.174,.007),
            (.112,.139,.008),(.136,.139,0),(.143,.149,0),(.161,.147,0),
            (.170,.163,0),(.188,.189,.006),(.231,.232,.009),(.273,.278,.012),
            (.335,.322,.013),(.379,.344,.014),(.396,.363,.014),(.414,.362,.015),
            (.420,.349,.015),(.416,.328,.014),(.402,.32,.013),(.378,.319,.012),
            (.334,.293,.009),(.277,.247,.006),(.247,.191,.0)]
    faces,verts = [],[]
    n = 120
    for j,(z,r,a) in enumerate(ring):
        for k in range(n):
            angle = k*tau/n
            lobe = cos(20*angle)
            u = r+a*lobe
            h = base+z+(.016*lobe if 14<=j<=18 else .004*lobe if j in (13,19) else 0)
            verts.append(world(s+u*cos(angle),t-u*sin(angle),h))
            if j:
                p=(j-1)*n+k
                q=(j-1)*n+(k+1)%n
                faces.append((p,q,q+n,p+n))
    last = len(verts)
    g.solid(verts,faces+[tuple(range(n-1,-1,-1)),tuple(range(last-n,last))],
            clay,range(len(faces)))


def flowers(g,s,t,base,rng):
    import mathutils
    green = [material(PREFIX+'盆花叶'+str(i),c,.57) for i,c in enumerate(
             ((.032,.124,.048),(.055,.183,.045),(.107,.235,.041)))]
    shades = [material(PREFIX+'盆花瓣'+str(i),c,.70) for i,c in enumerate(
             ((.525,.082,.118),(.752,.179,.256),(.557,.231,.177)))]
    stem = material(PREFIX+'盆花花托',(.173,.284,.073),.65)
    heart = material(PREFIX+'盆花蕊',(.674,.399,.079),.76)
    soil = material(PREFIX+'盆土',(.065,.039,.022),.96)
    g.rod(world(s,t,base+.266),world(s,t,base+.37),.226,soil,56,.317)
    for i in range(52):
        theta = 2.40*i
        r = .295*(i/52)**.5
        x,y = s+r*sin(theta),t+r*cos(theta)
        z = base+.503+rng.uniform(-.048,.034)-.226*r
        g.rod(world(x,y,base+.352),world(x,y,z),.0027,green[0],6,.0019)
        for j in range(4):
            a = theta+j*1.88
            p = mathutils.Vector(world(x,y,z-.064+j*.014))
            u = mathutils.Vector((cos(a),sin(a),.48))*rng.uniform(.056,.086)
            w = mathutils.Vector((-sin(a),cos(a),0))*rng.uniform(.014,.022)
            bump = mathutils.Vector((0.,0.,.014))
            c = p+u*.55+bump
            g.solid([tuple(q) for q in (p,c-w,c+w,p+u,c+bump*.33,c-bump*.37)],
                    [(0,1,4),(1,3,4),(3,2,4),(2,0,4),(0,5,1),(1,5,3),(3,5,2),(2,5,0)],
                    rng.choice(green))
        if i%4:
            continue
        root = z+.061
        g.rod(world(x,y,z),world(x,y,root),.0017,stem,7)
        tint = rng.choice(shades)
        for j in range(5):
            a = theta+j*tau/5
            p = world(x+.013*cos(a),y+.013*sin(a),root+rng.uniform(.001,.006))
            ball(g,*p,.0118,.0112,.0053,tint,7,4)
        ball(g,*world(x,y,root+.006),.007,.007,.008,heart,8,5)


def plant(st,end,low,foot):
    rng = Random(5509)
    g=Shape()
    field(g,low,foot,rng)
    st.add('绿缘','窗下石路草坡',g,note='石路右侧草坪接主楼侧墙，土坡在两端旧地形之间插值。')
    g=Shape()
    clay=stone('院沿白陶',(.735,.603,.406),1.26,.057,.0005)
    base=1.7328
    for u,v in ((end+1.706,.752),(end+2.637,.786)):
        urn(g,u,v,base,clay)
        flowers(g,u,v,base,rng)
    st.add('绿缘','窗上平台花口白盆',g,note='平台上两只浅色花边盆，足部竖棱、花沿、绿叶与小花为可调近似。')
