# SPDX-License-Identifier: GPL-3.0-or-later
"""The international department at walking scale. Only scene 31 receives the survey."""
from mathutils import Matrix
from kit import activate, scene, d, bpy
from survey_parts import Study, require, tree, check_views
from international_parts import PREFIX, Finishes, GROUND, DECK
import international_site as site

NOTE='国际部室外多段实拍，位置按共同特征和原航拍模型配准。板厚、背面与遮挡处为近似，非实测。'
MODULES=('deck','curve','bamboo','wings','pavilion','street','link','north','frame',
         'field','front','lane','signs','west','weather')
# Eye, target and horizontal focal length. Preserve earlier timeline markers.
VIEWS={
    1501:('前庭与翻书塔',(-166.946,54.708,4.524),(-174.227,57.987,5.621),18.4),
    1511:('红檐转角',(-169.961,55.339,4.586),(-175.236,61.303,5.365),16.313),
    1521:('东门玻璃厅',(-169.345,54.475,4.494),(-162.197,57.998,4.637),19.6),
    1531:('并列窄窗',(-184.336,65.025,4.517),(-184.867,72.926,4.96),18.4),
    1541:('竹院西廊',(-185.484,83.295,4.547),(-183.388,75.605,4.52),20.1),
    1551:('竹院小径',(-174.853,72.336,1.786),(-178.724,80.083,2.364),20.3),
    1561:('弧阶俯视',(-178.244,84.97,4.56),(-176.3,76.8,1.12),18.),
    1571:('北平台白檐',(-183.157,90.349,4.565),(-176.332,86.24,4.639),18.5),
    1581:('沿墙双跑',(-174.493,95.447,1.581),(-181.05,90.917,2.337),16.313),
    1591:('树池与棕榈',(-163.051,112.121,1.749),(-169.019,106.843,2.301),18.),
    1601:('球场拱架',(-176.117,116.765,1.91),(-171.176,122.821,3.615),16.304),
    1611:('玻璃连桥',(-177.747,124.431,1.728),(-158.286,126.478,4.489),21.8),
    1621:('蓝篷与通道',(-154.099,127.782,1.661),(-156.201,120.064,2.725),16.313),
    1631:('北院门廊',(-143.836,165.171,1.385),(-150.203,160.327,1.383),33.023),
    1641:('东侧凹院',(-131.314,71.273,1.616),(-138.598,74.406,3.394),16.283),
    1651:('东沿蓝道',(-131.028,99.152,1.699),(-136.317,105.04,2.863),16.283),
    1661:('三级花台',(-174.743,32.871,1.93),(-174.752,40.725,3.454),32.818),
    1671:('东南双翼',(-132.089,24.772,11.749),(-168.387,61.774,7.356),32.),
    1681:('国际部全景',(-110.34,13.5,74.91),(-168.73,95.123,5.74),26.5),
    1691:('东门提示牌',(-165.27,56.937,4.54),(-164.31,56.905,4.542),46.),
    1701:('六角亭与西侧雨廊',(-220.07,85.557,1.574),(-208.639,79.47,2.434),18.1),
    1711:('西路转角',(-194.883,92.012,1.591),(-187.618,103.35,2.583),17.51),
    1721:('西端绿门',(-224.619,86.717,1.583),(-224.456,79.355,2.423),17.7),
    1731:('西北鸟瞰',(-216.122,150.177,68.922),(-168.901,100.927,3.39),26.2),
    1741:('西线看球场',(-185.468,113.766,2.119),(-167.168,127.547,3.63),26.6),
    1751:('北院弧棚与砂池',(-164.697,165.982,2.012),(-166.393,156.57,1.471),23.8),
    1761:('后门外梯',(-183.772,164.541,1.712),(-179.669,155.631,2.413),21.8),
    1771:('玻璃挑厅与包柱',(-179.861,136.167,1.713),(-171.211,137.322,2.256),20.2),
    1781:('后院树下弯径',(-185.081,165.454,1.65),(-190.948,158.822,1.113),29.2),
}


