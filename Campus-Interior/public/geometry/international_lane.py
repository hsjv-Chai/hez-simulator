# SPDX-License-Identifier: GPL-3.0-or-later
"""Approaches in the east court, clipped hedges and painted lane beside the music hall."""
from random import Random
from math import sin, cos, tau
from kit import Shape, d
from survey_parts import cuboid, section, require, tree
from international_parts import PREFIX, mat
from international_street import LINE, INNER, REAR, CORNER, FAR
from international_green import palette, tuft, hedge, litter
from international_weather import tint

ZONE='东沿·道路与绿篱'
BREAKS=((59.553,61.809),(69.617,73.541),(86.743,89.469),(99.431,101.938))
SPLIT=-136.461
# Leave the surveyed apron to gallery_forecourt. The two estimated transitions
# terminate at the painted ends, outside the raised bank and the planted island.
# Rows are northing, left and right paint edges, finish level in world metres.
APRON_X=-140.27
SOUTH=((46.87,-132.722,-130.242,.107),(69.65,-132.722,-130.242,.107),
       (72.72,-132.976,-130.496,.115),(76.12,-133.798,-131.318,.116),
       (80.29,-134.932,-132.452,.116),(83.86,-135.477,-132.997,.116),
       (87.86,-135.762,-133.282,.116),(90.37,-136.084,-133.604,.116),
       (92.35,-136.732,-134.252,.116),(94.62,-138.221,-135.741,.116),
       (96.79,-139.657,-137.177,.121),(97.74,-140.072,-137.592,.13),
       (98.28,-140.151,-137.671,.134),(98.721,-140.151,-137.671,.138))
NORTH=((115.817,-140.853,-139.827,.128),(116.49,-140.781,-139.428,.125),
       (117.56,-140.265,-138.187,.119),(119.73,-138.735,-136.255,.116),
       (121.81,-137.391,-134.911,.111),(123.31,-136.976,-134.496,.107),
       (124.31,-136.89,-134.41,.107),(151.864,-136.89,-134.41,.107),
       (155.387,-136.76,-134.28,.107),(161.376,-135.262,-132.782,.107))


def at(rows,y):
    for (a,*start),(b,*end) in zip(rows,rows[1:]):
        if a<=y<=b:
            return tuple(u+(v-u)*(y-a)/(b-a) for u,v in zip(start,end))
    raise ValueError(y)


def verge(y):
    # Ease the hedge back before the portico. The first three openings stay fixed.
    return min(SPLIT,at(SOUTH,min(y,SOUTH[-1][0]))[0]-.494)


def finish_level(x,y,z):
    # The final 2 m inherit the slight crossfall at the south end of the apron.
    if 96.79<y<=SOUTH[-1][0]:
        return z+((x+140.151)*.01035-.010)*((y-96.79)/(SOUTH[-1][0]-96.79))
    return z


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
    cuboid(g,-138.533,35.952,-.081,-130.212,46.87,.098,concrete)
    cuboid(g,-140.201,161.376,-.084,-132.75,163.547,.097,concrete)
    # Do not paint through the r17 forecourt, its drain, grass or kerb.
    for rows in (SOUTH,NORTH):
        south=rows is SOUTH
        for a,b in zip(rows,rows[1:]):
            def ribbon(shape,edges,top,bottom,finish):
                ends=[edges(*r[:3]) for r in (a,b)]
                xy=[(ends[i][j],r[0],r[3]) for i,j,r in ((0,0,a),(0,1,a),(1,1,b),(1,0,b))]
                base=[(x,y,finish_level(x,y,z)) for x,y,z in xy]
                shape.shell([(x,y,z+bottom) for x,y,z in base],[(x,y,z+top) for x,y,z in base],finish)
            def road(y,x,X):
                if south:
                    return min(-138.533,x-.54),X+.031
                return min(-140.201,x-.25),max(-133.698,X+.031)
            ribbon(g,road,-.009,-.193,concrete)
            ribbon(k,lambda y,x,X:(x,X),0.,-.011,blue)
            ribbon(k,lambda y,x,X:(x,x+.086),.002,-.002,mark)
            if south:
                ribbon(g,lambda y,x,X:(X+.029,X+(.132 if y>=97.74 else .367)),.009,-.201,m.edge)
    for i in range(7):
        y=123.775+4.032*i
        x,X,z=at(NORTH,y)
        k.box((x+X)*.5,y,z+.001,X-x,.083,.003,mark)
    for rows in (SOUTH,NORTH):
        y=rows[0][0]+.13
        while y<rows[-1][0]:
            x,X,z=at(rows,y)
            left=verge(y) if rows is SOUTH else -139.991
            if x-left>.13:
                k.box((x+left)*.5,y,finish_level((x+left)*.5,y,z)-.009,x-left,.01,.003,m.joint)
            y+=4.1
    cover(k,m,-135.64,70.72,.109,.221)
    st.add(ZONE,'混凝土车道与路沿',g)
    st.add(ZONE,'蓝色地坪白边横线与井盖',k,
           note='东沿蓝道和横线按实拍。让出正行亭草坡，接入音乐厅前坪两端。弯度、变宽与高差为推定。')


