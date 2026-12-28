# SPDX-License-Identifier: GPL-3.0-or-later
"""Courtyard sculptures. Reconstruct the open form from front and oblique
views, keeping two independent pivots for survey corrections. Units are metres.
"""
from itertools import combinations, product
from math import atan2, cos, sin, pi, radians, sqrt, tau

from kit import Shape, Vector, Matrix, bpy, d, joint_obj, material, scene


_RED = 'J1·教学庭院 | '
_STONE = 'J1·东侧草坪 | '
_PIVOT = '定位轴 · 待复测'
_ROADS = ('校园路 · 沥青与花岗石路缘','入口硬地与楼前小径')
_RED_H = 2.598
_STONE_H = 2.467
_Z = -.083395


def _anchor(prefix,tree,x,y,angle,note):
    obj = joint_obj(prefix+_PIVOT,None,d.objects[tree],(x,y,_Z))
    obj.empty_display_type = 'PLAIN_AXES'
    obj.empty_display_size = .24
    obj.rotation_euler.z = radians(angle)
    obj['HZ2_来源'] = '现场地面与建筑关系，参照现有校园图定位'
    obj['复原依据'] = note
    obj['待复核'] = '基座中心、正向与尺寸为估计。移动本定位轴可整组校正。'
    return obj


def _attach(obj,shape,title,note):
    name = obj.name.removesuffix(_PIVOT)+title
    o = shape.finish(name,obj,(0.,0.,0.))
    o.parent = obj
    o.matrix_parent_inverse = Matrix.Identity(4)
    o.matrix_basis = Matrix.Identity(4)
    o['HZ2_来源'] = '庭院实景轮廓交叉比对'
    o['复原依据'] = note
    return o.name


def _stone_color(name,rgb,rough,grain=.38,chiselled=False):
    m = material(name,rgb,rough)
    nodes = m.node_tree.nodes
    links = m.node_tree.links
    bsdf = next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    tint = nodes.new('ShaderNodeValToRGB')
    tex = nodes.new('ShaderNodeTexNoise')
    normal = nodes.new('ShaderNodeBump')
    p = nodes.new('ShaderNodeTexCoord')
    p.location = (-960,70)
    tex.location = (-745,70)
    tint.location = (-497,155)
    normal.location = (-464,-102)
    tex.inputs['Scale'].default_value = 117.
    tex.inputs['Detail'].default_value = 3.8
    tex.inputs['Roughness'].default_value = .72
    normal.inputs['Strength'].default_value = .23
    normal.inputs['Distance'].default_value = .003
    for e,v in zip(tint.color_ramp.elements,(-1.,1.)):
        e.position = .5+v*.159
        e.color = (*(a*(1.+grain*v) for a in rgb),1.)
    links.new(p.outputs['Object'],tex.inputs['Vector'])
    links.new(tex.outputs['Fac'],tint.inputs['Fac'])
    links.new(tex.outputs['Fac'],normal.inputs['Height'])
    links.new(tint.outputs['Color'],bsdf.inputs['Base Color'])
    if chiselled:
        # The sawn rims and plate stay smooth. Give the rough split faces
        # a second, broader scale of chips, independent of the stone grain.
        chips = nodes.new('ShaderNodeTexVoronoi')
        chips.feature = 'DISTANCE_TO_EDGE'
        chips.location = (-761,-320)
        chips.inputs['Scale'].default_value = 25.
        cleft = nodes.new('ShaderNodeBump')
        cleft.location = (-466,-413)
        cleft.inputs['Strength'].default_value = .63
        cleft.inputs['Distance'].default_value = .019
        links.new(p.outputs['Object'],chips.inputs['Vector'])
        links.new(chips.outputs['Distance'],cleft.inputs['Height'])
        links.new(cleft.outputs['Normal'],normal.inputs['Normal'])
    links.new(normal.outputs['Normal'],bsdf.inputs['Normal'])
    return m


def _mean(vectors):
    points = list(vectors)
    return sum(points,Vector((0.,0.,0.)))/len(points)


