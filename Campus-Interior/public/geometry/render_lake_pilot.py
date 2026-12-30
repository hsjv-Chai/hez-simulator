# SPDX-License-Identifier: GPL-3.0-or-later
"""Re-render the full campus under a common sky without changing the input.
Run with Blender -b --factory-startup --disable-autoexec --python-exit-code 1
-P render_lake_pilot.py -- campus.blend OUTPUT --device OPTIX --sky FILE.exr
Omit --sky for in-file lighting. Use fresh output directories between versions.
The same cameras work on older builds of scene 31 without installing the pilot.
"""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from gallery_plate import CASES, configure, inspect, pose
from survey_parts import require
from kit import activate

# 2k EXR from https://polyhaven.com/a/kloofendal_overcast_puresky (CC0).
# Only the environment is external. The script does not fetch it.
SKY_HASH = '1e335ae02b001f8a3f9c3b0f07c23df38db162ecb71318f7201540174ce07b22'
# Exposure by view (open path, sheltered porch, etc.), held across versions.
EV = {1201:1.035,1206:1.23,1211:1.079,1216:1.39,
      1221:1.225,1226:1.24,1231:1.454,1236:2.66}


def options():
    p = argparse.ArgumentParser()
    p.add_argument('source',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--device',choices=['CPU','OPTIX','CUDA','HIP','METAL','ONEAPI'],default='CPU')
    p.add_argument('--frames',nargs='+',type=int,choices=sorted(EV),default=sorted(EV))
    p.add_argument('--sky',type=Path)
    p.add_argument('--width',type=int,default=2560)
    p.add_argument('--samples',type=int,default=64)
    args = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    require(args.width>=128 and args.width%4==0 and args.samples>0,'4:3 frame and sample count')
    require(len(set(args.frames))==len(args.frames),'Duplicate frame')
    return args


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1<<20),b''):
            h.update(chunk)
    return h.hexdigest()


def overcast(sc,path):
    require(digest(path)==SKY_HASH,'Please use the 2k Kloofendal Overcast Pure Sky EXR')
    for ob in sc.objects:
        if ob.type=='LIGHT' and ob.data.type=='SUN':
            ob.hide_render = True
    sc.world = w = bpy.data.worlds.new('Overcast study')
    if not w.node_tree:
        w.use_nodes = True
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type=='BACKGROUND')
    env = nt.nodes.new('ShaderNodeTexEnvironment')
    env.image = bpy.data.images.load(str(path))
    transform = nt.nodes.new('ShaderNodeMapping')
    transform.inputs['Rotation'].default_value = (0.,0.,-2.768)
    coords = nt.nodes.new('ShaderNodeTexCoord')
    colour = nt.nodes.new('ShaderNodeMixRGB')
    colour.blend_type = 'MULTIPLY'
    colour.inputs[0].default_value = 1.
    colour.inputs[2].default_value = (1.054,1.,.916,1.)
    nt.links.new(coords.outputs['Generated'],transform.inputs['Vector'])
    nt.links.new(transform.outputs['Vector'],env.inputs[0])
    nt.links.new(env.outputs['Color'],colour.inputs[1])
    nt.links.new(colour.outputs[0],bg.inputs[0])
    bg.inputs[1].default_value = 1.97
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'None'
    sc.view_settings.gamma = 1.


def audit(sc,cam,rows):
    require(sc.camera==cam and not cam.data.dof.use_dof,'Camera changed')
    require(abs(cam.data.lens-28.48)<.0001 and abs(cam.data.sensor_width-36.)<.0001 and
            cam.data.sensor_fit=='HORIZONTAL' and not cam.data.shift_x and not cam.data.shift_y
            and not len(cam.data.background_images),'Camera format')
    require(max(abs(v) for row in (cam.matrix_world-pose(rows)) for v in row)<.000027,
            'Camera changed after frame selection')
    require(not sc.render.use_border and not sc.render.use_simplify and
            not sc.render.use_compositing and not sc.render.use_sequencer,'Render changed')


