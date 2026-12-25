"""Fit the four video cameras as editable, native Blender keyframes.

No video files, external scripts, drivers, handlers or Python animations are
needed in the delivered master. Every take is isolated at a timeline marker.
"""
import bpy, math
from mathutils import Matrix, Vector, Quaternion
from pathlib import Path
import numpy as np, json

TAKES=[(124,'花园与西侧连桥'),(130,'向东飞越运动区'),(134,'涌泉池与校前广场'),(138,'环顾校园')]
def build(city,atmosphere,calib,measure):
    flight=city.copy()
    flight.name='04  航拍航线 · 时间轴'
    flight.use_fake_user=True
    flight.view_layers[0].name='航线回放'
    # The compositing tree contains a scene-specific Render Layers node.
    atmosphere(flight)
    for nd in flight.compositing_node_group.nodes:
        if nd.bl_idname=='CompositorNodeRLayers':nd.layer=flight.view_layers[0].name
    flight.world.name='江南 · 航拍空气'
    flight.world.mist_settings.start=45.
    flight.world.mist_settings.depth=1180.
    flight.render.filepath='//renders/航线/航拍_#####'
    flight.render.resolution_x=2304;flight.render.resolution_y=1215
    flight.render.fps=30;flight.render.fps_base=1.
    flight.sync_mode='FRAME_DROP'
    flight.frame_start=1
    start=flight.frame_start
    scale=calib['units_to_m']
    collection=bpy.data.collections.new('92 轨迹相机 · 按时间轴切换')
    collection.color_tag='COLOR_04'
    flight.collection.children.link(collection)
    playlist=[]
    for key,label in TAKES:
        poses=sorted((int(n[4:9])/1000,c) for n,c in measure.cams.items() if n.startswith(f'{key}_'))
        data=bpy.data.cameras.new(f'DJI_0{key} · 航拍相机')
        data.sensor_width=36.
        data.sensor_fit='HORIZONTAL'
        data.lens=poses[0][1]['f'][0]*36/2304
        data.clip_start=.18;data.clip_end=4800.
        data.display_size=1.9;data.passepartout_alpha=.975
        cam=bpy.data.objects.new('▶  DJI_0%d · '%key+label,data)
        cam.rotation_mode='QUATERNION'
        collection.objects.link(cam)
        cam['源文件']=f'DJI_0{key}.MP4'
        cam['拍摄时间（秒）']=poses[-1][0]
        cam['轨迹点']=len(poses)
        cam['成像说明']='取样点之间以 Blender 曲线插值。使用针孔近似，未给成片增加径向畸变。'
        if key==138:cam['片尾']='转动段使用共同相机中心，主要由特征方向恢复。'
        m=flight.timeline_markers.new(f'{key}  '+label,frame=start);m.camera=cam
        last=None
        for t,pose in poses:
            frame=start+t*30
            p=Vector(pose['c'])
            if key==134:
                x,y,f=calib['pool_align'];p=p*f+Vector((x,y,0))
            cam.location=p*scale
            q=Matrix(np.asarray(pose['r']).T@np.diag([1,-1,-1])).to_quaternion()
            if last is not None and q.dot(last)<0:q.negate()
            cam.rotation_quaternion=q
            last=q.copy()
            for field in ['location','rotation_quaternion']:
                cam.keyframe_insert(data_path=field,frame=frame,group=label)
        cam.animation_data.action.name=f'航拍 {key} · '+label
        if start==1:flight.camera=cam
        end=start+int(round(poses[-1][0]*30))
        cam['开始帧']=start
        cam['结束帧']=end
        playlist.append(dict(clip=key,name=label,begin=start,end=end,keys=len(poses)))
        start=end+1
    flight.frame_end=start-1
    flight['场景说明']='数字键盘 0 进入相机视图，按空格回放。4 个时间标记切换 4 段独立航拍，前后不是一条连续航线。'
    flight['章节']=json.dumps(playlist,ensure_ascii=False)
    flight.frame_set(1)
    print('Flight cut list:',playlist,flush=True)
    return flight

