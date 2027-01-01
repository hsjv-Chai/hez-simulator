# SPDX-License-Identifier: GPL-3.0-or-later
"""B wing. Four occupied levels, two cross halls and the spine facing the bamboo well."""
from kit import Shape
from survey_parts import cuboid
from international_parts import E
from ib_parts import (B, BR, HALL, Face, opening,inside_window,wall,floor,runner,ceiling,
                      sink,lum,finish,panel,text,number,plaque)
from ib_bridge import grade
from ib_stairs import iron

L,R=HALL
S0,S1=59.37,62.115
N0,N1=98.934,101.772
CROSS=((S0,S1),(N0,N1))
ZTOP=(3.046,6.918,10.841,14.291)
FACADE='横廊·教室与梯厅'
WEST='竹院侧·教室内廊'
TAGS=('下层','一层','二层','三层')


def floorplate(st,m,i):
    """Use rectangular strips to leave both stairwells, the court and the link thresholds open."""
    z=B[i]
    g,k=Shape(),Shape()
    # Footprints stop at the glass and at the folded stairs. No continuous slab through a flight.
    strips=[(-156.011,50.313,-142.824,56.188),(-164.232,56.188,-141.267,62.961),
            (-170.577,60.387,-164.232,62.961),
            (-170.577,62.961,-147.656,68.389),
            (-170.577,68.389,-156.009,92.613),
            (-156.031,78.059,-154.615,81.797),(-170.577,92.613,-147.72,98.17),
            (-170.577,98.17,-141.262,100.697),
            (-164.841,100.697,-141.262,105.092),(-164.841,105.092,-142.836,105.329),
            (-158.893,105.329,-142.836,110.729)]
    if i==0:
        strips.extend(((-147.656,62.961,-142.917,68.352),(-147.72,92.784,-141.719,98.17),
                       (-154.615,78.128,-149.442,81.729)))
    for x,y,X,Y in strips:
        if i and x< -158 and y==105.329:
            x=-155.969
        if not i and X>-142:
            X=-144.069
        cuboid(g,x,y,z-.158 if i else .074,X,Y,z-.014,m.chalk)
    if i:
        # Sloped short adapter under the door, never a vertical 15 cm lip in the walk.
        tip=107.958 if i==3 else 110.87
        grade(g,-158.926,105.292,-155.94,tip,z,BR[i] if i!=3 else z,m.speck,.199)
        if i!=3:
            for x in (L-.04,R-.207):
                grade(k,x,105.329,x+.204,tip,z+.002,BR[i]+.002,m.border[i],.006)
            ceiling(g,m,L-.023,105.324,R+.026,110.87,(6.47,10.246)[i-1])
        else:
            ceiling(g,m,L-.027,105.324,R+.026,107.948,14.171)
    else:
        floor(g,m,L,105.324,R,110.763,z,m.speck)
        ceiling(g,m,L,105.324,R,110.623,2.816)
    # Seamless junctions between cross halls and the main terrazzo spine.
    for j,(a,b) in enumerate(CROSS):
        x=(-164.118 if i else -158.846) if not j else -164.801
        X=-141.329 if i else -144.126
        runner(k,m,x,a,X,b,z,i,along_y=False)
        if not i:
            for v in range(6):
                u=x+1.117+v*3.314
                g.box(u,(a+b)/2,2.906,.228,b-a,.321,m.white)
                g.box(u-.656,(a+b)/2,2.924,1.236,.116,.105,m.band)
                g.box(u-.656,(a+b)/2,2.863,1.181,.077,.032,m.lamp)
            for v in (.283,.402):
                g.rod((x,a+v,2.692),(X,a+v,2.692),.022,m.band)
        else:
            ceiling(g,m,x,a,X,b,z+2.941)
        for n,u in enumerate((x+3.,-154.71,-148.225)):
            lum(st,TAGS[i]+'横廊%d%d'%(j,n),(u,(a+b)/2,z+2.492),51,4.11,1.878)
    runner(k,m,L,S1,R,N0,z,i)
    floor(g,m,L,N1,R,105.314,z,m.speck)
    if i:
        ceiling(g,m,L,S1,R,N0,z+2.945)
        ceiling(g,m,-164.663,N1,R,105.312,z+2.939)
    else:
        g.box((L+R)/2,80.024,2.877,R-L,26.09,.097,m.birch)
        for j in range(25):
            g.box((L+R)/2,67.211+j*1.033,2.828,R-L,.006,.005,m.oak)
        for lo,hi in ((S1,66.977),(93.061,N0)):
            g.box((L+R)*.5,(lo+hi)/2,2.877,R-L,hi-lo,.097,m.band)
            for u in (lo+1.236,hi-1.439):
                g.rod(((L+R)*.5,u,2.765),((L+R)*.5,u,2.837),.085,m.lamp,16)
        for j in range(11):
            for u in (L+.571,R-.57):
                g.rod((u,68.046+j*2.307,2.782),(u,68.046+j*2.307,2.841),.071,m.lamp,12)
    for j in range(7):
        lum(st,TAGS[i]+'主廊%d'%j,(-157.484,64.288+j*5.292,z+2.474),57 if i else 39,1.94,3.72)
    st.add('楼板·清除梯洞',TAGS[i]+'·分段板与吊顶',g)
    st.add('楼板·清除梯洞',TAGS[i]+'·水磨石分色带',k)


