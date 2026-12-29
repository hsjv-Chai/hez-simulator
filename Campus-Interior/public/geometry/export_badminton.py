# SPDX-License-Identifier: GPL-3.0-or-later
"""Make a small self-contained hall from a verified campus. No rendering.
The geometry, metric coordinates, movable rigs and five cameras stay in place.
"""
import json
from pathlib import Path
import sys
import tempfile
import bpy
import bmesh
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from build import sha, VERSION
from verify import fingerprint
import hall_current as hall
import badminton

NAME='31  羽毛球馆 · 原游泳馆'
OUTSIDE='窗外近景 · 可隐藏'
CAMERAS='场边与细节 · 156–160'


def hall_meshes():
    return [o for k in (hall.HULL,hall.INSIDE)
            for o in bpy.data.collections[k].all_objects if o.type=='MESH']


def surroundings(scene,source):
    """Only the nearby silhouettes and foreground visible through the hall glazing."""
    group=bpy.data.collections.new(OUTSIDE)
    scene.collection.children.link(group)
    names=['公寓东侧低翼','公寓围合与内庭.001','校园灯.007',
           '香樟.090','香樟.091','香樟.093','榉树.029','悬铃木.051',
           'J3·泳馆接缝·教师公寓外壳']
    names.extend('铝合金窗组.'+str(n) for n in range(1008,1033))
    for n in names:
        ob=source.objects[n]
        if ob.parent and ob.parent.name not in group.objects:
            group.objects.link(ob.parent)
        group.objects.link(ob)
    # Cut the existing paving to a local footprint. Work on new meshes only.
    for n in ('入口硬地与楼前小径','校园路 · 沥青与花岗石路缘','场地基底'):
        obj=source.objects[n]
        bm=bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        for p,normal in [((26,0,0),(-1,0,0)),((105,0,0),(1,0,0)),
                         ((0,174,0),(0,-1,0)),((0,247,0),(0,1,0))]:
            bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],
                                   plane_co=p,plane_no=normal,clear_outer=True,dist=.00001)
        me=bpy.data.meshes.new('窗外 · '+n)
        for mat in obj.data.materials:
            me.materials.append(mat)
        bm.to_mesh(me)
        bm.free()
        group.objects.link(bpy.data.objects.new(me.name,me))
    group['范围']='仅作窗外衬景。总平与周围各楼详见整校文件。'


def collect(source):
    scene=bpy.data.scenes.new(NAME)
    scene.unit_settings.system='METRIC'
    scene.world=source.world
    for key in (hall.HULL,hall.INSIDE):
        scene.collection.children.link(bpy.data.collections[key])
    surroundings(scene,source)
    cameras=bpy.data.collections.new(CAMERAS)
    scene.collection.children.link(cameras)
    for o in source.objects:
        if o.type=='LIGHT' and o.data.type=='SUN':
            scene.collection.objects.link(o)
    for marker in source.timeline_markers:
        if marker.camera and 156<=marker.frame<=160:
            cameras.objects.link(marker.camera)
            scene.timeline_markers.new(marker.name,frame=marker.frame).camera=marker.camera
    scene.frame_start=156
    scene.frame_end=160
    scene.camera=source.objects[hall.VIEW]
    scene.render.engine='CYCLES'
    scene.render.compositor_device='CPU'
    scene.cycles.device='CPU'
    scene.cycles.samples=24
    scene.cycles.use_denoising=True
    scene.cycles.denoiser='OPENIMAGEDENOISE'
    for k in ('max_bounces','diffuse_bounces','glossy_bounces','transmission_bounces',
              'transparent_max_bounces','sample_clamp_indirect'):
        setattr(scene.cycles,k,getattr(source.cycles,k))
    scene.render.resolution_x=1600
    scene.render.resolution_y=1200
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    for k in ('view_transform','look','exposure','gamma'):
        setattr(scene.view_settings,k,getattr(source.view_settings,k))
    for k in ('HZ2_版本','HZ2_选择','场馆沿革','羽馆_资料版本','HZ2_树形'):
        scene[k]=source[k]
    scene['快捷操作']='156 场边，157 窗墙，158 网架，159 屋顶，160 全景。小键盘 0 进出相机。'
    scene['陈设']=badminton.EVENT+' 可整组隐藏。移动球网请选同编号网带，黄柱与底座一起移动。'
    return scene


