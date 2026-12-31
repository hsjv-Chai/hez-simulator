# SPDX-License-Identifier: GPL-3.0-or-later
"""Small, reversible corrections to two casts in the bell court (full build).

The source casts define both poses, axes and size. The fronts establish
visible folds, the curled opening and a waterfall motif, not lettering or
facial likeness. Depths and the portions hidden by the figures are estimates.
"""
import json
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

import kit
import plaza as p
from pool_seam import _mesh_parts

READ = 'J1·读书像 · 交腿与卷页'
SEAT = 'J1·读书像 · 叠石与坐墩'
HAT = 'J1·持帽立像 · 搭臂外套与礼帽'
ROCK = '石刻背景 · 双坡轮廓'
CAST = 'J1·读书像 · 交腿与双手'
SHIRT = 'J1·读书像 · 尖领领带与胸袋'
BOOK = 'J1·读书像 · 卷口与折页'
POCKETS = 'J1·持帽立像 · 胸袋和下袋盖'
RELIEF = 'J1·石刻背景 · 双坡石与层岩跌水'
STORE = 'J1 · 存档 | 钟旁像与背石原件'
KEY = 'J1·钟旁雕塑复核'
OLD = [READ, ROCK]
NEW = [CAST, SHIRT, BOOK, POCKETS, RELIEF]
CUT = set(range(476, 644)) | set(range(2586, 2706))
BASIS = Matrix.Rotation(math.radians(-13.2), 4, 'Z')


def _tree(obj, parts, frame=None):
    verts = [v.co for v in obj.data.vertices]
    if frame is not None:
        verts = [frame @ v for v in verts]
    faces = [f.vertices[:] for _, fs in parts for f in fs]
    return BVHTree.FromPolygons(verts, faces)


def _fold(m, body, levels, depth, mat):
    """Sample the curved garment instead of placing a floating flat patch."""
    rows = []
    for z, a, b in levels:
        front, back = [], []
        for j in range(7):
            x = a + (b-a)*j/6
            hit = body.ray_cast((x, -1., z), (0, 1, 0))[0]
            if hit is None:
                raise ValueError(('衣片离开衣身', x, z))
            front.append((x, hit.y-depth*(.9+.2*math.sin(math.pi*j/6)), z))
            back.append((x, hit.y+.008, z))
        rows.append(front+back[::-1])
    m.skin(rows, mat, False)


def _shirt(reader, parts):
    m = p._Mesh()
    body = _tree(reader, parts[:3])
    # Both collar points sweep around the existing neck band. The knot
    # overlaps the upper edges of the tie, which turns under the book.
    for sign in (-1, 1):
        levels = []
        for z, a, b in [(1.063,.040,.045),(1.079,.031,.059),(1.098,.019,.076),
                        (1.119,.004,.083),(1.135,.021,.087),(1.155,.056,.085),
                        (1.17,.077,.081)]:
            lo, hi = sorted((.025+sign*a,.025+sign*b))
            levels.append((z, lo, hi))
        _fold(m, body, levels, .012, p.MID)
    _fold(m, body, [(.816,-.008,.016),(.875,-.025,.035),(.96,-.012,.041),
                    (1.02,-.003,.037),(1.059,.01,.037),(1.079,.014,.039)],
          .011, p.MID)
    _fold(m, body, [(1.058,.015,.036),(1.069,.01,.042),(1.098,.004,.047),
                    (1.111,.016,.034)], .023, p.BRONZE)
    _fold(m, body, [(.972,.096,.17),(.98,.093,.177),(.991,.094,.178)],
          .007, p.MID)
    return m


