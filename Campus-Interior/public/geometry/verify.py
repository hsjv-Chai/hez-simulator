# SPDX-License-Identifier: GPL-3.0-or-later
"""Read back the saved geometry and test its editability without updating either file."""
from pathlib import Path
import sys, math, json, hashlib
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build import SOURCES, VERSION, SCENE_COUNT, sha
from kit import d, scene, activate


def check(ok,msg):
    if not ok:
        raise ValueError(msg)


def tree(o,material=None):
    mesh=o.data
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in mesh.vertices],
           [tuple(f.vertices)for f in mesh.polygons if material is None or mesh.materials[f.material_index].name==material])


def extent(o):
    pts=np.array([o.matrix_world@Vector(v)for v in o.bound_box])
    return np.array([pts.min(0),pts.max(0)])


def matches(s,start):
    return [o for o in s.objects if o.type=='MESH' and o.name.startswith(start)]


def camera(s,frame,expected):
    mark=[t.camera for t in s.timeline_markers if t.frame==frame and t.camera]
    check(len(mark)==1 and mark[0].name==expected and expected in s.objects,(s.name,frame,expected))
    prior=s.frame_current
    s.frame_set(frame)
    check(s.camera and s.camera.name==expected,'Inactive bookmark '+str(frame))
    s.frame_set(prior)


def array(items,attr,kind='i',width=1):
    temp=np.empty(len(items)*width,dtype=kind)
    items.foreach_get(attr,temp)
    return temp


def fingerprint(objs):
    h=hashlib.sha256()
    for o in sorted(objs,key=lambda o:o.name):
        m=o.data
        h.update((o.name+'\n').encode())
        h.update(np.array(o.matrix_world,dtype='<f4').tobytes())
        for seq,attr,kind,width in [(m.vertices,'co','f',3),(m.loops,'vertex_index','i',1),
                                     (m.polygons,'loop_start','i',1),(m.polygons,'material_index','i',1)]:
            values=array(seq,attr,kind,width)
            check(np.isfinite(values).all() and len(values)>0,o.name)
            h.update(values.tobytes())
        h.update(json.dumps([m.name if m else '' for m in o.data.materials],ensure_ascii=False).encode())
    return h.hexdigest()


def section_surface(objects):
    """Compare cut faces even when Blender renumbers the bisected vertices.
    Keep the strict index fingerprint too. Rotation of a loop's first corner
    is immaterial here, reversal, smoothing, position and material are not.
    """
    h=hashlib.sha256()
    for ob in sorted(objects,key=lambda o:o.name):
        mesh=ob.data
        slots=[m.name if m else None for m in mesh.materials]
        header=(ob.name,len(mesh.vertices),len(mesh.edges),len(mesh.polygons),slots)
        h.update(json.dumps(header,ensure_ascii=False).encode())
        h.update(np.asarray(ob.matrix_world,dtype='<f4').tobytes())
        points=array(mesh.vertices,'co','<f4',3).reshape(-1,3)
        points[points==0]=0.  # Signed zeros are the same position.
        corners=points[array(mesh.loops,'vertex_index')].tobytes()
        starts=array(mesh.polygons,'loop_start').tolist()+[len(mesh.loops)]
        materials=array(mesh.polygons,'material_index')
        smooth=array(mesh.polygons,'use_smooth','?')
        faces=[]
        for j,(a,b) in enumerate(zip(starts,starts[1:])):
            loop=corners[12*a:12*b]
            ring=min(loop[i:]+loop[:i] for i in range(0,len(loop),12))
            faces.append((int(materials[j]),bool(smooth[j]),ring))
        for slot,shade,ring in sorted(faces):
            h.update(f'{slot},{int(shade)},{len(ring)}:'.encode())
            h.update(ring)
    return h.hexdigest()


def travel(s,doors,panels):
    saved=[(o,o.rotation_euler.copy(),o.location.copy()) for o in doors+panels]
    try:
        # Request disallowed positions as well as all the allowed intermediate values.
        for step in [-1.,0.,.25,.5,.75,1.,2.]:
            angle=max(-.3,min(1.95,step*math.pi/2))
            bend=max(0.,min(1.,step))
            for o in doors:o.rotation_euler.z=angle
            for o in panels:
                lo,hi=o['轨内中心Y范围_世界米']
                o.location.y=lo+step*(hi-lo)
            bpy.context.view_layer.update()
            for o in doors:
                check(abs(o.matrix_world.to_euler().z-bend*math.pi/2)<3e-5,o.name)
            for o in panels:
                lo,hi=o['轨内中心Y范围_世界米']
                check(abs(o.matrix_world.translation.y-(lo+bend*(hi-lo)))<.00002,o.name)
            check(not tree(panels[0]).overlap(tree(panels[1])),'Blackboard overlap')
        for o in panels:
            lo,hi=o['轨内中心Y范围_世界米']
            o.location.y=hi if '靠门' in o.name else lo
        bpy.context.view_layer.update()
        check(not tree(panels[0]).overlap(tree(panels[1])),'Central board stop')
        check(not tree(doors[0]).overlap(tree(doors[3])),'Adjacent doors')
    finally:
        for o,r,p in saved:o.rotation_euler=r;o.location=p
        bpy.context.view_layer.update()


