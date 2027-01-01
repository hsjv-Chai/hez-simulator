# SPDX-License-Identifier: GPL-3.0-or-later
"""North-east music hall entrance and upper landing, integrated scene only.

The local X datum is the old wall junction. A second, measured datum is
defined by the left end, the yellow door and the end of the skirting.
+y points into the hall, so facade relief projects towards negative y.
"""

from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from kit import Shape, scene
from survey_parts import (beam, clone, cut_components, on_master, place,
                          require, section, transform)
from gallery_surface import stone
from gallery_fittings import TAG, face, finish

STAIR = '东北侧 · 上行梯及铁栏'
PORTAL = '东北侧 · 高侧窗与双层入口'
OLD_SIGN = '标识 09 · 音乐厅东北门 · 7'
WALL = 'J5·箴华 | 放射墙上部与舞台端封边'
LINING = '29 东北 · 放射墙与五扇窄窗'
SHELL = '31 箴华 · 五扇高侧窗洞口与外饰面'
INNER = TAG+'东北五窗内衬和对应纱帘'
CORNICE = TAG+'放射墙上缘与舞台封边'
OLD_GLASS = TAG+'平台、挑梁与底层门'
TREADS = '校徽墙前上行石阶'
LANDING = '上平台石面与分板'
RAIL = '四道黑扁铁与扶栏落脚'
STONE = '侧梯花岗石包板和地下室气口'
YELLOW = '浅黄门外面与乳白上亮'
LIGHTS = '五条高窗及铝合金横框'
DELTA = 1.665
Z = .88543
GO = .348
RISE = .169
COUNT = 16
NOSE = 8.759
HEAD = NOSE-(COUNT-1)*GO
TOP = Z+COUNT*RISE
OUT = 3.543
SIDE = 3.322
INSIDE = .048
SILL = .242
# x at centre, half width, lower edge, parapet-side head, internal clear
# head below the acoustic ceiling, number of translucent lights.
SLOTS = (
    (2.079,.275,6.251,9.762,8.929,3),
    (4.193,.283,4.028,9.424,8.758,4),
    (6.278,.276,5.087,9.080,8.573,3),
    (8.387,.274,6.147,8.734,8.412,2),
    (10.495,.278,6.980,8.407,8.185,1),
)
# Original openings in the independent exterior. The inside wall is
# displaced along the local axis by 55 mm relative to the outer skin.
OLD = ((2.4854,3.2040,4.5816),(5.1488,5.8675,4.4652),
       (7.6105,8.3292,4.806),(9.9765,10.6951,5.4299),
       (12.4428,13.2304,6.4183))


def frame():
    from lakeside import hall_frame
    return hall_frame() @ Matrix.Translation((DELTA,0.,0.))


def source31(name, expected):
    ob = scene('31').objects[name]
    require(len(ob.data.vertices)==expected,name+' changed')
    return ob


def remap_outer(ob,base):
    # Retain the west wall. Re-cut only the five right-hand reveals and
    # the transom of the yellow door. The cap follows the existing roof.
    require(list(ob.users_scene)==[scene('31')],'Shared outer skin')
    ob.data = ob.data.copy()
    mat = base.inverted()@ob.matrix_world
    inv = mat.inverted()
    for j,v in enumerate(ob.data.vertices):
        if j<160:
            continue
        p = mat@v.co
        x,z = p.x,p.z
        if j>=312:
            # A horizontal trim band used to cross three upper lights.
            if x<1.:
                p.x = 15.607
        else:
            for i,(a,b,bottom) in enumerate(OLD):
                ctr,rad,sill,head,_,_ = SLOTS[i]
                if abs(x-a)<.001 or abs(x-b)<.001:
                    p.x = ctr+DELTA+(-rad if abs(x-a)<.001 else rad)
                    if abs(z-bottom)<.002:
                        p.z = sill
                    if abs(z-7.805)<.002:
                        p.z = head
            if z>8.30 and x<16.:
                p.z = 11.697-.142*p.x
            if 176<=j<184 and z<6.:
                p.z = 6.647
        v.co = inv@p
    ob.data.update()
    ob['HZ2_东北入口'] = '西南侧不动。五条高窗、黄门和外墙转角按东北外梯正反视角调整。'


