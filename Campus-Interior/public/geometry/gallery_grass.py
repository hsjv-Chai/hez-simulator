# SPDX-License-Identifier: GPL-3.0-or-later
"""Winter sward. Project onto real surfaces. Share bent blades in the centres;
seed small clusters separately at the pavers so the narrow joints stay alive.
"""
from math import sin, cos, floor, pi, tau
from random import Random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from kit import bpy, d, scene
from gallery_surface import Finish, PREFIX, plug
from gallery_fittings import TAG
from survey_parts import require

BLADE = '叶鞘至梢端'
STEP = .284
SPLIT = 5


def collider(*objects):
    vs,ts = [],[]
    for ob in objects:
        k = len(vs)
        vs.extend(ob.matrix_world@v.co for v in ob.data.vertices)
        ts.extend(tuple(k+i for i in t.vertices) for t in ob.data.loop_triangles)
    bvh = BVHTree.FromPolygons(vs,ts,all_triangles=True)
    def height(x,y):
        return bvh.ray_cast((x,y,1.),(0.,0.,-1.),1.17)
    return height


class Bank:
    def __init__(self):
        bpy.context.view_layer.update()
        sc = scene('31')
        self.turf = collider(sc.objects[TAG+'东阶前收口和草地'])
        self.slab = collider(*(sc.objects[TAG+k] for k in (
            '花栏外侧石和草沿','草缝汀步小径','贴廊弧路与东阶接面','浅石扇形拼花平台')))
        self.road = collider(sc.objects[TAG+'贴廊弧路与东阶接面'],
                             sc.objects[TAG+'泄水篦与双孔方盖'])
        self.stones = collider(sc.objects[TAG+'草缝汀步小径'])

    def level(self,x,y,minimum=-.073):
        hit = self.turf(x,y)[0]
        return max(minimum,hit.z) if hit else minimum

    def plant(self,x,y):
        hit,n,_,_ = self.turf(x,y)
        if hit is None or hit.z<.106 or abs(n.z)<.922:
            return None
        stone = self.slab(x,y)[0]
        if stone and stone.z>=hit.z-.007:
            return None
        return hit,n if n.z>0. else -n


def grass_material():
    f = Finish('湖畔暖季草坪·冬态',(.064,.159,.024),.79)
    height = f.node('Attribute')
    height.attribute_name = BLADE
    h = height.outputs['Fac']
    islands = f.node('NewGeometry').outputs['Random Per Island']
    shift = f.noise(.923,5)
    dark = (.018,.064,.009,1.)
    olive = f.mix((.127,.323,.034,1.),(.255,.356,.067,1.),islands,'MIX')
    tip = f.mix(olive,(.088,.276,.061,1.),f.ramp(shift,.34,.63,0.,1.),'MIX')
    base = f.mix(dark,tip,h,'MIX')
    winter = f.mix(base,(.235,.143,.043,1.),f.mul(f.ramp(islands,.933,.991,0.,1.),h),'MIX')
    cloud = f.mul(f.ramp(shift,.33,.703,.69,1.248),f.ramp(f.noise(13.,2),.32,.74,.64,1.204))
    colour = f.mix(winter,cloud)
    f.set('Base Color',colour)
    f.set('Specular IOR Level',.18)
    translucency(f,colour,.364)
    return f.ready()


def translucency(f,colour,amount):
    light = f.node('BsdfTranslucent',f.mix(colour,(1.43,1.56,1.17,1.)))
    leaf = f.node('MixShader',amount,f.bs.outputs[0],light.outputs[0])
    out = next(n for n in f.t.nodes if n.type=='OUTPUT_MATERIAL')
    plug(f.t,out.inputs['Surface'],leaf.outputs[0])


