# SPDX-License-Identifier: GPL-3.0-or-later
"""Recessed north windows between the tall wing and its stair.
The masonry returns are part of admin_westwall in the full campus.
"""
from mathutils import Matrix
from kit import Shape, scene
from survey_parts import tree, require, grain, on_master
from gallery_fittings import TAG, finish

GROUP = '行政楼北梯东侧三层窄窗'
NOTE = ('124 航拍砖缝与 V11 草坪回望、V07 廊下交叉核对。三层各两樘，'
        '高侧窗有通风百叶，阴影内的框料、内帘和遮挡处按邻窗估计。')
SILLS = (1.49,5.28,9.07)
AXES = (-112.30,-106.71)
LABELS = ('圆窗塔旁','高翼旁')
FRONT = 59.79710


OLD = ('悬铃木.092','悬铃木.093','悬铃木.094')
PLANE = TAG+'圆窗以西树冠'


def prepare():
    """The former open plot contains the north stair in the aerial solution."""
    a,b = scene('01'),scene('31')
    for n in OLD:
        require(a.objects[n]==b.objects[n] and not b.objects[n].parent and
                len(a.objects[n].data.vertices)==61436,'North garden tree '+n)
    source = a.objects[OLD[2]]
    ob = source.copy()
    ob.name = PLANE
    # A crown west of the wall is visible in both drone views.
    # Keep the original tree asset. Its exact trunk and lean are estimated.
    m = Matrix.Rotation(4.16,4,'Z')@Matrix.Diagonal((1.012,1.012,1.174,1.))@source.matrix_world
    m.translation = (-121.446,58.921,-.077)
    ob.matrix_world = m
    ob['HZ2_依据'] = '124 西墙外树冠。北梯和低翼内两棵旧树仅 31 让位。'
    on_master({OLD[0]:None, OLD[1]:None, OLD[2]:ob})


def _palette():
    p = {k:finish('行政北窗'+k,*v) for k,v in {
        '铝':((.564,.591,.573),.347,.363),
        '细边':((.714,.722,.694),.302,.319),
        '暗衬':((.042,.048,.056),.65),
        '窗胶':((.016,.024,.027),.573),
        '青帘':((.067,.136,.182),.682),
        '素帘':((.158,.162,.149),.794),
        '百叶':((.246,.290,.299),.375,.719),
        '压顶':((.466,.449,.404),.824),
        '玻璃':((.228,.376,.443),.121,.248,.331),
        '天窗':((.137,.201,.219),.276,.147,.644),
    }.items()}
    grain(p['压顶'],111.,.00106,.46)
    grain(p['青帘'],15.,.000416,.147,(2.4,.86,.11))
    grain(p['素帘'],19.,.000417,.256,(2.8,.85,.085))
    return p


def _sash(g,p,x0,x1,bottom,top,depth,sliding=False):
    """Two aluminium shoulders with a recessed seal. Depth is from brick face."""
    w = .051 if sliding else .039
    a,b = (x0+x1)*.5,(bottom+top)*.5
    h = top-bottom
    size = x1-x0
    g.box(a,depth-.034,b,size-.038,.007,h-.04,p['天窗' if not sliding else '玻璃'])
    for side in (-1.,1.):
        u = a+side*(size-w)*.5
        v = b+side*(h-w)*.5
        g.box(u,depth-.019,b,w,.042,h,p['铝'])
        g.box(a,depth-.019,v,size-2*w,.042,w,p['铝'])
        g.box(u-side*(w*.5+.004),depth-.022,b,.009,.012,h-2*w,p['窗胶'])
        g.box(a,depth-.022,v-side*(w*.5+.004),size-2*w-.016,.012,.009,p['窗胶'])
        g.box(u-side*(w*.5-.004),depth+.003,b,.009,.004,h-.014,p['细边'])
        g.box(a,depth+.003,v-side*(w*.5-.004),size-2*w,.004,.009,p['细边'])


