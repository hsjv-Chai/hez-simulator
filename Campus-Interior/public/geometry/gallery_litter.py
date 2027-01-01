# SPDX-License-Identifier: GPL-3.0-or-later
"""Small seasonal details. Individually folded leaves on the stairs, path and berm."""
from math import sin,cos,pi,tau
from random import Random
from mathutils import Vector
from kit import Shape, material
from gallery_grass import translucency
from gallery_surface import PREFIX, Finish
from gallery_drive import width
from gallery_path import ROAD


def pigment():
    f = Finish('枯叶的色斑',(.431,.217,.057),.76)
    chroma = f.node('Attribute')
    chroma.attribute_name = '叶脉秋色'
    p = f.noise(76.,3.)
    grain = f.noise(231.,2.3)
    freckle = f.mul(f.ramp(grain,.654,.714,0.,1.),f.ramp(p,.45,.6,0.,1.))
    a = f.mix(chroma.outputs['Color'],f.ramp(p,.305,.65,.64,1.22))
    c = f.mix(a,(.059,.014,.005,1.),freckle,'MIX')
    f.set('Base Color',c)
    f.set('Specular IOR Level',.21)
    f.relief(grain,.00053,.57)
    translucency(f,c,.231)
    return f.ready()


class Autumn:
    def __init__(self):
        self.g = Shape()
        self.mat = pigment()
        self.vein = material(PREFIX+'细小叶梗',(.252,.141,.037),.81)
        self.rng = Random(603)
        self.colour = []

    def leaf(self,x,y,z,length,age=0.,a=None):
        rng,g = self.rng,self.g
        u = rng.uniform
        t = a if a is not None else u(-pi,pi)
        sx,sy = cos(t),sin(t)
        def p(q,w,h):
            return (x+q*sx-w*sy,y+q*sy+w*sx,z+h)
        wide = length*u(.151,.285)
        bend = u(-.084,.084)*length
        cup = u(.018,.149)*length
        start = u(.017,.098)*length
        lift = u(.004,.136)*length
        twist = u(-.083,.076)
        base = rng.choice([(.515,.212,.033),(.358,.143,.042),(.589,.346,.097),
                           (.705,.485,.192),(.487,.262,.068),(.198,.069,.022)])
        tone = tuple(k*u(.927,1.073)*(1.-age) for k in base)
        verts,fs,colors = [],[],[]
        for j in range(9):
            f = j/8
            q = length*(f-.456)
            vein = (f-.47)**2*(lift if f>.47 else start)*3.7
            b = bend*sin(pi*f)
            w = wide*(.021+.99*sin(pi*f)**.656)*(.84+.31*(1.-f))
            for k in (-1,-.523,0,.523,1):
                across = w*k*u(.907,1.078)
                rise = max(.00007,vein+cup*k*k+.84*twist*across+u(-.00061,.00069))
                verts.append(p(q,b+across,rise))
                value = u(.782,1.144) if k else 1.193
                colors.append(tuple(c*value for c in tone)+(1.,))
        for i in range(8):
            for k in range(4):
                a = i*5+k
                fs.extend(((a,a+5,a+6),(a,a+6,a+1)))
        g.solid(verts,fs,self.mat)
        self.colour.extend(colors)
        # Midrib meets a petiole just protruding from the wider end.
        m = len(g.verts)
        line = [p(-.641*length,bend*.18,start*.91)]+verts[2:37:5]
        for i,(a,b) in enumerate(zip(line,line[1:])):
            g.rod(a,b,length*(.009-.00064*i),self.vein,4)
        self.colour.extend([(.4,.14,.035,1.)]*(len(g.verts)-m))

    def finish(self,st):
        ob = st.add('可隐藏·落叶','风积枯叶与枝梗',self.g,
                    note='秋冬季相。叶片位置为按树脚、路缘与风积密度作的分布估计，不锁定某一天。')
        att = ob.data.color_attributes.new(name='叶脉秋色',type='FLOAT_COLOR',domain='POINT')
        att.data.foreach_set('color',[v for row in self.colour for v in row])
        return ob


