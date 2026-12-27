"""Snapshot shared source meshes once. Only the compiled chunks are served to visitors."""

import json
import re
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import WORK, script

geo = script('geometry')
source = WORK / 'source'
source.mkdir(exist_ok=True)
meshes, palette, objects, plants = {}, {}, [], []
houses = {
    '24': 'teaching',
    '26': 'academy',
    '27': 'canteen',
    '28': 'arena',
    '29': 'concert',
    '32': 'aquatic',
    '34': 'aquatic',
}
# The cut openings in the assembled exterior use the actual interior frames
# and glass. Keep those in the outdoor mesh, never stream furniture with them.
shell = {
    '24': {'01', '02', '07', '08', '09', '10'},
    '26': {'01', '02'},
    '27': {'01', '02', '02B'},
    '28': {'04'},
    '29': {'05'},
    '34': {'05', '07'},
}


def material(m):
    if m is None:
        raise ValueError('unassigned material')
    key = m.get('key', m.name)
    if key not in palette:
        shade = geo.material(m)
        if key == 'pond':
            shade[-1] = 20
        elif key == '室内 · 池水与波纹':
            shade[-1] = 21
        elif key.startswith('室内'):
            if '玻璃' in key or '采光板' in key:
                shade[-1] = 11
            elif '灯' in key or '亮膜' in key:
                shade[-1] = 12
            elif any(t in key for t in ('木', '榉', '枫', '橡', '胡桃', '地板')):
                shade[-1] = 13
            elif any(t in key for t in ('钢', '铝', '铬', '金属', '银')):
                shade[-1] = 14
            elif any(t in key for t in ('水磨石', '大理石', '石材', '砖', '釉', '石地')):
                shade[-1] = 15
            else:
                shade[-1] = 10
        elif key in ('grass', 'roughGrass', 'pitch', 'pitchL', 'pitchWear', 'pitchDull'):
            shade[-1] = 16
        elif key in ('track', 'courtB', 'road', 'yard', 'courtG'):
            shade[-1] = 17
        elif key.startswith(('tileMain', 'tileShade', 'tileSun', 'tileBack', 'tileCut')):
            shade[-1] = 7
        palette[key] = (len(palette), shade)
    return palette[key][0]


def plant(ob, district):
    mesh = ob.data.name.removeprefix('合 · ')
    if not mesh.startswith(('乔木', '远树', '绿篱', '花丛')):
        return False
    mat = np.array(ob.matrix_world, dtype='f')
    corners = np.array(ob.bound_box) @ mat[:3, :3].T + mat[:3, 3]
    lo, hi = corners.min(axis=0), corners.max(axis=0)
    mid = (lo + hi) * 0.5
    if mesh.startswith(('乔木', '远树')):
        x, y, z = mat[:3, 3]
        if ob.data.name.startswith('合 · ') or abs(x) + abs(y) < 0.2:
            x, y, z = mid[0], mid[1], lo[2]
        style = 'wide' if '南门' in ob.users_collection[0].name or '樟' in mesh else 'garden'
        if '梧' in mesh:
            style = 'street'
        if '杉' in mesh or '柏' in mesh:
            style = 'spire'
        if '柳' in mesh:
            style = 'willow'
        if district:
            if not (-321 < x < 348 and -73 < y < 320):
                return True
            style = 'avenue'
        item = [style, x, z, -y, hi[2] - z]
    else:
        if district:
            return True
        w, d, h = hi - lo
        style = 'flower' if '花丛' in mesh else 'hedge' if '修剪' in mesh else 'bush'
        item = [style, mid[0], mid[2], -mid[1], w, h, d, int('槭' in mesh or '石楠' in mesh)]
    plants.append([item[0], *[round(float(x), 3) for x in item[1:]]])
    return True


def collect(ob, district):
    if ob.hide_render or ob.type != 'MESH':
        return
    col = ob.users_collection[0].name
    name = ob.name
    if '叠层底板' in name or '展示底座' in col:
        return
    if plant(ob, district):
        return
    mesh = ob.data
    if not mesh.materials or not mesh.polygons:
        return
    if (
        district
        and '街区' not in col
        and '远景' not in col
        and not name.startswith(
            (
                '城市基底',
                '街区硬地',
                '分隔带',
                '分道线',
                '路口',
                '东信大道',
                '人行道',
                '六和路',
                '绿化岛',
                '街角',
            )
        )
    ):
        return
    entry = re.match(r'^(\d\d) · (\d\d[A-Z]?) ', col)
    house = houses.get(entry[1]) if entry else None
    facade = house is not None and entry[2] in shell.get(entry[1], set())
    if mesh.name not in meshes:
        key = len(meshes)
        meshes[mesh.name] = key
        p = geo.read(mesh.vertices, 'co', 3)
        mesh.calc_loop_triangles()
        ids = geo.read(mesh.loop_triangles, 'vertices', 3, 'i')
        loop = geo.read(mesh.loop_triangles, 'loops', 3, 'i')
        normals = geo.read(mesh.corner_normals, 'vector', 3)[loop]
        mat = np.array([material(m) for m in mesh.materials], dtype='u2')
        m = mat[geo.read(mesh.loop_triangles, 'material_index', 1, 'i').ravel()]
        np.savez(source / (str(key) + '.npz'), p=p[ids], n=normals, m=m)
    objects.append(
        dict(
            key=meshes[mesh.name],
            name=name,
            col=col,
            house=house,
            facade=facade,
            district=district,
            matrix=np.array(ob.matrix_world, dtype='f')[:3].tolist(),
        )
    )


assert bpy.app.background and bpy.data.filepath
for district in [False, True]:
    scene = next(s for s in bpy.data.scenes if s.name.startswith('02 ' if district else '31 '))
    bpy.context.window.scene = scene
    bpy.context.view_layer.update()
    for ob in bpy.data.collections['12 周边环境'].all_objects if district else scene.objects:
        collect(ob, district)

manifest = {
    'objects': objects,
    'materials': {k: v[1] for k, v in palette.items()},
    'meshes': list(meshes),
    'plants': plants,
}
(WORK / 'scene.json').write_text(json.dumps(manifest, ensure_ascii=False, separators=(',', ':')))
print('unique meshes, objects, plants, materials', len(meshes), len(objects), len(plants), len(palette))
