# SPDX-License-Identifier: GPL-3.0-or-later
"""Two strips of drain slots, access hatches and painted garden lights."""
from math import atan2, cos, pi, sin, tau
from random import Random
from kit import Shape, material
from survey_parts import beam, place, section, transform
from gallery_surface import PREFIX, stone
from gallery_path import ROAD, TURF, append_at
from gallery_cases import splice


def rounded(x,y,w,h,r,n=3):
    points = []
    for i,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(n+1):
            t = .5*pi*(i+j/n)
            points.append((x+a*(w/2-r)+r*cos(t),y+b*(h/2-r)+r*sin(t)))
    return points


def edge(g,outline,z,rise,run,mat):
    """Closed band with a rounded/chamfered upper lip."""
    x,y = (sum(q)/len(q) for q in zip(*outline))
    top = [(a+(x-a)*run,b+(y-b)*run) for a,b in outline]
    g.shell([(a,b,z) for a,b in outline],[(a,b,z+rise) for a,b in top],mat)


def fracture(g,points,z,rng,width,mat):
    for begin,end in zip(points,points[1:]):
        a,b = begin
        u,v = end
        c,e = b-v,u-a
        d = max(.001,(c*c+e*e)**.5)
        m = width*rng.uniform(.65,1.24)/d
        c,e = c*m,e*m
        section(g,[(a+c,b+e),(a-c,b-e),(u-c,v-e),(u+c,v+e)],z-.002,z+rng.random()*.00019,mat)


def _cast():
    shade = material(PREFIX+'泄水暗口',(.009,.008,.006),.98)
    joint = stone('填缝沥青',(.052,.047,.037),.62,.31,.0011)
    rim = stone('井圈旧铁',(.093,.081,.068),.69,.33,.00097,.42,.52)
    return shade,joint,rim


def grate(bay,t=0.):
    shade,joint,rim = _cast()
    iron = stone('篦顶磨光',(.119,.128,.119),.61,.26,.0011,.68,.45)
    # Cast skirt, flush border and two banks of eleven open horizontal
    # slots. Each row spans half the width and ends with rounded cheeks.
    section(bay,rounded(0,t,.507,.389,.013),-.001,.0036,joint)
    section(bay,rounded(0,t,.496,.377,.012),.0034,.0059,rim)
    section(bay,rounded(0,t,.454,.337,.009),.0057,.0062,shade)
    for side in (-1,1):
        edge(bay,rounded(side*.237,t,.024,.363,.007),.0053,.006,.04,iron)
        edge(bay,rounded(0,t+side*.174,.455,.018,.006),.0053,.0059,.025,iron)
    edge(bay,rounded(0,t,.455,.021,.004),.0054,.0061,.015,iron)
    for i in range(10):
        x = (i-4.5)*.041
        edge(bay,rounded(x,t,.014,.344,.004),.0055,.006,.047,iron)
    # Small fillets cut the four corners of each slot.
    for i in range(11):
        for side in (-1,1):
            for sign in (-1,1):
                for end in (-1,1):
                    x = (i-5)*.041+sign*.0148
                    y = t+side*.0878+end*.0785
                    section(bay,[(x,y),(x-sign*.007,y),
                               (x-sign*.0024,y-end*.0024),(x,y-end*.007)],
                            .0059,.01123,iron)


def cover(bay,rng):
    shade,joint,rim = _cast()
    oxide = stone('锈边',(.143,.069,.031),.36,.31,.0011,.22)
    tile = [stone('水泥方块'+str(i),(.197*c,.194*c,.174*c),.57,.28,.0015)
            for i,c in enumerate((.94,1.04,1.15))]
    # 5 x 5 grid. The openings share one station, with three raised blocks
    # between the rims. Their sides descend into two dark lifting sockets.
    section(bay,rounded(0,0,.485,.485,.009),-.001,.0031,joint)
    edge(bay,rounded(0,0,.475,.475,.01),.003,.0046,.014,rim)
    for i in range(5):
        for j in range(5):
            x,y = (i-2)*.089,(j-2)*.089
            outline = rounded(x,y,.0805,.0805,.0043)
            if i==2 and j in (1,3):
                section(bay,outline,.006,.00787,shade)
                for h in (-1,1):
                    bay.box(x+h*.039,y,.00895,.0027,.074,.0024,oxide)
                    bay.box(x,y+h*.039,.00861,.076,.0025,.00194,rim)
            else:
                edge(bay,outline,.0074,.00415+rng.uniform(-.00046,.00041),.052,rng.choice(tile))


