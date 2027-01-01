# SPDX-License-Identifier: GPL-3.0-or-later
"""R17. One continuous visit between the classroom arcade and the hall steps.

All changes are in scene 31. Keep 01 and the room studies intact. The two
different ends can be identified from the return railing, the terminal bench
and the view over the lotuses. No individual portraits or placards are copied.
"""
from math import atan2, pi
from mathutils import Matrix, Vector

from kit import Shape, scene, activate
from lake_details import _Arc, _DECK
from survey_parts import (Study, ball, check_views, clone, cut_components,
                          grain, on_master, place, require, section, transform)
import gallery_terrace as terrace
import gallery_cases as cases
import gallery_path as path
from gallery_fittings import (TAG, finish, tree_panel)

STAIR = '东北侧 · 上行梯及铁栏'
HALL = '31 箴华 · 五扇高侧窗洞口与外饰面'
SHELL = '灯槽、砖墙与奖牌展板'
CAPTION = '题字 12 · 奥林匹克奖牌之路'
COLUMNS = '圆柱 · 柱脚、环槽与檐梁'
Z = .88543
NOTE = '以原廊柱和廊基定位。两端照片、湖塘反向照片和校徽墙近景互证。尺度、五金和布展为估算。'

VIEWS = (
    (1001,'书页与校徽',(-97.076,146.095,2.696),(-101.281,140.01,2.994),30.34),
    (1011,'侧梯与红棚',(-80.5,145.69,2.555),(-101.09,143.757,-.23),30.32),
    (1012,'四跨直廊',(-89.171,149.596,2.553),(-103.515,149.466,1.95),30.34),
    (1013,'音乐厅门匾',(-94.069,149.626,2.65),(-103.512,149.923,2.29),30.34),
    (1014,'黄门和弧阶',(-79.3316,145.581,2.845),(-93.77,138.853,3.281),30.32),
    (1016,'从上平台回看',(-91.876,134.941,5.027),(-96.837,139.413,1.767),21),
    (1021,'连阶回望',(-75.6,136.741,1.742),(-90.15,140.158,2.456),23),
    (1024,'从石径看双窗',(-74.394,128.507,1.791),(-75.994,141.157,-.511),26),
    (1026,'石径看展窗',(-76.134,134.312,1.799),(-75.123,142.681,2.26),31),
    (1031,'西端双窗',(-76.90,139.021,2.62),(-76.99,143.08,2.925),24),
    (1036,'门楣与两扇',(-72.,139.82,2.426),(-71.918,143.17,2.43),26),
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
    (1151,'北梯与木廊',(-119.38951,85.90052,3.35837),(-118.4695,79.9805,3.6854),20.947277),
    (1156,'草坡上的花格',(-118.72506,83.45072,2.91856),(-118.9501,77.46387,3.24566),20.947277),
    (1161,'转角望圆窗',(-117.06295,77.64229,2.59641),(-119.52906,72.22656,3.36336),20.947277),
    (1166,'从柱间望北窗',(-114.83747,76.37869,2.05174),(-111.05845,71.80004,1.18286),20.947277),
    (1171,'双柱与管线',(-113.5426,75.33646,2.00813),(-108.59919,71.97834,1.47353),20.947277),
    (1176,'转折处的铺石',(-110.97766,74.51119,1.96249),(-105.00038,74.36463,1.46188),20.947277),
    (1181,'弯道与檐片',(-107.86513,76.81075,2.00063),(-106.68902,82.62507,1.10038),20.947277),
    (1186,'花格与长凳',(-106.98445,82.0359,2.03287),(-107.27912,88.00301,1.47898),20.947277),
    (1191,'从弯廊往外看',(-107.28934,87.91628,2.05661),(-108.85445,93.69108,1.60703),20.947277),
    (1196,'直廊尽头',(-108.87533,92.75329,2.01653),(-110.84033,98.39192,1.42941),20.947277),
    (1241,'草坪口全景',(-93.74483,77.11778,1.83466),(-98.82586,73.97036,1.30854),20.821419),
    (1246,'木廊与砖墙间距',(-93.60784,77.14209,1.82591),(-96.93591,72.17747,1.30007),20.821419),
    (1251,'石径旁的木廊入口',(-93.82537,77.21063,1.82141),(-99.76369,77.85822,1.25837),20.821419),
    (1256,'从亭旁望弯廊',(-109.95866,94.70845,1.97679),(-108.66725,88.84915,1.94669),20.807402),
    (1261,'高处回看木廊',(-120.89059,89.42414,3.29878),(-116.81177,93.67704,2.16915),20.807402),
    (1266,'环亭路与木廊',(-118.96298,89.97893,3.31728),(-113.13562,89.63604,1.9301),21.000829),
)

