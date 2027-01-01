# SPDX-License-Identifier: GPL-3.0-or-later
"""B010 west return. The two entrances straddle the smile, with a loop through the folding room."""
from math import pi, sin, cos
from kit import Shape
from survey_parts import cuboid
from international_deck import LIB_END, N_EDGE, LIB_PORTAL
from international_parts import (Face, RAIL, YARD, W, NORTH, frame, pane, partition,
                                 BAMBOO_LIGHTS, BAMBOO_DOOR)
from ib_parts import B, floor, ceiling, lum, finish, wall, opening

GROUP='B010·西侧小室与竹院'
Z=B[0]
H=2.792
PIER=N_EDGE+.62
CORNER=W+.302
T=LIB_END+.047
WALL=RAIL-.213
SOUTH=68.065
DIV=88.225
WIN=(88.8605,91.5995,1.16,2.372)


def eye_wall(g,m,f):
    # The curved line drawing, including the two short hanging ends.
    u,v=88.052,1.694
    def path(coords,r=.009):
        for a,b in zip(coords,coords[1:]):
            f.rod(g,a,b,r,m.iron,8)
    for i in (-1,1):
        cx=u+i*.183
        path([(cx+.091*cos(t*pi/22),.011,v+.126*sin(t*pi/22)) for t in range(23)])
        f.rod(g,(cx+i*.091,.006,v-.016),(cx+i*.091,.021,v-.016),.028,m.black,14)
    def low(t):
        return v-.14-.166*sin(pi*t)
    def high(t):
        return v-.14-.028*sin(pi*t)
    for curve in (low,high):
        path([(u-.241+.482*t/23,.011,curve(t/23)) for t in range(24)])
    for j in range(1,7):
        t=j/7
        f.rod(g,(u-.241+.482*t,.011,low(t)),(u-.241+.482*t,.011,high(t)),.005,m.iron)


def lobby(g,k,m):
    # To the left of the last run of shelving the small barred light faces the bamboo.
    f=Face('S',YARD)
    rec=(-181.639,-179.231,1.075,2.09)
    f.infill(g,RAIL,-178.979,.09,H,[rec],m.brick,.236)
    partition(k,f,m,rec,4,(1.529,),grille=True)
    f=Face('N',YARD+.249)
    wall(g,f,m,RAIL,-177.501,Z,H,[rec],thick=.035)
    f.box(k,-180.435,.025,1.066,2.467,.116,.028,m.cream)
    # Soft roller blind in front of the window head.
    f.box(k,-180.435,.068,2.288,2.548,.074,.065,m.iron)
    f.box(k,-180.435,.095,2.185,2.53,.012,.211,m.blind)
    f.box(k,-180.435,.101,2.079,2.551,.018,.021,m.grey)
    f=Face('E',T)
    x=88.996
    rect=(89.803,91.306,Z+.963,Z+1.926)
    frame(k,f,m,rect,1,d=-.066,metal=m.band,glass=m.frost)
    o=opening(k,f,m,x,Z,1.096,2.161,0,'timber',hinge=-1,angle=86)
    gate=(86.339,87.466,Z-.012,2.435)
    wall(g,f,m,86.069,LIB_PORTAL+.067,Z,H,[rect,o,gate])
    # A vision panel on the open leaf and the second doorway bound the small return.
    for u in gate[:2]:
        f.box(k,u,-.082,1.314,.054,.211,2.287,m.walnut)
    f.box(k,86.902,-.082,2.422,1.18,.211,.063,m.walnut)
    eye_wall(k,m,f)
    # Shallow grille above the frosted internal light, visible on the way back.
    f.box(k,90.552,-.17,2.299,1.52,.034,.253,m.band)
    for j in range(21):
        f.box(k,89.852+.07*j,-.191,2.299,.022,.019,.194,m.grey)
    # Reveal to the west window already present in the street model. Do not double the glazing.
    f=Face('E',PIER+.029)
    wall(g,f,m,YARD,NORTH-.217,Z,H,[WIN],thick=.075)
    for u in WIN[:2]:
        f.box(g,u,-.463,1.768,.046,.474,1.236,m.cream)
    for h in (1.152,2.387):
        f.box(g,90.23,-.315,h,2.774,.672,.051,m.cream)
    f.box(k,90.23,.044,2.468,2.917,.101,.122,m.band)
    f.box(k,90.23,.059,2.413,2.875,.017,.09,m.blind)
    wall(g,Face('S',NORTH-.221),m,PIER,LIB_END+.12,Z,H,thick=.026)
    wall(g,Face('W',LIB_END),m,LIB_PORTAL-.025,NORTH-.217,Z,H,thick=.154)


