"""Build the editable copy and the two corresponding WebGL models in a single pass."""
from collections import Counter
from pathlib import Path
from math import tau
import json
import sys
import zlib

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import require_copy, ATLAS, OPT_BLEND, WORK, CAMPUS, DISTRICT, OUT, write_json
from grove import STYLES, Tree
from source_mesh import read
from glb import Writer

require_copy(bpy.data.filepath)


def leaf_material():
    image = bpy.data.images.load(str(ATLAS))
    image.pack()
    image.filepath = '//' + ATLAS.name
    m = bpy.data.materials.new('叶簇 · 正交烘焙与球化法线')
    m.use_nodes = True
    m['key'] = 'leafCard'
    m.diffuse_color = (.14, .23, .05, 1.)
    m.roughness = .87
    graph = m.node_tree
    graph.nodes.clear()
    link = graph.links.new

    def node(kind, x, y, name):
        n = graph.nodes.new('ShaderNode'+kind)
        n.location = x, y
        n.label = name
        return n

    def multiply(a, b, x, y, name):
        n = node('MixRGB', x, y, name)
        n.blend_type = 'MULTIPLY'
        n.inputs[0].default_value = 1.
        link(a, n.inputs[1])
        link(b, n.inputs[2])
        return n.outputs[0]

    tex = node('TexImage', -920, 110, '四组原树枝叶')
    tex.image = image
    tex.extension = 'CLIP'
    base = node('VertexColor', -900, 400, '林下与梢头明暗')
    base.layer_name = '叶簇明暗'
    tint = node('ObjectInfo', -610, 540, '逐树色调')
    color = multiply(tex.outputs['Color'], base.outputs['Color'], -614, 245, '枝叶固有色')
    color = multiply(color, tint.outputs['Color'], -397, 370, '树间色差')
    # Explicit binary cutout in Cycles, including the shadow ray.
    mask = node('Math', -370, -60, 'Alpha 小于 0.5 时穿透')
    mask.operation = 'LESS_THAN'
    mask.inputs[1].default_value = .5
    link(tex.outputs['Alpha'], mask.inputs[0])
    leaf = node('BsdfPrincipled', -148, 352, '叶片')
    leaf.inputs['Roughness'].default_value = .87
    leaf.inputs['Specular IOR Level'].default_value = .14
    link(color, leaf.inputs['Base Color'])
    # Match the diffuse transmission in the high-poly leaf shader. This concerns
    # the leaf surface only. Opacity still has two values, 0 and 1.
    bright = node('VectorMath', -140, 610, '薄叶背光')
    bright.operation = 'SCALE'
    bright.inputs['Scale'].default_value = 1.47
    link(color, bright.inputs[0])
    through = node('BsdfTranslucent', 90, 625, '漫透射')
    link(bright.outputs[0], through.inputs[0])
    surface = node('MixShader', 316, 420, '双面叶光')
    surface.inputs[0].default_value = .40
    link(leaf.outputs[0], surface.inputs[1])
    link(through.outputs[0], surface.inputs[2])
    # A cluster has more self-shadowing between cards than individual blades.
    # Give the daylight render a small, adjustable sky fill on the visible leaf
    # surface. Never emit onto nearby objects or change the opacity of shadows.
    path = node('LightPath', -894, -238, '观察与反射')
    rays = node('Math', -658, -286, '可见表面')
    rays.operation = 'ADD'
    link(path.outputs['Is Camera Ray'], rays.inputs[0])
    link(path.outputs['Is Glossy Ray'], rays.inputs[1])
    fill = node('Math', -378, -314, '林下补光 · 日景')
    fill.operation = 'MULTIPLY'
    fill.inputs[1].default_value = .51
    link(rays.outputs[0], fill.inputs[0])
    link(color, leaf.inputs['Emission Color'])
    link(fill.outputs[0], leaf.inputs['Emission Strength'])
    m.cycles.emission_sampling = 'NONE'
    passthrough = node('BsdfTransparent', 318, -65, '镂空')
    mix = node('MixShader', 536, 189, '硬裁剪')
    link(mask.outputs[0], mix.inputs[0])
    link(surface.outputs[0], mix.inputs[1])
    link(passthrough.outputs[0], mix.inputs[2])
    out = node('OutputMaterial', 765, 189, '叶簇')
    link(mix.outputs[0], out.inputs['Surface'])
    return m


def native_mesh(tree, materials):
    wood, leaves = tree.wood, tree.crown
    xyz = np.vstack([wood.xyz, leaves.xyz])
    tri = np.vstack([wood.faces, leaves.faces + len(wood.xyz)])
    me = bpy.data.meshes.new(tree.name)
    me.from_pydata(xyz.tolist(), [], tri.tolist())
    me.update()
    assert not me.validate()
    tags = wood.tags + leaves.tags
    slots = {}
    for tag in dict.fromkeys(tags):
        slots[tag] = len(me.materials)
        me.materials.append(materials[tag])
    me.polygons.foreach_set('material_index', np.array([slots[t] for t in tags], 'i'))
    me.polygons.foreach_set('use_smooth', np.ones(len(tri), bool))
    uv = me.uv_layers.new(name='枝叶图集')
    tri_uv = np.vstack([wood.uv, leaves.uv])[tri]
    # Unwrap the UV seam on the last strip of each bark tube.
    for first, circumference in tree.seams:
        u = tri_uv[first:first+2, :, 0]
        u[u == 0] = circumference
    uv.data.foreach_set('uv', tri_uv.ravel())
    col = me.color_attributes.new(name='叶簇明暗', type='FLOAT_COLOR', domain='POINT')
    rgb = np.vstack([wood.color, leaves.color])
    col.data.foreach_set('color', np.c_[rgb, np.ones(len(rgb))].astype('f').ravel())
    me.normals_split_custom_set_from_vertices(np.vstack([wood.normal, leaves.normal]).tolist())
    me['模板'] = tree.style
    me['叶簇面片数'] = tree.cards
    me['树冠球心'] = tree.center.tolist()
    me['源树'] = tree.donor
    me.update()
    return me


