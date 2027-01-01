# SPDX-License-Identifier: GPL-3.0-or-later
"""Checks run during construction and on opening each saved Blender file."""
from hashlib import sha256
from math import ceil
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from kit import bpy,scene,activate
from survey_parts import check_views,require
from international_link import A,B as END
from ib_parts import B,C,BR,LANDING
from ib_interior import SPECS, EXPOSURE, B_SCENE, C_SCENE, HALL_SCENE
import ib_teaching,ib_north,ib_hall,ib_stairs


class Collision:
    """World ray-casts against evaluated meshes, including the live exterior.
    Cull by an object's world bounds, then build a local BVH once per object.
    """
    def __init__(self,sc,independent=False):
        self.dg=bpy.context.evaluated_depsgraph_get()
        self.items=[]
        self.cache={}
        self.errors=[]
        self.samples=self.rays=self.paths=0
        for obj in sc.objects:
            if obj.type!='MESH' or (obj.hide_viewport and obj.name=='展台 · 漫射背景'):
                continue
            box=[obj.matrix_world@Vector(p) for p in obj.bound_box]
            lo,hi=(Vector([f(v[i] for v in box) for i in range(3)]) for f in (min,max))
            if (not independent and (lo.x>-140 or hi.x<-189 or lo.y>157 or hi.y<49 or lo.z>19 or hi.z<.12)):
                continue
            self.items.append((lo,hi,obj,obj.matrix_world.inverted_safe()))

    def hit(self,a,b):
        p,q=Vector(a),Vector(b)
        x,X=sorted((p.x,q.x))
        y,Y=sorted((p.y,q.y))
        z,Z=sorted((p.z,q.z))
        best=None
        for lo,hi,o,inv in self.items:
            if X<lo.x or x>hi.x or Y<lo.y or y>hi.y or Z<lo.z or z>hi.z:
                continue
            if o.name not in self.cache:
                self.cache[o.name]=BVHTree.FromObject(o,self.dg,deform=True,cage=False)
            base=inv@p
            delta=inv@q-base
            loc=self.cache[o.name].ray_cast(base,delta.normalized(),delta.length)[0]
            if loc is not None:
                loc=o.matrix_world@loc
                if best is None or (loc-p).length<best[0]:
                    best=((loc-p).length,o.name,loc)
        return best

    def foot(self,label,p,eps=.024):
        x,y,z=p
        hit=self.hit((x,y,z+1.89),(x,y,z-.275))
        self.samples+=1
        if not hit or abs(hit[2].z-z)>eps:
            self.errors.append((label,tuple(round(u,3) for u in p),
                                (hit[1],round(hit[2].z,3)) if hit else 'void'))

    def clear(self,label,p,q):
        self.rays+=1
        hit=self.hit(p,q)
        if hit:
            self.errors.append((label,hit[1],tuple(round(c,3) for c in hit[2])))

    def walk(self,label,points,eps=.024):
        self.paths+=1
        for a,b in zip(points,points[1:]):
            p,q=Vector(a),Vector(b)
            n=max(1,ceil((q-p).length/.258))
            for i in range(n):
                self.foot(label,p.lerp(q,i/n),eps)
            for h in (.389,1.15,1.803):
                v=Vector((0,0,h))
                self.clear(label,p+v,q+v)
        self.foot(label,points[-1],eps)

    def line(self,label,z,*xy):
        self.walk(label,[(u,v,z) for u,v in xy])


def bridge_path(i):
    """B to C in walking order, including both short ramps of the pergola."""
    x=-157.492
    if i in (1,2):
        stops=[(105.292,B[i]),(A,BR[i]),(END,BR[i]),(LANDING[i],C[i])]
    elif i==3:
        stops=[(105.292,B[i]),(A-1.51,B[i]),(A-.185,11.528),(A+.204,11.528),
               (A+1.638,BR[i]),(END-1.638,BR[i]),(END-.204,11.554),
               (END+.185,11.554),(END+1.51,C[i])]
    else:
        raise ValueError(i)
    path=[(x,105.048,B[i])]+[(x,y,h) for y,h in stops]
    if i==3:
        # The other half of the paired door is closed.
        path.extend((-157.205,y,C[i]) for y in (143.551,145.038,146.373))
    return path+[(x,148.366,C[i])]


