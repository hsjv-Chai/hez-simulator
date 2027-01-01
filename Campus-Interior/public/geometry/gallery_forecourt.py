# SPDX-License-Identifier: GPL-3.0-or-later
"""The painted apron between the southwest entrance and the timber walk.

V53 at 52–69 s shows the line of blue bays turning west into the old lane.
The 79-frame solution shares 34 poses with the pergola. Carry the measured
paint and stone entrance with the timber frame. Taper the western end back
to the old lane and hold the five steps and the hall wall in place.
"""
from collections import Counter
from math import hypot, sin, cos, pi, tau
from random import Random

from mathutils import Vector, Matrix
from mathutils.geometry import delaunay_2d_cdt

from kit import Shape, scene, d
from survey_parts import beam, grain, require, section, tree
from gallery_fittings import TAG, finish
from gallery_surface import Finish, PREFIX
from gallery_south import RED, LOW
import gallery_pergola as pg

FLOOR = '木廊与西南门间的红蓝铺地'
KERB = '蓝线背弧条石与转角草坡'
DRAIN = '斜线北侧铸铁井盖'
NOTE = 'V53 校核红蓝地坪和石径口，沿用音乐厅前台阶与弧道花池。西端末两道白线、路边回弯及转角绿岛按既有西路接坡。'
# V53, both approaches. The first six axes use the front intersections
# from p34/36/38/40/46 and e61/63. The reverse edge has to meet the fixed
# timber kerb. Ease the last two bays into the existing western lane.
FRONT = ((-119.911,107.541),(-122.459,107.224),(-124.794,106.883),
         (-127.228,106.611),(-129.103,106.381),(-131.622,106.113),
         (-134.479,105.721),(-137.427,104.987))
BACK = (-117.428,-119.651,-121.701,-124.164,-126.067,-128.695,-131.487,-134.199)
GATE = (-126.45,102.25)
LIP = .112


def portal(x):
    return GATE[1]+.132*(x-GATE[0])


RIM = ((-120.38340,104.34746),(-121.187,103.527),(-121.791,103.113),
       (-122.575,102.884),(-124.164,portal(-124.164)+LIP),
       (-128.695,portal(-128.695)+LIP),(-131.487,101.585),(-134.199,101.054),
       (-135.459,100.712),(-136.426,100.312),(-137.054,99.861),
       (-137.418,99.319),(-137.533,98.721))
EDGE = (-114.73074,104.33112)
RIGHT = (-110.23644,106.55320)
# The west return crosses a retained below-grade road. Cap its old stone
# kerb, with a gentle change of level towards that side.
OUTLINE = (RIGHT,(-114.02990,109.98426),(-117.511,112.206),(-120.902,114.228),
           (-131.908,118.797),(-134.247,118.784),(-134.244,116.863),
           (-134.447,116.604),(-135.04,116.08),(-135.465,115.369),
           (-135.622,114.104),(-135.782,112.022),(-135.969,110.914),
           (-136.482,110.179),(-137.316,109.692),(-138.436,109.434),
           (-139.17,109.534),(-139.658,110.137),(-139.733,111.314),
           (-139.733,115.817),(-140.977,115.817),(-140.977,105.581),
           (-140.27,105.325),(-140.27,98.721))+RIM[::-1]+(EDGE,)


def originals():
    old = scene('31').objects[RED]
    require(len(old.data.vertices)==577 and scene('01').objects[RED]==old,'Old SW slab')
    return {RED:None}


def paint(label,base,thin):
    f = Finish('西南门·'+label,base,.775)
    raw,detail,rough = f.tile('concrete_floor_03',3.471,.28,.482)
    x,y,z = f.node('SeparateXYZ',f.pos).outputs[:3]
    grit,grain = f.noise(122.,3.),f.noise(491.,2.)
    skin = f.noise(2.36,4.,.725)
    mottled = f.noise(.961,5.,.696)
    worn = f.ramp(f.add(f.mul(skin,.42),f.mul(mottled,.58)),.526,.705,.0,thin)
    shade = f.mix(f.tint,(.305,.252,.206,1.),worn,'MIX')
    # Narrow dark expansion joints run beneath all three pigment layers.
    def groove(a,b,k):
        centre = f.add(f.add(f.mul(x,a),f.mul(y,b)),k)
        return f.math('ABSOLUTE',f.add(f.add(centre,-.5),f.mul(f.add(grit,-.5),.0035)))
    cut = f.math('MINIMUM',groove(.026,1.,-105.455),groove(.971,.479,69.862))
    seam = f.ramp(cut,.0016,.0048,.481,1.)
    value = f.mul(detail,seam,f.ramp(grit,.23,.753,.642,1.386),
                  f.ramp(grain,.24,.738,.693,1.192),f.ramp(mottled,.241,.76,.735,1.11))
    f.set('Base Color',f.mix(shade,value))
    f.set('Specular IOR Level',.28)
    f.set('Roughness',f.ramp(rough,.14,.97,.564,.91))
    f.relief(f.add(f.mul(seam,.469),f.add(f.mul(raw,.667),f.mul(grit,.265))),.00156,.64)
    return f.ready()


