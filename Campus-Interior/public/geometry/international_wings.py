# SPDX-License-Identifier: GPL-3.0-or-later
"""The facing masonry elevations and two recessed lobbies around the bamboo court."""
from math import ceil, pi
from kit import Shape
from survey_parts import cuboid, section, place, transform
from international_parts import (Face, DECK, W, E, YARD, frame, partition, doors, shade, mat,
                                 gallery_wall)

WEST='西翼·内街'
EAST='东翼·内街'
LEVELS=(3.32,7.19,11.1)
ROOF=14.50
SOUTH=60.24
END=100.88
ENTRY=-164.31
ELBOW=-156.06


def split_lights(g,f,m,x,z,holes,*,amber=False,blind=False):
    """Deep separate upper and lower sashes. The horizontal gap is real brickwork."""
    for a,b in ((z+.185,z+.765),(z+.904,z+2.729)):
        rect=x-.249,x+.249,a,b
        holes.append(rect)
        frame(g,f,m,rect,1,d=-.155,rim=.028,depth=.056)
        if amber:
            fin=mat('竖窗黄铜内衬',(.447,.233,.071),.51,.13)
            f.slab(g,x+.158,x+.225,-.174,-.254,a+.02,b-.02,fin)
            if b-a>1.:
                for off in (.49,1.,1.511):
                    f.box(g,x,-.136,a+off,.452,.018,.014,m.iron)
        if blind:
            f.slab(g,x-.221,x+.221,-.278,-.31,b-(b-a)*blind,b,m.blind)
        if not amber and b-a<.8:
            for u in (-.16,-.08,0,.08,.16):
                f.box(g,x+u,-.088,(a+b)/2,.012,.018,b-a-.042,m.green)
        f.box(g,x,-.086,a+.003,.493,.202,.023,m.silver)


def pairs(g,f,m,x,z,holes,w=.801,off=.556):
    for side in (-1,1):
        a=x+off*side
        rect=(a-w/2,a+w/2,z+1.54,z+2.418)
        holes.append(rect)
        partition(g,f,m,rect,2,opaque=True)


def sill(g,f,m,x,X):
    for a,b in ((DECK,3.256),(3.256,3.309)):
        f.slab(g,x,X,.232 if a==DECK else .26,-.038,a,b,m.rise if a==DECK else m.step)


def book_band(g,f,m,start,end,d,z,count):
    """Frosted strip with reversed-out HIS initials, sized for the entrance glazing."""
    f.box(g,(start+end)*.5,d,z,end-start,.004,.155,m.fog)
    ink=mat('玻璃门标识',(.056,.127,.135),.46)
    for i in range(count):
        centre=start+(end-start)*(i+.5)/count
        # The small mark has two facing pages on the left and spaced capitals.
        for path in (((-8,2),(-6,1.6),(-5,.7),(-5,-2),(-6,-1.3),(-8,-1),(-8,2)),
                     ((-5,.7),(-4,1.6),(-2,2),(-2,-1),(-4,-1.3),(-5,-2)),
                     ((0,2),(0,-2)),((0,0),(2.2,0)),((2.2,2),(2.2,-2)),
                     ((4,2),(4,-2)),((8,1.6),(7.52,2),(6.38,2),(5.95,1.4),(5.95,.6),
                     (6.3,.21),(7.6,-.17),(8,-.58),(8,-1.56),(7.58,-2),(6.48,-2),(5.9,-1.57))):
            for (a,b),(c,e) in zip(path,path[1:]):
                scale=.013
                direction=-f.sign if f.ns else f.sign
                f.rod(g,(centre+a*scale*direction,d+.003,z+b*scale),
                      (centre+c*scale*direction,d+.003,z+e*scale),.0029,ink,5)


