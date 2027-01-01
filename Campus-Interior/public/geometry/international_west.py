# SPDX-License-Identifier: GPL-3.0-or-later
"""From the hexagonal garden pavilion to the west sideline, in the continuous campus."""
from math import cos, sin, pi
from random import Random
from kit import Shape
from survey_parts import beam, cuboid, section
from international_parts import Face, YARD, mat, frame, partition, doors, paving, gallery_wall
from international_deck import N_EDGE, OUTER
from international_wings import rainpipe, LEVELS, ROOF, coping
from international_street import bars
from international_green import palette, hedge, tuft, shrub, litter

WEST='西院·亭旁雨廊'
ROAD='西院·林荫路'
WX=-198.011
RETURN=68.594
END=-219.235
POSTS=(71.71,75.55,79.35,83.17)
SHADE=-202.406
GAZEBO=(-211.287,79.166,.109)


def side(st,m):
    g,s,k=Shape(),Shape(),Shape()
    f=Face('W',WX)
    holes=[(76.7,82.52,.103,2.794)]
    # At the ground-floor recess the round column stands clear of the west elevation.
    for y in (76.667,82.554):
        f.box(g,y,-1.68,1.458,.079,3.336,2.691,m.cream)
    f.slab(g,76.69,82.53,-3.303,-3.404,.092,2.814,m.back)
    f.slab(g,76.697,82.537,-.128,-3.372,2.789,2.88,m.cream)
    doors(s,f,m,77.205,79.123,.138,2.492,d=-3.212,metal=m.green)
    for bottom,top,r,c in ((.104,.58,.324,m.dark),(.58,2.72,.317,m.cream),(2.72,2.81,.36,m.band)):
        f.rod(g,(81.179,-.178,bottom),(81.179,-.178,top),r,c,24)
    for centre in (70.16,73.596):
        bars(s,f,m,centre,1.594,holes,z=1.156,Z=2.525)
    for level,z in enumerate(LEVELS):
        for y in (84.703,83.025):
            rect=(y-.434,y+.434,z+.535,z+1.569)
            holes.append(rect)
            partition(s,f,m,rect,2,blind=.721 if level==1 else 0.,opaque=True)
        # A run of full-height glazing with blind slats and one off-white infill panel.
        a,b=75.839,82.108
        holes.append((a,b,z,z+3.094))
        f.slab(g,a,b,-1.862,-1.961,z,z+3.138,m.shadow)
        for i in range(7):
            x=a+(b-a)*i/7
            X=a+(b-a)*(i+1)/7
            if i==4 and not level:
                f.slab(s,x,X,-.061,-.187,z,z+3.094,m.band)
                continue
            frame(s,f,m,(x,X,z,z+3.094),1,(z+1.02,),rim=.037)
            if i<4 or level:
                r=z+(.194 if not level else 1.049)
                for j in range(11):
                    t=x+(j+.5)*(X-x)/11
                    f.beam(s,(t,-.289,r),(t,-.289,z+3.015),.081,.031,m.blind)
            if not level and i==5:
                f.slab(s,x,X,-.223,-.247,z,z+3.094,m.buff)
        for y in (69.93,71.361,73.716):
            rect=(y-.526,y+.526,z+.78,z+2.828)
            holes.append(rect)
            partition(s,f,m,rect,1,(z+2.216,),opaque=True)
        f.slab(g,68.699,75.686,-1.628,-1.706,z,z+3.325,m.back)
    gallery_wall(g,f,m,67.496,YARD-.274,.057,ROOF,holes)
    rainpipe(s,f,m,85.69,.28,14.496)
    for y in (82.741,79.129,77.921):
        f.box(k,y,.384,3.746,.981,.683,.99,m.iron)
        for n in range(13):
            f.box(k,y,.763,3.279+n*.078,1.008,.088,.047,m.alloy)
        for u in (-.511,.511):
            f.box(k,y+u,.412,3.751,.049,.769,1.068,m.alloy)
    st.add(WEST,'雨棚后门洞与圆柱',g)
    st.add(WEST,'临亭通窗与垂直百叶',s)
    st.add(WEST,'篷顶下层机罩',k)