def ascent(name,level,offset):
    """Trace both flights in order, including the doors and the two flat turns."""
    (x,y),angle,w,run,landing,start,levels=ib_stairs.WELLS[name]
    z,top=levels[level:level+2]
    n=round((top-z)/.319)
    rise=(top-z)/(2*n)
    tread=run/(n-1)
    a,b=start*w/4+offset,-start*w/4+offset
    near=-.672+offset
    far=run+.51*landing+offset
    v=a
    if not level and name!='窗梯':
        # The leaves swing into the stair. Stay inside their handles, then
        # spread out over the treads beyond the open leaf.
        d=offset*.85
        v=start*.398+d
        pts=[(-2.136,d,z),(-1.305,d,z),(-.498,v,z),(-.069,v,z)]
    else:
        pts=[(near,0,z),(near,a,z),(-.115,a,z)]
    for k in range(1,n):
        u=(k-.5)*tread
        pts.append((u,v+(a-v)*min(1.,u/.927),z+rise*k))
    h=(z+top)/2
    pts.extend(((run+.115,a,h),(far,a,h),(far,b,h),(run+.115,b,h)))
    for k in range(1,n):
        pts.append((run-tread*(k-.5),b,h+rise*k))
    pts.extend(((-.115,b,top),(near,b,top),(near,0,top)))
    return [Vector(ib_stairs.turn(x,y,angle,*p)) for p in pts]


def check_turns(full):
    """Supplement the construction tests on readback by sweeping across the landings."""
    original=bpy.context.window.scene
    result={}
    try:
        c=Collision(activate('31' if full else B_SCENE))
        for name,spec in ib_stairs.WELLS.items():
            samples,rays=c.samples,c.rays
            count=len(spec[-1])
            for level in range(count-1):
                for offset in (-.27,0.,.27):
                    key=f'{name} {level}–{level+1} {offset:.2f}'
                    path=ascent(name,level,offset)
                    for p,q in zip(path,path[1:]):
                        if abs(p.z-q.z)<.01:
                            c.walk(key,[p,q])
                        else:
                            # A sloping ray joining tread centres would miss the
                            # vertical face. Probe each tread and sweep above it.
                            c.foot(key,p)
                            c.foot(key,q)
                            for h in (.245,.80,1.56,1.87):
                                v=Vector((0,0,h))
                                c.clear(key,p+v,q+v)
            result[name]=dict(levels=count,tracks=3,samples=c.samples-samples,rays=c.rays-rays)
        for i in (1,2,3):
            key='连桥%d'%i
            samples,rays=c.samples,c.rays
            for offset in (-.22,0.,.22):
                c.walk(key+f'/{offset}',[(x+offset,y,z) for x,y,z in bridge_path(i)])
            result[key]=dict(tracks=3,samples=c.samples-samples,rays=c.rays-rays)
        require(not c.errors,('Stair turns or bridge sides',c.errors[:12]))
        result.update(total_points=c.samples,total_rays=c.rays,collisions=len(c.errors))
        return result
    finally:
        bpy.context.window.scene=original
        bpy.context.view_layer.update()


