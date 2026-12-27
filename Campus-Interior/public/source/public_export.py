"""Export the editable Blender 5.3 campus releases from local originals.
Run in separate background processes with --disable-autoexec and a new output path.
No local camera reference photography or raw source video goes in the release.
"""
from pathlib import Path
import sys, hashlib
import bpy

D=bpy.data
def digest(path):
    with path.open('rb') as src:
        return hashlib.file_digest(src, 'sha256').hexdigest()

def images(campus, rooms):
    assert not D.movieclips and not D.sounds and not D.libraries and not D.fonts
    assert not any(t.use_module for t in D.texts)
    assert len(D.images)==(84 if campus else (0 if rooms else 39))
    before=sum(len(c.background_images) for c in D.cameras)
    assert before==(49 if campus else 0)
    for cam in D.cameras:
        cam.show_background_images=False
        for bg in cam.background_images:
            bg.image=None
        cam.background_images.clear()
    for obj in D.objects:
        if obj.type!='CAMERA': continue
        for k in ('叠图','操作','源文件'):
            if k in obj and (k!='操作' or '背景' in obj[k] or '叠看' in obj[k]):
                del obj[k]
    remaining=D.user_map(subset=set(D.images))
    count=0
    for im in list(D.images):
        folder=Path(im.filepath).parent.name
        if folder in ('frames','reel','roof','flight-details'):
            assert not remaining.get(im),im.name
            D.images.remove(im,do_unlink=True)
            count+=1
            continue
        assert folder in ('textures','lut') and im.source=='FILE'
        assert len(im.packed_files)==1 and im.packed_file.size>4096
        name=Path(im.filepath).name
        path='//'+folder+'/'+name
        # Clear residual source path bytes in fixed-length filename buffers.
        im.filepath_raw='/'*900
        im.filepath_raw=path
        assert im.filepath==path
        for pack in im.packed_files:
            pack.filepath='/'*960
            pack.filepath=path
            assert pack.filepath==path
    assert count==(44 if campus else 0)
    print("Omitted",count,"reference stills and",before,"background slots",flush=True)

def clear_weak_paths():
    # Appended data is local. Keep append history relative to the components
    # in this distribution instead of the path used on the build machine.
    done=0
    for prop in D.bl_rna.properties:
        if prop.type!='COLLECTION':continue
        for block in getattr(D,prop.identifier):
            ref=getattr(block,'library_weak_reference',None)
            if ref and ref.filepath and ref.filepath.endswith('室内组件.blend'):
                ref.filepath='/'*920
                ref.filepath='//Interior-Rooms.blend'
                assert ref.filepath=='//Interior-Rooms.blend'
                done+=1
    print('Normalized append history for',done,'data blocks',flush=True)

def annotations(campus,rooms):
    for sc in D.scenes:
        sc['成品说明']='公开模型 v1.2.0 · 仅保留机位、模型、渲染材质与色彩设置，不含拍摄参考帧。'
        sc.render.compositor_device='CPU'
        if not campus and not rooms:
            sc['源文件']='Binjiang-Campus.blend'
            if '源文件 SHA256' in sc:del sc['源文件 SHA256']
            continue
        idx=int(sc.name[:2])
        if idx==5:
            sc.name='05  航拍机位 · 逐帧巡览'
            sc['场景说明']='共 25 个航拍机位。可用数字键盘 0 和左右方向键切换观察。'
        elif idx==10:
            sc['场景说明']='左右键切换 16 个镜头。相机属性列出来源和估算范围。'
        elif idx==16:
            sc['场景说明']='第 1 帧为旧观察方向，第 2、3 帧分别观察正面和侧前方。'
        if idx in (31,32,34):
            sc['场馆沿革']='原游泳馆已改作羽毛球场。池内、看台和泳道仅表示历史形态。新场地布局待资料核实。'
        if idx==34:
            sc.name='34  历史场景 · 原游泳馆'
            sc['复原说明']=sc['场馆沿革']+' '+sc.get('复原说明','')
        for marker in sc.timeline_markers:
            if '游泳馆' in marker.name:
                marker.name=marker.name.replace('游泳馆','原游泳馆')
    changes=[
        ('录屏校正版 · 四段 DJI 航拍及运动会录屏优先','公开模型 v1.2.0 · 原有室外机位与场景 23–34 的校园题字、室内及历史场馆'),
        ('同机位叠图　25 帧对应 25 张原片。','航拍机位　　25 帧对应 25 个观察方向。'),
        ('第 1、4、5、9 帧在相机背景图像中可打开录屏参考。','原摄影机方向保留。'),
        ('第 1 帧为旧截图机位','第 1 帧为原观察机位'),
        ('相机内附标准表转换的原片局部。','可用方向键逐帧切换。'),
        ('三个机位可叠看原片。','可用左右方向键切换。'),
        ('本文件内嵌航拍及录屏截帧和两套色表。对外分享前请确认素材使用权限。','保留可编辑的模型、材质及色彩节点。发布图片时请保留署名。'),
        ('室内不作复原。','教室样间、公共空间与场馆复原见场景 24–34。'),
        ('完整数据来源和记录见工程旁的 README.md、资料说明.md 与 textures/credits.json。','来源和材质作者见 README.md 与 textures/credits.json。'),
        ('34   游泳馆，','34   历史场景。原泳馆已改作羽毛球场。此处保留'),
        ('来源为 杭州二中·滨江校区.blend。','机位基于 v1.2.0 整校模型。')
    ]
    for t in D.texts:
        v='\n'.join(x for x in t.as_string().splitlines() if not any(k in x for k in ('可在相机数据属性的','如背景图像未出现','相机参考层不参与渲染')))
        for k,rep in changes:v=v.replace(k,rep)
        if not campus:
            v+='\n地理数据 © OpenStreetMap 贡献者 · https://www.openstreetmap.org/copyright\n表面贴图来自 Poly Haven · https://polyhaven.com/license'
        t.clear();t.write(v+'\n');t.cursor_set(0)
        assert not t.use_module
    for area in (a for s in D.screens for a in s.areas):
        for space in area.spaces:
            if space.type=='FILE_BROWSER' and space.params:
                space.params.directory=b'/'*750
                space.params.directory=b'//'

def main():
    original=Path(D.filepath).resolve()
    output=Path(sys.argv[sys.argv.index('--')+1]).resolve()
    assert original!=output and output.suffix=='.blend' and not output.exists()
    assert len(D.scenes) in (10,34)
    campus=len(D.scenes)==34
    if campus:
        assert len(D.meshes)==1416 and len(D.cameras)==262
    elif len(D.images)==0:
        assert len(D.meshes)==366 and len(D.cameras)==62
    initial=digest(original)
    rooms=not campus and len(D.images)==0
    images(campus,rooms)
    clear_weak_paths()
    annotations(campus,rooms)
    bpy.context.window.scene=next(s for s in D.scenes if s.name.startswith('24 ' if (campus or rooms) else '01-'))
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    output.parent.mkdir(exist_ok=True,parents=True)
    saved=bpy.ops.wm.save_as_mainfile(filepath=str(output),copy=True,compress=True,relative_remap=False)
    assert 'FINISHED' in saved and digest(original)==initial
    print('EXPORTED',output.name,len(D.scenes),len(D.images),digest(output),flush=True)

if __name__=='__main__':main()
