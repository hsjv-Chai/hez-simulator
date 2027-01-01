# SPDX-License-Identifier: GPL-3.0-or-later
"""Field details along the lawn from the timber walk to the west steps."""
from math import sin, cos, tau
from random import Random

from mathutils import Matrix, Vector
from kit import Shape, scene
from gallery_fittings import TAG, finish
from gallery_surface import Finish
from gallery_junction import block, rings
from gallery_meadow import GRASS
from survey_parts import require, beam, tree, grain, place

GROUP = '草坡题石和西阶花灯'
LIGHT = '西阶四层书灯'
LOW = '矮树前的绿漆帽灯'
GROTTO = '石径尽头立峰'
NOTE = ('V11 草坪口回看、长凳近景和西阶前取景。黑灯四层叠片、树牌斜面和独石按画面复核，'
        '背面与灌丛遮挡处为推测。只保留树牌类别，个人题名不制作。')
ORIGIN = (-73.086,73.701)
BASE = .11377


def lantern(st,floor):
    # Four stationary sightings. The lowest glass starts at 1.717 m,
    # the highest terminates at 2.340. Top partially hidden by a branch.
    g = Shape()
    body = finish('书灯炭黑拉丝',(.014,.016,.024),.451,.34)
    grain(body,218.,.00043,.37,(.321,.547,2.11))
    seam = finish('灯缝石墨',(.023,.024,.021),.597,.198)
    cap = finish('灯肩积尘',(.166,.143,.104),.786)
    milk = finish('旧磨砂灯罩',(.572,.574,.493),.386)
    brass = finish('书页铜片',(.328,.236,.082),.423,.678)
    grain(brass,146.,.0018,.58,(.42,.991,1.83))
    stone = finish('书灯青灰水泥',(.111,.104,.088),.797)
    def stack(x,y,z,w,h,m,edge=.003):
        p = [Vector((x+u*w*.5,y+v*w*.5)) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
        block(g,p,z,z+h,m,edge)
    # The uphill corner rests on the first paving strip. The plinth
    # continues down to soil where the slab ends on the west.
    g.box(-.201,.0,.011,.147,.534,.20554,stone)
    stack(.0,.0,BASE,.558,.071,stone,.008)
    stack(.0,.0,BASE+.071,.432,.021,seam)
    stack(.0,.0,BASE+.092,.454,1.717-BASE-.092,body)
    stack(.0,.0,1.717,.243,.623,seam)
    for i,(shift,wide) in enumerate(((.012,.392),(-.015,.484),(.022,.406),(-.031,.485))):
        z = 1.717+i*.15575
        stack(shift,0.,z,wide,.014,cap)
        stack(shift,0.,z+.014,wide-.002,.134,milk)
        stack(shift,0.,z+.148,wide,.00775,seam,.001)
        if i==2:
            g.box(shift,wide*.5,z+.081,wide-.017,.006,.128,brass)
            for dx in (-.16,.16):
                g.rod((shift+dx,wide*.5,z+.08),(shift+dx,wide*.5+.006,z+.08),.005,cap)
    stack(.0,.0,2.34,.456,.279,body)
    stack(.0,.0,2.619,.458,.01,seam)
    ob = st.add(GROUP,LIGHT,g,(0.,0.,0.),note=NOTE)
    ob.matrix_world = place(*ORIGIN,0.,-.0104)
    ob['叠片数'] = 4
    # The far green fixture has an opaque conical cap and a narrow band
    # of opal glass. The nearer lawn fixtures are a different design.
    g = Shape()
    green = finish('低柱青漆',(.039,.082,.053),.527,.216)
    x,y = -88.201,72.991
    p = floor(x,y)
    for a,b,r,s,m in ((-.074,.023,.132,.128,seam),(.023,.414,.109,.108,green),
                      (.414,.436,.131,.134,green),(.436,.482,.105,.105,milk),
                      (.482,.494,.135,.135,seam),(.494,.518,.139,.081,green),
                      (.518,.531,.081,.012,green)):
        g.rod((0.,0.,a),(0.,0.,b),r,m,32,s)
    ob = st.add(GROUP,LOW,g,(0.,0.,0.),note=NOTE)
    ob.matrix_world = Matrix.Translation(p)


def granite(label,tint):
    f = Finish(label,tint,.877)
    uneven = f.noise(9.37,5.35,.681)
    quartz = f.noise(156.4,2.39,.661)
    dots = f.noise(412.,2.75,.61)
    broken = f.ramp(f.add(quartz,f.mul(.391,dots)),.427,.906,.096,1.93)
    hide = f.ramp(uneven,.296,.721,.395,1.189)
    rust = f.ramp(f.add(f.mul(uneven,.343),quartz),.652,.944,.0,.389)
    colour = f.mix(f.tint,(.287,.192,.108,1.),rust,'MIX')
    f.set('Base Color',f.mix(colour,f.mul(broken,hide)))
    f.relief(f.add(quartz,dots),.0039,.753,f.relief(uneven,.012,.712))
    return f.ready()


def peak(st,floor):
    g = Shape()
    basalt = granite('皱面青石',(.089,.091,.108))
    shadow = granite('石窝深苔',(.049,.051,.033))
    # The clear view at 65 s has a broken crown over a narrow neck, a
    # projecting right face and a dark recess halfway down the left side.
    rng = Random(2307)
    def ridge(rows,n,m):
        outlines = []
        for x,y,z,a,b in rows:
            ring = []
            for i in range(n):
                t = tau*i/n
                w = rng.uniform(.83,1.151)
                ring.append((x+cos(t)*a*w,y+sin(t)*b*w,z+rng.uniform(-.028,.027)))
            outlines.append(ring)
        # Non-planar outlines use explicit triangles to retain the crags.
        verts = [p for row in outlines for p in row]
        faces = []
        for j in range(len(rows)-1):
            for i in range(n):
                a,b = n*j+i,n*j+(i+1)%n
                faces.extend(((a,b,b+n),(a,b+n,a+n)))
        end = len(verts)-n
        faces.extend((tuple(reversed(range(n))),tuple(range(end,end+n))))
        g.solid(verts,faces,m)
    ridge(((0.,0.,-.182,.424,.353),(.04,.01,.18,.465,.327),
           (.06,.03,.415,.326,.246),(.121,-.08,.645,.198,.191),
           (.135,-.092,.871,.237,.169),(.017,-.092,1.037,.272,.252),
           (.0,-.003,1.173,.188,.22),(-.043,.051,1.243,.19,.189)),12,basalt)
    ridge(((-.045,.18,-.137,.31,.322),(.073,.213,.197,.221,.235),
           (.158,.202,.357,.121,.148),(.209,.141,.759,.122,.085)),9,shadow)
    ridge(((-.071,.1,.774,.165,.13),(-.124,.017,.931,.239,.231),
           (-.091,.043,1.069,.245,.241),(-.131,.027,1.141,.139,.183)),10,basalt)
    ob = st.add(GROUP,GROTTO,g,(0.,0.,0.),note=NOTE)
    ob.matrix_world = Matrix.Translation(floor(-67.199,77.929))


# Five schematic characters visible on the nearest aluminium label. Each
# stroke belongs to the geometry; no fonts, scans or text-bearing textures.
SKETCH = (
    ('13 43','21 29','24 17','24 46','61 72','43 93','64 46','74 96','56 89','86 49'),
    ('13 93','41 36 18','34 74 65 39','45 68 99'),
    ('13 43','21 29 19','16 45','51 91 94 54 51','55 95 99 89','55 59','57 97','58 98'),
    ('11 41 46','11 16','22 26 19','36 49','51 62','81 72','52 92 95 55 52',
     '63 64','73 74','83 84','56 96 99 59 56','57 97'),
    ('13 33','21 29','23 16','23 35','42 62 55 49','43 69','64 94','81 89 79','65 77'))


def plaque(g,plate,ink,fasten):
    g.box(0.,0.,.0028,.165,.14,.0036,plate)
    def stroke(a,b,w=.00046):
        beam(g,(*a,.00482),(*b,.00482),.00033,w,ink,across=(.0,.0,1.))
    for x in (-.079,.079):
        stroke((x,-.061),(x,.061))
    for y in (-.065,.065):
        stroke((-.076,y),(.076,y))
    for x in (-.075,.075):
        for y in (-.061,.061):
            g.rod((x,y,.00458),(x,y,.00584),.0026,fasten,8,.0021)
    for j,letter in enumerate(SKETCH):
        for row in letter:
            pts = [((j-2)*.023+(int(p[0])-5)*.00231,
                    .043-(int(p[1])-5)*.00244) for p in row.split()]
            for a,b in zip(pts,pts[1:]):
                stroke(a,b,.00196)


def tags(st):
    plate = finish('树牌氧化铝',(.475,.503,.511),.673,.301)
    ink = finish('树牌石墨色',(.034,.031,.041),.757)
    fasten = finish('树牌压钉',(.213,.206,.154),.439,.671)
    stones = (granite('灰白洗石',(.183,.158,.123)),granite('浅赭洗石',(.245,.167,.122)))
    # Centres refer to the front face of a sloping slab, not the stem foot.
    # No. 1 was matched in frames 263/272/281. Occluded labels left blank.
    sites = (((-75.57,82.675,.411),(.486,-.871,.068),(-.56,-.25,.784),.462,.416),
             ((-69.739,78.724,.411),(-.685,.729,.0),(-.473,-.444,.756),.475,.339),
             ((-96.134,79.5,.541),(.71,.704,.0),(.494,-.498,.713),.397,.384),
             ((-88.72,75.785,.855),(.736,.677,.0),(.414,-.449,.79),.412,.411),
             ((-76.78,79.241,.517),(-.569,-.822,.0),(-.661,.467,.602),.391,.432))
    for j,(p,side,up,w,h) in enumerate(sites):
        g = Shape()
        rng = Random(1774+j)
        rows = []
        for z,r in ((-.313,.791),(-.184,1.),(-.04,.95),(-.011,.818),(0.,.625)):
            pts = []
            for k in range(22):
                phi = tau*k/22.
                c,s = cos(phi),sin(phi)
                def corner(t):
                    return (.5 if t>0. else -.5)*abs(t)**.573
                x,y = corner(c)*r*w,corner(s)*r*h
                wobble = .0 if not z else rng.uniform(-.004,.004)
                pts.append((x+rng.uniform(-.009,.01),y+rng.uniform(-.008,.009),z+wobble))
            rows.append(pts)
        rings(g,rows,stones[j%2],True)
        if not j:
            plaque(g,plate,ink,fasten)
        else:
            g.box(0.,0.,.0018,.171,.128,.0036,plate)
        z = Vector(up).normalized()
        y = z.cross(Vector(side)).normalized()
        x = y.cross(z)
        m = Matrix((x,y,z)).transposed().to_4x4()
        m.translation = Vector(p)
        ob = st.add(GROUP,'小径铭石%02d'%(j+1),g,(0.,0.,0.),note=NOTE)
        ob.matrix_world = m


def install(st):
    sc = scene('31')
    terrain = tree([sc.objects[TAG+GRASS]],Matrix.Identity(4))
    def floor(x,y):
        return terrain.ray_cast((x,y,3.),(0.,0.,-1.),3.145)[0]
    lantern(st,floor)
    peak(st,floor)
    tags(st)


def verify():
    sc = scene('31')
    def get(label):
        ob = sc.objects[TAG+label]
        require(list(ob.users_scene)==[sc],'Meadow landmark visible in another study')
        return ob
    light = get(LIGHT)
    require(light['叠片数']==4 and (light.matrix_world.translation-Vector((*ORIGIN,0.))).length<.001,
            'Book lantern position')
    require(abs(max(v.co.z for v in light.data.vertices)-2.629)<.002,'Book lantern cap')
    require(len(get(GROTTO).data.vertices)>156 and get(LOW).location.z>.41,'Rocks and luminaires')
    corners = [get('小径铭石%02d'%i) for i in range(1,6)]
    require(all(.0<o.matrix_world.to_3x3().col[2].z<.97 for o in corners),'Tablet slopes')
    return dict(layers=4,plaques=len(corners),sculptural_rocks=1)
