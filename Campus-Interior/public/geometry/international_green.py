# SPDX-License-Identifier: GPL-3.0-or-later
"""Shrubs and palms local to the international wing. Reuse the campus trees for large crowns."""
from math import tau, sin, cos, ceil, sqrt
from mathutils import Vector
from random import Random
from survey_parts import ball, cuboid
from international_parts import mat
from international_bamboo import blade


def palette(m):
    def paint(label,a):
        return [mat(label+str(i),tuple(x*b for x in a),.75,detail=41,variation=.46)
                for i,b in enumerate((.55,.81,1.11,1.43))]
    m.leaf=paint('绿篱深叶',(.055,.121,.043))
    m.lime=paint('黄杨新叶',(.109,.185,.043))
    m.wine=paint('紫叶',(.132,.036,.033))
    m.shoot=paint('石楠梢',(.264,.074,.043))
    m.grass=paint('沿阶草',(.12,.183,.044))
    m.dry=paint('下垂枯叶',(.162,.083,.037))
    m.bark=mat('棕榈毛干',(.086,.046,.026),.85,detail=31,variation=.63,stretch=(1.1,1.1,.36))
    m.bud=mat('棕榈维管束',(.127,.081,.04),.84,detail=45,variation=.53)


def shrub(g,m,rng,x,y,z,a,b,h,ink=None,red=0.,density=1.,flat=.79):
    """Rounded clipped plants. Several irregular lobes with folded, two-sided sprays at the surface."""
    colours=ink or m.leaf
    free=flat>.61
    if free:
        ball(g,x,y,z+.468*h,a*.666,b*.666,h*.326,colours[0],11,6,flat)
        # Bare branch ends and low shadow underneath free-standing bushes.
        for i in range(4):
            t=2.398*i+x
            root=(x+a*.22*cos(t),y+b*.24*sin(t),z-.015)
            top=(x+a*.62*cos(t+.188),y+b*.59*sin(t+.188),z+h*.458)
            g.rod(root,top,.019,m.bark,6,.01)
    else:
        ball(g,x,y,z+.446*h,a*.872,b*.855,h*.436,colours[0],11,6,flat)
    patches=max(13,round(77*(a*b+h*(a+b)*.66)*density))
    def unit(t):
        return abs(t)**flat*(1 if t>=0 else -1)
    for j in range(patches):
        phi=j*2.39996+rng.uniform(-.201,.201)
        t=rng.uniform(-.625,1.)
        if free:
            t=.996-1.932*(j+.405+.17*t)/patches
        d=sqrt(1.-t*t)
        u,v,k=unit(cos(phi)*d),unit(sin(phi)*d),unit(t)
        size=rng.uniform(.069,.139)*min(1.,max(.52,h*1.32))
        p=Vector((x+.922*a*u,y+.922*b*v,z+h*(.49+.447*k)))
        if free:
            size*=1.14
            # Small overlapping inner sprays break up the coarse ellipsoid in close views.
            side=Vector((-sin(phi),cos(phi),.17))*size
            out=Vector((u,v,k)).normalized()*size
            root=p-.801*out
            top=root+Vector((0,0,size*.773))
            for offset in (-.623,.526):
                tip=p+offset*side+.11*out
                g.solid([tuple(root-side*.327),tuple(top),tuple(tip),tuple(root+side*.353)],
                        [(0,1,2),(0,2,3)],colours[j%2])
        tone=colours if rng.random()>=red else m.shoot
        for q in range(13):
            angle=phi+rng.uniform(-2.85,2.85)
            t=rng.uniform(-.55,1.31)
            root=p+Vector((t*size*cos(angle),t*size*sin(angle),size*rng.uniform(-.425,.601)))
            length=size*rng.uniform(.592,1.158)
            v=Vector((cos(angle),sin(angle),rng.uniform(-.485,1.19)))*length
            across=Vector((-sin(angle),cos(angle),rng.uniform(-.43,.43)))*length*rng.uniform(.214,.412)
            if free:
                across*=1.22
            mid=root+.519*v+Vector((0,0,.021))
            g.solid([tuple(root),tuple(mid-across),tuple(root+v),tuple(mid+across)],
                    [(0,1,2),(2,3,0)],tone[rng.choice((0,1,1,2,2,3))])


