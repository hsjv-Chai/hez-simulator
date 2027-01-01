# SPDX-License-Identifier: GPL-3.0-or-later
"""Winter water and planting between the standing stone and the stone seat.

31 is a winter visit. Source objects in 01 and the summer lotus geometry
are retained. All shading uses actual world coordinates and the packed
campus tiles. No photographic backgrounds, cutouts or external library.
"""
from math import sin, cos, pi, tau
from random import Random
import numpy as np
from mathutils import Vector, Matrix
from kit import Shape, bpy, d, scene
from survey_parts import clone, place, require
from gallery_surface import Finish, PREFIX, stone
from gallery_fittings import TAG
from gallery_grass import collider
from gallery_trail import STONE, BED, BASE, SLOPE, PEBBLES, add

WATER = '湖面 · 贯通拱孔与东汊'
LAKE = '湖面与草岸·冬季'
BORDER = '沿岸自然块石与驳岸'
AT_BRIDGE = '桥台叠石 · 露出拱腹'
SUMMER = '可选·夏日荷叶与睡莲'
RILL = '坐像后岸与石脚覆土'
NOTE = '背对坐像回望淳佑桥，初冬水面基本露出，桥脚和石岸发暗。倒影、风纹和湿痕分布依镜头估计。'


def water():
    # Dense, dark reflections in the narrow part of the lake. Blend two
    # scales of curved wavelets rather than breaking large reflections.
    f = Finish('冬水·深茶灰',(.064,.05,.039),.084)
    large = f.noise(.56,3.,.5)
    s = f.node('VectorMath',f.pos,(.641,1.724,.96))
    s.operation = 'MULTIPLY'
    breeze = f.noise(2.65,3.,.461,s.outputs[0])
    tiny = f.noise(16.,2.,.51,s.outputs[0])
    f.set('Base Color',f.mix((.016,.015,.013,1.),(.071,.042,.028,1.),
                            f.ramp(large,.15,.79,0.,1.),'MIX'))
    f.set('Roughness',f.ramp(breeze,.26,.74,.01,.046))
    f.set('IOR',1.333)
    # A shallow turbid bottom contributes a little colour even at normal
    # incidence. Retain the far pier and willow as near-sharp reflections.
    f.set('Coat Weight',.059)
    f.set('Coat Roughness',.022)
    f.set('Coat IOR',1.39)
    normal = f.relief(f.add(breeze,f.mul(tiny,.134)),.0024,.217)
    f.set('Coat Normal',normal)
    return f.ready()


def aggregate(label,tint):
    f = Finish('岸石·'+label,tint,.765)
    wash,level,rough = f.tile('concrete_floor_03',.927,.28,.644)
    h = f.node('SeparateXYZ',f.pos).outputs[2]
    vein = f.noise(5.98,6.)
    chips = f.noise(37.2,4.,.557)
    fine = f.noise(426.,2.)
    lichen = f.ramp(f.add(vein,f.mul(chips,.32)),.792,.926,0.,.686)
    wet = f.ramp(f.add(h,f.mul(vein,.151)),.178,.332,0.,1.)
    tone = f.mix(f.tint,(.094,.114,.042,1.),lichen,'MIX')
    coeff = f.mul(level,f.ramp(chips,.22,.7,.67,1.3),f.ramp(fine,.32,.665,.65,1.43),
                  f.ramp(wet,0.,1.,.381,1.))
    f.set('Base Color',f.mix(tone,f.node('CombineXYZ',coeff,coeff,coeff).outputs[0]))
    f.set('Roughness',f.ramp(wet,0.,1.,.312,.814))
    n = f.relief(f.add(wash,f.mul(chips,.69)),.023,.735)
    f.relief(fine,.0026,.605,n)
    return f.ready()


