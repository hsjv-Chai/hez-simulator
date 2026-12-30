# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline 4:3 study prints. The light rig exists in memory only.

blender --background --factory-startup --disable-autoexec --offline-mode \
  --python-exit-code 1 --python geometry/render_porches.py -- campus.blend ports 53-1 54-1
"""
from pathlib import Path
import argparse
import sys
from mathutils import Vector
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from kit import activate,d
from porch import VIEWS


def daylight(sc):
    sc.world=world=d.worlds.new('Entrance daylight')
    if not world.node_tree:
        world.use_nodes=True
    bg=world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.741,.841,.979,1.)
    bg.inputs[1].default_value=.808
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=.214

    def light(kind,xyz,target,energy,color,width,height=1):
        data=d.lights.new('Reference light',kind)
        ob=d.objects.new('Reference light',data)
        sc.collection.objects.link(ob)
        ob.location=Vector(xyz)
        ob.rotation_euler=(Vector(target)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
        data.energy=energy
        data.color=color
        if kind=='SUN':
            data.angle=width
        else:
            data.shape='RECTANGLE'
            data.size=width
            data.size_y=height
    light('SUN',(-7.9,-5.11,10.8),(0,0,0),1.461,(1.,.938,.813),.118)
    light('AREA',(-.52,-4.9,3.845),(0,0,1.552),191,(1.,.963,.902),8.28,2.82)
    if sc.name.startswith('53'):
        for x in (-2.066,1.738):
            light('AREA',(x,-.858,4.006),(x,-.621,1.63),54.,(1.,.895,.736),1.86,.949)


def render(args):
    keys={k+'-'+str(v[0]):(k,v[0]) for k,items in VIEWS.items() for v in items}
    ids=args.frames or list(keys)
    if len(ids)!=len(set(ids)) or set(ids)-keys.keys():
        raise ValueError('Use distinct scene-frame keys')
    if not 192<=args.width<=8192 or not 1<=args.samples<=2048:
        raise ValueError('Check resolution or sample count')
    out=args.directory
    out.mkdir(exist_ok=True,parents=True)
    for key in ids:
        if (out/(key+'.png')).exists():
            raise FileExistsError(key)
    bpy.ops.wm.open_mainfile(filepath=str(args.source.resolve(strict=True)),
                             load_ui=False,use_scripts=False)
    if args.device!='CPU':
        gpu=bpy.context.preferences.addons['cycles'].preferences
        gpu.compute_device_type=args.device
        gpu.refresh_devices()
        for dev in gpu.devices:
            dev.use=dev.type==args.device
        if not any(dev.use for dev in gpu.devices):
            raise RuntimeError('Requested device unavailable, use CPU')
    for sid in VIEWS:
        selected=[k for k in ids if keys[k][0]==sid]
        if not selected:
            continue
        sc=activate(sid)
        daylight(sc)
        render=sc.render
        render.engine='CYCLES'
        render.use_compositing=render.use_sequencer=False
        render.use_persistent_data=True
        render.resolution_x=args.width
        render.resolution_y=round(args.width*.75)
        render.resolution_percentage=100
        render.image_settings.file_format='PNG'
        render.image_settings.color_mode='RGB'
        render.image_settings.color_depth='8'
        render.film_transparent=False
        sc.cycles.device='GPU' if args.device!='CPU' else 'CPU'
        sc.cycles.samples=args.samples
        sc.cycles.use_denoising=True
        sc.cycles.use_adaptive_sampling=True
        sc.cycles.adaptive_min_samples=min(6,args.samples)
        sc.cycles.adaptive_threshold=.02
        sc.cycles.max_bounces=6
        sc.cycles.sample_clamp_indirect=5
        for key in selected:
            frame=keys[key][1]
            sc.frame_set(frame)
            marker=next(m for m in sc.timeline_markers if m.frame==frame)
            sc.camera=marker.camera
            render.filepath=str((out/(key+'.png')).resolve())
            print('VIEW',key,sc.camera.name,flush=True)
            bpy.ops.render.render(write_still=True,scene=sc.name)
        render.use_persistent_data=False


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('source',type=Path)
    parser.add_argument('directory',type=Path)
    parser.add_argument('frames',nargs='*')
    parser.add_argument('--width',type=int,default=1600)
    parser.add_argument('--samples',type=int,default=40)
    parser.add_argument('--device',default='CPU')
    render(parser.parse_args(sys.argv[sys.argv.index('--')+1:]))
