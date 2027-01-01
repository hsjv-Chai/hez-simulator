# SPDX-License-Identifier: GPL-3.0-or-later
"""Scene 31 only. Re-register 淳佑桥 to the seat and cut a lower stone arch.

V53 182.5–183.2, 200.8, 207.2, 211.2, 227.5–227.8 s. Use the four
heads of the parapet, the fifth step, the outer posts, the crescent of
water and the rescue ring. Keep the master water plane. Blend the two
approaches back to the original paths. Unseen rear joints are estimates.
"""
from math import acos, atan2, cos, sin, sqrt, tau
from random import Random

import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

from kit import Shape, bpy, material, scene
from survey_parts import clone, require, tree
from gallery_surface import Finish, PREFIX

WATER = '湖面 · 贯通拱孔与东汊'
BANK = '沿岸自然块石与驳岸'
SHORE = '桥台叠石 · 露出拱腹'
LINK = '桥头峰石间的步道'
REEDS = '芦草与沿阶草'
GROUP = '淳佑桥'
NOTE = ('V53 从坐像、碑侧和桥头看拱顶、柱帽与浮圈。石拱按水线和两端接路校准。'
        '桥背、淹没的部分和被绿植遮住的卵石坡为顺接估建。')
OBJECTS = (
    ('单孔石拱 · 拱腹与桥台','洞身与券石',676),
    ('桥面 · 两侧石阶与收口','桥顶原石',24),
    ('花岗岩栏板 · 立柱、透隙、卷云抱鼓','栏板与抱鼓',4928),
    ('刻字 11 · 淳佑桥 · 东南栏','东南外题',2292),
    ('刻字 11 · 淳佑桥 · 西北栏','西北外题',2292),
    ('J2·淳佑桥 · 两端石阶与侧石','两端五级',176),
    ('J2·淳佑桥 · 草坡接卵石步道','坡身',1320),
    ('J2·淳佑桥 · 石径卵石与草缝','卵石和草缝',27840),
    ('J2·淳佑桥 · 西北栏救生圈与系绳','浮圈与系绳',3732),
    ('J2·淳佑桥 · 东南栏内题','东南内题',2292),
    ('J2·淳佑桥 · 西北栏内题','西北内题',2292),
)


def title(label):
    return GROUP+'·'+label


# The old and surveyed axes point to the north landing along +Y.
# Views centred on the seat give the most consistent local registration.
OLD = np.array((-61.138596,116.08972,0.))
SITE = np.array((-59.122,113.632,0.))
TURN = .24853
SCALE = np.array((.985,1.055,1.))
WATER_Z = .080306
RAISE = -.270
TOP,RISE,HALF,RUN = 1.6849+RAISE,.158,.6141,.392
TOE = HALF+4.*RUN
FOOT = TOP-5.*RISE
END = 7.90
RADIUS = 1.37667
SPRING = WATER_Z-.55344
MID = -.0554


def axes(a):
    return np.array(((cos(a),sin(a),0.),(-sin(a),cos(a),0.),(0.,0.,1.)))


BEFORE = axes(atan2(.424835116,.905270755))
AFTER = axes(TURN)


def before(p):
    return (p-OLD)@BEFORE.T


def here(p):
    return (p-SITE)@AFTER.T


def world(p):
    return np.asarray(p)@AFTER+SITE


def ease(x):
    t = np.clip(x,0.,1.)
    return t*t*(3.-2.*t)


def influence(q):
    s = np.abs(q[...,1])
    u = np.clip((s-TOE)/(END-TOE),0.,1.)
    # Nearly linear through the old south bank. Pure smoothstep would
    # squeeze the last third of that short ramp into a near-vertical fold.
    return (1.-(.74*u+.26*ease(u)))*(1.-ease((np.abs(q[...,0])-1.28)/3.36))


def relocate(q):
    w = influence(q)
    p = q@BEFORE+OLD
    return p+(world(q*SCALE)-p)*w[...,None]


def coords(ob):
    mat = np.asarray(ob.matrix_world)
    q = np.empty((len(ob.data.vertices),3),dtype='f')
    ob.data.vertices.foreach_get('co',q.ravel())
    return q@mat[:3,:3].T+mat[:3,3]


def write(ob,points):
    mat = np.asarray(ob.matrix_world)
    q = (points-mat[:3,3])@np.linalg.inv(mat[:3,:3]).T
    ob.data.vertices.foreach_set('co',q.astype('f').ravel())
    ob.data.update()
    ob['HZ2_桥位依据'] = NOTE