def courtyard(st,m):
    g,k=Shape(),Shape()
    f=Face('N',RETURN)
    holes=[]
    # North side of the retained classroom block. Set the window layer ahead of the old core.
    for a,b in ((-217.214,-215.667),(-210.395,-208.842),(-203.584,-202.028)):
        holes.append((a,b,.146,2.659))
        doors(k,f,m,a,b,.146,2.327,d=-.051,style='solid',metal=m.teal)
        frame(k,f,m,(a,b,2.327,2.659),2,d=-.064)
    for a,b in ((-215.11,-211.075),(-208.299,-204.285),(-201.463,-198.751)):
        holes.append((a,b,.991,2.607))
        frame(k,f,m,(a,b,.991,2.607),4,(2.114,),d=-.057)
        f.slab(k,a,b,-.024,-.179,.136,.991,m.cream)
        f.slab(k,a,b,-.121,-.128,1.,2.591,m.blind)
    for z in LEVELS[:2]:
        for x in (-216.097,-209.338,-202.559):
            rect=(x-2.076,x+2.076,z,z+2.95)
            a,b,_,Z=rect
            holes.append(rect)
            f.slab(k,a,b,-.033,-.161,z,z+.974,m.cream)
            frame(k,f,m,(a,b,z+.974,Z),4,(z+1.422,z+2.291),d=-.057)
            f.slab(k,a,b,-.125,-.137,z+.974,Z,m.shadow)
    gallery_wall(g,f,m,END,WX,.018,11.07,holes,depth=.146)
    for x in (-218.591,-211.317,-204.625,-198.505):
        rainpipe(k,f,m,x,.208,11.14)
    cuboid(g,-199.336,67.478,.063,WX,RETURN-.133,11.06,m.brick)
    cuboid(g,-199.378,67.494,11.042,WX,RETURN,11.208,m.asphalt)
    cuboid(g,END,RETURN-.222,11.032,WX,RETURN+.03,11.388,m.band)
    st.add(WEST,'西楼北向教室回折面',g)
    st.add(WEST,'西楼青色双门与白裙窗',k)


def canopy(st,m):
    pale=mat('西院雨棚淡青漆',(.425,.48,.346),.498,.225,detail=73)
    pad=mat('褪色浅蓝柱套',(.177,.389,.672),.73,detail=77,variation=.527)
    g,k=Shape(),Shape()
    a,b=68.596,83.513
    x=SHADE-.351
    for y in POSTS:
        g.rod((SHADE,y,.115),(SHADE,y,2.982),.111,pale,18)
        g.box(SHADE,y,2.855,.312,.34,.11,pale)
        k.rod((SHADE,y,.127),(SHADE,y,1.96),.151,pad,19,.149)
        for z in (.158,.462,.923,1.411,1.907):
            k.rod((SHADE,y,z),(SHADE,y,z+.038),.156,pad,19)
        k.box(SHADE+.146,y,1.043,.021,.041,1.797,pad)
        g.box((x+WX)/2,y,2.96,WX-x,.114,.218,pale)
    for X in (x+.052,SHADE,-200.151,WX-.059):
        g.box(X,(a+b)/2,3.066,.098,b-a,.209,pale)
    for i in range(17):
        y=a+(b-a)*i/16
        g.box((x+WX)/2,y,3.045,WX-x,.075,.12,pale)
        if i:
            g.box((x+WX)/2,y-(b-a)/32,3.127,WX-x-.083,(b-a)/16-.039,.032,m.shed)
    g.box((x+WX)/2,b,3.064,WX-x,.099,.214,pale)
    # The shallow section turns the corner and runs back along the classroom wall.
    for i in range(14):
        y=RETURN+.684
        v=END+(x-END)*i/13
        if i:
            g.box(v-(x-END)/26,y,3.12,(x-END)/13-.04,1.32,.036,m.shed)
        g.box(v,y,3.038,.072,1.395,.155,pale)
        if i%3==1:
            g.rod((v,RETURN+1.315,.092),(v,RETURN+1.315,3.113),.069,pale,12)
    g.box((END+x)/2,RETURN+1.362,3.036,x-END,.073,.196,pale)
    st.add(WEST,'临亭折角固定雨棚',g)
    st.add(WEST,'四处浅蓝包柱',k,note='西侧固定雨棚立柱浅蓝包覆。与北院球场的深蓝护套分别建模。')


