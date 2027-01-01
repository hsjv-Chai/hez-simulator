# SPDX-License-Identifier: GPL-3.0-or-later
"""Orchard beside the east arm of the wooden walk, in its winter aspect.
Use the sloping surface, not a single horizontal planting plane.
"""
from math import cos, sin, atan2, hypot, pi, tau, sqrt
from random import Random

from mathutils import Matrix, Vector

from kit import scene, Shape
from survey_parts import grain, require, tree
from gallery_fittings import TAG, finish
from gallery_meadow import GRASS, LAMP_SITES, PAVING
from gallery_sprays import Stock, direction, unit

GROUP = '草坪口冬树和修剪绿篱'
LEAVES = '草坪口叶片·'
NOTE = ('V11 两次草坪回望和 V07 木廊内望。以白干、分杈、矮灯和石脚凳定位。'
        '枝向、树种、墙脚阴影与部分被遮挡的根位是估计，保留冬季疏枝。')
Z = Vector((0.,0.,1.))
# Feet, trunk radius, bend at the first crotch, height up to the paint line,
# and crown radius. Several orchard stems are winter bare even in front of
# the taller evergreens. Nearest stem in 149, 151, 157, 162 is number 1.
WINTER = (
    (-82.764,79.364,.079,-.055,.104,.784,1.809),
    (-80.239,80.164,.083,-.110,.037,.816,1.718),
    (-79.512,78.486,.064,-.058,-.065,.878,1.676),
    (-77.711,77.619,.068,.076,-.061,.802,1.52),
    (-77.774,75.839,.049,-.083,-.124,.691,1.312),
    (-88.824,75.416,.085,-.258,.226,.813,2.17),
    (-86.473,73.101,.058,-.087,-.087,.764,1.364),
    (-85.168,71.083,.056,-.015,.028,.735,1.405),
    (-89.052,71.305,.063,-.025,.019,.739,1.632),
    (-92.064,70.095,.066,-.056,-.047,.784,1.776),
    (-94.166,69.527,.071,.022,-.058,.803,1.77),
    (-96.927,69.371,.088,-.251,-.068,.718,2.156),
    (-100.382,69.466,.057,.025,.031,.799,1.672),
    (-102.994,70.637,.061,.061,-.046,.721,1.36),
    (-99.734,78.330,.055,-.074,.031,.773,1.331),
    (-69.915,81.294,.064,.044,-.130,.813,1.477),
    (-72.761,84.517,.058,.137,.071,.737,1.54),
    (-87.487,83.842,.177,.017,.086,.92,3.756),
    (-76.785,87.517,.192,.088,.034,.986,3.737),
)


def paint():
    items = (('树根浅苔',(.051,.04,.016)),('紫褐冬枝',(.085,.048,.039)),
             ('暖灰斑皮',(.145,.108,.087)),('粉白涂干',(.664,.687,.659)),
             ('晴侧树皮',(.239,.185,.157)),('灰鳞疤',(.338,.267,.217)),
             ('灰干茶褐',(.129,.088,.041)),('小芽',(.138,.043,.019)))
    p = [finish('草坪'+name,c,.838) for name,c in items]
    for i in (1,2,3,4,6):
        grain(p[i],41.5 if i!=3 else 90.,.0024,.591,(.492,.803,1.8))
    return p


def tube(g,path,radii,mat,rng,n=7):
    """Shared rings perpendicular to a bending branch, with a fluted section."""
    vs,fs = [],[]
    span = len(path)
    a = (path[1]-path[0]).orthogonal().normalized()
    ribs = [rng.uniform(.876,1.131) for _ in range(n)]
    for j,(p,r) in enumerate(zip(path,radii)):
        z = (path[min(j+1,span-1)]-path[max(0,j-1)]).normalized()
        b = z.cross(a).normalized()
        a = b.cross(z)
        for i in range(n):
            t = tau*i/n
            v = p+r*ribs[i]*(cos(t)*a+sin(t)*b)
            vs.append(tuple(v))
            if j:
                k = (j-1)*n+i
                l = (j-1)*n+(i+1)%n
                fs.append((k,l,l+n,k+n))
    fs.append(tuple(reversed(range(n))))
    fs.append(tuple(range((span-1)*n,span*n)))
    g.solid(vs,fs,mat,range(len(fs)-2))