def _hull(points,ports,tip):
    """Close each multi-way node, omitting the mouths of its incoming ribs.

    The small support planes are determined by endpoint rings. This makes
    the outer cage and all internal webs one continuous orientable surface.
    """
    ids = sorted({v for ring in ports for v in ring})
    if tip is not None:
        ids.append(len(points))
        points.append(tip)
    seen = set(tuple(sorted(ring)) for ring in ports)
    faces = []
    for i,j,k in combinations(ids,3):
        n = (points[j]-points[i]).cross(points[k]-points[i])
        if n.length<1.e-7:
            continue
        n.normalize()
        h = [n.dot(points[t]-points[i]) for t in ids]
        if max(h)>1.e-5 and min(h)<-1.e-5:
            continue
        side = tuple(t for t,a in zip(ids,h) if abs(a)<1.e-5)
        if len(side)<3 or side in seen:
            continue
        seen.add(side)
        if min(h)>-1.e-5:
            n.negate()
        c = _mean(points[t] for t in side)
        u = (points[side[0]]-c).normalized()
        v = n.cross(u)
        faces.append(tuple(sorted(side,key=lambda t:atan2(
            (points[t]-c).dot(v),(points[t]-c).dot(u)))))
    return faces


def _subdivide(verts,faces,sharp):
    """Baked Catmull-Clark step. No modifier or operator context required."""
    incident = [[] for p in verts]
    edges = {}
    peers = [[] for p in verts]
    centres = [_mean(verts[j] for j in f) for f in faces]
    def edge(a,b):
        return (a,b) if a<b else (b,a)
    for k,f in enumerate(faces):
        for j,a in enumerate(f):
            b = f[(j+1)%len(f)]
            incident[a].append(k)
            peers[a].append(b)
            edges.setdefault(edge(a,b),[]).append(k)
    ei = {}
    mids = []
    for (a,b),adjacent in edges.items():
        assert len(adjacent)==2
        i,j = adjacent
        ei[a,b] = len(verts)+len(mids)
        mids.append((verts[a]+verts[b]+centres[i]+centres[j])*.25)
    updated = []
    for i,p in enumerate(verts):
        n = len(incident[i])
        assert n>=3 and n==len(set(peers[i])), (i,tuple(p),n)
        updated.append((_mean(centres[j] for j in incident[i])+
                        _mean(verts[j] for j in peers[i])+(n-2)*p)/n)
        if i in sharp:
            updated[-1] = updated[-1].lerp(p,.27)
    offset = len(verts)+len(mids)
    quads = [(v,ei[edge(v,f[(j+1)%len(f)])],offset+k,ei[edge(f[j-1],v)])
             for k,f in enumerate(faces) for j,v in enumerate(f)]
    return updated+mids+centres,quads


def _lattice():
    """A long diagonal stands upright. The four broad junctions carry both
    the exterior ribs and a smaller set of converging trusses. Only exposed
    intersections constrain the inner profile, which is approximate.
    """
    verts,faces,ports = [],[],{}
    sharp = set()
    for h in product((-1,1),repeat=3):
        if h[0]*h[1]*h[2]<0:
            continue
        a = Vector(h)
        for axis in range(3):
            t = tuple(-v if i==axis else v for i,v in enumerate(h))
            u = (a+Vector(t)).normalized()
            tangent = (Vector(t)-a).normalized().cross(u)
            for inner in (False,True):
                target = Vector(t)*(.243 if inner else 1.)
                delta = target-a
                w = delta.normalized()
                r = tangent.cross(w)
                # The outer section has one outboard ridge and two flanks.
                # Narrow the midspan, then flare into the sculpted junction.
                profiles = ((.54,.096,.012),(.74,.063,.008),
                            (delta.length-.20,.048,0.),(delta.length-.092,.052,0.)) if inner else (
                            (.568,.138,.063),(.78,.102,.085),
                            (1.26,.092,.082),(1.64,.095,.042),(1.806,.105,.016))
                rings = []
                for station,radius,bow in profiles:
                    centre = a+w*station+r*bow
                    ring = tuple(range(len(verts),len(verts)+3))
                    rings.append(ring)
                    for j in range(3):
                        v = r*cos(tau*j/3)+tangent*(1.23*sin(tau*j/3))
                        verts.append(centre+v*radius)
                for left,right in zip(rings,rings[1:]):
                    faces.extend((left[i],left[(i+1)%3],right[(i+1)%3],right[i])
                                 for i in range(3))
                if not inner:
                    sharp.update(rings[-1])
                ports.setdefault(h,[]).append(rings[0])
                ports.setdefault(tuple(target),[]).append(rings[-1])
    for key,rings in ports.items():
        p = Vector(key)
        assert len(rings) in (3,6)
        extra = p*.963 if len(rings)==6 else (p*1.034 if p.length>1. else None)
        if len(rings)==3 and p.length>1.:
            sharp.add(len(verts))
        faces.extend(_hull(verts,rings,extra))
    for _ in range(2):
        verts,faces = _subdivide(verts,faces,sharp)
    z = Vector((1.,1.,1.)).normalized()
    x = Vector((1.,-1.,0.)).normalized()
    y = z.cross(x)
    low = min(p.dot(z) for p in verts)
    high = max(p.dot(z) for p in verts)
    scale = _RED_H/(high-low)
    return [(scale*p.dot(x),scale*p.dot(y),.790+scale*(p.dot(z)-low))
            for p in verts],faces