def sliding(g,k,m,tone,finish_floor):
    # Double runners above and below the folding partition. Its leaves park to the north.
    seam=-184.74
    floor(g,m,PIER,DIV,LIB_END,NORTH-.209,Z,finish_floor)
    floor(g,m,PIER,YARD,LIB_END,DIV,Z,tone)
    ceiling(g,m,PIER,YARD,LIB_END,NORTH-.208,2.712,.592,'panel',5)
    for i in (-1,1):
        x=seam+.025*i
        g.box(x,90.57,2.548,.035,4.736,.027,m.iron)
        g.box(x,90.57,Z+.003,.023,4.734,.006,m.grey)
    g.box(seam,90.57,2.65,.266,4.741,.181,m.cream)
    for j in range(3):
        y=90.595+.931*j
        x=seam+.031*(j-1)
        g.box(x,y,1.343,.041,.915,2.294,m.birch if j==0 else m.band)
        for u in (y-.461,y+.461):
            k.box(x,u,1.356,.067,.036,2.351,m.wrought)
        for h in (.218,2.51):
            k.box(x,y,h,.072,.929,.061,m.wrought)
    for dx in (-1,1):
        k.rod((seam+.047*dx,90.264,1.03),(seam+.047*dx,90.264,1.227),.011,m.iron)
    # An internal semi-opaque screen runs along the short side, open at the far west end.
    f=Face('N',DIV)
    a,b=-186.355,T-.138
    wall(g,f,m,a,b,Z,H,[(a+.061,b-.078,1.021,2.427)],m.cream,thick=.118)
    frame(k,f,m,(a+.059,b-.078,1.021,2.427),3,(),d=-.052,metal=m.band,glass=m.blackglass)
    pane(k,f,a+.097,b-.11,1.047,1.565,-.047,m.frost)
    cuboid(g,PIER+.017,88.329,Z,-186.491,92.942,Z+.0027,tone)
    g.box(-185.725,90.464,2.608,.178,4.644,.202,m.cream)
    for x in (-186.189,-185.977):
        g.rod((x,92.805,.173),(x,92.805,2.733),.028,m.band)
    # Locate the gap in the double entry beside the lower glass screen.
    f=Face('N',86.191)
    specs=(-187.702,-186.325,Z-.008,2.337)
    side_gate=(-183.716,-182.537,Z-.01,2.324)
    wall(g,f,m,CORNER,WALL,Z,H,[specs,side_gate],thick=.128)
    for u in side_gate[:2]:
        f.box(k,u,-.058,1.257,.044,.172,2.162,m.grey)
    for u in specs[:2]:
        f.box(k,u,-.043,1.248,.052,.149,2.17,m.grey)
    f.box(k,-187.015,-.036,2.331,1.408,.153,.053,m.grey)
    f=Face('E',CORNER+.021)
    wall(g,f,m,SOUTH,86.138,Z,H,thick=.046)
    wall(g,Face('E',PIER+.011),m,85.985,86.192,Z,H,thick=.39)
    cuboid(g,CORNER,85.842,.121,PIER+.061,86.139,2.789,m.cream)
    for dy in (-1,1):
        f=Face('E',-186.233+dy*.037)
        f.rod(k,(86.548,.021,.934),(86.548,.021,1.596),.014,m.steel)
    f=Face('E',-186.233)
    frame(k,f,m,(86.24,DIV-.12,Z+.012,2.579),2,(),d=0.,metal=m.grey,glass=m.blackglass,rim=.022)
    pane(k,f,86.261,DIV-.145,Z+.067,1.471,.009,m.frost)