def adjust_header(ob,base):
    mat = base.inverted()@ob.matrix_world
    inv = mat.inverted()
    for j in (16,19,20,23,74,75,78,79):
        v = ob.data.vertices[j]
        p = mat@v.co
        require(abs(p.x)<.2,'Gable moved')
        # Stop the old backing immediately inside the slope return.
        dx = 15.537
        p.x += dx
        if p.z>10.:
            p.z -= dx*2.41/16.993
        v.co = inv@p
    ob.data.update()
    ob['HZ2_依据'] = '保留背台、另一侧及压顶。斜墙内衬止于东北窗上带的外端。'


def inside_wall(ob,base):
    # Do not remap the independent room in 29 or the event version in 33.
    mat = base.inverted()@ob.matrix_world
    inv = mat.inverted()
    for j,v in enumerate(ob.data.vertices):
        if j>=7528:
            continue
        p = mat@v.co
        x,z = p.x,p.z
        if j<488:
            # Retain the room floor, threshold, latch and hinge elevations.
            # Raise the door head and fanlight, with unscaled mouldings.
            if j>=16 and 5.0<z<6.1:
                p.z += .536+.455*max(0.,min(1.,(z-5.399)/.161))
        elif j<7496:
            for k,(a,b,bottom) in enumerate(OLD):
                centre,half,sill,_,head,_ = SLOTS[k]
                left,right = a+.0554,b+.0554
                u = centre+DELTA
                inside = 488+1400*k
                if inside+24<=j<inside+1400:
                    p.x = u+(x-(left+right)*.5)*(2*half)/(right-left)
                    p.z = sill+(z-bottom)*(head-sill)/(7.8051-bottom)
                    break
                if abs(x-left)<.002 or abs(x-right)<.002:
                    p.x = u+(-half if abs(x-left)<.002 else half)
                    if abs(z-bottom)<.003:
                        p.z = sill
                    if abs(z-7.805)<.003:
                        p.z = head
                    break
        else:
            # Move just the reveals' inner dividers, leaving the acoustic
            # panels, floor, rear fixtures and stage finish where they are.
            k = (j-7496)//8
            oldcentre = (OLD[k][1]+OLD[k+1][0])*.5+.0554
            p.x += (SLOTS[k][0]+SLOTS[k+1][0])*.5+DELTA-oldcentre
        v.co = inv@p
    ob.data.update()
    ob['HZ2_依据'] = '室内原布帘及洞口随外窗横移。吊顶以内的上缘受原净高限制。内侧门槛仍在观众厅原标高。'


def fork_lining():
    from lakeside import hall_frame
    base = hall_frame()
    src = source31(LINING,8824)
    require(all(src==scene(s).objects[LINING] for s in ('29','33')),'Check side lining source')
    copied = clone(LINING,INNER)
    inside_wall(copied,base)
    # The outer walls and the room live in different collection trees.
    on_master({LINING:copied},source_scene='29')
    return copied


def cantilever(ob,base):
    mat = base.inverted()@ob.matrix_world
    inv = mat.inverted()
    for j,v in enumerate(ob.data.vertices):
        if j<184:
            continue
        p = mat@v.co
        x,y,z = p
        if j<200:
            cap = j>=192
            p.y = -OUT+(.018 if not cap else 0.) if y<-1. else .02
            if x>2.:
                p.x = DELTA+HEAD
            else:
                p.x = DELTA+(-.119 if y<-1. else -1.033)+(.012 if not cap else 0.)
            p.z = (TOP if z>3.44 else TOP-.054) if cap else (TOP-.053 if z>3.3 else 2.988)
        elif j<264:
            p.x += DELTA+.073-.4335
            p.y -= 3.174-1.8445
            if z>2.:
                p.z = 3.012
        else:
            p.x = DELTA+(-.039 if x<1. else HEAD+.015)
            p.y = -OUT if y<-1 else .10
            p.z = SILL if z>.15 else .034
        v.co = inv@p
    # Keep the ground door. Remove only the old exterior sills and the
    # applied stripe across the transom; the new sash has its own sills.
    cut_components(ob,range(48),272)
    ob['HZ2_依据'] = '板底、门口圆柱和地面门均保留。柱径、挑梁厚度与底层内沿估计。'


def originals():
    from lakeside import hall_frame
    base = hall_frame()
    remap_outer(source31(SHELL,320),base)
    source31(WALL,104)
    source31(PORTAL,272)
    source31(OLD_SIGN,82)
    backing = clone(WALL,CORNICE)
    adjust_header(backing,base)
    hood = clone(PORTAL,OLD_GLASS)
    cantilever(hood,base)
    return {WALL:backing,PORTAL:hood,OLD_SIGN:None}