def landing(st,m,i):
    g,k=Shape(),Shape()
    z=B[i]
    Z=ZTOP[i]
    # Both end stairs, then the protruding centre stair with a daylight landing.
    for j,(a,b,x,X,y) in enumerate(((62.961,68.291,-147.656,-144.422,S1),
                                        (92.726,98.17,-147.72,-144.422,N0))):
        f=Face('W',x-.13)
        holes=[]
        if i==0:
            # The plaque and timber door are by the north flight.
            u=96.665 if j else 64.558
            if j:
                o=opening(k,Face('N',96.268),m,x+.983,z,1.013,2.023,0.,'dark',hinge=-1,angle=89)
                wall(g,Face('N',96.268),m,x,x+1.523,z,z+2.205,[o])
            else:
                holes.append(opening(k,f,m,u,z,.917,2.026,0.,'dark',hinge=-1,angle=0))
            if j:
                sign=Face('N',96.268)
                sign.box(k,x+.225,.025,z+1.582,.343,.036,.394,m.navy)
                for n,label in enumerate(('HIS','COMMUNITY','GARDEN')):
                    text(k,sign,label,x+.225,.044,z+1.69-n*.111,.312,.073,m.letter)
        # The outside of this wall carries the colour band, facing the stairs.
        wall(g,f,m,a,b,z,Z,holes,m.white,.126)
        floor(g,m,x,min(y,a if j==0 else b),X,max(y,a if j==0 else b),z,m.speck)
        side=Face('W',X+.017)
        # The side light reaches the half landing. Open this recess beyond the stairs.
        low,high=(94.883,98.836) if j else (62.234,66.182)
        wall(g,side,m,low,high,z,Z)
        if not i:
            f=Face('S' if not j else 'N',y)
            hole=opening(k,f,m,x+1.604,z,1.729,2.182,.282,'glass',leaves=2)
            wall(g,f,m,x,X,z,Z,[hole])
        else:
            # The glass room is beside the head of the stair, not on the opposite wall.
            f=Face('N' if j else 'S',y)
            A,D=(-144.226,-141.249)
            a0,b0=(96.383,N0-.112) if j else (S1+.112,64.942)
            floor(g,m,A,a0,D,b0,z,m.creamstone,.747)
            ceiling(g,m,A,a0,D,b0,z+2.922)
            opening(k,f,m,-142.592,z,1.601,2.134,.661,'glass',leaves=2)
            inside_window(k,f,m,-141.791,D,z,.074,2.792,1,False,6)
            if i==1 and j:
                wall(g,f,m,A,-143.39,z,Z,(),m.brick,.235)
                number(k,f,'B106',-143.621,z+1.639,m.silver,.074,.066)
                f.box(k,-143.63,.011,z+1.532,.349,.023,.028,m.alloy)
            else:
                inside_window(k,f,m,A,-143.39,z,.074,2.792,1,False,6)
            for side0 in (Face('W',D),):
                for n in range(6):
                    side0.box(k,(a0+b0)/2,.108,z+.193+n*.146,b0-a0,.032,.035,m.green)
        # The daylight slot above the side of the landing is not a walled-off room.
        wall(g,Face('S' if j else 'N',96.259 if j else 65.071),m,X,-142.832 if not j else -141.713,z,Z)
    floor(g,m,R,78.147,-154.615,81.689,z,m.speck)
    for a,b in ((74.407,77.774),(82.089,85.112)):
        iron(k,m,(-156.211,a,z),(-156.211,b,z),round((b-a)/.254))
    if not i:
        f=Face('W',R)
        o=opening(k,f,m,79.882,z,1.721,2.141,.494,'green',leaves=2)
        wall(g,f,m,78.149,81.682,z,Z,[o])
    st.add('楼梯·厅口',TAGS[i]+'·梯厅与侧墙',g)
    st.add('楼梯·厅口',TAGS[i]+'·花栏与门',k)


