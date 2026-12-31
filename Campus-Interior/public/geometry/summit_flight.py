# SPDX-License-Identifier: GPL-3.0-or-later
"""Single exposed tread flight and the rope guard, from the field traverse."""
from math import sin, cos, tau, pi, hypot, sqrt, exp
from random import Random
from mathutils import Vector
from kit import Shape
from survey_parts import beam, cuboid, ball, section
from summit_parts import (BASE, TOP, NS, X0, X1, GO, UP, SOUTH, NORTH, Y0,
                          S, N, E, W, UPRIGHT, pipe, smooth, fastener)

def _plate(g,x0,x1,y0,y1,z,d,p,steel,rng):
    # Small quarter-turn diamonds occupy the field, leaving the rolled nose bare.
    cut=.0024
    outline=[(x0+cut,y0),(x1-cut,y0),(x1,y0+cut),(x1,y1-cut),
             (x1-cut,y1),(x0+cut,y1),(x0,y1-cut),(x0,y0+cut)]
    section(g,outline,z-d,z,p['steel'] if steel else p['bridge'])
    if not steel:
        return
    for i in range(7):
        for j in range(25):
            cx=x0+.0203+i*.0308
            cy=y0+.027+j*.0304
            if cx+.013>x1 or cy+.013>y1:
                continue
            ux,uy= .0109,.0109*(-1 if (i+j)%2 else 1)
            a=[(cx+u*ux-v*uy,cy+u*uy+v*ux)for u,v in ((1.,0.),(0.,.176),(-1.,0.),(0.,-.176))]
            upper=[(cx+(u-cx)*.679,cy+(v-cy)*.679,z+.00237)for u,v in a]
            g.shell([(u,v,z-.00024)for u,v in a],upper,p[rng.choice(('old','ridgewear','steel','old','weld'))])
    # Worn, broken lip instead of a continuous bright highlight.
    for _ in range(9):
        y=rng.uniform(y0+.028,y1-.028)
        g.box(x0+.0019,y,z+.00023,.0032,rng.uniform(.003,.048),.00069,p[rng.choice(('peel','oxide','check'))])

