# SPDX-License-Identifier: GPL-3.0-or-later
"""Garden junction on the walk from the seated figure to the gallery, scene 31.

Coordinates below are local metres. +Y follows the flags towards the steps.
The bevelled seat stones, benches and garden lights share one ground reference.
"""
from math import sin, cos, pi
from random import Random

import numpy as np
from mathutils import Matrix, Vector

from kit import Shape, d, scene, material
from survey_parts import clone, cut_components, place, require
from gallery_surface import Finish, PREFIX
from gallery_fittings import TAG

ORIGIN = (-56.91, 102.035, 0.)
ANGLE = .45 - pi/2
LAMP = (1.25, -1.35, .176)
EXTENSION = .071
# Seat centre, angle relative to the path, and location in the two views.
SEATS = ((1.60,-3.05,.125,'草侧'),(-.41,-5.645,.447,'临水'))
FLAG = '草缝汀步 · 湖畔坐像小广场'
OLD = '石脚木长凳与草坪矮灯'
CLONE = '广场其余石凳与灯'
COURSES = (3796,3824,3840,3868,3884,3900,3916,3932,3960,3976,3992,4008,4024)
NOTE = '沿汀步回望长廊，临水凳先于草侧凳，矮灯与花灌在后。按路宽、板缝及多帧视差估位，非实量。'


def frame():
    return place(*ORIGIN,ANGLE)


def add(st, label, g, *, group='汀步岔口', pivot=(0.,0.,0.), turn=0., note=NOTE):
    ob = st.add(group,label,g,(0.,0.,0.),angle=ANGLE+turn,note=note)
    ob.location = frame() @ Vector(pivot)
    return ob


def retain(changes):
    """Remove only the selected original components in the two copies for 31."""
    require(OLD not in changes,'Seat replacement duplicated')
    other = changes[OLD] = clone(OLD,PREFIX+CLONE)
    centre = sum((other.matrix_world@v.co for v in other.data.vertices[200:208]),Vector())/8
    require((centre-Vector((-60.58,101.231,.109))).length<.006,'Check the existing shore seat')
    import gallery_trail as trail
    def indices(cuts):
        return [j for a,b in cuts for j in range(a,b)]
    cut_components(other,indices(((200,400),)+trail.SEAT_CUTS),888)
    other['HZ2_依据'] = '保留南径的旧木凳和五盏草坪灯，实拍岔口和刻石旁的石脚木条凳单独重建。'
    flags = changes[FLAG]
    cut_components(flags,indices(((COURSES[0],COURSES[-1]),)+trail.FLAG_CUTS),9284)
    # V11 follows a different approach west of the tower. Only the
    # isolated 364 vertices of that old row of slabs are superseded.
    edge = flags.matrix_world@flags.data.vertices[4720].co
    require((edge.xy-Vector((-80.157,83.647))).length<.003,'Recheck lawn fork curb')
    cut_components(flags,range(4720,5084),6380)
    trail.retain(changes)
    flags['HZ2_依据'] = '岔口前十二排保留原铺装边界。坐像至弧阶另铺错缝长短板，其他石板沿用旧网格。'


def rings(g, rows, mat, smooth=False):
    """Following courses of the same outline, CCW looking down."""
    n = len(rows[0])
    faces = []
    for j in range(len(rows)-1):
        for k in range(n):
            i,r = j*n+k,j*n+(k+1)%n
            faces.append((i,r,r+n,i+n))
    start = n*(len(rows)-1)
    faces.extend((tuple(reversed(range(n))), tuple(range(start,start+n))))
    g.solid([p for row in rows for p in row],faces,mat,range(len(faces)-2) if smooth else ())


def block(g, loop, low, high, mat, lip=.004):
    """Cut a small chamfer into the stone. Do not widen the survey outline."""
    mid = sum(loop,Vector((0.,0.)))/len(loop)
    def layer(z,shrink):
        return [(*(p+(mid-p).normalized()*shrink),z) for p in loop]
    rings(g,[layer(low,0.),layer(high-lip,0.),layer(high,1.55*lip)],mat)


