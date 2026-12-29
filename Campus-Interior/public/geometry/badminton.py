# SPDX-License-Identifier: GPL-3.0-or-later
"""Scene 31. A measured view, editable fit-out and room-only lighting."""
from math import cos, sin, radians
from mathutils import Vector, Matrix
from kit import bpy, d, material
import hall_current as hall

# Reference plate coordinates normalized to width 3669. No photo or EXIF is stored.
PHOTO = (87.783, 191.925, 1.769, -50.8031, -4.8176, 1.2047, 2598.31)
EVENT = 'J3·羽馆 | 临时 · 联赛横幅'
FIXTURES = 'J3·羽馆 | 采光与漫射'
STOOLS = 'J3·羽馆 | 场边活动家具'
BRIEF = '单幅照片透视拟合。西侧第一跨及末跨有折门，背面和远排最右网端为估计。'


def textured(m, scale, relief, c0=.82, c1=1.1, matte=None):
    """Subtle, metric surface variation. No image sources or generated UVs."""
    tree=m.node_tree
    if tree.nodes.get('表面纹理'):
        return
    p=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    def node(kind, at):
        n=tree.nodes.new('ShaderNode'+kind)
        n.location=at
        return n
    def link(a, out, b, inp):
        tree.links.new(a.outputs[out],b.inputs[inp])
    xyz=node('TexCoord',(-1020,0))
    noise=node('TexNoise',(-805,0))
    noise.name='表面纹理'
    noise.inputs['Scale'].default_value=scale
    noise.inputs['Detail'].default_value=3.0
    link(xyz,'Object',noise,'Vector')
    var=node('ValToRGB',(-570,100))
    rgb=m.diffuse_color[:3]
    for item,factor,pos in zip(var.color_ramp.elements,(c0,c1),(.23,.77)):
        item.color=(*[v*factor for v in rgb],1.)
        item.position=pos
    link(noise,'Fac',var,'Fac')
    link(var,'Color',p,'Base Color')
    if relief:
        bump=node('Bump',(-400,-165))
        bump.inputs['Strength'].default_value=.27
        bump.inputs['Distance'].default_value=relief
        link(noise,'Fac',bump,'Height')
        link(bump,'Normal',p,'Normal')
    if matte:
        remap=node('MapRange',(-285,-485))
        remap.inputs['To Min'].default_value=matte[0]
        remap.inputs['To Max'].default_value=matte[1]
        link(noise,'Fac',remap,'Value')
        link(remap,'Result',p,'Roughness')


def configure(b):
    # Only change dedicated, local materials. Other parts of the school keep their palette.
    tones={
        '面胶':((.024,.276,.258),.364), '拼缝':((.008,.092,.080),.62),
        '草绿':((.078,.288,.203),.448),'松绿':((.024,.239,.20),.423),
        '石面':((.511,.453,.431),.71),'灰缝':((.144,.135,.125),.72),
        '格栅':((.893,.431,.084),.47),'卡槽':((.177,.079,.025),.72),
        '界线':((.952,.966,.967),.46),'远线':((.654,.701,.631),.55),
        '网柱':((.922,.352,.003),.38,.22),'配重':((.968,.409,.011),.43),
        '包边':((.853,.846,.794),.54),'球网':((.011,.016,.016),.69),
        '绳带':((.563,.483,.377),.72),'机脚':((.013,.012,.013),.53,.13),
        '米灰内墙':((.652,.702,.674),.83),'暖灰墙脚':((.444,.373,.32),.63),
        '屏面':((.028,.027,.033),.76),'灰框':((.034,.032,.035),.43,.25),
        '窗钢':((.019,.025,.024),.41,.28),'铁花':((.027,.035,.028),.49,.33),
        '布帘':((.272,.113,.094),.88),'深褶':((.159,.046,.033),.86),
        '高帘':((.238,.107,.099),.91),'帘底':((.345,.209,.171),.84),
        '钢架':((.618,.657,.628),.51,.22),'银管':((.317,.347,.368),.59,.26),
        '接口':((.106,.115,.120),.56,.41),'截面':((.034,.039,.041),.71),
        '灯盘':((.829,.79,.701),.56),'座面':((.481,.385,.266),.64),
        '白漆':((.716,.688,.590),.46,.12),'灰凳':((.232,.305,.293),.51,.27),
        '红漆':((.546,.019,.01),.51),'挂布':((.432,.57,.763),.74),
        '磨痕':((.268,.196,.131),.63),'排凳':((.147,.069,.039),.58),'护栏':((.245,.233,.217),.41,.57),
        '旧标':((.013,.105,.063),.58),'底牌':((.817,.863,.77),.72),
        '绛红':((.38,.006,.016),.83),'光字':((.969,.897,.850),.73),
    }
    for key,args in tones.items():
        b.col[key]=material('羽馆 · '+key,*args)
    for key in ('面胶','草绿','松绿'):
        m=b.col[key]
        textured(m,6.4,.00074,.852,1.125,(.217,.491))
        p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        p.inputs['Coat Weight'].default_value=.087
        p.inputs['Coat Roughness'].default_value=.224
    textured(b.col['石面'],109,.0021,.49,1.39)
    textured(b.col['米灰内墙'],3.5,.00028,.958,1.042)
    textured(b.col['银管'],28,.00017,.862,1.11)
    for key in ('布帘','高帘','深褶','绛红'):
        textured(b.col[key],14,.00027,.89,1.08)
    b.subgroups={}