def classroom(g,k,m,f,a,b,z,Z,left=True,label='',backdoor=False,oak=False):
    """Interior face seen on both sides of the cut between the two classroom clips."""
    w=min(1.118,(b-a)*.19)
    lo=a+.367
    hi=b-.367
    x=lo+w/2 if left else hi-w/2
    holes=[opening(k,f,m,x,z,w,2.124,.519 if not oak else 0,'class' if not oak else 'oak',
                   hinge=1 if left else -1,label=label,sign=1 if left else -1)]
    if backdoor:
        holes.append(opening(k,f,m,hi-w/2 if left else lo+w/2,z,w,2.124,.519,
                             'class',hinge=-1 if left else 1))
    if not oak:
        u=lo+1.741 if left or backdoor else lo+.125
        v=hi-1.741 if not left or backdoor else hi-.125
        holes.append(inside_window(k,f,m,u,v,z,.896,2.653,max(2,round((v-u)/.969))))
    wall(g,f,m,a,b,z,Z,holes,m.brick if not oak else m.white)
    f.box(k,x,-.081,z+.004,w,.241,.012,m.foot)
    f.box(k,x+(.713 if left else -.713),-.183,z+1.249,.137,.031,.084,m.cream)
    if not oak:
        f.box(k,x,-.186,z+2.823,.282,.047,.129,m.band)
        for i in range(4):
            f.box(k,x,-.218,z+2.781+i*.025,.23,.017,.012,m.alloy)


