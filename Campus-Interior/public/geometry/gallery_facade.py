# SPDX-License-Identifier: GPL-3.0-or-later
"""Laboratory setback, the garden windows and the west roof in scene 31.

Four approaches to the entrance fix the lower cornice and sash heights.
The upper pair of windows, small light and barred opening are on the rear
plane. The depth of the closed parapet and the blind return is estimated.
"""
import bmesh
from mathutils import Matrix, Vector

from kit import Shape, d, scene
from gallery_fittings import TAG, finish
from gallery_lab import BAYS, BRICK_COLOURS, FACET, FRAME, JUNCTION, LAB, WINDOW, YAW, front, sloping
from gallery_surface import Finish, PREFIX, stone
from survey_parts import beam, clone, cuboid, require, section, tree


ROOF = '坡顶 · 通风长廊'
FOLDED = '实验楼西坡与退台压顶'
BODY = '后楼、二层侧墙与收口'
MASONRY = '实验楼花园面砖和过梁'
LOW = '实验楼二层白框及上亮'
HIGH = '退台铝窗与三层防护栅'
WEST = '西端竖窗和窗下浅板'
TRIM = '实验楼两道檐口与滴水'
VENT = '通风坡顶山墙与折回檐'
GROUP = '实验楼花园立面'
CROSSED = (617,618,619,622,623,624,627,628,629)
PIECES = (BODY,MASONRY,LOW,HIGH,WEST,TRIM,VENT)

# At the floor-to-floor joints the wings share the original shell.
SIDE = -79.903
SHIFT = .192
RETURN = -70.339
END = 164.822
LOW_Z = ((6.589,8.214),(8.484,9.281))
SMALL = ((-72.065,-70.739),(-67.815,-66.661))
REAR_BAYS = ((-79.225,-76.855),(-76.025,-73.646))
REAR_LIGHT = (-72.373,-71.052)
THIRD_Z = ((10.987,12.596),(12.868,13.669))
FOURTH_Z = ((15.422,17.035),(17.303,18.090))
SIDE_BAY = (158.588,160.354)
BRICK = '清水砖与灰白砂浆'
TOP = 10.313
FRONT = -.142
REC = .154
FACE = .138
RIDGE_SCALE = .731


def rear(x):
    return 157.397+.035*(x+80.)


def _move_roof(ob):
    """Cut only the crossing strips in the high roof, keeping their east ends.

    The parapets of A and B are separate from C. C also carries a pair of
    sloping tile sheets, hip and ridge battens. Turn these with the first
    classroom and stop short of the existing row of plant at y=151.944.
    """
    mat = ob.matrix_world.copy()
    inv = mat.inverted()
    bm = bmesh.new()
    try:
        bm.from_mesh(ob.data)
        base = list(bm.verts)
        require(len(base)==9114 and abs((mat@base[528].co).x+70.2323)<.002 and
                abs((mat@base[4378].co).z-21.0433)<.002,'Science roof revision')
        west = []
        pitches = [next(iter(base[4185].link_faces))]
        # These rectangular strips, the two pitches and the ridge tube
        # cross the return. Their end planes are normal to the long axis.
        for i,n in ((0,8),(40,8),(48,8),(72,8),(432,8),(464,8),(496,8),
                    (528,4),(2443,4),(4358,20),(4378,8)):
            vs = set(base[i:i+n])
            fs = {f for v in vs for f in v.link_faces}
            es = {e for v in vs for e in v.link_edges}
            require(fs and all(v in vs for f in fs for v in f.verts) and
                    all(v in vs for e in es for v in e.verts),'Roof strip connectivity')
            geom = [item for group in (vs,es,fs) for item in sorted(group,key=lambda q:q.index)]
            copy = bmesh.ops.duplicate(bm,geom=geom)
            half = [v for v in copy['geom'] if isinstance(v,bmesh.types.BMVert)]
            require(len(half)==n,'Roof strip copy')
            for block,is_west in ((half,True),(vs,False)):
                for v in block:
                    p = mat@v.co
                    if (p.x>JUNCTION)==is_west:
                        p.x = JUNCTION
                        v.co = inv@p
            west.extend((v,i>=528) for v in half)
            if i in (528,2443):
                pitches.append(next(iter(half[0].link_faces)))
        for i,v in enumerate(base[:4386]):
            p = mat@v.co
            if 208<=i<432:
                if p.y<146.:
                    p.y += (rear(p.x)+.183-144.668 if i<320 else front(p.x)-143.917)
                    if i>=320 and p.z>10.344:
                        p.z = 10.344+.562*(p.z-10.344)
                    v.co = inv@p
            elif p.x<JUNCTION-.001 and p.y<150.:
                west.append((v,i>=528))
        for v,pitched in west:
            p = mat@v.co
            if p.y>=150.:  # north edge of the split waterproof membrane
                continue
            if pitched:
                p.y = front(p.x)+.157+(p.y-143.7406)*RIDGE_SCALE
                if p.z>21.192:
                    p.z = 21.1884+(p.z-21.1884)*RIDGE_SCALE
                require(p.y<151.92,'Ventilator to plant separation')
            else:
                p.y += front(p.x)+.036-143.619
            v.co = inv@p
        # Close the new single-sheet tiles and the short hip at the west
        # end. Keep the original strip of battens just above the pitches.
        for f in pitches:
            top = list(f.verts)
            low = [bm.verts.new(inv@(mat@v.co-Vector((0,0,.019)))) for v in top]
            bm.faces.new(low[::-1]).material_index = f.material_index
            for i in range(len(top)):
                edge = [low[i-1],low[i],top[i],top[i-1]]
                bm.faces.new(edge).material_index = f.material_index
        require(len(bm.verts)==9217,'Science roof split count')
        bm.normal_update()
        bm.to_mesh(ob.data)
    finally:
        bm.free()
    ob.data.update()