def granite():
    return stone('台基芝麻灰·上行梯',(.403,.313,.251),1.89,.152,.0014)


def steps(put):
    # The last rise meets the cantilever exactly. No hidden seventeenth
    # tread and no fill across the ground-floor door under the landing.
    g = Shape()
    bed = stone('踏步水泥衬底',(.134,.106,.082),.66,.27,.0017)
    nose = stone('压顶米石·音乐厅',(.485,.416,.348),1.91,.158,.00092)
    riser = stone('台基芝麻灰·立板',(.391,.318,.267),1.55,.216,.00126)
    dirt = stone('石梯滴水线',(.112,.095,.065),.75,.223,.0017)
    black = finish('踏脚黑石',(.049,.043,.035),.82)
    a,b = .035,SIDE+.003
    for i in range(COUNT):
        x,h = NOSE-i*GO,Z+(i+1)*RISE
        depth = GO+.033 if i<COUNT-1 else .071
        face(g,[(x-.009,h-.041),(x-.009,.032),
                (x-depth,.032),(x-depth,h-.041)],a,b,bed)
        for v,w in ((a,1.659),(1.662,b)):
            face(g,[(x+.001,h-.028),(x-.006,h-.037),(x-depth,h-.037),
                    (x-depth,h),(x-.006,h),(x-.001,h-.004)],v,w,nose)
            face(g,[(x-.016,h-RISE+.002),(x-.016,h-.037),
                    (x-.009,h-.037),(x-.009,h-RISE+.002)],v,w,riser)
            # Slightly darker drip line under the projecting lip.
            g.box(x-.0088,-(v+w)*.5,h-.046,.0028,w-v,.013,dirt)
    g.box(NOSE-.006,-(a+b)*.5,Z+.027,.022,b-a,.052,black)
    obj = put('上行外梯',TREADS,g,'近墙可连续数出下九级。余级由上平台、石脚坡度及栏杆折角推算。')
    obj['复原升高数'] = COUNT
    obj['直接可见级数'] = 9
    obj['推定踏级'] = (GO,RISE)
    h = Shape()
    # Pressure joints and capping on the triangular return to the brick face.
    tile = stone('台基芝麻灰·平台',(.425,.357,.279),1.68,.23,.0012)
    span = HEAD-.073
    def left(v):
        return -1.033+.914*(v+.02)/(OUT+.02)
    for j in range(4):
        v1,v2 = .023+j*.871,.023+(j+1)*.871-.004
        v1,v2 = (v1,v2 if j!=3 else OUT-.012)
        for k in range(5):
            def p(v,c):
                x = left(v)
                return (x+(span-x)*c,-v)
            poly = [p(v1,k/5+.001),p(v1,(k+1)/5),p(v2,(k+1)/5),p(v2,k/5+.001)]
            section(h,poly,TOP-.021,TOP+.002,tile)
    # Short dark joints at the face of the cantilever fascia.
    for x in (-.094,.779,1.678,2.584,HEAD-.009):
        h.box(x,-OUT+.015,TOP-.304,.005,.012,.46,bed)
    # Final return to the hall, preserving the lower inside threshold.
    h.box(-.074,-.026,TOP-.011,1.163,.118,.042,nose)
    put('上行外梯',LANDING,h,'石阶与上平台齐平。黄门外侧高于观众厅门槛，室内最后一处高差待核。')