def tuft(seed,n,mat):
    rng = Random(8671+seed)
    u = rng.uniform
    vs,fs,height = [],[],[]
    # Shallow arch, twisted cross-section, then a pointed third triangle.
    for i in range(n):
        x,y = u(-.5,.5)*STEP,u(-.5,.5)*STEP
        if n<60:
            x,y = x/SPLIT,y/SPLIT
        h = u(.024,.065)
        heading,lean,wide = u(0.,tau),u(.21,1.185),u(.00086,.00229)
        j = len(vs)
        for r in (0.,.558,1.):
            run = h*lean*(.78*r*r+.22*r)
            a,b = x+cos(heading)*run,y+sin(heading)*run
            t = heading+u(-.65,.65)
            dx,dy = wide*(1.-r*r*.81)*sin(t),-wide*(1.-r*r*.81)*cos(t)
            z = h*r*(1.-.308*lean*r*r)-.0045
            if r<1.:
                vs.extend(((a+dx,b+dy,z),(a-dx,b-dy,z)))
                height.extend((r,r))
            else:
                vs.append((a,b,z))
                height.append(1.)
        fs.extend(((j,j+1,j+3,j+2),(j+2,j+3,j+4)))
    mesh = d.meshes.new(PREFIX+'地被丛%02d'%seed)
    mesh.from_pydata(vs,[],fs)
    mesh.materials.append(mat)
    attr = mesh.attributes.new(BLADE,'FLOAT','POINT')
    attr.data.foreach_set('value',height)
    require(not mesh.validate(verbose=False),'Blade shape')
    mesh.update()
    return mesh


def grouped():
    """Original blades and source points live in the same editable mesh.
    One screen-independent instancer, no external library or per-tuft objects.
    """
    tree = d.node_groups.new(PREFIX+'顺坡种植短草','GeometryNodeTree')
    for direction in ('INPUT','OUTPUT'):
        tree.interface.new_socket(name='草坪',in_out=direction,socket_type='NodeSocketGeometry')
    def node(kind,x,y):
        a = tree.nodes.new(kind)
        a.location = (x,y)
        return a
    def value(name,data_type,x,y):
        a = node('GeometryNodeInputNamedAttribute',x,y)
        a.data_type = data_type
        a.inputs['Name'].default_value = name
        return a.outputs['Attribute']
    link = tree.links.new
    inp,out = node('NodeGroupInput',-720,290),node('NodeGroupOutput',350,290)
    separate = node('GeometryNodeSeparateGeometry',-447,290)
    separate.domain = 'POINT'
    link(inp.outputs[0],separate.inputs['Geometry'])
    link(value('生长点','BOOLEAN',-720,75),separate.inputs['Selection'])
    plant = node('GeometryNodeInstanceOnPoints',55,290)
    link(separate.outputs['Selection'],plant.inputs['Points'])
    link(separate.outputs['Inverted'],plant.inputs['Instance'])
    rot = node('FunctionNodeEulerToRotation',-193,-112)
    link(value('草丛方向','FLOAT_VECTOR',-444,-112),rot.inputs[0])
    link(rot.outputs[0],plant.inputs['Rotation'])
    link(value('草丛比例','FLOAT_VECTOR',-218,-310),plant.inputs['Scale'])
    link(plant.outputs['Instances'],out.inputs[0])
    return tree


def populate(st,col,tree,mesh,pts):
    origin = Vector((-52.,116.,.217))
    n = len(mesh.vertices)
    mesh.vertices.add(len(pts))
    for i,(p,_,_) in enumerate(pts,n):
        mesh.vertices[i].co = p-origin
    attr = mesh.attributes.new('生长点','BOOLEAN','POINT')
    attr.data.foreach_set('value',[False]*n+[True]*len(pts))
    for j,label in enumerate(('草丛方向','草丛比例'),1):
        attr = mesh.attributes.new(label,'FLOAT_VECTOR','POINT')
        attr.data.foreach_set('vector',[0.]*(n*3)+[v for point in pts for v in point[j]])
    mesh.update()
    ob = d.objects.new(mesh.name,mesh)
    col.objects.link(ob)
    ob.location = origin
    ob.modifiers.new('沿地表法线布草','NODES').node_group = tree
    ob['丛数'] = len(pts)
    ob['每丛叶片'] = n//5
    ob['HZ2_依据'] = '一份可编辑草丛和独立生长点，路缘及石缝按实际铺地剪裁。草种、疏密与高度按照片估建。'
    st.objects.append(ob.name)