def fill(p,t):
    # Constrain every boundary edge, including the inner contours of the
    # narrow turf terraces. A simple convex fill would close the east inlet.
    e = np.sort(np.column_stack((t.ravel(),np.roll(t,1,axis=1).ravel())),axis=1)
    u,count = np.unique(e,axis=0,return_counts=True)
    boundary = u[count==1]
    pts,_,fs,ids,_,_ = delaunay_2d_cdt(p.tolist(),boundary.tolist(),[],1,1.e-9)
    require(len(pts)==len(p) and all(len(i)==1 for i in ids),'Shore outline')
    tri = np.asarray(ids,dtype='i').ravel()[fs]
    if len(tri)>len(t):
        # A horizontal ray through each candidate centre handles nested holes.
        a,b = p[boundary[:,0]].T,p[boundary[:,1]].T
        diff = b-a
        slope = np.divide(diff[0],diff[1],out=np.zeros_like(diff[0]),where=diff[1]!=0.)
        keep = []
        for i in range(0,len(tri),80):
            part = tri[i:i+80]
            x,y = p[part].mean(1).T[:,:,None]
            crossed = ((a[1]>y)!=(b[1]>y)) & (x<a[0]+slope*(y-a[1]))
            keep.extend(part[crossed.sum(1)%2==1])
        tri = np.asarray(keep)
    require(tri.shape==t.shape,'Shore triangle count')
    return tri


def recut(ob,moved):
    """Redraw only the horizontal caps at the displaced shore and south path.

    The imported contours have independent, matching top and bottom rings.
    A change of shape can flip long diagonal triangles even when the ground
    mapping itself is one-to-one. Keep the wall edges, UVs and winter slots.
    """
    me = ob.data
    pos = np.empty((len(me.vertices),3),dtype='f')
    me.vertices.foreach_get('co',pos.ravel())
    p = pos.astype(float)
    vi = np.empty(len(me.loops),'i')
    first = np.empty(len(me.polygons)+1,'i')
    me.loops.foreach_get('vertex_index',vi)
    me.polygons.foreach_get('loop_start',first[:-1])
    first[-1] = len(vi)
    ids = np.flatnonzero(np.diff(first)==3)
    t = vi[first[ids,None]+np.arange(3)]
    runs = np.split(np.arange(len(ids)),np.flatnonzero(
        (np.diff(ids)>1)|(np.diff(p[t[:,0],2])!=0))+1)
    require(len(runs)%2==0,'Expected paired bank caps')
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    faces = list(bm.faces)
    layers = bm.loops.layers.uv.values()
    for r,s in zip(runs[::2],runs[1::2]):
        lo,hi = int(t[r].min()),int(t[r].max())+1
        n = hi-lo
        if n<5 or not np.any(moved[lo:hi]):
            continue
        xy = p[lo:hi,:2]
        require(len(r)==len(s) and t[s].min()==hi and
                np.max(np.abs(xy-p[hi:hi+n,:2]))<1.e-5,'Bank layer match')
        fs = fill(xy,t[r]-lo)
        for rows,new in ((r,fs+lo),(s,fs[:,::-1]+hi)):
            old = [faces[i] for i in ids[rows]]
            slot,smooth = old[0].material_index,old[0].smooth
            edges = {e for f in old for e in f.edges}
            uv = [{l.vert.index:tuple(l[layer].uv) for f in old for l in f.loops}
                  for layer in layers]
            for f in old:
                bm.faces.remove(f)
            for e in edges:
                if not e.link_faces:
                    bm.edges.remove(e)
            for row in new:
                f = bm.faces.new([bm.verts[int(i)] for i in row])
                f.material_index,f.smooth = slot,smooth
                for layer,buf in zip(layers,uv):
                    for l in f.loops:
                        l[layer].uv = buf[l.vert.index]
    bm.normal_update()
    require(len(bm.faces)==len(faces) and len(bm.verts)==len(p),'Bank topology')
    bm.to_mesh(me)
    bm.free()
    me.update()


def post(y,z):
    # The outer post is taller relative to the sloping coping. Lift only
    # the upper rail, leaving the carved panels, scrolls and base in place.
    wid = ease((abs(y)-.691)/.819)
    return z+RAISE+(.028+.102*wid)*ease((z-1.735+.368*wid)/.548)


