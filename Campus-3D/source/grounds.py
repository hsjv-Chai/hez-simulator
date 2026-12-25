from mapplan import *
def plaza_area():
    return [(-49,32),(-44,27),(-23,16),(-18,8),(23,8),(26,18),(31,25),(49,25),(49,60),(38,64),(33,70),(26,70),(20,66),(16,62.25),(-17.4,62.25),(-28,69),(-49,49)]
def hardscape():
    group('08 铺地与道路/校园环路')
    part('校园路 · 沥青与花岗石路缘')
    cut=site.buffer(-.081)
    x,y,s=calib['pool_align']
    plaza=Polygon([(x+u*s,y+v*s) for u,v in plaza_area()])
    clear=structures.buffer(-.116).union(plaza.buffer(-.384))
    g=drive.intersection(cut).difference(clear)
    sidewalk=pavings.intersection(cut).difference(clear.union(g))
    poly(g,.01,'road',-.119)
    poly(sidewalk,.072,'path',-.115)
    curb=g.buffer(.168).difference(g)
    poly(curb.difference(plaza),.103,'cap',.011)
    poly(pavings.buffer(.056).difference(pavings).intersection(cut).difference(clear),.081,'coping',-.063)
    # Narrow warm-grey lines along drives, broken at intersections.
    roadedge=g.buffer(-.333).difference(g.buffer(-.411))
    poly(roadedge,.017,'kerbLine')
    part('入口硬地与楼前小径')
    blocks=[(-109.49,39.63,-62.89,61.888),(-36.891,74.843,33.343,91.274),(-37.341,110.127,33.447,123.644),(-39.661,84.274,-24.517,119.314),(-80.852,136.844,-17.386,163.282),(-67.134,190.072,-14.22,216.685),(-10.626,190.241,39.992,216.66),(-67.289,216.614,40.993,219.922),(31.866,177.268,44.767,203.839),(52.911,172.43,89.426,235.371),(85.358,181.993,102.572,230.557),(112.11,199.042,173.55,233.108),(99.441,58.36,110.66,193.172),(43.711,25.758,100.487,66.097),(56.744,67.331,114.603,164.653),(-121.69,103.984,-105.006,113.741),(-165.549,41.559,-134.9,114.343),(-184.49,53.138,-153.27,101.899),(-197.773,52.429,-182.863,89.252),(-227.665,86.115,-185.142,127.812),(-178.876,128.804,-136.119,153.431),(-227.452,16.352,-178.288,29.646),(-162.724,161.132,-135.856,181.176),(-216.691,161.972,-191.332,181.933),(209.432,22.811,251.606,70.411),(-130.214,171.536,-79.109,221.586),(-114.145,165.089,-87.268,180.413)]
    p=unary_union([bounds(*q) for q in blocks])
    p=p.union(Polygon([(-61.845,37.92),(-27.439,40.241),(-12.474,73.611),(-41.484,91.49),(-73.842,60.545)]))
    p=p.union(Polygon([(-131.565,117.15),(-111.414,100.49),(-91.473,110.442),(-81.723,130.48),(-92.448,152.831),(-131.984,151.231)]))
    p=p.difference(drive).buffer(.25,quad_segs=2).buffer(-.25,quad_segs=2)
    poly(p,.064,'granite',-.105)
    # Building access strips and connecting walks.
    for i,(pts,sw) in enumerate([
        ([(-14.151,108),(-14.563,96.057),(-14.569,88.02)],1.96),
        ([(20.74,89.207),(20.747,95.828),(21.753,106.983)],2.211),
        ([(27.838,88.174),(32.728,89.819),(34.527,94.04),(34.844,118.077),(49.504,129.837)],2.341),
        ([(32.687,80.549),(48.474,80.371)],2.538),
        ([(28.345,73.849),(28.348,77.011)],4.746),
        ([(-63.554,161.087),(-63.647,180.11)],2.418),
        ([(-86.97,132.389),(-86.811,163.283)],2.033),
        ([(-35.738,161.433),(-35.731,177.731)],2.18),
        ([(-10.662,166.204),(-10.568,181.453)],2.258),
        ([(17.032,163.118),(24.233,168.644),(31.507,169.284)],2.573),
        ([(46.393,123.414),(46.597,142.429)],2.497),
        ([(-193.935,165.16),(-182.364,153.611),(-178.063,143.038)],2.121),
        ([(-178.681,146.68),(-173.849,120.127),(-170.742,115.989),(-163.46,112.295)],3.178),
        ([(156.178,199.748),(165.159,198.343),(177.313,192.631),(186.637,198.617)],2.426),
        ([(43.376,68.695),(56,72.297),(59.664,74.396)],2.123),
        ([(-56.814,39.05),(-60.756,37.437),(-105.654,37.211),(-114.023,44.898),(-114.031,54.894)],2.837)
        ]):
        a=path2(pts,sw).difference(drive)
        poly(a,.091+.001*i,'path',-.086)
    part('消防标线与井盖')
    for x,y,a in [(50.773,103,.003),(66.572,167.957,pi*.5),(-53.232,181.222,pi*.5),(-132.963,152.83,.013),(109.036,196.364,.006),(-174.829,32.408,pi*.5)]:
        with local(x,y,.031,a):
            for yy in span(-1.727,1.727,7):box(0,yy,0,5.433,.278,.014,'softLine')
    for x,y in [(51.18,124),(51.76,98.41),(51.63,82.59),(91.89,167.91),(36.6,167.92),(-52.49,180.16),(-75.17,193.4),(-11.346,207.51),(-26.556,225.015),(107.715,210.013),(70.2,22.036),(-73.612,25.021),(-133.1,77.585),(-133.311,123.741),(-132.725,212.882),(-171.813,182.238),(-202.376,126.146)]:
        tube(x,y,.009,.035,.36,'iron',20)
        circle(x,y,.289,.037,.023,'steel',20)
        for dx in np.arange(-.224,.225,.115):box(x+dx,y,.039,.026,.38,.018,'gutter')
    part('变坡处 · 盲道与缓坡')
    with local(140.24,198.387):
        ribbon([(-14.96,2.421),(-9.624,-1.316),(8.122,-1.316),(11.674,1.584)],.086,.126,'yellow')
        ribbon([(-22.592,-2.981),(-14.96,2.421)],.068,.103,'yellow')
    # Paving over the underpass and transitions through the gate.
    for a,b,z in [(-136.241,-110.247,.086),(-226.844,-177.707,.075)]:
        rect(a,14.007,b,17.923,-.012,z,'granite')
    rect(-19.362,11.731,23.57,20.884,-.112,.056,'square')
    rect(-20.71,16.149,24.25,25.639,-.13,.064,'square')
    # Walkable edge around the sand pit.
    poly(stad.buffer(1.61).difference(stad.buffer(.376)).difference(g),.046,'courtB',-.012)

