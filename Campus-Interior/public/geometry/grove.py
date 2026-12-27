# SPDX-License-Identifier: GPL-3.0-or-later
"""Ease branch tips at the west eave and north cheek wall. Seat six floating goals.

Run once in exterior scene 01, after stadium, canopy, timing and gym_skin.
All coordinates are world metres in the partner campus model.
"""
from math import cos, sin, sqrt

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


WEST = ('香樟.022', '香樟.023') + tuple('悬铃木.%03d' % k for k in range(6, 13))
BED = 'J0·看台 | 树池小乔木 0'
SHEET = 'J0·风雨球场 | 十二跨张拉膜 · 双侧弧口'
WALL = 'J0·看台 | 北端斜压墙及石材分格'


def _soft_stop(value, limit, width):
    """Monotone transition, continuous slope at the start, no cut faces."""
    start = limit - width
    if value <= start:
        return value
    dist = value - start
    return start + dist / sqrt(1. + (dist / width) ** 2)


def _tip(point, bed):
    if bed:
        if point.z < 1.28 or point.y >= 166.32:
            return
        point.y = -_soft_stop(-point.y, -166.015, .30)
        return
    if point.z < 4.25 or point.x < 60.58:
        return
    # Keep the crown above the curved roof. The eave is lower at the west
    # edge, the anchor blocks start at X62.688 and the lights at X62.719.
    dz = max(0., point.z - 8.48)
    limit = (62.52 + .71 * dz * dz / (dz + .24)
             + .066 * cos(1.32 * point.y) + .042 * sin(1.53 * point.z))
    point.x = _soft_stop(point.x, limit, 1.82)


def _independent_crown(obj, bed=False):
    old = obj.data
    if old.users < 2 or old.shape_keys or obj.modifiers or 'HZ2_局部收冠' in obj:
        raise RuntimeError('Unexpected tree instance: ' + obj.name)
    world = obj.matrix_world.copy()
    inv = world.inverted()
    mesh = old.copy()
    mesh.name = 'J3·局部收冠·' + obj.name
    count, maximum = 0, 0.
    for v in mesh.vertices:
        q = world @ v.co
        ref = q.copy()
        _tip(q, bed)
        dist = (q - ref).length
        if dist > .00002:
            v.co = inv @ q
            count += 1
            maximum = max(maximum, dist)
    if not 0 < count < .45 * len(mesh.vertices):
        raise RuntimeError('Unexpected trim extent: ' + obj.name)
    mesh.update()
    obj.data = mesh
    obj['HZ2_局部收冠'] = ('北端树池南侧枝梢退让看台石墙。' if bed else
                         '仅将东侧近檐枝梢收向树冠，避开球场膜面、钢架和灯具。')
    obj['HZ2_原树网格'] = old.name
    return dict(object=obj.name, source_mesh=old.name, mesh=mesh.name,
                vertices=len(mesh.vertices), adjusted=count, max_m=round(maximum, 5))


def _supports(scene):
    """Use the playing surface, ignoring raised paint strips on top."""
    pairs = (
        ('红跑道 · 8 道', '塑胶·绛红', (6, 7, 8, 9)),
        ('西北小球场', '天然草场', (15, 16)),
    )
    goals = []
    for ground_name, material, numbers in pairs:
        ground = scene.objects[ground_name]
        world = ground.matrix_world.copy()
        mesh = ground.data
        surface = BVHTree.FromPolygons(
            [world @ v.co for v in mesh.vertices],
            [tuple(p.vertices) for p in mesh.polygons
             if mesh.materials[p.material_index].name == material])
        for k in numbers:
            o = scene.objects['训练球门.%03d' % k]
            if not o.parent or o.constraints or o.children or 'HZ2_落地' in o:
                raise RuntimeError('Unexpected goal instance: ' + o.name)
            transform = o.matrix_world.copy()
            pts = [transform @ v.co for v in o.data.vertices]
            z = min(p.z for p in pts)
            feet = [p for p in pts if p.z < z + .004]
            levels = [surface.ray_cast(p, Vector((0, 0, -1)), .22)[0] for p in feet]
            if len(feet) != 20 or any(v is None for v in levels):
                raise RuntimeError('Missing goal support: ' + o.name)
            base = min(v.z for v in levels)
            if max(v.z for v in levels) - base > .001 or not .11 < z - base < .14:
                raise RuntimeError('Unexpected playing surface: ' + o.name)
            # The two front posts and two rear braces differ by 1.9–2.4 mm.
            # Let even the higher pair extend 0.45 mm into the substrate.
            # Use the parent basis to retain the original orientation and scale.
            high = max(p.z for p in feet)
            movement = high - base + .00045
            parent = (o.parent.matrix_world @ o.matrix_parent_inverse).to_3x3()
            o.location += parent.inverted() @ Vector((0., 0., -movement))
            o['HZ2_落地'] = '沿原柱脚下移，贴合' + material + '。不改变朝向、尺度及平面位置。'
            goals.append(dict(object=o.name, surface=ground_name, z_before=round(z, 6),
                              level=round(base, 6), down_m=round(movement, 6),
                              foot_vertices=len(feet), high_before=round(high, 6)))
    bpy.context.view_layer.update()
    for report in goals:
        o = scene.objects[report['object']]
        mat = o.matrix_world.copy()
        z = min((mat @ v.co).z for v in o.data.vertices)
        report['z_after'] = round(z, 6)
        top = report['high_before'] - report['down_m']
        if abs(top - report['level'] + .00045) > .00001 or abs(
                z + report['down_m'] - report['z_before']) > .00001:
            raise RuntimeError('Goal did not settle: ' + o.name)
    return goals


def apply():
    scene = bpy.context.scene
    if not scene.name.startswith('01 ') or not all(k in scene.objects for k in (SHEET, WALL)):
        raise RuntimeError('Run grove in scene 01 after stadium and canopy')
    bpy.context.view_layer.update()
    trees = [_independent_crown(scene.objects[k]) for k in WEST]
    trees.append(_independent_crown(scene.objects[BED], True))
    bpy.context.view_layer.update()
    return dict(trees=trees, changed=sum(r['adjusted'] for r in trees), goals=_supports(scene))
