"""Extract only plaza surfaces and the façades facing them from the composite.
Run in background Blender with --disable-autoexec. Never saves the project.
"""
from collections import defaultdict
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / '.test/plaza/export'
WORK.mkdir(parents=True, exist_ok=True)
SOLID = defaultdict(list)
PLANTS = []
SKIP_AO = {'floor', 'water', 'spray', 'horizon'}
# These are the material numbers used in surfaces.js. All texture coordinates
# for the masonry and paving are metric, derived from world position.
KINDS = {
    1: 'brick redTile rose clockBrick clockBond oldBrick sandBrick whBrick',
    2: 'glass glassG glassP glassB glassD greyGlaze wallGlass roofGlass officeGlass vestibule stairGlass liftGlass innerPane ibPane carGlass westPanel casePane balustrade',
    3: 'waterWall wetStone taiRock paleRock cornerRock poolEdge gateStone stoneRock sandstone concrete',
    4: 'mirrorRock',
    5: 'water',
    6: 'granite tilePale tileDull square path step',
    7: 'tile roof gymRoof gymRidge',
    8: 'cascade spritz drip',
    9: 'leaf shrub',
}
KIND = {key: k for k, values in KINDS.items() for key in values.split()}
# The letter contours, cast shadows and geometry are original model assets.
# Prune unreadable marks on the back of the gate, distant screens and rooftops.
IGNORE = ('展台', '叠层底板', '庭院侧斜瓦', '庭院侧 · 单坡', '楼前小径以北', '远景 · 街坊',
          '石刻 01', '屏显 14 · 值班与下方', '蕙兰之厅侧墙', '题字 15', '条形顶棚与嵌灯')
WINGS = {'方塔玻璃楼梯间', '楼梯间塔冠', '圆弧玻璃电梯间', '弧顶轿厢', '斜阶与花台', '窗外 24 · 原校园近景'}
LAND = {'围栏与出入口', '教学庭院 · 林荫道', '南门 · 树池与花篱', '南侧林带 · 东信大道沿线'}
DISTRICT = {'东信大道', '南侧街区 · 东信大道沿街', '街树与道路绿带', '六和路与支路'}


def read(collection, key, width, dtype='f'):
    a = np.empty((len(collection), width), dtype)
    collection.foreach_get(key, a.ravel())
    return a


def to_web(a):
    return np.stack([a[:, 0], a[:, 2], -a[:, 1]], axis=1)


def material(m):
    name = m.get('key', m.name)
    k = KIND.get(name, 9 if name.startswith(('leaf', 'shrub')) else 0)
    rgb = list(m.diffuse_color[:3])
    if name == 'tileDull':
        rgb = [.275, .204, .145]
    if name == 'water':
        rgb = [.075, .17, .172]
    if k == 2 and name in ('stairGlass', 'liftGlass', 'innerPane'):
        rgb = [.105, .182, .21]
    return [*rgb, k]


def sector(ob, district):
    col = ob.users_collection[0].name
    name = ob.name
    if any(word in name for word in IGNORE):
        return
    if district:
        if col in DISTRICT and ('街树' in col or '沿街' in col or
                                name.startswith(('城市基底', '街区硬地', '分隔带', '分道线'))):
            return 'horizon'
        return
    if col == '广场铺装' or '铺地与道路' in col or '校园环路' in col:
        if '消防' not in name:
            return 'floor'
    if col in ('涌泉池', '涌泉池 · 湿石与水帘', '滴水壁'):
        if name.startswith(('落水弧', '石下薄水帘', '水下喷头')):
            return 'spray'
        return 'pool'
    if col == '校门':
        if name.startswith(('标识', '题字 14', '屏显')):
            return 'gate-detail'
        return 'gate'
    if '君复体育馆' in col or col.startswith(('31 · 28 ', '31 · 28B')) or name.startswith('28 西端 · 内门与走道'):
        return 'east'
    if col in LAND:
        return 'border'
    if col in WINGS or col.startswith('31 · 24 '):
        if name.startswith(('题字 16', '标识 16', '观光轿厢', '幕墙 · 赭棕')):
            return 'west-detail'
        return 'facade'


def plant(ob, lo, hi, trees):
    name = ob.data.name
    if name.startswith(('乔木', '远树')):
        x, y, z = ob.matrix_world.translation
        h = hi[2] - z
        if not (-90 < x < 84 and -51 < y < 110 and h > 1):
            return
        if y < 10 and abs(x) > 66:
            return
        style = 'wide' if '南门' in ob.users_collection[0].name else 'garden'
        if y < 10 or '梧' in name:
            style = 'street'
        if '杉' in name or '柏' in name:
            style = 'spire'
        trees.append([style, x, z, -y, h])
    elif name.startswith(('绿篱', '花丛')):
        delta = hi - lo
        mid = (lo + hi) / 2
        if not (-72 < mid[0] < 60 and -16 < mid[1] < 85):
            return
        category = 'flower' if '花丛' in name else 'hedge' if '修剪' in name else 'bush'
        trees.append([category, mid[0], mid[2], -mid[1], delta[0], delta[2], delta[1],
                      int('槭' in name or '石楠' in name)])
    else:
        return False
    return True


