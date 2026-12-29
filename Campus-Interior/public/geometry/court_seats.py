# SPDX-License-Identifier: GPL-3.0-or-later
"""Fit the two upper stays of each basketball backboard after canopy.apply()."""
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


_SOURCES = ("篮架",) + tuple(f"篮架.{j:03d}" for j in range(1, 12))
_NAMES = tuple(f"J2·篮架 {j:02d} · 篮板背面接座" for j in range(1, 13))
_TAG = "hz2_backboard_seat"
_PLATE = "压顶·银灰"
_TUBE = "包塑围网"
_GLASS = "玻璃·浅中性"


def _require(test, message):
    if not test:
        raise ValueError(message)


def _geometry(mesh):
    """Find the actual glass and upper end rings in the shared local frame."""
    slots = {i: m.name for i, m in enumerate(mesh.materials)
             if m and m.name in (_GLASS, _TUBE)}
    glass, graph = set(), {}
    for p in mesh.polygons:
        kind = slots.get(p.material_index)
        if kind == _GLASS:
            glass.update(p.vertices)
        elif kind == _TUBE:
            ids = tuple(p.vertices)
            for i in ids:
                graph.setdefault(i, set()).update(ids)
    _require(len(glass) == 8, "篮板玻璃轮廓已变")
    front = min(mesh.vertices[i].co.y for i in glass)
    rear = max(mesh.vertices[i].co.y for i in glass)
    _require(.023 < rear - front < .025, "篮板厚度不符")
    seats = []
    while graph:
        todo, ids = {next(iter(graph))}, set()
        while todo:
            i = todo.pop()
            ids.add(i)
            todo.update(graph.pop(i) - ids)
        if len(ids) != 16:
            continue
        points = [mesh.vertices[i].co for i in ids]
        if min(v.z for v in points) < 2.80 or max(v.z for v in points) < 3.8:
            continue
        end = [v for v in points if v.z > 3.75]
        _require(len(end) == 8, "篮架上斜撑端圈无法定位")
        centre = sum(end, Vector()) / len(end)
        gap = min(v.y for v in end) - rear
        _require(.054 < gap < .056 and .60 < abs(centre.x) < .61,
                 "篮架上斜撑与背板间距已变")
        seats.append((centre, gap, ids))
    seats.sort(key=lambda a: a[0].x)
    _require(len(seats) == 2 and seats[0][0].x < 0 < seats[1][0].x, "篮架上斜撑数量不符")
    return glass, rear, seats


def _make_mesh(source, rear, seats):
    verts, faces, slots = [], [], []
    for centre, gap, ids in seats:
        x, y, z = centre
        start = len(verts)
        # A continuous chamfered socket with a thin mounting flange. The
        # flange enters the 24 mm board by 5 mm, never reaching its front.
        profile = ((rear - .005, .061, .057, .008),
                   (rear + .010, .061, .057, .008),
                   (rear + .013, .058, .054, .007),
                   (rear + .013, .048, .048, .006),
                   (y + .028, .048, .048, .006),
                   (y + .034, .043, .043, .006))
        for depth, a, b, bevel in profile:
            ring = ((-a+bevel, -b), (a-bevel, -b), (a, -b+bevel), (a, b-bevel),
                    (a-bevel, b), (-a+bevel, b), (-a, b-bevel), (-a, -b+bevel))
            verts.extend((x+dx, depth, z+dz) for dx, dz in ring)
        faces.extend((tuple(range(start, start+8)), tuple(range(len(verts)-1, len(verts)-9, -1))))
        slots.extend((0, 1))
        for j in range(len(profile)-1):
            k = start + 8*j
            for i in range(8):
                a, b = k+i, k+(i+1) % 8
                faces.append((a, a+8, b+8, b))
                slots.append(0 if j < 3 else 1)
    me = bpy.data.meshes.new("J2·篮板背面 · 两枚带边接座")
    me.from_pydata(verts, [], faces)
    for mat in (_PLATE, _TUBE):
        me.materials.append(source.materials[mat])
    me.polygons.foreach_set("material_index", slots)
    me.update()
    uv = me.uv_layers.new(name="公制投影")
    for p in me.polygons:
        axis = max(range(3), key=lambda j: abs(p.normal[j]))
        for i in p.loop_indices:
            v = me.vertices[me.loops[i].vertex_index].co
            uv.data[i].uv = ((v.y, v.z), (v.x, v.z), (v.x, v.y))[axis]
    me.update()
    if me.validate(verbose=False):
        bpy.data.meshes.remove(me)
        raise ValueError("篮板接座网格有误")
    return me


