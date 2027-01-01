# SPDX-License-Identifier: GPL-3.0-or-later
"""Lower B wing. The book desk, pass-through and screen are modelled from reverse views."""
from math import sin
from kit import Shape
from survey_parts import cuboid,section
from international_parts import E,frame
from ib_parts import Face, B, HALL, lum, finish, ceiling, wall, opening, floor, text, number
from ib_fan import interior,footprint
from ib_teaching import N0,N1,S1
L,R=HALL
z=B[0]
Z=3.037
GROUP='B010·图书馆'
SOUTH='下层·教学与前廊'


def chinese(g,f,u,d,h,sz,m,entrance=False):
    """Line work of the small return label. No reliance on an installed CJK font."""
    strokes=(
        (((1,1),(2.65,2.53)),((.7,4.1),(2.4,4.1),(2.21,7.7)),
         ((.65,8.78),(2.27,7.418),(3.68,8.44),(5.48,8.78),(9.63,8.78)),
         ((3.35,1.43),(9.15,1.43)),((7.14,1.4),(5.81,3.64),(4.39,5.19),(3.12,6.04)),
         ((6.26,3.14),(6.26,7.84)),((7.11,4.23),(9.28,6.22))),
        (((1.98,2.134),(6.48,2.134),(6.29,4.66)),((.811,4.66),(8.476,4.66),(8.191,7.92),
          (7.71,8.26),(6.517,7.958)),((4.,.33),(4.,9.413)),((7.54,1.122),(8.806,2.32))),
        (((2.81,.57),(2.09,3.32),(.559,5.46)),((2.291,2.574),(4.89,2.574),
          (4.032,5.37),(2.696,7.727),(.41,9.51)),((1.758,4.671),(3.243,7.04),(5.552,8.516),
          (9.723,8.631)),((6.39,.421),(6.39,7.627)),((6.563,3.916),(9.292,5.938))))
    if entrance:
        strokes=((((3.,.8),(4.66,1.82),(6.21,5.65),(7.87,7.79),(9.28,9.04)),
                  ((4.78,2.35),(3.93,5.33),(2.361,7.64),(.65,9.016))),
                 (((1.14,1.33),(1.14,9.018)),((1.14,1.33),(8.71,1.33),(8.71,9.018)),
                  ((1.14,8.31),(8.71,8.31))),strokes[2])
    direction=-f.sign if f.ns else f.sign
    for i,char in enumerate(strokes):
        for seq in char:
            pts=[f.xyz(u+direction*(x-5+11*(i-1))*sz/10,d,h+(5-y)*sz/10) for x,y in seq]
            for p,q in zip(pts,pts[1:]):
                g.rod(p,q,.033*sz,m.foot if entrance else m.letter,6)


def shelves(g,m,f,a,z,cols=6,rows=4,w=.524,h=.445):
    for i in range(cols+1):
        f.box(g,a+i*w,.181,z+rows*h/2+.075,.033,.36,rows*h+.076,m.walnut)
    for j in range(rows+1):
        f.box(g,a+cols*w/2,.192,z+.048+j*h,cols*w+.042,.383,.031,m.oak)
    f.box(g,a+cols*w/2,.021,z+.069+rows*h/2,w*cols,.037,rows*h,m.walnut)
    for i in range(cols):
        if i%3!=0:
            f.box(g,a+(i+.5)*w,.37,z+h*.498+.059,w-.016,.022,h-.02,m.band)
            f.box(g,a+(i+.8)*w,.391,z+h*.623,.011,.018,.106,m.steel)


