# SPDX-License-Identifier: GPL-3.0-or-later
"""Render the same 16:9 views on the current and earlier campus builds.

Blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1
-P render_summit.py -- campus.blend OUT --device OPTIX --sky FILE.exr
Optional --probe adds the same camera-centred inspection light on both builds.
Use --refine --samples 256 for dark interiors. No exposure or lighting change.
The sky is Kloofendal Overcast Pure Sky (2k EXR). No reference photographs,
network, camera backplates or compositing. The source is never saved.
"""
import argparse, json, math, sys, time
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_lake_pilot import overcast, digest, SKY_HASH
from kit import activate
from survey_parts import require
from summit_shell import M
from summit_views import VIEWS
from summit_parts import KEY, F4, BASE, TOP, MID1, MID2, Y0, UP, GO, X0

# Fixed-height visits on the walking line. Direction is in tower axes.
# These positions are independent of the perspective cameras and lens fits.
PANOS=(
    ('p01','临窗长廊',(-15.452,1.679,F4+1.61),(1.,-.136),4.08),
    ('p02','四层转角',(-3.698,1.489,F4+1.61),(1.,-.18),3.79),
    ('p03','梯下休息区',(.517,1.678,F4+1.59),(-.479,-.877),3.23),
    ('p04','第一折平台',(2.071,-2.196,MID1+1.61),(-1.,.215),3.48),
    ('p05','窗前平台',(-2.211,-2.202,MID2+1.61),(.562,.915),3.56),
    ('p05b','折回看梯下',(-2.236,-.423,17.606),(.719,-.695),3.11),
    ('p06','木栏尽头',(-2.291,.992,BASE+1.61),(.899,.374),4.29),
    ('p07','两级石阶与铁门',(-2.238,1.852,BASE+1.61),(-.076,1.),3.52),
    ('p07b','门边回看',(-2.104,2.389,BASE+1.58),(.983,.182),3.26),
    ('p08','钢梯中段',(X0+6.5*GO,Y0,BASE+7*UP+1.6),(1.,-.02),4.415),
    ('p09','上层临窗',(1.764,.163,TOP+1.608),(-1.,-.034),1.54),
    ('p10','回看护网',(-1.364,-.423,TOP+1.61),(.753,.645),1.927),
)
FOOTAGE=[str(r[0]) for r in VIEWS]
INSPECT_GAIN=38.
SKY_MULTIPLIER=(1.023,.991,1.039,1.)

