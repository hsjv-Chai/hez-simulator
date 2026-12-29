# SPDX-License-Identifier: GPL-3.0-or-later
"""Replace the release-only pool with the current cutaway in both local work files."""
import json
from mathutils import Vector
from kit import bpy, d, Shape, material, activate, scene
import badminton as hall
import hall_current as shell
import badminton_courts as courts
import badminton_session as equipment
import badminton_wall as wall
from sections import clip_data

GROUP='32 · 羽毛球馆 · 两排六片'
PREFIX='J3·剖面·'
VIEW='32 59-badminton · 羽毛球馆 · 两排六片'
PLAN='羽毛球馆'
BASE='32 · 底板 · 羽毛球馆'
ROOT='内景 32 · 室内分区剖视'
TILT=.137
HEIGHT=6.52
NORMAL=Vector((TILT,0,1))
CUT=(NORMAL.normalized(),(HEIGHT+58*TILT)/NORMAL.length)


def _require(ok,reason):
    if not ok:
        raise ValueError(('羽毛球馆剖面',reason))


class Section:
    """Use the live court and accessory builders even on a rooms-only input."""
    def __init__(self,s,full):
        self.scene=s
        self.inside=d.collections.new(GROUP)
        s.collection.children[ROOT].children.link(self.inside)
        self.ref=d.objects.new(PREFIX+'定位',None)
        self.inside.objects.link(self.ref)
        self.col=shell._palette()
        self.full=full
        self.cut=[]
        self.shared=[]
        hall.configure(self)
        for title,label in ((hall.STOOLS,'移动座椅'),(hall.EVENT,'临时联赛横幅')):
            c=d.collections.new(PREFIX+label)
            self.inside.children.link(c)
            self.subgroups[title]=c

    def add(self,section,name,shape,origin=(74.,210.,.222),outer=False,note=shell.LIMIT):
        key=PREFIX+name
        source=d.objects.get(shell.PREFIX+name) if self.full else None
        # Keep the six movable assemblies independent. Their uncut mesh data
        # can be shared, but their transforms and lamps must stay scene-local.
        if source and section in ('地坪','场线','移动网架','活动陈设','西门'):
            obj=d.objects.new(key,source.data)
            self.inside.objects.link(obj)
            obj.location=origin
            self.shared.append(name)
        else:
            obj=shape.finish(key,self.ref,origin)
        obj['HZ2_来源']='羽毛球馆 · 现况剖视'
        obj['推定']=note
        return obj

    def slice(self):
        bpy.context.view_layer.update()
        for obj in list(self.inside.all_objects):
            if obj.type!='MESH':
                continue
            vals=[CUT[0].dot(obj.matrix_world@Vector(c))-CUT[1] for c in obj.bound_box]
            if max(vals)<.00001:
                continue
            if min(vals)>.00001:
                d.objects.remove(obj,do_unlink=True)
                continue
            obj.data=clip_data(obj,[CUT])
            if not obj.data.polygons:
                d.objects.remove(obj,do_unlink=True)
                continue
            self.cut.append(obj.name)
        bpy.context.view_layer.update()


def _walls(b):
    west=[]
    panes=Shape()
    k=b.col
    for i,y in enumerate(wall.BAYS):
        lo,hi=max(y-3.298,195.71),y+3.298
        gate=wall.GATES[0] if i==0 else wall.GATES[1] if i==5 else None
        sill=shell.DECK if gate else wall.SILL
        west.append((lo,hi,sill,wall.HEAD))
        wall._pane(panes,k,lo,hi,sill,wall.HEAD,n=6,door=gate)
    north=[(a,z,1.169,5.193) for a,z in wall.SHORT]
    for span in north:
        wall._pane(panes,k,*span,n=4,north=True)
    south=[(67.07,71.305,1.105,8.46),(71.895,76.105,1.105,8.46),
           (76.695,80.905,1.105,8.46),(81.495,85.73,1.105,8.46)]
    east=[(181.785,188.43,1.14,8.17),(236.10,239.12,1.60,3.77)]
    for span in south:
        wall._pane(panes,k,*span,n=4,north=True,at=181.54)
    for span in east:
        wall._pane(panes,k,*span,n=4,at=89.74)
    # Keep the open pair clear of the two glazed sidelights.
    for lo,hi in ((190.94,192.11),(194.16,195.26)):
        wall._pane(panes,k,lo,hi,.246,6.79,n=1,at=57.89)
    wall._pane(panes,k,192.11,194.16,2.992,6.79,n=2,at=57.89)
    b.add('剖口','黑钢窗与门边',panes)
    # Same linear colour as the original b0b7b7 stainless steel in the campus palette.
    steel=material('不锈钢',(.434153646,.473531485,.473531485),.29,.81)
    shell._door_leaves(b,steel)
    skin=Shape()
    colour=k['米灰内墙']
    shell._strip(skin,'W',57.68,58.02,181.69,239.74,west+[(190.94,195.26,.063,8.51)],colour)
    shell._strip(skin,'N',239.74,240.104,57.68,89.89,north,colour)
    shell._strip(skin,'N',181.38,181.69,57.68,89.89,south,colour)
    shell._strip(skin,'E',89.6,89.89,181.69,239.74,east,colour)
    b.add('剖口','沿斜面切开的四面窗墙',skin)
    wall.finish(b)