def _pockets(standing, parts):
    m = p._Mesh()
    body = _tree(standing, [parts[29]], BASIS.inverted())
    m.frame = BASIS
    # Existing seam at the waist is the upper edge of the pocket flap.
    _fold(m, body, [(1.101,.13,.191),(1.107,.123,.204),(1.141,.115,.205),
                    (1.159,.112,.202),(1.164,.116,.19)], .012, p.MID)
    _fold(m, body, [(1.449,.126,.188),(1.453,.12,.201),(1.477,.117,.202),
                    (1.484,.136,.198)], .008, p.MID)
    return m


def _book():
    """Sweep a continuous return fold. The eye of each roll stays open."""
    m = p._Mesh()
    # Each section follows the opening of the book, not a painted line.
    def leaf(data, mat, thickness):
        upper = [Vector(k) for k in data]
        lower = [Vector((x-.05, y-.035, .79-.21*x)) for x, y, z in upper]
        rows = []
        for i, (lo, hi) in enumerate(zip(lower, upper)):
            t = upper[min(i+1,len(upper)-1)]-upper[max(i-1,0)]
            n = t.cross(hi-lo).normalized()*(thickness/2)
            rows.append([lo-n,hi-n,hi+n,lo+n])
        start = len(m.faces)
        m.skin(rows, mat, False)
        for j in range(start+1,len(m.faces)-1,4):
            m.smooth[j] = m.smooth[j+2] = True
            m.indices[j+1] = m.slots.index(p.EDGE)
    m.slots.append(p.EDGE)
    leaf([(.055,-.389,1.008),(.061,-.376,1.017),(.052,-.364,1.026),
          (.035,-.361,1.029),(.022,-.371,1.027),(.017,-.39,1.02),
          (.022,-.409,1.008),(.039,-.42,.997),(.064,-.424,.988),
          (.105,-.42,.984),(.135,-.406,.981),(.146,-.389,.98),
          (.138,-.374,.981),(.114,-.367,.984),(.094,-.37,.984),
          (.078,-.38,.981)], p.BRONZE, .008)
    leaf([(.078,-.379,.981),(.077,-.367,.991),(.101,-.353,.99),
          (.13,-.344,.981),(.16,-.337,.97),(.194,-.331,.95),
          (.221,-.323,.931)], p.MID, .009)
    return m


def _carving(x, z):
    """A shallow continuous cut into the stone. All lengths are estimates."""
    cut = np.zeros_like(x)
    def stroke(points, radius, depth):
        for (a,b), (c,d) in zip(points, points[1:]):
            u,v = c-a,d-b
            t = np.clip(((x-a)*u+(z-b)*v)/(u*u+v*v),0.,1.)
            r2 = ((x-a-u*t)**2+(z-b-v*t)**2)/radius**2
            np.maximum(cut, depth*np.maximum(0.,1.-r2)**2, out=cut)

    # Low ledges flanking the falls. Preserve the blank upper edge.
    for pts in (
        [(-1.13,.916),(-.94,.937),(-.66,.95),(-.482,.95)],
        [(-1.155,.79),(-.868,.789),(-.796,.827),(-.61,.83)],
        [(-1.145,.743),(-.902,.74),(-.811,.714),(-.64,.687)],
        [(-1.128,.596),(-.856,.602),(-.751,.451),(-.702,.353)],
        [(-1.119,.47),(-.851,.497),(-.787,.397)],
        [(.114,.975),(.277,.965),(.538,.961),(.825,.996),(1.091,1.001)],
        [(.171,.947),(.297,.94),(.527,.954)],
        [(.564,.889),(.677,.857),(.855,.833),(.97,.847)],
        [(.772,.757),(.897,.733),(1.041,.746)],
        [(.826,.601),(.926,.674),(1.066,.681)],
        [(.855,.567),(.961,.624),(1.063,.635)],
        [(.653,.238),(.86,.385),(1.016,.412),(1.173,.351)]):
        stroke(pts,.027,.012)
    # Four channels share a shoulder. The wider right return is paler
    # than the surrounding rock, with narrow longitudinal grooves.
    s = np.clip((z-.408)/.503,0.,1.)
    inset = .198*s**6
    left = .344-.048*s-inset
    right = .815-.066*s-inset
    u = (x-left)/(right-left)
    wet = (u>0.) & (u<1.) & (z>.391+.06*np.sin(u*8.)) & (z<.908-.022*u)
    for h in (.014,.076,.238,.335,.394,.53,.57,.737,.912,.955):
        ridge = np.maximum(0.,1.-((u-h-.008*np.sin(17*z+9*h))/.034)**2)
        np.maximum(cut, .013*ridge*wet, out=cut)
    stroke([(.119,.817),(.274,.661),(.292,.553),(.42,.439),(.451,.333)],.029,.017)
    stroke([(.24,.47),(.358,.373),(.416,.287),(.598,.259),(.706,.296)],.033,.013)
    stroke([(.561,.472),(.637,.497),(.726,.472),(.794,.506)],.019,.011)
    light = wet & (u>.29) & (cut<.008)
    return cut + wet*.006, light


