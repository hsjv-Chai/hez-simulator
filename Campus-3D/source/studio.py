"""Blender 5.x assembly / camera setup / rendering. Use --factory-startup."""
import bpy,sys,os,json,math,time,traceback
from mathutils import Vector,Matrix,Quaternion
from pathlib import Path
import numpy as np
from math import pi,cos,sin,radians
source=Path(__file__).resolve().parent;root=source.parent
sys.path.insert(0,str(source))
from palette import DB,loaded,linear,CACHE,IMAGES
import measure
measure.survey()
args=sys.argv[sys.argv.index('--')+1:]
work=Path(args[0])
inputs=work/'ready'
recipe=json.loads((inputs/'scene.json').read_text())
S=recipe['scale']
calib=json.loads((root/'reference/calibration.json').read_text())
groups={};meshes={};anchors={};cams={};fonts={}
def main_scene():return bpy.context.scene
def col(path):
    if path=='':return main_scene().collection
    if path not in groups:
        prefix,_,key=path.rpartition('/')
        g=groups[path]=bpy.data.collections.new(key)
        col(prefix).children.link(g)
        if not prefix:g.color_tag='COLOR_%02d'%(int(''.join(c for c in key[:2] if c.isdigit()) or 0)%8+1)
    return groups[path]
def mdata(info):
    a=np.load(inputs/info['file'])
    p=a['verts'];idx=a['idx'];f=a['sizes'];smooth=a['smooth'];ids=a['matids']
    m=bpy.data.meshes.new(info['name'])
    anchors[info['key']]=info['anchor']
    for ma in info['slots']:m.materials.append(loaded(ma))
    meshes[info['key']]=m
    m.vertices.add(len(p));m.loops.add(len(idx));m.polygons.add(len(f))
    m.vertices.foreach_set('co',p.ravel())
    m.loops.foreach_set('vertex_index',idx)
    first=np.cumsum(f,dtype=np.int32)-f
    m.polygons.foreach_set('loop_start',first)
    m.polygons.foreach_set('material_index',ids)
    m.polygons.foreach_set('use_smooth',smooth)
    m.update(calc_edges=True)
    if any('image' in DB[q] for q in info['slots']):
        # In-plane metric UVs. Choose horizontal U for vertical and pitched roofs.
        normals=np.empty(len(f)*3,dtype='f')
        m.polygons.foreach_get('normal',normals)
        normals=normals.reshape(-1,3)
        u=np.stack([-normals[:,1],normals[:,0],np.zeros(len(f),dtype='f')],axis=-1)
        horiz=(normals[:,2]**2>.999)
        u[horiz]=[1,0,0]
        u/=np.maximum(1.e-9,np.linalg.norm(u,axis=-1,keepdims=True))
        v=np.cross(normals,u)
        verts=p[idx]+np.array(info['anchor'],dtype='f')
        uv=np.stack([np.sum(verts*np.repeat(a,f,axis=0),axis=1) for a in [u,v]],axis=1).astype('f')
        layer=m.uv_layers.new(name='公制投影')
        layer.data.foreach_set('uv',uv.ravel())
    if '--check' in args:
        if m.validate(verbose=False):raise ValueError('Mesh required repair: '+info['name'])
    m.update()
def place(o):
    if o['mesh'] not in meshes:return
    obj=bpy.data.objects.new(o['name'],meshes[o['mesh']]);col(o['path']).objects.link(obj)
    obj.location=Vector(o['p'])+Vector(anchors[o['mesh']]);obj.rotation_euler.z=o['angle'];obj.scale=o['scale']
    if o.get('floor',False):obj.hide_viewport=True;obj.hide_select=True
    if o.get('wire',False):obj.display_type='WIRE'
    if o.get('shadow',True)==False:obj.visible_shadow=False
    if o.get('bounds',False):obj.display_type='BOUNDS'
    if o.get('hidden',False):obj.hide_render=True
    if 'memo' in o:obj['参考说明']=o['memo']
    return obj
