# SPDX-License-Identifier: GPL-3.0-or-later
"""The two red play areas, their thresholds and the planted strip by the field."""
from math import sin, cos, tau, sqrt
from random import Random
from kit import Shape
from survey_parts import cuboid, section
from international_parts import Face, GROUND, E, NORTH, mat
from international_link import A,B,LX,RX,BLUE_X,BLUE_Y
from international_frame import SURFACE
from international_street import HALL_BACK
from international_wings import END
from international_north import fence
from international_green import palette, shrub, hedge, tuft, palm, litter

GROUP='北院·场地'
GREEN='北院·树池'
FENCE=-143.335
OUTSIDE=-188.796
WEST=-174.94
LEFT=-170.194
START=118.748
RETURN=128.936
EDGE=101.704
COURT_Z=.202


def circle_ring(g,m,rng,x,y,r,w,z,stretch=1.):
    """Muted aggregate worn into the running surface. No loose construction items."""
    count=84
    pts=[]
    faces=[]
    for j in range(count):
        a=tau*j/count
        d=r+rng.uniform(-.044,.062)+.035*sin(5*a)
        for q in (max(.012,d-w*.5),d+w*.5):
            pts.append((x+q*cos(a),y+q*stretch*sin(a),z))
        n=(j+1)%count
        faces.append((2*j,2*j+1,2*n+1,2*n))
    g.solid(pts,faces,m)


def fence_plate(g,m):
    """Two pictograms on the west face of the fence. There is no legible lettering."""
    f=Face('W',FENCE+.044)
    y,z=120.79,.926
    red=mat('警示牌红印',(.486,.008,.023),.48)
    f.box(g,y,.043,z,.62,.019,.358,m.band)
    left,right=y+.151,y-.151
    for c in (left,right):
        ring=[f.xyz(c+r*cos(i*tau/36),.055,z+r*sin(i*tau/36))
              for i in range(36) for r in (.111,.137)]
        g.solid(ring,[(2*i,2*(i+1)%72,(2*i+3)%72,2*i+1) for i in range(36)],red)
        f.rod(g,(c+.091,.057,z+.091),(c-.091,.057,z-.091),.013,red,8)
    f.box(g,left,.054,z-.027,.153,.002,.024,m.shadow)
    for v in (-.058,-.038):
        for du,h,U,H in ((0.,0.,.01,.02),(.01,.02,-.005,.04),(-.005,.04,.003,.062)):
            f.rod(g,(left+v+du,.054,z+h),(left+v+U,.054,z+H),.004,m.shadow,5)
    flame=[(-.061,-.039),(-.041,.036),(-.018,.008),(.002,.089),(.059,-.02),(.032,-.063),(-.03,-.068)]
    g.solid([f.xyz(right+u,.054,z+h) for u,h in flame],[tuple(range(len(flame)))],m.shadow)