def crossrooms(st,m,i):
    g,k,s=Shape(),Shape(),Shape()
    z,Z=B[i],ZTOP[i]
    base=i==0
    tile=m.rubber if base else m.creamstone
    # Far walls are the actual facades. Each row of four broad windows lights one room.
    for j,(f,x,X,y,Y) in enumerate((
        (Face('N',S0),-155.902,-142.91,50.438,S0-.171),
        (Face('S',N1),-155.999,-142.921,N1+.168,110.583))):
        hX=-144.286 if base else X
        classroom(g,k,m,f,x,hX,z,Z,True,backdoor=not base,oak=base)
        floor(g,m,x,y,hX,Y,z,tile,0 if base else .792)
        ceiling(g,m,x,y,hX,Y,z+(2.617 if base else 2.932),.601,'panel')
        if base:
            wall(g,Face('E',hX),m,y,Y,z,Z)
        else:
            # The long room continues to the side of a projecting glazed bay.
            a,b=(56.201,y+(Y-y)) if not j else (y,105.093)
            wall(g,Face('W',X),m,a,b,z,Z)
            p=Face('N' if not j else 'S',S0 if not j else N1)
            stop=-141.277
            start=X-.002
            width=1.104
            o=opening(k,p,m,(stop+start)/2,z,width,2.186,.55,'glass',angle=83)
            wall(g,p,m,start,stop,z,Z,[o],m.green)
            floor(g,m,start+.131,a,stop,b,z,m.speck)
            ceiling(g,m,start+.136,a,stop,b,z+2.872)
        for t in range(2):
            lum(st,TAGS[i]+'外排%d%d'%(j,t),(-152.84+5.26*t,(y+Y)/2,z+(2.508 if base else 2.792)),
                152 if base else 168,4.833,4.281)
    # Return rooms flank the two stairs. Give the ground classrooms timber reveals.
    for j,(f,a,b,x,X) in enumerate((
        (Face('S',S1),S1+.164,68.235,R,-147.804),
        (Face('N',N0),92.769,N0-.164,R,-147.861))):
        if base and j==0:
            o=opening(k,Face('W',R),m,66.807,z,1.063,2.092,0.,'timber',hinge=1,angle=87.)
            # Only three bare numerals are legible in this bay.
            number(k,Face('W',R),'004',67.573,z+1.612,m.foot,.054,.057)
            wall(g,Face('S',S1),m,x,X,z,Z)
        else:
            o=None
            classroom(g,k,m,f,x,X,z,Z,not j,oak=base)
        floor(g,m,x,a,X,b,z,tile,0 if base else .787)
        ceiling(g,m,x,a,X,b,z+(2.666 if base else 2.978),.606,'panel')
        wall(g,Face('W',R),m,a,b,z,Z,[o] if o else (),m.brick if i else m.white)
        lum(st,TAGS[i]+'内排%d'%j,((x+X)*.5,(a+b)*.5,z+2.548),142,4.209,3.782)
    # End wall towards the forecourt and the narrower west-facing end of the north hall.
    if i:
        f=Face('E',L)
        rect=opening(k,f,m,57.965,z,1.713,2.117,.594,'glass',leaves=2)
        wall(g,f,m,56.184,S0,z,Z,[rect],m.brick)
        floor(g,m,-164.095,56.224,L,S0,z,m.speck)
        floor(g,m,L,56.224,-155.841,S0,z,m.speck)
        floor(g,m,-170.465,60.431,-164.114,S1,z,m.speck)
        wall(g,Face('E',-164.107),m,60.24,S1,z,Z,(),m.brick)
        wall(g,Face('E',-155.959),m,56.13,S0,z,Z,(),m.white)
        if i>1:
            ceiling(g,m,-164.108,56.212,-155.966,S0,z+2.893)
    else:
        from ib_lower import dim_threshold
        dim_threshold(st,m,g,k)
        wall(g,Face('E',L),m,S0,S1,z,Z)
    # The west shoulder of the northern transverse corridor meets the court-facing return.
    floor(g,m,-164.801,N1,L,105.259,z,m.speck)
    if i:
        f=Face('E',L)
        rec=inside_window(k,f,m,102.04,104.984,z,.126,2.786,n=3,guard=6)
        hole=opening(k,f,m,100.748,z,1.624,2.129,.549,'glass',leaves=2,
                     sign=-1)
        wall(g,f,m,99.28,105.188,z,Z,[rec,hole],m.brick)
    wall(g,Face('W',R),m,N1,110.651,z,Z,(),m.brick if i else m.white)
    # Back of the end rooms and edge stile in the recess.
    wall(g,Face('W',-155.896),m,50.393,56.334,z,Z)
    for side,Y in ((-1,S0),(1,N1)):
        if i:
            f=Face('W',-141.365)
            for n in range(6):
                f.box(s,Y+side*1.684,.094,z+.149+.148*n,3.227,.033,.038,m.green)
    st.add(FACADE,TAGS[i]+'·两端教室与隔墙',g)
    st.add(FACADE,TAGS[i]+'·门上亮和磨砂下窗',k)
    if s.verts:
        st.add(FACADE,TAGS[i]+'·端厅绿色横栏',s)


