# SPDX-License-Identifier: GPL-3.0-or-later
"""Joint exterior layer. Use the original release as the only input."""
from kit import *
import importlib

def join_pool():
    # Use the full grade slab. The badminton hall is the only interior here.
    s=activate('31')
    assert not any(sc.name.startswith('36 ') for sc in d.scenes)
    roots=s.collection.children
    shell=roots['内景 31 · 室内外合模']
    rooms=roots['合模 · 六处室内']
    assert len(rooms.children)==6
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
    # Keep the frame number, replacing the original indoor view.
    cam=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('31 67-basin'))
    probe=cam.copy()
    probe.data=cam.data.copy()
    probe.name='J0·31 | 泳馆南窗与东侧短翼'
    probe.data.name=probe.name
    probe.parent=None
    probe.animation_data_clear()
    probe.data.animation_data_clear()
    probe.constraints.clear()
    probe['室内镜头']='67-badminton-exterior'
    probe['取景']='羽毛球馆 · 南窗与东侧短翼'
    probe['焦距 mm']=36
    probe['注记']='151 看外墙，156 至 160 看馆内。'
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
            m.name='151 · 羽毛球馆外形'
            markers.append(m.frame)
    if s.camera==cam:s.camera=probe
    s['复原说明']='五处室内按原点衔接，羽毛球馆使用独立的可进入外壳。'
    bpy.context.view_layer.update()
    assert not any(o.name.startswith('34 ') for o in s.objects)
    assert '场地基底' in s.objects and '合 · 场地基底' not in s.objects
    assert all(o.name in s.objects for o in d.collections['游泳馆'].objects)
    assert all(o.name not in s.objects for o in d.collections['内景 34 · 游泳馆'].all_objects)
    return dict(current=s.name,retained_rooms=[c.name for c in newrooms.children],
                new_view=probe.name,markers=markers)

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
