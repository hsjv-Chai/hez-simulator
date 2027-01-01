# SPDX-License-Identifier: GPL-3.0-or-later
"""Near the lakeside return in 31, use the fixed stair as the eastern boundary."""
from math import ceil, hypot
from random import Random
from mathutils import Vector
from kit import Shape, scene
from survey_parts import require, section
from gallery_path import ROAD, TURF, WIDTH, drive_edge, lawn
from gallery_surface import LANE, pavement, sod, stone
from gallery_fittings import TAG

# Stationing follows the existing canopy, in metres. The hedge side widens
# near the drains. The wing / colonnade junction still needs a survey.
BREAK = 39.42
BAY = 39.508
SHIFT = 1.606
TURN = (-45.659,103.052)
RETURN = ((-47.264,112.43),(-46.832,110.44),(-46.48,108.86),
          (-46.22,107.2),(-46.008,105.75),TURN)
BED = .266


def width(s):
    def ease(t):
        f = min(1.,max(0.,t))
        return f*f*(3.-2.*f)
    if s<15.04:
        # Green lamp, rectangular drain and the two trees on the outside
        # of the curve fix the approach. Join the retained east survey C1.
        return (3.506-.341*ease((s-.51)/4.7)-.184*ease((s-5.21)/3.902)
                -.253*ease((s-9.112)/5.928))
    return (WIDTH + .954*ease((s-15.04)/15.19) + (SHIFT-.954)*ease((s-30.23)/9.19))


def verge(arc,s,offset=0.):
    return Vector(arc.pos(s,width(s)+offset,0.)).xy


def ring(arc):
    """Inside, outside and station at each cross section. No straight UV projection."""
    rows = []
    for s in [-.438]+[v for v in arc.station if -.42<v<BREAK-.05]+[BREAK]:
        rows.append((Vector(arc.pos(s,-.055,0.)[:2]),verge(arc,s),s))
    a,b,t = rows[-1]
    for i,((x,y),xx) in enumerate(zip(RETURN,(-42.629,-42.737,-42.514,-42.24,-42.107,-42.111))):
        p = Vector((xx,y+(.61 if i==0 else .28 if i==1 else -.02 if i==2 else -.16)))
        q = Vector((x,y))
        n = max(1,ceil((q-b).length/.41))
        d = ((p-a).length+(q-b).length)*.5
        for j in range(1,n+1):
            rows.append((a.lerp(p,j/n),b.lerp(q,j/n),t+d*j/n))
        a,b,t = rows[-1]
    return rows


def strip(g,rows,mat):
    from gallery_bay import advance
    fractions = (0.,.027,.079,.171,.33,.593,.813,.928,.976,1.)
    n = len(fractions)
    coords = []
    verts = []
    faces = []
    for a,b,s in rows:
        span = (b-a).length
        for k in fractions:
            rim = (advance(s)+.074)*max(0.,min(1.,(b.y-111.864)/1.608))
            bk = (rim/span)+(1.-rim/span)*k if k else 0.
            x,y = a.lerp(b,bk)
            verts.append((x,y,ROAD))
            coords.append((s,span*bk-.055,min(bk*span-rim,(1.-bk)*span)))
    count = len(verts)
    verts += [(x,y,-.092) for x,y,z in verts]
    for j in range(0,count-n,n):
        for k in range(j,j+n-1):
            faces.append((k,k+1,k+n+1,k+n))
            i = k+count
            faces.append((i+n,i+n+1,i+1,i))
    corners = [*range(n),*range(n*2-1,count,n),*range(count-2,count-n-1,-1),
               *range(count-2*n,0,-n)]
    for j,i in enumerate(corners):
        e = corners[(j+1)%len(corners)]
        faces.append((i,count+i,count+e,e))
    g.solid(verts,faces,mat)
    return coords*2


def ribbon(rows):
    points = [b for a,b,t in rows]
    points[-1] = Vector(TURN)
    points.append(Vector((-42.129,103.56)))
    return points


def offsets(line):
    """Miter the kerb including the return corner beside the lowest step."""
    offsets = []
    for i,p in enumerate(line):
        back = (p-line[i-1]).normalized() if i else (line[1]-p).normalized()
        fwd = (line[i+1]-p).normalized() if i+1<len(line) else back
        m = (back+fwd).normalized()
        offsets.append(Vector((m.y,-m.x))/m.dot(fwd))
    return offsets


