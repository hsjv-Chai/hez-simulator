# SPDX-License-Identifier: GPL-3.0-or-later
"""A winter understory in the grass pockets beyond the gallery pavers."""
from mathutils import Matrix
from kit import d, scene
from gallery_fittings import TAG
from gallery_surface import PREFIX
from gallery_grass import collider
from survey_parts import require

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
    ('*香樟.172',        -53.59, 95.42,-.10, .465,.512,.746),
    ('院槭01',           -57.15, 94.44,1.16, .915,.77,1.415),
    ('修剪绿篱02',       -51.86,103.50, .15, .493,.386,1.088),
    ('椅后低篱01',       -53.05,102.02, .19, .684,.532,.823),
    ('修剪绿篱02',       -51.17,102.16, .29, .720,.60,1.207),
    ('细叶绿篱01',       -51.83,100.03, .33,1.024,.98,1.33),
    ('岸丛01',           -51.08, 99.27, .21, .541,.71,1.073),
    ('修剪绿篱01',       -57.15, 97.58,1.27, .863,1.03,1.291),
    ('紫叶绿篱01',       -58.75, 98.33,2.34, .812,.852,1.074),
    ('细叶绿篱01',       -57.45, 99.86, .55, .757,.847,.982),
    ('岸丛01',           -63.68, 99.23, .66, .871,1.06,1.27),
    ('*常绿阔叶.102',    -65.12, 98.19,1.06, .583,.572,.822),
)


def install(st,arc):
    """Run in 31 after boughs, yard and hedges. No extra meshes or materials."""
    require(st.key==PREFIX and st.full and st.s is None,'Gallery only')
    sc = scene('31')
    ground = collider(*(sc.objects[name] for name in (
        TAG+'东阶前收口和草地','林下 · 阴生草坪','场地基底')))
    created = []
    for i,(source,x,y,a,sx,sy,sz) in enumerate(_SITES,1):
        name = PREFIX+'汀步远景%02d'%i
        require(name not in d.objects,name)
        hit = ground(x,y)[0]
        require(hit is not None,name)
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