def options():
    p=argparse.ArgumentParser()
    p.add_argument('source',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--sky',type=Path,required=True)
    p.add_argument('--device',choices=['CPU','OPTIX','CUDA','HIP','METAL','ONEAPI'],default='CPU')
    p.add_argument('--width',type=int,default=3840)
    p.add_argument('--samples',type=int,default=96)
    p.add_argument('--ids',nargs='+')
    p.add_argument('--refine',action='store_true',help='Protect dark recesses from premature convergence')
    g=p.add_mutually_exclusive_group()
    g.add_argument('--probe',action='store_true')
    g.add_argument('--pano',action='store_true')
    p.add_argument('--resume',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    for k in ('source','out','sky'):
        setattr(args,k,getattr(args,k).resolve())
    ids=[r[0] for r in PANOS] if args.pano else FOOTAGE
    args.ids=args.ids or ids
    require(args.width>0 and args.width%16==0 and args.samples>0 and
            len(set(args.ids))==len(args.ids) and set(args.ids)<=set(ids),'Invalid settings')
    args.out.mkdir(parents=True,exist_ok=True)
    return args

def pose(c,r):
    return M@Matrix.Translation(c)@Matrix(r).transposed().to_4x4()@Matrix.Diagonal((1,-1,-1,1))

def setup(sc,args):
    overcast(sc,args.sky)
    next(n for n in sc.world.node_tree.nodes if n.type=='MIX_RGB').inputs[2].default_value=SKY_MULTIPLIER
    r,c=sc.render,sc.cycles
    r.engine='CYCLES'
    if args.device!='CPU':
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type=args.device
        prefs.refresh_devices()
        for dev in prefs.devices:
            dev.use=dev.type==args.device
        require(any(dev.use for dev in prefs.devices),'Device unavailable')
    c.device='CPU' if args.device=='CPU' else 'GPU'
    r.use_persistent_data=args.width<=4096
    r.use_border=r.use_simplify=r.use_compositing=r.use_sequencer=False
    r.film_transparent=False
    r.pixel_aspect_x=r.pixel_aspect_y=1.
    r.resolution_percentage=100
    r.resolution_x,r.resolution_y=args.width,args.width//2 if args.pano else args.width*9//16
    r.image_settings.file_format='JPEG'
    r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='8'
    r.image_settings.quality=98
    c.seed=113
    c.use_animated_seed=False
    c.use_denoising=c.use_adaptive_sampling=True
    c.denoiser='OPENIMAGEDENOISE'
    c.samples=args.samples
    c.adaptive_threshold=.012 if not args.pano else .016
    c.adaptive_min_samples=min(12,args.samples)
    if args.refine:
        # High exposure on the landings can reveal missing indirect paths.
        # Use a minimum before adaptive sampling may discard dark pixels.
        c.adaptive_threshold=.007 if args.pano else .005
        c.adaptive_min_samples=min(72 if args.pano else 96,args.samples)
    c.max_bounces,c.transparent_max_bounces=8,20
    c.diffuse_bounces=4
    c.caustics_reflective=c.caustics_refractive=False
    c.sample_clamp_indirect=5.
    if hasattr(c,'use_auto_tile'):
        c.use_auto_tile=True
        c.tile_size=1536 if args.width>4096 else 2048
    # Link the surrounding buildings from the other scene in this file for
    # a consistent skyline. Street trees and props remain in their own scenes.
    block=bpy.data.collections.new('对照临时远景')
    sc.collection.children.link(block)
    exclude={'街树与道路绿带','六和路与支路','东信大道'}
    for ob in bpy.data.collections['12 周边环境'].all_objects:
        if ob.type=='MESH' and ob.name not in sc.objects and all(q.name not in exclude for q in ob.users_collection):
            block.objects.link(ob)
    gate=sc.objects.get(KEY+'出口活动网片')
    if gate:
        gate.data.shape_keys.key_blocks['放下'].value=0. if args.pano else 1.
    lamp=None
    if args.probe:
        lamp=bpy.data.objects.new('对照临时检视灯',bpy.data.lights.new('检视灯','POINT'))
        lamp.data.shadow_soft_size=.126
        sc.collection.objects.link(lamp)
    bpy.context.view_layer.update()
    meta=dict(blender=bpy.app.version_string,scene=sc.name,source_sha256=digest(args.source),
              sky_sha256=SKY_HASH,sky_multiplier=list(SKY_MULTIPLIER),engine=r.engine,
              device=args.device,dimensions=[r.resolution_x,r.resolution_y],samples=c.samples,
              threshold=c.adaptive_threshold,seed=c.seed,simplify=r.use_simplify,
              compositor=r.use_compositing,bounces=c.max_bounces,transparent=c.transparent_max_bounces,
              probe_gain=INSPECT_GAIN if lamp else 0.,panorama=args.pano,
              net='not present' if not gate else ('gathered' if args.pano else 'across'),
              context_meshes=sorted(q.name for q in block.objects),
              visible_meshes=sum(o.type=='MESH' and not o.hide_render for o in sc.objects))
    if args.refine:
        meta.update(min_samples=c.adaptive_min_samples,refine=True,
                    denoiser=c.denoiser,denoising_passes=c.denoising_input_passes)
    return meta,lamp

def camera(sc,pano):
    cam=bpy.data.objects.new('实拍复核',bpy.data.cameras.new('复核视角'))
    sc.collection.objects.link(cam)
    cam.data.sensor_width=36.
    cam.data.sensor_fit='HORIZONTAL'
    cam.data.clip_start=.015
    cam.data.clip_end=520.
    if pano:
        cam.data.type='PANO'
        cam.data.panorama_type='EQUIRECTANGULAR'
    # Marker switching is disabled only inside this disposable render process.
    for mm in sc.timeline_markers:
        mm.camera=cam
    sc.camera=cam
    return cam

def jobs(pano):
    if pano:
        for k,label,c,d,ev in PANOS:
            forward=Vector((*d,0.)).normalized()
            m=M@Matrix.Translation(c)@forward.to_track_quat('-Z','Y').to_matrix().to_4x4()
            yield k,label,m,None,ev,False
    else:
        for stamp,title,f,k,c,r,lens,ev in VIEWS:
            yield str(stamp),title,pose(c,r),lens,ev,stamp<140000

def audit(sc,cam,matrix,lens):
    require(sc.camera==cam and not cam.data.background_images and
            not cam.data.dof.use_dof and not cam.data.shift_x and not cam.data.shift_y,
            'Camera changed')
    require(max(abs(v) for row in (cam.matrix_world-matrix) for v in row)<.000025,'Pose changed')
    if lens is not None:
        require(abs(cam.data.lens-lens)<.00006 and abs(cam.data.sensor_width-36.)<.00001 and
                cam.data.sensor_fit=='HORIZONTAL','Lens changed')
    require(not sc.render.use_border and not sc.render.use_simplify and
            not sc.render.use_compositing and not sc.render.use_sequencer,'Render changed')

def render(args):
    bpy.ops.wm.open_mainfile(filepath=str(args.source),load_ui=False,use_scripts=False)
    bpy.context.preferences.filepaths.use_auto_save_temporary_files=False
    sc=activate('31')
    meta,lamp=setup(sc,args)
    log=args.out/'camera.json'
    views={}
    if log.exists():
        saved=json.loads(log.read_text('utf8'))
        require(args.resume and saved['settings']==meta,'Use a fresh output directory')
        views=saved['views']
    for key,row in views.items():
        require(digest(args.out/(key+'.jpg'))==row['sha256'],'Unexpected checksum '+key)
    # Check the saved summit cameras before temporarily overriding marker bindings.
    for stamp,title,f,k,c,r,lens,ev in VIEWS:
        ob=sc.objects.get(KEY+'视角·'+title)
        if ob and ob.get('V26 秒') is not None:
            require(max(abs(v)for row in ob.matrix_world-pose(c,r)for v in row)<.000025 and
                    abs(ob.data.lens-lens)<.00006 and
                    any(t.frame==k and t.camera==ob for t in sc.timeline_markers),
                    'Mismatch in embedded camera '+title)
    cam=camera(sc,args.pano)
    vs=sc.view_settings
    for key,label,matrix,lens,ev,low in jobs(args.pano):
        if key not in args.ids:
            continue
        then=time.monotonic()
        if lens:
            cam.data.lens=lens
        cam.matrix_world=matrix
        vs.exposure=ev
        indoor=low or args.pano and key<'p09'
        vs.look='AgX - Medium Low Contrast' if indoor else 'None'
        vs.gamma=1.087 if indoor else 1.
        if lamp:
            lamp.location=matrix.translation
            lamp.data.energy=INSPECT_GAIN*(2**-ev)
        bpy.context.view_layer.update()
        audit(sc,cam,matrix,lens)
        info=dict(label=label,ev=vs.exposure,transform=vs.view_transform,look=vs.look,
                  gamma=vs.gamma,lens_mm=cam.data.lens if lens else None,sensor_mm=cam.data.sensor_width,
                  matrix=[list(row)for row in cam.matrix_world],lamp_watts=lamp.data.energy if lamp else 0.)
        if key in views:
            require(all(views[key][k]==t for k,t in info.items()),'View has changed '+key)
            continue
        out=args.out/(key+'.jpg')
        require(not out.exists(),'Refusing to overwrite '+out.name)
        sc.render.filepath=str(out)
        print('START',key,label,ev,flush=True)
        bpy.ops.render.render(write_still=True,scene=sc.name)
        audit(sc,cam,matrix,lens)
        require(out.stat().st_size>1024,'Empty render')
        info.update(sha256=digest(out),bytes=out.stat().st_size,seconds=round(time.monotonic()-then,3))
        views[key]=info
        temp=log.with_suffix('.pending')
        temp.write_text(json.dumps(dict(settings=meta,views=views),ensure_ascii=False,indent=2)+'\n','utf8')
        temp.replace(log)
        print('OK',key,info['seconds'],flush=True)
    sc.render.use_persistent_data=False

if __name__=='__main__':
    render(options())