def group(b,title,objects):
    sub=b.subgroups.get(title)
    if sub is None:
        sub=b.subgroups[title]=d.collections.new(title)
        b.inside.children.link(sub)
    for ob in objects:
        sub.objects.link(ob)
        b.inside.objects.unlink(ob)


def posed(camera):
    x,y,z,a,e,r,f=PHOTO
    a,e,r=map(radians,(a,e,r))
    forward=Vector((sin(a)*cos(e),cos(a)*cos(e),sin(e)))
    right=Vector((cos(a),-sin(a),0))
    up=right.cross(forward)
    camera.location=(x,y,z)
    camera.rotation_euler=Matrix((right*cos(r)+up*sin(r),up*cos(r)-right*sin(r),
                                  -forward)).transposed().to_euler()
    camera.data.sensor_fit='HORIZONTAL'
    camera.data.lens=f*36/3669


def views(b):
    s=b.scene
    old={m.frame:m.camera.name for m in s.timeline_markers if m.camera and m.frame in (151,161)}
    specs=[
        (156,'场边实景',None,None,0),
        (157,'窗墙与水深牌',(72.4,212.1,1.7),(58.25,216.40,4.53),29),
        (158,'黄柱和格栅',(86.25,196.65,.826),(84.23,199.22,.943),35),
        (159,'天窗和散流口',(83.63,204.43,5.02),(67.0,214.25,10.28),25),
        (160,'两排场地',(74.446,236.142,8.04),(74.467,207.81,1.69),25.6)]
    check=s.collection.children['J0·31 | 校核机位']
    for n,label,loc,target,lens in specs:
        if any(m.frame==n for m in s.timeline_markers):
            raise ValueError(('Frame occupied',n))
        key=hall.VIEW if n==156 else hall.PREFIX+label
        ob=d.objects.new(key,d.cameras.new(key))
        check.objects.link(ob)
        ob.data.sensor_width=36
        ob.data.clip_start=.025
        ob.data.clip_end=600.
        ob.data.display_size=.23
        if n==156:
            posed(ob)
            ob['画幅']='按 4:3 参考照水平视场拟合。整校仍用原画幅，独立馆版保留上下全幅。'
        else:
            ob.location=loc
            ob.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
            ob.data.lens=lens
        b.record('机位',ob)
        s.timeline_markers.new(str(n)+' · 羽毛球馆 · '+label,frame=n).camera=ob
    s['复原说明']='五处原室内按原点衔接，原游泳馆现已改为羽毛球馆。场景 32 的第 51 帧可俯看两排球场。'
    s['快捷操作']='151 看馆外，156–160 逐帧查看羽毛球馆，161 看屋面。其余取景点沿用时间轴标记。'
    s['场馆沿革']='原泳馆现为羽毛球馆。黄色排水格栅、旧水深牌和活动横幅按室内照片建模。地胶以下构造未核实。'
    s['HZ2_选择']=BRIEF+' 气排球赛横幅可单独隐藏。'
    s['羽馆_资料版本']='8dd7b98 + 2026 场边照片校正'
    return old