def bedrock(ob):
    """Work on the copied mesh in world metres. Suppress round regular
    shoulders by folding several inclined faults through each original rock.
    Preserve the waterline, hidden foot and the original boundary topology.
    """
    mesh = ob.data
    q = np.empty((len(mesh.vertices),3),dtype='f')
    mesh.vertices.foreach_get('co',q.ravel())
    basis = np.asarray(ob.matrix_world)
    world = q @ basis[:3,:3].T+basis[:3,3]
    x,y,z = world.T.copy()
    mask = np.clip((z+.017)/.289,0.,1.)
    def tri(t):
        return abs(t-np.floor(t)-.5)-.25
    a = 1.63*x+.392*y+.227*z
    b = -.706*x+1.333*y-.635*z
    f = .102*tri(2.013*a+.53*b)+.154*tri(.58*a-.81*b)
    g = .141*tri(b+.121*a)+.089*tri(1.61*a+2.26*b)
    r = .233*tri(a+.384*b)+.184*tri(b-1.086*a)+.06*tri(4.633*a)
    world[:,0] += mask*f
    world[:,1] += mask*g
    top = np.clip((z-.086)*1.88,0.,1.)
    world[:,2] += mask*r-.104*top
    bank = ((x<-70.32)&(y>111.)&(y<121.))
    world[bank,2] = .082+(world[bank,2]-.082)*.706
    verts = (world-basis[:3,3])@np.linalg.inv(basis[:3,:3]).T
    mesh.vertices.foreach_set('co',verts.astype('f').ravel())
    mesh.polygons.foreach_set('use_smooth',np.zeros(len(mesh.polygons),dtype=bool))
    mesh.update()
    mesh.set_sharp_from_angle(angle=.55)
    ob['HZ2_依据'] = NOTE


def season(swaps):
    import lake_flora as flora
    sc = scene('31')
    lake = sc.objects[WATER]
    # Preserve the triangulation of all inlets. Only 31 has the winter colour.
    dst = swaps[WATER] = lake.copy()
    dst.name = PREFIX+LAKE
    dst['HZ2_基准'] = WATER
    dst['HZ2_依据'] = NOTE
    for slot,mat in ((1,water()),(2,aggregate('水线',(.083,.079,.071)))):
        dst.material_slots[slot].link = 'OBJECT'
        dst.material_slots[slot].material = mat
    stoneworks = [aggregate(n,t) for n,t in (
        ('湖灰',(.167,.163,.164)),('浅紫灰',(.197,.176,.183)),('平顶',(.203,.187,.166)))]
    for key in (BORDER,AT_BRIDGE,'临水矶石'):
        ob = swaps[key] = clone(key,PREFIX+'冬岸·'+key)
        for k in range(len(ob.data.materials)):
            ob.data.materials[k] = stoneworks[k]
        bedrock(ob)
    for key in (flora.LILY,flora.BLOOM,flora.LEAVES,flora.HEADS):
        require(key in sc.objects and key not in swaps,'Aquatic season '+key)
        swaps[key] = None


def summer(st):
    import lake_flora as flora
    # Deliberately keep the four original meshes linked, with a separate
    # collection switch in 31. 01 remains as bright and open as before.
    col = st.group(SUMMER)
    for k in (flora.LILY,flora.BLOOM,flora.LEAVES,flora.HEADS):
        col.objects.link(scene('01').objects[k])
    col.hide_render = col.hide_viewport = True
    col['HZ2_依据'] = '冬季实拍水面敞开。打开集合的显示和渲染可看原版夏荷，独立沙盘保留原季节。'


