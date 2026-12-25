"""Import each GLB into a blank Blender session and check the imported cutouts and geometry."""
from pathlib import Path
import json
import sys
import bpy
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from paths import OUT, KIT, CAMPUS, DISTRICT, write_json


def check(filename, expected):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(OUT/filename))
    bpy.context.view_layer.update()
    d = bpy.data
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    trees = [o for o in meshes if o.data.name.startswith('乔木')]
    assert len(trees) == expected['trees'] and len(d.meshes) == expected['meshes']
    assert all(m.color_attributes for m in d.meshes) and all(i.packed_file for i in d.images)
    triangles = sum(len(o.data.loop_triangles) for o in meshes)
    canopy = sum(len(o.data.loop_triangles) for o in trees)
    assert triangles == expected['sceneTriangles'] and canopy == expected['treeTriangles']
    material = next(m for m in d.materials if m.name.startswith('叶簇'))
    nodes = material.node_tree.nodes
    assert next(n for n in nodes if n.type == 'BSDF_PRINCIPLED').inputs['Alpha'].is_linked
    image = next(n.image for n in nodes if n.type == 'TEX_IMAGE' and n.image)
    assert image.size[:] == (1024, 1024)
    pix = np.empty(len(image.pixels), dtype='f')
    image.pixels.foreach_get(pix)
    coverage = (pix[3::4] >= .5).mean().item()
    assert .3 < coverage < .5
    for m in set(o.data for o in trees):
        assert m.has_custom_normals and m.uv_layers and material.name in m.materials
    return dict(trees=len(trees), treeTriangles=canopy, sceneTriangles=triangles, meshes=len(d.meshes),
                packedTextures=len(d.images), opacityLinked=True, alphaCoverage=round(coverage, 5))


data = json.loads((OUT/'模型统计.json').read_text())
total = sum(t['triangles'] for t in data['templates'].values())
report = {KIT:check(KIT, dict(meshes=5, trees=5, sceneTriangles=total, treeTriangles=total)),
          CAMPUS:check(CAMPUS, data['campus']['after']), DISTRICT:check(DISTRICT, data['district']['after'])}
print(report, flush=True)
write_json(OUT/'验证/glb-readback.json', report)
