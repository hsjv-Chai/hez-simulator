# SPDX-License-Identifier: GPL-3.0-or-later
"""North landing of the west administrative stair. Local north is +Y."""
from math import sin,cos,pi,tau
from random import Random
import bmesh
from mathutils import Vector
from kit import Shape,bpy,activate
from survey_parts import (Study,require,colour,grain,beam,ball,cuboid,tree,nearby,
                          check_views)
import admin_westwall as wall

KEY=wall.KEY
FRAME=wall.FRAME
TOWER,WING,ROOF,WINDOW=wall.TOWER,wall.WING,wall.ROOF,wall.WINDOW
NOTE=('行政楼西翼北梯。北侧窗心、窗框、墙角及坡顶按多视位置拟合。'
      '从北窗可复观东侧上跑，半层按十二级。踏步、后墙、隐蔽开口和面层为估计，未接办公层。')
RISE=1.95
COUNT=12
TREAD=.29
END=-1.766
START=END-(COUNT-1)*TREAD
BACK=-6.745
WIDTH=1.677
CIRCLE=4.38
VIEWS=(
    ('北向梯窗',1,(-.607,-4.105,2.213),(.009,-.15,2.402),13.68),
    ('窗边回望',11,(.463,-.664,1.56),(.003,-4.54,1.161),18.2),
    ('下跑望圆窗',21,(-.958,-5.217,-.184),(.09,-.14,2.198),16.8),
    ('半层回身',31,(-.951,-1.242,1.58),(1.144,-3.648,1.74),17.6),
    ('球形壁灯',41,(-.452,-2.185,1.935),(1.17,-1.369,2.401),27.),
    ('北面窗套',51,(.618,6.725,4.128),(.001,.042,2.611),24.))
MASTERS=(621,631,641,651,661,671)

def palette():
    spec={
        '灰缝':((.304,.263,.203),.836),'抹灰':((.739,.734,.676),.871),
        '墙砖':((.742,.763,.744),.275),'窗框':((.584,.574,.512),.326,.294),
        '窗胶':((.023,.028,.031),.525),'透玻':((.545,.758,.804),.215,.11,.108),
        '护窗栏':((.126,.131,.127),.386,.682),'底座':((.015,.017,.018),.298),
        '黑铁':((.024,.021,.016),.27,.52),'暖木':((.237,.104,.041),.253),
        '米黄水磨石':((.566,.472,.369),.291),'边带':((.216,.225,.221),.336),
        '齿纹':((.139,.116,.087),.626),'灯罩':((.914,.886,.775),.514,.02,1.,.27)}
    p={k:colour(KEY+k,*v)for k,v in spec.items()}
    grain(p['米黄水磨石'],144,.00067,.488)
    grain(p['边带'],124,.00064,.686)
    grain(p['暖木'],21,.00036,.32,(1.6,.11,2.34))
    brick(p)
    return wall.finish(p)

def brick(p):
    for i,f in enumerate((.721,.84,.96,1.,1.06,1.165)):
        p[i]=colour(KEY+'陶砖'+str(i),(.469*f,.147*f,.068*f),.72)
        grain(p[i],49,.00086,.124)

def notch(ob,lo,hi):
    # Subdivide just the faces meeting the chamber. Older exterior UVs remain
    # interpolated on the surviving fragments of the original walls and roof.
    mat=FRAME.inverted()@ob.matrix_world
    inv=mat.inverted()
    bm=bmesh.new()
    try:
        bm.from_mesh(ob.data)
        def meet(f):
            return all(max(v)>a and min(v)<b for a,b,v in
                       zip(lo,hi,zip(*(mat@k.co for k in f.verts))))
        for j,v in ((0,lo[0]),(0,hi[0]),(1,lo[1]),(1,hi[1]),(2,lo[2]),(2,hi[2])):
            faces=[f for f in bm.faces if meet(f)]
            edges={e for f in faces for e in f.edges}
            verts={k for e in edges for k in e.verts}
            n=Vector((int(j==0),int(j==1),int(j==2)))
            bmesh.ops.bisect_plane(bm,geom=faces+list(edges)+list(verts),dist=.000002,
                plane_co=inv@(n*v),plane_no=(mat.to_3x3().transposed()@n).normalized())
        drop=[f for f in bm.faces if all(a<t<b for a,t,b in
              zip(lo,mat@f.calc_center_median(),hi))]
        require(drop,ob.name+' empty cut')
        bmesh.ops.delete(bm,geom=drop,context='FACES')
        bm.to_mesh(ob.data)
    finally:
        bm.free()
    ob.data.update()


