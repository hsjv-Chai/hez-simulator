"""Snapshot shared source meshes once. Only the compiled chunks are served to visitors."""

import json
import re
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import WORK, script
from triangles import read_mesh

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
        elif key in ('J5·达夫厅·玻璃', 'J6·廊材·通透窗玻璃', 'J5·塔内·glass', 'J5·塔内·frost', 'J6·圆窗·透玻',
                     'J13·灰青窗玻璃', 'J13·明玻璃', 'J13·教学区明窗', 'J13·挑厅下层茶青玻璃',
                     'J13·薄荷绿反光玻璃', 'J13·廊桥高窗', 'J13·横纹夹胶玻璃'):
            shade[-1] = 11
        elif key in ('J6·廊材·庭树反射', 'J6·西院·玻璃', 'J6·西院·玻璃门', '羽馆 · 透光钢窗'):
            shade[-1] = 2
        elif key in ('J8·橱窗玻璃', 'J9·湖廊·玻璃微青', '展示窗 · 玻璃', 'J9·湖廊·展窗玻璃',
                     'J9·湖廊·入口净玻璃', 'J9·湖廊·门厅·应急箱茶玻璃'):
            # A transparent display case must keep the models behind it visible.
            shade[-1] = 24
        elif key in ('J11·湖廊·短草与裸土', 'J2·淳佑桥 · 草坡', 'J11·湖廊·正行亭草坡',
                     'J13·草地冬黄', 'J13·东沿干草坪', 'J13·球场橄榄绿短绒', 'J13·浅院枯草', 'J13·六角院冬草'):
            shade[-1] = 16
        elif key.startswith('J14·'):
            if '灯罩' in key:
                shade[-1] = 12
            elif any(t in key for t in ('木', '白桦', '胡桃')):
                shade[-1] = 13
            elif any(t in key for t in ('黄铜', '铝', '锻铁')):
                shade[-1] = 14
            elif any(t in key for t in ('水磨石', '砖', '釉', '踏步')):
                shade[-1] = 15
            else:
                shade[-1] = 10
        elif key.startswith('J13·') and any(t in key for t in ('院路', '场漆', '胶面', '胶粒', '院落铺地', '旧灰麻')):
            shade[-1] = 17
        elif key.startswith('J9·湖廊·') and any(t in key for t in ('窗玻璃', '薄青玻璃', '冷玻璃', '磨砂玻璃')):
            shade[-1] = 2
        elif key.startswith(('J9·湖廊·', 'J11·湖廊·', 'J2·淳佑桥 · ')):
            if any(t in key for t in ('花岗', '火烧面', '阶面', '水泥', '石坪', '卵石', '剁斧面', '磨石')):
                shade[-1] = 17
        elif key.startswith(('J5·塔内·', 'J5·四楼·')):
            surface = key.split('·')[-1]
            if surface in ('wood', 'paint', 'ridge', 'oak', 'maple', 'back', 'sable'):
                shade[-1] = 13
            elif surface in ('steel', 'iron', 'alum', 'edge', 'cap', 'rod', 'gilt', 'post', 'weld', 'brass'):
                shade[-1] = 14
            elif surface in ('granite', 'porcelain', 'step', 'tile', 'worn', 'light', 'wax', 'wax2'):
                shade[-1] = 15
            elif surface in ('lamp', 'sky'):
                shade[-1] = 12
            else:
                shade[-1] = 10
        elif key.startswith(('J6·廊材·', 'J5·达夫厅·', 'J6·圆窗·')):
            if any(t in key for t in ('木', '榉', '胡桃')):
                shade[-1] = 13
            elif any(t in key for t in ('钢', '铝', '铜')):
                shade[-1] = 14
            elif any(t in key for t in ('磨石', '瓷砖', '面砖', '压边')):
                shade[-1] = 15
            elif '灯球' in key or '灯罩' in key:
                shade[-1] = 12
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
    # The upstream arbor pass keeps the same tree origins, including
    # individually trimmed copies with new mesh names. Do not export their
    # hundreds of thousands of native leaf faces as building geometry.
    tree = mesh.startswith(('乔木', '远树', 'J3·局部收冠·', 'J3·泳馆周边·')) or mesh in (
        'J2·淳佑桥 · 通道上方柳梢', 'J5·东端·西阶·树冠让行',
    )
    if not tree and not mesh.startswith(('绿篱', '花丛')):
        return False
    mat = np.array(ob.matrix_world, dtype='f')
    corners = np.array(ob.bound_box) @ mat[:3, :3].T + mat[:3, 3]
    lo, hi = corners.min(axis=0), corners.max(axis=0)
    mid = (lo + hi) * 0.5
    if tree:
        x, y, z = mat[:3, 3]
        if ob.data.name.startswith('合 · ') or abs(x) + abs(y) < 0.2:
            x, y, z = mid[0], mid[1], lo[2]
        style = 'wide' if '南门' in ob.users_collection[0].name or '樟' in mesh else 'garden'
        if '梧' in mesh or '悬铃木' in mesh:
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
    if ob.users_collection[0].hide_render:
        return
    if '叠层底板' in name or '展示底座' in col:
        return
    # Separate UV-mapped decals have no physical thickness. They are
    # streamed with the tower and must never enter the solid walk grid.
    if name.startswith('J5·墨·'):
        return
    if plant(ob, district):
        return
    mesh = ob.data
    if col == 'J11·湖廊·可隐藏·短草':
        # The editable mesh also contains loose points for a geometry-node
        # scatter. Export the growth points, not a tuft at its template origin.
        mask = geo.read(mesh.attributes['生长点'].data, 'value', 1, '?').ravel()
        vertices = geo.read(mesh.vertices, 'co', 3)
        points = vertices[mask]
        mat = np.array(ob.matrix_world, dtype='f')
        points = points @ mat[:3, :3].T + mat[:3, 3]
        orient, scale = [geo.read(mesh.attributes[k].data, 'vector', 3)[mask]
                         for k in ('草丛方向', '草丛比例')]
        # Small clusters live along the joints. Never enlarge them to
        # the footprint of a full patch on the bank.
        blades = vertices[~mask].reshape(-1, 5, 3)
        template = len(tufts)
        tufts[str(template)] = blades
        lawn.append(np.column_stack((points, orient, scale, np.full(len(points), template, dtype='f'))))
        return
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
    # The composite wraps edited hall sections in one or more J5·31·
    # prefixes. Section 31 itself denotes a splice in the exterior.
    entry = re.match(r'^(?:J5·31·)*(\d\d) · (\d\d[A-Z]?) ', col)
    house = houses.get(entry[1]) if entry else None
    facade = house is not None and entry[2] in shell.get(entry[1], set())
    if col.startswith(('J3·31 | 羽毛球馆', 'J3·羽馆 |')):
        # The current hall has its own exterior collection. Retain only
        # that envelope, keeping the former aquatic venue closed.
        house = 'aquatic'
    elif col.startswith('J5·达夫厅·'):
        house = 'dafu'
        facade = col.endswith(('前庭', '玻璃门', '围合'))
    elif col.startswith('J5·塔内·') or name.startswith('J5·塔内·'):
        house = 'tower'
        facade = (col.startswith('J5·31·') or col.endswith(('外皮衔接', '四面玻璃', '梯厅外窗', '九格顶窗', '青玻留言面')) or
                  name.endswith(('分格与瓷沿', '胶条与窗扣', '柱头与窗间墙', '四层廊面', '白墙和梁下顶', '回形楼板')))
    elif name == 'J5·窗外·旧樟侧枝':
        # Near-window camphor spray in the authored position. Keep it in
        # the indoor chunk rather than submitting it along every yard walk.
        house = 'tower'
    elif col.startswith('J6·圆窗·'):
        house = 'admin'
        facade = col.endswith(('北窗', '围合'))
    elif col.startswith(('J6·仲云', 'J6·希文')):
        house = 'teaching' if '仲云' in col else 'xiwen'
        facade = True
    elif col.startswith(('J13·国际部·', 'J14·')):
        house = 'international'
        facade = (col.startswith(('J13·', 'J14·B·实景外壳', 'J14·C·连桥·露台')) or
                  name.endswith(('屋面沟槽与管道', '屋面风冷机组', '楼梯顶屋与矮楼收口')))
    elif col.startswith('J9·湖廊·音乐厅') or 'J5·29 |' in col:
        house = 'concert'
        facade = col.endswith('西南门')
    elif col == 'J9·湖廊·弧墙':
        house, facade = 'concert', True
    if mesh.name not in meshes:
        key = len(meshes)
        meshes[mesh.name] = key
        p, n, slots = read_mesh(mesh, geo.read)
        mat = np.array([material(m) for m in mesh.materials], dtype='u2')
        np.savez(source / (str(key) + '.npz'), p=p, n=n, m=mat[slots])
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
lawn = []
tufts = {}
for district in [False, True]:
    scene = next(s for s in bpy.data.scenes if s.name.startswith('02 ' if district else '31 '))
    bpy.context.window.scene = scene
    bpy.context.view_layer.update()
    for ob in bpy.data.collections['12 周边环境'].all_objects if district else scene.objects:
        collect(ob, district)

if lawn:
    np.save(WORK / 'lawn.npy', np.concatenate(lawn))
    np.savez(WORK / 'tufts.npz', **tufts)
manifest = {
    'version': next(s for s in bpy.data.scenes if s.name.startswith('31 ')).get('HZ2_版本'),
    'grass': sum(len(a) for a in lawn),
    'objects': objects,
    'materials': {k: v[1] for k, v in palette.items()},
    'meshes': list(meshes),
    'plants': plants,
}
(WORK / 'scene.json').write_text(json.dumps(manifest, ensure_ascii=False, separators=(',', ':')))
print('unique meshes, objects, plants, materials', len(meshes), len(objects), len(plants), len(palette))
