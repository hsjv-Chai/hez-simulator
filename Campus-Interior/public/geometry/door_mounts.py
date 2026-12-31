# SPDX-License-Identifier: GPL-3.0-or-later
"""Anchor loose exterior pull handles to the actual door pane, in local space.

The default building doors share meshes between storeys. Add a child mesh
per assembly, inheriting the parent's placement and memberships. Preserve
the original glass, UVs and hardware. Two dormitory doors have custom ties.
"""
from math import cos,sin,tau
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from kit import activate,scene,d,bpy,Shape

START='门扇与拉手'
DORMS=(START+'.065',START+'.066')
PREFIX='J0·拉手安装件 | '


def glass(o):
    m=o.data
    return BVHTree.FromPolygons([v.co for v in m.vertices],
        [tuple(p.vertices)for p in m.polygons if m.materials[p.material_index].name in ('推窗·水蓝','玻璃·暗面')])


def guides(o):
    m=o.data
    links={}
    for p in m.polygons:
        if m.materials[p.material_index].name!='不锈钢':continue
        ids=list(p.vertices)
        for i in ids:links.setdefault(i,set()).update(ids)
    plane=glass(o)
    while links:
        step={min(links)}
        seen=set()
        while step:
            index=step.pop()
            seen.add(index)
            step.update(links.pop(index)-seen)
        assert len(seen)==8
        v=[m.vertices[i].co for i in sorted(seen)]
        x=sum(q.x for q in v)/8
        y=max(q.y for q in v)
        bottom=min(q.z for q in v)
        top=max(q.z for q in v)
        assert .49<top-bottom<.52
        for z in (bottom+.049,top-.049):
            p=Vector((x,y,z))
            hit=plane.ray_cast(p,Vector((0.,1.,0.)),.16)[0]
            if hit is None or not .07<hit.y-y<.078:
                raise ValueError(('Door or glass changed',o.name))
            yield x,y,z,hit.y


def stud(part,x,y,z,t):
    # A round pin with a slightly flared shoulder at the glass.
    rings=[(y-.004,.010),(t-.014,.010),(t-.009,.015),(t-.006,.016),(t+.002,.016)]
    n=12
    pts=[(x+r*cos(tau*j/n),u,z+r*sin(tau*j/n))for u,r in rings for j in range(n)]
    faces=[tuple(range(n)),tuple(reversed(range(len(pts)-n,len(pts))))]
    for a in range(0,len(pts)-n,n):
        for j in range(n):
            i,k=a+j,a+(j+1)%n
            faces.append((i,i+n,k+n,k))
    part.solid(pts,faces,'不锈钢',range(2,len(faces)))


def apply():
    s=activate('01')
    doors=sorted([o for o in s.objects if o.type=='MESH'and o.name.startswith(START)
                  and not o.hide_viewport and o.name not in DORMS],key=lambda o:o.name)
    assert len(doors)==84
    mesh_map={}
    items=[]
    for o in doors:
        tag=o.name.split('.')[-1] if '.'in o.name else '000'
        name=PREFIX+tag
        markers=list(guides(o))
        key=tuple(tuple(round(x,6) for x in r) for r in markers)
        if key in mesh_map:
            member=d.objects.new(name,mesh_map[key])
            for col in o.users_collection:col.objects.link(member)
        else:
            part=Shape()
            for vals in markers:stud(part,*vals)
            member=part.finish(name,o,(0.,0.,0.))
            mesh_map[key]=member.data
        member.parent=o
        member.matrix_parent_inverse=Matrix.Identity(4)
        member.matrix_basis=Matrix.Identity(4)
        member['HZ2_来源']='补齐原拉手与玻璃之间的空隙，固定件样式和直径为推定。'
        member['HZ2_基准']=o.name
        items.append(dict(parent=o.name,name=member.name,handles=len(markers)//2,
                          gap_local_m=round(markers[0][3]-markers[0][1],6)))
    bpy.context.view_layer.update()
    return dict(doors=items,assemblies=len(items),studs=sum(2*t['handles'] for t in items),
                profiles=len(mesh_map))


def verify(report):
    count=0
    span=[]
    for item in report['doors']:
        o=d.objects[item['parent']]
        member=d.objects[item['name']]
        if member.parent!=o or set(member.users_collection)!=set(o.users_collection):
            raise ValueError('Detached mount '+member.name)
        assert all(abs(member.matrix_world[i][j]-o.matrix_world[i][j])<.00005
                   for i in range(4) for j in range(4))
        markers=list(guides(o))
        v=member.data.vertices
        assert len(v)==60*len(markers)
        for j,(x,y,z,t) in enumerate(markers):
            a,b=[sum((v[60*j+i+l].co for i in range(12)),Vector((0.,0.,0.)))/12.
                 for l in (0,48)]
            assert max(abs(a.x-x),abs(a.z-z),abs(b.x-x),abs(b.z-z))<.00002
            assert .0039<y-a.y<.0041 and .0019<b.y-t<.0021
            span.append((o.matrix_world.to_3x3()@Vector((0.,t-y,0.))).length)
            count+=1
    assert count==report['studs']==324 and report['assemblies']==84
    return dict(door_objects=len(report['doors']),handles=count//2,mounts=count,
                gap_m=[round(min(span),6),round(max(span),6)])