# Small roll measured on the moving cameras along the timber walk.
ROLL = {
    1151:-0.03158662, 1156:-0.03961711, 1161:-0.09825008, 1166:-0.0148271,
    1171:-0.04939772, 1176:-0.03790985, 1181:-0.02217161, 1186:-0.02483386,
    1191:-0.02976142, 1196:-0.01546364, 1241:-0.05719951, 1246:-0.04668545,
    1251:-0.049573, 1256:0.00500278, 1261:-0.01148643, 1266:-0.0182037,
}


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


def apron(put):
    g = Shape()
    tile = finish('石坪',(.469,.417,.354),.71)
    seam = finish('石缝',(.254,.213,.176),.82)
    grain(tile,scale=125,depth=.00068,strength=.16)
    def edge(x):
        return -(.888+(x-6.805)*.69/9.507)
    # Foot of the existing stair, along the thin return wall, to the edge of the
    # old five-sided platform. A single millimetre of overlap closes the seam.
    a,b = 10.381,15.607
    last = (16.312,edge(16.312)-.002)
    section(g,[(a,.004),(b,.004),last,(a,edge(a)-.002)],.184,Z-.019,seam)
    section(g,[(a,.004),(b,.004),last,(a,edge(a)-.002)],Z-.020,Z-.0008,tile)
    for j in range(1,6):
        x = a+j*.917
        g.box(x,edge(x)*.5,Z-.0003,.005,-edge(x),.0017,seam)
    put('台口','梯脚至旧石坪补面',g,'仅补原楼梯、墙脚和石坪合模后露出的落差。分缝为估计。')


def originals():
    # Replace the old placeholder flight, keeping the source in 01.
    require(len(scene('31').objects[SHELL].data.vertices)==288,'Display case changed')
    swaps = {STAIR:None,SHELL:None,CAPTION:None}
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
    return swaps


def gallery(st,m):
    import gallery_lab
    gallery_lab.install(st,m)
    import gallery_court
    gallery_court.install(st)
    import gallery_facade
    gallery_facade.install(st)
    import gallery_bamboo
    gallery_bamboo.install(st)
    east = writer(st,place(-40.201,119.718,0,-pi/2) @ Matrix.Diagonal((.91,1.,1.,1.)))
    cases.medals(east,m)
    cases.pillar_box(east,.265,-.29,m,'展墙左端红筒')
    from gallery_seat import corner_seat
    corner_seat(writer(st,place(-42.039,119.493,0)),m)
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
    st.add('柱廊','四跨座下弧形钢托',braces)
    import gallery_plaque
    g = gallery_plaque.make(m)
    mark = writer(st,place(-42.477,114.346,0,-.62))
    mark('柱廊','竺可桢长廊柱牌',g,'圆柱上的独立竖牌，与外檐五块金字牌并存。朝向按进廊视线估计。')


