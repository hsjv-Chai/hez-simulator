# SPDX-License-Identifier: GPL-3.0-or-later
"""Reuse the slanted cut, local registration and linked mesh data of scene 32."""
from roomkit import *
import numpy as np

def reference_planes():
    activate('32')
    ref=d.collections[CUT]
    bank=[]
    for o in ref.objects:
        if o.type!='MESH' or not o.name.startswith('剖 · 24 '):continue
        m=o.data
        mats={i for i,t in enumerate(m.materials)if t and t.name=='室内 · 剖切线'}
        if not mats:continue
        for p in m.polygons:
            if p.material_index not in mats:continue
            n=(o.matrix_world.to_3x3()@p.normal).normalized()
            if .988<n.z<.994 and n.x<-.10 and -.072<n.y<-.024:
                bank.extend(list(o.matrix_world@m.vertices[i].co)for i in p.vertices)
    a=np.asarray(bank,dtype=float);assert len(a)>60
    b=np.c_[a[:,:2],np.ones(len(a))]
    ok=np.ones(len(a),dtype=bool)
    for _ in range(3):
        t=np.linalg.lstsq(b[ok],a[ok,2],rcond=None)[0]
        ok=np.abs(b@t-a[:,2])<.0005
    assert ok.sum()>.94*len(ok)
    n=Vector((-t[0],-t[1],1)).normalized()
    pt=Vector((0.,0.,float(t[2])))
    side0=d.objects['剖 · 24 邻间外立面 -1']
    side1=d.objects['剖 · 24 邻间外立面 1']
    xmin=min((side0.matrix_world@v.co).x for v in side0.data.vertices)
    xmax=max((side1.matrix_world@v.co).x for v in side1.data.vertices)
    assert -4.38<xmin<-4.36 and 7.13<xmax<7.16
    activate('24')
    return [(n,pt.dot(n)),(Vector((-1.,0,0)),-xmin),(Vector((1.,0,0)),xmax)]

def clip_data(source,planes):
    m=source.data.copy();m.name='J4·剖面·'+source.name
    ix=slot(m,material('室内 · 剖切线'))
    W=source.matrix_world.copy()
    inv=W.inverted_safe()
    bm=bmesh.new()
    try:
        bm.from_mesh(m)
        for n,c in planes:
            u=(W.to_3x3().transposed()@n).normalized()
            a=inv@(c*n)
            if all((v.co-a).dot(u)<=.000004 for v in bm.verts):continue
            result=bmesh.ops.bisect_plane(bm,geom=[*bm.verts,*bm.edges,*bm.faces],
                                         plane_co=a,plane_no=u,dist=.000005,clear_outer=True)
            edge=[e for e in result['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_valid and e.is_boundary]
            if edge:
                faces=bmesh.ops.holes_fill(bm,edges=edge,sides=0)['faces']
                for face in faces:
                    face.normal_update()
                    if face.normal.dot(u)<0:face.normal_flip()
                    face.material_index=ix;face.smooth=False
        bm.normal_update();bm.to_mesh(m)
    finally:bm.free()
    m.update()
    return m

def sync(r,planes,rebuilt):
    activate('24')
    # Make separate mesh data for original cutaway objects. Old UV maps are kept.
    rows={}
    for src in rebuilt:
        name='剖 · '+src.name
        if name not in d.objects:continue
        dst=d.objects[name]
        assert dst.parent==src.parent
        dst.data.use_fake_user=True
        dst['HZ2_剖面旧网格']=dst.data.name
        dst.data=clip_data(src,planes)
        dst.matrix_parent_inverse=src.matrix_parent_inverse.copy()
        dst.matrix_basis=src.matrix_basis.copy()
        rows[name]=len(dst.data.vertices)
    cuts=[]
    for src in r.items:
        # Some short parts are linked to both views. Cut only where required.
        a,b=planes[0]
        f=[(src.matrix_world@v.co).dot(a)-b for v in src.data.vertices]
        if max(f)<.000005:
            if src.name not in r.cut.objects:r.cut.objects.link(src)
            continue
        if src.name in r.cut.objects:r.cut.objects.unlink(src)
        if min(f)>.000005:continue
        dst=src.copy();dst.name='剖 · '+src.name
        dst.data=clip_data(src,planes)
        r.cut.objects.link(dst)
        cuts.append(dst.name)
    s=activate('32')
    for n in [*cuts,*rows]:
        o=s.objects[n]
        assert len(o.data.vertices)>0
        for a,b in planes:
            extra=max((o.matrix_world@v.co).dot(a)-b for v in o.data.vertices)
            if extra>.0002:raise ValueError((n,extra))
    s['HZ2_教室剖面']='依原剖切线重算门窗、帘布、教学设施和立柜，斜面以上不显示。原游泳池仅作历史剖面。'
    activate('24')
    return dict(planes=[[list(n),cut] for n,cut in planes],restored=rows,partial=cuts)
