# SPDX-License-Identifier: GPL-3.0-or-later
"""A shared station system for the curved walk, its ceiling, road and stone edge.

The rocket display and laboratory sign identify a single return in three
sequences. The two fixed endpoints are the laboratory and the teaching stair.
The middle of the arc is an interpolation, not an independent survey.
"""
from math import atan2
import numpy as np
from mathutils import Vector, Matrix
from kit import scene, Shape
from survey_parts import place, transform, section, beam, require
from gallery_surface import PREFIX, stone
from gallery_cases import splice


# Station in the retained 01 arc, old pair of column axes and new pair.
# The initial control fixes the edge beside the first lab step, before O0.
ST = np.array([-.484,.1367,4.630,9.114,13.800,19.395,25.3438,31.36,37.364])
PREVIOUS = np.array([
    [-74.236,137.690,-73.928,142.433],
    [-73.574,138.206,-73.319,141.836],
    [-69.053,137.584,-68.315,141.147],
    [-64.664,136.350,-63.446,139.780],
    [-60.300,134.418,-58.609,137.642],
    [-55.600,131.193,-53.412,134.102],
    [-51.310,126.940,-48.410,129.310],
    [-47.790,121.960,-44.590,123.900],
    [-45.021,116.537,-41.575,117.997]])
SITES = np.array([
    [-73.115,141.437,-73.072,147.802],
    [-72.498,142.051,-72.5994,147.622],
    [-65.798,141.328,-64.931,145.656],
    [-59.414,139.535,-57.678,143.61],
    [-55.542,137.057,-52.905,140.506],
    [-52.547,133.542,-49.146,135.892],
    [-50.312,128.424,-46.756,129.969],
    PREVIOUS[-2],PREVIOUS[-1]])
# The back of the first span meets the laboratory lintel rather than
# running behind the door. Suppress the small overhang on the wall.
DELTA = SITES-PREVIOUS
DELTA[1,2:] = [.701,5.374]
RATE = np.gradient(DELTA,ST,axis=0)
RATE[0] = [.0,.0,.0,.0]
RATE[1] = [.05,-.011,.08,-.02]
RATE[-2:] = 0.


def pair_locations():
    return [(Vector((x,y)),Vector((u,v))) for x,y,u,v in SITES[1:]]


def rise(s):
    k = min(1.,max(0.,(s-9.)/22.36))
    return .484*(1.-k*k*(3.-2.*k))


def shift_at(s,d):
    """Cubic displacement along each edge and linear across the deck.
    Interpolate the width only between columns to retain the coping thickness.
    """
    j = np.clip(np.searchsorted(ST,s,side='right')-1,0,len(ST)-2)
    h = ST[j+1]-ST[j]
    u = np.clip((s-ST[j])/h,0.,1.)
    t = u*u*(3.-2.*u)
    q = (DELTA[j]+(DELTA[j+1]-DELTA[j])*t[...,None]+
         ((1.-u)**2*u*h)[...,None]*RATE[j]-((1.-u)*u*u*h)[...,None]*RATE[j+1])
    w = np.clip((-d-.57)/3.64,0.,1.)
    return q[...,:2]+(q[...,2:]-q[...,:2])*w[...,None]


def coordinates(arc,xy):
    """Invert the tapered source polyline continuously across segment joins."""
    vertices = np.array([a[:2] for a in arc.points])
    normals = np.array([a[:2] for a in arc.normals])
    stations = np.array(arc.station)
    tangents = np.diff(vertices,axis=0)/np.diff(stations)[:,None]
    slopes = np.diff(normals,axis=0)/np.diff(stations)[:,None]
    nearest = np.argmin(np.sum((xy[:,None]-vertices[None,:])**2,axis=2),axis=1)
    s = stations[nearest].copy()
    for _ in range(4):
        i = np.clip(np.searchsorted(stations,s)-1,0,len(stations)-2)
        ds = (s-stations[i])[:,None]
        r = xy-vertices[i]-tangents[i]*ds
        n = normals[i]+slopes[i]*ds
        turn = tangents[i]
        # Solve cross(r,n) = 0, including the change in normal across a facet.
        num = r[:,0]*n[:,1]-r[:,1]*n[:,0]
        den = (turn[:,0]*n[:,1]-turn[:,1]*n[:,0]-
               r[:,0]*slopes[i,1]+r[:,1]*slopes[i,0])
        s += num/np.minimum(den,-.46)
    return s,(n*r).sum(axis=1)/np.linalg.norm(n,axis=1)


