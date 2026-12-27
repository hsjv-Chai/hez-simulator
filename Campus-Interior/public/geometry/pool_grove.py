# SPDX-License-Identifier: GPL-3.0-or-later
"""现况泳馆短翼、门槛及两幢楼之间的树冠。场景 31 换好外壳后执行一次。"""
from math import sin, cos, sqrt

import bpy
from mathutils import Vector

TREES = ('常绿阔叶.047','常绿阔叶.048','悬铃木.052','悬铃木.054',
         '悬铃木.053','香樟.102','槭树.015')
PREFIX = 'J3·泳馆周边·'
BRANCH = '31 · 27  旧景接缝 · 实验楼与生活区'
CURRENT = 'J0·31 | 现况外壳与接缝'
ACTIVE_TREES = '实验楼与生活区'
POOL = 'J3·泳馆接缝·外墙和东南低翼'
DOOR = 'J3·泳馆·西侧玻璃入口'
PAD = 'J3·泳馆接缝·门槛找平层'


def _scene(key):
    return next(s for s in bpy.data.scenes if s.name.startswith(key+' '))


def _minimum(x, limit, span):
    """Smooth one-sided compression. The opposite half stays in place."""
    d = limit + span - x
    if d <= 0:
        return x
    return limit + span - d / sqrt(1. + (d / span) ** 2)


def _trim(point, name):
    # Retain the foot, painted trunk and root position. Gradually lean the
    # upper trunk outwards at the transition to the first major branches.
    if point.z <= 1.55:
        return
    x,y,z = point
    w = min(1., (z - 1.55) / 2.37)
    w = w*w*(3. - 2.*w)
    if name in TREES[:4]:
        # Eastern facade of the teachers' residence. The projecting A/C
        # brackets end at X104.133. Leave a gently varying crown edge.
        dist = abs((y - 210.932 + 3.8305) % 7.661 - 3.8305)
        u = min(1., max(0., (2.38-dist)/1.50))
        edge = 103.71 + .53*u*u*(3.-2.*u) + .054*sin(.859*y+.27*z)
        X = _minimum(x, edge, 2.73)
        Y = y
    elif name == '悬铃木.053':
        # Let the crown flare where it rounds the front corner of the wing.
        edge = 94.27 - 1.12 * max(0., 179.62-y)
        X,Y = _minimum(x, edge + .055*sin(.91*y), 2.16), y
    elif name == '香樟.102':
        X = _minimum(x, 94.26 + .046*cos(1.91*y), 1.62)
        Y = -_minimum(-y, -188.53 + .047*cos(1.13*x), 1.53)
    elif name == '槭树.015':
        # Use the full outdoor tree for both current views. Historical room
        # scenes retain the old cutaway variant at exactly the same root.
        X = _minimum(x, 90.32 + .045*cos(.94*y) - .86*max(0.,y-240.62), 2.26)
        Y = _minimum(y, 235.87 + .061*sin(1.16*x), 2.14)
    else:
        raise ValueError(name)
    point.x += w * (X-x)
    point.y += w * (Y-y)


def _tree(old):
    if old.parent or old.children or old.modifiers or old.data.shape_keys:
        raise RuntimeError('树木实例不符 '+old.name)
    target = old.copy()
    target.data = old.data.copy()
    target.name = PREFIX + old.name
    target.data.name = target.name
    M = old.matrix_world.copy()
    inv = M.inverted()
    changed,maximum = 0,0.
    for v in target.data.vertices:
        p = M @ v.co
        q = p.copy()
        _trim(q,old.name)
        shift = (q-p).length
        if shift > .00002:
            v.co = inv @ q
            maximum = max(maximum, shift)
            changed += 1
    if not changed or changed == len(target.data.vertices):
        raise RuntimeError('收冠数量异常 '+old.name)
    target.data.update()
    target['HZ2_基准'] = old.name
    target['HZ2_局部收冠'] = '按现况外墙、窗框和机座修正近墙枝叶。树种沿用旧版，树高和根部坐标保持。'
    return target, dict(old=old.name, current=target.name, changed=changed,
                        max_m=round(maximum,5), vertices=len(target.data.vertices))