def height(x,y):
    a = max(.0,min(1.,(-x-133.036)/7.174))
    return LOW-.088*a*a*(3.-2.*a)


def border(t):
    for (x,y),(a,b) in zip((EDGE,)+RIM,RIM):
        if x>=t>=a:
            return (t,y+(b-y)*(t-x)/(a-x))
    raise ValueError(t)


def bands():
    # A strip is geometry in the same surface, not another plane above it.
    # Along the rim the ends share points with the boundary polyline.
    back = [border(x) for x in BACK]
    def line(e,a):
        x,y = e
        r = hypot(a[0]-x,a[1]-y)
        return ((a[1]-y)/r,(x-a[0])/r)
    d = [line(e,a) for e,a in zip(FRONT,back)]
    def point(j,s,t):
        x,y = FRONT[j]
        u,v = d[j]
        return x+u*s-v*t,y+v*s+u*t
    # Line half width about 59 mm. Continue through the rim; trimming is
    # done by the footprint. The last bay meets a continuous painted lane.
    white = []
    for j in range(len(FRONT)):
        white.append(tuple(point(j,u,v) for u,v in
                           ((-.059,-.011),(.059,-.011),(.059,7.7),(-.059,7.7))))
    for a,b in zip(FRONT,FRONT[1:]):
        u,v = line(a,b)
        white.append(tuple((x+u*s,y+v*s) for x,y,s in
                           ((*a,-.06),(*b,-.06),(*b,.06),(*a,.06))))
    return white


def inside(p,ring):
    x,y = p
    return sum((a>y)!=(b>y) and x<X+(Y-X)*(y-a)/(b-a)
               for (X,a),(Y,b) in zip(ring,ring[1:]+ring[:1]))%2==1


def panel():
    white = bands()
    x,y = border(BACK[0])
    end = 2.*x-FRONT[0][0],2.*y-FRONT[0][1]
    blue = (FRONT+((-139.72,109.),(-139.62,117.1),(-143.,117.1),
                   (-143.,97.),(-114.,97.),end))
    # Include both corners of each cross-cut. Work near the origin so the
    # CDT has enough precision for the short returns at paint intersections.
    xy,edges = [],[]
    for loop in [OUTLINE,blue]+white:
        k = len(xy)
        xy.extend((x+127.,y-107.) for x,y in loop)
        edges.extend((k+i,k+(i+1)%len(loop))for i in range(len(loop)))
    for i in range(1,14):
        for j in range(1,17):
            xy.append((-14.556+i*1.097,-8.529+j*1.066))
    pos,_,tri,*_ = delaunay_2d_cdt(xy,edges,[],0,.001,True)
    points = [(p.x-127.,p.y+107.)for p in pos]
    mats = [paint('红地',(.414,.103,.097),.579),
            paint('蓝地',(.036,.134,.296),.823),
            paint('旧白线',(.724,.708,.617),.592)]
    g = Shape()
    g.mats = mats
    ids,face,lookup = [],[],{}
    def vertex(i):
        if i not in lookup:
            lookup[i] = len(g.verts)
            x,y = points[i]
            g.verts.append((x,y,height(x,y)))
        return lookup[i]
    for a,b,c in tri:
        q = tuple(sum(points[i][j]for i in (a,b,c))/3 for j in range(2))
        if not inside(q,OUTLINE):
            continue
        idx = 2 if any(inside(q,w)for w in white) else int(inside(q,blue))
        face.append(tuple(vertex(i)for i in (a,b,c)))
        ids.append(idx)
    count = len(g.verts)
    g.verts += [(x,y,.006) for x,y,z in g.verts]
    uses = Counter()
    for a,b,c in face:
        uses.update(((a,b),(b,c),(c,a)))
    walls = [(a,a+count,b+count,b)for a,b in uses if (b,a) not in uses]
    g.faces = face+[tuple(i+count for i in f[::-1]) for f in face]+walls
    g.indices = ids+[0]*(len(face)+len(walls))
    g.smooth = [False]*len(g.faces)
    require(len(set(ids))==3 and all(n==1 for n in uses.values()),'Frontage paint winding')
    return g