def body(q,k):
    p = q*SCALE
    p[:,2] += RAISE
    if k in (2,3,4,8,9,10):
        x,y,z = q.T
        p[:,0] -= .019*np.sign(x)
        p[:,2] = post(y,z)
        if k==8:
            # Move the torus and its white perimeter line together. The
            # small inside handle hangs from the rail, independently.
            p = q+(.044,.273,-.155)
            p[1344:1744] = (q[1344:1744]-(-.668,1.411,1.793))*.834+(-.667,1.488,1.617)
    return world(p)


def ramp(q,k):
    s = abs(q[:,1])
    p = relocate(q)
    v = ease((s-TOE)/(END-TOE))
    dz = RAISE*(1.-v)
    # Equalise the grade by distance on the much shorter south bank. Ease
    # in and out over 11% of the run instead of concentrating the entire
    # rise at mid-span. Imported crown and end elevations stay unchanged.
    d = np.linspace(TOE,END,49)
    axis = .009*ease((d-TOE)*.5)-.0159*np.maximum(d-4.,0.)**2
    line = relocate(np.column_stack((axis,-d,np.zeros_like(d))))
    dist = np.r_[0.,np.linalg.norm(np.diff(line,axis=0),axis=1).cumsum()]
    u = np.interp(s,d,dist/dist[-1])
    low = np.minimum(u,1.-u)
    r = np.where(low<.11,low**2/.22,low-.055)/.89
    dz += (FOOT-.212)*(v-np.where(u<.5,r,1.-r))*(q[:,1]<0.)
    if k==6:
        # Bottom edges stay buried. The grass shoulders return to their
        # original height at the first row over dry soil.
        ids = np.arange(len(q))%11
        edge = (ids==0)|(ids==8)
        dz[edge] *= 1.-ease((s[edge]-2.4)/.54)
        dz[ids>=9] = 0.
    else:
        # Keep a thin grass joint along the first tread, out of the path
        # of the shoe. Only the isolated tufts across the step are short.
        for start in (11520,25440):
            tip = np.arange(start+3,start+29*16,4)
            foot = q[tip-1,2]
            p[tip,2] = foot+.38*(p[tip,2]-foot)
    p[:,2] += dz
    return p


def pebble_rows(q,p,grade):
    """Reuse all 1,536 individual pebbles at their original sizes.

    Respace them by distance along the two unequal banks. A direct map of
    the old surface would flatten the south pebbles and stretch the north.
    """
    data = grade.reshape(2,60,11,3)[:,:53]
    spans = np.linalg.norm(np.diff(data[:,:,4,:2],axis=1),axis=2)
    along = np.column_stack((np.zeros(2),spans.cumsum(axis=1)))
    pitch = along[:,-1].sum()/128.
    n = round(along[0,-1]/pitch)
    ids = np.r_[0:11520,13920:25440].reshape(-1,15)
    rng = np.random.default_rng(57313)
    for side,(g,d,index) in enumerate(zip(data,along,(ids[:12*n],ids[12*n:]))):
        old = q[index]
        dx,dy = (old[:,:,:2]-old[:,14:15,:2]).transpose((2,0,1))
        count = len(index)//12
        row,column = np.divmod(np.arange(len(index)),12)
        u = (row+.5+rng.uniform(-.116,.116,len(index)))*d[-1]/count
        v = (column-5.5+.151*(-1.)**row+rng.uniform(-.075,.075,len(index)))/6.
        s = np.interp(u[:,None]+(2*side-1)*dy,d,np.arange(len(d)))
        r = np.minimum(s.astype(int),len(d)-2)
        c = np.interp(v[:,None]+dx/.635,(-1.,-.77,0.,.77,1.),(2.,3.,4.,5.,6.))
        k = np.minimum(c.astype(int),5)
        a,b = (s-r)[:,:,None],(c-k)[:,:,None]
        near = g[r,k]*(1.-b)+g[r,k+1]*b
        far = g[r+1,k]*(1.-b)+g[r+1,k+1]*b
        new = near*(1.-a)+far*a
        high = np.clip(old[:,14,2]-old[:,:7,2].mean(1)-.012,.006,.015)
        new[:,:7,2] -= .009
        new[:,7:14,2] += high[:,None]
        new[:,14,2] += high+.004
        p[index] = new