def end_wall(st,m):
    g,s,k=Shape(),Shape(),Shape()
    a=-227.216
    b=80.174
    f=Face('N',b)
    c=-225.791
    rec=c-.771,c+.771,.242,2.795
    holes=[rec]
    pale=mat('亭西双门',(.175,.404,.368),.398,.217,detail=82)
    doors(s,f,m,*rec[:3],2.427,style='panel',metal=pale)
    f.slab(s,*rec[:2],-.046,-.154,2.423,2.795,m.sea)
    f.slab(s,*rec[:2],.02,-.24,.162,.26,m.step)
    f.slab(s,*rec[:2],-.274,-.306,.242,2.481,m.shadow)
    for z in LEVELS:
        holes.append((c-.779,c+.779,z,z+3.086))
        f.slab(s,c-.779,c+.779,-.063,-.228,z,z+1.033,m.cream)
        partition(s,f,m,(c-.779,c+.779,z+1.033,z+3.086),1,(z+2.467,),opaque=True)
    gallery_wall(g,f,m,a,END,.057,14.754,holes)
    metal=mat('旧黄涂层',(.544,.337,.086),.54,.389)
    f.rod(g,(a-.196,.158,3.581),(END+.021,.158,3.581),.026,metal)
    f.rod(g,(a-.196,.158,.121),(a-.196,.158,3.581),.033,metal)
    for x in (a+.135,a+4.42,END-.139):
        f.rod(g,(x,0.,3.581),(x,.162,3.581),.029,metal)
    red=mat('消火栓红漆',(.492,.009,.018),.464,.365)
    for x,y,r,h,paint in ((a-.196,b+.158,.071,.779,metal),(a-.965,b+.461,.088,.648,red)):
        g.rod((x,y,.069),(x,y,h),r,paint,16)
        for z in (h-.028,h-.152):
            g.rod((x,y,z),(x,y,z+.042),r+.035,paint,16)
        g.rod((x,y,h),(x,y,h+.072),r+.018,paint,16,r*.68)
        g.rod((x,y-.136,h-.124),(x,y+.136,h-.124),.047,paint)
    # Two visible elevations define this short return. Keep the hidden back simple.
    for side,x in (('E',END),('W',a)):
        f=Face(side,x)
        holes=[]
        if side=='E':
            for z in LEVELS:
                for y in (70.195,73.566,76.898):
                    rect=(y-.994,y+.994,z+.948,z+2.942)
                    holes.append(rect)
                    partition(s,f,m,rect,2,(z+2.319,),opaque=True)
                    f.slab(s,y-.994,y+.994,.013,-.134,z,z+.948,m.cream)
            rainpipe(s,f,m,79.413,.134,14.511)
        gallery_wall(g,f,m,66.236,b-.277,.029,14.754,holes)
        coping(g,m,f,66.217,b,14.738,15.426)
    gallery_wall(g,Face('S',66.241),m,a+.251,END-.244,.02,14.754)
    for side,y in (('N',b),('S',66.241)):
        coping(g,m,Face(side,y),a+.218,END-.218,14.738,15.426)
    cuboid(g,a+.084,66.419,14.561,END-.103,b-.164,14.799,m.asphalt)
    # Covered service lane. The green posts here belong to the existing canopy.
    for j in range(5):
        y=67.047+3.318*j
        k.rod((a-5.182,y,.013),(a-5.182,y,2.916),.077,m.green,12)
        k.box(a-2.623,y,2.899,5.331,.087,.139,m.green)
        if j:
            for i in range(4):
                k.box(a-.656-i*1.312,y-1.659,2.941,1.286,3.278,.033,m.shed)
    for i in range(5):
        k.box(a-i*1.312,73.683,2.908,.061,13.416,.104,m.green)
    cuboid(k,a-5.633,66.542,-.131,a,80.31,.068,m.asphalt)
    cuboid(k,a-5.633,80.31,-.138,a-.364,84.465,.067,m.asphalt)
    for i in range(3):
        x=c-.884+i*.589
        beam(k,(x+.293,b,.208),(x+.293,84.47,.042),.586,.128,m.paving[i])
    for sign in (-1,1):
        x=c+sign*.941
        beam(k,(x,b,.198),(x,84.47,.066),.119,.513,m.rise)
        beam(k,(x,b,.455),(x,84.47,.324),.128,.02,m.step)
    for i in range(12):
        k.box(c,b+.113+.052*i,.269-.002*i,1.351,.05,.014,m.grate)
    st.add(WEST,'西端条带石墙及消火栓',g,
           note='北面依转身镜头，体量兼顾航拍轮廓。西南遮挡面仅封闭外壳，层间细分和设备位置待测。')
    st.add(WEST,'西端窄竖窗与横格双门',s)
    st.add(WEST,'侧门坡道及西端绿柱棚',k)


