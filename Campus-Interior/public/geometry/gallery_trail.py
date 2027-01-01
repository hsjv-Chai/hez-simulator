# SPDX-License-Identifier: GPL-3.0-or-later
"""From the green lamp to the seated scholar. Only the integrated walk in 31.

Use a separate stake-out for each end of the long video loop. The pavement
takes up the residual between the terrace, the engraved stone, the old bridge
abutment and the bench; none of those landmarks is dragged along with it.
"""
from math import cos, sin, pi, hypot, floor
from random import Random
import numpy as np
from mathutils import Vector, Matrix

from kit import Shape, d, scene, bpy
from survey_parts import clone, cut_components, place, require, transform
from gallery_surface import PREFIX, stone
from gallery_junction import rings, block
from gallery_cases import splice

FLAG_CUTS = ((1724,3456),(6308,7168),(9200,9284))
SEAT_CUTS = ((400,600),(696,744))
LINK = '桥头峰石间的步道'
SOCKET = '临湖石凳基座'
GRASSES = ('临水小径 · 沿阶草与花木','树下石径 · 两侧麦冬')
ENTRY = (-75.234,-73.405)
CENTRE = (-73.6821,114.6463)
AZIMUTH = -.2872036732
BED = '湖畔汀步·苔缝与砂床'
STONE = '湖畔汀步·错缝花岗石'
PEBBLES = '桥头·卵石路'
BASE = '桥头·潮土与草缝'
SLOPE = '湖畔汀步·两侧草坡'
NOTE = '石碑、坐像、廊前路缘分别按近处镜头校准。沿路用错缝长短板，弯度、板缝及标高在几处定位之间拟合。'
BENCHES = ((-76.176,122.461,-.239,'碑后'),(-81.409,109.548,-.366,'回弯'))
BOLLARDS = ((-75.388,124.014,.184),(-80.812,116.421,.18))


def add(st, label, shape, note=NOTE, group='湖畔石径'):
    return st.add(group,label,shape,(0.,0.,0.),note=note)


def retain(swaps):
    """Clear only complete islands; the other abutment and bridge stay put."""
    src = scene('01')
    ob = clone(LINK,PREFIX+'桥头·保留南端步道')
    require(len(ob.data.vertices)==1576 and
            (ob.matrix_world@ob.data.vertices[737].co-Vector((-74.292,126.82,.19))).length<.019,
            'Bridge landing changed')
    cut_components(ob,range(680,1576),1576)
    swaps[LINK] = ob
    require(len(src.objects[SOCKET].data.vertices)==32,'Bench slab changed')
    swaps[SOCKET] = None
    # The imported pencil tufts form one shared mesh per strip. Remove whole
    # disconnected leaves just inside the redrawn site, never cut a blade.
    for j,name in enumerate(GRASSES):
        ob = clone(name,PREFIX+'保留南岸地被'+str(j+1))
        verts = ob.data.vertices
        p = np.array([ob.matrix_world@v.co for v in verts])
        chosen = ((p[:,0]<-70.6) & (p[:,1]>109.05) & (p[:,1]<141.49) |
                  (p[:,0]<-65.02) & (p[:,1]>122.1))
        edges = np.empty((len(ob.data.edges),2),'i')
        ob.data.edges.foreach_get('vertices',edges.ravel())
        while True:
            cut = edges[chosen[edges[:,0]]!=chosen[edges[:,1]]]
            if not len(cut):
                break
            chosen[cut.ravel()] = True
        ids = np.flatnonzero(chosen)
        require(100<len(ids)<len(verts)*.86,'South bank protected')
        cut_components(ob,ids.tolist(),len(verts))
        swaps[name] = ob
    # These were low-detail clumps across the chair legs and through the
    # bench. Keep the source layout, including its links, in 01.
    keys = ['湖畔修剪花木'+('.%03d'%k if k else '') for k in (0,1,2,3,4,5,8,9)]
    keys += ['灌木 · 樟.%03d'%k for k in (190,191,192,193,194)]
    for key in keys:
        require(key in src.objects and key not in swaps,'Old bank '+key)
        swaps[key] = None


def world(u,v):
    return Vector((CENTRE[0]+cos(AZIMUTH)*u-sin(AZIMUTH)*v,
                   CENTRE[1]+sin(AZIMUTH)*u+cos(AZIMUTH)*v))


