# SPDX-License-Identifier: GPL-3.0-or-later
"""Grass hummocks, worn shoulders and curled leaves on the lawn below the tower."""
from math import cos, sin, pi, tau
from random import Random
from mathutils import Matrix, Vector

import numpy as np
from kit import Shape, scene, d
from survey_parts import require, tree
from gallery_surface import Finish, PREFIX
from gallery_fittings import TAG, finish
from gallery_grass import BLADE, translucency, populate
from gallery_meadow import GRASS, PAVING, slope

Z = Vector((.0,.0,1.))
GROUP = '可隐藏·冬草与落叶'
TUFT = '草坪口冬草'
NOTE = 'V11 草坪沿线近景。草梢高度、密度和叶落轨迹按初冬状态估建。'
LEAVES = '石阶与汀步边的卷叶'


def straw():
    f = Finish('草坡斑驳冬色',(.244,.273,.071),.803)
    attr = f.node('Attribute')
    attr.attribute_name = BLADE
    h = attr.outputs['Fac']
    islands = f.node('NewGeometry').outputs['Random Per Island']
    fog = f.noise(.762,4.13,.677)
    knot = f.noise(6.13,3.24,.682)
    curds = f.add(f.mul(.38,knot),fog)
    green = f.mix((.059,.174,.013,1.),(.392,.623,.05,1.),islands,'MIX')
    ripe = f.mix((.178,.104,.031,1.),(.496,.403,.194,1.),islands,'MIX')
    edge = f.ramp(f.add(curds,f.mul(.216,islands)),.767,.988,.023,.922)
    tint = f.mix(green,ripe,edge,'MIX')
    stem = f.mix((.042,.073,.007,1.),tint,h,'MIX')
    colour = f.mix(stem,f.ramp(knot,.34,.761,.621,1.195))
    f.set('Base Color',colour)
    f.set('Specular IOR Level',.23)
    translucency(f,colour,.37)
    return f.ready()


def tussock(seed,n,extent,mat):
    rng = Random(18712+seed)
    u = rng.uniform
    vs,fs,weights = [],[],[]
    # Group a few blades on a common rhizome with the seedhead leaning
    # to one side. Alternate upright, matted and hooked ends.
    for j in range(n):
        if not j%5:
            dx,dy = u(-.49,.49)*extent,u(-.49,.49)*extent
            h = u(.071,.199)
            a = u(.0,tau)
        t = a+u(-2.153,2.153)
        x,y = cos(t),sin(t)
        base = u(.001,.015)
        ht = h*u(.535,1.13)
        turn = u(.0,.862)
        w = u(.0025,.00524)
        pitch = u(.158,1.102)
        i = len(vs)
        for r in (.0,.59,1.):
            distance = base+ht*pitch*(.38*r+.62*r*r)
            px,py = dx+x*distance,dy+y*distance
            z = ht*r*(1.-.767*turn*r*r)-.006
            if r<1.:
                v = t+u(-.45,.45)
                m = cos(v)*w*(1.-.39*r)
                l = sin(v)*w*(1.-.39*r)
                vs.extend(((px+l,py-m,z),(px-l,py+m,z+w*.674)))
                weights.extend((r,r))
            else:
                vs.append((px,py,z))
                weights.append(1.)
        fs.extend(((i,i+1,i+3,i+2),(i+2,i+3,i+4)))
    me = d.meshes.new(TAG+TUFT+'%02d'%seed)
    me.from_pydata(vs,[],fs)
    me.materials.append(mat)
    attr = me.attributes.new(BLADE,'FLOAT','POINT')
    attr.data.foreach_set('value',weights)
    require(not me.validate(verbose=False),'Winter tuft geometry')
    me.update()
    return me


def source():
    sc = scene('31')
    bank = tree([sc.objects[TAG+GRASS]],Matrix.Identity(4))
    slabs = tree([sc.objects[TAG+PAVING]],Matrix.Identity(4))
    return bank,slabs