def routes(c):
    counts={}
    for label in ib_stairs.WELLS:
        pts=list(ib_stairs.stepspec(label))
        counts[label]=len(pts)
        for p in pts:
            c.foot(label,p)
        for offset in (-.27,.27):
            for p in ib_stairs.stepspec(label,offset):
                c.foot(label+'两侧',p)
    x=-157.492
    for i,z in enumerate(B):
        c.line('B%d纵廊'%i,z,(x,60.771),(x,100.365),(x,105.128))
        for y in (60.762,100.371):
            c.line('B%d横廊'%i,z,(x,y),(-145.873,y))
    for i,z in enumerate(C):
        if i==4:
            c.line('楼梯顶出口内侧',z,(-153.184,149.53),(-157.818,149.53),(-157.818,146.083))
        elif i:
            c.line('C%d主廊'%i,z,(-154.038,149.134),(-154.038,148.385),(-180.189,148.385))
            c.walk('连桥%d'%i,bridge_path(i))
    c.line('阶梯厅',B[1],(x,90.321),(-169.136,90.321),(-169.136,88.292),
           (-168.754,87.477),(-168.754,84.341),(-172.117,81.391))
    c.line('图书馆',B[0],(x,88.264),(-162.582,88.264))
    c.line('B014',B[0],(x,100.331),(-161.297,100.331),(-161.297,97.231))
    c.line('窄窗支廊',B[0],(x,68.084),(-176.185,68.084),(-176.185,64.026))
    c.line('竹院绿门',B[0],(x,71.925),(-170.254,71.925))
    # Spot check the volume beside the upper lights. Its entrance is unresolved.
    # Keep the projecting low roof outside the bay on both sides of the step.
    for xx in (-155.57,-154.801,-153.84,-152.57):
        for yy in (145.537,146.273,146.805):
            c.foot('C2高窗与矮屋面交界',(xx,yy,C[2]))
    c.line('C203',C[2],(-164.822,148.385),(-164.822,143.114))
    c.line('玻璃角厅',C[2],(-173.296,148.385),(-173.296,139.416))
    for label,x0 in (('水槽',-159.729),('吊柜',-157.914)):
        c.line('C103'+label,C[1],(x0,148.385),(x0,152.27))
    c.line('C102',C[1],(-157.493,148.558),(-157.493,145.523),(-154.051,145.523))
    c.line('镜面室入口',C[1],(-159.729,148.385),(-159.729,151.297),(-160.839,151.297))
    c.line('镜面室软垫',C[1]+.036,(-160.978,151.297),(-174.912,151.297))
    c.line('儿童廊',C[0],(-154.018,149.773),(-153.853,145.348),(-153.853,135.717))
    c.walk('活动室',[(-153.858,145.348,C[0]),(-151.934,145.348,C[0]),
                  (-150.48,145.348,C[0]+.032)],eps=.038)
    c.line('北门厅',C[0],(-154.057,148.389),(-159.774,148.389),(-159.774,151.873))
    c.line('C004前室',C[0],(-159.717,148.402),(-167.752,148.402))
    for y in (142.087,152.971):
        c.line('C004拱洞',C[0],(-167.752,148.402),(-167.752,y),(-174.471,y))
    c.line('拱洞回路',C[0],(-174.471,142.087),(-174.471,152.971))
    c.line('B区暗门至梁前',B[0],(x,60.771),(x,58.256))
    c.line('004门',B[0],(x,66.807),(-152.211,66.807))
    c.line('B106门',B[1],(-145.776,100.302),(-142.592,100.302),(-142.592,97.768))
    for i,z in enumerate(B):
        c.line('中梯入口%d'%i,z,(x,79.916),(-155.072,79.916))
        c.line('南梯入口%d'%i,z,(-146.039,60.771),(-146.039,62.673))
        c.line('北梯入口%d'%i,z,(-146.071,100.371),(-146.071,98.557))
    c.line('蓝垫尽头凹口',C[1]+.036,(-174.887,151.327),(-174.887,152.976),(-176.784,152.976))
    c.line('一层西端',C[1],(-177.74,148.383),(-182.614,148.383),(-182.614,142.087),(-175.027,142.087))
    c.line('粉色地面角厅',C[1],(-164.045,148.385),(-164.045,141.875),(-171.406,141.875))
    for y in (143.536,151.359):
        c.line('三层尽头两室',C[3],(-180.116,148.385),(-180.116,y),(-184.783,y))
    c.line('三层顶门内',C[4],(-157.818,146.028),(-158.851,146.028))
    c.foot('屋面门槛',(-159.267,146.028,C[4]+.206))
    c.line('防滑砖',14.734,(-159.758,146.028),(-162.241,146.028))
    c.line('屋面管线旁',14.685,(-162.791,146.028),(-172.87,146.028))
    # Include turns inside the classrooms in addition to the long axes and three lanes of steps.
    c.line('还书台后',B[0],(-162.582,88.264),(-165.703,88.264),(-165.703,83.691),
           (-163.606,83.691),(-163.606,79.289))
    c.line('下层玻璃隔间',B[0],(-165.703,83.691),(-171.856,83.691),(-171.856,78.212))
    c.line('操作窗前',B[0],(-171.856,83.691),(-174.25,83.691),(-174.25,85.205))
    c.line('B010至北门',B[0],(-162.582,88.264),(-164.029,89.747),(-174.237,89.747),(-174.237,91.489))
    c.line('还书台西侧',B[0],(-174.237,89.747),(-176.941,89.747),(-178.917,88.152))
    c.line('西侧木门进隔断间',B[0],(-178.917,88.152),(-180.376,88.953),(-185.776,88.953),(-186.644,90.526))
    c.line('活动隔断至西廊',B[0],(-186.644,90.526),(-187.057,88.828),(-187.057,81.733))
    c.line('西廊进双横窗室',B[0],(-187.057,81.733),(-187.057,74.362),(-184.069,74.362),(-184.069,69.58))
    c.line('竹院绿门内',B[0],(-187.057,81.733),(-182.743,81.733))
    c.line('竹旁工作间',B[0],(-187.057,83.485),(-183.164,83.485),(-183.164,82.912))
    c.line('书架横窗至工作间',B[0],(-178.917,88.152),(-180.32,86.865),(-183.135,86.865),(-183.135,83.48))
    c.line('工作间侧室',B[0],(-185.763,83.485),(-185.763,81.733),(-183.049,81.733))
    for i,z in enumerate(B):
        for name,x0,y0,y1 in (('南横廊',-154.976,60.784,57.137),('北横廊',-155.073,100.395,104.047)):
            if i==3 and y0<61:
                c.line('三层办公区',z,(x0,y0),(x0,58.277),(-153.611,58.277),(-153.611,y1),(-151.226,y1))
            else:
                c.line('B%d'%i+name+'进教室',z,(x0,y0),(x0,y1),(x0+3.853,y1))
        if i:
            for u in (62.946,67.335,93.149,98.102):
                c.line('B%d洗手区'%i,z,(x,u),(-163.261,u))
        if i>=2:
            for j,u in enumerate((69.127,79.284,81.127,91.275)):
                c.line('B%d窄窗教室%d'%(i,j+1),z,(x,u),(-161.056,u),(-161.056,71.176+j*6),
                       (-168.144,71.176+j*6))
    for i,z in enumerate(C[1:4],1):
        c.line('C%d临窗楼梯口'%i,z,(-154.003,148.377),(-154.003,149.921))
    c.line('一层挑厅至西端',C[1],(-171.406,141.875),(-173.294,141.875),
           (-173.294,139.536),(-174.087,139.536),(-174.087,142.087),(-175.063,142.087))
    return counts


