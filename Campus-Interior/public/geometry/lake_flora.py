# SPDX-License-Identifier: GPL-3.0-or-later
"""Summer water lilies and lotus by the bridge. One editable, seasonal interpretation.

The bank and water are exact input meshes. The original pad centres define the
floating bed. Tall leaves are sampled only on the opposite, gallery-facing arm.
No high leaf is allowed to grow on a rock, approach path or under the arch.
"""
from math import cos, sin, tau
from random import Random
from mathutils.bvhtree import BVHTree

from kit import Shape, Vector, d, material, scene
from bridge import _basis, _groups


WATER = '湖面 · 贯通拱孔与东汊'
LILY = '睡莲 · 卷边浮叶与花苞'
PREF = 'J1·湖荷 | '
BLOOM = PREF+'白睡莲'
LEAVES = PREF+'东汊挺水荷叶'
HEADS = PREF+'东汊青褐莲蓬'


def _mat(name, color, rough=.66):
    return material(PREF+name,color,rough)


def _set(o, note):
    o['HZ2_来源'] = '现场水面与桥栏相对关系'
    o['复原依据'] = note
    return o.name


def _layer(g, surface, faces, thickness, mat, edge, smooth=True):
    """Thicken a consistently oriented leaf. edge is the oriented boundary."""
    count = len(surface)
    base = [(x,y,z-thickness) for x,y,z in surface]
    mesh = [tuple(reversed(t)) for t in faces]
    mesh.extend(tuple(j+count for j in f) for f in faces)
    mesh.extend((a,b,b+count,a+count) for a,b in zip(edge,edge[1:]+edge[:1]))
    g.solid(base+surface,mesh,mat,range(2*len(faces)) if smooth else ())


class _Pond:
    def __init__(self,s):
        self.axes = _basis(s)
        self.inv = self.axes.inverted_safe()
        self.mesh = s.objects[WATER]
        self.rays = []
        for name in (WATER,'沿岸自然块石与驳岸','桥台叠石 · 露出拱腹',
                     '临水矶石','J2·淳佑桥 · 草坡接卵石步道','单孔石拱 · 拱腹与桥台'):
            o = s.objects[name]
            verts = [o.matrix_world@v.co for v in o.data.vertices]
            faces = [p.vertices[:] for p in o.data.polygons if name!=WATER or p.material_index==1]
            self.rays.append(BVHTree.FromPolygons(verts,faces))
            if name==WATER:
                self.z = verts[faces[0][0]].z
                if not .0802<self.z<.0804 or not all(
                        abs(verts[k].z-self.z)<.00001 for f in faces for k in f):
                    raise RuntimeError('碎心湖水位或水岸材质发生变化')

    def open(self, x, y):
        origin = (x,y,2.7)
        direction = (0.,0.,-1.)
        if self.rays[0].ray_cast(origin,direction)[0] is None:
            return False
        for bvh in self.rays[1:]:
            p = bvh.ray_cast(origin,direction)[0]
            if p is not None and p.z>self.z-.007:
                return False
        return True

    def clear(self, x,y,r,steps=8):
        return self.open(x,y) and all(
            self.open(x+r*cos(j*tau/steps),y+r*sin(j*tau/steps)) for j in range(steps))


def _lily(g, rng, x,y,z,r, mat):
    # White water-lily has a notch down to the stem. The near-flat central
    # attachment crosses the water plane, and only the outer rim turns up.
    n = 18
    gap = rng.uniform(.18,.46)
    turn = rng.uniform(0,tau)
    low = z+rng.uniform(.00095,.00215)
    pts = [(x,y,low)]
    for j in range(n):
        a = turn+(tau-gap)*j/(n-1)
        size = r*(.964+.043*cos(a*4.+turn))
        if j in (0,n-1):
            size *= .916
        lip = low+.0015+r*(.014+.015*cos(3*a+turn)+.013*sin(5*a))
        pts.append((x+size*cos(a), y+size*sin(a), max(z+.00153,lip)))
    faces = [(0,i,i+1) for i in range(1,n)]
    _layer(g,pts,faces,.0025,mat,list(range(n+1)))


def _flower(g, x,y,z,phi,white,inner,yellow,stem):
    # Petals are shallow, folded closed solids with narrow feet. The short
    # emergent stem and pale centre hold the three crowns together.
    g.rod((x,y,z-.032),(x,y,z+.028),.0052,stem,7)
    g.rod((x,y,z+.006),(x,y,z+.036),.013,yellow,13,.012)
    for tier,(n,reach,rise,w) in enumerate(((8,.063,.039,.016),(7,.048,.063,.014),(5,.031,.069,.011))):
        for j in range(n):
            a = phi+tau*j/n+.357*tier
            verts = []
            for length,u,h in ((.003,.003,.004),(.42*reach,w*.71,.011),
                               (.83*reach,w,rise*.62),(reach,.0016,rise)):
                for d in (-1,0,1):
                    verts.append((x+length*cos(a)-d*u*sin(a),
                                  y+length*sin(a)+d*u*cos(a),
                                  z+h+.0019*tier+.11*abs(d*u)))
            faces = [(p,p+3,p+4,p+1) for p in (0,1,3,4,6,7)]
            _layer(g,verts,faces,.0013,white if tier<2 else inner,[0,3,6,9,10,11,8,5,2,1])


