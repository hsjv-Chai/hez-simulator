# SPDX-License-Identifier: GPL-3.0-or-later
"""Optional offline Cycles plates from a *saved* gallery model. Leaves the .blend unchanged.

blender --background --factory-startup --disable-autoexec --offline-mode --python-exit-code 1 \
  --python geometry/render_gallery.py -- campus.blend plates 801 811 821 881 --device METAL
"""
from pathlib import Path
import argparse
import json
import sys
import bpy

SHOTS={
    801:('仲云楼·二层南廊',2.21),
    811:('希文楼·二层南廊',2.37),
    821:('仲云楼·首层与庭院',2.46),
    831:('希文楼·首层廊口',2.5),
    841:('仲云楼·三层花栏与挂伞',2.12),
    851:('希文楼·三层走廊',2.05),
    861:('仲云楼·四层窗槛',2.02),
    871:('希文楼·四层走廊',2.04),
    881:('希文楼·铁花与砖柱',2.40),
    891:('仲云楼·教室门窗',1.29),
}
def run(args):
    src=args.source.resolve(strict=True)
    report=json.loads(src.with_suffix('.geometry.json').read_text(encoding='utf8'))
    if not report.get('photo_gallery'):raise ValueError('Missing gallery build report')
    if not 1<=args.samples<=2048 or not 192<=args.width<=8192:raise ValueError('Invalid output size')
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    campus=report['type']=='campus'
    key='31 ' if campus else '25 '
    s=next(s for s in bpy.data.scenes if s.name.startswith(key))
    bpy.context.window.scene=s
    r=s.render
    r.engine='CYCLES'
    if args.device=='METAL':
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='METAL'
        prefs.refresh_devices()
        for device in prefs.devices:device.use=device.type=='METAL'
        if not any(d.use and d.type=='METAL' for d in prefs.devices):
            raise RuntimeError('Metal unavailable. Render without --device METAL for CPU.')
        print('DEVICE',[d.name for d in prefs.devices if d.use],flush=True)
        s.cycles.device='GPU'
    else:s.cycles.device='CPU'
    cy=s.cycles
    cy.samples=args.samples
    cy.seed=253
    cy.use_denoising=True
    cy.denoiser='OPENIMAGEDENOISE'
    cy.max_bounces=7
    cy.diffuse_bounces=4
    cy.glossy_bounces=3
    cy.transparent_max_bounces=10
    cy.sample_clamp_indirect=5
    cy.use_adaptive_sampling=True
    cy.adaptive_threshold=.022
    cy.adaptive_min_samples=min(6,args.samples)
    r.compositor_device='CPU'
    r.resolution_percentage=100
    r.pixel_aspect_x=r.pixel_aspect_y=1
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='8'
    r.use_border=r.film_transparent=r.use_stamp=False
    r.use_persistent_data=True
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    # A soft sky and lower classroom lights avoid clipping the adjacent teaching room.
    for o in s.objects:
        if o.type!='LIGHT':continue
        if o.data.type=='SUN':
            o.data.energy=.78
            o.data.angle=1.12
        elif o.name.startswith('24 南廊反射'):o.data.energy=14
        elif o.name.startswith('24 双管灯'):o.data.energy=36
        elif o.name.startswith('24 窗边'):o.data.energy=42
    if s.world and s.world.node_tree:
        for n in s.world.node_tree.nodes:
            if n.type=='BACKGROUND':n.inputs['Strength'].default_value=1.68
            if n.type=='VALTORGB':
                for e in n.color_ramp.elements:
                    a,b,c,d=e.color
                    e.color=(a*.72+c*.27,b*.82+c*.19,c*.947,d)
    args.out.mkdir(parents=True,exist_ok=True)
    for key in args.frames:
        label,ev=SHOTS[key]
        frame=key if campus else key-760
        s.frame_set(frame)
        marker=next(m for m in s.timeline_markers if m.frame==frame and m.camera)
        if not marker.camera.name.startswith('J6·视角·'):raise ValueError(marker.name)
        s.camera=marker.camera
        s.view_settings.exposure=ev+args.ev if campus else 1.24+args.ev
        portrait=key<881
        r.resolution_x=args.width if portrait else round(args.width*16/9)
        r.resolution_y=round(args.width*16/9) if portrait else round(r.resolution_x*.625)
        target=args.out/(str(frame)+'-'+label+'.png')
        if target.exists():raise FileExistsError(target)
        r.filepath=str(target.resolve())
        bpy.context.view_layer.update()
        print('RENDER',target,r.resolution_x,r.resolution_y,marker.camera.name,flush=True)
        bpy.ops.render.render(write_still=True,scene=s.name)
        if not target.is_file() or target.stat().st_size<4096:raise ValueError(target)
        print('DONE',target,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('frames',type=int,choices=SHOTS,nargs='+')
    p.add_argument('--width',type=int,default=1728,help='Width of the portrait views in pixels')
    p.add_argument('--device',choices=('CPU','METAL'),default='CPU')
    p.add_argument('--samples',type=int,default=32)
    p.add_argument('--ev',type=float,default=0.)
    run(p.parse_args(sys.argv[sys.argv.index('--')+1:]))