def _relief(original, standing):
    """Retain all original perimeter, return and foot vertices.

    The old zigzags are loose rods in front of the stone. Replace only
    the front triangulation and those rods by a watertight surface.
    """
    m = p._Mesh()
    dark = kit.material('J1·刻石 · 褐灰',(.14,.103,.09),.86).name
    cut = kit.material('J1·刻石 · 阴线',(.087,.062,.055),.89).name
    pale = kit.material('J1·刻石 · 浅色岩纹',(.284,.239,.207),.81).name
    xf = (standing.matrix_world @ BASIS).inverted() @ original.matrix_world
    inv = xf.inverted()
    points = [v.co.copy() for v in original.data.vertices]
    face = [xf @ v for v in points[:17]]
    if max(v.y for v in face)-min(v.y for v in face)>.003:
        raise ValueError('背石方向已变')
    m.verts = [tuple(v) for v in points[:34]]
    for f in original.data.polygons:
        if 17 <= max(f.vertices) < 34:
            m._face(f.vertices[:], dark, False)
    # Use the original perimeter as the sole constrained boundary.
    coords = [(v.x,v.z) for v in face]
    def samples(a,b,lo,hi,spacing):
        for x in np.arange(a,b,spacing):
            for z in np.arange(lo,hi,spacing):
                coords.append((x,z))
    samples(-1.163,.09,.19,1.05,.021)
    samples(.09,.84,.211,1.024,.011)
    samples(.845,1.173,.21,.971,.016)
    samples(-1.124,.791,1.069,1.178,.045)
    edges = [(i,(i+1)%17) for i in range(17)]
    verts, _, tris, indices, _, _ = delaunay_2d_cdt(coords,edges,[],1,.000001)
    x,z = np.array(verts).T
    depth,light = _carving(x,z)
    mat = np.where(light,pale,np.where(depth>.009,cut,dark))
    normal = (face[1]-face[0]).cross(face[15]-face[0]).normalized()
    remap = {}
    for i,(a,b) in enumerate(verts):
        if indices[i] and indices[i][0]<17:
            remap[i] = indices[i][0]
        else:
            y = (normal.dot(face[0])-normal.x*a-normal.z*b)/normal.y
            remap[i] = len(m.verts)
            m.verts.append(tuple(inv @ Vector((a,y+depth[i],b))))
    for tri in tris:
        i,j,k = tri
        m._face([remap[t] for t in tri], mat[i] if mat[i]==mat[j] else mat[k], True)
    # Preserve the separate partly buried side stone including its shading.
    offset = len(m.verts)-818
    m.verts.extend(tuple(v) for v in points[818:])
    for f in original.data.polygons:
        if min(f.vertices)>=818:
            m._face([j+offset for j in f.vertices],p.STONE,f.use_smooth)
    return m