def scrolls(ob):
    # The bead on the source scroll is a series of open five-sided rods.
    # Return the ends in the private copy, including under both coping lips.
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    holes = [e for e in bm.edges if e.is_boundary]
    bmesh.ops.holes_fill(bm,edges=holes,sides=5)
    require(all(e.is_manifold for e in bm.edges),'Scroll profiles')
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


def alter(swaps):
    """After pond.season and before on_master. Keep 01 and its links intact."""
    sc = scene('31')
    require(REEDS not in swaps,'Duplicate shore reeds')
    swaps[REEDS] = clone(REEDS,PREFIX+title('岸草'))
    for key,n in ((WATER,91176),(BANK,31182),(SHORE,4960),(LINK,680),(REEDS,19912)):
        ob = swaps[key]
        if key==WATER:
            ob.data = ob.data.copy()
            ob.data.name = ob.name
        require(ob.data!=sc.objects[key].data and len(ob.data.vertices)==n,'Coast '+key)
        q = before(coords(ob))
        if key in (BANK,SHORE):
            # Two acute ends at the north throat buckle under the full
            # fracture offsets. Ease them locally towards the parent stone.
            start = 8215 if key==BANK else 3255
            mask = slice(start,start+155)
            raw = before(coords(sc.objects[key])[mask])
            q[mask] = raw+.49*(q[mask]-raw)
        write(ob,relocate(q))
        if key in (WATER,LINK):
            recut(ob,influence(q)>0.)
    mats = palette()
    for k,(src,label,n) in enumerate(OBJECTS):
        require(src not in swaps and len(sc.objects[src].data.vertices)==n,'Bridge '+src)
        if k==0:
            swaps[src] = None
            continue
        ob = swaps[src] = clone(src,PREFIX+title(label))
        if k==8:
            from survey_parts import cut_components
            cut_components(ob,range(2108,n),n)
        q = before(coords(ob))
        p = ramp(q,k) if k in (6,7) else body(q,k)
        if k==7:
            pebble_rows(q,p,coords(swaps[OBJECTS[6][0]]))
        write(ob,p)
        if k==2:
            scrolls(ob)
        shade(ob,k,mats)


# Seams visible on the face towards the seat. The last pair and the
# return of the stones into the soffit are continued from the visible run.
ALPHA = acos((WATER_Z-SPRING)/RADIUS)
JOINTS = (-ALPHA,-1.013,-.816,-.643,-.464,-.329,-.168,-.047,
          .065,.193,.379,.508,.688,.861,1.011,ALPHA)
THICK = .188
STOP = 2.642
CAP = .638
TINTS = (
    ('缝灰',(.080,.072,.068)),
    ('栏石',(.325,.299,.292)),
    ('泛白',(.443,.424,.386)),
    ('灰紫',(.267,.238,.247)),
    ('阴脚',(.228,.204,.186)),
    ('青石',(.198,.187,.192)),
    ('券面',(.407,.387,.378)),
    ('烟灰',(.316,.292,.287)),
    ('阶面',(.303,.268,.24)),
    ('凹槽',(.089,.078,.062)),
    ('柱脚',(.331,.312,.303)),
)


