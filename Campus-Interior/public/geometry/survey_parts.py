# SPDX-License-Identifier: GPL-3.0-or-later
"""Local metre coordinates, editable solids and readback for the two new interiors."""
from math import cos, sin, sqrt, tau, pi, radians
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from kit import Shape, material, bpy, d, scene
import bmesh

Z = Vector((0, 0, 1))

def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def colour(key, rgb, rough=.52, metal=0., alpha=1., glow=0.):
    m = material(key, rgb, rough, metal)
    if not (alpha < 1 or glow):
        return m
    m.diffuse_color = (*rgb, alpha)
    bs = next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Alpha'].default_value = alpha
    if alpha < 1:
        m.surface_render_method = 'DITHERED'
        m.use_transparency_overlap = False
    if glow:
        bs.inputs['Emission Color'].default_value = (*rgb, 1.)
        bs.inputs['Emission Strength'].default_value = glow
    return m

def section(g, xy, z0, z1, mat):
    # Sort winding, allowing clockwise curved sectors too.
    if sum(x*Y-X*y for (x,y),(X,Y) in zip(xy, xy[1:]+xy[:1])) < 0:
        xy = xy[::-1]
    g.shell([(x,y,z0) for x,y in xy], [(x,y,z1) for x,y in xy], mat)

def cuboid(g, x, y, z, X, Y, H, mat):
    g.box((x+X)/2, (y+Y)/2, (z+H)/2, X-x, Y-y, H-z, mat)

def radial(g, x, y, a, b, r, R, z0, z1, mat, n=16):
    def edge(dist):
        return [(x+dist*cos(a+(b-a)*i/n),y+dist*sin(a+(b-a)*i/n)) for i in range(n+1)]
    section(g, edge(R)+edge(r)[::-1], z0, z1, mat)