def _vent(g,p,side):
    x = side*.565
    g.box(x,-.064,1.784,.343,.036,.312,p['窗胶'])
    for j in (-1.,1.):
        g.box(x+j*.166,-.032,1.784,.014,.049,.324,p['百叶'])
    for i in range(4):
        z = 1.705+.073*i
        profile = [(x-.157,-.044,z),(x-.157,-.045,z+.009),
                   (x-.157,.007,z-.011),(x-.157,.010,z-.022)]
        # individual folded louvres, with a visible dark space between them
        profile.reverse()
        g.shell(profile,[(u+.314,v,w) for u,v,w in profile],p['百叶'])
    g.box(x,-.012,1.954,.368,.118,.012,p['铝'])
    g.box(x,.041,1.943,.368,.009,.017,p['细边'])


def _bay(row,column,p):
    g = Shape()
    lining = p['青帘' if column and row==0 else '素帘']
    g.box(0.,-.233,1.135,1.676,.021,2.286,p['暗衬'])
    g.box(0.,-.202,1.119,1.614,.030,2.17,lining)
    # Folding curtains in the shaded bays. The east ground floor shows a
    # smooth blue infill, without vertical pleats.
    if not (row==0 and column):
        for i in range(30):
            x = (i-14.5)*.0512
            g.rod((x,-.187,.056),(x,-.187,1.492),.012+.002*(i%3),lining,6)
    for side in (-1.,1.):
        g.box(.799*side,-.114,1.135,.062,.102,2.27,p['铝'])
        g.box(0.,-.114,1.135+side*1.104,1.536,.102,.062,p['铝'])
        g.box(0.,-.087,1.566+side*.061,1.536,.065,.012,p['细边'])
        g.box(.802*side,-.060,1.135,.016,.008,2.27,p['细边'])
    g.box(0.,-.105,1.566,1.536,.092,.112,p['铝'])
    g.box(0.,-.095,1.490,1.536,.049,.022,p['窗胶'])
    _sash(g,p,-.768,.768,1.61,2.217,-.076)
    _sash(g,p,-.769,.024,.059,1.494,-.068,True)
    _sash(g,p,-.024,.769,.059,1.494,-.118,True)
    for z in (.108,1.462):
        g.box(0.,-.062,z,1.536,.009,.012,p['细边'])
    if row:
        g.box(0.,-.016,-.038,1.789,.215,.077,p['压顶'])
        g.box(0.,.082,-.067,1.777,.031,.047,p['压顶'])
        g.box(0.,.056,-.081,1.749,.014,.012,p['暗衬'])
    vent = (column==1 and row==0) or row==2
    if vent:
        _vent(g,p,-1. if column else 1.)
    return g,vent


def _name(i,j):
    return LABELS[j]+'第%d层内退窗'%(i+1)


def install(st):
    p = _palette()
    for i,z in enumerate(SILLS):
        for j,x in enumerate(AXES):
            g,v = _bay(i,j,p)
            ob = st.add(GROUP,_name(i,j),g,(0.,0.,0.),note=NOTE)
            ob.matrix_world = Matrix.Translation((x,FRONT,z))
            ob['有百叶'] = v


def verify():
    sc = scene('31')
    for n in OLD:
        require(n in scene('01').objects and n not in sc.objects,'Stair garden fork')
    canopy = sc.objects[PLANE]
    require(list(canopy.users_scene)==[sc] and
            max((canopy.matrix_world@v.co).x for v in canopy.data.vertices)<-117.67,
            'Tree touches west stair')
    hits = 0
    for i,z in enumerate(SILLS):
        for j,x in enumerate(AXES):
            ob = sc.objects[TAG+_name(i,j)]
            require(list(ob.users_scene)==[sc],'Annex bay shared with source')
            surf = tree([ob],Matrix.Identity(4))
            for dx,dz,depth in ((-.801,.791,.056),(.58,1.566,.059),(.322,.625,.152),
                                (-.312,1.264,.102),(.19,2.038,.11)):
                ray = surf.ray_cast((x+dx,FRONT+.26,z+dz),(0.,-1.,0.),.508)[0]
                require(ray and abs(ray.y-(FRONT-depth))<.012,'Annex frame position')
                hits += 1
    return {'windows':len(SILLS)*len(AXES),'depth_checks':hits}
