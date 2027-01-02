"""Extract campus cameras and the details in their own coordinate frames.

Run in Blender after the campus extraction. These partial reconstructions
are not walkable regions of scene 31 and must not be joined to its grid.
"""

import base64
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from finish_rules import tagged
from geometry import area, chunks, directory, flush, normals, room_details, setup_occlusion, split, store, world
from render import CAMPUS, WORK, script
from shore import blades, components, indexed
from triangles import read_mesh

geo = script('geometry')
# Explicit list. Other scenes include competing drafts and sections of
# buildings whose interiors are not open to visitors.
studies = [
    (53, 'redgate', '第一学生公寓', '红屏玻璃门'),
    (55, 'meeting', '行政楼', '会议室与题字廊'),
    (56, 'commons', '行政楼', '共享厅与阅读角'),
    (57, 'eaststair', '教学Ⅱ', '东梯与屋面出口'),
    (58, 'northupper', '行政楼北梯', '共享厅至花园和会议室'),
    (59, 'northlower', '行政楼北梯', '门廊至共享厅'),
    (62, 'darkroom', '国际部 · 待定位', '暗厅与木门'),
    (54, 'ramp', '公寓侧门', '木门与坡道'),
    (51, 'kiosk', '生活区', '充值处与侧门'),
    (52, 'pergola', '食堂后街', '木廊与弧棚'),
    (44, 'rings', '蕙兰', '年轮与门廊'),
    (47, 'sunroom', '行政楼四层', '玻璃顶花园'),
    (49, 'whiterail', '鹤琴书院', '临窗石阶'),
    (50, 'northstair', '第二学生公寓', '北向楼梯口'),
    (41, 'observation', '教学西 103', '观察室门廊'),
    (41, 'transom', '教学Ⅱ 101', '门楣与亮窗'),
    (40, 'inscription', '校园题石', '含英咀华'),
    (40, 'display', '木屋', '学生活动展墙'),
]

# These two source scenes each put two unrelated subjects side by side
# for comparison. Keep the mesh selection and its cameras together so
# orbiting one subject never exposes the other's arbitrary local origin.
subjects = {
    'observation': ('J6·门廊·西103·', (1, 11)),
    'transom': ('J6·门廊·Ⅱ101·', (21, 31)),
    'inscription': ('J1·待定位 | 含英咀华', (1,)),
    'display': ('J1·待定位 | 木墙', (11,)),
}


def material(m):
    rgb = geo.material(m)
    name = m.name.split('·')[-1]
    if '玻' in name and name not in ('玻框', '玻条', '白玻灯'):
        rgb[3] = 11
    elif name in ('白玻灯', '屏边灯珠', '黄灯', '红灯', '感应灯'):
        rgb[3] = 12
    elif '叶' in name and '百叶' not in name:
        rgb[3] = 9
    return rgb


def camera(scene, cam):
    mat = cam.matrix_world
    position = mat.translation
    direction = mat.to_quaternion() @ Vector((0, 0, -1))
    # The orbit pivot lies on the subject of the authored view. Keep the
    # original eye position and horizontal field of view on reset.
    hit, point, *_ = scene.ray_cast(bpy.context.evaluated_depsgraph_get(), position, direction)
    distance = (point - position).length if hit else 4
    assert cam.data.type == 'PERSP'
    # The two porch studies are 4:3 and include slight camera roll. Do not
    # crop the top of the door on a wider browser canvas.
    aspect = scene.render.resolution_x / scene.render.resolution_y
    tilt = direction.to_track_quat('-Z', 'Y').inverted() @ mat.to_quaternion()
    return [
        cam.name.split('·')[-1],
        *[round(n, 4) for n in position],
        round(math.atan2(direction.x, direction.y), 5),
        round(math.asin(direction.z), 5),
        round(cam.data.angle, 5),
        round(max(0.1, distance), 4),
        round(aspect, 5),
        round(math.remainder(2 * math.atan2(tilt.z, tilt.w), 2 * math.pi), 5),
    ]


def visible(parent):
    if not parent.hide_render:
        yield from parent.objects
        for child in parent.children:
            yield from visible(child)


def garden(key, p, n, slots, palette, budget):
    # The hedge uses many small, closed eight-face leaves. Simplify
    # those individually, preserving the full silhouette of palm fronds
    # and every connected sprig that spans more than one leaf.
    points, faces = indexed(p)
    roots = components(faces, len(points))
    sizes = np.bincount(roots)[roots]
    small = (sizes == 8) | (sizes == 16)
    part = 'foliage-' + key
    if small.any():
        folded, _ = blades(p[small], slots[small], budget, 1, 151, palette)
        store(key, part, *folded)
    split(key, part, p, n, palette[slots], ~small)


