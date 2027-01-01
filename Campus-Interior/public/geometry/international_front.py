# SPDX-License-Identifier: GPL-3.0-or-later
"""The front terrace rises to deck level behind three stepped stone-faced planted tiers."""
from math import ceil
from random import Random
from kit import Shape
from survey_parts import cuboid
from international_parts import mat,Face,DECK,GROUND
from international_deck import RIGHT,LEFT,HEAD
from international_street import FRONT
from international_wings import ELBOW
from international_green import palette,shrub,hedge,tuft,litter
from international_weather import coping_stone

ZONE='南台·三级花池'
BASES=((40.834,-152.135,1.426),(44.051,-153.683,2.413),(48.044,-155.346,3.349))


def course(g,m,f,a,b,z,Z,stone,cap):
    n=ceil((b-a)/.936)
    f.slab(g,a,b,-.034,-.319,z,Z-.02,m.joint)
    for j in range(n):
        u=a+(b-a)*j/n+.0023
        U=a+(b-a)*(j+1)/n-.0023
        f.slab(g,u,U,.0,-.063,z,Z-.044,stone)
        if cap:
            f.slab(g,u,U,.008,-.046,Z-.247,Z-.231,m.rise)
            f.slab(g,u,U,.056,-.28,Z-.556,Z-.357,stone)
            f.slab(g,u,U,.064,-.341,Z-.357,Z-.042,stone)
        f.slab(g,u,U,.079 if cap else .011,-.345,Z-.051,Z,m.edge)


def forecourt(st,m):
    g,k,s,t=Shape(),Shape(),Shape(),Shape()
    stone=coping_stone()
    west=RIGHT+.637
    for i,(y,x,h) in enumerate(BASES):
        u=west if i!=2 else west+1.321
        level=BASES[i-1][2]-.194 if i else .035
        # A projecting stone nose runs round the entire return and down to the lawn.
        course(g,m,Face('S',y),u,x,level,h,stone,True)
        course(g,m,Face('E',x),y+.31,FRONT,.061,h,stone,True)
        cuboid(g,u,y+.331,.003,x-.317,FRONT-.007,h-.201,m.earth)
        if i==2:
            cuboid(g,u,FRONT-.012,.064,ELBOW,HEAD-.141,h-.201,m.earth)
            cuboid(g,west,y+.35,.075,u,49.432,h-.2,m.earth)
            course(g,m,Face('S',y),west,u,level,h,stone,True)
        if i==0:
            course(g,m,Face('W',west),y+.277,44.13,.041,h,stone,True)
    # Individual return courses and the dark circular drain mouths sit above the paving.
    face=Face('N',HEAD)
    course(k,m,face,RIGHT+1.957,ELBOW,DECK-.026,DECK+.347,stone,False)
    for x in (-178.107,-175.747,-173.363,-170.981,-168.592,-166.2,-163.802,-161.423,-159.056):
        face.rod(k,(x,.001,DECK+.079),(x,.017,DECK+.079),.055,m.grate,18)
        face.rod(k,(x,.014,DECK+.079),(x,.021,DECK+.079),.045,m.shadow,18)
    face.slab(k,RIGHT+.586,RIGHT+1.957,.003,-.029,DECK-.021,DECK+.336,stone)
    grass=mat('东沿干草坪',(.285,.253,.111),.938,detail=63,variation=.697)
    cuboid(s,west,36.133,-.093,-138.525,40.833,.087,grass)
    for i,(a,x,z) in enumerate(BASES):
        b=BASES[i+1][0] if i<2 else FRONT
        cuboid(s,x+.073,a,-.091,-138.529,b,.086,grass)
    cuboid(s,-142.641,FRONT-.001,-.081,-138.535,56.203,.087,grass)
    # Road and stair approach, with an open western turn.
    cuboid(s,LEFT-6.811,31.575,-.046,-134.23,36.133,.076,m.asphalt)
    cuboid(s,LEFT-1.112,36.133,-.048,west,42.254,GROUND-.009,m.asphalt)
    cuboid(s,LEFT-.952,42.06,-.061,west,44.131,GROUND-.002,m.ground)
    cuboid(s,LEFT-7.284,42.51,-.16,LEFT-.619,56.51,.088,grass)
    cuboid(s,LEFT-.684,44.174,.016,LEFT,59.449,GROUND,m.ground)
    cuboid(k,LEFT-.741,52.281,.14,LEFT,59.446,DECK-.153,m.rise)
    cuboid(k,LEFT-.772,52.28,DECK-.164,LEFT,59.451,DECK+.061,m.step)
    for y in (36.057,):
        g.box(-158.415,y,.082,47.49,.128,.075,m.silver)
    st.add(ZONE,'三层叠退石墙与深色旧痕',g,
           note='利用南侧正视与东南斜视配准三个端点，左端部分受树篱遮挡。')
    st.add(ZONE,'平台内侧分缝压顶及排水口',k)
    st.add(ZONE,'南侧入路与东南草地',s)
    rng=Random(230565)
    litter(t,m,rng,-181.73,HEAD+.06,-162.034,HEAD+.491,DECK+.001,386)
    for i in range(7):
        x=-180.227+i*3.271
        cuboid(t,x-.307,51.229,3.136,x+.31,51.469,3.213,m.silver)
        cuboid(t,x-.293,51.251,3.199,x+.291,51.453,3.223,m.earth)
    st.add(ZONE,'花台上浅盆和凳下碎叶',t)