def wash(st,m,i,j):
    """Two entrances flank the recessed long wash counter. Avoid duplicating unseen mirrors."""
    z,Z=B[i],ZTOP[i]
    a,b=(S1,68.167) if not j else (92.318,N0)
    g,k=Shape(),Shape()
    front=Face('E',L)
    end=L-1.133
    wc=Face('E',end)
    lo,hi=a+1.629,b-1.576
    slots=[(lo,hi,z-.006,z+2.622)]
    for n,x in enumerate((a+.831,b-.832)):
        slots.append((x-.478,x+.478,z-.006,z+2.22))
        for u in (x-.454,x+.454):
            front.box(k,u,-.085,z+1.088,.051,.204,2.176,m.door)
        front.box(k,x,-.085,z+2.193,.956,.204,.056,m.door)
        plaque(k,front,m,'RESTROOM',x+(1 if not n else -1)*.617,z+1.66,.23)
    wall(g,front,m,a,b,z,Z,slots)
    wall(g,wc,m,lo,hi,z,Z)
    sink(k,wc,m,lo+.017,hi-.017,z,4)
    for y in (lo,hi):
        wall(g,Face('N' if y==hi else 'S',y),m,end-.119,L,z,Z)
    floor(g,m,E+.182,a,L,b,z,m.creamstone,.414)
    ceiling(g,m,E+.252,a,L,b,z+2.793,.603,'panel')
    wall(g,Face('N',(a+b)*.5),m,E+.322,end-.156,z,Z)
    wall(g,Face('N',a+.097),m,E+.293,L,z,Z)
    wall(g,Face('S',b-.096),m,E+.292,L,z,Z)
    for u in (-169.062,-167.727,-166.392):
        for sign in (-1,1):
            y=(a+b)*.5+sign*.836
            g.box(u,y,z+1.002,.039,1.602,1.799,m.band)
            g.box(u+.635,y+sign*.792,z+1.,1.224,.031,1.79,m.chalk)
            g.box(u+.111,y+sign*.822,z+1.13,.039,.048,.138,m.iron)
            g.box(u,y+sign*.738,z+.09,.029,.042,.18,m.steel)
    for n,y in enumerate((a+.739,b-.739)):
        sink(k,Face('E',-164.71),m,y-.592,y+.592,z,1)
        g.box(-164.812,y,z+.948,.217,1.236,1.898,m.white)
    name=TAGS[i]+('南' if not j else '北')
    st.add('洗手区·凹口与长台',name+'·门洞与隔间',g,
           note='入口、通长镜和水槽见多段镜头，内部隔间数量和纵深按窗位示意。')
    st.add('洗手区·凹口与长台',name+'·盆镜与龙头',k)
    lum(st,name+'盥洗',(-159.31,(a+b)/2,z+2.491),36,.71,2.953)


def narrow_rooms(st,m,i):
    g,k=Shape(),Shape()
    z,Z=B[i],ZTOP[i]
    # Four repeating sets of six pairs of narrow sashes already measured on the west wall.
    for j in range(4):
        a=68.201+6*j
        b=a+6
        f=Face('E',L)
        if i==2 and j==1:
            rect=inside_window(k,f,m,a+.536,b-1.815,z,.082,2.716,4,False,6)
            o=opening(k,f,m,b-.917,z,1.068,2.154,.562,'glass',hinge=-1)
            wall(g,f,m,a,b,z,Z,[rect,o],m.brick)
        else:
            classroom(g,k,m,f,a,b,z,Z,j%2==0)
        floor(g,m,E+.232,a,L-.153,b,z,m.creamstone,.788)
        ceiling(g,m,E+.244,a,L-.154,b,z+2.908,.601,'panel',5)
        if j:
            wall(g,Face('N',a+.078),m,E+.258,L-.127,z,Z)
        f.box(g,a+.105,.051,z+1.467,.244,.136,2.939,m.brick)
        f.box(g,a+.105,.067,z+.06,.271,.154,.122,m.foot)
        for x in (-162.036,-167.821):
            lum(st,TAGS[i]+'窄窗%d·%d'%(j,int(-x)),(x,a+2.98,z+2.779),112,4.434,3.64)
    st.add(WEST,TAGS[i]+'·四间教室与格栅灯',g)
    st.add(WEST,TAGS[i]+'·灰蓝门和青框内窗',k)


