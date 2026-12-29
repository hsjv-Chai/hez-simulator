# SPDX-License-Identifier: GPL-3.0-or-later
"""Small geometry toolkit for the joint survey. All dimensions are in metres.
No project-supplied text blocks are executed. Source objects are never written to disk.
"""
import bpy
import bmesh
from math import sin,cos,pi
from mathutils import Vector,Matrix

d=bpy.data

def scene(number):
    return next(s for s in d.scenes if s.name.startswith(number+' '))

def activate(number):
    s=scene(number)
    bpy.context.window.scene=s
    bpy.context.view_layer.update()
    return s

def material(name,rgb=None,roughness=.55,metal=.0):
    m=d.materials.get(name)
    if m:return m
    if rgb is None:raise KeyError(name)
    m=d.materials.new(name)
    m.diffuse_color=(*rgb,1)
    m.roughness=roughness
    m.metallic=metal
    if not m.node_tree:m.use_nodes=True
    if m.node_tree:
        b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if b:
            b.inputs['Base Color'].default_value=(*rgb,1)
            b.inputs['Roughness'].default_value=roughness
            b.inputs['Metallic'].default_value=metal
    return m

def joint_obj(name,data,ref,origin,extra=()):
    if name in d.objects:raise RuntimeError('Duplicate object name '+name)
    obj=d.objects.new(name,data)
    for col in set(ref.users_collection).union(extra):
        col.objects.link(obj)
    obj.parent=ref.parent
    P=Matrix.Translation(Vector(origin))
    if ref.parent:
        obj.matrix_parent_inverse=ref.parent.matrix_world.inverted_safe()
    obj.matrix_basis=P
    obj['HZ2_来源']='联合校正 | 现场照片与视频人工量测'
    obj['HZ2_基准']=ref.name
    return obj

def park(o,group='J0 · 存档 | 外观校正前'):
    """Keep an intact, unlinked fallback. It is absent from all live scenes."""
    col=d.collections.get(group)
    if col is None:
        col=d.collections.new(group)
        col.use_fake_user=True
        col.hide_render=True
        col.hide_viewport=True
    o['HZ2_旧集合']=' | '.join(sorted(k.name for k in o.users_collection))
    for c in list(o.users_collection):c.objects.unlink(o)
    col.objects.link(o)

def trim(o,drop):
    """Remove complete disjoint pieces from a copy and keep all original vertex data."""
    mat=o.matrix_world.copy()
    old=o.data
    inds={v.index for v in old.vertices if drop(mat@v.co,v.index)}
    if not 0<len(inds)<len(old.vertices):
        raise RuntimeError('Invalid trim '+o.name)
    for f in old.polygons:
        flags=[i in inds for i in f.vertices]
        if any(flags) and not all(flags):raise RuntimeError('Split face '+o.name)
    new=old.copy()
    new.name='J0·'+old.name
    bm=bmesh.new()
    try:
        bm.from_mesh(new)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm,geom=[bm.verts[i] for i in inds],context='VERTS')
        bm.to_mesh(new)
    finally:bm.free()
    new.update()
    o.data=new
    return len(inds)

class Shape:
    """Independent closed solids grouped by editable construction system."""
    def __init__(self):
        self.verts=[]
        self.faces=[]
        self.mats=[]
        self.indices=[]
        self.smooth=[]
    def solid(self,vs,fs,mat,smooth=()):
        if isinstance(mat,str):mat=material(mat)
        if mat not in self.mats:self.mats.append(mat)
        k=self.mats.index(mat)
        n=len(self.verts)
        self.verts.extend(vs)
        for i,face in enumerate(fs):
            self.faces.append(tuple(n+j for j in face))
            self.indices.append(k)
            self.smooth.append(i in smooth)
    def box(self,x,y,z,a,b,c,mat):
        if min(a,b,c)<=0:raise ValueError((x,y,z,a,b,c))
        vs=[(x+i*a*.5,y+j*b*.5,z+k*c*.5) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        self.solid(vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
    def rod(self,start,end,r,mat,n=10,r2=None):
        a,b=Vector(start),Vector(end)
        w=b-a
        if w.length<1e-5:raise ValueError('Zero length')
        w.normalize()
        u=w.orthogonal().normalized()
        v=w.cross(u)
        t=[u*cos(i*2*pi/n)+v*sin(i*2*pi/n) for i in range(n)]
        vs=[tuple(a+r*q)for q in t]+[tuple(b+(r if r2 is None else r2)*q)for q in t]
        fs=[(i,(i+1)%n,n+(i+1)%n,n+i)for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))]
        self.solid(vs,fs,mat,range(n))
    def shell(self,A,B,mat,smooth=()):
        # Matching planar outlines, CCW as viewed from B towards A.
        assert len(A)==len(B)
        n=len(A)
        self.solid(list(A)+list(B),[(i,(i+1)%n,n+(i+1)%n,n+i)for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))],mat,smooth)
    def finish(self,name,ref,origin,extra=()):
        m=d.meshes.new(name)
        for mat in self.mats:m.materials.append(mat)
        m.from_pydata([(p[0]-origin[0],p[1]-origin[1],p[2]-origin[2])for p in self.verts],[],self.faces)
        m.polygons.foreach_set('material_index',self.indices)
        m.polygons.foreach_set('use_smooth',self.smooth)
        if m.validate(verbose=False):raise ValueError('Corrected mesh '+name)
        m.update()
        return joint_obj(name,m,ref,origin,extra)