def rows():
    """Paired left and right edges from the southern path to the terrace."""
    # u runs towards the seat, v along it. End the south bed at the front
    # of the carved stone. The next course fans out in front of the figure.
    data = [(-5.589,-5.309,-3.92,-5.519),(-5.61,-4.89,-3.881,-5.068),
            (-5.618,-4.468,-3.866,-4.616),(-5.625,-4.047,-3.862,-4.163),
            (-5.621,-3.619,-3.844,-3.713),(-5.619,-3.184,-3.868,-3.26),
            (-5.631,-2.759,-3.903,-2.815),(-5.663,-2.314,-3.958,-2.361)]
    grid = [(world(a,b),world(c,d),.199+.002*i) for i,(a,b,c,d) in enumerate(data)]
    # The long seams in the foreground are square to the bench. The tip
    # of the suspended shoe is clear. The two stone legs land on buried pads.
    grid.append((grid[-1][0],world(-.484,-2.397),grid[-1][2]))
    for i,(u,v) in enumerate(((-5.704,-.443),(-5.731,-.406),(-5.751,-.388),
            (-5.77,-.374),(-5.765,-.366),(-5.75,-.355),(-5.727,-.367),
            (-5.683,-.391),(-5.612,-.434),(-5.505,-.498),(-5.389,-.544),
            (-5.231,-.578),(-5.053,-.595),(-4.861,-.604),(-4.657,-.615),
            (-4.472,-.668),(-4.313,-.78),(-4.204,-.962),(-4.147,-1.236),
            (-4.116,-1.57),(-4.109,-1.947),(-4.099,-2.259),(-4.073,-2.426))):
        b = -2.314+(i+1)*.403
        grid.append((world(u,b),world(v,b-.083+.003*i),.2153))
    # Fulcrum at the marker fork. Preserve the two clearances in the stone's
    # own frame, then ease the accumulated drift back into the upper bend.
    knots = (
        (-74.533,122.716,.862,.229,.214),
        (-74.34,124.24,.834,.103,.212),
        (-74.292,125.853,.814,-.01,.215),
        (-74.315,127.48,.802,-.06,.217),
        (-74.273,129.091,.792,.084,.219),
        (-74.034,130.71,.794,.169,.224),
        (-73.74,132.312,.794,.143,.23),
        (-73.546,133.918,.796,.031,.234),
        (-73.618,135.109,.799,-.149,.236),
        (-73.852,136.257,.818,-.271,.235),
        (-74.246,137.515,.872,-.247,.222))
    initial = (grid[-1][0]+grid[-1][1])*.5
    half = (grid[-1][1]-grid[-1][0])*.5
    prev = (*initial,half.length,-half.y/half.x,grid[-1][2])
    for target in knots:
        n = max(1,round((target[1]-prev[1])/.408))
        for j in range(1,n+1):
            x,y,w,s,h = [a+(b-a)*j/n for a,b in zip(prev,target)]
            span = Vector((1.,-s)).normalized()*w
            a = Vector((x,y))
            grid.append((a-span,a+span,h))
        prev = target
    from gallery_terrace import curb
    grid.append((Vector((ENTRY[0],curb(ENTRY[0])+.016)),
                 Vector((ENTRY[1],curb(ENTRY[1])+.016)),.211))
    # The stake-out at the back of the little bench belongs to the
    # lower loop. Its leading foot falls beyond the preceding narrow run.
    # Widen this edge at the sitting place; carry the other edge past
    # the first yellow crown and ease into the ordinary path at the fork.
    for j in range(20,39):
        a,b,z = grid[j]
        shift = float(np.interp(j,[20,24,28,31,32,34,36,38],
                                 [0.,.09,.184,.308,.398,.329,.116,0.]))
        extra = float(np.interp(j,[20,23,25,28,31,34,35,38],
                                 [0.,.159,.28,.5,.756,.389,.15,0.]))
        grid[j] = (a+Vector((-shift,0.)),b+Vector((extra,.05*extra)),z)
    return grid


def interpolate(row,t):
    return row[0].lerp(row[1],t)


def flags(st):
    mats = [d.materials[PREFIX+'汀步花岗石'+str(j)] for j in range(4)]
    moss = stone('苔缝灰土',(.343,.276,.114),.72,.377)
    g,bed = Shape(),Shape()
    grid = rows()
    rng = Random(5328)
    total = 0
    for i,(a,b) in enumerate(zip(grid,grid[1:])):
        if i==7:
            continue
        south,north = a[2],b[2]
        p,q = a[0],a[1]
        t,r = b[0],b[1]
        corners = [p,q,r,t]
        heights = [south,south,north,north]
        require(all((p1-p0).cross(p2-p1)>.02 for p0,p1,p2 in
                    zip(corners,corners[1:]+corners[:1],corners[2:]+corners[:2])),
                'Folded stone course '+str(i))
        layers = [[(*x,l-.071) for x,l in zip(corners,heights)],
                  [(*x,l-.0059) for x,l in zip(corners,heights)]]
        rings(bed,layers,moss)
        width = ((q-p).length+(r-t).length)*.5
        spans = [0.]
        if width>2.25:
            # Stagger the header. The even courses begin with half a flag.
            length = rng.uniform(1.09,1.36)
            k = length*(.548 if i%2 else .931)
            while width-k>.493:
                spans.append(k/width)
                k += rng.uniform(1.09,1.374)
        elif i not in (1,5,32,43,54):
            spans.append(rng.uniform(.289,.428) if i%2 else rng.uniform(.571,.705))
        spans.append(1.)
        for u,v in zip(spans,spans[1:]):
            gap = rng.uniform(.014,.025)/width
            x,y = u+gap,v-gap
            left,right = interpolate(a,x),interpolate(a,y)
            back,front = interpolate(b,x),interpolate(b,y)
            lo,hi = rng.uniform(.032,.052),rng.uniform(.03,.051)
            loop = [left.lerp(back,lo),right.lerp(front,lo),
                    front.lerp(right,hi),back.lerp(left,hi)]
            h = .5*(south+north)+rng.uniform(-.0017,.0017)
            block(g,loop,h-.064,h,mats[rng.randrange(4)],rng.uniform(.0017,.0038))
            total += 1
    item = add(st,STONE,g)
    item['板数'] = total
    add(st,BED,bed)
    return grid

