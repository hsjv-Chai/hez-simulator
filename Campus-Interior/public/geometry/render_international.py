# SPDX-License-Identifier: GPL-3.0-or-later
"""Exterior review cameras in 31. Render only in memory, never save lighting into the project."""
from pathlib import Path
import argparse
import sys
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from kit import activate,d
from international import VIEWS


def daylight(sc,width,samples,gpu=False):
    for ob in sc.objects:
        if ob.type=='LIGHT':
            ob.hide_render=True
    sc.world=world=d.worlds.new('International · 冬日薄云')
    if not world.node_tree:
        world.use_nodes=True
    t=world.node_tree
    def node(kind,x,y):
        out=t.nodes.new('ShaderNode'+kind)
        out.location=x,y
        return out
    geo=node('TexCoord',-1090,0)
    sep=node('SeparateXYZ',-880,180)
    vec=node('VectorMath',-902,-33)
    vec.operation='MULTIPLY'
    vec.inputs[1].default_value=(1.4,1.,4.65)
    clouds=node('TexNoise',-654,-92)
    clouds.inputs['Scale'].default_value=3.22
    clouds.inputs['Detail'].default_value=5.072
    clouds.inputs['Roughness'].default_value=.575
    sky=node('ValToRGB',-501,238)
    lo,hi=sky.color_ramp.elements
    lo.position=.018
    hi.position=.73
    lo.color=(2.345,2.461,2.616,1)
    hi.color=(.479,.824,1.264,1)
    opacity=node('ValToRGB',-442,-167)
    for el,a,v in zip(opacity.color_ramp.elements,(.381,.685),(.036,.771)):
        el.position=a
        el.color=(v,v,v,1.)
    haze=node('MixRGB',-92,147)
    haze.inputs[2].default_value=(2.107,2.226,2.377,1.)
    bg=t.nodes.get('Background')
    bg.inputs[1].default_value=1.18
    for a,b in ((geo.outputs['Generated'],sep.inputs[0]),(geo.outputs['Generated'],vec.inputs[0]),
                (vec.outputs[0],clouds.inputs['Vector']),(clouds.outputs['Fac'],opacity.inputs[0]),
                (sep.outputs['Z'],sky.inputs[0]),(opacity.outputs[0],haze.inputs[0]),
                (sky.outputs[0],haze.inputs[1]),(haze.outputs[0],bg.inputs[0])):
        t.links.new(a,b)

    def light(label,p,q,energy,size,colour=(1.,.95,.879),height=0.):
        data=d.lights.new(label,'AREA' if height else 'SUN')
        ob=d.objects.new(label,data)
        sc.collection.objects.link(ob)
        ob.location=p
        ob.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
        data.color=colour
        data.energy=energy
        if height:
            data.shape='RECTANGLE'
            data.size=size
            data.size_y=height
            data.specular_factor=0.
            ob.visible_glossy=False
        else:
            data.angle=size
        return ob

    sun=light('东南薄日',(6.79,-9.515,11.3),(0,0,0),2.326,.156,(1.,.898,.728))
    # Broad softboxes represent off-camera bounce in the covered parts of the courts.
    light('红檐窗侧',(-176.412,64.433,5.607),(-176.603,64.14,3.13),118,5.73,height=3.14)
    light('北门内侧',(-174.339,91.132,2.201),(-174.338,92.33,.211),54,3.78,height=1.58)
    light('雨棚下漫射',(-159.047,160.554,3.523),(-159.059,154.312,.983),203,9.015,height=4.18)
    light('砂池天光',(-169.197,162.049,2.604),(-169.144,155.38,1.345),532,8.852,(.932,.976,1.),4.44)
    light('竹林天光',(-178.551,77.047,11.312),(-177.615,76.69,.23),712,6.311,(.828,.901,1.),14.8)
    light('弧梯栏边',(-180.885,80.374,3.861),(-177.118,80.232,1.4),169,5.514,(.925,.953,1.),2.07)
    light('竹院平台反射',(-185.279,75.577,9.384),(-185.271,73.47,2.71),376,4.642,height=14.7)
    light('北角窗下',(-178.673,88.667,9.759),(-175.712,89.27,2.459),438,8.867,height=5.55)
    light('球场桥下',(-157.465,124.131,2.535),(-157.1,124.124,.25),213,2.57,height=21.552)
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=.243
    sc.view_settings.gamma=1.
    r=sc.render
    r.engine='CYCLES'
    r.use_compositing=r.use_sequencer=False
    r.use_persistent_data=True
    r.resolution_x,r.resolution_y=width,round(width*9/16)
    r.resolution_percentage=100
    r.pixel_aspect_x=r.pixel_aspect_y=1.
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='8'
    r.film_transparent=False
    r.use_motion_blur=False
    r.use_border=False
    c=sc.cycles
    c.device='GPU' if gpu else 'CPU'
    c.samples=samples
    c.use_denoising=True
    c.use_adaptive_sampling=True
    c.adaptive_min_samples=min(8,samples)
    c.adaptive_threshold=.022
    c.max_bounces=7
    c.transparent_max_bounces=14
    c.sample_clamp_indirect=5.
    return sun


def frame(sc,i):
    sc.frame_set(i)
    mark=next(m for m in sc.timeline_markers if m.frame==i and m.camera)
    if not mark.camera.name.startswith('J13·国际部·'):
        raise ValueError('Wrong international camera')
    sc.camera=mark.camera
    sc.view_settings.exposure={1511:.389,1521:.419,1531:.756,1541:.713,1551:1.145,
                               1561:1.15,1571:.801,1581:1.18,1591:.679,1601:.548,1611:.479,
                               1621:.806,1631:.696,1641:.513,1651:.516,1691:.819,
                               1701:.754,1711:.609,1721:.796,1741:.583,
                               1751:.64,1761:.58,1771:.599,1781:1.073}.get(i,.26)
    bpy.context.view_layer.update()


def render(args):
    source=args.input.resolve(strict=True)
    frames=args.frames or list(VIEWS)
    if len(set(frames))!=len(frames) or set(frames)-VIEWS.keys():
        raise ValueError('Select distinct frames from the international camera index')
    if not 192<=args.width<=8192 or not 1<=args.samples<=4096:
        raise ValueError('Check render settings')
    args.output.mkdir(parents=True,exist_ok=True)
    files={i:(args.output/(str(i)+'-'+VIEWS[i][0]+'.png')).resolve() for i in frames}
    for filename in files.values():
        if filename.exists():
            raise FileExistsError(filename)
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    if args.device!='CPU':
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type=args.device
        prefs.refresh_devices()
        for dev in prefs.devices:
            dev.use=dev.type==args.device
        if not any(dev.use for dev in prefs.devices):
            raise RuntimeError('Requested device unavailable')
    sc=activate('31')
    if 'HZ2_国际部' not in sc:
        raise ValueError('Open the rebuilt international campus model')
    daylight(sc,args.width,args.samples,args.device!='CPU')
    try:
        for i in frames:
            frame(sc,i)
            sc.render.filepath=str(files[i])
            bpy.ops.render.render(write_still=True,scene=sc.name)
            print('SAVED',files[i].name,flush=True)
    finally:
        sc.render.use_persistent_data=False


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('input',type=Path)
    ap.add_argument('output',type=Path)
    ap.add_argument('frames',nargs='*',type=int)
    ap.add_argument('--width',type=int,default=2560)
    ap.add_argument('--samples',type=int,default=36)
    ap.add_argument('--device',default='CPU')
    render(ap.parse_args(sys.argv[sys.argv.index('--')+1:]))