def _pads(src, pond, rng):
    if len(src.data.vertices)!=11925:
        raise RuntimeError('原睡莲分布发生变化')
    colors = [_mat('浮叶 '+str(i+1),c) for i,c in enumerate(
        ((.09,.176,.065),(.113,.224,.095),(.123,.245,.087),(.19,.28,.076),
         (.152,.254,.093),(.081,.162,.087),(.153,.227,.106)))]
    white = _mat('睡莲瓷白',(.83,.816,.777))
    inner = _mat('睡莲内瓣',(.789,.679,.554))
    yellow = _mat('花蕊',(.827,.421,.027))
    stem = _mat('睡莲梗',(.095,.156,.033))
    pad = Shape()
    bloom = Shape()
    pads,flowers = [],[]
    points = [src.matrix_world@v.co for v in src.data.vertices]
    for group in _groups(src.data):
        first = min(group)
        if len(group)==13:
            p = points[first]
            r = sum((points[i]-p).length for i in group if i!=first)/12
            pads.append((p.x,p.y,min(r,.205)))
        elif len(group)==10:
            p = sum((points[i] for i in group), Vector((0.,0.,0.)))/10
            flowers.append((p.x,p.y))
    if len(pads)!=703 or len(flowers)!=15:
        raise RuntimeError('原睡莲分组发生变化')
    n = 0
    for x,y,r in pads:
        if not pond.clear(x,y,r+.012):
            r *= .68
            if not pond.clear(x,y,r+.012):
                continue
        _lily(pad,rng,x,y,pond.z,r,rng.choice(colors))
        n += 1
    used = 0
    for x,y in flowers:
        if pond.clear(x,y,.068):
            _flower(bloom,x,y,pond.z,rng.uniform(0,tau),white,inner,yellow,stem)
            used += 1
    old = src.data
    old.use_fake_user = True
    src['调整前网格'] = old.name
    mesh = d.meshes.new(PREF+'原位贴水缺口浮叶')
    inv = src.matrix_world.inverted_safe()
    mesh.from_pydata([inv@Vector(p) for p in pad.verts],[],pad.faces)
    for m in pad.mats:
        mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index',pad.indices)
    mesh.polygons.foreach_set('use_smooth',pad.smooth)
    if mesh.validate(verbose=False):
        raise RuntimeError('睡莲网格错误')
    mesh.update()
    src.data = mesh
    flowers = bloom.finish(BLOOM,src,pond.axes.translation)
    _set(src,'沿原有睡莲叶心重建浮叶，中央落水，叶缘留缺口及细小卷边。排除接岸重叠。')
    _set(flowers,'白色睡莲贴水开放。按原有花位重建，不外推花期、品种或实有数量。')
    return dict(objects=[src.name,flowers.name],original=old.name,source_centres=len(pads),
                leaves=n,flowers=used,water_z_m=round(pond.z,6))


def _lotus(g, rng, x,y,z, height,radius, phase, mat, stem):
    # The stem meets the depressed centre. Corrugated rim and radial folds
    # vary coherently with tilt, so a leaf reads correctly from either bank.
    lean = rng.uniform(-.13,.13)
    xx,yy = x+lean*cos(phase), y+lean*sin(phase)
    base = z+height
    g.rod((x,y,z-.026),(xx,yy,base),.008,stem,7,.006)
    n = 21
    slope = rng.uniform(.10,.44)
    rise = rng.uniform(.145,.31)
    surface,faces = [(xx,yy,base)], []
    for j,ratio in enumerate((.42,.81,1.)):
        for i in range(n):
            a = i*tau/n
            r = radius*ratio*(1.+.053*sin(a*5+phase)+.032*cos(3*a+phase))
            wave = sin(5*a+phase)*.085+.038*sin(8*a+phase)
            tilt = slope*cos(a-phase)
            high = base+r*(rise+tilt+wave*ratio**3)+.007*ratio
            surface.append((xx+r*cos(a),yy+r*sin(a),high))
            p = j*n+1+i
            q = j*n+1+(i+1)%n
            faces.append((0,p,q) if not j else (p-n,p,q,q-n))
    _layer(g,surface,faces,.0032,mat,list(range(2*n+1,3*n+1)))


