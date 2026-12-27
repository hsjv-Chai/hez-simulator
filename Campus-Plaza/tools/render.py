"""Render plaza-only Cycles panoramas with a level camera. No source writes."""
import argparse
import json
import math
from pathlib import Path
import sys
import time

import bpy


ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / '.test/plaza'
# Blender metre coordinates (east, north, height). Keep the horizon level.
STATIONS = {s['id']: (s['x'], s['y'], 1.78) for s in
            json.loads((ROOT / 'Campus-Plaza/src/views.json').read_text())}


def backdrop(scene):
    # Only Cycles needs the street beyond the railings. No streets are navigable.
    scene.collection.children.link(bpy.data.collections['12 周边环境'])
    for obj in scene.objects:
        if '展示底座' in obj.users_collection[0].name or '独立模型 · 叠层底板' in obj.name:
            obj.hide_render = True
    nt = scene.world.node_tree
    ramp = next(n for n in nt.nodes if n.type == 'VALTORGB')
    ramp.color_ramp.elements[1].color = (.34, .61, .96, 1)
    ramp.color_ramp.elements[2].color = (.08, .32, .72, 1)
    tex = next(n for n in nt.nodes if n.type == 'TEX_COORD')
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 5.8
    noise.inputs['Detail'].default_value = 7
    noise.inputs['Roughness'].default_value = .62
    scale = nt.nodes.new('ShaderNodeVectorMath')
    scale.operation = 'MULTIPLY'
    scale.inputs[1].default_value = (1, 1, 2.5)
    nt.links.new(tex.outputs['Generated'], scale.inputs[0])
    nt.links.new(scale.outputs[0], noise.inputs['Vector'])
    mask = nt.nodes.new('ShaderNodeValToRGB')
    mask.color_ramp.elements[0].position = .535
    mask.color_ramp.elements[1].position = .688
    nt.links.new(noise.outputs['Fac'], mask.inputs[0])
    clouds = nt.nodes.new('ShaderNodeMixRGB')
    clouds.inputs[2].default_value = (1.43, 1.44, 1.46, 1)
    nt.links.new(mask.outputs[0], clouds.inputs[0])
    nt.links.new(ramp.outputs[0], clouds.inputs[1])
    nt.links.new(clouds.outputs[0], bg.inputs[0])


def bake(scene, eye, center=(2.4, 44), width=96, height=64, resolution=3072, sky=True, receiver=None):
    """Record the sky and shadowed irradiance without changing any saved objects."""
    scene.render.use_persistent_data = False
    scene.cycles.samples = 4
    scene.cycles.use_denoising = False
    scene.render.resolution_x, scene.render.resolution_y = 4096, 2048
    scene.render.filepath = str(WORK / 'sky.png')
    for obj in scene.objects:
        if obj.type in {'MESH', 'CURVE', 'FONT'}:
            obj.visible_camera = False
    if sky:
        bpy.ops.render.render(write_still=True, scene=scene.name)
    # Only a neutral diffuse receiver is visible
    # from above. Trees, pergolas and the pool still cast shadows and bounce light.
    mesh = bpy.data.meshes.new('irradiance')
    if receiver:
        receiver(mesh, center, width, height)
    else:
        w, h = width/2+1, height/2+2
        mesh.from_pydata([(-w, -h, 0), (w, -h, 0), (w, h, 0), (-w, h, 0)], [], [(0, 1, 2, 3)])
    plane = bpy.data.objects.new('irradiance', mesh)
    scene.collection.objects.link(plane)
    plane.location = (*center, 0 if receiver else .084)
    mat = bpy.data.materials.new('neutral')
    mat.use_nodes = True
    shader = mat.node_tree.nodes.new('ShaderNodeBsdfDiffuse')
    shader.inputs[0].default_value = (.16, .16, .16, 1.)
    if receiver:
        plane.visible_shadow = False
        plane.visible_diffuse = False
        up = mat.node_tree.nodes.new('ShaderNodeCombineXYZ')
        up.inputs[2].default_value = 1
        mat.node_tree.links.new(up.outputs[0], shader.inputs['Normal'])
    out = mat.node_tree.nodes.get('Material Output')
    mat.node_tree.links.new(shader.outputs[0], out.inputs['Surface'])
    plane.data.materials.append(mat)
    eye.data.type = 'ORTHO'
    eye.data.ortho_scale = width
    eye.location = (*center, 60)
    eye.rotation_euler = (0, 0, 0)
    scene.cycles.samples = 40
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.view_settings.exposure = 0
    scene.render.resolution_x, scene.render.resolution_y = resolution, round(resolution*height/width)
    scene.render.filepath = str(WORK / 'light.png')
    bpy.ops.render.render(write_still=True, scene=scene.name)