def gazebo(st,m):
    x,y,z=GAZEBO
    g,t=Shape(),Shape()
    def vertex(i,r,h):
        return x+r*cos(i*pi/3),y+r*sin(i*pi/3),z+h
    for i in range(6):
        # The original hexagonal plinth and tiled roof remain shared with the baseline.
        a,b=vertex(i,2.28,.596),vertex(i,2.28,3.656)
        g.rod(a,b,.177,m.lacquer,18)
        if i not in (1,4):
            beam(g,vertex(i,2.28,.589),vertex(i+1,2.28,.589),.369,.497,m.cream)
            beam(g,vertex(i,2.28,.839),vertex(i+1,2.28,.839),.384,.079,m.lacquer)
        beam(g,vertex(i,2.28,3.635),vertex(i+1,2.28,3.635),.197,.187,m.rafter)
        def p(u,h):
            a,b=vertex(i,2.274,h),vertex(i+1,2.274,h)
            return tuple((1.-u)*v+u*w for v,w in zip(a,b))
        for j in range(4):
            left=.068+j*.216
            right=left+.216
            z0=3.124 if j in (0,3) else 3.272
            for d in (left,left+.109):
                beam(t,p(d,z0),p(d,3.575),.023,.018,m.bench)
            for h in (z0,3.397):
                beam(t,p(left,h),p(right,h),.023,.02,m.bench)
        for u in (.004,.993):
            beam(t,p(u,2.751),p(.26 if u<.5 else .74,3.604),.114,.081,m.lacquer)
    for i in (0,1):
        g.box(x,y+2.881+.361*i,.223-.071*i,1.937,.368,.238-.104*i,m.rise)
        g.box(x,y+2.881+.361*i,.345-.124*i,1.99,.373,.038,m.paving[1])
    st.add(WEST,'六角亭白裙座与枣红柱',g)
    st.add(WEST,'亭下木挂落',t,note='按西侧实拍保留亭檐木挂落，几何纹路为简化。')


def streetlight(g,m,x,y,z):
    ink=mat('西路灯漆',(.046,.045,.055),.431,.481)
    for a,b,r,R in ((0.,.466,.085,.074),(.444,.53,.119,.083),(.52,3.121,.047,.033),
                    (3.066,3.234,.036,.118),(3.215,3.264,.121,.114),
                    (3.533,3.566,.188,.206),(3.562,3.708,.206,.033),(3.707,3.819,.032,.009)):
        g.rod((x,y,z+a),(x,y,z+b),r,ink,12,R)
    g.rod((x,y,z+3.258),(x,y,z+3.541),.099,m.shed,6,.17)
    for i in range(6):
        a=pi/3*i
        g.rod((x+.102*cos(a),y+.102*sin(a),z+3.249),
              (x+.17*cos(a),y+.17*sin(a),z+3.555),.009,ink,6)
    g.box(x,y,z+.044,.31,.31,.093,m.rise)