def bookwall(g,m):
    # The recorded sign is the large gold book and HIS wordmark on blue-white mosaic.
    from random import Random
    f=Face('S',91.749)
    z=B[1]+1.662
    u=-166.523
    f.box(g,u,.025,z,4.314,.072,1.748,m.walnut)
    rng=Random(707)
    palette=[finish('马赛克'+str(j),(.226+.08*j,.238+.079*j,.292+.068*j),.341)
             for j in range(7)]
    for i in range(100):
        for j in range(39):
            f.box(g,u+(i-49.5)*.042,.067,z+(j-19)*.042,.041,.012,.041,rng.choice(palette))
    text(g,f,'HIS',u+.447,.102,z+.056,1.988,.766,m.gold)
    text(g,f,'HANGZHOU',u+.456,.101,z-.418,1.146,.109,m.gold)
    for sign in (-1,1):
        x=u-1.107
        for i in range(6):
            p=[(x+sign*(.04+.089*k),.111,z+.244+.151*(k/5)**.548-i*.117)for k in range(6)]
            for a,b in zip(p,p[1:]):
                f.beam(g,a,b,.033,.115 if not i else .083,m.gold)


def fan_access(st,m):
    z=B[1]
    Z=ZTOP[1]
    g,k,s=Shape(),Shape(),Shape()
    floor(g,m,E+.193,89.261,L,91.776,z,m.speck)
    ceiling(g,m,E+.218,89.255,L,91.778,z+2.938)
    wall(g,Face('S',91.749),m,E+.27,L,z,Z,(),m.brick)
    bookwall(s,m)
    f=Face('N',89.221)
    a,b=-169.946,-168.638
    holes=[opening(k,f,m,(a+b)/2,z,b-a,2.273,.0,'class',angle=83)]
    wall(g,f,m,E+.233,L,z,Z,holes,m.brick)
    floor(g,m,E+.235,85.618,L,89.192,z,m.rubber,.615)
    ceiling(g,m,E+.24,85.706,L,89.177,z+2.902,.6,'panel')
    sink(k,Face('E',E+.358),m,86.063,89.004,z,4)
    f=Face('E',L)
    rec=opening(k,f,m,86.689,z,1.053,2.146,.487,'class',hinge=-1)
    wall(g,f,m,85.672,89.288,z,Z,[rec],m.brick)
    wall(g,f,m,91.706,92.343,z,Z,(),m.brick)
    f=Face('N',85.643)
    door=opening(k,f,m,-168.831,z,1.201,2.231,0.,'white')
    wall(g,f,m,E+.238,-161.384,z,Z,[door])
    for j in range(2):
        k.box(-165.327+j*.277,87.38,z+.04+j*.041,.279,2.98,.08+j*.082,m.birch)
    wall(g,Face('W',-165.421),m,85.666,89.151,z,Z,
         [(86.057,88.859,z-.03,z+2.384)],m.white)
    # Red double leaves on the east side of the auditorium open into the main passage.
    f=Face('E',L)
    holes=[opening(k,f,m,79.709,z,1.922,2.32,0,'red',leaves=2,angle=0.)]
    wall(g,f,m,76.253,85.671,z,Z,holes,m.brick)
    floor(g,m,-162.61,76.415,L-.166,85.651,z,m.speck)
    ceiling(g,m,-162.583,76.33,L-.179,85.656,z+2.888)
    # Keep the exposed fire cabinet flush on the corridor side.
    panel(k,f,m,82.167,z+1.117,.582,.954,m.red,.066)
    for n in (76.955,84.474):
        f.box(k,n,.03,z+1.172,.086,.067,.119,m.band)
    st.add('阶梯厅·门厅', '一层侧廊与长槽前室',g)
    st.add('阶梯厅·门厅', '侧廊四龙头与红门',k)
    st.add('阶梯厅·门厅', '金色书页和拼片校标',s)
    lum(st,'书墙',(-166.659,90.18,z+2.695),95,3.643,1.273)
    lum(st,'厅前',(-167.308,87.244,z+2.619),106,4.337,2.054)


def front_room(st,m):
    z=B[1]
    Z=ZTOP[1]
    g,k=Shape(),Shape()
    f=Face('E',L)
    classroom(g,k,m,f,68.187,76.373,z,Z,False)
    floor(g,m,E+.228,68.188,L-.144,76.436,z,m.creamstone,.792)
    ceiling(g,m,E+.233,68.228,L-.125,76.363,z+2.925,.603,'panel')
    wall(g,Face('N',76.469),m,E+.232,L,z,Z,(),m.white)
    st.add(WEST,'一层·南侧窄窗教室',g)
    st.add(WEST,'一层·南侧亮窗',k)