def lettering(label):
    serif=label['serif']
    if serif not in fonts:
        path='/System/Library/Fonts/Supplemental/Songti.ttc' if serif else '/System/Library/Fonts/Hiragino Sans GB.ttc'
        if not Path(path).exists():path=os.environ.get('HZ_FONT','')
        if not Path(path).is_file():raise RuntimeError('Set HZ_FONT to the path of a Chinese .ttf or .ttc font')
        fonts[serif]=bpy.data.fonts.load(path)
    c=bpy.data.curves.new('字样',type='FONT');c.body=label['text'];c.align_x='CENTER';c.align_y='CENTER'
    c.font=fonts[serif];c.size=1;c.extrude=.028;c.bevel_depth=.004 if not label['bold'] else .009;c.bevel_resolution=2;c.resolution_u=5
    temp=bpy.data.objects.new('字样',c);main_scene().collection.objects.link(temp)
    dg=bpy.context.evaluated_depsgraph_get()
    mesh=bpy.data.meshes.new_from_object(temp.evaluated_get(dg),depsgraph=dg)
    mesh.name='字面 · '+label['text'];mesh.materials.append(loaded(label['mat']))
    obj=bpy.data.objects.new('铭牌 · '+label['text'],mesh);col(label['path']).objects.link(obj)
    if len(mesh.vertices)==0:raise ValueError('Font has no glyphs for '+label['text'])
    a=np.empty(len(mesh.vertices)*3,dtype='f');mesh.vertices.foreach_get('co',a);a=a.reshape(-1,3)
    size=a.max(0)-a.min(0)
    if min(size)<.00001:raise ValueError('Bad glyph bounds')
    a-=(a.max(0)+a.min(0))*.5
    a*=[label['w']/size[0],label['h']/size[1],label['depth']/size[2]]
    mesh.vertices.foreach_set('co',a.ravel())
    obj.location=label['p'];obj.rotation_euler=(pi*.5,0,label['angle'])
    bpy.data.objects.remove(temp,do_unlink=True);bpy.data.curves.remove(c)
