# SPDX-License-Identifier: GPL-3.0-or-later
"""The eastern portal of Zhenhua Hall. Dimensions fitted to both sides of the threshold."""
from math import cos, pi, sin
from random import Random

from kit import Shape, scene
from survey_parts import colour, cuboid, grain, require
from gallery_surface import stone
from gallery_fittings import TAG, _brick_colours, finish
from gallery_arcade import FACE, Z

WALL = FACE-.128
LEFT,RIGHT = 148.864,151.118
MID = (LEFT+RIGHT)*.5
HEAD = 3.457
CORNERS = (144.777,146.047)
FRAME = '双扇地弹门与花岗门套'
THRESHOLD = '入厅红毡与石门槛'
PANEL = '双窗上亮及灰檐'
SKIN = '门洞和双窗返墙'
BADGE = '五字铜匾与挂件'
SECTIONS = (
    (144.352,145.202,1.212,3.938),(145.622,146.472,1.212,3.938),
    (144.352,145.202,4.14,4.74),(145.622,146.472,4.14,4.74),
    (LEFT-.05,RIGHT+.05,Z-.22,HEAD+.04),
)


def wall(st):
    joint,bricks = _brick_colours()
    base = stone('台基芝麻灰·门槛',(.417,.350,.295),1.324,.172,.00079)
    edge = stone('双窗雕带',(.544,.466,.392),1.63,.173,.00051)
    rng = Random(711)
    g = Shape()
    for j,(a,b,wall) in enumerate(((141.36,147.873,FACE),(147.873,152.621,WALL))):
        holes = SECTIONS[4:] if j else SECTIONS[:4]
        bottom,top = .769,5.69
        alt = sorted({bottom,1.041,top,*[v for hole in holes for v in hole[2:] if bottom<v<top]})
        for z,h in zip(alt,alt[1:]):
            n = max(1,round((h-z)/.059))
            step = (h-z)/n
            for i in range(n):
                u = z+(i+.5)*step
                start = a
                for left,right,low,high in (*holes,(b,b,.0,6.4)):
                    if low<u<high:
                        if i==0:
                            cuboid(g,wall-.118,start,z,wall-.006,left,h,joint)
                        if u>1.041:
                            pitch = .237
                            k = start-(start-a)%pitch-.5*pitch*(round((u-1.041)/.059)%2)
                            while k<left-.012:
                                l,r = max(start,k),min(left,k+pitch)
                                if r-l>.009:
                                    g.box(wall-.001,(l+r)/2,u,.011+rng.uniform(0,.002),
                                          r-l-.0046,step-.0045,rng.choice(bricks))
                                k += pitch
                        elif i==0:
                            pieces = max(1,round((left-start)/.765))
                            for t in range(pieces):
                                dy = (left-start)/pieces
                                g.box(wall+.012,start+(t+.5)*dy,(z+h)*.5,
                                      .063,dy-.003,h-z,base)
                        start = right
    st.add('门廊',SKIN,g,note='台阶与东墙转角共同定轴。西向时右侧为入厅口，两扇分段窗在其左。')
    g = Shape()
    for lo,hi in ((4.738,4.887),(4.904,5.324),(5.34,5.5),(5.524,5.923)):
        cuboid(g,FACE-.054,141.279,lo,FACE+.057,147.736,hi,edge)
    cuboid(g,FACE-.067,141.278,4.73,FACE+.006,147.736,5.944,joint)
    cuboid(g,FACE-.164,141.237,5.909,FACE+.118,147.781,6.104,base)
    for y in (142.917,144.517,146.117,147.718):
        cuboid(g,FACE+.056,y-.002,4.908,FACE+.058,y+.002,5.92,joint)
    trim = finish('白铝双窗',(.684,.659,.608),.386,.462)
    seal = finish('双窗胶条',(.023,.022,.026),.68)
    glass = finish('双窗冷玻璃',(.152,.203,.235),.123,.125,.198)
    inside = finish('窗后淡帘',(.268,.253,.229),.76)
    for k,(a,b,z,h) in enumerate(SECTIONS[:4]):
        for y in (a+.026,b-.026):
            g.box(FACE-.054,y,(z+h)/2,.094,.052,h-z,trim)
        cuts = (z+.028,h-.028) if k>1 else (z+.028,2.196,h-.028)
        for w in cuts:
            g.box(FACE-.054,(a+b)/2,w,.09,b-a-.097,.061,trim)
        for n,(l,r) in enumerate(zip(cuts,cuts[1:])):
            y = (a+b)/2
            u = (l+r)/2
            dy = b-a-.094
            dz = r-l-.041
            # Both sides are now visible. A perimeter seal and separate
            # glazing beads leave real sightlines through all six panes.
            for side in (-1,1):
                ey=y+side*(dy-.017)*.5
                ez=u+side*(dz-.022)*.5
                g.box(FACE-.092,ey,u,.023,.017,dz,seal)
                g.box(FACE-.092,y,ez,.023,dy-.034,.022,seal)
                g.box(FACE-.108,ey,u,.019,.021,dz,trim)
                g.box(FACE-.108,y,ez,.019,dy-.039,.024,trim)
            g.box(FACE-.086,y,u,.008,dy-.019,dz-.032,glass)
            if n==1:
                for edge_y in (a+.081,b-.081):
                    g.box(FACE-.016,edge_y,u,.034,.059,dz,trim)
                for edge_z in (l+.055,r-.055):
                    g.box(FACE-.016,y,edge_z,.034,dy-.106,.059,trim)
                if k==1:
                    g.box(FACE-.063,y-.19,1.915,.008,.127,.048,inside)
        cuboid(g,FACE-.119,a-.018,z-.021,FACE+.064,b+.018,z,base)
    st.add('门廊',PANEL,g,note='两扇双窗各有独立上亮，六格透光。外框和腰档沿用原位置，内压条与嵌缝按近景补形。')


