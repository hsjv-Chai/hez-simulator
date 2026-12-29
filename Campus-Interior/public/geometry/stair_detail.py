# SPDX-License-Identifier: GPL-3.0-or-later
"""Closed, separately finished stone flights for the two local stair studies."""
from math import radians
from mathutils import Matrix, Vector
from kit import Shape, activate, bpy, scene
from survey_parts import Study, check_views, require, tree, cuboid

BASIS = Matrix.Identity(4)

def profile(g, x0, x1, yz, mat):
    """Extrude a YZ section along local X."""
    assert x1 > x0
    if sum(y*Z-z*Y for (y,z),(Y,Z) in zip(yz, yz[1:]+yz[:1])) < 0:
        yz = yz[::-1]
    g.shell([(x0,y,z) for y,z in yz], [(x1,y,z) for y,z in yz], mat)

def flight(x0, x1, y0, z0, count, rise, tread, p, border=0.):
    slab, steps, lips = Shape(), Shape(), Shape()
    end = y0+(count-1)*tread
    level = z0+(count-1)*rise
    profile(slab,x0,x1,[(y0,z0-.214),(end,level-.214),
                        (end,level-.054),(y0,z0-.054)],p['底'])
    # The last nose sits on the landing. Its stone returns over the edge
    # while the slope terminates on the same plane as the last riser.
    for k in range(count):
        y = y0+k*tread
        z = z0+(k+1)*rise
        rear = y+tread
        if k<count-1:
            profile(slab,x0,x1,[(y+.022,z-rise-.054+.022*rise/tread),
                                (rear,z-.054),(rear,z-.036),(y+.022,z-.036)],p['底'])
        bands=[(x0,x1,p['阶'],p['立'])]
        if border:
            bands=[(x0,x0+border,p['边'],p['边']),
                   (x0+border,x1-border,p['阶'],p['立']),
                   (x1-border,x1,p['边'],p['边'])]
        for a,b,t,r in bands:
            cuboid(steps,a,y,z-rise,b,y+.022,z-.036,r)
            profile(steps,a,b,[(y-.011,z-.036),(y-.016,z-.031),
                               (y-.016,z-.005),(y-.011,z),(rear-.001,z),
                               (rear-.001,z-.036)],t)
        if border:
            # A light metal strip on the nosing, dark end pieces either side.
            cuboid(lips,x0+border,y-.0167,z-.016,x1-border,y-.0155,z-.006,p['止'])
        else:
            for a in (.029,.041,.053):
                cuboid(lips,x0+.038,y+a,z-.0007,x1-.038,y+a+.0048,z+.0004,p['止'])
    return slab,steps,lips

def create(name, key, note, views, make, verify, full):
    study=Study(name,key,BASIS,False,note)
    make(study)
    for label,frame,eye,target,lens,bank in views:
        ob=study.view(label,frame,eye,target,lens)
        if bank:
            ob.matrix_world=ob.matrix_world @ Matrix.Rotation(radians(bank),4,'Z')
    study.s['机位']='，'.join(str(v[1])+' '+v[0] for v in views)
    record=study.record()
    record['checks']=verify(full)
    return record

def validate(num,key,views,full,probe):
    original=bpy.context.scene
    try:
        sc=activate(num)
        bpy.context.view_layer.update()
        check_views(sc,key,[v[1] for v in views])
        if full:
            require(not any(o.name.startswith(key) for o in scene('31').objects),
                    'Unlocated study entered master '+num)
        bvh=tree(sc.objects,BASIS)
        for label,frame,eye,target,lens,bank in views:
            cam=next(m.camera for m in sc.timeline_markers if m.frame==frame)
            v=Vector(target)-Vector(eye)
            axis=cam.matrix_world.to_3x3() @ Vector((0,0,-1))
            require((cam.matrix_world.translation-Vector(eye)).length<.001
                    and axis.dot(v.normalized())>.9999 and abs(cam.data.lens-lens)<.01,
                    'Camera mismatch '+label)
            require(bvh.ray_cast(eye,axis,.16)[0] is None,'Obstructed lens '+label)
        result=probe(sc,bvh)
        result['views']=len(views)
        return result
    finally:
        bpy.context.window.scene=original

class CheckPath:
    def __init__(self,bvh):
        self.mesh=bvh
        self.headroom=20.
        self.probes=0

    def __call__(self,x,y,z):
        pt=(x,y,z+.014)
        foot=self.mesh.ray_cast(pt,(0,0,-1),.024)[0]
        require(foot is not None and abs(foot.z-z)<.002,f'Step at {(x,y,z)}')
        top=self.mesh.ray_cast(pt,(0,0,1),20.)[0]
        if top is not None:
            self.headroom=min(self.headroom,top.z-z)
            require(self.headroom>2.01,f'Overhead at {(x,y,z)}')
        self.probes+=1

    def strip(self,x0,x1,y0,y1,z):
        for i in range(11):
            x=x0+i*(x1-x0)/10
            n=max(2,round((y1-y0)/.051))
            for j in range(n+1):
                self(x,y0+(y1-y0)*j/n,z)

    def report(self):
        return dict(walk_probes=self.probes,min_headroom_m=round(self.headroom,3))