def beam(g, a, b, w, depth, mat, across=None):
    a,b = Vector(a),Vector(b)
    axis = (b-a).normalized()
    u = Vector(across) if across else (Z.cross(axis) if abs(axis.z)<.99 else Vector((1,0,0)))
    u = (u-axis*u.dot(axis)).normalized()
    v = axis.cross(u)
    require((b-a).length>.00001 and v.length>.99, 'beam frame')
    ring = [(i*u*w+j*v*depth)*.5 for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    g.shell([tuple(a+t) for t in ring],[tuple(b+t) for t in ring],mat)

def ball(g, x, y, z, a, b, c, mat, n=14, rows=8, power=1.):
    def f(t):
        return abs(t)**power * (1 if t>0 else -1)
    vs = [(x,y,z-c)]
    for i in range(1,rows):
        p = pi*(i/rows-.5)
        for j in range(n):
            q = tau*j/n
            vs.append((x+a*f(cos(p))*f(cos(q)),y+b*f(cos(p))*f(sin(q)),z+c*f(sin(p))))
    vs.append((x,y,z+c))
    faces = []
    for i in range(rows-1):
        for j in range(n):
            l,r = 1+i*n+j,1+i*n+(j+1)%n
            if i==0:
                faces.append((0,r,l))
            if i==rows-2:
                faces.append((l,r,len(vs)-1))
            else:
                faces.append((l,r,r+n,l+n))
    g.solid(vs,faces,mat,range(len(faces)))

def transform(g, matrix):
    g.verts = [tuple(matrix@Vector(v)) for v in g.verts]
    return g

def place(x,y,z,angle=0):
    return Matrix.Translation((x,y,z)) @ Matrix.Rotation(angle,4,'Z')

class Study:
    """A study shares actual mesh datablocks with the walkable master."""
    def __init__(self, name, prefix, basis, full, note):
        self.key,self.basis,self.full,self.note = prefix,basis,full,note
        self.s = None
        if name:
            require(not any(sc.name.startswith(name[:2]+' ') for sc in d.scenes),name)
            self.s = sc = d.scenes.new(name)
            sc.use_fake_user = True
            sc.world = scene('24').world
            sc.unit_settings.system = 'METRIC'
            sc.render.resolution_x,sc.render.resolution_y = 1680,1120
            sc.render.resolution_percentage = 100
            sc['HZ2_依据'] = note
            sc.frame_end = 1
        self.groups = {}
        self.objects = []
        self.views = []
    def group(self, name, local=False, master=False):
        key = (name,local,master)
        if key not in self.groups:
            tag = self.key+name
            if name=='机位' and (name,not local,False) in self.groups:
                tag = self.key+('局部机位' if local else '整校机位')
            require(tag not in d.collections,tag)
            c = d.collections.new(tag)
            if self.s and not master:
                self.s.collection.children.link(c)
            if self.full and not local:
                scene('31').collection.children.link(c)
            self.groups[key] = c
        return self.groups[key]
    def add(self, group, label, g, origin=None, *, local=False, master=False, angle=0., note=''):
        name = self.key+label
        require(name not in d.objects and len(name.encode())<=63,name)
        require(g.verts and g.faces, 'Empty geometry '+name)
        if origin is None:
            origin = [(min(a)+max(a))*.5 for a in zip(*g.verts)]
        pivot = Vector(origin)
        me = d.meshes.new(name)
        me.from_pydata([tuple(Vector(p)-pivot) for p in g.verts],[],g.faces)
        for m in g.mats:
            me.materials.append(m)
        me.polygons.foreach_set('material_index',g.indices)
        me.polygons.foreach_set('use_smooth',g.smooth)
        require(not me.validate(verbose=False),'Invalid geometry '+name)
        me.update()
        ob = d.objects.new(name,me)
        self.group(group,local,master).objects.link(ob)
        ob.matrix_world = self.basis @ Matrix.Translation(pivot) @ Matrix.Rotation(angle,4,'Z')
        ob['HZ2_依据'] = note or self.note
        self.objects.append(ob.name)
        return ob
    def view(self, label, frame, eye, target, lens=27., master_frame=None):
        name = self.key+'视角·'+label
        require(name not in d.objects,name)
        cam = d.cameras.new(name)
        cam.lens,cam.clip_start,cam.clip_end = lens,.025,900
        o = d.objects.new(name,cam)
        self.group('机位',local=master_frame is None).objects.link(o)
        rot=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y')
        o.matrix_world = self.basis @ Matrix.Translation(eye) @ rot.to_matrix().to_4x4()
        for sc,k in ((self.s,frame),(scene('31') if self.full else None,master_frame)):
            if sc is None or k is None:
                continue
            require(all(m.frame!=k for m in sc.timeline_markers),f'Occupied {sc.name} {k}')
            sc.timeline_markers.new(label,frame=k).camera=o
            sc.frame_end = max(k,sc.frame_end)
            if k==1:
                sc.camera=o
        self.views.append(name)
        return o
    def record(self):
        bpy.context.view_layer.update()
        return dict(objects=self.objects,views=self.views)

def cut_components(ob, indices, expected):
    """Drop entire verified components in a copy. Keep all uncut material and UV layers."""
    require(len(ob.data.vertices)==expected,ob.name+' source changed')
    bm = bmesh.new()
    try:
        bm.from_mesh(ob.data)
        bm.verts.ensure_lookup_table()
        selected = {bm.verts[i] for i in indices}
        require(all(e.other_vert(v) in selected for v in selected for e in v.link_edges),
                ob.name+' split component')
        bmesh.ops.delete(bm,geom=list(selected),context='VERTS')
        bm.to_mesh(ob.data)
    finally:
        bm.free()
    ob.data.update()

def on_master(changes, *, local_roots=(), source_scene='01'):
    """Fork just the paths in scene 31. Source views keep their own original collections."""
    sc = scene('31')
    original = {o.name for o in sc.objects}
    require(changes.keys()<=original,'Missing source in 31')
    wanted = set(changes)
    # Some existing studies bind a specific scene-local shell by name.
    # Only fork its shared descendants, never replace that outer handle.
    fixed = {sc.collection}
    for key in local_roots:
        root = sc.collection.children[key]
        require(all(root not in other.collection.children_recursive
                    for other in d.scenes if other!=sc),'Shared root '+key)
        fixed.add(root)
    forks = {}
    def fork(src):
        if src in forks:
            return forks[src]
        own = [o for o in src.objects if o.name in wanted]
        children = [(c,fork(c)) for c in src.children]
        diff = [(c,v) for c,v in children if c!=v]
        if own or diff:
            dst = src if src in fixed else src.copy()
            if dst!=src:
                dst.name = 'J5·31·'+src.name
            for a,b in diff:
                dst.children.unlink(a)
                dst.children.link(b)
            for o in own:
                dst.objects.unlink(o)
                other = changes[o.name]
                if other is not None:
                    dst.objects.link(other)
        else:
            dst = src
        forks[src]=dst
        return dst
    fork(sc.collection)
    bpy.context.view_layer.update()
    expected = (original-wanted)|{o.name for o in changes.values() if o}
    require({o.name for o in sc.objects}==expected,'Unexpected scene changes')
    require(all(n in scene(source_scene).objects for n in wanted),'Source scene changed')
    return sorted(changes)

def clone(name, key):
    src=scene('31').objects[name]
    dst=src.copy()
    dst.data=src.data.copy()
    dst.name=key
    dst.data.name=key
    dst['HZ2_基准']=name
    return dst

def tree(objects, basis):
    # World-to-study transform, including hinged leaves.
    inv=basis.inverted()
    vs,faces=[],[]
    for ob in objects:
        if ob.type!='MESH':
            continue
        mat=inv@ob.matrix_world
        start=len(vs)
        vs.extend(mat@v.co for v in ob.data.vertices)
        faces.extend(tuple(start+i for i in f.vertices) for f in ob.data.polygons)
    require(faces,'No walk surface')
    return BVHTree.FromPolygons(vs,faces)

def check_views(s, key, frames):
    for i in frames:
        marks=[m for m in s.timeline_markers if m.frame==i and m.camera]
        require(len(marks)==1 and marks[0].camera.name.startswith(key)
                and marks[0].camera.name in s.objects, f'No camera {s.name} {i}')

def grain(mat, scale=94., depth=.0011, strength=.24, stretch=(1.,1.,1.)):
    """Fine chips or directional grain in metre-space. No images or external files."""
    t=mat.node_tree
    if t.nodes.get('survey_grain'):
        return
    n=t.nodes.new('ShaderNodeTexCoord')
    n.location=(-910,0)
    v=t.nodes.new('ShaderNodeVectorMath')
    v.operation='MULTIPLY'
    v.location=(-710,0)
    v.inputs[1].default_value=stretch
    t.links.new(n.outputs['Object'],v.inputs[0])
    noise=t.nodes.new('ShaderNodeTexNoise')
    noise.name='survey_grain'
    noise.location=(-506,0)
    noise.inputs['Scale'].default_value=scale
    noise.inputs['Detail'].default_value=1.7
    t.links.new(v.outputs[0],noise.inputs[0])
    light=t.nodes.new('ShaderNodeValToRGB')
    light.location=(-262,150)
    ramp=light.color_ramp
    ramp.elements[0].position=.273
    ramp.elements[1].position=.685
    rgb=mat.diffuse_color[:3]
    for r,f in zip(ramp.elements,(1-strength,1+strength)):
        r.color=(*[min(1.,k*f) for k in rgb],1.)
    t.links.new(noise.outputs[0],light.inputs['Fac'])
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    bs.location=(130,200)
    t.links.new(light.outputs[0],bs.inputs['Base Color'])
    bump=t.nodes.new('ShaderNodeBump')
    bump.location=(-175,-175)
    bump.inputs['Strength'].default_value=.214
    bump.inputs['Distance'].default_value=depth
    t.links.new(noise.outputs[0],bump.inputs['Height'])
    t.links.new(bump.outputs[0],bs.inputs['Normal'])

def nearby(sc,basis,lo,hi):
    """Walk checks use all nearby mesh systems, including older source structures."""
    inv=basis.inverted()
    obs=[]
    for ob in sc.objects:
        if ob.type!='MESH' or ob.hide_viewport or ob.hide_render:
            continue
        mat=inv@ob.matrix_world
        axes=zip(*(mat@Vector(v) for v in ob.bound_box))
        if all(max(q)>=a and min(q)<=b for a,b,q in zip(lo,hi,axes)):
            obs.append(ob)
    return obs