# Centre, half width and tangent at the compacted earth transition. Ease the
# last shoulder down under the upstream end of the existing J2 pebble patch.
FORK = ((-73.532,125.48,.974,-.061,.209),
        (-72.799,125.331,.891,-.227,.207),
        (-71.538,124.96,.816,-.31,.203),
        (-70.16,124.591,.741,-.207,.201),
        (-68.656,124.336,.74,-.17,.196),
        (-67.106,124.06,.756,-.191,.192),
        (-66.173,123.847,.766,-.324,.19),
        (-65.57,123.56,.747,-.61,.19),
        (-65.043,123.01,.704,-1.36,.191),
        (-64.653,122.377,.698,-1.67,.158))


def banks():
    for x,y,w,k,h in FORK:
        n = Vector((-k,1.)).normalized()*w
        v = Vector((x,y))
        yield (v-n,v+n,h)


def pebbles(st):
    g,soil = Shape(),Shape()
    rng = Random(53126)
    # Broken runs of pebbles across the path, interrupted by strips of worn
    # soil and grass. Vary both the contact patch and the exposed part.
    earth = stone('卵石缝苔砂',(.179,.151,.089),.753,.467)
    colours = [stone('溪卵'+str(i),c,.78,.369,.00076)
               for i,c in enumerate(((.258,.202,.146),(.31,.313,.298),(.115,.107,.085),
                                      (.395,.363,.288),(.125,.104,.072),(.24,.227,.203)))]
    bank = list(banks())
    total = 0
    j = 0
    for a,b in zip(bank,bank[1:]):
        near,far = a[:2]
        end,tip = b[:2]
        outline = [near,end,tip,far]
        z = [a[2],b[2],b[2],a[2]]
        rings(soil,[[(*x,h-d) for x,h in zip(outline,z)] for d in (.122,.008)],earth)
        n = max(3,round(((near+far-end-tip)*.5).length/.063))
        for k in range(n):
            t = (k+.5)/n
            j += 1
            p,q = near.lerp(end,t),far.lerp(tip,t)
            span = q-p
            height = (1.-t)*a[2]+t*b[2]
            if height<.166:
                continue
            length = span.length
            across = span.normalized()
            along = Vector((across.y,-across.x))
            u = rng.uniform(.021,.081)
            while u<length-.044:
                pitch = rng.uniform(.049,.103)
                centre = p+u*across+along*rng.uniform(-.01,.01)
                u += pitch
                x,y = centre
                if (rng.random()<(.14+.22*sin(8*x+2*y)+.135*sin(11*y-2*x)
                                  +(.205 if j%7 in (0,6) else 0.)) or x<-73.462):
                    continue
                dirs = []
                aa,bb = rng.uniform(.016,.029),pitch*rng.uniform(.36,.49)
                angle = rng.uniform(-.5,.5)
                for f in range(7):
                    r = f*(2*pi/7)+rng.uniform(-.114,.114)
                    u1,v1 = aa*cos(r),bb*sin(r)
                    dxy = along*(u1*cos(angle)-v1*sin(angle))+across*(u1*sin(angle)+v1*cos(angle))
                    dirs.append(dxy*rng.uniform(.871,1.062))
                roll = rng.uniform(-.14,.14)
                high = rng.uniform(.001,.01)
                layers = [[(*(centre+dxy*s),height+rise+roll*dxy.x)
                           for dxy in dirs] for s,rise in ((.841,-.022),(1.,-.004),(.729,high))]
                rings(g,layers,colours[rng.randrange(6)],True)
                total += 1
    add(st,BASE,soil,'石板路外的桥头岔口，向现有桥坡逐渐变窄。宽度和折线依石岸估计。')
    ob = add(st,PEBBLES,g,'桥头低处散铺卵石，局部露土、长苔。卵石逐颗起伏，疏密为近似。')
    ob['石数'] = total