def _check_pair(src, ob, spec):
    _require(ob.get(_TAG) == 1 and ob.parent == src and not ob.hide_render
             and not ob.hide_viewport and set(ob.users_collection) == set(src.users_collection),
             "篮板接座缺失或归属不符 " + src.name)
    glass, rear, seats = spec
    # Compare in the source frame, including the saved object's transforms.
    rel = src.matrix_world.inverted() @ ob.matrix_world
    pts = [rel @ v.co for v in ob.data.vertices]
    back = [v.co for v in src.data.vertices]
    ts = [tuple(t.vertices) for t in src.data.loop_triangles]
    orig = BVHTree.FromPolygons(back, ts, all_triangles=True)
    _require(len(pts) == 96 and len(ob.data.polygons) == 84, "篮板接座拓扑已变 " + ob.name)
    for j, (centre, gap, stay) in enumerate(seats):
        sub = pts[j*48:(j+1)*48]
        _require(abs(min(v.y for v in sub) - rear + .005) < .0001,
                 "底板未贴合或穿过玻璃 " + ob.name)
        tris = [tuple(i - j*48 for i in t.vertices) for t in ob.data.loop_triangles
                if all(j*48 <= i < (j+1)*48 for i in t.vertices)]
        _require(len(tris) == 92, "接座面不完整 " + ob.name)
        pad = BVHTree.FromPolygons(sub, tris, all_triangles=True)
        touched = {i for _, t in pad.overlap(orig) for i in ts[t]}
        _require(touched & glass and touched & stay and touched <= (glass | stay),
                 "篮板接座缺少接触或碰到其他构件 " + ob.name)


def verify(scene=None):
    """Read-only. Accept a Scene or '01'/'31', or check both by default."""
    if scene is None:
        return {s: verify(s) for s in ("01", "31")}
    if isinstance(scene, str):
        scene = next(s for s in bpy.data.scenes if s.name.startswith(scene + " "))
    spec, meshes = {}, set()
    for original, name in zip(_SOURCES, _NAMES):
        src, ob = scene.objects[original], scene.objects[name]
        if src.data not in spec:
            spec[src.data] = _geometry(src.data)
        _check_pair(src, ob, spec[src.data])
        meshes.add(ob.data)
    return dict(racks=len(_SOURCES), seats=len(_NAMES)*2, meshes=len(meshes),
                board_contacts=24, stay_contacts=24, unintended_contacts=0)


def apply():
    """Add paired child meshes to 12 existing racks. Never edit the racks."""
    bpy.context.view_layer.update()
    scene = bpy.context.scene
    sources = [scene.objects[n] for n in _SOURCES]
    done = [bpy.data.objects.get(n) for n in _NAMES]
    found = any(done)
    if found:
        _require(all(o and o.get(_TAG) == 1 and o.name in scene.objects for o in done),
                 "篮板接座重名或缺失")
    srcmesh = sources[0].data
    _require(all(o.data == srcmesh for o in sources), "十二副篮架已不共用原网格")
    glass, rear, seats = _geometry(srcmesh)
    if not found:
        me = _make_mesh(srcmesh, rear, seats)
        for src, name in zip(sources, _NAMES):
            ob = bpy.data.objects.new(name, me)
            for col in src.users_collection:
                col.objects.link(ob)
            ob.parent = src
            ob.matrix_parent_inverse = Matrix.Identity(4)
            ob.matrix_basis = Matrix.Identity(4)
            ob[_TAG] = 1
            ob["依据"] = "按细化篮架斜撑端圈与篮板玻璃的实空间距补接。接座外形按现有净距估计。"
        bpy.context.view_layer.update()
    check = verify(scene)
    return dict(objects=list(_NAMES), sources=list(_SOURCES), seats=check["seats"],
                gaps_mm=[round(gap*1000, 2) for _, gap, _ in seats],
                already_applied=found, checks=check)