def collar(g,ink,rng,r,dx,dy,h):
    lean = Vector((dx,dy,0.))
    def at(u):
        return lean*(u*(.466+.27*u))+Z*h*u
    for i in range(6):
        t = tau*i/6+rng.uniform(-.25,.25)
        reach = direction(t)*r*rng.uniform(2.13,3.36)
        tube(g,[Z*.108,reach*.46-Z*.033,reach-Z*.201],
             [r*.42,r*.311,.007],ink[0],rng)
    tube(g,[at(u) for u in (-.202,.025,.189,.596,.879,1.)],
         [r*f for f in (1.52,1.175,1.049,1.,.984,1.014)],ink[3],rng,14)
    tube(g,[at(.969),at(1.087),at(1.233),at(1.408)],
         [r*f for f in (.940,1.038,1.108,1.013)],ink[1],rng,12)
    # Thin irregular horizontal lenticels break up the lime paint.
    for i in range(94):
        u = rng.uniform(.062,1.19)
        t = rng.uniform(0.,tau)
        size = r*(1.+max(.0,.19-u))
        p = at(u)+direction(t)*size
        span = direction(t+pi*.5)*r*rng.uniform(.05,.37)
        g.rod(p-span,p+span, .0036,ink[3 if u<1. else 2],4,.0019)
    return at(1.285)


def split(g,p,v,r,count,ink,rng,slot,twig):
    """A leader, a lateral fork and sparse opposing buds."""
    u = rng.uniform
    upward = Z*v.length
    normal = Vector((-v.y,v.x,.0)).normalized()
    elbow = p+v*u(.326,.543)+normal*(v.length*u(-.093,.095))
    q = p+v+upward*u(.009,.106)
    r1 = r*(.607 if count else .26)
    tube(g,[p,elbow,q],[r,r*.811,r1],ink[slot],rng,7 if count>=2 else 4)
    if not count:
        if rng.random()<.374:
            az = atan2(v.y,v.x)+u(-1.54,1.54)
            g.rod(q-v*.094,q+direction(az,.95)*.015,.0034,ink[7],4,.0012)
        return
    angle = atan2(v.y,v.x)
    side = rng.choice((-1,1))
    def fork(pt,t,a,b):
        w = direction(angle+t,u(.193,1.221))
        return (v*(1.-a)+unit(w)*v.length*a+upward*b)*u(.527,.837)
    w = fork(q,u(-.436,.436),.48,.086)
    split(g,q,w,r1,count-1,ink,rng,twig,twig)
    if count>1 or rng.random()<.767:
        w = fork(q,side*u(.55,1.61),.749,.014)
        split(g,q-v*.091,w,r*.536,count-1,ink,rng,twig,twig)
    if count>1 or rng.random()<.51:
        w = fork(elbow,-side*u(.803,1.756),.903,.026)
        split(g,elbow,w*.899,r*.484,max(0,count-2),ink,rng,twig,twig)