def granite(name,tone):
    f = Finish(title(name),tone,.738)
    split = f.node('SeparateXYZ',f.pos)
    z = split.outputs[2]
    q = f.node('VectorMath',f.pos,(1.,1.,.114))
    q.operation = 'MULTIPLY'
    run = f.noise(13.61,4.,.53,q.outputs[0])
    vein = f.noise(4.82,5.)
    chip = f.noise(27.2,3.,.63)
    grit = f.noise(277.,3.,.58)
    fine = f.noise(822.,2.)
    crust = f.add(vein,f.mul(chip,.489))
    streak = f.add(run,f.mul(chip,.57))
    rust = f.ramp(streak,.86,1.134,0.,.864)
    bloom = f.ramp(crust,.827,1.097,0.,.537)
    wet = f.ramp(f.add(z,f.mul(.156,vein)),.202,.439,0.,1.)
    colour = f.mix(f.tint,(.085,.049,.026,1.),rust,'MIX')
    colour = f.mix(colour,(.537,.516,.492,1.),bloom,'MIX')
    if name=='柱脚':
        # Rust and buff streaks below the rail ends are clearest on the
        # two posts framing the outward-facing inscription in j333.
        stain = f.add(streak,f.mul(vein,.42))
        ochre = f.ramp(stain,.987,1.147,0.,.679)
        dark = f.ramp(stain,1.083,1.254,0.,.876)
        flow = f.ramp(f.add(z,f.mul(vein,.42)),2.311,2.636,1.,0.)
        colour = f.mix(colour,(.254,.155,.085,1.),f.mul(ochre,flow),'MIX')
        colour = f.mix(colour,(.049,.02,.013,1.),f.mul(dark,flow),'MIX')
    if name=='阶面':
        # Treads catch light. The riser is darker underneath its nose.
        normal = f.node('NewGeometry').outputs['Normal']
        up = f.node('SeparateXYZ',normal).outputs[2]
        colour = f.mix(colour,f.ramp(up,.03,.823,.556,1.134))
    if name=='凹槽':
        colour = f.tint
    grain = f.mul(f.ramp(chip,.234,.702,.73,1.178),
                  f.ramp(grit,.294,.675,.407,1.597),
                  f.ramp(fine,.283,.696,.68,1.269))
    scale = f.mul(grain,f.ramp(wet,0.,1.,.246,1.),
                  f.ramp(vein,.34,.691,.686,1.224))
    f.set('Base Color',f.mix(colour,f.node('CombineXYZ',scale,scale,scale).outputs[0]))
    f.set('Roughness',f.ramp(wet,0.,1.,.312,.807))
    relief = f.relief(f.add(vein,f.mul(chip,.49)),.0137,.597)
    f.relief(f.add(grit,f.mul(fine,.312)),.0021,.603,relief)
    return f.ready()


def palette():
    return [granite(name,col) for name,col in TINTS]


def shade(ob,k,mats):
    # Entries correspond to the untouched slots of the original granite,
    # raised mouldings, engraved shadows and tread edges.
    idx = {1:(8,3,0,4),2:(1,2,7,1,3,3,0),5:(5,8,7)}.get(k)
    if k in (3,4,9,10):
        idx = (1,9,0)
    if idx:
        require(len(ob.data.materials)==len(idx),'Stone slots '+ob.name)
        for i,a in enumerate(idx):
            ob.data.materials[i] = mats[a]
    if k==2:
        slot = len(ob.data.materials)
        ob.data.materials.append(mats[10])
        p = here(coords(ob))
        for f in ob.data.polygons:
            pts = p[list(f.vertices)]
            if np.ptp(pts[:,2])>.94 and np.ptp(pts[:,1])<.24:
                f.material_index = slot


def section(g,x0,x1,yz,mat):
    a,b = sorted((x0,x1))
    area = sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(yz,yz[1:]+yz[:1]))
    if area<0.:
        yz = yz[::-1]
    # Round the exposed arrises only. Do not bevel the hidden bedding
    # or shrink the bearing between two flanking blocks and the core.
    if max(abs(a),abs(b))<.91:
        g.shell([(a,y,z) for y,z in yz],[(b,y,z) for y,z in yz],mat)
        return
    loop = np.asarray(yz)
    centre = loop.mean(0)
    courses = [(a+.0041 if a<-.91 else a,1.),(b-.0041 if b>.91 else b,1.)]
    if a<-.91:
        courses.insert(0,(a,.969))
    if b>.91:
        courses.append((b,.969))
    n = len(loop)
    v = [(x,y,z) for x,k in courses for y,z in centre+(loop-centre)*k]
    faces = [tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))]
    for i in range(n,len(v),n):
        for j in range(n):
            p,q = i+j,i+(j+1)%n
            faces.append((p-n,q-n,q,p))
    g.solid(v,faces,mat)


def circle(t,r):
    return MID+r*sin(t),SPRING+r*cos(t)


def vault(g,mats,rng):
    # The body behind the individual stones is recessed at both the outer
    # face and the intrados. Its pitched top beds the five steps on each side.
    arc = [circle(t,RADIUS+.008) for t in np.linspace(-ALPHA,ALPHA,97)]
    shape = [(-STOP,-.038),(arc[0][0],-.038),*arc,(arc[-1][0],-.038),
             (STOP,-.038),(STOP,.474),(CAP,1.239),(-CAP,1.239),(-STOP,.474)]
    section(g,-.887,.887,shape,mats[0])
    for j,(ta,tb) in enumerate(zip(JOINTS,JOINTS[1:])):
        a,b = ta+.00147,tb-.00147
        thickness = THICK+rng.uniform(-.009,.007)
        r = RADIUS+rng.uniform(-.0031,.002)
        inside = [circle(t,r) for t in np.linspace(a,b,7)]
        outer = [circle(t,RADIUS+thickness) for t in np.linspace(b,a,7)]
        w = .941+rng.uniform(-.004,.004)
        mat = mats[(4,5,3,7,6,7,6,2,7,6,7,6,7,3,4)[j]]
        section(g,-w,w,inside+outer,mat)


