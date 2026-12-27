# SPDX-License-Identifier: GPL-3.0-or-later
"""游泳馆和教师公寓接缝检测。模型不落盘。先执行 natatorium.apply()。"""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

_APT = '教师公寓'
_POOL = '游泳馆'
_BODY = 'J3·泳馆·外墙和东南低翼'
_EAST = 'J3·泳馆·东南侧向凹口'
_RIBS = 'J3·泳馆·拱下玻璃带'
_VAULT = 'J3·泳馆·浅拱金属屋面与檐沟'
_TOWER = '沿游泳馆的窄楼'
_PREFIX = 'J3·泳馆接缝·'
_W = '铝合金窗组.'
_A = '室外机.'


def _scene(n):
    return next((s for s in bpy.data.scenes if s.name.startswith(n+' ')),None)


def _parts(mesh):
    link = list(range(len(mesh.vertices)))
    def root(i):
        while link[i]!=i:
            link[i] = link[link[i]]
            i = link[i]
        return i
    for e in mesh.edges:
        p,q = e.vertices
        link[root(q)] = root(p)
    blocks = {}
    for i in range(len(link)):
        blocks.setdefault(root(i),[]).append(i)
    return blocks.values()


def _vertices(o):
    world = o.matrix_world
    return [world@v.co for v in o.data.vertices]


def _bbox(points):
    return [f(v[i] for v in points) for f in (min,max) for i in range(3)]


def _rounded(v):
    return [round(t,5) for t in v]


def _is_inside(p,b):
    return all(b[k]-.0001<=p[k]<=b[k+3]+.0001 for k in range(3))


def _dims(a,b):
    return [max(0.,min(a[i+3],b[i+3])-max(a[i],b[i])) for i in range(3)]


def _brick(o):
    pts = _vertices(o)
    boxes = []
    for part in _parts(o.data):
        v = [pts[i] for i in part]
        if len(part)==8 and all(len({round(p[k],4) for p in v})==2 for k in range(3)):
            boxes.append(_bbox(v))
    return boxes


def _tree(o,mat=None):
    return BVHTree.FromPolygons(_vertices(o),[list(p.vertices)for p in o.data.polygons
        if mat is None or o.data.materials[p.material_index].name==mat])


def _plan():
    for bay in range(6):
        for floor in range(4):
            yield _APT,_A+str(179+bay*5+floor),'ac_enclosed' if floor<3 else 'ac_vault'
            yield _APT,_W+str(1589+bay*5+floor),'west_enclosed' if floor<3 else 'west_partial'
    for n in range(1539,1542):
        yield _APT,_W+str(n),'south_partial'
    for n in range(1626,1640):
        yield _POOL,_W+str(n),'east_closed' if n<1638 else 'east_partial'


def _contexts(scene):
    pool,apt = scene.objects[_BODY],scene.objects[_TOWER]
    def volume(b):
        return (b[3]-b[0])*(b[4]-b[1])*(b[5]-b[2])
    pool_blocks,apt_blocks = _brick(pool),_brick(apt)
    core = max(pool_blocks,key=volume)
    link = max(apt_blocks,key=volume)
    if abs(core[3]-89.966)>.01 or abs(core[5]-10.56)>.01 or abs(link[0]-90.01)>.02:
        raise RuntimeError('现况墙体位置与相交验证不符')
    trees = {n:_tree(scene.objects[n]) for n in [_BODY,_EAST,_RIBS,_VAULT,_TOWER]}
    roof = _tree(scene.objects[_VAULT],'拱顶·灰银')
    return dict(pool=pool_blocks,core=core,apt=apt_blocks,link=link,trees=trees,roof=roof)


