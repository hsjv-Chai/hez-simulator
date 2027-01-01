# SPDX-License-Identifier: GPL-3.0-or-later
"""Localized winter detail for 31. No changes to the 01 source or room views."""
from mathutils import Matrix
from kit import d, activate, scene, bpy
from survey_parts import Study, on_master, require
from gallery_surface import PREFIX
from gallery_fittings import TAG
from lake_details import _Arc, _DECK
from hall_current import OUTER
import gallery_roadtrees
import gallery_hedge
import gallery_shrubs
import gallery_bay
import gallery_masonry
import gallery_stones
import gallery_thicket
import gallery_sedge
import gallery_willow
import gallery_grass
import gallery_spur
import gallery_pond as pond
import gallery_crag
import gallery_pine
import gallery_crossing
import gallery_junction
import gallery_litter
import gallery_loggia
import gallery_nosing
import gallery_plate
import gallery_yard
from random import Random

NOTE = '长廊实拍多角度复核。原始镜头参数缺失。实体方位、地表标高、枝叶和小五金为近似。'
TREES = ((-49.14,114.98,.24),(-52.62,121.08,.25),(-56.64,126.63,.245),
         (-48.39,109.67,.254),(-47.31,104.76,.26),(-46.84,99.64,.243),
         (-59.40,128.60,.26),(-64.22,131.95,.26))
HEDGES = ((-49.83,115.83,.16,.935,.683,.476,2.013),
          (-50.49,116.83,.153,.837,.633,.492,2.017),
          (-53.41,121.58,.115,.95,.64,.44,2.15))
PURPLE = ((-50.59,103.83,.216,.943,.783,.705,1.52),
          (-52.71,106.39,.225,1.046,.864,.679,.46))
NARROW = ((-49.115,109.298,.253,.647,.516,.531,1.547),
          (-49.97,109.89,.236,.558,.49,.456,1.34))
# Source instances remain available in 01. Keep a disabled alternative in
# place in 31 as well, to compare the earlier estimate without replanting.
DENSE = ('垂柳','香樟.046','榉树.011','香樟.037','悬铃木.019','水杉.018','水杉.011','香樟.038','槭树.005','水杉.013','槭树.007','香樟.057')
LEGACY = ('石楠.082','石楠.083','石楠.084','樟.144','樟.164','樟.145','桂.404','石楠.136','石楠.137')


