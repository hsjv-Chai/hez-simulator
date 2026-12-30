# SPDX-License-Identifier: GPL-3.0-or-later
"""A winter understory in the grass pockets beyond the gallery pavers."""
from mathutils import Matrix
from kit import d, scene
from gallery_fittings import TAG
from gallery_surface import PREFIX
from gallery_grass import collider
from survey_parts import clone, require

_NOTE = '01347、01323。低分叉疏枝与冬色绿篱分列现有铺装两侧，远端株数、树形和树位为估计。'
_FORK = '低叉冬树·'
# Source mesh, root coordinates, rotation and scale in the source's local axes.
# A star uses an existing campus mesh. Unmarked names refer to J11 plants.
# Keep the triangular islands separate on either side of the cross path.
_SITES = (
    (_FORK+'沿岸补株08', -52.86,100.75,  .64, .70,.68,.873),
    (_FORK+'沿路远株',   -57.53, 98.78, -1.06, .63,.62,.784),
    (_FORK+'东阶远株',   -51.79, 99.17, 2.59, .69,.67,.774),
    (_FORK+'沿路中株',   -58.97, 97.52, 1.33, .67,.65,.947),
    ('*香樟.172',        -53.59, 95.42,-.10, .503286,.514135,.968514),
    ('院槭01',           -57.15, 94.44,1.16, 1.041,.945351,2.30808),
    ('修剪绿篱02',       -51.86,103.50, .15, .493,.386,1.088),
    ('椅后低篱01',       -53.05,102.02, .19, .684,.532,.823),
    ('修剪绿篱02',       -51.17,102.16, .29, .720,.60,1.207),
    ('细叶绿篱01',       -51.83,100.03, .33,1.024,.98,1.33),
    ('岸丛01',           -51.08, 99.27, .21, .541,.71,1.073),
    ('修剪绿篱01',       -57.15, 97.58,1.27, .863,1.03,1.291),
    ('紫叶绿篱01',       -58.75, 98.33,2.34, .812,.852,1.074),
    ('细叶绿篱01',       -57.45, 99.86, .55, .757,.847,.982),
    ('岸丛01',           -63.68, 99.23, .66, .871,1.06,1.27),
    ('*常绿阔叶.102',    -65.12, 98.19,1.06, .623,.61,.896),
    # Occlusion behind the two round bushes is visible in both directions.
    # Avoid the original paved triangle, seats and the near path.
    ('院槭02',           -53.128,98.511, .29,1.411125,1.094625,2.15930),
    ('岸丛01',           -59.811,96.438,-1.37,1.095,1.175,1.06),
    ('岸丛01',           -57.881,96.422,-1.222,1.151,.87,1.286),
    ('岸丛02',           -53.791,98.780, .471,.84,.903,1.365),
    ('岸丛01',           -52.133,98.014,-1.069,.855,1.,1.63),
    # Plants beyond the turn, set on the existing grass at the fork.
    ('修剪绿篱02',-54.764,101.469,.861,.719,.383,1.061),
    ('椅后低篱01',-58.45,99.735,-1.24,.96,.724,.763),
    ('院槭01',-59.258,99.485,1.42,1.01,.83,1.191),
    ('院槭02',-52.04,96.73,.266,.988,.971,1.123),
    ('院槭02',-58.226,91.163,1.957,1.63,1.75,2.274),
)


def stone_tints(changes):
    """The flags change mesh at the junction. Continue the same finish across it."""
    source = '草缝汀步 · 湖畔坐像小广场'
    require(source not in changes,source)
    ob = changes[source] = clone(source,PREFIX+'汀步岔口接色')
    mesh = ob.data
    co = [ob.matrix_world@v.co for v in mesh.vertices]
    first = len(mesh.materials)
    for j in range(4):
        mesh.materials.append(d.materials[PREFIX+'汀步花岗石'+str(j)])
    materials = {'人行道·水泥砖','预制混凝土·压顶','踏步·花岗岩','铺装·灰石'}
    hits = 0
    for p in mesh.polygons:
        if mesh.materials[p.material_index].name not in materials:
            continue
        if all(-64.5<co[k].x<-52.7 and 95.62<co[k].y<104.5 for k in p.vertices):
            p.material_index = first+max(p.vertices)//16%4
            hits += 1
    require(hits==378,'Check the existing paver junction before remapping')
    ob['HZ2_依据'] = '草缝沿石板延续至转弯。原来路口的位置、高差、分缝与底面保留，远端石色为估计。'


def install(st,arc):
    """Run in 31 after boughs, yard and hedges. No extra meshes or materials."""
    require(st.key==PREFIX and st.full and st.s is None,'Gallery only')
    sc = scene('31')
    ground = collider(*(sc.objects[name] for name in (
        TAG+'东阶前收口和草地','林下 · 阴生草坪','场地基底')))
    lawn = collider(sc.objects['湖面 · 贯通拱孔与东汊'])
    created = []
    for i,(source,x,y,a,sx,sy,sz) in enumerate(_SITES,1):
        name = PREFIX+'汀步远景%02d'%i
        require(name not in d.objects,name)
        hit = ground(x,y)[0]
        require(hit is not None,name)
        if i>21:
            sod = lawn(x,y)[0]
            if sod and sod.z>hit.z:
                hit = sod
        src = sc.objects[source[1:] if source.startswith('*') else PREFIX+source]
        ob = d.objects.new(name,src.data)
        # The first clipped hedge grows on a thin soil cap over a buried paver.
        ob.matrix_world = (st.basis @ Matrix.Translation((x,y,hit.z-(.003 if y>103. else .012))) @
                           Matrix.Rotation(a,4,'Z') @ Matrix.Diagonal((sx,sy,sz,1.)))
        # Use the darker, existing leaf colours on these instances only.
        if source.startswith('院槭'):
            for slot in ob.material_slots[2:]:
                variant = max(0,int(slot.material.name[-1])-2)
                slot.link = 'OBJECT'
                slot.material = d.materials[PREFIX+'院槭叶'+str(variant)]
        ob['HZ2_依据'] = _NOTE
        st.group('汀步远景').objects.link(ob)
        st.objects.append(name)
        created.append(name)
    return created


def bind():
    """The native tree upgrade creates the blade palette after placement."""
    from arbor_materials import BLADE
    ob = scene('31').objects[PREFIX+'汀步远景05']
    require(ob.data==scene('31').objects['香樟.172'].data,'Paver tree link')
    # Darken the reused canopy locally. Never edit the shared tree material.
    for slot,variant in zip(ob.material_slots[3:],(10,6,11,5,7)):
        slot.link = 'OBJECT'
        slot.material = d.materials[BLADE+'%02d'%variant]