def placard(g,m,x,y):
    """The small no-smoking and no-heels pictograms are on one two-sided plate."""
    red=mat('西路标牌红',(.441,.017,.061),.499)
    g.box(x,y,2.634,.853,.025,.455,m.black)
    g.box(x,y-.016,2.634,.828,.018,.432,m.band)
    for j in range(2):
        u=x+(2*j-1)*.2
        def mark(path,c,w,d):
            for (a,b),(A,B) in zip(path,path[1:]):
                g.rod((u+a,y-d,2.634+b),(u+A,y-d,2.634+B),w,c,7)
        mark([(.16*cos(i*pi/16),.16*sin(i*pi/16)) for i in range(33)],red,.019,.032)
        if not j:
            g.box(u,y-.031,2.605,.207,.011,.033,m.iron)
            for k in (0,.037):
                mark([(.09-k,.001),(.106-k,.031),(.064-k,.064),(.067-k,.091)],m.iron,.009,.031)
        else:
            outline=[(-.108,-.042),(-.018,-.011),(.061,.094),(.099,.106),(.084,-.078),
                     (.067,-.078),(.058,.016),(.017,-.058),(-.108,-.058)]
            g.solid([(u+a,y-.032,2.634+b) for a,b in outline],[tuple(range(len(outline)))],m.iron)
        mark([(-.114,.114),(.114,-.114)],red,.019,.051)


def terrace_screen(st,m):
    from international_lane import cover
    s=Shape()
    f=Face('W',N_EDGE)
    holes=[]
    bars(s,f,m,90.23,2.739,holes,z=1.16,Z=2.372,wide=True,cols=3)
    gallery_wall(s,f,m,YARD,OUTER,.012,3.009,holes,depth=.623)
    f.slab(s,YARD,OUTER,.013,-.18,2.946,3.045,m.silver)
    cover(s,m,-191.372,98.761,.121,.338)
    st.add(ROAD,'台基西侧米砖与横格窗',s)


