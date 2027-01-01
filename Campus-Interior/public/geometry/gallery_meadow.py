# SPDX-License-Identifier: GPL-3.0-or-later
"""Lawn and seats between the timber walk and the western stairs of the tower.

The V11 camera crosses the fork and turns around beside both seats. V07
looks back from the other direction. Keep the earlier sketch in scene 01.
"""
from math import cos, sin, pi, hypot, atan2, sqrt, tau
from random import Random

import bmesh
from mathutils import Vector, Matrix
from kit import scene, Shape
from survey_parts import clone, require, tree, beam, grain
from gallery_fittings import TAG, finish

NOTE = 'V11 草坪回望、V07 穿廊，航拍 124 校正木廊与石脚长凳。过渡曲线和灌丛树冠为估计。'
TRAIL = '旧路衔接 · 石板路边界'
KEEP = '木廊外保留石板路'
REMOVED = (('长椅.004',112),('果皮箱',192),('果皮箱.002',192),('果皮箱.003',192))
BUSHES = (
    ('石楠',(73,74,75,76,77,78,120,66,67,91,92,93,94,95,96,105,106,107,108,127,128,142,143)),
    ('金叶',(3,4,5,6,45,26,46,47,61,62,63,64)),
    ('樟',(141,142,143,146,147,*range(174,184),189)),
    ('桂',(408,332,333,337,338,*range(366,371),*range(386,392),*range(399,404),*range(417,422))),
)
TREES = ('榉树.007','香樟.069','悬铃木.018','水杉.021','水杉.026','悬铃木.017',
         '香樟.061','香樟.068','香樟.173','榉树.012','榉树.013','水杉.002','水杉.027',
         '水杉.010','水杉.006','槭树.002','香樟.063','悬铃木.023','香樟.041','香樟.049',
         '香樟.044','香樟.036')

# Keep the south mouth and the eastward return, ending underneath the
# retained path. Both sets of end caps lie beneath new stones or turf.
def trim_road():
    ob = clone(TRAIL,TAG+KEEP)
    mesh = ob.data
    require(len(mesh.vertices)==8219,'Previous path revisions need a fresh tie')
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        bm.transform(ob.matrix_world)
        for k,t in ((1,59.40),(1,86.55),(1,101.47),(1,106.30),
                    (0,-78.88),(0,-84.12),(0,-103.0)):
            n = Vector((1.,0.,0.)) if k==0 else Vector((0.,1.,0.))
            bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                                   plane_co=n*t,plane_no=n,dist=.00001)
        def spent(p):
            x,y,_ = p
            return y>59.40 and ((x<-78.88 and y<86.55) or
                    (x<-84.12 and y<101.47) or (x<-103. and y<106.3))
        drop = [f for f in bm.faces if spent(f.calc_center_median())]
        require(len(drop)>500,'Earlier road curve changed')
        bmesh.ops.delete(bm,geom=drop,context='FACES')
        bm.transform(ob.matrix_world.inverted())
        bm.to_mesh(mesh)
    finally:
        bm.free()
    mesh.update()
    ob['HZ2_依据'] = NOTE
    return ob


def replaced():
    yield from REMOVED
    for n,values in BUSHES:
        for i in values:
            yield '灌木 · '+n+'.%03d'%i,3236
    for n in TREES:
        yield n,None


def originals():
    a,b = scene('01'),scene('31')
    require(a.objects[TRAIL]==b.objects[TRAIL],'Timber garden path already replaced')
    changes = {TRAIL:trim_road()}
    for n,size in replaced():
        ob = b.objects[n]
        require(ob==a.objects[n] and (size is None or len(ob.data.vertices)==size),
                'Lawn collision '+n)
        changes[n] = None
    return changes