def season(sc,swaps):
    # From the stairs and in both reverse views the last tread is open.
    # Several generic hedges at the landing and the plaque used to cover it.
    displaced = tuple('灌木 · 桂.%03d'%j for j in (343,344,345,346,347,365,568)) + (
        '灌木 · 金叶.085','灌木 · 金叶.086','灌木 · 樟.217','灌木 · 石楠.152',
        '灌木 · 樟.218','湖畔修剪花木.006','湖畔修剪花木.007')
    for key in displaced+DENSE+('灌木 · 桂.567','灌木 · 金叶.084','灌木 · 石楠.149','灌木 · 桂.566',
                      '灌木 · 桂.565','灌木 · 桂.564','灌木 · 樟.216','灌木 · 桂.385',
                      '灌木 · 石楠.153','灌木 · 桂.570','灌木 · 石楠.154',
                      '香樟.067','榉树.006','香樟.056','香樟.051',
                      '香樟.062','水杉.022','悬铃木.020','常绿阔叶.026','常绿阔叶.025','垂柳.001',
                      *('廊后竹丛.%03d'%j for j in (*range(65,82),83,85))):
        src = sc.objects[key]
        require(src==scene('01').objects[key],key)
        ob = src.copy()
        ob.name = PREFIX+'前版树·'+key
        ob['HZ2_依据'] = '保留旧树位供复核。冬季实景中可见低位分叉与稀疏细梢。'
        ob.hide_render = ob.hide_viewport = True
        swaps[key] = ob
    # Leave the older bamboo visible behind the benches, clear of the
    # widened plinth. Move the culms as a group with all of their leaves.
    for height,indices in ((.15,(12,28,30,36,38,42,46,56)),(.20,(52,)),(.25,(40,60,62)),
                           (.30,(24,64)),(.35,(8,)),(.40,(10,18,32,48)),(.45,(26,)),
                           (.50,(16,20,34)),(.55,(50,58)),(.60,(44,)),
                           (.40,(0,1,3,5)),(.70,(4,))):
        for j in indices:
            key = '廊后竹丛'+('.%03d'%j if j else '')
            src = sc.objects[key]
            require(src==scene('01').objects[key] and key not in swaps,key)
            ob = src.copy()
            ob.name = PREFIX+'竹院·'+key
            ob['HZ2_依据'] = '原大样随加宽后的台基退至花圃内。'
            ob.matrix_world = Matrix.Translation((0,height,0) if j<6
                                              else (.6*height,.8*height,0)) @ src.matrix_world
            swaps[key] = ob
    # Move the previous scatter off the new circulation line. Keep 01
    # instancing intact. The courtyard at the lab has its own near bamboo.
    from gallery_sweep import offset_planting
    offset_planting(sc,swaps)
    gallery_spur.stone_tints(swaps)
    gallery_junction.retain(swaps)
    pond.season(swaps)
    gallery_crossing.alter(swaps)
    on_master(swaps,local_roots=(OUTER,))
    for k in (82,84,86,88):
        old = sc.objects[TAG+'廊后竹丛.%03d'%k]
        require(list(old.users_scene)==[sc],'Bamboo shared in 01')
        old.hide_render = old.hide_viewport = True
    for short in LEGACY:
        tree = sc.objects[TAG+'绿缘·灌木 · '+short]
        require(list(tree.users_scene)==[sc],tree.name+' shared')
        tree.hide_render = tree.hide_viewport = True


def sedges(st,arc,bank,slope,garden):
    from math import cos,sin
    # Two opposite views show the same leaning plaque.
    # Leave the face and path side clear, with taller growth behind it.
    # The tree farther along the drain is a separate planting.
    # Entries give world XY, clump scale and yaw, using the same four meshes.
    patches = {
        (-48.33,109.62): (
            (-47.981,109.669,1.820,-0.062), (-48.078,109.927,1.801,1.952),
            (-48.236,110.029,1.606,3.210), (-48.355,110.069,1.360,1.553),
            (-48.523,110.028,1.270,1.921), (-48.708,109.866,1.010,2.746),
            (-48.784,109.687,0.984,-0.499), (-48.669,109.400,0.913,-3.693),
            (-48.502,109.275,0.925,-2.011), (-48.323,109.254,1.160,-1.677),
            (-48.130,109.382,1.666,-3.720), (-47.950,109.493,1.550,-0.556)),
        (-49.18,115.09): (
            (-48.805,115.110,1.354,1.601), (-48.833,115.260,1.580,0.798),
            (-49.094,115.438,1.886,3.233), (-49.236,115.416,1.527,3.938),
            (-49.443,115.294,1.247,5.259), (-49.490,115.088,1.070,2.987),
            (-49.495,114.908,1.090,-2.399), (-49.385,114.698,0.910,-1.780),
            (-49.105,114.643,0.780,-1.411), (-48.922,115.450,1.582,-0.648)),
        (-47.84,109.92): (
            (-47.740,109.507,1.100,0.139), (-47.859,109.681,1.382,0.595),
            (-47.985,110.222,1.302,1.496), (-48.153,110.179,1.302,2.217),
            (-47.842,110.175,1.205,4.973), (-47.939,110.014,1.516,-2.763),
            (-48.049,109.591,1.438,-1.712), (-47.825,109.448,1.341,-1.493),
            (-47.885,109.923,1.205,-3.933))}
    rng = Random(1735)
    sites = []
    for x,y,h,k,f in ((-48.33,109.62,.34,12,1.),(-49.18,115.09,.3,10,.78),
                       (-52.63,121.14,.21,7,.73),(-47.84,109.92,.29,9,.87),
                       (-49.56,108.88,.19,4,.66),(-48.34,109.12,.23,6,.824),
                       (-48.62,108.929,.26,9,.76),(-51.93,107.02,.23,4,.72),
                       (-59.40,128.60,.23,6,.38)):
        patch = patches.get((x,y))
        for i in range(k):
            # Preserve the later planting sequence and instance variations.
            a = i*6.283/k+rng.uniform(-.18,.18)
            r = h*rng.uniform(.73,1.18)
            scale = f*rng.uniform(.67,1.12)
            if patch:
                u,v,scale,a = patch[i]
            else:
                u,v = x+cos(a)*r,y+sin(a)*r
            q = bank.plant(u,v)
            if q:
                sites.append((u,v,q[0].z-.007,scale,a))
    return gallery_sedge.install(st,arc,sites+pond.tuft_sites(slope)+garden.sedges)


