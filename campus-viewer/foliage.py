"""Losslessly cache native plant positions, faces and material tints for a still WebGL pass.
No simplification. Reuse node transforms already present in the project's GLB.
This script only reads an isolated copy and never saves the Blender session.
"""
from pathlib import Path
import json
import struct
import gzip
import collections
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / '.test/campus-viewer'
assert Path(bpy.data.filepath).resolve() == WORK / 'work/readonly.blend'
s = bpy.data.scenes[0]
grp = s.collection.children['11 校园植被']
unique = collections.Counter(o.data for o in grp.all_objects if o.type == 'MESH'
                             and o.data.name.startswith(('乔木', '绿篱', '花丛')))

def read(seq, name, n, dt):
    a = np.empty((len(seq), n), dtype=dt)
    seq.foreach_get(name, a.reshape(-1))
    return a

data = bytearray()
def push(arr):
    data.extend(bytes(-len(data) % 4))
    offset = len(data)
    data.extend(np.ascontiguousarray(arr).tobytes())
    return offset

items = {}
for mesh, count in unique.items():
    mesh.calc_loop_triangles()
    xyz = read(mesh.vertices, 'co', 3, '<f4')[:, [0, 2, 1]]
    xyz[:, 2] *= -1
    normal = read(mesh.vertices, 'normal', 3, '<f4')[:, [0, 2, 1]]
    normal[:, 2] *= -1
    triangles = read(mesh.loop_triangles, 'vertices', 3, '<i4')
    mat = read(mesh.loop_triangles, 'material_index', 1, '<i4')
    # Only duplicate vertices shared by faces of different materials.
    # The index table can now address both stable positions and diffuse tints.
    pair = (triangles.astype(np.int64) << 8) + mat
    pairs, index = np.unique(pair.ravel(), return_inverse=True)
    verts = pairs >> 8
    ids = pairs & 255
    assert np.array_equal(verts[index.ravel()], triangles.ravel())
    palette = np.array([list(m.diffuse_color)[:3]+[1.] for m in mesh.materials], 'f')
    rgb = np.clip(np.rint(palette[ids] * 255), 0, 255).astype('u1')
    norm = np.clip(np.rint(normal[verts] * 127), -127, 127).astype('i1')
    items[mesh.name] = dict(count=count, n=len(verts), faces=len(mesh.polygons), nt=len(triangles),
                            pos=push(xyz[verts]), norm=push(norm), color=push(rgb),
                            indices=push(index.ravel().astype('<u2' if len(verts)<65536 else '<u4')))
assert len(items) == 36
raw = json.dumps(items, separators=(',', ':'), ensure_ascii=False).encode()
raw += b' ' * (-len(raw) % 4)
dest = WORK / 'render/native.gz'
with gzip.open(dest, 'wb', compresslevel=5) as out:
    out.write(struct.pack('<I', len(raw)))
    out.write(raw)
    out.write(data)
print('Unique meshes',len(items),'placements',sum(unique.values()),
      'source polygons',sum(m['faces']*m['count'] for m in items.values()),
      'rendered triangles',sum(m['nt']*m['count'] for m in items.values()),
      'raw',len(data),'gzip',dest.stat().st_size)