def ground(st,grid):
    from gallery_path import lawn
    g = Shape()
    grass = d.materials[PREFIX+'短草与裸土']
    # Cross-fall on both sides of the flagstones. Stay below the edges
    # near the aisle, then raise to the rim only below the plant roots.
    lines = []
    for j in range(0,91):
        y = 108.35+j*.331
        x0 = np.interp(y,[108.,110.6,113.75,117.,121.,126.,130.,133.54,137.39],
                       [-80.74,-79.967,-77.03,-76.53,-74.782,-74.363,-74.163,-73.564,-74.241])
        east = np.interp(y,[108.,109.,111.,114.,116.,120.,122.6,126.,128.,130.,133.,137.6],
                         [-76.94,-75.72,-73.28,-72.15,-72.42,-71.48,-71.92,-71.66,-70.91,-68.34,-66.43,-66.42])
        base = float(np.interp(y,[108.35,109.02,111.5,114.,117.,122.,125.,128.,132.,134.96,137.39],
                              [-.097,.146,.166,.186,.182,.179,.176,.182,.197,.201,.173]))
        row = []
        for k in range(0,36):
            x = -84.86+(east+84.86)*(k/35.)
            fall = max(0.,min(1.,(x+84.86)/1.2,(east-x)/.81))
            flank = max(0.,min(.787,(x0-x-1.832)*.316,(y-119.637)*.28,(136.46-y)*.37))
            z = base + flank*(.216+.041*cos(.52*y)+.045*sin(.815*x))
            if x> -72.6 and y>130.:
                z += min(1.,(y-130.)/3.92,(x+72.6)/1.41)*.096
            # The last transverse turf bed and the road share a rise.
            # Blend below the stone margin without lowering the kerb.
            if y>136.21 and x> -73.44:
                h = min(1.,(y-136.21)/.435,(x+73.44)/.5)
                z += h*(.261-z)
            if y>137.84:
                z -= (y-137.84)*1.12
            z += .0043*sin(3.11*x+1.756*y)*sin(3.4*y-1.6*x)
            row.append((float(x),y,float(-.128+(z+.128)*fall)))
        lines.append(row)
    # The sidewalls of the generated strip should not end in zero-area faces.
    for row in lines:
        for i in (0,-1):
            row[i] = (*row[i][:2],-.106)
    lawn(g,lines,grass)
    add(st,SLOPE,g,'踏步西侧接缓坡草地，滨水侧向旧驳岸放低。冬季浅黄草色和起伏取估计。')


def pads(st):
    # Each seat sits on an isolated support below grade. Small inset blocks
    # under the two legs keep the stone seat distinct from the paved edge.
    g = Shape()
    base = stone('湖畔座垫石',(.286,.247,.21),.794,.331)
    for sign in (-1,1):
        x = sign*.55
        loop = [world(a,b) for a,b in ((-.292,x-.136),(.28,x-.136),(.28,x+.136),(-.292,x+.136))]
        block(g,loop,.103,.215,base,.002)
    for x,y,t,_ in BENCHES:
        pivot = Vector((x,y))
        ax,ay = Vector((cos(t),sin(t))),Vector((-sin(t),cos(t)))
        # No exposed concrete plinth along the photographed front.
        for sign in (-1,1):
            y0 = sign*.675
            loop = [pivot+ax*a+ay*(b+y0) for a,b in
                    ((-.216,-.094),(.216,-.094),(.216,.094),(-.216,.094))]
            block(g,loop,.098,.192,base,.002)
    add(st,'湖畔座下支石',g,'两张木凳和坐像支腿下的支石。埋深与石面范围按近照估计。')


def lights(st):
    from gallery_iron import light_body
    g = Shape()
    for x,y,z in BOLLARDS:
        splice(g,transform(light_body(.123,1.018),place(x,y,z,1.465)))
    add(st,'岔口与坐像西侧矮灯',g,'近路为深绿小灯，迎步道面带浅色图案。西侧一处沿用旧位置。')


def install(st):
    grid = flags(st)
    ground(st,grid)
    pads(st)
    lights(st)
    pebbles(st)


def paths():
    grid = rows()
    # Keep to the central string through the approaching bend. The T-shaped
    # widening opens to the right; enter the plaza slightly west of centre.
    walk = [(interpolate(r,.5),r[2]) for r in grid]
    walk = [(*v,h) for v,h in walk]
    walk[7:20] = [(*world(u,v),.215) for u,v in
                  ((-4.82,-2.32),(-4.64,-1.832),(-4.21,-1.12),(-3.4,-.12),
                   (-3.,.59),(-2.986,1.427),(-3.017,1.957))]
    branch = [(-74.297,125.528,.214)]+[(x,y,z) for x,y,_,_,z in FORK[:-1]]
    return walk,branch