def settings():
    sc=main_scene();sc.name='杭州第二中学 · 滨江校区'
    sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
    sc.render.engine='CYCLES';sc.cycles.samples=48
    sc.cycles.use_denoising=True;sc.cycles.use_adaptive_sampling=True
    sc.cycles.adaptive_threshold=.024
    sc.cycles.max_bounces=6;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=3
    sc.cycles.transmission_bounces=3;sc.cycles.transparent_max_bounces=5
    sc.cycles.sample_clamp_indirect=4
    sc.cycles.preview_samples=12
    sc.render.resolution_x=2880;sc.render.resolution_y=1800;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.color_depth='8';sc.render.image_settings.compression=25
    sc.render.film_transparent=False
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=-.45;sc.view_settings.gamma=1.
    sc.render.filepath='//renders/滨江校区.png'
    sc.render.use_file_extension=True
    sc.world=bpy.data.worlds.new('江南 · 晴朗薄霭')
    sc.world.use_nodes=True
    t=sc.world.node_tree;bg=t.nodes.get('Background')
    sky=t.nodes.new('ShaderNodeTexSky');sky.location=(-625,180)
    sky.sky_type='MULTIPLE_SCATTERING'
    sky.sun_disc=False
    sky.sun_elevation=radians(40.962);sky.sun_rotation=radians(241.879)
    sky.air_density=1.;sky.aerosol_density=1.35;sky.ozone_density=1.04
    t.links.new(sky.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.227
    sun=bpy.data.lights.new('日光 · 西南',type='SUN');sun.energy=5.9
    sun.angle=.022;sun.color=(1.,.852,.684)
    obj=bpy.data.objects.new('日光 · 西南',sun);col('90 光照与相机/自然光').objects.link(obj)
    obj.location=(-171,-175,201)
    obj.rotation_euler=Vector((.958,.512,-.943)).to_track_quat('-Z','Y').to_euler()
    sc['坐标']='X 东，Y 北，Z 高度。单位米。原点在南门外道路附近。'
    sc['版本']='1.1 · 航拍拟合模型。用于校园展示，不作为测量、设计或施工依据。'
    sc['数据']='航拍 DJI_0124 / 0130 / 0134 / 0138；地理数据 © OpenStreetMap 贡献者 (ODbL)；纹理 Poly Haven (CC0)'
    sc['资料网址']='https://www.openstreetmap.org/copyright  |  https://polyhaven.com/license'
def camera(key,name,eye,look=None,lens=42,ortho=0,rot=None,detail=False):
    ca=bpy.data.cameras.new(name);ca.lens=lens;ca.sensor_width=36.;ca.sensor_fit='HORIZONTAL'
    ca.clip_start=.24;ca.clip_end=4250;ca.display_size=1.7;ca.passepartout_alpha=.95
    if ortho:ca.type='ORTHO';ca.ortho_scale=ortho*S
    o=bpy.data.objects.new(name,ca)
    col('90 光照与相机/'+('航拍复位' if detail else '成图机位')).objects.link(o)
    o.location=Vector(eye)*S
    if look is not None:
        q=(Vector(look)-Vector(eye)).to_track_quat('-Z','Y')
    else:q=Matrix(rot).to_quaternion()
    o.rotation_euler=q.to_euler()
    o['id']=key;o['建议画幅']='2304 × 1215' if detail else '2880 × 1800'
    cams[key]=o
def cameras():
    camera('hero','01  东南鸟瞰', (237,-328,334),(20,91,-13),35.113)
    camera('overview','02  南门上空', (87,-391,333),(11,92,2),35.734)
    camera('plan','03  正北 · 正射总图',(10,121,635),ortho=553,rot=np.eye(3))
    camera('front','04  涌泉池与教学楼',(28,-23,21),(-9,76,8),31)
    camera('sport','05  运动区全貌',(317,-46,147),(112,122,3),39)
    camera('garden','06  中心花园',(-53,17,79),(-76,116,10),35)
    camera('square','07  赤子广场',(60.51,164.326,46.017),(17.17,132.23,6.47),31.34)
    camera('west','08  西侧楼群',(-305,24,151),(-107,114,6),40)
    camera('entry','09  门前视角',(13.431,-8.71,3.953),(2.27,19.51,4.079),29.6)
    camera('city','10  城市鸟瞰',(107,-196,460),(3,102,-4),33.356)
    camera('oblique','11  模型西南角',(-241,-313,277),(-5,94,-3),33.23)
    camera('axon','12  学校轴测图',(291,-517,565),(-5,114,6),39,ortho=557)
    camera('northbound','13  西南鸟瞰',(-69,-206,424),(16,108,0),30.997)
    camera('townplan','14  总平与城市',(17.4,117,635),ortho=578,rot=np.eye(3))
    camera('bell','15  广场上 · 赤子之钟',(37.58,130.28,2.117),(24.642,134.359,1.911),39.81)
    camera('drop','16  花园里 · 水滴',(-57.64,82.618,2.809),(-62.237,85.462,1.63),20.943)
    camera('lake','17  桥边 · 碎心湖',(-67.17,95.741,3.496),(-62.431,106.16,1.616),28.087)
    camera('stand','18  跑道上 · 看台',(167.523,73.245,3.866),(99.712,120.252,10.231),32.77)
    camera('court','19  棚内球场',(63.352,77.723,2.226),(75.057,102.351,5.31),22.873)
    camera('hall','20  花园礼堂',(-72.188,93.716,25.76),(-103.63,126.335,8.012),31.43)
    camera('class','21  教学区东立面',(26.233,104.562,2.113),(-9.626,111.546,5.161),27.34)
    camera('under','22  行政楼架空层',(-50.087,55.038,3.367),(-63.141,75.121,3.818),26.433)
    camera('onfield','23  草坪与书院',(146.847,101.664,1.74),(146.733,203.399,19.077),38.)
    camera('stage','24  校前广场',(33.211,31.207,2.217),(-5.886,54.162,4.375),28.6)
    for key,label,i,t in [
        ('splash','水滴雕塑',124,7.691),('spring','涌泉池',134,22.94),('gym','君复体育馆',134,0),('gate','南门',134,43.644),
        ('stone','泰山石',134,12.596),('arcade','行政楼连廊',124,71),
        ('western','西侧天桥',124,18.1),('arch','西侧拱架',124,43.6),
        ('dorm','宿舍与实验楼',138,5.4),('dorm2','学生公寓',138,9.6),('music','箴华音乐厅',138,0),
        ('high','书院立面',130,21.588),('detail','书院开窗细部',130,26.793),('westend','行政楼西翼',124,59.943),('beacon','塔冠',124,75.342),
        ('portal','行政楼门厅',134,40.04),('curtain','滴水壁',134,36.036),('eastend','东南球场',138,31.532),('north','食堂与学生公寓',138,8.09),
        ('tower','鹤琴书院',130,18),('pool','游泳馆',138,12.6),('forms','大跨度顶棚',130,6),
        ('field','田径场',138,16.2),('south','体育馆屋顶',138,34),('main','两列教学楼',138,37.654)
    ]:
        C,R,f,n=measure.shot(i,t,2304)
        if i==134:
            x,y,s=calib['pool_align'];C=C*s+[x,y,0]
        camera(key,n[:-4]+' · '+label,C,lens=36*f[0]/2304,rot=R.T@np.diag([1,-1,-1]),detail=True)
    main_scene().camera=cams['hero']
def viewport():
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            v=area.spaces.active;v.clip_start=.15;v.clip_end=4250
            v.overlay.show_overlays=False
            v.shading.type='SOLID';v.shading.color_type='MATERIAL';v.shading.light='STUDIO'
            v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
            v.shading.show_shadows=True;v.shading.shadow_intensity=.33
            v.region_3d.view_distance=565*S
            v.region_3d.view_location=Vector((3,116,8))*S
            v.region_3d.view_rotation=Quaternion((0,0,1),radians(19))@Quaternion((1,0,0),radians(49))
            v.region_3d.view_perspective='ORTHO'
            v.region_3d.view_camera_zoom=4
def handles():
    # A building can be repositioned as a unit in either scene. Origins are
    # computed in survey axes before parenting. Leaf mesh instances stay linked.
    bpy.context.view_layer.update()
    for path,g in list(groups.items()):
        if '/' not in path or path[:2] in ('08','11','12','13','90','91'):continue
        if path.startswith('09 小品'):continue
        objs=[o for o in g.objects if o.type=='MESH']
        if not objs:continue
        name=path.split('/')[-1]
        if name in ('主体','主楼'):name=path.split('/')[0][3:]
        box=np.array([o.matrix_world@Vector(p) for o in objs for p in o.bound_box])
        lo=box.min(axis=0);hi=box.max(axis=0)
        ctrl=bpy.data.objects.new('◎ '+name,None)
        anchor=Vector(((lo[0]+hi[0])*.5,(lo[1]+hi[1])*.5,0))
        ctrl.location=anchor
        ctrl.empty_display_size=2.66;ctrl.empty_display_type='PLAIN_AXES'
        ctrl['说明']='整体调整此组。重复部件共享网格，单独编辑前可先将网格独立化。'
        ctrl['分组']=path
        ctrl['部件数']=len(objs)
        ctrl['外接尺寸（米）']=[round(float(x),3) for x in hi-lo]
        g.objects.link(ctrl)
        for o in objs:
            o.parent=ctrl
            o.location-=anchor
    bpy.context.view_layer.update()

library={}
def atmosphere(sc):
    # Single compositor connected only to the city scene, so the exhibit
    # has true-colour, haze-free lighting. Use an antialiased Mist pass.
    sc.world=sc.world.copy()
    sc.world.name='江南 · 远景空气'
    for v in sc.view_layers:v.use_pass_mist=True
    fog=sc.world.mist_settings
    fog.use_mist=True;fog.start=506.;fog.depth=2279.;fog.falloff='LINEAR'
    nodes=bpy.data.node_groups.new('距离薄雾 · 街区','CompositorNodeTree')
    sc.compositing_node_group=nodes
    nodes.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    sink=nodes.nodes.new('NodeGroupOutput');sink.location=(618,180)
    inp=nodes.nodes.new('CompositorNodeRLayers');inp.scene=sc;inp.location=(-537,128)
    smooth=nodes.nodes.new('ShaderNodeMath');smooth.operation='MULTIPLY';smooth.location=(-144,-242)
    smooth.inputs[1].default_value=.841
    mix=nodes.nodes.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.location=(159,174)
    mix.inputs[2].default_value=(.618,.74,.893,1.)
    nodes.links.new(inp.outputs['Mist'],smooth.inputs[0])
    nodes.links.new(smooth.outputs[0],mix.inputs[0])
    nodes.links.new(inp.outputs['Image'],mix.inputs[1])
    nodes.links.new(mix.outputs[0],sink.inputs[0])
def twoscenes():
    site=main_scene()
    site.name='01  滨江校区 · 独立沙盘'
    site.view_layers[0].name='校园沙盘'
    city=site.copy()
    city.name='02  滨江校区 · 街区环境'
    city.view_layers[0].name='街区与航拍'
    city.use_fake_user=True
    library.update(site=site,city=city)
    prefix='12 周边环境'
    if prefix in groups:site.collection.children.unlink(groups[prefix])
    if '13 展示底座' in groups:city.collection.children.unlink(groups['13 展示底座'])
    if '14 比例人物 · 可选' in groups:site.collection.children.unlink(groups['14 比例人物 · 可选'])
    site.camera=cams['hero'];city.camera=cams['city']
    bpy.context.window.scene=site
    atmosphere(city)
    site.render.filepath='//renders/校园沙盘.png'
    city.render.filepath='//renders/街区鸟瞰.png'
    site['场景说明']='本场景包含独立校园，使用场景菜单切换至 02 查看校外道路及周边建筑。'
    city['场景说明']='校园与场景 01 共享全部实体。校外高楼用来复现背景，远景仅为示意。'
def reconstruction():
    data=root/'reference'/'photo-cloud.npz'
    if not data.is_file():return
    # Share the same physical frame, with one diagnostic scene to allow easy comparison.
    site=library['site'];city=library['city']
    sc=site.copy()
    sc.name='03  航拍点云 · 参考'
    sc.use_fake_user=True
    library['survey']=sc
    sc.view_layers[0].name='影像参考'
    for c in list(sc.collection.children):
        if not c.name.startswith('90 '):sc.collection.children.unlink(c)
    sc.view_layers[0].layer_collection.children['90 光照与相机'].children['自然光'].exclude=True
    sc.world=bpy.data.worlds.new('参考 · 深灰');sc.world.use_nodes=True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.011,.018,.025,1.)
    sc.cycles.samples=3;sc.cycles.use_denoising=False
    sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0
    sc.render.filepath='//renders/点云.png'
    sc['场景说明']='立体匹配与多视图特征点。仅用于比对，缺失和错配属于正常情况。请用渲染预览查看原始色。'
    sc.camera=cams['hero']
    group=bpy.data.collections.new('91 航拍参考 · 彩色点云')
    group.color_tag='COLOR_05'
    sc.collection.children.link(group)
    shade=bpy.data.materials.new('影像点 · 原始颜色')
    shade.use_nodes=True
    t=shade.node_tree
    a=t.nodes.new('ShaderNodeAttribute');a.attribute_name='survey_rgb';a.location=(-416,209)
    e=t.nodes.new('ShaderNodeEmission');e.location=(11,256)
    t.links.new(a.outputs['Color'],e.inputs[0])
    t.links.new(e.outputs[0],t.nodes['Material Output'].inputs['Surface'])
    cloud=np.load(data)
    coords=cloud['position'].astype('f')*.01
    cols=cloud['color'].astype('f')*(1./255.)
    views=cloud['view']
    for k,label,rad in [(0,'多视图 · 0124 / 0130 / 0138',.093),(1,'多视图 · 0134',.052),(124,'立体匹配 · 0124',.122),(134,'立体匹配 · 0134',.095),(138,'立体匹配 · 0138',.197)]:
        idx=views==k
        count=int(np.sum(idx))
        if not count:continue
        pc=bpy.data.pointclouds.new(label)
        pc.resize(count)
        pc.attributes['position'].data.foreach_set('vector',coords[idx].ravel())
        ra=pc.attributes.new('radius','FLOAT','POINT')
        ra.data.foreach_set('value',np.full(count,rad,'f'))
        ca=pc.color_attributes.new('survey_rgb','BYTE_COLOR','POINT')
        ca.data.foreach_set('color_srgb',np.c_[cols[idx],np.ones(count,'f')].astype('f').ravel())
        pc.color_attributes.active_index=0
        pc.materials.append(shade)
        obj=bpy.data.objects.new(label,pc)
        group.objects.link(obj)
        obj['点数']=count
    # Same data in the populated scene, excluded initially.
    city.collection.children.link(group)
    city.view_layers[0].layer_collection.children[group.name].exclude=True
    print('Colored survey',len(views),'points',flush=True)

