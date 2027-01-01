# SPDX-License-Identifier: GPL-3.0-or-later
"""Build an editable local work copy of either v1.2.0 file. No rendering.
Use Blender 5.3.1 in background mode. See README.md for arguments.
"""
from pathlib import Path
import sys,json,hashlib,os,uuid
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
SOURCES={
 'a7974abab171c3f9790fe474a519457fd141276f5bb7f507c707c082de58a909':'campus',
 '71a5b54a61e6f411fb618be6cbf199f644b9c6f77719a0e911f29a30a4a7a677':'rooms'
}
VERSION='BJ-GEO-1.2.0-r16.2'


def version(full):
    # The exterior patch leaves the interior-only project on its previous revision.
    return VERSION+'-ib1' if full else VERSION

def sha(path):
    digest=hashlib.sha256()
    with path.open('rb')as f:
        for block in iter(lambda:f.read(4194304),b''):digest.update(block)
    return digest.hexdigest()

def frame(full):
    from kit import d,activate,scene
    initial=activate('31' if full else '24')
    initial.frame_set(156 if full else 41)
    T=Vector((29.,104.,1.))if full else Vector((-3.38,87.38,6.21))
    origin=Vector((295.,-224.,308.))if full else Vector((4.32,86.22,6.16))
    # Show the new interior on open without modifying the campus render format.
    for area in bpy.context.window.screen.areas:
        if area.type!='VIEW_3D':continue
        space=area.spaces.active
        space.shading.type='SOLID'
        space.shading.color_type='MATERIAL'
        space.shading.light='STUDIO'
        space.shading.show_shadows=False
        space.overlay.show_overlays=False
        space.overlay.show_relationship_lines=False
        space.overlay.show_extras=False
        space.overlay.show_floor=False
        space.overlay.show_axis_x=False
        space.overlay.show_axis_y=False
        space.clip_start=.029
        space.clip_end=2500
        space.lens=34 if full else 28
        region=space.region_3d
        region.view_perspective='CAMERA'
        region.view_rotation=(T-origin).to_track_quat('-Z','Y')
        region.view_distance=(origin-T).length
        region.view_location=T
        space.camera=initial.camera
        region.view_camera_zoom=0. if full else 2.
        if full:
            region.view_rotation=initial.camera.matrix_world.to_quaternion()
            region.view_distance=14.
            region.view_location=initial.camera.matrix_world@Vector((0.,0.,-14.))
    for s in d.scenes:
        # Newly copied reference scenes can have zero users in background Blender.
        # Explicit retention is required so they survive save, close and reopen.
        if s.name.startswith(('35 ','37 ','38 ','39 ','40 ','41 ','42 ','43 ','44 ','45 ','46 ','47 ','48 ','49 ','50 ','51 ','52 ','53 ','54 ')):s.use_fake_user=True
        s['HZ2_版本']=version(full)
    for n in ('24','25','27','32','37'):
        scene(n)['HZ2_基线']='由 v1.2.0 原件生成的工作副本。实拍校正和尺寸估计请分别核查。'
    for obj in list(bpy.context.selected_objects):obj.select_set(False)
    bpy.context.view_layer.objects.active=None
    bpy.context.view_layer.update()

def run(src,out):
    src=src.resolve(strict=True);out=out.resolve()
    if out.suffix.lower()!='.blend' or out==src:raise ValueError('A new .blend path is required')
    report=out.with_suffix('.geometry.json')
    if out.exists() or report.exists():raise FileExistsError('Choose a fresh output name')
    fingerprint=sha(src)
    if fingerprint not in SOURCES:raise ValueError('Expected an unmodified v1.2.0 campus or room library')
    expected=SOURCES[fingerprint]
    full=expected=='campus'
    out.parent.mkdir(exist_ok=True,parents=True)
    prefs=bpy.context.preferences.filepaths
    prefs.file_preview_type='NONE'
    prefs.save_version=0
    prefs.use_auto_save_temporary_files=False
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=True,use_scripts=False)
    if any(t.use_module for t in bpy.data.texts):raise RuntimeError('Unexpected registered text')
    import compose
    result=compose.combine(full)
    frame(full)
    # Drop unreferenced release-only meshes and lights after retaining live scenes.
    bpy.data.orphans_purge(do_recursive=True)
    if full:
        # Grow on the edited silhouettes, after the bridge, roof and stair edits.
        import arbor
        result['trees']=arbor.apply()
        import summit_crown
        result['summit_crown']=summit_crown.apply()
        import gallery_hedge,gallery_detail,gallery_spur
        gallery_spur.bind()
        detail=result['lakeside']['detail']
        detail['atlas']=gallery_hedge.bind()
        detail['checks']=gallery_detail.verify()
        bpy.data.orphans_purge(do_recursive=True)
    import badminton_section
    badminton_section.check_clean()
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    if bpy.data.libraries:raise RuntimeError('New external library')
    assert len(bpy.data.scenes)==(52 if full else 23)
    assert not result['metric_uv']['skipped_noneditable']
    temp=out.with_name('.'+out.stem+'.'+uuid.uuid4().hex+'.blend')
    if temp.exists():raise FileExistsError(temp)
    result.update(format=version(full),source_sha256=fingerprint,type=expected,blender=bpy.app.version_string,
                  scenes={s.name:len(s.objects)for s in bpy.data.scenes})
    status=bpy.ops.wm.save_as_mainfile(filepath=str(temp),check_existing=False,
                                     compress=True,relative_remap=False,copy=True)
    if 'FINISHED' not in status or temp.stat().st_size<1000000:raise RuntimeError(status)
    if sha(src)!=fingerprint:raise RuntimeError('Input changed during build')
    result['sha256']=sha(temp);result['bytes']=temp.stat().st_size
    data=json.dumps(result,ensure_ascii=False,indent=2,default=str,allow_nan=False)+'\n'
    if out.exists() or report.exists():raise FileExistsError(out)
    temp.rename(out)
    with report.open('x',encoding='utf-8')as f:f.write(data)
    print('SAVED',expected,out.name,result['bytes'],result['sha256'],flush=True)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if len(args)!=2:raise ValueError('Use -- SOURCE.blend OUTPUT.blend')
    run(Path(args[0]),Path(args[1]))
