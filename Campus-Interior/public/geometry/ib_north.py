# SPDX-License-Identifier: GPL-3.0-or-later
"""Northern high wing and the two-storey return. A local datum is used only for the dark hall."""
from kit import Shape
from math import cos,sin,pi
from survey_parts import beam,ball,cuboid,section
from international_parts import frame
from ib_parts import (C,BR,LANDING,SOFFIT,Face,opening,inside_window,floor,wall,plaque,text,number,ceiling,
                      finish,runner,edge_trim,panel,lum,sink)
from international_link import LX,RX,B as FRONT
from international_north import EAST,WALL,JUT,PORCH,BASE,SETBACK,BAY
from ib_bridge import grade

W=-186.171
S,N=147.254,149.49
L,R=-158.774,-156.171
END=-152.035
ZTOP=(3.146,7.098,10.914,14.464,17.966)
NAMES=('下层','一层','二层','三层','屋面')
MAIN='北楼·楼板和楼梯平台'
REAR='背面·走廊两侧'
PLAY='矮翼·洗手与活动室'
GLASS='临场·玻璃角厅'


def plates(st,m,i):
    g,k=Shape(),Shape()
    z=C[i]
    # Structural slabs share only boundaries. Finish layers below are the walking surfaces.
    def slab(x,y,X,Y,top):
        cuboid(g,x,y,.14 if not i else top-.174,X,Y,top,m.chalk)
    if i<4:
        slab(W,140.721,L-.016,149.994,z-.027)
        slab(W,149.994,-156.106,154.301 if i else 152.176,z-.027)
        slab(L,145.399,END,149.994,z-.027)
        slab(-156.112,149.965,END,150.21,z-.026)
        if not i:
            slab(-156.114,150.21,END,156.342,z-.026)
            slab(L,140.803,END,145.396,z-.027)
            slab(W,152.146,BAY-.262,154.26,z-.026)
        elif i<=2:
            slab(-156.163,140.687,-154.236,145.422,z-.027)
        else:
            slab(-156.163,140.649,-154.174,145.411,z-.198)
        if not i:
            floor(g,m,-161.956,149.492,-156.118,152.414,z,m.speck)
            floor(g,m,-156.087,150.21,END,156.352,z,m.ash)
        floor(g,m,-156.177,N,END,150.21,z,m.speck)
        floor(g,m,-156.174,S,END,N,z,m.speck)
        west_end=(-178.432 if i==1 else -181.21) if i else -162.027
        runner(g,m,west_end,S,-156.178,N,z,i,.141,False)
        if i==1:
            floor(g,m,-181.24,S,west_end,N,z,m.creamstone,.767)
        if i:
            runner(g,m,L,LANDING[i] if i<3 else 145.427,R,S,z,i,.188 if i!=2 else .244)
            if i==3:
                ceiling(k,m,L,145.502,R,S,z+2.912)
            if i<3:
                f=Face('W',R)
                if i==2:
                    # Looking south toward the glazed crossing, there are two pairs
                    # of high lights on the left, facing the blue-grey door pair.
                    lights=[(a,a+.931,z+1.69,z+2.469) for a in (141.234,142.345,144.61,145.721)]
                    wall(k,f,m,140.681,S,z-.499,ZTOP[i],lights,m.white,.237,foot=False)
                    for rec in lights:
                        frame(k,f,m,rec,1,(),d=-.168,metal=m.green,glass=m.frost,rim=.039)
                    for a,b,v,V in ((FRONT,LANDING[2],BR[2],z),(LANDING[2],S,z,z)):
                        grade(k,R-.019,a,R+.006,b,v+.113,V+.113,m.foot,.114)
                    for u in (146.884,146.959):
                        f.rod(k,(u,.026,z+.054),(u,.026,z+2.901),.019,m.band,9)
                    f.box(k,146.921,.066,z+1.312,.278,.123,.137,m.red)
                    f.box(k,146.921,.138,z+1.312,.137,.024,.062,m.china)
                    lum(st,'桥侧高窗',(-155.471,142.319,z+2.792),68,1.258,2.214)
                else:
                    wall(k,f,m,140.681,141.327,z-.499,ZTOP[i],(),m.brick)
            else:
                floor(g,m,L,145.007,R,145.441,z,m.speck)
                for x in (-157.97,-156.87):
                    f=Face('S',N-.013)
                    f.box(k,x,.015,z+1.277,.423,.017,.028,m.alloy)
                    for j in range(4):
                        f.rod(k,(x-.155+.108*j,.023,z+1.269),(x-.155+.108*j,.088,z+1.342),.008,m.steel)
        else:
            floor(g,m,L,140.753,R,S,z,m.speck)
        if not i:
            ceiling(k,m,-162.216,S,END,N,z+2.632)
        else:
            ceiling(k,m,west_end,S,END,N,z+2.982)
            if i==1:
                ceiling(k,m,-181.252,S,west_end,N,z+2.892,.599,'panel')
        for j,x in enumerate((-178.143,-171.477,-165.133,-159.038,-153.34)):
            if not i and j<3:
                continue
            lum(st,NAMES[i]+'廊'+str(j),(x,148.423,z+(2.48 if not i else 2.749)),55,4.263,1.824)
        if i:
            lum(st,NAMES[i]+'连接厅',(-157.491,144.832,SOFFIT[i]-.171 if i<3 else z+2.662),67,1.77,3.39)
    else:
        # North stair penthouse. Low roof ends along the stairwell, never through the return flight.
        slab(-159.389,145.047,END,150.21,z-.029)
        slab(-159.39,150.21,-156.082,154.266,z-.029)
        floor(g,m,-159.431,145.03,END,150.21,z,m.speck)
        floor(g,m,-159.411,150.21,-156.062,154.266,z,m.speck)
    # Enclose the two straight returns. Continuously painted lower landing and skirting.
    f=Face('E',-156.058)
    wall(k,f,m,150.171,154.431,z,ZTOP[i]+.289)
    if i:
        k.box(-156.031,150.892,z+1.046,.037,1.383,.171,m.stairband[i-1])
        if i in (1,2):
            f=Face('E',-156.051)
            f.box(k,150.816,.046,z+1.675,.424,.074,.386,m.iron)
            for v in (150.701,150.75,150.799):
                f.rod(k,(v,.033,z+1.813),(v,.033,z+2.659),.013,m.band,8)
    st.add(MAIN,NAMES[i]+'·楼板绕梯洞',g)
    st.add(MAIN,NAMES[i]+'·梯墙和灯',k)