def sports(st,m,rng):
    g,s,k=Shape(),Shape(),Shape()
    red=mat('场地砖红胶粒',(.357,.031,.024),.783,detail=106,variation=.49)
    burgundy=mat('树下暗红胶面',(.213,.038,.032),.84,detail=116,variation=.54)
    turf=mat('球场橄榄绿短绒',(.095,.104,.047),.973,detail=137,variation=.67)
    worn=mat('褪色苔绿磨面',(.111,.106,.045),.919,detail=33,variation=.85)
    line=mat('草地旧白线',(.635,.617,.48),.86,detail=84,variation=.36)
    # The red rubber turns under the glazing. Clip the turf to the footprint of the two play pads.
    z=SURFACE
    section(g,[(OUTSIDE,EDGE),(-173.812,EDGE),(-173.812,111.044),(LX-.584,111.044),
               (LX-.584,START),(LEFT,START),(LEFT,RETURN),(WEST,RETURN),(WEST,B),(OUTSIDE,B)],
            .023,z,turf)
    section(g,[(WEST,RETURN),(LEFT,RETURN),(LEFT,START),(LX-.584,START),(LX-.584,B),
               (WEST,B)],.029,z,red)
    section(g,[(-173.812,96.538),(-171.282,96.538),(-171.282,96.958),(E,96.958),
               (E,END),(HALL_BACK,END),(HALL_BACK,105.414),(LX,105.414),(LX,A),(LX-.584,A),(LX-.584,111.044),
               (-173.812,111.044)],.031,z,burgundy)
    cuboid(g,RX+.01,A,.035,FENCE,134.432,COURT_Z,red)
    for a in (-187.933,-175.87):
        g.box(a,121.042,z+.0013,.059,35.541,.0026,line)
    for y in (103.283,138.807):
        g.box(-181.9015,y,z+.0014,12.01,.057,.0028,line)
    # A remnant of a centre marking, and the dark recessed returns around the old court.
    circle_ring(s,worn,rng,-164.328,123.708,2.444,.337,z+.002)
    circle_ring(s,worn,rng,-164.328,123.708,.357,.512,z+.002)
    for x,y,r,w in ((-166.322,130.337,.682,.639),(-164.937,130.173,.272,.353),
                    (-167.805,133.813,.337,.424),(-164.772,134.636,1.793,.387),
                    (-161.601,135.515,.356,.433)):
        circle_ring(s,worn,rng,x,y,r,w,z+.0025,.773)
    for x,y,X,Y in ((-169.328,119.339,-159.617,119.498),(-169.421,119.373,-169.261,128.742)):
        cuboid(k,x,y,z-.014,X,Y,z+.0021,m.grate)
        long=(X-x)>(Y-y)
        for j in range(17):
            u=(j+.54)/17
            k.box(x+(X-x)*(u if long else .5),y+(Y-y)*(.5 if long else u),z+.003,
                  .042 if long else .096,.096 if long else .042,.003,m.shadow)
    k.box(-149.644,122.613,COURT_Z+.001,12.54,.031,.004,m.shadow)
    patch=mat('红场旧修补面',(.134,.117,.098),.852,detail=69,variation=.816)
    fray=Random(25468)
    for x,y,w,h in ((-149.482,119.07,.857,.862),(-151.243,128.191,3.475,.656),
                    (-151.233,130.124,3.486,.641)):
        edge=[]
        for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1)):
            for j in range(14):
                t=1-j/7
                a,b=(dx*t,dy) if dx==dy else (dx,dy*t)
                edge.append((x+a*(w*.5-fray.uniform(0,.034)),y+b*(h*.5-fray.uniform(0,.035))))
        section(k,edge,COURT_Z-.009,COURT_Z+.002,patch)
    # Short surviving pieces of the old surface beside the projecting north foyer.
    grit=mat('红胶露底灰粒',(.063,.051,.043),.927,detail=164,variation=.866)
    chalk=mat('脚下残白漆',(.577,.571,.474),.882,detail=83,variation=.362)
    for x,y,r,w,e in ((-166.838,137.245,.849,1.258,.717),(-164.681,136.312,.676,1.032,.611),
                      (-165.489,134.144,.778,1.284,.922),(-166.345,133.445,.336,.258,1.5),
                      (-163.82,134.386,.483,.519,1.226),(-168.131,134.218,.392,.617,.547)):
        circle_ring(s,grit,rng,x,y,r,w,z+.0032,e)
    for j in range(1466):
        x,y=rng.uniform(-174.703,-159.737),rng.uniform(129.62,139.842)
        if -174.578<x<-168.611 and y>137.021:
            continue
        r=rng.uniform(.008,.036)
        s.solid([(x-r,y,z+.005),(x+r,y+.262*r,z+.005),(x+.218*r,y+r,z+.005)],
                [(0,1,2)],chalk if j%6==0 else grit)
    # The three blue-shade supports stand behind the rail, in front of the hedge.
    fence(k,m,Face('E',FENCE+.044),A+.03,134.412,COURT_Z,.997)
    for y in BLUE_Y:
        k.box(BLUE_X,y,.182,.368,.417,.16,m.rise)
    hedge(k,m,Random(12794),BLUE_X+.241,A+.188,-141.266,134.243,.103,1.886,m.leaf,.052)
    fence_plate(k,m)
    for j in range(124):
        tuft(k,m,fray,FENCE+fray.uniform(.072,.27),fray.uniform(117.75,122.472),
             .113,fray.uniform(.404,1.092),m.dry if j%3 else m.grass)
    st.add(GROUP,'橄榄绿草坪白线与两片红胶地',g)
    st.add(GROUP,'红场旧色环与局部磨耗',s,note='保留可见旧色块和圆环，磨损边缘按实拍近似。')
    st.add(GROUP,'场地排水带和蓝棚东栏',k)