def sweep(arc,ob):
    """Apply only to the independent copy in scene 31, never the 01 source."""
    require(ob.data.users==1,ob.name)
    vertices = ob.data.vertices
    values = np.empty((len(vertices),3),'f')
    vertices.foreach_get('co',values.ravel())
    mat = np.array(ob.matrix_world)
    for begin in range(0,len(values),3072):
        view = values[begin:begin+3072]
        pts = view@mat[:3,:3].T+mat[:3,3]
        s,d = coordinates(arc,pts[:,:2])
        delta = np.zeros_like(pts)
        delta[:,:2] = shift_at(s,d)
        k = np.clip((s-9.)/22.36,0.,1.)
        delta[:,2] = np.where(pts[:,2]>3.5,.484*(1.-k*k*(3.-2.*k)),0.)
        view += delta@np.linalg.inv(mat[:3,:3]).T
    vertices.foreach_set('co',values.ravel())
    ob.data.update()


def point(arc,s,d,z):
    x,y,_ = arc.pos(s,d,z)
    dx,dy = shift_at(np.float64(s),np.float64(d))
    return float(x+dx),float(y+dy),z


def heighten(post,j,s):
    mat,inv = post.matrix_world,post.matrix_world.inverted()
    dz = rise(s)
    if dz<.00001:
        return
    for v in post.data.vertices[j:j+688]:
        q = mat@v.co
        if q.z>3.1:
            q.z += dz
            v.co = inv@q



def faces_on_ring(xy,outer):
    """Triangulate a bent horizontal cap in plan, excluding its central well."""
    from mathutils.geometry import delaunay_2d_cdt
    from collections import defaultdict
    size = len(xy)
    rings = [(0,outer)]+([(outer,size-outer)] if size>outer else [])
    edges = [(a+i,a+(i+1)%n) for a,n in rings for i in range(n)]
    positions,_,tri,source,_,_ = delaunay_2d_cdt(xy,edges,[],1,6.e-7,True)
    require(len(positions)==size and all(len(v)==1 for v in source),'Self-crossed coping')
    links = defaultdict(list)
    faces = []
    for i,ids in enumerate(tri):
        a,b,c = (source[j][0] for j in ids)
        faces.append((a,b,c))
        links[a,b].append(i)
        links[b,c].append(i)
        links[c,a].append(i)
    # Grow only from the outside, stopping on both closed boundary loops.
    fences = {k for a,b in edges for k in ((a,b),(b,a))}
    queue = links[0,1]+links[1,0]
    seen = set()
    while queue:
        i = queue.pop()
        if i in seen:
            continue
        seen.add(i)
        a,b,c = faces[i]
        for e in ((b,a),(c,b),(a,c)):
            if e not in fences:
                queue.extend(links[e])
    require(len(seen)==(size if size>outer else size-2),'Cap lost a triangle')
    return [faces[i] for i in sorted(seen)]


def remesh(deck):
    """Keep original vertices, edges of the boundary and material slots.
    A triangle fan spanning the old curve can fold across the new inner arc.
    """
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(deck.data)
    bm.verts.ensure_lookup_table()
    m = deck.matrix_world
    count = 0
    for begin,n,inner in ((0,298,0),(1192,298,0),(2384,298,298),(4768,395,396)):
        size = n+inner
        xy = [(m@bm.verts[i].co).xy for i in range(begin,begin+size)]
        triangles = faces_on_ring(xy,n)
        for bottom in (0,1):
            start = begin+bottom*size
            old = [f for f in bm.faces if all(start<=v.index<start+size for v in f.verts)]
            mats = {f.material_index for f in old}
            require(len(mats)==1 and old,'Wrong cap material')
            mat = mats.pop()
            bmesh.ops.delete(bm,geom=old,context='FACES_ONLY')
            for a,b,c in triangles:
                ids = (c,b,a) if bottom else (a,b,c)
                face = bm.faces.new(tuple(bm.verts[start+i] for i in ids))
                face.material_index = mat
            count += len(triangles)
    bmesh.ops.delete(bm,geom=[e for e in bm.edges if not e.link_faces],context='EDGES')
    bm.normal_update()
    bm.to_mesh(deck.data)
    bm.free()
    deck.data.update()
    require(len(deck.data.vertices)==10280 and count==3958,'Cap topology')
    deck['重排三角面'] = count