GROUP = '草坪岔口与两张石脚凳'
PAVING = '草坪曲径与岔口石板'
GRASS = '长凳下面的起伏草坡'
CHAIRS = ('木廊口朝北石脚凳','岔路近阶石脚凳')
LAMPS = '草坪转角三盏矮灯'
# The long dimension of the planks is local Y. Four points on each
# seat were triangulated separately before imposing a common section.
BENCH = ((-89.383,77.596,.208,.466),(-78.06,80.199,.209,-.797))
LAMP_SITES = ((-90.932,77.384,-2.73),(-80.434,81.186,-2.876),(-71.447,76.041,-.61))


def add(st,label,g):
    return st.add(GROUP,label,g,(0.,0.,0.),note=NOTE)


def lines():
    from gallery_wood import ribbons, plan, site
    edge,_,z,_,_ = ribbons()[1][0]
    a,b = [plan(*p) for p in edge[::-1]]
    z0 = site((0.,0.,z))[2]
    # Explicit section ends keep the flares on the grass side of the two
    # bench pads. Each section runs from the right edge to the left edge.
    through = [
        (a,b,z0),
        ((-96.286,75.034),(-96.776,76.466),.223),
        ((-93.441,76.313),(-94.022,77.667),.212),
        ((-90.154,77.788),(-90.762,79.119),.214),
        ((-88.277,78.707),(-88.916,80.024),.215),
        ((-85.323,80.091),(-85.928,81.409),.210),
        ((-83.341,80.985),(-83.877,82.347),.213),
        ((-81.047,81.500),(-81.184,83.122),.215),
        ((-78.768,81.387),(-78.617,83.245),.215),
        ((-77.382,81.117),(-76.913,82.494),.216),
        ((-75.989,80.631),(-75.375,81.937),.213),
        ((-74.241,79.746),(-73.463,80.986),.217),
        ((-72.769,78.633),(-71.825,79.727),.214),
        ((-71.368,77.248),(-70.240,78.149),.214),
        ((-70.713,76.369),(-69.166,77.091),.210),
        ((-70.254,75.193),(-68.195,75.942),.214),
        ((-70.012,73.602),(-67.311,74.36),.218)]
    # The shared edge is also the sixth join in the broad Y.
    spur = [(through[8][1],through[7][1],through[7][-1]),
            ((-78.672,84.128),(-80.164,83.673),.198)]
    return through,spur


