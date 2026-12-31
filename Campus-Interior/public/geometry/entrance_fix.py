# SPDX-License-Identifier: GPL-3.0-or-later
"""Entrance clearance after entrance.apply() and dorm.apply() in scene 01.
No imports from the caller, no file writes. Original mesh and matrix are retained.
"""
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

_TAG = "hz2_joint130_dorm_clearance"
_VERSION = "clearance-1"
_TREE = "悬铃木.047"
_ROAD = "校园路 · 沥青与花岗石路缘"
_PAVE = "入口硬地与楼前小径"
_WEST = "J2·公寓西栋·石阶与坡道"
_EAST = ("J2·公寓东栋·斜篷与波边", "J2·公寓东栋·石阶与侧台")


def _bvh(ob, transform=None):
    tx = ob.matrix_world if transform is None else transform
    return BVHTree.FromPolygons([tx@v.co for v in ob.data.vertices],
                                [p.vertices[:] for p in ob.data.polygons])


def _ground(ob, x, y, material):
    loc, _, idx, _ = _bvh(ob).ray_cast((x, y, .36), (0., 0., -1.), .60)
    if loc is None or ob.material_slots[ob.data.polygons[idx].material_index].name != material:
        raise RuntimeError("门前地面已变，需重新检查 " + ob.name)
    return loc.z


def apply():
    bpy.context.view_layer.update()
    objects = bpy.context.scene.objects
    tree, ramp = objects[_TREE], objects[_WEST]
    east = [objects[n] for n in _EAST]
    if any(o.get(_TAG) for o in (tree, ramp)):
        if not all(o.get(_TAG)==_VERSION for o in (tree, ramp)):
            raise RuntimeError("门区净空校正不完整")
        return dict(already_applied=True, objects=[_TREE, _WEST])
    if any(abs(o.matrix_world.translation.x-9.82)>.002 for o in east):
        raise RuntimeError("请先执行东栋立面与入口对位")
    origin = tree.matrix_world.translation
    if ((origin-Vector((12.5911, 199.5443, -.0772))).length>.004
        or tree.parent or tree.children or tree.constraints
        or len(tree.data.vertices)!=61436):
        raise RuntimeError("东栋门前树位或附件已变")
    if ((ramp.matrix_world.translation-Vector((-34.774,200.170,0.))).length>.003
        or any(abs(ramp.matrix_world[i][j]-float(i==j))>.0001
               for i in range(3) for j in range(3))):
        raise RuntimeError("西栋坡道轴线已变")

    # The old trunk cuts through the porch. Keep its shared mesh and move this
    # instance to the crown visible right of the entrance. Only the canopy
    # extent is interpretable from the oblique images, not the exact stem.
    x, y = 15.55, 197.98
    z = _ground(objects[_PAVE], x, y, "铺装·灰石")
    tx = (Matrix.Translation((x,y,z)) @ Matrix.Scale(.57,4)
          @ Matrix.Translation((-origin.x,-origin.y,0.)) @ tree.matrix_world)
    before, after = _bvh(tree), _bvh(tree, tx)
    hits = {}
    for part in east:
        surface = _bvh(part)
        hits[part.name] = [len(before.overlap(surface)), len(after.overlap(surface))]
        if not hits[part.name][0] or hits[part.name][1]:
            raise RuntimeError("东栋净空条件已变 " + part.name)

    # The inner corner of the ramp toe used to land over a raised curb.
    # Keep the head fixed. Ease the lower end to the left over the asphalt.
    # The thin road marking reaches 7.2 mm above the asphalt at one edge.
    # Load-bearing surface, low curb and both handrails share one affine map.
    road = _ground(objects[_ROAD], -39.09, 192.513, "细沥青")
    if not (.009<road<.012 and .064<z<.069):
        raise RuntimeError("门区接地标高有变")
    y0, y1 = -7.657, -1.788
    toe = road+.008
    old = ramp.data
    ids = [v.index for v in old.vertices if v.co.x<-3.50 and v.co.y<y1-1.e-5]
    ends = [i for i in ids if abs(old.vertices[i].co.y-y0)<.0001 and
            abs(old.vertices[i].co.z-.088)<.0001]
    if len(ends)!=2 or min(old.vertices[i].co.y for i in ids)<y0-.01:
        raise RuntimeError("西栋坡脚形状已变")
    new = old.copy()
    new.name = "J2·公寓西栋·坡脚与路缘衔接"
    for i in ids:
        p = new.vertices[i].co
        t = min(1., (y1-p.y)/(y1-y0))
        p.x -= .226*t
        p.z += (toe-.088)*t
    new.update()
    if new.validate(verbose=False):
        bpy.data.meshes.remove(new)
        raise RuntimeError("西栋坡脚网格检查失败")

    old.use_fake_user = True
    ramp["J2_original_ramp_mesh"] = old.name
    ramp.data = new
    ramp["坡脚校正"] = "沿原坡道移顺栏杆和路缘，坡脚避开高路缘，与路面标线接平。"
    tree["J2_original_tree_basis"] = [v for row in tree.matrix_basis for v in row]
    tree.matrix_world = tx
    tree["树位校正"] = "避开台阶和雨篷。树冠位置与高度按航拍估计，树干落点待核。"
    for ob in (ramp, tree):
        ob[_TAG] = _VERSION
    bpy.context.view_layer.update()
    return dict(objects=[_TREE,_WEST], east_intersections=hits,
                tree_anchor=[x,y,round(z,5)], scale=.57,
                ramp_vertices=len(ids), toe_shift_x=-.226, toe_old=.088,
                toe_new=round(toe,5), road_z=round(road,5), landing=.854)