# First metres of the stone walk, offset to the east before the bend.
# Keep the top of the turf below the treads. It rises into the shrubs
# clear of the two stone margins, then disappears under the older bank.
TRAIL = ((102.25,-126.450,.258),(101.63,-126.213,.277),
         (100.60,-126.042,.315),(99.67,-125.804,.343),
         (98.99,-125.362,.357),(97.94,-124.342,.411),
         (97.55,-124.062,.451))


def strip(x,y):
    for (v,a,h),(w,b,k) in zip(TRAIL,TRAIL[1:]):
        if y>=w:
            t = max(.0,(v-y)/(v-w))
            return abs(x-a-(b-a)*t),h+t*(k-h)
    return abs(x-TRAIL[-1][1]),TRAIL[-1][2]


def slope(x,y):
    at = max(RIM[-1][0],min(x,RIM[0][0]))
    edge = max(.0,border(at)[1]-LIP-y)
    t = max(.0,min(1.,(edge-.044)/1.93))
    z = .264+t*(.294+.052*sin(1.116*x)+.058*sin(y*2.371+x*.859))
    dist,h = strip(x,y)
    w = max(.0,min(1.,(dist-.932)/.614))
    z = min(z,h+(z-h)*w)
    if x>RIM[1][0]:
        z = min(z,.261+max(.0,-119.41-x)*.096)
    if x<-132.:
        z = min(z,.247+max(.0,x+137.417)*.114)
    # The timber apron turns back under this edge. Bury both laps.
    z += max(.0,min(1.,(x+119.94)/2.04))*(-.074-z)
    z += max(.0,min(1.,(98.842-y)/1.488))*(-.109-z)
    return z


def rimrow():
    # End cuts meet the two existing stone bands. Maintain the continuous
    # coping in front of the inset stone path, as in both directions of V53.
    for i,(x,y) in enumerate(RIM):
        a = max(0.,min(1.,(i-9)/3.))
        if not i:
            dx,dy = -.00027,-.097
        else:
            dx,dy = LIP*a,-LIP*(1.-a)
        yield (x+dx,y+dy)


def fringe(g,outer,inner,kerbs,low=.279):
    count = 0
    for j,(a,b) in enumerate(zip(outer,outer[1:])):
        c,d = inner[j:j+2]
        r = hypot(b[0]-a[0],b[1]-a[1])
        n = max(1,round(r/.584))
        def at(k):
            return tuple((x+(y-x)*k,v+(w-v)*k)for (x,v),(y,w) in ((a,b),(c,d)))
        for i in range(n):
            q,t = at(i/n)
            s,w = at((i+1)/n-(.005/r if i<n-1 else 0.))
            section(g,[q,s,w,t],.064,low,kerbs[(j+3*i)%4])
            if i<n-1:
                end,back = at((i+1)/n)
                section(g,[s,end,back,w],.071,low-.005,kerbs[-1])
            count += 1
    return count


def sodbank(g,ring,z,mat,dx=.224):
    # Use one ground surface under the bushes, including the spaces
    # between the two inherited paths.
    rng = Random(1531)
    dense = []
    for p,q in zip(ring,ring[1:]+ring[:1]):
        n = 1+int(hypot(p[0]-q[0],p[1]-q[1])/dx)
        dense.extend(tuple(a+(b-a)*k/n for a,b in zip(p,q))for k in range(n))
    xs,ys = zip(*dense)
    x0,x1,y0,y1 = min(xs),max(xs),min(ys),max(ys)
    a,b = round((x1-x0)/dx),round((y1-y0)/dx)
    xys = []
    for i in range(1,a):
        for j in range(1,b):
            p = x0+dx*(i+rng.uniform(-.251,.251)),y0+dx*(j+rng.uniform(-.251,.251))
            if inside(p,ring):
                xys.append(p)
    length = len(dense)
    pts = [(x+130.,y-105.) for x,y in dense+xys]
    edges = [(i,(i+1)%length)for i in range(length)]
    vv,_,tris,*_ = delaunay_2d_cdt(pts,edges,[],1,.0007,False)
    ps = [(p.x-130.,p.y+105.) for p in vv]
    vs = [(x,y,z(x,y))for x,y in ps]
    faces = []
    used = Counter()
    for i,j,k in tris:
        if not inside(tuple(sum(ps[m][d]for m in (i,j,k))/3 for d in range(2)),ring):
            continue
        used.update(((i,j),(j,k),(k,i)))
        faces.append((i,j,k))
    n = len(vs)
    vs.extend((x,y,-.293) for x,y in ps)
    faces += [(k+n,j+n,i+n)for i,j,k in faces]
    faces.extend((i,i+n,j+n,j) for i,j in used if (j,i)not in used)
    g.solid(vs,faces,mat)


