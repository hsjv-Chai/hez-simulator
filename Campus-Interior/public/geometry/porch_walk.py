# SPDX-License-Identifier: GPL-3.0-or-later
"""Read back the actual finished mesh, including the turn between ramp and step."""
from math import ceil, dist, radians
from mathutils import Matrix, Vector
from kit import activate, bpy, d
from porch_steps import RED, WOOD, AXES, RAMP
from survey_parts import tree, require


def _views(sc, p, views, geo):
    cams={mark.frame:mark.camera for mark in sc.timeline_markers if mark.camera}
    require(len(sc.timeline_markers)==len(views) and sorted(cams)==[v[0] for v in views],
            'Unexpected entrance cameras')
    require(sc.camera==cams[1] and sc.frame_current==1,'Initial view changed')
    require(sc.render.resolution_x*3==sc.render.resolution_y*4 and
            sc.render.pixel_aspect_x==sc.render.pixel_aspect_y,'Framing changed')
    for frame,name,eye,target,lens,roll in views:
        cam=cams[frame]
        require(cam.name==p['tag']+'视角·'+name and cam.name in sc.objects,'Camera binding')
        m=cam.matrix_world
        direction=(Vector(target)-Vector(eye)).normalized()
        basis=direction.to_track_quat('-Z','Y').to_matrix() @ Matrix.Rotation(radians(roll),3,'Z')
        require((m.translation-Vector(eye)).length<.0001 and
                all((m.to_3x3()[i]-basis[i]).length<.0001 for i in range(3)),cam.name)
        require(cam.data.type=='PERSP' and cam.data.sensor_fit=='HORIZONTAL' and
                abs(cam.data.sensor_width-36)<.0001 and abs(cam.data.lens-lens)<.0001
                and cam.data.shift_x==cam.data.shift_y==0.,'Lens '+cam.name)
        require(geo.ray_cast(m.translation,direction,.25)[0] is None,'Blocked lens '+cam.name)


def _walk(geo, p):
    wide=p is RED
    high=p['high']
    base=p['base']
    count=0

    def height(x,y):
        nonlocal count
        # A probe starts at the top of the clearance volume, not just under the rail.
        hit=geo.ray_cast((x,y,2.97),(0,0,-1),3.03)[0]
        require(hit is not None and -.001<hit.z<high+.002,
                f'No open approach at {x:.4f}, {y:.4f}: {hit}')
        count+=1
        return hit.z

    def near(x,y,z,tol=.0046):
        actual=height(x,y)
        require(abs(actual-z)<=tol,f'Height at {x:.4f}, {y:.4f}: {actual} vs {z}')
        return actual

    def along(key,points,limit,tol,lanes=9):
        # Nine parallel sections, spanning the middle 50 cm of each walking line.
        peak=0.
        start=count
        for (x,y),(X,Y) in zip(points,points[1:]):
            n=ceil(dist((x,y),(X,Y))/.008)
            length=dist((x,y),(X,Y))
            for j in range(lanes):
                r=.5*(j/(lanes-1)-.5)
                last=None
                for k in range(n+1):
                    u=x+(X-x)*k/n-r*(Y-y)/length
                    v=y+(Y-y)*k/n+r*(X-x)/length
                    z=height(u,v)
                    if last is not None:
                        peak=max(peak,abs(z-last))
                    last=z
            require(peak<limit,key+' abrupt step '+str(peak))
        near(*points[0],0.,tol)
        near(*points[-1],high,tol)
        return dict(samples=count-start,max_jump_mm=round(peak*1000),
                    length_xy_m=round(sum(dist(a,b) for a,b in zip(points,points[1:])),3))

    routes={}
    for i,x in enumerate((-1.76,-.62,1.28,2.71) if wide else (-.351,.0,.61)):
        routes['stairs_'+str(i+1)]=along('Entrance steps',[(x,-5.62),(x,-.551)],.178,.005)
    levels=[]
    for j in range(5):
        z=base+(j+1)*(high-base)/5
        y=p['far']+(j+.5)*p['depth']
        for k in range(67):
            x=p['left']+.031+(p['right']-p['left']-.062)*k/66
            near(x,y,z)
        levels.append(round(near(.116,y,z),3))
    require(len(set(levels))==5,'Missing tread')
    for x in ((-4.041,4.041) if wide else (1.306,)):
        near(x,p['far']+.151,levels[0])
        near(x,p['far']-.132,base)
    metric=dict(routes=routes,tread_heights_m=levels)
    if not wide:
        mid=sum(AXES)/2
        routes['ramp']=along('Ramp and turn',[(mid,-12.29),(mid,-.633),(0.,-.633)],.006,.005)
        for i in range(51):
            x=mid-.375+i*.015
            for (a,low),(b,top) in zip(RAMP,RAMP[1:]):
                # The top porch ends at a wall with a projecting plaque. Keep
                # the inspected walking strip a body's radius clear of that wall.
                for j in range(1,42):
                    y=a+(b-a)*j/42
                    if y<=-.36:
                        near(x,y,low+(top-low)*j/42,.0008)
        # Half-millimetre across the flush joint exposes even a one-mm slot.
        lo,hi=high,high
        for row in range(43):
            for i in range(321):
                z=near(-.86+i*.0005,-1.+row*.015,high,.0046)
                lo,hi=min(lo,z),max(hi,z)
        metric.update(turn_range_mm=[round(lo*1000),round(hi*1000)],
                      flat_run_m=round(RAMP[2][0]-RAMP[1][0],3))
    metric['probes']=count
    return metric


def verify(views):
    rows={}
    current=bpy.context.window.scene
    try:
        for sid,p in (('53',RED),('54',WOOD)):
            sc=activate(sid)
            obs=list(sc.objects)
            require(all(ob.name.startswith(p['tag']) and len(ob.users_scene)==1
                        and not ob.hide_render and not ob.hide_viewport for ob in obs),
                    'Objects shared with another scene or hidden')
            meshes=[ob for ob in obs if ob.type=='MESH']
            require(len(meshes)==(18 if sid=='53' else 14),'Incomplete entrance')
            geo=tree(meshes,Matrix.Identity(4))
            _views(sc,p,views[sid],geo)
            rows[sid]=dict(views=len(views[sid]),meshes=len(meshes),**_walk(geo,p))
        require(not d.objects['J2·备选·门左窗右与一公寓牌'].users_scene,'Reference is no longer detached')
        return rows
    finally:
        bpy.context.window.scene=current
        bpy.context.view_layer.update()
