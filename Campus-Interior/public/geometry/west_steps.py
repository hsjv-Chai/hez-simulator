# SPDX-License-Identifier: GPL-3.0-or-later
"""V11. Keep all eight western courses and the curved garden tie in place.

The turn in V11 does not give a reliable independent survey datum. Distances
on each course come from its 75-point plan. Joints follow portico normals.
The radii, overhang, stone colours and arrangement of flower pots are fits.
"""
from math import hypot, sqrt
from random import Random
from bisect import bisect_right

import bmesh
from mathutils import Matrix, Vector
from kit import Shape, scene
from survey_parts import clone, cut_components, require, section, tree
from gallery_surface import stone
from gallery_fittings import TAG

WEST = '门廊西阶 · 弧形踏步与草间铺石'
PALM = '门厅外侧盆栽 · 棕榈'
KEEP = TAG+'西阶弧形原台基'
GROUP = '门廊西阶与柱前花器'
NOSES = '西阶八道磨圆压边'
RISERS = '西阶弧向花岗石立板'
FOOT = '西阶沿弧石脚与低缝'
PAVING = '西阶草间错缝条石'
NOTE = ('V11 44.13、64.33、65.16、66.76 秒。沿用原八级弧阶底边和全部标高，'
        '最高一级的六个缝位约束沿弧分石，压边、石脚和草缝按画面拟合。平台转角与柱墙位置不变。')
R = sqrt(.5)
N, PITCH, BODY, FLAGS = 8, 976, 7808, 8632
EDGES = (0,*range(76,2,-1))


def xy(a,b):
    return (a-b)*R,(a+b)*R


def world(a,b,z):
    return (*xy(a,b),z)


def ab(p):
    x,y,z = p
    return ((x+y)*R,(y-x)*R,z)


def vertices(ob,basis):
    # After reload only the active 31 has an evaluated parent chain. Read
    # both mesh buffers in the same frame after comparing local transforms.
    require(ob.parent==basis.parent and ob.matrix_basis==basis.matrix_basis and
            ob.matrix_parent_inverse==basis.matrix_parent_inverse,'West source transform')
    m = basis.matrix_world.copy()
    return [ab(m@v.co) for v in ob.data.vertices]


def plants():
    yield PALM,4016
    for i in range(536,552):
        yield '花丛.%03d'%i,3456


def originals():
    src,sc = scene('01'),scene('31')
    for name,n in ((WEST,8976),*plants()):
        ob = sc.objects[name]
        require(ob==src.objects[name] and len(ob.data.vertices)==n,'West steps changed '+name)
    base = clone(WEST,KEEP)
    # The old pots, soil and 43 unsplit slabs are separate components.
    # Keeping the source order here preserves keys 6834/6835 for the return.
    cut_components(base,range(BODY,8976),8976)
    base['HZ2_依据'] = NOTE
    return {WEST:base,**{n:None for n,_ in plants()}}


class Course:
    def __init__(self,old,k):
        self.k = k
        start = k*PITCH
        q = old[start:start+PITCH]
        points = [q[i] for i in EDGES]
        self.a,self.b,z = list(zip(*points))
        self.level = z[0]
        self.lower = old[start-PITCH][2] if k else old[FLAGS+4][2]
        require(len(q[900::4])==19 and len(z)==75 and max(z)-min(z)<.0001 and
                .200<self.level-self.lower<.208 and all(.312<y-x<.314
                for x,y in zip(self.a,self.a[1:])), 'West contour changed')


    def edge(self,s):
        j = max(0,min(len(self.a)-2,bisect_right(self.a,s)-1))
        m = (self.b[j+1]-self.b[j])/(self.a[j+1]-self.a[j])
        return self.b[j]+m*(s-self.a[j])

    def unit(self,s):
        m = (self.edge(s+.0002)-self.edge(s-.0002))/.0004
        return sqrt(1.+m*m)

    def stations(self,lo,hi):
        return [lo,*(a for a in self.a if lo+.0001<a<hi-.0001),hi]