def clip(path,k,edge,sign):
    out = []
    for a,b in zip(path,path[1:]+path[:1]):
        d = sign*(a[k]-edge)
        e = sign*(b[k]-edge)
        if d>=0.:
            out.append(a)
        if d*e<0.:
            u = d/(d-e)
            out.append(tuple(x+u*(y-x) for x,y in zip(a,b)))
    return out


def courses(g,mats,rng):
    # Block courses stop at the outer edge of the ring. A shorter course
    # just above the water projects a little beyond the rest of the wall.
    for end in (-1,1):
        y = end*STOP
        arc = [circle(end*t,RADIUS+THICK+.015) for t in np.linspace(0.,ALPHA,42)]
        outline = arc+[(arc[-1][0],-.03),(y,-.03),(y,.471),
                       (end*CAP,1.234),(MID,1.234)]
        rows = ((-.028,.139,(0.,1.87,2.75)),(.145,.339,(0.,1.646,2.189,2.75)),
                (.347,.619,(0.,1.379,1.907,2.75)),(.626,.882,(0.,1.119,1.843,2.75)),
                (.889,1.083,(0.,.756,1.376,2.75)),(1.09,1.231,(0.,.452,.975)))
        for side in (-1,1):
            for i,(z0,z1,breaks) in enumerate(rows):
                cuts = [MID]+[end*(s+rng.uniform(-.048,.048)) for s in breaks[1:]]
                for a,b in zip(cuts,cuts[1:]):
                    path = clip(clip(outline,0,a+.003*end,end),0,b-.003*end,-end)
                    path = clip(clip(path,1,z0,1),1,z1,-1)
                    if len(path)<3:
                        continue
                    stone = rng.choice((3,4,5,5,7)) if i<3 else rng.choice((3,7,1))
                    x = rng.uniform(.912,.925) if i else .942
                    section(g,side*.87,side*x,path,mats[stone])
            # A small lip below the first horizontal seam.
            toe = arc[-1][0]
            section(g,side*.86,side*.962,[(toe,.112),(end*2.658,.112),
                    (end*2.658,.152),(toe,.164)],mats[5])
            # Continue the side coping into the bank beyond the scrolls.
            section(g,side*.713,side*.941,[(end*2.367,.459),(y,.433),
                    (y,.663),(end*2.367,.766)],mats[5])


def install(st):
    from kit import d
    # Use the same joint and aggregate as the adjoining walk up to the fork.
    soil = d.materials.get(PREFIX+'卵石缝苔砂')
    if soil:
        part(6).data.materials[3] = soil
        for i in range(6):
            part(7).data.materials[i] = d.materials[PREFIX+'溪卵'+str(i)]
    part(8).data.polygons.foreach_set('use_smooth',np.ones(len(part(8).data.polygons),bool))
    mats = [d.materials[PREFIX+title(name)] for name,_ in TINTS]
    rng = Random(41373)
    g = Shape()
    vault(g,mats,rng)
    courses(g,mats,rng)
    ob = st.add(GROUP,title(OBJECTS[0][1]),g,(0.,0.,0.),angle=TURN,note=NOTE)
    ob.location = tuple(SITE)
    ob['HZ2_基准'] = OBJECTS[0][0]
    ob['HZ2_券石'] = len(JOINTS)-1
    ob['HZ2_净高'] = SPRING+RADIUS-WATER_Z
    hitch(st)


LINES = title('白缆与抛绳')