def split(points,normal,offset,side):
    keep = []
    for a,b in zip(points,points[1:]+points[:1]):
        left,right = a.dot(normal)-offset,b.dot(normal)-offset
        i,j = left*side>=0,right*side>=0
        if i:
            keep.append(a)
        if i!=j:
            keep.append(a.lerp(b,left/(left-right)))
    return [p for i,p in enumerate(keep) if (p-keep[i-1]).length>.0018]


def flags(st):
    """Re-use each original top polygon, including the clipped turning edges."""
    src = scene('01').objects[FLAG]
    basis = frame().inverted()@src.matrix_world
    mats = [d.materials[PREFIX+'汀步花岗石'+str(i)] for i in range(4)]
    g = Shape()
    cuts = (.265,-.163,.239,-.279,.37,-.18,.264,-.062,.027,-.31,.249,-.239)
    rows = []
    for first,end in zip(COURSES,COURSES[1:]):
        n = (end-first)//4
        p = [basis@v.co for v in src.data.vertices[first:first+n]]
        h = p[0].z
        pts = [a.xy for a in p]
        require(n in (4,7) and .188<h<.202 and max(abs(v.z-h) for v in p)<.001,
                'Survey flag changed '+str(first))
        rows.append((pts,h))
    seams = []
    for (a,_),(b,_) in zip(rows,rows[1:]):
        # Mitre only inside the old outlines. The outer corners used to
        # overlap where adjacent rows turn at different angles.
        left = (a[2]+b[3])*.5
        right = (a[1]+b[4%len(b)])*.5
        axis = (right-left).normalized()
        v = Vector((-axis.y,axis.x))
        seams.append((v,left.dot(v)))
    for i,(pts,h) in enumerate(rows):
        u = (pts[1]-pts[2]).normalized()
        x = .5*(pts[1]+pts[2]).dot(u)+cuts[i]
        if i:
            v,z = seams[i-1]
            pts = split(pts,v,z+.009,1)
        if i<len(seams):
            v,z = seams[i]
            pts = split(pts,v,z-.009,-1)
        for side in (-1,1):
            part = split(pts,u,x+.014*side,side)
            require(len(part)>=4,'Clipped flag outline')
            block(g,part,.124,h,mats[(i+2+(side==1))%4])
    for x,y,angle,name in SEATS:
        turn = Matrix.Rotation(angle,2)
        if x>0:
            rows = ((-.856,-.632),(-.372,-.684),(.083,-.681),(.56,-.681),(.922,-.653))
            outer = .307
        else:
            rows = ((-.897,.337),(-.58,.316),(-.062,.319),(.507,.348),(.906,.419))
            outer = -.307
        for i,((a,l),(b,r)) in enumerate(zip(rows,rows[1:])):
            outline = [(l,a+.009),(outer,a+.009),(outer,b-.009),(r,b-.009)]
            if x<0:
                outline.reverse()
            block(g,[Vector((x,y))+turn@Vector(p) for p in outline],
                  .107,.191+(i%3)*.0007,mats[(i+1)%4])
    ob = add(st,'岔口错缝汀步和凳下铺石',g,
             note='原石路十二排内错缝，转折处裁齐互压的石角，顶高不变。照片可见一长一短的铺法和凳脚下的横向加宽，分片与缝宽估计。')
    ob['原石排数'] = len(cuts)
    ob['新增分片'] = len(cuts)*2+8


def grade(x,y):
    """Taper the original low lawn up to the new stones and planted pockets."""
    def smooth(t):
        a = max(0.,min(t,1.))
        return a*a*(3.-2.*a)
    def mound(u,v,w,h):
        return smooth(1.-((x-u)/w)**2-((y-v)/h)**2)
    lip = .161+.006*sin(3.1*y+.7*x)*sin(2.3*x-1.12*y)
    lip += .092*mound(2.85,-2.13,1.64,1.74)+.036*mound(1.75,-.96,.88,.89)
    lip += .047*mound(3.25,-4.93,1.86,1.35)+.025*mound(-1.53,-3.55,.78,1.46)
    # Flat surrounds of the two pads and a small collar under the path lamp.
    flat = .171+.0025*cos(4.3*x+3.4*y)
    t = max(mound(1.59,-3.14,1.12,1.75),mound(-.47,-5.56,1.2,1.61))
    lip += (flat-lip)*t
    lip += (.177-lip)*mound(*LAMP[:2],.34,.36)
    end = .735-.166*max(0.,x-1.3)
    dist = min((x+2.053)/.842,(4.58-x)/1.33,(end-y)/.37,(y+7.45)/1.21)
    return -.114+(lip+.114)*smooth(dist)


