# SPDX-License-Identifier: GPL-3.0-or-later
"""Clearance checks on saved Blender meshes, independent of vertex or face order.
A profile is a sequence of (northing, west edge x, paving level) in metres.
"""
import numpy as np
from mathutils.bvhtree import BVHTree


def require(test,reason):
    if not test:
        raise ValueError(reason)


def clipped(tri,width,length,head):
    """Triangle / open corridor intersection after shearing to local coordinates."""
    poly=tri.tolist()
    for k,b,sign in [(2,.002,1),(2,head,-1),(0,.001,1),(0,width-.001,-1),
                     (1,0.,1),(1,length,-1)]:
        if not poly:
            return False
        out=[]
        p=poly[-1]
        for q in poly:
            a=(p[k]-b)*sign
            c=(q[k]-b)*sign
            if (a>0)!=(c>0):
                out.append([u+a/(a-c)*(v-u) for u,v in zip(p,q)])
            if c>0:
                out.append(q)
            p=q
        poly=out
    return bool(poly)


def meshes(scene,bounds,rotation):
    """Filter to the path and adjacent mouths before constructing ray trees."""
    low,high=bounds
    for o in scene.objects:
        if o.type!='MESH' or o.hide_render:
            continue
        # Hidden, unparented props may have stale matrix_world values when the
        # viewport dependency graph is disabled. Use their stored pose instead.
        use_basis=o.hide_viewport and not o.parent and not o.constraints
        M=rotation@np.array(o.matrix_basis if use_basis else o.matrix_world)
        def world(a):
            return a@M[:3,:3].T+M[:3,3]
        box=world(np.array(o.bound_box))
        if (box.min(0)>high).any() or (box.max(0)<low).any():
            continue
        m=o.data
        vertices=np.empty((len(m.vertices),3),np.float32)
        m.vertices.foreach_get('co',vertices.ravel())
        points=world(vertices)
        faces=np.empty((len(m.loop_triangles),3),np.int32)
        m.loop_triangles.foreach_get('vertices',faces.ravel())
        triangles=points[faces]
        pick=((triangles.max(1)>=low)&(triangles.min(1)<=high)).all(1)
        if not pick.any():
            continue
        tri=triangles[pick]
        tree=BVHTree.FromPolygons(points.tolist(),faces[pick].tolist(),all_triangles=True)
        yield o.name,tri,tree


def verify_scene(scene,profile,width,*,crossings=(),rotation=None,head=2.40):
    """Exact face clipping plus surface and transverse contact samples."""
    if rotation is None:
        rotation=np.eye(4)
    y0=profile[0][0]
    y1=profile[-1][0]
    x0=min(v[1] for v in profile)
    x1=max(v[1] for v in profile)+width
    if crossings:
        x1=max(x1,max(v[2] for v in crossings))
    bounds=(np.array((x0-.02,y0-.10,-.4)),np.array((x1+.02,y1+.10,4.)))
    layers=list(meshes(scene,bounds,rotation))
    require(layers,'No meshes under path')
    segments=list(zip(profile,profile[1:]))
    blocked=[]
    for name,triangles,_ in layers:
        lo=triangles.min(1)
        hi=triangles.max(1)
        for (a,x,z),(b,r,h) in segments:
            assert b>a
            low=np.array([min(x,r),a,min(z,h)+.002])
            high=np.array([max(x,r)+width,b,max(z,h)+head])
            pick=((hi>=low)&(lo<=high)).all(1)
            test=triangles[pick].copy()
            test-=np.array([x,a,z])
            test[:,:,0]-=test[:,:,1]*((r-x)/(b-a))
            test[:,:,2]-=test[:,:,1]*((h-z)/(b-a))
            if any(clipped(t,width,b-a,head) for t in test):
                blocked.append((name,round(a,3),round(b,3)))
    require(not blocked,('Path obstruction',blocked[:15]))

    def sample(x,y,z):
        hits=[]
        for name,_,tree in layers:
            p=tree.ray_cast((x,y,z+.45),(0.,0.,-1.),.87)[0]
            if p is not None:
                hits.append((p.z,name))
        require(hits,('Missing surface',x,y))
        height,label=max(hits)
        error=abs(height-z)
        require(error<.002,('Unexpected grade',round(x,3),round(y,3),height,z,label))
        return error

    top_error=0.
    points=0
    for (a,x,z),(b,r,h) in segments:
        n=max(1,int(np.ceil((b-a)/.15)))
        for f in (np.arange(n)+.5)/n:
            for offset in (.005,.40,width/2,width-.40,width-.005):
                err=sample(x+f*(r-x)+offset,a+f*(b-a),z+f*(h-z))
                top_error=max(top_error,err)
                points+=1
    for y,left,right,level in crossings:
        for dx in np.arange(.02,right-left,.075):
            for dy in (-.57,0.,.57):
                top_error=max(top_error,sample(left+dx,y+dy,level))
                points+=1
    return dict(scene=scene.name,north_span_m=round(y1-y0,3),clear_x_m=width,
                clear_head_m=head,obstructions=0,surface_tests=points,
                max_grade_error_mm=round(float(top_error)*1000,4),
                cross_aisles=len(crossings),meshes=len(layers))