def cheek(put):
    g = Shape()
    slab = granite()
    cap = stone('压顶米石·侧墙压线',(.384,.3,.247),.83,.2,.0011)
    grout = stone('上行梯墙身分仓',(.156,.128,.103),.72,.2,.0012)
    tint = finish('通风孔暗底',(.009,.009,.012),.91)
    grill = finish('侧梯通风黑方管',(.049,.052,.058),.524,.41)
    # One granite cheek, with the tape at the lower end returning to the
    # first nose. Cuts in three courses are perpendicular to the rake.
    right = 8.696
    top0 = 1.201
    left = HEAD-.025
    knee = 3.779
    def top(x):
        return TOP-(TOP-top0)*max(0.,(x-knee)/(right-knee))
    outline = [(left,.029),(right,.029),(right,top0),(knee,TOP),(left,TOP)]
    face(g,outline,SIDE+.005,OUT-.021,grout)
    for k,(l,r) in enumerate(zip((left,knee,4.774,5.757,6.736,7.71),
                                 (knee,4.774,5.757,6.736,7.71,right))):
        def point(s,h):
            bend = .003 if s<=knee or s>=right else .354*min(.632,h)
            return s-bend,top(s)-h
        a,b = l+.002,r-.002
        pts = [(a,top(a)),(b,top(b)),point(b,.584),point(a,.584)]
        face(g,pts,SIDE,OUT,slab)
        face(g,[(a,top(a)-.024),(b,top(b)-.024),(b,top(b)+.008),(a,top(a)+.008)],
             SIDE-.004,OUT+.006,cap)
        for j in range(3):
            # A two-row base and a thin bottom bed extend behind the plaza.
            def floor(x,n):
                X,h = point(x,.584)
                q = max(.025,h-.728*n)
                return (X,q)
            u,v = floor(a,j),floor(b,j)
            w,t = floor(b,j+1),floor(a,j+1)
            if u[1]-t[1]<.002 and v[1]-w[1]<.002:
                continue
            poly = [(u[0],u[1]-.004),(v[0],v[1]-.004),w,t]
            if v==w:
                poly = [poly[0],w,t]
            if u==t:
                poly = [u,poly[1],w]
            face(g,poly,OUT-.027,OUT-.002,slab)
    # Foot return and the undercroft wall visible beyond the round pier.
    g.box(right-.009,-(OUT+SIDE)*.5,1.007,.018,OUT-SIDE-.009,.38,cap)
    g.box(HEAD-.043,-1.752,1.588,.146,3.491,2.982,slab)
    for j in range(1,5):
        g.box(HEAD-.117,-1.769,.233+j*.636,.004,3.49,.004,grout)
    for v in (.19,1.012,1.857,2.689,3.47):
        g.box(HEAD-.117,-v,1.588,.004,.004,2.78,grout)
    x = HEAD-.129
    g.box(x,-2.633,.896,.018,.873,.544,tint)
    for j in range(9):
        beam(g,(x-.017,-3.059,.643+.0612*j),(x-.017,-2.207,.643+.0612*j),
             .038,.026,grill)
    for v in (2.192,2.638,3.075):
        g.box(x-.024,-v,.899,.034,.021,.553,grill)
    for z in (.62,1.168):
        g.box(x-.02,-2.636,z,.044,.9,.023,grill)
    obj = put('上行外梯',STONE,g,'斜墙外侧为有分格的浅色石板。平台下方靠近转折处有深色百叶口，方管间距估计。')
    obj['石栏板厚度估计'] = OUT-SIDE


def ironwork(put):
    g = Shape()
    steel = finish('校徽墙铁栏',(.027,.023,.029),.39,.66)
    weld = finish('焊斑',(.069,.059,.047),.471,.41)
    black = finish('基座漆',(.019,.017,.023),.73,.4)
    cap = finish('扶手磨光面',(.056,.05,.045),.298,.55)
    h = 1.105
    y = -3.432
    top = TOP+h
    support = [(x,y,TOP+.014) for x in (-.079,.969,2.097,3.293)]
    for x in (4.351,5.421,6.463,7.505,8.551):
        z = TOP-(TOP-1.201)*(x-3.779)/(8.696-3.779)
        support.append((x,y,z-.009))
    def height(x):
        return top if x<=3.585 else top-.48285*(x-3.585)
    corner = (-.079,y,top)
    mid = (-.961,-.077,top-.027)
    rim = [mid,corner,(3.585,y,top),(8.551,y,height(8.551)),(8.725,y,height(8.551))]
    for s in (1.1,2.27):
        p = Vector(mid).lerp(Vector(corner),s/3.38)
        support.append((p.x,p.y,TOP-.007))
    for x,v,z in support:
        H = height(x) if v<y+.01 else top-.027*(v-y)/(-.077-y)
        g.box(x,v,(H+z)*.5,.037,.034,H-z,steel)
        g.box(x,v,z+.007,.113,.092,.024,black)
        for d in (-1,1):
            g.rod((x+d*.039,v,z+.012),(x+d*.039,v,z+.026),.007,weld,6)
    for n,s in enumerate((.0,.248,.531,.814)):
        # Flat top cap and three thinner transverse rails. The short end
        # section belongs to the handrail only.
        for j,(a,b) in enumerate(zip(rim,rim[1:])):
            if j==3 and n:
                continue
            lo,hi = Vector(a),Vector(b)
            lo.z -= s
            hi.z -= s
            ax = (hi-lo).normalized()
            beam(g,lo-ax*.009,hi+ax*.009,.061 if not n else .027,
                 .048 if not n else .029,steel)
            if not n:
                beam(g,lo+Vector((0.,0.,.024)),hi+Vector((0.,0.,.024)),.051,.003,cap)
        p,q = mid[0],mid[2]-s
        g.box(p,-.043,q,.089,.063,.107,steel)
    obj = put('上行外梯',RAIL,g,'四道深色扁铁在平台水平转折，扶手在起步端向前短伸，底部支座估计。')
    obj['栏杆水平道数'] = 4