def soil(x,y):
    """Worn grass and humus under the two shrubs. Keep the margin irregular."""
    q = min(((x-1.875)/.853)**2+((y+1.197)/.622)**2,
            ((x-2.619)/.669)**2+((y+.923)/.482)**2,
            ((x+1.412)/.434)**2+((y+2.24)/1.39)**2)
    edge = q+.115*sin(x*19.-y*3.5)*cos(21.*y+7.*x)+.076*sin(32.*x+21.*y)
    return max(0.,min(1.,1.26-1.28*edge))


def verge(st):
    """A single closed berm. The original base and pond remain untouched."""
    g = Shape()
    nx,ny = 55,67
    vs = [(x,y,grade(x,y)) for y in np.linspace(-7.52,.79,ny)
          for x in np.linspace(-2.12,4.63,nx)]
    n = len(vs)
    faces = []
    for j in range(ny-1):
        for i in range(nx-1):
            k = j*nx+i
            faces.extend(((k,k+1,k+nx+1),(k,k+nx+1,k+nx)))
    vs.extend((x,y,-.156) for x,y,z in vs[:n])
    top = len(faces)
    faces += [(i+n,k+n,j+n) for i,j,k in faces]
    rim = [*range(nx-1),*range(nx-1,n-nx,nx),*range(n-1,n-nx,-1),*range(n-nx,0,-nx)]
    for a,b in zip(rim,rim[1:]+rim[:1]):
        faces.append((a,a+n,b+n,b))
    mat = d.materials[PREFIX+'短草与裸土'].copy()
    mat.name = PREFIX+'岔口草色与树下腐土'
    tree = mat.node_tree
    bs = next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    shade = bs.inputs['Base Color']
    coverage = tree.nodes.new('ShaderNodeAttribute')
    coverage.attribute_name = '灌下积土'
    coverage.location = (bs.location.x-510,bs.location.y+501)
    node = tree.nodes.new('ShaderNodeMixRGB')
    node.location = (bs.location.x-230,bs.location.y+240)
    node.blend_type = 'MULTIPLY'
    node.inputs[0].default_value = 1.
    if shade.is_linked:
        tree.links.new(shade.links[0].from_socket,node.inputs[1])
    else:
        node.inputs[1].default_value = shade.default_value
    tree.links.new(coverage.outputs['Color'],node.inputs[2])
    tree.links.new(node.outputs[0],shade)
    g.solid(vs,faces,mat,range(top))
    ob = add(st,'岔口凳侧缓坡',g,note='两侧草面缓起至石脚与根颈，灌下稀疏露土。按原地表和铺石顶面插值。')
    layer = ob.data.color_attributes.new(name=coverage.attribute_name,type='FLOAT_COLOR',domain='POINT')
    mask = np.array([soil(x,y) for x,y,z in vs],dtype='f')
    layer.data.foreach_set('color',np.column_stack((1.17-.28*mask,.91-.63*mask,
                                                  .867-.39*mask,np.ones_like(mask))).ravel())