def originals():
    ob = clone(ROOF,TAG+FOLDED)
    require(ob.data!=scene('01').objects[ROOF].data,'Local laboratory roof')
    _move_roof(ob)
    ob['HZ2_依据'] = '南檐随新墙退回，主屋面东端、北檐与设备不动。高处通风坡顶随楼身折转，西段坡宽按现有机组净距收窄。'
    # One row of old windows would cross the terrace and the next two
    # rows land on the uninterrupted west brickwork of the high wing.
    return {ROOF:ob,**{WINDOW+str(i):None for i in CROSSED}}


def _setback(wall):
    sc = scene('31')
    ob = sc.objects[TAG+FACET]
    me = ob.data
    require(list(ob.users_scene)==[sc] and me.users==1 and
            me!=scene('01').objects[LAB].data and len(me.vertices)==2068,
            'Laboratory shell must be local to scene 31')
    m = ob.matrix_world.copy()
    inv = m.inverted()
    # Only the four top corners of the former middle volume descend.
    # The two original upper walls stand back by one reveal. The recess
    # below, classroom end, UV layers and all connections stay intact.
    for j in range(12,16):
        v = me.vertices[j]
        p = m@v.co
        require(abs(p.z-16.48126)<.002 and -74.38<p.x<-68.39 and
                (abs(p.y-front(p.x)-.017)<.003 or abs(p.y-163.86546)<.002),
                'Middle wing top')
        p.z = TOP
        v.co = inv@p
    # Recolour just the garden side of each wing. The lower panels, east
    # and north walls, awnings and copper rainwater gear keep their slots.
    selected = []
    pocket = set()
    for f in me.polygons:
        if f.material_index!=0 or len(f.vertices)!=4:
            continue
        xyz = [m@me.vertices[i].co for i in f.vertices]
        if min(q.z for q in xyz)<4.94:
            continue
        for x0,x1,offset in ((-79.393,-73.813,0.),(-74.377,-68.400,.017),
                             (-70.371,JUNCTION,.036)):
            if (abs(min(q.x for q in xyz)-x0)<.003 and abs(max(q.x for q in xyz)-x1)<.003
                    and all(abs(q.y-front(q.x)-offset)<.002 for q in xyz)):
                selected.append(f)
                if x0<-74.:
                    pocket.update(f.vertices)
    require(len(selected)==3,'Laboratory garden panels')
    require(len(pocket)==8,'Garden backing corners')
    for i in sorted(pocket):
        v = me.vertices[i]
        p = m@v.co
        p.y += REC
        v.co = inv@p
    me.materials.append(wall)
    for f in selected:
        f.material_index = len(me.materials)-1
    me.update()
    ob['HZ2_退台'] = '中段四个顶点降至二层，后部按另件补回。两段高墙收进窗套，三处朝园高墙独立换面砖，原网格连接不变。'