def openings(put):
    from survey_parts import grain
    g = Shape()
    ochre = finish('音乐厅外门浅黄',(.539,.418,.192),.51,.11)
    lip = finish('浅黄喷涂门边',(.372,.273,.135),.39,.29)
    liner = finish('夹缝深铝',(.079,.067,.057),.64,.24)
    silver = finish('磨亮门把',(.461,.448,.421),.239,.77)
    rubber = finish('铝框衬线',(.034,.031,.033),.78,.05)
    aluminium = finish('银灰上亮框',(.514,.503,.473),.371,.437)
    milk = finish('侧窗磨砂玻璃',(.387,.436,.439),.291,.14,1.,.037)
    grain(ochre,scale=142,depth=.00021,strength=.12,stretch=(1.4,1.,.76))
    grain(milk,scale=112,depth=.0001,strength=.1)
    def rect(g,x,width,v,th,z,height,m):
        for side in (-1,1):
            g.box(x+side*(width-.001)*.5,-v,z,th,.027,height+.001,m)
            g.box(x,-v,z+side*(height-.001)*.5,width-th,.027,th,m)
    x = -.073
    z = (TOP+5.89)*.5
    g.box(x,-.011,z,1.228,.049,5.89-TOP,liner)
    g.box(x,-.037,z+.008,1.107,.033,5.89-TOP-.046,ochre)
    rect(g,x,1.166,.043,.04,z,5.875-TOP,lip)
    # Butt hinges on the left, a very short lever on the right.
    for h in (TOP+.21,TOP+.914,5.659):
        g.rod((x-.55,-.065,h-.038),(x-.55,-.065,h+.038),.0125,silver,10)
    for h in (4.522,4.636):
        g.rod((x+.461,-.044,h),(x+.461,-.079,h),.026,silver,16)
        g.rod((x+.461,-.081,h),(x+.461,-.073,h),.013,rubber,12)
    g.rod((x+.461,-.078,4.522),(x+.461,-.131,4.522),.015,silver,12)
    g.rod((x+.462,-.131,4.522),(x+.265,-.131,4.522),.012,silver,12)
    g.box(x,-.004,6.263,1.194,.015,.732,liner)
    g.box(x,-.014,6.257,1.121,.011,.644,milk)
    rect(g,x,1.151,.019,.033,6.267,.685,aluminium)
    rect(g,x,1.109,.025,.006,6.259,.642,rubber)
    # Close the inner shadow gaps without replacing the old room door.
    for s in (-1,1):
        g.box(x+s*.610,.043,(TOP+6.644)*.5,.071,.133,6.644-TOP+.014,liner)
    put('上行外梯',YELLOW,g,'上平台左端一扇浅黄门，左铰右把，独立乳白上亮。内侧原门槛和座席不动。')
    g = Shape()
    for x,w,lo,hi,inner,lights in SLOTS:
        height = hi-lo
        mid = .5*(lo+hi)
        # An independent reveal around each opening, with a darker inner
        # return, a metal sill, stepped frames and thin glazing gaskets.
        for dx in (-1.,1.):
            g.box(x+dx*(w-.006),.043,mid,.024,.128,height+.002,liner)
        for z in (lo+.01,hi-.01):
            g.box(x,.044,z,2*w-.002,.128,.021,liner)
        g.box(x,.042,lo-.007,2*w+.031,.212,.046,aluminium)
        rect(g,x,2*w-.041,-.032,.039,mid,height-.045,aluminium)
        # Each row has its own panel and a tiny change in reflectance.
        for j in range(lights):
            h = (height-.034)/lights
            z = lo+.018+(j+.5)*h
            if j:
                g.box(x,.027,z-h*.5,2*w-.065,.084,.058,aluminium)
            rect(g,x,2*w-.089,-.037,.008,z,h-.085,rubber)
            g.box(x,.061,z,2*w-.068,.014,h-.044,milk)
        # Light-tight lintel above the suspended room ceiling. This is an
        # opaque return, not a hole cut through the existing roof.
        g.box(x,.108,(inner+hi)*.5,w*2-.033,.042,hi-inner+.009,liner)
    ob = put('上行外梯',LIGHTS,g,'可见分格依次为三、四、三、二、一。第一扇顶部受画边限制。上缘沿屋面坡向估计。')
    ob['明窗分格'] = [slot[-1] for slot in SLOTS]