def classify(o):
    group = o.users_collection[0].name
    kind = o.data.name.split(' · ')[-1][0]
    if '街树' in group:
        return 'street'
    if kind == '柳':
        return 'willow'
    if kind in '杉柏':
        return 'spire'
    if '南门' in group and kind in '樟桂':
        return 'wide'
    if '东侧林带' in group or kind == '梧':
        return 'street'
    if kind == '樟' and ('中心花园' in group or '教学' in group or o.scale.z >= 1.05):
        return 'wide'
    return 'garden'


def plant(o, tree, mesh, original):
    source = o.data.name
    # A stable per-object seed keeps successive builds and view changes consistent.
    R = np.random.default_rng(zlib.crc32(('leaf-cards/1/'+o.name).encode()))
    yaw = float(R.uniform(0, tau))
    variation = round(float(R.uniform(.85, 1.15)), 5)
    # Preserve surveyed height and the root coordinate. Apply variation in plan
    # instead of displacing the treetop elevation or changing the ground contact.
    height, width = original['height'], original['width']
    f = width / tree.diameter * variation
    s = [o.scale.x*f, o.scale.y*f, o.scale.z*height/tree.height]
    hue = R.uniform(-1., 1.)
    value = R.uniform(.88, 1.07)
    tint = np.array([1+.111*hue, 1+.02*hue, 1-.088*hue]) * value
    if '槭' in source:
        tint *= [1.065, 1., .93]
    elif '桂' in source or '柏' in source:
        tint *= [.92, .95, 1.02]
    tint = np.round(tint, 5).tolist()
    o.data = mesh
    o.scale = s
    o.rotation_euler.z = yaw
    o.color = (*tint, 1.)
    o['原树型'] = source
    o['冠幅系数'] = variation
    return dict(source=source, style=tree.style, tint=tint, variation=variation, origin=list(o.location),
                yaw=yaw, scale=list(o.scale), height=s[2]*tree.height)


def build():
    tree_objects = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.name.startswith(('乔木', '远树'))]
    original = {}
    for mesh in {o.data for o in tree_objects}:
        pos = read(mesh.vertices, 'co', 3, np.float32)
        mesh.calc_loop_triangles()
        original[mesh.name] = dict(height=float(pos[:, 2].max()), width=float(np.ptp(pos[:, :2], axis=0).mean()),
                                   triangles=len(mesh.loop_triangles))
    trees = {k:Tree(k, bpy.data.meshes['乔木 · '+name]) for k, (_,name,_) in STYLES.items()}
    materials = {m.get('key'):m for m in bpy.data.materials}
    materials['crown'] = leaf_material()
    native = {k:native_mesh(tree, materials) for k,tree in trees.items()}
    placements = {}
    counts = {'campus':Counter(), 'district':Counter()}
    tri_before = Counter()
    for o in tree_objects:
        region = 'district' if '街树' in o.users_collection[0].name else 'campus'
        key = classify(o)
        donor = original[o.data.name]
        tri_before[region] += donor['triangles']
        placements[o.name] = plant(o, trees[key], native[key], donor)
        counts[region][key] += 1
    assert sum(counts['campus'].values()) == 545 and sum(counts['district'].values()) == 1899
    for name in original:
        mesh = bpy.data.meshes[name]
        assert not mesh.users
        bpy.data.meshes.remove(mesh)

    # Keep all five original scenes, paths, reference frames and collection links intact.
    for sc in bpy.data.scenes:
        if sc.name.startswith('03'):
            continue
        sc.cycles.transparent_max_bounces = max(36, sc.cycles.transparent_max_bounces)
    text = bpy.data.texts[0]
    text.from_string('''叶簇优化副本
原树位和树高不变，校园与周边乔木共享五种模板。切换到材质预览或渲染看镂空枝叶。
实体模式会显示承载枝叶的网格。修改共享网格前可将所选树的网格设为单用户。
叶簇色调保存在物体颜色中，枝叶图集已嵌入。改为夜景时可将叶簇材质「林下补光 · 日景」的系数设为 0。
以下为原工程的使用说明。\n\n''' + text.as_string())
    bpy.context.view_layer.update()
    bpy.data.scenes[1].view_layers[0].update()
    for obj in tree_objects:
        assert np.max(np.abs(np.array(obj.matrix_world.translation)-placements[obj.name]['origin'])) < 1.e-4, (obj.name, obj.matrix_world.translation, obj.location, obj.parent)
    report = dict(templates={k:t.summary() for k,t in trees.items()}, instances=counts,
                  sourceTriangles=tri_before, atlas=json.loads((WORK/'atlas.json').read_text()))
    for region, name in [('campus', CAMPUS), ('district', DISTRICT)]:
        report[region] = Writer(name).replace(trees, placements)
    write_json(WORK/'placements.json', placements)
    write_json(OUT/'模型统计.json', report)
    bpy.context.preferences.filepaths.save_version = 0
    path = WORK/'leaf-cards.blend'
    status = bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True, relative_remap=False, copy=True)
    assert 'FINISHED' in status
    path.replace(OPT_BLEND)
    print('Saved', OPT_BLEND.name, 'instances', counts, flush=True)


build()