def lintel(st,deck):
    """Short return from the curved deck to the straight school wall.
    The extra land is a fillet between two measured edges, not another bay.
    """
    import gallery_lab as lab
    con = lab.connection()
    vs = [deck.matrix_world@v.co for v in deck.data.vertices[:298]]
    xy = sorted({(v.x,v.y) for v in vs if -73.13<v.x<-65.58 and v.y>145.92})
    require(len(xy)>=6,'Curved back edge missing')
    # Leave the transverse guard at the rain pipe. Continue the floor under
    # the brick sill and the ceiling up to the front edge of the new lintel.
    g = Shape()
    base = deck.data.materials[0]
    stonework = stone('廊口浅色滴水',(.58,.558,.473),1.345,.145,.00102)
    a,b = xy[0][0],-65.587
    line = [(x,y-.024) for x,y in xy if x<b-.01]
    line += [(b,146.192)]
    floor = line+[(b,lab.front(b)+.005),(a,lab.front(a)+.005)]
    section(g,floor,.046,.88416,base)
    section(g,floor,4.781,5.179,stonework)
    _,d = con['start'],con['end']
    beam(g,(d[0]-.19,d[1],4.764),(-64.912,145.506,4.764),.421,.272,stonework)
    return st.add('廊道','实验楼廊口石面与转梁',g,
                  note='实验楼门口柱旁为通路，竹院在另一侧。屋面背坡和嵌缝深度为估计。')


def ironwork(st,sites,original):
    """Welded sections carry nine individual trefoils on the long spans,
    three on the short returns. Do not stretch a casting with the rail."""
    import gallery_tablet as metal
    top = stone('弧廊扶手旧铁',(.038,.033,.038),.83,.132,.00041,.38,.53)
    dark = stone('栏柱铁青漆',(.025,.025,.029),.79,.147,.00051,.36,.49)
    brass = stone('锚栓发黑',(.047,.049,.042),.88,.091,.00042,.37,.58)
    paint = stone('栏花灰绿漆',(.101,.139,.117),1.,.082,.00021,.29,.49)
    base = .88543
    g = Shape()

    def panel(a,b,n,open_end=False):
        # The squares between leaves run to the top rail. The shorter
        # pickets stop at the lower bar directly below each casting.
        v = b-a
        length = v.length
        lo,hi = .187,length-(.0 if open_end else .187)
        q = Shape()
        centre = .5*(lo+hi)
        for z,h,w,m in ((2.232,.056,.059,top),(1.919,.042,.043,dark)):
            q.box(centre,0,z,hi-lo,w,h,m)
            for x in (lo+.008,hi-.008):
                if open_end and x>centre:
                    continue
                q.box(x,0,z,.016,w+.037,h+.042,dark)
                for d in (-.031,.031):
                    q.rod((x-.012,d,z),(x+.012,d,z),.0063,brass,6)
        inner = hi-(.022 if open_end else .091)
        pitch = (inner-lo-.083)/(2*n)
        w = min(.367,pitch*1.722)
        for j in range(2*n+1):
            x = lo+.083+pitch*j
            thick = .042 if j==2*n and open_end else .027
            q.box(x,0.,(base+1.907)*.5,thick,.031,1.907-base,dark)
            q.box(x,0.,base+.007,.075,.068,.013,dark)
            for f in (-.026,.026):
                q.rod((x+f,.0,base+.012),(x+f,.0,base+.019),.0052,brass,6)
            if j%2:
                metal.trefoil(q,x,0.,1.937+.5*w*metal.HEIGHT_RATIO,w,paint)
            else:
                q.box(x,0.,2.074,thick,.031,.277,dark)
        splice(g,transform(q,place(*a,0.,atan2(v.y,v.x))))

    for left,right in zip(sites,sites[1:]):
        panel(left[0],right[0],9)
    ob = st.add('廊道','湖侧七跨三叶栏',g,
                note='正反两向的近景可数九花十九杆，方扶手与中横档之间嵌三叶。远跨沿用相同节奏。')
    ob['HZ2_基准'] = original
    ob['铸花'] = 63
    g = Shape()
    # Leave the entrance open beyond the short return. The other side
    # turns into I1, leaving the bamboo and door on opposite sides.
    a = sites[0][0]
    panel(a,Vector((-72.564,144.292)),3,True)
    c = Vector((-65.75,147.864))
    b = Vector((-65.755,145.69))
    panel(c,b,3,True)
    q = sites[1][1]
    d = (q-b).normalized()
    for z,h,w,m in ((2.232,.056,.059,top),(1.919,.042,.043,dark)):
        beam(g,(*b,z),(*(q-d*.18),z),w,h,m)
    for f in (.219,.423):
        x,y = b+d*f
        g.box(x,y,(2.214+base)*.5,.029,.031,2.214-base,dark)
        g.box(x,y,base+.007,.077,.071,.014,dark)
    out = st.add('廊道','入口三叶短栏和竹院转角',g,
                 note='临湖西端与竹院各三朵，端头转进柱边。实验楼门口保留通道。')
    out['铸花'] = 6