def furnish(b):
    import badminton_courts, badminton_wall, badminton_air, badminton_session
    floor=badminton_courts.build(b)
    walls=badminton_wall.finish(b)
    equipment=badminton_air.build(b)
    accessories=badminton_session.build(b)
    lights=daylight(b)
    return dict(courts=floor,windows=walls,diffusers=equipment,details=accessories,
                retained=views(b),camera=PHOTO,light_count=lights,observations=BRIEF)

def daylight(b):
    # The eight strips in the arch and the six long-wall window bays are real apertures.
    # The light fixtures here approximate diffuse daylight, not new lamps in the hall.
    def source(label,loc,normal,size,power,tint):
        data=d.lights.new('羽馆采光 · '+label,'AREA')
        data.shape='RECTANGLE'
        data.size,data.size_y=size
        data.energy=power
        data.color=tint
        data.specular_factor=.08
        ob=d.objects.new(hall.PREFIX+'采光 · '+label,data)
        ob.location=loc
        ob.visible_glossy=False
        ob.rotation_euler=Vector(normal).to_track_quat('-Z','Y').to_euler()
        ob['用途']='按天窗和立窗估计的室内漫射日光，整组可关闭。'
        b.inside.objects.link(ob)
        b.record('采光',ob,note='非实测光度，仅用于室内预览。')
        group(b,FIXTURES,[ob])
    for j,y in enumerate(hall._CENTRES):
        source('天窗 %02d'%(j+1),(73.92,y,12.412),(0.,0.,-1.),
               (17.95,1.216),327.,(.929,.965,1.))
    for j in range(6):
        source('长窗 %02d'%(j+1),(58.27,198.723+7.404*j,3.51),
               (1.,0.,-.14),(5.57,3.7),237.,(.997,1.,.952))
    source('短窗',(75.0,239.16,3.4),(0,-1.,-.18),(11.8,3.7),204.,(.912,.967,1.))
    # Broad illumination of the courtyard face behind the glazing.
    # These sources face out, toward the existing brick and trees.
    for j in range(3):
        source('窗外漫光 %d'%(j+1),(57.18,201.03+10.86*j,5.68),(-1.,0.,-.30),
               (9.58,5.96),4020.,(.949,1.,.989))
    source('场边间接光',(84.,194.3,7.092),(0.,0.,-1.),(7.68,12.8),337.,(1.,.952,.93))
    source('近排间接光',(78.2,201.,7.),(0.,0.,-1.),(13.63,8.4),91.,(.964,.991,1.))
    source('长墙间接光',(73.2,214.8,6.19),(-1.,.0,-.18),(21.2,7.1),396.,(1.,.926,.932))
    # Low iron panes on the visible west and north bands. Keep the glass
    # local to this copy, with a small Fresnel reflection at grazing angles.
    glass=material('羽馆 · 透光钢窗',(.6,.678,.701),.121)
    glass.diffuse_color=(.42,.514,.58,.21)
    tree=glass.node_tree
    out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
    trans=tree.nodes.new('ShaderNodeBsdfTransparent')
    trans.inputs[0].default_value=(.991,.998,.996,1.)
    trans.location=(-366.,-304.)
    p=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    mix=tree.nodes.new('ShaderNodeMixShader')
    mix.location=(70.,-86.)
    fres=tree.nodes.new('ShaderNodeFresnel')
    fres.inputs[0].default_value=1.27
    fres.location=(-233.,214.)
    tree.links.new(fres.outputs[0],mix.inputs[0])
    tree.links.new(trans.outputs[0],mix.inputs[1])
    tree.links.new(p.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],out.inputs[0])
    for obj in b.hull.objects:
        if '场馆窗' in obj.name or '西门框' in obj.name:
            for i,m in enumerate(obj.data.materials):
                if m and m.name=='室内 · 玻璃':
                    obj.data.materials[i]=glass
    # Copy the cap material here, so the sun on other buildings is left untouched.
    sky=d.objects[hall.PREFIX+'八组可透光罩']
    pane=material('羽馆 · 采光井漫射玻璃',(.69,.74,.76),.57)
    tree=pane.node_tree
    out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
    mix=tree.nodes.new('ShaderNodeMixShader')
    mix.location=(45.,-150.)
    trans=tree.nodes.new('ShaderNodeBsdfTranslucent')
    trans.location=(-260.,-360.)
    trans.inputs['Color'].default_value=(.61,.664,.71,1.)
    lit=tree.nodes.new('ShaderNodeEmission')
    lit.location=(-260.,-570.)
    lit.inputs['Color'].default_value=(.942,.963,1.,1.)
    lit.inputs['Strength'].default_value=4.3
    mix.inputs[0].default_value=.53
    for output,socket in ((trans,1),(lit,2)):
        tree.links.new(output.outputs[0],mix.inputs[socket])
    tree.links.new(mix.outputs[0],out.inputs['Surface'])
    for i,m in enumerate(sky.data.materials):
        if m.name=='室内 · 玻璃':
            sky.data.materials[i]=pane
    return len(b.subgroups[FIXTURES].objects)