def envelope(st,m):
    g,k=Shape(),Shape()
    # Permanent inner linings follow the measured curtain wall and its stepped projection.
    # Close out the B--C bridge heads and high-wing roof without the former solid boxes.
    cuboid(g,-159.541,140.801,14.492,L+.012,145.038,14.688,m.asphalt)
    cuboid(g,-154.18,144.941,14.438,END,145.302,14.655,m.asphalt)
    cuboid(g,-159.482,144.988,17.916,END,154.376,18.089,m.chalk)
    # End the low wing at the south and east walls of the upper storey.
    # A rectangular sheet would slice through the bay beside the C2 bridge.
    for x,y,X,Y in ((-155.526,134.30,-142.084,145.161),(-151.874,145.161,-142.084,147.555)):
        cuboid(g,x,y,7.963,X,Y,8.137,m.chalk)
        cuboid(g,x,y,8.137,X,Y,8.298,m.asphalt)
    cuboid(g,-154.301,140.406,7.672,-154.026,145.052,11.419,m.brick)
    cuboid(g,R+.19,145.051,7.347,END,145.289,11.302,m.brick)
    # The small light to the right of the red trellis belongs to a set-back return.
    recess=Face('S',145.037)
    small=(-154.248,-153.648,13.407,13.924)
    wall(g,recess,m,R+.052,END,11.296,14.534,[small],m.brick,.245,foot=False)
    frame(g,recess,m,small,1,(),d=-.114,metal=m.green)
    recess.slab(g,small[0]-.028,small[1]+.028,.039,-.169,13.382,13.41,m.band)
    cuboid(g,END-.228,145.148,7.351,END+.221,147.582,18.076,m.brick)
    f=Face('S',145.031)
    high=(-156.453,-155.015,14.733,17.295)
    wall(g,f,m,-159.461,END+.226,14.544,18.03,[high],m.brick,.254)
    if not st.full:
        frame(k,f,m,high,2,(),d=.105,metal=m.green)
    roof(st,m)
    # Sides of the first two levels fall back to the lower wing. Remaining returns are closed.
    cuboid(g,-155.861,134.556,.177,-155.456,140.497,8.038,m.cream)
    st.add(MAIN,'楼梯顶屋与矮楼收口',g)
    if k.faces:
        st.add(MAIN,'屋顶高窗',k)


def north_rooms(st,m,i):
    g,k=Shape(),Shape()
    z,Z=C[i],ZTOP[i]
    mat=m.white
    f=Face('S',N)
    # The service rooms back on the north landing. Keep the upper partition clear
    # of the closely spaced pair on the east, beside the high stair.
    east_end=-160.699 if i==1 else -162.694
    for j,(x,X) in enumerate(((-181.206,-172.344),(-172.344,-165.172),(-165.172,east_end))):
        if i==1:
            continue
        end_room=i==3 and j==0
        hole=opening(k,f,m,-180.116 if end_room else X-1.101,z,1.048,2.124,
                     0. if end_room else .593,'vision' if end_room else 'class',hinge=1 if end_room else -1)
        wall(g,f,m,x,X,z,Z,[hole],mat)
        floor(g,m,x,N+.122,X,154.384,z,m.creamstone,.748)
        wall(g,Face('W',X-.09),m,N+.121,154.316,z,Z)
        ceiling(g,m,x,N+.129,X,154.376,z+2.907,.592,'panel')
        if j==1 and i==2:
            f.box(k,X-.281,.011,z+1.133,.083,.023,.088,m.cream)
        lum(st,NAMES[i]+'背室'+str(j),((x+X)/2,151.833,z+2.708),128,3.713,3.405)
    x=east_end
    if i==1:
        holes=[opening(k,f,m,-159.729,z,1.168,2.157,.0,'vision',hinge=1,angle=97),
               opening(k,f,m,-157.814,z,1.16,2.148,.531,'class',hinge=-1,angle=90)]
        number(k,f,'C103',-158.79,z+1.701,m.foot)
        for t in (1.602,1.228):
            f.box(k,-158.79,.012,z+t,.244,.02,.022,m.grey)
        f.box(k,-158.701,.046,z+.413,.18,.163,.826,m.ash)
        f.box(k,-159.729,.031,z+.008,1.047,.16,.012,m.creamstone)
        # The two doors open into a single wash-and-prep room. The side door is visible from the sink.
        sink(k,Face('S',154.164),m,-160.536,-158.605,z,3,False,mirror=False)
        k.box(-159.511,154.088,z+.861,1.972,.021,.624,m.creamstone)
        for j in range(10):
            k.box(-160.45+j*.207,154.071,z+.873,.004,.007,.589,m.silver)
        for j in range(2):
            k.box(-159.509,154.072,z+.761+.201*j,1.98,.005,.004,m.silver)
        for a in (-160.509,-160.443):
            k.rod((a,154.038,z+.046),(a,154.038,z+2.865),.024,m.alloy)
        counter(k,m,-158.593,153.972,-156.377,z)
        k.box(-156.621,152.646,z+.843,.619,2.084,.059,m.foot)
        k.box(-156.623,152.646,z+.428,.584,2.081,.78,m.cream)
        k.box(-156.499,152.717,z+1.982,.336,2.07,.778,m.china)
        f0=Face('E',x)
        door=opening(k,f0,m,151.211,z,1.163,2.114,.0,'entry',angle=93)
        wall(g,f0,m,N+.128,154.341,z,Z,[door])
        from ib_lower import chinese
        f0.box(k,152.117,.012,z+1.568,.301,.022,.19,m.china)
        text(k,f0,'ENTRANCE',152.117,.025,z+1.607,.253,.043,m.iron)
        chinese(k,f0,152.117,.027,z+1.527,.057,m,entrance=True)
        # Tiled nib between the two clerestory pairs. Keep the fronts of both basins accessible.
        k.box(-158.591,154.046,z+1.42,.156,.397,2.84,m.white)
        mirror_studio(st,m,z)
    else:
        holes=[opening(k,f,m,-158.882,z,1.027,2.147,.512,'class')] if i==2 else []
        if i==3:
            holes=[opening(k,f,m,-161.748,z,1.028,2.136,.519,'vision')]
    wall(g,f,m,x,-156.078,z,Z,holes)
    ceiling(g,m,x,N+.137,-156.12,154.297,z+2.87,.597,'panel')
    floor(g,m,x,N+.107,-156.082,154.331,z,m.creamstone,.485)
    lum(st,NAMES[i]+'操作间',(-158.657,151.992,z+2.524),69,2.743,3.372)
    st.add(REAR,NAMES[i]+'·北排与水槽间',g)
    st.add(REAR,NAMES[i]+'·灰蓝门和操作台',k)


