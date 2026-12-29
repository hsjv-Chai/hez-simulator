# SPDX-License-Identifier: GPL-3.0-or-later
"""Fit the new gallery to BJ-GEO-1.2.0-r9. Keep the 01 exterior and 37 classroom.
Displace references in the walkable scenes only; keep door mounts with their respective doors.
"""
from mathutils import Vector
from kit import d,scene,activate,bpy
from survey_parts import require, cut_components
from roomkit import component_sets
from east_bays import LIVE
from zhongyun_stair import KEY as ST
from southwalk import PREFIX as OLD

def partial(o,keep,n,key=None):
    """Check disconnected islands in world coordinates, keep the surviving UV maps."""
    m=o.data
    require(len(m.vertices)==n,('Gallery reference mismatch',o.name,len(m.vertices),n))
    remove=[]
    vs=[o.matrix_world@v.co for v in m.vertices]
    for pts,faces in component_sets(m):
        if not faces:continue
        mat=m.materials[m.polygons[faces[0]].material_index].name.split('·')[-1].strip()
        limits=[fun(vs[i][j] for i in pts) for fun in (min,max) for j in range(3)]
        if not keep(mat,*limits):remove.extend(pts)
    require(0<len(remove)<n,('Empty selection',o.name))
    dst=o if key is None else o.copy()
    if key:dst.name=key
    dst.data=m.copy();dst.data.name='J6·'+dst.name
    cut_components(dst,remove,n)
    dst['HZ2_母件']=o.name
    dst['HZ2_更新']='保留独立构件和原贴图坐标，廊侧饰面及灯具见 J6。'
    return dst

def fork(scenes,drop):
    """Keep collections shared between the views. Fork only those with an archived user."""
    targets=set(scenes)
    before={s.name:set(o.name for o in s.objects) for s in d.scenes}
    require(all(any(name in before[s.name]for s in targets) for name in drop),
            ('Missing donor',[k for k in drop if not any(k in before[s.name]for s in targets)]))
    untouched={c for s in d.scenes if s not in targets for c in s.collection.children_recursive}
    remap={}
    def walk(c):
        if c in remap:return remap[c]
        links=[o for o in c.objects if o.name in drop]
        changes=[]
        for old in list(c.children):
            new=walk(old)
            if old!=new:changes.append((old,new))
        out=c
        if changes or links:
            if c in untouched:
                out=c.copy()
                out.name='J6·合模·'+c.name
            for old,new in changes:
                out.children.unlink(old);out.children.link(new)
            for o in links:
                out.objects.unlink(o)
                repl=drop[o.name]
                if repl is not None:out.objects.link(repl)
        remap[c]=out
        return out
    for s in scenes:walk(s.collection)
    bpy.context.view_layer.update()
    for s in d.scenes:
        expected=before[s.name]
        if s in targets:
            expected=(expected-drop.keys())|{new.name for name,new in drop.items() if new and name in expected}
        actual={o.name for o in s.objects}
        require(actual==expected,('Unrelated member changed',s.name,sorted(actual^expected)[:5]))

