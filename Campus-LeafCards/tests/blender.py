"""Run with a fresh Blender session on an isolated copy, never on production data."""
from pathlib import Path
from collections import Counter
import sys
import json
import bpy
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from paths import OUT, WORK, write_json
from source_mesh import read

assert Path(bpy.data.filepath).resolve() == WORK/'isolated/check.blend'
assert not bpy.data.libraries and not bpy.data.movieclips
imgs = [i for i in bpy.data.images if i.source == 'FILE']
assert len(imgs) == 62 and all(i.packed_file and i.packed_file.size for i in imgs)
assert all(not Path(bpy.path.abspath(i.filepath)).is_file() for i in imgs)
assert len(bpy.data.scenes) == 5
report = dict(blender=bpy.app.version_string, packedFiles=len(imgs), scenes={}, trees={})
placements = json.loads((WORK/'placements.json').read_text())
for s in bpy.data.scenes:
    report['scenes'][s.name] = dict(objects=len(s.objects), cameras=sum(o.type=='CAMERA' for o in s.objects))
    assert s.camera
assert [len(s.objects) for s in bpy.data.scenes] == [7178, 9824, 55, 9829, 9850]
bpy.data.scenes[1].view_layers[0].update()
objects = [o for o in bpy.data.objects if o.type=='MESH' and '模板' in o.data]
assert len(objects) == len(placements) == 2444
for o in objects:
    p = placements[o.name]
    assert o.data['模板']==p['style']
    assert np.max(abs(np.array(o.matrix_world.translation)-p['origin'])) < 1.e-4
    assert np.max(abs(np.array(o.color[:3])-p['tint'])) < 1.e-5
    assert abs(o.bound_box[6][2]*o.scale.z - p['height']) < 1.e-4
for m, count in Counter(o.data for o in objects).items():
    slot = next(i for i,mat in enumerate(m.materials) if mat['key']=='leafCard')
    mat = m.materials[slot]
    assert any(n.type=='TEX_IMAGE' and n.image.packed_file for n in mat.node_tree.nodes)
    assert any(n.type=='MATH' and n.operation=='LESS_THAN' and n.inputs[1].default_value==.5
               for n in mat.node_tree.nodes)
    assert m.has_custom_normals
    m.calc_loop_triangles()
    assert 800 <= len(m.loop_triangles) <= 2500
    verts = read(m.vertices, 'co', 3, np.float32)
    loops = read(m.loops, 'vertex_index')
    leaf = np.repeat(read(m.polygons, 'material_index') == slot, 3)
    normals = read(m.corner_normals, 'vector', 3, np.float32)[leaf]
    delta = verts[loops[leaf]] - np.array(m['树冠球心'])
    cosine = (normals*delta).sum(1)/np.linalg.norm(delta, axis=1)
    report['trees'][m.name] = dict(instances=count, triangles=len(m.loop_triangles),
                                   minDot=round(float(cosine.min()), 6),
                                   meanDot=round(float(cosine.mean()), 6))
    print(m.name, report['trees'][m.name], flush=True)
    assert cosine.min() > .999
assert len(report['trees'])==5
sc = bpy.data.scenes[0]
cams = {o['id']:o for o in sc.objects if o.type=='CAMERA' and 'id' in o}
argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['hero']
report['isolatedRenders'] = {}
sc.render.use_persistent_data = True
for key in argv:
    cam, *values = key.split(',')
    assert len(values) <= 2
    width = int(values[0]) if values else 1280
    samples = int(values[1]) if len(values) == 2 else 8
    assert 64 <= width <= 8192 and 1 <= samples <= 512
    sc.camera = cams[cam]
    sc.render.resolution_x = width
    sc.render.resolution_y = int(width*.625)
    sc.render.resolution_percentage = 100
    sc.cycles.samples = samples
    sc.cycles.device = 'CPU'
    sc.cycles.use_denoising = True
    sc.render.filepath = str(WORK/'qa'/('cycles-'+cam+'.png'))
    bpy.ops.render.render(write_still=True)
    image = bpy.data.images.load(sc.render.filepath, check_existing=False)
    colors = np.empty(len(image.pixels), 'f')
    image.pixels.foreach_get(colors)
    rgb = colors.reshape(-1,4)[:,:3]
    bad = (rgb[:,0]>.68) & (rgb[:,2]>.67) & (rgb[:,1]<.12)
    assert bad.mean() < .0003 and np.std(rgb)>.026
    report['isolatedRenders'][cam] = dict(pixels=list(image.size), missingTextureRatio=float(bad.mean()))
write_json(OUT/'验证/blender.json', report)
print('Validated all five scenes and embedded textures', flush=True)
