# SPDX-License-Identifier: GPL-3.0-or-later
"""Render a selected study without changing the saved file or the campus lighting."""
import argparse
from pathlib import Path
import sys
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from kit import activate
from render_international import daylight


def render(src,dest,number,frames,width=2560,samples=20,device='CPU',exposure=None):
    if width<16 or samples<1:
        raise ValueError('Use a positive sample count and an image width of at least 16 pixels')
    bpy.ops.wm.open_mainfile(filepath=str(src.resolve(strict=True)),load_ui=False,use_scripts=False)
    if device!='CPU':
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type=device
        prefs.refresh_devices()
        for dev in prefs.devices:
            dev.use=dev.type==device
        if not any(dev.use for dev in prefs.devices):
            raise RuntimeError('Requested accelerator unavailable')
    if number!='31' and not any(sc.name.startswith(number+'  国际部') for sc in bpy.data.scenes):
        raise ValueError('International rooms use 60–62 in r17-ib2, 55–57 in r16.2-ib2')
    sc=activate(number)
    daylight(sc,width,samples,device!='CPU')
    for ob in sc.objects:
        if ob.type=='LIGHT' and ob.name.startswith('J14·'):
            ob.hide_render=False
            ob.visible_glossy=False
    dest.mkdir(parents=True,exist_ok=True)
    markers={m.frame:m for m in sc.timeline_markers if m.camera and m.camera.name.startswith('J14·')}
    frames=frames or sorted(markers)
    if not frames or len(set(frames))!=len(frames) or set(frames)-markers.keys():
        raise ValueError('Choose distinct frames from the international interior camera index')
    outputs={k:dest/f'{number}-{k:03d}-{markers[k].name}.png' for k in frames}
    for out in outputs.values():
        if out.exists() or out.is_symlink():
            raise FileExistsError(out)
    for frame in frames:
        mark=markers[frame]
        sc.frame_set(frame)
        sc.camera=mark.camera
        sc.view_settings.exposure=exposure if exposure is not None else mark.camera.get('曝光',1.08)
        bpy.context.view_layer.update()
        sc.render.filepath=str(outputs[frame])
        bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('src',type=Path)
    parser.add_argument('dest',type=Path)
    parser.add_argument('number',choices=('60','61','62','31','55','56','57'))
    parser.add_argument('frames',type=int,nargs='*')
    parser.add_argument('--width',type=int,default=2560)
    parser.add_argument('--samples',type=int,default=20)
    parser.add_argument('--device',default='CPU')
    parser.add_argument('--exposure',type=float)
    render(**vars(parser.parse_args(sys.argv[sys.argv.index('--')+1:])))
