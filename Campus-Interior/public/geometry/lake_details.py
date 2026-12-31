# SPDX-License-Identifier: GPL-3.0-or-later
"""Measured relationships of the gallery end and garden behind it.

Distances follow the existing deck, wall and lake meshes in metres. The curve
and junction are taken from the surveyed model. Sign dimensions, the boardwalk
bends, materials and planting are estimates. No photographs are embedded.
"""
from bisect import bisect_right
from math import atan2, cos, pi, sin, sqrt, tau
from random import Random

from kit import Shape, Vector, bpy, d, material, scene, trim

_DECK = '弧廊 · 台基与顶板'
_WALL = '五开间砖柱 · 主体凹进'
_PREFIX = 'J1·湖廊东端 | '
_WALK = 'J1·竹院 | '
_RED = '横幅 17 · 竺可桢长廊 · 可见段'
_WHITE = '横幅 17 · 湖畔红幅白字'
_TRAIL = '旧路衔接 · 石板路边界'
_START = 6.996
_PITCH = 1.258
_PLATE = .244
_BOARD_Z = 4.640
_FIRST = .833
_GAP = .454
_FOOT = .1915


def _point(obj, i):
    return obj.matrix_world @ obj.data.vertices[i].co


def _record(obj, brief):
    obj['HZ2_来源'] = '现况场景 | 多视点形制交叉核对'
    obj['复原依据'] = brief
    return obj.name


def _finish(shape, name, source, note):
    total = len(shape.verts)
    mid = tuple(sum(v[k] for v in shape.verts)/total for k in range(3))
    return _record(shape.finish(name, source, mid), note)


def _frame(start, axis):
    """Right-handed frame. v is positive toward the inside of the building."""
    ux, uy = axis[:2]
    return lambda u, v, z: (start[0]+u*ux-v*uy, start[1]+u*uy+v*ux, z)


def _convert(shape, frame):
    shape.verts = [frame(*point) for point in shape.verts]
    return shape


def _glyph(shape, key, width, height, depth, surface, finish):
    """The artwork is a static outline, in a 956-unit rectangle at its centre."""
    for loops, points, triangles in _ART[key]:
        size = len(points)
        verts = [surface(x*width/956, y*height/956, z)
                 for z in (0.,depth) for x,y in points]
        faces = [tuple(reversed(t)) for t in triangles]
        faces.extend(tuple(v+size for v in t) for t in triangles)
        first = 0
        for count in loops:
            for j in range(count):
                a, b = first+j, first+(j+1)%count
                faces.append((a,b,b+size,a+size))
            first += count
        shape.solid(verts, faces, finish)


class _Arc:
    """The front top edge of the curved parapet, not a fitted circle."""
    def __init__(self, deck):
        points = [_point(deck,j) for j in range(2388,2488)]
        if not all(abs(p.z-5.08605)<.0001 for p in points):
            raise RuntimeError('长廊檐口标高已变')
        self.back = (points[-1]-points[-2]).normalized()
        self.points = points[:-1]
        self.normals = []
        self.station = [0.]
        prev = None
        for a,b in zip(self.points,self.points[1:]):
            self.station.append(self.station[-1]+(b-a).length)
            right = Vector((b.y-a.y,a.x-b.x,0.)).normalized()
            self.normals.append(right if prev is None else (prev+right).normalized())
            prev = right
        self.normals.append(right)
        self.length = self.station[-1]
        self.end = _frame(self.points[-1], self.back)
        if not (41.48<self.length<41.50 and abs(self.back.x-.92456)<.001):
            raise RuntimeError('长廊弧线已变')

    def at(self, distance):
        i = min(max(bisect_right(self.station,distance)-1,0),len(self.station)-2)
        t = (distance-self.station[i])/(self.station[i+1]-self.station[i])
        xy = self.points[i].lerp(self.points[i+1],t)
        normal = self.normals[i].lerp(self.normals[i+1],t).normalized()
        return xy,normal

    def pos(self, distance, offset, z):
        p,n = self.at(distance)
        return (p.x+offset*n.x, p.y+offset*n.y,z)

    def course(self, shape, start, stop, outer, inner, low, high, mat):
        samples = [start]+[p for p in self.station if start+.0001<p<stop-.0001]+[stop]
        verts = [self.pos(x,v,z) for x in samples
                 for v,z in ((outer,low),(inner,low),(inner,high),(outer,high))]
        count = len(verts)
        faces = [(3,2,1,0),tuple(range(count-4,count))]
        for j in range(0,count-4,4):
            for k in range(4):
                a,b = j+k, j+(k+1)%4
                faces.append((a,b,b+4,a+4))
        shape.solid(verts,faces,mat)


def _end(arc, source, wall):
    """Trim the exposed short concrete return only, retaining the deck below."""
    if len(source.data.vertices)!=11056 or abs(_point(source,11026).y-111.776)>.001:
        raise RuntimeError('长廊接缝已有修改，请先核对')
    old = source.data
    old.use_fake_user = True
    source['调整前网格'] = old.name
    # The unlabelled roof had a short projecting return and a raised lip over
    # the first two plaques. Retain its infill at the brick junction, behind
    # the end plane. The floor, piers, rail and adjoining canopy remain intact.
    removed = trim(source, lambda p,i: i>=11024)
    assert removed==32
    inv = source.matrix_world.inverted_safe()
    for base in (10932,10940,10948,10956):
        for i,(x,y) in enumerate(((.472,.153),(1.115,.162))):
            z = _point(source,base+i).z
            source.data.vertices[base+i].co = inv @ Vector(arc.end(x,y,z))
    source.data.update()
    source.data.name = _PREFIX+'廊顶贴接端梁'
    fascia, plaques = Shape(), Shape()
    stucco = material(_PREFIX+'浅暖色水刷石',(.552,.526,.471),.81)
    seam = material(_PREFIX+'石缝',(.074,.067,.062),.88)
    cap = material(_PREFIX+'花岗岩压顶',(.318,.302,.265),.77)
    bronze = material(_PREFIX+'深褐覆铜',(.119,.079,.051),.48,.61)
    shadow = material(_PREFIX+'牌底',(.044,.040,.034),.69,.29)
    gold = material(_PREFIX+'金漆',(.897,.681,.171),.40,.42)
    # The end is cut obliquely by the existing western face.
    stop = (_point(wall,0).x-arc.points[-1].x)/arc.back.x
    if not 3.30<stop<3.35:
        raise RuntimeError('廊端砖墙已移动')
    def panel(lo,hi,bottom,top,front,rear,mat):
        verts = []
        for z in (bottom,top):
            for u,v in ((lo,front),(hi,front),(hi,rear),(lo,rear)):
                end = u if u<stop-.002 else u+v*arc.back.y/arc.back.x
                verts.append((end,v,z))
        fascia.shell(verts[:4],verts[4:],mat)
    # Two recessed horizontal joints and four vertical cuts appear in both views.
    panel(-.031,stop,4.140,5.105,-.013,.106,seam)
    for a,b in ((4.140,4.462),(4.479,4.621),(4.656,5.106)):
        limits = [-.031,.720,1.394,2.051,2.686,stop]
        for j,(u,v) in enumerate(zip(limits,limits[1:])):
            panel(u+(.003 if j else 0.),v-(.003 if j<4 else 0.),a,b,-.04,.0,stucco)
    panel(-.073,stop,5.096,5.225,-.098,.198,cap)
    panel(-.038,stop,5.086,5.099,-.058,.105,seam)
    for j in range(5):
        x = _FIRST+j*_GAP
        plaques.box(x,-.049,_BOARD_Z,_PLATE-.009,.023,_PLATE-.009,shadow)
        plaques.box(x,-.064,_BOARD_Z,_PLATE,.012,_PLATE,bronze)
    names = [_record(source,'端部两向近照显示平直题名梁。退回遮住首牌的短挑檐，原台基及圆柱不动。'),
             _finish(_convert(fascia,arc.end),_PREFIX+'端梁双槽与分缝',source,
                     '东南尽端接砖墙，双水平凹槽、四道竖缝和挑出的石压顶按牌宽估计。'),
             _finish(_convert(plaques,arc.end),_PREFIX+'五面独立深色方牌',source,
                     '每字一块方牌，板厚、角度和间距按可见边与既有梁宽拟合。')]
    for j,letter in enumerate('竺可桢长廊'):
        x = _FIRST+j*_GAP
        glyph = Shape()
        _glyph(glyph,letter,(.186,.176,.193,.197,.183)[j],.199,.0042,
               lambda u,z,t: arc.end(x+u,-.0696-t,_BOARD_Z+z),gold)
        names.append(_finish(glyph,_PREFIX+'题字 · '+letter,source,
                             '金色题字形制可见。字形采用开源书写体近似，保留独立编辑。'))
    return dict(objects=names,width_m=round(stop,4),removed_lip_vertices=removed,
                original=old.name,adjusted_roof_vertices=8,plaques=5,
                plaque_side_m=_PLATE,pitch_m=_GAP,letter_height_m=.199,
                centre_z_m=_BOARD_Z)


def _window(wall):
    # This face belongs to a solid model. The shallow exterior insert leaves
    # all adjacent interior models and their possible openings untouched.
    if abs(_point(wall,200).x+39.659)>.001:
        raise RuntimeError('连楼端墙已变化')
    frame = _frame((_point(wall,200).x,116.61),(0.,-1.))
    glass = material(_PREFIX+'窗后阴影',(.026,.045,.065),.29,.11)
    frame_mat = material(_PREFIX+'旧铝框',(.246,.279,.292),.44,.43)
    bars = material(_PREFIX+'外窗不锈钢',(.397,.451,.468),.34,.64)
    concrete = material(_PREFIX+'浅石窗台',(.317,.285,.249),.81)
    g = Shape()
    g.box(0,-.005,5.939,1.976,.018,1.455,glass)
    for u in (-.972,-.325,.325,.972):
        g.box(u,-.029,5.939,.043,.055,1.45,frame_mat)
    for z in (5.224,5.954,6.644):
        g.box(0,-.029,z,1.981,.055,.045,frame_mat)
    g.box(0,-.069,5.178,2.086,.146,.071,concrete)
    for u in (-.993,.993):
        g.box(u,-.071,5.939,.032,.152,1.471,frame_mat)
    for z in (5.221,5.563,5.941,6.324,6.652):
        g.box(0,-.122,z,1.994,.025,.027,bars)
    for j in range(15):
        u = (j-7)*.124
        g.rod((u,-.139,5.215),(u,-.139,6.658),.0088,bars,8)
    obj = _finish(_convert(g,frame),_PREFIX+'端墙单窗与竖向护网',wall,
                  '题名后面一扇外窗有竖向护网。窗宽、位置按两向透视估计，只建外层，不推及楼内。')
    return dict(objects=[obj],width_m=1.98,top_z_m=6.674,bars=15)


def _banner(arc, plate, letters, deck):
    # Preserve the first part of the existing artwork. Its old spacing would
    # have put the final characters beyond the end of the roof. Distribute
    # centres evenly across the observed 27 positions, retaining the emblem.
    if len(plate.data.vertices)!=2436 or len(letters.data.vertices)!=7590:
        raise RuntimeError('原横幅已变化')
    old = letters.data
    old.use_fake_user = True
    carrier = _point(plate,808)
    i = next(k for k,p in enumerate(arc.points) if p.x>carrier.x)-1
    direction = (arc.points[i+1]-arc.points[i]).normalized()
    start = arc.station[i]+(carrier-arc.points[i]).dot(direction)
    if not 26.315<start<26.335:
        raise RuntimeError('原横幅终点已变化')
    low, high = _point(plate,0).z, _point(plate,1).z
    face = Shape()
    clay = material(_PREFIX+'浅灰挑檐',(.369,.348,.326),.82)
    silver = material(_PREFIX+'横幅下压条',(.262,.258,.215),.57,.24)
    arc.course(face,start-.002,arc.length+.040,.0324,-.0046,low,high,plate.data.materials[0])
    for z in (4.1409,5.11487):
        arc.course(face,start-.002,arc.length+.040,.0341,.0317,z,z+.03604,plate.data.materials[1])
    arc.course(face,.168,arc.length+.072,.074,-.187,5.152,5.223,clay)
    arc.course(face,.168,arc.length+.04,.040,-.196,4.105,4.1334,silver)
    # Station coordinates are measured along the existing chord chain. Search
    # only the nearest adjoining spans. No flattened bitmap is used.
    def measure(xy):
        p = Vector((xy.x,xy.y))
        k = min(range(len(arc.points)),key=lambda j:(p-arc.points[j].to_2d()).length_squared)
        closest = None
        for j in range(max(k-1,0),min(k+1,len(arc.points)-1)):
            a = arc.points[j].to_2d()
            v = arc.points[j+1].to_2d()-a
            t = max(0.,min(v.length,(p-a).dot(v.normalized())))
            best = ((p-a-v.normalized()*t).length,arc.station[j]+t)
            closest = min(best,closest) if closest else best
        return closest
    stations = [measure(_point(letters,j)) for j in range(len(old.vertices))]
    intervals = []
    for s in sorted(x for r,x in stations):
        if not intervals or s-intervals[-1][1]>.4:
            intervals.append([s,s])
        else:
            intervals[-1][1] = s
    if len(intervals)!=14:
        raise RuntimeError('原横幅的字距或文字已变')
    centres = [(u+v)/2 for u,v in intervals]
    letters.data = old.copy()
    letters.data.name = _PREFIX+'原字按通幅等距复排'
    letters['调整前网格'] = old.name
    inv = letters.matrix_world.inverted_safe()
    for v,(dist,s) in zip(letters.data.vertices,stations):
        j = min(range(14),key=lambda j:abs(s-centres[j]))
        target = _START+_PITCH*j+(s-centres[j])-(.185 if j==12 else 0.)
        z = (letters.matrix_world@v.co).z
        # Original faces have a shallow relief, with a common lower surface.
        v.co = inv@Vector(arc.pos(target,.041 if dist>.0362 else .029,z))
    letters.data.update()
    more = Shape()
    for j,key in enumerate('求卓越、引领未来的时代青年',14):
        sep = key=='、'
        mid = (low+high)/2-(.216 if sep else 0.)
        size = (.265,.253) if sep else (.861,.766)
        _glyph(more,key,*size,.012,
               lambda x,z,t:arc.pos(_START+_PITCH*j+x,.029+t,mid+z),letters.data.materials[0])
    names = [_record(letters,'全弧俯视可辨横幅的起止与字位。保留原校徽和前半段白字，字距随弧长调整。白字底面压入幅面。'),
             _finish(face,_PREFIX+'红幅续段与上盖下沿',deck,
                     '红幅在湖侧延续至廊名。朱红底、上下封边和檐口随原顶板曲线放样。'),
             _finish(more,_PREFIX+'后半段白字',deck,
                     '全幅俯视、湖畔侧视、廊端近照互证后十三格。字形按原有白字近似。')]
    return dict(objects=names,original=old.name,retained=14,added=13,
                pitch_m=_PITCH,ending_margin_m=round(arc.length-(_START+26*_PITCH),4),
                extension_m=round(arc.length-start,4),arc_m=round(arc.length,4))