def coil(g,corners,radius,mat,closed):
    from gallery_marker import stem
    path = list(map(Vector,corners))
    n = len(path)
    pts = []
    for i in range(n if closed else n-1):
        a,b = path[i-1 if i or closed else 0],path[i]
        c,d = path[(i+1)%n],path[(i+2)%n if closed else min(i+2,n-1)]
        for j in range(4):
            t = j*.25
            pts.append(.5*(2*b+t*(c-a)+t*t*(2*a-5*b+4*c-d)+t*t*t*(3*b-a-3*c+d)))
    if not closed:
        pts.append(path[-1])
        stem(g,pts,[radius]*len(pts),mat,8)
        return
    vs,fs = [],[]
    for i,p in enumerate(pts):
        travel = (pts[(i+1)%len(pts)]-pts[i-1]).normalized()
        across = travel.cross(Vector((0.,1.,0.))).normalized()
        side = travel.cross(across)
        for j in range(8):
            a = tau*j/8.
            vs.append(tuple(p+radius*(across*cos(a)+side*sin(a))))
            k = 8*((i+1)%len(pts))
            j1 = (j+1)%8
            fs.append((i*8+j,i*8+j1,k+j1,k+j))
    g.solid(vs,fs,mat,range(len(fs)))


def hitch(st):
    # Four visible turns over the stone rail with a separate throw line.
    # The shape of the winding hidden behind the ring is inferred.
    g = Shape()
    white = material(PREFIX+title('缆绳'),(.622,.597,.536),.781)
    amber = material(PREFIX+title('投索'),(.615,.251,.078),.734)
    def top(t):
        return 1.9933+.3104*(1.6175-t)
    for i in range(4):
        t = 1.429+.024*i
        y = 1.589+.027*i
        z = 1.426+sqrt(.317**2-(y-1.635)**2)
        h = top(t)
        coil(g,[(-1.098,y,z),(-1.089,y-.006,z+.041),(-1.033,y-.036,z+.129),
                (-.948,t+.014,h-.024),(-.884,t,h+.008),(-.753,t,h+.008),
                (-.732,t,h-.019),(-.732,t,h-.106),(-.756,t,h-.134),
                (-.876,t,h-.135),(-.919,y-.037,z+.058),(-.943,y,z-.021),
                (-.983,y,z-.069),(-1.032,y,z-.077),(-1.085,y,z-.047)],
             .0092,white,True)
    t = 1.53
    h = top(t)
    coil(g,[(-1.048,1.968,1.631),(-1.047,1.942,1.703),(-.951,1.712,1.891),
            (-.923,t+.031,h-.013),(-.876,t,h+.009),(-.755,t,h+.009),
            (-.718,1.532,h-.028),(-.681,1.495,1.778),(-.667,1.485,1.678)],
         .0077,white,False)
    coil(g,[(-.807,t+.015,h+.004),(-.751,t+.011,h+.009),(-.727,1.522,1.978),
            (-.697,1.514,1.794),(-.672,1.505,1.705),(-.666,1.504,1.673),
            (-.666,1.499,1.657),(-.666,1.489,1.652),(-.668,1.478,1.655),
            (-.678,1.469,1.673),(-.697,1.468,1.742),(-.711,1.467,1.789)],
         .0058,amber,False)
    ob = st.add(GROUP,LINES,g,(0.,0.,0.),angle=TURN,note=NOTE)
    ob.location = tuple(SITE)


SOUTH = PREFIX+'桥头·保留南端步道'
LAKE = PREFIX+'湖面与草岸·冬季'


def part(k):
    return scene('31').objects[PREFIX+title(OBJECTS[k][1])]


def routes():
    """Start on the surviving south slabs and join the west fork on dry land."""
    v = coords(scene('31').objects[SOUTH])
    slabs = [v[j:j+4].mean(0) for j in range(600,455,-16)]
    p,q = coords(part(6)).reshape(2,60,11,3)[:,:,4]
    def treads(end):
        run = [world((0.,end*(HALF+(k+.5)*RUN)*SCALE[1],TOP-(k+1)*RISE))
               for k in range(4)]
        run.append(world((0.,end*(TOE+.082)*SCALE[1],FOOT)))
        return run
    crown = [world((0.,s,TOP)) for s in (-.444,0.,.444)]
    path = slabs+list(p[53:2:-2])+treads(-1)[::-1]+crown+treads(1)
    path += list(q[2:55:2])+[(-65.043,123.01,.191)]
    return {'crossing':[tuple(map(float,p)) for p in path]}