def west_lobby(st,m):
    g,s,k=Shape(),Shape(),Shape()
    f=Face('E',W)
    holes=[]
    for level,z in enumerate(LEVELS):
        for bay in range(3 if level else 1):
            for j,off in enumerate((0.,.677,1.5,2.177,3.,3.677)):
                split_lights(s,f,m,69.023+bay*6.+off,z,holes,amber=level==0,
                             blind=.69 if level and (bay+level+j//2)%4==0 else False)
    ent=(74.13,79.49,3.32,6.555)
    case=(80.174,82.684,3.32,6.249)
    service=(83.047,84.093,3.32,5.638)
    holes.extend([ent,case,service])
    gallery_wall(g,f,m,65.63,YARD,.063,ROOF,holes)
    sill(g,f,m,65.627,74.13)
    sill(g,f,m,85.503,YARD)
    # Continuous two-level stone doorstep.
    for depth,h,z in ((.761,3.185,DECK),(.418,3.32,3.185)):
        f.slab(g,74.1,85.511,depth,-.218,z,h-.037,m.rise)
        for i in range(12):
            f.slab(g,74.095+.951*i,75.044+.951*i,depth+.021,-.232,h-.037,h,m.step)
    a,b,z,Z=ent
    for left,right in ((a,76.989),(78.943,b)):
        frame(s,f,m,(left,right,z,Z),2 if left==a else 1,d=-.115,
              metal=m.alloy,glass=m.glass,rim=.036)
    frame(s,f,m,(76.989,78.943,5.562,Z),1,d=-.115,metal=m.alloy,glass=m.glass,rim=.046)
    doors(s,f,m,76.989,78.943,z,5.562,metal=m.alloy,style='plain',d=-.096)
    for a,b,n in ((74.222,76.94,6),(77.03,77.885,2),(78.047,78.907,2),(78.992,79.45,1)):
        book_band(k,f,m,a,b,-.068,4.322,n)
    for v in (77.847,78.085):
        f.rod(s,(v,.011,4.176),(v,.011,4.682),.019,m.bench,12)
    # Show only the immediate recess through the doors. No guessed room layout.
    f.slab(g,73.88,79.89,-4.29,-4.407,3.315,6.71,m.back)
    for v in (73.92,79.83):
        f.box(g,v,-2.293,4.941,.125,4.164,3.32,m.cream)
    f.slab(g,73.892,79.888,-.194,-4.309,6.547,6.66,m.cream)
    f.slab(g,74.487,79.13,-.174,-1.87,3.316,3.337,m.iron)
    # Display cabinet is set into a white surround. Reduced panels, no names or notices.
    a,b,z,Z=case
    f.slab(k,a,b,-.147,-.273,z,Z,m.cream)
    f.slab(k,a+.092,b-.092,-.064,-.146,4.241,5.526,m.alloy)
    f.slab(k,a+.133,b-.133,-.059,-.109,4.29,5.48,m.back)
    f.slab(k,a-.046,b+.046,.217,-.169,5.676,5.73,m.band)
    for j in range(6):
        x=a+.179+j*.351
        for t in range(2):
            u=4.364+.536*t
            f.slab(k,x,x+.333,-.049,-.058,u,u+.457,(m.cream,m.band,m.blind)[(j+t)%3])
            for row in range(6):
                f.box(k,x+.166,-.046,u+.133+.032*row,.253 if row%3 else .186,.002,.007,m.alloy)
    f.box(k,81.855,-.035,5.165,.453,.01,.455,m.lacquer)
    frame(k,f,m,(a+.111,b-.111,4.257,5.507),2,d=-.008,metal=m.alloy,glass=m.glass,rim=.03)
    doors(s,f,m,*service,n=1,metal=m.teal,style='solid')
    # Short return at the book tower and north end wall.
    f=Face('S',65.63)
    gallery_wall(g,f,m,-190.239,W-.28,.066,ROOF)
    sill(g,f,m,-190.239,W+.229)
    f=Face('N',YARD)
    holes=[]
    for level,z in enumerate(LEVELS):
        a,b=-190.449,-189.275
        rect=(a,b,z,z+3.166)
        holes.append(rect)
        f.slab(g,a,b,-.026,-.262,z,z+.937,m.cream)
        frame(s,f,m,(a,b,z+.937,z+3.166),1,(z+1.57,z+2.533))
        f.box(s,(a+b)/2,-.096,z+2.054,.055,.091,.934,m.green)
        rect=(-196.892,-196.049,z+.763,z+1.497)
        holes.append(rect)
        partition(s,f,m,rect,2,blind=.97)
    gallery_wall(g,f,m,-198.011,W-.282,.061,ROOF,holes)
    # The screened west elevation and its ground-floor recess are in international_west.
    cuboid(g,-190.302,65.63,14.451,W,67.386,14.814,m.brick)
    cuboid(g,-198.009,67.476,.053,W-.274,67.751,ROOF,m.brick)
    for h in (*LEVELS,14.471):
        cuboid(g,-197.977,67.487,h-.221,W-.113,YARD-.097,h-.003,m.back)
    for h in LEVELS[1:]:
        cuboid(g,W-2.356,65.694,h-.213,W-.103,67.577,h,m.back)
    for j in range(3):
        z=LEVELS[j]
        f=Face('E',W)
        f.slab(g,68.19,73.82,-1.456,-1.528,z,z+3.706,m.back)
        if j:
            f.slab(g,73.853,85.593,-2.851,-2.912,z,z+3.695,m.back)
    st.add(WEST,'西翼面砖与北转角',g)
    st.add(WEST,'高低分缝竖窗及银框门',s)
    st.add(WEST,'嵌墙展柜及门上磨砂带',k,
           note='柜内色块只表现纸张层次，未复刻个人信息和模糊文字。')


# The prior tower has the correct azimuth and a well resolved lantern and book relief.
# The sill and three sets of jambs give a common displacement along the diagonal wall.
TX,TY=-191.942,61.815
TOWER_SHIFT=(TX+192.45852,TY-61.23849,0.)


def front_tower(st,m):
    from math import sin,cos
    from gallery_cycads import turn
    basis=place(TX,TY,0,pi/4)
    g,s,h,b=Shape(),Shape(),Shape(),Shape()
    f=Face('S',0.)
    openings=[(-1.675,1.675,3.32,6.616)]
    for z in (7.05,10.986):
        rect=-1.506,1.506,z,z+3.238
        openings.append(rect)
        f.slab(g,-1.506,1.506,-.022,-.243,z,z+.768,m.cream)
        frame(s,f,m,(-1.506,1.506,z+.76,z+3.238),2,(z+1.988,),
              metal=m.green,glass=m.smoke,rim=.076)
        for v in (-.728,.728):
            f.box(s,v,-.095,z+2.009,.035,.043,2.384,m.green)
        for i in range(7):
            f.slab(s,-1.478,1.478,-.042,-.084,z+1.029+.297*i,z+1.058+.297*i,m.green)
        f.slab(g,-1.519,1.519,.079,-.229,z+.739,z+.797,m.band)
        f.slab(g,-1.604,1.604,-.512,-.602,z+.771,z+3.234,m.blind)
    # One common plane for portal, windows and the original sign. Shallow shoulder reveals.
    gallery_wall(g,f,m,-3.348,3.348,.06,14.728,openings)
    f.infill(g,-2.788,2.788,14.725,18.056,[],m.brick,.426)
    f.slab(g,-1.495,1.495,.016,-.096,14.719,15.246,m.cream)
    f.slab(g,-3.395,3.395,.06,-.333,14.653,14.753,m.buff)
    for sign in (-1,1):
        f.box(g,3.206*sign,.046,9.073,.251,.122,11.115,m.brick)
        f.box(g,1.987*sign,-.19,16.391,.087,.465,3.324,m.brick)
    # Mitred step borders, horizontal return at each cheek.
    for reach,width,top,base in ((1.139,2.11,3.185,DECK),(.757,3.39,3.32,DECK)):
        f.slab(h,-width,width,reach,-.239,base,top-.042,m.rise)
        n=ceil(width*1.95)
        for j in range(n):
            f.slab(h,-width+2*width*j/n,-width+2*width*(j+1)/n-.003,
                   reach+.015,-.238,top-.043,top,m.step)
    f.slab(h,-1.69,1.69,-.19,-3.38,3.17,3.316,m.ground)
    f.slab(h,-1.71,1.71,-2.918,-3.33,3.302,6.711,m.iron)
    for x in (-1.744,1.744):
        f.box(h,x,-1.503,4.976,.141,2.824,3.372,m.back)
    f.slab(h,-1.71,1.71,-.135,-3.331,6.563,6.704,m.cream)
    for a,bx in ((-1.675,-.91),(.91,1.675)):
        frame(s,f,m,(a,bx,3.324,5.506),1,(4.313,),d=-.179,metal=m.green)
    doors(s,f,m,-.91,.91,3.326,5.506,metal=m.green,d=-.177)
    frame(s,f,m,(-1.675,1.675,5.505,6.622),4,d=-.177,metal=m.green,glass=m.fog)
    f.slab(h,-1.672,1.672,-.265,-.286,5.528,6.595,m.blind)
    shade(h,m,f,-2.394,2.394,6.862,1.744,5)
    for sign in (-1,1):
        f.box(h,2.264*sign,.015,4.921,.443,.032,1.484,m.buff)
    # Dark ceramic holders and the characteristic leaning, closely clipped trunks.
    leaves=[mat('门前新梢'+str(i),v,.67) for i,v in enumerate(
            ((.063,.105,.023),(.135,.197,.032),(.177,.213,.041)))]
    bark=mat('棕榈叶基',(.101,.059,.029),.88,detail=21)
    for k in (-1,1):
        pot=Shape()
        turn(pot,[(.19,0),(.195,.043),(.256,.365),(.268,.385),(.267,.422),
                  (.239,.423),(.225,.37)],m.iron)
        pot.rod((0,0,.359),(0,0,.376),.23,m.earth,24)
        lean=-.259 if k==1 else .133
        top=1.976 if k==1 else 1.904
        pot.rod((0,0,.354),(lean,.016,top),.121,bark,13,.089)
        for j in range(103):
            z=.397+(top-.42)*j/103
            x=(z-.354)/(top-.354)*lean
            v=j*2.4
            head=(x+.133*cos(v),.133*sin(v),z+.095)
            pot.rod((x,.008,z),head,.056,bark,6,.013)
        for j in range(57):
            v=2.3999*j
            u=.125+.142*(j/56)
            z=top-.073+j*.006
            pot.rod((lean,.016,z-.147),(lean+cos(v)*u,sin(v)*u,z+.181-.09*(j%3)),
                    .028,leaves[j%3],5,.004)
        transform(pot,basis@place(k*3.004,-.401,3.32))
        st.add(WEST,'斜门盆栽'+('东' if k==1 else '西'),pot)
    for shape,label in ((g,'斜塔三层窗间砖墙与白板'),(s,'斜塔对开门和横格钢窗'),(h,'斜塔门阶与玻璃挑篷')):
        st.add(WEST,label,transform(shape,basis))
    # Close the backs of the faceted shaft without covering the glazed openings.
    for u,z,Z in ((3.348,.057,14.714),(2.788,14.714,18.02)):
        l=TX-u*.707107
        y=TY-u*.707107
        r=TX+u*.707107
        Y=TY+u*.707107
        section(b,[(-197.628,y),(l+.041,y),(l-.21,y+.301),
                   (-197.349,y+.301),(-197.349,67.319),(r-.283,67.319),
                   (r-.283,67.546),(-197.628,67.546)],z,Z,m.brick)
        # The lantern has a short return with a second window above the adjacent parapet.
        f=Face('E',r)
        slots=[]
        if z>14.:
            light=(64.325,66.883,15.407,17.354)
            slots.append(light)
            partition(b,f,m,light,3,(16.611,),opaque=True)
            f.slab(b,64.282,66.924,.038,-.152,15.369,15.437,m.band)
        f.infill(b,Y-.021,67.546,z,Z,slots,m.brick,.288)
        section(b,[(-197.573,y+.053),(l,y+.053),(r-.066,Y+.053),
                   (r-.066,67.492),(-197.573,67.492)],Z-.147,Z-.014,m.back)
    # Close the exposed shoulder where the tower steps back from the teaching wing.
    section(b,[(-190.12,63.656),(-189.543,64.193),(-189.543,65.671),
               (-190.122,65.671)],14.652,14.774,m.brick)
    section(b,[(-189.651,65.612),(W+.022,65.612),(W+.022,67.351),
               (W-.223,67.351),(W-.223,65.845),(-189.651,65.845)],14.414,14.827,m.brick)
    section(b,[(-189.653,65.59),(W+.059,65.59),(W+.059,67.346),
               (W-.229,67.346),(W-.229,65.849),(-189.653,65.849)],14.811,14.937,m.band)
    cuboid(b,W-.107,67.337,14.468,W+.016,YARD-.051,14.533,m.band)
    f=Face('E',-189.575)
    for h in (6.778,10.708):
        f.slab(b,64.129,65.715,.012,-.033,h,h+.203,m.buff)
    rainpipe(b,f,m,64.369,3.483,14.711)
    section(b,[(-197.62,59.425),(-194.31,59.425),(-189.595,64.18),
               (-189.595,67.54),(-197.62,67.54)],2.95,3.255,m.back)
    cuboid(b,-197.61,59.31,.02,-195.048,61.395,11.1,m.brick)
    cuboid(b,-199.304,58.892,.09,-197.591,61.385,11.061,m.brick)
    # Close the shallow wedge where the elevated paving meets the older street block.
    section(b,[(-197.58,59.44),(-197.58,57.718),(-196.277,57.718),
               (-194.719,56.169),(-194.719,60.303)],.019,3.052,m.dark)
    section(b,[(-197.604,59.451),(-197.604,57.701),(-196.277,57.701),
               (-194.709,56.155),(-194.709,60.299)],3.044,3.306,m.step)
    st.add(WEST,'斜向塔身两侧收口',b)


def rainpipe(g,f,m,u,z,Z):
    f.rod(g,(u,.116,z),(u,.116,Z),.051,m.band,12)
    for j in range(ceil((Z-z-.33)/1.61)):
        h=z+.298+j*1.61
        f.rod(g,(u,.116,h),(u,.116,h+.067),.059,m.alloy,12)
        f.box(g,u,.05,h+.029,.135,.109,.044,m.steel)


def brick_east(st,m):
    g,k,s,h=Shape(),Shape(),Shape(),Shape()
    f=Face('W',E)
    holes=[]
    for level,z in enumerate(LEVELS):
        pairs(k,f,m,65.892,z,holes)
        pairs(k,f,m,95.206,z,holes)
        for bay in range(4):
            if not level and bay>0:
                continue
            for j,off in enumerate((0.,.69,1.49,2.18,2.98,3.67)):
                split_lights(k,f,m,68.963+bay*6.+off,z,holes,blind=.86 if (bay+j+level)%5==1 else False)
    for a in (86.714,87.388,88.184,88.857):
        rec=a,a+.501,5.469,6.045
        holes.append(rec)
        partition(k,f,m,rec,1,opaque=True)
    # Upper door, white cast canopy and the recessed green entrance below.
    a,b=89.673,91.179
    holes.extend(((a,b,3.319,6.442),(93.78,96.912,.084,2.708)))
    gallery_wall(g,f,m,SOUTH,END,.034,ROOF,
                 holes+[(69.328,76.477,.02,2.753)])
    doors(k,f,m,a,b,3.319,5.417,style='clear')
    frame(k,f,m,(a,b,5.417,6.442),3,d=-.08)
    f.slab(g,85.22,93.027,1.468,-.093,6.809,7.54,m.band)
    for v in (.302,.725,1.148):
        f.box(g,89.1,v,6.805,7.57,.019,.011,m.silver)
    for v in (91.29,93.016,93.168):
        rainpipe(s,f,m,v,.109 if v>93 else 3.323,6.85 if v<92 else 14.869)
    f.slab(g,86.012,93.064,.493,-.292,3.232,3.315,m.step)
    f.slab(g,86.016,93.061,1.004,-.107,DECK,3.185,m.step)
    f.slab(g,86.016,93.061,.466,-.09,3.177,3.24,m.rise)
    f.slab(g,93.776,96.919,-.933,-1.207,.086,2.696,m.cream)
    f.slab(g,93.776,96.919,-.004,-1.127,.039,.17,m.ground)
    for v in (93.798,96.888):
        f.box(g,v,-.609,1.358,.062,.756,2.669,m.cream)
    f.slab(g,93.769,96.911,-.106,-.981,2.622,2.725,m.cream)
    doors(k,f,m,94.482,96.128,.172,2.374,d=-.857,style='panel')
    frame(k,f,m,(94.482,96.128,2.374,2.61),2,d=-.86)
    f.slab(k,94.559,96.054,-.906,-.948,.221,2.611,m.iron)
    f.slab(s,93.977,96.648,.168,-.089,2.706,2.818,m.iron)
    for j in range(9):
        f.box(s,97.024+.456*j,.088,.945,.449,.163,1.488,m.iron)
    # Return facing the approach. Two small windows per storey, not a curtain wall.
    f=Face('S',SOUTH)
    holes=[]
    for z in LEVELS:
        pairs(k,f,m,-168.077,z,holes,.762,.575)
    gallery_wall(g,f,m,E+.282,ENTRY,.054,ROOF,holes)
    sill(g,f,m,E-.229,ENTRY)
    sill(g,Face('W',E),m,SOUTH+.001,69.271)
    for z in (*LEVELS,14.493):
        cuboid(h,E+.102,SOUTH+.145,z-.189,ELBOW+.18,END-.149,z-.01,m.back)
    # Shadow returns keep windows looking into a building, not into the sky.
    cuboid(h,E+3.316,64.376,.091,E+3.569,END-.206,14.452,m.back)
    cuboid(h,E+.28,62.602,3.252,ENTRY,62.768,14.438,m.back)
    cuboid(h,E+.19,SOUTH+.063,14.463,ELBOW+.154,END,14.508,m.asphalt)
    for face,u,U in ((Face('W',E),SOUTH,END),(Face('S',SOUTH),E+.236,ENTRY)):
        coping(h,m,face,u,U)
    st.add(EAST,'东翼内墙与北端白挑檐',g)
    st.add(EAST,'东翼青绿竖窗与高低门',k)
    st.add(EAST,'双落水管与灰色下护板',s)
    st.add(EAST,'东翼层板及屋面收口',h)


def coping(g,m,f,a,b,bottom=14.464,cap=15.288):
    f.slab(g,a,b,.001,-.246,bottom,cap-.076,m.brick)
    f.slab(g,a-.034,b+.034,.053,-.269,cap-.088,cap,m.band)
    f.slab(g,a,b,.014,-.029,cap-.156,cap-.103,m.silver)


def glazed_bay(g,f,m,a,b,z,Z,cols,lower=False):
    transom=Z-.599
    frame(g,f,m,(a,b,z,Z),cols,rows=(z+1.041,transom) if lower else (transom,),
          d=-.052,glass=m.glass if lower else m.smoke,rim=.058)
    if lower:
        for j in range(1,5):
            f.box(g,(a+b)/2,-.127,z+j*.204,b-a-.105,.034,.031,m.green)
    else:
        f.slab(g,a+.035,b-.035,-.213,-.23,transom+.022,Z-.04,m.fog)
        f.box(g,(a+b)/2,-.361,z+1.02,b-a,.044,.055,m.steel)
        n=ceil((b-a)/.145)
        for j in range(n):
            f.box(g,a+(b-a)*(j+.5)/n,-.362,z+.513,.018,.022,1.022,m.steel)


def glass_entry(st,m):
    k,h,g,p=Shape(),Shape(),Shape(),Shape()
    mint=mat('淡青包板',(.208,.396,.338),.398,.19)
    F=55.96
    Z=6.263
    z=3.308
    for front,level,base in ((.799,3.186,DECK),(.442,z,3.184)):
        cuboid(g,ENTRY-front,F-front,base,ELBOW,SOUTH,level-.036,m.rise)
        # Mitred threshold courses. The main landing extends inside.
        section(g,[(ENTRY-front-.012,F-front-.012),(ENTRY,F),(ENTRY,SOUTH),
                   (ENTRY-front-.012,SOUTH)],level-.036,level,m.step)
        section(g,[(ENTRY-front-.012,F-front-.012),(ELBOW,F-front-.012),(ELBOW,F),
                   (ENTRY,F)],level-.036,level,m.step)
    f=Face('W',ENTRY)
    a,b=57.274,58.856
    for x,X in ((F,a),(b,SOUTH)):
        glazed_bay(k,f,m,x,X,z,Z,1,True)
    doors(k,f,m,a,b,z,5.468,metal=m.green,d=-.061,style='clear')
    frame(k,f,m,(a,b,5.468,Z),1,d=-.057,glass=m.glass)
    shade(h,m,f,F-.14,SOUTH-.035,6.894,1.617,5)
    south=Face('S',F)
    for face,A,B in ((f,F,SOUTH),(south,ENTRY,ELBOW)):
        face.slab(g,A,B,.039,-.216,Z-.002,Z+.387,mint)
        for i in range(1,round((B-A)/1.057)):
            face.box(g,A+i*(B-A)/round((B-A)/1.057),.041,Z+.191,.01,.009,.377,m.iron)
        face.slab(g,A,B,.079,-.341,Z+.378,7.862,m.cream)
        for zz,top in ((7.862,10.307),(11.789,14.222)):
            if face==f:
                glazed_bay(k,face,m,A,B,zz,top,4)
            else:
                glazed_bay(k,face,m,A,A+3.779,zz,top,4)
                glazed_bay(k,face,m,A+4.265,B,zz,top,4)
            face.slab(g,A,B,.076,-.268,top,zz+3.927 if zz<9 else 15.127,m.cream)
        face.slab(g,A-.068,B+.031,.113,-.307,15.112,15.206,m.band)
        if face==south:
            face.slab(g,A+3.779,A+4.265,.077,-.411,z,14.952,m.cream)
            face.slab(g,A+3.769,A+4.275,.088,-.423,z,z+.119,m.black)
            glazed_bay(k,face,m,A,A+3.778,z,Z,4,True)
            glazed_bay(k,face,m,A+4.265,B,z,Z,4,True)
    # Only the shallow visible part of the passage, with a dark threshold strip.
    cuboid(g,ENTRY,F,3.173,ELBOW+.517,SOUTH,z,m.paving[0])
    cuboid(g,ENTRY,F,z,ENTRY+.154,SOUTH,z+.009,m.iron)
    cuboid(g,ENTRY+.14,56.633,z,ENTRY+1.966,59.588,z+.014,m.asphalt)
    cuboid(g,ENTRY,SOUTH,3.302,ELBOW+.032,SOUTH+.266,14.414,m.brick)
    cuboid(g,ELBOW+.015,F,3.233,ELBOW+.211,SOUTH,14.416,m.back)
    # White coffer grid under internal soffit, visible through clear glazing.
    for i in range(14):
        for j in range(7):
            cuboid(p,ENTRY+i*.602,F+j*.612,6.268,ENTRY+i*.602+.594,
                   F+j*.612+.606,6.299,m.cream)
            if i%4==1 and j in (1,5):
                x,y=ENTRY+i*.602+.299,F+j*.612+.307
                p.rod((x,y,6.255),(x,y,6.276),.084,m.alloy,14)
                p.rod((x,y,6.253),(x,y,6.259),.064,m.band,14)
    for zz in (6.34,10.612,14.448):
        cuboid(p,ENTRY+.017,F+.029,zz-.055,ELBOW+.071,SOUTH+.166,zz+.16,m.back)
    cuboid(p,ENTRY+.009,F+.161,14.524,ELBOW+.092,SOUTH+.009,14.638,m.asphalt)
    st.add(EAST,'东门双阶与转角白框',g)
    st.add(EAST,'东门挑篷及五支撑',h)
    st.add(EAST,'东门双扇及三层转角玻璃',k)
    st.add(EAST,'东门内侧格顶与地垫',p)


def install(st,m):
    west_lobby(st,m)
    front_tower(st,m)
    brick_east(st,m)
    glass_entry(st,m)