def apply():
    sc=activate('31')
    st=Study(None,PREFIX,Matrix.Identity(4),True,NOTE)
    m=Finishes()
    fit=site.fit(st,m)
    for key in MODULES:
        print('INTERNATIONAL',key,flush=True)
        __import__('international_'+key).install(st,m)
    for frame,(label,p,q,lens) in VIEWS.items():
        cam=st.view(label,None,p,q,lens,master_frame=frame)
        cam.data.sensor_fit='HORIZONTAL'
        cam.data.sensor_width=36.
    sc['HZ2_国际部']=NOTE
    record=st.record()
    record['patch']=fit
    record['checks']=verify()
    return record


def verify():
    """Read back the scene links, surveyed stairs, clearances and the fixed court structure."""
    # On a fresh open, unlinked originals in 01 can have an unevaluated matrix_world
    # even when their 31 counterparts are already visible. Evaluate both dependency graphs.
    window=bpy.context.window
    previous=window.scene
    try:
        initial=activate('01')
        sc=activate('31')
        return _verify(sc,initial)
    finally:
        if window.scene!=previous:
            window.scene=previous
            bpy.context.view_layer.update()


def _verify(sc,initial):
    from mathutils import Vector
    check_views(sc,PREFIX,VIEWS)
    require(sc.frame_end>=max(VIEWS),'International camera range')
    for i,(label,eye,target,lens) in VIEWS.items():
        cam=next(m.camera for m in sc.timeline_markers if m.frame==i and m.camera)
        direction=Vector(target)-Vector(eye)
        axis=cam.matrix_world.to_quaternion()@Vector((0,0,-1))
        require(cam.name==PREFIX+'视角·'+label and cam.type=='CAMERA' and
                (cam.matrix_world.translation-Vector(eye)).length<.0002 and
                axis.dot(direction.normalized())>.99999 and abs(cam.data.lens-lens)<.0001 and
                cam.data.sensor_fit=='HORIZONTAL' and cam.data.clip_end>direction.length,
                ('International camera pose',i))
    changed=site.sources(initial)
    require(all(key not in sc.objects for key in changed),'Old international shell in 31')
    for key in site.KEPT:
        require(sc.objects[key]==initial.objects[key],key)
    for key,label in site.SPIRAL.items():
        obj=sc.objects[PREFIX+label]
        src=initial.objects[key]
        shifted=Matrix.Translation((0.,0.,site.PAINT_RISE))@src.matrix_world
        require(obj.data==src.data and (obj.matrix_world.translation-shifted.translation).length<.0001,key)
    for key,label in site.TOWER.items():
        obj=sc.objects[PREFIX+label]
        src=initial.objects[key]
        original=Matrix.Translation(site.TOWER_SHIFT)@src.matrix_world
        require(obj.data==src.data and (obj.matrix_world.translation-original.translation).length<.0001,key)
    for key in (*site.TREES,*site.ROADSIDE):
        require(key not in sc.objects and sc.objects[PREFIX+key].data==initial.objects[key].data,key)
    for sid in ('01','15','17','35'):
        require(not any(o.name.startswith(PREFIX) for o in scene(sid).objects),'Unexpected patch '+sid)
    for key,label,count,spans in site.CUTS:
        obj=sc.objects[PREFIX+label]
        require(len(obj.data.vertices)==count-sum(b-a for a,b in spans),label)
        require(len(initial.objects[key].data.vertices)==count,key)
    from international_signs import NOTICE
    require(sc.objects[PREFIX+'东门家长提示及拉字贴']['版面']=='\n'.join(NOTICE),'Notice layout')
    result={'cameras':len(VIEWS),'frames':list(VIEWS),'shared_trees':len(site.TREES)+len(site.ROADSIDE),
            'culms':int(sc.objects[PREFIX+'逐节青竹与箨环']['竹秆数']),
            'patch_mesh_objects':sum(o.type=='MESH' and o.name.startswith(PREFIX) for o in sc.objects)}
    require(result['culms']>=80,'Bamboo grove')
    import international_lane
    result['east_approach']=international_lane.verify(sc,initial)
    result.update(verify_routes(sc))
    result.update(verify_frame(sc))
    result.update(verify_west(sc))
    result.update(verify_north(sc))
    return result