def scatter(st,bank,slabs):
    rng = Random(16473)
    u = rng.uniform
    mat = straw()
    specimens,points = {},{}
    def put(p,n,border,factor):
        i = rng.randrange(11) if not border else rng.randrange(11,18)
        if i not in specimens:
            nblades = 31 if border else rng.randrange(318,446)
            specimens[i] = tussock(i,nblades,.086 if border else .285,mat)
        mesh = specimens[i]
        a = rng.randrange(4)*.5*pi+u(-.273,.273)
        m = Z.rotation_difference(n).to_matrix()@Matrix.Rotation(a,3,'Z')
        sx = u(.923,1.13)
        sy = u(.91,1.156)
        pt = (p,tuple(m.to_euler()),(sx,sy,max(.167,factor*u(.732,1.228))))
        points.setdefault(mesh,[]).append(pt)
    down = (0.,0.,-1.)
    def cover(x,y):
        return slabs.ray_cast((x,y,3.),down,3.02)[0] is not None
    xs,ys = np.meshgrid(np.arange(-113.,-66.6,.271),np.arange(62.28,88.7,.271))
    raster = np.random.default_rng(9321)
    xs += raster.uniform(-.042,.042,xs.shape)
    ys += raster.uniform(-.042,.042,ys.shape)
    zs,mask = slope(xs,ys)
    soft = ((zs>.167)&(mask<.946)) | ((zs>.064)&(mask>.31))
    # Old pavement meets the terrace on the eastern boundary. Let worn earth
    # show through instead of placing blades directly over the concrete.
    soft &= ~((xs>-74.5)&(ys<76.44))
    soft &= ~((xs<-102.)&(ys>77.73))
    for x,y,edge in zip(xs[soft],ys[soft],mask[soft]):
        hit,n,*_ = bank.ray_cast((x,y,3.),down,3.07)
        if hit is None or n.z<.61 or cover(x,y):
            continue
        roll = .46+.20*cos(x*1.943+sin(y*3.88))+.228*sin(x*3.701+y*2.164)
        rise = .65+.43*roll+.189*sin(x*7.493+.77*sin(y*4.12))
        if edge<.049:
            if x>-77.515 and x<-74.33 and y>81.75 and y<83.3:
                rise *= .114
            if rng.random()<min(.999,.945+.14*roll):
                put(hit,n,False,rise)
        else:
            for a in (-.09,.0,.09):
                for b in (-.09,.0,.09):
                    sx,sy = x+a+u(-.021,.021),y+b+u(-.021,.021)
                    if cover(sx,sy) or rng.random()<.24*edge:
                        continue
                    p,r,*_ = bank.ray_cast((sx,sy,3.),down,3.07)
                    if p is not None and r.z>.62:
                        put(p,r,True,rise*(1.-.51*edge))
    from gallery_orchard import WINTER
    for ox,oy,*_ in WINTER:
        for i in range(13):
            phi = i*tau/13
            t = u(.121,.249)
            x,y = ox+cos(phi)*t,oy+sin(phi)*t
            p,n,*_ = bank.ray_cast((x,y,3.),down,3.07)
            if p is not None and n.z>.675 and not cover(x,y):
                put(p,n,True,u(1.039,1.48))
    instance = d.node_groups[PREFIX+'顺坡种植短草']
    col = st.group(GROUP)
    for mesh,pts in points.items():
        populate(st,col,instance,mesh,pts)
        d.objects[st.objects[-1]]['HZ2_依据'] = NOTE