def mesh(scene, key, prefix):
    blockers, fine = [], []
    large = key in ('study-northlower', 'study-northupper', 'study-sunroom', 'study-meeting')
    threshold = 0.012 if key.startswith('study-north') else 0.001
    for ob in dict.fromkeys(visible(scene.collection)):
        if ob.hide_render or ob.type != 'MESH' or not ob.name.startswith(prefix):
            continue
        p, n, slots = read_mesh(ob.data, geo.read)
        obj = dict(matrix=np.asarray(ob.matrix_world, dtype='f')[:3])
        p, n = world(p, obj), normals(n, obj)
        palette = np.array([material(m) for m in ob.data.materials], dtype='f')
        keys = [m.get('key', m.name) for m in ob.data.materials]
        colors = tagged(keys, palette)[slots]
        a = area(p)
        kind = palette[slots, 3]
        opaque = ~np.isin(kind, [9, 11, 12])
        blocks = opaque & (a > 0.002)
        if blocks.any():
            blockers.append(p[blocks])
        for value, part in [(11, 'glass'), (12, 'bulbs')]:
            split(key, part + '-' + key, p, n, colors, (kind == value) & (a > 1e-9))
        leaf = kind == 9
        if large:
            # Keep the envelope and glass in the main file. In the composite
            # stair scenes several independent rooms are dozens of metres apart.
            # Fine joinery, lettering and plants follow the active eye.
            small = (opaque | leaf) & (a < threshold) & (a > 1e-9)
            if small.any():
                fine.append((p[small], n[small], colors[small]))
                opaque &= ~small
                leaf &= ~small
        if key == 'study-kiosk' and leaf.any():
            garden(key, p[leaf], n[leaf], slots[leaf], palette, 2600)
        elif '两翼树丛' in ob.name and leaf.sum() > 24000:
            # The dark interior lobes use the same material as the
            # leaves. Keep their volume instead of folding each bush flat.
            garden(key, p[leaf], n[leaf], slots[leaf], palette, 14000)
        else:
            split(key, 'foliage-' + key, p, n, colors, leaf & (a > 1e-9))
        split(key, 'masonry-' + key, p, n, colors, opaque & (a > 1e-9))
    setup_occlusion(blockers)
    if fine:
        room_details(key, fine, limit=48000)
    flush()
    return [dict(file=part, bounds=data['bounds'], parts=data['parts'], faces=data['faces'])
            for part, data in chunks.items() if part.startswith('detail-' + key + '-')]


def walking_cameras(campus, group, frames, prefix, aspect):
    views = []
    for frame in frames:
        cam = next(m.camera for m in campus.timeline_markers if m.frame == frame)
        assert cam.name.startswith(prefix) and cam.data.sensor_fit in ('HORIZONTAL', 'AUTO'), cam.name
        m = cam.matrix_world
        tan_half = cam.data.sensor_width / (2 * cam.data.lens)
        views.append(dict(
            frame=frame, name=cam.name.split('·')[-1],
            x=round(m[0][3], 5), y=round(m[1][3], 5), eye=round(m[2][3], 5),
            yaw=round(math.degrees(math.atan2(-m[0][2], -m[1][2])), 5),
            pitch=round(math.degrees(math.asin(-m[2][2])), 5),
            roll=round(math.degrees(math.atan2(m[2][0], m[2][1])), 5),
            fov=round(math.degrees(2 * math.atan(tan_half / aspect)), 5),
            portrait=round(math.degrees(2 * math.atan(tan_half)), 5),
        ))
    if group == 'west':
        for v in views:
            if v['frame'] == 1241:
                v['name'] = '草坪口望木廊'
    if group == 'international':
        for v in views:
            frame = v['frame']
            if frame < 1800 or frame == 2041:
                continue  # B's exterior stair is on the yard grid.
            levels = ('iblibrary' if frame < 2100 else 'ibarch', 'ibhall', 'ibglass', 'ibred', 'ibroof')
            v['level'] = levels[sum(v['eye'] > z for z in (3, 7, 11, 15))]
            if frame == 2191:
                # The closest cell looks straight into the corner post.
                # Use the next gap between the net and the green column.
                v['footing'] = dict(x=-148.38, y=140.76)
    if group == 'summit':
        for v in views:
            frame = v['frame']
            if frame in (421, 431, 1301, 1381):
                v['level'] = 'lounge'
            elif frame in (441, 1311, 1391, 1401, 1411):
                v['level'] = 'stone'
            elif frame in (451, 461, 1321, 1331, 1341, 1351):
                v['level'] = 'landing'
            else:
                v['level'] = 'tower'
    (CAMPUS / 'assets' / (group + '.json')).write_text(
        json.dumps(views, ensure_ascii=False, separators=(',', ':'))
    )


