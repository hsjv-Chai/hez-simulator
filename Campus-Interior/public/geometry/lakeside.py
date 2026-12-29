# SPDX-License-Identifier: GPL-3.0-or-later
"""R14. One continuous visit between the classroom arcade and the hall steps.

All changes are in scene 31. Keep 01 and the room studies intact. The two
different ends can be identified from the return railing, the terminal bench
and the view over the lotuses. No individual portraits or placards are copied.
"""
from math import atan2, pi
from mathutils import Matrix, Vector

from kit import Shape, scene, activate
from lake_details import _Arc, _DECK, _glyph
from survey_parts import (Study, ball, check_views, clone, cut_components,
                          grain, on_master, place, require, section, transform)
import gallery_terrace as terrace
import gallery_cases as cases
import gallery_path as path
from gallery_fittings import (TAG, awning, finish, tree_panel)

STAIR = '东北侧 · 上行梯及铁栏'
HALL = '31 箴华 · 五扇高侧窗洞口与外饰面'
SHELL = '灯槽、砖墙与奖牌展板'
CAPTION = '题字 12 · 奥林匹克奖牌之路'
COLUMNS = '圆柱 · 柱脚、环槽与檐梁'
Z = .88543
NOTE = '以原廊柱和廊基定位。两端照片、湖塘反向照片和校徽墙近景互证。尺度、五金和布展为估算。'

VIEWS = (
    (1001,'书页与校徽',(-97.064,143.682,2.618),(-99.91,139.112,2.725),29),
    (1011,'侧梯与红棚',(-91.56,141.78,2.467),(-100.61,141.47,2.896),26),
    (1016,'从上平台回看',(-91.876,134.941,5.027),(-96.837,139.413,1.767),21),
    (1021,'连阶回望',(-75.6,136.741,1.742),(-90.15,140.158,2.456),23),
    (1024,'从石径看双窗',(-74.394,128.507,1.791),(-75.994,141.157,-.511),26),
    (1026,'石径看展窗',(-76.134,134.312,1.799),(-75.123,142.681,2.26),31),
    (1031,'西端双窗',(-75.673,139.707,2.473),(-75.491,142.911,2.485),23),
    (1036,'门楣与两扇',(-72.77,140.19,2.476),(-72.189,142.802,2.357),27),
    (1041,'展柜与廊口',(-78.029,141.002,2.414),(-72.32,139.839,2.378),23),
    (1051,'竹影展架',(-69.065,139.659,2.489),(-63.072,137.444,2.197),25),
    (1061,'弧撑长椅',(-51.328,128.601,2.462),(-55.053,134.106,2.277),24),
    (1071,'金牌之路',(-43.295,117.435,2.498),(-40.36,117.416,2.513),19),
    (1081,'竖牌与廊名',(-43.696,111.969,1.825),(-41.948,116.241,2.368),24),
    (1083,'端梁五字',(-44.952,110.223,1.791),(-41.11,114.06,4.56),51),
    (1086,'廊下回首',(-42.086,114.985,2.419),(-41.609,119.466,2.291),22),
    (1091,'沿廊向西',(-41.566,115.148,2.49),(-44.484,120.966,2.323),23),
    (1101,'贴栏园路',(-44.464,113.467,1.819),(-48.626,121.332,1.396),24),
    (1106,'路边排水口',(-43.833,112.059,1.822),(-47.828,119.032,.64),22),
    (1111,'沿湖回廊',(-53.33,126.935,1.824),(-60.923,132.401,1.683),25),
    (1121,'回望金牌墙',(-66.628,134.861,1.814),(-58.78,131.188,2.197),23),
    (1126,'柱间望湖',(-42.66,120.224,2.348),(-49.86,117.499,.676),24),
    (1131,'弧阶与汀步',(-43.995,113.948,1.852),(-44.36,109.122,.682),21),
    (1136,'教学端回望',(-40.913,114.78,2.493),(-43.131,107.626,1.519),22),
    (1141,'从廊下看西阶',(-72.272,135.884,1.822),(-85.774,140.032,2.388),25),
)