def verify(s,trees):
    """Check the reopened mesh, not the idealized plan alone."""
    from badminton_courts import POST, GUTTER
    from badminton_air import LOW, AXES, OUTLETS
    from badminton_wall import GATES, BAYS
    def obj(n):
        return s.objects[hall.PREFIX+n]
    def cast(n,p,dir,limit):
        hit=trees[hall.PREFIX+n].ray_cast(Vector(p),Vector(dir),limit)[0]
        if hit is None:
            raise ValueError(('羽馆缺件',n,p))
        return hit
    def require(q,title):
        if not q:
            raise ValueError(('羽馆检查',title))
    for name in (EVENT,STOOLS,FIXTURES):
        col=d.collections[name]
        require(col.name in d.collections[hall.INSIDE].children,name)
        require(all(set(o.users_scene)=={s} for o in col.all_objects),name+' 跨场景引用')
    require(len(d.collections[EVENT].objects)==3,'联赛陈设分组')
    require(len(d.collections[FIXTURES].objects)>=14,'漫射光源')
    for n in ('旧牌 · 水深 1.6 米','旧牌 · 浅水 1.2','联赛横幅 · 徽记',
              '联赛横幅 · 2026 教职工气排球联赛','长边黑屏和背撑'):
        require(len(obj(n).data.polygons)>10,n)
    backing=trees[hall.PREFIX+'联赛横幅 · 下垂布面与角绳']
    for piece in ('联赛横幅 · 徽记','联赛横幅 · 2026 教职工气排球联赛'):
        require(not backing.overlap(trees[hall.PREFIX+piece]),'笔画与布面相交')
    saved=s.frame_current
    try:
        for num in range(156,161):
            s.frame_set(num)
            require(any(m.frame==num and s.camera==m.camera and m.camera
                        for m in s.timeline_markers),str(num))
        s.frame_set(156)
        require((s.camera.matrix_world.translation-Vector(PHOTO[:3])).length<.0002,
                '相机位置')
        require(abs(s.camera.data.lens-PHOTO[-1]*36./3669)<.002,'相机视角')
        wm=s.camera.matrix_world.inverted_safe()
        def project(pt):
            loc=wm@Vector(pt)
            return Vector((1834.5,1376.0))+s.camera.data.lens*3669./s.camera.data.sensor_width*Vector((loc.x,-loc.y))/(-loc.z)
        # Feet and tops of eleven distinguishable posts. The last eastern
        # endpoint is off the right edge. These measurements are in-sample.
        anchors=((750,1310,748,1136),(1024,1360,1024,1138),(1090,1370,1096,1136),
                 (1605,1462,1607,1152),(1750,1495,1760,1157),(3180,1769,3218,1183),
                 (2058,1283,2059,1168),(2456,1315,2461,1174),(2547,1320,2553,1177),
                 (3137,1365,3152,1191),(3269,1376,3280,1194))
        err=[]
        posts=0
        for row,y in enumerate(hall.ROWS,1):
            for lane,x in enumerate(hall.LANES,1):
                key=f'{row}-{lane}'
                net='白包边和下垂网 '+key
                for sign,cap in ((-1,' 西'),(1,' 东')):
                    pole='黄柱轮座 '+key+cap
                    o=obj(pole)
                    require(o.parent==obj(net),'移动网架未成组')
                    p=x+sign*POST
                    hit=cast(pole,(p,y,2.),(0,0,-1),.4)
                    require(abs(hit.z-1.786)<.0004,key+' 网柱顶')
                    require(abs(o.matrix_world.translation.x-p)<.0002,key+' 网柱位置')
                    if posts<len(anchors):
                        q=anchors[posts]
                        for z,pt in ((hall.MAT,q[:2]),(hall.MAT+1.55,q[2:])):
                            err.append((project((p,y,z))-Vector(pt)).length)
                    posts+=1
                top=cast(net,(x,y+.026,1.96),(0,0,-1),.30)
                require(abs(top.z-hall.MAT-1.524)<.0002,key+' 中网高')
        require(len(err)==22 and max(err)<22.,'投影偏差')
        # Move in memory and restore. Test the real parenting and transforms,
        # including the two ties, both feet and the towel on the loose chair.
        sets=[obj(f'白包边和下垂网 {r}-{i}') for r in (1,2) for i in (1,2,3)]
        sets.append(obj('活动座 3'))
        children={o:tuple(o.children) for o in sets}
        require([len(children[o]) for o in sets]==[4]*6+[1],'活动件归属')
        positions={o:o.location.copy() for o in sets}
        start={child:child.matrix_world.translation.copy() for o in sets for child in children[o]}
        shift=Vector((.139,-.103,0.))
        try:
            for o in sets:
                o.location=positions[o]+shift
            bpy.context.view_layer.update()
            for child,point in start.items():
                require((child.matrix_world.translation-point-shift).length<.0001,child.name+' 联动')
        finally:
            for o in sets:
                o.location=positions[o]
            bpy.context.view_layer.update()
        for child,point in start.items():
            require((child.matrix_world.translation-point).length<.0001,child.name+' 复位')
    finally:
        s.frame_set(saved)
    grate='东侧黄色格栅与压条'
    count=0
    for i in range(100):
        y=hall.CORNERS[1]+i*.5
        for x in (GUTTER-.097,GUTTER,GUTTER+.097):
            hit=cast(grate,(x,y+.25/29,.32),(0,0,-1),.14)
            require(abs(hit.z-.22656)<.0003,'排水沟盖板')
            hole=trees[hall.PREFIX+grate].ray_cast(Vector((x,y+.5/29,.32)),Vector((0,0,-1)),.13)[0]
            require(hole is None,'格栅槽堵塞')
            count+=1
    for i,y in enumerate(BAYS):
        cast('场馆窗 · 西 '+str(i+1)+' 低',(58.393,y+.5,3.32),(-1.,0,0),.68)
        cast('西窗褶帘 '+str(i+1),(58.40,y,7.10),(-1.,0,0),.45)
    for n in ('保留外檐及东南低翼','门洞两侧墙裙与压顶','窗间墙和拱脚','内墙窗洞及浅色墙脚'):
        for left,right in GATES:
            for j in (.18,.36,.64,.82):
                p=Vector((58.34,left+(right-left)*j,.72))
                hit=trees[hall.PREFIX+n].ray_cast(p,Vector((-1,0,0)),1.25)[0]
                require(hit is None,n+' 阻断伸缩门')
    for label,(a,z) in zip(('南端','远端'),GATES):
        cast(label+'菱格伸缩门',(58.34,(a+z)/2,1.428),(-1.,0,0),.47)
    for x in AXES:
        for y in OUTLETS:
            p=cast('吊式散流口与内格栅',(x,y,8.40),(0,0,1),.4)
            require(abs(p.z-LOW-.027)<.0003,'风口底面')
    return dict(pairs=posts//2,observed_posts=len(anchors),court_centres_x=hall.LANES,
                court_rows_y=hall.ROWS,tape_heights=[1.524,1.55],
                movable_parts=len(start),grate_tests=count,west_bays=len(BAYS),accordion_gates=len(GATES),
                terminals=len(AXES)*len(OUTLETS),photo_landmarks=len(err),
                fitted_mean_px=round(sum(err)/len(err),3),fitted_max_px=round(max(err),3),
                reference_width_px=3669,event_group=EVENT,frame_ids=list(range(156,161)))