def _bricks():
    """Garden walls share metre-scale joints in both directions."""
    if PREFIX+BRICK in d.materials:
        return d.materials[PREFIX+BRICK]
    f = Finish(BRICK,BRICK_COLOURS[0],.731)
    # Project the visible stretcher courses onto XZ or YZ. Adjacent planes
    # remain on the same bond even when the shell has a different origin.
    xyz = f.node('SeparateXYZ',f.pos).outputs
    normal = f.node('SeparateXYZ',f.node('NewGeometry').outputs['Normal']).outputs[0]
    side = f.math('GREATER_THAN',f.math('ABSOLUTE',normal),.68)
    u = f.add(xyz[0],f.mul(side,f.math('SUBTRACT',xyz[1],xyz[0])))
    uv = f.node('CombineXYZ',u,f.add(xyz[2],.042),0.).outputs[0]
    brick = f.node('TexBrick',uv)
    brick.offset = .5
    brick.offset_frequency = 2
    light = tuple(1.067*q for q in BRICK_COLOURS[1])
    dark = tuple(1.038*q for q in BRICK_COLOURS[3])
    for socket,val in [('Color1',(*light,1.)),('Color2',(*dark,1.)),
                       ('Mortar',(.331,.231,.183,1.)),('Scale',1.),('Mortar Size',.00225),
                       ('Mortar Smooth',.83),('Bias',-.03),('Brick Width',.2244),
                       ('Row Height',.0567)]:
        brick.inputs[socket].default_value = val
    tile,factor,rough = f.tile('concrete_floor_03',2.093,.28,.134)
    dust = f.noise(2.37,3.71)
    sand = f.noise(132.,2.34)
    streak = f.noise(2.83,3.16,.656,f.node('CombineXYZ',u,
                       f.mul(xyz[2],.139),0.).outputs[0])
    tint = f.mul(factor,f.ramp(dust,.23,.73,.944,1.071),
                 f.ramp(streak,.623,.81,1.,.875),f.ramp(sand,.26,.74,.883,1.157))
    f.set('Base Color',f.mix(brick.outputs[0],tint))
    f.set('Roughness',f.ramp(rough,.06,.81,.594,.869))
    f.set('Specular IOR Level',.297)
    base = f.relief(f.add(tile,f.mul(sand,.36)),.00071,.425)
    f.relief(f.math('SUBTRACT',1.,brick.outputs[1]),.0036,.71,base)
    return f.ready()


class _Palette:
    def __init__(self):
        self.wall = _bricks()
        self.coping = stone('实验楼檐口花灰水泥',(.375,.357,.327),1.71,.211,.0018)
        self.joint = stone('檐板发黑的滴水',(.097,.084,.068),1.52,.127,.00076)
        self.cap = stone('实验楼粉灰檐板',(.572,.534,.465),2.65,.088,.00082)
        self.pale = stone('西立面浅色窗裙',(.437,.401,.348),1.63,.109,.00071)
        self.grey = stone('后楼防水层',(.209,.187,.166),1.88,.186,.00153)
        self.shadow = finish('实验楼深色窗槽',(.037,.028,.025),.61)
        self.gasket = finish('白铝窗密封边',(.047,.042,.04),.54)
        self.sill = finish('实验楼白铝窗台',(.543,.526,.486),.381,.241)
        self.white = finish('实验楼旧白铝型材',(.782,.771,.724),.327,.226)
        self.inner = finish('实验楼白铝内轨',(.343,.336,.322),.43,.286)
        self.guard = finish('三楼浅灰护窗钢条',(.671,.647,.589),.43,.367)
        self.ridge = finish('西檐青灰脊条',(.101,.108,.107),.68)
        self.slate = finish('西坡瓦下收边',(.165,.171,.169),.71)
        self.tint = [finish('实验楼天光窗'+str(i),rgb,.165+.011*i,.13)
                     for i,rgb in enumerate(((.034,.051,.082),(.072,.087,.116),
                                             (.178,.216,.267),(.253,.297,.354)))]
        self.sky = finish('实验楼玻璃叠影',(.181,.241,.267),.145,.068,.257)
        self.frost = finish('实验楼浅雾小气窗',(.303,.282,.237),.39,.061)
        self.cloth = finish('实验楼烟灰窗帘',(.075,.085,.108),.761)
        self.light = finish('楼内日光灯反光',(.68,.701,.671),.29,.09)
        self.dark = finish('窄气窗叶片',(.078,.065,.055),.63,.217)


def _lean(x,y):
    # The west wall is a little oblique to the two south fronts. The
    # visible return is wider at the back than beside the white pier.
    return x+SHIFT*max(0.,157.39-y)/(157.39-front(SIDE)) if x<-79.64 else x


def _rear(g):
    g.verts[:] = [(x,rear(x)+y,z) for x,y,z in g.verts]
    return g


def _west(g):
    # Looking east, the observer's right points south.
    g.verts[:] = [(SIDE+y,-s,z) for s,y,z in g.verts]
    return g