def beds(st,m,rng):
    k,g,p=Shape(),Shape(),Shape()
    curb=mat('红树池宽边',(.231,.042,.032),.731,detail=96,variation=.532)
    def bed(x,y,a,b):
        z=SURFACE
        k.rod((x,y,z-.015),(x,y,z+.216),min(a,b)-.111,m.earth,24)
        section(k,[(x+cos(i*tau/36)*(a-.088),y+sin(i*tau/36)*(b-.088))
                   for i in range(36)],z-.005,z+.223,m.earth)
        n=44
        for i in range(n):
            t,T=i*tau/n,(i+1)*tau/n
            profile=((.015,.002),(.001,.138),(.018,.211),(.064,.245),(.113,.237),(.139,.204),(.149,.014))
            def rib(t):
                return [(x+cos(t)*(a-dr),y+sin(t)*(b-dr),z+dh) for dr,dh in profile]
            A1,A2=rib(t),rib(T)
            faces=[(j,j+1,j+8,j+7) for j in range(6)]
            k.solid(A1+A2,faces,curb,range(6))
            if i%8==0:
                k.rod(A1[3],A1[5],.003,m.grate,5)
        for i in range(int(a*b*19)):
            t=tau*rng.random()
            r=.797*sqrt(rng.random())
            tuft(g,m,rng,x+(a-.089)*r*cos(t),y+(b-.089)*r*sin(t),z+.222,rng.uniform(.693,1.242))
    for x,y,a,b in ((-163.665,109.277,1.151,1.131),(-161.89,109.548,1.044,.834),
                    (-169.012,103.982,1.294,1.563),(-172.231,103.989,.797,.838),
                    (-169.644,109.233,.911,.914),(-172.681,108.374,.782,.784)):
        bed(x,y,a,b)
    palm(p,m,rng,-169.651,109.219,.388,4.391)
    palm(p,m,rng,-172.232,103.997,.392,4.715)
    shrub(g,m,rng,-168.908,103.934,.409,.674,.736,.794,m.lime,.16)
    shrub(g,m,rng,-172.631,108.321,.409,.557,.411,.705,m.leaf,.075)
    shrub(g,m,rng,-161.872,109.553,.408,.667,.69,.386,m.lime)
    st.add(GREEN,'六处圆角红色围边',k)
    st.add(GREEN,'树下沿阶草与小灌木',g)
    st.add(GREEN,'两株扇叶棕榈',p)
    g=Shape()
    for x,y,X,Y,n in ((-173.956,102.56,-165.228,111.688,562),
                      (-164.568,111.072,-160.322,114.474,131),
                      (-174.183,111.721,-165.189,118.467,188),
                      (-188.776,102.568,-175.225,139.61,297),
                      (-169.955,118.084,-169.234,129.093,184),
                      (-164.692,119.918,-160.252,139.793,62)):
        litter(g,m,rng,x,y,X,Y,SURFACE,n)
    dry=[mat('球场碎叶'+str(i),rgb,.936) for i,rgb in enumerate(
        ((.582,.446,.223),(.663,.539,.315),(.362,.251,.108),(.232,.177,.072)))]
    for j in range(2179):
        x,y=rng.uniform(-180.848,-159.897),rng.uniform(114.519,138.689)
        if j<490:
            x=rng.uniform(-170.583,-169.198)
        elif j<903:
            y=rng.uniform(119.061,119.752)
        a=rng.random()*tau
        r=rng.uniform(.018,.063)
        v,w=cos(a)*r,sin(a)*r
        z=SURFACE+.0048
        g.solid([(x-v,y-w,z),(x-w*.442,y+v*.442,z+.006),(x+v,y+w,z),
                 (x+w*.274,y-v*.274,z+.009)],[(2,1,0),(3,2,0)],rng.choice(dry))
    st.add(GREEN,'草地与通道落叶',g)


