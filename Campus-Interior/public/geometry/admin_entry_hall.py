# SPDX-License-Identifier: GPL-3.0-or-later
"""The two long passages. Stations start at the lounge's metal jamb.

The two doors and two frames nearest station zero on level two use the
existing V17 fit. The rest follow the side-wall rectification of V16.
"""
from math import pi, sqrt, radians, sin, cos, tau

from kit import Shape
from survey_parts import place, transform, cuboid, beam, ball
import admin_hub as h
import admin_north as north
import garden_furnishings as craft

L=north.L
W=north.END_W
H=2.912
H0=2.196
STEP=.6176
LIGHT2=(0,8,16,24,32,40,48,57,65,73)
START2=1.447
OPEN2=(
    ((1.3045,1.045,'plain'),(11.665,1.112,'ajar'),(13.403,1.106,'plain'),
     (19.545,1.098,'plain'),(30.041,1.119,'ajar'),(36.092,1.076,'raised'),
     (42.163,1.081,'ajar'),(43.852,1.094,'ajar')),
    ((5.6175,1.045,'ajar'),(12.037,1.095,'ajar'),(17.934,1.115,'plain'),
     (24.021,1.134,'plain'),(35.907,1.672,'pair')))
# Each record stores station, centre height, width and height. Plain
# cream mounts and muted insets stand in for actual artwork.
FRAMES2=(
    ((3.486,1.907,.56,.528),(8.894,1.893,.547,.532),
     (15.473,1.895,.522,.495),(21.306,1.971,.516,.487),
     (24.381,1.904,1.535,.503),(27.837,1.896,.531,.489),
     (38.543,1.907,.498,.491),(L+.039,1.841,.461,.438)),
    ((3.992,1.98,.526,.572),(7.983,1.897,.522,.486),
     (10.397,1.895,.523,.493),(14.036,1.864,.528,.481),
     (15.992,1.898,.52,.493),(19.833,1.901,.527,.488),
     (27.564,1.892,1.532,.498),(31.94,1.895,1.513,.506),
     (38.662,1.901,.521,.49)))
WASH2=(40.611,41.754)
NAME2='二层窗端长廊'
NAME1='首层展廊'
FLOORS={1:'展廊水磨石和边带',2:'二层走道和石边'}
DOORS={1:'展廊双侧木门',2:'二层榉木门和对开门'}
WALLS={1:'一层墙裙与亮口',2:'二层墙裙与亮口'}
ROOFS={1:'展廊封板和灯具',2:'二层封板和灯具'}


def mount(g,q,side,s,inset=0.):
    """Map an assembly whose front points along local +Y onto either wall."""
    x=W-inset if side else inset
    h.append(g,transform(q,place(x,s,0.,pi/2 if side else -pi/2)))


def handle(q,p,x,y,sgn,smart):
    u=y+.026
    if smart:
        craft._slab(q,x,y+.014,1.037,.069,.032,.307,.012,p['扣灰'],.005)
        q.box(x,u+.007,1.097,.055,.005,.151,p['暗屏'])
        q.box(x,u+.011,1.139,.034,.002,.005,p['磨银'])
    else:
        q.box(x,y+.008,.976,.046,.017,.183,p['拉丝'])
        q.rod((x,y+.012,.918),(x,y+.024,.918),.017,p['旧铜'],16)
        q.box(x,u,.915,.004,.002,.014,p['缎墨'])
    key='旧铜' if smart else '托灰'
    q.rod((x,u,1.012),(x,u+.047,1.012),.015,p[key],14)
    q.rod((x,u+.047,1.012),(x+.118*sgn,u+.047,1.012),.013,p[key],14)
    q.rod((x+.118*sgn,u+.047,1.012),(x+.119*sgn,u+.032,1.012),.011,p[key],10)


def raised_panel(q,p,x,y,z,w,thick):
    a=w/2-.141
    q.box(x,y,z,w-.22,.006,thick,p['黄榉'])
    points=[(x-a,y+.009,z-thick/2+.034),(x+a,y+.009,z-thick/2+.034),
            (x+a,y+.009,z+thick/2-.055)]
    for j in range(1,17):
        t=j/16
        points.append((x+a*(1.-2*t),y+.009,z+thick/2-.055+.059*sin(t*pi)))
    for v,u in zip(points,points[1:]+points[:1]):
        beam(q,v,u,.017,.013,p['榉芯'],h.Y)