def frame(scene):
    bpy.context.window.scene=scene
    scene.frame_set(156)
    bpy.context.view_layer.update()
    for area in bpy.context.window.screen.areas:
        if area.type!='VIEW_3D':
            continue
        space=area.spaces.active
        space.shading.type='SOLID'
        space.shading.color_type='MATERIAL'
        space.shading.light='STUDIO'
        space.shading.show_shadows=False
        space.overlay.show_overlays=False
        space.overlay.show_relationship_lines=False
        space.overlay.show_extras=False
        space.clip_start=.018
        space.clip_end=600
        space.lens=34
        space.camera=scene.camera
        region=space.region_3d
        region.view_perspective='CAMERA'
        region.view_rotation=scene.camera.matrix_world.to_quaternion()
        region.view_distance=14.
        region.view_location=scene.camera.matrix_world@Vector((0.,0.,-14.))
        region.view_camera_zoom=2.
    for obj in list(bpy.context.selected_objects):
        obj.select_set(False)
    bpy.context.view_layer.objects.active=None


def readback(path,signature,trees):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=True,use_scripts=False)
    data=bpy.data
    scene=bpy.context.scene
    if (len(data.scenes)!=1 or scene.name!=NAME or scene.frame_current!=156
        or scene.camera.name!=hall.VIEW or data.libraries or data.texts
        or any(im.source=='FILE' and not im.packed_file for im in data.images)):
        raise ValueError('Standalone startup or dependency check failed')
    if fingerprint(hall_meshes())!=signature:
        raise ValueError('Hall geometry differs from the campus')
    result=badminton.verify(scene,{o.name:hall._tree(o) for o in hall_meshes()})
    import arbor_check
    result['trees']=arbor_check.verify(trees,standalone=True)
    result.update(hall_mesh_sha256=signature,hall_meshes=len(hall_meshes()),
                  hall_faces=sum(len(o.data.polygons) for o in hall_meshes()),
                  total_objects=len(scene.objects),format=VERSION,blender=bpy.app.version_string)
    return result


def run(src,out):
    src=src.resolve(strict=True)
    out=out.resolve()
    metadata=out.with_suffix('.geometry.json')
    if out==src or out.suffix.lower()!='.blend' or out.exists() or metadata.exists():
        raise ValueError('Choose a fresh output .blend file')
    report=json.loads(src.with_suffix('.geometry.json').read_bytes())
    if report['format']!=VERSION or report['type']!='campus' or sha(src)!=report['sha256']:
        raise ValueError('Expected matching campus and .geometry.json')
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=True,use_scripts=False)
    source=hall.activate('31')
    source.frame_set(156)
    signature=fingerprint(hall_meshes())
    part=collect(source)
    out.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as folder:
        partial=Path(folder)/'hall-library.blend'
        temp=Path(folder)/'hall.blend'
        bpy.data.libraries.write(str(partial),{part})
        bpy.ops.wm.read_factory_settings(use_empty=True)
        default=bpy.context.scene
        with bpy.data.libraries.load(str(partial),link=False) as (_,target):
            target.scenes=[NAME]
        scene=bpy.data.scenes[NAME]
        frame(scene)
        bpy.data.scenes.remove(default,do_unlink=True)
        bpy.data.orphans_purge(do_recursive=True)
        prefs=bpy.context.preferences.filepaths
        prefs.file_preview_type='NONE'
        prefs.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(temp),compress=True,relative_remap=False,copy=True)
        result=readback(temp,signature,report['trees'])
        if sha(src)!=report['sha256'] or out.exists() or metadata.exists():
            raise ValueError('Input or output changed during export')
        result.update(sha256=sha(temp),bytes=temp.stat().st_size,source_sha256=report['sha256'])
        temp.rename(out)
        with metadata.open('x',encoding='utf-8') as f:
            json.dump(result,f,ensure_ascii=False,allow_nan=False,indent=2)
            f.write('\n')
    print('VERIFIED',json.dumps(result,ensure_ascii=False),flush=True)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if len(args)!=2:
        raise ValueError('Use -- CAMPUS.blend OUTPUT.blend')
    run(Path(args[0]),Path(args[1]))