def chalk_clearance(s,panels):
    """Bound the entire travel interval of every face of both boards."""
    fixed=matches(s,'J4·前墙 | 中屏、固定板、粉笔槽与双轨')[0]
    z=5.7245
    pts=np.array([fixed.matrix_world@v.co for v in fixed.data.vertices])
    def samples(materials):
        return pts[list({i for f in fixed.data.polygons if fixed.data.materials[f.material_index].name in materials
                       for i in f.vertices if pts[i,2]<5.745})]
    chalk=samples({'J4·纸卡','J4·边框红','J4·卡纸蓝'})
    sill=samples({'J4·反光铝'})
    check(len(chalk)==48 and len(sill)>=8,'Chalk and ledge')
    lo,hi=chalk.min(axis=0),chalk.max(axis=0)
    check(abs(lo[2]-z)<1e-5 and abs(sill[:,2].max()-lo[2])<1e-5,'Chalk floating')
    check(np.all(sill[:,:2].min(axis=0)<lo[:2]) and np.all(sill[:,:2].max(axis=0)>hi[:2]),'Chalk support')
    closest=10.
    for o in panels:
        verts=np.array([o.matrix_world@v.co for v in o.data.vertices])
        a,b=np.array(o['轨内中心Y范围_世界米'])-o.matrix_world.translation.y
        for f in o.data.polygons:
            pts=verts[list(f.vertices)]
            left=pts.min(axis=0)+[0,a,0]
            right=pts.max(axis=0)+[0,b,0]
            gap=np.linalg.norm(np.maximum(np.maximum(left-hi,lo-right),0))
            closest=min(closest,float(gap))
    check(closest>.005,'Board mechanism catches chalk')
    return round(closest,6)


def room_motion(s,doors,desks,chairs):
    """Test a moving door against the fixed case, closed neighbours and wall unit."""
    from mathutils import Matrix
    case=matches(s,'J4·后墙 | 十三列')[0]
    unit=matches(s,'J4·北窗后角')[0]
    platform=matches(s,'24 讲台 · 圆角')[0]
    carts=matches(s,'J4·课桌侧 | 移动书架')
    check(len(carts)==3,'Mobile shelf count')
    furniture=desks+chairs+carts+[case,unit,platform]
    static={o:tree(o) for o in furniture+doors}
    for i,o in enumerate(furniture):
        for other in furniture[:i]:
            check(not static[o].overlap(static[other]),('Classroom collision',o.name,other.name))
    step_clearance=extent(platform)[0,0]-max(extent(o)[1,0]for o in desks)
    check(step_clearance>.18,'Front desks touch the lecture platform')
    for i,door in enumerate(doors):
        neighbours=[doors[j] for j in (i-3,i+3) if 0<=j<len(doors)]
        faces=[tuple(f.vertices) for f in door.data.polygons]
        coords=[v.co.copy() for v in door.data.vertices]
        hinge=door.matrix_world.copy()
        for a in range(91):
            mat=hinge@Matrix.Rotation(math.radians(a),4,'Z')
            moving=BVHTree.FromPolygons([mat@v for v in coords],faces)
            for ob in [case,unit]+neighbours:
                check(not moving.overlap(static[ob]),('Door sweep',door.name,a,ob.name))
    # Read the actual vane housing orientation from the face of the control panel.
    mesh=unit.data
    verts={i for f in mesh.polygons if mesh.materials[f.material_index].name=='J4·墨黑屏' for i in f.vertices}
    p=np.array([unit.matrix_world@mesh.vertices[i].co for i in sorted(verts)])
    check(len(p)>4,'Missing control panel')
    _,_,vh=np.linalg.svd(p-p.mean(0),full_matrices=False)
    normal=vh[-1]
    if normal[0]<0:normal=-normal
    yaw=math.degrees(math.atan2(normal[1],normal[0]))
    check(abs(yaw+34.)<.12 and abs(normal[2])<.003,('Air conditioner angle',yaw))
    top=extent(unit)[1,2]-4.552
    check(abs(top-1.95)<.003,'AC height')
    return dict(degree_samples_per_door=91,door_positions=91*len(doors),
                furniture_pairs=len(furniture)*(len(furniture)-1)//2,
                desk_to_platform_m=round(float(step_clearance),6),
                ac_front_deg=round(yaw,3),ac_height_m=round(float(top),4))