def apply():
    sc = activate('31')
    arc = _Arc(sc.objects[_DECK])
    st = Study(None,PREFIX,Matrix.Identity(4),True,NOTE)
    changes,sites = gallery_bay.install(st,arc)
    season(sc,changes)
    import gallery_trail
    gallery_trail.install(st)
    gallery_crossing.install(st)
    pond.summer(st)
    pond.bank(st)
    slope = pond.Meadow()
    pond.fittings(st,slope)
    gallery_loggia.install(st,arc)
    gallery_masonry.install(st,changes[_DECK],sites,arc)
    gallery_plate.install(st)
    gallery_nosing.install(st,changes[_DECK])
    bank = gallery_grass.Bank()
    def seat_on_ground(sites):
        return [(x,y,bank.level(x,y)-.004,*v) for x,y,_,*v in sites]
    rocks = [(-50.137,108.52,.266,1.03,.717,1.062,-.88),(-48.81,108.848,.266,.457,.36,.284,-.37),
             (-58.07,127.41,.26,1.67,.725,.48,-.865)]
    garden = gallery_roadtrees.Bend()
    import gallery_palm
    gallery_palm.install(st,garden)
    import gallery_slopes
    incline = gallery_slopes.Ramp()
    garden.gold = []
    incline.plant(st,garden)
    natural = gallery_stones.install(st,arc,[(-47.54,109.93,.249,-1.604)],seat_on_ground(rocks)+slope.rooted(pond.ROCKS)+garden.rocks)
    gallery_crag.install(st,natural[3].data.materials[0])
    gallery_pine.install(st)
    gallery_thicket.install(st,arc,seat_on_ground([(-51.35,117.82,.087,.87,.59,.54,2.11),
        (-51.86,118.35,.052,.95,.74,.53,1.86),(-53.18,119.2,.024,1.24,.68,.77,1.67),
        (-53.54,120.91,.102,1.27,.67,.54,1.78),(-55.73,123.28,.095,1.53,.61,.54,2.0),
        (-56.82,124.84,.0,1.4,.86,.64,2.3),(-57.97,125.65,.032,1.11,.68,.94,2.55),
        (-59.57,127.14,.06,1.35,.75,.83,2.15),(-60.76,128.10,.0,1.3,.69,.71,2.31),
        (-62.48,129.41,-.013,1.37,.79,.67,2.49),
        (-51.884,108.94,.26,.84,.63,.42,.38),(-53.24,108.84,.22,.89,.57,.637,.15),
        (-54.481,108.35,.239,1.09,.83,.857,.64),(-54.57,105.41,.214,.83,.72,.67,.711),
        (-53.98,101.208,.20,.99,.64,.47,-.711),(-51.91,101.36,.223,.86,.726,.633,-.42),
        (-50.216,100.43,.226,1.143,.73,.824,.54),(-49.146,99.63,.22,.956,.54,.847,-.47),
        (-48.26,98.485,.237,1.306,.86,.91,.22)])+[
        (-41.248,128.38,-.093,1.10,.825,1.582,-.63),
        (-40.122,128.244,-.093,1.09,1.02,1.41,1.89),
        (-38.96,127.741,-.093,1.14,.874,1.47,2.28)]+seat_on_ground([
        # Edge of the planting recedes past the trunks in the oblique view.
        (-68.94,132.87,0,1.1397,0.5605,0.776,2.77),
        (-67.68,132.55,0,0.9025,0.6586,0.733,2.94),
        (-66.74,132.21,0,0.9657,0.59,0.8468,2.55),
        (-65.85,131.68,0,1.007,0.8288,0.9418,2.9),
        (-64.755,130.99,0,1.0701,0.6608,1.0474,2.73),
        (-63.62,130.62,0,0.94525,0.8214,0.8026,2.48)]))
    trees = gallery_roadtrees.install(st,arc,seat_on_ground(TREES)+slope.rooted(pond.TREES),garden)
    hedges = gallery_hedge.install(st,arc,seat_on_ground(HEDGES)+slope.rooted(pond.BUSH)+garden.regular,
                                   seat_on_ground(PURPLE)+slope.rooted(pond.RUST)+garden.purple,
                                   seat_on_ground(NARROW)+garden.narrow,slope.rooted(pond.YELLOW)+garden.gold)
    gallery_shrubs.install(st,slope)
    import gallery_understair
    gallery_understair.shades(st)
    gallery_yard.install(st,arc)
    gallery_junction.verge(st)
    bpy.context.view_layer.update()
    gallery_spur.install(st,arc)
    gallery_willow.install(st,arc,seat_on_ground([(-55.65,105.55,.19,1.,2.108)])+
                                  [(-55.75,110.98,.126,.91,-.45)]+
                                  seat_on_ground([(-58.52,126.90,.139,.915,-2.549)]))
    sedges(st,arc,bank,slope,garden)
    leaves = gallery_litter.install(st,arc,bank,TREES,slope,garden)
    grass = gallery_grass.scatter(st,bank)
    for name,count in incline.carpet(st).items():
        grass[name] += count
    for name,count in garden.grass(st).items():
        grass[name] += count
    for name,count in pond.grass(st,slope).items():
        grass[name] += count
    for name,count in gallery_junction.install(st).items():
        grass[name] += count
    gallery_roadtrees.season()
    print('Sward',grass,flush=True)
    return dict(trees=[o.name for o in trees],hedges=hedges,leaves=leaves,grass=grass,study=st.record())


