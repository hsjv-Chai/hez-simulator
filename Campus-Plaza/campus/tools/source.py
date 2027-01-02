"""Readers shared by the navigation, lighting and web geometry pipelines."""

import json
from collections import defaultdict

import numpy as np
from render import CAMPUS, WORK

manifest = json.loads((WORK / 'scene.json').read_text())
materials = np.array(list(manifest['materials'].values()), dtype='f')
labels = np.array(list(manifest['materials']))
mesh_names = manifest['meshes']
out = CAMPUS / 'assets'
placed = defaultdict(list)
for obj in manifest['objects']:
    placed[obj['key']].append(obj)


def load(key):
    with np.load(WORK / 'source' / (str(key) + '.npz')) as mesh:
        return mesh['p'], mesh['n'], mesh['m']


def world(points, obj):
    mat = np.asarray(obj['matrix'], dtype='f')
    return (points.reshape(-1, 3) @ mat[:, :3].T + mat[:, 3]).reshape(points.shape)


def concert_garden_wall(obj):
    # Section 29/04 mixes the actual garden facade with a clock, acoustic
    # slats and skirting. Only the wall and its seven windows enclose the hall.
    return obj['house'] == 'concert' and obj['name'].startswith(
        ('29 面园后墙 ·', 'J9·湖廊·面园高窗与末跨下挂', 'J9·湖廊·园侧弧墙与七组高窗深槽'))


def is_shell(obj):
    if obj['col'] == 'J6·圆窗·西翼修订':
        return True
    name = obj['name']
    if name.startswith('J5·仲云东梯·'):
        return name.endswith(('原墙檐口', '两侧壳墙', '西端保留', '窗台和半层坪', '洞口边墙与梁',
                              '北翼原件避让', '北翼局部补齐', '廊口'))
    if name.startswith(('J6·仲云', 'J6·希文')):
        # The corridor itself is visible from outside. Load the fine
        # fittings on the classroom side with the occupied wing.
        return not name.endswith(('班牌和插页框', '灯管灯脚与托片', '管箍与小件'))
    return not obj['house'] or obj['facade'] or concert_garden_wall(obj)
