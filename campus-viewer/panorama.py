"""Render a camera-only 360° pass from an isolated, read-only copy. No .blend writes."""
from pathlib import Path
import json
import math
import sys
import time
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / '.test/campus-viewer'
assert Path(bpy.data.filepath).resolve() == WORK / 'work/readonly.blend'
assert bpy.app.background
args = sys.argv[sys.argv.index('--') + 1:]
target = WORK / ('check' if 'draft' in args else 'render')
target.mkdir(exist_ok=True, parents=True)
cams = {o['id']: o for o in bpy.data.scenes[0].objects if o.type == 'CAMERA' and 'id' in o}
meta = {}
for name, obj in cams.items():
    p = obj.matrix_world.translation
    q = obj.matrix_world.to_quaternion()
    f = q @ Vector((0, 0, -1))
    u = q @ Vector((0, 1, 0))
    meta[name] = {
        'pos': [p.x, p.z, -p.y], 'forward': [f.x, f.z, -f.y], 'up': [u.x, u.z, -u.y],
        'hfov': math.degrees(obj.data.angle_x),
        'yaw': math.degrees(math.atan2(f.x, f.y)), 'pitch': math.degrees(math.asin(f.z)),
        'ortho': obj.data.ortho_scale if obj.data.type == 'ORTHO' else 0
    }
(WORK / 'render/cameras.json').write_text(json.dumps(meta, indent=2))

def render():
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'
    prefs.refresh_devices()
    for d in prefs.devices:
        d.use = d.type == 'METAL'
    if not any(d.use for d in prefs.devices):
        raise RuntimeError('Metal unavailable. Stopping before rendering.')
    scene = bpy.data.scenes[1]
    assert scene.name.startswith('02 ')
    bpy.context.window.scene = scene
    data = bpy.data.cameras.new('360°')
    data.type = 'PANO'
    data.panorama_type = 'EQUIRECTANGULAR'
    data.clip_start, data.clip_end = .08, 4800
    eye = bpy.data.objects.new('360°', data)
    eye.rotation_euler = (math.pi / 2, 0, 0)
    scene.collection.objects.link(eye)
    scene.camera = eye
    draft = 'draft' in args
    width = 1536 if draft else 8192
    scene.render.resolution_x, scene.render.resolution_y = width, width // 2
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 92 if draft else 97
    scene.render.use_persistent_data = True
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 5
    scene.cycles.device = 'GPU'
    scene.cycles.samples = 5 if draft else 40
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = .09 if draft else .028
    scene.cycles.use_denoising = True
    scene.cycles.use_auto_tile = not draft
    scene.cycles.tile_size = 2048
    for key in args:
        if key in ('draft', 'full'):
            continue
        assert key in cams
        eye.location = cams[key].matrix_world.translation
        fog = scene.world.mist_settings
        fog.start = 110. if key == 'garden' else 48.
        fog.depth = 1690. if key == 'garden' else 1160.
        scene.render.filepath = str(target / (key + '.jpg'))
        wall = time.perf_counter()
        print('BEGIN', key, width, flush=True)
        bpy.ops.render.render(write_still=True)
        print('FINISHED', key, round(time.perf_counter() - wall, 2), flush=True)

if 'meta' not in args:
    render()
