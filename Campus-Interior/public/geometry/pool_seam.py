# SPDX-License-Identifier: GPL-3.0-or-later
"""泳馆与教师公寓墙脚、砖垛与三根排水管的现况接缝。先执行 pool_conflicts。"""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

_APT = '沿游泳馆的窄楼'
_POOL = 'J3·泳馆·外墙和东南低翼'
_LIVE = 'J3·泳馆接缝·教师公寓外壳'
_WALL = 'J3·泳馆接缝·外墙和东南低翼'
_TARGETS = ('J3·泳馆·拱下玻璃带','J3·泳馆·浅拱金属屋面与檐沟',
            'J3·泳馆·东南侧向凹口','J3·泳馆·四跨深窗与砖带','J3·泳馆·八道弧形天窗')
_REVEAL = 89.979
_LEDGE = 11.822
_WEST = 11.836
_SOUTH = 10.132


def _bounds(points):
    return [f(p[i] for p in points) for f in (min,max) for i in range(3)]


def _round(points):
    return [round(t,5) for t in points]


def _mesh_parts(mesh):
    parents = list(range(len(mesh.vertices)))
    def root(i):
        while parents[i]!=i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i
    for e in mesh.edges:
        a,b = e.vertices
        parents[root(b)] = root(a)
    groups = {}
    for p in mesh.polygons:
        groups.setdefault(root(p.vertices[0]),[]).append(p)
    for fs in groups.values():
        yield sorted({i for p in fs for i in p.vertices}),fs


class _Copy:
    """保留未变整件的面序、纹理坐标和材质引用。新台阶断面独立做公制投影。"""
    def __init__(self,source):
        self.source = source
        self.mesh = source.data
        self.inv = source.matrix_world.inverted()
        self.world = [source.matrix_world@v.co for v in self.mesh.vertices]
        self.points = []
        self.faces = []
        self.refs = []

    def old(self,ids,faces,points=None):
        remap = {i:j+len(self.points) for j,i in enumerate(ids)}
        if points is None:
            self.points.extend(self.mesh.vertices[i].co.copy() for i in ids)
        else:
            self.points.extend(self.inv@v for v in points)
        for face in faces:
            self.faces.append(tuple(remap[i] for i in face.vertices))
            self.refs.append((face.material_index,face))

    def pier(self,bb,mat):
        x,y,z,X,Y,Z = bb
        contour = [(_REVEAL,z),(X,z),(X,Z),(x,Z),(x,_LEDGE),(_REVEAL,_LEDGE)]
        loops = []
        for t in (y,Y):
            loops.append(tuple(range(len(self.points),len(self.points)+6)))
            self.points.extend(self.inv@Vector((u,t,h)) for u,h in contour)
        a,b = loops
        self.faces.extend([a,b[::-1]])
        for i in range(6):
            j = (i+1)%6
            self.faces.append((a[i],b[i],b[j],a[j]))
        self.refs.extend([(mat,None)]*8)

    def emit(self,name):
        old = self.mesh
        m = bpy.data.meshes.new(name)
        m.from_pydata(self.points,[],self.faces)
        for mat in old.materials:
            m.materials.append(mat)
        for p,(slot,source) in zip(m.polygons,self.refs):
            p.material_index = slot
            if source is not None:
                p.use_smooth = source.use_smooth
        m.update()
        for layer in old.uv_layers:
            dest = m.uv_layers.new(name=layer.name,do_init=False)
            for poly,(_,ref) in zip(m.polygons,self.refs):
                if ref is not None:
                    for i,j in zip(ref.loop_indices,poly.loop_indices):
                        dest.uv[j].vector = layer.uv[i].vector
                else:
                    normal = poly.normal
                    a = (Vector((1,0,0)) if abs(normal.z)>.9
                         else Vector((0,0,1)).cross(normal).normalized())
                    b = normal.cross(a).normalized()
                    for j in poly.loop_indices:
                        p = m.vertices[m.loops[j].vertex_index].co
                        dest.uv[j].vector = a.dot(p),b.dot(p)
            dest.active_render = layer.active_render
        m.update()
        if m.validate(verbose=False,clean_customdata=False) or any(p.area<1.e-8 for p in m.polygons):
            raise ValueError('接缝面异常 '+name)
        obj = self.source.copy()
        obj.data = m
        obj.name = name
        obj['HZ2_基准'] = self.source.name
        obj['HZ2_来源'] = '沿用实测拱边和东南平顶，消除相邻墙柱及雨管的实体穿插。'
        obj['推定'] = '墙间留量、落水管出水端高度按可见屋面几何近似。'
        return obj