def apply(full):
    require(full, 'This is an exterior-only addition')
    sc = activate('31')
    st = Study(None,TAG,Matrix.Identity(4),True,NOTE)
    arc = _Arc(sc.objects[_DECK])
    import gallery_scholar, gallery_teacher
    changes = originals()
    changes.update(gallery_scholar.originals())
    import gallery_east as east
    import gallery_arcade, gallery_south, gallery_sidegate
    changes.update(east.originals())
    changes.update(gallery_arcade.originals())
    changes.update(gallery_sidegate.originals())
    import gallery_lobby
    changes.update(gallery_lobby.originals())
    import gallery_lab
    changes.update(gallery_lab.originals())
    import gallery_court
    changes.update(gallery_court.originals())
    import gallery_facade
    changes.update(gallery_facade.originals())
    changes.update(gallery_south.originals())
    import gallery_pergola
    changes.update(gallery_pergola.originals())
    import gallery_forecourt
    changes.update(gallery_forecourt.originals())
    import gallery_wood
    import gallery_timber_trees
    import gallery_meadow
    wood = gallery_wood.originals()
    lawn = gallery_meadow.originals()
    require(not wood.keys() & lawn.keys(),'Duplicated lawn features')
    wood.update(lawn)
    trees = gallery_timber_trees.originals()
    require(not (trees.keys() & wood.keys()),'Timber canopy duplicated')
    wood.update(trees)
    require(not (changes.keys() & wood.keys()),'Pavilion furniture also used on another route')
    changes.update(wood)
    changes.update(terrace.old_edges())
    import west_steps
    steps = west_steps.originals()
    require(not changes.keys() & steps.keys(),'West steps overlap')
    changes.update(steps)
    from gallery_sweep import Road
    road = Road(arc)
    changes.update(path.relocate(road))
    from hall_current import OUTER
    before = on_master(changes,local_roots=(OUTER,))
    west_steps.install(st)
    east.fork_lining()
    import gallery_audience
    gallery_audience.install(st)
    terrace.build(writer(st,Matrix.Identity(4)))
    m = cases.Enamel()
    import gallery_drive
    gallery_drive.paving(writer(st,Matrix.Identity(4)),road)
    path.fittings(writer(st,Matrix.Identity(4)),road)
    path.teaching(writer(st,Matrix.Identity(4)),m)
    gallery(st,m)
    import gallery_exhibit
    gallery_exhibit.temporary(writer(st,Matrix.Identity(4)),arc,m)
    fm = hall_frame()
    apron(writer(st,fm))
    east.install(st)
    import gallery_cheek
    gallery_cheek.install(st)
    import gallery_approach
    gallery_approach.install(st)
    import gallery_understair
    gallery_understair.build(st)
    import gallery_seats
    gallery_seats.install()
    gallery_pergola.install(st)
    gallery_forecourt.install(st)
    gallery_wood.install(st)
    tree_panel(writer(st,east.frame()))
    import gallery_entrance, gallery_canopy, gallery_tablet, gallery_marker
    gallery_arcade.install(st,gallery_tablet)
    gallery_sidegate.install(st)
    gallery_entrance.install(st,gallery_tablet)
    gallery_lobby.install(st)
    gallery_canopy.install(st)
    import gallery_showcase
    gallery_showcase.install(st)
    gallery_south.install(st)
    gallery_marker.install(st)
    gallery_scholar.install(st)
    gallery_teacher.install(st)
    for frame,label,eye,aim,lens in VIEWS:
        camera = st.view(label,None,eye,aim,lens,frame)
        if frame in ROLL:
            camera.matrix_world = camera.matrix_world @ Matrix.Rotation(ROLL[frame],4,'Z')
    out = st.record()
    out['retained_in_01'] = before
    import gallery_detail
    out['detail'] = gallery_detail.apply()
    gallery_meadow.install(st)
    import gallery_orchard, gallery_thatch, gallery_lawn_markers
    gallery_orchard.install(st)
    gallery_thatch.install(st)
    gallery_lawn_markers.install(st)
    import admin_glazing
    admin_glazing.install(st)
    out.update(st.record())
    import gallery_weather
    gallery_weather.install()
    import gallery_foyer, gallery_lab
    out['foyer'] = gallery_foyer.apply()
    out['checks'] = verify()
    return out