def _foundation(wall,door,group):
    # Only the eastern part of the dark plinth crosses the paving edge.
    # Extend its lower face into the original ground, leaving the upper
    # visible silhouette and all window, trim and roof positions intact.
    if wall.data.users != 1:
        raise RuntimeError('短翼基础不能与旧场景共用网格')
    mesh = wall.data
    ids = {i for p in mesh.polygons if mesh.materials[p.material_index].name=='深色烤漆'
           for i in p.vertices}
    M = wall.matrix_world.copy()
    inv = M.inverted()
    selected = []
    for i in ids:
        v = M @ mesh.vertices[i].co
        if v.x > 89.90 and v.y < 189. and .058 < v.z < .065:
            v.z = -.10
            selected.append((i, inv @ v))
    if len(selected) != 14:
        raise RuntimeError('短翼基础断面不符 '+str(len(selected)))
    for i,co in selected:
        mesh.vertices[i].co = co
    mesh.update()
    wall['HZ2_短翼基层'] = '东南墙脚越过旧铺装边界，基层下缘延伸至原地面以下。'
    # Keep the existing granite threshold and its original references.
    # Fit a slightly recessed levelling pad down to the finished pavement.
    name = '踏步·花岗岩'
    material = door.data.materials[name]
    bottom = [door.matrix_world @ door.data.vertices[i].co
              for p in door.data.polygons if door.data.materials[p.material_index]==material
              for i in p.vertices]
    x,y,z = (min(p[i] for p in bottom) for i in range(3))
    X,Y = (max(p[i] for p in bottom) for i in range(2))
    if abs(z-.078) > .0001 or abs(Y-y-4.354) > .0001:
        raise RuntimeError('门槛标高或采样长度异常')
    inv = door.matrix_world.inverted()
    ring = ((x+.004,y+.004),(X-.004,y+.004),(X-.004,Y-.004),(x+.004,Y-.004))
    pts = [inv @ Vector((u,v,h)) for h in (.060,z) for u,v in ring]
    fs = [(0,3,2,1),(4,5,6,7)] + [(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)]
    slab = bpy.data.meshes.new(PAD)
    slab.from_pydata(pts,[],fs)
    slab.materials.append(material)
    slab.update()
    pad = bpy.data.objects.new(PAD,slab)
    pad.parent = door.parent
    pad.matrix_parent_inverse = door.matrix_parent_inverse.copy()
    pad.matrix_basis = door.matrix_basis.copy()
    group.objects.link(pad)
    pad['HZ2_基准'] = door.name
    pad['HZ2_处理'] = '按原门槛与路面高差补找平层，保留门槛顶和门框。'
    return dict(plinth_vertices=len(selected), base_m=-.1,
                threshold_pad=pad.name, pad_m=[.06,round(z,6)])


def apply():
    """Call from compose after outdoor.apply(), before west.activate()."""
    b = bpy.data
    one,joined = _scene('01'),_scene('31')
    if bpy.context.scene != one or PAD in b.objects:
        raise RuntimeError('请在合好 31 之后、激活 01 时执行一次')
    bpy.context.view_layer.update()
    shared = b.collections[ACTIVE_TREES]
    parent = joined.collection.children[CURRENT]
    prior = parent.children[BRANCH]
    pool = b.collections['游泳馆']
    old31 = tuple('合 · '+k if k=='槭树.015' else k for k in TREES)
    history = [_scene(n) for n in ('26','34','36')]
    before = {s:{o.as_pointer() for o in s.objects} for s in history}
    if any(POOL in s.objects for s in history) or POOL not in joined.objects:
        raise RuntimeError('泳馆现况与历史引用不符')
    if any(n not in shared.objects for n in TREES) or any(n not in prior.objects for n in old31):
        raise RuntimeError('树木集合与源版本不符')
    # The original 31 branch is also in the historical pool comparison.
    # A shallow collection copy keeps its 93 unrelated objects shared.
    current = prior.copy()
    current.name = 'J3·31 | 实验楼与生活区植被'
    items = []
    for name,alias in zip(TREES,old31):
        original = shared.objects[name]
        if (original.matrix_basis.translation-prior.objects[alias].matrix_basis.translation).length > .0001:
            raise RuntimeError('合模树根位置不同 '+name)
        obj,info = _tree(original)
        current.objects.unlink(current.objects[alias])
        current.objects.link(obj)
        shared.objects.unlink(original)
        shared.objects.link(obj)
        items.append(info)
    parent.children.link(current)
    parent.children.unlink(prior)
    ground = _foundation(pool.objects[POOL],pool.objects[DOOR],pool)
    bpy.context.view_layer.update()
    if any({o.as_pointer() for o in s.objects} != before[s] for s in history):
        raise RuntimeError('历史集合不应被修改')
    for s in (one,joined):
        if (any(k in s.objects for k in set(TREES+old31)) or
            any(PREFIX+k not in s.objects for k in TREES) or PAD not in s.objects):
            raise RuntimeError('现况集合内存在重复或缺失 '+s.name)
    return dict(trees=items, ground=ground, branch=current.name,
                shared=[one.name,joined.name], retained=[s.name for s in history])
