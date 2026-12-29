# SPDX-License-Identifier: GPL-3.0-or-later
"""Close small gaps in the dormitory door hardware and east balcony.
Call apply() on scene 01 immediately after entrance_fix.apply().
"""
import math
import bpy
from mathutils import Matrix, Vector

_TAG = "hz2_joint130_dorm_detail"
_DOORS = ("门扇与拉手.065", "门扇与拉手.066")
_RAIL = "J3·二公寓·阳台与挑檐"
_LABELS = ("J2·公寓西栋·拉手回接", "J2·公寓东栋·拉手回接",
           "J2·公寓东栋·错层栏杆接头")


def _parts(ob, materials):
    # Find the connected metal blocks and door panes by the existing slots.
    slots = {j:m for j,m in enumerate(ob.data.materials) if m and m.name in materials}
    neighbors, mat = {}, {}
    for p in ob.data.polygons:
        if p.material_index not in slots:
            continue
        inds = tuple(p.vertices)
        for i in inds:
            neighbors.setdefault(i,set()).update(inds)
            mat[i] = slots[p.material_index]
    mx = ob.matrix_world
    while neighbors:
        first = next(iter(neighbors))
        todo,seen = {first},set()
        while todo:
            i = todo.pop()
            seen.add(i)
            todo.update(neighbors.pop(i)-seen)
        v = [mx @ ob.data.vertices[i].co for i in seen]
        bounds = [fn(p[k] for p in v) for fn in (min,max) for k in range(3)]
        yield (*bounds,mat[first])


class _Fix:
    def __init__(self, src, label):
        self.src, self.label = src, label
        self.v, self.f, self.m, self.i = [], [], [], []

    def add(self, v, faces, material):
        if material not in self.m:
            self.m.append(material)
        k = len(self.v)
        self.v.extend(v)
        for f in faces:
            self.f.append(tuple(k+j for j in f))
            self.i.append(self.m.index(material))

    def mount(self,x,z,back,pane,mat):
        # One closed post with a small flared foot. Both ends embed in the
        # original geometry. No cutout is needed in the shared door mesh.
        profile = ((back-.006,.011),(pane-.009,.011),(pane-.009,.015),
                   (pane-.007,.017),(pane+.004,.017))
        n = 12
        v = [(x+r*math.cos(j*math.tau/n),y,z+r*math.sin(j*math.tau/n))
             for y,r in profile for j in range(n)]
        faces = [tuple(range(n)),tuple(reversed(range(len(v)-n,len(v))))]
        for k in range(0,len(v)-n,n):
            for j in range(n):
                i,q = k+j,k+(j+1)%n
                faces.append((i,i+n,q+n,q))
        self.add(v,faces,mat)

    def emit(self, note):
        centre = Vector(tuple(sum(p[k]for p in self.v)/len(self.v)for k in range(3)))
        me = bpy.data.meshes.new(self.label)
        me.from_pydata([Vector(v)-centre for v in self.v],[],self.f)
        for mat in self.m:
            me.materials.append(mat)
        me.polygons.foreach_set("material_index",self.i)
        me.update()
        uv = me.uv_layers.new(name="公制投影")
        for p in me.polygons:
            axis = max(range(3),key=lambda j:abs(p.normal[j]))
            for i in p.loop_indices:
                v = me.vertices[me.loops[i].vertex_index].co
                uv.data[i].uv = ((v.y,v.z),(v.x,v.z),(v.x,v.y))[axis]
        me.update()
        if me.validate(verbose=False):
            bpy.data.meshes.remove(me)
            raise RuntimeError("门区连接件网格异常 "+self.label)
        ob = bpy.data.objects.new(self.label,me)
        for col in self.src.users_collection:
            col.objects.link(ob)
        ob.parent = self.src
        ob.matrix_parent_inverse = self.src.matrix_world.inverted_safe()
        ob.matrix_basis = Matrix.Translation(centre)
        ob[_TAG] = 1
        ob["依据"] = note
        return dict(name=ob.name,faces=len(self.f),vertices=len(self.v))


def _door(fix):
    pulls = list(_parts(fix.src,{"不锈钢"}))
    panes = list(_parts(fix.src,{"玻璃·暗面","推窗·水蓝"}))
    if len(pulls)!=4:
        raise RuntimeError("公寓拉手数量有变")
    gaps = []
    for a,b,c,d,e,f,mat in pulls:
        x = .5*(a+d)
        if not (.034<d-a<.036 and .50<f-c<.51 and .070<e-b<.073 and 1.66<c<1.67):
            raise RuntimeError("拉手比例或高度有变")
        hit = min((q[1]for q in panes if q[0]<x<q[3] and q[2]<c<f<q[5] and q[1]>e),
                  default=0.)
        if not .070<hit-e<.078:
            raise RuntimeError("拉手与玻璃间隙已有调整")
        for z in (c+.049,f-.049):
            fix.mount(x,z,e,hit,mat)
        gaps.append(round((hit-e)*1000,2))
    return gaps


def _railing(fix,objects):
    bars = [b for b in _parts(fix.src,{"铝合金"})
            if 34.08<b[0]<34.13 and 18.47<b[2]<18.51 and b[3]-b[0]>1.1]
    low = list(_parts(objects['护栏.181'],{"铝合金"}))
    high = list(_parts(objects['护栏.187'],{"铝合金"}))
    if len(bars)!=1 or not low or not high:
        raise RuntimeError("东栋错层栏杆无法定位")
    bar = bars[0]
    handrail = max(low,key=lambda b:b[5])
    post = max((b for b in low if b[5]-b[2]>.15),key=lambda b:b[3])
    gap = bar[2]-handrail[5]
    touch = any(all(b[k]<bar[k+3] and b[k+3]>bar[k]for k in range(3))for b in high)
    if not (.065<gap<.067 and touch):
        raise RuntimeError("东栋横杆断口或右端搭接有变")
    # A short return to the terminal upright of the lower rail.
    x0 = max(post[0],handrail[0],bar[0])+.005
    x1 = min(post[3],handrail[3],bar[3])-.003
    y0 = max(post[1],handrail[1],bar[1])+.004
    y1 = min(post[4],handrail[4],bar[4])-.004
    if not (.02<x1-x0<.03 and .02<y1-y0<.03):
        raise RuntimeError("东栋栏杆端柱已移位")
    pts = [(x,y,z)for z in (post[5]-.006,bar[2]+.006)
           for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
    fix.add(pts,((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)),bar[6])
    return round(gap*1000,2)


def apply():
    bpy.context.view_layer.update()
    objs = bpy.context.scene.objects
    existing = [bpy.data.objects.get(label)for label in _LABELS]
    if any(existing):
        if not all(o and o.get(_TAG)==1 and o.name in objs for o in existing):
            raise RuntimeError("门区连接件有重名或缺失")
        return dict(already_applied=True,objects=list(_LABELS))
    parts = [_Fix(objs[n],label)for n,label in zip((*_DOORS,_RAIL),_LABELS)]
    gaps = [_door(g)for g in parts[:2]]
    step = _railing(parts[2],objs)
    notes = ["在原竖拉手背后补上下短接件，按原门玻璃位置接平。尺寸依原件估计。"]*2
    notes.append("接通错层横杆下缘和相邻端柱。沿用铝材，未移动原护栏。")
    stats = [g.emit(t)for g,t in zip(parts,notes)]
    bpy.context.view_layer.update()
    return dict(objects=list(_LABELS),parts=stats,door_gaps_mm=gaps,rail_gap_mm=step,
                vertices=sum(s['vertices']for s in stats),faces=sum(s['faces']for s in stats))