def verge(st):
    from gallery_surface import stone, sod
    from gallery_iron import light_body
    bank = list(rimrow())
    g = Shape()
    kerbs = [stone('西南门蓝线条石'+str(i),(.206*k,.179*k,.158*k),1.171,.325,.00268)
             for i,k in enumerate((.837,1.13,1.,.975,.361))]
    count = fringe(g,RIM,bank,kerbs,.284)
    soil = d.materials.get(PREFIX+'短草与裸土') or sod()
    ring = bank+[(-137.283,97.73),(-135.75,97.291),(-124.809,97.312),
                 (-120.129,97.321),(-117.986,99.381),(-117.847,102.483),
                 (-118.023,104.126),(-119.349,104.203)]
    sodbank(g,ring,slope,soil)
    # A rounded island in front of the old rectangular plant bed.
    lip = OUTLINE[6:20]
    back = []
    for i,(x,y) in enumerate(lip):
        u = Vector(lip[min(len(lip)-1,i+1)])-Vector(lip[max(0,i-1)])
        u.normalize()
        back.append((x+.106*u.y,y-.106*u.x))
    count += fringe(g,lip,back,kerbs,.262)
    sodbank(g,back+[(-137.077,116.14)],lambda x,y:.249+.01*sin(x*4.2+y*3.8),soil)
    ob = st.add('西南红坪',KERB,g,note=NOTE)
    ob['条石段数'] = count
    lamp = light_body(.056,1.099)
    x,y = -124.483,102.168
    z = slope(x,y)
    lamp.verts = [(x+a,y+b,z+c-.014)for a,b,c in lamp.verts]
    st.add('西南红坪','坡侧镂花地灯',lamp,note='木廊旁七道斜列外，通向亭侧小径的矮灯。')
    return ob


def hardware(st):
    # Only the visible circular cover is specified, no assumed text.
    x,y = -137.802,108.112
    z = height(x,y)+.006
    base = finish('路口铁箍',(.088,.067,.051),.687,.51)
    grate = finish('井盖粗铸面',(.154,.127,.113),.813,.44)
    grip = finish('井盖防滑齿',(.233,.212,.188),.611,.54)
    for m in (base,grate,grip):
        grain(m,153.,.00164,.433)
    g = Shape()
    g.rod((x,y,z-.028),(x,y,z),.409,base,56)
    g.rod((x,y,z),(x,y,z+.003),.391,grate,56)
    for j in range(56):
        a,b = tau*j/56,tau*(j+1)/56
        for r in (.368,.23):
            beam(g,(x+cos(a)*r,y+sin(a)*r,z+.004),
                   (x+cos(b)*r,y+sin(b)*r,z+.004),.007,.0033,grip)
    for u in range(-6,7):
        for v in range(-6,7):
            if hypot(u,v)>6.83 or hypot(u,v)<.66:
                continue
            X,Y = x+.05*u,y+.05*v
            a = .009 if (u+v)%2 else -.009
            beam(g,(X-.012,Y-a,z+.004),(X+.012,Y+a,z+.004),.011,.003,grip)
    for k in (-1.,1.):
        g.rod((x+.283*k,y,z+.003),(x+.283*k,y,z+.006),.023,base,12)
    # The circular iron sits on a graded lane. Follow its tangent all the
    # way to the rim so the western lip cannot show daylight or sink.
    rise = (height(x+.02,y)-height(x-.02,y))/.04
    g.verts = [(a,b,h+(a-x)*rise) for a,b,h in g.verts]
    st.add('西南红坪',DRAIN,g,note='V53 转角的圆形窨井盖。位置随既有楼角调整，纹理和孔位为示意。')