def lerp(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def courses(strip):
    from gallery_wood import xylen
    for j,(u,v) in enumerate(zip(strip,strip[1:])):
        length = (xylen(u[0],v[0])+xylen(u[1],v[1]))*.5
        n = max(1,round(length/.47))
        def at(i):
            return tuple(lerp(a,b,i/n) for a,b in zip(u[:2],v[:2]))
        for i in range(n):
            z = (v[2]-u[2])/n
            yield at(i),at(i+1),u[2]+z*i,u[2]+z*(i+1),0


def routes():
    a,b = lines()
    def centres(strip):
        return [(*lerp(u,v,.5),z) for u,v,z in strip]
    from gallery_wood import routes as wood
    run = centres(a)
    first = wood()['timber_turn'][1]
    cross = lerp(run[7],run[8],.5)
    run[-1] = lerp(run[-2],run[-1],.90)
    steps = [(-68.619,73.913,.32)]
    return dict(lawn_sweep=[first]+run+steps,
                lawn_fork=run[5:8]+[cross]+centres(b)+[(-79.518,84.375,.196),(-79.734,85.115,.194)],
                lawn_through=[cross,run[8]]+run[9:13])


def _stone(name,c):
    from gallery_surface import Finish
    from gallery_surface import PREFIX
    from kit import d
    saved = d.materials.get(PREFIX+'草坪石径·'+name)
    if saved:
        return saved
    f = Finish('草坪石径·'+name,c,.828)
    grains = f.noise(306.6,2.8)
    clay = f.noise(76.,3.4)
    stain = f.noise(3.15,5.6)
    tone = f.mul(f.ramp(grains,.231,.714,.081,1.725),f.ramp(clay,.256,.76,.481,1.125),
                 f.ramp(stain,.369,.71,.374,1.061))
    f.set('Base Color',f.mix((*c,1.),tone))
    f.set('Specular IOR Level',.161)
    f.relief(grains,.0021,.652,f.relief(clay,.004,.621))
    return f.ready()


def stone_palette():
    stone = [_stone('老汀步'+str(i),t) for i,t in enumerate((
        (.22,.174,.153),(.218,.17,.152),(.184,.154,.134),
        (.194,.146,.135),(.226,.172,.146),(.148,.123,.107)))]
    dark = [_stone('草色老缝'+str(i),t) for i,t in enumerate((
        (.124,.107,.040),(.121,.119,.051),(.143,.112,.047),(.154,.131,.066)))]
    return stone,dark


def lay(st):
    from gallery_wood import stone_strip
    stone,dark = stone_palette()
    rng = Random(101311)
    g = Shape()
    number = 0
    for line in lines():
        for course in courses(line):
            number += stone_strip(g,course,stone,rng.choice(dark),rng)
    # Small horizontal flags under the two seats run to the nearest joint.
    # Their two long edges are parallel to the adjoining boards.
    pads = [
        ((-90.154,77.788),(-88.277,78.707),(-89.751,76.988),(-88.063,77.841)),
        ((-78.768,81.387),(-78.074,81.252),(-78.938,80.742),(-78.445,80.200))]
    for j,(a,b,c,d) in enumerate(pads):
        number += stone_strip(g,((a,b),(c,d),.193,.192,0),stone,rng.choice(dark),rng)
    # Side pads terminate below the flagstone edges. Each of the four
    # supports rests on a complete slab, including the far end of seat two.
    from gallery_junction import block
    for x,y,z,a in BENCH:
        def point(r,s):
            return Vector((x+cos(a)*r-sin(a)*s,y+sin(a)*r+cos(a)*s))
        for left,right in ((-.80,-.303),(-.282,.282),(.303,.80)):
            block(g,[point(left,-.291),point(right,-.291),
                     point(right,.291),point(left,.291)],.072,z-.007,rng.choice(stone))
            number += 1
    add(st,PAVING,g)['汀步块数'] = number


def bench_faces():
    from gallery_surface import Finish
    sets = []
    for i,tint in enumerate(((.057,.025,.013),(.041,.019,.013),(.036,.022,.018))):
        f = Finish('草坡深木'+str(i),tint,.653)
        pos = f.node('TexCoord').outputs['Object']
        def pores(x,y,z):
            sc = f.node('VectorMath',pos,(x,y,z))
            sc.operation = 'MULTIPLY'
            return f.noise(1.,4.2,.585,sc.outputs[0])
        r = pores(83.,5.7,77.)
        ridges = pores(377.,31.,388.)
        split = f.ramp(r,.584,.688,0.,.986)
        light = f.mul(f.ramp(ridges,.321,.684,.05,1.37),f.ramp(r,.284,.601,.55,1.18))
        tint = f.mix(f.tint,(.256,.19,.153,1.),f.mul(split,light),'MIX')
        f.set('Base Color',f.mix(tint,light))
        f.set('Roughness',f.ramp(ridges,.235,.749,.485,.877))
        f.set('Specular IOR Level',.231)
        f.relief(f.add(ridges,split),.0023,.753)
        sets.append(f.ready())
    f = Finish('草坡凳脚破面花岗石',(.143,.119,.11),.872)
    holes = f.noise(106.,3.42,.58)
    grit = f.noise(354.,1.92)
    salt = f.noise(9.97,4.3)
    rough = f.ramp(f.add(holes,f.mul(grit,.562)),.503,.987,.092,1.617)
    foot = f.ramp(f.node('SeparateXYZ',f.pos).outputs['Z'],.216,.481,.337,1.)
    wet = f.ramp(salt,.26,.66,.311,1.28)
    f.set('Base Color',f.mix(f.tint,f.mul(rough,foot,wet)))
    f.relief(f.add(grit,rough),.0095,.731)
    return sets,f.ready(),finish('草坡凳上防锈钉',(.205,.163,.132),.418)


def bench(st,i,x,y,z,a,finishes):
    # Recess the timber ends into the ledges on the two stone supports.
    # Each support in V11/240 fills just over a fifth of the front elevation.
    from gallery_junction import rings
    from survey_parts import place
    g = Shape()
    wood,stone,pin = finishes
    rng = Random(778+i)
    for sign in (-1,1):
        outline = [(.41,-.007),(.759,-.007),(.759,.518),(.746,.532),(.651,.532),
                   (.646,.521),(.646,.439),(.418,.439),(.41,.432)]
        if sign<0:
            outline.reverse()
        rows = []
        for u in (-.227,-.221,-.196,-.134,-.089,-.021,.041,.085,.152,.215,.224):
            r = .006 if abs(u)>.218 else 0.
            rows.append([(u,sign*(v+r*(1. if v<.59 else -1.)+rng.uniform(-.002,.002)),
                          h+(rng.uniform(-.005,.004)-r if h>.511 else 0.)) for v,h in outline])
        rings(g,rows,stone)
    for j in range(4):
        xc = (j-1.5)*.109
        profile = ((-.039,.439),(.039,.439),(.043,.443),(.043,.498),
                   (.04,.502),(-.04,.502),(-.043,.498),(-.043,.443))
        rings(g,[[(xc+u,v,w) for u,w in profile[::-1]] for v in (-.641,.641)],wood[(i+j)%3])
        for m in (-1.,1.):
            y0 = m*.542
            g.rod((xc,y0,.497),(xc,y0,.5028),.0081,pin,11,.0076)
    ob = add(st,CHAIRS[i],g)
    ob.matrix_world = place(x,y,z,a-pi*.5)
    ob['坐板数'],ob['石脚数'] = 4,2


def seats(st):
    from gallery_cases import splice
    from gallery_iron import light_body
    from survey_parts import place, transform
    g = Shape()
    finishes = bench_faces()
    for i,p in enumerate(BENCH):
        bench(st,i,*p,finishes)
    for x,y,angle in LAMP_SITES:
        base = max(.172,float(slope(x,y)[0])-.031)
        splice(g,transform(light_body(.056,angle),place(x,y,base)))
    add(st,LAMPS,g)['矮灯'] = len(LAMP_SITES)

def slope(x,y):
    """Elevation and short turf mask. Shrink the toes beneath both landings."""
    import numpy as np
    import gallery_wood as w
    def ease(v,a,b):
        r = np.clip((v-a)/(b-a),.0,1.)
        return r*r*(3.-2.*r)
    def bump(u,v,rx,ry):
        return np.exp(-((x-u)/rx)**2-((y-v)/ry)**2)
    noise = .038*np.sin(1.29*x+.67*y)+.028*np.sin(.83*x-1.322*y)
    noise += .008*np.sin(4.471*x-5.116*y)
    # Both tree beds stand proud of the flags, with shallower shoulders
    # nearest the dry grass. Accentuate the moss and the joints on those toes.
    z = .283+noise+.236*bump(-95.,82.,6.,2.6)+.233*bump(-96.5,69.8,9.,3.)
    z += .153*bump(-104.,88.,6.,11.)+.090*bump(-75.,84.,5.,4.)
    # Frames 34, 39, 44..69 and 149..162 constrain the slopes behind
    # the two seats. White trunk bases on the south ridge are .65-.87 m
    # above the stone path. Fade the measured strip away from these views.
    ridge = np.interp(x,(-106.,-99.,-96.,-92.,-89.,-86.,-83.,-79.,-76.,-73.),
                        (70.1,69.0,68.50,68.78,69.51,71.43,71.91,68.35,67.98,66.24))
    crest = np.interp(x,(-106.,-100.,-96.,-90.,-84.,-80.,-77.,-73.),
                        (.686,.899,1.027,.951,.874,.905,.892,.539))
    spread = np.interp(x,(-106.,-96.,-91.,-86.,-82.,-77.,-73.),
                         (4.2,5.9,7.2,7.5,9.7,9.0,5.2))
    crown = .291+(crest-.291)*np.exp(-((y-ridge)/spread)**2)
    crown += .174*bump(-79.,77.52,5.12,2.27)+.116*bump(-77.4,69.04,5.,2.8)
    shoulder = ease(x,-106.,-100.)*ease(x,-72.19,-76.4)*ease(y,60.1,65.1)
    shoulder *= ease(y,83.4,80.7)*(1.-ease(y,76.,78.)*ease(x,-89.6,-96.1))
    z = z*(1.-shoulder)+(crown+noise*.784)*shoulder
    z += .091*bump(-89.31,84.304,6.43,4.94)+.149*bump(-74.85,84.66,3.68,1.54)
    z -= .212*bump(-82.886,79.15,1.932,1.794)
    z -= .087*bump(-83.26,77.14,1.616,1.592)
    z += .142*bump(-88.801,75.33,1.785,1.026)
    z += .069*bump(-96.86,69.81,1.967,1.462)
    best = np.zeros_like(x)+1.e4
    level = np.zeros_like(x)
    def segment(u,v):
        nonlocal level,best
        a,b,h,width = u
        c,d,k,end = v
        dx,dy = c-a,d-b
        f = np.clip(((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy),0.,1.)
        distance = np.hypot(x-a-f*dx,y-b-f*dy)-(width+f*(end-width))
        level = np.where(distance<best,h+f*(k-h),level)
        best = np.minimum(best,distance)
    for strip in lines():
        run = [(*lerp(a,b,.5),h,w.xylen(a,b)*.5) for a,b,h in strip]
        for a,b in zip(run,run[1:]):
            segment(a,b)
    for strip in w.cross_rows()[:2]:
        run = [(*w.site(p),.746) for p in strip]
        for a,b in zip(run,run[1:]):
            segment(a,b)
    for u,v,b,a in BENCH:
        d,t = .725*cos(a),.725*sin(a)
        segment((u-d,v-t,b+.008,.36),(u+d,v+t,b+.008,.36))
    # Protect the exact shared rows even when the junction flares.
    segment((-80.89,82.389,.214,1.011),(-78.717,82.321,.214,1.138))
    segment((-79.493,83.206,.205,.995),(-80.396,86.914,.190,.976))
    segment((-73.846,74.4,.193,1.),(-67.,75.5,.211,1.369))
    edge = ease(best,-.055,.807)
    roll = ease(best,-.091,1.27)*ease(x,-105.,-99.2)*ease(y,82.4,80.)
    edge = np.minimum(edge,roll+1.-ease(x,-105.,-99.2)*ease(y,82.4,80.))
    z = (level-.039)*(1.-edge)+(z+.034*ease(best,1.93,.631))*edge
    w0 = ease(x,-115.6,-112.1)*ease(x,-65.1,-67.9)
    w0 *= ease(y,59.70,62.447)*ease(y,99.08,97.4)
    # Keep the new verge off the retained northern path and the tower steps.
    w0 *= 1.-ease(x,-88.8,-84.3)*ease(y,85.2,88.3)
    w0 *= 1.-ease(x,-75.15,-72.432)*ease(y,76.3,73.885)
    z = -.113+(z+.113)*w0
    z -= .116*bump(-75.584,82.666,.571,.514)
    # The low planting toe reaches the west edge of the book lantern.
    z = np.maximum(z,-.11+.314*ease(x,-73.082,-73.557)
                   *ease(y,72.83,73.355)*ease(y,74.93,74.174)*ease(x,-75.,-74.56))
    return z,1.-ease(best,-.032,.32)


def turf(st):
    from gallery_surface import Finish
    import numpy as np
    mat = Finish('草坪石径阴阳草',(.184,.206,.081),.91)
    wide = mat.noise(.563,4.2,.697)
    tufts = mat.noise(5.495,3.3,.62)
    flecks = mat.noise(129.,2.8,.604)
    ash = mat.node('Attribute')
    ash.attribute_name = '石边阴苔'
    base = mat.mix((.014,.033,.006,1.),(.127,.086,.028,1.),
                   mat.ramp(mat.add(wide,mat.mul(.51,tufts)),.555,.992,.0,1.),'MIX')
    edge = mat.mix((.062,.04,.015,1.),(.154,.119,.052,1.),
                   mat.ramp(tufts,.33,.71,.0,1.),'MIX')
    tint = mat.mix(base,edge,ash.outputs['Fac'],'MIX')
    mat.set('Base Color',mat.mix(tint,mat.ramp(flecks,.25,.781,.183,1.495)))
    mat.relief(flecks,.009,.64,mat.relief(tufts,.035,.71))
    n,m = 277,216
    x,y = np.meshgrid(np.linspace(-115.6,-65.1,n+1),np.linspace(59.70,99.08,m+1))
    z,mask = slope(x,y)
    v = np.stack((x,y,z),axis=2).reshape(-1,3).tolist()
    a = np.arange((n+1)*(m+1)).reshape(m+1,n+1)[:-1,:-1].ravel()
    f = (np.stack((a,a+1,a+n+2),1).tolist()+np.stack((a,a+n+2,a+n+1),1).tolist())
    boundary = list(range(n))+[n+(n+1)*k for k in range(m)]
    boundary += [m*(n+1)+n-i for i in range(n)]+[k*(n+1) for k in range(m,0,-1)]
    start = len(v)
    for q,i in enumerate(boundary):
        v.append((*v[i][:2],-.219))
        left = (q-1)%len(boundary)
        f.append((boundary[left],start+left,start+q,i))
    v.append((-90.,80.,-.219))
    f.extend((len(v)-1,start+q,start+(q-1)%len(boundary)) for q in range(len(boundary)))
    g = Shape()
    g.solid(v,f,mat.ready(),range(2*m*n))
    ob = add(st,GRASS,g)
    att = ob.data.attributes.new('石边阴苔','FLOAT','POINT')
    att.data.foreach_set('value',np.pad(mask.ravel(),(0,len(v)-mask.size)).astype('f'))
    ob.data.update()
    ob['草皮网格'] = m*n


def install(st):
    lay(st)
    seats(st)
    turf(st)


def verify():
    sc,src = scene('31'),scene('01')
    def get(name):
        ob = sc.objects[TAG+name]
        require(list(ob.users_scene)==[sc],'Lawn work escaped scene 31 '+name)
        return ob
    require(len(src.objects[TRAIL].data.vertices)==8219 and TRAIL not in sc.objects
            and 3600<len(get(KEEP).data.vertices)<7600,'Earlier paths')
    for n,size in replaced():
        require(n not in sc.objects and n in src.objects,'Earlier seats and planting '+n)
    require(get(LAMPS)['矮灯']==3 and get(GRASS)['草皮网格']==277*216,
            'Lawn detailing')
    surface = tree([get(PAVING)],Matrix.Identity(4))
    for a,b,z in lines()[0][1:-1]:
        p = surface.ray_cast((*lerp(a,b,.5),.565),(0.,0.,-1.),.425)[0]
        require(p is not None and abs(p.z-z)<.04,'Lawn flagstone course')
    for i,key in enumerate(CHAIRS):
        x,y,z,a = BENCH[i]
        s = tree([get(key)],Matrix.Identity(4))
        require(get(key)['坐板数']==4,'Bench slat count')
        for j in range(4):
            t = (j-1.5)*.1024
            hit = s.ray_cast((x+sin(a)*t,y-cos(a)*t,1.),(0.,0.,-1.),.447)[0]
            require(hit and .48<hit.z-z<.54,'Bench solid')
        for v in (-.567,.567):
            pt = (x+cos(a)*v,y+sin(a)*v)
            p = surface.ray_cast((*pt,z+.018),(0.,0.,-1.),.045)[0]
            require(p is not None and abs(p.z-z+.007)<.003,'Flag below seat')
    return dict(seats=len(BENCH), stones=get(PAVING)['汀步块数'])