def _teacher(source):
    top = _Copy(source)
    changes = dict(foot=0,walls=0,west_pipes=[],south_pipes=[],discarded_clamps=0,adjusted_clamps=0)
    for ids,faces in _mesh_parts(source.data):
        points = [top.world[i].copy() for i in ids]
        b = _bounds(points)
        x,y,z,X,Y,Z = b
        tag = source.data.materials[faces[0].material_index].name
        west = x<89.80 and X<90 and 189.60<y<235
        south = 90.46<x<90.55 and 188.73<y<188.80 and X<90.65
        if tag=='砂岩·米色' and x<89.91 and z<0:
            for p in points:
                if p.x<89.94:
                    p.x = _REVEAL
            changes['foot'] += 1
        elif tag=='面砖·暖陶' and x<89.8 and Z>18. and z<3.:
            top.pier(b,faces[0].material_index)
            changes['walls'] += 1
            continue
        elif tag=='雨水管' and z<.1 and Z>18. and (west or south):
            low = _WEST if west else _SOUTH
            for p in points:
                if p.z<.1:
                    p.z = low
            changes['west_pipes' if west else 'south_pipes'].append(
                dict(before=_round(b),after=_round(_bounds(points))))
        elif tag=='不锈钢' and (west or south):
            if Z<(_WEST if west else _SOUTH):
                changes['discarded_clamps'] += 1
                continue
            for p in points:
                if west and p.x>89.73:
                    p.x = 89.802
                if south and p.y>188.94:
                    p.y = 189.005
            changes['adjusted_clamps'] += 1
        else:
            top.old(ids,faces)
            continue
        top.old(ids,faces,points)
    if (changes['foot']!=1 or changes['walls']!=6 or len(changes['west_pipes'])!=2
            or len(changes['south_pipes'])!=1 or changes['discarded_clamps']!=12
            or changes['adjusted_clamps']!=6):
        raise ValueError('教师公寓接缝与源版本不符 '+str(changes))
    return top.emit(_LIVE),changes


def _pool(source):
    wall = _Copy(source)
    dropped = []
    for ids,faces in _mesh_parts(source.data):
        b = _bounds([wall.world[i] for i in ids])
        tag = source.data.materials[faces[0].material_index].name
        if tag in ('面砖·暖陶','压顶·银灰') and b[0]>89.91 and 200.<b[1]<235.:
            dropped.append(dict(material=tag,bounds=_round(b)))
            continue
        wall.old(ids,faces)
    if len(dropped)!=10 or sum(item['material']=='面砖·暖陶' for item in dropped)!=5:
        raise ValueError('泳馆原东柱范围与源版本不符')
    return wall.emit(_WALL),dropped


def _tree(obj,filter_name=None):
    vertices = [obj.matrix_world@v.co for v in obj.data.vertices]
    faces = [list(f.vertices)for f in obj.data.polygons
             if filter_name is None or obj.data.materials[f.material_index].name==filter_name]
    return BVHTree.FromPolygons(vertices,faces)


def _test(apartment,wall):
    scene = bpy.context.scene
    t = _tree(apartment)
    pairs = {}
    for o in (wall,*(scene.objects[name] for name in _TARGETS)):
        pairs[o.name] = len(t.overlap(_tree(o)))
    return pairs


def apply():
    """激活 01，在 pool_conflicts.apply() 后、join_pool() 前应用。"""
    scene = bpy.context.scene
    if not scene.name.startswith('01 '):
        raise RuntimeError('请先选择场景 01')
    if all(n in scene.objects for n in (_LIVE,_WALL)):
        return dict(status='already_applied',objects=[_LIVE,_WALL])
    if ('J3·泳馆接缝·铝合金窗组.1592' not in scene.objects
            or any(n in bpy.data.objects for n in (_LIVE,_WALL))):
        raise RuntimeError('先完成泳馆和窗机校正，或核对是否有不完整副本')
    bpy.context.view_layer.update()
    apt,body = [scene.objects[n] for n in (_APT,_POOL)]
    if len(apt.data.vertices)!=816 or len(body.data.vertices)!=864:
        raise ValueError('泳馆墙角输入版本不符')
    parents = [bpy.data.collections[c]for c in ('教师公寓','游泳馆')]
    for source,col in zip((apt,body),parents):
        if len(source.users_collection)<2 or source.name not in col.objects:
            raise RuntimeError('需要沿用原始独立存档 '+source.name)
    protected = {s:snapshot(s) for s in bpy.data.scenes if s.name[:2] in ('26','31','34','36')}
    prior = _test(apt,body)
    current,report = _teacher(apt)
    wall,missing = _pool(body)
    try:
        for source,target,col in zip((apt,body),(current,wall),parents):
            col.objects.link(target)
            col.objects.unlink(source)
        bpy.context.view_layer.update()
        after = _test(current,wall)
        if any(after.values()):
            raise ValueError('接缝仍有相交 '+str(after))
        if (any(n in scene.objects for n in (_APT,_POOL))
                or any(snapshot(s)!=state for s,state in protected.items())):
            raise ValueError('现况或历史成员检查未通过')
    except Exception:
        for source,target,col in zip((apt,body),(current,wall),parents):
            if source.name not in col.objects:
                col.objects.link(source)
            bpy.data.objects.remove(target,do_unlink=True)
        bpy.context.view_layer.update()
        raise
    return dict(status='ok',objects=[current.name,wall.name],preserved=[apt.name,body.name],
                fresh_faces=[len(o.data.polygons) for o in (current,wall)],changes=report,
                buried_pillars_and_caps=missing,before_bvh_pairs=prior,after_bvh_pairs=after,
                hidden_wall_x=_REVEAL,upper_return_z=_LEDGE)


def snapshot(s):
    return tuple(sorted((ob.name,ob.as_pointer()) for ob in s.objects))