def install(st,arc,bank,roots,shore,garden):
    rng = Random(247)
    u = rng.uniform
    leaves = Autumn()
    count = [0,0,0]
    loc = []

    def drop(x,y,kind='road',angle=None):
        if any(abs(x-a)<.061 and abs(y-b)<.055 for a,b in loc[-205:]):
            return
        size = u(.044,.095)
        if kind=='lawn':
            hit = bank.plant(x,y)
            if not hit:
                return
            p,h = hit[0],u(.012,.027)
            count[0] += 1
        elif kind=='kerb':
            p = bank.slab(x,y)[0]
            if not p or not .296<p.z<.307:
                return
            h = .0008
            count[1] += 1
        else:
            p = bank.road(x,y)[0]
            if not p or p.z<ROAD-.001:
                return
            other = bank.slab(x,y)[0]
            if other and other.z>ROAD+.027:
                return
            h = .00078
            count[2] += 1
        leaves.leaf(x,y,p.z+h,size,u(.05,.62 if kind!='road' else .207),angle)
        loc.append((x,y))

    for i,(x,y,z) in enumerate(roots):
        for j in range((76,33,14,124,39,25,29,13)[i]):
            a,b = rng.gauss(x,.735),rng.gauss(y,.794)
            if (x-a)**2+(y-b)**2>.057:
                drop(a,b,'lawn')
    # More leaves on the outside of the walkway; keep the middle passable.
    for j in range(167):
        s = u(15.,39.39)
        bound = width(s)
        mode = rng.random()
        t,kind = ((u(.019,.117),'kerb') if mode<.195 else (u(.17,.735),'lawn')
                  if mode<.496 else (-u(.023,.114),'road') if mode<.719
                  else (-u(.111,bound-.905),'road'))
        x,y,_ = arc.pos(s,bound+t,0.)
        drop(x,y,kind)
    for j in range(128):
        y = rng.triangular(103.34,112.9,111.889)
        x = -46.01-.182*(y-105.74)-.0063*(y-107.7)**2
        if j<43:
            drop(x+u(-.21,.187),y,'kerb' if j%3 else 'road')
        else:
            drop(x+3.24*rng.random()**1.7,y)
    for x,y in ((-47.253,113.82),(-47.191,113.733),(-46.18,114.44),
                (-46.08,114.079),(-46.504,114.19),(-46.194,113.985)):
        drop(x,y)
    # A few accumulations at the foot of the fork by the stepping stones.
    # Add these last: retain the seeded distribution on the original road.
    for cx,cy,count_here in ((-47.76,109.56,47),(-48.64,108.99,25),
                             (-47.17,110.51,53),(-48.17,108.96,21)):
        for j in range(count_here):
            x,y = rng.gauss(cx,.258),rng.gauss(cy,.264)
            if (x+48.39)**2+(y-109.67)**2<.069:
                continue
            if any(abs(x-a)<.072 and abs(y-b)<.06 for a,b in loc):
                continue
            drop(x,y,'lawn')
    # Wind collects dark old leaves under the seat, small fresh ones
    # amongst the lawn and in the joints. Fit the underside at the stem
    # and the tip, giving sloping patches a consistent point of contact.
    from gallery_trail import rows
    grid = rows()
    placed = set()
    on_lawn = on_stone = 0

    def scatter(x,y,r,limit=.115):
        nonlocal on_lawn,on_stone
        zone = (int(x*17),int(y*17))
        if zone in placed:
            return
        p = shore.slab(x,y)[0]
        patch = False
        if not p:
            p = shore.joints(x,y)[0]
        if not p:
            hit = shore.plant(x,y)
            if not hit:
                return
            p,n = hit
            if n.z<.848:
                return
            patch = True
        if p.z<limit or p.z>.538:
            return
        age = u(.206,.731) if patch else u(.345,.813)
        if patch:
            # The thatch lifts a few dry leaves above the soil.
            h = u(.006,.019)
            on_lawn += 1
        else:
            h = .00058
            on_stone += 1
        start = len(leaves.g.verts)
        leaves.leaf(x,y,p.z+h,r,age)
        if patch:
            for k in range(start,len(leaves.g.verts)):
                a,b,c = leaves.g.verts[k]
                leaves.g.verts[k] = (a,b,c-((a-x)*n.x+(b-y)*n.y)/n.z)
        placed.add(zone)

    for cx,cy,k,dx,dy in ((-73.774,114.601,51,.29,.553),
                            (-74.259,112.761,59,.327,.418),
                            (-73.361,115.673,42,.174,.472),
                            (-75.129,112.613,38,.613,.126),
                            (-74.404,113.542,24,.349,.296),
                            (-77.241,112.937,44,.61,.137),
                            (-76.742,121.796,29,.306,.688),
                            (-72.076,136.947,71,.594,.315),
                            (-71.271,136.79,41,.614,.509),
                            (-72.726,128.493,31,.382,.903)):
        for _ in range(k):
            scatter(rng.gauss(cx,dx),rng.gauss(cy,dy),u(.037,.097))
    for j,(p,q,z) in enumerate(grid):
        if j==7:
            continue
        for _ in range(rng.randrange(2,10)):
            t = u(-.121,1.071) if j%4 else u(-.07,.13)
            pt = p.lerp(q,t)
            scatter(pt.x+u(-.028,.028),pt.y+u(-.043,.045),u(.022,.077))
    for _ in range(448):
        x,y = u(-81.557,-75.719),u(118.76,130.34)
        scatter(x,y,u(.046,.081))
    verge = garden.autumn(leaves)
    leaves.finish(st)
    return dict(berm=count[0],kerb=count[1],walk=count[2],
                lakeside=on_lawn,flagstones=on_stone,verge=verge)