def capture():
    parser = argparse.ArgumentParser()
    parser.add_argument('--width', type=int, default=1536)
    parser.add_argument('--samples', type=int, default=5)
    parser.add_argument('--cpu', action='store_true')
    parser.add_argument('--bake', action='store_true')
    parser.add_argument('--probe', action='store_true')
    parser.add_argument('--horizon', action='store_true')
    parser.add_argument('views', nargs='+', choices=list(STATIONS))
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert bpy.app.background and bpy.data.filepath
    folder = WORK / ('pano-%d' % args.width)
    folder.mkdir(exist_ok=True, parents=True)
    scene = next(s for s in bpy.data.scenes if s.name.startswith('31 '))
    bpy.context.window.scene = scene
    scene.timeline_markers.clear()
    backdrop(scene)
    scene.render.engine = 'CYCLES'
    scene.render.use_compositing = False
    scene.render.resolution_percentage = 100
    scene.render.resolution_x, scene.render.resolution_y = args.width, args.width // 2
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.image_settings.color_depth = '8'
    scene.render.film_transparent = False
    scene.render.use_persistent_data = True
    scene.cycles.device = 'CPU'
    if not args.cpu and sys.platform == 'darwin':
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'METAL'
        prefs.refresh_devices()
        for d in prefs.devices:
            d.use = d.type == 'METAL'
        if any(d.use for d in prefs.devices):
            scene.cycles.device = 'GPU'
    cam = bpy.data.cameras.new('校前广场 · 全景')
    cam.type = 'PANO'
    cam.panorama_type = 'EQUIRECTANGULAR'
    cam.clip_start, cam.clip_end = .06, 3000
    eye = bpy.data.objects.new('校前广场 · 全景', cam)
    eye.rotation_euler = (math.pi / 2, 0, 0)
    scene.collection.objects.link(eye)
    scene.camera = eye
    scene.cycles.samples = args.samples
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 3
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_min_samples = min(8, args.samples)
    scene.cycles.adaptive_threshold = .027
    scene.cycles.use_auto_tile = args.width > 4096
    scene.cycles.tile_size = 2048
    if args.bake:
        bake(scene, eye)
        return
    if args.horizon:
        # A thin, transparent ring behind the visible façades. Do not
        # transmit the surrounding campus or duplicate the moving foreground.
        eye.location = (2.4, 44, 1.78)
        # The rear of the gym and parts of the west wing cross the near
        # clip sphere. Remove whole buildings rather than exposing a section.
        for item in scene.objects:
            if item.type not in {'MESH', 'CURVE', 'FONT'}:
                continue
            group = item.users_collection[0].name
            if group.startswith(('31 · 28', '31 · 24', '31 · 29', '24 · ', '28 · ', '29 · ',
                                 '窗外 24', '方塔', '圆弧玻璃', '弧顶轿厢', '楼梯间塔冠')):
                item.visible_camera = False
        cam.clip_start = 78
        cam.latitude_min, cam.latitude_max = -math.pi/32, math.pi*5/32
        scene.render.resolution_y = args.width * 3 // 32
        scene.render.film_transparent = True
        scene.render.image_settings.color_mode = 'RGBA'
        scene.render.filepath = str(WORK / 'horizon.png')
        bpy.ops.render.render(write_still=True, scene=scene.name)
        return
    if args.probe:
        # Capture radiance at the polished sculpture, excluding its own surface.
        # This camera is never a station. Only a low-resolution material map ships.
        eye.location = (3.51, 46.81, 2.02)
        for item in scene.objects:
            if item.name.startswith(('泰山石与金属', '石下薄水帘', '落水弧与短涟漪')):
                item.visible_camera = False
        scene.render.filepath = str(WORK / 'reflection.png')
        bpy.ops.render.render(write_still=True, scene=scene.name)
        return
    for name in args.views:
        start = time.monotonic()
        eye.location = STATIONS[name]
        scene.render.filepath = str(folder / (name + '.png'))
        print('Render', name, scene.cycles.device, args.width, flush=True)
        bpy.ops.render.render(write_still=True, scene=scene.name)
        print('Done', name, round(time.monotonic() - start, 2), flush=True)


if __name__ == '__main__':
    capture()
