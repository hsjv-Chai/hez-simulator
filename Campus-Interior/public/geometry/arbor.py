# SPDX-License-Identifier: GPL-3.0-or-later
"""Upgrade the shared campus trees after all site-specific pruning is done."""
import hashlib
import json

import bpy
import numpy as np
from arbor_blade import outline
from arbor_mesh import BARK, EXTRAS, LEAF, Native, selected
from arbor_materials import BLEND, Palette, UV, collar_weights
from kit import activate

REVISION = 'BJ-TREES-1'
HOST = '乔木 · 樟0'


def array(items, prop, n=1, dtype='i'):
    data = np.empty(n*len(items),dtype=dtype)
    items.foreach_get(prop,data)
    return data.reshape((-1,n)) if n>1 else data


def arrays(m):
    return dict(v=array(m.vertices,'co',3,'f'),
                l=array(m.loops,'vertex_index'),
                f=array(m.polygons,'loop_start'),
                mat=array(m.polygons,'material_index'),
                sm=array(m.polygons,'use_smooth',1,'?'),
                uv=array(m.uv_layers.active.data,'uv',2,'f') if m.uv_layers else None)


def digest(v,l,f,mat,sm,uv):
    h = hashlib.sha256()
    for a in (v,l,f,mat,sm,uv):
        h.update(np.ascontiguousarray(a))
    return h.hexdigest()


def trees(scene):
    return [o for o in scene.objects if o.type=='MESH' and selected(o.data.name)]


def placements():
    """Include scene membership, hidden copies, parenting and local transforms."""
    rows = []
    counts = {}
    for scene in bpy.data.scenes:
        group = trees(scene)
        if not group:
            continue
        row = sorted(o.name for o in group)
        rows.append((scene.name,row))
        counts[scene.name[:2]] = len([o for o in group if o.data.name not in EXTRAS])
    for o in bpy.data.objects:
        if o.type=='MESH' and selected(o.data.name):
            rows.append((o.name,o.data.name,o.parent.name if o.parent else '',
                         [round(x,5) for v in o.matrix_basis for x in v],
                         sorted(c.name for c in o.users_collection),o.hide_render,o.hide_viewport))
    payload = json.dumps(sorted(rows),ensure_ascii=False).encode()
    return dict(scene_counts=counts,instance_sha256=hashlib.sha256(payload).hexdigest())


def write(mesh, data):
    v,l,sizes = data['v'],data['l'],data['sizes']
    mat,uv,sm = data['mat'],data['uv'],data['sm']
    f = np.cumsum(sizes,dtype='i')-sizes
    if len(l)!=len(uv) or len(l)!=sizes.sum() or mat.max()>=len(mesh.materials):
        raise ValueError('Tree arrays out of range: '+mesh.name)
    mesh.clear_geometry()
    mesh.vertices.add(len(v))
    mesh.vertices.foreach_set('co',v.ravel())
    mesh.loops.add(len(l))
    mesh.loops.foreach_set('vertex_index',l)
    mesh.polygons.add(len(f))
    mesh.polygons.foreach_set('loop_start',f)
    mesh.polygons.foreach_set('material_index',mat)
    mesh.polygons.foreach_set('use_smooth',sm)
    mesh.update(calc_edges=True)
    layer = mesh.uv_layers.active or mesh.uv_layers.new(name=UV,do_init=False)
    layer.name = UV
    layer.active_render = True
    layer.data.foreach_set('uv',uv.ravel())
    if data['meta'].get('outlets'):
        weight = mesh.attributes.new(BLEND,'FLOAT','POINT')
        weight.data.foreach_set('value',collar_weights(v,data['meta']))
    mesh.update()
    if mesh.validate(verbose=True,clean_customdata=False):
        raise ValueError('Unexpected Blender mesh repair: '+mesh.name)
    info = data['meta']
    info.update(vertices=len(v),faces=len(mat),sha256=digest(v,l,f,mat,sm,uv),
                slots=[m.name for m in mesh.materials])
    if digest(**arrays(mesh))!=info['sha256']:
        raise ValueError('Tree data changed on write: '+mesh.name)
    mesh['HZ2_树形'] = REVISION
    mesh['HZ2_保留叶片'] = info['leaf_count']
    if info.get('fork_z'):
        mesh['HZ2_主枝高度_局部米'] = info['fork_z']
    return info


def upgrade(m, palette, supports):
    names = [t.name for t in m.materials]
    a = Native(m.name,names,**arrays(m))
    if a.style=='overhang':
        # Evaluate the parented foreground canopy in its own shot.
        ob = bpy.data.objects[m.name]
        host = bpy.data.objects['香樟.002' if m.name==EXTRAS[0] else '香樟']
        if host.data.name!=HOST or ob.data!=m:
            raise ValueError('Canopy host changed')
        transform = np.asarray(ob.matrix_world.inverted() @ host.matrix_world,dtype=float)
        a.overhang(supports,transform)
        a.wood.meta['host'] = host.name
    elif a.style=='distant':
        a.distant()
    else:
        a.tree()
        if m.name==HOST:
            supports.extend(a.wood.paths[:4])
            supports.append(a.wood.paths[12])
    for i,name in enumerate(names):
        m.materials[i] = palette[name]
    if BARK not in names:
        m.materials.append(palette[BARK])
    data = a.finish()
    outline(data,[i for i,k in enumerate(names) if k.startswith(LEAF)])
    return write(m,data)


def apply():
    data = bpy.data
    before = placements()
    targets = sorted((m for m in data.meshes if selected(m.name)),
                     key=lambda m:(m.name in EXTRAS,m.name))
    if len(targets)!=55 or any('HZ2_树形' in m for m in targets):
        raise ValueError('Expected the original 55 native tree meshes')
    palette = Palette()
    supports, specs = [], {}
    previous = bpy.context.window.scene
    try:
        activate('11')
        for mesh in targets:
            print('TREE',mesh.name,flush=True)
            specs[mesh.name] = upgrade(mesh,palette,supports)
    finally:
        bpy.context.window.scene = previous
        bpy.context.view_layer.update()
    if before!=placements():
        raise ValueError('Tree positions changed')
    for s in data.scenes:
        if s.name[:2] in before['scene_counts']:
            s['HZ2_树形'] = REVISION
    return dict(revision=REVISION,meshes=specs,**before)