def hall_frame():
    ob = scene('31').objects[HALL]
    p,q = [ob.matrix_world@ob.data.vertices[j].co for j in (160,161)]
    axis = (q-p).normalized()
    require(abs(p.x+90.5584)<.002 and abs(p.y-132.8975)<.002
            and abs(axis.x+.83668)<.0002,'Music hall wall moved')
    return place(p.x,p.y,0.,atan2(axis.y,axis.x))


def writer(study, matrix):
    def put(group, name, g, note=''):
        return study.add(group,name,transform(g,matrix),note=note)
    return put


def complete_steps(stairs):
    # The existing first tread is level with the square. Distribute the 31 mm
    # discrepancy over the other 14 risers instead of leaving a 202 mm last rise.
    to_local = hall_frame().inverted() @ stairs.matrix_world
    to_obj = to_local.inverted()
    vs = stairs.data.vertices
    top = max((to_local@vs[j].co).z for j in range(8))
    foot = max((to_local@vs[j].co).z for j in range(224,232))
    require(abs(top-3.247)<.002 and abs(foot-Z)<.002,'External flight moved')
    for i in range(15):
        target = foot+(14-i)*(3.44904-foot)/15
        level = max((to_local@vs[j].co).z for j in range(16*i,16*i+8))
        for j in range(16*i,16*i+16):
            v = vs[j]
            p = to_local@v.co
            if p.z>.82:
                p.z += target-level
            # The high end stopped 50 mm short of its landing. Keep the toe.
            p.x -= .054*min(1.,max(0.,(9.09775-p.x)/4.969))
            v.co = to_obj@p
    stairs.data.update()
    stairs['HZ2_修正'] = '保留梯面数与铁栏，向上平台补齐约 5 厘米，校平末级。'


def apron(put):
    g = Shape()
    tile = finish('石坪',(.469,.417,.354),.71)
    seam = finish('石缝',(.254,.213,.176),.82)
    grain(tile,scale=125,depth=.00068,strength=.16)
    def edge(x):
        return -(.61656+(x-3.06532)*.96133/13.24476)
    # Foot of the existing stair, along the thin return wall, to the edge of the
    # old five-sided platform. A single millimetre of overlap closes the seam.
    a,b = 9.095,15.607
    last = (16.312,edge(16.312)-.002)
    section(g,[(a,.004),(b,.004),last,(a,edge(a)-.002)],.184,Z-.019,seam)
    section(g,[(a,.004),(b,.004),last,(a,edge(a)-.002)],Z-.020,Z-.0008,tile)
    for j in range(1,6):
        x = a+j*.917
        g.box(x,edge(x)*.5,Z-.0003,.005,-edge(x),.0017,seam)
    put('台口','梯脚至旧石坪补面',g,'仅补原楼梯、墙脚和石坪合模后露出的落差。分缝为估计。')


