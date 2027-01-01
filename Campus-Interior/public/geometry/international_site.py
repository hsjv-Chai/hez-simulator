# SPDX-License-Identifier: GPL-3.0-or-later
"""Fit only the walkable campus. Source elevations in 01, 15, 17 and the 35 study remain linked."""
from math import radians
from mathutils import Matrix, Vector
from kit import scene, d, Shape
from survey_parts import clone, cut_components, on_master, cuboid, require, section
from international_parts import PREFIX, W
from international_wings import TOWER_SHIFT

# Each key is a collection in the original campus, not an axis-aligned spatial deletion.
GROUPS={'国际部 · 折角门厅':10,'国际部 · 屋顶':2,'国际部 · 西翼':63,
        '国际部 · 廊檐与东侧门厅':12,'国际部 · 前庭':44,'白色拱架':221,'花格连桥与蓝棚':216}
OLD_WEST='国际部 · 西翼'
ROOF=('国际部 · 七道拱梁与檩条','国际部 · 中吊索和两侧张弦杆','国际部 · 浅色弧面顶及采光板')
SPIRAL={'地绘 18 · 国际部西侧数字螺旋':'西路数字螺旋','地绘 18 · 数字 1 至 25':'西路数字一至廿五'}
PAINT_RISE=.113
KEPT=(*ROOF,'铝合金窗组.1891',
      *(f'风冷机组.{j}' for j in range(100,105)),'室外机.261','室外机.262',
      *(f'灌木 · 桂.{j}' for j in range(706,713)))
TOWER={'书形浮雕 · H I S':'书形浮雕','标识 13 · 国际部 · H I S':'塔顶字标',
       '标识 13 · 国际部 · 翻页书形':'翻页书形','半透明灯亭 · 扇形玻璃与横带':'扇形灯亭',
       '方形遮阳盖与菱形天光顶':'顶盖与菱形天光'}
# These are whole disconnected shells. Retain unrelated returns, roof equipment and the cap.
CUTS=(
    ('五边形红砖塔身与顶带','塔冠压顶',356,((0,56),(116,356))),
    ('临路开间 · 窗带与侧墙','保留西侧临路开间',2248,((32,48),)),
    ('斜挑金属檐与三角拉撑','沿街斜挑檐与西楼屋面',1008,((960,1008),)),
    ('东折翼 · 三排窄竖窗','西楼屋面及设备',4880,((0,4464),(4584,4656))),
    ('西侧草坪与散植灌木','西侧草坪',3808,((16,3808),)),
    # The original downpipes and their clips now sit inside the widened stair or
    # behind the new window reveals. Keep the low wing coping, eastern gutter
    # and downpipe, and the original roof finish above the stair penthouse.
    ('高翼与玻璃边厅','北高楼原屋面及背墙',1336,((0,476),(664,744),(856,1336))),
)

# Positions of trees in the covered court, on the field and in the painted lane were placeholders.
# Move those instances to the tree bed, perimeter hedges and existing green strips.
# Do not multiply or edit the native tree mesh templates.
TREES={
    '香樟.146':(-232.469,62.883,-.064,.752),
    '悬铃木.101':(-235.934,68.807,-.062,.76),
    '香樟.147':(-235.956,74.953,-.069,.709),
    '香樟.148':(-235.482,81.613,-.067,.683),
    '庭院乔木 · 廊侧':(-199.86,48.55,.07,.84),
    '常绿阔叶.068':(-196.569,49.93,.054,.749),
    '常绿阔叶.069':(-204.714,49.505,.04,.839),
    '悬铃木.108':(-198.613,138.716,.008,.958),
    '常绿阔叶.075':(-214.64,71.917,.089,.75),
    '悬铃木.109':(-216.719,89.712,.082,.632),
    '悬铃木.110':(-184.927,138.465,.146,.739),
    '香樟.151':(-163.665,109.277,.353,.893),
    '常绿阔叶.078':(-194.409,135.387,.0,.854),
    '槭树.027':(-187.425,97.313,.179,.711),
    '榉树.048':(-195.265,127.892,.017,.86),
    '槭树.029':(-189.489,88.112,.116,.404),
    '常绿阔叶.079':(-205.034,73.816,.086,.798),
    '槭树.035':(-217.075,73.762,.075,.611),
    '悬铃木.106':(-216.123,77.958,.081,.563),
    '榉树.052':(-201.825,146.736,.009,.935),
    '槭树.030':(-182.671,97.871,.176,.66),
    '香樟.160':(-200.201,153.876,.041,.58),
    '常绿阔叶.086':(-195.051,119.44,.086,.718),
    '香樟.162':(-178.148,98.011,.173,.721),
    '悬铃木.113':(-190.957,158.867,.121,1.056),
    '香樟.164':(-201.86,159.847,.035,.755),
    '常绿阔叶.077':(-188.689,151.862,.116,.592),
    '常绿阔叶.085':(-189.095,144.108,.116,.641),
    '常绿阔叶.083':(-203.27,155.393,.039,.606),
    '香樟.158':(-201.536,149.619,.048,.749),
    '常绿阔叶.084':(-202.662,139.256,.03,.669),
    '悬铃木.114':(-202.11,132.669,.006,.885),
    '常绿阔叶.088':(-195.33,131.07,.078,.642),
    '常绿阔叶.089':(-188.99,138.925,.168,.825),
    '香樟.156':(-138.204,170.575,-.069,.88),
    '香樟.159':(-183.694,173.35,-.066,.893),
    '香樟.163':(-159.236,170.953,-.072,.929),
    '香樟.161':(-147.127,170.265,-.07,.978),
}
# r17 already moved five former roadside trees onto the surveyed pavilion bank.
# Keep their J9 instances in that study. Only the four remaining roots need J13 copies.
BANK=('悬铃木.091','水杉.005','香樟.042','常绿阔叶.023','常绿阔叶.024')
ROADSIDE={'常绿阔叶.060':(-129.045,-.049),'常绿阔叶.061':(-128.73,-.049),
          '常绿阔叶.022':(-128.48,-.049),'香樟.055':(-128.649,.373)}