def road(st,m,rng):
    from international_weather import tint
    g,k,l=Shape(),Shape(),Shape()
    terrace_screen(st,m)
    cuboid(g,-189.897,86.114,-.019,N_EDGE-.009,96.013,.121,m.earth)
    for t in range(6):
        x=-189.292+rng.uniform(-.134,.256)
        y=92.227+.442*t
        h=rng.uniform(.904,1.424)
        l.rod((x,y,.105),(x+rng.uniform(-.35,.26),y+rng.uniform(-.198,.126),h),.062,m.bark,7,.044)
    for j in range(136):
        tuft(l,m,rng,rng.uniform(-189.81,-188.597),rng.uniform(86.186,95.916),.122,
             rng.uniform(.497,1.071),m.lime if j%3 else m.dry)
    shrub(l,m,rng,-189.463,88.137,1.484,.71,.66,.817,density=.625)
    for q in (86.96,94.924):
        shrub(l,m,rng,-189.567,q,.14,.49,.746,.582,density=.91)
    # Use the same top elevation through the bend. The original numbers follow the paving.
    road=mat('亭边水泥路',(.262,.244,.214),.811,detail=87,variation=.561)
    tint(road,'ib_weather_west',1.491,(.418,.394,.375),ramp=(.253,.62))
    section(g,[(-233.075,84.343),(-202.665,84.343),(-198.029,85.926),
               (-189.869,85.926),(-189.869,94.471),(-189.31,96.159),(-193.9,96.159),
               (-194.326,94.854),(-195.021,93.573),(-197.647,90.885),(-200.17,89.398),(-202.781,88.105),
               (-233.075,88.105)],-.145,.121,road)
    cuboid(g,-193.912,96.159,-.113,-189.366,140.522,.121,road)
    for p,q in (((-233.091,88.06),(-202.778,88.06)),((-225.009,84.349),(-211.991,84.349)),
                ((-210.474,84.349),(-202.803,84.349)),((-189.947,86.047),(-189.947,94.56))):
        beam(g,(*p,.128),(*q,.128),.092,.104,m.rise)
    grass=mat('六角院冬草',(.234,.217,.099),.908,detail=132,variation=.78)
    tint(grass,'ib_weather_lawn',.897,(.487,.414,.316),ramp=(.224,.691))
    tint(grass,'ib_weather_grass',14.72,(.392,.465,.228),ramp=(.323,.624))
    tint(grass,'ib_weather_fibre',115.43,(.407,.361,.274),ramp=(.321,.628))
    cuboid(g,-227.393,80.107,-.146,-202.671,84.326,.091,grass)
    cuboid(g,END,68.571,-.142,-202.677,80.107,.091,grass)
    cuboid(g,-228.844,80.329,-.106,-227.385,84.332,.089,grass)
    cuboid(g,-231.626,88.081,-.146,-202.635,92.408,.103,grass)
    section(g,[(-202.648,88.098),(-197.576,90.848),(-194.935,93.499),(-193.82,96.165),
               (-193.82,99.858),(-197.045,99.858),(-197.045,92.186),(-202.648,92.186)],
            -.137,.114,grass)
    paving(g,m,-202.752,RETURN,WX,84.394,.132,.733)
    paving(g,m,WX,76.692,-194.655,82.561,.132,.733)
    paving(g,m,END,RETURN,-202.752,70.694,.135,.7)
    paving(g,m,END,70.694,END+1.473,80.109,.135,.7)
    section(g,[(-202.762,84.368),(WX,84.368),(WX,85.947)],-.031,.132,m.ground)
    streetlight(k,m,-202.846,84.038,.128)
    streetlight(k,m,-188.46,98.772,.117)
    placard(k,m,-188.46,98.671)
    for i in range(12):
        y=81.752+i*.222
        for j in range(4):
            off=-212.048+j*.444+(.222 if i%2 else 0.)
            if off>-210.578:
                continue
            section(g,[(off+dx,y+dy)for dx,dy in ((-.218,0.),(0.,-.218),(.218,0.),(0.,.218))],
                    .078,.128,m.paving[(i+j)%6])
    cuboid(g,-212.271,81.499,.069,-210.446,84.352,.123,m.rise)
    for rx,ry in ((-219.541,80.623),(-219.177,80.234),(-218.896,79.927)):
        shrub(l,m,rng,rx,ry,.128,.656,.657,1.519,density=.96)
    for t in range(14):
        x=-221.702+t*1.679
        y=89.4+.143*cos(t)+max(0,t-11)*.729
        shrub(l,m,rng,x,y,.097,1.067,1.136,rng.uniform(1.58,2.513),
              m.wine if t%4 else m.leaf,.074,density=.66)
    for x,y,r in ((-196.568,92.78,.54),(-195.525,95.653,.69)):
        shrub(l,m,rng,x,y,.098,r,r,.87+1.12*r,m.wine,.08,density=.953)
    hedge(l,m,rng,-196.765,96.752,-194.387,101.116,.113,1.824,m.wine,.13)
    for u,v,h in ((-195.47,101.228,2.31),(-195.74,117.436,1.926),(-195.468,121.294,2.143)):
        shrub(l,m,rng,u,v,.106,1.343,1.541,h,m.leaf,.04,density=.867)
    for j in range(933):
        x,y=rng.uniform(-217.765,-202.836),rng.uniform(70.846,84.179)
        if (x+211.287)**2+(y-79.166)**2<10.56 or x<-210.31 and x>-212.416 and y>80.:
            continue
        tuft(l,m,rng,x,y,.09,rng.uniform(.123,.419),m.dry if j%3 else m.grass)
    for i in range(171):
        x=rng.uniform(-224.675,-219.116)
        y=rng.uniform(80.368,84.278)
        tuft(l,m,rng,x,y,.092,rng.uniform(.14,.301),m.grass if i%4==0 else m.dry)
    litter(l,m,rng,-218.996,71.823,-202.867,81.364,.093,1059)
    litter(l,m,rng,-202.775,68.628,-198.134,83.149,.133,113)
    litter(l,m,rng,-222.176,87.409,-202.781,88.075,.121,227)
    st.add(ROAD,'六角亭石路与西侧弯道',g)
    st.add(ROAD,'弯道路灯及双禁标牌',k)
    st.add(ROAD,'西院冬草与台基窄花圃',l)