def scatter(st,bank):
    mat = grass_material()
    rng = Random(305)
    u = rng.uniform
    patches,edges,points = {},{},{}
    col = st.group('可隐藏·短草')
    up = Vector((0,0,1))
    count,blades = 0,0

    def place(hit,n,size,margin,width=1.018):
        nonlocal count,blades
        x,y,z = hit
        angle = rng.randrange(4)*pi/2+u(-.084,.084)
        h = 1.+.182*sin(13.26*x+2.9*sin(8*y))+.209*sin(7.303*y+4.128*x)
        pool = edges if margin else patches
        idx = rng.randrange(7 if margin else 13)
        if idx not in pool:
            pool[idx] = tuft(idx+(13 if margin else 0),rng.randint(26,45) if margin
                             else rng.randint(651,1041),mat)
        me = pool[idx]
        count += 1
        blades += len(me.vertices)//5
        m = up.rotation_difference(n).to_matrix()@Matrix.Rotation(angle,3,'Z')
        sz = size*h*u(.797,1.15)
        points.setdefault(me,[]).append((hit,tuple(m.to_euler()),(width,width,sz)))

    # Use a small tile at the edges, or where a full patch would bridge
    # a change in grade. All stones and the entire kerb participate in clipping.
    grid = ((0,0),(-1,-1),(1,-1),(-1,1),(1,1),(0,1),(0,-1),(1,0),(-1,0))
    # Continue downhill into the western bend. Keep the original template
    # order and cover margin even when the overhanging willow is hidden.
    for i in (*range(87),*range(-1,-33,-1)):
        for j in range(-28 if i>=68 else 0,140):
            x,y = -66.01+i*STEP,96.82+j*STEP
            q = bank.turf(x,y)[0]
            if q is None or q.z<.068:
                continue
            centre = bank.plant(x,y)
            if centre:
                p,n = centre
                def near(a,b):
                    test = bank.plant(x+.501*a*STEP,y+.501*b*STEP)
                    return test and abs((test[0]-p).dot(n))<.0041
                if all(near(*ab) for ab in grid[1:]):
                    place(p,n,1.,False)
                    continue
            for a in range(SPLIT):
                for b in range(SPLIT):
                    m = x+((a+.5)/SPLIT-.5)*STEP
                    k = y+((b+.5)/SPLIT-.5)*STEP
                    point = bank.plant(m,k)
                    if point:
                        cover = bank.stones(m+.046,k)[0] or bank.stones(m-.046,k)[0]
                        place(*point,.69 if cover else .93,True)
    # Short overhang at the slab edges. Follow the actual cuts, including
    # the wedge. Keep plant centres off stone and cluster only part of each gap.
    from gallery_drive import path_point
    for i in range(306):
        for j in range(-28,29):
            x,y,_ = path_point(.031*i+u(-.013,.013),.031*j+u(-.011,.011))
            test = bank.plant(x,y)
            if not test:
                continue
            hit,n = test
            if not any(bank.stones(x+.032*a,y+.032*b)[0] for a,b in grid[5:]):
                continue
            if any(bank.stones(x+.011*a,y+.011*b)[0] for a,b in grid[5:]):
                continue
            density = .62+.256*sin(8.51*x+3.3*y)+.171*sin(12.7*y)
            if rng.random()>density:
                continue
            # Narrow the patch, retaining the reach of the highest leaf tips.
            place(hit,n,u(.926,1.432),True,u(.375,.568))
    tree = grouped()
    for mesh,pts in points.items():
        populate(st,col,tree,mesh,pts)
    return dict(instances=count,sources=len(edges)+len(patches),blades=blades)
