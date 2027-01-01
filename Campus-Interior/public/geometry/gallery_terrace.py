# SPDX-License-Identifier: GPL-3.0-or-later
"""The shallow fan between the two outdoor walks, only in the integrated scene."""
from math import hypot
from random import Random
from mathutils import Matrix, Vector
from kit import Shape, scene
from mathutils.bvhtree import BVHTree
from survey_parts import clone, cut_components, place, require, section, transform
from gallery_surface import LANE, pavement, stone
from gallery_fittings import TAG, finish
from gallery_flags import flags

RETURN = '音乐厅侧直廊 · 镂空横窗'
PAVING = '合 · 长廊出口 · 音乐厅侧石坪'
WEST,EAST = -94.31313,-73.121
HIGH,LOW = .8816,.209
COUNT, GOING, RISE = 4,.442,.158
FOOT = HIGH-COUNT*RISE
FLIGHT = '四级弧形石阶与压边'
LANE_NAME = '弧阶下园路接面'
BAYS = 24
GRID = 2*BAYS
# Move the old scatter out of the measured street. Saved pivots also guard
# against applying this edit a second time on a different exterior.
# Source XY, target XYZ, uniform scale, azimuth. Young whitewashed trees at
# the bend are added separately. Do not use the old generic trunks as them.
VERGE = (
    ('香樟.059',(-87.029,138.868),(-88.791,120.436,.03),.91,.15),
    ('水杉.014',(-86.211,141.869),(-81.852,130.53,.01),.92,-.45),
    ('水杉.019',(-87.029,133.684),(-85.817,123.191,.06),.93,-1.11),
    ('香樟.052',(-80.481,134.775),(-79.472,130.791,.094),.97,.2),
    ('灌木 · 桂.377',(-82.822,140.635),(-79.227,133.734,.204),.737,.13),
    ('灌木 · 桂.378',(-82.275,140.300),(-78.178,133.591,.205),.68,-.23),
    ('灌木 · 金叶.070',(-84.548,133.288),(-81.755,132.51,.168),.57,.04),
    ('灌木 · 金叶.071',(-84.020,134.012),(-81.018,132.946,.176),.58,.3),
    ('灌木 · 金叶.072',(-84.709,133.611),(-80.469,132.585,.152),.69,-.41),
    ('灌木 · 槭.105',(-84.630,129.214),(-84.01,127.37,.09),.71,.37),
    ('灌木 · 槭.106',(-84.517,130.511),(-83.45,127.91,.145),.72,-.14),
    ('灌木 · 金叶.027',(-93.206,115.965),(-91.951,115.922,.153),.72,.15),
    ('灌木 · 樟.165',(-93.007,116.060),(-91.124,116.71,.172),.66,-.2),
)


def ground_copy(ob,dst,size,heading):
    pivot = ob.matrix_world.translation.copy()
    moved = ob.copy()
    moved.name = TAG+'绿缘·'+ob.name
    moved['HZ2_基准'] = ob.name
    moved['HZ2_依据'] = '弧面墙前、楼梯和廊口之间可连续步行。原植株退至草坡，株距和树种为示意。'
    moved.matrix_world = (Matrix.Translation(dst) @ Matrix.Rotation(heading,4,'Z') @
                          Matrix.Scale(size,4) @ Matrix.Translation(-pivot) @ ob.matrix_world)
    return moved


# Position at the granite cheek of the yellow-door stair. Only the strip
# below the new stair and two vertices at the plaza corner need to change.
APRON_END = (-89.44548,147.605)
APRON_COUNT = 30


def trim_paving(ob):
    inv = ob.matrix_world.inverted()
    require(len(ob.data.vertices)==2788,'Hall paving revision')
    for source,idx,dest in (
            ((-103.34046,143.1506),(0,5,12,15,20,2785),(-103.638,141.454)),
            ((-102.7124,145.5217),(4,9,13,19,24,2786),(-103.638,147.605)),
            ((-89.44548,145.37),(3,8,11,18,23,26),APRON_END),
            ((-92.7854,135.0922),(1,6,14,16,21,2787),(-95.7656,137.3675)),
            ((-89.5381,137.2831),(2,7,10,17,22,25),(WEST,lip(WEST)))):
        for j in idx:
            v = ob.data.vertices[j]
            p = ob.matrix_world@v.co
            require((p.xy-Vector(source)).length<.004,'Check five-sided apron')
            p.x,p.y = dest
            v.co = inv@p
    # The joint strips, two floating glazing bars, red threshold and the
    # three old rail spans share the same mesh. Keep only its five-sided
    # slab, skirt and backing. The four-bay arcade owns the new fittings.
    cut_components(ob,range(27,2785),2788)
    ob['HZ2_外阶'] = '西端落在上行梯石墙外角。阶前道路通至花池及弧面山墙。'


