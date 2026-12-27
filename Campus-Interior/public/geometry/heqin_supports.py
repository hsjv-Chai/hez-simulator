# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent rooftop pads for scene 01, after heqin_base.apply()."""
import math

import bpy
from mathutils import Vector


_SRC = "J1·鹤琴 · 保留机房与管线"
_ROOF = "檐带与灰瓦"
_MAT = "预制混凝土·压顶"
_TAG = "hz2_heqin_roof_supports"
_NAMES = (
    "J2·鹤琴 · 风冷机组基脚垫层",
    "J2·鹤琴 · 管线托脚垫层",
    "J2·鹤琴 · 风管圆端垫座",
    "J2·鹤琴 · 屋顶杆和斜撑垫座",
)
_NOTES = (
    "39 台风冷机组，沿 78 条原基脚下缘补至防水层，保留共享的原机组网格。",
    "按屋面管线下方 35 条外露混凝土托脚的底面逐处补足，跳过西机房内两条。",
    "两列铝制风管的四处圆端下方各补一座，直径按可用净距估计。",
    "沿用东南侧原有垫座的尺寸，补其余三处杆座及九处外露斜撑脚。斜撑小座尺寸为估计。",
)


def _faces(obj, slots, up=False):
    """Get world points of horizontal soles, including the slightly tilted stays."""
    mx = obj.matrix_world
    normal = mx.to_3x3().inverted().transposed()
    labels = {i: m.name for i, m in enumerate(obj.data.materials)
              if m and m.name in slots}
    for poly in obj.data.polygons:
        label = labels.get(poly.material_index)
        if label is None:
            continue
        nz = (normal @ poly.normal).normalized().z
        if (nz if up else -nz) < .93:
            continue
        points = [mx @ obj.data.vertices[i].co for i in poly.vertices]
        lo = [min(p[i] for p in points) for i in range(3)]
        hi = [max(p[i] for p in points) for i in range(3)]
        if hi[2] - lo[2] < .008:
            yield label, points, (*lo, *hi)


def _measure(src, roof, units, plinths):
    planes = [b for _, _, b in _faces(roof, {"屋面防水卷材"}, up=True)
              if b[3] - b[0] > 50 and b[4] - b[1] > 22]
    if len(planes) != 1:
        raise RuntimeError("鹤琴书院屋面基准已变")
    x0, y0, floor, x1, y1, _ = planes[0]
    strips, pipes, rounds, masts, stays, fixed = [], [], [], [], [], []
    for unit in units:
        feet = [b for _, p, b in _faces(unit, {_MAT})
                if len(p) == 4 and .04 < b[2] - floor < .085
                and .105 < b[3] - b[0] < .14 and .93 < b[4] - b[1] < 1.10]
        if len(feet) != 2:
            raise RuntimeError("请复核风冷机组底脚 " + unit.name)
        strips.extend(feet)
    for label, points, b in _faces(src, {_MAT, "铝合金", "压顶·银灰", "雨水管"}):
        dx, dy, gap = b[3] - b[0], b[4] - b[1], b[2] - floor
        if label == _MAT and len(points) == 4 and -.02 < gap < 0 and .29 < dx < .31:
            fixed.append(b)
        elif label == _MAT and .045 < gap < .11 and len(points) == 4:
            if .17 < min(dx, dy) < .18 and .76 < max(dx, dy) < .79:
                pipes.append(b)
        elif label == "铝合金" and len(points) == 12 and .09 < gap < .10:
            if .87 < min(dx, dy) and max(dx, dy) < .89:
                rounds.append(b)
        elif label == "压顶·银灰" and .07 < gap < .08 and len(points) == 4:
            if .24 < min(dx, dy) and max(dx, dy) < .25:
                masts.append(b)
        elif label == "雨水管" and .07 < gap < .08 and len(points) == 5:
            if max(dx, dy) < .024:
                stays.append(b)
    if [len(a) for a in (strips, pipes, rounds, masts, stays, fixed)] != [78, 37, 4, 4, 12, 1]:
        raise RuntimeError("鹤琴屋顶设备或原杆座已变，需重新核对露空处")
    # Two of the original pipe runs go through a closed room. The bottoms
    # inside that room are already enclosed by its solid wall and plinth.
    enclosed = [b for _, _, b in _faces(plinths, {"石灰岩·浅米", "西区·灰面砖"}, up=True)]
    pipes = [p for p in pipes if not any(
        a[0] < p[0] < p[3] < a[3] and a[1] < p[1] < p[4] < a[4] for a in enclosed)]
    if len(enclosed) != 3 or len(pipes) != 35:
        raise RuntimeError("原机房覆盖的管托范围已变")
    for b in strips + pipes + rounds + masts + stays:
        if not (x0 < b[0] < b[3] < x1 and y0 < b[1] < b[4] < y1):
            raise RuntimeError("屋顶托脚超出防水面范围")
    # The southeast mast already has a plinth. Its stay ends lie below
    # the sloping tiles. Leave all four contacts at that corner alone.
    a = fixed[0]
    fixed_xy = _centre(a)
    free = [b for b in masts if math.dist(_centre(b), fixed_xy) > .03]
    braces = [b for b in stays if math.dist(_centre(b), fixed_xy) > .60]
    if (len(free) != 3 or len(braces) != 9 or
            any(sum(.50 < math.dist(_centre(c), _centre(b)) < .53
                    for c in braces) != 3 for b in free)):
        raise RuntimeError("原屋顶杆或斜撑位置不符")
    return floor, strips, pipes, rounds, free, braces, (a[3] - a[0], a[4] - a[1])


