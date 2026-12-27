# SPDX-License-Identifier: GPL-3.0-or-later
"""Keep the near exterior seen from Heqin in agreement with the current campus.
This collection is separate from scenes 34 and 36. Never touch the historical pool.
"""
from kit import d, scene, bpy
import pool_grove

WINDOW='窗外 26 · 原校园近景'
BUILDINGS=('游泳馆','教师公寓')


def buildings():
    return {o for key in BUILDINGS for o in d.collections[key].all_objects if o.type=='MESH'}


def original():
    objects=d.collections[WINDOW].objects
    old=buildings()|{d.objects[k] for k in pool_grove.TREES}
    return {o.name for o in old if o.name in objects}


def relink(names,report):
    window=d.collections[WINDOW]
    current=scene('01')
    for key in ('34','36'):
        if window.name in {c.name for c in scene(key).collection.children_recursive}:
            raise ValueError('Historical collection')
    new=buildings()|{d.objects[entry['current']]for entry in report['trees']}
    new={o.name for o in new if o.name in current.objects and not o.hide_viewport}
    # An intermediate shell is only registered in the near view. Keep its
    # data in the fallback collection, not as a second active facade.
    old=names|{'J3·泳馆·外墙和东南低翼'}
    stale=sorted(k for k in old-new if k in window.objects)
    missing=sorted(k for k in new if k not in window.objects)
    for key in stale:
        ob=window.objects[key]
        if len(ob.users_collection)==1:
            holding=d.collections['J0 · 存档 | 外观校正前']
            holding.objects.link(ob)
        window.objects.unlink(ob)
    for key in missing:window.objects.link(d.objects[key])
    bpy.context.view_layer.update()
    s=scene('26')
    if any(k in s.objects for k in stale) or not all(k in s.objects for k in new):
        raise RuntimeError('Stale window view')
    s['HZ2_窗外']='引用现况的泳馆、教师公寓与邻树。泳池旧内装仍保存在历史对照中。'
    return dict(before=sorted(names),removed=stale,added=missing,current=sorted(new))
