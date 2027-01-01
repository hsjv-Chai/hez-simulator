# SPDX-License-Identifier: GPL-3.0-or-later
"""Approaches in the east court, clipped hedges and painted lane beside the music hall."""
from random import Random
from math import sin, cos, tau
from kit import Shape
from survey_parts import cuboid, section
from international_parts import mat
from international_street import LINE, INNER, REAR, CORNER, FAR
from international_green import palette, tuft, hedge, litter
from international_weather import tint

ZONE='东沿·道路与绿篱'
BREAKS=((59.553,61.809),(69.617,73.541),(86.743,89.469),(99.431,101.938))
SPLIT=-136.461
# At the join the existing auditorium apron is retained at its original elevation.
# Ease the painted strip westward before that apron rather than cutting into its steps.
BENDS=((46.87,-132.722),(96.875,-132.722),(98.541,-132.837),(100.35,-133.517),
       (104.885,-136.367),(105.878,-136.766),(106.751,-136.89),
       (151.864,-136.89),(155.387,-136.76),(161.376,-135.262))
WIDTH=2.48


def cover(g,m,x,y,z,r):
    g.rod((x,y,z-.012),(x,y,z+.002),r,m.grate,40)
    g.rod((x,y,z+.001),(x,y,z+.004),r*.88,m.asphalt,40)
    for i in range(22):
        c,s=cos(i*tau/22),sin(i*tau/22)
        g.rod((x+r*c*.624,y+r*s*.624,z+.004),
              (x+r*c*.757,y+r*s*.757,z+.004),.005,m.grate,5)
    for a in (-.41,.41):
        g.box(x+r*a,y,z+.005,.017,.061,.002,m.grate)


def drive(st,m):
    g,k=Shape(),Shape()
    concrete=mat('细刷混凝土',(.347,.322,.281),.816,detail=78,variation=.41)
    tint(concrete,'ib_weather_drive',.913,(.428,.412,.394),ramp=(.264,.591))
    blue=mat('东沿蓝色场漆',(.091,.165,.294),.648,detail=71,variation=.341)
    tint(blue,'ib_weather_coating',1.274,(.644,.602,.611),ramp=(.258,.646))
    mark=mat('路面白漆',(.725,.691,.609),.697,detail=77,variation=.331)
    cuboid(g,-138.533,35.952,-.081,-130.212,106.752,.098,concrete)
    cuboid(g,-140.201,99.005,-.084,-133.698,163.547,.097,concrete)
    cuboid(g,-130.215,46.534,-.092,-129.875,105.831,.116,m.edge)
    for (a,x),(b,X) in zip(BENDS,BENDS[1:]):
        def strip(u,v,z,finish):
            section(k,[(x+u,a),(x+v,a),(X+v,b),(X+u,b)],.099,z,finish)
        strip(0.,WIDTH,.107,blue)
        strip(0.,.086,.109,mark)
    for i in range(10):
        k.box(-136.89+WIDTH*.5,111.679+4.032*i,.109,WIDTH,.083,.003,mark)
    for i in range(28):
        y=47.+i*4.1
        x=-132.772 if y<=98.54 else (-136.931 if y>=105.878 else -134.448)
        X=SPLIT if y<102 else -139.991
        k.box((x+X)*.5,y,.098,x-X,.01,.003,m.joint)
    # Two covers along the edge. The northern one follows the adjusted centreline.
    cover(k,m,-135.31,104.29,.107,.353)
    cover(k,m,-135.64,70.72,.098,.221)
    st.add(ZONE,'混凝土车道与路沿',g)
    st.add(ZONE,'蓝色地坪白边横线与井盖',k,
           note='东沿实拍可辨蓝线及横向分段。北端为与现有音乐厅门前旧影地坪相接的估计过渡，未改礼堂。')


def returns(st,m,rng):
    g,k=Shape(),Shape()
    grass=mat('浅院枯草',(.216,.168,.077),.94,detail=104,variation=.768)
    tint(grass,'ib_weather_field',.649,(.516,.497,.376),ramp=(.305,.611))
    cuboid(g,CORNER,56.163,-.17,SPLIT,INNER,.102,grass)
    cuboid(g,LINE-.12,INNER,-.094,SPLIT,REAR,.105,grass)
    cuboid(g,CORNER,REAR,-.096,-136.468,FAR,.101,grass)
    cuboid(g,-143.381,FAR,-.131,-139.977,134.432,.103,grass)
    cuboid(g,-142.132,134.432,-.137,-139.978,147.491,.103,grass)
    cuboid(g,-141.136,147.491,-.091,-139.982,163.211,.102,grass)
    for j,(lower,upper) in enumerate(BREAKS):
        y=lower+.33
        Y=upper-.33
        west=LINE if j in (1,2) else -140.586
        cuboid(g,west,y,.039,SPLIT,Y,.119,m.ground)
        for sign,z in ((-1,y),(1,Y)):
            cuboid(g,west,z-.064,.058,SPLIT,z+.064,.173,m.edge)
            # Small grated drains at the ends of the hedge.
            k.box(SPLIT+.062,z+sign*.297,.104,.234,.458,.016,m.grate)
            for n in range(13):
                k.box(SPLIT+.061,z+sign*.297-.191+.032*n,.114,.196,.016,.005,m.shadow)
        for n in range(1,round((SPLIT-west)/2.65)):
            k.box(west+n*2.65,(y+Y)*.5,.119,.009,Y-y,.003,m.joint)
    cover(k,m,-141.819,71.249,.119,.298)
    for i in range(443):
        y=rng.uniform(73.605,86.606)
        x=rng.uniform(LINE+.091,-138.635)
        if 77.684<y<82.118 and x<-149.115:
            continue
        tuft(k,m,rng,x,y,.105,rng.uniform(.315,.841),m.dry if i%6 else m.grass)
    litter(k,m,rng,-144.381,70.113,-137.312,73.071,.121,66)
    st.add(ZONE,'两翼门道及凹院浅坪',g)
    st.add(ZONE,'两翼排水方箅与院内小草',k)


def greenery(st,m,rng):
    cuts=((50.234,59.438),(61.924,69.485),(73.613,86.65),(89.583,99.331))
    for n,spans in enumerate((cuts[:2],cuts[2:],((102.017,110.863),(111.137,132.997)),
                              ((133.166,147.262),(147.626,158.229)))):
        g=Shape()
        for i,(a,b) in enumerate(spans):
            x,X=((-138.58,SPLIT) if n<2 else
                 ((-140.925,-138.756) if a<147.4 else (-141.0,-139.417)))
            if a>108 and a<133:
                x=-141.233
            hedge(g,m,rng,x,a,X,b,.119,rng.uniform(1.641,1.797),m.leaf,.063)
            cuboid(g,x+.067,a-.047,.041,X-.027,b+.052,.156,m.rise)
        st.add(ZONE,'东路修剪绿篱'+str(n+1),g,
               note='按两座门厅和凹院开口留出四段通道。远端绿篱按余量收窄。')


def install(st,m):
    palette(m)
    rng=Random(313514)
    drive(st,m)
    returns(st,m,rng)
    greenery(st,m,rng)