def surface(sc,*names):
    return tree([sc.objects[PREFIX+name] for name in names],Matrix.Identity(4))


def verify_routes(sc):
    import international_curve as spiral
    from international_bamboo import STONE_PATH, TO_STAIR
    from international_deck import HEAD, TOE, HALF, END, TOP, NSTEP
    from international_link import LX, RX, FLOOR, PASSAGES, GRID, BLUE_X, BLUE_Y, blue_point
    from international_lane import BREAKS, APRON_X
    from mathutils import Vector
    down=Vector((0.,0.,-1.))
    east=Vector((1.,0.,0.))
    count=0

    def walk(bvh,x,y,z,err=.004):
        nonlocal count
        start=Vector((x,y,z+1.969))
        p=bvh.ray_cast(start,down,2.04)[0]
        require(p is not None and abs(p.z-z)<err,('Step or clearance',x,y,z,p))
        count+=1

    main=surface(sc,'南向大阶基体与接路铺地','南阶分板及防滑线','南阶侧石和东侧平台',
                 '逐块花岗石与水泥拼缝','北梯石板与圆鼻口','北梯随坡栏杆与开扇',
                 '梯脚玻璃篷与斜撑','北侧沿墙两跑各十级','梯前水泥地与路缘',
                 '横纹夹胶栏板与不锈钢横杆','临竹与花池旁八张三拼条凳','北平台及竹院转角条凳')
    y=HEAD
    for i in range(21):
        d=.896 if i==10 else .364
        for x in (-193.47,-188.964,-183.868):
            walk(main,x,y-d*.5,DECK-(i+1)*(DECK-GROUND)/21)
        y-=d
    for start,end,low in ((TOE,END,GROUND),(HALF,TOP,GROUND+10*NSTEP)):
        for j in range(10):
            # The last rise ends at the landing. Probe the nose and the passage through
            # the two open gate leaves separately, clear of their hinge posts.
            x=TOP-.053 if end==TOP and j==9 else start-(j+.5)*(start-end)/9
            for y in (93.677,94.613,95.703):
                walk(main,x,y,low+(j+1)*NSTEP,.014)
    walk(main,(HALF+END)*.5,94.772,GROUND+10*NSTEP)
    for u in (-.571,0.,.571):
        for y in (92.69,93.573,94.176,94.911):
            walk(main,-186.67+u,y,DECK,.014)
    for x,y in ((-189.255,55.325),(-185.115,66.52),(-184.795,76.75),(-185.093,87.5),
                (-186.512,94.434),(-178.395,86.634),(-173.32,88.853),(-168.563,55.15)):
        walk(main,x,y,DECK,.014)

    t=surface(sc,'竹院弧形扇步和上平台','扇步单侧玻璃栏和圆管扶手','沿弧墙连续斜压顶',
              '圆弧砖墙和三道花岗岩带','林下岔道与贴墙水沟','院内两张石靠背椅','逐节青竹与箨环')
    for j in range(spiral.COUNT):
        a=spiral.FIRST+(j-.5)*(spiral.LAST-spiral.FIRST)/(spiral.COUNT-1)
        z=DECK-j*(DECK-spiral.BOTTOM)/spiral.COUNT
        for r in (.34,.622,.953):
            walk(t,*spiral.point(a,r,z))
    for route in (STONE_PATH,TO_STAIR):
        for (x,y),(X,Y) in zip(route,route[1:]):
            for u in (.23,.57,.813):
                walk(t,x+u*(X-x),y+u*(Y-y),spiral.BOTTOM,.007)

    roof=surface(sc,'架空四通道与石墙转角','桥下分缝地砖','外侧玻璃展板与端门','玻璃厅侧边嵌条',
                 '白色连廊过梁和背立面','连廊墙面锚座','场上五根白色圆管柱','五根蓝色防撞柱套')
    rays=0
    for a,b in PASSAGES:
        for u in (.14,.5,.86):
            y=a+u*(b-a)
            walk(roof,(LX+RX)*.5,y,FLOOR,.014)
            for z in (.33,1.25,2.48):
                hit=roof.ray_cast(Vector((LX-.81,y,z)),east,RX-LX+1.415)[0]
                require(hit is None,('Blocked bridge',a,y,z,hit))
                rays+=1
    # Looking across the bridge alone misses transverse partitions behind the cases.
    lengthwise=0
    for x in (LX+.79,(LX+RX)*.5,RX-.79):
        for z in (.33,1.25,2.48):
            hit=roof.ray_cast(Vector((x,111.53,z)),Vector((0.,1.,0.)),22.251)[0]
            require(hit is None,('Blocked lengthwise arcade',x,z,hit))
            lengthwise+=1
    piers=GRID[1:4]
    require(len(piers)==len(BLUE_Y)==3,'Bridge grid / awning supports')
    for y in piers:
        for z,x in ((1.41,LX-.032),(2.254,LX)):
            hit=roof.ray_cast(Vector((LX-.4,y,z)),east,.56)[0]
            require(hit is not None and abs(hit.x-x)<.013,('Missing arcade pier or wrap',y,z))
    for name in ('蓝色遮阳布与边索','蓝篷三根白柱与墙上固定座','架空四通道与石墙转角'):
        ob=sc.objects[PREFIX+name]
        require(not ob.hide_render and not ob.hide_viewport,('Hidden arcade member',name))
    fabric=surface(sc,'蓝色遮阳布与边索')
    supports=surface(sc,'蓝篷三根白柱与墙上固定座')
    for j,y in enumerate(BLUE_Y):
        hit=supports.ray_cast(Vector((BLUE_X-.3,y,2.179)),east,.4)[0]
        require(hit is not None and abs(hit.x-BLUE_X+.106)<.005,('Blue shade post',y))
        for side in (0,1):
            p=Vector(blue_point(side,j/2))
            require(all(bvh.find_nearest(p,.031)[0] is not None for bvh in (fabric,supports)),
                    ('Disconnected shade',j,side))
    approaches=surface(sc,'两翼门道及凹院浅坪','混凝土车道与路沿','东路修剪绿篱1','东路修剪绿篱2')
    for j,(a,b) in enumerate(BREAKS):
        for offset in (-.413,0.,.413):
            y=(a+b)*.5+offset
            # The last opening now meets the r17 music hall apron at its western edge.
            walk(approaches,APRON_X-.125 if j==3 else -137.782,y,.119)
            require(approaches.ray_cast(Vector((-140.337,y,1.05)),east,4.364)[0] is None,'Blocked hedge')
            rays+=1
    return dict(south_risers=21,north_risers=[10,10],north_landing_m=round(END-HALF,3),
                curved_risers=spiral.COUNT,passages=len(PASSAGES),hedge_openings=len(BREAKS),
                walk_samples=count,clearance_rays=rays,bridge_lengthwise_rays=lengthwise,
                bridge_piers=len(piers),shade_posts=len(BLUE_Y))