def classroom(report,full):
    s=activate('24')
    c=report['classroom']
    all_new=matches(s,'J4·')
    check(set(o.name for o in all_new)==set(c['groups']['objects']),'Missing classroom mesh')
    for n in ['25']+(['31']if full else []):
        check(all(o.name in scene(n).objects for o in all_new),'Unlinked classroom '+n)
    ref=scene('37')
    check(not matches(ref,'J4·') and len(matches(ref,'J4底·24 课桌 ·'))==48,'Old classroom not preserved')
    for name in c['groups']['retired']:
        check(name not in s.objects and name not in scene('32').objects,'Retired item '+name)
        if name.startswith('24 '):check(name in ref.objects,'Missing original '+name)
    for tag,expected in c['markers'].items():
        n,f=tag.split('_')
        camera(scene(n),int(f),expected)
    doors=sorted((o for o in all_new if o.get('格号')),key=lambda o:o['格号'])
    check([o['格号']for o in doors]==list(range(1,40)),'Locker labels')
    panels=matches(s,'J4·前墙 | 推拉绿板')
    desks=matches(s,'24 课桌 ·')
    chairs=matches(s,'24 课椅 ·')
    check(len(panels)==2 and len(desks)==len(chairs)==48,'Furniture totals')
    for rows in [desks,chairs]:
        check(all(sum(o.get('HZ2_排数')==i for o in rows)==6 for i in range(1,9)),'Rows')
    check(sum('三叶吊扇' in o.name for o in all_new)==2,'Fans')
    check(sum('移动书架' in o.name for o in all_new)==3,'Book trays')
    reach=max(max(math.hypot(v.co.x,v.co.y)for v in o.data.vertices)+o.matrix_world.translation.x for o in doors)
    clearance=min(extent(o)[0,0]for o in chairs)-reach
    check(clearance>.08,'Door swing clearance')
    travel(s,doors,panels)
    motion=room_motion(s,doors,desks,chairs)
    clearance_chalk=chalk_clearance(s,panels)
    axis=matches(s,'J4·前墙 | 中屏、固定板')[0].matrix_world.translation.y
    defaults=sorted(round(o.matrix_world.translation.y-axis,4) for o in panels)
    check(defaults==[-1.59,.584],'Board placement')
    core=matches(s,('J4·','24 课桌 ·','24 课椅 ·','24 书、本与文具 ','24 桌斗 ·','24 北窗 ·','24 本间双门 ·','24 邻间外立面 '))
    signature=fingerprint(core)
    cut=activate('32')
    partial=c['sections']['partial']+list(c['sections']['restored'])
    check('剖 · J4·前墙 | 五星红旗' in partial,'Flag omitted')
    maxima=[]
    for name in partial+[o.name for o in all_new if o.name in cut.objects]:
        o=cut.objects[name]
        for n,k in c['sections']['planes']:
            vec=Vector(n)
            high=max((o.matrix_world@v.co).dot(vec)-k for v in o.data.vertices)
            check(high<.0002,(name,'section overrun',high))
            maxima.append(high)
    return dict(rear_motion=motion,parts=len(core),editable_new=len(all_new),doors=len(doors),panels=len(panels),
                rear_clearance_m=round(float(clearance),6),desk_pairs=len(chairs),
                cut_parts=len(partial),cut_overrun_m=round(max(0.,max(maxima)),7),
                panel_offsets_m=defaults,chalk_swept_clearance_m=clearance_chalk,classroom_sha256=signature)


def joined():
    s=activate('31')
    a,b=np.array([[-3.504,82.878,4.565],[6.265,91.71,8.287]])
    def near(o):
        lo,hi=extent(o)
        return bool((lo<b).all() and (hi>a).all())
    exterior=[tree(o)for o in s.objects if o.type=='MESH' and o.name not in scene('24').objects and near(o)]
    for ob in matches(s,'J4·'):
        q=tree(ob)
        check(not any(t.overlap(q)for t in exterior),'Envelope '+ob.name)
    rays=0
    for y,sign,xs in [(91.,1,[*np.linspace(-2.77,.764,18),*np.linspace(2.,5.504,18)]),
                      (84.,-1,[*np.linspace(-1.93,.78,13),*np.linspace(1.96,4.749,13)])]:
        for x in xs:
            for z in np.linspace(5.53,7.385,9):
                rays+=1
                origin=Vector((x,y,z));direction=Vector((0,sign,0))
                check(not any(t.ray_cast(origin,direction,1.20)[-1] is not None for t in exterior),'Blocked sample')
    return dict(envelope_candidates=len(exterior),open_rays=rays)