def _sources():
    reader, standing, stone = [kit.d.objects[k] for k in (READ,HAT,ROCK)]
    if [len(o.data.vertices) for o in (reader, standing, stone)] != [2706,5114,911]:
        raise ValueError('原像网格已更新，请重新核对衣襟和背石')
    parts = [list(_mesh_parts(o.data)) for o in (reader, standing, stone)]
    if ([len(a) for a in parts] != [36,165,58]
            or parts[0][3][0][0]!=476 or parts[0][32][0][0]!=2586
            or parts[1][29][0]!=list(range(1204,1428))
            or parts[2][0][0]!=list(range(34))
            or parts[2][-1][0]!=list(range(818,911))):
        raise ValueError('原像部件次序已更新')
    return reader, standing, stone, *parts[:2]


def _ease(reader, parts):
    """Unfold two inverted inner creases without changing the bend centres."""
    corrections = {}
    for index, ring in ((10,3),(18,4)):
        ids = parts[index][0]
        def centre(k):
            return sum((reader.data.vertices[i].co for i in ids[18*k:18*(k+1)]),Vector())/18
        axis = (centre(ring+2)-centre(2)).normalized()
        for i in ids[18*ring:18*(ring+1)]:
            a = reader.data.vertices[i].co
            b = reader.data.vertices[i+18].co
            gap = (b-a).dot(axis)
            if gap<.003:
                move = axis*((.003-gap)/2)
                if move.length>.011:
                    raise ValueError('内褶偏差超出修补范围')
                corrections[i] = a-move
                corrections[i+18] = b+move
    return corrections


def apply():
    col = kit.d.collections[p.COL]
    if KEY in col:
        verify()
        return json.loads(col[KEY])
    if any(k in kit.d.objects for k in NEW):
        raise ValueError('雕塑校正件重名')
    reader, standing, stone, rp, sp = _sources()
    # Existing torso, face, fingers, crossed legs and the entire stepped
    # seat remain untouched. Archive the complete earlier reading figure.
    cast = reader.copy()
    cast.name = CAST
    p._link(cast,col,reader.parent,reader.matrix_world.copy())
    kit.trim(cast,lambda _,i: i in CUT)
    corrections = _ease(reader,rp)
    retained = (v.index for v in reader.data.vertices if v.index not in CUT)
    for vertex,i in zip(cast.data.vertices,retained):
        if i in corrections:
            vertex.co = corrections[i]
    cast.data.update()
    cast.data.name = CAST
    cast['原件'] = READ
    cast['范围'] = '保留姿势，顺平原膝弯与肘弯内侧反折面。'
    for name,model,source,note in (
        (SHIRT,_shirt(reader,rp),reader,'双尖领口、小领结和胸前袋口。衣褶起伏为估计。'),
        (BOOK,_book(),reader,'卷起的页口、向外垂落的折页，保持原手势。'),
        (POCKETS,_pockets(standing,sp),standing,'原驳领、领带和礼帽不变，沿衣身补袋口与袋盖。'),
        (RELIEF,_relief(stone,standing),stone,'保留双坡轮廓与侧石，层岩跌水仅取可见走势。')):
        obj = model.write(name[len(p.PFX):],col,source.parent,source.matrix_world.copy())
        obj['原件'] = source.name
        obj['范围'] = note
    for o in (reader,stone):
        kit.park(o,STORE)
    bpy.context.view_layer.update()
    result = dict(
        collection=col.name, before=[READ,HAT,ROCK], after=[CAST,SHIRT,BOOK,HAT,POCKETS,RELIEF],
        archived=OLD, new=NEW, retained=[SEAT,HAT],
        groups={'读书像':dict(before=[READ,SEAT],after=[CAST,SHIRT,BOOK,SEAT]),
                '持帽立像':dict(before=[HAT],after=[HAT,POCKETS]),
                '背石':dict(before=[ROCK],after=[RELIEF])},
        views={'读书像':dict(eye=[35.372,141.841,1.658],target=[34.874,143.143,1.532],hfov=73),
               '持帽立像':dict(eye=[32.747,141.089,1.687],target=[33.276,144.745,1.925],hfov=36)},
        checks=verify())
    col[KEY] = json.dumps(result,ensure_ascii=False)
    return result


