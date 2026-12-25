"""Compare actual Blender data across two isolated files without relying on placements.json."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import json
import sys
import bpy
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from paths import INPUT, BLEND, WORK, OUT, require_copy, write_json
from source_mesh import read


def mesh_hash(mesh):
    h = sha256()
    h.update(json.dumps([m.name if m else None for m in mesh.materials]).encode())
    for seq, key, size, dtype in [
        (mesh.vertices, 'co', 3, 'f'), (mesh.edges, 'vertices', 2, 'i'),
        (mesh.loops, 'vertex_index', 1, 'i'), (mesh.polygons, 'loop_start', 1, 'i'),
        (mesh.polygons, 'material_index', 1, 'i'), (mesh.polygons, 'use_smooth', 1, '?')
    ]:
        h.update(read(seq, key, size, dtype))
    for uv in mesh.uv_layers:
        h.update(uv.name.encode())
        h.update(read(uv.data, 'uv', 2, 'f'))
    for layer in mesh.color_attributes:
        h.update(layer.name.encode())
        h.update(read(layer.data, 'color', 4, 'f'))
    return h.hexdigest()


def snapshot(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    assert Path(bpy.data.filepath).resolve() == path
    meshes, objects, trees = {}, {}, {}
    d = bpy.data
    for m in d.meshes:
        if not m.name.startswith(('乔木', '远树')):
            meshes[m.name] = mesh_hash(m)
    for o in d.objects:
        if o.type == 'MESH' and o.data.name.startswith(('乔木', '远树')):
            trees[o.name] = (tuple(o.location), o.bound_box[6][2]*o.scale.z,
                             tuple(c.name for c in o.users_collection), o.data.name,
                             len(o.data.loop_triangles))
            continue
        objects[o.name] = (o.type, o.data.name if o.data else None,
                           tuple(c.name for c in o.users_collection),
                           tuple(o.location), tuple(o.scale), tuple(o.rotation_euler),
                           tuple(o.rotation_quaternion), o.hide_render)
    images = {i.name: sha256(i.packed_file.data).hexdigest() for i in d.images if i.packed_file}
    cameras = {c.name: (c.type, c.lens, c.shift_x, c.shift_y, c.sensor_width, c.clip_start,
                        c.clip_end, c.ortho_scale) for c in d.cameras}
    scenes = {s.name: (s.camera.name, s.frame_start, s.frame_end, sorted(o.name for o in s.objects))
              for s in d.scenes}
    return dict(meshes=meshes, objects=objects, images=images, cameras=cameras, scenes=scenes), trees


require_copy(INPUT/BLEND)
source, old = snapshot(INPUT/BLEND)
copy, new = snapshot(WORK/'isolated/check.blend')
assert old.keys() == new.keys() and len(new) == 2444
counts = Counter()
for name, (pos, height, groups, mesh, tris) in old.items():
    other = new[name]
    assert pos == other[0] and groups == other[2], name
    counts['district' if '街树' in groups[0] else 'campus'] += tris
delta = max(abs(new[k][1] - v[1]) for k, v in old.items())
assert delta < .0001, delta
assert counts == json.loads((OUT/'模型统计.json').read_text())['sourceTriangles']
checks = {}
for key, data in source.items():
    other = copy[key]
    if key != 'images':
        assert data.keys() == other.keys(), (key, data.keys() ^ other.keys())
    else:
        assert len(other) == len(data) + 1
    differences = [name for name, item in data.items() if other.get(name) != item]
    assert not differences, (key, len(differences), differences[:10])
    checks[key] = len(data)
report = dict(unchanged=checks, checkedTrees=len(old), unchangedOrigins=True, originalTriangles=counts,
              maxHeightDelta=delta, addedImages=sorted(copy['images'].keys()-source['images'].keys()))
print('Compared original and fork:', report, flush=True)
write_json(OUT/'验证/Blender对照.json', report)