def originals():
    # Only the 147 detached hexagonal placeholders at the tail of this mesh.
    stairs = clone(STAIR,TAG+'原侧梯及铁栏')
    cut_components(stairs,range(576,2340),2340)
    complete_steps(stairs)
    require(len(scene('31').objects[SHELL].data.vertices)==288,'Display case changed')
    swaps = {STAIR:stairs,SHELL:None,CAPTION:None}
    # Clear just the branches poking through the new backdrop. Their mesh data
    # and the planter side are unchanged. The original view keeps its own plants.
    for n,shift in ((82,.16),(84,.908),(86,1.05),(88,.91)):
        name = f'廊后竹丛.{n:03}'
        source = scene('31').objects[name]
        plant = source.copy()
        plant.name = TAG+name
        plant['HZ2_基准'] = name
        plant['HZ2_依据'] = '展墙转角收边，竹梢避让陈列面。'
        mat = source.matrix_world.copy()
        mat.translation.y += shift
        plant.matrix_world = mat
        swaps[name] = plant
    # The added end pier had hidden nearly half the northern window. Keep
    # both original frame assemblies, fitting the pair inside the clear bay.
    for i,(old,new) in enumerate(terrace.WINDOWS):
        name = '铝合金窗组.250'+str(i+1)
        ob = clone(name,TAG+'棚下双窗'+str(i+1))
        mat = ob.matrix_world
        inv = mat.inverted()
        vs = ob.data.vertices
        require(len(vs)==64 and abs((mat@vs[0].co).y-old+.457)<.003, 'Return bay changed')
        for v in vs:
            p = mat@v.co
            # Keep the old frame members. Bring the top edge down to the
            # new head, leaving bare brick between these and the two fanlights.
            if p.z>4.:
                p.z -= 1.017
            v.co = inv@terrace.fit_window(p,old,new)
        # The old horizontal bar belonged to an uninterrupted upper pane.
        cut_components(ob,range(48,56),64)
        ob.data.update()
        ob['HZ2_依据'] = '按双窗照片等宽收至原角柱以内，保留原组合窗框，独立上亮。'
        swaps[name] = ob
    return swaps


def beams(st,m):
    # The visible bays each have a short vertical divider
    # at transom level. The lower passage remains completely open.
    src = scene('01').objects[terrace.RETURN]
    g = Shape()
    plaster = src.data.materials[3]
    vs = src.data.vertices
    def mid(n):
        return sum((src.matrix_world@vs[i].co for i in range(n,n+8)),Vector())/8
    for i in range(6):
        p = (mid(64+i*8)+mid(72+i*8))*.5
        g.box(p.x,p.y,3.468,.14,.241,.53,plaster)
    st.add('柱廊','直廊上窗短竖梃',g,note='靠音乐厅一侧上窗可见分格。沿六跨重复，暂按方柱半宽以下估算。')
    g = Shape()
    for y in (139.289,141.269):
        x = -75.354
        g.rod((x,y,4.206),(x,y,4.268),.174,m.stone,24)
        g.rod((x,y,4.181),(x,y,4.215),.182,m.bronze,24)
        ball(g,x,y,4.196,.15,.15,.101,m.lamp,20,8)
        g.rod((x,y,4.082),(x,y,4.111),.023,m.iron,12)
    st.add('柱廊','廊口双盏半碗灯',g,note='西端横梁下两盏，按邻跨的半碗顶灯估算尺寸。')


def gallery(st,m):
    west = writer(st,place(-77.685,142.817,0))
    cases.lab(west,m)
    cases.pillar_box(west,6.51,-.561,m,'展窗转角红筒')
    east = writer(st,place(-40.201,119.718,0,-pi/2) @ Matrix.Diagonal((.91,1.,1.,1.)))
    cases.medals(east,m)
    cases.pillar_box(east,.265,-.29,m,'展墙左端红筒')
    cases.corner_seat(writer(st,place(-42.039,119.493,0)),m)
    seats = scene('31').objects['半碗顶灯与长椅']
    require(len(seats.data.vertices)==10698,'Gallery seat array')
    braces = Shape()
    for j in range(7):
        k = 716+j*1474
        p,q = [seats.matrix_world@seats.data.vertices[t].co for t in (k,k+643)]
        u = (q-p).normalized()
        mid = (p+q)/2+Vector((-u.y,u.x,0.))*.238
        g = Shape()
        cases.arcs(g,(q-p).length-.045,m)
        cases.splice(braces,transform(g,place(mid.x,mid.y,0,atan2(u.y,u.x))))
    st.add('柱廊','七跨座下弧形钢托',braces)
    g = Shape()
    g.box(0,-.224,2.723,.26,.049,1.232,m.bronze)
    for z in (2.213,3.233):
        g.box(0,-.177,z,.127,.089,.037,m.brass)
    for j,key in enumerate('竺可桢长廊'):
        _glyph(g,key,.182,.182,.006,
               lambda x,z,d:(x,-.248-d,3.16-.219*j+z),m.paper)
    mark = writer(st,place(-42.477,114.346,0,-.62))
    mark('柱廊','竺可桢长廊柱牌',g,'圆柱上的独立竖牌，与外檐五块金字牌并存。朝向按进廊视线估计。')