def crop(points, normals, colors, bounds):
    # The original ground and road objects span the whole campus. Clip the
    # crossing triangles rather than transmitting a whole-school base mesh.
    for axis, side, margin in bounds:
        valid = (points[:, :, axis] - margin) * side >= 0
        full = valid.all(axis=1)
        partial = np.flatnonzero(valid.any(axis=1) & ~full)
        out = []
        tags = []
        for i in partial:
            poly = np.column_stack((points[i], normals[i]))
            clipped = []
            for j in range(3):
                p, q = poly[j-1], poly[j]
                if valid[i, j-1] != valid[i, j]:
                    clipped.append(p + (q-p)*((margin-p[axis])/(q[axis]-p[axis])))
                if valid[i, j]:
                    clipped.append(q)
            for j in range(2, len(clipped)):
                out.append([clipped[0], clipped[j-1], clipped[j]])
                tags.append(colors[i])
        points, normals, colors = points[full], normals[full], colors[full]
        if out:
            out = np.asarray(out, dtype='f')
            points = np.concatenate((points, out[:, :, :3]))
            normals = np.concatenate((normals, out[:, :, 3:]))
            colors = np.concatenate((colors, tags))
    return points, normals, colors


def collect(ob, group):
    mesh = ob.data
    mat = np.array(ob.matrix_world, dtype='f')
    corners = np.array(ob.bound_box) @ mat[:3, :3].T + mat[:3, 3]
    lo, hi = corners.min(axis=0), corners.max(axis=0)
    if plant(ob, lo, hi, PLANTS):
        return
    if group != 'horizon' and (lo[0] > 72 or hi[0] < -77 or lo[1] > 92 or hi[1] < 9):
        return
    if not mesh.materials or not mesh.polygons:
        return
    # Cull whole panels, never cut a triangle along an arbitrary distance plane.
    xyz = read(mesh.vertices, 'co', 3) @ mat[:3, :3].T + mat[:3, 3]
    mesh.calc_loop_triangles()
    ids = read(mesh.loop_triangles, 'vertices', 3, 'i')
    points = xyz[ids]
    a, b, c = points.transpose(1, 0, 2)
    area = np.linalg.norm(np.cross(b-a, c-a), axis=1)
    mn, mx = points.min(axis=1), points.max(axis=1)
    keep = (area > 1e-8) & (mx[:, 2] > -.35)
    if group == 'horizon':
        keep &= (mn[:, 1] < 15) & (mx[:, 1] > -155) & (mn[:, 0] < 154) & (mx[:, 0] > -154)
        keep &= (area > .7)
        if '沿街' in ob.users_collection[0].name:
            keep &= mx[:, 2] > 2
    elif group in ('floor', 'border'):
        keep &= (mx[:, 0] > -77) & (mn[:, 0] < 67) & (mn[:, 1] < 90) & (mx[:, 1] > 11)
    elif group in ('facade', 'east'):
        keep &= (mn[:, 1] < 91) & (mx[:, 0] > -75) & (mn[:, 0] < 61)
        # Most rounded roof tiles are sub-pixel from the plaza. Their
        # underlying pitches, projecting eaves and ridge caps remain in 3D.
        if '筒瓦' in ob.name or '屋脊' in ob.name:
            keep &= area > .036
        if len(ids) > 12000:
            keep &= area > .002
    if not keep.any():
        return
    loops = read(mesh.loop_triangles, 'loops', 3, 'i')[keep]
    normal_matrix = np.linalg.inv(mat[:3, :3])
    normals = read(mesh.corner_normals, 'vector', 3)[loops] @ normal_matrix
    points = points[keep]
    if mesh.name.startswith('字形'):
        # The editable stone uses bevel + weighted normals modifiers. Imported
        # corner normals without these modifiers otherwise pull the flat stone
        # into alternating light and dark triangles around each recessed stroke.
        a, b, c = points.transpose(1, 0, 2)
        normals = np.repeat(np.cross(b-a, c-a)[:, None, :], 3, axis=1)
    materials = np.asarray([material(m) for m in mesh.materials], dtype='f')
    colors = materials[read(mesh.loop_triangles, 'material_index', 1, 'i').ravel()[keep]]
    if group == 'horizon':
        points, normals, colors = crop(points, normals, colors,
            [(0, 1, -152), (0, -1, 152), (1, 1, -153), (1, -1, 14)])
    elif group in ('floor', 'border', 'facade', 'east'):
        points, normals, colors = crop(points, normals, colors,
            [(0, 1, -77), (0, -1, 72), (1, 1, 10), (1, -1, 92)])
    liquid = colors[:, 3] == 5
    for key, selection in [(group, ~liquid), ('water', liquid)]:
        if np.any(selection):
            SOLID[key].append((points[selection], normals[selection], colors[selection]))