def drains(arc):
    rng = Random(21848)
    g = Shape()
    joint = stone('填缝沥青',(.052,.047,.037),.62,.31,.0011)
    mortar = stone('检查井回填水泥',(.159,.157,.144),1.08,.374,.0016)
    for s in (6.96,39.508):
        bay = Shape()
        # Each photographed joint has chipped edges and local repairs. One
        # polygon, so the rough outline can also interrupt the brushed ribs.
        poly = []
        for a,b in [((-.498,-1.365),(.498,-1.365)),((.498,-1.365),(.498,.461)),
                    ((.498,.461),(-.498,.461)),((-.498,.461),(-.498,-1.365))]:
            n = 18 if a[0]==b[0] else 11
            poly.append(a)
            for i in range(1,n):
                mag = .009 if i%4 else .016
                poly.append(tuple(v+(w-v)*i/n+0. if v!=w else v+rng.uniform(-mag,mag)
                                  for v,w in zip(a,b)))
        section(bay,poly,-.003,.0023,mortar)
        fracture(bay,poly+[poly[0]],.00265,rng,.0034,joint)
        fracture(bay,[(.217,-1.37),(.305,-1.179),(.278,-.942),(.35,-.76),
                      (.314,-.61),(.35,-.54),(.486,-.428)],.00257,rng,.0021,joint)
        j_start = len(bay.verts)
        t = -1.023
        grate(bay,t)
        # The photograph shows slightly different rotations for the two irons.
        if s>30:
            for i in range(j_start,len(bay.verts)):
                x,y,z = bay.verts[i]
                bay.verts[i] = (x*1.106+.057*(y-t),y-.063*x,z)
        k_start = len(bay.verts)
        cover(bay,rng)
        if s>30:
            for i in range(k_start,len(bay.verts)):
                x,y,z = bay.verts[i]
                bay.verts[i] = (x*1.103-y*.095,y*1.103+x*.095,z)
            splice(g,transform(bay,place(-46.265,114.193,ROAD,-1.121)))
        else:
            append_at(g,bay,arc,s,1.729,ROAD)
    return g


def _blade(a,b,lean,width,n=7,rounding=.18):
    """Two cubic arcs meeting at the tips of one aperture."""
    x,y = a
    u,v = b
    dx,dy = u-x,v-y
    length = (dx*dx+dy*dy)**.5

    def side(k,sign):
        t = k/n
        f = t+rounding*(t*t*(3.-2.*t)-t)
        e = 4.*t*(1.-t)*(lean+width*sign*(1.18-.36*t))/length
        return x+dx*f-dy*e,y+dy*f+dx*e
    return [side(k,1) for k in range(n)] + [side(k,-1) for k in range(n,0,-1)]


def _date():
    """Sideways stencil, 01327 and 01328. No font file."""
    def loop(x,y,w,h,angle):
        start = angle+.24
        ts = [start+k*(tau-.48)/18 for k in range(19)]
        return [(x+(w-r)*cos(t),y+(h-r)*sin(t))
                for r,T in ((0.,ts),(.044,ts[::-1])) for t in T]

    yield [(-.54,.106),(-.478,.171),(-.432,.171),(-.432,-.171),
           (-.486,-.171),(-.486,.106),(-.512,.081)]
    yield loop(-.157,.090,.091,.078,pi/2)
    yield loop(-.157,-.091,.103,.087,-pi/2)
    for x in (.134,.434):
        yield loop(x,.063,.108,.108,pi)
        yield _blade((x+.106,.003),(x-.076,-.166),.033,.024,6)


