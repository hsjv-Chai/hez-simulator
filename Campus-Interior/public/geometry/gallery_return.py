# SPDX-License-Identifier: GPL-3.0-or-later
"""Return below the high window, local to the scene 31 stair copy."""
from math import sqrt
from kit import Shape, scene
from survey_parts import cut_components, require, section
from gallery_fittings import TAG
from gallery_surface import PREFIX

FAN = TAG+'浅石扇形拼花平台'
WEST = '门廊西阶 · 弧形踏步与草间铺石'
LABEL = '窗下侧阶与斜压顶'
R = sqrt(.5)
START, RUN, WIDTH = 1.515, .36, 1.095
STEPS = 8


def world(s,t,z):
    # s runs uphill alongside the window. t runs out towards the lawn.
    return (-45.4-R*(s+t),85.33+R*(t-s),z)


def local(p):
    x,y,z = p
    return -R*(x+45.4+y-85.33),R*(y-85.33-x-45.4),z


def key(ob,i):
    return local(ob.matrix_world@ob.data.vertices[i].co)


def joins(ob):
    # Measure both contacts on the retained meshes, not the photograph.
    (a,u,z0),(b,v,zb) = [key(ob,i) for i in (53,54)]
    west = scene('31').objects[WEST]
    (end,left,z1),(other,right,zt) = [key(west,i) for i in (6834,6835)]
    require(abs(z0-.3758)<.001 and abs(z0-zb)<.0001 and b-a>5.,'Fan return')
    require(abs(z1-1.7328)<.001 and abs(z1-zt)<.0001 and
            abs(other-end)<.0001 and abs(end-5.029)<.001 and
            min(left,right)<0 and max(left,right)>1.50,'West landing')
    return z0,z1,end,lambda s:u+(v-u)*(s-a)/(b-a)


def install(st,ob):
    require(ob==scene('31').objects[FAN] and ob.data.users==1 and
            len(ob.users_scene)==1 and ob.data!=scene('01').objects[ob['HZ2_基准']].data,
            'Return needs a private bent fan')
    z0,z1,end,edge = joins(ob)
    require(len(ob.data.vertices)==4416 and abs(key(ob,4352)[2]-1.1212)<.001,
            'Old four-step insert')
    cut_components(ob,range(4352,4416),4416)
    tread,trim = [ob.material_slots[i].material for i in (0,1)]
    g = Shape()

    def profile(pts,t0,t1,mat):
        g.shell([world(s,t0,z) for s,z in pts],[world(s,t1,z) for s,z in pts],mat)

    grade = .06589
    # Project each of the retained fan faces and its narrow raised nosing
    # into the two cheek profiles. These bevels rise 6 mm above the tread.
    def intersection(t,i,j):
        a,u,z = key(ob,i)
        b,v,_ = key(ob,j)
        return a+(b-a)*(t-u)/(v-u),z
    def rim(s,i=220,j=275):
        a,u,_ = key(ob,i)
        b,v,_ = key(ob,j)
        return u+(v-u)*(s-a)/(b-a)

    # A short transition to the existing lower paving. Stop at its actual
    # diagonal edge instead of covering the old fan with a second floor.
    section(g,[world(s,t,0)[:2] for s,t in
               ((.60,edge(.60)),(.945,edge(.945)),(.945,1.213),(.60,1.213))],
            grade,(grade+z0)*.5,tread)
    def pad(s,width):
        low = key(ob,331)[2]
        return [world(s,t,z) for t,z in ((edge(s),grade),(edge(s),low),
                (rim(s),low),(rim(s),z0),(width,z0),(width,grade))]
    # Flare the bottom landing to clear the diagonal lip. Return to
    # flight width at the cheek, without burying a corner in the wall.
    pts = pad(.945,1.213)+pad(1.355,WIDTH)+pad(START,WIDTH)
    faces = [tuple(range(5,-1,-1)),tuple(range(12,18))]
    for i in (0,6):
        for j in range(6):
            k = i+(j+1)%6
            faces.append((i+j,k,k+6,i+j+6))
    g.solid(pts,faces,tread)

    # Single closed sawtooth profile. The last tread is also the landing.
    rise = (z1-z0)/STEPS
    seat = key(ob,220)[2]
    rear = START+.036
    flight = [(START,seat),(rear,seat),(end,1.147),(end,z1)]
    for i in reversed(range(STEPS)):
        s,z = START+i*RUN,z0+(i+1)*rise
        flight.extend(((s-.009,z),(s-.015,z-.006),(s-.015,z-.035),(s,z-.035)))
        if i:
            flight.append((s,z-rise))
    # Sill projects by 46 mm where it meets the top step.
    first = len(g.faces)
    profile(flight,.04632,WIDTH,tread)
    profile([(s,min(z,1.7104)) for s,z in flight],.00082,.04632,tread)

    # Split the foot at the mitre where the old raised lip crosses it.
    def under(s):
        return rim(s,278,279)
    for low,high in ((lambda s:.00082,under),(rim,lambda s:WIDTH)):
        section(g,[world(s,f(s),0)[:2] for s,f in
                   ((START,low),(rear,low),(rear,high),(START,high))],z0,seat,trim)

    # Flat head, sloping coping and short level return. A shadow line under
    # the cap separates the pale stone edge from the darker cheek.
    coping = [(1.355,1.13),(1.735,1.13),(3.80,1.95),(end,1.95)]
    seam = [(s,z-.117) for s,z in coping]
    def flank(t):
        bottom = [(1.355,grade)]
        z = grade
        for i,j,k in ((54,220,278),(750,1123,1138),(1870,2243,2258)):
            p,top = intersection(t,i,0 if i==54 else i+1)
            lip,h = intersection(t,j,j+1)
            back,_ = intersection(t,k,k-1)
            underside = key(ob,j+111 if i==54 else j+187)[2]
            require(lip<p<back and z<underside<top<h,'Fan coping fit')
            bottom.extend(((p,z),(p,underside),(lip,underside),
                           (lip,h),(back,h),(back,top)))
            z = top
        return [world(s,t,h) for s,h in bottom+[(end,z)]+seam[::-1]]
    g.shell(flank(WIDTH),flank(1.493),trim)
    profile(seam+coping[::-1],WIDTH-.014,1.507,tread)
    for i in range(STEPS):
        g.indices[first+7+5*i] = g.mats.index(trim)
    return st.add('廊道',LABEL,g,note='窗下侧阶按弧廊两处反向实拍估算。'
                  '上接原西阶，落地过渡、踏步总数和压顶厚度待实测。')


def verify():
    sc = scene('31')
    ob = sc.objects[FAN]
    base = scene('01').objects[ob['HZ2_基准']]
    require(ob.data!=base.data and len(ob.data.vertices)==4352 and
            len(base.data.vertices)==4416,'Return source isolation')
    z0,z1,end,edge = joins(ob)
    stairs = sc.objects[PREFIX+LABEL]
    require(len(stairs.users_scene)==1 and len(stairs.data.materials)==2 and
            edge(.60)<WIDTH and .15<(z1-z0)/STEPS<.18,'Return geometry')
    # The two independent extrusions first occupy 26 vertices.
    for i in range(STEPS):
        s,t,z = key(stairs,26+4+i*5)
        require(abs(s-(START+(STEPS-i-1)*RUN-.009))<.0001 and
                abs(z-(z1-i*(z1-z0)/STEPS))<.0001 and abs(t-.04632)<.0001,'Return step')
    s,t,z = key(stairs,29)
    require(abs(s-end)+abs(z-z1)<.0001,'Return landing')