def connection(st,m,rng):
    g,k,t=Shape(),Shape(),Shape()
    # Continuous approach to the recessed doors and two flights. Keep the old spiral paving visible.
    section(g,[(-189.187,96.129),(-188.336,96.129),(-188.336,96.115),(-176.362,96.115),
               (-176.362,NORTH),(E,NORTH),(E,96.537),(-173.812,96.537),(-173.812,EDGE),
               (-189.187,EDGE)],-.029,GROUND,m.ground)
    cuboid(g,-171.286,96.535,.01,E,96.959,GROUND,m.ground)
    cuboid(g,-189.366,96.119,-.019,-188.798,B,.104,m.asphalt)
    cuboid(g,-188.366,96.079,.035,-176.351,96.132,GROUND-.003,m.rise)
    for x in (-188.263,-184.665,-181.067,-177.469,-173.871):
        g.box(x,98.93,GROUND+.0004,.008,5.539,.001,m.joint)
    for a,b in ((-188.796,-173.804),):
        g.box((a+b)*.5,EDGE-.031,SURFACE-.044,b-a,.064,.116,m.rise)
        g.box((a+b)*.5,EDGE-.03,SURFACE+.003,b-a,.067,.012,m.grate)
    g.box(-173.839,99.073,.159,.054,5.206,.108,m.rise)
    mown=mat('阶前苔色',(.165,.208,.072),.861,detail=63,variation=.76)
    cuboid(k,-187.946,96.186,.076,-176.65,99.511,.223,m.earth)
    for y in (96.266,99.441):
        k.box(-182.287,y,.153,11.332,.097,.125,m.rise)
    for x in (-187.938,-176.662):
        k.box(x,97.862,.162,.101,3.212,.157,m.rise)
    k.box(-182.267,99.563,.161,11.326,.106,.047,mown)
    hedge(t,m,rng,-187.875,96.74,-176.779,99.343,.19,.813,m.leaf,.254)
    for j in range(10):
        shrub(t,m,rng,-187.351+j*1.116,99.011,.226,.579,.565,
              rng.uniform(.57,1.042),m.leaf,.367,.564)
    hedge(t,m,rng,-188.179,137.093,-184.399,139.302,.18,1.429,m.leaf,.073)
    st.add(GROUP,'梯前水泥地与路缘',g)
    st.add(GREEN,'北梯绿带及挡边',k)
    st.add(GREEN,'楼梯侧红梢绿篱及北端绿篱',t)
    g=Shape()
    for x,y in ((-173.037,110.16),(-188.066,139.214)):
        g.rod((x,y,.132),(x,y,.599),.081,m.iron,12)
        g.rod((x,y,.596),(x,y,2.994),.036,m.iron,12)
        g.rod((x,y,2.927),(x,y,3.019),.119,m.iron,6,.189)
        g.rod((x,y,3.016),(x,y,3.312),.146,m.fog,6,.101)
        g.rod((x,y,3.305),(x,y,3.367),.193,m.iron,6,.076)
    st.add(GROUP,'树池侧黑色庭院灯',g)


def install(st,m):
    palette(m)
    rng=Random(194564)
    sports(st,m,rng)
    beds(st,m,rng)
    connection(st,m,rng)