def falls(st,bank,slabs):
    # Same curled profile as the pond-side litter. Settle each one on its
    # local triangle including the visible lamina and raised petiole.
    from gallery_litter import Autumn
    from gallery_orchard import WINTER,EVERGREEN
    from gallery_meadow import BENCH
    rng = Random(11702)
    u = rng.uniform
    leaves = Autumn()
    count = 0
    def drop(x,y,dry=False,limit=False):
        nonlocal count
        v,n,*_ = bank.ray_cast((x,y,3.),(0.,0.,-1.),3.15)
        top,n2,*_ = slabs.ray_cast((x,y,3.),(0.,0.,-1.),3.08)
        gap = u(.004,.014) if dry else u(.008,.039)
        if top is not None and (v is None or v.z<top.z):
            if limit and rng.random()<.748:
                return
            v,n,gap = top,n2,.0016
        if v is None or v.z<.082 or n.z<.581:
            return
        mark = len(leaves.g.verts)
        leaves.leaf(0.,0.,0.,u(.047,.128),age=u(.011,.686))
        rot = Z.rotation_difference(n)
        vertices = leaves.g.verts
        for k in range(mark,len(vertices)):
            vertices[k] = tuple(v+n*gap+rot@Vector(vertices[k]))
        count += 1
    for (x,y,*_) in WINTER+EVERGREEN:
        for j in range(36):
            a = u(0.,tau)
            s = u(.128,1.883)
            drop(x+s*cos(a),y+s*sin(a),limit=True)
    for i in range(834):
        drop(u(-76.72,-74.465),u(81.963,83.23),True,True)
    for x,y,_,turn in BENCH:
        for i in range(68):
            side = rng.choice((-1.,1.))
            a,b = side*u(.386,.928),u(-.342,.406)
            drop(x+a*cos(turn)-b*sin(turn),y+a*sin(turn)+b*cos(turn),True,True)
    for x,y in ((-96.38,79.46),(-96.89,81.01),(-92.45,81.78),
                (-88.24,74.02),(-85.316,81.73),(-82.795,79.618)):
        for _ in range(145):
            drop(x+u(-1.052,1.006),y+u(-.678,.812),False,True)
    for i in range(585):
        x,y = u(-103.,-85.),u(68.083,76.133)
        drop(x,y,limit=True)
    ob = st.add(GROUP,LEAVES,leaves.g,(0.,0.,0.),note=NOTE)
    attr = ob.data.color_attributes.new(name='叶脉秋色',type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',np.asarray(leaves.colour,'f').ravel())
    ob['落叶数'] = count


def joints(st,slabs):
    # Locate the actual recessed bed with downward samples, including
    # random split blocks within each course. A low moss line with short tips.
    from gallery_meadow import lines,courses,lerp
    rng = Random(11837)
    u = rng.uniform
    g = Shape()
    mats = [finish('石缝芽'+str(i),c,.81) for i,c in enumerate((
        (.117,.144,.026),(.267,.309,.054),(.061,.109,.009),(.355,.266,.077)))]
    def thin(x,y,top):
        hit = slabs.ray_cast((x,y,top+.066),(0.,0.,-1.),.106)[0]
        if hit is None or hit.z>top-.012:
            return
        add = rng.choice(mats)
        for j in range(4):
            a = u(.0,tau)
            w = u(.002,.0067)
            t = u(.006,.029)
            p = Vector((x+u(-.009,.009),y+u(-.009,.009),hit.z-.002))
            q = p+Vector((t*cos(a),t*sin(a),u(.023,.046)))
            v = Vector((-sin(a),cos(a),0.))*w
            g.solid([tuple(p-v),tuple(p+v),tuple(q)],[(0,1,2)],add)
    for line in lines():
        for a,b,z,h,_ in courses(line):
            n = int(153.*u(.862,1.094))
            for i in range(n):
                t = (i+.3)/n
                if .367*sin(18.*t+z*96.)+rng.random()<.276:
                    continue
                side = lerp(*a,t)
                target = lerp(*b,t)
                m = u(-.023,.024)
                x,y = lerp(side,target,m)
                thin(x,y,z+(h-z)*m)
    st.add(GROUP,'汀步青苔与新芽',g,(0.,0.,0.),note=NOTE)


def install(st):
    bank,slabs = source()
    scatter(st,bank,slabs)
    falls(st,bank,slabs)
    joints(st,slabs)


def verify():
    sc = scene('31')
    clusters = [ob for ob in sc.objects if ob.name.startswith(TAG+TUFT)]
    require(len(clusters)==18,'Grass cluster sources')
    n = blades = 0
    for ob in clusters:
        require(list(ob.users_scene)==[sc] and ob.modifiers[0].type=='NODES','Grass instances')
        count = ob['丛数']
        require(ob['每丛叶片']*5+count==len(ob.data.vertices),'Growth points')
        n += count
        blades += count*ob['每丛叶片']
    require(n>7000 and blades>800000,'Winter turf distribution')
    leaves = sc.objects[TAG+LEAVES]['落叶数']
    require(leaves>1500 and len(sc.objects[TAG+'汀步青苔与新芽'].data.vertices)>3600,'Meadow edges')
    return dict(instances=n,blades=blades,leaves=leaves)