def install(st,m):
    palette(m)
    side(st,m)
    courtyard(st,m)
    canopy(st,m)
    end_wall(st,m)
    gazebo(st,m)
    road(st,m,Random(135334))
    sideline(st,m)


def sideline(st,m):
    """Only the near lean-to and hedge are new here. Keep the white hall itself untouched."""
    from international_parts import masonry
    from gallery_cycads import turn
    from survey_parts import transform, place
    from international_lane import cover
    g,t=Shape(),Shape()
    frame=mat('西路深绿棚架',(.056,.119,.088),.495,.312)
    glass=mat('西路旧棚片',(.41,.418,.253),.695,detail=119)
    tile=masonry('西路浅色墙裙',(.721,.568,.367),(.389,.264,.155),(.566,.47,.362),.226,.074)
    x,X=-197.61,-195.173
    y,Y=94.234,102.251
    cuboid(g,x,y,-.093,-193.904,Y,.117,m.earth)
    cuboid(g,x,y,.084,x+.127,Y,1.258,tile)
    cuboid(g,x,y+.129,1.257,x+.104,Y,2.7,m.cream)
    cuboid(g,x,y,.024,X-.533,y+.184,1.031,tile)
    cuboid(g,x+.01,Y-.106,.053,X-.366,Y,1.649,tile)
    for j in range(4):
        h=y+j*(Y-y)/3
        g.rod((X,h,.037),(X,h,2.739),.061,frame,12)
    for i in range(14):
        v=y+(Y-y)*i/13
        beam(g,(x,v,3.038),(X+.154,v,2.675),.049,.067,frame)
        if i:
            beam(g,(x,v-(Y-y)/26,3.039),(X+.139,v-(Y-y)/26,2.682),(Y-y)/13-.014,.019,glass)
    for i in range(4):
        a=i/3
        g.box(x+(X-x)*a,(y+Y)/2,2.958-.318*a,.066,Y-y,.094,frame)
    # Narrow paved strip between the hall and the original entrance canopy.
    cuboid(g,x,102.221,-.046,-193.872,123.119,.091,m.ground)
    cuboid(g,x,125.009,-.063,-193.856,140.573,.092,m.ground)
    # Large round planter sits in the bend, clear of the through route.
    turn(t,[(.433,0),(.58,.351),(.62,.577),(.581,.579),(.526,.363),(.412,.112)],m.iron)
    t.rod((0,0,.205),(0,0,.31),.479,m.earth,24)
    transform(t,place(-198.498,91.419,.101))
    # Partial, worn markings visible around the existing spiral. Leave every old numeral readable.
    white=mat('地绘褪白线',(.541,.562,.499),.782,detail=84,variation=.27)
    a,b=-192.821,-189.781
    c,e=100.193,105.769
    for u in (a,b):
        g.box(u,(c+e)*.5,.1214,.031,e-c,.00082,white)
    for v in (c,e):
        g.box((a+b)*.5,v,.1216,b-a,.034,.001,white)
    for i,u in enumerate((a,b)):
        for j,v in enumerate((c,e)):
            def p(k):
                phi=pi*k/24
                return u+(.353 if not i else -.353)*cos(phi),v+(.353 if not j else -.353)*sin(phi),.1218
            for k in range(12):
                beam(g,p(k),p(k+1),.029,.0018,white)
    for lo,hi in ((c,101.357),(104.608,e)):
        g.box((a+b)/2,(lo+hi)/2,.1218,.031,hi-lo,.0011,white)
    for u in (-193.7,-189.508):
        for v in (107.81,116.829,134.162):
            cover(g,m,u,v,.121,.128)
    st.add(ROAD,'数字地画外框及场馆侧棚',g)
    st.add(ROAD,'弯道侧圆钵',t)