def verify_frame(sc):
    from international_frame import GROUP,POSTS,SHOES,SURFACE
    from mathutils import Vector
    members=d.collections[PREFIX+GROUP]
    require(len(members.objects)==5 and members in list(sc.collection.children_recursive),'Court frame')
    require(all(o.name in sc.objects and not o.hide_render and not o.hide_viewport
                for o in members.objects),'Hidden court member')
    post=surface(sc,'场上五根白色圆管柱')
    pad=surface(sc,'五根蓝色防撞柱套')
    wall=surface(sc,'连廊墙面锚座')
    beams=surface(sc,'场地横拱与两侧弯撑','双道横撑及腹杆')
    field=surface(sc,'橄榄绿草坪白线与两片红胶地')
    balcony=surface(sc,'北翼四开间与门厅悬挑白板','薄荷绿玻璃及两根白色圆柱','门厅绕角栏杆及遮片')
    require(not balcony.overlap(post) and not balcony.overlap(pad),'Court pole intersects glass foyer')
    require(not balcony.overlap(beams),'Court truss intersects glass foyer')
    for p in POSTS:
        x,y,h=p
        ground=field.ray_cast(Vector((x,y,1.)),Vector((0.,0.,-1.)),1.)[0]
        require(ground is not None and abs(ground.z-SURFACE)<.002,('Field at post',p,ground))
        for z,r,bvh in ((1.23,.139,pad),(2.36,.084,post)):
            hit=bvh.ray_cast(Vector((x-.32,y,z)),Vector((1.,0.,0.)),.32)[0]
            require(hit is not None and abs(x-hit.x-r)<.013,('Court sleeve',x,y,z))
        require(post.find_nearest(Vector(p),.023)[0] is not None and
                beams.find_nearest(Vector(p),.095)[0] is not None,('Court arch',p))
    for p in SHOES:
        require(wall.find_nearest(Vector(p),.079)[0] is not None and
                beams.find_nearest(Vector(p),.088)[0] is not None,('Shoe',p))
    return dict(permanent_frame_meshes=len(members.objects),padded_standards=len(POSTS),
                gallery_connections=len(SHOES),original_barrel_roof=len(site.ROOF))


