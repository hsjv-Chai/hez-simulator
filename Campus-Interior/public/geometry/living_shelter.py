"""Food court, looking north across the timber tables at the larger metal canopy."""
from math import cos, sin, pi
from random import Random

from kit import Shape
from survey_parts import beam, cuboid, ball, place, transform
from living_parts import front, drain, well, lamp, LANE_Z

# Model one sample run, not a surveyed total. Pitch and bay count are editable.
ORIGIN = (-77.027,233.,0.)
TABLE_PITCH = 1.953
BAYS = 3
PITCH = TABLE_PITCH*3
EDGE = PITCH*BAYS/2
DECK = LANE_Z+.159
BACK = 2.292
NORTH = 12.58
SPAN = 6.62
METAL_BAYS = 10
CENTRES = 3.461
SIDE = CENTRES*METAL_BAYS/2


def yard(m):
    g = Shape()
    cuboid(g,-23.3,-6.26,-.194,21.73,12.83,LANE_Z-.003,m.paving)
    for i in range(10):
        for j in range(4):
            g.box(-23.3+(i+.5)*4.503,-6.26+(j+.5)*4.7725,LANE_Z-.013,
                  4.494,4.764,.026,m.slabs[(i*3+2*j)%len(m.slabs)] if j else m.paving)
    for x,y in ((-2.41,-.332),(7.156,-.333),(-16.416,3.792),(-20.051,8.993)):
        drain(g,m,x,y,LANE_Z)
    for x,y in ((1.176,-3.812),(3.525,-4.873),(-9.82,4.126),(-14.276,2.938),(-18.969,1.24)):
        well(g,m,x,y,LANE_Z)
    return g


def platform(m):
    g = Shape()
    rng = Random(103)
    # Board ends and fixings visible from the street.
    g.box(0,BACK/2,LANE_Z+.049,2*EDGE+.195,BACK-.051,.106,m.granite)
    for y in (.144,1.211,2.169):
        g.box(0,y,DECK-.059,2*EDGE+.194,.108,.042,m.slat)
    count = 180
    dx = (2*EDGE+.264)/count
    for i in range(count):
        x = (i-(count-1)*.5)*dx
        g.box(x,BACK/2,DECK-.022,dx-.004,BACK,.044,
              rng.choice(m.weathered))
        for y in (.094,2.164):
            g.rod((x,y,DECK-.003),(x,y,DECK+.0015),.007,m.zinc,7)
    for z in (.342,.794):
        g.box(0,BACK-.039,z,2*EDGE,.065,.081,m.slat)
    n = 163
    w = (2*EDGE-.028)/n
    for i in range(n):
        x = (i-(n-1)*.5)*w
        h = .93+rng.uniform(-.006,.006)
        front(g,[(x-w*.476,DECK),(x+w*.476,DECK),(x+w*.476,h),
                 (x,h+.064),(x-w*.476,h)],BACK-.099,.033,
              m.post if i%4 else m.slat)
    return g


def furniture(m):
    """Table and seats have separate legs and small diagonal side braces."""
    g = Shape()
    for s in (0,-1,1):
        x = .683*s
        h = DECK+(.764 if not s else .436)
        n = 7 if not s else 3
        width = n*.092
        for i in range(n):
            u=x+(i-(n-1)*.5)*.092
            g.box(u,1.124,h-.023,.088,1.456,.046,m.weathered[(i+s)%5])
        for side in (-1,1):
            y = 1.124+.549*side
            for sign in (-1,1):
                u = x+sign*(width-.112)*.5
                g.box(u,y,(h+DECK-.048)/2,.081,.084,h-DECK-.046,m.post)
            g.box(x,y,h-.077,width-.024,.077,.065,m.beam)
            if not s:
                g.box(x,y,DECK+.153,width-.128,.07,.079,m.beam)
                beam(g,(x,y,DECK+.167),(x,y-side*.275,h-.068),.071,.072,m.slat)
            else:
                beam(g,(x,y,DECK+.075),(x,y-side*.222,h-.063),.056,.061,m.slat)
        g.box(x,1.124,h-.077,.067,1.312,.066,m.post)
    return g


def arbour(m):
    g = Shape()
    def top(y):
        return 2.91-.085*y
    for i in range(BAYS+1):
        x = -EDGE+i*PITCH
        for y in (.132,BACK-.145):
            g.box(x,y,(top(y)+DECK)/2,.136,.136,top(y)-DECK,m.post)
            g.box(x,y,DECK+.048,.141,.141,.094,m.slat)
            for z in (DECK+.072,top(y)-.216):
                g.rod((x,y-.079,z),(x,y+.079,z),.012,m.iron,8)
        beam(g,(x,-.157,top(-.157)-.062),(x,BACK+.19,top(BACK+.19)-.062),.131,.143,m.plank)
    for y in (.132,BACK-.145):
        g.box(0,y,top(y)-.081,2*EDGE+.554,.124,.159,m.beam)
    for i in range(12*BAYS+1):
        x = -EDGE+i*PITCH/12
        beam(g,(x,-.381,top(-.381)+.071),(x,BACK+.285,top(BACK+.285)+.071),.069,.132,m.plank)
        if i%3==0:
            beam(g,(x,-.327,top(-.327)+.149),(x,BACK+.251,top(BACK+.251)+.149),.021,.023,m.zinc)
    beam(g,(0,-.33,top(-.33)+.153),(0,BACK+.241,top(BACK+.241)+.153),
         2*EDGE+.392,.021,m.roof,(1,0,0))
    return g