def _head(g,x,y,z,h,angle,r,stem,cup,seed):
    # A shallow, tapered pod with individually recessed dark seeds.
    u,v = .056*cos(angle),.056*sin(angle)
    p = Vector((x+u,y+v,z+h))
    g.rod((x,y,z-.015),p,.0064,stem,6,.0058)
    axis = Vector((2.7*u,2.7*v,1.)).normalized()
    a = axis.orthogonal().normalized()
    b = axis.cross(a)
    high = p+axis*r*1.1
    g.rod(p-axis*.004,high,r*.37,cup,11,r)
    g.rod(high-axis*.002,high+axis*.005,r,stem,11,r*.943)
    for j in range(7):
        t = tau*j/6+angle
        q = high if j==6 else high+r*.60*(a*cos(t)+b*sin(t))
        g.rod(q+axis*.002,q+axis*.006,r*.116,seed,6,r*.094)


def _bed(src, pond, rng):
    green = [_mat('立叶 '+str(j+1),c) for j,c in enumerate(
        ((.045,.172,.039),(.084,.252,.067),(.062,.199,.051),
         (.076,.195,.096),(.053,.144,.074),(.098,.227,.095)))]
    stem = _mat('荷梗',(.073,.145,.021))
    cup = [_mat('青蓬',(.079,.177,.033)),_mat('枯蓬',(.094,.043,.015))]
    seed = _mat('莲蓬暗孔',(.027,.016,.005))
    leaves,heads = Shape(),Shape()
    spots = []
    stems = 0
    # Coordinates in bridge axes (towards the corridor bank, along the arch).
    # The irregular east bed is corroborated by the elevated shore view.
    # Leave the western approach, arch and the centre of the channel clear.
    for _ in range(4300):
        u,v = rng.uniform(1.46,8.25),rng.uniform(-7.52,10.73)
        if u>6.35+.58*sin(v*.97)+.53*cos(v*.57):
            continue
        p = pond.axes@Vector((u,v,0.))
        r = rng.uniform(.20,.327)
        h = rng.uniform(.71,1.54)-.12*max(0.,u-5.0)
        if any((x-u)**2+(y-v)**2 < ((r+q)*(.86 if abs(h-z)<.35 else .635))**2
               for x,y,z,q in spots):
            continue
        if not pond.clear(p.x,p.y,r+.192,12):
            continue
        spots.append((u,v,h,r))
        a = rng.uniform(0,tau)
        _lotus(leaves,rng,p.x,p.y,pond.z,h,r,a,rng.choice(green),stem)
        if rng.random()<.212:
            _head(heads,p.x+.116*cos(a),p.y+.116*sin(a),pond.z,h+rng.uniform(.04,.19),
                  a,rng.uniform(.036,.061),stem,rng.choice(cup),seed)
            stems += 1
    if len(spots)<100 or stems<12:
        raise RuntimeError('东侧荷床与原湖面不一致')
    leaf = leaves.finish(LEAVES,src,pond.axes.translation)
    pods = heads.finish(HEADS,src,pond.axes.translation)
    _set(leaf,'桥东靠长廊一带见高出水面的波边荷叶。水面与岸线沿用原件，荷梗落点和叶高为夏季近似。')
    _set(pods,'绿褐两类莲蓬可见，独立于荷叶层。数量与角度为示意。')
    return dict(objects=[leaf.name,pods.name],tall_leaves=len(spots),seed_heads=stems,
                west_buffer_m=round(min(q[0] for q in spots),3),
                stem_height_m=[round(min(q[2] for q in spots),3),round(max(q[2] for q in spots),3)])


def apply():
    s = scene('01')
    src = s.objects[LILY]
    pond = _Pond(s)
    rng = Random(860313)
    return dict(floating=_pads(src,pond,rng),lotus=_bed(src,pond,rng))


def verify():
    s = scene('01')
    pond = _Pond(s)
    for name in (LILY,BLOOM,LEAVES,HEADS):
        obj = s.objects[name]
        assert obj.name in scene('31').objects and not obj.hide_render
        points = [obj.matrix_world@v.co for v in obj.data.vertices]
        assert min(p.z for p in points)<pond.z<max(p.z for p in points)
        if name==LILY:
            assert len(points)%38==0 and len(points)>600*38
            for i in range(0,len(points),38):
                assert points[i].z<pond.z<points[i+19].z
            assert max(p.z for p in points)<pond.z+.025
        elif name==BLOOM:
            assert max(p.z for p in points)<pond.z+.095
        else:
            assert max(p.z for p in points)>pond.z+1.3
            for p in points:
                assert (pond.inv@p).x>1.0
                if p.z<pond.z:
                    assert pond.open(p.x,p.y)
    return True