# Courtyard plan. Both paved limits are inherited. Only the observed bend
# pattern is modelled, with the lengths fit to the open strip behind the seats.
_ROUTE = ((-31.82,127.2994),(-31.82,130.30),(-34.51,130.30),
          (-38.06,133.85),(-38.06,136.95),(-35.73,139.28),(-34.0796,139.28))
_LANES = 10
_BOARD_PITCH = .129
_WIDTH = _LANES*_BOARD_PITCH
_FRONT = (-34.11,134.23)


def _deck():
    ref = bpy.data.objects[_DECK]
    path = bpy.data.objects[_TRAIL]
    if abs(_point(path,6847).x-_ROUTE[-1][0])>.009:
        raise RuntimeError('原有石板路端部已变')
    colors = [material(_WALK+'浸油板 '+str(k+1),rgb,.735) for k,rgb in enumerate(
        ((.136,.110,.084),(.174,.146,.115),(.113,.087,.067),(.141,.111,.088),
         (.164,.131,.099),(.124,.107,.080)))]
    support = material(_WALK+'深色木龙骨',(.052,.041,.031),.839)
    metal = material(_WALK+'沉头螺钉',(.36,.37,.355),.423,.45)
    deck, base, bolts = Shape(),Shape(),Shape()
    path = [Vector(q) for q in _ROUTE]
    axes = [(b-a).normalized() for a,b in zip(path,path[1:])]
    rng = Random(613)
    total = 0.
    count = 0
    def point(p,h):
        return (p.x,p.y,h)
    def prism(g, pts, level, thickness, mat):
        g.shell([point(p,level(p)-thickness) for p in pts],
                [point(p,level(p)) for p in pts], mat)
    for j,(a,b) in enumerate(zip(path,path[1:])):
        axis = axes[j]
        w = Vector((-axis.y,axis.x))
        length = (b-a).length
        total += length
        def height(p):
            return .06589+(_FOOT-.06589)*min(1.,(p-a).dot(axis)/2.32) if j==0 else _FOOT
        # Mitre each longitudinal strip at the angle bisector. The first
        # corner has a square butt, visible from the adjacent paved floor.
        def end(d,left):
            k = j-1 if left else j+1
            s = 0 if left else length
            if j==0 and not left:
                return length+_WIDTH*.5
            if j==1 and left:
                return _WIDTH*.5
            if 0<=k<len(axes):
                m = axis+axes[k]
                s -= d*w.dot(m)/axis.dot(m)
            return s
        n = max(1,round((end(0,False)-end(0,True))/1.92))
        def along(u,d):
            start = end(d,True)
            if j==0:
                x = 4.64*u if u<.5 else 2.32+(2.*u-1.)*(length+_WIDTH*.5-2.32)
                return a+w*d+axis*x
            return a+w*d+axis*(start+u*(end(d,False)-start))
        for i in range(_LANES):
            lo = -.5*_WIDTH+i*_BOARD_PITCH+.0032
            hi = lo+_BOARD_PITCH-.0064
            for k in range(n):
                # Cross joints share a transverse sleeper rather than meeting
                # in mid-air. Gap and screw size are construction estimates.
                pts = [along(t,d)+axis*q for t,d,q in (
                    (k/n,lo,.0028),((k+1)/n,lo,-.0028),
                    ((k+1)/n,hi,-.0028),(k/n,hi,.0028))]
                prism(deck,pts,height,.038,rng.choice(colors))
                count += 1
                for t,sign in ((k/n,1),((k+1)/n,-1)):
                    for d in (lo+.018,hi-.018):
                        p = along(t,d)+axis*.039*sign
                        h = height(p)
                        bolts.rod(point(p,h-.005),point(p,h+.00084),.0038,metal,6)
        def level(p):
            return height(p)-.0378
        for k in range(2*n+1):
            c = k/(2*n)
            # The sleeper mirrors the plank joint including its mitre.
            start = .002 if k==0 else -.049
            stop = -.002 if k==2*n else .049
            pts = [along(c,u)+axis*v for u,v in
                   ((-.636,start),(-.636,stop),(.636,stop),(.636,start))]
            prism(base,pts,level,.066,support)
            for d in (-.484,.484):
                p = along(c,d)
                p += axis*(.043 if k==0 else -.043 if k==2*n else 0.)
                bottom = -.102
                top = level(p)-.060
                base.rod(point(p,bottom),point(p,top),.061,support,8)
        for d in (-.50,0.,.50):
            for s,t in (((0.,.5),(.5,1.)) if j==0 else ((0.,1.),)):
                strip = [along(u,v) for u,v in
                         ((s,d-.034),(t,d-.034),(t,d+.034),(s,d+.034))]
                prism(base,strip,lambda p:height(p)-.101,.038,support)
    names = [_finish(deck,_WALK+'折线纵铺木板',ref,
                     '院内石地、抱琴像、竹丛、长椅和反向柱廊确定相对关系。约十条纵板，路线和尺度按原场地估计。'),
             _finish(base,_WALK+'栈道龙骨与支承',ref,
                     '架空下缘可见。支点与龙骨按接头拟合，构造未实测。'),
             _finish(bolts,_WALK+'板端沉头件',ref,'接头处成对小亮点按可见排列概括。')]
    return dict(objects=names,sections=len(axes),lanes=_LANES,width_m=_WIDTH,
                boards=count,length_m=round(total,3),south_z_m=.06589,north_z_m=_FOOT,
                plan_basis='石坪接缝与原砖路端部固定，中间折点拟合，需实地复核。')


def _tube(shape,keys,mat,res=12):
    """Closed loft. Each station contains x,y,z and two local semi-axes."""
    if len(keys)>2:
        # Interpolate radii as well as station centres. Preserve both ends.
        refined = []
        for k,(p,q) in enumerate(zip(keys,keys[1:])):
            a = keys[max(0,k-1)]
            b = keys[min(len(keys)-1,k+2)]
            for j in range(3):
                u = j/3.
                refined.append(tuple((2*pj+(qj-aj)*u+(2*aj-5*pj+4*qj-bj)*u*u+
                                      (3*pj-3*qj+bj-aj)*u*u*u)*.5
                                     for aj,pj,qj,bj in zip(a,p,q,b)))
        keys = refined+[keys[-1]]
    path = [Vector(p[:3]) for p in keys]
    verts = []
    cross = Vector((0.,1.,0.))
    for i,p in enumerate(path):
        tangent = (path[min(i+4,len(path)-1)]-path[max(0,i-4)]).normalized()
        cross = (cross-tangent*cross.dot(tangent)).normalized()
        if cross.length<.01:
            cross = tangent.orthogonal().normalized()
        normal = tangent.cross(cross)
        for j in range(res):
            a = tau*j/res
            verts.append(tuple(p+cos(a)*keys[i][3]*cross+sin(a)*keys[i][4]*normal))
    n = len(verts)
    faces = []
    for k in range(0,n-res,res):
        for j in range(res):
            a,b = k+j,k+(j+1)%res
            faces.append((a,b,b+res,a+res))
    shape.solid(verts,faces+[tuple(reversed(range(res))),tuple(range(n-res,n))],mat,range(len(faces)))


