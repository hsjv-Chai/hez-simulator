# SPDX-License-Identifier: GPL-3.0-or-later
"""Seven risers under the window in 31. Distances are local to the 45° wall."""
from math import hypot, sqrt
from random import Random

from mathutils import Vector
from mathutils.bvhtree import BVHTree
from kit import Shape, scene
from survey_parts import cut_components, require, section
from gallery_fittings import TAG
from gallery_surface import PREFIX, stone

FAN = TAG+'浅石扇形拼花平台'
WEST = '门廊西阶 · 弧形踏步与草间铺石'
LABEL = '窗下侧阶与斜压顶'
PATH = '窗下错缝石路'
R = sqrt(.5)
# The face width fixes the unit. Three views constrain ratios much better
# than metres. Lock both existing pads, not a guessed intermediate step.
WIDTH, RUN, RISE = 1.960, .440, .166
STEPS, START = 7, 1.828
TOE, PITCH = -1.360, .384
CAP, WALL = .535, .0013


def world(s,t,z):
    return (-45.4-R*(s+t),85.33+R*(t-s),z)


def local(p):
    x,y,z = p
    return -R*(x+45.4+y-85.33),R*(y-85.33-x-45.4),z


def key(ob,i):
    return local(ob.matrix_world@ob.data.vertices[i].co)


def joins(ob):
    # Retained heights. In 31 the last sector bends back parallel to the
    # window jamb. The other three faces remain independent of these seven.
    z0 = key(ob,53)[2]
    sc = scene('31')
    far = sc.objects.get(TAG+'西阶弧形原台基') or sc.objects[WEST]
    (end,left,z1),(other,right,z2) = [key(far,i) for i in (6834,6835)]
    require(abs(z0-.3758)<.001 and abs(z1-1.7328)<.001 and abs(z1-z2)<.0001 and
            abs(other-end)<.0001 and abs(end-5.029)<.001 and
            min(left,right)<0 and max(left,right)>WIDTH+CAP,'Window landing')
    return z0,z1,end,z1-STEPS*RISE


def bend_end(ob):
    """Turn just the stone run-outs and their trim in plan. All four slab
    elevations and the joins on the other side of the wall stay put.
    The shallow lip ring has two faces on either side of the slab edge.
    """
    transform = ob.matrix_world.copy()
    inv = transform.inverted()
    source = [key(ob,i) for i in range(4352)]
    for k,(a,b,c,stop) in enumerate(((0,47,53,664),(664,738,745,1784),
                                     (1784,1858,1865,2904),(2904,2978,2985,4024))):
        nose,reach = TOE-k*PITCH,2.292-k*.165
        # Travel from the curve to the short straight at the window. Leave
        # a full course between adjacent mitres, even at the lawn corner.
        start = source[b][:2]
        dest = [start]
        for j in range(1,6):
            u = j/5
            dest.append((start[0]+u*(nose-start[0]),
                         reach+(start[1]-reach)*(1-u)**2))
        if k:
            dest.append((nose,reach-.112))
        dest.append((nose,-.156-.156*k))
        require(len(dest)==c-b+1 and abs(source[c][0]+2.1015+.09517*k)<.003,
                'Window course changed')
        def mitre(line,i):
            a = (Vector(line[i])-Vector(line[i-1])).normalized()
            b = (Vector(line[i+1])-Vector(line[i])).normalized()
            return Vector((-a.y-b.y,a.x+b.x))/(1+a.dot(b))
        old = [p[:2] for p in source[b-1:c+2]]
        new = [old[0],*dest,old[-1]]
        for i in range(a,stop):
            s,t,z = source[i]
            for j,pt in enumerate(old[1:-1],1):
                if hypot(s-pt[0],t-pt[1])>.031:
                    continue
                n = mitre(old,j)
                distance = (Vector((s,t))-Vector(pt)).dot(n)/n.length_squared
                q = Vector(new[j])+mitre(new,j)*distance
                ob.data.vertices[i].co = inv@Vector(world(q.x,q.y,z))
                break
    ob.data.update()
    require(abs(key(ob,53)[0]-TOE)<.0001 and abs(key(ob,52)[0]-TOE)<.0001,'Stone lip')