def seat_finishes():
    # The grain is in the object's coordinates, along each of the four strips.
    wood = []
    for i,base in enumerate(((.091,.060,.049),(.083,.058,.053),(.071,.046,.037))):
        f = Finish('岔口旧木'+str(i),base,.725)
        p = f.node('TexCoord').outputs['Object']
        def fibres(x,y,z):
            node = f.node('VectorMath',p,(x,y,z))
            node.operation = 'MULTIPLY'
            return f.noise(1.,3.5,.58,node.outputs[0])
        veins = fibres(89.,3.1,69.)
        fibre = fibres(524.,10.,371.)
        split = f.ramp(veins,.603,.663,0.,.82)
        worn = f.mix(f.tint,(.176,.155,.132,1.),f.ramp(fibre,.32,.87,.02,.72),'MIX')
        f.set('Base Color',f.mix(worn,(.023,.014,.009,1.),split,'MIX'))
        f.set('Roughness',f.ramp(fibre,.19,.74,.58,.84))
        f.relief(f.add(fibre,f.mul(veins,1.5)),.0016,.56)
        wood.append(f.ready())
    f = Finish('岔口石脚剁面',(.193,.166,.157),.87)
    pits = f.noise(97.,2.3)
    grit = f.noise(337.,1.3)
    patches = f.noise(6.7,4.1)
    chips = f.ramp(f.add(pits,f.mul(grit,.591)),.628,.965,.191,1.47)
    foot = f.ramp(f.node('SeparateXYZ',f.pos).outputs['Z'],.17,.295,.45,1.)
    f.set('Base Color',f.mix(f.tint,f.mul(chips,foot,f.ramp(patches,.26,.78,.69,1.21))))
    f.relief(f.add(chips,grit),.0045,.716)
    return wood, f.ready(), material(PREFIX+'长凳钉头',(.239,.214,.16),.42,.73)


def seating(st):
    wood,stone,pin = seat_finishes()
    from gallery_trail import BENCHES
    for j,(x,y,ang,key) in enumerate(SEATS+BENCHES):
        g = Shape()
        for side in (-1,1):
            # The inner shoulder carries the wood. The end stone is slightly
            # higher than the slats and appears as a full-height rectangular face.
            yz = [(.572,.189),(.786,.189),(.786,.643),(.78,.649),(.672,.649),
                  (.666,.643),(.666,.581),(.578,.581),(.572,.575)]
            if side<0:
                yz = yz[::-1]
            rows = []
            for u in (-.222,-.218,.218,.222):
                b = .004 if abs(u)>.22 else 0.
                rows.append([(u,side*(v+b*(1. if v<.67 else -1.)),z+b*(1. if z<.3 else -1.))
                             for v,z in yz])
            rings(g,rows,stone)
        for k in range(4):
            xc = (k-1.5)*.101
            # Mitred arrises continue round all four sides, with daylight in the gaps.
            profile = [(-.039,.581),(.039,.581),(.042,.584),(.042,.631),
                       (.038,.635),(-.038,.635),(-.042,.631),(-.042,.584)]
            rings(g,[[(xc+a,v,z) for a,z in profile[::-1]] for v in (-.664,.664)],wood[(k+j)%3])
            for side in (-1,1):
                y0 = side*.61
                g.rod((xc,y0,.628),(xc,y0,.6356),.0064,pin,12)
                g.rod((xc,y0,.6356),(xc,y0,.6364),.0064,pin,12,.0049)
        ob = add(st,key+'四板木凳',g,pivot=(x,y,0.),turn=ang,
                 note='两侧均为四根旧木条、两端整块凿面石脚，中间透空。木条承口、榫接与钉头尺寸估计。')
        if j>=len(SEATS):
            ob.matrix_world = place(x,y,.026,ang)
        ob['坐板数'] = 4
        ob['石脚数'] = 2


ROCKS = (
    ('灯后小石',1.164,-.936,.36,.285,.263,.51),
    ('阔叶下斜石',1.827,-.739,.608,.427,.789,-.69),
    ('临水凳后湖石',-1.364,-3.838,.748,.685,.623,1.59),
    ('临水凳脚卵石',-.894,-4.29,.365,.34,.198,-.02),
)


