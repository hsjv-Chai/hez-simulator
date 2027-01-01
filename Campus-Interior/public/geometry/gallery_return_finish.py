# SPDX-License-Identifier: GPL-3.0-or-later
"""Cut stone, duct returns and planting at the window flight, scene 31."""
from math import pi, sin, cos
from kit import Shape, material
from gallery_surface import PREFIX
from survey_parts import ball
from gallery_return import world, profile, WIDTH, CAP, START, RUN, RISE


def cheek(g,end,foot,tread,trim,joint,stones):
    # Level block, five raked stones, short horizontal head. Give each
    # block its own dressed cap and a narrow recessed bedding joint.
    flat,head = START-.321,end-.445
    low,top = foot+.760,foot+1.815
    lines = [(START-.759,low),(flat,low)]
    lines.extend((flat+(head-flat)*i/5,low+(top-low)*i/5) for i in range(1,6))
    lines.append((end,top))
    for i,((a,h),(b,k)) in enumerate(zip(lines,lines[1:])):
        start,end_h = .015+.163*max(0.,a-1.785),.015+.163*max(0.,b-1.785)
        profile(g,[(a,start),(b,end_h),(b,k-.004),(a,h-.004)],
                WIDTH+.006,WIDTH+CAP-.006,joint)
        d=.003
        v=d*(k-h)/(b-a)
        h+=v
        k-=v
        a+=d
        b-=d
        def slab(z0,z1,t0,t1,mat):
            profile(g,[(a,h-z1),(b,k-z1),(b,k-z0),(a,h-z0)],t0,t1,mat)
        slab(0,.044,WIDTH-.014,WIDTH+CAP+.014,tread)
        slab(.048,.213,WIDTH,WIDTH+CAP,stones[i%3])
        slab(.224,.587,WIDTH+.001,WIDTH+CAP-.001,trim)
        slab(.593,.921,WIDTH+.001,WIDTH+CAP-.001,stones[(i+1)%3])
        if i==0:
            # Stone returns on the nose, including the bottom panel.
            profile(g,[(a-.008,.037),(a+.024,.037),(a+.024,h-.224),(a-.008,h-.224)],
                    WIDTH+.002,WIDTH+CAP-.002,trim)


def wing(g,end,foot,trim,joint,tiles):
    """The transverse wall conceals the butt ends of the old arc behind it."""
    def block(q,back,front,m):
        if sum(x*Y-y*X for (x,y),(X,Y) in zip(q,q[1:]+q[:1]))<0:
            q = q[::-1]
        g.shell([world(back,t,z) for t,z in q],[world(front,t,z) for t,z in q],m)
    top = foot+1.815
    head,base = end-.142,WIDTH+CAP
    t0 = base+2.862
    limits = [base+(t0-base)*i/4 for i in range(5)]+[t0+.78*j for j in range(1,5)]
    def height(t):
        return top-.369*max(0,t-t0)
    for j,(left,right) in enumerate(zip(limits,limits[1:])):
        h,k = height(left),height(right)
        block([(left,.046),(right,.046),(right,k-.006),(left,h-.006)],
              end-.001,head+.022,joint)
        left+=.004
        right-=.004
        h,k = height(left),height(right)
        block([(left,h-.211),(right,k-.211),(right,k),(left,h)],
              end,head-.009,tiles[j%3])
        for i,z in enumerate((.055,.818,1.480)):
            high = ( .810,1.472,2.289)[i]
            u,v = min(high,h-.219),min(high,k-.219)
            if min(u,v)<=z:
                continue
            block([(left,z),(right,z),(right,v),(left,u)],head+.034,head,tiles[(j+i)%3])
    # A low square pad with a narrow inset, small dark wall plate and the
    # red dome visible in the grass-side corner. No assumed device function.
    red = material(PREFIX+'砖红小罩',(.42,.032,.013),.46,.05)
    bronze = material(PREFIX+'深棕孔板',(.089,.050,.033),.41,.56)
    a,b = base+.016,base+1.583
    def slab(s,u,t,v,z,h,mat):
        profile(g,[(s,z),(u,z),(u,h),(s,h)],t,v,mat)
    slab(head-1.228,head,a,b,.060,.688,trim)
    slab(head-1.149,head-.071,a+.089,b-.082,.687,.692,joint)
    slab(head-1.112,head-.110,a+.13,b-.124,.691,.694,tiles[2])
    c = base+1.042
    slab(head-.034,head+.002,c-.117,c+.117,.893,1.115,bronze)
    for dx,dz in ((-.036,-.025),(.036,-.025),(0,.033)):
        g.rod(world(head-.041,c+dx,1.+dz),world(head-.032,c+dx,1.+dz),.011,trim,12)
    s,t = head-.242,c+.027
    g.rod(world(s,t,.694),world(s,t,.718),.077,bronze,24)
    g.rod(world(s,t,.718),world(s,t,.775),.058,red,24,.054)
    ball(g,*world(s,t,.773),.054,.054,.049,red,16,8)


def fittings(g,foot):
    porcelain = material(PREFIX+'旧白管',(.578,.515,.398),.64)
    bore = material(PREFIX+'管芯',(.024,.021,.019),.89)
    clip = material(PREFIX+'管卡',(.147,.125,.101),.55,.39)
    # Small tube on the left end of the penultimate riser.
    s,z = START+5*RUN,foot+5.53*RISE
    g.rod(world(s+.023,.037,z),world(s-.037,.037,z),.027,porcelain,20)
    g.rod(world(s-.037,.037,z),world(s-.0379,.037,z),.020,bore,20)
    # Pale conduit turns under the ledge and across the foot of the top step.
    s,z = START+6*RUN-.018,foot+6*RISE+.024
    pts = [(s-.024,t,z) for t in (WIDTH-.01,.858,.077)]
    for i in range(1,7):
        a = i*pi/12
        pts.append((s-.024,.077-.051*sin(a),z+.051*(1-cos(a))))
    pts.extend([(s-.024,.026,1.96),(s,.026,1.995),(s+.39,.026,1.995)])
    for a,b in zip(pts,pts[1:]):
        g.rod(world(*a),world(*b),.0106,porcelain,10)
    for t in (.355,.842,1.276,1.807):
        g.rod(world(s-.024,t-.006,z),world(s-.024,t+.006,z),.0145,clip,12)
        g.rod(world(s-.024,t,z),world(s+.041,t,z),.0041,clip,8)


def surrounds(st,end,low,foot,tread,trim,joint,palette):
    g = Shape()
    wing(g,end,foot,trim,joint,palette)
    fittings(g,foot)
    st.add('廊道','转角石墙和窗下细管',g,note='实拍中墙顶逐段下折，墙脚有低方台和小红罩。'
           '保留外形和管线转折，尺寸及末端位置按可见范围近似。')
    import gallery_window_bed
    gallery_window_bed.plant(st,end,low,foot)