def _replace(s):
    # Remove the last release-only cutaway, leaving the other five intact.
    root=s.collection.children[ROOT]
    old=next(c for c in root.children if c.name.startswith('32 · 34  '))
    plate=root.children['32 · 底板 · 34']
    _require(len(plate.objects)==1 and len(old.objects)>900,'输入剖面与 v1.2.0 不符')
    plate.name=BASE
    base=plate.objects[0]
    base.name='32 承托 · 羽毛球馆'
    base.data.name=base.name
    p=base.matrix_world.copy()
    p.translation=(73.815,210.715,.089)
    base.matrix_world=p
    marker=next(m for m in s.timeline_markers if m.frame==51)
    camera=marker.camera
    _require(camera and camera.name.startswith('32 59-poolplan'),'原剖视镜头')
    marker.name='羽毛球馆 · 两排六片'
    camera.name=VIEW
    camera.data.name=VIEW
    camera['室内镜头']='59-badminton'
    camera['取景']=marker.name
    camera['注记']='剖切独立于现况场馆。剖面以上省去屋盖与悬挂设备。'
    direction=camera.matrix_world.to_3x3()@Vector((0.,0.,-1.))
    camera.location=Vector((73.8,210.72,1.79))-direction*139.
    camera.data.ortho_scale=75.8
    d.collections.remove(old,do_unlink=True)
    s['场馆沿革']='原游泳馆已改为羽毛球馆，第 51 帧为现况剖视。'
    t=d.texts.get('00 · 室内使用说明')
    if t:
        lines=t.as_string().splitlines()
        t.clear()
        t.write('\n'.join('32   六处室内剖视，第 51 帧为羽毛球馆。' if line.startswith('32   ') else line
                           for line in lines if not line.startswith('34   '))+'\n')
    return camera


def install(full):
    s=activate('32')
    camera=_replace(s)
    b=Section(s,full)
    layout=courts.build(b)
    _walls(b)
    equipment.build(b)
    b.slice()
    index=json.loads(s['剖面索引'])
    del index['34']
    index[PLAN]={'网架':len(layout['nets']),'剖切副本':len(b.cut),
                 '剖面式':[[TILT,0,1,HEIGHT+58*TILT]],'视宽':camera.data.ortho_scale}
    s['剖面索引']=json.dumps(index,ensure_ascii=False)
    s['HZ2_羽毛球馆']='第 51 帧。地胶、格栅和六套移动网架采用场边实景校正。背面开间简化。'
    result=dict(frame=51,view=camera.name,meshes=sum(o.type=='MESH' for o in b.inside.all_objects),
                clipped=b.cut,linked=len(b.shared),nets=layout['nets'])
    activate('31' if full else '24')
    return result


def check_clean():
    _require(not any(s.name.startswith(('34 ','36 ')) for s in d.scenes),'残留旧场景')
    fragments=('八泳道','34 · 游泳馆','34  游泳馆','34 · 原游泳馆','单侧高廊和八泳道',
               '59-poolplan','67-basin','历史泳池','八道池底线','34 池底','分道浮线',
               '长池 · 折射水体','池水与波纹','泳池聚氯','池底浅蓝釉')
    for blocks in (d.collections,d.objects,d.meshes,d.cameras,d.lights,d.worlds,d.materials):
        for item in blocks:
            _require(not item.name.startswith(('34 ','剖 · 34 ','31 · 34 ','32 · 34 ','32 · 底板 · 34')) and
                     not any(k in item.name for k in fragments),item.name)
    for cam in (o for o in d.objects if o.type=='CAMERA'):
        labels=' '.join(str(cam.get(k,'')) for k in ('室内镜头','取景','注记'))
        _require(not any(key in labels for key in fragments),cam.name)
    for t in d.texts:
        _require(not any(k in t.as_string() for k in ('八道长池','历史泳池','八泳道')),t.name)
    for s in d.scenes:
        _require(not any('八泳道' in m.name for m in s.timeline_markers),s.name)
    _require('34' not in json.loads(scene('32')['剖面索引']),'剖面索引')


def verify(full,fingerprint):
    check_clean()
    current=bpy.context.scene
    s=activate('32')
    saved=s.frame_current
    try:
        s.frame_set(51)
        _require(s.camera and s.camera.name==VIEW and s.camera.data.type=='ORTHO','第 51 帧')
        study=d.collections[GROUP]
        _require(GROUP in s.collection.children[ROOT].children,'剖面分组')
        meshes=[o for o in study.all_objects if o.type=='MESH']
        _require(all(set(o.users_scene)=={s} for o in meshes),'剖面物件污染其他场景')
        _require(all(n in s.objects for n in (PREFIX+'双打边线和单打发球区',
                   PREFIX+'东侧黄色格栅与压条',PREFIX+'沿斜面切开的四面窗墙')),'球场组件')
        _require([m.frame for m in sorted(s.timeline_markers,key=lambda m:m.frame) if m.camera]
                 ==[1,11,21,31,41,51],'保留其他分区机位')
        for r,y in enumerate(shell.ROWS,1):
            for i,x in enumerate(shell.LANES,1):
                label=f'白包边和下垂网 {r}-{i}'
                ob=s.objects[PREFIX+label]
                _require(len(ob.children)==4 and (ob.matrix_world.translation-Vector((x,y,shell.MAT))).length<.0001,label)
                if full:
                    _require(ob.data==scene('31').objects[shell.PREFIX+label].data,'网带未同步')
        ceiling=max(CUT[0].dot(o.matrix_world@v.co)-CUT[1] for o in meshes for v in o.data.vertices)
        _require(ceiling<.0003 and ceiling>-.0003,'剖切线')
        return dict(frame=51,courts=6,meshes=len(meshes),section_sha256=fingerprint(meshes),
                    scene_count=len(d.scenes),pool_scenes=0)
    finally:
        s.frame_set(saved)
        bpy.context.window.scene=current
        bpy.context.view_layer.update()