def boulders(st):
    """Independent facets from the same weathered stone as the gallery entrance."""
    from gallery_stones import PATINA
    src = scene('31').objects[PREFIX+'点苔小石02']
    for i,(label,x,y,w,b,h,ang) in enumerate(ROCKS):
        obj = src.copy()
        obj.data = mesh = src.data.copy()
        obj.name = mesh.name = PREFIX+label
        st.group('园石').objects.link(obj)
        st.objects.append(obj.name)
        q = np.empty((len(mesh.vertices),3),dtype='f')
        mesh.vertices.foreach_get('co',q.ravel())
        # Keep undercuts and weathering. Turn and shear individual ledges.
        q *= np.array((w/.457,b/.36,h/.284),dtype='f')
        t = q[:,2]/h
        q[:,0] += w*((.04,-.22,.118,.063)[i]*t+.027*np.sin(6*t+2*i))
        q[:,1] += b*((.085,.078,-.121,-.143)[i]*t+.022*np.sin(4*t-1.3*i))
        mesh.vertices.foreach_set('co',q.ravel())
        mesh.update()
        require(mesh.color_attributes.get(PATINA) is not None,'Missing mineral relief')
        obj.matrix_world = frame()@place(x,y,grade(x,y)-.019,ang)
        obj['HZ2_依据'] = '低石在灯后，斜立石在开花灌木与圆灌之间。临水凳后见较高岸石和几块低石。露出高度与背面估计。'


def grass(st):
    """Shorter than the gallery grass. Keep plant centres off the flagstones."""
    from gallery_grass import collider, populate, tuft
    sc = scene('31')
    ground = collider(sc.objects[PREFIX+'岔口凳侧缓坡'])
    # Test actual top polygons, including the extension below each stone foot.
    paving = collider(*(sc.objects[PREFIX+n] for n in ('岔口错缝汀步和凳下铺石','汀步岔口接色')))
    blockers = collider(*(sc.objects[PREFIX+r[0]] for r in ROCKS))
    group = st.group('可隐藏·短草')
    template = next(ob for ob in group.objects if ob.get('丛数'))
    node_tree = template.modifiers[0].node_group
    mat = template.data.materials[0]
    rng = Random(2761)
    batches = [[] for _ in range(3)]
    local = frame()
    up = Vector((0.,0.,1.))
    def clear(x,y):
        if (x-LAMP[0])**2+(y-LAMP[1])**2<.009:
            return None
        if soil(x,y)>.61+.171*sin(x*31.+y*76.):
            return None
        p = local@Vector((x,y,0.))
        hit,n,_,_ = ground(p.x,p.y)
        if hit is None or hit.z<.118 or n.z<.965:
            return None
        if paving(p.x,p.y)[0] or blockers(p.x,p.y)[0]:
            return None
        return hit,n

    def plant(hit,kind):
        p,n = hit
        yaw = rng.randrange(4)*pi/2 + ANGLE + rng.uniform(-.094,.094)
        rot = up.rotation_difference(n).to_matrix()@Matrix.Rotation(yaw,3,'Z')
        size = rng.uniform(.43,.788)
        batches[kind].append((p,tuple(rot.to_euler()),(.892,.892,size)))

    for i in range(25):
        for j in range(29):
            x,y = -1.846+.248*i,-6.983+.248*j
            centre = clear(x,y)
            if centre and all(clear(x+.131*a,y+.131*b) for a in (-1,1) for b in (-1,1)):
                plant(centre,rng.randrange(2))
            else:
                for a in (-2,-1,0,1,2):
                    for b in (-2,-1,0,1,2):
                        p = clear(x+.05*a,y+.05*b)
                        if p:
                            plant(p,2)
    density = (341,419,17)
    for i,pts in enumerate(batches):
        require(pts,'No grass at junction')
        mesh = tuft(30+i,density[i],mat)
        mesh.name = PREFIX+'地被丛·岔口'+str(i)
        populate(st,group,node_tree,mesh,pts)
    return dict(instances=sum(map(len,batches)),sources=len(batches),
                blades=sum(len(pts)*n for pts,n in zip(batches,density)))


def install(st):
    from kit import bpy
    import gallery_blossom
    flags(st)
    seating(st)
    boulders(st)
    bpy.context.view_layer.update()
    patches = grass(st)
    gallery_blossom.install(st)
    return patches