def counter(g,m,x,y,X,z):
    n=max(3,round((X-x)/.54))
    w=(X-x)/n
    g.box((X+x)/2,y,z+.84,X-x,.683,.056,m.foot)
    g.box((X+x)/2,y+.28,z+1.153,X-x,.07,.602,m.silver)
    for i in range(n):
        u=x+(i+.5)*w
        g.box(u,y,z+.422,w-.013,.612,.768,m.band)
        for j in range(3):
            g.box(u,y-.314,z+.192+j*.251,w-.023,.028,.233,m.cream)
            g.box(u,y-.346,z+.251+j*.251,.143,.032,.012,m.steel)
        g.box(u,y+.124,z+1.992,w-.011,.357,.814,m.band)
        g.box(u,y-.063,z+1.993,w-.022,.031,.803,m.china)
        g.box(u-.104,y-.094,z+1.801,.016,.038,.167,m.steel)
    g.box(x+.475,y,z+.874,.583,.441,.022,m.steel)
    g.box(x+.475,y,z+.886,.496,.351,.021,m.iron)
    g.rod((x+.49,y+.25,z+.859),(x+.49,y+.25,z+1.17),.016,m.steel)
    g.rod((x+.49,y+.25,z+1.15),(x+.49,y+.065,z+1.15),.014,m.steel)


def curtain(g,m,x,X,y,z,h,pull):
    for i in range(6):
        w=(X-x)/6
        if i in pull:
            width=w*.196
        else:
            width=w*.995
        u=x+i*w
        g.box(u+width*.5,y,z+h-.017,width,.027,.103,m.band)
        vs=[]
        for j in range(18):
            Y=y+.033*sin(j*2.627)
            vs.extend(((u+width*j/17,Y,z+.049),(u+width*j/17,Y,z+h-.029)))
        g.solid(vs,[(j,j+2,j+3,j+1) for j in range(0,34,2)],m.blind,range(17))