def plaza():
    group('01 南门与水景/广场铺装')
    part('广场 · 浅灰花岗石')
    px,py,s=calib['pool_align']
    with local(px,py,0,0,s):
        main=plaza_area()
        area=Polygon(main)
        poly(area,.079,'granite',.008)
        # Recover the direction, pitch, and phase of the inlaid strips at ground
        # level. A white square interrupting each intersection is visible at 40 s.
        from shapely.affinity import rotate,translate
        from shapely.prepared import prep
        setting=json.loads((ref/'plaza.json').read_text())
        pitch=setting['period']
        off_u,off_v=setting['offsets']
        rad=radians(setting['angle'])
        part('广场 · 斜铺花岗石与十字嵌带')
        centre=(.305,42.055)
        foot=area.buffer(-.12).difference(bounds2(*centre,18.615,18.615))
        cut=rotate(translate(foot,-centre[0],-centre[1]),-rad,origin=(0,0),use_radians=True)
        field=prep(cut)
        def runs(start,end,offset):
            # One strip, three large slabs. Shallow, deliberately irregular joints.
            edges=[-.5,.5,2.5,4.5,6.5]
            for k in range(math.floor((start-offset)/pitch)-1,math.ceil((end-offset)/pitch)+1):
                for j in range(4):
                    yield (offset+pitch*(k+edges[j]/7)+.005,offset+pitch*(k+edges[j+1]/7)-.005,j==0)
        x0,y0,x1,y1=cut.bounds
        r=random.Random(7598)
        with local(*centre,angle=rad):
            for y,yy,strip_y in runs(y0,y1,off_v):
                for x,xx,strip_x in runs(x0,x1,off_u):
                    slab=bounds(x,y,xx,yy)
                    if not field.intersects(slab):continue
                    q=r.random()
                    if strip_x and strip_y:col='tilePale'
                    elif strip_x or strip_y:col='granite' if q<.77 else 'tileDull' if q<.958 else 'square'
                    else:col='tilePale' if q<.199 else 'tileDull' if q<.434 else 'square'
                    if field.covers(slab):panel(x,y,xx,yy,.084,col)
                    else:poly(cut.intersection(slab),.084,col)
        # The inset drain next to the NE corner is visible from both sides of
        # the pool. The four stone stops at the corners belong to the basin.
        with local(14.43,47.74,0,rad):
            box(0,0,.088,.604,.604,.026,'poolGutter')
            for t in span(-.264,.264,9):box(t,0,.103,.025,.564,.019,'iron')
            for t in (-.237,0,.237):box(0,t,.113,.565,.025,.014,'darkMetal')
def build():
    group('08 铺地与道路')
    part('场地基底')
    poly(site,-.081,'grass',-1.182,'soil')
    hardscape()
    plaza()
