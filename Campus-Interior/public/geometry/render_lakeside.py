# SPDX-License-Identifier: GPL-3.0-or-later
"""Optional offline stills from the saved cameras in 31. The source is never saved.

blender --background --factory-startup --disable-autoexec --offline-mode --python-exit-code 1 \\
  --python geometry/render_lakeside.py -- campus.blend plates 1011 1024 1071 1106
"""
from pathlib import Path
import argparse
import sys
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))

from kit import activate, d
from lake_details import _Arc, _DECK
from lakeside import TAG, VIEWS


def daylight(sc):
    world = d.worlds.new('Lakeside daylight')
    sc.world = world
    if not world.node_tree:
        world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (.736,.852,1.0,1.)
    bg.inputs[1].default_value = .96
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.view_settings.exposure = .345

    def lamp(origin,target,power=100,sz=1,sy=None,col=(1.,.89,.72),typ='AREA'):
        li=d.lights.new('light rig',typ)
        ob=d.objects.new('light rig',li)
        sc.collection.objects.link(ob)
        ob.location=Vector(origin)
        ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
        li.energy=power;li.color=col
        if typ=='AREA':
            li.shape='RECTANGLE'
            li.size=sz;li.size_y=sy or sz
        if typ=='SUN':li.angle=sz
        return ob
    lamp((-4,-8,12),(0,0,0),2.45,.215,typ='SUN',col=(1,.889,.761))
    arc=_Arc(d.objects[_DECK])
    for dist in range(2,42,5):
        lamp(arc.pos(dist,-2.06,3.92),arc.pos(dist,-2.52,1.77),68,2.94,1.92,(1,.943,.864))
    lamp((-42.28,116.835,3.792),(-39.845,117.312,2.456),95,3.83,1.74)
    lamp((-75.495,140.842,3.91),(-75.59,142.762,2.49),106,3.88,1.53)
    lamp((-95.98,143.09,5.239),(-100,139.42,2.7),368,5.643,4.346,col=(1,.928,.847))
    lamp((-99.157,143.952,4.73),(-102.44,144.177,2.877),163,3.04,2.69,col=(1,.928,.847))
    for x in (-82,-87.4,-92.8,-98.2):
        lamp((x,146.94,3.991),(x,146.94,1.543),70,3.18,1.5)
    lamp((-44.784,111.68,6.34),(-43.849,110.236,.452),593,6.741,7.222,col=(.961,.977,1.))
    lamp((-41.679,105.662,3.421),(-38.769,105.714,2.121),173,3.134,6.652,col=(1.,.927,.786))


def run(args):
    if not 192<=args.width<=8192 or not 1<=args.samples<=2048:
        raise ValueError('Check width and samples')
    keys={i:TAG+'视角·'+label for i,label,*_ in VIEWS}
    requested=args.frames or list(keys)
    files={i:args.out/(str(i)+'.png') for i in requested}
    if len(files)!=len(requested) or not set(files)<=keys.keys():
        raise ValueError('Use distinct frame numbers from VIEWS')
    for path in files.values():
        if path.exists():
            raise FileExistsError(path)
    args.out.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(args.source.resolve(strict=True)),
                             load_ui=False,use_scripts=False)
    sc=activate('31')
    r=sc.render
    r.engine='CYCLES'
    if args.device=='CPU':
        sc.cycles.device='CPU'
    else:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type=args.device
        prefs.refresh_devices()
        for dev in prefs.devices:
            dev.use=dev.type==args.device
        if not any(v.use for v in prefs.devices):
            raise RuntimeError('Requested device unavailable. Omit --device for CPU.')
        sc.cycles.device='GPU'
    r.resolution_percentage=100
    r.resolution_x=args.width
    r.resolution_y=round(args.width*2/3)
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='8'
    r.film_transparent=False
    r.use_compositing=False
    r.use_sequencer=False
    r.use_persistent_data=True
    sc.cycles.samples=args.samples
    sc.cycles.use_denoising=True
    sc.cycles.use_adaptive_sampling=True
    sc.cycles.adaptive_threshold=.021
    sc.cycles.adaptive_min_samples=min(6,args.samples)
    sc.cycles.max_bounces=6
    sc.cycles.transparent_max_bounces=12
    sc.cycles.sample_clamp_indirect=6
    if not args.full:
        # Skip distant high-poly planting and indoor seats only for preview.
        for ob in list(sc.objects):
            if ob.type!='MESH' or ob.hide_render or len(ob.data.vertices)<3000:
                continue
            x,y,z=zip(*(ob.matrix_world@Vector(p) for p in ob.bound_box))
            if (max(x)<-126 or min(x)>-12 or min(y)>165 or max(y)<64 or min(z)>29
                    or ob.name.startswith(('29 排 ','29 背楞','29 扶手'))):
                ob.hide_render=True
    daylight(sc)
    for frame,path in files.items():
        sc.frame_set(frame)
        if not sc.camera or sc.camera.name!=keys[frame]:
            raise ValueError(('Unexpected saved camera',frame))
        r.filepath=str(path.resolve())
        bpy.context.view_layer.update()
        print('VIEW',frame,sc.camera.name,flush=True)
        bpy.ops.render.render(write_still=True,scene=sc.name)
        if not path.is_file() or path.stat().st_size<1024:
            raise ValueError(path)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('frames',type=int,nargs='*')
    p.add_argument('--width',type=int,default=1440)
    p.add_argument('--samples',type=int,default=32)
    p.add_argument('--full',action='store_true',help='Keep all distant detail')
    p.add_argument('--device',choices=('CPU','OPTIX','CUDA','METAL','HIP','ONEAPI'),default='CPU')
    run(p.parse_args(sys.argv[sys.argv.index('--')+1:]))