def render(sc,args):
    r,c = sc.render,sc.cycles
    gpu = args.device!='CPU'
    if gpu:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = args.device
        prefs.refresh_devices()
        for device in prefs.devices:
            device.use = device.type==args.device
        require(any(d.use and d.type==args.device for d in prefs.devices),'Device unavailable')
    r.engine = 'CYCLES'
    c.device = 'GPU' if gpu else 'CPU'
    r.use_persistent_data = True
    r.use_border = r.use_simplify = r.use_compositing = r.use_sequencer = False
    r.film_transparent = False
    r.resolution_percentage = 100
    r.resolution_x,r.resolution_y = args.width,args.width*3//4
    r.pixel_aspect_x = r.pixel_aspect_y = 1.
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.image_settings.color_depth = '8'
    r.image_settings.compression = 20
    c.samples = args.samples
    c.seed = 113
    c.use_animated_seed = False
    c.use_denoising = c.use_adaptive_sampling = True
    c.denoiser = 'OPENIMAGEDENOISE'
    c.adaptive_threshold = .012
    c.adaptive_min_samples = min(12,args.samples)
    c.max_bounces,c.transparent_max_bounces = 7,16
    c.sample_clamp_indirect = 7.
    if args.sky:
        overcast(sc,args.sky)
    markers = {m.frame:m for m in sc.timeline_markers if m.frame in EV}
    built_in = bool(markers)
    if built_in:
        require(len(markers)==len(CASES) and inspect()==len(CASES),'Incomplete camera set')
    else:
        for frame,title,rows in CASES:
            cam = bpy.data.objects.new(title,bpy.data.cameras.new(title))
            sc.collection.objects.link(cam)
            configure(cam,rows)
            markers[frame] = sc.timeline_markers.new(title,frame=frame)
            markers[frame].camera = cam
        sc.frame_end = max(sc.frame_end,max(EV))
    session = dict(blender=bpy.app.version_string,source_sha256=digest(args.source),scene=sc.name,
                   engine=r.engine,device=args.device,embedded_camera=built_in,
                   resolution=[r.resolution_x,r.resolution_y],simplify=r.use_simplify,
                   compositor=r.use_compositing,sky_sha256=SKY_HASH if args.sky else None,
                   seed=c.seed,samples=c.samples,adaptive_threshold=c.adaptive_threshold,
                   bounces=c.max_bounces,transparent=c.transparent_max_bounces,
                   mesh_objects=sum(o.type=='MESH' and not o.hide_render for o in sc.objects),
                   views=[])
    vs = sc.view_settings
    for frame,title,rows in CASES:
        if frame not in args.frames:
            continue
        start = time.monotonic()
        cam = markers[frame].camera
        sc.frame_set(frame)
        sc.camera = cam
        bpy.context.view_layer.update()
        if args.sky:
            vs.exposure = EV[frame]
        audit(sc,cam,rows)
        out = args.out/(str(frame)+'.png')
        require(not out.exists(),'Refusing to overwrite '+out.name)
        r.filepath = str(out)
        print('RENDER',frame,title,'EV',vs.exposure,flush=True)
        bpy.ops.render.render(write_still=True,scene=sc.name)
        audit(sc,cam,rows)
        require(out.stat().st_size>1024,'Empty render')
        view = dict(frame=frame,title=title,sha256=digest(out),lens=cam.data.lens,
                    sensor_width=cam.data.sensor_width,fit=cam.data.sensor_fit,
                    matrix=[list(q) for q in cam.matrix_world],ev=vs.exposure,
                    view=vs.view_transform,look=vs.look,gamma=vs.gamma,
                    elapsed=round(time.monotonic()-start,3))
        session['views'].append(view)
        (args.out/'camera.json').write_text(json.dumps(session,ensure_ascii=False,indent=2)+'\n','utf8')
        print('OK',frame,view['elapsed'],flush=True)
    r.use_persistent_data = False


if __name__=='__main__':
    args = options()
    args.source = args.source.resolve()
    args.out = args.out.resolve()
    if args.sky:
        args.sky = args.sky.resolve()
    args.out.mkdir(parents=True,exist_ok=True)
    require(not (args.out/'camera.json').exists(),'Use a fresh output directory')
    bpy.ops.wm.open_mainfile(filepath=str(args.source),load_ui=False,use_scripts=False)
    bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    render(activate('31'),args)