def verify():
    sc = scene('31')
    ornaments = sum(sc.objects[PREFIX+label]['铸花'] for label in
                    ('湖侧七跨三叶栏','入口三叶短栏和竹院转角'))
    require(ornaments==69,'Arcade metalwork')
    posts = sc.objects[PREFIX+'八对廊柱与横梁']
    # The wall-side I0 is part of the laboratory, not a duplicate barrel.
    require(len(posts.data.vertices)==5168,'New pier array')
    d = 0
    for i,(a,b) in enumerate(pair_locations()):
        for k,pos in enumerate((a,b)):
            if not i and k:
                continue
            first = i*688+k*336-(336 if i else 0)
            mid = sum((posts.matrix_world@v.co for v in
                       posts.data.vertices[first:first+48]),Vector())/48.
            require((mid.xy-pos).length<.001,'Displaced pier')
            d += 1
    return dict(columns=d,wall_columns=2,spans=7,castings=ornaments)


class Road:
    """Offset the lane from the same parapet used by the rail and fascia."""
    def __init__(self,arc):
        self.base = arc
        self.station = arc.station

    def at(self,s):
        if s>=31.36:
            return self.base.at(s)
        u = Vector(point(self.base,s,0.,0.))
        direction = (Vector(point(self.base,s+.12,0.,0.))-
                     Vector(point(self.base,s-.12,0.,0.))).normalized()
        normal = Vector((direction.y,-direction.x,0.))
        if s<.61:
            w = max(0.,min(1.,(.61-s)/1.048))
            normal = normal.lerp((0.,-1.,0.),w).normalized()
            u.x += (-73.136-point(self.base,-.438,0.,0.)[0])*w
            u.y += (141.439-point(self.base,-.438,0.,0.)[1])*w
        return u,normal

    def pos(self,s,t,z):
        base,n = self.at(s)
        return base.x+t*n.x,base.y+t*n.y,z

    def course(self,*args):
        from lake_details import _Arc
        _Arc.course(self,*args)


def offset_planting(sc,changes):
    from lake_details import _DECK, _Arc
    arc = _Arc(sc.objects[_DECK])
    for j in range(65):
        key = '廊后竹丛'+('.%03d'%j if j else '')
        src = sc.objects[key]
        ob = changes.get(key)
        if ob is None:
            ob = src.copy()
            ob.name = PREFIX+'竹院·'+key
            changes[key] = ob
        m = ob.matrix_world.copy()
        centre = np.array([tuple(m@src.data.vertices[i].co)[:2]
                           for i in range(0,len(src.data.vertices),12)]).mean(0)
        s,d = coordinates(arc,centre[None])
        if s[0]<10.16:
            ob.hide_viewport = ob.hide_render = True
        else:
            n = arc.at(float(s[0]))[1]
            retreat = max(0.,float(d[0])+6.16)
            x,y = shift_at(s,d)[0]
            m.translation += Vector((x,y,0.))-n*retreat
            ob.matrix_world = m
        ob['HZ2_依据'] = '随廊后缘校正竹林。实验楼两道短栏间留出通路。'