def _statue():
    """Small stylized bronze, hollow below the shoulders, no physical chair."""
    g,b,pl = Shape(),Shape(),Shape()
    stone = material(_WALK+'花岗岩',(.43,.42,.375),.825)
    red = material(_WALK+'刻名红',(.283,.035,.026),.663)
    bronze = material(_WALK+'暖铜',(.273,.192,.112),.49,.52)
    dark = material(_WALK+'暗铜',(.112,.081,.048),.56,.52)
    gold = material(_WALK+'铜高光',(.366,.288,.166),.42,.55)
    frame = _frame(_FRONT,(cos(-1.152),sin(-1.152)))
    h = .715
    pl.box(0,0,(h-.119)/2,.83,.83,h+.119,stone)
    for i,key in enumerate(('青书','春','律','动')):
        _glyph(pl,key,.121,.141,.0035,
               lambda x,z,t:((i-1.5)*.137+x,-.4144-t,.352+z),red)
    # The irregular low mounting block, one load-bearing boot and one lifted
    # boot form the lower silhouette. The crossed knee carries the upper leg.
    rng = Random(5423)
    ring = [(r*cos(a),r*sin(a)*.91) for a,r in
            [(k*tau/19,rng.uniform(.278,.321)) for k in range(19)]]
    g.shell([(x,y,-.003) for x,y in ring],
            [(.91*x,.91*y,.094) for x,y in ring],dark)
    _tube(g,[(-.061,.012,.166,.06,.049),(-.073,.018,.268,.056,.044),
             (-.044,.03,.443,.043,.047),(.023,.034,.595,.05,.062),
             (.045,.036,.747,.073,.066),(.038,.044,.819,.084,.076)],bronze)
    _tube(g,[(-.073,-.116,.117,.034,.017),(-.067,-.081,.131,.053,.038),
             (-.069,-.023,.149,.056,.052),(-.072,.013,.182,.048,.057),
             (-.064,.015,.299,.048,.046)],dark)
    _tube(g,[(-.041,.023,.438,.055,.064),(-.033,.032,.492,.056,.063),
             (.044,.035,.71,.076,.073),(.061,.016,.799,.09,.075)],dark)
    _tube(g,[(.21,.072,.868,.081,.049),(.093,.049,.84,.122,.095),
             (-.02,.021,.814,.132,.095),(-.138,-.002,.797,.104,.082),
             (-.173,-.011,.787,.063,.057)],bronze,16)
    _tube(g,[(-.168,-.032,.793,.056,.063),(-.120,-.075,.776,.097,.095),
             (.025,-.137,.784,.089,.081),(.092,-.145,.780,.079,.065),
             (.153,-.139,.721,.074,.062),(.193,-.139,.61,.076,.07),
             (.224,-.137,.515,.071,.072)],bronze,16)
    _tube(g,[(.21,-.134,.546,.055,.058),(.234,-.132,.449,.047,.047),
             (.292,-.108,.286,.044,.038),(.322,-.086,.191,.048,.048),
             (.359,-.107,.159,.052,.044),(.423,-.127,.13,.051,.036),
             (.451,-.132,.127,.036,.012)],bronze)
    _tube(g,[(.264,-.119,.391,.054,.05),(.291,-.111,.318,.048,.044),
             (.319,-.092,.201,.049,.049),(.356,-.107,.155,.053,.045),
             (.42,-.132,.131,.054,.04),(.454,-.131,.126,.041,.014)],dark)
    # A continuous open contour around the neck of the instrument.
    _tube(g,[(.112,.065,.829,.11,.073),(.19,.061,.898,.071,.058),
             (.224,.054,1.006,.053,.047),(.225,.045,1.131,.064,.046),
             (.179,.039,1.23,.092,.066),(.112,.033,1.264,.098,.081),
             (.007,.031,1.29,.109,.108),(-.107,.033,1.281,.096,.079),
             (-.206,.016,1.24,.088,.059),(-.266,-.004,1.181,.081,.06),
             (-.307,-.021,1.116,.077,.062),(-.338,-.036,1.087,.077,.066)],bronze,16)
    _tube(g,[(.231,.02,1.126,.049,.047),(.283,-.002,.981,.064,.053),
             (.327,-.043,.957,.061,.046),(.417,-.111,1.010,.045,.043),
             (.504,-.164,1.07,.034,.036),(.565,-.174,1.13,.032,.04)],bronze)
    _tube(g,[(-.341,-.036,1.107,.043,.046),(-.334,-.086,1.067,.058,.056),
             (-.288,-.121,1.054,.057,.05),(-.164,-.164,1.061,.047,.043),
             (-.054,-.207,1.039,.032,.033),(.001,-.211,1.013,.028,.037)],bronze)
    _tube(g,[(0,.028,1.335,.072,.072),(.002,.013,1.447,.056,.057),
             (.019,-.018,1.504,.065,.061)],bronze)
    _tube(g,[(.028,-.072,1.435,.048,.033),(.021,-.037,1.467,.084,.072),
             (.013,-.023,1.532,.101,.098),(.009,-.012,1.605,.103,.112),
             (.005,.014,1.662,.101,.113),(.002,.022,1.703,.036,.045)],bronze,18)
    _tube(g,[(.043,-.105,1.58,.011,.013),(.051,-.13,1.546,.015,.014),
             (.05,-.131,1.526,.017,.019)],bronze,8)
    # Bobbed hair falls low on the back, leaving the face exposed.
    for side in (-1,1):
        _tube(g,[(.023,-.004,1.687,.095,.056),(.070*side,.016,1.657,.115,.064),
                 (.100*side,.029,1.607,.126,.045),(.119*side,.054,1.540,.106,.031),
                 (.113*side,.045,1.493,.092,.021)],dark)
    _tube(g,[(.0,.071,1.493,.045,.113),(.004,.078,1.611,.055,.111),
             (.004,.047,1.696,.069,.071)],dark)
    from mathutils.bvhtree import BVHTree
    face = BVHTree.FromPolygons(g.verts,g.faces)
    def detail(x,z,r):
        p = face.ray_cast((x,-.4,z),(0.,1.,0.))[0]
        return (x,p.y-.001,z,r,r*.72)
    for side in (-1,1):
        x = .033+.044*side
        _tube(g,[detail(x-.014,1.567,.003),detail(x,1.563,.004),
                 detail(x+.013,1.568,.003)],dark,7)
    _tube(g,[detail(.024,1.505,.002),detail(.043,1.502,.003),
             detail(.062,1.505,.002)],dark,7)
    # The guitar body is deliberately open through the middle, so the thin
    # fretboard crosses empty space rather than a second filled instrument.
    start = Vector((-.094,-.179,.953))
    end = Vector((.709,-.179,1.191))
    axis = (end-start).normalized()
    up = Vector((-axis.z,0,axis.x))
    def rail(a,w,low,high,thick,mat):
        b.shell([tuple(start+u*axis+v*up+Vector((0,t,0)))
                 for u,v in ((a,-low),(w,-high),(w,high),(a,low)) for t in [thick]],
                [tuple(start+u*axis+v*up+Vector((0,t,0)))
                 for u,v in ((a,-low),(w,-high),(w,high),(a,low)) for t in [-thick]],mat)
    rail(0.,.851,.048,.028,.018,bronze)
    rail(.837,1.034,.032,.041,.023,dark)
    for k in range(9):
        p = start+(.119+.078*k)*axis+Vector((0,-.018,0))
        b.rod(p-.032*up,p+.032*up,.0017,gold,5)
    for k in range(6):
        q = (k-2.5)*.0085
        p = start+q*up+Vector((0,-.020,0))
        b.rod(p,p+axis*.846,.0013,gold,5)
        p = start+(.87+.064*(k//2))*axis
        side = 1 if k%2 else -1
        b.rod(p+up*.027*side,p+up*.058*side,.0045,bronze,6)
        b.rod(p+up*.052*side,p+up*.063*side,.011,gold,8)
    for j in range(4):
        x = .529+j*.017
        p = start+(x+.094)/axis.x*axis
        b.rod((x,-.168,p.z-.032),(x+.012,-.218,p.z+.046),.010,bronze,7,.007)
        b.rod((-.026+j*.009,-.216,1.036),(.021+j*.009,-.207,.995-j*.009),.008,bronze,7)
    ref = bpy.data.objects[_DECK]
    def lifted(x,y,z):
        return frame(x,y,z+h)
    names = [_finish(_convert(pl,frame),_WALK+'青春律动 · 方座与红字',ref,
                     '方石座与四个红字见正面。基座尺寸及朝向估计，背面未见的内容留空。'),
             _finish(_convert(g,lifted),_WALK+'青春律动 · 镂空铜像',ref,
                     '正面与背向视角确认弧形镂空躯干，双腿交叠、单靴着地，不设座椅。体态仅作轮廓近似。'),
             _finish(_convert(b,lifted),_WALK+'青春律动 · 琴颈及双手',ref,
                     '持琴姿势、琴颈和成列弦钮可见，琴弦及品丝为示意。')]
    return dict(objects=names,plinth_side_m=.83,plinth_top_z_m=h,seat=False,
                form='镂空抱琴铜像，位置、朝向、比例及背面需要现场核对。')

def _planting():
    from mathutils import Matrix
    from kit import joint_obj
    prefix = 'J1·竹院 | '
    anchor = d.objects[_DECK]
    rng = Random(1812)
    # Stand behind the boardwalk. Tall bare nodes at the edge; branchlets
    # and narrow drooping blades form the denser crown.
    green = [material(prefix+'竹叶 '+str(i+1),c,.69) for i,c in enumerate(
        ((.046,.137,.037),(.077,.185,.049),(.058,.122,.041),
         (.088,.156,.032),(.155,.229,.062)))]
    shaft = [material(prefix+'竹青 '+str(i+1),c,.65) for i,c in enumerate(
        ((.09,.13,.054),(.112,.135,.056),(.124,.141,.056)))]
    ring = material(prefix+'箨环',(.175,.165,.085),.72)
    g = Shape()
    def blade(p,a,length,width,dip):
        u = Vector((cos(a),sin(a),0))
        v = Vector((-sin(a),cos(a),0))
        z = Vector((0.,0.,1.))
        m = p+u*(length*.52)+z*(.006-dip*.29)
        tip = p+u*length-z*dip
        pts = [p,m-v*width,tip,m+v*width,m+z*.0047,m-z*.0017]
        faces = [(k,(k+1)%4,4) for k in range(4)]
        faces.extend(((k+1)%4,k,5) for k in range(4))
        # Two closed sections form a gently bent blade.
        g.solid([tuple(q)for q in pts],faces,rng.choice(green))
    groups = [(-31.18,140.6),(-32.58,140.59),(-34.24,140.54),
              (-35.93,140.53),(-37.57,140.05),(-39.23,138.71),
              (-39.74,137.13),(-39.69,135.18),(-39.86,133.33),
              (-38.63,131.95),(-37.27,130.24),(-35.18,128.61),
              (-33.77,128.34),(-30.05,129.54)]
    count = 0
    for xc,yc in groups:
        for _ in range(4):
            x = xc+rng.uniform(-.325,.325)
            y = yc+rng.uniform(-.181,.181)
            base = Vector((x,y,-.112))
            top = Vector((x+rng.uniform(-.32,.32),y+rng.uniform(-.28,.28),rng.uniform(3.64,5.82)))
            mat = rng.choice(shaft)
            radius = rng.uniform(.018,.034)
            g.rod(base,top,radius,mat,7,.009)
            for k in range(1,13):
                u = (k+rng.uniform(-.053,.053))/13
                p = base.lerp(top,u)
                r = radius*(1.-u)+.009*u
                g.rod(p,p+Vector((0,0,.011)),r+.0028,ring,7)
                if k<7: continue
                a = rng.uniform(0,tau)
                dxy = Vector((cos(a),sin(a),0))*rng.uniform(.21,.60)
                q = p+dxy+Vector((0.,0.,rng.uniform(.036,.31)))
                if yc>140 and p.z<2.5:
                    q.y = max(q.y,140.34)  # keep leaf tips outside the clear walk
                g.rod(p,q,.0058,mat,5,.0029)
                for j in range(8):
                    root = p.lerp(q,.32+.096*j)
                    blade(root,a+(-1)**j*rng.uniform(.263,1.008),
                          rng.uniform(.135,.317),rng.uniform(.011,.024),rng.uniform(.039,.162))
            count += 1
    objects = [_finish(g,prefix+'竹节、分枝与垂叶',anchor,
                       '木道外侧较密的竹丛在前后向视角均可见。竹数、疏密与冠幅为示意。')]
    # Instance the survey's maples and shrubs instead of embedding duplicates.
    # Each foot contacts the existing turf. No camera or render states change.
    def instance(template, label, x,y,scale):
        source = d.objects[template]
        points = [source.matrix_world@v.co for v in source.data.vertices]
        low = min(q.z for q in points)
        foot = [q for q in points if q.z<low+.145]
        origin = sum(foot,Vector((0.,0.,0.)))/len(foot)
        origin.z = low
        m = Matrix.Translation((x,y,-.123)) @ Matrix.Rotation(rng.uniform(0,tau),4,'Z')
        m = m @ Matrix.Scale(scale,4) @ Matrix.Translation(-origin) @ source.matrix_world
        obj = joint_obj(prefix+label,source.data,anchor,(x,y,-.123))
        obj.matrix_basis = m
        if template.startswith('槭树'):
            obj.material_slots[0].link = 'OBJECT'
            obj.material_slots[0].material = source.data.materials[1]
        return _record(obj,'原件植物的共享网格实例。依步道、石座植被分区布置，未逐株量测。')
    for i,(x,y,w) in enumerate(((-31.76,133.11,.50),(-34.84,135.91,.517),(-32.75,136.65,.39))):
        objects.append(instance('槭树.004','庭内小槭 '+str(i+1),x,y,w))
    bushes = [(-30.19,130.86,.71),(-30.34,132.18,.78),(-30.83,135.87,.83),
              (-32.02,137.26,.91),(-33.62,136.81,.74),(-36.27,135.24,.86),
              (-36.65,136.16,.73),(-33.51,132.56,.74),(-32.32,131.85,.81),
              (-34.95,132.87,.74),(-33.51,135.73,.83),(-33.16,129.08,.48),
              (-30.42,128.32,.69),(-36.13,137.04,.49),(-35.64,134.46,.54)]
    for i,(x,y,w) in enumerate(bushes):
        objects.append(instance('湖畔修剪花木.003','木道低丛 '+str(i+1).zfill(2),x,y,w))
    return dict(objects=objects,culms=count,shrubs=len(bushes),maples=3)

def apply():
    """Join to the shared exterior after the existing rail and bridge modules."""
    from lake_flora import apply as aquatic
    s = scene('01')
    if bpy.context.scene!=s or _PREFIX+'端梁双槽与分缝' in d.objects:
        raise RuntimeError('须在未安装湖庭细部的 01 场景执行')
    deck = s.objects[_DECK]
    wall = s.objects[_WALL]
    arc = _Arc(deck)
    result = dict(end=_end(arc,deck,wall),window=_window(wall),
                  banner=_banner(arc,s.objects[_RED],s.objects[_WHITE],deck),
                  walk=_deck(),statue=_statue(),grove=_planting())
    result.update(aquatic())
    bpy.context.view_layer.update()
    result['objects'] = [name for part in result.values() for name in part['objects']]
    return result


def _tree(obj):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([obj.matrix_world@p.co for p in obj.data.vertices],
                                [p.vertices[:] for p in obj.data.polygons])


def verify():
    """Check material-independent clearances after reopening the campus."""
    import lake_flora
    s = scene('01')
    for n in (_DECK,_WHITE,lake_flora.LILY):
        o = s.objects[n]
        assert d.meshes.get(o['调整前网格']) and o.data.name!=o['调整前网格']
    master = scene('31')
    alternate = {}
    if 'J11·湖廊·东口弧顶与台基' in master.objects:
        alternate = {_PREFIX+'红幅续段与上盖下沿':'J11·湖廊·红幅续段与檐线',
                     _PREFIX+'后半段白字':'J11·湖廊·续段白字'}
    for o in s.objects:
        if o.name.startswith((_PREFIX,_WALK,lake_flora.PREF)):
            assert not o.hide_viewport and not o.hide_render
            copy = master.objects[alternate.get(o.name,o.name)]
            assert not copy.hide_viewport and not copy.hide_render
            if o.name in alternate:
                assert copy['HZ2_基准']==o.name and copy.data!=o.data
    if alternate:
        assert _tree(master.objects['J11·湖廊·续段白字']).overlap(
            _tree(master.objects['J11·湖廊·红幅续段与檐线']))
    deck = s.objects[_DECK]
    assert len(deck.data.vertices)==11024
    arc = _Arc(deck)
    boards = _tree(s.objects[_PREFIX+'五面独立深色方牌'])
    fascia = _tree(s.objects[_PREFIX+'端梁双槽与分缝'])
    roof = _tree(deck)
    for j,letter in enumerate('竺可桢长廊'):
        x = _FIRST+j*_GAP
        p = Vector(arc.end(x,-1.,_BOARD_Z))
        ray = (Vector(arc.end(x,0.,_BOARD_Z))-p).normalized()
        target = boards.ray_cast(p,ray)[3]
        assert target is not None and abs(target-.930)<.0001
        assert roof.ray_cast(p,ray,.926)[0] is None
        glyph = _tree(s.objects[_PREFIX+'题字 · '+letter])
        assert glyph.overlap(boards) and not glyph.overlap(fascia)
    window = _tree(s.objects[_PREFIX+'端墙单窗与竖向护网'])
    assert window.overlap(_tree(s.objects[_WALL])) and not window.overlap(roof)
    assert _tree(s.objects[_PREFIX+'后半段白字']).overlap(_tree(s.objects[_PREFIX+'红幅续段与上盖下沿']))
    assert _tree(s.objects[_WHITE]).overlap(_tree(s.objects[_RED]))
    wood = s.objects[_WALK+'折线纵铺木板']
    assert len(wood.data.vertices)==880
    path = _tree(wood)
    assert path.overlap(_tree(s.objects[_WALK+'栈道龙骨与支承']))
    assert path.overlap(_tree(s.objects[_WALK+'板端沉头件']))
    for n in ('入口硬地与楼前小径',_TRAIL,'轴线台阶与花岗石网格',_WALL,'水杉.017','槭树.004','香樟.064'):
        assert not path.overlap(_tree(s.objects[n])),n
    heights = [_point(wood,i).z for i in range(4,len(wood.data.vertices),8)]
    assert abs(min(heights)-.06589)<.0003 and abs(max(heights)-_FOOT)<.0001
    # Each apron must meet one end of the walk. Include the pre-existing
    # narrow stone lip when checking the north edge.
    for a,b,name in ((_ROUTE[0],_ROUTE[1],'入口硬地与楼前小径'),
                     (_ROUTE[-1],_ROUTE[-2],_TRAIL)):
        along = (Vector(b)-Vector(a)).normalized()
        offset = Vector((-along.y,along.x))*(_BOARD_PITCH*.5)
        edge = Vector(a)+offset
        inp = path.ray_cast((*(edge+along*.042),1.),(0.,0.,-1.))[0]
        out = _tree(s.objects[name]).ray_cast((*(edge-along*.042),1.),(0.,0.,-1.))[0]
        assert inp is not None and out is not None and abs(inp.z-out.z)<.016
    plinth = _tree(s.objects[_WALK+'青春律动 · 方座与红字'])
    player = _tree(s.objects[_WALK+'青春律动 · 镂空铜像'])
    guitar = _tree(s.objects[_WALK+'青春律动 · 琴颈及双手'])
    assert plinth.overlap(player) and player.overlap(guitar)
    assert not plinth.overlap(path) and not path.overlap(_tree(s.objects[_WALK+'竹节、分枝与垂叶']))
    assert len(s.objects['J2·淳佑桥 · 两端石阶与侧石'].data.vertices)==176
    assert 'J2·淳佑桥 · 西北栏救生圈与系绳' in s.objects
    return lake_flora.verify()


# Fixed artwork used only by these reliefs. Loops are stored as ring lengths,
# normalised (x,y) points and front triangles, all counters retained. Each
# entry makes a single, self-contained letterform, with no font dependency.
# Board and plinth — Ma Shan Zheng (Copyright 2018 The Ma Shan Zheng Project
# Authors). Banner suffix — Noto Sans SC, wght 800 (Copyright 2014–2021 Adobe,
# Reserved Font Name 'Source'). SIL Open Font License 1.1; see OFL.txt.

_ART = {
    '竺': (
        ((27,),
            ((405,-284),(358,-271),(169,-295),(-109,-317),(-280,-343),(-333,-357),(-380,-379),
             (-387,-386),(-390,-409),(-372,-437),(-355,-449),(-328,-465),(-283,-478),(-266,-476),
             (-219,-449),(-124,-422),(-35,-407),(117,-394),(226,-396),(370,-419),(409,-434),(427,-435),
             (462,-411),(475,-397),(478,-369),(462,-333),(440,-305),),
            ((19,25,26),(22,23,24),(20,21,22),(25,19,20),(4,11,12),(5,10,11),(6,8,9),(8,6,7),(11,4,5),
             (16,2,3),(26,0,19),(22,24,25),(20,22,25),(12,13,4),(5,6,9),(15,3,4),(0,1,19),(1,18,19),
             (13,14,4),(9,10,5),(1,2,18),(14,15,4),(2,17,18),(3,15,16),(2,16,17),),
        ),
        ((20,),
            ((147,-72),(90,-26),(62,-26),(28,-39),(5,-41),(-37,-62),(-115,-84),(-150,-104),(-156,-114),
             (-156,-125),(-140,-150),(-124,-162),(-103,-175),(-67,-185),(-50,-186),(-1,-164),(41,-154),
             (147,-150),(170,-118),(171,-105),),
            ((0,18,19),(2,3,16),(5,13,14),(6,11,12),(7,9,10),(9,7,8),(13,5,6),(16,3,4),(16,0,1),
             (17,18,0),(14,15,5),(6,12,13),(6,7,10),(4,5,16),(1,2,16),(15,16,5),(10,11,6),(16,17,0),),
        ),
        ((13,),
            ((272,118),(188,147),(124,136),(118,120),(120,109),(158,80),(229,15),(253,9),(279,14),
             (298,36),(305,52),(308,68),(298,98),),
            ((10,11,12),(6,7,9),(9,7,8),(0,5,6),(2,3,4),(5,1,2),(12,0,10),(9,10,6),(2,4,5),(5,0,1),
             (0,6,10),),
        ),
        ((15,),
            ((-149,139),(-182,149),(-223,155),(-232,152),(-237,131),(-229,100),(-208,70),(-164,34),
             (-154,32),(-128,38),(-109,53),(-105,67),(-107,101),(-113,115),(-126,128),),
            ((12,13,14),(7,9,11),(11,9,10),(9,7,8),(1,5,6),(2,3,4),(4,1,2),(11,12,7),(12,14,7),(14,6,7),
             (4,5,1),(14,0,6),(6,0,1),),
        ),
        ((26,),
            ((-183,443),(-214,354),(-268,242),(-332,136),(-465,-26),(-478,-54),(-459,-49),(-428,-27),
             (-295,103),(-245,157),(-170,262),(-136,245),(-81,236),(-56,240),(-45,247),(-36,260),
             (-35,279),(-58,306),(-80,315),(-132,317),(-130,325),(-104,355),(-98,370),(-99,382),
             (-117,401),(-175,439),),
            ((1,24,25),(24,22,23),(24,20,21),(16,17,13),(14,15,16),(16,13,14),(18,11,12),(3,8,9),
             (4,6,7),(6,4,5),(25,0,1),(21,22,24),(12,13,17),(17,18,12),(3,4,7),(7,8,3),(20,24,1),
             (1,10,19),(18,19,11),(2,3,9),(1,2,10),(19,10,11),(9,10,2),(19,20,1),),
        ),
        ((17,),
            ((183,423),(115,478),(106,475),(91,426),(88,391),(74,331),(34,212),(4,150),(-82,20),(-84,9),
             (-55,16),(-7,49),(54,116),(114,207),(143,267),(162,337),(186,399),),
            ((4,5,15),(6,13,14),(8,10,11),(8,9,10),(11,7,8),(1,2,3),(3,0,1),(6,7,12),(11,12,7),(16,0,3),
             (12,13,6),(3,4,16),(14,5,6),(15,16,4),(14,15,5),),
        ),
        ((14,),
            ((315,300),(254,306),(222,300),(163,275),(150,259),(156,247),(175,235),(198,227),(253,232),
             (309,224),(327,229),(341,242),(347,267),(334,291),),
            ((11,12,13),(13,10,11),(0,8,9),(5,6,3),(3,4,5),(7,8,2),(8,0,1),(13,0,10),(6,7,3),(1,2,8),
             (9,10,0),(2,3,7),),
        ),
    ),
    '可': (
        ((59,),
            ((392,476),(362,478),(326,465),(25,452),(-314,423),(-387,410),(-431,397),(-472,378),
             (-478,368),(-465,351),(-431,326),(-405,313),(-391,311),(-364,325),(-254,357),(-90,371),
             (-1,385),(80,386),(87,224),(84,-54),(76,-209),(67,-272),(48,-301),(35,-309),(-6,-315),
             (-54,-306),(-128,-267),(-74,-342),(-30,-383),(3,-407),(22,-465),(39,-475),(64,-478),
             (83,-475),(99,-469),(132,-448),(151,-426),(169,-393),(178,-346),(190,-144),(194,127),
             (197,178),(207,233),(203,302),(209,318),(197,337),(191,353),(172,373),(168,385),(236,389),
             (317,385),(373,375),(415,359),(432,362),(464,382),(476,396),(478,408),(470,427),(456,442),),
            ((56,57,54),(54,55,56),(52,53,58),(58,51,52),(47,45,46),(45,43,44),(18,41,42),(23,29,36),
             (35,36,29),(29,34,35),(29,32,33),(32,30,31),(24,25,27),(27,25,26),(4,14,15),(13,11,12),
             (6,9,10),(9,7,8),(13,5,6),(15,3,4),(51,0,1),(57,58,54),(53,54,58),(18,43,45),(18,40,41),
             (22,23,36),(33,34,29),(32,29,30),(27,28,24),(6,10,11),(6,7,9),(48,2,3),(58,0,51),(2,50,51),
             (18,42,43),(20,21,38),(28,29,24),(11,13,6),(13,4,5),(1,2,51),(17,18,45),(23,24,29),
             (13,14,4),(2,49,50),(38,39,20),(36,37,22),(15,16,3),(2,48,49),(37,38,22),(3,16,17),
             (38,21,22),(3,17,48),(19,20,39),(47,48,17),(39,40,19),(45,47,17),(18,19,40),),
        ),
        ((28, 13),
            ((-65,237),(-180,245),(-237,232),(-302,207),(-336,185),(-352,170),(-355,157),(-321,48),
             (-297,-51),(-280,-80),(-270,-85),(-258,-80),(-249,-61),(-237,-56),(-170,-42),(-71,-40),
             (-53,-10),(-49,4),(-48,18),(-53,25),(-103,43),(-91,53),(-88,63),(-77,70),(-24,158),
             (-15,184),(-23,212),(-46,232),(-180,187),(-122,183),(-123,177),(-145,119),(-185,65),
             (-197,55),(-232,39),(-258,31),(-264,35),(-275,60),(-298,143),(-274,160),(-209,182),),
            ((24,26,27),(26,24,25),(31,22,23),(22,20,21),(17,18,19),(20,16,17),(20,14,15),(9,10,11),
             (12,8,9),(38,4,5),(38,3,4),(39,3,38),(0,1,29),(24,27,0),(30,31,23),(17,19,20),(34,13,14),
             (11,12,9),(5,6,38),(2,3,39),(28,29,1),(12,13,35),(15,16,20),(35,8,12),(6,7,38),(39,40,2),
             (14,33,34),(37,38,7),(1,2,40),(32,33,20),(36,37,7),(40,28,1),(7,8,36),(0,29,24),(8,35,36),
             (29,30,24),(13,34,35),(23,24,30),(14,20,33),(20,22,31),(31,32,20),),
        ),
    ),
    '桢': (
        ((16,),
            ((225,-327),(255,-355),(315,-400),(361,-445),(411,-478),(431,-478),(470,-453),(478,-425),
             (478,-405),(472,-386),(441,-350),(388,-320),(341,-303),(301,-294),(225,-291),(204,-296),),
            ((0,14,15),(2,12,13),(8,9,3),(7,8,3),(5,6,7),(7,4,5),(11,12,2),(13,0,1),(13,14,0),(9,10,3),
             (3,4,7),(13,1,2),(10,11,3),(2,3,11),),
        ),
        ((23,),
            ((189,25),(155,38),(147,34),(109,-212),(67,-312),(-11,-395),(-60,-435),(-97,-457),
             (-99,-461),(-94,-464),(-57,-468),(-39,-464),(80,-397),(115,-365),(171,-299),(186,-273),
             (197,-266),(207,-233),(218,-154),(234,-88),(235,-65),(232,-42),(216,-3),),
            ((2,21,22),(2,19,20),(15,16,17),(4,13,14),(5,6,11),(6,7,9),(9,7,8),(0,1,2),(2,22,0),
             (3,18,19),(3,15,17),(11,12,5),(9,10,6),(20,21,2),(14,15,3),(10,11,6),(2,3,19),(4,5,12),
             (17,18,3),(12,13,4),(3,4,14),),
        ),
        ((112,),
            ((-134,472),(-145,478),(-160,477),(-177,448),(-192,390),(-198,293),(-204,261),(-306,232),
             (-327,220),(-355,197),(-307,163),(-289,161),(-227,190),(-213,191),(-208,180),(-209,166),
             (-216,139),(-329,-50),(-395,-139),(-469,-221),(-478,-237),(-440,-221),(-373,-172),
             (-257,-77),(-229,-57),(-216,-55),(-232,-383),(-229,-403),(-210,-450),(-191,-457),
             (-174,-449),(-145,-380),(-138,-88),(-125,-17),(-72,-48),(-49,-57),(-13,-54),(22,-31),
             (22,-117),(15,-178),(18,-197),(25,-217),(43,-241),(66,-241),(76,-235),(85,-219),(78,-120),
             (80,-63),(89,78),(100,109),(128,124),(175,128),(225,126),(261,115),(266,67),(269,-154),
             (276,-218),(291,-255),(305,-266),(326,-268),(342,-264),(370,-247),(382,-227),(392,26),
             (415,116),(411,129),(404,136),(367,154),(232,192),(222,248),(224,283),(233,294),(243,297),
             (301,296),(330,303),(349,324),(353,337),(350,355),(327,370),(231,373),(226,382),(212,450),
             (203,458),(178,465),(158,454),(148,435),(135,187),(68,157),(54,149),(47,138),(28,31),
             (-54,54),(-118,61),(-123,69),(-122,82),(-108,115),(-107,132),(-117,174),(-110,203),
             (-99,210),(-40,207),(-16,210),(10,228),(12,247),(5,274),(-23,290),(-41,294),(-93,286),
             (-117,288),(-105,368),(-107,414),(-114,445),),
            ((3,4,110),(5,108,109),(101,103,105),(105,103,104),(103,101,102),(107,99,100),(16,94,95),
             (37,90,91),(87,88,89),(50,86,87),(82,84,85),(84,82,83),(85,80,81),(76,77,78),(78,75,76),
             (78,73,74),(64,66,67),(66,64,65),(56,60,61),(57,59,60),(59,57,58),(62,55,56),(43,44,45),
             (41,42,43),(45,40,41),(46,47,38),(91,34,35),(91,92,33),(27,28,30),(30,28,29),(31,26,27),
             (18,19,21),(21,19,20),(7,8,10),(10,8,9),(12,13,6),(2,3,0),(0,1,2),(3,111,0),(100,101,105),
             (105,106,100),(16,95,96),(49,87,89),(81,82,85),(74,75,78),(79,72,73),(63,64,67),(61,62,56),
             (60,56,57),(43,45,41),(45,39,40),(35,36,91),(30,31,27),(32,33,25),(21,22,18),(10,11,7),
             (110,111,3),(4,109,110),(106,107,100),(16,93,94),(70,71,79),(73,78,79),(54,63,67),
             (62,63,55),(45,46,39),(90,37,47),(31,32,26),(17,18,22),(11,12,7),(4,5,109),(107,108,99),
             (79,80,70),(79,71,72),(63,54,55),(38,39,46),(25,26,32),(22,23,17),(6,7,12),(5,6,108),
             (108,98,99),(80,85,70),(67,53,54),(37,38,47),(16,24,25),(23,24,17),(98,6,13),(6,98,108),
             (85,86,70),(67,68,53),(47,48,90),(16,17,24),(13,14,98),(69,70,86),(68,52,53),(93,16,25),
             (97,98,14),(68,69,86),(51,52,68),(96,15,16),(14,15,97),(86,51,68),(96,97,15),(86,50,51),
             (25,33,93),(87,49,50),(33,92,93),(89,48,49),(33,34,91),(89,90,48),(36,37,91),),
        ),
    ),
    '长': (
        ((98,),
            ((-197,478),(-208,469),(-221,447),(-233,167),(-400,106),(-468,71),(-475,65),(-478,51),
             (-471,33),(-453,10),(-438,-2),(-413,-12),(-390,-7),(-366,23),(-324,45),(-265,66),(-234,69),
             (-233,-39),(-246,-239),(-253,-279),(-282,-342),(-286,-367),(-284,-414),(-270,-454),
             (-258,-467),(-243,-475),(-225,-478),(-209,-475),(-195,-466),(-104,-335),(-82,-314),
             (-78,-302),(-58,-278),(-40,-240),(-38,-211),(-44,-205),(-87,-223),(-147,-268),(-158,-271),
             (-162,-268),(-158,11),(-154,61),(-149,65),(-123,41),(-37,-65),(71,-183),(160,-265),
             (236,-320),(264,-336),(289,-343),(310,-343),(355,-322),(399,-307),(472,-295),(478,-290),
             (478,-275),(473,-261),(450,-238),(380,-201),(281,-161),(246,-143),(208,-115),(117,-67),
             (17,13),(-46,72),(-67,99),(-60,108),(-41,117),(18,132),(159,145),(234,144),(244,149),
             (249,169),(232,208),(165,254),(82,240),(42,219),(-71,205),(-87,209),(-83,215),(-12,263),
             (62,330),(113,363),(124,376),(128,392),(126,410),(118,428),(105,442),(89,452),(68,456),
             (51,451),(-41,349),(-101,290),(-133,265),(-134,320),(-124,420),(-174,473),(-184,478),),
            ((1,96,97),(2,94,95),(88,89,90),(90,87,88),(82,85,86),(82,83,84),(90,81,82),(92,79,80),
             (69,73,74),(70,72,73),(72,70,71),(46,47,59),(53,56,57),(53,55,56),(55,53,54),(51,49,50),
             (59,47,48),(61,62,45),(64,43,44),(33,35,36),(35,33,34),(36,31,32),(37,29,30),(26,27,28),
             (28,25,26),(28,23,24),(28,21,22),(38,19,20),(10,11,12),(13,9,10),(5,7,8),(7,5,6),(15,3,4),
             (96,1,2),(97,0,1),(3,93,94),(87,90,82),(82,86,87),(84,85,82),(74,75,69),(73,69,70),
             (57,58,52),(57,52,53),(48,49,51),(45,46,61),(32,33,36),(30,31,37),(24,25,28),(28,22,23),
             (12,13,10),(8,9,5),(95,96,2),(90,91,81),(91,80,81),(75,76,69),(76,68,69),(51,58,59),
             (58,51,52),(62,63,44),(31,36,37),(21,28,29),(29,20,21),(4,9,13),(4,5,9),(2,3,94),
             (91,92,80),(76,77,68),(51,59,48),(29,37,38),(39,18,19),(13,14,4),(79,92,93),(67,68,77),
             (59,60,46),(20,29,38),(16,17,40),(4,14,15),(93,78,79),(66,67,77),(60,61,46),(38,39,19),
             (16,3,15),(93,3,78),(77,78,66),(44,45,62),(17,18,39),(42,3,16),(65,66,78),(44,63,64),
             (39,40,17),(42,65,78),(65,43,64),(40,41,16),(42,43,65),(16,41,42),(78,3,42),),
        ),
    ),
    '廊': (
        ((53, 11, 12),
            ((419,215),(372,216),(336,211),(249,187),(208,185),(191,172),(177,60),(180,-40),(176,-70),
             (176,-149),(106,-102),(68,-83),(46,-81),(37,-89),(90,-206),(111,-230),(121,-236),
             (135,-236),(158,-202),(185,-175),(176,-235),(174,-416),(185,-460),(202,-478),(207,-465),
             (240,-429),(251,-381),(262,-359),(251,-345),(256,-192),(263,-192),(272,-200),(278,-215),
             (295,-239),(336,-255),(357,-256),(377,-250),(393,-239),(433,-202),(457,-173),(466,-141),
             (475,-83),(470,-56),(456,-24),(439,-1),(365,41),(401,79),(426,96),(457,144),(472,152),
             (478,159),(452,193),(435,207),(292,150),(329,160),(334,158),(322,131),(287,76),(268,56),
             (265,63),(266,99),(260,114),(263,131),(268,138),(264,41),(271,39),(273,16),(282,-6),
             (291,-12),(313,-15),(352,-55),(344,-124),(328,-153),(318,-158),(254,-136),(258,30),),
            ((48,51,52),(51,49,50),(55,46,47),(70,43,44),(71,40,41),(71,38,39),(72,37,38),(72,34,35),
             (73,32,33),(73,31,32),(26,28,21),(66,67,68),(69,65,66),(6,75,59),(6,59,60),(29,74,19),
             (28,26,27),(21,24,25),(24,22,23),(28,20,21),(15,16,17),(18,14,15),(11,12,13),(13,10,11),
             (74,75,7),(61,5,6),(62,63,3),(55,1,2),(48,52,0),(51,48,49),(56,45,46),(41,42,70),
             (71,39,40),(35,36,72),(30,74,29),(68,69,66),(75,64,59),(25,26,21),(21,22,24),(17,18,15),
             (13,14,10),(18,19,9),(60,61,6),(53,54,2),(55,48,0),(42,43,70),(33,34,73),(73,74,30),
             (57,58,65),(58,59,64),(20,28,29),(29,19,20),(9,10,14),(55,47,48),(30,31,73),(64,65,58),
             (9,19,74),(14,18,9),(72,73,34),(45,57,65),(8,9,74),(7,8,74),(36,37,72),(45,56,57),(6,7,75),
             (38,71,72),(65,69,45),(61,62,5),(41,70,71),(46,55,56),(4,5,62),(44,45,70),(3,4,62),
             (69,70,45),(63,53,3),(0,1,55),(2,3,53),(2,54,55),),
        ),
        ((50, 9, 7),
            ((5,277),(-52,289),(-66,288),(-73,283),(-77,268),(-49,222),(-40,203),(-38,185),(-55,173),
             (-142,129),(-154,119),(-157,110),(-149,102),(-118,91),(-110,83),(-123,-138),(-142,-192),
             (-152,-207),(-170,-219),(-174,-231),(-173,-263),(-159,-295),(-136,-314),(-124,-314),
             (-115,-311),(-107,-298),(-80,-280),(-3,-202),(39,-148),(29,-151),(-58,-206),(-77,-212),
             (-71,-197),(-64,-81),(-57,-74),(-30,-74),(19,-51),(96,-39),(109,-32),(123,2),(144,113),
             (176,173),(173,181),(155,193),(103,217),(89,218),(70,209),(52,209),(47,242),(29,264),
             (18,158),(63,164),(59,128),(54,120),(-63,74),(-65,94),(-62,111),(-54,122),(-8,141),(28,76),
             (48,77),(33,20),(-65,-37),(-70,-16),(-67,55),(-39,44),),
            ((6,48,49),(46,44,45),(41,42,43),(43,40,41),(37,38,39),(61,36,37),(62,34,35),(16,31,32),
             (54,64,65),(14,64,54),(8,57,58),(32,33,15),(27,28,29),(30,26,27),(25,23,24),(25,21,22),
             (17,19,20),(19,17,18),(10,11,12),(12,9,10),(2,3,4),(4,1,2),(5,6,49),(51,43,44),(37,39,61),
             (15,33,62),(65,59,54),(27,29,30),(22,23,25),(25,17,20),(12,13,9),(1,4,5),(5,0,1),
             (44,46,51),(60,61,39),(33,34,62),(53,54,59),(31,26,30),(20,21,25),(31,16,17),(57,8,9),
             (49,0,5),(35,36,62),(59,60,53),(17,26,31),(17,25,26),(9,13,56),(47,48,6),(36,61,62),
             (40,52,53),(32,15,16),(13,14,56),(50,47,6),(39,40,60),(62,63,15),(6,7,50),(53,60,40),
             (14,15,63),(51,46,47),(51,52,40),(63,64,14),(43,51,40),(54,55,14),(47,50,51),(55,56,14),
             (58,50,7),(9,56,57),(7,8,58),),
        ),
        ((48,),
            ((36,478),(2,469),(-4,438),(8,359),(-87,336),(-141,319),(-165,307),(-190,290),(-198,279),
             (-221,207),(-253,60),(-289,-54),(-338,-140),(-461,-322),(-478,-370),(-453,-354),
             (-448,-345),(-439,-344),(-353,-271),(-310,-227),(-264,-171),(-227,-88),(-223,-60),
             (-206,-25),(-184,59),(-162,193),(-172,288),(-140,270),(-59,301),(26,317),(37,316),(81,292),
             (95,292),(121,318),(131,320),(230,315),(318,301),(334,303),(347,311),(364,339),(366,352),
             (348,371),(255,377),(146,372),(137,375),(129,392),(90,435),(46,474),),
            ((2,46,47),(33,44,45),(38,39,41),(41,39,40),(36,37,38),(42,35,36),(33,31,32),(6,26,27),
             (9,24,25),(11,22,23),(11,20,21),(12,18,19),(13,16,17),(13,14,15),(18,12,13),(25,26,8),
             (26,6,7),(27,4,5),(0,1,2),(2,47,0),(41,42,36),(41,36,38),(33,30,31),(27,28,4),(10,23,24),
             (12,19,20),(15,16,13),(27,5,6),(2,3,46),(42,43,35),(45,30,33),(11,12,20),(17,18,13),
             (28,3,4),(45,46,3),(34,35,43),(3,29,30),(21,22,11),(34,43,44),(23,10,11),(44,33,34),
             (24,9,10),(45,3,30),(8,9,25),(28,29,3),(7,8,26),),
        ),
    ),
    '青书': (
        ((64,),
            ((38,23),(-38,25),(-91,18),(-138,1),(-199,-40),(-205,-72),(-219,-261),(-235,-326),
             (-228,-387),(-214,-409),(-194,-413),(-182,-405),(-169,-381),(-163,-344),(-174,-322),
             (-175,-306),(-166,-247),(-159,-246),(-130,-255),(1,-234),(15,-227),(22,-214),(23,-167),
             (-17,-167),(-47,-172),(-170,-197),(-176,-144),(-129,-137),(-86,-125),(15,-114),(33,-105),
             (39,-95),(38,-68),(11,-67),(-52,-71),(-164,-97),(-167,-80),(-163,-66),(-153,-51),
             (-111,-22),(-83,-11),(-14,-8),(59,-19),(72,-25),(74,-33),(87,-214),(84,-319),(73,-354),
             (64,-363),(47,-371),(-3,-375),(-13,-380),(-8,-389),(30,-421),(64,-463),(82,-478),(90,-477),
             (148,-421),(174,-388),(190,-361),(193,-20),(191,-11),(180,-3),(126,11),),
            ((60,62,63),(62,60,61),(47,57,58),(54,56,57),(56,54,55),(50,51,52),(53,49,50),(30,31,33),
             (33,31,32),(33,29,30),(35,26,27),(19,21,23),(23,21,22),(21,19,20),(25,17,18),(8,12,13),
             (9,10,11),(11,8,9),(15,6,7),(37,4,5),(40,1,2),(41,0,1),(44,60,63),(46,58,59),(48,49,53),
             (50,52,53),(33,34,29),(34,28,29),(23,24,19),(24,18,19),(11,12,8),(13,14,7),(39,40,2),
             (53,54,48),(34,35,28),(18,24,25),(7,8,13),(26,5,6),(57,48,54),(27,28,35),(25,16,17),
             (7,14,15),(57,47,48),(5,26,35),(6,15,16),(25,26,6),(58,46,47),(16,25,6),(59,45,46),
             (5,35,36),(59,60,45),(5,36,37),(60,44,45),(38,4,37),(63,43,44),(3,4,38),(42,43,63),
             (38,39,3),(63,0,42),(2,3,39),(0,41,42),(1,40,41),),
        ),
        ((71,),
            ((-17,466),(-73,478),(-95,413),(-101,373),(-100,345),(-165,335),(-213,323),(-240,313),
             (-252,304),(-253,293),(-246,282),(-231,272),(-209,267),(-171,290),(-146,297),(-115,299),
             (-104,294),(-103,246),(-109,228),(-179,208),(-200,195),(-203,186),(-196,171),(-170,166),
             (-101,183),(-109,116),(-427,54),(-478,34),(-476,26),(-461,12),(-432,-7),(-384,-25),
             (-302,14),(-184,47),(-106,61),(-90,60),(-55,46),(-38,45),(-23,50),(-4,70),(103,74),
             (225,73),(336,66),(427,44),(472,60),(478,86),(472,113),(419,143),(390,145),(271,135),
             (37,130),(34,172),(39,187),(50,192),(94,195),(100,213),(98,230),(86,241),(43,248),(42,289),
             (46,298),(56,301),(114,297),(129,302),(139,311),(143,323),(140,338),(125,359),(44,360),
             (26,434),(13,456),),
            ((0,69,70),(65,66,63),(63,64,65),(66,62,63),(55,56,57),(53,54,55),(46,47,43),(43,45,46),
             (45,43,44),(36,37,38),(25,35,36),(26,30,31),(27,28,29),(29,26,27),(19,20,22),(22,20,21),
             (24,18,19),(6,11,12),(7,9,10),(9,7,8),(13,5,6),(69,0,2),(2,0,1),(3,4,68),(66,67,62),
             (67,61,62),(55,57,53),(47,48,43),(48,42,43),(38,39,36),(31,32,26),(29,30,26),(22,23,19),
             (10,11,7),(11,6,7),(2,3,69),(67,68,61),(57,58,53),(48,49,42),(49,41,42),(25,34,35),
             (32,33,26),(23,24,19),(12,13,6),(15,4,5),(68,69,3),(68,60,61),(58,52,53),(40,41,49),
             (25,26,33),(24,17,18),(5,13,14),(60,68,4),(4,59,60),(24,51,52),(49,50,40),(33,34,25),
             (4,16,59),(5,14,15),(50,51,24),(50,39,40),(36,39,25),(4,15,16),(52,17,24),(25,39,50),
             (50,24,25),(16,17,59),(52,58,17),(58,59,17),),
        ),
    ),
    '春': (
        ((150, 10),
            ((-93,431),(-103,390),(-111,387),(-309,357),(-346,334),(-350,312),(-345,302),(-317,278),
             (-300,274),(-242,302),(-124,326),(-119,326),(-117,318),(-129,254),(-199,238),(-216,230),
             (-242,209),(-244,202),(-237,178),(-225,169),(-209,162),(-193,162),(-169,175),(-155,178),
             (-151,173),(-169,127),(-250,96),(-274,81),(-273,56),(-257,42),(-241,43),(-213,53),
             (-246,-7),(-306,-81),(-401,-182),(-474,-245),(-478,-256),(-472,-258),(-459,-253),
             (-328,-182),(-294,-155),(-218,-82),(-196,-73),(-197,-84),(-187,-97),(-185,-110),
             (-185,-208),(-188,-306),(-200,-359),(-190,-396),(-178,-424),(-164,-438),(-158,-437),
             (-146,-415),(-142,-382),(-116,-372),(-43,-360),(-33,-354),(-22,-329),(-26,-300),(-32,-290),
             (-41,-287),(-148,-313),(-146,-235),(-142,-229),(-44,-203),(-35,-182),(-33,-159),(-35,-144),
             (-43,-136),(-55,-135),(-147,-157),(-143,-83),(-115,-64),(-45,-48),(31,-51),(35,-188),
             (30,-321),(19,-356),(-24,-375),(-31,-383),(-30,-390),(-21,-393),(1,-435),(39,-478),
             (84,-433),(101,-386),(112,-309),(107,-223),(110,-175),(118,-132),(128,-113),(256,-228),
             (292,-250),(332,-268),(346,-269),(361,-266),(412,-247),(465,-243),(476,-232),(478,-218),
             (475,-207),(449,-182),(287,-115),(220,-74),(171,-34),(117,20),(88,56),(82,70),(75,74),
             (75,86),(95,88),(140,73),(163,74),(172,100),(168,131),(163,140),(129,145),(32,145),(8,169),
             (-1,173),(-18,165),(-29,150),(-57,146),(-63,149),(-49,189),(-38,201),(45,193),(56,198),
             (64,217),(71,259),(66,268),(-13,270),(-36,274),(-32,304),(-25,324),(-16,333),(-9,335),
             (212,321),(223,325),(227,336),(227,375),(221,388),(192,394),(-13,393),(-16,435),(-45,470),
             (-58,478),(-71,474),(-80,465),(-10,85),(39,2),(-10,12),(-34,11),(-96,1),(-154,-18),
             (-146,0),(-76,87),(-36,94),(-21,92),),
            ((146,148,149),(148,146,147),(0,144,145),(141,142,143),(143,140,141),(140,138,139),
             (129,130,131),(127,128,129),(132,133,126),(119,120,121),(122,118,119),(115,116,117),
             (117,114,115),(114,112,113),(109,107,108),(100,101,98),(98,99,100),(102,97,98),(94,95,96),
             (96,93,94),(75,91,106),(85,86,78),(83,84,85),(78,82,83),(82,80,81),(82,78,79),(68,69,70),
             (70,67,68),(70,65,66),(59,60,61),(61,58,59),(58,56,57),(50,51,52),(152,153,74),
             (75,151,152),(62,63,47),(53,54,49),(62,47,48),(44,42,43),(34,38,39),(35,37,38),(37,35,36),
             (28,29,30),(26,27,28),(31,25,26),(15,19,20),(16,18,19),(18,16,17),(22,14,15),(3,6,7),
             (4,5,6),(6,3,4),(146,149,0),(0,145,146),(138,140,143),(143,137,138),(131,132,129),
             (119,121,122),(112,114,117),(117,111,112),(101,102,98),(103,93,96),(77,78,86),(79,80,82),
             (66,67,70),(71,64,65),(56,58,61),(61,55,56),(152,74,75),(46,47,63),(64,71,46),(33,34,39),
             (38,34,35),(28,30,26),(20,21,15),(19,15,16),(7,8,3),(9,10,2),(0,1,144),(143,144,137),
             (129,132,127),(110,111,118),(117,118,111),(102,103,97),(96,97,103),(87,88,77),(85,78,83),
             (65,70,71),(61,62,55),(45,46,71),(39,40,33),(30,31,26),(15,21,22),(23,13,14),(8,9,3),
             (136,144,1),(144,136,137),(126,127,132),(150,109,110),(92,93,103),(76,77,88),(86,87,77),
             (46,63,64),(62,54,55),(72,44,45),(40,41,33),(156,25,31),(14,22,23),(2,3,9),(135,136,1),
             (13,125,126),(110,118,150),(103,104,92),(88,89,76),(49,50,53),(52,53,50),(42,44,72),
             (32,33,41),(24,13,23),(11,2,10),(12,134,135),(24,124,125),(159,150,118),(91,92,104),
             (89,90,76),(48,49,54),(72,155,42),(41,42,32),(1,2,11),(135,1,11),(24,25,124),(151,107,109),
             (104,105,91),(75,76,90),(54,62,48),(32,42,155),(155,31,32),(135,11,12),(118,122,159),
             (105,106,91),(90,91,75),(45,71,72),(31,155,156),(133,134,12),(151,75,106),(73,155,72),
             (157,25,156),(12,13,133),(154,155,73),(124,25,157),(126,133,13),(73,74,154),(123,124,157),
             (13,24,125),(153,154,74),(157,158,123),(106,107,151),(122,123,158),(109,150,151),
             (158,159,122),),
        ),
    ),
    '律': (
        ((17,),
            ((-255,-48),(-266,-53),(-276,-65),(-285,-113),(-303,-317),(-298,-334),(-275,-366),
             (-262,-374),(-249,-375),(-225,-362),(-214,-348),(-212,-333),(-222,-306),(-224,-285),
             (-218,-102),(-225,-65),(-232,-54),),
            ((0,15,16),(3,13,14),(9,10,11),(6,8,9),(8,6,7),(12,4,5),(1,2,15),(15,0,1),(2,14,15),
             (9,11,12),(12,5,6),(2,3,14),(4,12,13),(9,12,6),(13,3,4),),
        ),
        ((16,),
            ((-251,103),(-302,35),(-452,-142),(-478,-181),(-462,-182),(-444,-173),(-344,-94),(-297,-65),
             (-228,3),(-156,87),(-148,107),(-148,127),(-156,155),(-169,173),(-187,181),(-205,178),),
            ((13,14,15),(15,12,13),(0,10,11),(0,1,8),(1,6,7),(2,4,5),(4,2,3),(11,15,0),(15,11,12),
             (1,2,6),(5,6,2),(9,10,0),(7,8,1),(8,9,0),),
        ),
        ((116, 9, 5),
            ((77,450),(67,370),(1,351),(-14,341),(-20,326),(-6,316),(8,312),(67,334),(72,301),(69,264),
             (46,256),(0,254),(-89,236),(-136,220),(-150,212),(-154,204),(-143,188),(-131,183),
             (-92,182),(-11,206),(64,218),(65,186),(59,157),(-29,126),(-53,107),(-57,93),(-54,81),
             (-21,61),(55,71),(60,53),(60,-5),(-40,-29),(-59,-39),(-68,-60),(-47,-74),(-28,-78),
             (-5,-77),(33,-68),(57,-69),(64,-93),(61,-123),(47,-130),(-109,-160),(-151,-175),
             (-160,-181),(-162,-188),(-150,-210),(-139,-219),(-112,-228),(16,-200),(58,-195),(62,-199),
             (66,-409),(82,-465),(99,-478),(113,-474),(125,-462),(134,-443),(150,-379),(158,-212),
             (163,-186),(190,-183),(299,-187),(423,-202),(441,-201),(454,-192),(463,-175),(464,-156),
             (457,-140),(445,-126),(431,-119),(250,-114),(154,-121),(157,-74),(164,-62),(180,-56),
             (299,-54),(307,-50),(314,-39),(317,-22),(313,-5),(301,11),(279,23),(164,8),(159,38),
             (168,92),(268,94),(299,111),(314,141),(312,149),(298,167),(274,178),(275,182),(296,193),
             (311,220),(372,223),(413,206),(445,198),(465,208),(473,219),(478,242),(468,258),(448,266),
             (343,273),(356,295),(359,320),(348,342),(316,361),(258,372),(170,376),(158,425),(142,455),
             (137,461),(109,476),(99,478),(91,474),(168,334),(207,338),(219,329),(221,315),(211,275),
             (200,270),(175,271),(168,276),(166,288),(196,226),(219,176),(203,172),(165,175),(171,224),),
            ((113,114,115),(0,111,112),(0,110,111),(104,106,107),(104,105,106),(107,103,104),
             (99,101,102),(101,99,100),(102,97,98),(102,95,96),(94,92,93),(87,89,90),(89,87,88),
             (127,128,85),(83,84,30),(128,129,20),(29,30,84),(80,81,76),(76,79,80),(76,77,78),
             (82,75,76),(67,68,63),(63,68,69),(63,66,67),(63,64,65),(70,71,62),(53,56,57),(53,55,56),
             (55,53,54),(58,51,52),(46,47,43),(43,45,46),(45,43,44),(49,41,42),(34,35,31),(32,33,34),
             (34,31,32),(24,26,27),(26,24,25),(28,22,23),(16,17,13),(14,15,16),(16,13,14),(19,11,12),
             (2,3,5),(5,3,4),(7,1,2),(115,0,113),(112,113,0),(119,103,107),(98,99,102),(102,96,97),
             (90,91,87),(85,86,127),(20,21,128),(81,82,76),(78,79,76),(69,70,63),(65,66,63),(57,58,52),
             (57,52,53),(42,43,47),(47,48,42),(35,36,31),(37,38,30),(23,24,27),(17,18,13),(18,12,13),
             (5,6,2),(0,1,110),(119,107,108),(102,103,95),(126,127,86),(122,123,129),(82,83,75),
             (62,63,70),(58,59,51),(48,49,42),(36,37,31),(27,28,23),(18,19,12),(19,10,11),(6,7,2),
             (1,109,110),(94,95,103),(86,87,91),(129,125,122),(83,74,75),(61,62,71),(60,51,59),
             (49,50,41),(30,31,37),(85,128,22),(19,20,10),(116,109,1),(86,91,126),(125,121,122),
             (38,39,73),(71,72,61),(40,50,51),(50,40,41),(74,83,30),(128,21,22),(20,9,10),(1,7,116),
             (91,92,126),(120,121,125),(30,38,73),(72,60,61),(72,40,51),(22,28,85),(124,116,8),
             (7,8,116),(125,126,92),(92,120,125),(39,72,73),(51,60,72),(123,124,9),(8,9,124),
             (92,94,120),(73,74,30),(72,39,40),(129,123,9),(103,119,120),(84,85,29),(120,94,103),
             (28,29,85),(108,118,119),(9,20,129),(117,118,108),(117,109,116),(108,109,117),),
        ),
        ((15,),
            ((-154,424),(-247,314),(-262,290),(-344,207),(-356,191),(-359,174),(-319,183),(-268,213),
             (-199,262),(-167,292),(-94,348),(-89,359),(-92,373),(-121,417),(-144,426),),
            ((0,13,14),(10,11,12),(0,1,9),(2,3,7),(4,5,6),(6,3,4),(12,0,10),(12,13,0),(7,8,2),(6,7,3),
             (9,10,0),(1,2,8),(8,9,1),),
        ),
    ),
    '动': (
        ((115, 19),
            ((220,436),(159,230),(151,215),(145,212),(68,197),(63,205),(59,244),(52,258),(39,265),
             (-60,260),(-201,241),(-262,227),(-402,188),(-475,156),(-478,147),(-463,119),(-432,98),
             (-404,86),(-390,90),(-367,111),(-348,121),(-285,147),(-256,152),(-265,130),(-331,24),
             (-380,-36),(-406,-55),(-415,-70),(-420,-91),(-421,-135),(-408,-164),(-403,-191),
             (-392,-198),(-342,-192),(-281,-169),(-191,-121),(-120,-62),(-92,-113),(-73,-129),
             (-54,-134),(-35,-127),(-13,-98),(-2,-56),(-4,-39),(-11,-27),(-35,4),(-79,45),(-104,62),
             (-117,63),(-156,61),(-164,58),(-169,45),(-169,35),(-143,-28),(-183,-49),(-240,-68),
             (-287,-77),(-318,-75),(-310,-61),(-293,-49),(-232,27),(-169,123),(-200,151),(-218,155),
             (-219,163),(-151,176),(-57,185),(-25,184),(39,172),(44,163),(38,139),(48,129),(63,122),
             (81,121),(122,132),(114,98),(84,17),(32,-86),(-24,-179),(-54,-221),(-126,-305),(-138,-314),
             (-153,-338),(-231,-423),(-260,-462),(-267,-478),(-197,-432),(-186,-430),(-180,-421),
             (-95,-363),(-21,-308),(-17,-300),(-5,-295),(74,-224),(144,-279),(153,-321),(160,-331),
             (186,-344),(224,-350),(264,-333),(302,-306),(357,-250),(384,-207),(444,-68),(468,32),
             (478,131),(471,150),(459,164),(428,179),(409,194),(273,214),(309,329),(329,414),(249,478),
             (238,470),(270,146),(302,148),(345,143),(344,102),(326,36),(300,-19),(262,-126),(232,-175),
             (210,-193),(172,-207),(141,-206),(108,-186),(103,-177),(106,-168),(201,2),(214,42),
             (222,51),(234,101),(249,137),),
            ((112,113,114),(0,111,112),(117,108,109),(105,106,107),(118,104,105),(101,102,122),
             (123,99,100),(94,98,99),(95,96,97),(97,94,95),(79,91,92),(80,89,90),(88,86,87),(86,84,85),
             (88,82,83),(89,80,81),(128,76,77),(104,118,119),(75,130,131),(76,128,129),(77,127,128),
             (71,72,69),(69,70,71),(23,61,62),(24,59,60),(49,51,52),(51,49,50),(46,47,48),(53,45,46),
             (42,43,44),(37,41,42),(38,39,40),(40,37,38),(57,29,30),(30,32,33),(32,30,31),(30,33,57),
             (57,25,26),(16,17,18),(12,15,16),(15,13,14),(21,11,12),(67,8,9),(6,7,8),(67,5,6),
             (114,0,112),(1,110,111),(107,108,105),(119,103,104),(100,101,122),(97,98,94),(82,88,89),
             (83,86,88),(83,84,86),(90,91,79),(78,127,77),(75,76,129),(129,130,75),(72,73,69),
             (23,60,61),(48,49,52),(53,46,48),(36,37,42),(40,41,37),(57,28,29),(33,34,57),(57,58,25),
             (18,19,16),(12,13,15),(65,66,9),(111,0,1),(121,122,102),(81,82,89),(79,80,90),(93,126,127),
             (131,132,75),(132,74,75),(4,69,73),(24,58,59),(52,53,48),(42,44,36),(56,57,34),(58,24,25),
             (16,19,12),(64,10,11),(2,110,1),(78,79,92),(127,78,93),(132,133,74),(4,68,69),(62,63,23),
             (36,45,53),(44,45,36),(19,20,12),(133,110,2),(92,93,78),(2,3,74),(27,28,57),(53,54,36),
             (20,21,12),(109,110,117),(125,126,93),(73,74,4),(35,36,54),(21,22,11),(116,117,110),
             (93,94,125),(74,133,2),(54,55,35),(124,125,94),(5,67,68),(34,35,55),(123,124,94),
             (55,56,34),(99,123,94),(26,27,57),(100,122,123),(60,23,24),(102,103,121),(22,23,63),
             (120,121,103),(63,64,22),(119,120,103),(11,22,64),(108,118,105),(10,64,65),(108,117,118),
             (9,10,65),(115,116,110),(9,66,67),(133,115,110),(8,67,6),(74,3,4),(68,4,5),),
        ),
        ((13,),
            ((-145,411),(-180,411),(-296,382),(-327,368),(-307,326),(-277,294),(-271,291),(-208,308),
             (-130,318),(-104,326),(-95,365),(-96,391),(-101,404),),
            ((0,11,12),(8,9,10),(1,7,8),(7,5,6),(2,3,4),(8,0,1),(10,11,0),(0,8,10),(2,4,5),(1,2,7),
             (5,7,2),),
        ),
    ),
    '求': (
        ((55,),
            ((-392,-383),(-71,-179),(-73,-327),(-77,-334),(-97,-340),(-239,-337),(-211,-408),
             (-193,-478),(-102,-476),(-30,-466),(7,-451),(27,-439),(42,-423),(59,-387),(65,-343),
             (66,-72),(120,-155),(196,-247),(252,-301),(282,-325),(314,-348),(380,-388),(420,-332),
             (478,-268),(419,-239),(364,-204),(288,-143),(240,-96),(334,-6),(425,91),(307,174),(249,95),
             (163,1),(124,63),(93,121),(66,184),(66,196),(449,196),(449,326),(343,326),(387,375),
             (317,420),(200,478),(122,393),(242,326),(66,326),(66,472),(-71,472),(-71,326),(-445,326),
             (-445,196),(-71,196),(-71,-37),(-323,-179),(-478,-261),),
            ((0,53,54),(51,49,50),(48,46,47),(44,42,43),(39,40,41),(39,37,38),(31,29,30),(32,27,28),
             (24,22,23),(22,20,21),(25,18,19),(27,16,17),(12,13,3),(3,11,12),(3,9,10),(6,7,8),(6,4,5),
             (1,53,0),(51,48,49),(48,45,46),(41,42,44),(44,36,37),(28,29,31),(20,22,24),(25,19,20),
             (32,15,16),(2,3,13),(4,8,9),(8,4,6),(1,52,53),(51,45,48),(41,44,39),(31,32,28),(20,24,25),
             (26,17,18),(9,3,4),(36,45,51),(37,39,44),(18,25,26),(10,11,3),(35,36,51),(45,36,44),
             (17,26,27),(13,14,2),(34,35,51),(16,27,32),(1,2,14),(51,52,34),(33,15,32),(33,34,52),
             (52,15,33),(14,15,1),(52,1,15),),
        ),
        ((8,),
            ((-193,43),(-269,123),(-315,166),(-415,95),(-325,-3),(-282,-58),(-258,-98),(-149,-17),),
            ((5,6,7),(1,2,3),(4,5,0),(7,0,5),(3,4,1),(0,1,4),),
        ),
    ),
    '卓': (
        ((24, 4, 4),
            ((-77,-159),(-77,-210),(-478,-210),(-478,-331),(-77,-331),(-77,-478),(67,-478),(67,-331),
             (478,-331),(478,-210),(67,-210),(67,-159),(381,-159),(381,250),(57,250),(57,301),(430,301),
             (430,413),(57,413),(57,478),(-86,478),(-86,250),(-377,250),(-377,-159),(-238,-4),(237,-4),
             (237,-53),(-238,-53),(-238,144),(237,144),(237,96),(-238,96),),
            ((24,22,23),(25,31,24),(23,27,24),(18,19,20),(18,16,17),(10,8,9),(7,5,6),(4,2,3),(0,27,23),
             (25,30,31),(31,22,24),(20,21,18),(18,15,16),(10,7,8),(7,4,5),(4,1,2),(11,26,27),(28,22,31),
             (21,15,18),(10,4,7),(27,0,11),(21,22,28),(21,14,15),(1,4,10),(14,21,28),(10,11,1),
             (28,29,14),(0,1,11),(29,13,14),(12,26,11),(30,13,29),(25,26,12),(25,13,30),(12,13,25),),
        ),
    ),
    '越': (
        ((90, 25),
            ((-452,182),(-452,64),(-265,64),(-265,-202),(-284,-169),(-309,-108),(-309,5),(-417,11),
             (-418,-130),(-429,-243),(-447,-323),(-478,-396),(-437,-426),(-417,-448),(-393,-478),
             (-353,-391),(-329,-301),(-299,-340),(-279,-360),(-235,-394),(-185,-419),(-129,-436),
             (-68,-447),(35,-454),(428,-455),(452,-376),(478,-321),(148,-326),(195,-291),(260,-227),
             (277,-256),(293,-275),(311,-288),(330,-296),(351,-299),(393,-293),(409,-285),(424,-274),
             (436,-257),(453,-215),(468,-133),(425,-106),(385,-70),(378,-155),(372,-176),(365,-183),
             (356,-179),(348,-166),(334,-129),(379,-49),(408,14),(433,80),(455,148),(354,175),(332,106),
             (303,42),(289,209),(459,209),(459,321),(389,321),(454,357),(373,472),(285,427),(353,321),
             (284,321),(283,478),(166,478),(171,321),(-3,321),(-5,-70),(-10,-87),(-18,-101),(-45,-127),
             (-45,-38),(-148,-38),(-148,64),(-24,64),(-24,182),(-169,182),(-169,258),(-40,258),
             (-40,374),(-169,374),(-169,477),(-288,477),(-288,374),(-421,374),(-421,258),(-288,258),
             (-288,182),(170,-4),(113,-39),(113,209),(176,209),(192,39),(217,-102),(187,-137),
             (139,-184),(87,-223),(59,-240),(100,-285),(131,-326),(45,-326),(-38,-321),(-93,-313),
             (-148,-297),(-148,-155),(-45,-155),(-45,-139),(-17,-195),(1,-248),(17,-231),(65,-196),
             (200,-107),(183,-58),),
            ((88,86,87),(85,83,84),(82,80,81),(100,98,99),(56,93,94),(91,114,90),(91,112,113),
             (111,109,110),(108,106,107),(3,105,106),(75,76,77),(74,72,73),(67,65,66),(63,61,62),
             (61,59,60),(59,57,58),(51,52,53),(49,50,55),(95,48,49),(43,41,42),(43,39,40),(45,37,38),
             (45,34,35),(45,46,32),(46,31,32),(46,29,30),(100,101,27),(27,25,26),(27,23,24),(105,20,21),
             (105,19,20),(9,16,4),(13,14,15),(12,10,11),(5,6,7),(89,0,1),(88,85,86),(85,82,83),
             (82,79,80),(97,98,100),(113,114,91),(112,109,111),(77,78,75),(67,64,65),(63,59,61),
             (59,56,57),(53,54,51),(54,55,50),(40,41,43),(45,38,39),(35,36,45),(46,30,31),(24,25,27),
             (104,21,22),(3,4,16),(12,13,15),(15,10,12),(7,8,5),(1,2,89),(88,82,85),(28,97,100),
             (70,112,91),(71,108,109),(2,74,75),(63,56,59),(50,51,54),(39,43,44),(32,33,45),(103,22,23),
             (15,16,10),(4,5,8),(79,88,89),(88,79,82),(29,96,97),(3,106,74),(64,56,63),(39,44,45),
             (9,10,16),(78,79,89),(29,95,96),(72,74,106),(93,56,64),(36,37,45),(8,9,4),(89,2,78),
             (106,108,72),(64,67,93),(33,34,45),(16,17,3),(75,78,2),(71,72,108),(47,29,46),(105,3,17),
             (2,3,74),(109,112,71),(48,29,47),(17,18,105),(112,70,71),(95,29,48),(18,19,105),(69,70,91),
             (49,55,95),(21,104,105),(91,92,69),(22,103,104),(92,68,69),(23,102,103),(67,68,92),
             (23,101,102),(92,93,67),(23,27,101),(55,56,94),(27,28,100),(94,95,55),(97,28,29),),
        ),
    ),
    '、': (
        ((6,),
            ((-160,-135),(138,-478),(478,-174),(192,154),(-144,478),(-478,180),),
            ((0,4,5),(1,2,3),(3,0,1),(3,4,0),),
        ),
    ),
    '引': (
        ((31,),
            ((95,-183),(111,-10),(-288,-10),(-269,98),(96,98),(96,456),(-433,456),(-433,329),(-58,329),
             (-58,225),(-409,225),(-440,36),(-478,-136),(-62,-136),(-82,-260),(-94,-298),(-112,-323),
             (-136,-332),(-166,-335),(-344,-328),(-321,-360),(-303,-398),(-288,-448),(-285,-471),
             (-150,-472),(-74,-465),(-30,-455),(-11,-447),(25,-420),(50,-384),(74,-309),),
            ((27,28,16),(16,26,27),(16,25,26),(22,23,24),(20,18,19),(2,11,12),(3,9,10),(8,6,7),(13,0,1),
             (15,16,28),(17,24,25),(21,18,20),(8,5,6),(29,30,15),(22,18,21),(9,5,8),(18,22,24),
             (24,17,18),(9,4,5),(25,16,17),(9,3,4),(28,29,15),(10,11,3),(14,15,30),(11,2,3),(30,0,14),
             (12,13,2),(0,13,14),(1,2,13),),
        ),
        ((4,),
            ((319,478),(319,-478),(478,-478),(478,478),),
            ((0,2,3),(2,0,1),),
        ),
    ),
    '领': (
        ((58,),
            ((-203,-141),(-251,-222),(-304,-173),(-392,-239),(-281,-354),(-230,-414),(-192,-464),
             (-97,-386),(-169,-303),(-118,-221),(-65,-127),(-10,-9),(-94,44),(-115,37),(-193,37),
             (-113,95),(-161,149),(-220,206),(-288,164),(-238,231),(-208,279),(-108,166),(-53,94),
             (25,182),(25,-238),(141,-238),(141,138),(326,138),(326,-234),(449,-234),(449,232),
             (263,232),(296,312),(469,312),(469,428),(3,428),(3,312),(176,312),(148,232),(25,232),
             (25,189),(-29,254),(-154,381),(-127,444),(-240,478),(-285,381),(-346,285),(-418,199),
             (-478,145),(-436,109),(-390,58),(-336,110),(-298,152),(-244,93),(-199,37),(-391,37),
             (-391,-76),(-169,-76),),
            ((54,55,56),(49,50,51),(49,47,48),(42,43,44),(21,23,40),(40,38,39),(37,35,36),(32,33,34),
             (27,28,29),(26,24,25),(23,21,22),(46,18,19),(53,16,17),(16,14,15),(13,11,12),(0,9,10),
             (5,6,7),(1,2,3),(56,57,54),(47,49,51),(18,46,47),(44,45,42),(34,35,32),(29,30,27),
             (26,23,24),(41,42,20),(53,54,14),(10,11,13),(1,8,9),(7,8,5),(3,4,1),(51,52,47),(20,42,45),
             (37,32,35),(31,27,30),(40,23,26),(4,5,8),(8,1,4),(45,46,20),(31,32,37),(26,27,31),(9,0,1),
             (37,38,31),(10,57,0),(26,31,38),(13,57,10),(26,38,40),(13,14,57),(40,41,21),(14,54,57),
             (20,21,41),(14,16,53),(19,20,46),(17,18,53),(47,52,18),(18,52,53),),
        ),
        ((26,),
            ((428,-342),(300,-233),(251,-275),(266,-226),(279,-143),(285,-47),(289,106),(182,106),
             (180,-30),(174,-126),(160,-209),(142,-254),(118,-292),(85,-325),(42,-352),(-44,-386),
             (-8,-429),(19,-478),(100,-445),(144,-419),(189,-382),(207,-360),(235,-315),(346,-419),
             (393,-472),(478,-393),),
            ((23,24,25),(13,19,20),(13,14,18),(18,16,17),(16,14,15),(8,6,7),(11,22,2),(10,2,3),(2,0,1),
             (25,0,23),(20,21,12),(18,14,16),(5,6,8),(9,10,3),(2,23,0),(18,19,13),(8,9,5),(2,22,23),
             (20,12,13),(4,5,9),(3,4,9),(21,22,12),(2,10,11),(22,11,12),),
        ),
    ),
    '未': (
        ((41,),
            ((-135,-250),(-69,-178),(-69,-478),(72,-478),(72,-173),(140,-251),(224,-329),(313,-397),
             (382,-439),(433,-369),(478,-322),(410,-288),(366,-261),(280,-200),(201,-131),(131,-54),
             (452,-54),(452,80),(72,80),(72,196),(378,196),(378,330),(72,330),(72,478),(-69,478),
             (-69,330),(-367,330),(-367,196),(-69,196),(-69,80),(-443,80),(-443,-54),(-129,-54),
             (-198,-130),(-277,-199),(-387,-274),(-478,-321),(-432,-369),(-381,-437),(-311,-395),
             (-220,-328),),
            ((35,39,40),(39,37,38),(37,35,36),(32,30,31),(28,26,27),(25,23,24),(22,20,21),(15,16,17),
             (11,9,10),(9,7,8),(13,5,6),(1,2,3),(34,35,40),(39,35,37),(32,29,30),(28,25,26),(25,22,23),
             (22,19,20),(17,18,15),(7,9,11),(12,13,6),(3,4,1),(40,0,34),(28,22,25),(11,12,7),(14,4,5),
             (33,34,0),(19,22,28),(6,7,12),(0,1,33),(28,29,19),(13,14,5),(32,33,1),(18,19,29),(15,4,14),
             (1,4,32),(15,18,29),(32,4,15),(29,32,15),),
        ),
    ),
    '来': (
        ((44, 6, 6),
            ((-69,-478),(72,-478),(72,-183),(143,-264),(226,-341),(316,-407),(385,-447),(422,-395),
             (478,-334),(388,-288),(300,-231),(220,-165),(150,-91),(451,-91),(451,37),(267,37),
             (318,120),(367,210),(259,242),(413,242),(413,371),(72,371),(72,478),(-69,478),(-69,371),
             (-402,371),(-402,242),(-240,242),(-339,204),(-297,122),(-267,37),(-449,37),(-449,-91),
             (-146,-91),(-216,-163),(-298,-230),(-386,-287),(-478,-333),(-433,-380),(-384,-445),
             (-314,-405),(-224,-338),(-139,-261),(-69,-183),(231,37),(72,37),(72,242),(225,242),
             (187,145),(146,65),(-165,150),(-216,242),(-69,242),(-69,37),(-232,37),(-137,75),),
            ((40,41,36),(38,39,40),(38,36,37),(30,31,32),(29,27,28),(54,55,50),(29,54,50),(27,25,26),
             (24,22,23),(18,19,20),(18,16,17),(15,13,14),(9,7,8),(7,5,6),(10,11,3),(12,45,2),(44,48,49),
             (2,0,1),(35,36,41),(40,36,38),(32,33,30),(50,27,29),(50,51,27),(27,24,25),(24,21,22),
             (20,21,18),(44,15,16),(15,12,13),(5,7,9),(9,4,5),(18,47,48),(43,0,2),(41,42,35),(29,30,54),
             (51,24,27),(47,18,21),(9,10,4),(2,45,43),(34,35,42),(33,54,30),(52,24,51),(3,4,10),
             (53,33,43),(42,43,34),(33,53,54),(2,3,11),(43,33,34),(11,12,2),(43,45,53),(12,44,45),
             (45,46,53),(15,44,12),(46,52,53),(48,44,16),(46,24,52),(16,18,48),(21,24,46),(46,47,21),),
        ),
    ),
    '的': (
        ((45, 4, 4),
            ((-354,312),(-478,312),(-478,-454),(-348,-454),(-348,-380),(-59,-380),(-59,102),(28,41),
             (72,106),(122,198),(342,198),(334,-18),(324,-163),(313,-257),(302,-304),(286,-334),
             (265,-348),(253,-351),(172,-351),(75,-346),(98,-388),(108,-412),(122,-477),(247,-478),
             (296,-474),(357,-456),(390,-432),(417,-396),(427,-375),(440,-324),(449,-263),(467,-29),
             (478,321),(176,321),(218,445),(79,476),(46,370),(14,292),(-22,220),(-59,161),(-59,312),
             (-224,312),(-169,457),(-327,478),(-334,416),(-190,-73),(-190,-261),(-348,-261),(-348,-73),
             (-348,43),(-348,195),(-190,195),(-190,43),),
            ((44,42,43),(51,39,40),(33,34,35),(14,15,28),(27,28,15),(15,25,26),(16,24,25),(21,22,23),
             (20,18,19),(6,7,8),(46,47,4),(45,49,48),(4,2,3),(50,0,1),(41,42,44),(35,36,33),(28,29,14),
             (26,27,15),(18,21,23),(21,18,20),(39,6,8),(4,5,46),(45,52,49),(47,2,4),(44,0,41),
             (36,37,33),(29,30,13),(17,18,23),(45,46,5),(48,2,47),(40,41,51),(9,33,37),(23,24,17),
             (5,6,45),(1,2,48),(37,38,9),(24,16,17),(6,52,45),(48,49,1),(10,32,33),(25,15,16),(51,52,6),
             (49,50,1),(13,14,29),(41,0,50),(12,13,30),(50,51,41),(30,31,12),(6,39,51),(11,12,31),
             (38,39,8),(10,11,31),(8,9,38),(31,32,10),(33,9,10),),
        ),
        ((6,),
            ((263,-98),(137,78),(24,19),(132,-146),(171,-219),(293,-149),),
            ((0,4,5),(3,1,2),(3,4,0),(0,1,3),),
        ),
    ),
    '时': (
        ((6, 4, 4),
            ((-107,405),(-478,405),(-478,-386),(-348,-386),(-348,-303),(-107,-303),(-236,283),
             (-236,114),(-348,114),(-348,283),(-236,-5),(-236,-181),(-348,-181),(-348,-5),),
            ((11,12,4),(10,8,13),(4,2,3),(4,5,11),(10,7,8),(12,2,4),(10,11,5),(13,2,12),(5,0,10),
             (1,2,13),(0,7,10),(13,8,1),(0,6,7),(8,9,1),(9,6,0),(0,1,9),),
        ),
        ((25,),
            ((363,-406),(373,-368),(377,-316),(377,161),(478,161),(478,298),(377,298),(377,478),
             (235,478),(235,298),(-70,298),(-70,161),(235,161),(234,-327),(229,-336),(219,-341),
             (204,-342),(32,-340),(62,-408),(80,-478),(216,-474),(269,-467),(311,-453),(333,-441),
             (350,-425),),
            ((14,23,24),(14,21,22),(18,19,20),(18,16,17),(12,10,11),(9,7,8),(6,4,5),(14,0,1),(14,24,0),
             (15,20,21),(20,16,18),(12,9,10),(9,6,7),(6,3,4),(1,2,13),(15,16,20),(12,6,9),(12,13,2),
             (21,14,15),(3,6,12),(22,23,14),(2,3,12),(1,13,14),),
        ),
        ((6,),
            ((160,-58),(49,98),(-66,37),(28,-106),(80,-197),(204,-126),),
            ((0,4,5),(3,1,2),(3,4,0),(0,1,3),),
        ),
    ),
    '代': (
        ((40,),
            ((216,-119),(194,-4),(187,55),(470,95),(452,224),(174,185),(166,310),(162,466),(29,466),
             (44,167),(-145,140),(-126,10),(56,36),(77,-103),(101,-208),(132,-297),(162,-357),
             (178,-382),(216,-424),(260,-455),(285,-465),(338,-477),(357,-476),(375,-471),(406,-449),
             (431,-412),(442,-388),(466,-306),(478,-232),(418,-194),(371,-155),(361,-254),(350,-297),
             (342,-310),(332,-313),(312,-306),(293,-293),(276,-272),(259,-245),(236,-189),),
            ((31,29,30),(31,27,28),(24,25,34),(22,23,24),(34,21,22),(35,18,19),(36,17,18),(37,15,16),
             (0,13,14),(12,10,11),(6,7,8),(5,3,4),(28,29,31),(32,26,27),(22,24,34),(34,35,19),
             (39,14,15),(12,9,10),(8,9,6),(5,2,3),(27,31,32),(33,34,25),(36,16,17),(2,9,12),(9,5,6),
             (26,32,33),(1,12,13),(9,2,5),(25,26,33),(12,1,2),(20,21,34),(13,0,1),(19,20,34),(14,39,0),
             (18,35,36),(15,38,39),(16,36,37),(15,37,38),),
        ),
        ((15,),
            ((-311,-478),(-176,-478),(-176,249),(-127,341),(-87,432),(-212,474),(-252,384),(-319,269),
             (-396,164),(-437,119),(-478,79),(-442,19),(-406,-59),(-357,-8),(-311,45),),
            ((11,12,13),(11,9,10),(3,4,5),(6,7,2),(14,0,1),(13,14,11),(14,8,9),(5,6,3),(1,2,14),
             (9,11,14),(2,3,6),(7,14,2),(7,8,14),),
        ),
        ((9,),
            ((420,366),(371,425),(320,478),(222,415),(255,379),(303,318),(331,279),(350,244),(456,313),),
            ((6,7,8),(4,2,3),(5,6,0),(8,0,6),(1,2,4),(0,1,5),(4,5,1),),
        ),
    ),
    '青': (
        ((21, 4, 4),
            ((349,20),(-343,20),(-343,-478),(-201,-478),(-201,-322),(204,-322),(202,-359),(198,-365),
             (191,-368),(131,-370),(41,-367),(66,-420),(83,-474),(199,-472),(266,-463),(306,-448),
             (323,-436),(334,-422),(342,-403),(347,-380),(349,-352),(-201,-112),(-201,-75),(204,-75),
             (204,-112),(204,-236),(-201,-236),(-201,-198),(204,-198),),
            ((6,15,18),(15,17,18),(17,15,16),(7,13,14),(9,11,12),(11,9,10),(5,26,4),(28,21,27),(4,2,3),
             (6,7,14),(14,15,6),(12,13,9),(5,25,26),(28,24,21),(26,2,4),(18,19,6),(13,8,9),(1,2,26),
             (13,7,8),(26,27,1),(19,20,6),(27,21,1),(5,6,20),(21,22,1),(25,5,20),(23,1,22),(28,25,20),
             (23,0,1),(20,0,28),(24,0,23),(0,24,28),),
        ),
        ((24,),
            ((478,159),(69,159),(69,199),(376,199),(376,293),(69,293),(69,332),(424,332),(424,431),
             (69,431),(69,478),(-76,478),(-76,431),(-414,431),(-414,332),(-76,332),(-76,293),(-372,293),
             (-372,199),(-76,199),(-76,159),(-478,159),(-478,59),(478,59),),
            ((1,22,23),(22,20,21),(19,17,18),(15,13,14),(12,10,11),(9,7,8),(5,3,4),(23,0,1),(19,16,17),
             (15,12,13),(12,9,10),(9,6,7),(5,2,3),(1,20,22),(15,9,12),(2,20,1),(6,9,15),(19,20,2),
             (15,16,6),(2,5,19),(5,6,16),(16,19,5),),
        ),
    ),
    '年': (
        ((27, 4, 4),
            ((-473,-138),(-473,-267),(-11,-267),(-11,-478),(130,-478),(130,-267),(478,-267),(478,-138),
             (130,-138),(130,1),(395,1),(395,125),(130,125),(130,237),(420,237),(420,366),(-157,366),
             (-126,443),(-265,478),(-307,376),(-361,279),(-412,210),(-478,143),(-424,107),(-360,56),
             (-312,109),(-312,-138),(-299,125),(-223,237),(-11,237),(-11,125),(-175,-138),(-175,1),
             (-11,1),(-11,-138),),
            ((25,23,24),(23,21,22),(28,19,20),(26,31,32),(20,27,28),(16,17,18),(13,14,15),(12,10,11),
             (8,6,7),(5,3,4),(26,0,1),(25,21,23),(21,27,20),(30,27,32),(16,19,28),(18,19,16),(15,16,13),
             (12,9,10),(8,5,6),(5,2,3),(31,26,1),(25,27,21),(32,33,30),(28,29,16),(29,12,13),(8,2,5),
             (32,27,25),(13,16,29),(34,2,8),(25,26,32),(30,12,29),(8,9,34),(1,2,31),(33,12,30),
             (2,34,31),(9,12,33),(33,34,9),),
        ),
    ),
}