def old_edges():
    # 31 has its own copy of the paving. Do not recut the separate original.
    sc = scene('31')
    ob = sc.objects[PAVING]
    require(list(ob.users_scene)==[sc] and len(ob.data.vertices)==2828,'Check the apron join')
    ob.data = ob.data.copy()
    ids = {i for p in ob.data.polygons if p.material_index==2 for i in p.vertices}
    require(ids==set(range(6))|set(range(16,50)),'New apron steps')
    cut_components(ob,ids,2828)
    ob.data.materials[0] = flags(True)
    trim_paving(ob)
    # The seven-sided platform belonged to the old false corner under
    # the two vitrines. Its return went through the third tread and would
    # still be visible from below. Rebuild up to the actual brick plane.
    swaps = {RETURN:None}
    for name,(x,y),dst,size,heading in VERGE:
        ob = sc.objects[name]
        require((ob.matrix_world.translation.xy-Vector((x,y))).length<.003,name)
        swaps[name] = ground_copy(ob,dst,size,heading)
    return swaps


def fan(x):
    # Held-out oblique and axial views give different foreshortenings.
    # Fit one top edge and displace the lower three in its normal direction.
    # The endpoints stay on the stair cheek and the arcade's opening.
    span = EAST-WEST
    t = (x-WEST)/span
    q = 7.259*(1.-t)+7.164*t-6.380*t*(1.-t)
    slope = (4.3976+(1.-2.*t)*q+t*(1.-t)*(-.095-6.380*(1.-2.*t)))/span
    return 139.5864+4.3976*t+t*(1.-t)*q,slope


def lip(x):
    return fan(x)[0]


def curb(x):
    if x<-84.78:
        return 136.075
    # The concrete changes direction just beyond the green lamp.
    # Continue into the same kerb behind the rectangular drain.
    t = (x+84.78)/(EAST+84.78)
    return 137.933-1.858*(1.-t)**7+.102*t*(1.-t)


def offset(x):
    return GOING*hypot(1.,fan(x)[1])


def step_point(x,k):
    return (x,lip(x)-k*offset(x),HIGH-k*RISE)


def cheek(k):
    # Each stone course meets the same plane at the music hall end.
    a,b = WEST,WEST+2.2
    for _ in range(26):
        c = (a+b)*.5
        if step_point(c,k)[1] < lip(WEST)-(c-WEST)*.547694/.836679:
            a = c
        else:
            b = c
    return .5*(a+b)


def grade(x,y):
    toe = step_point(x,COUNT-1)[1]
    return LOW+(FOOT-LOW)*max(0.,min(1.,1.+(y-toe)/1.368))


def slab(g,points,profile,mat):
    """A closed slab, mitred at a fixed x at either end of the arc."""
    n = len(profile)
    # Mitre the western end, including the thin horizontal mortar beds.
    def endpoint(x,y):
        return abs((x-WEST)*.547694+(y-lip(WEST))*.836679)<.00022
    vs = [(x-(dy*.836679/.547694 if endpoint(x,y) else 0.),y+dy,z)
          for x,y in points for dy,z in profile]
    faces = [tuple(reversed(range(n)))]
    for a in range(0,len(vs)-n,n):
        for i in range(n):
            b,c = a+i,a+(i+1)%n
            faces.append((b,c,c+n,b+n))
    faces.append(tuple(range(len(vs)-n,len(vs))))
    g.solid(vs,faces,mat)


