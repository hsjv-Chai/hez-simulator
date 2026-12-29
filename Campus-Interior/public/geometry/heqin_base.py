# SPDX-License-Identifier: GPL-3.0-or-later
"""Seat the three retained rooftop rooms after heqin.apply(), in scene 01."""
import bpy
from mathutils import Vector

_ROOMS = "J1·鹤琴 · 保留机房与管线"
_DECK = "檐带与灰瓦"
_NAME = "J2·鹤琴 · 三间机房基脚"
_TAG = "hz2_joint130_heqin_base"


def _horizontal(o, materials, up):
    # Use the actual horizontal faces, independent of mesh component order.
    mx = o.matrix_world
    slots = {i for i, m in enumerate(o.data.materials) if m and m.name in materials}
    for p in o.data.polygons:
        if p.material_index not in slots or len(p.vertices)!=4:
            continue
        v = [mx @ o.data.vertices[i].co for i in p.vertices]
        if up*((v[1]-v[0]).cross(v[2]-v[0])).z<=0:
            continue
        lo = [min(a[k] for a in v) for k in range(3)]
        hi = [max(a[k] for a in v) for k in range(3)]
        if hi[2]-lo[2]>.0002:
            continue
        if any(min(abs(a[k]-lo[k]), abs(a[k]-hi[k]))>.0002 for a in v for k in (0,1)):
            continue
        yield (*lo[:2], *hi[:2], lo[2], o.data.materials[p.material_index])


def _survey(rooms, roof):
    planes = [p for p in _horizontal(roof, {"屋面防水卷材"}, 1)
              if p[2]-p[0]>50 and p[3]-p[1]>22]
    if len(planes)!=1:
        raise RuntimeError("鹤琴屋面防水层已变，需重新测高")
    x0,y0,x1,y1,z,_ = planes[0]
    feet = sorted((p for p in _horizontal(rooms, {"石灰岩·浅米", "西区·灰面砖"}, -1)
                   if p[2]-p[0]>4 and p[3]-p[1]>3 and .02<p[4]-z<.07),
                  key=lambda p:p[0])
    if len(feet)!=3 or any(not (x0<a<c<x1 and y0<b<d<y1) for a,b,c,d,_,_ in feet):
        raise RuntimeError("鹤琴机房底部已变，需重新核对三间墙脚")
    return z, feet


def apply():
    """Add one reversible mesh shared with the existing exterior collections."""
    bpy.context.view_layer.update()
    scene = bpy.context.scene
    src, deck = scene.objects[_ROOMS], scene.objects[_DECK]
    done = bpy.data.objects.get(_NAME)
    if done:
        if done.get(_TAG)!=1 or set(done.users_collection)!=set(src.users_collection):
            raise RuntimeError("鹤琴机房基脚重名或集合已变")
        return dict(already_applied=True, objects=[done.name])

    floor, feet = _survey(src, deck)
    tx = src.matrix_world.inverted()
    verts, faces, mats, index, measured = [], [], [], [], []
    # Recess the exposed band 4 mm from the existing wall plane and overlap
    # the old deck and room slightly. No coplanar exterior faces are added.
    for a,b,c,d,z,mat in feet:
        k = len(verts)
        x0,y0,x1,y1 = a+.004, b+.004, c-.004, d-.004
        for h in (floor-.010, z+.012):
            for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1)):
                verts.append(tx @ Vector((x,y,h)))
        if mat not in mats:
            mats.append(mat)
        for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
            faces.append(tuple(k+j for j in f))
            index.append(mats.index(mat))
        measured.append(dict(room_bounds=[round(u,5) for u in (a,b,c,d)],
                             gap_mm=round((z-floor)*1000,2),wall_mat=mat.name))
    me = bpy.data.meshes.new(_NAME)
    me.from_pydata(verts,[],faces)
    for mat in mats:
        me.materials.append(mat)
    me.polygons.foreach_set("material_index", index)
    me.update()
    uv = me.uv_layers.new(name="公制投影")
    for p in me.polygons:
        # All faces are orthogonal in the original rooftop coordinate frame.
        axis = max(range(3),key=lambda j:abs(p.normal[j]))
        for i in p.loop_indices:
            v = me.vertices[me.loops[i].vertex_index].co
            uv.data[i].uv = ((v.y,v.z),(v.x,v.z),(v.x,v.y))[axis]
    me.update()
    if me.validate(verbose=False):
        bpy.data.meshes.remove(me)
        raise RuntimeError("鹤琴机房基脚网格异常")
    ob = bpy.data.objects.new(_NAME, me)
    for col in src.users_collection:
        col.objects.link(ob)
    ob.parent = src.parent
    ob.matrix_parent_inverse = src.matrix_parent_inverse.copy()
    ob.matrix_basis = src.matrix_basis.copy()
    ob[_TAG] = 1
    ob["依据"] = "按三间机房既有底面和防水层测高收口，保留原机房、屋面、管线和光伏。"
    bpy.context.view_layer.update()
    return dict(objects=[ob.name], deck_z=round(floor,6), rooms=measured,
                vertices=len(verts), faces=len(faces))
