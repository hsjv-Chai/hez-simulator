# SPDX-License-Identifier: GPL-3.0-or-later
"""Joint exterior layer. Use the original release as the only input."""
from kit import *
import importlib

def join_pool():
    # Preserve both the historical indoor comparison and the original 34 scene.
    # The 31 layer uses the full grade slab. Historical cutouts cannot be left
    # underneath a new facade because there is no longer a pool in this variant.
    s=activate('31')
    assert not any(sc.name.startswith('36 ') for sc in d.scenes)
    roots=s.collection.children
    shell=roots['内景 31 · 室内外合模']
    rooms=roots['合模 · 六处室内']
    assert len(rooms.children)==6
    old=s.copy()
    old.name='36  合模对照 · 含历史泳池'
    old['空间']='对照用，沿用 1.2.0 的历史泳池内装'
    old['复原说明']='保留带八泳道的合模版本，运动区其余部位共用本次修改。现况外形请切换至 31。'
    for c in [rooms,shell]:assert c.name in old.collection.children
    newrooms=rooms.copy()
    newrooms.name='J0·31 | 五处室内'
    newrooms.children.unlink(newrooms.children['内景 34 · 游泳馆'])
    integrated=shell.copy()
    integrated.name='J0·31 | 现况外壳与接缝'
    drop=[x for x in integrated.children if x.name.startswith('31 · 34  ')]
    assert len(drop)==5
    for c in drop:integrated.children.unlink(c)
    for n in ('08 铺地与道路','13 展示底座','教师公寓','游泳馆'):
        integrated.children.link(d.collections[n])
    roots.link(integrated)
    roots.link(newrooms)
    roots.unlink(rooms)
    roots.unlink(shell)
    lighting=roots['照明 31 · 室内外合模']
    light5=lighting.copy()
    light5.name='J0·31 | 五处照明'
    for light in list(light5.objects):
        if light.name in d.collections['照明 34 · 游泳馆'].objects and light.name.startswith('34 '):
            light5.objects.unlink(light)
    roots.link(light5)
    roots.unlink(lighting)
    # The former indoor-only marker at 151 points into an undocumented solid.
    # Give the work copy an exterior inspection viewpoint at the same frame.
    cam=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('31 67-basin'))
    probe=cam.copy()
    probe.data=cam.data.copy()
    probe.name='J0·31 | 泳馆南窗与东侧短翼'
    probe.data.name=probe.name
    probe.parent=None
    probe.animation_data_clear()
    probe.data.animation_data_clear()
    probe.constraints.clear()
    probe.data.lens=36
    probe.data.shift_x=probe.data.shift_y=0
    probe.location=(102.6,148.5,29.1)
    probe.rotation_euler=(Vector((76.7,187.4,7.2))-probe.location).to_track_quat('-Z','Y').to_euler()
    origcam=roots['镜头 31 · 室内外合模']
    cameras=origcam.copy()
    cameras.name='J0·31 | 校核机位'
    cameras.objects.unlink(cam)
    cameras.objects.link(probe)
    roots.link(cameras)
    roots.unlink(origcam)
    markers=[]
    for m in s.timeline_markers:
        if m.camera==cam or m.frame==151:
            m.camera=probe
            m.name='151 · 现状泳馆外形'
            markers.append(m.frame)
    if s.camera==cam:s.camera=probe
    s['复原说明']='五处室内按原点衔接。泳馆仅按航拍及新近照片校正外形。已改作他用，现有功能分区及内装待核。历史池见 34、36 和 32 的历史剖面。'
    s['快捷操作']='时间轴原有机位保留。151 为泳馆南立面，161 屋顶。原 151 的历史泳池内景在 36。'
    s['HZ2_选择']='原泳馆现已改用。缺证的现况内装留空，不恢复临时棚。'
    for key in ('32','34','36'):
        scene(key)['HZ2_泳馆']='本场景保留原泳池的历史内装。现已改作他用，现况外形见 31。'
    bpy.context.view_layer.update()
    assert not any(o.name.startswith('34 ') for o in s.objects)
    assert any(o.name.startswith('34 ') for o in old.objects)
    assert '场地基底' in s.objects and '合 · 场地基底' not in s.objects
    assert '合 · 场地基底' in old.objects and '场地基底' not in old.objects
    assert all(o.name in s.objects for o in d.collections['游泳馆'].objects)
    assert all(o.name not in s.objects for o in d.collections['内景 34 · 游泳馆'].all_objects)
    return dict(current=s.name,historical=old.name,retained_rooms=[c.name for c in newrooms.children],
                new_view=probe.name,markers=markers,historical_markers=[m.frame for m in old.timeline_markers if m.camera==cam])

def apply(modules):
    output={}
    for key in modules:
        activate('01')
        print('MODULE',key,flush=True)
        output[key]=importlib.import_module(key).apply()
        bpy.context.view_layer.update()
    output['join']=join_pool()
    activate('01')
    return output