def check_pool(sc,basis):
    lake = sc.objects[LAKE]
    require(lake.data!=scene('01').objects[WATER].data and
            len(lake.data.vertices)==91176 and len(lake.data.polygons)==68378,
            'Lake must remain a scene-local inlet with its original contours')
    slot = lake.material_slots[1]
    require(slot.link=='OBJECT' and slot.material.name==PREFIX+'冬水·深茶灰',
            'Missing winter water')
    cap = [f for f in lake.data.polygons if f.material_index==1]
    require(len(cap)==433 and min(f.normal.z for f in cap)>.999,'Folded water')
    surface = tree([lake],basis)
    opening = tree([part(0),sc.objects[PREFIX+'冬岸·'+SHORE],
                    sc.objects[PREFIX+'冬岸·'+BANK]],basis)
    for y in np.linspace(MID-1.214,MID+1.214,37):
        for x in (-1.131,-.418,0.,.594,1.131):
            hit = surface.ray_cast((x,y,1.),(0.,0.,-1.),1.1)[0]
            require(hit and abs(hit.z-WATER_Z)<.001,'Dry spot in the bridge opening')
        h = SPRING+sqrt(RADIUS**2-(y-MID)**2)
        roof = opening.ray_cast((0.,y,WATER_Z+.003),(0.,0.,1.),.944)[0]
        require(roof and abs(roof.z-h)<.022,'Distorted soffit')
        for z in (WATER_Z+.014,h-.028):
            require(not opening.ray_cast((-1.25,y,z),(1.,0.,0.),2.5)[0],
                    'Stone in front of the opening')
    return round(SPRING+RADIUS-WATER_Z,4)


def check_walk(sc,bridge):
    from gallery_walk import run
    from gallery_trail import BASE, PEBBLES
    ground = [sc.objects[k] for k in (SOUTH,PREFIX+BASE,PREFIX+PEBBLES,
              PREFIX+'冬岸·'+BANK,PREFIX+'冬岸·'+SHORE,PREFIX+title('岸草'))]
    surface = tree(bridge+ground,Matrix.Identity(4))
    def cast(x,y,z,up,distance):
        hit,_,idx,_ = surface.ray_cast((x,y,z),(0.,0.,up),distance)
        return (hit.z if hit else None),idx
    route = routes()['crossing']
    samples = 0
    maximum = 0.
    for way in (route,route[::-1]):
        count,jump,fail = run(cast,way,width=.575,interval=.023)
        require(not fail,'Crossing approach '+str(fail[:3]))
        maximum = max(maximum,jump)
        samples += count
    for end in (-1,1):
        for k in range(5):
            y = end*(HALF+(k-.5)*RUN)*SCALE[1]
            z = TOP-k*RISE
            for x in (-.54,0.,.54):
                a,b,_ = world((x,y,z))
                hit = cast(a,b,z+.111,-1.,.14)[0]
                require(hit and abs(hit-z)<.001,'Landing and four steps')
    return samples,round(maximum,4)


def verify():
    bpy.context.view_layer.update()
    sc,source = scene('31'),scene('01')
    basis = Matrix.Translation(Vector(SITE))@Matrix.Rotation(TURN,4,'Z')
    own = [part(k) for k in range(len(OBJECTS))]+[sc.objects[PREFIX+LINES]]
    for i,(src,label,n) in enumerate(OBJECTS):
        ob = own[i]
        old = source.objects[src]
        require(src not in sc.objects and ob.name not in source.objects and
                ob.data!=old.data and len(old.data.vertices)==n and not ob.hide_render,
                'Changed master or source '+label)
    for ob,chi in zip(own,(176,6,960,2,2,34,4,5472,8,2,2,4)):
        me = ob.data
        require(len(me.vertices)-len(me.edges)+len(me.polygons)==chi,
                'Damaged stone, bead or rope '+ob.name)
    crown = here(coords(part(1)))
    require(np.linalg.norm(crown[:,:2].mean(0))<.001 and
            abs(crown[:,2].max()-TOP)<.001,'Moved bridge crest')
    p = here(coords(part(8)))
    require(np.linalg.norm(p[:1344].mean(0)-(-1.018,1.635,1.426))<.001 and
            p[:,0].max()<-.599,'Rescue ring location')
    line = tree([own[-1]],basis)
    hits = {f for f,_ in tree([part(8)],basis).overlap(line)}
    require(any(f<1344 for f in hits) and any(1344<=f<1744 for f in hits)
            and tree([part(2)],basis).overlap(line),'Detached handle, float or rail')
    height = check_pool(sc,basis)
    samples,jump = check_walk(sc,own)
    return dict(bridge_objects=len(own),span=round(2*RADIUS*sin(ALPHA),4),
                clearance=height,ring_stones=len(JOINTS)-1,steps=10,
                checks=samples,largest_rise=jump,walk_width=1.15)