def survey(old):
    """At k330 the six visible upper joints fall at chainages 3.24,
    4.26, 5.26, 6.30, 7.35 and 8.40 m. Lay the cuts out on the arc and
    intersect each of their normals with the seven lower stepped outlines.
    """
    courses = [Course(old,k) for k in range(N)]
    top = courses[-1]
    run = [0.]
    for j in range(len(top.a)-1):
        run.append(run[-1]+hypot(top.a[j+1]-top.a[j],top.b[j+1]-top.b[j]))
    require(abs(run[-1]-24.587)<.001,'West arc length')
    for c in courses:
        c.joints,c.rear = [],[]
        for j in range(24):
            # Widen the small piece at the unmeasured west end so the
            # rear of its first cut stays on the original platform.
            q = .314 if not j else .169+j*1.024
            n = bisect_right(run,q)-1
            s = top.a[n]+(q-run[n])/(run[n+1]-run[n])*(top.a[n+1]-top.a[n])
            m = (top.edge(s+.24)-top.edge(s-.24))/.48
            for delta,where in ((0.,c.joints),(-.354,c.rear)):
                a = s
                for _ in range(6):
                    a -= (a-s+m*(c.edge(a)+delta-top.edge(s)))/(1.+m*m)
                where.append(a)
        c.bounds = [c.a[0],*c.joints,c.a[-1]]
        require(min(y-x for x,y in zip(c.bounds,c.bounds[1:]))>.18 and
                min(c.rear)>c.a[0]+.04 and max(c.rear)<c.a[-1]-.04,'West radial cuts')
    return courses


def reface(base,courses):
    """Retain the original slab vertices and reuse 19 seam strips per step.
    The square projecting rails become recessed drip shadows. Extend the
    single-face grout marks down into the substrate as closed thin solids.
    """
    me = base.data
    require(len(me.vertices)==BODY and len(me.materials)==6,'West fork already used')
    me.materials[0] = stone('西阶灰米踏面',(.421,.362,.347),1.57,.142,.00102,
                            tile='granite_tile',avg=.122)
    me.materials[1] = stone('西阶压边下口',(.067,.043,.036),.92,.21,.00054)
    me.materials[2] = stone('西阶浅灰细缝',(.131,.096,.079),.92,.23,.00063)
    inv = base.matrix_world.inverted()
    extra = []
    def put(i,a,b,z):
        me.vertices[i].co = inv@Vector(world(a,b,z))
    for c in courses:
        start = c.k*PITCH
        for j in range(74):
            x,y = c.a[j:j+2]
            pts = [(x,-.004),(y,-.004),(y,.0036),(x,.0036)]
            for n,(s,u) in enumerate(pts):
                b = c.edge(s)+u*c.unit(s)
                put(start+308+8*j+n,s,b,c.level-.0598)
                put(start+312+8*j+n,s,b,c.level-.0388)
        for j,(s,r) in enumerate(zip(c.joints,c.rear)):
            points = []
            for u,d in ((r-.0028,-.354),(r+.0028,-.354),
                        (s+.0028,-.0006),(s-.0028,-.0006)):
                points.append(inv@Vector(world(u,c.edge(u)+d,c.level+.00073)))
            if j<19:
                for n,p in enumerate(points):
                    me.vertices[start+900+4*j+n].co = p
            else:
                extra.append(points)
    me.update()
    bm = bmesh.new()
    try:
        bm.from_mesh(me)
        faces = [f for f in bm.faces if f.material_index==2]
        require(len(faces)==152 and all(len(f.verts)==4 for f in faces),'West tread joints')
        for row in extra:
            f = bm.faces.new([bm.verts.new(p) for p in row])
            f.material_index = 2
            faces.append(f)
        bm.normal_update()
        dz = inv.to_3x3()@Vector((0.,0.,-.0042))
        for f in faces:
            if f.normal.dot(dz)>0:
                f.normal_flip()
            hi = list(f.verts)
            lo = [bm.verts.new(v.co+dz) for v in hi]
            bm.faces.new(lo[::-1]).material_index = 2
            for j in range(4):
                bm.faces.new((lo[j-1],lo[j],hi[j],hi[j-1])).material_index = 2
        bm.to_mesh(me)
    finally:
        bm.free()
    me.update()


def wrap(g,c,ss,profile,mat):
    """Sweep a counter-clockwise (outward, height) section over real bends."""
    vs,fs = [],[]
    n = len(profile)
    for j,a in enumerate(ss):
        b,u = c.edge(a),c.unit(a)
        vs.extend(world(a,b+u*x,c.level+z) for x,z in profile)
        if j:
            for r in range(n):
                p,q = n*(j-1)+r,n*(j-1)+(r+1)%n
                fs.append((p,q,q+n,p+n))
    fs += [tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))]
    g.solid(vs,fs,mat)