def verify():
    sc = activate('31')
    source = scene('01')
    bpy.context.view_layer.update()
    views = gallery_plate.inspect()
    for title,n in (('东口弧顶与台基',10280),('八对廊柱与横梁',5168)):
        ob = sc.objects[PREFIX+title]
        old = source.objects[ob['HZ2_基准']]
        require(old.name not in sc.objects and ob.data!=old.data and len(ob.data.vertices)==n,title)
    items = [o for o in sc.objects if o.name.startswith(PREFIX)]
    require(all(o.name not in source.objects for o in items),'Pilot in source')
    sward = [o for o in items if o.get('丛数')]
    clusters = sum(o['丛数'] for o in sward)
    blades = sum(o['丛数']*o['每丛叶片'] for o in sward)
    instances = sum(1 for v in bpy.context.evaluated_depsgraph_get().object_instances
                    if v.is_instance and v.parent and v.parent.name.startswith(PREFIX+'地被丛'))
    require(clusters==instances and blades>1050000,'Ground cover instances '+str((clusters,instances)))
    import gallery_sweep
    return dict(curve=gallery_sweep.verify(),views=views,items=len(items),instances=instances,blades=blades,templates=len(sward),
                crossing=gallery_crossing.verify(),pine=gallery_pine.verify(),roadtrees=gallery_roadtrees.verify(),
                sparse=gallery_shrubs.verify(),crag=gallery_crag.verify(),junction=gallery_junction.verify())