def returns(st,m,rng):
    g,k=Shape(),Shape()
    grass=mat('浅院枯草',(.216,.168,.077),.94,detail=104,variation=.768)
    tint(grass,'ib_weather_field',.649,(.516,.497,.376),ramp=(.305,.611))
    # Keep the verge above the .106 m coping of the original campus road.
    # Follow the new bend up to the apron instead of leaving a triangle of asphalt.
    from gallery_surface import PREFIX as lake
    sod=d.materials[lake+'短草与裸土']
    cuboid(g,CORNER,56.163,-.17,SPLIT,INNER,.111,grass)
    cuboid(g,LINE-.12,INNER,-.094,SPLIT,89.583,.111,grass)
    nodes=sorted({89.583,REAR,*(r[0] for r in SOUTH if r[0]>89.583)})
    def bank(start):
        margin=.30 if start<=96.79 else .112
        return at(SOUTH,start)[1]+margin
    for y,Y in zip(nodes,nodes[1:]):
        west=LINE-.12 if y<REAR else CORNER
        section(g,[(west,y),(verge(y),y),(verge(Y),Y),(west,Y)],-.096,.111,grass)
        section(g,[(bank(y),y),(-131.457,y),(-131.457,Y),(bank(Y),Y)],-.132,.114,sod)
    cuboid(g,CORNER,SOUTH[-1][0],-.096,APRON_X,FAR,.111,grass)
    cuboid(g,-143.381,FAR,-.131,-139.977,134.432,.103,grass)
    cuboid(g,-142.132,134.432,-.137,-139.978,147.491,.103,grass)
    cuboid(g,-141.136,147.491,-.091,-139.982,163.211,.102,grass)
    for j,(lower,upper) in enumerate(BREAKS):
        y=lower+.33
        Y=upper-.33
        west=LINE if j in (1,2) else -140.586
        if j==3:
            cuboid(g,-140.586,y,.039,APRON_X,Y,.119,m.ground)
            continue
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
    beds=(((50.234,59.438,-138.58,SPLIT),(61.924,69.485,-138.58,SPLIT)),
          ((73.613,86.65,-138.58,SPLIT),(89.583,97.693,-138.58,SPLIT)),
          ((105.402,110.863,-142.44,-141.136),(111.137,117.257,-143.08,-141.214),
           (117.419,121.329,-142.688,-140.873),(121.49,132.997,-141.233,-138.756)),
          ((133.166,147.262,-140.925,-138.756),(147.626,158.229,-141.,-139.417)))
    for n,spans in enumerate(beds):
        g=Shape()
        for i,(a,b,x,X) in enumerate(spans):
            first=len(g.verts)
            hedge(g,m,rng,x,a,X,b,.119,rng.uniform(1.641,1.797),m.leaf,.063)
            if (n,i)==(1,1):
                # Move both foliage and bed together along the bend.
                def shift(u,y):
                    right=verge(y)
                    return right+(u-X)*min(1.,(right+141.179)/(X-x))
                g.verts[first:]=[(shift(u,y),y,z) for u,y,z in g.verts[first:]]
                nodes=[a-.047]+[r[0] for r in SOUTH if a<r[0]<b]+[b+.052]
                for low,high in zip(nodes,nodes[1:]):
                    section(g,[(shift(u,y),y) for u,y in
                               ((x+.067,low),(X-.027,low),(X-.027,high),(x+.067,high))],.041,.156,m.rise)
            else:
                cuboid(g,x+.067,a-.047,.041,X-.027,b+.052,.156,m.rise)
        st.add(ZONE,'东路修剪绿篱'+str(n+1),g,
               note='按两座门厅和凹院开口留出四段通道。远端绿篱按余量收窄。')