def install(st):
    g = panel()
    ob = st.add('西南红坪',FLOOR,g,note=NOTE)
    ob['白线轴数'] = len(FRONT)
    ob['门前沿用标高'] = LOW
    verge(st)
    hardware(st)


def routes():
    from gallery_south import routes as stairs
    from gallery_pergola import walk
    porch = stairs()['south_main'][0]
    cross = [(-138.774,108.576),(-136.864,108.417),(-134.734,108.223),
             (-129.217,107.628),(-124.858,107.316),(-121.49,106.534),
             (-119.57,106.287),(-116.655,106.207)]
    street = [(-126.45,102.687),(-126.076,105.311),(-125.815,108.694)]
    def sample(line):
        return [(x,y,height(x,y))for x,y in line]
    return {'plaza':sample(cross)+[walk(-2.),walk(-1.14),walk(-.49)],
            'plaza_stairs':sample(street)+[porch],
            'plaza_link':[porch]+sample([(-123.49,109.732),(-120.86,108.26),
                                         (-118.84,106.811),(-116.655,106.207),(-114.354,106.062)])}


def verify():
    sc = scene('31')
    ob = sc.objects[TAG+FLOOR]
    require(RED in scene('01').objects and RED not in sc.objects and
            list(ob.users_scene)==[sc],'Plaza scope')
    mat = ob.data.materials
    require(len(mat)==3 and ob['白线轴数']==8,'Plaza paint')
    usage = Counter(tuple(sorted(e)) for p in ob.data.polygons for e in p.edge_keys)
    require(usage and set(usage.values())=={2},'Plaza seam')
    surf = tree([ob],Matrix.Identity(4))
    probes = []
    for j,p in enumerate(FRONT):
        a,b = p
        x,y = p[0]+.014,p[1]-.024
        probes.append((x,y,2))
        if j:
            u,v = FRONT[j-1]
            probes.extend((((a+u)/2,(b+v)/2+.47,0),((a+u)/2+.094,(b+v)/2-.24,1)))
    for x,y,i in probes:
        p,_,idx,_ = surf.ray_cast((x,y,.44),(0.,0.,-1.),.41)
        require(p and abs(p.z-height(x,y))<.012 and
                ob.data.polygons[idx].material_index==i,'Line position '+str((x,y,i,idx)))
    soil = sc.objects[TAG+KERB]
    require(soil['条石段数']>30 and TAG+DRAIN in sc.objects,'SW edging')
    # Check the physical hand-offs as well as the paint. One trace follows
    # the entire fold; the second crosses the inner lip at the stone walk.
    from gallery_approach import SOUTH, world
    from gallery_wood import SIDE_GATE, portal as gate_post
    mx = pg.basis()
    for s,corner in ((pg.LEFT,RIGHT),(pg.TURN,EDGE),(pg.LAST,RIM[0])):
        p = mx@Vector((s,pg.rim(s),pg.TOP))
        require(hypot(p.x-corner[0],p.y-corner[1])<.001,'Timber kerb position')
    require(hypot(*(a-b for a,b in zip(world(SOUTH[1],LOW),RIGHT)))<.001,
            'Garden turn at timber kerb')
    for i in range(74):
        s = pg.LEFT+(pg.LAST-pg.LEFT)*(i+.5)/74.
        x,y,_ = mx@Vector((s,pg.rim(s)-.008,pg.TOP))
        p = surf.ray_cast((x,y,.44),(0.,0.,-1.),.31)[0]
        require(p and abs(p.z-LOW)<.001,'Apron hand-off '+str(i))
    require(SIDE_GATE==GATE,'Stone entry moved')
    soil_surface = tree([soil],Matrix.Identity(4))
    for t in (-.65,-.34,.0,.34,.65):
        x = GATE[0]+t
        y = portal(x)
        a,b,_ = mx@Vector((*gate_post(x),.0))
        require(hypot(x-a,y-b)<.001 and abs(border(x)[1]-y-LIP)<.001,
                'Oblique kerb at pavilion walk')
        p = soil_surface.ray_cast((x,y+.5*LIP,.44),(0.,0.,-1.),.31)[0]
        require(p and .278<p.z<.285,'Pavilion kerb surface')
    return dict(hand_offs=79,kerb_pieces=soil['条石段数'],checks=len(probes),stripes=len(FRONT),slanted=len(FRONT)-1)
