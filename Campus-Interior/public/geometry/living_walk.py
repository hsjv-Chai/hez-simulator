"""R13. A small walk along the blue boards and two independent street studies."""
from mathutils import Matrix, Vector
from kit import bpy, d, scene, activate
from survey_parts import Study, require, check_views, tree, nearby, place
import living_parts as parts
import living_doors as doors
import living_shelter as shelter

WALK_NOTE = '生活区双向照片。核对既有亭架与道路，展柜分格和花箱间距为估计，版面仅示色块。'
DOOR_NOTE = '充值处和对面侧门的相对关系据照片。绝对门跨、踏步数量、进深与折返尺寸待核，建筑仅见于 51。'
COURT_NOTE = '食堂后街木廊与后排弧顶单边棚。根据正面和斜向照片估算柱距、棚长与桌数，未套进 31 的服务带。'

# Keep the master camera block separate from the r12 gallery markers.
ON_MASTER = (
    (901,'东檐回望',(-4.61,195.42,1.602),(-13.91,193.96,1.56),27),
    (911,'木亭展窗',(-15.587,191.871,1.587),(-12.556,193.977,1.477),21),
    (921,'沥青路口',(-42.1,186.72,1.65),(-53.33,187.45,1.42),25),
    (931,'双栏向东',(-69.36,186.47,1.57),(-49,187.0,1.51),32),
    (941,'林下长栏',(-53.12,185.826,1.538),(-49.12,190.82,1.477),25),
    (951,'北行',(-77.54,197.45,1.59),(-77,218.05,1.5),29),
    (961,'花箱回望',(-77.755,227.351,1.531),(-76.81,213.105,1.212),24),
)
DOOR_VIEWS = (
    (1,'充值处正面',(-76.541,209.936,1.59),(-85.794,210.085,1.89),28),
    (11,'夹道北行',(-77.19,201.427,1.563),(-77.35,214.122,1.449),21),
    (21,'对面侧门',(-76.641,209.715,1.608),(-67.492,209.703,2.027),30),
    (31,'檐下看圆阶',(-79.984,213.371,1.347),(-84.776,209.611,1.181),22),
    (41,'窗口与首跑',(-83.484,210.454,1.867),(-87.491,208.57,2.143),19),
    (51,'转角回望',(-89.49,209.143,3.782),(-84.326,209.868,1.695),19),
    (61,'折返上楼',(-89.55,210.92,3.835),(-85.285,210.998,4.945),21),
    (71,'花箱往南',(-77.14,226.441,1.31),(-77.119,207.386,1.047),21),
    (81,'阳台看侧门',(-82.593,210.227,5.96),(-68.71,209.558,1.55),30),
)

COURT_VIEWS = (
    (1,'木廊正面',(1.187,-5.871,1.531),(0.,1.215,1.589),23),
    (11,'长凳与木栅',(-1.653,-1.518,1.438),(.009,1.081,.779),25),
    (21,'沿街向西',(9.353,-3.897,1.614),(-2.063,1.253,1.238),26),
    (31,'绕到北院',(-17.559,-.571,1.608),(-9.227,6.58,1.486),25),
    (41,'单边弧棚',(-20.19,3.631,1.624),(-7.479,10.311,2.084),28),
    (51,'棚底向东',(-13.318,8.124,1.569),(3.519,9.623,2.221),23),
    (61,'背街回看',(3.145,5.442,1.549),(-2.821,1.526,1.292),21),
)


def add_views(st, views):
    for frame, label, eye, target, mm in views:
        if st.s:
            st.view(label,frame,eye,target,mm)
        else:
            st.view(label,None,eye,target,mm,frame)
    if st.s:
        activate(st.s.name[:2]).frame_set(1)
    return st.record()


def apply(full):
    m = parts.finishes()
    st = Study('51  生活区 · 充值处与侧门',parts.WAY,Matrix.Identity(4),full,DOOR_NOTE)
    parts.north_walk(st,m)
    doors.install(st,m)
    data = {'entries':add_views(st,DOOR_VIEWS)}
    yard = Study('52  食堂后街 · 木廊与弧棚', parts.COURT,place(*shelter.ORIGIN),False,COURT_NOTE)
    shelter.install(yard,m)
    data['court'] = add_views(yard,COURT_VIEWS)
    # See the arbour beyond the flower boxes in 51, without copying any mesh.
    for (name,local,master),group in yard.groups.items():
        if name!='机位':
            st.s.collection.children.link(group)
    if full:
        activate('31')
        main = Study(None,parts.BOOTH,Matrix.Identity(4),True,WALK_NOTE)
        parts.bookstall(main,m)
        parts.east_walk(main,m)
        data['walk'] = add_views(main,ON_MASTER)
    data['checks']=verify(full)
    return data


def verify(full):
    import living_check
    views={'51':DOOR_VIEWS,'52':COURT_VIEWS}
    if full:
        views['31']=ON_MASTER
    return living_check.verify(full,views)