def manual(library):
    info=bpy.data.texts.new('00　从这里开始 · 滨江校区')
    info.use_fake_user=True
    doc=[
       '浙江省杭州第二中学　　滨江校区',
       '━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━',
       '根据 DJI_0124、0130、0134、0138 四段视频拟合的外部空间模型',
       '',
       '从窗口顶部的场景菜单切换视图',
       '01　独立沙盘　　仅校园及西侧相邻建筑，适合展示、正射出图与编辑。',
       '02　街区环境　　加入周边体块、道路、人物与远景。91 号点云默认关闭。',
       '03　航拍点云　　原始影像的三维参考点。切到渲染预览可查看采样色。',
       '04　航拍航线　　时间轴上有四个镜头标记。按数字键盘 0 看相机，按空格播放。',
       '05　同机位叠图　25 帧对应 25 张原片。进相机视图后，用左右方向键逐帧切换。',
       '　　可在相机数据属性的「背景图像」中关闭参考层或改变不透明度，成图不带叠图。',
       '　　如背景图像未出现，可打开视口叠加层，切换为实体模式并确认在相机视图。',
       '　　没有数字键盘时用  视图 › 摄像机 › 活动摄像机。',
       '',
       '04 和 05 使用根据看台及灯杆投影估算的斜阳，光源在集合 94。',
       '切回 01 或 02 可在较高的日光下查看模型。',
       '',
       '场景 04 的起止帧　·　每秒 30 帧']
    if 'flight' in library:
        for c in json.loads(library['flight']['章节']):
            doc.append(f"　　{c['begin']:>4}  –  {c['end']:<4}　　DJI_0{c['clip']}　　{c['name']}")
    doc.extend(['','编辑与出图',
       '所有校园场景共享建筑网格。◎ 开头的空物体可整体移动一组建筑。',
       '窗、栏杆、植物等部件有链接副本。单独修改前可先点网格数据旁的副本数字。',
       '默认隐藏辅助线。用视口上方的「叠加层」按钮重新显示选框、相机和原点。',
       '90 光照与相机中包含成图机位与航拍复位机位。选中相机，Ctrl + 数字键盘 0',
       '将它设为当前活动相机。航拍画幅为 2304 × 1215，手动构图使用 16∶10。',
       '场景 01 适合近距离，场景 02 的空气透视按远景设定，近景可缩短世界的雾起点。',
       '采用公制。+X 向东、+Y 近似北、+Z 向上。原点参考南门外道路。',
       '',
       '使用范围',
       '按可见外形拟合，未实测。背立面、遮挡部位、林下路径与城市远景含推定。',
       '室内不作复原。静态人物作比例参照。西片楼群供空间对照，不据此推断校界。',
       '本文件内嵌用户提供的航拍截帧。对外分享前请确认影像使用权限，纯模型可用 GLB。',
       '开放地理数据 © OpenStreetMap 贡献者 · ODbL 1.0',
       'https://www.openstreetmap.org/copyright',
       '表面贴图由 Poly Haven 社区以 CC0 提供 · https://polyhaven.com/license',
       '完整数据来源和记录见工程旁的 README.md、资料说明.md 与 textures/credits.json。'])
    info.write(chr(10).join(doc))
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='TEXT_EDITOR':a.spaces.active.text=info


def compare(city,atmosphere,cams,root):
    """Make a camera contact sheet in a separate native Blender timeline.
    Draw source stills only as camera overlays. They never change Cycles output.
    The source is user footage, packed to make inspection work offline."""
    keys=['gym','spring','stone','gate','curtain','portal','arcade','beacon','westend','splash','music','western','arch','dorm','dorm2','north','pool','forms','field','tower','high','detail','eastend','south','main']
    bpy.context.view_layer.update()
    sheet=city.copy()
    sheet.name='05  同机位叠图 · 逐帧核对'
    sheet.use_fake_user=True
    sheet.view_layers[0].name='机位核对'
    atmosphere(sheet)
    for nd in sheet.compositing_node_group.nodes:
        if nd.bl_idname=='CompositorNodeRLayers':nd.layer=sheet.view_layers[0].name
    sheet.world.name='江南 · 机位校核'
    sheet.world.mist_settings.start=48.
    sheet.world.mist_settings.depth=1160.
    sheet.render.filepath='//renders/实景机位/复原_##'
    sheet.render.resolution_x=2304;sheet.render.resolution_y=1215
    sheet.render.fps=1;sheet.render.fps_base=1.
    sheet.frame_start=1;sheet.frame_end=len(keys)
    group=bpy.data.collections.new('93 同机位核对 · 原片参考')
    group.color_tag='COLOR_03'
    sheet.collection.children.link(group)
    for i,k in enumerate(keys,1):
        orig=cams[k]
        obj=orig.copy()
        obj.data=orig.data.copy()
        obj.matrix_world=orig.matrix_world.copy()
        clip,ms=orig.name.split(' · ')[0].split('_')
        obj.name=f'原帧 {i:02d} · '+orig.name
        obj.data.name=f'影像核对 {i:02d} · '+k
        obj['影像时间']=f'DJI_0{clip}.MP4   {int(ms)*.001:.3f} s'
        obj['操作']='相机数据属性 › 背景图像，开关叠图或调整不透明度。仅用于视口。'
        group.objects.link(obj)
        fname=clip+'_'+ms+'.jpg'
        ref=root/'viewer'/'frames'/fname
        image=bpy.data.images.load(str(ref),check_existing=True)
        if not image.packed_file:image.pack()
        image.filepath='//viewer/frames/'+fname
        image.name='原帧 '+clip+'_'+ms
        back=obj.data.background_images.new()
        back.source='IMAGE';back.image=image;back.frame_method='FIT'
        back.display_depth='FRONT';back.alpha=.425
        back.show_background_image=True
        obj.data.show_background_images=True
        obj.data.passepartout_alpha=1.
        mark=sheet.timeline_markers.new(f'{i:02d} · '+orig.name.split(' · ')[-1],frame=i)
        mark.camera=obj
        if i==1:sheet.camera=obj
    sheet['场景说明']='共 25 个原片机位。按数字键盘 0，再按左右方向键逐帧切换。相机数据属性中的背景图像控制透明度，不会影响渲染。'
    sheet.frame_set(1)
    print('Packed source overlays:',len(keys),flush=True)
    return sheet