def courses_finish(st,courses):
    lips,pieces = Shape(),Shape()
    def palette(title,values):
        return [stone('压顶米石西阶'+title+str(i),rgb,1.33,.121,.00083,
                      tile='granite_tile',avg=.122) for i,rgb in enumerate(values)]
    top = palette('磨边',((.430,.361,.322),(.467,.393,.361),(.444,.373,.343)))
    face = palette('踢面',((.294,.239,.223),(.318,.258,.233),(.331,.272,.251)))
    # Counter-clockwise in the outward / up plane. Stay inside the old
    # 19.56 mm half-width at the nose. Each stone wraps all intervening chords.
    cap = [(-.0017,-.044),(.0106,-.044),(.0147,-.043),(.0178,-.0402),
           (.0192,-.0361),(.0192,-.0107),(.0180,-.0066),(.0152,-.0035),
           (.0113,-.0011),(.0070,-.00025),(.0001,-.00025),(-.0017,-.0019)]
    rng = Random(1173)
    for c in courses:
        low = c.lower-c.level
        slab = [(-.0022,low+.001),(.0047,low+.001),(.0074,low+.0034),
                (.0079,low+.0058),(.0079,-.060),(.0067,-.0576),
                (.0053,-.0566),(-.0022,-.0566)]
        for j,(a,b) in enumerate(zip(c.bounds,c.bounds[1:])):
            ss = c.stations(a+.0032,b-.0032)
            wrap(lips,c,ss,cap,rng.choice(top))
            wrap(pieces,c,ss,slab,rng.choice(face))
    for label,g in ((NOSES,lips),(RISERS,pieces)):
        st.add(GROUP,label,g,note=NOTE)



def flags(old):
    for k in range(43):
        j = FLAGS+8*k
        p = old[j+4:j+8]
        require(all(abs(z-.11377)<.0001 for a,b,z in p),'Turf slab level')
        yield [Vector(xy(a,b)) for a,b,_ in p]