def _piercing(h,dated):
    # Unroll the sleeve in diameter units. Four repeats of the trefoil
    # with three smaller cuts in the gaps (01335, 01344, 01347).
    for i in (-2,-1,0,1):
        x = i*pi/4
        z = h-.655
        yield _blade((x,z+.036),(x,z+.397),0.,.139,10,.71)
        yield _blade((x-.017,z-.041),(x+.023,z-.124),-.012,.029,5)
        for side in (-1,1):
            yield _blade((x+.045*side,z+.006),(x+.343*side,z-.045),-.061*side,.088,8,.56)
            yield _blade((x+.096*side,z+.045),(x+.223*side,z+.177),-.019*side,.034,6,.46)

    # Thin curved blades and a drooping bud on the front of the path light.
    # Lower outlines are estimates; the grass hides their ends.
    for start,end,lean,w in (
        ((.115,.165),(-.426,.341),.039,.025),
        ((-.463,.737),(-.063,.614),.023,.024),
        ((-.211,.565),(-.044,.605),-.032,.055),
        ((-.248,.642),(-.196,.600),.016,.020),
        ((-.116,.257),(-.008,.558),.078,.041),
        ((-.008,.233),(.058,.446),.052,.033),
        ((.112,.506),(.423,.640),-.044,.040),
        ((.229,.570),(.176,.645),.009,.031),
        ((.054,.524),(.200,.307),.025,.035),
        ((.226,.350),(.281,.404),-.002,.026),
        ((.248,.460),(.430,.514),.032,.026),
        ((.314,.443),(.570,.487),-.024,.029),
        ((.138,.132),(.486,.393),-.052,.044),
    ):
        yield _blade((start[0],start[1]*h),(end[0],end[1]*h),lean,w)
    if dated:
        # Only the leading ends of these strokes appear on the arc-side photos.
        yield _blade((-.959,.736*h),(-.563,.697*h),.034,.015)
        yield _blade((-1.061,.293*h),(-.555,.259*h),.045,.021)
        yield _blade((-.783,.494*h),(-.631,.525*h),.009,.026)
        yield _blade((-.763,.469*h),(-.603,.474*h),-.012,.022)
        for glyph in _date():
            yield [(v-pi/2+.043,.418*h-u) for u,v in glyph]


def _sheath(g,diameter,top,turn,dated,enamel):
    """Wrap a perforated metal sleeve. Weld one seam and close all cut edges."""
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    h = top/diameter
    left = -5*pi/8
    low,high = .016/diameter, h-.014/diameter
    m,n = 36,11
    points = [Vector((left+pi*i/m,low+(high-low)*j/n))
              for i in range(m+1) for j in range(n+1)]
    holes = []
    for poly in _piercing(h,dated):
        if sum(x*v-u*z for (x,z),(u,v) in zip(poly,poly[1:]+poly[:1]))<0.:
            poly.reverse()
        holes.append(list(range(len(points),len(points)+len(poly))))
        points.extend(Vector(p) for p in poly)
    xy,_,tri,_,_,inside = delaunay_2d_cdt(points,[],holes,0,1.e-6)
    assert len({k for ids in inside for k in ids})==len(holes)
    # Split any chord long enough for the opal liner to show through a flat
    # triangle. Share midpoint indices across both sides of every split.
    corners = list(xy)
    mids,flat = {},[]
    todo = [tuple(f) for f,label in zip(tri,inside) if not label]
    while todo:
        f = todo.pop()
        i = max(range(3),key=lambda k: abs(corners[f[k]].x-corners[f[k-1]].x))
        a,b,c = f[i-1],f[i],f[(i+1)%3]
        if abs(corners[a].x-corners[b].x)<=.135:
            flat.append(f)
            continue
        key = min(a,b),max(a,b)
        if key not in mids:
            mids[key] = len(corners)
            corners.append((corners[a]+corners[b])*.5)
        j = mids[key]
        todo.extend(((a,j,c),(j,b,c)))

    seam,profile,index = {},[],[]
    for x,z in corners:
        if min(abs(x-left),abs(x-left-pi))<1.e-5:
            row = round((z-low)*n/(high-low))
            if row in seam:
                index.append(seam[row])
                continue
            seam[row] = len(profile)
            x = left
        index.append(len(profile))
        profile.append((turn+2*x,z*diameter))
    faces,edges = [],set()
    for f in flat:
        face = tuple(index[i] for i in f)
        faces.append(face)
        for a,b in zip(face,face[1:]+face[:1]):
            if (b,a) in edges:
                edges.remove((b,a))
            else:
                edges.add((a,b))

    # Omit unused grid points inside openings, then form both sides of the wall.
    ids = sorted({i for face in faces for i in face})
    key = dict(zip(ids,range(len(ids))))
    count = len(ids)
    verts = [(r*cos(a),r*sin(a),z) for r in (diameter/2,diameter/2-.0016)
             for i in ids for a,z in (profile[i],)]
    skin = [tuple(key[i] for i in f) for f in faces]
    back = [tuple(i+count for i in reversed(f)) for f in skin]
    cuts = [(key[b],key[a],key[a]+count,key[b]+count) for a,b in sorted(edges)]
    g.solid(verts,skin+back+cuts,enamel,range(len(skin)+len(back)))