def _body(st,m):
    g = Shape()
    # Put back the unobserved north end of B up to the original coping.
    old = scene('01').objects[LAB]
    mat = scene('31').objects[TAG+FACET].matrix_world
    xyz = [mat@old.data.vertices[j].co for j in (8,14)]
    p,q = xyz
    cuboid(g,p.x,157.799,TOP-.002,q.x,q.y,q.z,m.wall)
    # A closed block behind the surveyed high windows. Its east end buries
    # in C without altering that wing, the rear stays inside the old lot.
    x0,x1 = SIDE+.207,RETURN+.028
    section(g,[(x0,rear(x0)+.018),(x1,rear(x1)+.018),
               (x1,163.791),(x0,163.791)],10.306,19.678,m.wall)
    section(g,[(x0-.028,rear(x0)+.064),(x1,rear(x1)+.064),
               (x1,163.804),(x0-.028,163.804)],19.667,19.711,m.grey)
    # The old parapet stops in the middle of the second window. Continue
    # the low roof from there to the tall wing, covering the inset volume.
    a,b = -73.914,RETURN+.063
    section(g,[(a,front(a)+.014),(b,front(b)+.014),(b,rear(b)+.261),
               (a,rear(a)+.261)],10.268,10.334,m.grey)
    # The west face ends at the unchanged north edge. No ground or pathway
    # is part of this piece. The lower return is left open to the gallery.
    section(g,[(SIDE+.012+SHIFT,front(SIDE)+.021),(-79.389,front(SIDE)+.021),
               (-79.389,157.424),(SIDE+.012,157.424)],4.952,10.351,m.wall)
    cuboid(g,SIDE+.01,157.373,.112,-79.389,END,1.998,m.pale)
    cuboid(g,SIDE+.014,157.373,1.981,-79.389,END,10.312,m.wall)
    cuboid(g,SIDE+.022,157.391,10.283,-79.384,163.79,19.648,m.wall)
    # West cheek of C above the open roof. Below this level the low
    # volume completely masks the old windows, which are left alone.
    cuboid(g,-70.389,front(-70.37)+.019,10.292,-70.361,163.769,20.161,m.wall)
    st.add(GROUP,BODY,g,note='后楼南面与西端依窗角定位。退台后缘及背面仅闭合，北端在原楼范围内。')



def _skin(g,m,l,r,z,h,holes):
    """Continuous stretcher-bond courses with real reveals at the lights."""
    levels = sorted({z,h,*(q for _,_,u,v in holes for q in (u,v))})
    for a,b in zip(levels,levels[1:]):
        spans = sorted((s,t) for s,t,u,v in holes if u<=a and b<=v)
        at = l
        for s,t in spans+[(r,r)]:
            require(s>=at and t<=r and t>=s,'Laboratory window courses')
            if s-at>.0005:
                cuboid(g,at,FRONT,a,s,.043,b,m.wall)
            at = t


def _side_lights():
    return ((2.029,3.642),(3.929,4.729),LOW_Z[1],
            *THIRD_Z,*FOURTH_Z)


def _masonry(st,m):
    g = Shape()
    holes = [(*bay,*levels) for bay in BAYS for levels in LOW_Z]
    holes.append((*SMALL[0],*LOW_Z[1]))
    _skin(g,m,SIDE-.017+SHIFT,RETURN,4.944,10.314,holes)
    # Two small steps at the slab edge interrupt the vertical bond.
    for z in (5.054,5.267):
        cuboid(g,SIDE-.026+SHIFT,FRONT-.018,z,RETURN,FRONT+.009,z+.051,m.wall)
    g.verts[:] = [(x,front(x)+FACE+y,z) for x,y,z in g.verts]
    n = len(g.verts)
    holes = [(*bay,*levels) for bay in REAR_BAYS for levels in (*THIRD_Z,*FOURTH_Z)]
    holes.append((*REAR_LIGHT,*FOURTH_Z[1]))
    _skin(g,m,SIDE-.026,RETURN,10.324,19.608,holes)
    for z in (14.142,14.369):
        cuboid(g,SIDE-.031,FRONT-.016,z,RETURN,FRONT+.009,z+.054,m.wall)
    g.verts[n:] = [(x,rear(x)+y,z) for x,y,z in g.verts[n:]]
    n = len(g.verts)
    u,v = -SIDE_BAY[1],-SIDE_BAY[0]
    _skin(g,m,-163.785,-157.386,1.985,19.598,
          [(u,v,a,b) for a,b in _side_lights()]+[(u,v,9.969,10.987),(u,v,14.432,15.422)])
    for a,b in ((9.969,10.987),(14.432,15.422)):
        cuboid(g,u,-.089,a,v,.017,b,m.pale)
        cuboid(g,u,-.101,a,v,-.067,a+.021,m.joint)
    cuboid(g,-157.408,FRONT,4.954,-front(SIDE)-.001,.028,10.335,m.wall)
    for z in (5.054,5.267):
        cuboid(g,-157.414,FRONT-.018,z,-front(SIDE)+.002,FRONT+.009,z+.051,m.wall)
    for z in (14.142,14.369):
        cuboid(g,-163.782,FRONT-.018,z,-157.354,FRONT+.008,z+.051,m.wall)
    cuboid(g,-163.784,-.145,.204,-157.379,.018,2.014,m.pale)
    cuboid(g,-163.8,-.174,1.978,-157.376,.023,2.031,m.coping)
    g.verts[n:] = [(_lean(SIDE+y,-s),-s,z) for s,y,z in g.verts[n:]]
    st.add(GROUP,MASONRY,g,note='二层窗同底层两柜，后排墙以四楼窗和三层防护栅定线。西端窗下浅板可见，砖缝按近景比例。')