def lounge(st,m,i):
    """White drum column and folding blinds at the three-sided bay. Keep the post clearance."""
    g,k,s=Shape(),Shape(),Shape()
    z,Z=C[i],ZTOP[i]
    left,right=-174.414,-168.831
    oak=finish('竖纹木吸音板',(.329,.106,.067),.38,detail=14,vary=.359,stretch=(3.,3.,.084))
    powder=m.apricot if i==1 else m.creamstone
    south=140.867
    f=Face('N',S)
    for a,b,t in ((-181.203,left,0),(left,right,1),(right,-163.151,2)):
        if t==1:
            # Door from the corridor, inner office with its own door opens onto this same bay.
            opening_rect=opening(k,f,m,a+(1.161 if i!=3 else 3.293),z,1.012,2.149,.522,'class')
            wall(g,f,m,a,b,z,Z,[opening_rect])
            floor(g,m,a,137.722,b,S-.144,z,m.creamstone,.661)
            ceiling(g,m,a,137.728,b,S-.147,z+2.933,.6,'panel')
            # The drum sits just inside the green curtain wall.
            for x in (-173.937,-169.349):
                s.rod((x,138.141,z),(x,138.141,z+2.975),.184,m.white,28)
                s.rod((x,138.141,z),(x,138.141,z+.093),.2,m.silver,28)
            curtain(s,m,a+.149,b-.147,138.235,z,2.905,{1,2,3,5} if i==2 else set(range(6)))
            f0=Face('S',143.202)
            d0=opening(k,f0,m,-173.459,z,1.122,2.14,.542,'class')
            d1=opening(k,f0,m,-171.121,z,1.362,2.104,.454,'class',hinge=-1)
            wall(g,f0,m,a,b,z,Z,[d0,d1],m.brick)
            wall(g,Face('W',-172.326),m,143.306,147.115,z,Z)
            for p in (-169.441,-169.704):
                s.box(p,145.294,z+.452,.235,2.971,.044,m.birch)
            for v in (144.194,146.489):
                s.box(-169.57,v,z+.222,.382,.046,.442,m.iron)
        else:
            mat=oak if t==2 and i==2 else m.white
            finish_floor=m.creamstone if t==0 else powder
            floor(g,m,a,south,b,S-.106,z,finish_floor,.796 if i>1 or t==0 else 0)
            ceiling(g,m,a-.04,south,b,S-.101,z+(2.892 if t==0 else 2.96),.599,'panel')
            u=a+.943 if t==0 else b-.893
            end_room=i==3 and t==0
            if t==2 and i==2:
                # An unequal pair with the narrow left panel shut. Looking from
                # the corridor, the raised letters lie to its left.
                u=-164.822
                main=opening(k,f,m,u,z,1.064,2.173,.487,'class',hinge=1,angle=91.)
                narrow=opening(k,f,m,u+.781,z,.498,2.173,.487,'class',hinge=-1,angle=0.)
                number(k,f,'C203',-163.605,z+1.69,m.grey,.066,.066)
                for dx in (0.,.262):
                    for h in (1.597,1.218):
                        f.box(k,-163.605+dx,.014,z+h,.231,.022,.021,m.alloy)
                f.box(k,-163.477,.012,z+.394,.411,.026,.248,m.foot)
                holes=[main,narrow]
            else:
                holes=[opening(k,f,m,-180.116 if end_room else u,z,1.029,2.173,
                               0. if end_room else .483,'vision' if end_room else 'class',hinge=1 if t==0 else -1)]
            wall(g,f,m,a,b,z,Z,holes)
            # The room directly west of the wood-lined room is visible through the side door.
            f0=Face('E' if t==2 else 'W',a if t==2 else b)
            doors=[] if end_room else [opening(k,f0,m,141.875,z,1.388,2.232,0,'class',hinge=1,angle=-86)]
            wall(g,f0,m,south-.044,S-.156,z,Z,doors,mat)
            if mat==oak:
                lights=[(x-.845,x+.845,8.205,9.941) for x in (-167.461,-164.543)]
                f1=Face('N',140.894)
                f1.infill(k,a,b,z,z+3.028,lights,oak,.082)
                for j in range(172):
                    x=a+.023+j*.03286
                    if x>b:
                        break
                    f1.infill(k,x,x+.004,z,z+2.963,lights,m.handrail,.008,.006)
                    if 141.091+x-a>142.58:
                        f0.box(k,141.091+x-a,.004,z+1.472,.006,.009,2.944,m.handrail)
                f0=Face('W',b-.129)
                f0.slab(k,south,S-.218,.012,-.055,z,z+2.917,oak)
                for j in range(172):
                    f0.box(k,141.01+j*.034,.017,z+1.467,.006,.009,2.934,m.handrail)
            for x in [a+(b-a)*q for q in (.3,.7)]:
                if i!=2 or t!=2:
                    f.box(k,x,-.188,z+.328,.078,.031,.077,m.china)
        lum(st,NAMES[i]+'挑厅'+str(t),((a+b)/2,143.287 if t!=1 else 140.804,z+2.784),
            133 if t!=1 else 48,3.812,4.323)
    st.add(GLASS,NAMES[i]+'·挑厅与两侧房间',g)
    st.add(GLASS,NAMES[i]+'·亮门和竖纹内衬',k)
    st.add(GLASS,NAMES[i]+'·圆柱与落地帘',s)


def services(st,m,i):
    g,k=Shape(),Shape()
    z,Z=C[i],ZTOP[i]
    # Sanitary core on the field side. Small, high vent lights seen beside the bridge.
    f=Face('E',L)
    holes=[]
    for n,y in enumerate((145.064,146.647) if i==2 else (145.615,146.653)):
        h=opening(k,f,m,y,z,.925 if i==2 else .875,2.102,0.,'class',
                  hinge=1 if not n else -1,angle=(0.,31.)[n] if i==2 else 88.)
        holes.append(h)
    if i==2:
        # The blue oval is legible as a marker, not as text.
        ball(k,L-.032,145.091,z+1.623,.006,.097,.032,m.china,18,8)
        ball(k,L-.026,145.091,z+1.623,.004,.077,.022,m.navy,18,8)
        for a,b in ((LANDING[2],holes[0][0]),(holes[0][1],holes[1][0]),(holes[1][1],S)):
            f.slab(g,a,b,.017,-.017,z,z+.11,m.foot)
    wall(g,f,m,140.751,S,z-.448,Z,holes,m.white)
    wall(g,Face('N',S),m,-163.151,L-.164,z,Z)
    wall(g,Face('W',-163.151),m,140.793,S-.112,z,Z)
    wall(g,Face('N',146.196),m,-162.968,L-.117,z,Z,
         [(-162.549,-161.635,z-.001,z+2.144)])
    floor(g,m,-163.043,140.819,L-.147,S-.123,z,m.creamstone,.345)
    ceiling(g,m,-163.071,140.808,L-.136,S-.123,z+2.719,.602,'panel')
    sink(k,Face('N',141.018),m,-162.827,-159.143,z,3)
    for j in range(3):
        x=-162.588+1.013*j
        g.box(x,143.135,z+1.038,.04,1.669,1.834,m.chalk)
        g.box(x+.496,143.954,z+1.04,.94,.043,1.834,m.band)
        g.box(x+.124,143.991,z+1.201,.077,.034,.107,m.iron)
        g.box(x,143.867,z+.083,.036,.034,.18,m.iron)
    lum(st,NAMES[i]+'洗手',( -160.673,144.482,z+2.528),65,2.101,2.322)
    st.add(REAR,NAMES[i]+'·桥端卫生间',g)
    st.add(REAR,NAMES[i]+'·小门与三龙头',k)


