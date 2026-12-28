# SPDX-License-Identifier: GPL-3.0-or-later
"""Close two measured air gaps below the south gallery's lowest treads.

The sample, joint model and historical comparison share one large mesh.
Keep it intact. A separate pair of matching stones belongs to the live
views only. All levels below are world metres in the registered model.
"""
import bpy
from mathutils import Matrix, Vector
from kit import activate, scene, d

BASE='24 首层廊道 · 双嵌带与花岗石收边'
GROUP='24 · 11  南廊首级与路面接缝'
STONE='室内 · 浅花岗石'
# The rooms-only file omits the outdoor paving. Transfer the two bearings
# from the same coordinates in the joint file, which checks them directly.
LEVELS=(('西','入口硬地与楼前小径',.065892),('东','校园路 · 沥青与花岗石路缘',.074129))

def _check(ok,detail):
    if not ok:raise ValueError(detail)

def _name(side):return 'J5·南廊 · '+side+'短阶首级底托'

def _treads(base):
    """Select by stone, set of corners and lowest level, not mesh indices."""
    mesh=base.data
    bottom=min((base.matrix_world@Vector(v)).z for v in base.bound_box)
    result=[]
    for f in mesh.polygons:
        mat=mesh.materials[f.material_index]
        if mat.name!=STONE or len(f.vertices)!=4:continue
        xyz=[base.matrix_world@mesh.vertices[i].co for i in f.vertices]
        if max(abs(v.z-bottom)for v in xyz)>.00002:continue
        x0,x1=sorted({v.x for v in xyz})
        y0,y1=sorted({v.y for v in xyz})
        _check(1.93<x1-x0<1.96 and .30<y1-y0<.32,'Unexpected tread footprint')
        result.append((x0,x1,y0,y1,xyz[0].z,mat))
    _check(len(result)==2,'Expected two lowest granite faces')
    return sorted(result,key=lambda footprint:footprint[0])

def _place(col,base,footprint,side,z):
    x0,x1,y0,y1,h,mat=footprint
    _check(.02<h-z<.04,'Review south stair registration')
    origin=Vector(((x0+x1)/2,(y0+y1)/2,z))
    pts=[Vector((x,y,k))-origin for k in (z,h)for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
    faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    name=_name(side)
    mesh=d.meshes.new(name)
    mesh.from_pydata(pts,[],faces)
    mesh.materials.append(mat)
    mesh.update()
    obj=d.objects.new(name,mesh)
    col.objects.link(obj)
    obj.parent=base
    obj.matrix_parent_inverse=base.matrix_world.inverted_safe()
    obj.matrix_basis=Matrix.Translation(origin)
    obj['依据']='首级底与校内铺地实测模型高差，保留六级踏面原标高。'
    obj['接地标高_m']=z
    return obj

def _cast(o,x,y,z,sign):
    inv=o.matrix_world.inverted_safe()
    hit,point,_,_=o.ray_cast(inv@Vector((x,y,z)),inv.to_3x3()@Vector((0,0,sign)),distance=.5)
    _check(hit,('Missing contact',o.name,x,y))
    return (o.matrix_world@point).z

def _live(full):return ('24','25','31') if full else ('24','25')

def apply(full):
    prior=bpy.context.window.scene
    try:
        s=activate('24')
        base=s.objects[BASE]
        _check(GROUP not in d.collections and all(_name(k)not in d.objects for k,_,_ in LEVELS),
               'South stair repair already present')
        feet=_treads(base)
        col=d.collections.new(GROUP)
        for n in _live(full):scene(n).collection.children.link(col)
        for footprint,(side,_,z)in zip(feet,LEVELS):_place(col,base,footprint,side,z)
        bpy.context.view_layer.update()
        added=[_name(k)for k,_,_ in LEVELS]
        return dict(original=BASE,retired=[],objects=added,groups={GROUP:added},
                    live=list(_live(full)),checks=_verify(s,full))
    finally:
        bpy.context.window.scene=prior
        bpy.context.view_layer.update()

def _verify(s,full):
    base=s.objects[BASE]
    _check(scene('37').objects[BASE]==base,'Original gallery lost')
    if full:_check(scene('36').objects[BASE]==base,'Historical comparison lost')
    expected={scene(n)for n in _live(full)}
    checks=[]
    for ft,(side,paving,z)in zip(_treads(base),LEVELS):
        x0,x1,y0,y1,h,mat=ft
        support=s.objects[_name(side)]
        _check(set(support.users_scene)==expected and support.parent==base and support.visible_get(),
               'Incorrect scene links '+side)
        mesh=support.data
        _check(len(mesh.vertices)==8 and len(mesh.polygons)==6 and mesh.materials[0]==mat,
               'Stone changed '+side)
        pts=[support.matrix_world@v.co for v in mesh.vertices]
        for target in [(x,y,height)for x in (x0,x1)for y in (y0,y1)for height in (z,h)]:
            _check(min((v-Vector(target)).length for v in pts)<.00001,('Stone bounds',side,target))
        mismatch=0.
        for i in range(17):
            x=x0+.005+(x1-x0-.010)*i/16
            for j in range(5):
                y=y0+.006+(y1-y0-.016)*j/4
                upper=_cast(base,x,y,h-.005,1)
                top=_cast(support,x,y,h+.005,-1)
                low=_cast(support,x,y,z-.005,1)
                bearing=_cast(s.objects[paving],x,y,h-.005,-1)if full else z
                mismatch=max(mismatch,abs(upper-top),abs(low-bearing))
        _check(mismatch<.00002,('Review paving levels',side,mismatch))
        checks.append(dict(side=side,new=support.name,unchanged=base.name,pavement=paving,
                           width_m=round(x1-x0,6),depth_m=round(y1-y0,6),
                           prior_bottom_m=round(h,6),bearing_m=z,closed_mm=round((h-z)*1000,3),
                           ground_mode='mesh'if full else 'joint datum',probes=85,
                           max_contact_error_mm=round(mismatch*1000,5)))
    return checks

def verify(full):
    prior=bpy.context.window.scene
    try:return _verify(activate('24'),full)
    finally:
        bpy.context.window.scene=prior
        bpy.context.view_layer.update()