def leaf(q,p,a,b,reverse,style,opened):
    """The hinge is recessed. Even an open door swings into its room."""
    width=b-a
    door=Shape()
    hinge=b if reverse else a
    direction=-1 if reverse else 1
    x=width/2*direction
    z=H0-.114
    key='榉门' if style=='pair' else '柚木'
    door.box(x,0.,z/2+.018,width-.006,.054,z-.01,p['门芯'])
    door.box(x,.029,z/2+.016,width-.022,.008,z-.035,p[key])
    if style=='raised':
        for centre,span in ((.492,.771),(1.546,.844)):
            raised_panel(door,p,x,.036,centre,width,span)
        door.rod((x,.033,1.806),(x,.067,1.806),.021,p['旧铜'],18)
        door.rod((x,.067,1.806),(x,.072,1.806),.012,p['缎墨'],18)
    if style in ('raised','pair'):
        door.box(x,.053,1.501,.269,.013,.103,p['深绿'])
        for t in (-.12,.12):
            door.rod((x+t,.059,1.501),(x+t,.064,1.501),.004,p['拉丝'],8)
    handle(door,p,(width-.073)*direction,.037,-direction,style in ('pair','raised'))
    # Metal tangs and knuckles remain visible along the hinge line.
    for z0 in (.23,.992,1.782):
        door.box(direction*.028,.032,z0,.053,.006,.128,p['托灰'])
        door.rod((0.,.034,z0-.066),(0.,.034,z0+.066),.011,p['铁黑'],12)
        for dz in (-.046,.046):
            door.rod((.026*direction,.035,z0+dz),(.026*direction,.038,z0+dz),.004,p['铬'],8)
    h.append(q,transform(door,place(hinge,-.184,0.,radians(-opened*direction))))


def timber(g,p,side,station,width,style):
    q=Shape()
    r=width/2
    a=r-.089
    for d in (-1,1):
        q.box(d*(r-.0445),-.098,H0/2,.089,.236,H0,p['柚木'])
        q.box(d*(r-.088),-.069,1.041,.009,.179,2.069,p['榉芯'])
        q.box(d*(r-.026),.023,H0/2,.048,.01,H0-.009,p['浅木'])
        q.box(d*(r-.06),.021,H0/2,.009,.008,H0-.025,p['榉芯'])
    q.box(0.,-.099,H0-.056,2*a,.237,.112,p['柚木'])
    q.box(0.,.022,H0-.012,width-.024,.009,.024,p['门芯'])
    q.box(0.,.024,H0-.075,width-.129,.007,.009,p['榉芯'])
    q.box(0.,.031,H0-.054,.191,.014,.054,p['深绿'])
    for dx in (-.084,.084):
        q.rod((dx,.037,H0-.054),(dx,.041,H0-.054),.003,p['铬'],8)
    if style in ('ajar','pair'):
        # V16 shows the jamb returns and shallow light behind the leaf.
        # The backing is a study boundary. Room contents are omitted.
        depth=.688 if style=='pair' else .636
        q.box(0.,-depth-.085,1.063,width+.057,.042,2.126,p['白灰'])
        for dx in (-r,r):
            q.box(dx,-depth/2-.127,1.049,.042,depth-.019,2.098,p['浅缝'])
        q.box(0.,-depth/2-.027,.001,width,depth+.092,.017,p['石套'])
        q.box(0.,-depth/2-.027,2.119,width,depth+.092,.042,p['牙白'])
        q.box(.0,-depth-.031,1.513,width-.116,.024,.98,p['乳罩'])
    else:
        q.box(0.,-.253,1.029,width,.071,2.058,p['门芯'])
        q.box(0.,-.093,.005,2*a,.236,.016,p['石套'])
    if style=='pair':
        leaf(q,p,-a,-.004,False,style,14.)
        leaf(q,p,.004,a,True,style,35.)
    else:
        leaf(q,p,-a,a,station<14. or side==1,style,22. if style=='ajar' else 0.)
    mount(g,q,side,station)