def west(st,m,i):
    g,k=Shape(),Shape()
    z,Z=C[i],ZTOP[i]
    f=Face('E',-181.171)
    if i==3:
        west_pair(g,k,m,z,Z)
    elif i==1:
        # The lens pans continuously from two field windows around four west windows,
        # ending at the little high vent. There is no cross wall here on this level.
        for y in (144.502,147.778,151.062):
            k.box(W+.084,y,z+1.393,.214,.331,2.786,m.white)
        for y in (142.956,146.178,149.402,152.655):
            k.box(W+.062,y,z+.731,.183,1.881,.031,m.silver)
        for x in (-179.13,-176.166):
            k.box(x,140.902,z+.654,1.791,.21,.038,m.silver)
        # A return door occupies the end of the corridor beside the mirror classroom.
        f=Face('E',-178.288)
        rect=opening(k,f,m,148.393,z,1.302,2.121,.501,'vision',angle=93)
        wall(g,f,m,S-.166,N+.165,z,Z,[rect])
        wall(g,Face('E',-178.137),m,N+.13,154.291,z,Z)
        floor(g,m,-181.242,N,-178.152,154.307,z,m.creamstone,.767)
        ceiling(g,m,-181.263,N,-178.093,154.311,z+2.892,.599,'panel')
        k.box(-178.355,N+.1,z+1.42,.16,.281,2.84,m.white)
    else:
        rect=opening(k,f,m,148.282,z,1.262,2.108,.551,'class',hinge=-1)
        wall(g,f,m,140.785,154.36,z,Z,[rect])
    floor(g,m,W,140.708,-181.239,154.379,z,m.creamstone,.767)
    ceiling(g,m,W+.082,140.769,-181.231,154.344,z+2.892,.614,'panel')
    if i>1:
        panel(k,Face('S',N),m,-167.693,z+1.532,2.259,1.099,m.cream,.021)
    if i==1:
        panel(k,Face('S',N),m,-173.829,z+1.429,1.145,.863,m.oak,.017)
    for y in (143.541,150.662):
        lum(st,NAMES[i]+'西室'+str(int(y)),(-183.647,y,z+2.619),109,3.52,3.893)
    st.add(REAR,NAMES[i]+'·西端通间',g,note='尽端有灰门和横向教室。内部净宽及后续隔墙缺反向镜头。')
    st.add(REAR,NAMES[i]+'·末端门与扶手',k)


def east(st,m,i):
    g,k=Shape(),Shape()
    z,Z=C[i],ZTOP[i]
    # The daylight window over the lower wing is the end point of the long axis.
    if i==1:
        side=Face('W',R-.016)
        opening(k,side,m,145.523,z,1.158,2.156,.567,'entry',hinge=-1,angle=96)
        for a,b in ((141.311,144.944),(146.102,147.113)):
            wall(g,side,m,a,b,z,Z)
        number(k,side,'C102',146.425,z+1.713,m.foot)
        side.box(k,146.38,.021,z+1.627,.236,.023,.019,m.alloy)
        side.box(k,146.676,.037,z+1.304,.179,.073,.118,m.red)
        edge_trim(k,Face('N',S),m,-160.611,-158.911,z)
        side=Face('E',-160.702)
        door=opening(k,side,m,148.359,z,1.739,2.312,0.,'vision',leaves=2,angle=88)
        wall(g,side,m,S,N,z,Z,[door])
        for x0 in (-156.684,-156.998):
            for h in (1.144,1.562):
                f=Face('S',N)
                f.box(k,x0,.011,z+h,.424,.018,.02,m.grey)
                f.rod(k,(x0,.017,z+h),(x0,.133,z+h+.041),.013,m.alloy)
        f=Face('N',S)
        o=opening(k,f,m,-154.044,z,1.167,2.154,.512,'class')
        wall(g,f,m,R,END,z,Z,[o])
        floor(g,m,-156.086,140.912,-152.018,S-.114,z,m.creamstone,.62)
        floor(g,m,-155.176,134.718,-142.386,140.915,z,m.creamstone)
        floor(g,m,-152.019,140.912,-142.386,147.217,z,m.creamstone)
        ceiling(g,m,-155.138,134.742,-142.416,147.194,z+3.117,.608,'panel')
        f=Face('E',-155.119)
        wall(g,f,m,134.695,141.232,z,Z,(),m.white)
        f=Face('W',-152.019)
        holes=[opening(k,f,m,143.387,z,1.124,2.131,.604,'class')]
        wall(g,f,m,140.868,147.122,z,Z,holes)
        sink(k,Face('N',141.39),m,-154.883,-152.171,z,2)
        wall(g,Face('N',141.239),m,-155.194,-152.027,z,Z)
        for j in range(3):
            g.box(-150.635+j*3.09,140.992,z+1.537,.36,.317,3.129,m.white)
        lum(st,'低翼北侧',(-147.289,144.382,z+2.98),121,5.697,4.48)
        lum(st,'东侧洗手间',(-153.563,143.98,z+2.745),57,2.191,3.41)
        lum(st,'低翼',(-148.413,137.364,z+2.907),139,6.943,4.462)
    else:
        f=Face('N',S)
        openings=[]
        if i==2:
            openings=[(u,u+.787,z+1.694,z+2.387) for u in (-155.76,-154.653,-153.536)]
            for rec in openings:
                frame(k,f,m,rec,1,metal=m.green)
        wall(g,f,m,R,END,z,Z,openings)
        floor(g,m,R,145.23,END,S-.138,z,m.creamstone)
        if i==2:
            # There is no filmed entrance on this stretch, only high lights.
            # Keep the recess separate pending a reverse view.
            ceiling(g,m,R+.215,145.282,END-.224,S-.164,z+2.915)
            lum(st,'桥头上亮',(-154.18,146.19,z+2.649),82,2.451,1.184)
        else:
            g.box(R+.098,146.238,z+1.556,.192,2.363,3.138,m.white)
        f=Face('E',-156.056)
        panel(k,f,m,151.439,z+1.429,.368,.362,m.navy)
    st.add(MAIN,NAMES[i]+'·东侧上亮与矮翼',g)
    st.add(MAIN,NAMES[i]+'·东室与侧亮',k)