def _red():
    pivot = _anchor(_RED,'常绿阔叶.009',-17.73,100.94,142.,
                    '两座教学楼间草坪，与绿色栏板、白窗和石凳相对。近小径偏西为暂定。')
    granite = _stone_color(_RED+'浅褐石材',(.349,.254,.157),.64)
    joint = material(_RED+'暗缝',(.091,.053,.031),.78)
    bronze = material(_RED+'固定板',(.063,.047,.038),.45,.40)
    paint = material(_RED+'朱红漆面',(.474,.016,.022),.34,.18)
    plinth = Shape()
    plinth.box(0.,0.,.353,.632,.632,.768,joint)
    for sign in (-1,1):
        plinth.box(.318*sign,0.,.353,.014,.628,.767,granite)
        plinth.box(0.,.318*sign,.353,.629,.014,.767,granite)
    plinth.box(0.,0.,.748,.652,.652,.032,granite)
    plinth.box(0.,0.,.776,.149,.149,.030,bronze)
    plinth.box(0.,0.,.8,.077,.077,.041,paint)
    plinth.verts = [((x-y)/sqrt(2.),(x+y)/sqrt(2.),z) for x,y,z in plinth.verts]
    base = _attach(pivot,plinth,'方石座与顶板',
                   '两边等宽的浅褐方座，外角竖缝、薄压顶和中央小固定板。')
    cage = Shape()
    verts,faces = _lattice()
    cage.solid(verts,faces,paint,range(len(faces)))
    sculpture = _attach(pivot,cage,'朱红曲肋与内撑',
                        '正、斜两向可见尖角落座、四处宽弧交汇和内收的分叉肋。隐蔽连接按对称近似。')
    return dict(objects=[pivot.name,base,sculpture],pivot=pivot.name,estimated=True,
                base_m=.65,seat_m=.764,sculpture_m=_RED_H,height_m=.790+_RED_H,
                outer_ribs=12,inner_ribs=12)