def camera_clearance(c,views):
    for label,eye,target,lens in views:
        p=Vector(eye)
        d=(Vector(target)-p).normalized()
        c.clear(label+'·镜头净空',p-d*.041,p+d*.214)
        c.clear(label+'·机位净空',p-Vector((0,0,.14)),p+Vector((0,0,.12)))


def check_cameras(sc,key,views,start=1):
    check_views(sc,key,[start+i*10 for i in range(len(views))])
    ev=next(EXPOSURE[n] for n,spec in enumerate(SPECS) if key==spec[1])
    markers={p.frame:p.camera for p in sc.timeline_markers if p.camera}
    prev=sc.frame_current
    try:
        for i,(label,eye,target,lens) in enumerate(views):
            k=start+10*i
            ob=markers[k]
            axis=ob.matrix_world.to_quaternion()@Vector((0,0,-1))
            require(ob.name==key+'视角·'+label and
                    (ob.matrix_world.translation-Vector(eye)).length<.0002 and
                    axis.dot((Vector(target)-Vector(eye)).normalized())>.99999 and
                    abs(ob.data.lens-lens)<.0002 and ob.data.sensor_fit=='HORIZONTAL' and
                    abs(ob.data.sensor_width-36)<.001 and abs(ob['曝光']-ev[i])<.001,(sc.name,k,label))
            sc.frame_set(k)
            require(sc.camera==ob,('Camera switch',sc.name,k))
    finally:
        sc.frame_set(prev)


