# SPDX-License-Identifier: GPL-3.0-or-later
"""International interiors and independent dark hall. Never link the unlocated room into 31."""
from mathutils import Matrix
from kit import d, scene
from survey_parts import Study, require
from international_parts import PREFIX
from ib_parts import Palette
import ib_stairs, ib_bridge

IDENTITY=Matrix.Identity(4)
NOTE='按实拍中的窗、桥、梯和门牌串联。外壳已配准，层高、隔墙、未展示的门位和开间均为近似。'
UNKNOWN='按暗厅连续镜头复原。只保留厅内相对关系，尚无足够依据确定楼栋、楼层或走廊入口。'
SPECS=(
    ('60  国际部 · B区教学翼与竹庭','J14·B·',1801),
    ('61  国际部 · C区与三层连桥','J14·C·',2101),
    ('62  国际部 · 暗厅与木门〔待定位〕','J14·独立·',None),
)
B_SCENE,C_SCENE,HALL_SCENE=(title[:2] for title,_,_ in SPECS)


def study(index,full):
    name,key,start=SPECS[index]
    st=Study(name,key,IDENTITY,full and start is not None,UNKNOWN if start is None else NOTE)
    st.s.render.resolution_x,st.s.render.resolution_y=1920,1080
    st.s['HZ2_定位']='暂存，不参与整校' if start is None else '沿用场景31的实景外壳和世界坐标'
    st.s.view_settings.view_transform='AgX'
    st.s.view_settings.look='AgX - Medium High Contrast'
    return st


def shell(full,m):
    """The full edition links the actual exterior. Build a matching subset for the room edition."""
    if full:
        from international_site import KEPT
        return [o for o in scene('31').objects if o.type=='MESH' and (o.name.startswith(PREFIX) or o.name in KEPT)]
    import international_curve as curve, international_wings as wings, international_north as north
    import international_street as street, international_link as link, international_frame as truss
    import international_bamboo as bamboo,international_field as court,international_deck as deck
    import international_west as west
    from random import Random
    from international_green import palette
    host=Study(None,PREFIX,IDENTITY,False,NOTE)
    palette(m)
    for fun in (wings.brick_east,wings.glass_entry,wings.west_lobby,street.install,curve.install,
                link.install,north.low_wing,north.north_wall,north.west_return,north.service_stairs,truss.install,
                deck.apron,deck.north_flight,deck.lower_entry,west.terrace_screen,bamboo.install):
        fun(host,m)
    court.sports(host,m,Random(194564))
    return [d.objects[n] for n in host.objects]


def link_context(st,others,outside):
    """Cross-link for views out of real windows without making a second mesh."""
    col=st.group('实景外壳',local=True)
    keep=('东沿·','东翼·','竹院·','西翼·内街','北院·','北侧·门廊','前庭·石台','北梯·坡脚')
    for ob in outside:
        if (not ob.name.startswith(PREFIX) or
            any(c.name.startswith(tuple(PREFIX+part for part in keep)) for c in ob.users_collection) or
            ob.name.endswith(('北高楼原屋面及背墙','北高楼门廊内凹基体','球场白线与红胶面','台基西侧米砖与横格窗',
                              '常绿阔叶.077','常绿阔叶.085','常绿阔叶.089','香樟.151'))):
            col.objects.link(ob)
    for other in others:
        for (name,local,master),collection in other.groups.items():
            if local or master or name=='机位':
                continue
            st.s.collection.children.link(collection)


# EV offsets for the separate Cycles render helper only. No world/lighting keyframes in 31.
EXPOSURE=(
    (.84,.65,.68,.52,.17,.38,.8,.08,.56,.65,.78,.83,.68,.76,.34,.72,.58,.74,.87,.87,.47,.65,.87,.39,.01,.43,
     .66,.42,.56,.68),
    (.45,-.28,.37,.05,.9,.61,.63,.04,.12,.03,.58,.38,.23,-.43,.25,.62,.51,-.43,.64,.18,
     .13,.31,.25,.23,.64,-.23,.63),
    (1.08,1.08,1.02,1.08,1.08),
)


def cameras(st,index,views):
    start=SPECS[index][2]
    require(len(views)==len(EXPOSURE[index]),'Camera exposure count')
    for i,(label,eye,look,lens) in enumerate(views):
        frame=start+10*i if st.full and start is not None else None
        cam=st.view(label,1+10*i,eye,look,lens,frame)
        cam.data.sensor_width=36.
        cam.data.sensor_fit='HORIZONTAL'
        cam['曝光']=EXPOSURE[index][i]
    st.s.view_settings.exposure=EXPOSURE[index][0]
    st.s.frame_set(1)


def apply(full):
    import ib_teaching,ib_north,ib_hall
    for title,_,_ in SPECS:
        require(not any(s.name.startswith(title[:3]) for s in d.scenes),'Occupied scene '+title[:2])
    m=Palette()
    b,c,lone=[study(i,full) for i in range(3)]
    print('IB interior: outside',flush=True)
    outside=shell(full,m)
    print('IB interior: stairs',flush=True)
    for key in ib_stairs.WELLS:
        ib_stairs.install(c if key=='窗梯' else b,m,key)
    ib_bridge.install(c,m)
    for i,(st,module) in enumerate(zip((b,c,lone),(ib_teaching,ib_north,ib_hall))):
        print('IB interior:',module.__name__,flush=True)
        module.install(st,m)
        cameras(st,i,module.VIEWS)
    link_context(b,[c],outside)
    link_context(c,[b],outside)
    return {'B':b.record(),'C':c.record(),'separate':lone.record(),'checks':verify(full)}


def verify(full):
    import ib_checks
    return ib_checks.verify(full)