def sources(sc):
    result={}
    for key,count in GROUPS.items():
        group=d.collections[key]
        names={o.name for o in group.objects if o.type=='MESH' and o.name in sc.objects}
        require(len(names)==count,(key,count,len(names)))
        if key==OLD_WEST:
            windows=[*range(2553,2574),2576,2577,2578,2581,2582,2583,*range(2586,2607)]
            names={f'铝合金窗组.{i}' for i in windows}|{c[0] for c in CUTS[1:4]}
        result.update({k:None for k in sorted(names)})
    for k in KEPT:
        require(k in result,k)
        del result[k]
    result['西侧小亭 · 六角攒尖顶']=None
    return result


def copy_link(ob,label,transform,description):
    dst=ob.copy()
    dst.name=PREFIX+label
    require(dst.name==PREFIX+label and dst.data==ob.data,ob.name)
    dst.matrix_world=transform@ob.matrix_world
    dst['HZ2_基准']=ob.name
    dst['HZ2_依据']=description
    return dst


def relocate(sc,changes):
    # The former lamp on the first turn would occupy the new blue strip.
    key='校园灯.025'
    ob=sc.objects[key]
    delta=Vector((-131.153-ob.matrix_world.translation.x,0.,.034))
    changes[key]=copy_link(ob,key,Matrix.Translation(delta),'东沿蓝道转弯。原灯沿横向退至路边，位置按坡脚估计。')
    roadside={k:(x,sc.objects[k].matrix_world.translation.y,z,.975) for k,(x,z) in ROADSIDE.items()}
    for key,pose in {**TREES,**roadside}.items():
        ob=sc.objects[key]
        require(ob.data.name.startswith('乔木'),key)
        # Keep the camphor rooted in its existing circular planter. Aim the long limb along
        # the court, clear of both the classroom return and the glazed bridge.
        rotate=Matrix.Rotation(radians(75),4,'Z') if key=='香樟.151' else Matrix.Identity(4)
        matrix=Matrix.Translation(pose[:3])@rotate@Matrix.Scale(pose[3],4)@Matrix.Translation(-ob.matrix_world.translation)
        changes[key]=copy_link(ob,key,matrix,'避开实拍中的门廊、场地和蓝色路面。保留共享树模，树种、外围点位和冠幅为近似。')
    for ob in sc.objects:
        if not ob.name.startswith('灌木 · '):
            continue
        p=ob.matrix_world.translation
        if 46.6<p.y<103.2 and -134.82<p.x<-128.934:
            delta=Vector(((-128.88-p.x)*.887+1.161,0.,0.))
            changes[ob.name]=copy_link(ob,ob.name,Matrix.Translation(delta),'挪入东沿路侧绿带，避开蓝色路面。')