def _rim(g,l,r,z,h,y,t,a,m):
    for x in (l,r-a):
        cuboid(g,x,y,z,x+a,y+t,h,m)
    for b in (z,h-a):
        cuboid(g,l+a,y,b,r-a,y+t,b+a,m)


def _light(g,m,bay,level,style,*,tone=0,curtain=False,glint=False):
    l,r = bay
    a,b = level
    width = r-l
    top = style in ('upper','frost','grille','shade')
    w = .057 if top else .068
    _rim(g,l,r,a,b,-.108,.103,.024,m.shadow)
    _rim(g,l+.013,r-.013,a+.009,b-.013,-.114,.076,w,m.white)
    _rim(g,l+.012,r-.012,a+.005,b-.012,-.117,.026,.009,m.sill)
    cuboid(g,l-.009,FRONT-.022,a-.012,r+.011,-.016,a+.016,m.sill)
    cuboid(g,l-.008,FRONT-.018,a-.024,r+.009,FRONT+.039,a-.01,m.inner)
    cuboid(g,l,-.134,b-.012,r,-.018,b+.002,m.gasket)
    # A dark rear stop and a second, partially reflective skin leave the
    # reveal and blade clearance readable even in grazing views.
    cuboid(g,l+.017,-.019,a+.012,r-.017,.008,b-.015,m.shadow)
    breaks = {'upper':(.5,), 'frost':(), 'grille':(), 'shade':(.5,),
              'case':(.258,.714), 'sliding':(.455,.749),
              'fold':(.174,.439,.664), 'barred':(.26,.737),
              'side':(.5,)}[style]
    xs = [l+w+.011,*(l+width*t for t in breaks),r-w-.011]
    for i,x in enumerate(xs[1:-1]):
        narrow = style=='fold' and i==0
        half = .031 if narrow or top else .041
        cuboid(g,x-half,-.119,a+w,x+half,-.028,b-w,m.white)
        cuboid(g,x-half+.011,-.121,a+w,x-half+.016,-.118,b-w,m.sill)
    for j,(x,y) in enumerate(zip(xs,xs[1:])):
        u = x+(.028 if j else 0.)
        v = y-(.028 if j<len(xs)-2 else 0.)
        z,h = a+w+.011,b-w-.012
        _rim(g,u,v,z,h,-.092,.043,.014,m.gasket)
        tint = m.frost if style=='frost' else m.tint[min(3,tone+(j%2))]
        cuboid(g,u+.004,-.029,z+.005,v-.004,-.013,h-.004,tint)
        if style in ('grille','shade'):
            n = round((h-z)/.063)
            for i in range(n):
                t = z+(h-z)*(i+.5)/n
                cuboid(g,u+.012,-.046,t-.014,v-.009,-.026,t+.014,m.dark)
        if curtain and j==0:
            n = max(7,round((v-u)/.067))
            for i in range(n):
                s,t = u+(v-u)*i/n,u+(v-u)*(i+1)/n
                mid = (s+t)*.5
                section(g,[(s,-.033),(mid,-.056),(t,-.033),
                           (t,-.028),(mid,-.049),(s,-.028)],z+.004,h-.002,m.cloth)
        if glint and j==len(xs)-2:
            beam(g,(u+.064,-.048,z+.577),(v-.051,-.048,z+.713),
                 .011,.066,m.light,across=(0.,1.,0.))
        cuboid(g,u+.01,-.072,z+.008,v-.01,-.068,h-.008,m.sky)
        if ((style=='case' and j!=1) or style in ('fold','sliding','side')):
            # Outer leaves are visible as a narrower double rebate. None
            # of the moving leaves is extended into a neighbouring wing.
            _rim(g,u-.008,v+.009,z-.005,h+.005,-.127,.036,.039,m.white)
            arm = v-.038 if j==0 else u+.033
            c = (z+h)*.5-.099
            cuboid(g,arm-.011,-.141,c-.018,arm+.011,-.123,c+.086,m.inner)
            cuboid(g,arm-.008,-.155,c-.011,arm+.008,-.138,c+.052,m.white)
    if style=='barred':
        for i in range(1,17):
            x = l+.041+(width-.082)*i/17.
            g.rod((x,-.163,a+.033),(x,-.163,b-.026),.011,m.guard,8)
        for z in (a+.057,a+.369,b-.338,b-.044):
            cuboid(g,l+.032,-.181,z-.012,r-.032,-.159,z+.012,m.guard)