def occluders():
    pieces = []
    for name, items in SOLID.items():
        if name in {'water', 'horizon', 'spray'}:
            continue
        for pos, _, _ in items:
            a, b, c = pos.transpose(1, 0, 2)
            pieces.append(pos[np.linalg.norm(np.cross(b-a, c-a), axis=1) > .004])
    raw = np.concatenate(pieces).reshape(-1, 3)
    unique, inv = np.unique(np.ascontiguousarray(raw).view('V12'), return_inverse=True)
    return BVHTree.FromPolygons(unique.view('f').reshape(-1, 3).tolist(),
                                inv.reshape(-1, 3).tolist(), all_triangles=True)


def shade(bvh, p, n):
    # Short-range, cosine-weighted visibility at shared corners. Keep the
    # actual directional sun separate so all surfaces can use the same light.
    a = Vector((0, 0, 1))
    b = Vector((1, 0, 0))
    samples = 12
    u = (np.arange(samples)+.5)/samples
    theta = np.arange(samples)*2.39996323
    disk = np.stack([np.sqrt(u)*np.cos(theta), np.sqrt(u)*np.sin(theta),
                     np.sqrt(1-u)], axis=1).tolist()
    occ = np.ones(len(p), 'f')
    ray = bvh.ray_cast
    for k, (point, normal) in enumerate(zip(p.tolist(), n.tolist())):
        normal = Vector(normal)
        start = Vector(point) + normal * .023
        x = normal.cross(a if abs(normal.z) < .92 else b).normalized()
        y = normal.cross(x)
        closed = 0
        for r, s, h in disk:
            dist = ray(start, x*r + y*s + normal*h, 1.9)[3]
            if dist is not None:
                closed += 1 - dist/1.9
        occ[k] = max(.38, 1 - .81*closed/samples)
    return occ


def emit(name, parts, bvh):
    pos, normal, color = [np.concatenate(x) for x in zip(*parts)]
    pos = pos.reshape(-1, 3)
    normal = normal.reshape(-1, 3)
    normal /= np.maximum(1e-8, np.linalg.norm(normal, axis=1)[:, None])
    data = np.concatenate([np.rint(pos*2000), np.rint(normal*127),
                           np.repeat(np.rint(color * [255, 255, 255, 1]), 3, axis=0)], axis=1).astype('i')
    _, take, ids = np.unique(data.view('V40').ravel(), return_index=True, return_inverse=True)
    p, n = pos[take], normal[take]
    rgba = color[take//3].copy()
    if bvh and name not in SKIP_AO:
        occlusion = shade(bvh, p, n)
        if name == 'gate':
            occlusion[(rgba[:, 3] == 3) & (np.abs(n[:, 1]) > .99)] = 1.
        rgba[:, :3] *= occlusion[:, None]
    packed = np.column_stack([to_web(p), to_web(n), rgba]).astype('<f4')
    packed.tofile(WORK / (name + '.vertices'))
    ids.astype('<u4').tofile(WORK / (name + '.indices'))
    print(name, len(p), len(ids.ravel())//3, flush=True)


def main():
    assert bpy.app.background and bpy.data.filepath
    scene = next(s for s in bpy.data.scenes if s.name.startswith('31 '))
    bpy.context.window.scene = scene
    bpy.context.view_layer.update()
    for district, objects in [(False, scene.objects), (True, bpy.data.collections['12 周边环境'].all_objects)]:
        if district:
            # Street instances in inactive scenes otherwise have identity transforms.
            bpy.context.window.scene = next(s for s in bpy.data.scenes if s.name.startswith('02 '))
            bpy.context.view_layer.update()
        for ob in objects:
            if ob.type != 'MESH' or ob.hide_render:
                continue
            key = sector(ob, district)
            if key:
                collect(ob, key)
    print('Groups', {k: sum(len(p[0]) for p in v) for k, v in SOLID.items()}, flush=True)
    print('Plants', len(PLANTS), flush=True)
    bvh = None if '--preview' in sys.argv else occluders()
    for name, parts in SOLID.items():
        emit(name, parts, bvh)
    records = [[kind, *[round(float(v), 3) for v in args]] for kind, *args in PLANTS]
    (WORK / 'plants.json').write_text(json.dumps(records, separators=(',', ':')))
    (WORK / 'groups.json').write_text(json.dumps(sorted(SOLID)))


if __name__ == '__main__':
    main()