def _centre(b):
    return ((b[0] + b[3]) / 2, (b[1] + b[4]) / 2)


def _rect(x, y, w, d):
    return [(x + i * w / 2, y + j * d / 2)
            for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def _pads(strips, pipes, rounds, masts, stays, footprint):
    # A recessed joint avoids coplanar sides on the existing concrete feet.
    groups = [[], [], [], []]
    for pads, items in zip(groups, (strips, pipes)):
        for b in items:
            w, d = b[3] - b[0] - .008, b[4] - b[1] - .008
            pads.append((_rect(*_centre(b), w, d), b[2] + .012))
    for b in rounds:
        x, y = _centre(b)
        # Keep the rear pair clear of the nearby transverse pipe support.
        radius = min(b[3] - b[0], b[4] - b[1]) * .34
        ring = [(x + radius * math.cos(j * math.tau / 12),
                 y + radius * math.sin(j * math.tau / 12)) for j in range(12)]
        groups[2].append((ring, b[2] + .012))
    for b in masts:
        groups[3].append((_rect(*_centre(b), *footprint), b[2] + .040))
    for b in stays:
        groups[3].append((_rect(*_centre(b), .106, .106), b[5] + .014))
    return groups


def _emit(src, name, note, pads, floor, mat):
    tx = src.matrix_world.inverted()
    verts, faces = [], []
    for polygon, top in pads:
        k, n = len(verts), len(polygon)
        for z in (floor - .010, top):
            verts.extend(tx @ Vector((x, y, z)) for x, y in polygon)
        faces.extend([tuple(range(k + n - 1, k - 1, -1)), tuple(range(k + n, k + 2*n))])
        for j in range(n):
            a, b = k + j, k + (j + 1) % n
            faces.append((a, b, b + n, a + n))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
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
        raise RuntimeError("垫座网格异常 " + name)
    ob = bpy.data.objects.new(name, me)
    for col in src.users_collection:
        col.objects.link(ob)
    ob.parent = src.parent
    ob.matrix_parent_inverse = src.matrix_parent_inverse.copy()
    ob.matrix_basis = src.matrix_basis.copy()
    ob[_TAG] = 1
    ob["依据"] = note
    return dict(name=ob.name, pads=len(pads), vertices=len(verts), faces=len(faces))


def apply():
    """Seat the retained equipment without editing any of the source meshes."""
    bpy.context.view_layer.update()
    objs = bpy.context.scene.objects
    src = objs[_SRC]
    done = [bpy.data.objects.get(n) for n in _NAMES]
    if any(done):
        if not all(o and o.get(_TAG) == 1 and set(o.users_collection) == set(src.users_collection)
                   for o in done):
            raise RuntimeError("屋面设备垫座重名或集合已变")
        return dict(already_applied=True, objects=list(_NAMES))
    units = [objs[f"风冷机组.{i:03d}"] for i in range(36, 75)]
    survey = _measure(src, objs[_ROOF], units, objs["J2·鹤琴 · 三间机房基脚"])
    floor = survey[0]
    groups = _pads(*survey[1:])
    parts = [_emit(src, n, note, pads, floor, src.data.materials[_MAT])
             for n, note, pads in zip(_NAMES, _NOTES, groups)]
    bpy.context.view_layer.update()
    gaps = {name: sorted({round((b[2] - floor) * 1000, 2) for b in items})
            for name, items in zip(("units", "pipes", "ducts", "masts", "stays"), survey[1:6])}
    return dict(objects=list(_NAMES), deck_z=round(floor, 6), gaps_mm=gaps,
                parts=parts, pads=sum(p["pads"] for p in parts),
                vertices=sum(p["vertices"] for p in parts), faces=sum(p["faces"] for p in parts))