def install(st,m):
    palette(m)
    rng=Random(313514)
    drive(st,m)
    returns(st,m,rng)
    greenery(st,m,rng)

def verify(sc,initial):
    """Read both lane ends against the actual apron, not just the road by itself."""
    from math import ceil
    from mathutils import Matrix
    import gallery_forecourt as apron, gallery_wood as wood
    from international_site import BANK, ROADSIDE
    obs=sc.objects
    for key in BANK:
        ob=obs[wood.TAG+'亭边'+key]
        require(key not in obs and PREFIX+key not in obs and ob.data==initial.objects[key].data,
                'Duplicate or missing bank tree '+key)
    for key,(x,z) in ROADSIDE.items():
        p=obs[PREFIX+key].matrix_world.translation
        require(abs(p.x-x)<.001 and abs(p.z-z)<.001,'Roadside tree '+key)
    names=[apron.TAG+apron.FLOOR,apron.TAG+apron.KERB,apron.TAG+apron.DRAIN,wood.TAG+wood.MOUND,
           '校园路 · 沥青与花岗石路缘',PREFIX+'校园灯.025','校园灯.026',
           PREFIX+'混凝土车道与路沿',PREFIX+'蓝色地坪白边横线与井盖',
           PREFIX+'两翼门道及凹院浅坪',PREFIX+'北厅悬挑白梁及门洞']
    names.extend(PREFIX+'东路修剪绿篱'+str(i) for i in range(1,5))
    names.extend(PREFIX+k for k in ROADSIDE)
    names.extend(wood.TAG+'亭边'+k for k in BANK)
    names.extend(wood.TAG+'林下·蓝线'+k for k in '一二三四')
    surf=tree([obs[name] for name in names],Matrix.Identity(4))
    samples=0
    def probe(x,y,z,eps=.004):
        nonlocal samples
        hit=surf.ray_cast((x,y,z+1.95),(0.,0.,-1.),2.)[0]
        require(hit is not None and abs(hit.z-z)<eps,('East lane seam',x,y,z,hit))
        samples+=1
        return hit.z
    step=0.
    for rows,sign in ((SOUTH,1),(NORTH,-1)):
        for a,b in zip(rows,rows[1:]):
            n=ceil((b[0]-a[0])/.1)
            for i in range(n):
                y=a[0]+(b[0]-a[0])*(i+.5)/n
                x,X,z=at(rows,y)
                for offset in (.14,.5,.86):
                    u=x+(X-x)*offset
                    probe(u,y,finish_level(u,y,z))
        y,x,X,z=rows[-1] if sign==1 else rows[0]
        for offset in (.14,.5,.86):
            u=x+(X-x)*offset
            h=finish_level(u,y,z)
            inside=probe(u,y-.012*sign,h)
            outside=probe(u,y+.012*sign,h)
            step=max(step,abs(inside-outside))
    # Old asphalt and its stone stripe must remain buried on both sides of the turn.
    for x,y,z in ((-140.58,77.,.111),(-134.62,95.,.114),(-135.4,96.79,.114)):
        ground=surf.ray_cast((x,y,.15),(0.,0.,-1.),.18)[0]
        require(ground is not None and abs(ground.z-z)<.002,('Old road exposed',x,y,ground))
    # Walk the existing apron between the two joins, around the drain and island.
    route=((-138.911,98.73),(-138.866,105.12),(-139.258,107.68),(-140.207,109.49),
           (-140.34,111.36),(-140.34,115.807))
    for (x,y),(X,Y) in zip(route,route[1:]):
        n=ceil((Y-y)/.1)
        for i in range(n):
            t=(i+.5)/n
            for offset in (-.29,0.,.29):
                u=x+(X-x)*t+offset
                v=y+(Y-y)*t
                probe(u,v,apron.height(u,v),.006)
    return dict(bank_trees=len(BANK),roadside_trees=len(ROADSIDE),samples=samples,
                max_join_m=round(step,4))