def bank(st):
    from gallery_path import lawn
    # Staggered breaks follow the waterline close to the seat. Avoid the
    # horizontal mesh layers left exposed behind the old low-detail shrubs.
    outer = [(109.10,-75.32),(110.51,-72.77),(111.82,-70.89),
             (113.27,-70.991),(114.578,-71.24),(115.474,-71.595),
             (116.155,-71.833),(117.442,-72.148),(118.59,-72.12),
             (119.31,-71.813),(120.56,-71.135),(121.28,-69.799),
             (122.51,-68.41),(123.32,-68.265)]
    edge = list(zip(*outer))
    grass = stone('坐像林下土',(.113,.085,.048),1.52,.645)
    g = Shape()
    lines = []
    for i in range(49):
        y = 109.1+i*.294
        tip = np.interp(y,*edge)+.023*sin(.94*i)
        start = np.interp(y,[109.1,111.74,114.55,117.45,120.1,122.,123.1],
                          [-79.23,-78.94,-74.88,-74.159,-74.37,-74.,-74.113])
        row = []
        for j in range(16):
            x = start+(tip-start)*j/15.
            m = .174+.013*sin(2.*x+3.*y)*cos(2.31*y-1.5*x)+.012*sin(.89*y)
            w = min(1.,j*.382,(15-j)*.323,i*.487,(48-i)*.537)
            row.append((x,y,-.061+(m+.061)*w))
        lines.append(row)
    lawn(g,lines,grass)
    add(st,RILL,g,'座后半阴林下，植土向水面放低，沿岸乱石嵌入土中。')


class Meadow:
    def __init__(self):
        bpy.context.view_layer.update()
        sc = scene('31')
        self.ground = collider(*(sc.objects[PREFIX+k] for k in (SLOPE,RILL,LAKE)),
                              sc.objects[TAG+'东阶前收口和草地'],sc.objects[TAG+'花栏外侧石和草沿'])
        self.paved = collider(*(sc.objects[PREFIX+n] for n in (STONE,BED,BASE,PEBBLES,'湖畔座下支石')))
        self.slab = collider(sc.objects[PREFIX+STONE])
        self.joints = collider(sc.objects[PREFIX+BED])
        self.road = collider(sc.objects[TAG+'贴廊弧路与东阶接面'],sc.objects[TAG+'弧阶下园路接面'])
    def level(self,x,y):
        hit = self.ground(x,y)[0]
        return (hit.z if hit else .11)-.003
    def plant(self,x,y,margin=.016):
        p,n,*_ = self.ground(x,y)
        if not p or p.z<.112 or abs(n.z)<.77:
            return None
        for clip in (self.paved,self.road):
            slab = clip(x,y)[0]
            if slab and slab.z>=p.z-margin:
                return None
        return p,n if n.z>0 else -n
    def rooted(self,sites):
        return [(x,y,self.level(x,y),*v) for x,y,*v in sites]

# X/Y, width, depth, height, yaw. The boulder and pine frame the left and
# right limits seen in the frontal portrait. Submerged profiles are estimates.
ROCKS = (
    (-74.457,112.068,.463,.482,.196,-.772),
    (-74.119,112.447,.316,.401,.171,.41),
    (-72.768,116.766,.521,.373,.337,-.57),
    (-72.917,117.089,.613,.441,.267,-1.26),
    (-72.683,117.741,.729,.566,.376,1.343),
    (-72.49,118.332,.552,.463,.242,.27),
    (-77.124,121.273,.284,.156,.493,-.431),
    (-77.357,121.146,.286,.17,.335,.062),
    (-76.959,121.437,.308,.193,.267,-.4),
    (-71.739,123.334,.405,.335,.236,.75),
    (-72.062,123.071,.286,.296,.302,-.104),
    (-76.73,134.712,.595,.516,.682,-.354),
    (-76.485,134.368,.423,.46,.297,.62))
# The pair framing the monolith is distinct from the whitewashed fork by the
# lamp. The fourth and fifth trees are on the open turf behind the bench.
TREES = (
    (-71.263,136.707),(-71.783,129.702),(-72.219,122.136),
    (-76.704,124.819),(-77.636,123.044),(-79.231,118.522),
    (-75.968,126.643),(-76.395,109.953))