def _measure(o,mode,context):
    pts = _vertices(o)
    box = _bbox(pts)
    tree = _tree(o)
    core,link = context['core'],context['link']
    item = dict(name=o.name,kind=mode,bounds_m=_rounded(box),vertices=len(pts))
    targets = (_TOWER,_EAST) if mode.startswith('east') else (_BODY,_RIBS,_VAULT)
    item['bvh_pairs'] = {n:len(tree.overlap(context['trees'][n]))for n in targets}
    if mode in ('ac_enclosed','west_enclosed'):
        item['inside_core'] = sum(_is_inside(p,core)for p in pts)
        item['depth_from_pool_east_face_m'] = _rounded([core[3]-box[3],core[3]-box[0]])
        item['intersection_extent_m'] = _rounded(_dims(box,core))
    if mode in ('ac_vault','west_partial'):
        diffs = []
        for p in pts:
            pt,_,_,_ = context['roof'].ray_cast(Vector((p.x,p.y,20.)),Vector((0.,0.,-1.)),12.)
            if pt is not None:
                diffs.append(float(pt.z-p.z))
        item['vertices_below_metal'] = sum(d>=0. for d in diffs)
        item['roof_hits'] = len(diffs)
        if diffs:
            item['metal_minus_vertex_z_m'] = _rounded([min(diffs),max(diffs)])
    if mode=='south_partial':
        blocks = context['pool']
        item['vertices_in_wing'] = sum(any(_is_inside(p,b)for b in blocks)for p in pts)
        dims = [_dims(box,b)for b in blocks]
        item['max_intersection_extent_xy_m'] = _rounded([max(d[i] if min(d)>.0001 else 0. for d in dims)for i in (0,1)])
    if mode.startswith('east'):
        item['vertices_in_apt_core'] = sum(_is_inside(p,link)for p in pts)
        item['intersection_extent_m'] = _rounded(_dims(box,link))
        item['coverage_along_y'] = round(item['intersection_extent_m'][1]/(box[4]-box[1]),5)
    return item


def inspect_conflicts():
    """读取当前 01 的原窗和原外机，不修改任何对象或集合。"""
    scene = bpy.context.scene
    if not scene.name.startswith('01 ') or _BODY not in scene.objects:
        raise RuntimeError('请先完成场景 01 的泳馆修订')
    bpy.context.view_layer.update()
    ctx = _contexts(scene)
    rows = []
    for c,n,mode in _plan():
        o = scene.objects[n]
        if n not in bpy.data.collections[c].objects or o.type!='MESH':
            raise ValueError('接缝校核缺失原构件 '+n)
        data = _measure(o,mode,ctx)
        if mode in ('ac_enclosed','west_enclosed'):
            assert data['inside_core']==data['vertices'],n
        if mode=='ac_vault':
            assert data['roof_hits']==data['vertices'] and data['metal_minus_vertex_z_m'][0]>-.03,n
        if mode=='west_partial':
            assert data['vertices_below_metal'] and data['metal_minus_vertex_z_m'][0]<0,n
        if mode=='south_partial':
            assert 0<data['vertices_in_wing']<data['vertices'],n
        if mode.startswith('east'):
            assert data['coverage_along_y']>0.38,n
        rows.append(data)
    return dict(pool_core_m=_rounded(ctx['core']),teacher_core_m=_rounded(ctx['link']),conflicts=rows)