def profile(g,shape,a,b,material):
    """s,z outline swept away from the wall along +t."""
    if sum(x*Y-y*X for (x,y),(X,Y) in zip(shape,shape[1:]+shape[:1]))<0:
        shape = shape[::-1]
    g.shell([world(s,a,z) for s,z in shape],[world(s,b,z) for s,z in shape],material)


def slope(s,z0,zfoot):
    start,stop = TOE+.018,START-.281
    k = max(0.,min(1.,(s-start)/(stop-start)))
    return z0+.0062+k*(zfoot-z0-.0062)


def paving(st,tread,joint,palette,low,foot):
    g = Shape()
    rng = Random(19)
    def flag(s,a,t,b,dh,depth,mat):
        z,u = slope(s,low,foot)+dh,slope(a,low,foot)+dh
        profile(g,[(s,z-depth),(a,u-depth),(a,u),(s,z)],t,b,mat)
    # Paving on a shallow bed. Separate stones sit above the mortar and
    # follow the same gradient so the joint can't create a phantom riser.
    at = TOE+.018
    length = START-.281-at
    for i in range(9):
        a = at+length*i/8
        b = at+length*(i+1)/8 if i<8 else START+.004
        flag(a,b,WALL,WIDTH,-.009,.431,joint)
        spans = ([WALL,.432,1.264,WIDTH] if i%2==0 else [WALL,.835,1.688,WIDTH])
        if i==8:
            spans = [WALL,WIDTH/2,WIDTH]
        for left,right in zip(spans,spans[1:]):
            gap = .0047 if i<8 else .0016
            flag(a+gap,b-gap,left+gap,right-gap,rng.uniform(-.002,0.),.052,
                 rng.choice(palette) if i<8 else tread)
    flag(TOE+.012,at,WALL,WIDTH,-.002,.141,joint)
    return st.add('廊道',PATH,g,note='窗下直梯与弧阶之间可见错缝长方石和一道窄收边。'
                  '下伏微坡衔接旧标高，块长及坡度按两端估算。')


def flight(g,low,end,foot,tread,trim,joint,palette):
    # Each tread is two closed slabs with a central joint and a rounded
    # bullnose. Separate faces, not dark ink on a second flight.
    for j in range(STEPS):
        x = START+j*RUN
        u = x+RUN if j+1<STEPS else end
        z = foot+(j+1)*RISE
        toe = x+.015
        underside = .204+.258*(x-START)
        # A solid precast support. Keep the undercroft above the older fan.
        profile(g,[(toe,underside),(u,underside),(u,z-.004),(toe,z-.004)],
                WALL,WIDTH,joint)
        # The exposed tread returns on the far side of the riser above it.
        for side,(t0,t1) in enumerate(((WALL,WIDTH*.5-.0014),(WIDTH*.5+.0014,WIDTH))):
            mat = tread if (j+side)%5 else palette[0]
            cap = [(x,z-.008),(x+.002,z-.004),(x+.006,z-.001),
                   (x+.011,z),(u-.0004,z),(u-.0004,z-.034),(x+.006,z-.034),
                   (x+.002,z-.031),(x,z-.027)]
            profile(g,cap,t0,t1,mat)
            profile(g,[(x+.012,z-RISE-.002),(x+.053,z-RISE-.002),
                       (x+.053,z-.034),(x+.012,z-.034)],t0,t1,trim)
        # Seal the thin centre joint and the contact with the next slab.
        profile(g,[(x+.007,z-.034),(u+.0003,z-.034),(u+.0003,z-.0017),
                   (x+.007,z-.0017)],WIDTH*.5-.0015,WIDTH*.5+.0015,joint)
        if j:
            profile(g,[(x-.001,z-RISE-.085),(x+.016,z-RISE-.085),
                       (x+.016,z-RISE-.001),(x-.001,z-RISE-.001)],WALL,WIDTH,joint)
    # The last narrow strip by the sill goes behind the moulding.
    profile(g,[(START-.007,.052),(START+.018,.052),(START+.018,foot-.009),
               (START-.007,foot-.009)],WALL,WIDTH,trim)