def mesh_audit(meshes):
    """Fingerprint the common study geometry so the two output editions can be compared.
    The roof light is provided by an existing facade in 31 and a local insert in the room file.
    """
    sig=sha256()
    count=0
    for ob in sorted(meshes,key=lambda o:o.name):
        me=ob.data
        part=sha256()
        transform=np.asarray(ob.matrix_world,dtype='<f4')
        require(np.isfinite(transform).all() and len(me.polygons)>0,ob.name)
        part.update(transform.tobytes())
        for data,field,arity,dtype in ((me.vertices,'co',3,'<f4'),(me.loops,'vertex_index',1,'<i4'),
                                        (me.polygons,'loop_start',1,'<i4'),(me.polygons,'material_index',1,'<i4')):
            values=np.empty(len(data)*arity,dtype=dtype)
            data.foreach_get(field,values)
            if field=='co':
                require(np.isfinite(values).all(),('Nonfinite vertex',ob.name))
            elif field=='material_index':
                require(values.min()>=0 and values.max()<len(me.materials),('Bad material index',ob.name))
            part.update(len(values).to_bytes(8,'little'))
            part.update(values)
        for slot in ob.material_slots:
            require(slot.material is not None,('Missing material',ob.name))
            part.update(slot.material.name.encode('utf-8')+b'\0')
        if ob.name!='J14·C·屋顶高窗':
            count+=1
            sig.update(ob.name.encode('utf-8')+b'\0'+part.digest())
    return dict(shared_meshes=count,shared_mesh_sha256=sig.hexdigest())


def facade_clearance(sc):
    # World-space vertices give the actual extent, unlike a rotated local bounding box.
    # Entire crowns in the two half-spaces are clear of both masonry and window bays.
    from international_parts import PREFIX
    checked=0
    for name in ('常绿阔叶.077','常绿阔叶.085','常绿阔叶.089','香樟.151'):
        ob=sc.objects[PREFIX+name]
        require(ob.type=='MESH' and ob.data.name.startswith('乔木'),name)
        v=np.empty(3*len(ob.data.vertices),np.float32)
        ob.data.vertices.foreach_get('co',v)
        mt=np.asarray(ob.matrix_world)
        xy=v.reshape(-1,3)@mt[:2,:3].T+mt[:2,3]
        if name=='香樟.151':
            require(xy[:,0].max() < -159.14 and xy[:,1].min() > 105.57,('B corner',name))
        else:
            require(xy[:,0].max() < -186.515,('C west facade',name))
        checked+=len(xy)
    return checked


def library_portal(sc):
    """Check the B010 through-route in memory, then leave the meeting stiles shut."""
    from math import radians
    from ib_library import LEAVES,X,Y,JAMB,HINGE
    doors=[sc.objects['J14·B·'+name] for name in LEAVES]
    old=[ob.rotation_euler.z for ob in doors]
    closed=Collision(sc)
    for i,ob in enumerate(doors):
        d=2*i-1
        require(abs(old[i])<.0001 and abs(ob.location.x-X-d*HINGE)<.0001
                and abs(ob.location.y-Y)<.0001,ob.name+' hinge')
        x=X+.38*d
        hit=closed.hit((x,Y+.31,1.43),(x,Y-.31,1.43))
        require(hit and hit[1]==ob.name,('Library door',ob.name))
    try:
        for ob in doors:
            ob.rotation_euler.z=radians(ob['检查开启角度'])
        bpy.context.view_layer.update()
        c=Collision(sc)
        for offset in (-.32,0.,.32):
            x=X+offset
            tag='北阶图书馆门%+.2f'%offset
            c.walk(tag,[(x,94.638,.135),(x,Y+.159,.142),(x,Y,.161),(x,JAMB+.265,.158),
                        (x,JAMB-.063,B[0]),(x,89.846,B[0]),(-165.321,89.846+offset,B[0]),
                        (-162.836,88.466+offset,B[0]),(-157.35,88.466+offset,B[0])])
            # Sightline from staff side through the wooden opening to the glass doors.
            c.clear('还书台操作窗',(x,84.603,1.606),(x,94.639,1.606))
        require(not c.errors,('Library path',c.errors[:9]))
        return dict(door_leaves=len(doors),tracks=3,samples=c.samples,rays=c.rays,hatch_sightlines=3)
    finally:
        for ob,val in zip(doors,old):
            ob.rotation_euler.z=val
        bpy.context.view_layer.update()