def panels(g,m):
    # The turn towards the door reveals a square post under the longitudinal downstand.
    x,y=-186.049,73.506
    g.box(x,(SOUTH+80.003)/2,2.596,.463,80.003-SOUTH,.238,m.cream)
    g.box(x,y,(Z+2.48)/2,.382,.415,2.48-Z,m.cream)
    g.box(x,y,Z+.047,.404,.438,.094,m.foot)
    for a in (-1,1):
        for b in (-1,1):
            g.box(x+a*.19,y+b*.189,Z+.556,.012,.045,1.094,m.oak)
            g.box(x+a*.17,y+b*.208,Z+.556,.045,.012,1.094,m.oak)
    for yc in (73.621,74.937):
        g.box(WALL-.044,yc,2.315,.038,1.259,.213,m.alloy)
        g.box(WALL-.064,yc,2.315,.006,1.203,.177,m.foot)
        for j in range(-3,4):
            g.box(WALL-.072,yc,2.315+j*.025,.021,1.197,.014,m.grey)
    # Two rooms open from the darker passage, with a low translucent band in the workroom.
    f=Face('W',WALL-.028)
    wall(g,f,m,SOUTH,YARD,Z,H,[*BAMBOO_LIGHTS,BAMBOO_DOOR],thick=.033)
    for a,b,z,h in BAMBOO_LIGHTS:
        f.box(g,(a+b)/2,-.084,z-.018,b-a+.039,.259,.038,m.cream)
        f.box(g,(a+b)/2,.066,h+.062,b-a+.164,.116,.081,m.band)
        f.box(g,(a+b)/2,.119,h+.017,b-a+.134,.012,.083,m.blind)
    wall(g,Face('N',SOUTH+.036),m,CORNER,WALL,Z,H,thick=.063)
    f=Face('S',80.003)
    hole=opening(g,f,m,-187.252,Z,1.534,2.157,.0,'timber',leaves=2,angle=(0,86))
    wall(g,f,m,CORNER,WALL,Z,H,[hole])
    f=Face('E',-186.29)
    hole=opening(g,f,m,83.571,Z,1.188,2.151,.0,'timber',hinge=-1,angle=-84)
    wall(g,f,m,82.642,86.176,Z,H,[hole])
    # A half-window to the small room on the side and the flexible trunking below its beam.
    f=Face('S',85.398)
    hole=(-185.943,-184.174,1.125,2.243)
    gate=(-183.614,-182.607,Z-.01,2.304)
    wall(g,f,m,-186.386,WALL,Z,H,[hole,gate],thick=.114)
    frame(g,f,m,hole,2,d=-.064,metal=m.band,glass=m.blackglass,rim=.031)
    pane(g,f,hole[0]+.031,hole[1]-.031,1.156,1.523,-.054,m.frost)
    f.box(g,-185.053,.029,1.109,1.873,.269,.053,m.cream)
    g.box(-184.637,85.311,2.559,3.447,.253,.294,m.cream)
    g.rod((-185.108,85.289,2.712),(-185.108,85.289,1.37),.062,m.grey,14)
    for i in range(27):
        h=1.375+i*.04
        g.rod((-185.108,85.289,h),(-185.108,85.289,h+.014),.066,m.band,14)
    # The narrow return at the glazed threshold is visible from both sides.
    wall(g,Face('S',82.363),m,-185.043,WALL,Z,H,thick=.113)
    f=Face('E',-185.139)
    for j in range(16):
        f.box(g,82.427+j*.05,.104,1.429,.044,.023,2.47,m.birch)
    f.box(g,82.81,.079,1.43,.816,.035,2.51,m.cream)
    # The red pot and wall sockets appear beside the right end of the unbarred window.
    g.rod((-182.343,83.127,1.082),(-182.343,83.127,1.165),.051,m.red,16,.071)
    g.rod((-182.343,83.127,1.166),(-182.343,83.127,1.173),.062,m.foot,16)
    for y in (82.758,82.846):
        g.box(-182.345,y,.581,.037,.083,.092,m.band)
        for dy in (-.014,.014):
            g.box(-182.365,y+dy,.582,.004,.005,.019,m.foot)


def install(st,m,tone):
    g,k,s=Shape(),Shape(),Shape()
    light=finish('西隔间·榉色胶地',(.51,.344,.23),.47,detail=47,vary=.042)
    timber=finish('竹院下层·拼木',(.351,.217,.132),.392,detail=16,vary=.189,stretch=(3.,.44,.615))
    lobby(g,k,m)
    sliding(g,k,m,tone,light)
    floor(s,m,CORNER,SOUTH,WALL,80.077,Z,timber)
    floor(s,m,CORNER,80.077,WALL,YARD,Z,tone)
    floor(s,m,CORNER,YARD,PIER,86.13,Z,tone)
    for j in range(29):
        x=CORNER+.033+.194*j
        s.box(x,74.068,Z+.00016,.0017,11.955,.00036,m.foot)
        for i in range(7):
            y=68.42+i*1.74+(j%3)*.574
            s.box(x+.096,y,Z+.00016,.191,.0014,.00036,m.foot)
    ceiling(s,m,CORNER,SOUTH,WALL,YARD,2.71,.586,'panel',5)
    panels(s,m)
    st.add(GROUP,'西横窗及双门折返',g,note='弧梯与竹林可从横窗辨认，向西木门和玻璃门经回程可互通。尺寸和隔墙为估计。')
    st.add(GROUP,'磨砂带与活动隔断',k)
    st.add(GROUP,'竹旁工作间及双横窗室',s,note='以工作间窗外竹林和梯板为锚。门距、支廊长度、双横窗间隔和方柱位置为估计。')
    for i,(x,y,w) in enumerate(((-183.27,90.24,42),(-186.313,90.448,21),(-184.773,87.143,23),
                                 (-187.151,84.641,20),(-184.417,83.648,33),(-184.773,78.729,23),
                                 (-187.103,81.118,16),(-184.696,75.66,29),(-184.738,73.649,23),
                                 (-185.156,70.603,24))):
        lum(st,'竹西%d'%i,(x,y,2.36),w,1.77,1.38)