def _openings(st,m):
    g = Shape()
    for bay in BAYS:
        _light(g,m,bay,LOW_Z[0],'case')
        _light(g,m,bay,LOW_Z[1],'upper',tone=2)
    _light(g,m,SMALL[0],LOW_Z[1],'frost')
    g.verts[:] = [(x,FACE+y,z) for x,y,z in g.verts]
    # The east high light has an existing wall behind it. Mount the stop
    # directly on C's face without changing the classroom or its awning.
    n = len(g.verts)
    _light(g,m,SMALL[1],LOW_Z[1],'shade',tone=1)
    g.verts[n:] = [(x,y+.039,z) for x,y,z in g.verts[n:]]
    st.add(GROUP,LOW,sloping(g),note='两组三分白窗、横上亮、门上单气窗和东侧对开小窗。玻璃色、窗帘和窗框进深估计。')

    g = Shape()
    for i,bay in enumerate(REAR_BAYS):
        _light(g,m,bay,THIRD_Z[0],'barred' if not i else 'case',tone=1)
        _light(g,m,bay,THIRD_Z[1],'upper',tone=2)
        _light(g,m,bay,FOURTH_Z[0],'fold' if i else 'sliding',
               tone=0 if i else 1,curtain=not i,glint=True)
        _light(g,m,bay,FOURTH_Z[1],'upper',tone=1)
    _light(g,m,REAR_LIGHT,FOURTH_Z[1],'grille',tone=0)
    st.add(GROUP,HIGH,_rear(g),note='四层窗分扇、窄气窗按斜对面镜头。三层左窗见浅色护栏，右窗下半按同跨推定。')

    g = Shape()
    bay = -SIDE_BAY[1],-SIDE_BAY[0]
    for i,level in enumerate(_side_lights()):
        top = i in (1,2,4,6)
        _light(g,m,bay,level,'shade' if top and i>1 else 'upper' if top else 'side',
               tone=2 if i in (1,3,5) else 0)
    st.add(GROUP,WEST,_west(g),note='西面竖窗由侧向窗角定位。二层仅能见上亮，下方受回廊遮挡。')



def _cornice(g,m,profile,back,z,end):
    # Each layer rounds the west angle as a single L. A narrow dark
    # recess separates the shorter lower course from the broader fascia.
    slope,of = profile
    def y(x):
        return slope(x)+of

    def wrap(a,b,start,stop,depth,mat):
        u,v = SIDE+start,SIDE+stop
        section(g,[(u,y(u)+start),(RETURN,y(RETURN)+start),
                   (RETURN,y(RETURN)+depth),(v,y(v)+depth),
                   (v,back),(u,back)],z+a,z+b,mat)

    wrap(-.014,.024,-.178,.081,.201,m.joint)
    wrap(.019,.309,-.205,.083,.214,m.cap)
    wrap(.305,.353,-.186,.079,.183,m.joint)
    wrap(.349,.919,-.216,.083,.268,m.cap)
    wrap(.911,.944,-.226,.086,.28,m.joint)
    wrap(.938,1.129,-.275,.123,.306,m.coping)
    wrap(.911,.952,-.262,-.241,-.244,m.joint)
    # Follow the slim caulking of the precast panels around the corner.
    for a,b,h in ((.023,.305,-.207),(.352,.916,-.218),(.949,1.127,-.277)):
        n = round((RETURN-SIDE)/1.33)
        for j in range(1,n):
            x = SIDE+j*(RETURN-SIDE)/n
            cuboid(g,x-.005,y(x)+h,z+a,x+.005,y(x)+h+.008,z+b,m.joint)
        n = round((back-y(SIDE))/1.33)
        for j in range(1,n):
            t = y(SIDE)+j*(back-y(SIDE))/n
            cuboid(g,SIDE+h,t-.005,z+a,SIDE+h+.008,t+.005,z+b,m.joint)
    # The back return is deliberately plain where the two roofs meet.
    if end:
        cuboid(g,SIDE-.153,back-.047,z-.033,RETURN,back+.014,z+1.042,m.cap)
        cuboid(g,SIDE-.196,back-.061,z+1.033,RETURN,back+.066,z+1.118,m.coping)