def check_court(c):
    """Read the actual pane through its plaster return. A solid fill trips the check."""
    from international_parts import PREFIX, BAMBOO_LIGHTS, BAMBOO_DOOR, RAIL
    from international_curve import point, FIRST, LAST, WIDTH
    rays=0
    for a,b,z,h in (*BAMBOO_LIGHTS,BAMBOO_DOOR):
        for t in (.294,.704):
            y=a+(b-a)*t
            hit=c.hit((RAIL-.553,y,1.676),(RAIL+.145,y,1.676))
            require(hit and hit[1]==PREFIX+'院内防护格窗与绿门',('Bamboo court reveal',y,hit))
            rays+=1
    # The landing is a floor above the soil. Confirm that the sloping structure
    # has clearance below it without removing the walking surface.
    for i in range(1,6):
        a=FIRST+(LAST-FIRST)*i/16
        x,y,_=point(a,WIDTH*.498,0.)
        hit=c.hit((x,y,.415),(x,y,3.231))
        require(hit and hit[2].z>1.394 and hit[1]==PREFIX+'竹院弧形扇步和上平台',
                ('Underside of bamboo stair',i,hit))
    return dict(window_and_door_rays=rays,underside_rays=5)


def verify(full):
    original=bpy.context.window.scene
    rec={}
    try:
        master=scene('31') if full else None
        for i,module in enumerate((ib_teaching,ib_north,ib_hall)):
            title,key,start=SPECS[i]
            sc=activate(title[:2])
            require(sc.name==title and sc.frame_end>=1+10*(len(module.VIEWS)-1),title)
            check_cameras(sc,key,module.VIEWS)
            objects=[o for o in sc.objects if o.name.startswith(key)]
            meshes=[o for o in objects if o.type=='MESH']
            require(meshes and all(not o.hide_viewport and not o.hide_render for o in meshes),title)
            if i==2:
                require(len(objects)==len(sc.objects),title+' extra content')
                for ob in objects:
                    require(all(s==sc for s in ob.users_scene),('Unlocated room linked',ob.name))
            else:
                other=scene(C_SCENE if not i else B_SCENE)
                require(all(o.name in other.objects for o in meshes),title+' context')
                if master:
                    activate('31')
                    check_cameras(master,key,module.VIEWS,start)
                    require(all(o.name in master.objects for o in objects),title+' link')
            rec[title[:2]]=dict(objects=len(objects),meshes=len(meshes),views=len(module.VIEWS),
                                polygons=sum(len(o.data.polygons) for o in meshes),
                                lights=sum(o.type=='LIGHT' for o in objects),**mesh_audit(meshes))
        main=activate('31' if full else B_SCENE)
        if full:
            rec['tree_vertices']=facade_clearance(main)
        rec['library_portal']=library_portal(main)
        count=main.objects['J14·C·彩色海洋球']['球池可见球数']
        require(count>2000,'Ball pit')
        walk=Collision(main)
        rec['court_reveals']=check_court(walk)
        steps=routes(walk)
        camera_clearance(walk,ib_teaching.VIEWS+ib_north.VIEWS)
        hall=Collision(activate(HALL_SCENE),True)
        camera_clearance(hall,ib_hall.VIEWS)
        hall.line('暗厅',.011,(0.,1.8),(.3,11.352),(3.462,16.13),(3.462,20.047),(1.692,20.427),(1.692,24.931))
        rec.update(stairs=steps,stair_lanes=3,routes=walk.paths,samples=walk.samples,clearance=walk.rays,
                   hall_samples=hall.samples,hall_clearance=hall.rays,ball_pit=int(count))
        require(not (walk.errors+hall.errors),('Interior clearance',(walk.errors+hall.errors)[:18]))
        return rec
    finally:
        bpy.context.window.scene=original
        bpy.context.view_layer.update()