def meeting(k,m):
    # The hatch looks across the desk. The glass meeting room sits to its south-east,
    # with an unframed opening facing the approach and a return at the bamboo window.
    for f,a,b in ((Face('N',81.298),-174.208,-172.638),
                  (Face('N',81.298),-171.095,-169.349),
                  (Face('W',-174.208),76.921,81.298)):
        n=max(1,round((b-a)/1.72))
        frame(k,f,m,(a,b,z+.009,z+2.514),n,(),d=0.,metal=m.iron,
              glass=m.blackglass,rim=.019,depth=.029)
        f.box(k,(a+b)/2,.017,z+.985,b-a,.004,.181,m.frost)
        for j in range(n):
            u=a+(j+.5)*(b-a)/n
            text(k,f,'HIS',u,.021,z+.984,.269,.089,m.iron)
            for s in (-1,1):
                for t in range(3):
                    f.beam(k,(u-.213,.021,z+.937-.014*t),(u-.213+s*.055,.021,z+.987-.014*t),
                           .003,.013,m.iron)
    f=Face('N',81.298)
    for x in (-172.704,-171.036):
        for d in (-.072,.072):
            f.rod(k,(x,d,z+.742),(x,d,z+1.464),.011,m.steel)
            for h in (.771,1.422):
                f.rod(k,(x,0,z+h),(x,d,z+h),.012,m.steel)