def ink(campus):
    # Retain the authored atlas offsets and corner order of each quad.
    # Image rows and alpha handling follow Blender's packed sRGB files.
    tools = script('textures')
    sizes = dict(panel=1536, tile=1152, floor=960, window=1280, accent=1152, rail=1536)
    atlas = {}
    for ob in campus.objects:
        if ob.type != 'MESH' or not ob.name.startswith('J5·墨·'):
            continue
        mesh = ob.data
        image = next(n.image for n in mesh.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE')
        kind = Path(image.filepath_raw).stem.removeprefix('summit-')
        assert kind in sizes and kind not in atlas and image.packed_file
        path = WORK / ('ink-' + kind + '.png')
        path.write_bytes(image.packed_file.data)
        pixels = tools.resize(tools.read(path), sizes[kind])
        assert pixels.shape[2] == 4
        # Keep the colour associated while quantizing coverage to 16 levels.
        alpha = pixels[:, :, 3:].astype('f')
        rounded = np.rint(alpha / 17) * 17
        pixels[:, :, :3] = np.minimum(pixels[:, :, :3] * rounded / np.maximum(alpha, 1), rounded)
        pixels[:, :, 3:] = rounded
        tools.write(CAMPUS / 'assets' / ('ink-' + kind + '.webp'), pixels, 82)
        uv = mesh.uv_layers['Ink'].data
        vertices = []
        for q in mesh.polygons:
            assert len(q.vertices) == 4
            for j in q.loop_indices:
                p = ob.matrix_world @ mesh.vertices[mesh.loops[j].vertex_index].co
                vertices.extend(round(v, 6) for v in (p.x, p.z, -p.y, *uv[j].uv))
        # Bundle a tiny first mip with the UVs. It reaches the panes, rails
        # and floor together even if the large alpha images arrive slowly.
        first = WORK / ('ink-small-' + kind + '.webp')
        tools.write(first, tools.resize(pixels, 160), 74)
        atlas[kind] = dict(points=vertices, small=base64.b64encode(first.read_bytes()).decode('ascii'))
    assert set(atlas) == set(sizes)
    (CAMPUS / 'assets/ink.json').write_text(json.dumps(atlas, separators=(',', ':')))


def references():
    campus = next(s for s in bpy.data.scenes if s.name.startswith('31 '))
    bpy.context.window.scene = campus
    bpy.context.view_layer.update()
    walking_cameras(campus, 'lakeside', range(1201, 1237, 5), 'J11·湖廊·视角·', 4 / 3)
    walking_cameras(campus, 'summit', [*range(421, 492, 10), *range(1301, 1412, 10)], 'J5·塔内·视角·', 16 / 9)
    walking_cameras(campus, 'west', [*range(1151, 1197, 5), *range(1241, 1267, 5)], 'J9·湖廊·视角·', 16 / 9)
    ground = [f for f in range(1501, 1782, 10) if f not in (1671, 1681, 1731)]
    walking_cameras(campus, 'international', [*ground, *range(1801, 2362, 10)],
                    ('J13·国际部·视角·', 'J14·B·视角·', 'J14·C·视角·'), 16 / 9)
    ink(campus)


def build():
    assert bpy.app.background and bpy.data.filepath
    references()
    if '--references' in sys.argv:
        return
    result = []
    for number, name, zone, title in studies:
        scene = next(s for s in bpy.data.scenes if s.name.startswith(f'{number} '))
        bpy.context.window.scene = scene
        bpy.context.view_layer.update()
        prefix, frames = subjects.get(name, ('', ()))
        cameras = []
        for marker in sorted(scene.timeline_markers, key=lambda m: m.frame):
            if marker.camera is None or (frames and marker.frame not in frames):
                continue
            pose = camera(scene, marker.camera)
            if prefix:
                pose[0] = marker.name
            cameras.append(pose)
        assert cameras and (not frames or len(cameras) == len(frames))
        key = 'study-' + name
        details = mesh(scene, key, prefix)
        result.append(dict(id=name, zone=zone, name=title, cameras=cameras,
                           parts=chunks[key]['parts'], details=details))
    (directory / 'studies.json').write_text(json.dumps(result, ensure_ascii=False, separators=(',', ':')))


if __name__ == '__main__':
    build()