def verify_west(sc):
    from mathutils import Vector
    from math import ceil
    from international_west import POSTS, SHADE, GAZEBO
    down=Vector((0.,0.,-1.))
    east=Vector((1.,0.,0.))
    original=scene('01').objects['西侧小亭 · 六角攒尖顶']
    pavilion=sc.objects[PREFIX+'六角攒尖顶亭']
    require(pavilion.data==original.data and (pavilion.matrix_world.translation-Vector(GAZEBO)).length<.001,
            'Shared garden pavilion')
    floor=surface(sc,'六角亭石路与西侧弯道','临亭折角固定雨棚','四处浅蓝包柱',
                  '弯道路灯及双禁标牌','雨棚后门洞与圆柱','西端条带石墙及消火栓',
                  '台基西侧米砖与横格窗','数字地画外框及场馆侧棚','弯道侧圆钵')
    shrubs=surface(sc,'西院冬草与台基窄花圃')
    # A centre track and two 28 cm offsets. Sample the real change of heading at the corner.
    path=[(-222.265,85.203),(-216.11,85.79),(-210.506,85.94),(-206.65,86.27),(-202.91,87.01),
          (-201.076,87.639),(-199.309,88.38),(-197.65,89.378),(-196.364,90.831),
          (-195.196,92.315),(-194.211,93.86),(-193.42,95.55),(-192.799,97.36),(-192.13,99.16)]
    count=0
    for p,q in zip(path,path[1:]):
        a,b=Vector((*p,.121)),Vector((*q,.121))
        v=b-a
        normal=v.cross(down).normalized()
        n=ceil(v.length/.117)
        for i in range(n+1):
            for d in (-.28,0.,.28):
                foot=a.lerp(b,i/n)+normal*d
                head=foot-down*1.994
                ground=floor.ray_cast(head,down,2.086)[0]
                require(ground is not None and abs(ground.z-foot.z)<.014,('West path',foot,ground))
                require(shrubs.ray_cast(head,down,1.827)[0] is None,('West path planting',foot))
                count+=1
    for y in POSTS:
        for h,r in ((1.174,.15),(2.347,.111)):
            hit=floor.ray_cast(Vector((SHADE-.328,y,h)),east,.33)[0]
            require(hit is not None and abs(SHADE-hit.x-r)<.012,('West shelter column',y,h))
    return dict(west_sleeves=len(POSTS),west_walk_samples=count,spiral=len(site.SPIRAL))