VIEWS=[
    ('玻璃连廊向南',(-157.416,137.346,8.69),(-157.773,121.23,8.569),17.3),
    ('红格栅顶桥',(-157.443,113.436,12.843),(-157.489,123.083,12.517),16.583),
    ('C203木饰面',(-164.271,146.616,9.083),(-166.769,141.347,8.893),17.532),
    ('挑厅看白架',(-172.894,141.635,9.181),(-170.414,137.377,8.451),16.972),
    ('临窗折梯',(-154.958,149.295,9.143),(-153.954,155.886,9.958),17.58),
    ('C103操作间',(-158.841,147.489,5.219),(-158.671,151.229,5.026),17.134),
    ('楼梯口向西',(-155.38,148.525,9.184),(-170.421,148.306,8.996),18.223),
    ('红桥出屋面端',(-157.413,137.046,12.823),(-157.492,143.276,12.372),17.306),
    ('儿童活动室',(-150.737,137.011,1.57),(-146.213,141.363,1.242),16.5),
    ('网架滑梯与球池',(-148.006,141.26,1.507),(-145.497,143.749,1.293),15.289),
    ('C004双拱与门牌',(-163.106,147.438,1.742),(-170.367,147.297,1.336),15.022),
    ('C103内侧镜面教室',(-161.337,151.497,5.264),(-167.554,152.346,4.963),17.42),
    ('一层连桥绿横栏',(-157.16,139.878,5.049),(-158.428,134.037,4.749),16.562),
    ('楼梯顶与露台',(-161.046,146.176,16.219),(-170.965,148.188,15.076),17.926),
    ('北排窗下',(-166.865,150.546,9.211),(-170.119,154.66,8.938),19.048),
    ('三层走廊与木扶手',(-171.426,148.337,13.057),(-180.668,148.383,12.785),16.343),
    ('穿拱看低水槽',(-172.849,152.814,1.627),(-165.642,152.317,1.12),19.762),
    ('机组回看屋面门',(-164.423,146.219,16.193),(-159.484,146.676,15.844),17.591),
    ('操作间内双高窗',(-158.913,150.113,5.19),(-158.543,153.94,4.798),15.924),
    ('网圈与海洋球',(-151.141,146.372,1.592),(-146.402,142.637,1.182),15.83),
    ('三层西南角室',(-180.524,146.05,13.041),(-182.17,140.818,12.752),14.86),
    ('三层西北角室',(-180.709,150.521,13.088),(-185.455,151.089,12.744),17.456),
    ('一层西端四联窗',(-179.222,143.108,5.352),(-185.611,148.438,4.904),16.687),
    ('粉地教室进挑厅',(-164.663,145.659,5.193),(-167.538,141.705,5.092),16.823),
    ('镜室卷帘与凹口',(-173.672,151.014,5.237),(-176.283,154.237,5.043),16.572),
    ('从教学翼上桥',(-157.489,108.547,12.766),(-157.487,115.709,12.173),17.594),
    ('桥头双门与高窗',(-157.574,147.862,9.126),(-157.421,140.671,8.889),17.937),
]


def install(st,m):
    envelope(st,m)
    for i in range(5):
        plates(st,m,i)
        if 0<i<4:
            north_rooms(st,m,i)
            lounge(st,m,i)
            services(st,m,i)
            west(st,m,i)
            east(st,m,i)
    import ib_junior
    ib_junior.install(st,m)


