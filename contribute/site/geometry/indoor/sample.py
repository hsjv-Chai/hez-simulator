# SPDX-License-Identifier: GPL-3.0-or-later
"""Read the current joint scene only; no cameras, images, lights or animations."""
from pathlib import Path
import hashlib, json, sys
import bpy
import numpy as np

out = Path(__file__).resolve().parent
scene = next(s for s in bpy.data.scenes if s.name.startswith('31 '))
bpy.context.window.scene = scene
bpy.context.view_layer.update()
first = ('24', '26', '27', '28', '29')
scenes = {k: next(s for s in bpy.data.scenes if s.name.startswith(k+' ')) for k in first}
# The corridor scene is a second view of precisely the same components.
corridor=next(s for s in bpy.data.scenes if s.name.startswith('25 '))
def linked_meshes(s):
    return {o.name for o in s.objects if o.type=='MESH'}
assert linked_meshes(corridor)==linked_meshes(scenes['24'])
source = Path(bpy.data.filepath)
with source.open('rb') as f:
    digest = hashlib.file_digest(f,'sha256').hexdigest()
objects, meshes, mats, arrays = [], {}, [], {}
for o in sorted(scene.objects,key=lambda o:o.name):
    if o.type!='MESH' or o.hide_render or not o.parent: continue
    k = next((k for k in first if o.parent.name.startswith('原点 '+k+' ')),None)
    join28 = k=='28' and o.name=='J2·31 | 体育馆 · 东西门接地与边带'
    if k is None or (o.name not in scenes[k].objects and not join28): continue
    if k=='26' and not o.name.startswith(('26 入口','26 檐下石柱','26 南面下窗','26 进厅','26 报告厅 · 前厅与舞台','26 候场 · 通长','26 门内 ·')): continue
    if k=='29' and '演出示意' in o.name: continue
    if k=='24' and any(s in o.name for s in ('花槽草本','书、本与文具','三叶与挂筐','后区 | 三叶','吊杆','行则将至')): continue
    if k=='27' and any(s in o.name for s in ('分枝盆栽','隔板 · 红色花苞','用餐托盘','空托盘','橘盘','吊顶上方结构','照明 · 双管灯','空调 · 方形')): continue
    if k=='28' and any(s in o.name for s in ('高棚灯','钢桁架','灯带 · 吊索','浅灰屋盖')): continue
    assert all(m.type=='BEVEL' for m in o.modifiers), 'Unexpected non-bevel modifier on '+o.name
    if o.data.as_pointer() not in meshes:
        me = o.data
        seq = str(len(meshes))
        meshes[me.as_pointer()] = seq
        co = np.empty(3*len(me.vertices),dtype=np.float32)
        me.vertices.foreach_get('co',co)
        me.calc_loop_triangles()
        tri = np.empty(3*len(me.loop_triangles),dtype=np.int32)
        mat = np.empty(len(me.loop_triangles),dtype=np.int32)
        me.loop_triangles.foreach_get('vertices',tri)
        me.loop_triangles.foreach_get('material_index',mat)
        arrays['v'+seq] = co.reshape(-1,3)
        arrays['t'+seq] = tri.reshape(-1,3)
        arrays['m'+seq] = mat.astype(np.uint16)
        mats.append([m.name if m else '' for m in me.materials])
    objects.append(dict(room=k,name=o.name,mesh=meshes[o.data.as_pointer()],
                        matrix=[list(row) for row in o.matrix_world],
                        root=[list(row) for row in o.parent.matrix_world],
                        modifiers=[m.type for m in o.modifiers]))
np.savez(out/'geometry.npz', **arrays)
(out/'geometry.json').write_text(json.dumps(dict(source_sha256=digest,scene=scene.name,
    objects=objects,materials=mats),ensure_ascii=False,separators=(',',':')), encoding='utf-8')
print('scene',scene.name,'sha256',digest,'objects',len(objects),
      'meshes',len(meshes),'nonempty modifiers',sum(bool(o['modifiers']) for o in objects))