def library(st,m):
    g,k,s=Shape(),Shape(),Shape()
    tone=finish('蓝灰胶地板',(.12,.215,.261),.464,detail=92)
    charcoal=finish('深灰方柱',(.073,.078,.077),.653)
    # South view through the two barred lights beneath the curved room.
    section(g,footprint(L-.11),z-.058,z,tone)
    interior(g,m,z,lower=True)
    floor(g,m,E+.126,85.565,L-.091,93.441,z,tone)
    wall(g,Face('E',E+.31),m,91.099,93.401,z,2.968)
    wall(g,Face('N',76.875),m,E+.157,L,z,2.91)
    ceiling(g,m,E+.225,76.923,L-.096,93.372,2.717,.582,'panel',5)
    # Fan undercroft. Follow the outside silhouette, avoiding ceiling spill into the alley.
    from ib_fan import CX,CY,point,sector
    sector(g,m.chalk,.0,.804,-3.789,-.266,2.731,2.789)
    for j in range(8):
        y=77.096+j*1.067
        x=CX-((10.48)**2-min(y-CY,0.)**2)**.5
        cuboid(g,x,y-.199,2.762,E+.296,min(y+.893,85.667),2.862,m.chalk)
    # Tile grid extends above the meeting room, but does not project past the arc.
    from international_curve import TIP
    x0,y0,_=point(TIP,0,0)
    ceiling(g,m,x0+.167,y0+.39,E+.223,85.596,2.714,.584,'panel',4)
    f=Face('N',y0+.313)
    wall(g,f,m,x0+.018,E+.18,z,2.921,[(x0+.451,E-.426,.93,2.68)],thick=.019)
    f.box(g,(x0+.451+E-.426)/2,.019,.938,E-.426-x0-.401,.066,.034,m.cream)
    for j in range(26):
        h=2.697-.022*j
        x=-169.658+.038*sin(j*.186)
        k.rod((x,78.565,h),(x,78.565,h-.02),.083,m.grey if j%2 else m.alloy,14)
    f=Face('E',L)
    a,b=87.095,89.468
    wall(g,f,m,76.97,93.267,z,Z,[(a,b,z-.007,z+2.336)])
    for u in (a,b):
        f.box(k,u,-.088,z+1.168,.083,.217,2.369,m.walnut)
    f.box(k,(a+b)/2,-.088,z+2.34,b-a+.084,.216,.092,m.walnut)
    for h,words in ((1.836,('HIS','LIBRARY','HOURS','7:30 AM - 4:30 PM')),
                    (1.344,('HIS','COMMUNITY','LIBRARY'))):
        u=b+.284
        f.box(k,u,.016,z+h,.399,.024,.309,m.navy)
        for j,line in enumerate(words):
            text(k,f,line,u,.029,z+h+.151-.3*(j+.5)/len(words),.377,.24/len(words),m.letter)
    number(k,f,'B010',b+.204,z+1.627,m.iron,.057,.059)
    # Entering from the green corridor, the nearest bookcase is on the left.
    # The broad opening after it leads to the glass doors and the columned reading room.
    from ib_library import THROAT
    shelves(k,m,Face('N',86.139),-170.256,z,6,4,.494,.457)
    shelves(k,m,Face('N',86.362),-178.428,z,4,4,.471,.447)
    wall(g,Face('N',86.139),m,-170.526,-167.239,z,2.737)
    g.box(-168.843,86.141,2.486,3.192,.303,.365,m.foot)
    for x,y in ((-167.188,85.672),(-174.826,81.857),(-166.842,81.047),(-162.573,85.782)):
        g.box(x,y,1.441,.376,.381,2.547,charcoal)
        g.box(x,y,z+.041,.417,.426,.082,m.foot)
        g.box(x,y,2.638,.514,.499,.182,m.grey)
    for x in (-175.88,-172.751):
        g.box(x,THROAT-.092,1.442,.331,.179,2.551,charcoal)
    # The opening to the bamboo room is distinct from the service window.
    f=Face('W',-169.349)
    light=(77.206,79.97,z+.956,z+2.153)
    wall(g,f,m,76.852,82.592,z,2.871,[light])
    frame(k,f,m,light,2,d=-.083,metal=m.green,glass=m.blackglass)
    # The low pillar in the return view has vertical impact strips at its front corners.
    for dx in (-.173,.173):
        g.box(-174.826+dx,81.659,z+.446,.039,.023,.873,m.border[1])
        g.box(-174.826+dx,81.664,z+.555,.039,.034,.018,m.band)
    for u in (-175.679,-172.956):
        g.box(u,THROAT-.186,z+.453,.036,.024,.881,m.oak)
    meeting(s,m)
    f=Face('N',82.454)
    o=opening(k,f,m,-163.606,z,1.099,2.115,0,'oak')
    wall(g,f,m,-166.949,L-.153,z,2.883,[o],m.white)
    # The original short-throw projector is suspended below the grid.
    for x in (-166.579,-166.41):
        g.rod((x,87.051,2.343),(x,87.051,2.719),.014,m.alloy)
    g.box(-166.489,87.051,2.333,.368,.294,.128,m.band)
    g.rod((-166.386,86.893,2.333),(-166.386,86.912,2.333),.039,m.black)
    for j in range(7):
        g.box(-166.663,86.953+j*.03,2.331,.036,.017,.061,m.iron)
    st.add(GROUP,'蓝灰地与柱网',g,note='入口、前台及玻璃间有来回镜头。后区进深及玻璃房与弧墙之间的具体分隔待复核。')
    obj=st.add(GROUP,'格柜与图书馆招牌',k)
    obj['版面']='B010 / HIS LIBRARY HOURS / 7:30 AM - 4:30 PM / HIS COMMUNITY LIBRARY'
    st.add(GROUP,'会议间横带与通高玻璃门',s)
    from ib_library import entrance,counter
    entrance(st,m,tone)
    counter(st,m)
    from ib_annex import install as annex
    annex(st,m,tone)
    # Low daylight bounce into the recessed courtyard. No change to scene 31's sun or sky.
    for j,(x,y) in enumerate(((-174.01,75.316),(-180.284,82.848),(-179.76,72.792))):
        lum(st,'竹院漫射%d'%j,(x,y,4.252),327,3.362,4.137,(.888,.955,1.))
    for j,(x,y) in enumerate(((-161.1,88.557),(-165.841,88.27),(-165.91,92.046),
                              (-165.91,84.336),(-171.375,80.601),(-175.29,82.624),
                              (-162.317,79.322),(-168.218,78.209))):
        lum(st,'图书馆%d'%j,(x,y,2.544),74 if j!=1 else 101,3.662,2.743)