def roof(st,m):
    """Roof service walk beside the red pergola. All cuts stop west of the stair."""
    g,k,t=Shape(),Shape(),Shape()
    y=146.028
    x=-159.473
    z=14.685
    sill=C[4]+.206
    w=.929
    f=Face('W',x)
    wall(g,f,m,145.06,154.542,14.553,18.11,
         [(y-w*.5,y+w*.5,sill,sill+2.132)],m.brick,.256)
    for u in (y-w*.5,y+w*.5):
        f.box(k,u,-.123,sill+1.061,.05,.302,2.132,m.teal)
    f.box(k,y,-.122,sill+2.122,w,.303,.068,m.teal)
    f.box(k,y,-.245,14.801,w+.101,.577,.291,m.foot)
    # The ribbed door opens out towards the air-conditioning plinth.
    def pt(u,v,h):
        a=1.443
        return f.xyz(y+w/2-.029-u*cos(a)+v*sin(a),.012+u*sin(a)+v*cos(a),sill+h)
    beam(k,pt(.0,0,1.042),pt(.855,0,1.042),.046,2.062,m.teal)
    for u in (.025,.835):
        beam(k,pt(u,0,0),pt(u,0,2.075),.06,.064,m.green)
    for h in (.031,1.039,2.043):
        beam(k,pt(.01,0,h),pt(.851,0,h),.061,.075,m.green)
    for j in range(16):
        for a,b in ((.055,1.013),(1.071,2.006)):
            k.rod(pt(.057+j*.05,-.023,a),pt(.057+j*.05,-.023,b),.004,m.green,6)
    k.rod(pt(.778,-.081,1.039),pt(.778,.081,1.039),.027,m.steel)
    for d in (-.083,.083):
        ball(k,*pt(.778,d,1.039),.034,.034,.034,m.steel)
    # Membrane, warm textured threshold and double retaining kerb.
    membrane=finish('沥青防水层',(.121,.089,.081),.757,detail=44,vary=.412)
    tile=finish('屋顶小方砖',(.441,.244,.109),.716,detail=22,vary=.565)
    floor(g,m,-183.781,140.848,x-.004,154.348,z,membrane,.757)
    for u in range(12):
        for j in range(6):
            g.box(x-.138-.267*u,145.341+.269*j,z+.026,.262,.264,.046,tile)
    cuboid(g,-183.64,140.784,14.477,x+.036,154.303,z-.025,m.asphalt)
    for a,b,h in ((-159.646,141.027,4.14),(-183.585,141.023,13.237)):
        g.box(a,b+h/2,z+.316,.268,h,.668,m.dark)
        g.box(a,b+h/2,z+.647,.341,h+.025,.084,m.band)
    g.box(-160.484,145.108,z+.308,1.959,.231,.622,m.dark)
    g.box(-160.485,145.108,z+.641,2.046,.263,.081,m.band)
    for u in (146.588,148.172):
        g.box(-171.386,u,z+.104,16.748,.199,.208,m.iron)
    g.box(-171.394,147.384,z+.012,16.682,1.423,.026,m.iron)
    for u in range(5):
        g.box(-163.926-u*3.717,147.374,z+.086,.156,1.436,.175,m.iron)
    # Horizontal white pipes, vents and uprights follow the long axis. Spacings are estimates.
    for i in range(4):
        a=-164.462-i*5.89
        g.rod((a,145.455,z+.058),(a,145.455,z+.467),.095,m.band,14)
        g.rod((a,145.451,z+.464),(a-5.924,145.451,z+.464),.093,m.band,14)
        g.rod((a,145.451,z+.419),(a,145.451,z+1.964),.041,m.band,12)
        g.box(a,145.45,z+.126,.247,.244,.245,m.silver)
    for u in (147.466,149.006,151.579):
        g.box(-160.071,u,z+.357,.648,1.296,.731,m.dark)
        g.box(-160.071,u,z+.724,.724,1.339,.068,m.band)
        g.rod((-160.374,u,z+.543),(-160.465,u,z+.543),.07,m.iron)
    # Louvered condensers on the raised run. The outdoor units share a real base.
    g.box(-164.759,149.007,z+.267,6.684,1.332,.536,m.dark)
    for i in range(4):
        a=-162.431-1.546*i
        for j in (-1,1):
            g.box(a,149.012+j*.443,z+.569,1.492,.14,.087,m.walnut)
        t.box(a,149.015,z+1.346,1.457,1.003,1.468,m.band)
        for side in (-1,1):
            t.box(a,149.015+side*.506,z+1.362,1.346,.028,1.281,m.iron)
            for n in range(22):
                t.box(a,149.015+side*.531,z+.758+n*.057,1.327,.032,.015,m.alloy)
            for j in (-1,0,1):
                t.box(a+j*.428,149.015+side*.548,z+1.367,.011,.011,1.269,m.grey)
        for j in range(7):
            for n in range(13):
                t.box(a+.733,148.683+j*.108,z+.718+n*.101,.012,.073,.065,m.grate)
        for n in (-1,1):
            t.rod((a+n*.337,149.015,z+2.073),(a+n*.337,149.015,z+2.115),.29,m.iron,18)
            for j in range(9):
                d=(j-4)*.06
                r=(.286**2-d*d)**.5
                t.rod((a+n*.337-r,149.015+d,z+2.118),(a+n*.337+r,149.015+d,z+2.118),.006,m.grey,5)
    st.add(MAIN,'屋面沟槽与管道',g,note='高门槛、内凹检修槽、管道与机组方向可核对。排布、数量、间距和背面按可见范围延伸。')
    st.add(MAIN,'绿门竖槽与门坎',k)
    st.add(MAIN,'屋面风冷机组',t)


def mirror_studio(st,m,z):
    g,s=Shape(),Shape()
    a,b=-178.125,-160.858
    wall_end=-175.926
    y,Y=N+.174,154.281
    mat=finish('天蓝拼垫',(.106,.226,.394),.714,detail=18,vary=.236)
    pad=finish('半高灰软包',(.216,.23,.262),.593,detail=32)
    floor(g,m,a,y,b,Y,z,m.rubber)
    ceiling(g,m,a,y,b,Y,z+2.869,.592,'panel')
    wall(g,Face('S',N),m,-178.268,-160.701,z,ZTOP[1])
    f=Face('N',y+.018)
    # A skirting strip along the mirror bottom and a short return by the entrance.
    for j in range(12):
        width=(b-wall_end-1.148)/12
        u=wall_end+.059+width*(j+.5)
        f.box(s,u,.024,z+1.286,width-.004,.032,2.401,m.mirror)
        f.box(s,u,.027,z+.089,width,.065,.063,m.alloy)
        f.box(s,u,.026,z+2.502,width,.07,.042,m.band)
    f.box(s,b-.556,.026,z+1.491,.591,.077,.175,m.silver)
    f.box(s,b-.556,.065,z+1.445,.593,.038,.079,m.cream)
    # Keep the green door shut. Its landing is the only plausible location on this wall,
    # but the footage stops indoors. Never claim a traversable exit through it.
    v=152.008
    cuboid(g,a,y,z,wall_end,v,z+2.871,m.white)
    cuboid(g,a,v,z+2.319,wall_end,154.27,z+2.866,m.white)
    cuboid(g,wall_end-.067,153.91,z,wall_end+.245,154.282,z+2.84,m.white)
    for x in (-173.608,-169.349):
        f=Face('S',Y-.055)
        f.box(s,x,.073,z+2.746,1.93,.107,.083,m.band)
        bottom=.963 if x>-171 else 1.66
        f.box(s,x,.067,z+(bottom+2.707)/2,1.85,.023,2.707-bottom,m.blind)
        f.box(s,x,.068,z+bottom,1.867,.036,.041,m.band)
        for sign in (-1,1):
            f.rod(s,(x+sign*.901,.096,z+bottom),(x+sign*.901,.096,z+2.701),.003,m.band,5)
        f.box(s,x,.033,z+.935,1.872,.154,.041,m.band)
    for f,lo,hi in ((Face('S',Y-.002),wall_end+.243,b),(Face('E',a+.018),v,Y),
                    (Face('N',v+.007),a,wall_end),(Face('E',wall_end+.012),y,v)):
        n=round((hi-lo)/.614)
        for i in range(n):
            f.box(s,lo+(i+.5)*(hi-lo)/n,.041,z+.482,(hi-lo)/n-.008,.082,.92,pad)
    f=Face('S',Y-.013)
    x=-166.718
    panel(s,f,m,x,z+1.591,.359,.238,m.alloy)
    f.box(s,x,.055,z+1.591,.257,.02,.118,m.iron)
    f.box(s,x-.158,.024,z+2.281,1.124,.054,.045,m.grey)
    for u in (x-.646,x-.069,x+.332):
        f.box(s,u,.044,z+2.229,.071,.037,.133,m.grey)
    # A cable drop, high speaker and the corner shelf show up in the mirror too.
    for x in (-174.62,-168.685,-163.529):
        s.box(x,y+.053,z+2.684,.42,.098,.206,m.band)
        s.box(x,y+.109,z+2.684,.356,.02,.151,m.grate)
    s.rod((-174.59,y+.074,z+2.868),(-174.59,y+.091,z+2.503),.006,m.iron)
    s.box(a+.237,153.682,z+1.152,.393,.472,.041,m.silver)
    for u in (153.538,153.821):
        s.rod((a+.027,u,z+1.134),(a+.224,u,z+1.252),.016,m.steel)
    for low,high,v0,v1,n,q in ((wall_end,b,y,Y,16,5),(a,wall_end,v,Y,2,2)):
        for i in range(n):
            for j in range(q):
                w=(high-low-(.003 if low==a else .039))/n
                l=(v1-v0-.17)/q
                s.box(low+.001+(i+.5)*w,v0+.089+(j+.5)*l,z+.019,w-.004,l-.004,.036,mat)
    for j,x in enumerate((-173.275,-169.842,-165.863,-162.872)):
        lum(st,'镜室'+str(j),(x,151.587,z+2.717),83,3.41,3.381)
    st.add(REAR,'镜面室与水槽间侧门',g,note='侧门通操作间，蓝垫、半高软包、通长镜和尽端凹口共现。长宽和绿门落点为推定，未确认与北院外梯连通。')
    st.add(REAR,'蓝色软垫和拼镜',s)