def flagstone(g,quad,z,mat):
    # Keep the four outer corners at the original footprint. The small
    # chamfer takes the glare off the top corners of individual stones.
    along = (quad[1]-quad[0]).normalized()
    across = (quad[3]-quad[0]).normalized()
    bevel = .0037
    top = [p+bevel*(u*along+v*across) for p,(u,v) in
           zip(quad,((1,1),(-1,1),(-1,-1),(1,-1)))]
    verts = [(*p,z-.078) for p in quad]+[(*p,z-.0034) for p in quad]+[(*p,z) for p in top]
    faces = [(3,2,1,0),(8,9,10,11)]
    for i in range(8):
        j = (i//4)*4+(i+1)%4
        faces.append((i,j,j+4,i+4))
    g.solid(verts,faces,mat)


def joint_bed(g,rows,z,c,soil,edge):
    # A low continuous bed closes the old deep gaps. Chords on its inner side
    # meet the original toe, including the tangent change at each of 74 turns.
    section_lines = [(rows[0][0],rows[0][3])]
    section_lines += [((q[1]+r[0])*.5,(q[2]+r[3])*.5) for q,r in zip(rows,rows[1:])]
    section_lines += [(rows[-1][1],rows[-1][2])]
    for (p,u),(q,v) in zip(section_lines,section_lines[1:]):
        a,b = ab((*p,0.))[0],ab((*q,0.))[0]
        edge_xy = [xy(s,c.edge(s)-.003) for s in c.stations(a,b)]
        section(g,edge_xy+[tuple(v),tuple(u)],-.062,z-.016,soil)
    # Narrow pale line at the base of the risers, below the first tread.
    # Work in the clear 12–16 cm between old points and garden flags.
    for a,b in zip(c.bounds,c.bounds[1:]):
        ss = c.stations(a+.0025,b-.0025)
        inside = [xy(s,c.edge(s)-.0026) for s in ss]
        outside = [xy(s,c.edge(s)+.091*c.unit(s)) for s in ss[::-1]]
        section(g,inside+outside,z-.063,z-.0011,edge)


def garden(st,old,c):
    g,bed = Shape(),Shape()
    palette = [stone('汀步花岗石西'+str(k),rgb,1.49,.163,.00188,
                     tile='granite_tile',avg=.122) for k,rgb in enumerate(
                       ((.227,.191,.181),(.194,.172,.166),(.204,.180,.173),(.243,.215,.203)))]
    soil = stone('西阶草土嵌缝',(.123,.114,.054),.94,.43,.00247,tile='grass_ground',avg=.185)
    edge = stone('西阶平石脚',(.326,.279,.253),1.3,.194,.00129,tile='granite_tile',avg=.122)
    records = list(flags(old))
    z = old[FLAGS+4][2]
    joint_bed(bed,records,z,c,soil,edge)
    rng = Random(11713)
    for i,(a,b,y,x) in enumerate(records):
        # The fork paving lies above four of these strips. Keep both ends
        # underneath it at their existing height without touching the path.
        cuts = ([.27+rng.uniform(-.025,.025),.694+rng.uniform(-.03,.032)] if i%2
                else [.47+rng.uniform(-.053,.053)])
        gap = rng.uniform(.009,.015)
        for lo,hi in zip([0.]+cuts,cuts+[1.]):
            l = lo+gap if lo else lo
            h = hi-gap if hi<1. else hi
            p = [a.lerp(x,l),b.lerp(y,l),b.lerp(y,h),a.lerp(x,h)]
            flagstone(g,p,z,rng.choice(palette))
    for name,mesh in ((PAVING,g),(FOOT,bed)):
        st.add(GROUP,name,mesh,note=NOTE)


def install(st):
    import west_bowls
    src,sc = scene('01'),scene('31')
    base = sc.objects[KEEP]
    require(base.data.users==1 and base.data!=src.objects[WEST].data and
            len(base.users_scene)==1 and base['HZ2_基准']==WEST,'Private west staircase')
    old = vertices(src.objects[WEST],base)
    courses = survey(old)
    reface(base,courses)
    courses_finish(st,courses)
    garden(st,old,courses[0])
    west_bowls.install(st,GROUP,courses[-1].level)



def verify():
    import west_bowls
    src,sc = scene('01'),scene('31')
    base = sc.objects[KEEP]
    old,new = vertices(src.objects[WEST],base),vertices(base,base)
    require(len(old)==8976 and len(new)==BODY+N*116 and src.objects[WEST].data!=base.data and
            len(base.users_scene)==1 and KEEP not in src.objects,'West staircase isolation')
    require(all(n in src.objects and n not in sc.objects and len(src.objects[n].data.vertices)==size
                for n,size in ((WEST,8976),*plants())),'West planting source')
    objects = [sc.objects[TAG+name] for name in (NOSES,RISERS,PAVING,FOOT)]
    require(all(len(o.users_scene)==1 for o in objects),'West finish isolation')
    points = [PITCH*k+i for k in range(N) for i in range(308)]
    err = max(abs(x-y) for i in points for x,y in zip(old[i],new[i]))
    require(err<.00004 and abs(new[6834][2]-1.7328)<.0001 and
            abs(new[6835][2]-1.7328)<.0001,'West base changed')
    surface = tree([base,*objects],Matrix.Identity(4))
    details = [tree([o],Matrix.Identity(4)) for o in objects[:2]]
    courses = survey(old)
    def at(p):
        x,y,z = p
        hit = surface.ray_cast((x,y,z+.071),(0.,0.,-1.),.174)[0]
        require(hit is not None,'West support')
        return hit.z-z
    for c in courses:
        for a,b in zip(c.bounds,c.bounds[1:]):
            s = (a+b)*.5
            for d in (.065,.171,.295):
                require(abs(at(world(s,c.edge(s)-d,c.level)))<.0011,'West course elevation')
            for mesh,h,r in zip(details,(.021,.106),(.0192,.0079)):
                b0 = c.edge(s)
                hit = mesh.ray_cast(world(s,b0+.058,c.level-h),(R,-R,0.),.085)[0]
                require(hit is not None and abs(ab(hit)[1]-b0-r*c.unit(s))<.0004,
                        'Missing riser or moulded edge')
        for j in c.joints:
            for mesh,h in zip(details,(.021,.106)):
                p = world(j,c.edge(j)+.058,c.level-h)
                require(mesh.ray_cast(p,(R,-R,0.),.085)[0] is None,'Sealed radial joint')
    require(abs(at((-68.619,73.913,.32)))<.0015,'Western garden path')
    rows = list(flags(old))
    paver = objects[2]
    require(len(paver.data.vertices)==107*12,'West block count')
    paved_z = old[FLAGS+4][2]
    for a,b,y,x in rows:
        near,far = (a+b)*.5,(x+y)*.5
        for t in (.035,.965):
            p = near.lerp(far,t)
            require(abs(at((*p,paved_z)))<.00012,'West flagstone ends')
    # Test the actual open grass joints and the shallow edge bed.
    for q,r in zip(rows,rows[1:]):
        midpoint = (q[1]+q[2]+r[0]+r[3])*.25
        require(abs(at((*midpoint,paved_z-.016)))<.00012,'West grass joint')
    return dict(risers=N,landing=round(new[6834][2],4),unchanged=len(points),
                max_shift=round(err,6),radial_joints=sum(len(c.joints) for c in courses),
                garden_rows=len(rows),garden_blocks=len(paver.data.vertices)//12,
                planting=west_bowls.verify(courses[-1].level,base))