def _trim(st,m):
    g = Shape()
    _cornice(g,m,(front,FACE),157.378,9.969,False)
    g.verts[:] = [(_lean(x,y),y+YAW*(_lean(x,y)-x),9.926+(z-9.969)*.956)
                  for x,y,z in g.verts]
    _cornice(g,m,(rear,0.),163.823,18.806,True)
    st.add(GROUP,TRIM,g,note='两层白灰檐板均带暗槽、滴水及浅灰压顶。西侧折角接后楼，分缝间距和背面厚度估计。')

    g = Shape()
    # Terminate both cut ends of the ventilating strip. The original tile
    # substrate, two sheets, ridge roll, side hips and battens are retained.
    j = JUNCTION
    for x,X,scale,s in ((j-.024,j,RIDGE_SCALE,front(j)+.157),
                        (j,j+.024,1.,143.7406)):
        mid = s+2.2105*scale
        end = s+4.4209*scale
        z,k = 21.176,21.1884+1.6134*scale
        tri = [(s,z),(end,z),(mid,k)]
        g.shell([(x,y,h) for y,h in tri],[(X,y,h) for y,h in tri],m.slate)
        for y in (s,end):
            beam(g,((x+X)*.5,y,z),((x+X)*.5,mid,k),.057,.061,m.ridge,across=(1.,0.,0.))
    u,v = 143.738,front(j)+.115
    cuboid(g,j-.013,u,20.196,j+.185,v,21.073,m.wall)
    cuboid(g,j-.031,u-.066,21.061,j+.226,v+.044,21.133,m.coping)
    cuboid(g,j-.215,143.252,20.171,j+.217,v,20.386,m.cap)
    cuboid(g,j-.262,143.208,20.375,j+.262,v,20.462,m.coping)
    cuboid(g,j-.323,143.148,20.452,j+.311,v,20.593,m.cap)
    # Support the shortened north edge of the ventilator. Its posts are
    # inferred and stop short of the first service rail on the old roof.
    s = .157+4.4209*RIDGE_SCALE-.086
    a,b = -70.128,j-.113
    beam(g,(a,front(a)+s,21.012),(b,front(b)+s,21.012),
         .121,.101,m.ridge)
    for i in range(7):
        x = a+(b-a)*i/6.
        g.box(x,front(x)+s,20.619,.114,.108,.792,m.slate)
    st.add(GROUP,VENT,g,note='高区南檐随实验楼折回。山墙与脊端按原屋面收口，坡瓦下封板和背檐支点估计。')


def install(st):
    m = _Palette()
    _setback(m.wall)
    _body(st,m)
    _masonry(st,m)
    _openings(st,m)
    _trim(st,m)



def _audit_roof(old,roof):
    # An inactive source scene need not have an evaluated matrix after
    # reopening the file. Compare local bases, then use the live transform.
    current = roof.matrix_world
    require(roof.parent==old.parent and all(abs(v-w)<.0001
            for a,b in zip(roof.matrix_basis,old.matrix_basis) for v,w in zip(a,b)),
            'Laboratory roof source transform')
    a,b = old.data.vertices,roof.data.vertices
    require(len(a)==9114 and len(b)==9217 and len(roof.data.polygons)==6817,
            'Local roof component count')
    # Two north corners of the membrane now belong to the other half.
    # Their indices change but their world positions must survive intact.
    n = 0
    for i,v in enumerate(a):
        p = current@v.co
        if p.x<=JUNCTION+.001 and p.y<151.944:
            continue
        if i in (3,7):
            error = min((current@b[j].co-p).length for j in range(len(a),len(b)))
        else:
            error = (current@b[i].co-p).length
        require(error<.00015,'Laboratory roof north and east')
        n += 1
    for i,y in ((320,front(-79.65071)-.04360),(208,rear(-74.37058)+.06584)):
        require(abs((current@b[i].co).y-y)<.0003,'Laboratory west eaves')
    require(all((current@v.co).y>147.55 for v in b if (current@v.co).x<JUNCTION-.015),
            'Overhanging laboratory roof')
    return n