def verify():
    """Read both files after reopening. Probe every support and the reverse walk."""
    from gallery_grass import collider
    sc,src = scene('31'),scene('01')
    def obj(label):
        return sc.objects[PREFIX+label]

    require(OLD not in sc.objects and len(src.objects[OLD].data.vertices)==888
            and len(obj(CLONE).data.vertices)==440,'Former seat or light group')
    require(FLAG not in sc.objects and len(src.objects[FLAG].data.vertices)==9284
            and len(obj('汀步岔口接色').data.vertices)==9284-(COURSES[-1]-COURSES[0])-2676-364,
            'Junction original changed')
    rows = obj('岔口错缝汀步和凳下铺石')
    require(rows.get('原石排数')==12 and rows.get('新增分片')==32,'Junction course count')
    floor = collider(rows)
    lawn = collider(obj('岔口凳侧缓坡'))
    seats = []
    for x,y,ang,key in SEATS:
        ob = obj(key+'四板木凳')
        seats.append(ob)
        require(len(ob.data.vertices)==520 and ob['坐板数']==4 and ob['石脚数']==2,'Bench solids')
        cast = collider(ob)
        for i in range(-3,4):
            p = ob.matrix_world@Vector((.0505*i,0.,0.))
            q = cast(p.x,p.y)[0]
            require((q and abs(q.z-.635)<.001) if i%2 else q is None,'Board or slot '+key)
        for u in (-.183,.183):
            for v in (-.736,-.594,.594,.736):
                p = ob.matrix_world@Vector((u,v,.189))
                q = floor(p.x,p.y)[0]
                require(q and 0.<q.z-p.z<.006,'Bench footing '+str((key,u,v)))
    lamp = sc.objects[TAG+'绿漆矮灯']
    p = frame()@Vector(LAMP)
    q = lawn(p.x,p.y)[0]
    high = collider(lamp)(p.x,p.y)[0]
    require(q and abs(p.z-q.z)<.006 and high and abs(high.z-p.z-.673*.798-EXTENSION)<.002,
            'The fork light must touch grass')
    plants = [obj(k) for k in ('灯旁低灌和花枝','临水弓枝与疏叶')]
    for ob in plants:
        require(ob['HZ2_叶片数']>180 and ob.data.uv_layers.active,'Leaf blades or cuticle coordinates')
    season = obj('灯旁零星花与落瓣')
    require(season['花头数']==4 and season['花苞数']==2 and
            season.users_collection[0]!=plants[0].users_collection[0],'Seasonal bloom switch')
    # The regular gallery walk ends at the fork. Sample all twelve additional
    # courses here, including the turn past the stone foot of the water seat.
    source = src.objects[FLAG]
    blockers = [*seats,*plants,lamp,season,*(obj(r[0]) for r in ROCKS),
                *(obj('汀步远景%02d'%i) for i in (2,4,14))]
    transforms = [(ob,ob.matrix_world.inverted()) for ob in blockers]
    checks = 0
    for first,end in zip(COURSES,COURSES[1:]):
        n = (end-first)//4
        a,b,c,e = [source.matrix_world@source.data.vertices[first+i].co for i in (1,2,3,4%n)]
        for offset in (-.427,0.,.427):
            q = .25*(a+b+c+e)+(a-b).normalized()*offset
            paved = floor(q.x,q.y)[0]
            soil = lawn(q.x,q.y)[0]
            require(paved and abs(paved.z-q.z)<.007 and (soil is None or soil.z<paved.z),
                    'Stone surface at the junction '+str((first,offset)))
            for ob,inv in transforms:
                p = inv@(q+Vector((0.,0.,.049)))
                direction = inv.to_3x3()@Vector((0.,0.,1.951))
                require(not ob.ray_cast(p,direction.normalized(),distance=direction.length)[0],
                        'New planting blocks a flagstone '+ob.name)
            checks += 1
    return dict(courses=12,slabs=32,seats=2,boards=8,foot_samples=16,walk_samples=checks,
                leaves=[p['HZ2_叶片数'] for p in plants],flowers=season['花头数'])