def kerb(g,points,normals,stones,seam):
    rng = Random(3836)
    profile = ((-.004,-.066),(.133,-.066),(.133,.294),(.127,.300),
               (.009,.300),(.002,.296),(-.004,.286))
    # Small blocks with mitred ends. Preserve a dark bed below the saw cuts.
    def run(a,b,m,n,mat,dz,under):
        vs = []
        for p,q in ((a,m),(b,n)):
            for e,z in profile:
                v = p+q*(e if not under else .065+(e-.065)*.936)
                vs.append((*v,z+dz))
        k = len(profile)
        faces = [tuple(range(k)),tuple(range(2*k-1,k-1,-1))]
        for j in range(k):
            r = (j+1)%k
            faces.append((j,k+j,k+r,r))
        g.solid(vs,faces,mat)
    for i,(a,b) in enumerate(zip(points,points[1:])):
        m,n = normals[i:i+2]
        run(a,b,m,n,seam,-.008,True)
        pieces = max(1,round((b-a).length/.71))
        delta = .00162/(b-a).length
        for j in range(pieces):
            first = (i%2==0 or j>0 or i>=len(points)-3)
            last = (i%2==1 or j<pieces-1 or i>=len(points)-4)
            lo,hi = j/pieces+delta*first,(j+1)/pieces-delta*last
            run(a.lerp(b,lo),a.lerp(b,hi),m.lerp(n,lo),m.lerp(n,hi),
                stones[(i//2+j)%len(stones)],rng.uniform(-.0015,.0012),False)


def land(g,pts,ns,grass):
    """The bank slopes down to the existing lake margin. At the eastern end
    build the whole grass tongue as one mesh, including the path substrate.
    """
    lines = []
    for i,(b,n) in enumerate(zip(pts[:-1],ns[:-1])):
        x,y = b
        w = min(1.,max(0.,(117.6-y)/5.4))
        # At the near end interpolate to the existing grade outside the stones.
        def point(h,z):
            v = b+h*n
            return (*v,z)
        # Widen the lawn around the end of the footpath.
        if w>.001:
            q = Vector((-1.,-.07))
            n = n.lerp(q,w)
        lines.append([point(.107,BED),point(.79,BED),
                      point(1.44+.445*w,BED-.028*(1.-w)),point(1.88+1.94*w,.141+.125*w),
                      point(2.53+1.91*w,-.084+.289*w),point(2.67+2.33*w,-.102)])
    lawn(g,lines,grass)
    # Grass south of the end curb, under the two smaller whitewashed trees.
    from gallery_grade import bed
    lawn(g,bed(),grass)

    # Taper down gently to the old path visible behind the pair of shrubs.
    lawn(g,[[(x,y,h) for x,h in row] for y,row in (
            (99.72,((-56.,-.094),(-54.,-.094),(-51.,-.094),(-47.1,-.094))),
            (102.88,((-55.91,.161),(-54.4,.178),(-51.,.193),(-47.1,.197))),
            (104.36,((-56.74,.16),(-54.4,.203),(-51.,.244),(-47.1,.225))),
            (107.94,((-56.95,.183),(-52.2,.239),(-51.,.252),(-47.1,.244))),
            (109.56,((-54.34,-.09),(-51.62,.165),(-50.24,.229),(-47.1,.244))),
            (111.42,((-53.35,-.093),(-51.36,-.096),(-49.41,-.096),(-47.1,.191))))],grass)


def path_point(s,side=0.):
    """Centreline to the existing cross-path. First row cut to the kerb."""
    z = .28-.071*max(0.,min(1.,(s-4.28)/4.81))
    curve = .148*max(0.,s-5.45)**2/16.
    return (-46.54-.854*s-.520*(side+curve),108.054-.520*s+.854*(side+curve),z)


def slab(g,poly,mat,rng):
    # Chamfer the four corners and the arris separately so narrow grass
    # joints continue down through the blocks, even at the garden turn.
    ring = []
    for j,p in enumerate(poly):
        for offset in (-1,1):
            q = poly[(j+offset)%4]
            k = rng.uniform(.002,.0098)
            ring.append(p+(q-p).normalized()*k)
    centre = sum(poly,Vector())*.25
    z = Vector((0,0,rng.uniform(-.0027,.0024)))
    top = [p+(centre-p).normalized()*.005+z for p in ring]
    skirt = [p+z-Vector((0,0,.0054)) for p in ring]
    bottom = [p-Vector((0,0,.103)) for p in ring]
    # path_point uses a left-handed basis
    verts = bottom[::-1]+skirt[::-1]+top[::-1]
    faces = [tuple(range(7,-1,-1)),tuple(range(16,24))]
    for i in range(16):
        j = i-7 if i%8==7 else i+1
        faces.append((i,j,j+8,i+8))
    g.solid(verts,faces,mat)


def pavers(g):
    rng = Random(1347)
    stones = [stone('汀步花岗石'+str(j),(.213*b,.166*b,.147*b),.72,.267,.0025,
                    tile='granite_tile',avg=.122) for j,b in enumerate((.909,1.,1.054,.963))]
    # The near photograph shows one diagonal entrance cut, then alternate
    # long and short stones with grass-filled joints instead of a square grid.
    rows = [0.,.305,.768,1.249,1.687,2.151,2.578,3.044,3.487,3.96,4.402]
    rows.extend([4.402+.46*i for i in range(1,12)])
    splits = (.314,-.25,.24,-.43,.49,-.36,.31,-.346,.259,-.27,
              .351,-.314,.226,-.408,.34,-.25,.286,-.338,.311,-.294)
    # Both views of the entrance show a skewed joint and a short wedge.
    # A and B are the kerb cut and the far boundary of the first course.
    def A(v):
        return .026-.365*v,v
    def B(v):
        return .286-.038*v,v
    def piece(points):
        poly = [Vector(path_point(s,v-.018)) for s,v in points]
        slab(g,poly,rng.choice(stones),rng)
    piece([A(-.546),B(-.462),B(.547),A(.447)])
    piece([A(.489),B(.589),B(.692),A(.779)])
    require(len(splits)==len(rows)-2,'Check the garden paver courses')
    for a,b,split in zip(rows[1:],rows[2:],splits):
        w = .734+.043*max(0.,1.-a/2.22)
        def near(v):
            return (a+.018-.038*v if a==rows[1] else a+.018),v
        for l,r in ((-w,split-.021),(split+.021,w)):
            piece([near(l),(b-.019,l),(b-.019,r),near(r)])


def paving(put,arc):
    rows = ring(arc)
    g = Shape()
    drive = pavement()
    coords = strip(g,rows,drive)
    joint = stone('路板接缝',(.143,.13,.109),.64,.296)
    for i in range(1,9):
        s = i*4.612
        arc.course(g,s-.005,s+.005,width(s)-.008,.016,ROAD-.003,ROAD+.00065,joint)
    section(g,[(-46.092,105.631),(-42.78,105.954),(-42.783,105.964),
               (-46.093,105.64)],ROAD-.003,ROAD+.00068,joint)
    obj = put('园路','贴廊弧路与东阶接面',g,
              '以教学廊柱脚和两处路缘反推弯道与折角。路宽、坡度与分格仍需实量。')
    attr = obj.data.attributes.new(LANE,'FLOAT_VECTOR','POINT')
    coords += [(0.,0.,0.)]*(len(obj.data.vertices)-len(coords))
    attr.data.foreach_set('vector',[q for p in coords for q in p])
    g = Shape()
    stones = [stone('园路缘石'+str(i),(.158*f,.155*f,.131*f),.83,.278,.0017,
                    tile='concrete_wall_004',avg=.185) for i,f in enumerate((.98,.85,1.08,1.0))]
    lines = ribbon(rows)
    ns = offsets(lines)
    kerb(g,lines,ns,stones,joint)
    grass = sod()
    drive_edge(g,stones[0],grass)
    put('园路','花栏外侧石和草沿',g,'石侧缘连续，靠近教学楼向阶面折回，石缝与倒角为估算。')
    g = Shape()
    land(g,lines,ns,grass)
    put('园路','东阶前收口和草地',g,'草地位于弧阶外侧，东边的两盏矮灯与汀步同向校核。')
    g = Shape()
    pavers(g)
    put('园路','草缝汀步小径',g,'双向照片对齐首排斜楔与前八排错缝。石数与近桥连接处按透视估算。')