def install(st):
    from lakeside import writer
    put = writer(st,frame())
    steps(put)
    cheek(put)
    ironwork(put)
    openings(put)


def path(v=.988):
    mat = frame()
    def at(x,y,z):
        return tuple(mat@Vector((x,-y,z)))
    coords = [at(9.292,v,Z),at(NOSE+.173,v,Z)]
    coords += [at(NOSE-(i+.5)*GO,v,Z+(i+1)*RISE) for i in range(COUNT)]
    coords.extend((at(2.221,v,TOP),at(.615,v,TOP),at(.151,.684,TOP)))
    return coords


def verify():
    sc = scene('31')
    require(all(n not in sc.objects and n in scene('01').objects
                for n in (PORTAL,STAIR,WALL,OLD_SIGN)),'Shared entrance changed')
    require(LINING not in sc.objects and LINING in scene('29').objects
            and LINING in scene('33').objects,'Room surface isolation')
    require(len(sc.objects[INNER].data.vertices)==8824 and
            len(sc.objects[CORNICE].data.vertices)==104 and
            len(sc.objects[OLD_GLASS].data.vertices)==224,'Entrance parts')
    require(len(scene('01').objects[PORTAL].data.vertices)==272 and
            len(scene('01').objects[WALL].data.vertices)==104 and
            len(scene('29').objects[LINING].data.vertices)==8824,'Source counts')
    M = frame().inverted()
    def bvh(key):
        ob = sc.objects[key]
        mx = M@ob.matrix_world
        return BVHTree.FromPolygons([mx@v.co for v in ob.data.vertices],
                                    [tuple(p.vertices) for p in ob.data.polygons])
    nosing = bvh(TAG+TREADS)
    deck = bvh(TAG+LANDING)
    hits = 0
    for v in (.27,.962,1.389,1.89,2.47,3.056):
        for k in range(COUNT):
            x = NOSE-k*GO-.038
            p = nosing.ray_cast((x,-v,4.),(0.,0.,-1.))[0]
            require(p is not None and abs(p.z-(Z+(k+1)*RISE))<.00008,'External tread')
            hits += 1
        foot = deck.ray_cast((1.634,-v,4.),(0.,0.,-1.))[0]
        require(foot is not None and abs(foot.z-TOP)<.003,'Upper landing')
    frame_wall = bvh(SHELL)
    inner = bvh(INNER)
    glass = bvh(TAG+LIGHTS)
    for x,r,low,high,c,n in SLOTS:
        for dx in (-.126,.09):
            z = low+.229
            eye = (x+dx,-.405,z)
            ray = (0.,1.,0.)
            require(frame_wall.ray_cast(eye,ray,.475)[0] is None,'Sealed outer light')
            require(glass.ray_cast(eye,ray,.49)[0] is not None,'Missing pane')
            require(inner.ray_cast(eye,ray,.52)[0] is None,'Inner lintel crossed pane')
        for side in (-1,1):
            require(frame_wall.ray_cast((x+side*(r+.087),-.405,low+.095),
                                         (0.,1.,0.),.478)[0] is not None,'Missing side reveal')
    require(list(sc.objects[TAG+LIGHTS]['明窗分格'])==[3,4,3,2,1],'Window division')
    require(sc.objects[TAG+RAIL]['栏杆水平道数']==4 and
            sc.objects[TAG+TREADS]['复原升高数']==COUNT,'Upper access')
    return dict(rises=COUNT,observed=9,going=GO,rise=RISE,probes=hits,
                landing=round(TOP,5),windows=len(SLOTS),panes=sum(s[-1] for s in SLOTS))
