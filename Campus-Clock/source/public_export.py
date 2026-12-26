"""Make a self-contained model for the public release from an editing copy.
Blender -b --disable-autoexec local.blend -P public_export.py -- output.blend
The original is not edited. Use a fresh process and a new destination.
"""
from pathlib import Path
import hashlib,sys
import bpy

def digest(f):
    with f.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()

def main():
    old=Path(bpy.data.filepath)
    new=Path(sys.argv[sys.argv.index('--')+1]).resolve()
    assert new!=old and not new.exists() and new.suffix=='.blend'
    before=digest(old)
    assert len(bpy.data.scenes)==22 and len(bpy.data.meshes)==994
    assert not bpy.data.movieclips and not bpy.data.sounds and not bpy.data.libraries
    assert len(bpy.data.images)==84
    attachments=sum(len(cam.background_images) for cam in bpy.data.cameras)
    assert attachments==49
    for cam in bpy.data.cameras:
        cam.show_background_images=False
        for bg in cam.background_images:bg.image=None
        cam.background_images.clear()
    for ob in bpy.data.objects:
        if ob.type!='CAMERA':continue
        for key in ('叠图','操作','源文件'):
            if key in ob and (key!='操作' or '背景' in ob[key] or '叠看' in ob[key]):del ob[key]
    remaining=bpy.data.user_map(subset=set(bpy.data.images))
    total=0
    for im in list(bpy.data.images):
        folder=Path(im.filepath).parent.name
        if folder in ('frames','reel','roof','flight-details'):
            assert not remaining.get(im), (im.name, [o.name for o in remaining[im]])
            bpy.data.images.remove(im,do_unlink=True)
            total+=1
            continue
        assert folder in ('textures','lut') and im.source=='FILE' and len(im.packed_files)==1
        assert im.filepath.startswith('//') and im.packed_file and im.packed_file.size>0
        saved=im.filepath
        im.filepath_raw='/'*400
        im.filepath_raw=saved
        assert im.filepath==saved
        for source in im.packed_files:
            # Blender's fixed-size filename buffer can retain bytes after
            # the trailing zero when a path is shortened on save.
            source.filepath='/'*min(996, max(len(source.filepath.encode('utf8'))+4,256))
            source.filepath=im.filepath
            assert source.filepath==im.filepath
    assert total==44 and len(bpy.data.images)==40
    print('Removed',attachments,'camera references to',total,'images',flush=True)
    for sc in bpy.data.scenes:
        sc['成品说明']='公开模型 v1.1.0 · 含可编辑几何、点云、材质和摄像机。未附航拍和录屏参考画面。'
        if sc.name.startswith('05 '):
            sc.name='05  航拍机位 · 逐帧巡览'
            sc['场景说明']='共 25 个航拍机位。按数字键盘 0，再按左右方向键切换镜头。'
        elif sc.name.startswith('10 '):
            sc['场景说明']='左右键切换 16 个机位。相机属性列出画面来源和估算范围。'
        elif sc.name.startswith('16 '):
            sc['场景说明']='第 1 帧为修正前的相机机位，第 2 帧为正面，第 3 帧为侧前方。检查玻璃楼梯间四个砖角。'
    text=next(iter(bpy.data.texts))
    original=text.as_string()
    changes=[
        ('录屏校正版 · 四段 DJI 航拍及运动会录屏优先','公开模型 v1.1.0 · 摄像机保留机位，不含航拍与录屏参考图'),
        ('同机位叠图　25 帧对应 25 张原片。','航拍机位　　25 帧对应 25 个观察方向。'),
        ('第 1、4、5、9 帧在相机背景图像中可打开录屏参考。','画面和尺寸按外观估计。'),
        ('第 1 帧为旧截图机位','第 1 帧为修正前的相机机位'),
        ('相机内附标准表转换的原片局部。','按方向键逐帧切换。'),
        ('三个机位可叠看原片。','用左右方向键切换三个机位。'),
        ('本文件内嵌航拍及录屏截帧和两套色表。对外分享前请确认素材使用权限。','本文件保留模型显示所需的材质与色彩转换节点。成图请保留署名。'),
        ('完整数据来源和记录见工程旁的 README.md、资料说明.md 与 textures/credits.json。','资料来源和材质作者见随附的 README.md 与 textures/credits.json。')]
    original='\n'.join(row for row in original.splitlines() if not any(s in row for s in ('可在相机数据属性的','如背景图像未出现','相机参考层不参与渲染')))
    for x,y in changes:
        assert x in original,x
        original=original.replace(x,y)
    text.clear();text.write(original+'\n');text.cursor_set(0)
    for area in (a for screen in bpy.data.screens for a in screen.areas):
        for space in area.spaces:
            if space.type=='FILE_BROWSER' and space.params:
                space.params.directory=b'/'*640
                space.params.directory=b'//'
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('01 '))
    bpy.context.view_layer.update()
    result=bpy.ops.wm.save_as_mainfile(filepath=str(new),copy=True,compress=True,relative_remap=False,check_existing=True)
    assert 'FINISHED' in result and digest(old)==before and new.exists()
    print('Public model',new.stat().st_size,digest(new),flush=True)

if __name__=='__main__':main()