def activate(key):
    cloud=key.startswith('scan-')
    key=key.removeprefix('scan-')
    is_ref='复位' in cams[key].users_collection[0].name
    if is_ref and not cloud and 'compare' in library:
        sc=library['compare']
        bpy.context.window.scene=sc
        shot=next(m for m in sc.timeline_markers if m.camera.get('id')==key)
        sc.frame_set(shot.frame)
        return sc
    which='survey' if cloud else 'site' if key in ('hero','overview','plan','oblique','axon') else 'city'
    sc=library[which]
    if main_scene()!=sc:bpy.context.window.scene=sc
    sc.camera=cams[key]
    if which=='city':
        fog=sc.world.mist_settings
        fog.start={'city':506.,'northbound':465.,'townplan':675.,'sport':118.,'west':98.}.get(key,48.)
        fog.depth=2279. if key in ('city','northbound','townplan','sport','west') else 1160.
    return sc
def assemble():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    settings()
    missing=set(n for m in recipe['meshes'] for n in m['slots']).union(l['mat'] for l in recipe['labels'])-set(DB)
    if missing:raise KeyError('Missing materials '+str(missing))
    for i,info in enumerate(recipe['meshes']):
        mdata(info)
        if i%160==0:print('Assemble meshes',i,len(recipe['meshes']),flush=True)
    for info in recipe['objects']:place(info)
    for l in recipe['labels']:lettering(l)
    for font in fonts.values():bpy.data.fonts.remove(font,do_unlink=True)
    import diagnostic
    diagnostic.contact_fit(groups)
    handles()
    cameras()
    twoscenes()
    if 'save' in args or 'scan' in args:reconstruction()
    if 'save' in args or 'flight' in args or 'render' in args:
        import flights
        library['flight']=flights.build(library['city'],atmosphere,calib,measure)
        library['compare']=flights.compare(library['city'],atmosphere,cams,root)
        import late_light
        late_light.install([library['flight'],library['compare']])
        flights.manual(library)
    bpy.context.view_layer.update()
    viewport()
    print('Built objects',len(bpy.data.objects),'meshes',len(bpy.data.meshes),'materials',len(CACHE),'images',len(IMAGES),flush=True)