def steps(put,xs):
    g = Shape()
    mortar = stone('西阶嵌缝',(.114,.093,.083),.55,.31,.0017)
    flats = [stone('压顶米石·西阶'+str(i),(.433*f,.378*f,.332*f),1.89,.162,.00083)
             for i,f in enumerate((.967,1.02,.94,1.061,.99))]
    faces = [stone('台基芝麻灰·西阶'+str(i),(.327*f,.269*f,.236*f),1.35,.215,.0012)
             for i,f in enumerate((.95,1.045,.982))]
    rng = Random(1742)
    for k in range(COUNT):
        h = HIGH-k*RISE
        startx = cheek(k)
        line = [step_point(startx+(x-WEST)*(EAST-startx)/(EAST-WEST),k)[:2] for x in xs]
        depth = GOING*1.235 if k else .101
        # Mortar visible at the narrow joints, a true underside and a
        # fine broken arris on the projecting fronts of the stone treads.
        slab(g,line,[(.029,.021),(depth,.021),(depth,h-.0042),(.029,h-.0042)],mortar)
        slab(g,line,[(.006,h-.039),(depth,h-.039),(depth,h-.004),(.006,h-.004)],mortar)
        for i in range(BAYS):
            a,b,c = line[2*i:2*i+3]
            t = .00255/(b[0]-a[0])
            start = tuple(p+(q-p)*t for p,q in zip(a,b)) if i else a
            end = tuple(p+(q-p)*t for p,q in zip(c,b)) if i+1<BAYS else c
            pts = [start,b,end]
            slab(g,pts,[(0.,h-.033),(.004,h-.037),(depth-.003,h-.037),
                        (depth-.003,h),(.006,h),(.002,h-.0017),(0.,h-.0055)],
                 rng.choice(flats))
            slab(g,pts,[(.016,h-RISE-.002),(.042,h-RISE-.002),
                        (.042,h-.036),(.016,h-.036)],rng.choice(faces))
    obj = put('扇阶',FLIGHT,g,'正面、斜走和东侧回望均见四道高差。用窗口、栏端和铺装接缝约束弧线。阶高、坡度及石板分段估计。')
    obj['高差数'] = COUNT
    obj['每道分石数'] = BAYS
    obj['依据补记'] = '三段运动影像交叉投影，四道弧线联立拟合。数值均为建模尺度，未现场量尺。'


def lane(put,xs):
    g = Shape()
    # The road rises gently to the lowest stone. Run the tining and
    # moisture falloff along the curved road, retaining a dry travelled strip.
    levels = (.0,.033,.096,.24,.63,1.1,1.368)
    rows = []
    uv = []
    chain = 0.
    start = cheek(COUNT-1)
    xs = [start+(EAST-start)*i/GRID for i in range(GRID+1)]
    for i,x in enumerate(xs):
        top = step_point(x,COUNT-1)[1]
        low = curb(x)
        span = top-low
        require(span>1.46,'West verge pinched')
        if i:
            chain += hypot(x-xs[i-1],lip(x)-lip(xs[i-1]))
        edges = [low+f*(span-1.368) for f in (0.,.046,.169,.473,.789)]
        row = edges+[top-f for f in levels[::-1]]+[top+.061]
        rows.append([(x,y,grade(x,y)) for y in row])
        uv += [(chain,top-y,max(0.,min(y-low,top-y))) for y in row]
    v = [xyz for row in rows for xyz in row]
    w,n = len(rows[0]),len(v)
    f = []
    for i in range(0,n-w,w):
        for j in range(i,i+w-1):
            f.append((j,j+w,j+w+1,j+1))
            b = j+n
            f.append((b,b+1,b+w+1,b+w))
    outline = [*range(0,n,w),*range(n-w+1,n),*range(n-w-1,0,-w),*range(w-2,0,-1)]
    for i,j in zip(outline,outline[1:]+outline[:1]):
        f.append((i,i+n,j+n,j))
    g.solid(v+[(x,y,-.083) for x,y,z in v],f,pavement())
    ob = put('扇阶',LANE_NAME,g,'路沿至阶下缓升，同步收进廊端。两端标高接旧地坪，实际坡度待测。')
    attr = ob.data.attributes.new(LANE,'FLOAT_VECTOR','POINT')
    attr.data.foreach_set('vector',[a for row in uv*2 for a in row])