def planting(st,m):
    g=Shape()
    rng=Random(420804)
    hedge(g,m,rng,-182.008,37.824,-153.807,39.476,.099,1.564,m.wine,.143)
    for j in range(9):
        shrub(g,m,rng,-181.+j*3.1,38.712,.132,.792,.802,1.566,m.lime,.31,.374)
    hedge(g,m,rng,-201.883,45.337,-195.864,46.716,.094,1.032,m.leaf,.074)
    st.add(ZONE,'沿街紫叶篱与西侧绿篱',g)
    g=Shape()
    for x,y,r,h,c in ((-175.736,41.073,1.069,2.117,m.leaf),(-179.811,45.723,1.583,1.519,m.lime),
                      (-174.481,45.294,1.116,1.16,m.lime),(-172.383,45.567,.611,1.019,m.wine),
                      (-170.171,45.684,1.182,1.054,m.lime),(-167.716,45.547,.797,1.227,m.wine),
                      (-165.681,45.081,1.237,1.266,m.lime),(-161.129,45.584,1.385,1.269,m.lime),
                      (-159.163,45.378,1.148,1.648,m.wine),(-157.667,45.62,1.015,1.427,m.lime)):
        shrub(g,m,rng,x,y,1.203 if y<44 else 2.177,r,r*.952,h,c,0.,1.53,.983)
    st.add(ZONE,'高低错落球形灌丛',g)
    g=Shape()
    for i,x in enumerate((-180.107,-177.614,-174.202,-171.864,-169.407,-166.978,
                          -164.52,-162.753,-160.967,-159.03,-157.347)):
        h=rng.uniform(.667,.921)
        y=rng.uniform(49.758,50.67) if i<10 else 50.817
        shrub(g,m,rng,x,y,3.146,h*.726,h*.708,h,m.leaf,0.,1.174,.912)
        g.rod((x,y,3.066),(x,y,3.499),.047,m.bark,7,.031)
    for j in range(251):
        x=rng.uniform(-181.643,-156.465)
        y=rng.uniform(48.434,49.727)
        if x<-180.889 and y>49.391:
            continue
        tuft(g,m,rng,x,y,3.144,rng.uniform(1.14,1.876),rng.choice((m.grass,m.grass,m.dry)))
    st.add(ZONE,'上部常绿球与多年生草丛',g)


def install(st,m):
    palette(m)
    forecourt(st,m)
    planting(st,m)