def corridor(st,m):
    g,k=Shape(),Shape()
    # Seen from the passage and again on entering the room. The number sits
    # to the observer's right on the north face. One leaf swings into the room.
    f=Face('N',N0)
    h=opening(k,f,m,-161.3,z,1.133,2.162,0.,'timber',hinge=1,angle=82.)
    wall(g,f,m,E+.291,L,z,Z,[h])
    number(k,f,'B014',-162.119,z+1.601,m.foot,.062,.062)
    f.box(k,-161.3,-.071,z+.003,1.069,.238,.009,m.foot)
    floor(g,m,E+.133,93.457,L-.087,N0-.13,z,m.rubber)
    ceiling(g,m,E+.245,93.464,L-.134,N0-.166,2.846,.604,'panel')
    wall(g,Face('N',93.393),m,E+.201,L,z,Z)
    f=Face('E',L)
    wall(g,f,m,93.266,N0,z,Z)
    floor(g,m,-170.429,N0,-164.803,100.638,z,m.border[0])
    g.box(-164.905,99.804,1.593,.246,1.866,2.856,m.white)
    # Borrowed light under the main stair, with a pair of timber swing leaves at the hall.
    f=Face('N',93.119)
    hole=opening(k,f,m,(L+R)/2,z,2.367,2.187,.324,'library',leaves=2,angle=86)
    wall(g,f,m,L,R,z,Z,[hole])
    f=Face('W',R)
    # Keep the lateral green exit in sight from the desk.
    wall(g,f,m,89.704,92.487,z,Z)
    # Two transverse openings preserve the line to the folded glass-block wall and bamboo exit.
    f=Face('E',L)
    u=71.925
    o=opening(k,f,m,u,z,1.614,2.17,.0,'green',leaves=2,angle=89.)
    wall(g,f,m,69.21,76.968,z,Z,[o])
    floor(g,m,E+.026,69.351,L-.117,76.831,z,m.matblue)
    ceiling(g,m,E+.046,69.363,L-.119,76.899,2.758,.611,'none')
    wall(g,Face('N',69.357),m,E+.083,L,z,Z,[(-170.278,-168.223,z-.008,2.609)])
    # Paired narrow rooms on the south side, beside a clear passage to the five-light room.
    for j in range(2):
        x=-174.827+j*2.218
        f=Face('N',66.996)
        o=opening(k,f,m,x+.882,z,.989,2.119,.0,'oak')
        wall(g,f,m,x,x+2.218,z,2.745,[o])
        wall(g,Face('W',x+2.147),m,61.336,66.899,z,2.759)
        for v in range(2):
            g.box(x+.618+v*.927,61.432,1.624,.826,.088,1.331,m.shadow)
        g.box(x+2.108,63.236,1.649,.071,1.046,1.329,m.shadow)
        lum(st,'小隔间%d'%j,(x+1.069,64.132,2.472),14,1.331,2.197)
    f=Face('E',L)
    o=opening(k,f,m,68.088,z,1.633,2.148,.0,'dark',leaves=2)
    wall(g,f,m,S1,69.336,z,Z,[o])
    wall(g,Face('N',S1+.139),m,E+.286,L-.109,z,Z)
    floor(g,m,E+.207,S1+.011,L-.138,69.36,z,m.rubber)
    ceiling(g,m,E+.226,S1+.061,L-.159,69.381,2.675,.604,'panel')
    floor(g,m,L,S1,R,S1+.09,z+.005,m.foot)
    for i in range(11):
        g.box(-161.164,64.295+i*.172,1.424,.047,.108,2.373,m.oak)
    for x in (-164.384,-167.326):
        wall(g,Face('E',x),m,S1,66.909,z,2.844)
    wall(g,Face('N',66.938),m,-170.341,L-.132,z,2.786,
         [(-168.565,-167.602,z-.007,2.321),(-165.776,-164.791,z-.007,2.321)])
    ceiling(g,m,-164.866,N0,L,N1,2.905,lamps='none')
    for a in (-164.118,-161.306):
        g.box(a,100.348,2.794,.212,2.769,.266,m.white)
    st.add(SOUTH,'下层木门横廊与吸音板',g,note='B014、B010、玻璃砖到南端横廊的顺序有连续影像。支路进深和相邻教室门距待量。')
    st.add(SOUTH,'B014与通向竹庭的绿门',k)
    for n,(x,y) in enumerate(((-162.187,96.462),(-167.071,95.655),(-166.861,72.772),
                                 (-162.57,73.717),(-164.276,66.922),(-162.472,102.63))):
        lum(st,'下层%d'%n,(x,y,2.538),58,3.2,3.02)