def _pair(g,stone,shadow):
    """The high side shows recesses and the opposite face has raised
    roundels. Both legs enter the lawn behind the separate bowed seat.
    """
    foot,top = -.042,_STONE_H
    depth = .345
    # Opposite faces of the triangular opening meet near the upper quarter.
    def inner(z):
        return .145+.613*max(0.,1.-(z-foot)/1.791)**1.16
    def outer(z):
        t = (z-foot)/(top-foot)
        return inner(z)+.272+.016*(1.-t)
    def lower(z):
        t = (z-foot)/(top-foot)
        return shoulder(z)-.266-.019*(1.-t)
    def shoulder(z):
        return .146-.494*max(0.,1.-(z-foot)/1.791)**1.14
    def sweep(y,z):
        return z+.040*(y/depth)
    def beam(right):
        verts,indices,faces,slots = [],{},[],[]
        def vertex(out,y,z):
            k = (out,round(y,8),round(z,8))
            if k not in indices:
                x = (outer(z) if right else lower(z)) if out else (inner(z) if right else shoulder(z))
                indices[k] = len(verts)
                verts.append((x,y+.067,sweep(y,z)))
            return indices[k]
        def add(face,slot=0):
            faces.append(tuple(face) if right else tuple(reversed(face)))
            slots.append(slot)
        def stitch(a,b,slot=0):
            for j in range(len(a)):
                add((a[j-1],a[j],b[j],b[j-1]),slot)
        courses = (foot,.58,1.03,1.48,1.935,top-.020) if right else (foot,.371,.807,1.234,1.667,2.117)
        n = 8
        for i,(lo,hi) in enumerate(zip(courses,courses[1:])):
            mid = .5*(lo+hi)
            ends = [(-depth/2,lo),(depth/2,lo),(depth/2,hi),(-depth/2,hi)]
            edge = [(y+(Y-y)*k/n,z+(Z-z)*k/n) for j,(y,z) in enumerate(ends)
                    for Y,Z in [ends[(j+1)%4]] for k in range(n)]
            near = [vertex(True,*q) for q in edge]
            far = [vertex(False,*q) for q in edge]
            for j in range(n*4):
                # Omit shared internal courses. The polished outer face
                # and opposite face share all perimeter vertices.
                if (j<n and i>0) or (j//n==2 and i<len(courses)-2):
                    continue
                k = (j+1)%(n*4)
                add((near[k],near[j],far[j],far[k]))
            centre = vertex(False,0.,mid)
            for j in range(n*4):
                add((far[j],far[j-1],centre))
            side = outer if right else lower
            radius = (.115,.129,.131,.128,.118)[i]
            centre_z = mid+((.066,.012,.024,0.,-.084) if right else (.035,-.027,-.025,-.040,-.079))[i]
            prev = near
            profile = ((0.,1.),(.011,.93),(.067,.875)) if right else (
                (0.,1.),(.013,.985),(.037,.864),(.059,.575),(.072,.265))
            for wall,ratio in profile:
                r = radius*ratio
                ring = []
                for j in range(n*4):
                    a = -pi*.75+j*tau/(n*4)
                    y = r*cos(a)
                    z = centre_z+r*sin(a)
                    ring.append(len(verts))
                    verts.append((side(z)-wall,y+.067,sweep(y,z)))
                stitch(prev,ring,int(right and wall>.02))
                prev = ring
            centre = len(verts)
            verts.append((side(centre_z)-(.070 if right else .076),.067,centre_z))
            for j in range(n*4):
                add((prev[j-1],prev[j],centre),int(right))
        g.solid(verts,faces,stone)
        if right:
            if shadow not in g.mats:
                g.mats.append(shadow)
            ix = g.mats.index(shadow)
            for k,slot in enumerate(slots):
                if slot:
                    g.indices[-len(slots)+k] = ix
    beam(False)
    beam(True)


def _trough(g,stone,cap):
    # Low, lightly dished seat with a separate row of rounded stone caps.
    strips = []
    for i in range(27):
        t = i/26.*2.-1.
        x = 1.008*t
        z = .246+.070*t*t
        strips.append([(x,-.739,-.042),(x,-.118,-.042),
                       (x,-.118,z),(x,-.739,z)])
    faces = [(0,3,2,1)]
    for j in range(len(strips)-1):
        k = 4*j
        faces.extend((k+i,k+(i+1)%4,k+4+(i+1)%4,k+4+i) for i in range(4))
    faces.append(tuple(range(len(strips)*4-4,len(strips)*4)))
    g.solid([p for strip in strips for p in strip],faces,stone)
    for xc in (-.775,-.405,-.035,.335,.705):
        z = .246+.070*xc*xc
        rings,faces = [],[]
        n = 18
        for theta in (-.41,0.,.47,.87,1.19,1.44):
            rings.append([(xc+.184*cos(theta)*cos(tau*j/n),
                           -.427+.224*cos(theta)*sin(tau*j/n),
                           z+.061*sin(theta)) for j in range(n)])
        for j in range(len(rings)-1):
            k = j*n
            faces.extend((k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i) for i in range(n))
        faces.append(tuple(range(n-1,-1,-1)))
        faces.append(tuple(range(n*len(rings)-n,n*len(rings))))
        g.solid([p for ring in rings for p in ring],faces,cap,range(len(faces)-2))


def _marker(g,frame,plate):
    def corners(a,b,rise):
        return [(-.686+i*a,-1.637+j*b,.167+j*b*.356+rise)
                for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    outer = corners(.342,.205,0.)
    g.shell([(x,y,-.046) for x,y,z in outer],outer,frame)
    g.shell(corners(.292,.163,-.008),corners(.292,.163,.006),plate)


def _stone():
    pivot = _anchor(_STONE,'榉树.002',39.16,99.96,73.,
                    '立人雕塑。草坪与绿道隔路相对，校方背面照可见球场。朝向由相邻路口近似。')
    gray = _stone_color(_STONE+'深灰石',(.166,.163,.148),.76,.56,True)
    cap = _stone_color(_STONE+'圆石',(.254,.256,.243),.65)
    recess = _stone_color(_STONE+'侧凹石面',(.077,.080,.070),.79)
    border = _stone_color(_STONE+'说明牌浅框',(.53,.499,.412),.50)
    tablet = material(_STONE+'说明牌板芯',(.064,.072,.076),.44,.18)
    g = Shape()
    _trough(g,gray,cap)
    seat = _attach(pivot,g,'微弧石座与圆石',
                   '立人雕塑。双脚前方另有微凹的矮石座，顶面成排圆石。圆石尺寸及局部轮廓近似。')
    pair = Shape()
    _pair(pair,gray,recess)
    main = _attach(pivot,pair,'高低斜石与凹凸圆饰',
                   '立人雕塑。高低石材上部靠合，脚下均入草地。高侧五处暗弧口按浅凹处理，矮侧五处圆饰外凸，深浅待核。')
    plate = Shape()
    _marker(plate,border,tablet)
    label = _attach(pivot,plate,'斜面说明牌',
                    '朝路一侧较低的浅框深色斜牌，文字未能辨认。')
    return dict(objects=[pivot.name,seat,main,label],pivot=pivot.name,estimated=True,
                seat_m=[2.016,.621],height_m=_STONE_H,side_recesses=5,raised_roundels=5,caps=5,
                plaque_m=[.684,.41])

def apply():
    if bpy.context.scene!=scene('01') or _RED+_PIVOT in d.objects or _STONE+_PIVOT in d.objects:
        raise RuntimeError('须在未建庭院雕塑的 01 场景执行')
    parts = dict(red=_red(),stone=_stone())
    bpy.context.view_layer.update()
    parts['objects'] = [n for group in parts.values() for n in group['objects']]
    return parts


def _tree(ob):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],
                                [tuple(p.vertices) for p in ob.data.polygons])