def winter(st,ground,ink):
    for j,(x,y,r,dx,dy,h,s) in enumerate(WINTER):
        rng = Random(14311+j)
        u = rng.uniform
        g = Shape()
        p = collar(g,ink,rng,r,dx,dy,h)
        tall = r>.12
        heading = u(0.,tau)
        if tall:
            q = p+Vector((dx,dy,1.842))
            tube(g,[p-Z*.213,p+Z*.688,q],[r,r*.895,r*.762],ink[4],rng,15)
            p = q
        else:
            # Healed pruning stub directly above the white paint.
            g.rod(p-Z*.14,p+direction(heading,.497)*r*1.96,r*.443,ink[1],9,r*.288)
        count = 5 if j==0 else 4+(j%3)
        for i in range(count):
            t = heading+i*tau/count+u(-.33,.33)
            v = direction(t,u(.538,1.67))
            v *= u(.513,.786)*s/v.length
            if j==0:
                # V11 over the grass at 19.6 and 31.8 seconds. The two long
                # leaders are separated at the scar above the painted stem.
                v = Vector(((.211,.081,.716),(-.439,-.26,.974),
                            (-.993,.176,.519),(-.24,.641,.496),(.31,-.715,.675))[i])
                t = atan2(v.y,v.x)
            root = p-Z*u(.0,.126)
            base = root+v*.436-Z*min(.13*s,.133)
            base += direction(t+pi*.5)*u(-.094,.151)
            if j==0 and i==0:
                base = root+Vector((.178,.013,.084))
            end = root+v
            rad = r*u(.432,.719)
            colour = 4 if tall else rng.choice((1,2))
            tube(g,[root,base,end],[rad,rad*.825,rad*.759],ink[colour],rng,9)
            split(g,end,v*.821,.66*rad,5 if j<8 else 4,ink,rng,colour,rng.choice((1,2,4)))
            split(g,base,direction(t+u(-1.71,1.71),1.)*(s*.323),
                  .553*rad,3,ink,rng,colour,2)
        ob = st.add(GROUP,'草坪冬枝%02d'%(j+1),g,(0.,0.,0.),note=NOTE)
        ob.matrix_world = Matrix.Translation(ground(x,y))
        ob['首杈'] = tuple(p)
        ob['涂干'] = h


# The first three broadleaf trees fill the reverse view below the old red wall;
# the next ones lie beyond the Y. The last row shades the lower window line.
# Each tuple ends with lateral spread and height.
EVERGREEN = (
    (-96.46,79.926,1.83,5.046),(-96.27,84.42,2.72,6.466),
    (-94.77,86.26,2.93,7.012),(-92.85,85.94,2.39,6.345),
    (-83.084,77.178,1.986,4.911),(-82.635,74.306,1.64,4.543),
    (-86.655,69.088,1.74,4.967),(-79.194,69.585,2.629,7.11),
    (-74.78,82.595,2.23,5.209),(-71.901,85.479,1.96,5.614),
    (-70.935,81.476,1.843,4.669),(-69.052,79.29,1.593,4.734),
    (-67.481,82.18,1.776,4.456),(-73.664,77.216,1.87,5.364),
    (-75.248,85.783,1.79,5.712),(-82.741,85.932,2.141,5.375),
    (-90.648,64.545,2.868,7.135),(-94.535,64.303,2.36,6.72),
    (-98.29,64.498,2.09,5.125),(-86.226,64.074,2.806,6.515),
    (-81.341,64.581,2.45,5.45),(-77.63,64.830,2.88,6.315),
)


def green(st,ground,pool,ink):
    g = Shape()
    for i,(x,y,spread,h) in enumerate(EVERGREEN):
        root = ground(x,y)
        r = Random(1711+i)
        u = r.uniform
        many = i in (5,13)
        heads = []
        # One stool of several white stems immediately left of the high lamp.
        for j in range(6 if many else 1):
            a = 2.39996*j+u(-.19,.19)
            gap = direction(a)*u(.061,.142) if many else Vector()
            t = root+gap
            radius = u(.046,.063) if many else h*u(.019,.028)
            dx,dy = (gap*u(1.52,2.46))[:2] if many else (u(-.11,.11),u(-.111,.11))
            a0 = u(.612,.883) if h<6. else u(.923,1.11)
            lean = Vector((dx,dy,0.))
            knee = t+Z*a0*.424+lean*.304
            bend = t+Z*a0+lean*.621
            start = t+Z*(a0+.288)+lean
            if many:
                start += gap*.532
            tube(g,[t-Z*.178,t+Z*.03,knee,bend,start],
                 [radius*a for a in (1.473,1.182,.951,.928,.846)],ink[3],r,11)
            end = start+Z*(h*u(.103,.241))+direction(a)*u(.062,.45)
            tube(g,[start-.024*Z,start.lerp(end,.588)+direction(a+.62)*.077,end],
                 [.816*radius,.685*radius,.5*radius],ink[6],r,8)
            heads.append((start,end,radius))
        count = 27 if h<6. else 35
        phase = u(0.,tau)
        for j in range(count):
            t = j*2.39996+phase
            foot,end,rad = heads[j%len(heads)]
            z = (j+.477)/count
            a = direction(t)
            width = (.39+.56*(4.*z*(1.-z))**.61)*u(.636,.92)
            q = root+a*(width*spread)+Z*(h*(.438+.471*z)+u(-.295,.241))
            # Trim the low south-facing leader above the outer fork.
            if i==8 and q.y<82.23:
                q.z = max(q.z,root.z+3.31)
            base = foot.lerp(end,u(.0,.981))
            elbow = base.lerp(q,u(.348,.64))+Z*u(.012,.295)+direction(t+pi*.5)*u(-.21,.21)
            if i==8 and elbow.y<82.27:
                elbow.z = max(elbow.z,root.z+2.824)
            thick = min(.05,rad*u(.257,.621))
            tube(g,[base,elbow,q],[thick,thick*.676,.009],ink[6 if j%3 else 1],r,6)
            # Veined, folded leaf meshes shared between crown positions.
            pool.sprays(q,a+Z*(z*1.411-.116),u(.877,1.341)*spread*.497)
            if j%7==2:
                pool.sprays(q.lerp(elbow,.217)-Z*u(.281,.581),a-Z*.472,
                            spread*u(.285,.483),True)
            if j%2==0:
                pool.sprays(elbow,q-elbow+Z*.475,spread*u(.314,.439))
    st.add(GROUP,'草坪白干常绿树骨架',g,(0.,0.,0.),note=NOTE)