def walk(fan,t):
    low,top,end,foot = joins(fan)
    out = [(TOE-(k+.5)*PITCH,low+k*.175) for k in reversed(range(4))]
    out += [(s,slope(s,low,foot)) for s in (.04,START-.281,START-.105)]
    out.extend((START+(i+.50)*RUN,foot+(i+1)*RISE) for i in range(STEPS))
    out.extend([(end-.121,top),(end+.274,top)])
    return [world(s,t,z) for s,z in out]


def install(st,ob):
    require(ob==scene('31').objects[FAN] and ob.data.users==1 and
            len(ob.users_scene)==1 and ob.data!=scene('01').objects[ob['HZ2_基准']].data,
            'Return needs a private bent fan')
    require(len(ob.data.vertices)==4416 and abs(key(ob,4352)[2]-1.1212)<.001,
            'Old four-step insert')
    cut_components(ob,range(4352,4416),4416)
    bend_end(ob)
    low,top,end,foot = joins(ob)
    joint = stone('窗侧暗缝',(.082,.067,.058),1.283,.183,.0006)
    tread = stone('压顶米石窗阶',(.384,.324,.268),1.639,.108,.00083,
                  tile='granite_tile',avg=.122)
    trim = stone('压顶米石踢面',(.298,.236,.183),1.535,.16,.00114,
                 tile='granite_tile',avg=.122)
    palette = [stone('汀步花岗石窗'+str(i),rgb,1.477,.137,.00148,
                     tile='granite_tile',avg=.122) for i,rgb in enumerate(
                         ((.343,.300,.254),(.312,.285,.245),(.268,.245,.208)))]
    paving(st,tread,joint,palette,low,foot)
    g = Shape()
    flight(g,low,end,foot,tread,trim,joint,palette)
    import gallery_return_finish as detail
    detail.cheek(g,end,foot,tread,trim,joint,palette)
    detail.surrounds(st,end,low,foot,tread,trim,joint,palette)
    return st.add('廊道',LABEL,g,note='窗边七道立面，踏面分两块，上下平台及斜墙帽对照正反实拍。'
                  '旧两端楼面标高固定，净宽、进深、板缝和接坡是比例估计。')


def verify():
    sc = scene('31')
    ob = sc.objects[FAN]
    base = scene('01').objects[ob['HZ2_基准']]
    require(ob.data!=base.data and len(ob.data.vertices)==4352 and
            len(base.data.vertices)==4416,'Return source isolation')
    z0,z1,end,foot = joins(ob)
    stairs,pad = [sc.objects[PREFIX+key] for key in (LABEL,PATH)]
    require(all(len(o.users_scene)==1 for o in (stairs,pad)) and
            .15<(z1-foot)/STEPS<.18 and .08<RISE/WIDTH<.09 and
            .2<RUN/WIDTH<.25 and (foot-z0)/(START-.30-TOE)<.075,
            'Return proportions')
    # Cast onto the actual split surfaces, independent of vertex order.
    def probe(ob):
        tree = BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],
                                    [tuple(p.vertices) for p in ob.data.polygons])
        def at(s,t):
            point = tree.ray_cast(world(s,t,z1+.54),(0.,0.,-1.),3.)[0]
            require(point is not None,'Window surface missing')
            return point.z
        return at
    at = probe(stairs)
    for i in range(7):
        s = START+i*RUN
        z = z1-(6-i)*RISE
        for t in (.115,.514,1.214,WIDTH-.15):
            require(abs(at(s+.068,t)-z)<.00012 and abs(at(s+.40,t)-z)<.00012,
                    'Wrong tread height')
            if i:
                require(abs(at(s-.036,t)-z+RISE)<.00012,'Wrong riser')
        require(at(s+.072,WIDTH/2)<z-.0008,'Missing central split')
    require(abs(at(end-.007,.629)-z1)<.00012,'Last step does not meet landing')
    at = probe(pad)
    for j in range(39):
        s = TOE+.030+j*(START-TOE-.047)/38
        require(abs(at(s,.858)-slope(s,z0,foot))<.012,'Approach to window stair')
    return dict(risers=STEPS,landing=round(z1,4),rise=RISE,run=RUN,clear=WIDTH)
