# SPDX-License-Identifier: GPL-3.0-or-later
"""Resolve the existing 28/31 threshold seams after the outdoor pool split.
No file access. Only the perimeter floor in the current integrated scene is
replaced. Raw room scenes, exterior shells and the historical copy stay shared.
"""
from collections import namedtuple
import bpy


_TAG="hz2_joint130_gym_seam"
_VERSION="gym-seam-1"
_ROOT="J0·31 | 五处室内"
_HALL="内景 28 · 君复体育馆"
_FLOOR="28 · 01  运动地板 · 弹性木地板"
_OLD="28 界外 · 木边、压线与边带"
_NEW="J2·31 | 体育馆 · 东西门接地与边带"
_ALT="J2·31 | 君复体育馆 · 门厅衔接"
_SURFACE="J2·31 | 运动地板 · 端部修订"
_WEST="合 · 门厅 · 压顶与荣誉墙"
_EAST="合 · 体育馆东门 · 退入式门厅与六根明柱"
_EXT="东门 · 宽阶、弧形中栏与矮墙"
_SILL="31 体育馆 · 实体墙拆除处外包面"
_OLDS=("28","30","32")
_Box=namedtuple("_Box","x0 x1 y0 y1 z0 z1")


def _scene(number):
    matches=[s for s in bpy.data.scenes if s.name.startswith(number+" ")]
    if len(matches)!=1:
        raise RuntimeError("缺少体育馆原件场景 " + number + "。")
    return matches[0]


def _bounds(points):
    return _Box(*(v for values in zip(*points)
                  for v in (min(values),max(values))))


def _blocks(obj,inv,material):
    """Connected pieces of a material in the original court coordinate frame."""
    trans=inv@obj.matrix_world
    ids={i for i,m in enumerate(obj.data.materials) if m and m.name==material}
    adj={}
    for poly in obj.data.polygons:
        if poly.material_index not in ids:
            continue
        vs=tuple(poly.vertices)
        for v in vs:
            adj.setdefault(v,set()).update(vs)
    while adj:
        todo=[next(iter(adj))]
        ids=set()
        while todo:
            i=todo.pop()
            if i in ids:
                continue
            ids.add(i)
            todo.extend(adj.pop(i)-ids)
        yield _bounds([trans@obj.data.vertices[v].co for v in ids])


def _one(group,label):
    if len(group)!=1:
        raise RuntimeError("无法唯一匹配 "+label)
    return group[0]


def _measure(scene,original):
    inv=original.matrix_world.inverted()
    def boxes(label,mat):
        return list(_blocks(scene.objects[label],inv,mat))
    west=_one([b for b in boxes(_WEST,"踏步·花岗岩")
               if b.x1<-23 and b.y0<-14 and b.y1>14],"西门台面")
    east=_one([b for b in boxes(_EXT,"踏步·花岗岩")
               if b.x0<23 and b.y0<-10 and b.y1>10],"东门台面")
    low=_one(boxes(_SILL,"室内 · 浅花岗石"),"东门底石")
    rim=_one([b for b in boxes(_SILL,"室内 · 灰纹")
              if 23.7<b.x0<23.8 and b.y0<-9 and b.y1>9],"东门外压条")
    # An eighth strip is embedded in the north return wall past the sill.
    piers=[b for b in boxes(_EAST,"象牙白·窗框")
           if 23.7<b.x0<23.9 and b.z1>8 and .01<b.z0<.02 and
           rim.y0<b.y0<b.y1<rim.y1]
    rails=[b for b in boxes(_EAST,"门框·铜棕") if b.z0<.2]
    inner=[]
    for d in ("西","东"):
        inner.extend(boxes("28 "+d+"端 · 内门与走道","室内 · 门槛"))
    if not (len(inner)==12 and len(piers)==7 and rails and
            all(.008<b.z0<.010 and abs(b.x0)>22 for b in inner) and
            -.09<east.z1<-.08 and .0002<west.z1<.00070 and
            abs(west.x1+23.48)<.002 and abs(low.x0-23.076)<.002 and
            abs(rim.x0-23.742)<.002 and abs(rim.x1-23.906)<.002 and
            abs(rim.z1)<.0001 and abs(low.z1+.012)<.0001 and
            abs(low.y0-rim.y0)<.001 and abs(low.y1-rim.y1)<.001):
        raise RuntimeError("门槛或台面发生变化，请重新核实现场尺寸。")
    return west,east,low,rim,piers,inner,max(b.x1 for b in rails)+.008