TRUNKS = (
    ('弧道汀步口',-.371,621,0,.219,.821,4.718,.828),
    ('碑侧',.946,1329,2,.211,1.194,5.079,.793),
    ('桥口',.371,1315,3,.182,1.093,4.744,.667),
    ('凳后小树',.731,947,2,.074,.713,3.527,.54),
    ('石旁小树',2.221,1041,0,.081,.803,3.235,.529),
    ('坡地',2.335,369,1,.153,1.197,5.049,.572),
    ('坡顶',1.742,617,2,.219,2.331,6.395,.648),
    ('红圈侧',2.271,293,0,.157,.805,6.578,.676))
# Units below are the three crown radii. The top is twice the vertical
# radius plus a short stem. Keep the opening left of the bench clear.
BUSH = (
    (-71.417,135.64,1.043,.698,.429,-1.162),
    (-71.335,134.61,1.057,.755,.52,-1.221),
    (-71.472,133.33,.962,.676,.49,1.521),
    (-71.632,132.31,.978,.822,.479,-1.279),
    (-71.827,131.25,1.039,.752,.503,1.956),
    (-70.381,134.042,1.214,.869,.492,-1.083),
    (-70.371,132.621,.923,.704,.493,1.223),
    (-71.768,122.146,.788,.685,.312,1.219),
    (-76.141,133.993,.903,.614,.317,.745),
    (-70.379,136.127,.973,.761,.427,-1.078),
    (-69.06,136.172,.935,.657,.422,-.978),
    (-68.144,135.114,.896,.744,.397,.615))
YELLOW = ((-72.852,117.153,.61,.551,.321,1.438),
          (-72.486,120.505,.627,.397,.251,1.272),
          (-72.261,120.887,.503,.472,.209,-1.21),
          (-71.621,123.144,.726,.562,.221,.409),
          (-69.237,125.694,.827,.551,.307,-.653),
          (-66.264,125.124,.727,.584,.303,-.539))
RUST = ((-72.678,117.81,.682,.514,.496,-1.169),
        (-77.126,121.817,.406,.191,.221,1.547),
        (-70.654,126.398,.792,.486,.401,.286),
        (-71.698,135.443,.948,.718,.476,-1.238),
        (-71.675,134.084,.832,.642,.515,-1.199),
        (-71.937,132.703,.904,.654,.48,-1.36),
        (-71.986,131.649,.973,.606,.489,1.512),
        (-71.563,135.498,.982,.668,.561,.256),
        (-72.149,135.456,.848,.582,.504,1.258),
        (-70.395,136.227,.909,.62,.522,-.864),
        (-69.363,136.65,.872,.631,.428,1.001),
        (-68.593,136.444,1.057,.621,.509,-1.339))



def fittings(st,slope):
    """Keep the short green bollard separate from the taller vented light."""
    from gallery_cases import splice
    from survey_parts import transform
    g = Shape()
    dark = stone('草灯烤漆',(.023,.019,.03),.54,.12,.00027,.32,.53)
    edge = stone('灯口冷灰边',(.118,.125,.149),.437,.131,.00017,.31,.57)
    opal = stone('埋灯条窗',(.135,.142,.144),.48,.189,.00027)
    enamel = stone('矮桩墨绿漆',(.019,.071,.042),.502,.117,.00023,.33,.361)
    for x,y,h,r,slot in ((-78.063,120.528,.927,.126,True),
                         (-78.178,119.965,.452,.106,False)):
        z = slope.level(x,y)
        f = Shape()
        body = dark if slot else enamel

        def ring(a,b,rad,m,end=None):
            f.rod((0.,0.,a),(0.,0.,b),rad,m,32,end)

        ring(-.061,.023,r*1.086,body)
        ring(.023,h-.181 if slot else h-.09,r,body)
        if slot:
            ring(h-.181,h-.16,r*1.032,edge)
            ring(h-.16,h-.023,r*.634,opal)
            for k in range(10):
                a = k*tau/10
                q,t = r*.859*cos(a),r*.859*sin(a)
                f.rod((q,t,h-.16),(q,t,h-.023),.0087,body,6)
            ring(h-.023,h,r*1.127,body,r*1.041)
            ring(h,h+.013,r*1.041,edge,r*.919)
        else:
            ring(h-.09,h-.036,r*.775,dark)
            ring(h-.036,h-.013,r*1.105,enamel)
            ring(h-.013,h+.012,r*1.105,enamel,r*.38)
        splice(g,transform(f,place(x,y,z,.83)))
    add(st,'小凳后高低两桩',g,'背靠草坡的黑色高桩带窄亮缝，侧面另有墨绿矮桩。内部形式和缝数为估计。')

    iron = Shape()
    x,y = -72.732,137.535
    z = slope.level(x,y)+.011
    lid = stone('井盖旧铁',(.095,.072,.053),.745,.241,.0011,.45,.39)
    rim = stone('井圈',(.132,.114,.098),.689,.216,.0016,.46,.245)
    iron.rod((x,y,z-.056),(x,y,z-.007),.212,rim,54)
    iron.rod((x,y,z-.007),(x,y,z),.198,lid,54)
    for k in range(7):
        for j in range(-5,6):
            a,b = j*.037+(.014 if k%2 else 0.),(k-3)*.047
            if a*a+b*b>.166**2:
                continue
            iron.rod((x+a-.01,y+b-.014,z+.00012),(x+a+.01,y+b+.014,z+.00012),
                     .00285,rim,6)
    add(st,'弯道草丛小圆盖',iron,'踏石入口东，草地内一处圆盖，材质和盖面齿纹估计。')