def recessed_base(st,src):
    """Reuse the original foundation and porch outline, hollowing the occupied storeys."""
    from international_north import BAY, PORCH, SETBACK, GROUP
    g=Shape()
    for start,face in ((0,0),(8,6),(728,510),(736,516)):
        pts=[src.matrix_world@src.data.vertices[i].co for i in range(start,start+8)]
        finish=src.data.materials[src.data.polygons[face].material_index]
        x,y,z=pts[0]
        X,Y,Z=pts[6]
        require(x<PORCH<X and y<SETBACK<Y and z<.1 and Z>1.,('North wing source',start))
        require(all(min(abs(c-a),abs(c-b))<.0001 for p in pts
                    for c,a,b in zip(p,pts[0],pts[6])),('North wing box',start))
        if start not in (0,728):
            continue
        back=SETBACK-.268
        right=PORCH+.143
        outline=[(x,y),(X,y),(X,Y),(right,Y),(right,back)]
        if x<BAY:
            outline.extend([(BAY-.138,back),(BAY-.138,Y),(x,Y)])
        else:
            outline.append((x,back))
        section(g,outline,z,.137 if start==0 else .142,finish)
    st.add(GROUP,'北高楼门廊内凹基体',g,note='保留旧基础与门廊凹口，上层实心体换为楼板、走廊和楼梯。')


def fit(st,m):
    sc=scene('31')
    changes=sources(sc)
    shift=Matrix.Translation(TOWER_SHIFT)
    for key,label in TOWER.items():
        require(key in changes,key)
        changes[key]=copy_link(sc.objects[key],label,shift,'沿斜塔门面整体平移，复用原有灯亭、书形和字标网格。')
    for key,label in SPIRAL.items():
        changes[key]=copy_link(sc.objects[key],label,Matrix.Translation((0,0,PAINT_RISE)),
                               '保留原螺旋地绘，共同抬至西路新铺装面。')
    from international_west import GAZEBO
    gazebo='西侧小亭 · 六角攒尖顶'
    old=sc.objects[gazebo]
    delta=Vector(GAZEBO)-old.matrix_world.translation
    changes[gazebo]=copy_link(old,'六角攒尖顶亭',Matrix.Translation(delta),'保留原亭，以西侧路径和角柱位置校正落点。')
    recessed_base(st,sc.objects[CUTS[5][0]])
    for key,label,count,spans in CUTS:
        require(key in changes,key)
        part=clone(key,PREFIX+label)
        if key in (CUTS[1][0],CUTS[2][0]):
            # The court reaches the back of the classroom wing. Refit the north return,
            # leaving the street facade, its overhang, gutters and ventilation equipment as-is.
            mat=sc.objects[key].matrix_world
            inv=mat.inverted()
            for v in part.data.vertices:
                p=mat@v.co
                in_return=(v.index<8 or 2112<=v.index<2180) if key==CUTS[1][0] else v.index<144
                if p.y>70. and in_return:
                    p.y-=8.043
                    v.co=inv@p
        if key==CUTS[5][0]:
            # Return the parapet and gutter against the new walls. The low roof
            # slab itself is L-shaped to clear the high windows at the bridge.
            mat=sc.objects[key].matrix_world
            inv=mat.inverted()
            for v in part.data.vertices:
                p=mat@v.co
                if (476<=v.index<492 or 548<=v.index<556) and p.y>146:
                    p.y=145.161
                    v.co=inv@p
                if (524<=v.index<540 or 556<=v.index<564 or 596<=v.index<604) and p.x<-153:
                    p.x=-151.874
                    v.co=inv@p
        cut_components(part,[i for start,stop in spans for i in range(start,stop)],count)
        if key==CUTS[0][0]:
            part.matrix_world=shift@sc.objects[key].matrix_world
        part['HZ2_依据']='只在整校副本保留与新立面接合的原壳，局部材料和开口待补测。'
        changes[key]=part
    relocate(sc,changes)
    removed=on_master(changes)
    g=Shape()
    cuboid(g,-190.516,65.631,14.348,W,67.344,14.496,m.asphalt)
    # Seat the retained sloping cap continuously on the new pentagonal walls.
    section(g,[(-197.68,59.808),(-193.926,59.808),(-189.916,63.818),
               (-189.916,67.608),(-197.68,67.608)],17.962,18.094,m.edge)
    st.add('西翼·内街','灯亭过渡顶板及西楼收边',g)
    g=Shape()
    # Seat all seven original arch feet on each wall. The two flat roofs are slightly offset.
    for x in (-188.758,-170.704):
        for y in (68.367,71.241,74.114,76.988,79.861,82.735,85.608):
            g.box(x,y,14.596,.621,.574,.225,m.rise)
            g.box(x,y,14.689,.642,.586,.027,m.silver)
    st.add('西翼·内街','七跨拱顶两侧支座',g,
           note='按原七道拱梁在两侧屋面的柱脚标高补齐座板，支座尺寸为估计。')
    return {'replaced':removed,'copies':{k:v.name for k,v in changes.items() if v is not None},
            'retained':list(KEPT)}