def frame(st,tablet):
    g = Shape()
    rim = stone('门套米灰',(.636,.606,.558),1.311,.05,.00031,0.,.42)
    groove = finish('门套分板',(.162,.137,.105),.633)
    sill = stone('厅前浅门槛',(.373,.345,.308),.916,.111,.00045,0.,.435)
    trim = finish('门口拉丝不锈钢',(.37,.348,.325),.326,.75)
    iron = finish('地簧嵌线',(.053,.049,.046),.343,.715)
    glass = colour(TAG+'淡绿磨砂地弹门',(.296,.416,.383),.38,.051,.536)
    strip = colour(TAG+'墨绿防撞条',(.015,.126,.104),.389,.109,.904)
    clear = colour(TAG+'入口净玻璃',(.377,.484,.463),.121,.112,.246)
    # The jambs and the lintel form the stone return. There is no
    # background card across the door. Pivot the glass leaves inward.
    front = WALL+.186
    back = WALL-.327
    for y in (LEFT-.179,RIGHT+.179):
        g.box((front+back)*.5,y,(Z+HEAD)*.5,front-back,.357,HEAD-Z,rim)
        g.box((front+back)*.5,y,HEAD+.288,front-back,.357,.569,rim)
        g.box(front-.021,y,HEAD+.002,.034,.353,.005,groove)
    cuboid(g,back,LEFT,HEAD,front,RIGHT,4.031,rim)
    for y in (LEFT+.001,RIGHT-.001):
        g.box(front-.015,y,3.749,.027,.004,.56,groove)
    # Approximate both leaves in the photographed 90-degree open position.
    for j,(y,sign) in enumerate(((LEFT+.04,1),(RIGHT-.04,-1))):
        axis = WALL-.094
        end = axis-1.111
        for z,h,m in ((.903,1.423,glass),(1.423,1.461,clear),(1.461,2.034,glass),
                      (2.034,2.153,strip),(2.153,2.538,glass),(2.538,2.571,clear),
                      (2.571,3.432,glass)):
            cuboid(g,end,y-.007,z,axis+.034,y+.007,h,m)
        for x in (axis+.032,end):
            g.box(x,y,2.166,.007,.016,2.516,clear)
        for z in (.902,3.431):
            g.box(axis-.075,y,z,.208,.028,.03,trim)
        for q in (-1.,1.):
            x = end+.106
            py = y+q*.063
            g.rod((x,py,1.876),(x,py,2.766),.015,trim,16)
            for h in (1.985,2.685):
                g.rod((x,y,h),(x,py,h),.014,trim,16)
                g.rod((x,y,h),(x,y+q*.016,h),.023,trim,16)
        g.box(axis-.083,y,Z+.006,.261,.108,.015,iron)
        g.box(axis-.083,y,Z+.014,.247,.092,.005,trim)
        for dx in (-.101,.101):
            for dy in (-.031,.031):
                g.rod((axis-.083+dx,y+dy,Z+.016),(axis-.083+dx,y+dy,Z+.018),.005,iron,10)
    g.box(WALL+.035,148.404,2.479,.076,.107,.107,rim)
    g.box(WALL+.078,148.404,2.48,.014,.082,.079,rim)
    st.add('门廊',FRAME,g,note='室内外连续观察可见两扇内开玻璃门和双侧拉手。保留开放状态，五金近似。')
    g = Shape()
    carpet = finish('红毡',(.453,.034,.042),.95)
    grain(carpet,289,.00063,.53)
    lip = finish('红毡包边',(.326,.017,.021),.92)
    cuboid(g,WALL-.578,LEFT-.013,.63,FACE+.147,RIGHT+.013,Z+.006,sill)
    for x in (FACE+.135,FACE-.246):
        g.box(x,MID,Z+.006,.011,RIGHT-LEFT,.002,trim)
    cuboid(g,FACE+.124,149.133,Z-.004,-102.104,150.877,Z+.004,lip)
    cuboid(g,FACE+.138,149.147,Z+.003,-102.118,150.863,Z+.007,carpet)
    st.add('门廊',THRESHOLD,g,note='门毡为本次两向均可见的独立件。')
    if tablet:
        g = Shape()
        tablet.tablet(g,WALL+.031,149.314,150.738,4.035,4.619)
        st.add('门廊',BADGE,g,note='依正面实拍描五字和板沿。')
    g = Shape()
    for x,y in ((-103.01,152.109),(-103.43,148.147)):
        g.rod((x,y,Z),(x,y,4.848),.062,rim,20)
        for z in (1.032,1.93,2.131,2.685,4.282):
            g.rod((x,y,z),(x,y,z+.026),.071,rim,20)
    g.rod((-102.999,152.109,1.995),(-102.916,152.109,1.995),.065,rim,18)
    g.rod((-102.945,152.109,1.995),(-102.901,152.109,1.995),.079,rim,18)
    st.add('门廊','门右水管与检修口',g)


def install(st,tablet):
    wall(st)
    frame(st,tablet)


def verify():
    sc = scene('31')
    require(all(TAG+k in sc.objects for k in (FRAME,THRESHOLD,PANEL,SKIN)), 'Music portal')
    return dict(twin=2,upper=2,leaves=2,clear=round(RIGHT-LEFT-.114,3))