def tuft_sites(slope):
    rng = Random(53123)
    u = rng.uniform
    # Dense, low liriopes run along just one side of most of the stone walk.
    # Stop at each branch. The other side shows moss and bare earth.
    sites = []
    for poly in (
        [(-72.464,135.564),(-72.286,135.299),(-72.213,134.511),(-72.278,133.561),
         (-72.481,132.419),(-72.818,131.092),(-73.004,129.731),(-73.036,128.566)],
        [(-73.037,124.219),(-72.42,124.062),(-71.306,123.641),(-70.7,123.561)],
        [(-71.067,126.169),(-69.98,125.653),(-68.722,125.479)],
        [(-73.242,121.44),(-73.036,120.747),(-72.959,119.371),(-72.925,118.317),
         (-73.184,117.535),(-73.36,116.935),(-73.484,116.449),(-73.524,115.921),(-73.198,115.628),(-73.067,115.373)],
        [(-73.669,113.774),(-73.948,113.378),(-74.208,113.132),(-74.587,112.803),
         (-75.044,112.632),(-75.625,112.807),(-76.606,112.977)],
        [(-76.916,121.651),(-77.035,121.285),(-77.512,120.966),(-77.71,120.84)],
    ):
        for p,q in zip(poly,poly[1:]):
            a,b = Vector(p),Vector(q)
            n = max(1,round((b-a).length/.221))
            for j in range(n):
                for k in (0,1) if rng.random()<.722 else (0,):
                    x,y = a.lerp(b,(j+k*.53)/n)
                    x += u(-.087,.1)+k*.145
                    y += u(-.04,.042)
                    if slope.plant(x,y) and not slope.slab(x-.085,y)[0]:
                        sites.append((x,y,slope.level(x,y),u(1.188,1.828),u(-pi,pi)))
    # Individual fans under the bench project forward between the two feet.
    for x,y,scale in ((-73.39,115.964,1.943),(-73.375,115.671,1.845),
                      (-73.14,115.459,1.733),(-73.241,115.803,1.823),
                      (-74.014,113.523,1.743),(-74.12,113.28,1.623),
                      (-74.302,112.953,1.634),(-74.358,112.744,1.832)):
        if slope.plant(x,y):
            sites.append((x,y,slope.level(x,y),scale,u(-pi,pi)))
    # The clumps at the edge of the bench and the ring stone are dense
    # and taller. Scatter an inner course, staggered with the outer one.
    for cx,cy,length,wide,yaw,qty in (
            (-73.157,115.818,1.023,.29,1.922,13),(-72.861,116.647,.59,.26,1.125,6),
            (-73.961,113.406,.673,.29,.861,11),(-74.28,112.838,.621,.28,.64,9),
            (-75.24,112.562,.759,.28,-.294,13),(-75.898,112.721,.896,.31,-.191,11),
            (-74.917,112.547,1.264,.303,.12,17),
            (-75.659,112.474,1.027,.325,-.182,12),
            (-73.194,115.963,.885,.317,1.13,8),
            (-76.492,112.823,.544,.227,.011,7),(-77.359,113.003,1.021,.372,-.219,12),
            (-72.635,118.603,1.361,.286,1.414,13),(-72.715,120.667,.921,.35,1.75,8)):
        for j in range(qty):
            s,t = length*((j+u(.16,.84))/qty-.5),wide*u(-.56,.57)
            x,y = cx+s*cos(yaw)-t*sin(yaw),cy+s*sin(yaw)+t*cos(yaw)
            if slope.plant(x,y):
                sites.append((x,y,slope.level(x,y),u(1.69,2.48),u(-pi,pi)))
    return sites