def thickets(ground,pool):
    r = Random(85371)
    u = r.uniform
    def shrub(x,y,a,b,h,t=None,narrow=False):
        pos = ground(x,y)
        ob = pool.shrub(pos,a,b,h,u(.0,tau) if t is None else t,narrow)
        ob['HZ2_依据'] = NOTE
        return ob

    # Winter hedge. Keep the leaf patches at a common trimming height.
    for i in range(39):
        x = -111.08+.758*i
        y = 66.573+1.193*cos((x+100.)*.176)+u(-.156,.145)
        p = ground(x,y)
        z = 1.864+.146*cos((x+98.)*.22)
        ob = shrub(x,y,u(.671,.934),u(.617,.813),z-p.z+u(-.053,.097),u(-.09,.113))
        if i%3!=2:
            shrub(x+.173,y+.461,.57,.458,z-p.z-.095,u(-.137,.117),True)
    for i in range(59):
        x = -111.01+.483*i
        y = 67.076+1.193*cos((x+100.)*.176)+u(-.201,.169)
        shrub(x,y,u(.397,.632),u(.318,.619),u(.408,.684),u(-.172,.231),i%3!=2)
    # Larger hedge behind the first seat. A pair of round clipped shrubs
    # flank the opening in the timber walk and two more mark the outer turn.
    for i in range(18):
        x = -99.01+.798*i
        # The painted root and the angled stone tablet are visible from
        # both sides of the meadow entrance. Trim the hedge behind them.
        y = 78.33+.469*(x+99.01)
        y += 1.013*max(0.,min(1.,(x+98.88)/2.,(-89.41-x)/2.1))
        z = 1.262+.072*sin(i*.546)
        for row in range(3):
            px = x-row*.327+u(-.073,.073)
            py = y+row*.772+u(-.123,.123)
            h = max(.599,z-ground(px,py).z+u(-.063,.061))
            shrub(px,py,.853,.838,h,.461,i<6)
    for x,y,k in ((-99.36,76.848,.882),(-99.025,77.941,.904),
                  (-86.126,82.452,.899),(-84.769,83.471,1.002),
                  (-83.149,86.074,.998),(-85.442,86.433,1.235),
                  (-94.33,84.32,.896),(-92.48,85.285,1.12),
                  (-74.45,68.12,1.003)):
        shrub(x,y,k,k,k*1.044)
    for x,y,k in ((-85.871,82.201,.911),(-84.482,83.129,.84),
                  (-83.544,84.186,.884),(-97.3,77.945,.757),(-98.117,77.53,.793)):
        shrub(x,y,k,k,k*1.116)
    # Low island across the branch of the path. Leave daylight beneath
    # trees nearest the curved stairs, just as in the turn at 50 seconds.
    for i in range(10):
        for j in range(5):
            if ((i-4.5)/5.3)**2+((j-2.)/2.93)**2>1. or (i>5 and j==4):
                continue
            x = -77.517+i*.694+u(-.098,.098)
            y = 83.974+j*.724-(i*.215)+u(-.088,.147)
            shrub(x,y,u(.546,.699),u(.554,.782),u(.319,.511),narrow=True)
            if j>1 and i<7 and r.random()<.54:
                shrub(x+.229,y+.047,u(.727,.984),u(.606,.889),u(.672,.945))
    # Liriope under the second seat and within the white stems.
    for i in range(236):
        x = -76.764+u(-.681,3.64)
        y = 79.524-(x+76.764)*.753+u(-.973,.382)
        if x> -74.1 and y<76.88:
            continue
        p = ground(x,y)
        size = u(.905,1.35)
        pool.instance('sedge',Matrix.Translation(p)@Matrix.Rotation(u(.0,tau),4,'Z')
                      @Matrix.Scale(size,4))
    for i in range(24):
        x = -74.4+u(-.387,1.072)
        y = 73.812+u(-.394,.446)
        shrub(x,y,u(.318,.605),u(.26,.442),u(.362,.466),narrow=True)
    for x,y,z,s in ((-67.26,77.711,.807,.51),(-67.527,77.511,.529,.37),
                    (-67.309,77.23,.479,.34),(-76.781,79.407,.612,.405)):
        shrub(x,y,s,s*.873,z,narrow=False)
    for i in range(47):
        x = -67.295+u(-.573,.428)
        y = 77.799+u(-.752,.624)
        p = ground(x,y)
        if p.z>.036:
            pool.instance('sedge',Matrix.Translation(p)@Matrix.Rotation(u(.0,tau),4,'Z')
                          @Matrix.Scale(u(.916,1.22),4))
    for x,y in ((-77.77,75.84),(-77.53,76.06),(-76.816,75.24),(-75.88,75.04),(-74.778,74.711),
                (-81.639,72.432),(-83.357,72.119),(-80.918,71.507),(-79.66,71.617)):
        shrub(x,y,u(.594,.834),u(.469,.89),u(.317,.573),narrow=True)