def hollow(p):
    return wall.fork(p,notch)


def ring(g,r,R,y,Y,m,n=160):
    # At the outer edge of the wall the rays terminate on the boundary
    # of a square patch. All inner arcs use a physical, unscaled radius.
    def xy(i,t):
        a=tau*i/n
        c,s=cos(a),sin(a)
        f=t or .766/max(abs(c),abs(s))
        return (c*f,CIRCLE+s*f)
    for i in range(n):
        rim=[xy(i,r),xy(i,R),xy(i+1,R),xy(i+1,r)]
        g.shell([(x,Y,z)for x,z in rim],[(x,y,z)for x,z in rim],m)


def windows(st,p):
    g=Shape()
    e=wall.REVEAL
    for y,Y,m in ((-.271,-.022,p['抹灰']),(-.022,.0,p['陶砖外'])):
        ring(g,.557,None,y,Y,m)
        for side in (-1,1):
            g.box(side*(e+.766)/2,(y+Y)/2,CIRCLE,e-.766,Y-y,1.532,m)
        cuboid(g,-e,y,wall.HEAD,e,Y,CIRCLE-.766,m)
        cuboid(g,-e,y,CIRCLE+.766,e,Y,5.604,m)
    # A recessed stop, a white aluminium bead and a fine dark seal.
    ring(g,.534,.564,-.27,-.132,p['窗框'])
    ring(g,.502,.552,-.149,-.087,p['浅铝'])
    ring(g,.497,.512,-.116,-.097,p['密封'])
    ring(g,.548,.564,-.094,.002,p['窗边石'])
    ring(g,.559,.671,.0001,.006,p['灰缝'])
    wall.cladding_uv(st.add('北窗','圆窗墙与双层止口',g))
    g=Shape()
    # Angular periodicity on 124_64898..66567 is near eighty per turn.
    # The same opening and reveal are visible through and from outside.
    for j in range(80):
        a,b=tau*(j+.03)/80,tau*(j+.97)/80
        def arc(r):
            return [(r*cos(t),CIRCLE+r*sin(t)) for t in (a,(a+b)*.5,b)]
        edge=arc(.669)+arc(.561)[::-1]
        y=.018+.0009*((j*7)%4)
        g.shell([(x,y,z)for x,z in edge],[(x,.005,z)for x,z in edge],
                p[(j*5+j//7+2)%6])
    st.add('北窗','圆窗放射砖圈',g)
    g=Shape()
    g.rod((0.,-.123,CIRCLE),(0.,-.111,CIRCLE),.504,p['透玻'],128)
    st.add('北窗','圆窗玻璃',g)
    g=Shape()
    wall.north_frame(g,p,wall.SILL,wall.HEAD)
    st.add('北窗','四格上亮和两组推窗',g)
    g=Shape()
    wall.west_light(g,p,wall.SILL,wall.HEAD)
    st.add('北窗','西侧窄窗及挡板',g)
    g=Shape()
    cuboid(g,-e,-.358,-.027,e,-.084,.148,p['底座'])
    cuboid(g,-e,-.359,.147,e,-.086,.162,p['护窗栏'])
    for x in (-1.424,-.72,.0,.72,1.424):
        g.box(x,-.314,.611,.034,.039,.89,p['护窗栏'])
        for d,z in ((.102,.167),(.071,.183),(.056,.197)):
            g.box(x,-.314,z,d,d,.016,p['浅铝'])
    for z in (.391,.602,.814):
        g.rod((-1.445,-.316,z),(1.445,-.316,z),.012,p['护窗栏'],12)
    g.box(0.,-.314,1.041,2.915,.052,.044,p['护窗栏'])
    for s in (-1,1):
        g.box(s*1.451,-.314,1.041,.007,.056,.047,p['铜扣'])
    for t in (.391,.602,.814):
        g.rod((-1.632,wall.SIDE[0],t),(-1.632,wall.SIDE[1],t),.012,p['护窗栏'],12)
    g.box(-1.632,sum(wall.SIDE)*.5,1.041,.052,.543,.044,p['护窗栏'])
    for y in wall.SIDE:
        g.box(-1.647,y,.616,.053,.039,.89,p['护窗栏'])
    st.add('北窗','低护栏和压脚',g)


def enclosure(st,p):
    g=Shape()
    # Inside the 31 fork the outer shell is still the source masonry.
    # A 4 mm reveal prevents any coincident veneer at the west window.
    u,v=wall.SIDE
    edge=wall.HALF-.004
    e=wall.REVEAL
    z0,z1=-2.216,5.534
    cuboid(g,-edge,BACK-.149,5.293,edge,-.011,5.585,p['抹灰'])
    cuboid(g,-edge,BACK-.15,z0,edge,BACK,z1,p['抹灰'])
    cuboid(g,WIDTH,BACK,z0,edge,-.081,z1,p['抹灰'])
    cuboid(g,-edge,BACK,z0,-WIDTH,u,z1,p['抹灰'])
    cuboid(g,-edge,v,z0,-WIDTH,-.081,z1,p['抹灰'])
    cuboid(g,-WIDTH+.111,u,z0,-WIDTH+.164,v,-.409,p['阴影'])
    cuboid(g,-edge,u,-.41,-WIDTH,v,wall.SILL,p['抹灰'])
    cuboid(g,-edge,u,wall.HEAD,-WIDTH,v,z1,p['抹灰'])
    for s in (-1,1):
        x=s*(edge+e)/2
        g.box(x,-.163,1.672,edge-e,.291,7.747,p['抹灰'])
    cuboid(g,-e,-.527,z0,e,-.501,-.41,p['阴影'])
    cuboid(g,-e,-.268,-.41,e,-.218,wall.SILL,p['抹灰'])
    cuboid(g,-edge,BACK,-2.282,edge,-.139,z0,p['抹灰'])
    st.add('围合','梯井内壳',g)
    g=Shape()
    for s in (-1,1):
        g.box(s*(wall.HALF+e)/2,-.011,1.699,wall.HALF-e,.015,7.834,p['陶砖外'])
    g.box(wall.HALF-.006,BACK*.5,1.694,.011,-BACK-.039,7.841,p['陶砖外'])
    for a,b in ((BACK,u),(v,-.017)):
        g.box(-wall.HALF+.006,(a+b)/2,1.694,.011,b-a,7.841,p['陶砖外'])
    cuboid(g,-e,-.194,5.601,e,-.003,5.623,p['陶砖外'])
    cuboid(g,-e,-.217,z0,e,-.042,-.41,p['阴影'])
    cuboid(g,-e,-.217,-.412,e,-.031,wall.SILL,p['护板'])
    wall.cladding_uv(st.add('局部封边','局部外墙封边',g,local=True))
    g=Shape()
    # External frame returns, with alternating brick courses on the
    # inside. The west return stops at the short secondary light.
    rng=Random(714)
    for s in (-1,1):
        for j in range(46):
            z=.004+j*.071
            h=min(.067,wall.HEAD-z)
            y=-.555
            while y<-.076:
                Y=min(y+(.127 if j%2 and y==-.555 else .254),-.071)
                if Y-y>.006:
                    g.box(s*1.502,(y+Y)/2,z+h/2,.036,Y-y-.004,h,p[rng.randrange(6)])
                y=Y
            g.box(s*1.582,-.548,z+h/2,.192,.034,h,p[rng.randrange(6)])
        g.box(s*1.607,-.421,1.627,.193,.221,3.254,p['灰缝'])
        g.box(s*1.604,-.564,.081,.18,.018,.162,p['底座'])
    for s in (-1,1):
        # The two edges are at the riser noses, including the last riser
        # that terminates in the upper gallery floor.
        for j in range(COUNT+9):
            if j<COUNT-1:
                y=END-(j+.5)*TREAD
                w=TREAD
                h=(j+.5)*RISE/(COUNT-1)*s
                dz=-RISE/(COUNT-1)*s/2
            elif j<COUNT+2:
                limit=-.567 if s>0 else u-.006
                w=(limit-END)/3
                y=limit-(j-COUNT+1+.5)*w
                h=dz=0.
            else:
                w=(START-BACK)/7
                y=START-(j-COUNT-2+.5)*w
                h=RISE*s
                dz=0.
            a,b=y-w*.5,y+w*.5
            for k in range(6):
                z=h+.011+k*.224
                def strip(x):
                    return [(x,a+.001,z-dz),(x,b-.001,z+dz),
                            (x,b-.001,z+dz+.222),(x,a+.001,z-dz+.222)]
                g.shell(strip(s*(WIDTH-.012)-.013),strip(s*(WIDTH-.012)+.013),p['墙砖'])
            beam(g,(s*(WIDTH-.018),a,h+1.367-dz),(s*(WIDTH-.018),b,h+1.367+dz),
                 .034,.022,p['底座'],(1,0,0))
    st.add('围合','陶砖窗垛与釉面墙裙',g)
    g=Shape()
    x,y,z=WIDTH-.008,-1.369,2.401
    g.box(x,y,z-.084,.037,.079,.243,p['黑铁'])
    g.rod((x,y,z-.136),(x-.047,y,z-.019),.028,p['黑铁'],12)
    g.rod((x-.048,y,z),(x-.39,y,z),.031,p['黑铁'],12)
    g.rod((x-.296,y,z),(x-.384,y,z),.046,p['黑铁'],12,.096)
    ball(g,x-.508,y,z,.169,.169,.169,p['灯罩'],28,18)
    st.add('灯具','东墙弯臂球灯',g)



def handrail(g,knots,m):
    # A carved continuous top rail follows the two right-angle returns.
    pts=[Vector(v) for v in knots]
    path=[pts[0]]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        u=b+(a-b).normalized()*.061
        v=b+(c-b).normalized()*.061
        for j in range(9):
            t=j/8
            path.append(u*(1-t)**2+b*(2*t*(1-t))+v*t*t)
    path.append(pts[-1])
    side=[(.036,-.075),(.037,-.044),(.048,-.039),(.05,-.031),(.045,-.022),
          (.042,-.012),(.041,.001),(.037,.009),(.028,.014),(.017,.017)]
    profile=side+[(0.,.019)]+[(-x,z)for x,z in side[::-1]]
    n=len(profile)
    verts=[]
    faces=[]
    for j,k in enumerate(path):
        a=(k-path[j-1]).normalized() if j else (path[1]-k).normalized()
        b=(path[j+1]-k).normalized() if j+1<len(path) else a
        forward=(a+b).normalized()
        across=Vector((0,0,1)).cross(forward).normalized()
        up=forward.cross(across)
        verts.extend(tuple(k+x*across+z*up)for x,z in profile)
        if j:
            for i in range(n):
                q=(j-1)*n+i
                w=(j-1)*n+(i+1)%n
                faces.append((q,w,w+n,q+n))
    count=len(verts)
    faces.extend((tuple(reversed(range(n))),tuple(range(count-n,count))))
    g.solid(verts,faces,m,range(len(faces)-2))


def runs(st,p):
    g=Shape()
    # Each flight ends in its twelfth riser. Its last tile on each
    # side is continued by, and flush with, the corresponding landing.
    def pad(x0,x1,y0,y1,z):
        cuboid(g,x0,y0,z-.186,x1,y1,z-.029,p['抹灰'])
        left=x0+(.152 if x0<0 else .0)
        right=x1-(.152 if x1>0 else .0)
        if x0<0:
            cuboid(g,x0,y0,z-.029,left,y1,z,p['边带'])
        if x1>0:
            cuboid(g,right,y0,z-.029,x1,y1,z,p['边带'])
        cuboid(g,left,y0,z-.029,right,y0+.141,z,p['边带'])
        cuboid(g,left,y1-.149,z-.029,right,y1,z,p['边带'])
        a,b=y0+.141,y1-.149
        # Grout almost flush with the terrazzo, including the centre
        # seam where the two halves of the platform meet.
        cuboid(g,left-.001,a,z-.029,right+.001,b,z-.001,p['灰缝'])
        for i in range(2):
            for j in range(2):
                x=left+(right-left)*i/2
                y=a+(b-a)*j/2
                cuboid(g,x+.0007,y+.0007,z-.023,x+(right-left)/2-.0007,y+(b-a)/2-.0007,
                       z,p['米黄水磨石'])
    pad(-WIDTH,0.,END+TREAD,-.173,0.)
    pad(0.,WIDTH,END,-.173,0.)
    cuboid(g,-.004,END+TREAD,-.031,.004,-.173,-.001,p['灰缝'])
    for z in (-RISE,RISE):
        pad(-WIDTH,0.,BACK,START,z)
        pad(0.,WIDTH,BACK,START-(TREAD if z>0 else 0.),z)
        cuboid(g,-.004,BACK,z-.031,.004,START-(TREAD if z>0 else 0.),z-.001,p['灰缝'])
    st.add('梯段','黑边平台和两层廊端',g)
    g=Shape()
    rails=Shape()
    paths=[]
    r=RISE/COUNT
    for s in (1,-1):
        z0=-RISE if s>0 else 0.
        y0=START if s>0 else END
        # Upper nosings project to the east half of the observation
        # window. The old layout put them behind the west brick pier.
        side=-s*.096
        def at(y):
            return z0+(y-y0)*r/TREAD*s
        def top(y):
            return at(y)+.976+r
        c=-s*(WIDTH+.029)*.5
        w=WIDTH-.029
        lo,hi=sorted((c-w/2,c+w/2))
        beam(g,(c,START,at(START)-.126),(c,END,at(END)-.126),
             w,.18,p['抹灰'])
        for j in range(COUNT):
            z=z0+(j+1)*r
            y=y0+(j+.5)*TREAD*s
            # Last treads meet the centre joint at each landing.
            left=0. if j==COUNT-1 and s<0 else lo
            right=0. if j==COUNT-1 and s>0 else hi
            if j==COUNT-1:
                cuboid(g,left,y-TREAD/2,z-.187,right,y+TREAD/2,z-.023,p['抹灰'])
            else:
                cuboid(g,left,y-TREAD/2,z-.206,right,y+TREAD/2,z-.023,p['抹灰'])
            cuboid(g,left+.149,y-TREAD/2,z-.023,right-.149,y+TREAD/2,z,p['米黄水磨石'])
            for x in (left+.0745,right-.0745):
                g.box(x,y,z-.0115,.149,TREAD,.023,p['边带'])
            nose=y-(TREAD*.5-.043)*s
            g.box(c,nose,z+.0005,w-.164,.068,.0011,p['护窗栏'])
            for k in (-2,-1,0,1,2):
                g.box(c,nose+.012*k,z+.00175,w-.169,.004,.0015,p['齿纹'])
            g.box(-s*(WIDTH-.031),y,z+.063,.029,TREAD,.126,p['底座'])
            for delta in (-.071,.071):
                Y=y+delta
                if not START-.135<Y<END+.135:
                    continue
                h=top(Y)-.06
                rails.box(side,Y,(z+h)/2,.021,.021,h-z,p['黑铁'])
                rails.box(side,Y,z+.012,.042,.039,.024,p['护窗栏'])
        a,b=START-.155,END+.143
        for dz in (.255,.51,.771):
            beam(rails,(side,a,top(a)-dz),(side,b,top(b)-dz),.016,.017,p['护窗栏'],(1,0,0))
        for y,z in ((a,-RISE if s>0 else RISE),(b,0.)):
            h=top(y)-.061
            rails.box(side,y,(z+h)*.5,.041,.043,h-z,p['黑铁'])
            rails.box(side,y,z+.014,.066,.071,.028,p['护窗栏'])
        paths.append(((side,a,top(a)),(side,b,top(b))))
    first,last=paths
    z=RISE+.976
    handrail(rails,[(first[0][0],first[0][1]-.089,first[0][2]),first[0],
                    first[1],last[1],last[0],(-WIDTH+.024,START-.155,z)],p['暖木'])
    for j in range(13):
        x=-.066-j*(WIDTH-.124)/12
        rails.box(x,START-.155,RISE+.487,.026,.024,.974,p['黑铁'])
        rails.box(x,START-.155,RISE+.012,.052,.047,.024,p['护窗栏'])
    for dz in (.308,.598):
        rails.box(-(WIDTH-.12)/2,START-.155,RISE+dz,WIDTH+.061,.019,.018,p['护窗栏'])
    st.add('梯段','水磨石梯和防滑条',g)
    st.add('梯段','双跑木扶手和平台保护栏',rails)


def line():
    # Original 125 cross sections. The twelfth riser is crossed at the
    # transition to each platform. Every section gets seven lateral probes.
    for j in range(12):
        yield (-.888,START-1.124+j*.096,-RISE)
    for j in range(COUNT-1):
        for k in (.15,.55,.88):
            yield (-.888,START+(j+k)*TREAD,-RISE+(j+1)*RISE/COUNT)
    for j in range(6):
        yield (-.888,END+.069+j*.109,0.)
    for j in range(22):
        yield (-.888+j*1.776/21,END+.726,0.)
    for j in range(6):
        yield (.888,END+.612-j*.109,0.)
    for j in range(COUNT-1):
        for k in (.15,.55,.88):
            yield (.888,END-(j+k)*TREAD,(j+1)*RISE/COUNT)
    for j in range(13):
        yield (.888,START-.071-j*.085,RISE)


def apply(full):
    p=palette()
    if full:
        activate('31')
        hollow(p)
    st=Study('46  行政楼 · 北面圆窗梯间',KEY,FRAME,full,NOTE)
    windows(st,p)
    enclosure(st,p)
    runs(st,p)
    wall.coping(st,p)
    wall.weather(st,p)
    for (label,f,eye,look,lens),mf in zip(VIEWS,MASTERS):
        st.view(label,f,eye,look,lens,mf)
    info=st.record()
    info['checks']=verify(full)
    return info



def verify(full):
    original=bpy.context.scene
    try:
        room=activate('46')
        check_views(room,KEY,[f[1] for f in VIEWS])
        sc=activate('31') if full else room
        outside={}
        if full:
            check_views(sc,KEY,MASTERS)
            outside=wall.verify(sc)
        obs=nearby(sc,FRAME,(-2.17,-6.98,-2.32),(2.17,.34,6.73))
        bvh=tree(obs,FRAME)
        probes=0
        clear=8.
        last=None
        for i,(x,y,z) in enumerate(line()):
            require(last is None or abs(z-last)<.18,'Broken riser')
            last=z
            for k in range(-3,4):
                q=Vector((x+(0 if 51<=i<73 else k*.097),
                          y+(k*.097 if 51<=i<73 else 0),z+.033))
                hit=bvh.ray_cast(q,(0,0,-1),.055)[0]
                require(hit is not None and abs(hit.z-z)<.004,'Missing landing '+str(q))
                hit=bvh.ray_cast(q,(0,0,1),8.)[0]
                if hit:
                    clear=min(clear,hit.z-z)
                    require(clear>=2.03,'Stair blocked '+str(q)+' / '+str(hit))
                probes+=1
        require(probes==875,'Probe set')
        # The grout reaches both halves of the turning pad. Validate the
        # narrow centre seam separately from the original walking lanes.
        for x,y,z in ((0.,END+.629,0.),(0.,END+TREAD+.035,0.),(.888,BACK+.749,RISE),
                      (-.888,BACK+.894,-RISE),(0.,START-.562,RISE)):
            hit=bvh.ray_cast((x,y,z+.01),(0,0,-1),.021)[0]
            require(hit is not None and abs(hit.z-z)<.004,'Landing joint')
        # No old backing, roof, foliage or supplementary geometry is
        # exempt from the original 36 daylight probes.
        opaque=tree([o for o in obs if o.name not in (KEY+'圆窗玻璃',KEY+'四格上亮和两组推窗')],FRAME)
        def ray(x,z):
            hit=opaque.ray_cast((x,-.712,z),(0,1,0),1.015)[0]
            require(hit is None,'Opaque backing '+str(hit))
        for i in range(20):
            ray(.466*cos(i*tau/20),CIRCLE+.466*sin(i*tau/20))
        for x in (-1.118,-.369,.369,1.118):
            for z in (.55,1.433,2.526,2.975):
                ray(x,z)
        rim=tree([sc.objects[KEY+'圆窗墙与双层止口']],FRAME)
        radius=[]
        for i in range(16):
            hit=rim.ray_cast((0.,-.106,CIRCLE),(cos(i*pi/8),0.,sin(i*pi/8)),.722)
            require(hit[0] is not None and abs(hit[3]-.497)<.0005,'Oculus radius')
            radius.append(hit[3])
        # Short west-facing light, distinct from the north glazing.
        west=tree([o for o in obs if o.name!=KEY+'西侧窄窗及挡板'],FRAME)
        for y in (-.998,-.839,-.691):
            for z in (.752,1.502,2.416,2.896):
                hit=west.ray_cast((-1.288,y,z),(-1,0,0),.828)[0]
                require(hit is None,'West light backing '+str(hit))
        return dict(riser_estimate=[COUNT,COUNT],walk_probes=probes,
                    min_headroom_m=round(clear,3),glazing_probes=36,west_light_probes=12,
                    clear_diameter_m=round(2*min(radius),3),landing_joints=5,**outside)
    finally:
        bpy.context.window.scene=original