def drains(put):
    from gallery_cases import splice
    from gallery_iron import cover, edge, fracture, grate, rounded
    g = Shape()
    rng = Random(2205)
    worn = stone('检查井回填水泥',(.159,.157,.144),1.08,.374,.0016)
    joint = stone('填缝沥青',(.052,.047,.037),.62,.31,.0011)
    plate = stone('井圈旧铁·西阶',(.155,.139,.118),.71,.32,.0012,.24,.64)
    x = -81.454
    for mode,px,py,ang in (('grate',x,curb(x)+.245,.095),
                           ('plate',-78.394,141.470,.038),
                           ('cap',-77.756,139.794,1.603)):
        bay = Shape()
        if mode=='grate':
            grate(bay)
        elif mode=='cap':
            cover(bay,rng)
        else:
            # First cover by the bottom riser, about 3:2. The casting
            # has a shallow lattice and two recesses on the far side.
            section(bay,rounded(0.,0.,.611,.921,.011),-.002,.0038,joint)
            edge(bay,rounded(0.,0.,.597,.908,.009),.0034,.003,.026,plate)
            for i in range(10):
                for j in range(15):
                    x,y = (i-4.5)*.0565,(j-7.)*.057
                    if i==7 and j in (4,10):
                        edge(bay,rounded(x,y,.043,.034,.006),.0061,.0017,.049,joint)
                    else:
                        section(bay,[(x-.024,y),(x,y-.024),(x+.024,y),(x,y+.024)],
                                .0059,.00768,plate)
        w,h = (.402,.536) if mode=='plate' else (.384,.39)
        if mode=='grate':
            h = .219
        poly = [(-w,-h),(w-.012,-h),(w,-h+.062),(w,h),(-w+.019,h),(-w,h-.101)]
        section(bay,poly,-.012,.00088,worn)
        fracture(bay,poly+[poly[0]],.0011,rng,.004,joint)
        item = transform(bay,place(px,py,0.,ang))
        item.verts = [(x,y,z+grade(x,y)) for x,y,z in item.verts]
        splice(g,item)
    # Two transverse construction joints visible in the same approach.
    for x in (-81.008,-85.27):
        y0 = curb(x)+.006
        y1 = step_point(x,COUNT-1)[1]+.02
        for i in range(24):
            a,b = y0+(y1-y0)*i/24,y0+(y1-y0)*(i+1)/24
            vs = [(x+dx,y,grade(x+dx,y)+.00084)
                  for dx,y in ((-.006,a),(.006,a),(.006,b),(-.006,b))]
            g.shell([(u,v,z-.014) for u,v,z in vs],vs,joint)
    put('扇阶','西阶前长篦和双孔盖板',g,'弧道近草沿有双列泄水篦。向廊柱走可见并列平盖和双孔方盖。位置和尺寸为估计。')


def build(put):
    deck = flags(True)
    riser = finish('阶立面',(.431,.356,.299),.83)
    xs = [WEST+(EAST-WEST)*i/GRID for i in range(GRID+1)]
    g = Shape()
    outline = [(x,lip(x)+.092) for x in xs]+[(EAST+.14,lip(EAST)+.161),
              (EAST+.14,147.969),(-79.65,147.772),(-79.909,147.605),APRON_END,(WEST-.038,lip(WEST)+.094)]
    section(g,outline,.04,HIGH-.046,riser)
    section(g,outline,HIGH-.047,HIGH,deck)
    put('扇阶','西端接直廊石坪',g,'展窗、外梯及门廊之间为连续石地，边界按柱脚和栏端估计，石缝据 V37 反投。')
    steps(put,xs)
    lane(put,xs)
    drains(put)


def verify():
    def deck(name):
        ob = scene('31').objects[TAG+name]
        return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],
                                    [tuple(p.vertices) for p in ob.data.polygons])
    staircase = deck(FLIGHT)
    road = deck(LANE_NAME)
    samples = 0
    for i in range(BAYS):
        for k in range(COUNT):
            x = cheek(k)+(EAST-cheek(k))*(i+.48)/BAYS
            _,y,z = step_point(x,k)
            p = staircase.ray_cast((x,y+.053,1.2),(0.,0.,-1.),1.4)[0]
            require(p is not None and abs(p.z-z)<.00017,'West tread missing')
            lower = road if k+1==COUNT else staircase
            q = lower.ray_cast((x,y-.032,1.2),(0.,0.,-1.),1.4)[0]
            require(q is not None and abs(p.z-q.z-RISE)<.003,'West rise changed')
            samples += 2
    require(len(scene('31').objects[PAVING].data.vertices)==APRON_COUNT,'Paving joints changed')
    return dict(risers=COUNT,go=GOING,rise=RISE,bays=BAYS,samples=samples)