def install(st):
    floor = tree([scene('31').objects[TAG+GRASS]],Matrix.Identity(4))
    def ground(x,y):
        hit = floor.ray_cast((x,y,3.),(0.,0.,-1.),3.12)[0]
        require(hit is not None,'Outside meadow')
        return hit
    p = paint()
    winter(st,ground,p)
    pool = Stock(st,Matrix.Identity(4),GROUP,stem=LEAVES)
    green(st,ground,pool,p)
    thickets(ground,pool)
    for ob in pool.objects:
        ob['HZ2_依据'] = NOTE
    # Change each shared hedge prototype just once. Stock uses independent
    # shape objects per planting group; evergreen crown colours are retained.
    import numpy as np
    from gallery_sprays import LEAF
    for (kind,k),ob in pool.specimens.items():
        if kind not in ('reed','bush','sedge'):
            continue
        attr = ob.data.color_attributes[LEAF]
        c = np.empty(len(attr.data)*4,'f')
        attr.data.foreach_get('color',c)
        v = c.reshape(-1,4)
        sel = v[:,1]>.052
        v[sel,:3] *= {'reed':(2.46,1.49,.874),'bush':(1.94,1.268,.845),
                      'sedge':(3.211,1.937,.361)}[kind]
        np.clip(v,.0,1.,out=v)
        attr.data.foreach_set('color',c)
        ob.data.update()


def verify():
    sc = scene('31')
    for i,p in enumerate(WINTER):
        ob = sc.objects[TAG+'草坪冬枝%02d'%(i+1)]
        require(list(ob.users_scene)==[sc],'Orchard scope')
        require(abs(ob.matrix_world.translation.x-p[0])<.001,'Tree foot X')
        require(abs(ob.matrix_world.translation.y-p[1])<.001,'Tree foot Y')
    return dict(winter=len(WINTER))