def grass(st,slope):
    from gallery_grass import tuft,populate
    group = st.group('可隐藏·短草')
    base = next(o for o in group.objects if o.get('丛数'))
    tree = base.modifiers[0].node_group
    mat = base.data.materials[0]
    units = (293,345,371,221,42,32,37)
    sets = [[] for n in units]
    rng = Random(1228)
    u = rng.uniform
    # Full-size mats only well inside the grass. Use tiny growths at the
    # actual slab edges and in a few joints. No grass on top of the flags.
    up = Vector((0.,0.,1.))
    def plant(point,n,size,small=False,width=1.):
        index = rng.randrange(4,7) if small else rng.randrange(4)
        rot = up.rotation_difference(n).to_matrix() @ Matrix.Rotation(u(-pi,pi),3,'Z')
        sets[index].append((point,tuple(rot.to_euler()),(width,width,size)))
    for i in range(69):
        for j in range(134):
            x,y = -83.34+.246*i,107.985+.226*j
            if x> -70.41 and y<121.13 or x> -69.18 and y>128.21:
                continue
            height = .736+.263*sin(1.769*x+sin(3.25*y))+.184*sin(4.16*x-1.89*y)
            if u(0.,1.)>height*.549+.615:
                continue
            centre = slope.plant(x,y)
            if not centre:
                continue
            p,n = centre
            clear = True
            for a,b in ((0.,.184),(0.,-.184),(.184,0.),(-.184,0.),
                        (.125,.125),(.125,-.125),(-.125,.125),(-.125,-.125)):
                check = slope.plant(x+a,y+b)
                if not check or abs((check[0]-p).dot(n))>.022:
                    clear = False
                    break
            if clear:
                plant(p,n,height*u(.673,1.024),False,.985)
            elif n.z>.898:
                for k in range(12):
                    xx,yy = x+u(-.118,.118),y+u(-.113,.113)
                    c = slope.plant(xx,yy)
                    if c:
                        plant(*c,u(.428,.86),True,.77)
    from gallery_trail import rows
    grid = rows()
    for i,(a,b) in enumerate(zip(grid,grid[1:])):
        if i==7:
            continue
        for _ in range(int((a[1]-a[0]).length*42.)):
            t = rng.random()
            x,y = a[0].lerp(a[1],t)
            q = slope.joints(x,y)[0]
            if not q or slope.slab(x,y)[0]:
                continue
            plant(q,up,u(.125,.341),True,u(.151,.388))
    for i,(pts,n) in enumerate(zip(sets,units)):
        me = tuft(70+i,n,mat)
        me.name = PREFIX+'地被丛·西汊'+str(i)
        populate(st,group,tree,me,pts)
    return dict(instances=sum(map(len,sets)),sources=len(units),
                blades=sum(len(group)*n for group,n in zip(sets,units)))