def gpu():
    sc=main_scene()
    try:
        p=bpy.context.preferences.addons['cycles'].preferences
        p.compute_device_type='METAL';p.refresh_devices()
        print('Devices:',[(d.name,d.type) for d in p.devices],flush=True)
        if any(d.type=='METAL' for d in p.devices):
            for d in p.devices:d.use=d.type=='METAL'
            for sc in library.values():sc.cycles.device='GPU'
            return
    except Exception as exc:print(exc)
    sc.cycles.device='CPU'
def take(key,width,samples,folder):
    sc=activate(key)
    h=round(width*(1215/2304 if sc.camera.get('建议画幅','').startswith('2304') else .625))
    sc.render.resolution_x=width;sc.render.resolution_y=h
    sc.cycles.samples=samples;sc.cycles.adaptive_threshold=.021 if samples>=56 else .026 if samples>=36 else .059
    sc.cycles.use_denoising=samples>2 and not key.startswith('scan-')
    sc.render.filepath=str(folder/(key+'.png'))
    print('RENDERING',key,width,h,samples,flush=True)
    bpy.ops.render.render(write_still=True)
    print('RENDERED',key,flush=True)
if __name__=='__main__':
    assemble()
    if 'diagnose' in args:
        import diagnostic
        diagnostic.assess(groups,work);diagnostic.groundtest(groups,work)
    if 'portable' in args:
        import portable
        portable.build(library['site'],work)
    if 'district' in args:
        import portable
        portable.surroundings(library['city'],work)
    if 'save' in args:
        for im in IMAGES.values():
            if not im.packed_file:im.pack()
            im.filepath='//textures/'+Path(im.filepath).name
        dest=root/'杭州二中·滨江校区.blend'
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    if 'render' in args:
        gpu()
        folder=root/('renders' if 'final' in args else 'validation')
        for u in args[args.index('render')+1:]:
            k,width,samples=u.split(',');take(k,int(width),int(samples),folder)