def verify():
    """Check ground contacts, clear roads, negative space and editable pivots."""
    s = scene('01')
    roads = [_tree(s.objects[n]) for n in _ROADS]
    terrain = _tree(s.objects['场地基底'])
    parts = {}
    for prefix,count in ((_RED,2),(_STONE,3)):
        pivot = s.objects[prefix+_PIVOT]
        children = list(pivot.children)
        assert len(children)==count
        for child in children:
            assert child.name.startswith(prefix)
            assert not child.hide_render and not child.hide_viewport
            assert all(child.name in scene(idx).objects for idx in ('31','36'))
            tree = _tree(child)
            parts[child.name] = tree
            assert not any(tree.overlap(road) for road in roads),child.name
    red_base = parts[_RED+'方石座与顶板']
    red_cage = s.objects[_RED+'朱红曲肋与内撑']
    assert red_base.overlap(terrain) and red_base.overlap(parts[red_cage.name])
    # A single connected watertight shell with 13 independent loops.
    m = red_cage.data
    assert len(m.vertices)-len(m.edges)+len(m.polygons)==-24
    seat = parts[_STONE+'微弧石座与圆石']
    pair = s.objects[_STONE+'高低斜石与凹凸圆饰']
    plaque = parts[_STONE+'斜面说明牌']
    assert seat.overlap(terrain) and parts[pair.name].overlap(terrain)
    assert not seat.overlap(parts[pair.name])
    assert plaque.overlap(terrain) and not plaque.overlap(seat)
    beam = parts[pair.name]
    for x,should_hit in ((.123,False),(-.215,True),(.545,True)):
        a = pair.matrix_world@Vector((x,-.8,.868))
        b = pair.matrix_world@Vector((x,.8,.868))
        assert (beam.ray_cast(a,(b-a).normalized(),(b-a).length)[0] is not None)==should_hit
    # Sample the high side from +X and the short side from -X. A pocket
    # is deeper than the rim; the opposite roundel is closer to its ray.
    for sign,zs in ((1,(.335,.817,1.279,1.7075,2.107)),
                    (-1,(.1995,.562,.9955,1.4105,1.813))):
        for z in zs:
            depth = []
            for y in (0.,.152):
                origin = pair.matrix_world@Vector((sign*1.6,.067+y,z+.040*y/.345))
                dr = pair.matrix_world.to_3x3()@Vector((-sign,0.,0.))
                depth.append(beam.ray_cast(origin,dr,2.1)[3])
            assert (depth[0]-depth[1])*sign>.060
    return True