def stand_edges(report):
    import stadium as st
    s=activate('01')
    for name in (st.COURT,st.ROOF,st.SCREEN,st.VENT,st.PIPES,st.TUNNEL,st.CLIPS,st.REAR):
        check(name in scene('31').objects,'Missing corrected stand component '+name)
    ceiling=tree(s.objects[st.ROOF],'悬臂·吊顶浅灰')
    outer=tree(s.objects[st.ROOF],'屋盖·银灰烤漆')
    pad=tree(s.objects[st.COURT],'球场·松绿')
    def points(o,slot):
        return [o.matrix_world@o.data.vertices[i].co for i in
            sorted({i for p in o.data.polygons if p.material_index==slot for i in p.vertices})]
    roof_count=feet=0
    margin=10.
    for name,slots in [(st.VENT,(2,)),(st.SCREEN,(0,2)),(st.PIPES,(2,))]:
        obj=s.objects[name]
        check(not tree(obj).overlap(outer),'Roof piercing '+name)
        for slot in slots:
            for p in points(obj,slot):
                if p.z>10.:
                    top=st.hit_z(outer,p,10.)
                    low=st.hit_z(ceiling,p,10.)
                    check(.0022<p.z-low<.0028 and top-p.z>.5,'Cantilever top contact '+name)
                    margin=min(margin,top-p.z)
                    roof_count+=1
                elif p.z<1.:
                    check(.0008<st.hit_z(pad,p,1.,False)-p.z<.0012,'Cantilever leg '+name)
                    feet+=1
    check(roof_count==1124 and feet==68,'Stand contact counts')
    fittings=s.objects[st.PIPES]
    for p in points(fittings,1):
        check(.02<st.hit_z(ceiling,p,10.)-p.z<.07,'Recessed fitting above soffit')
    tunnel=s.objects[st.TUNNEL]
    deck=tree(tunnel,'看台·塑胶铺地')
    lintel=tree(tunnel,'灰混凝土')
    for p in points(tunnel,10):
        delta=st.hit_z(deck,p,1.,False)-p.z if p.z<1. else p.z-st.hit_z(lintel,p,2.)
        check(.0008<delta<.0012,'Tunnel pillar')
    lamps=0
    for p in points(tunnel,9):
        if p.z<2.8:continue
        check(.0008<p.z-st.hit_z(lintel,p,2.)<.0012,'Tunnel lamp')
        lamps+=1
    check(lamps==24,'Tunnel count')
    stud=tree(s.objects[st.CLIPS])
    check(len(stud.overlap(tree(tunnel,'砂岩·米色')))>0 and
          len(stud.overlap(tree(tunnel,'黄铜旧化')))>0,'Tunnel handrail contacts')
    for label,slot in [(st.COURT,0),('看台端部 · 侧向直梯',6)]:
        pts=points(s.objects[label],slot)
        check(len(pts)==8 and sum(abs(p.z+.095)<.0001 for p in pts)==4,'South pavement')
    wall=s.objects[st.REAR]
    for i in (5,6,8):
        check(sum(abs(p.x-103.835)<.0001 for p in points(wall,i))==28,'Rear wall closure')
    check(sum(abs(p.z-7.788)<.0001 for p in points(wall,10))==16,'Porch fitting')
    for label in report['stadium']['porch']['doors']:
        pts=points(s.objects[label],0)
        check(abs(min(p.x for p in pts)-103.835)<.0001 and
              abs(min(p.z for p in pts)-4.168)<.0001,'Door frame')
    return dict(roof_joints=roof_count,ground_joints=feet,roof_margin_m=round(margin,6),
                overhang_lights=7,passage_lights=lamps//4,porch_doors=7)


def sports(report):
    s=activate('01')
    other=scene('31')
    for target in (s,other):
        for section in ['field','stadium','canopy','timing']:
            for n in report[section]['new']:check(n in target.objects and not target.objects[n].hide_viewport,n)
        check('投掷圈与扇形落地区' not in target.objects and '投掷圈 · 扇形草地与白线' in target.objects,'Throwing sector')
        check('白色大跨膜顶 · 抛物线主拱' not in target.objects,'Duplicate membrane')
        check(len(matches(target,'篮架'))==12,'Hoops')
    seats=s.objects[report['stadium']['new'][0]]
    tread=[]
    for p in seats.data.polygons:
        if p.normal.z>.999 and p.area>.50 and seats.data.materials[p.material_index].name=='坐阶·水磨石':
            tread.append(seats.matrix_world@p.center)
    check(len(tread)==30 and len({round(t.z,4)for t in tread})==10,('Seat levels',len(tread)))
    check(report['canopy']['bays']==12 and report['canopy']['ribs']==13,'Roof rhythm')
    sheet=tree(s.objects[report['canopy']['new'][0]])
    cheek=tree(s.objects['J0·看台 | 北端斜压墙及石材分格'])
    for i,item in enumerate(report['grove']['trees']):
        o=s.objects[item['object']]
        check(not tree(o).overlap(cheek if i==9 else sheet),'Tree crosses sports building '+o.name)
    count=0
    for name,mat,ids in [('红跑道 · 8 道','塑胶·绛红',(6,7,8,9)),('西北小球场','天然草场',(15,16))]:
        ground=tree(s.objects[name],mat)
        for i in ids:
            ob=s.objects['训练球门.%03d'%i]
            pts=[ob.matrix_world@v.co for v in ob.data.vertices]
            z=min(p.z for p in pts)
            for p in pts:
                if p.z>=z+.004:continue
                hit=ground.ray_cast(p+Vector((0,0,.1)),Vector((0,0,-1)),.2)[0]
                check(hit is not None and -.0031<p.z-hit.z<.0001,'Goal support '+ob.name)
                count+=1
    check(count==120,('Feet',count))
    s=activate('31')
    roof=[tree(s.objects[n])for n in report['gym_skin']['objects']]
    low=999.
    inside=matches(s,('28 钢桁架','28 浅灰屋盖'))
    check(inside,'Interior gym elements')
    rays=0
    for o in inside:
        t=tree(o)
        check(not any(t.overlap(cover)for cover in roof),'Sports roof clash '+o.name)
        for v in o.data.vertices:
            p=o.matrix_world@v.co
            if p.z>16.25:
                h=roof[0].ray_cast(p,Vector((0,0,1)),5.)[-1]
                check(h is not None and h>.23,'Roof clearance '+o.name)
                low=min(low,h);rays+=1
    check(rays>100 and low<1.5,'Gym sample')
    for extension,size in [('dorm_details',3),('heqin_base',1)]:
        items=report[extension]['objects']
        check(len(items)==size and all(n in s.objects and n in scene('01').objects for n in items),extension)
    current=report['pool_grove']
    check(current['ground']['threshold_pad'] in s.objects,'Pool threshold')
    check(len(current['trees'])==7,'Pool trees')
    for item in current['trees']:
        for sid in ['01','31','35']:
            check(item['old'] not in scene(sid).objects and item['current'] in scene(sid).objects,'Pool tree '+item['old'])
    return dict(roof_minimum_m=round(low,5),roof_samples=rays,goal_supports=count,
                seat_treads=len(tread),trees_checked=len(report['grove']['trees']))


def fold_minimum(au,objects):
    """Lower bound for vertical clearance, including the inside of long faces.

    On each side of the fold both surfaces are affine on each inner triangle.
    The minimum lies at an original vertex or a crossing of its edge with
    the fold. We continue the two planes beyond the sides conservatively.
    """
    gaps={}
    for o in objects:
        mesh=o.data
        mesh.calc_loop_triangles()
        pts=np.array([au.local(o.matrix_world@v.co) for v in mesh.vertices])
        y,z=pts[:,1],pts[:,2]
        floor=np.array([au.roof(v)-au.THICK for v in y])
        margin=float(np.min(floor-z))
        vs=np.empty(len(mesh.loop_triangles)*3,dtype='i')
        mesh.loop_triangles.foreach_get('vertices',vs)
        a=vs
        b=vs.reshape((-1,3))[:,[1,2,0]].ravel()
        cut=(y[a]-au.FOLD)*(y[b]-au.FOLD)<0
        if cut.any():
            u,w=a[cut],b[cut]
            t=(au.FOLD-y[u])/(y[w]-y[u])
            cross=z[u]+t*(z[w]-z[u])
            margin=min(margin,float(au.VALLEY-au.THICK-cross.max()))
        check(margin>.10,'Insufficient space below roof valley '+o.name)
        gaps[o.name]=round(margin,6)
    return gaps


def survey(report):
    import hall_survey as hs
    data=report['hall_survey']
    s=activate('38')
    objs=[s.objects[k]for k in data['objects']]
    check(len(objs)==6 and len(s.objects)==8 and s.camera.name==data['camera'],'Survey set')
    check(all(len(o.users_scene)==1 for o in s.objects),'Survey option exported to another scene')
    check(all(o.parent and o.parent.name=='J5·箴华航拍备选原点' for o in objs),'Survey origin')
    sheet=tree(s.objects[hs.SHEET])
    rim=tree(s.objects[hs.EDGE])
    readings=[]
    def at(body,x,y,expected):
        hit=body.ray_cast(Vector(hs.pos(x,y,16.)),Vector((0.,0.,-1.)),12.)[0]
        check(hit is not None and abs(hit.z-expected)<.00008,('Survey trace',x,y,expected,str(hit)))
        readings.append(round(hit.z,5))
    for y in [0.,hs.TURN-.001,27.75727]:
        at(sheet,0.,y,hs.height(y))
    at(rim,0.,-2.85,11.75)
    at(rim,0.,28.03,10.142)
    return dict(samples_m=readings,ribs=data['rib_positions'],mesh_sha256=fingerprint(objs))


def garden_view(au,full):
    s=activate('31' if full else '29')
    from gallery_understair import BACK, ARC, REAR
    wall=s.objects[BACK if full else REAR]
    glass=tree(wall,'室内 · 玻璃')
    trim=tree(wall,'室内 · 米白铝')
    blockers=[s.objects['29 弧形隔墙 · 柱套与踢脚'],s.objects['29 后墙吸声木条 · 暗缝与黑色衬布'],
              s.objects['29 浅木顶面 · 内嵌铝线与侧光槽']]
    if full:blockers.extend([s.objects[au.JOIN],s.objects[ARC],s.objects[au.BOWWALL]])
    covers={o.name:tree(o)for o in blockers}
    normal=Vector((-au.U[1],au.U[0],0.))
    count=0
    centres=[-10.48,-6.965,-3.475,0.,3.475,6.965,10.48]
    for xc in centres:
        for u in (-1.048,-.343,.343,1.048):
            x=xc+u
            for z in (7.97,8.27,8.57,8.87):
                p=Vector(au.loc(x,au.face(x)-.62,z))
                check(glass.ray_cast(p,normal,1.)[0] is not None,('No glass',x,z))
                check(trim.ray_cast(p,normal,1.)[0] is None,('Blocked by mullion',x,z))
                for k,b in covers.items():
                    check(b.ray_cast(p,normal,1.)[0] is None,('Covered pane',k,x,z))
                count+=1
    ends=[]
    for m in wall.data.polygons:
        if m.material_index==2:
            ends.extend((wall.matrix_world@wall.data.vertices[i].co).z for i in m.vertices)
    check(abs(max(ends)-9.)<.001,'Interior window level')
    if full:
        s=activate('01')
        check(au.SILL in s.objects and au.SILL not in scene('31').objects,'Window infill')
        for k in au.OPENINGS:
            win=s.objects[k]
            top=max((win.matrix_world@win.data.vertices[i].co).z for f in win.data.polygons
                    if f.material_index==5 for i in f.vertices)
            check(abs(top-max(ends))<.001,'Window pair '+k)
        activate('31')
    return dict(rays=count,frame_z_m=[round(min(ends),5),round(max(ends),5)],matched_exterior=7 if full else 0)


def auditorium(report,full):
    import auditorium as au
    data=report['auditorium']
    package=data['interior']
    base=activate('29')
    hall=[base.objects[k]for k in sorted(package['meshes'])]
    check(len(hall)==10 and len(package['lights'])==21,'Auditorium components')
    check(all(scene('33').objects.get(o.name)==o for o in hall),'Incomplete auditorium 33')
    check(all(o.name not in scene('32').objects for o in hall),'Cutaway must stay independent')
    result=dict(parts=len(hall),mesh_sha256=fingerprint(hall),windows=garden_view(au,full))
    if not full:return result
    s=activate('31')
    exterior=data['exterior']
    import gallery_east as east
    from gallery_audience import OLD_WALL,TARGET_WALL
    from gallery_understair import BACK, REAR
    walls={east.LINING:east.INNER,OLD_WALL:TARGET_WALL,REAR:BACK}
    for origin,new in walls.items():
        check(origin in package['meshes'] and origin not in s.objects and new in s.objects
              and list(s.objects[new].users_scene)==[s] and s.objects[new].data!=base.objects[origin].data,
              'Music-hall lining '+origin)
    check(all(s.objects.get(o.name)==o for o in hall if o.name not in walls),'Incomplete auditorium 31')
    check(east.INNER in s.objects and east.CORNICE in s.objects and east.WALL not in s.objects,
          'Unpaired north-east openings')
    for sid in ['01','27','31']:
        names=[east.CORNICE if sid=='31' and n==east.WALL else n for n in exterior['new']]
        check(all(n in scene(sid).objects for n in names),'Hall roof missing '+sid)
    sheet=tree(s.objects[au.PANEL])
    # The reference and event editions keep their own window geometry.
    # Test both the original and the matched lining against the same roof.
    hall=hall+[s.objects[name] for name in walls.values()]
    # Check full triangles too. An overlong face could meet the low line
    # even if each vertex stayed under one of the two slopes.
    clearance=100.
    count=0
    highs={}
    for o in hall:
        check(not tree(o).overlap(sheet),'Hall cladding conflict '+o.name)
        hi=[]
        for v in o.data.vertices:
            p=o.matrix_world@v.co
            x,y,z=au.local(p)
            if z<6.90:continue
            hi.append(z)
            hit=sheet.ray_cast(p,Vector((0,0,1)),7.)[-1]
            if hit is not None:
                clearance=min(clearance,hit);count+=1
            else:
                check(abs(x)>=au.width(y)-.025 or y>=au.DEPTH-.02 or y<=au.face(x)+.03,
                      'Hole in auditorium envelope '+o.name)
        highs[o.name]=round(max(hi),5)
    check(count>10000 and clearance>.02,'Clearance over auditorium')
    levels=[]
    for y in [0.,au.FOLD-.001,au.DEPTH-.15]:
        z=sheet.ray_cast(Vector(au.loc(.0,y,15.)),Vector((0,0,-1)),10.)[0].z
        check(abs(z-au.roof(y))<.00005,'Roof survey profile')
        levels.append(round(z,5))
    check(levels[0]>levels[2]>levels[1],'Reversed slope')
    supports=report['heqin_supports']
    check(supports['pads']==129 and len(supports['objects'])==4,'Plant supports')
    for k in supports['objects']:
        o=s.objects[k]
        check(k in scene('01').objects and abs(extent(o)[0,2]-supports['deck_z'])<.02,'Unseated roof pad')
    margins=fold_minimum(au,hall)
    result.update(roof_samples=count,vertex_clearance_m=round(clearance,6),surface_samples_z_m=levels,
                  underside_clearance_m=min(margins.values()),by_part_clearance_m=margins,
                  max_z_m=highs,heqin_supports=supports['pads'])
    return result


def main(src,target):
    src=src.resolve(strict=True);target=target.resolve(strict=True)
    checksum=sha(src)
    mode=SOURCES[checksum]
    full=mode=='campus'
    report=json.loads(target.with_suffix('.geometry.json').read_bytes())
    check(mode==report['type'] and report['source_sha256']==checksum and report['format']==VERSION,'Base release')
    check(report['sha256']==sha(target) and report['bytes']==target.stat().st_size,'Work copy digest')
    bpy.ops.wm.open_mainfile(filepath=str(target),load_ui=True,use_scripts=False)
    import ib_interior
    initial='31' if full else ib_interior.B_SCENE
    check(bpy.context.scene==scene(initial),'Startup scene')
    if not full:
        check(scene(initial).frame_current==1 and scene(initial).camera is not None
              and scene(initial).camera.name=='J14·B·视角·竹庭弧窗阶梯厅','International opening view')
    check(not d.libraries and not any(t.use_module for t in d.texts),'Unexpected libraries or embedded scripts')
    totals={s.name:len(s.objects)for s in d.scenes}
    check(totals==report['scenes'] and len(totals)==SCENE_COUNT[mode],'Scene count mismatch')
    check(len({s.name.split(' ',1)[0] for s in d.scenes})==len(totals),'Duplicate scene numbers')
    check(all(s.get('HZ2_版本')==VERSION for s in d.scenes),'Inconsistent scene versions')
    result={'format':VERSION,'file':mode,'sha256':report['sha256'],'scenes':len(totals)}
    result['ib_interior']=ib_interior.verify(full)
    before=report['ib_interior']['checks']
    after=result['ib_interior']
    different=sorted(k for k in set(before)|set(after) if before.get(k)!=after.get(k))
    check(before==after,'International interior readback '+str(different))
    from ib_checks import check_turns
    result['ib_turns']=check_turns(full)
    if full:
        import arbor_check
        result['trees']=arbor_check.verify(report['trees'])
        import summit_crown
        result['summit_crown']=summit_crown.verify()
        check(result['summit_crown']==report['summit_crown'],'Summit branch readback')
        joined_scene=scene('31')
        check(joined_scene.frame_current==156,'Badminton opening frame')
        check('场地基底' in joined_scene.objects and '合 · 场地基底' not in joined_scene.objects,'Slab')
        check(report['west']['camera'] in scene('35').objects and report['west']['camera'] not in scene('01').objects,'Stair alternative')
        camera(joined_scene,151,report['join']['new_view'])
        register=report['view26']
        check(all(n in scene('26').objects and n in scene('01').objects for n in register['current']),'Window view out of sync')
        check(all(n not in scene('26').objects for n in register['removed']),'Old objects in window view')
        result['window_view']=len(register['current'])
        import court_seats,door_mounts
        result['sports']=sports(report)
        result['backboards']=court_seats.verify()
        result['stand_edges']=stand_edges(report)
        import stand_walk
        result['stand_walk']=stand_walk.verify(report['stand_walk'])
        result['door_mounts']=door_mounts.verify(report['door_mounts'])
        south=scene('31').objects['J3·泳馆·四跨深窗与砖带']
        check(not any(m.name in ('匾额·浅绿铜','号码·暖白')for m in south.data.materials),'Historical plaque')
        result['envelope']=joined()
        result['hall_survey']=survey(report)
    import badminton_section
    result['badminton_section']=badminton_section.verify(full,fingerprint)
    cut=d.collections[badminton_section.GROUP]
    result['badminton_section']['surface_sha256']=section_surface(o for o in cut.all_objects if o.type=='MESH')
    result['auditorium']=auditorium(report,full)
    result['classroom']=classroom(report,full)
    if full:
        for name in ('covered_court','gate_survey','hall_current','lake_details','location_studies',
                     'statue_survey','courtyard_studies','garden_studies','bell_survey'):
            activate('01')
            print('READBACK',name,flush=True)
            result[name]=__import__(name).verify()
    import stage_details,south209,south_steps,east_bays
    result['stage_details']=stage_details.verify(full)
    result['south209']=south209.verify(full)
    result['east_bays']=east_bays.verify(full)
    check(report['east_bays']['checks']==result['east_bays'],'East gallery readback')
    result['south_steps']=south_steps.verify(full)
    import door_studies
    result['door_studies']=door_studies.verify()
    check(result['door_studies']==report['door_studies']['checks'],'Door samples readback')
    import zhongyun_stair
    result['zhongyun_stair']=zhongyun_stair.verify(full)
    check(result['zhongyun_stair']==report['zhongyun_stair']['checks'],'Stair readback')
    for name in ('gallery_rain','dafu','tower','annual_ring',
                 'admin_yard','north_landing','garden_canopy','qian_link',
                 'heqin_stair','dorm_landing','admin_meeting','admin_hub','admin_north','admin_entry')+(('east_garden',) if full else ()):
        print('READBACK',name,flush=True)
        result[name]=__import__(name).verify(full)
        check(result[name]==report[name]['checks'],name+' readback')
    import teaching_roof
    result['teaching_roof']=teaching_roof.verify()
    check(result['teaching_roof']==report['teaching_roof']['checks'],'Teaching roof readback')
    activate('31' if full else '24')
    import photo_gallery
    result['photo_gallery']=photo_gallery.verify(full,report['photo_gallery'])
    check(result['photo_gallery']==report['photo_gallery']['checks'],'Teaching gallery readback')
    import living_walk
    result['living_walk']=living_walk.verify(full)
    check(result['living_walk']==report['living_walk']['checks'],'Residential walk readback')
    if full:
        import lakeside
        # JSON encodes the window extents and panel counts as arrays.
        # Compare the same representation, without coercing numeric types to text.
        result['lakeside']=json.loads(json.dumps(lakeside.verify(),allow_nan=False))
        import gallery_detail
        result['gallery_detail']=gallery_detail.verify()
        check(result['gallery_detail']==report['lakeside']['detail']['checks'],'Gallery detail readback')
        check(result['lakeside']==report['lakeside']['checks'],'Lakeside route readback')
        import porch
        result['porch']=porch.verify()
        check(result['porch']==report['porch']['checks'],'Porch route readback')
        import international
        result['international']=international.verify()
        check(result['international']==report['international']['checks'],'International campus readback')
    check(sha(src)==checksum and sha(target)==report['sha256'],'Inputs changed on disk')
    print('VERIFIED '+json.dumps(result,sort_keys=True,ensure_ascii=False,allow_nan=False),flush=True)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if len(args)!=2:raise ValueError('Use -- SOURCE.blend OUTPUT.blend')
    main(Path(args[0]),Path(args[1]))