def metal(st,p,ink):
    steps,lip,ribs,rails,grating,lock=[Shape()for _ in range(6)]
    rng=Random(526)
    run=lambda x: BASE+UP+(x-X0)*UP/GO
    for i in range(NS):
        x=X0+GO*i
        z=BASE+(i+1)*UP
        _plate(steps,x,x+GO+.009,SOUTH+.016,NORTH-.016,z,.0085,p,True,rng)
        # The first steps are worn through. At the top of the run the
        # dark coating survives on the turned-down edge.
        rim='nose' if i<6 else 'iron' if i<10 else 'lower'
        cuboid(steps,x,SOUTH+.018,z-.063,x+.012,NORTH-.018,z-.0085,p[rim])
        # Short worn arcs catch light on the rolled nose. Rust collects
        # below the edge; the middle is polished by repeated traffic.
        for k in range(3):
            y=SOUTH+.023+k*(NORTH-SOUTH-.046)/3
            steps.rod((x+.002,y,z-.003),(x+.002,y+(NORTH-SOUTH-.046)/3,z-.003),
                      .00329,p['ridgewear' if k==1 else rim],8)
        speck=Random(7653+i)
        for j in range(42 if i<8 else 12):
            y=speck.uniform(SOUTH+.024,NORTH-.024)
            dz=speck.uniform(.006,.056)
            length=speck.uniform(.0018,.0091)
            ball(steps,x-.00012,y,z-dz,.00032,length,speck.uniform(.001,.0052),
                 p[speck.choice(('oxide','peel','old','fold','ridgewear'))],7,3)
        cuboid(steps,x+.012,SOUTH+.018,z-.062,x+.033,NORTH-.018,z-.054,p['weld'])
        for y in (SOUTH+.026,NORTH-.026):
            steps.box(x+GO*.55,y,z-.022,GO-.011,.021,.032,p['iron'])
        # Isolated chalk ticks, with longer strokes confined to two edges.
        if i>10:
            # Isolated paint-pen gestures. No initials are transcribed.
            mid=Y0+.016*sin(i*2)
            for k in range(2 if i%2 else 3):
                dy=.013*sin(k*2.1+i)
                pts=[(x-.00028,mid+dy,z-.045+.031*k/3),
                     (x-.00028,mid+.008*cos(i),z-.037+.021*sin(k*1.68)),
                     (x-.00028,mid-.012*cos(k*2.3),z-.023-.023*(k%2))]
                for a,b in zip(pts,pts[1:]):
                    beam(steps,a,b,.00049,.0036,p['oat'],across=(1,0,0))
        elif i not in (0,2,5):
            length=.037+(.306 if i in (4,9) else .014*(i%3))
            ink.patch((x-.001,Y0+length*.5+.012*sin(i),z-.059),
                      (0,-1,0),UPRIGHT,length,.048,'rail',131+i)
    _plate(lip,X1,2.513,SOUTH-.011,NORTH+.014,TOP+.005,.017,p,False,rng)
    lip.box(X1+.028,Y0,TOP-.044,.057,NORTH-SOUTH+.111,.078,p['steel'])
    for _ in range(94):
        x,y=rng.uniform(X1+.04,2.464),rng.uniform(SOUTH+.04,NORTH-.04)
        ball(lip,x,y,TOP+.005,rng.uniform(.009,.039),rng.uniform(.004,.03),rng.uniform(.0005,.0013),
             p[rng.choice(('oxide','check','steel','peel'))],7,3)
    for side,y in enumerate((SOUTH,NORTH)):
        sign=1 if side else -1
        # An angled web cut flush at the deck and foot.
        xend=X1+.036
        web=[(X0,BASE),(X0,run(X0)+.025),(xend,TOP+.010),
             (xend,TOP-.216),(X0+.052,BASE)]
        ribs.shell([(x,y-.021,z)for x,z in web],[(x,y+.021,z)for x,z in web],p['iron'])
        beam(ribs,(X0,y,run(X0)+.013),(X1,y,TOP-.004),.055,.016,p['weld'],across=(0,1,0))
        for i in range(NS):
            x=X0+(i+.52)*GO
            fastener(ribs,(x,y+sign*.021,run(x)-.151),(0,sign,0),p,.009)
            for j in range(7):
                u=x+rng.uniform(-.081,.081)
                ball(ribs,u,y+sign*.021,run(u)-rng.uniform(.048,.20),rng.uniform(.003,.017),
                     rng.uniform(.0008,.0016),rng.uniform(.002,.009),p['oxide' if j else 'weld'],8,4)
        axis=Vector((GO,0,UP)).normalized()
        v=Vector((-axis.z,0,axis.x))*-sign
        ink.patch(Vector((X0+.087,y+sign*.0221,run(X0+.087)-.125))-v*.041,
                  axis,v,4.984,.081,'rail',631+side)
        start,stop=X0+.19,X1-.041
        rail=lambda x:run(x)+1.038
        a=(start,y,rail(start))
        b=(stop,y,rail(stop))
        pipe(rails,[(start,y,BASE+.289),*smooth((start,y,rail(start)-.095),a,
                      (start+.09,y,rail(start+.09))),*smooth((stop-.057,y,rail(stop-.057)),b,
                      (stop+.06,y,rail(stop))),(X1+.091,y,rail(stop))],.026,p['iron'],14)
        for i in range(1,32):
            x=start+(stop-start)*i/32
            rails.box(x,y,run(x)+.52,.016,.016,1.042,p['rod'])
            rails.box(x,y,run(x)+.022,.021,.021,.026,p['weld'])
        rails.box(stop,y,TOP+.464,.037,.037,1.046,p['iron'])
        # Streaks and small patches of paint loss follow the top cylindrical generatrix.
        axis=Vector(b)-Vector(a)
        norm=Vector((-axis.z,0,axis.x)).normalized()
        for j in range(160):
            t=rng.uniform(.035,.97)
            t2=t+rng.uniform(.0008,.012)
            f=rng.uniform(-1.4,1.4)
            shift=(norm*cos(f)+Vector((0,sin(f),0)))*.0254
            rails.rod(Vector(a)+axis*t+shift,Vector(a)+axis*t2+shift,
                      rng.uniform(.00086,.0024),p[rng.choice(('peel','old','weld','alum'))],5)
        u=axis.normalized()
        v=Vector((-u.z,0,u.x))*-sign
        ink.patch(Vector(a)+axis*.04+Vector((0,sign*.0268,0))-v*.013,
                  u,v,axis.length*.89,.026,'rail',760+side)
        # Both the outer face and the inward bend carry rubbed paint.
        for i in range(2):
            origin=Vector((start+(-.0267 if not i else .0),y+(-sign*.0267 if i else 0.),BASE+.432))
            v=Vector((0,1,0)) if not i else Vector((-sign,0,0))
            ink.patch(origin-v*.014,UPRIGHT,v,.844,.028,'rail',873+side*2+i)
    # The steel locking frame straddles the flight. Keep the padlock outside the walking line.
    # Lower and upper views show three diminishing bars between the
    # rust-coloured jamb and the round grip. Keep the grip continuous.
    gx=-.805
    gz=19.986
    jamb=SOUTH+.039
    hinge=NORTH+.038
    for s,y in enumerate((jamb,hinge)):
        h=run(gx)-.17
        cuboid(grating,gx-.018,y-.016,h,gx+.018,y+.016,gz,p['old'])
        out=NORTH if s else SOUTH
        beam(grating,(gx,y,h+.168),(gx,out,h+.168),.04,.045,p['iron'])
    grating.box(gx,(jamb+hinge)*.5,gz,.041,hinge-jamb+.036,.039,p['old'])
    for tip in (-.549,-.402,-.237):
        height=rail(tip)
        beam(grating,(gx+.006,jamb,height),(tip,SOUTH+.011,height),
             .024,.026,p['lower'],across=(0,0,1))
        grating.rod((gx+.016,jamb,height),(gx+.024,jamb,height),.017,p['weld'],10)
    # Fixed grating and latch on the opposite side of the run.
    xg0,xg1=-1.198,gx
    for i in range(5):
        x=xg0+(xg1-xg0)*i/4
        z0=run(x)-.141
        cuboid(grating,x-.013,NORTH+.026,z0,x+.013,NORTH+.053,gz+.015,p['lower'])
        if i:
            for z in (BASE+1.425,BASE+2.235+.269*(i%2),gz-.022):
                if z>z0+.035:
                    grating.box(x-(xg1-xg0)/8,NORTH+.039,z,(xg1-xg0)/4,.027,.026,p['iron'])
    for z in (BASE+1.53,BASE+2.31,BASE+2.779):
        grating.rod((gx,NORTH+.022,z),(gx,NORTH+.069,z),.026,p['weld'],12)
    for z in (BASE+.708,BASE+1.352):
        grating.box(X0+.171,NORTH+.026,z,.104,.018,.034,p['iron'])
        grating.rod((X0+.19,NORTH,z),(X0+.19,NORTH+.041,z),.032,p['weld'],16)
        fastener(grating,(X0+.125,NORTH+.017,z),(0,-1,0),p,.015)
    y=NORTH+.039
    z=18.948
    lock.box(xg0-.017,y,z,.093,.022,.032,p['old'])
    k=xg0-.041
    pipe(lock,[(k,y-.029,z-.053),(k,y-.029,z),
               *((k,y-.029*cos(pi*i/10),z+.032*sin(pi*i/10))for i in range(1,11)),
               (k,y+.029,z-.053)],.0063,p['cap'],10)
    lock.box(k,y,z-.079,.048,.094,.076,p['iron'])
    for dz in (.012,.025):
        lock.box(k,y,z-.119+dz,.049,.096,.0032,p['weld'])
    for label,obj in (('十七块花纹踏板',steps),('出口红褐收边',lip),('钢梯双斜梁',ribs),
                      ('钢梯圆扶手与竖杆',rails),('钢门架与高栅',grating),('门闩与挂锁',lock)):
        st.add('黑钢直梯',label,obj)