def canopy(m):
    # Higher than the arbour and supported only on the north. Segment both
    # flanges on the same stations as the rib web so the lip stays smooth.
    def rail(t):
        return NORTH-SPAN*t, 3.967+.571*4*t*(1-t)-.027*t
    g, roof = Shape(),Shape()
    stations = 24
    for i in range(stations):
        a,b = i/stations,(i+1)/stations
        y,h = rail(a)
        Y,H = rail(b)
        beam(roof,(0,y,h+.023),(0,Y,H+.023),2*SIDE+.388,.052,m.zinc,(1,0,0))
    for j in range(9):
        y,z = rail(j/8)
        g.box(0,y,z-.052,2*SIDE+.34,.064,.106,m.zinc)
    g.box(0,NORTH-SPAN,3.934,2*SIDE+.405,.096,.165,m.granite)
    for j in range(METAL_BAYS+1):
        x=-SIDE+j*CENTRES
        g.box(x,NORTH-.142,1.996,.178,.181,3.903,m.zinc)
        g.box(x,NORTH-.142,.14,.304,.31,.177,m.granite)
        g.box(x,NORTH-.142,2.452,.216,.214,.068,m.zinc)
        for i in range(stations):
            a,b=i/stations,(i+1)/stations
            y,z = rail(a)
            Y,Z = rail(b)
            def depth(t):
                return .185+.427*(1-t)**5
            for w,h,offset,mat in ((.154,.027,.119,m.zinc),(.029,.171,.197,m.granite)):
                beam(g,(x,y,z-offset),(x,Y,Z-offset),w,h,mat,(1,0,0))
            beam(g,(x,y,z-.104-depth(a)),(x,Y,Z-.104-depth(b)),.161,.031,m.zinc,(1,0,0))
            if i<14:
                beam(g,(x,y,z-.235),(x,y,z-.102-depth(a)),.029,.068,m.zinc,(1,0,0))
            beam(roof,(x,y,z+.06),(x,Y,Z+.06),.036,.055,m.granite,(1,0,0))
        # Inclined tie back to the top of the column and rounded triangular knee.
        g.rod((x,NORTH-.167,2.501),(x,NORTH-1.91,4.018),.025,m.iron)
        for i in range(10):
            a = pi*i/20
            b = pi*(i+1)/20
            beam(g,(x,NORTH-1.261+1.047*cos(a),2.682+1.38*sin(a)),
                 (x,NORTH-1.261+1.047*cos(b),2.682+1.38*sin(b)),.143,.104,m.zinc,(1,0,0))
        if j<METAL_BAYS:
            u=x+CENTRES/2
            g.rod((u,NORTH-3.02,4.155),(u,NORTH-3.02,4.466),.012,m.iron,8)
            g.rod((u,NORTH-3.02,4.095),(u,NORTH-3.02,4.165),.126,m.ivory,18,.058)
            g.rod((u,NORTH-3.02,4.089),(u,NORTH-3.02,4.096),.107,m.opal,18)
    return g,roof


def boundary(m):
    g = Shape()
    g.box(0,NORTH+.097,1.054,43.398,.184,2.046,m.chalk)
    g.box(0,NORTH+.068,2.094,43.434,.238,.104,m.stone)
    g.box(0,NORTH-.019,.194,43.408,.063,.318,m.granite)
    for i in range(21):
        x = -SIDE+CENTRES*i*.5
        g.box(x,NORTH-.031,1.098,.057,.059,1.904,m.edge)
        g.box(x,NORTH+.091,2.601,.045,.045,1.014,m.iron)
    for z in (2.175,2.621,3.109):
        g.box(0,NORTH+.091,z,2*SIDE+.041,.03,.03,m.iron)
    for j in range(3):
        for i in range(17):
            x=-SIDE+.968+1.977*i
            g.box(x,NORTH-.063,.593+.572*j,1.959,.041,.549,
                  m.ivory if (i+j)%3 else m.lightblock)
    return g


def install(st, m):
    st.add('院面','铺地与排水',yard(m))
    st.add('木廊','木平台与尖头栅',platform(m))
    st.add('木廊','木柱和单坡顶',arbour(m))
    for i in range(BAYS*3):
        x = (i-(BAYS*3-1)*.5)*TABLE_PITCH
        st.add('桌椅','桌凳'+str(i+1),transform(furniture(m),place(x,0,0)))
    ribs,sheets = canopy(m)
    st.add('钢棚','单边柱和弧肋',ribs)
    st.add('钢棚','压条与弧顶',sheets)
    st.add('院面','北侧短墙',boundary(m))
    st.add('院面','路口灯箱',transform(lamp(m),place(-5.452,-5.427,LANE_Z,.61)))