def apply(full):
    require(full, 'This is an exterior-only addition')
    sc = activate('31')
    st = Study(None,TAG,Matrix.Identity(4),True,NOTE)
    arc = _Arc(sc.objects[_DECK])
    changes = originals()
    changes.update(terrace.old_edges())
    changes.update(path.relocate(arc))
    from hall_current import OUTER
    before = on_master(changes,local_roots=(OUTER,))
    terrace.build(writer(st,Matrix.Identity(4)))
    m = cases.Enamel()
    path.paving(writer(st,Matrix.Identity(4)),arc)
    path.fittings(writer(st,Matrix.Identity(4)),arc,m)
    path.teaching(writer(st,Matrix.Identity(4)),m)
    gallery(st,m)
    beams(st,m)
    cases.temporary(writer(st,Matrix.Identity(4)),arc,m)
    fm = hall_frame()
    apron(writer(st,fm))
    tree_panel(writer(st,fm))
    awning(writer(st,place(-102.579,143.937,0.,pi/2+.025934)),
           sc.objects[TAG+'棚下双窗1'].data.materials)
    for frame,label,eye,aim,lens in VIEWS:
        st.view(label,None,eye,aim,lens,frame)
    out = st.record()
    out['retained_in_01'] = before
    out['checks'] = verify()
    return out


def verify():
    sc = activate('31')
    check_views(sc,TAG,[v[0] for v in VIEWS])
    own = [o for o in sc.objects if o.type=='MESH' and o.name.startswith(TAG)]
    require(all(o.name not in scene('01').objects for o in own),'Original exterior changed')
    require(STAIR in scene('01').objects and STAIR not in sc.objects,'Old tree')
    require(len(sc.objects[TAG+'原侧梯及铁栏'].data.vertices)==576,'Stair change')
    for name in (SHELL,CAPTION,terrace.RETURN):
        require(name not in sc.objects and name in scene('01').objects,'Old west display '+name)
    require(len(scene('01').objects[STAIR].data.vertices)==2340,'Original stair')
    require(len(sc.objects[terrace.PAVING].data.vertices)==2788,'Prior step set remained')
    require(len(sc.objects[TAG+'直廊与展窗端柱'].data.vertices)==288,'Straight gallery posts')
    for name in ('东端面砖与纪年带','两扇深柜与上亮窗','翻书与分叉树干','竺可桢长廊柱牌',
                 '教学廊柱脚和落水管','化学基地铜牌和门右导览',
                 '七跨座下弧形钢托','五级弧形石阶与压边','展墙左端红筒','梯脚至旧石坪补面',
                 '直廊上窗短竖梃','廊口双盏半碗灯','贴廊弧路与东阶接面','草缝汀步小径','泄水篦与双孔方盖','绿漆矮灯'):
        require(TAG+name in sc.objects,'Gallery part missing '+name)
    fan = sc.objects[TAG+'浅石扇形拼花平台']
    base = scene('01').objects[fan['HZ2_基准']]
    require(fan.data==base.data and fan.material_slots[2].material==base.material_slots[0].material
            and base.material_slots[2].material.name=='院侧·浅釉瓦','Fan stone override')
    import gallery_walk
    return dict(meshes=len(own),views=len(VIEWS),paths=gallery_walk.verify(),
                enamel=sc.objects[TAG+'彩釉校徽树冠']['示意圆章数'])