def _trim(source,mode,name):
    """只改独立副本。保留可见端整扇、边框和已知窗台，缩掉封堵区。"""
    old = source.data
    world = _vertices(source)
    inv = source.matrix_world.inverted()
    if mode=='west_partial':
        # 保留窗头及上下框厚度，只缩短较长的下部玻璃。
        dz = 11.86-min(p.z for p in world)
        data = old.copy()
        data.name = name
        for v,p in zip(data.vertices,world):
            p.z += dz*max(0.,min(1.,(13.23-p.z)/(13.23-11.49)))
            v.co = inv@p
    else:
        axis,split,low = {
            _W+'1539':(0,94.455,94.28),
            _W+'1540':(0,94.455,94.28),
            _W+'1541':(0,94.455,94.28),
            _W+'1638':(1,236.209,236.03),
            _W+'1639':(1,235.743,235.76)
        }[source.name]
        a = min(p[axis]for p in world)
        coords = []
        remap = {}
        for part in _parts(old):
            lo,hi = (f(world[i][axis]for i in part)for f in (min,max))
            fixed_edge = lo < a+.19 and (hi<a+.20 or hi>split+.15)
            if not fixed_edge and (lo+hi)*.5 < split+.01:
                continue
            for i in part:
                p = world[i].copy()
                if fixed_edge and p[axis] < a+.2:
                    p[axis] += low-a
                elif p[axis]<split+.14:
                    # 只在上排三格窗贴近公寓处，前移半遮的首格压条。
                    if name.endswith('1639'):
                        p[axis] += .17
                remap[i] = len(coords)
                coords.append(tuple(inv@p))
        faces = [p for p in old.polygons if p.vertices[0] in remap]
        data = bpy.data.meshes.new(name)
        data.from_pydata(coords,[],[tuple(remap[i] for i in p.vertices)for p in faces])
        for mat in old.materials:
            data.materials.append(mat)
        for p,q in zip(faces,data.polygons):
            q.material_index = p.material_index
            q.use_smooth = p.use_smooth
        for layer in old.uv_layers:
            uv = data.uv_layers.new(name=layer.name,do_init=False)
            for p,q in zip(faces,data.polygons):
                for i,j in zip(p.loop_indices,q.loop_indices):
                    uv.data[j].uv = layer.data[i].uv
    data.update()
    if data.validate(verbose=False,clean_customdata=False) or not data.polygons or any(p.area<1.e-8 for p in data.polygons):
        raise ValueError('缩窗几何有误 '+name)
    obj = source.copy()
    obj.data = data
    obj.name = name
    obj['HZ2_基准'] = source.name
    obj['HZ2_来源'] = '01 已有窗与实测泳馆外轮廓的相交校正，保留可见端。'
    obj['推定'] = '实体接缝留空量及可见窄格的收边。'
    return obj


def clear_equipment():
    """执行于 01 两个外景主集合。原有 26、34、36 独立收藏不改动。"""
    scene = bpy.context.scene
    if not scene.name.startswith('01 '):
        raise RuntimeError('请先激活 01')
    if all(_PREFIX+n in scene.objects for _,n,k in _plan() if k.endswith('_partial')):
        return dict(status='already_applied')
    report = inspect_conflicts()
    plan = list(_plan())
    cols = {n:bpy.data.collections[n]for n in (_APT,_POOL)}
    protected = [s for s in (_scene('26'),_scene('34'),_scene('36')) if s is not None]
    previous = {s.name:tuple(sorted(o.name for o in s.objects))for s in protected}
    copies = []
    removed = []
    try:
        for c,n,k in plan:
            original = cols[c].objects[n]
            if len(original.users_collection)<2:
                raise ValueError('原件需由独立旧景集合保管 '+n)
            if k.endswith('_partial'):
                new = _trim(original,k,_PREFIX+n)
                copies.append((c,new,k))
                cols[c].objects.link(new)
            cols[c].objects.unlink(original)
            removed.append((cols[c],original))
        bpy.context.view_layer.update()
        if any(n in scene.objects for _,n,_ in plan):
            raise RuntimeError('旧窗或外机仍出现在 01')
        for s in protected:
            if previous[s.name]!=tuple(sorted(o.name for o in s.objects)):
                raise RuntimeError('历史或窗外场景不应被更动 '+s.name)
        ctx = _contexts(scene)
        fixed = []
        for _,o,k in copies:
            if o.name not in scene.objects:
                raise ValueError('接缝新窗没有正确接入')
            row = _measure(o,k,ctx)
            fixed.append(row)
            if any(row['bvh_pairs'].values()) or row.get('vertices_below_metal',0) or row.get('vertices_in_apt_core',0) or row.get('vertices_in_wing',0):
                raise RuntimeError('接缝未清除 '+str(row))
        report.update(status='ok',removed_from_current=len(removed)-len(copies),resized=len(copies),
                      retained_scenes=[s.name[:2]for s in protected],after=fixed,
                      collections=[c.name for c in cols.values()])
        return report
    except Exception:
        for col,obj in removed:
            if obj.name not in col.objects:
                col.objects.link(obj)
        for _,o,_ in copies:
            bpy.data.objects.remove(o,do_unlink=True)
        raise


def apply():
    """与其他外景模块顺序一致，在 natatorium 后、join_pool 前调用。"""
    return clear_equipment()