def hedge(g,m,rng,x,y,X,Y,z,h,ink=None,red=0.):
    """A continuous narrow hedge, clipped on all sides. Keep openings in line with side entrances."""
    long=X-x>=Y-y
    length,width=(X-x,Y-y) if long else (Y-y,X-x)
    n=max(1,ceil(length/1.29))
    colours=ink or m.leaf
    cuboid(g,x+.192,y+.192,z+.146,X-.192,Y-.192,z+h-.286,colours[0])
    for i in range(n):
        u=(i+.5)/n if long else .5
        v=.5 if long else (i+.5)/n
        a=.58*length/n
        b=.491*width
        if not long:
            a,b=b,a
        shrub(g,m,rng,x+u*(X-x),y+v*(Y-y),z,a,b,h*rng.uniform(.961,1.062),colours,
              red,.688,.446)
    # Individual leaves on the face planes. A rounded bush inside a rectangular bed alone
    # leaves bare, solid areas between adjacent crowns at standing eye height.
    outside=Random(int(73189*x+4127*y))
    base=z+.197
    top=z+h-.082
    if top-base<.24:
        return
    for a,b,X1,Y1 in ((x,y,X,y),(X,y,X,Y),(X,Y,x,Y),(x,Y,x,y)):
        along=Vector((X1-a,Y1-b,0.))
        norm=Vector((along.y,-along.x,0.)).normalized()
        axis=along.normalized()
        up=Vector((0,0,1.))
        nx=ceil(along.length*18.)
        nz=ceil((top-base)*19.)
        for i in range(nx):
            freq=i*.378
            lip=.026*sin(freq)+.017*sin(i*.829)
            for j in range(nz):
                u=(i+outside.random())/nx
                v=(j+outside.random())/nz
                inset=.104*(1.-v)**5+.083*(v**8)+.071*(2.*u-1.)**12
                inset+=.072-lip+outside.uniform(-.046,.038)
                p=Vector((a,b,base+(top-base)*v))+u*along-norm*inset
                ang=outside.uniform(-2.08,1.58)
                extent=outside.uniform(.069,.138)
                side=extent*outside.uniform(.198,.351)
                spine=(axis*sin(ang)+up*cos(ang)+norm*outside.uniform(.277,.984))*extent
                cross=(axis*cos(ang)-up*sin(ang))*side
                mid=p+spine*.483+norm*.016
                tone=m.shoot if outside.random()<red*.42 else colours
                col=tone[outside.choice((0,1,1,1,2,2,3))]
                g.solid([tuple(p),tuple(mid+cross),tuple(p+spine),tuple(mid-cross)],
                        [(0,1,2),(0,2,3)],col)


def tuft(g,m,rng,x,y,z,scale=1.,colours=None):
    colours=colours or m.grass
    for j in range(17):
        phi=rng.uniform(0,tau)
        v=rng.uniform(.09,.243)*scale
        c,d=cos(phi),sin(phi)
        p=Vector((x+c*.043*scale,y+d*.043*scale,z-.022))
        blade(g,p,(c*v,d*v,rng.uniform(.086,.21)*scale),rng.uniform(.015,.033)*scale,
              rng.choice(colours),rng.uniform(.103,.222)*scale,rng.uniform(-.18,.18))


def palm(g,m,rng,x,y,z,height):
    """Windmill palm, tapered trunk with staggered leaf bases and pleated radial fans."""
    base=z
    def at(h):
        t=(h-base)/height
        return Vector((x+.073*sin(t*3.8),y-.111*t,h))
    for i in range(46):
        a=z+i*height/46
        b=z+(i+1)*height/46
        r=.124+.017*sin(i*1.53)+.021*i/46
        g.rod(at(a),at(b),r,m.bark,12,r+.012)
        for j in range(3):
            p=2.0944*j+i*.618
            q=at(a)+Vector((cos(p),sin(p),0))*r*.925
            g.rod(q,q+Vector((.049*cos(p),.051*sin(p),.12)),.037,m.bud,5,.016)
    for i in range(36):
        phi=i*2.3999+rng.uniform(-.123,.123)
        dark=i<10
        theta=(-1.217+i*.063) if dark else (-.548+(i-10)*.0775)
        u=Vector((cos(phi),sin(phi),0))
        w=Vector((-sin(phi),cos(phi),0))
        d=u*cos(theta)+Vector((0,0,sin(theta)))
        up=-u*sin(theta)+Vector((0,0,cos(theta)))
        p=at(z+height+i*.014-.437)
        a=rng.uniform(.504,.86)*(.65 if dark else 1.)
        b=rng.uniform(.731,1.09)
        q=p+a*d
        ink=m.dry if dark else (m.lime if i>28 else m.leaf)
        g.rod(p,q,.017 if dark else .022,m.bud if dark else ink[0],6,.012)
        def split(t):
            return (d*cos(t)+w*sin(t))*b
        n=20
        spread=rng.uniform(.958,1.232)
        for j in range(n):
            alpha=(2*j/n-1)*spread
            a=split(alpha)
            c=split(alpha+2*spread/n)
            mid=(a+c)*.497
            tip=q+mid*rng.uniform(.885,1.094)-Vector((0,0,rng.uniform(.155,.391)))
            pts=[q,q+a*.518,q+mid*.582+up*.041,q+c*.518,q+a*.792+mid*.02-Vector((0,0,.051)),
                 q+c*.792+mid*.02-Vector((0,0,.051)),tip]
            g.solid([tuple(v) for v in pts],[(0,1,2),(0,2,3),(1,4,2),(3,2,5),(2,4,6),(2,6,5)],
                    rng.choice(ink))


def litter(g,m,rng,x,y,X,Y,z,n):
    for j in range(n):
        p=Vector((rng.uniform(x,X),rng.uniform(y,Y),z+.0013+rng.random()*.002))
        phi=rng.uniform(0,tau)
        length=rng.uniform(.036,.127)
        v=Vector((cos(phi),sin(phi),.024))*length
        side=Vector((-sin(phi),cos(phi),.034))*length*.219
        mid=p+.441*v+Vector((0,0,.005))
        g.solid([tuple(p),tuple(mid-side),tuple(p+v),tuple(mid+side)],[(0,1,2),(0,2,3)],
                rng.choice(m.dry+m.lime[1:3]))