def guard(st,p):
    """Laced diamond mesh. The loose middle is drawn back at the exit."""
    rails,net,ties,tags=(Shape()for _ in range(4))
    z=TOP+1.141
    rng=Random(3702)
    ends=((E,S),(W,S),(W,N),(E,N))
    for k,((ax,ay),(bx,by)) in enumerate(zip(ends,ends[1:])):
        a=Vector((ax,ay,TOP))
        u=Vector((bx-ax,by-ay,0))
        length=u.length
        u.normalize()
        n=Vector((u.y,-u.x,0))*-1
        up=Vector(UPRIGHT)
        rails.rod(a+up*1.14,a+up*1.14+u*length,.027,p['iron'],14)
        rails.rod(a+up*.033,a+up*.033+u*length,.016,p['iron'],10)
        m=round(length/.145)
        for i in range(m+1):
            if not i and k:
                continue
            v=a+u*(length*i/m)
            rails.rod(v,v+up*1.14,.0195 if i in (0,m) else .008,p['iron'],10)
            if i in (0,m):
                rails.box(v.x,v.y,TOP+.01,.083,.074,.022,p['lower'])
                ball(rails,v.x,v.y,z,.028,.028,.028,p['rod'],12,6)
        def pos(x,t):
            w=x/length
            s=t/1.14
            wav=.073*sin(w*8+s*3+k)*sin(s*pi)+.034*sin(7*s)*sin(w*pi)
            side=.041+sin(w*pi)*(.053*sin(12*w-s*3)+.079)*sin(s*pi)+.005*sin(x*13)
            return a+u*(x+wav)+up*(.024+t-.138*sin(pi*w)*sin(pi*s)+.006*cos(x*7)*s)+n*side
        _lace(net,length,1.14,pos,p,rng)
        if k==1:
            # The closed short end doubles back on itself. This second layer
            # tucks inside the bottom cord, with its own stretch and knots.
            def lower(x,t):
                h=max(0.,min(1.,t/1.14))
                return pos(x,1.14*(1-h**.913))-n*(.042+.047*sin(h*pi)*sin(x*6.)) + u*(.067*sin(8*h))
            _lace(net,length,1.14,lower,p,rng)
            for dx in (0,length):
                pipe(ties,[pos(dx,i*.0285)for i in range(41)],.0072,p['cord'],7)
        for rail_z,updir in ((.033,-1),(1.14,1)):
            count=round(length/.092)
            bound=1.14 if updir>0 else 0.
            # A cord running through the edge diamonds with individually
            # pitched turns around the post. Keep the two ends tied in.
            edge=[pos(length*i/(count*3),bound) for i in range(count*3+1)]
            pipe(ties,edge,.00548,p['cord'],7)
            for i in range(count):
                x=(i+.5+.135*sin(i*2.14+k))*length/count
                c=a+u*x+up*rail_z
                radius=(.034 if updir>0 else .024)+.0027*sin(i*5.9+k)
                skew=.027*sin(i*3.61+k)+.019
                near=pos(x-.022,bound)
                far=pos(x+.022,bound)
                pp=[near]
                for j in range(16):
                    angle=tau*j/15+.48
                    pp.append(c+n*(radius*cos(angle))+up*(updir*radius*sin(angle))+
                              u*((j/15-.5)*skew))
                pp.append(far)
                pipe(ties,pp,.0044+.00053*cos(i*5.11),p['twine'],7)
                if i%4==1:
                    ball(ties,*far,.007,.007,.008,p['twine'],6,4)
        if k!=2:
            mid=a+u*(.632 if k else .942)+up*.95+n*.09
            # Small faded pictogram on a warm backing, with tie holes. No text.
            beam(tags,mid-u*.090,mid+u*.09,.008,.119,p['tag'],across=n)
            for du in (-.069,.069):
                fastener(tags,mid+u*du+up*.041+n*.004,n,p,.005)
            centre=mid+n*.005-u*.032
            pipe(tags,[centre+(u*cos(tau*i/22)+up*sin(tau*i/22))*.038 for i in range(23)],.0032,p['mark'],5)
            beam(tags,centre+(-u+up)*.027,centre+(u-up)*.027,.005,.0038,p['mark'],across=n)
            for j in range(3):
                c=centre+u*.078+up*(.015-j*.014)
                beam(tags,c-u*.021,c+u*.021,.002,.004,p['mark'],across=n)
    # The two thicker lines meet below a much finer suspension cord.
    # The mesh continues out of frame in both views up the steel flight.
    # Its unseen return and the upper fixing are approximate.
    flap=Shape()
    span=N-S
    depth=1.294
    def arch(x,t):
        w=x/span
        f=sin(pi*w)
        q=t/depth
        peak=exp(-((x-.666)/.153)**2)
        lip=E-.024-.128*f-.064*peak
        fold=.012*sin(14*w+6*q)+.008*sin(8*w-15*q)
        return Vector((lip*q+(E-.024-depth)*(1-q)+fold*f*sin(pi*q),
                       S+x+.068*sin(7*w-2*q)*f*sin(pi*q),
                       z+.024+.005*sin(7*t+5*w)
                       +f*((.059+.118*peak)*q**4
                           -.164*(1-q)**2-.084*sin(pi*q)+fold)))
    _lace(flap,span,depth,arch,p,rng)
    for j in range(2):
        pipe(flap,[arch(span*i/56,j*depth)for i in range(57)],.0061,p['cord'],9)
        pipe(flap,[arch(j*span,depth*i/56)for i in range(57)],.0059,p['twine'],8)
    fork=Vector((1.66,1.935,22.259))
    for x in (.666,.444):
        root=arch(x,depth)
        pipe(flap,[root,(root+fork)*.5-Vector((.002,0.,.003)),fork],.0047,p['cord'],8)
        ball(flap,*root,.008,.008,.009,p['twine'],8,5)
    ball(flap,*fork,.008,.009,.011,p['twine'],9,5)
    eye=Vector((1.511,1.975,24.212))
    bend=Vector((1.516,1.948,23.034))
    pipe(flap,[*smooth(fork,(1.61,1.953,22.68),bend),
               *smooth(bend,(1.468,1.957,23.501),eye)[1:]],.00163,p['twine'],6)
    fastener(ties,eye,(0,-1,0),p,.0076)
    # A small white plate on the wall behind the net.
    ties.box(2.211,1.939,22.018,.076,.016,.114,p['plastic'])
    ties.box(2.211,1.928,22.039,.047,.01,.026,p['putty'])
    for dx in (-.012,.012):
        ties.box(2.211+dx,1.922,22.039,.009,.004,.012,p['lower'])
    original=list(map(Vector,flap.verts))
    # Fold to the high side when passing. Give the gathered loops enough
    # slack to clear the rail and leave both hands free.
    def gather(v):
        x,y,z=v
        t=(N-y)/span
        w=min(1.,max(0.,(23.80-z)/1.53))
        return (x-.025*sin(y*9)*w,
                y+(N-.153*t-y)*w,
                z+.067*w*sin(27*t+.086))
    flap.verts=list(map(gather,original))
    origin=(E,N,TOP+1.14)
    ob=st.add('洞口护网','出口活动网片',flap,origin,
              note='日常通行展示收起。形态键「放下」调至 1，可看视频中跨在两条扶手之间的网片。收拢方式为通行假设。')
    ob.shape_key_add(name='通行')
    laid=ob.shape_key_add(name='放下')
    for v,q in zip(laid.data,original):
        v.co=q-Vector(origin)
    laid.value=0.
    for name,g in (('三面洞口铁栏',rails),('柔性绳网',net),('穿绳与收口',ties),('两处小吊牌',tags)):
        st.add('洞口护网',name,g,note='白网、黑栏、吊牌和牵绳有实拍。网绳张紧、上端固定点和出口卷边为估建。')

def _lace(g,width,height,fn,p,rng):
    # Continuous strands in two directions. Crop on the four sides.
    pitch=.101
    for direction in (-1,1):
        for i in range(-int(width/pitch)-2,int((width+height)/pitch)+2):
            c=i*pitch
            x0,x1=sorted((-c/direction,(height-c)/direction))
            x0,x1=max(x0,0),min(x1,width)
            if x1-x0<.009:
                continue
            # Insert a vertex at every crossing before bending a strand.
            begin=int(x0*2/pitch)+1
            stop=int(x1*2/pitch)+1
            splits=[j*pitch/2 for j in range(begin,stop) if x0+.0001<j*pitch/2<x1-.0001]
            path=[]
            for x in [x0,*splits,x1]:
                t=c+x*direction
                pos=fn(x,t)
                pos+=Vector((sin(x*87+t*16),cos(x*69-t*31),sin(t*78)))*.0021
                path.append(pos)
            pipe(g,path,.00516,p[rng.choice(('cord','twine','cord','lint'))],6)
            if direction==1:
                for x in splits:
                    a=fn(x,c+x)
                    ball(g,*a,.00776,.00776,.00806,p['cord'],6,3)