def slit_room(st,m):
    g,h=Shape(),Shape()
    # The same little barred light seen from the room and the curved steps sets the far end.
    a,b=-182.098,-174.832
    floor(g,m,a,61.25,b,67.911,z,m.rubber)
    floor(g,m,-179.475,67.909,b,69.248,z,m.rubber)
    floor(g,m,b,61.271,E+.208,69.246,z,m.ash)
    wall(g,Face('N',61.367),m,a,E+.236,z,2.798)
    wall(g,Face('E',a),m,61.314,67.895,z,2.789)
    door=opening(h,Face('E',b),m,68.123,z,1.792,2.218,.0,'dark',leaves=2,angle=-85)
    wall(g,Face('E',b),m,61.322,69.236,z,2.764,[door])
    ceiling(g,m,b,66.993,E+.27,69.246,2.688,.588,'none')
    for x in (a+2.31,a+4.82):
        g.box(x,64.606,2.674,.261,6.633,.233,m.white)
    for y in (62.604,65.729):
        g.box(-178.459,y,2.543,7.211,.268,.263,m.white)
        g.rod((-181.958,y-.22,2.621),(-174.97,y-.22,2.621),.032,m.steel)
        for x in (-180.371,-176.694):
            g.box(x,y,2.394,1.208,.209,.064,m.band)
            for r in (-.054,.054):
                g.rod((x-.566,y+r,2.358),(x+.566,y+r,2.358),.022,m.china)
    for u in (-180.279,-176.459):
        g.box(u,61.535,1.426,.243,.337,2.568,m.white)
    for x in (-173.062,-170.833):
        g.box(x,67.006,1.474,.756,.024,2.534,m.birch)
        for v in range(15):
            g.box(x-.349+.05*v,67.023,1.472,.008,.01,2.534,m.oak)
    for x in (-182.03,):
        g.box(x,64.266,.49,.073,.197,.115,m.band)
    for j,(x,y) in enumerate(((-180.075,65.228),(-176.452,65.276),(-172.503,68.259),
                             (-168.309,68.28),(-160.893,68.126))):
        lum(st,'窄窗%d'%j,(x,y,2.254 if j<2 else 2.54),44 if j<2 else 26,2.635,2.343)
    st.add(SOUTH,'五联窄窗室与玻砖支廊',g,note='玻璃砖、五扇长条窗、高窗及单扇院门可从竹院弧梯反向核对。回廊与室内隔墙进深推定。')
    st.add(SOUTH,'窄窗室双扇木门',h)


def install(st,m):
    slit_room(st,m)
    library(st,m)
    corridor(st,m)



def dim_threshold(st,m,g,k):
    """Only the frame, opposing wall and short return can be located. The dark hall is independent."""
    from ib_teaching import S0
    u=-157.433
    f=Face('N',S0)
    rec=opening(k,f,m,u,z,1.643,2.204,.0,'dark',leaves=2,angle=94.)
    wall(g,f,m,L,-155.821,z,Z,[rec])
    f.box(k,u-1.079,.011,z+.451,.413,.023,.769,m.alloy)
    for i in range(22):
        f.box(k,u-1.079,.026,z+.123+.031*i,.362,.017,.012,m.iron)
    f.box(k,u,.039,z+2.221,1.727,.102,.054,m.walnut)
    # The passage turns towards a dark area. End the pocket at the last visible beam.
    pocket=Shape()
    x0,x1,y=-159.509,-156.09,55.866
    floor(pocket,m,x0,y,x1,S0,z,m.ash)
    wall(pocket,Face('N',y),m,x0,x1,z,2.815,(),m.chalk)
    wall(pocket,Face('W',x1),m,y,S0-.128,z,2.816)
    wall(pocket,Face('E',x0),m,y,S0-.128,z,2.811,(),m.shadow,paint=False,foot=False)
    pocket.box((x0+x1)*.5,56.798,2.641,x1-x0,.327,.317,m.chalk)
    pocket.rod((-157.293,56.916,2.31),(-157.293,56.916,2.58),.01,m.iron)
    st.add(SOUTH,'暗门可见范围',pocket,note='南横廊能看到门洞和门后一道低梁。暗部之后缺少共同地标，到此停止，不连接独立暗厅。')