def verify():
    sc = activate('31')
    check_views(sc,TAG,[v[0] for v in VIEWS])
    own = [o for o in sc.objects if o.type=='MESH' and o.name.startswith(TAG)]
    require(all(o.name not in scene('01').objects for o in own),'Original exterior changed')
    require(STAIR in scene('01').objects and STAIR not in sc.objects,'Old tree')
    import gallery_east as east, gallery_fittings
    for name in (SHELL,CAPTION,terrace.RETURN):
        require(name not in sc.objects and name in scene('01').objects,'Old west display '+name)
    require(len(scene('01').objects[STAIR].data.vertices)==2340,'Original stair')
    require(len(sc.objects[terrace.PAVING].data.vertices)==terrace.APRON_COUNT,'Prior step set remained')
    require(TAG+'展窗转角原台基' not in sc.objects,'Obsolete return platform')
    for name in ('东端面砖与纪年带','两扇深柜与上亮窗','翻书与分叉树干','竺可桢长廊柱牌',
                 '教学廊柱脚和落水管','化学基地铜牌和门右导览',
                 '四跨座下弧形钢托',terrace.FLIGHT,'展墙左端红筒','梯脚至旧石坪补面',
                 '南北横梁与短竖梃','贴廊弧路与东阶接面','草缝汀步小径','泄水篦与双孔方盖','绿漆矮灯'):
        require(TAG+name in sc.objects,'Gallery part missing '+name)
    import gallery_nosing
    gallery_nosing.verify()
    import gallery_walk, gallery_arcade, gallery_canopy, gallery_entrance
    import gallery_foyer, gallery_south, gallery_marker, gallery_lab
    import gallery_showcase
    import gallery_court
    import gallery_sidegate, gallery_lobby
    import gallery_bamboo, gallery_exhibit
    import gallery_scholar, gallery_teacher
    import gallery_audience
    import gallery_cheek
    import gallery_approach
    import gallery_pergola
    import gallery_weather, gallery_forecourt, gallery_understair, gallery_wood
    import gallery_facade
    import gallery_timber_trees, gallery_meadow, gallery_orchard
    import gallery_thatch, gallery_lawn_markers, west_steps
    import admin_glazing
    import gallery_seats
    return dict(seats=gallery_seats.verify(),annex=admin_glazing.verify(),
                meadow=gallery_meadow.verify(),orchard=gallery_orchard.verify(),
                turf=gallery_thatch.verify(),west_steps=west_steps.verify(),
                markers=gallery_lawn_markers.verify(),timber_trees=gallery_timber_trees.verify(),
                recess=gallery_understair.verify(),weather=gallery_weather.verify(),
                facade=gallery_facade.verify(),forecourt=gallery_forecourt.verify(),
                pavilion=gallery_wood.verify(),pergola=gallery_pergola.verify(),approach=gallery_approach.verify(),
                cheek=gallery_cheek.verify(),audience=gallery_audience.verify(),bamboo=gallery_bamboo.verify(),exhibit=gallery_exhibit.verify(),
                scholar=gallery_scholar.verify(),teacher=gallery_teacher.verify(),
                lobby=gallery_lobby.verify(),sidegate=gallery_sidegate.verify(),court=gallery_court.verify(),showcase=gallery_showcase.verify(),arcade=gallery_arcade.verify(),canopy=gallery_canopy.verify(),
                portal=gallery_entrance.verify(),south=gallery_south.verify(),
                marker=gallery_marker.verify(),foyer=gallery_foyer.verify(),lab=gallery_lab.verify(),
                meshes=len(own),views=len(VIEWS),paths=gallery_walk.verify(),
                east=east.verify(),west=terrace.verify(),enamel=gallery_fittings.verify())