def _audit_wall(shell):
    me = shell.data
    require(len(me.vertices)==2068 and len(me.polygons)==1486 and me.users==1,
            'Laboratory returns retained')
    slot = me.materials.find(PREFIX+BRICK)
    require(slot>=0 and sum(f.material_index==slot for f in me.polygons)==3,
            'Garden materials restricted to three upper faces')
    m = shell.matrix_world
    for i,x0,x1,z,offset in ((12,-74.37676,-68.40014,TOP,.017),
                              (20,-79.3928,-73.81256,10.32447,0.),
                              (1994,-74.37676,-68.40014,4.951,.017),
                              (1998,-79.3928,-73.81256,4.955,0.)):
        for j,x in enumerate((x0,x1)):
            target = Vector((x,front(x)+offset+REC,z))
            require((m@me.vertices[i+j].co-target).length<.0002,'Laboratory reveal backing')
    for i,x in ((14,-68.40014),(15,-74.37676)):
        target = Vector((x,163.86546,TOP))
        require((m@me.vertices[i].co-target).length<.0002,'Low roof at old rear')


def verify():
    sc,src = scene('31'),scene('01')
    roof,shell = sc.objects[TAG+FOLDED],sc.objects[TAG+FACET]
    parts = [sc.objects[TAG+label] for label in PIECES]
    require(all(list(ob.users_scene)==[sc] for ob in [roof,shell,*parts]) and
            ROOF not in sc.objects and src.objects[ROOF].data!=roof.data and
            LAB not in sc.objects and src.objects[LAB].data!=shell.data and
            len(src.objects[LAB].data.vertices)==2064,'Scene-local laboratory facade')
    for i in (475,511,512,*range(515,521),*CROSSED):
        key = WINDOW+str(i)
        require(key in src.objects and key not in sc.objects and
                TAG+FRAME+str(i) not in sc.objects,'Superseded upper sash')
    fixed = _audit_roof(src.objects[ROOF],roof)
    _audit_wall(shell)
    bvh = tree([shell,roof,*parts],Matrix.Identity(4))
    samples = 0

    def test(x,y,z,depth):
        nonlocal samples
        q = bvh.ray_cast(Vector((x,y-.7,z)),Vector((0,1,0)),1.1)[0]
        require(q is not None and abs(q.y-y-depth)<.00035,'Garden reveal depth')
        samples += 1

    for l,r in BAYS:
        for a,b in LOW_Z:
            for t in (.158,.859):
                x = l+(r-l)*t
                test(x,front(x),(a+b)*.5,FACE-.072)
            test(l+.051,front(l+.051),(a+b)*.5,FACE-.114)
        x = .5*(l+r)
        test(x,front(x),5.739,FACE+FRONT)
        test(x,front(x),10.482,FACE-.216)
    for i,(l,r) in enumerate(SMALL):
        x = l+.31*(r-l)
        test(x,front(x),8.803,(.039 if i else FACE)-.072)
    for l,r in REAR_BAYS:
        x = l+.343*(r-l)
        for a,b in (THIRD_Z[1],*FOURTH_Z):
            test(x,rear(x),(a+b)*.5,-.072)
    x = -71.655
    test(x,rear(x),17.639,-.072)
    for z in (2.838,4.289,8.798,11.671,13.381,16.157,17.75):
        q = bvh.ray_cast(Vector((SIDE-1.,159.103,z)),Vector((1.,0,0)),1.5)[0]
        require(q is not None and abs(q.x-SIDE+.072)<.00035,'West return light')
        samples += 1
    # The original B volume occluded the right-hand window and vent in
    # all three views. Probe the building alone, independent of the trees.
    views = 0
    for eye in ((-99.586435,113.927647,2.323418),(-97.433998,116.547060,2.335999),
                (-92.321049,122.989734,2.291166)):
        p = Vector(eye)
        for x,z in ((-74.049,16.113),(-71.655,17.639),(-78.203,13.255)):
            target = Vector((x,rear(x)-.072,z))
            q = bvh.ray_cast(p,(target-p).normalized(),70.)[0]
            require(q is not None and (q-target).length<.124,'View through setback')
            views += 1
    return dict(pieces=len(parts),retired_side_windows=CROSSED,wall_corners=10,
                retained_roof_points=fixed,roof_vertices=len(roof.data.vertices),
                setback=round(rear(-79.)-front(-79.),4),showcase_axis=BAYS,
                upper_window_levels=LOW_Z,rear_bays=REAR_BAYS,side_bay=SIDE_BAY,
                checked_depths=samples,clear_rays=views)