def sidewall(g,p,a,b,side,low=0.):
    if b-a<.002:
        return
    x=W if side else 0.
    if low>0.:
        edge=x+(.14 if side else -.14)
        cuboid(g,min(x,edge),a,low,max(x,edge),b,H,p['白灰'])
    else:
        first,last=(a,b) if side else (b,a)
        h.lined(g,p,(x,first),(x,last),0.,H)


def basin(g,p,a,b):
    """Only the recessed view from the passage, up to the wash counter."""
    top=2.651
    end=W+1.104
    mid=(a+b)/2
    sidewall(g,p,a,b,1,top)
    cuboid(g,W,a,-.138,end,b,.0,p['淡花岗'])
    cuboid(g,W,a,.0004,W+.109,b,.0022,p['墨石'])
    cuboid(g,W+.14,a,top,end,b,top+.057,p['顶面'])
    for edge,sign in ((a,-1),(b,1)):
        a0,b0=sorted((edge,edge+sign*.142))
        cuboid(g,W+.138,a0,0.,end,b0,top,p['白灰'])
        cuboid(g,W,a0,.0,W+.139,b0,.161,p['墨石'])
        cuboid(g,W+.136,a0,.0,end,b0,.161,p['墨石'])
    cuboid(g,end,a,0.,end+.079,b,top,p['廊砖'])
    for i in range(1,8):
        g.box(end-.002,mid,i*.329,.004,b-a,.002,p['灰沿'])
    g.box(end-.025,mid,1.518,.038,b-a-.064,.899,p['暗玻'])
    g.box(end-.049,mid,2.139,.031,.437,.143,p['藏青'])
    for j in (-1,1):
        g.box(end-.052,mid+j*(b-a-.079)/2,1.518,.012,.018,.901,p['拉丝'])
    g.box(end-.267,mid,.758,.513,b-a-.028,.11,p['深麻'])
    g.box(end-.12,mid,.376,.19,b-a-.056,.693,p['松石'])
    ball(g,end-.285,mid,.804,.194,.284,.079,p['青瓷'],26,8)
    g.rod((end-.135,mid,.806),(end-.135,mid,.97),.019,p['铬'],12)
    g.rod((end-.135,mid,.966),(end-.249,mid,.966),.016,p['铬'],12)
    for y in (a+.016,b-.016):
        g.box(W+.185,y,1.359,.045,.027,2.539,p['灰沿'])


# The first-floor doors follow V15. The break after the seventh door
# is in the footage; fitting a repeating four-metre rhythm here adds
# a door that is not present.
OPEN1=(
    tuple((c,w,'plain') for c,w in ((3.45,1.09),(7.49,1.10),(11.48,1.095),
           (15.51,1.086),(19.5,1.094),(23.52,1.1),(27.62,1.103),(35.79,1.09))),
    tuple((c,w,'plain') for c,w in ((5.628,1.115),(11.667,1.112),
           (17.715,1.109),(23.782,1.106),(29.993,1.127),(36.297,1.119))))
WASH1=(40.684,41.802)
LIGHT1=(0,9,17,25,33,41,49,56,64,72)
START1=2.674
FILM=(9.164,14.704,21.219,27.274,33.448,38.746,44.612)
END1=1.835
END2=north.END
DOOR_TOP=2.683
AT=(0.,-L,0.)
MOUNTS=('石白纸','风信纸','苍绿纸','砂黄纸','茄灰纸','墨蓝纸')


