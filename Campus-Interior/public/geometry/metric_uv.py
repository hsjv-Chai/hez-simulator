# SPDX-License-Identifier: GPL-3.0-or-later
"""Fill missing metric UVs only on the new exterior and interior meshes.

Optional strict mode:
    ids = metric_uv.snapshot()          # before building the additions
    # build the joint geometry, then update the view layer
    report = metric_uv.apply(before=ids)

Within the joint builder this is also usable as the last apply() module.
Only objects and meshes with the prefixes in PREFIXES below are then eligible.
"""
from array import array
from math import isfinite

import bpy
from mathutils import Vector


NAME = '公制投影'
PREFIXES = ('J0·', 'J1·', 'J2·', 'J3·', 'J4·', 'J5·', 'J6·', 'J7·', 'J8·', 'J9·', 'J10·', 'J13·', 'J14·')


def _uid(data):
    return data.session_uid


def snapshot():
    """Capture IDs, not references. The snapshot is local to this Blender session."""
    return (frozenset(_uid(o) for o in bpy.data.objects),
            frozenset(_uid(m) for m in bpy.data.meshes))


def _wants_projection(material):
    if not material or not material.node_tree:
        return False
    pending=[material.node_tree]
    seen=set()
    while pending:
        tree=pending.pop()
        if tree.as_pointer() in seen:
            continue
        seen.add(tree.as_pointer())
        for node in tree.nodes:
            if node.mute:
                continue
            if node.type=='TEX_COORD' and node.outputs['UV'].is_linked:
                return True
            if node.type=='UVMAP' and node.uv_map in ('',NAME) and node.outputs[0].is_linked:
                return True
            if node.type=='ATTRIBUTE' and node.attribute_name==NAME:
                if any(out.is_linked for out in node.outputs):
                    return True
            if node.type=='GROUP' and node.node_tree and any(out.is_linked for out in node.outputs):
                pending.append(node.node_tree)
    return False


def _coordinates(mesh,world):
    transform=world.to_3x3()
    normal=transform.inverted().transposed()
    up=Vector((0.,0.,1.))
    # Use the world axes on horizontal faces. Otherwise positive U runs
    # to the right when looking at the facade, and V runs up the slope.
    points=[world @ p.co for p in mesh.vertices]
    values=array('f')
    for face in mesh.polygons:
        n=(normal @ face.normal).normalized()
        if n.length_squared<.5:
            n=up
        u=up.cross(n).normalized() if abs(n.z)<.99999 else Vector((1.,0.,0.))
        v=n.cross(u).normalized()
        for j in face.vertices:
            point=points[j]
            values.extend((u.dot(point),v.dot(point)))
    if len(values)!=len(mesh.loops)*2 or not all(map(isfinite,values)):
        raise ValueError("Invalid metric coordinates for "+mesh.name)
    return values


def apply(objects=None,before=None):
    """Fill one layer on unmapped new meshes whose used materials require UV.

    Pass an iterable of objects or object names to restrict the scope further.
    Objects sharing a mesh with an unselected owner are always left untouched.
    With a before-snapshot, only IDs created subsequently are eligible.
    """
    old_objects,old_meshes=before if before is not None else ((),())
    scan=bpy.data.objects if objects is None else objects
    selected={}
    report=dict(examined=0,filled=0,loops=0,already_mapped=0,no_uv_consumer=0,
                skipped_shared=[],skipped_noneditable=[],objects=[])
    for candidate in scan:
        obj=bpy.data.objects.get(candidate) if isinstance(candidate,str) else candidate
        if not obj or obj.type!='MESH' or not obj.name.startswith(PREFIXES):
            continue
        mesh=obj.data
        if not mesh or not mesh.polygons:
            continue
        if _uid(obj) in old_objects or _uid(mesh) in old_meshes:
            continue
        if before is None and not mesh.name.startswith(PREFIXES):
            continue
        selected.setdefault(_uid(mesh),{})[_uid(obj)]=obj
    # A selected object may be a new instance of an old mesh.
    shared=set()
    for obj in bpy.data.objects:
        if obj.type=='MESH' and obj.data:
            key=_uid(obj.data)
            if key in selected and _uid(obj) not in selected[key]:
                shared.add(key)
    cache={}
    for key,owners in selected.items():
        report['examined']+=1
        obj=next(iter(owners.values()))
        mesh=obj.data
        if mesh.uv_layers or mesh.attributes.get(NAME) is not None:
            report['already_mapped']+=1
            continue
        if (obj.library or mesh.library or mesh.is_editmode or not mesh.is_editable
                or abs(obj.matrix_world.to_3x3().determinant())<1e-12):
            report['skipped_noneditable'].append(obj.name)
            continue
        used=set(p.material_index for p in mesh.polygons)
        need=False
        for owner in owners.values():
            for i in used:
                if i>=len(owner.material_slots):
                    continue
                mat=owner.material_slots[i].material
                if not mat:
                    continue
                if _uid(mat) not in cache:
                    cache[_uid(mat)]=_wants_projection(mat)
                if cache[_uid(mat)]:
                    need=True
                    break
            if need:
                break
        if not need:
            report['no_uv_consumer']+=1
            continue
        if (key in shared or (before is None and len(owners)>1)
                or any(o.matrix_world!=obj.matrix_world for o in owners.values())):
            report['skipped_shared'].append(obj.name)
            continue
        data=_coordinates(mesh,obj.matrix_world)
        layer=mesh.uv_layers.new(name=NAME,do_init=False)
        try:
            layer.data.foreach_set("uv",data)
            mesh.update()
        except Exception:
            mesh.uv_layers.remove(layer)
            raise
        report['filled']+=1
        report['loops']+=len(mesh.loops)
        report['objects'].extend(o.name for o in owners.values())
    return report