VIEWS=[
    ('竹庭弧窗阶梯厅',(-164.045,81.025,4.857),(-174.968,81.474,4.738),19.47),
    ('B010图书馆',(-164.542,88.813,1.681),(-171.514,87.766,1.476),18.349),
    ('中梯与玻璃砖',(-157.837,77.411,4.967),(-155.966,81.337,4.941),17.06),
    ('三层教学长廊',(-157.253,68.657,12.749),(-157.524,79.466,12.606),17.491),
    ('亮窗教室',(-144.228,51.506,8.837),(-152.827,58.914,8.659),17.915),
    ('B106转角厅',(-146.502,100.698,4.901),(-142.831,98.713,4.743),16.572),
    ('南梯粉色带',(-145.818,62.307,8.826),(-145.758,67.578,9.452),17.222),
    ('画架与办公区',(-154.267,58.712,12.8),(-149.441,53.567,12.504),16.455),
    ('走廊洗手台',(-157.627,68.58,8.807),(-159.646,64.702,8.526),17.208),
    ('金色书页墙',(-161.286,89.692,4.947),(-167.934,91.04,4.856),18.338),
    ('木地板与灯架',(-164.526,78.118,5.134),(-173.854,82.746,4.626),16.512),
    ('下层花园梯口',(-146.073,98.715,1.753),(-146.21,95.723,1.624),17.09),
    ('下层玻璃隔间',(-171.348,84.945,1.676),(-172.553,79.266,1.386),17.019),
    ('竹庭侧下层支廊',(-160.782,75.312,1.756),(-165.29,70.463,1.561),17.23),
    ('竹庭侧竖窗',(-160.174,86.886,12.798),(-169.644,90.35,12.663),18.66),
    ('B014木门',(-160.245,101.176,1.633),(-161.429,98.781,1.479),22.93),
    ('还书处',(-167.577,88.183,1.666),(-174.22,87.808,1.413),18.23),
    ('图书馆入口',(-156.711,90.428,1.687),(-159.621,88.019,1.56),18.439),
    ('五联窄窗与院门',(-175.714,62.906,1.689),(-178.521,68.617,1.504),16.82),
    ('玻璃砖支廊',(-170.224,68.089,1.678),(-175.63,68.157,1.511),17.643),
    ('弧台与书架',(-179.941,88.251,1.678),(-171.904,87.971,1.403),19.051),
    ('004门口',(-158.364,68.516,1.664),(-155.688,66.796,1.591),21.25),
    ('南横廊尽端暗门',(-157.503,64.503,1.705),(-157.539,59.535,1.462),20.143),
    ('穿还书窗望北门',(-174.278,84.616,1.674),(-174.152,88.765,1.562),17.31),
    ('北阶下图书馆外门',(-173.219,96.929,1.705),(-174.938,92.357,1.407),21.228),
    ('从北门回看弧台',(-174.998,91.268,1.678),(-173.831,86.124,1.375),18.643),
    ('西侧书架与竹院横窗',(-179.668,90.043,1.676),(-179.032,85.89,1.466),17.823),
    ('活动隔断与西窗',(-182.76,88.876,1.689),(-187.91,90.07,1.396),17.411),
    ('竹旁工作间',(-184.669,84.976,1.648),(-181.653,83.361,1.529),18.633),
    ('双横窗木地板室',(-185.696,77.678,1.672),(-182.842,72.737,1.377),16.447),
]


def install(st,m):
    import ib_fan,ib_lower,ib_office
    for i in range(4):
        floorplate(st,m,i)
        landing(st,m,i)
        crossrooms(st,m,i)
        if i:
            wash(st,m,i,0)
            wash(st,m,i,1)
        if i>1:
            narrow_rooms(st,m,i)
    front_room(st,m)
    fan_access(st,m)
    ib_fan.install(st,m)
    ib_lower.install(st,m)
    ib_office.install(st,m)