class _Build:
    def __init__(self,src):
        self.v,self.f,self.m=[],[],[]
        self.slots=list(src.materials)

    def add(self,points,faces,slot):
        start=len(self.v)
        self.v.extend(points)
        for f in faces:
            self.f.append(tuple(start+i for i in f))
            self.m.append(slot)

    def slot(self,name):
        mat=bpy.data.materials[name]
        if mat not in self.slots:
            self.slots.append(mat)
        return self.slots.index(mat)

    def prism(self,poly,d0,d1,slot,along_y=False):
        # For spans along Y, (z,x) keeps the extrusion right handed.
        if d1<=d0:
            raise ValueError("Invalid extrusion")
        q=[(z,x)for x,z in poly] if along_y else list(poly)
        if sum(x*yy-xx*y for (x,y),(xx,yy)in zip(q,q[1:]+q[:1]))<0:
            q.reverse()
        n=len(q)
        v=[(b,d,a) if along_y else (a,b,d)for d in (d0,d1)for a,b in q]
        f=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        for i in range(n):
            j=(i+1)%n
            f.append((i,j,j+n,i+n))
        self.add(v,f,slot)

    def box(self,x0,x1,y0,y1,z0,z1,slot):
        self.prism([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1,slot)

    def emit(self):
        mesh=bpy.data.meshes.new(_NEW)
        mesh.from_pydata(self.v,[],self.f)
        for slot in self.slots:
            mesh.materials.append(slot)
        mesh.polygons.foreach_set('material_index',self.m)
        mesh.update()
        if mesh.validate(verbose=False):
            raise RuntimeError("体育馆接地组件网格校验失败")
        return mesh


def _surface(scene,original):
    src=original.data
    if (len(src.vertices)!=72 or len(src.polygons)!=54 or len(src.uv_layers)
            or len(src.materials)!=5 or src.shape_keys or original.modifiers
            or src.materials[1].name!="室内 · 水磨石"):
        raise RuntimeError("原边带网格已变化，请重新识别门边区域。")
    west,east,bed,rim,piers,inner,end=_measure(scene,original)
    g=_Build(src)
    edge=None
    revised=[]
    for k in range(9):
        coords=[tuple(src.vertices[i].co) for i in range(8*k,8*k+8)]
        faces=[src.polygons[i] for i in range(6*k,6*k+6)]
        slot=faces[0].material_index
        assert all(p.material_index==slot and
                   all(8*k<=i<8*k+8 for i in p.vertices) for p in faces)
        x0,x1,y0,y1,z0,z1=_bounds(coords)
        if slot==1 and x1<0:
            # Recess only the area that actually overlapped the west slab.
            assert x0<west.x1<x1 and west.y0<y0<west.y1<y1
            xy=[(west.x1,y0),(x1,y0),(x1,y1),(x0,y1),
                (x0,west.y1),(west.x1,west.y1)]
        elif slot==2 and y1<0:
            # The return of the same slab under the southern rim.
            assert x0<west.x1<x1 and y0<west.y0<y1<west.y1
            xy=[(x0,y0),(x1,y0),(x1,y1),(west.x1,y1),
                (west.x1,west.y0),(x0,west.y0)]
        elif slot==3 and y1<0:
            assert x0<west.x1<x1 and west.y0<y0<y1<west.y1
            xy=[(west.x1,y0),(x1,y0),(x1,y1),(west.x1,y1)]
        elif slot==1 and x0>0:
            assert x0<bed.x0<rim.x0<rim.x1<end<x1
            assert y0<rim.y0<rim.y1<y1
            xy=[(x0,y0),(x1,y0),(x1,rim.y0),(bed.x0,rim.y0),
                (bed.x0,rim.y1),(x1,rim.y1),(x1,y1),(x0,y1)]
            edge=x1
        else:
            g.add(coords,[[i-8*k for i in p.vertices]for p in faces],slot)
            continue
        g.prism(xy,z0,z1,slot)
        revised.append(k)
    if len(revised)!=4 or edge is None or not 1.0<edge-end<1.06:
        raise RuntimeError("东门坡口或西侧铺面尺寸不符。")
    # The door already has a two-piece threshold. Keep its top face exposed,
    # and bring the recessed bedding flush with the interior floor.
    g.box(bed.x0,rim.x0,rim.y0,rim.y1,bed.z1,0.,1)
    # Run the smooth stone transition from the OUTSIDE of the fixed bronze
    # frame to the end of the original perimeter. Do not alter the stairs.
    granite=g.slot("室内 · 浅花岗石")
    g.prism([(rim.x1,east.z1),(edge,east.z1),(end,0.),(rim.x1,0.)],
            rim.y0,rim.y1,granite,along_y=True)
    # Thin packing under the existing aluminium profiles. All twelve bronze
    # thresholds and seven outer trims remain at their original elevations.
    steel=g.slot("室内 · 门槛")
    for b in inner:
        g.box(b.x0+.0008,b.x1-.0008,b.y0+.0008,b.y1-.0008,0.,b.z0,steel)
    paint=g.slot("象牙白·窗框")
    for b in piers:
        a,c=b.x0+.0008,b.x1-.0008
        assert rim.x0<a<rim.x1<end<c<edge
        z=east.z1*(c-end)/(edge-end)
        g.prism([(a,0.),(end,0.),(c,z),(c,b.z0),(a,b.z0)],
                b.y0+.0008,b.y1-.0008,paint,along_y=True)
    info=dict(west_x=west.x1,west_lip=west.z1,inside_z=original.matrix_world.translation.z,
              east_z=original.matrix_world.translation.z+east.z1,east_drop=-east.z1,
              east_rim=[rim.x0,rim.x1],east_fall=[end,edge],
              east_width=rim.y1-rim.y0,profile_bases=len(piers),
              sill_bases=len(inner),retained_blocks=9-len(revised))
    return g.emit(),info


def _result(scene,ob,again):
    return dict(scene=scene.name,objects=[ob.name],vertices=len(ob.data.vertices),
                faces=len(ob.data.polygons),already_applied=again,
                original=_OLD,protected=list(_OLDS),
                **{k:(list(v) if hasattr(v,'to_list') else v)
                   for k,v in ob["衔接尺寸"].items()})


def _apply(scene):
    rooms=scene.collection.children.get(_ROOT)
    if not rooms or any(rooms.name in sc.collection.children for sc in bpy.data.scenes
                        if sc!=scene):
        raise RuntimeError("须在换好场馆外壳后处理独立的 31 室内分支。")
    others=[_scene(n) for n in _OLDS]
    if any(_OLD not in sc.objects or _NEW in sc.objects for sc in others):
        raise RuntimeError("原地板关联已变，请先核实室内分景。")
    installed=scene.objects.get(_NEW)
    if installed is not None:
        if installed.get(_TAG)!=_VERSION or _OLD in scene.objects:
            raise RuntimeError("已存在同名地板，取消重复替换。")
        return _result(scene,installed,True)
    if (bpy.data.objects.get(_NEW) or bpy.data.collections.get(_ALT)
            or bpy.data.collections.get(_SURFACE)):
        raise RuntimeError("已存在同名分支，请先核对。")
    origin=rooms.children[_HALL]
    parent=origin.children[_FLOOR]
    original=parent.objects[_OLD]
    if original!=scene.objects.get(_OLD) or original.children:
        raise RuntimeError("31 体育馆原地板归属发生变化。")
    mesh,info=_surface(scene,original)
    ob=original.copy()
    ob.data=mesh
    ob.name=_NEW
    ob[_TAG]=_VERSION
    ob["衔接尺寸"]=info
    ob["复原依据"]="仅用于合模的地面接缝。东门接坡和型材垫片按两侧模型高差拟合。"
    branch=origin.copy()
    branch.name=_ALT
    local=parent.copy()
    local.name=_SURFACE
    local.objects.unlink(original)
    local.objects.link(ob)
    branch.children.unlink(parent)
    branch.children.link(local)
    rooms.children.link(branch)
    rooms.children.unlink(origin)
    bpy.context.view_layer.update()
    if (_OLD in scene.objects or _NEW not in scene.objects or
            list(ob.users_scene)!=[scene]):
        rooms.children.link(origin)
        rooms.children.unlink(branch)
        raise RuntimeError("地板没有隔离到 31 场景，已恢复原分支。")
    return _result(scene,ob,False)


def apply():
    """Call once after outdoor.apply(...). Running again is a no-op."""
    scene=_scene("31")
    previous=bpy.context.window.scene
    try:
        bpy.context.window.scene=scene
        bpy.context.view_layer.update()
        return _apply(scene)
    finally:
        if previous!=scene:
            bpy.context.window.scene=previous
            bpy.context.view_layer.update()