def west_pair(g,k,m,z,Z):
    """From the bridge, pass the frosted pair, both oak rails and the open transom.
    The end classrooms divide the four existing west bays two apiece. The short return
    between them and the corridor is inferred. Do not assign ambiguous room numbers.
    """
    honey=finish('浅木活动隔墙',(.655,.489,.336),.493,detail=17,vary=.222,stretch=(2.8,3.2,.057))
    center=(S+N)/2
    f=Face('E',-173.063)
    pair=opening(k,f,m,center,z,2.169,2.327,.427,'matte',leaves=2,angle=-85)
    wall(g,f,m,S,N,z,Z,[pair])
    # A clear opening at the far end, not a second pair of solid doors.
    f=Face('E',-179.148)
    a,b=center-.722,center+.722
    for u in (a+.03,b-.03):
        f.box(k,u,-.067,z+1.335,.061,.195,2.695,m.door)
    f.box(k,center,-.067,z+2.087,b-a,.196,.07,m.door)
    frame(k,f,m,(a+.037,b-.037,z+2.118,z+2.689),2,d=-.081,depth=.101,metal=m.door)
    wall(g,f,m,S,N,z,Z,[(a,b,z-.008,z+2.691)])
    wall(g,Face('E',-181.161),m,S-.176,N+.158,z,Z)
    for side in (Face('N',S),Face('S',N)):
        edge_trim(k,side,m,-178.837,-173.361,z,d=.074)
        for i in range(7):
            u=-178.738+.88*i
            side.box(k,u,.036,z+.836,.036,.074,.045,m.steel)
        for t in (1.39,1.782):
            side.box(k,-178.779,.009,z+t,.221,.018,.018,m.grey)
    f=Face('N',S)
    u=-177.768
    panel(k,f,m,u,z+1.426,.866,.912,m.birch,.019)
    f.box(k,u,.046,z+1.402,.444,.01,.117,m.red)
    f.box(k,u-.297,.057,z+1.595,.054,.037,.091,m.alloy)
    f.box(k,u+.779,.021,z+1.368,.084,.041,.085,m.band)
    # Close the nib at the end of this hall; continue the two rooms into their corner bays.
    for y1,y2 in ((S-.166,S+.001),(N,N+.166)):
        cuboid(g,-181.251,y1,z,-181.164,y2,Z,m.white)
    y=147.781
    cuboid(g,W,y-.069,z,-181.249,y+.069,Z,honey)
    for f in (Face('N',y+.069),Face('S',y-.069)):
        for i in range(6):
            f.box(k,W+.033+.955*i,.003,z+1.444,.008,.008,2.9,m.oak)
        f.box(k,-183.694,.015,z+.053,4.872,.033,.106,m.birch)
    for u in (142.956,146.178,149.402,152.655):
        f=Face('E',W+.019)
        f.box(k,u,.037,z+.727,1.882,.182,.035,m.birch)
        f.box(k,u,.042,z+2.65,1.997,.107,.082,m.band)
        fall=1.792 if u>151 else .195 if u<144 else .322
        f.box(k,u,.077,z+2.607-fall/2,1.817,.021,fall,m.blind)
        f.box(k,u,.08,z+2.607-fall,1.826,.031,.024,m.band)
        f.rod(k,(u+.932,.097,z+1.191),(u+.932,.097,z+2.636),.0029,m.grey,5)
    for u in (-179.13,-176.166):
        f=Face('N',140.892)
        f.box(k,u,.041,z+.62,1.79,.177,.047,m.birch)
        f.box(k,u,.06,z+2.483,1.882,.114,.084,m.band)
        f.box(k,u,.073,z+2.365,1.796,.021,.196,m.blind)
        f.box(k,u,.073,z+2.272,1.821,.029,.029,m.band)