def ribbon(g,p,j):
    """V15. The film bends slightly out from the wall in addition to the
    wave of the two sprocket rows. The four prints have no recognisable
    content. The clearances between them follow the surface."""
    q=Shape()
    w=1.946
    base=1.963 if j<4 else 1.994
    shade=p['胶片墨' if j%2 else '胶片栗']
    def centre(t):
        return (w*(t-.5),.059+.027*cos(t*tau*1.47+.72),base+.026*sin(t*tau*1.47+.14))
    def ribbon_section(t,u,a,b,d,e,m,n):
        def row(k):
            x,y,z=centre(t+(u-t)*(k/n))
            return [(x,y+r,z+s) for r,s in ((d,a),(e,a),(e,b),(d,b))]
        last=row(0)
        for k in range(1,n+1):
            new=row(k)
            q.shell(last,new,m,(0,1,2,3))
            last=new
    ribbon_section(0.,1.,-.237,.237,-.021,.003,shade,42)
    for t in (.032,.24,.53,.84,.952):
        x,y,z=centre(t)
        q.rod((x,.0,z),(x,y-.012,z),.016,p['托灰'],8)
    for k in range(34):
        t=(k+.5)/34
        for sign in (-1,1):
            ribbon_section(t-.0067,t+.0067,sign*.194-.015,sign*.194+.015,
                           .0031,.0055,p['白卡'],1)
    for i in range(4):
        t=.019+i*.242
        ribbon_section(t,t+.227,-.151,.151,.003,.006,p['牌底'],10)
        ribbon_section(t+.002,t+.225,-.146,.146,.006,.009,
                       p[MOUNTS[(j*5+i*3+i//2)%6]],10)
    mount(g,q,1,FILM[j])


def projector(g,p):
    """The long green panel and the projecting reel motif. No text."""
    q=Shape()
    w=4.657
    q.box(0.,.013,2.14,w,.026,1.513,p['竹绿'])
    # Viewed from inside, the lens points along positive station.
    q.shell([(-1.028,.033,2.135),(1.75,.033,1.383),(w/2,.033,1.383),
             (w/2,.033,2.897),(1.75,.033,2.897)],
            [(-1.028,.026,2.135),(1.75,.026,1.383),(w/2,.026,1.383),
             (w/2,.026,2.897),(1.75,.026,2.897)],p['雾白'])
    for z in (1.386,2.892):
        beam(q,(-1.035,.036,2.135),(1.756,.036,z),.008,.009,p['铜金'],h.Y)
    c=-1.247
    for mat,y,d in (('缎墨',.041,.013),('铜金',.058,.024)):
        q.box(c,y,2.143,.483,d,.284,p[mat])
        q.box(c-.269,y,2.164,.057,d,.139,p[mat])
        q.box(c+.318,y,2.146,.124,d,.058,p[mat])
        q.box(c+.402,y,2.146,.065,d,.174,p[mat])
        q.box(c,y,1.97,.245,d,.061,p[mat])
        for shift in (-.193,0.,.193):
            beam(q,(c+shift*.27,y,1.958),(c+shift,y,1.402),
                 d,.029,p[mat],h.Y)
    q.box(c-.048,.073,2.192,.196,.008,.043,p['铁黑'])
    q.box(c+.109,.073,2.122,.008,.008,.164,p['铁黑'])
    for shift in (-.167,.166):
        x=c+shift
        q.rod((x,.033,2.448),(x,.071,2.448),.163,p['缎墨'],40)
        q.rod((x,.071,2.448),(x,.082,2.448),.15,p['铜金'],40)
        for i in range(5):
            a=tau*i/5
            dx,dz=x+.085*cos(a),2.448+.085*sin(a)
            q.rod((dx,.081,dz),(dx,.085,dz),.046,p['铁黑'],16)
        q.rod((x,.081,2.448),(x,.09,2.448),.026,p['牌底'],18)
    mount(g,q,1,2.617)


def cabinets(g,p,level):
    q=Shape()
    q.box(0.,.009,1.721,.513,.018,.628,p['夹灰'])
    q.box(0.,.021,1.724,.487,.011,.592,p['布灰'])
    q.box(0.,.028,1.785,.187,.004,.081,p['警黄'])
    q.box(0.,.029,1.926,.266,.004,.038,p['缎墨'])
    q.box(.216,.029,1.693,.023,.021,.083,p['托灰'])
    for k in range(5):
        q.box(-.071+.034*k,.03,1.643,.019,.005,.027,p['灰卡'])
    mount(g,q,0,17.803 if level==2 else 17.553)
    q=Shape()
    q.box(0.,.019,.723,.269,.034,.31,p['浅缝'])
    q.box(0.,.039,.723,.239,.006,.278,p['灰卡'])
    mount(g,q,0,21.346 if level==2 else 21.18)
    q=Shape()
    h.exit_sign(q,p,0.,.03,.612)
    mount(g,q,1,33.206 if level==2 else 33.313)
    for j,s in ((0,3.395 if level==2 else 13.068),(1,L-.936),
                (0,L-.272 if level==1 else 31.246)):
        q=Shape()
        north.wall_switch(q,p,0.,.022,1.486)
        mount(g,q,j,s)
    north.extinguisher(g,p,W-.037,L-1.381,1.255)
    for x in (.002,W-.002):
        g.box(x,.064,1.442,.041,.185,2.884,p['拉丝'])
        g.box(x,.145,1.44,.046,.009,2.88,p['灰沿'])
    g.box(W/2,.064,2.889,W,.185,.042,p['拉丝'])
    h.exit_sign(g,p,W/2,.049,2.491,True)


def sides(st,n,p,level,group,end):
    g=Shape()
    q=Shape()
    things=Shape()
    openings=OPEN1 if level==1 else OPEN2
    for side,record in enumerate(openings):
        a=-(.992-2*h.HALL-h.FAR)/sqrt(2) if level==2 and side else 0.
        for centre,w,style in record:
            b=centre-w/2
            sidewall(g,p,a,b,side)
            sidewall(g,p,b,b+w,side,H0)
            timber(q,p,side,centre,w,style)
            a=b+w
        if side:
            b,c=WASH1 if level==1 else WASH2
            sidewall(g,p,a,b,1)
            basin(g,p,b,c)
            sidewall(g,p,c,L-.764,1)
            sidewall(g,p,L-.764,L+.764,1,DOOR_TOP)
            a=L+.764
        sidewall(g,p,a,end,side)
    cabinets(things,p,level)
    n.add(st,group,WALLS[level],g,level,AT,note='侧口只做视线内的洗手台，门内止于墙后。')
    n.add(st,group,DOORS[level],q,level,AT,note='各门心位按相对间距拟合。开启角度随使用变化。')
    n.add(st,group,('首层' if level==1 else '二层')+'银口和配电箱',things,level,AT)
    if level==1:
        g=Shape()
        projector(g,p)
        n.add(st,group,'绿底和双盘放映机',g,level,AT)
        g=Shape()
        for j in range(len(FILM)):
            ribbon(g,p,j)
        n.add(st,group,'七道曲面胶片框',g,level,AT,note='仅复原有起伏的框架及留边，用色卡替代影像，不含照片、姓名和标题。')
    else:
        g=Shape()
        for side,seq in enumerate(FRAMES2):
            for i,(s,z,w,d) in enumerate(seq):
                q=Shape()
                h.frame(q,p,0.,.002,z,w,d,.036,'镜框棕',MOUNTS[(i+2*side)%6],.017)
                mount(g,q,side,s)
        n.add(st,group,'二层十七幅装裱',g,level,AT,note='只做框、面玻璃、卡纸和素色画心。')


def passage(st,n,p,level):
    p=dict(p)
    p['白灰'],p['釉白']=p['廊白'],p['廊砖']
    group=NAME1 if level==1 else NAME2
    end=L+(END1 if level==1 else END2)
    start=0. if level==1 else 8.24
    g=Shape()
    # Keep the lounge's original oblique grid up to the old short end.
    # The new long segment follows the straight joints visible in V16.
    h.terrazzo(g,p,[(0.,start),(W,start),(W,end),(0.,end)],0.,.667,W/2,.121)
    for x in (0.,W-.17):
        cuboid(g,x,start,.00252,x+.17,end,.00362,p['深麻'])
        for i in range(74):
            t=.121+i*.667
            if start<t<end:
                g.box(x+.085,t,.00384,.17,.002,.00045,p['墨石'])
    if level==1:
        cuboid(g,.17,end-.089,.0007,W-.17,end,.0034,p['深麻'])
        cuboid(g,0.,.051,.0007,W,.185,.00343,p['深麻'])
    else:
        cuboid(g,.17,end-.17,.0007,W-.17,end,.0034,p['深麻'])
    n.add(st,group,FLOORS[level],g,level,AT)
    sides(st,n,p,level,group,end)
    g=Shape()
    cuboid(g,0.,0.,H,W,end,H+.111,p['顶面'])
    for x in ((W-STEP)/2,(W+STEP)/2):
        g.box(x,end/2,H-.0009,.0022,end,.0018,p['白缝'])
    centres=LIGHT1 if level==1 else LIGHT2
    start=START1 if level==1 else START2
    for i in range(-4,78):
        s=start+STEP*i
        if 0.<s-STEP/2<end:
            g.box(W/2,s-STEP/2,H-.00112,W,.002,.00224,p['白缝'])
        if i in centres:
            g.box(W/2,s,H-.006,.608,.609,.012,p['铝白'])
            g.box(W/2,s,H-.015,.581,.585,.006,p['灯栅'])
            n.light(st,f'{level}F 方灯 {i:02d}',(W/2,s-L,H-.046),1.229,1.409,
                    33. if i in (0,72,73) else 53.,level,
                    (1.,.946,.881) if level==1 else (.938,.957,1.))
        elif i in (-1,7,19,34,46,61,69):
            h.disk(g,W/2,s,H-.011,.085,.019,p['釉白'],24)
            h.disk(g,W/2,s,H-.023,.069,.009,p['浅缝'],24)
            for j in range(3):
                h.disk(g,W/2,s,H-.028-j*.003,.057-.012*j,.003,p['釉白'],24)
    for s in ((14.526,28.694,44.99) if level==1 else (14.526,28.694)):
        x=W/2
        h.disk(g,x,s,H-.011,.062,.022,p['牙白'])
        if s>41.:
            h.disk(g,x,s,H-.04,.069,.064,p['铝白'])
            ball(g,x,s,H-.076,.044,.044,.048,p['饮水屏'],16,7)
        else:
            g.rod((x,s,H-.016),(x,s,H-.235),.026,p['铝白'])
            g.rod((x,s+.103,H-.198),(x,s-.106,H-.272),.046,p['托灰'],18)
            g.rod((x,s+.103,H-.198),(x,s+.108,H-.196),.034,p['暗屏'],16)
    n.add(st,group,ROOFS[level],g,level,AT,note='按灯心序列和板缝拟合，每层十盏。')



def glass_pair(g,p,width,top=2.685,bar=2.139,band=1.085):
    """Red perimeter, clear transom, open glazed pair. Inward is -Y."""
    r=width/2
    depth=.068
    for side in (-1,1):
        x=(r-.026)*side
        g.box(x,.039,top/2,.052,depth,top,p['赭漆'])
        g.box(x-side*.025,.036,top/2,.012,.073,top,p['釉红'])
        g.box(x-side*.03,.035,(bar+top)/2,.007,.024,top-bar-.056,p['扣灰'])
    for z in (top-.027,bar):
        g.box(0.,.039,z,width-.104,depth,.054,p['赭漆'])
        g.box(0.,.006,z,width-.105,.008,.036,p['釉红'])
    g.box(0.,.046,(top+bar-.027)/2,width-.124,.012,top-bar-.081,p['玻璃'])
    for side in (-1,1):
        q=Shape()
        r0=r-.064
        for j in (.024,r0-.024):
            q.box(j,0.,(bar-.022)/2,.048,.051,bar-.056,p['釉红'])
            q.box(j,.024,(bar-.024)/2,.031,.007,bar-.071,p['赭漆'])
        for z in (.052,bar-.085):
            q.box(r0/2,0.,z,r0-.096,.051,.072,p['釉红'])
            q.box(r0/2,.014,z+.031,r0-.096,.019,.009,p['赭漆'])
        q.box(r0/2,0.,(bar-.033)/2,r0-.091,.011,bar-.202,p['玻璃'])
        for j in (.052,r0-.052):
            q.box(j,0.,(bar-.033)/2,.009,.022,bar-.208,p['扣灰'])
        q.box(r0/2,0.,band,r0-.116,.013,.119,p['竹绿'])
        for sign in (-1,1):
            for shift in (-.049,.049):
                q.box(r0/2,.007*sign,band+shift,r0-.117,.002,.006,p['图青'])
            q.rod((r0*.652,.006*sign,band),(r0*.652,.009*sign,band),.026,p['砂黄纸'],16)
            u=r0-.107
            q.rod((u,.078*sign,.358),(u,.078*sign,1.792),.018,p['赭漆'],16)
            for z in (.509,1.604):
                q.rod((u,0.,z),(u,.077*sign,z),.012,p['赭漆'],14)
                q.rod((u,.013*sign,z),(u,.025*sign,z),.017,p['拉丝'],14)
            q.box(r0-.02,.027*sign,.938,.026,.006,.136,p['拉丝'])
            q.box(r0-.02,.03*sign,.939,.007,.003,.022,p['缎墨'])
        x=side*(r-.064)
        h.append(g,transform(q,place(x,.032,0.,-pi/2-.088*side)))
        g.box(x-.053*side,-.026,.003,.163,.107,.006,p['磨银'])
        for z in (.011,bar-.044):
            h.disk(g,x,.033,z,.029,.029,p['拉丝'],12)


def ends(st,n,p):
    g=Shape()
    y=END1
    a,b=.037,W-.037
    cuboid(g,0.,y,2.685,W,y+.126,H,p['廊白'])
    for l,r in ((0.,a),(b,W)):
        cuboid(g,l,y,.0,r,y+.124,2.685,p['廊白'])
    q=Shape()
    h.exit_sign(q,p,0.,.016,2.785)
    h.append(g,transform(q,place(W/2,y,0.,pi)))
    q=Shape()
    glass_pair(q,p,b-a)
    h.append(g,transform(q,place(W/2,y,0.)))
    # Floor springs and the stone apron at the threshold.
    cuboid(g,0.,y-.342,.0039,W,y-.264,.0059,p['侧麻'])
    g.box(W-.012,1.296,1.847,.024,.324,.153,p['牙白'])
    n.add(st,NAME1,'北端双扇玻门及上亮',g,1)
    n.light(st,'一层端门天光',(W/2,y-.031,1.482),1.266,1.95,67.,1,
            (.909,.942,1.),(0.,-1.,-.243))

    g=Shape()
    y=END2
    w=b-a
    cuboid(g,a,y,-.013,b,y+.129,.962,p['廊白'])
    cuboid(g,a,y,2.291,b,y+.129,2.589,p['廊白'])
    cuboid(g,a,y,2.802,b,y+.129,H,p['顶面'])
    for l,r in ((0.,a),(b,W)):
        cuboid(g,l,y,-.015,r,y+.149,H,p['廊白'])
    cuboid(g,a,y-.018,0.,b,y,.145,p['墨石'])
    for i in range(3):
        for j in range(10):
            g.box(a+w*(j+.5)/10,y-.007,.149+(i+.5)*.269,w/10-.002,.014,.267,p['廊砖'])
    g.box(W/2,y-.016,.969,w,.144,.031,p['铝白'])
    for l,r in ((.986,2.291),(2.589,2.802)):
        g.box(W/2,y+.059,(l+r)/2,w,.011,r-l,p['玻璃'])
        for u in (a+.023,b-.023):
            g.box(u,y+.034,(l+r)/2,.046,.082,r-l,p['铝白'])
            g.box(u,y-.008,(l+r)/2,.011,.007,r-l,p['釉白'])
        for t in (l+.023,r-.023):
            g.box(W/2,y+.034,t,w-.092,.082,.046,p['铝白'])
    for i,u in enumerate((.164,.503,.603)):
        x=a+w*u
        g.box(x,y+.013,1.634,.048,.052,1.234,p['铝白'])
        g.box(x-.029,y+.008,1.632,.011,.027,1.221,p['扣灰'])
        if i:
            g.box(x,y-.024,1.57,.027,.022,.086,p['拉丝'])
    n.add(st,NAME2,'二层北窗',g,2)
    q=Shape()
    h.append(q,transform(north.drinking_fountain(p),place(1.357,.951,0.)))
    for s in (.369,.739):
        h.append(q,transform(north.safety_box(p),place(.285,s,0.,pi/2)))
    n.add(st,NAME2,'窗端饮水机与双红箱',q,2)
    q=Shape()
    n.vine(q,p,.365,1.202,.004,1.513,1262)
    n.add(st,NAME2,'窗脚青花盆和攀援叶',q,2)
    n.light(st,'二层末窗漫射',(W/2,y-.025,1.745),1.38,1.251,38.,2,
            (.839,.917,1.),(0.,-1.,-.206))


def install(st,p,n):
    for level in (1,2):
        passage(st,n,p,level)
    ends(st,n,p)