def verify_north(sc):
    """Check the court-side path all the way to the north drive and the rear stair landing."""
    from math import ceil
    from mathutils import Vector
    down=Vector((0.,0.,-1.))
    trees=[k for k,(x,y,z,s) in site.TREES.items() if -201.3<x<-184. and 102.<y<169.]
    floor=surface(sc,'六角亭石路与西侧弯道','后门弯道和树下砖径','后院草坪与红色胶地',
                  '后门外梯双跑与侧石','后梯不锈钢横栏','固定孔雀绿围栏及小门',
                  '草地半埋胎边界','北翼西侧转角','院角六方灯柱','后梯草坡与紫叶灌木',*trees)
    count=0
    def test(foot):
        nonlocal count
        p=floor.ray_cast(foot-down*1.957,down,2.018)[0]
        require(p is not None and abs(p.z-foot.z)<.009,('North path',foot,p))
        count+=1

    for path in ([(-192.13,99.16),(-191.817,105.31),(-191.672,138.991),(-191.856,142.179),
                  (-195.862,152.738),(-196.119,155.854),(-196.107,161.951),
                  (-195.343,163.816),(-193.293,165.144),(-188.995,165.259),(-181.08,165.115)],
                 [(-196.041,155.789),(-193.703,155.775),(-188.977,155.755),(-185.353,155.761)]):
        for p,q in zip(path,path[1:]):
            a,b=Vector((*p,.12)),Vector((*q,.12))
            v=b-a
            n=ceil(v.length/.172)
            for j in range(n+1):
                for u in (-.349,0.,.349):
                    test(a.lerp(b,j/n)+u*v.cross(down).normalized())
    route=count
    pitch=(-177.829+185.196-1.213)/18
    for j in range(20):
        run,k=divmod(j,10)
        x=-185.196+run*(9*pitch+1.213)+(k+.5)*pitch
        for y in (155.133,155.671,156.161):
            test(Vector((x,y,.117+(j+1)*(3.382-.117)/20)))
    for x in (-177.266,-176.756,-176.173):
        test(Vector((x,155.694,3.382)))
    # Keep these observations independent of the fence generator. A clear ray
    # alone would also pass if the rail or its folded leaf went missing.
    gate=surface(sc,'固定孔雀绿围栏及小门')
    for point in [(-150.918,163.297,1.015),(-148.199,163.231,1.015),
                  (-152.257,163.171,.974),(-156.405,162.176,1.015)]:
        require(gate.find_nearest(Vector(point),.05)[0] is not None,('North garden fence',point))
    rays=0
    for x in (-150.52,-149.56,-148.59):
        for h in (.52,.91):
            hit=floor.ray_cast(Vector((x,164.,h)),Vector((0.,-1.,0.)),2.)[0]
            require(hit is None,('North garden gate obstructed',x,h,hit))
            rays+=1
    # The four doors are at the back of a recess, about two metres behind
    # the front granite. Check each leaf through the open porch.
    porch=surface(sc,'北高楼原屋面及背墙','北高楼门廊内凹基体',
                  '北墙黑石凹口与高翼转角','北侧青绿实门及三面开窗',
                  '固定孔雀绿围栏及小门','弧形雨棚固定青色圆柱与曲梁')
    for x in (-161.1,-160.24,-159.38,-158.52):
        p=porch.ray_cast(Vector((x,162.,1.42)),Vector((0.,-1.,0.)),10.)[0]
        require(p is not None and abs(p.y-152.58)<.12,('Recessed porch',x,p))
    return dict(north_drive_samples=route,rear_stair_samples=count-route,north_gate_rays=rays,
                north_porch_leaves=4)