def prepare(full):
    active=[scene('24'),scene('25')]+([scene('31')] if full else [])
    activate('24')
    drop={}
    def swap(name,replacement=None):
        require(name in d.objects and name not in drop,('Missing or duplicate gallery object',name))
        drop[name]=replacement
    def replace(name,filter,n,label):
        swap(name,partial(d.objects[name],filter,n,'J6·接缝·'+label))
    # The western flight and the east porch are verified independently by south_steps / east_bays.
    # Keep just the continuous slab, west stair and the outside brick columns on the ground floor.
    def base(mat,a,b,c,u,v,w):
        if v<80.78 and w<1.10:return True
        if w<=1.108 and u-a>8:return True
        if w<1.11 and a>=-23.76 and u<=26.53 and b>=80.79:return True
        return (v<81.49 and v>80.49 and b<81.47 and u-a<2.70 and
                ('砖' in mat or '花岗石' in mat))
    o=d.objects[LIVE]
    require(set(o.users_scene)==set(active),'Ground floor sharing')
    partial(o,base,65004)
    for name in ('24 窗下 · 红色面砖','24 廊灯 · 双管、门边信息框',
                 OLD+'二层 · 内侧砖裙、白灰与石边',OLD+'二层 · 横向木格栅'):
        swap(name)
    for i in range(1,11):swap(OLD+'二层 · 三叶与挂筐 '+str(i).zfill(2))
    # Preserve the planted boxes and header while retiring the old centre stubs and pickets.
    replace(OLD+'二层 · 原柱栏与花槽',
            lambda m,a,b,c,u,v,w:v<81.036 or (m=='廊柱' and w-c<.32),3720,'仲云二层花槽')
    for row in ('三廊·','四廊·'):
        for item in ('格栅与灯','地坪','教室侧','外侧'):
            swap(ST+row+item)
    if full:
        activate('31')
        def fittings(windows,doors):
            for i in windows:swap('铝合金窗组.'+str(i).zfill(3))
            for i in doors:
                k=str(i).zfill(3)
                swap('门扇与拉手.'+k)
                swap('J0·拉手安装件 | '+k)
        fittings(range(241,261),range(19,39))
        for i in range(1,11):
            swap(OLD+'室外三层 · 三叶与挂筐 '+str(i).zfill(2))
        # The upper gallery has separate slab edges, planters, returns and AC units.
        replace(OLD+'合模 · 上层原柱栏与花槽',
                lambda m,a,b,c,u,v,w:v<81.026 or (m=='杏色' and w-c<.31),3280,'仲云三层花槽')
        partial(d.objects['合 · 仲云楼 · 南廊五开间与窄中柱'],
                lambda m,a,b,c,u,v,w:not (b>82.56 and u-a<4.0),1004)
        replace('仲云楼 · 上层双开口及红砖窗下墙',
                lambda m,a,b,c,u,v,w:not ('深棕铁' in m or '暗面' in m or
                       (c>12.74 and w>15.5 and u-a<1)),1568,'仲云四层窗槛')
        # Six bays on the north building. Only the first five and a return are exposed;
        # the east tower crosses the sixth sash. Rebuild its visible reveal at the tower,
        # keeping the sixth door behind the stair.
        fittings([313+6*i+j for i in range(4) for j in range(6)],
                 [40+6*i+j for i in range(4) for j in range(5)])
        for i in range(50,68):swap('护栏.'+str(i).zfill(3))
        def xi_struct(m,a,b,c,u,v,w):
            if m=='灯罩' and a<25.42:return False
            # Preserve external brick faces. Deep longitudinal proxy piers occupied the route.
            return not (m=='暖陶' and b<114 and v>114.9 and a<25.42)
        replace('教学楼主体与内凹走廊.001',xi_struct,564,'希文主体和外皮')
        swap('红砖墙裙 · 教室窗与吊牌')
        swap('希文楼 · 石坪与护墙')
        replace('木格栅吊顶与铁艺护栏',
                lambda m,a,b,c,u,v,w: w<1.071 and v<=113.91 and u-a>2.6,11104,'希文室外原石阶')
    fork(active,drop)
    # Classroom-side objects remain shared, including their original fittings and door angles.
    return dict(replaced=sorted(drop),retained=[o.name for o in drop.values() if o])


def section(cuts):
    """Use the existing classroom cutting planes and the active gallery meshes."""
    from sections import clip_data
    from roomkit import CUT
    # The classroom pass already bisected and capped some sources. Reuse its fit,
    # before capping; an additional fit would weight the new cut lines twice.
    planes=[(Vector(n),c)for n,c in cuts]
    s=activate('32')
    key=OLD+'剖面 · 原柱栏与花槽'
    old={n:None for n in ('剖 · 24 窗下 · 红色面砖',OLD+'二层 · 三叶与挂筐 05',
             OLD+'二层 · 三叶与挂筐 06',OLD+'剖面 · 内侧砖裙、白灰与石边')}
    old[key]=partial(d.objects[key],lambda m,a,b,c,u,v,w:v<81.036,728,'J6·剖·原花槽')
    fork([s],old)
    parts=[]
    for label in ('双列水磨石和嵌边','粉墙与错缝砖裙','门套与上亮','白柱和砖包脚',
                  '排砖窗台和白窗','三瓣铁花与扶手','班牌和插页框','管箍与小件'):
        src=d.objects['J6·仲云二层·'+label]
        me=clip_data(src,planes)
        if not me.polygons:
            d.meshes.remove(me)
            continue
        dst=src.copy()
        dst.data=me
        dst.name=me.name='J6·剖·'+label
        dst['HZ2_母件']=src.name
        dst['HZ2_剖切']='沿用场景 32 的教室斜剖面和两端截面。'
        d.collections[CUT].objects.link(dst)
        parts.append(dst.name)
    bpy.context.view_layer.update()
    require(len(parts)>=6,'Gallery cuts incomplete')
    return dict(objects=parts,planes=[[list(n),c]for n,c in planes])