def verify():
    import bmesh
    reader, standing, stone, rp, sp = _sources()
    archive = kit.d.collections[STORE]
    if any(o.name not in archive.objects or o.users_scene for o in (reader,stone)):
        raise ValueError('原像或原背石未单独存档')
    items = [kit.d.objects[n] for n in NEW]
    for obj,source in zip(items,(reader,reader,reader,standing,stone)):
        # Archived objects have no evaluated matrix_world after a reload.
        src = source.matrix_parent_inverse @ source.matrix_basis
        dst = obj.matrix_parent_inverse @ obj.matrix_basis
        if (obj.name not in kit.scene('01').objects or obj.name not in kit.scene('31').objects
                or obj.parent!=standing.parent or obj.hide_render or obj.hide_viewport
                or set(obj.users_scene)!=set(standing.users_scene)
                or any(abs(a-b)>1e-5 for r,s in zip(src,dst)
                       for a,b in zip(r,s))):
            raise ValueError(('雕塑定位或归属已变',obj.name))
        bm = bmesh.new()
        try:
            bm.from_mesh(obj.data)
            if any(not e.is_manifold or not e.is_contiguous for e in bm.edges):
                raise ValueError(('雕塑表面未闭合',obj.name))
            if bm.calc_volume(signed=True)<=0 or any(f.calc_area()<1e-12 for f in bm.faces):
                raise ValueError(('雕塑存在反面或退化面',obj.name))
        finally:
            bm.free()
    cast, shirt, book, pockets, relief = items
    corrections = _ease(reader,rp)
    kept = [corrections.get(v.index,v.co) for v in reader.data.vertices if v.index not in CUT]
    if (len(kept)!=len(cast.data.vertices) or any(
            (v.co-p0).length>.00001 for v,p0 in zip(cast.data.vertices,kept))):
        raise ValueError('读书像既有姿态已变')
    limits = list(stone.data.vertices[:34])+list(stone.data.vertices[818:])
    revised = list(relief.data.vertices[:34])+list(relief.data.vertices[-93:])
    if any((v.co-w.co).length>.00001 for v,w in zip(limits,revised)):
        raise ValueError('双坡外缘或侧石定位已变')
    shell = list(_mesh_parts(relief.data))
    if len(shell)!=2 or len(shell[1][0])!=93:
        raise ValueError('背石浮雕有孤立图案')
    def parts_of(o):
        result = []
        for ids,fs in _mesh_parts(o.data):
            tree = _tree(o,[(ids,fs)])
            if any(i<j and set(fs[i].vertices).isdisjoint(fs[j].vertices)
                   for i,j in tree.overlap(tree)):
                raise ValueError(('单块表面自交',o.name,min(ids)))
            result.append(tree)
        return result
    parts_of(cast)
    body = _tree(reader,rp[:3])
    coat = _tree(standing,[sp[29]])
    if (not all(t.overlap(body) for t in parts_of(shirt))
            or not all(t.overlap(coat) for t in parts_of(pockets))):
        raise ValueError('衣领或袋口离开衣身')
    leaves = parts_of(book)
    touching = sum(bool(leaves[0].overlap(_tree(reader,[rp[i]]))) for i in (22,24,26,28,30))
    if touching<3 or not leaves[0].overlap(leaves[1]):
        raise ValueError(('持书手势未接触卷页或折页分离',touching))
    return dict(new_objects=len(NEW),kept_cast_vertices=len(kept)-len(corrections),
                eased_inner_vertices=len(corrections),kept_stone_vertices=len(limits),
                book_contacts=touching,relief_islands=len(shell),unchanged_pose=True)