def light_body(extension=0.,turn=1.15):
    g = Shape()
    enamel = stone('矮灯蓝绿烤漆',(.015,.055,.054),.59,.068,.00017,.31,.39)
    opal = material(PREFIX+'磨砂乳白灯罩',(.715,.754,.698),.45,.02)
    base = stone('灯脚',(.124,.122,.095),.57,.18,.0013)
    gasket = material(PREFIX+'灯盖压缝',(.008,.022,.020),.56,.09)
    # Diameter estimated against the same top and foot centres. The three
    # longer grass-strip lights show only the plant side in the plates.
    top = .673*.798+extension
    diameter = .155 if extension else .142
    r = diameter/2

    def band(lo,hi,r0,mat,r1=None):
        g.rod((0.,0.,lo),(0.,0.,hi),r0,mat,48,r1)

    band(-.052*.798,.004,.08784,base)
    band(.004,.011,.08784,enamel)
    band(.011,.0125,.08784,enamel,.0854)
    band(.0125,.018,r+.003,enamel,r+.001)
    band(.018,top-.015,r-.0025,opal)
    _sheath(g,diameter,top,turn,not extension,enamel)
    band(top-.015,top-.0125,r-.0007,gasket)
    band(top-.0125,top-.0012,r+.001,enamel)
    band(top-.0012,top,r+.001,enamel,r-.0006)
    return g


def lamps(arc):
    out = Shape()
    # The end bollard sits in the verge just west of the stepping
    # stones. It faces the flight, not the long axis of the colonnade.
    splice(out,transform(light_body(.026,1.018),place(-75.405,137.395,.268,-.052)))
    append_at(out,light_body(),arc,8.15,3.387,TURF)
    for x,y,h,angle in ((-50.93,119.68,TURF,.30),(-56.005,126.54,.268,.47),
                        (-61.45,130.94,.266,.552),
                        (-46.72,106.093,.271,-.13),(-46.194,98.074,.209,.31)):
        # The two close views of the path light constrain the same printed face.
        extension = (.104 if y>104 else .167) if y<107. else 0.
        turn = 1.018 if extension else (1.14 if y<122. else 1.32)
        splice(out,transform(light_body(extension,turn),place(x,y,h,angle)))
    # The grass-side bench and the wedge on the right fix a different lamp
    # from the one at the kerb. Aim its pierced leaves towards the approach.
    from gallery_junction import frame, LAMP, EXTENSION
    splice(out,transform(light_body(EXTENSION,1.018),frame()@place(*LAMP,-2.855)))
    return out
