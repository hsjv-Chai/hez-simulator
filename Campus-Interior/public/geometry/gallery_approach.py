# SPDX-License-Identifier: GPL-3.0-or-later
"""Exterior music hall walk, scene 31.

Use the five raking piers as fixed pairs of ends for the curved beds.
The two walls, red forecourt, preserved doorways and the fan are independent
constraints. The intervening crossfalls and stone lengths are estimated.
"""
from math import ceil, cos, sin, pi, atan2, hypot
from random import Random
import numpy as np
from mathutils import Vector
from kit import Shape, d, scene
from survey_parts import place, require, section, transform
from gallery_surface import LANE, PREFIX, pavement, sod, stone
from gallery_cases import splice
from gallery_east import frame
from gallery_fittings import TAG
from gallery_cheek import ROAD, BED, FEET, LEDGES, lower

PAVING = '弧墙外园路与红坪交接'
FACE = '阶前四段花池与压边'
CULTURE = '弧池种植土与转角树池'
KERB = '弧路分段石缘与灰缝'
GRILL = '草侧双排雨水篦和横缝'
GREEN = '树下缓坡和道口边草'
NOTE = '从 V53 木廊口向东北门行进。两端接原地坪，五个柱脚间按实拍推算道路和花池轮廓。排水横坡、分缝与浅草坡为估计。'
PAIRS = tuple(zip('EDCA','DCAB'))
# Two surveyed return corners of the entrance platform. The last pair
# has world y = 136.075, along the low side of gallery_terrace.lane.
SOUTH = ((5.4241,-32.0265),(.370609,-32.81929))
CORNER = (-1.464,3.323)
NORTH = ((-1.314,3.56821),(-4.75899,5.82325))
# x and v are seen looking from the forecourt towards the gallery.
# Blender's local y is the opposite. Curve descriptions below use +v.


def xy(p):
    return p[0],-p[1]


def world(p,h):
    return tuple(frame() @ Vector((*xy(p),float(h))))


def ease(x,a,b):
    x = min(1.,max(0.,(x-a)/(b-a)))
    return x*x*(3.-2.*x)


def spline(table,v):
    """Cubic Hermite interpolation of x(v) with slopes from the survey."""
    i = 1
    while i<len(table)-1 and v>table[i][1]:
        i += 1
    a,b,m = table[i-1]
    c,d,n = table[i]
    h = d-b
    t = (v-b)/h
    return a+(c-a)*t*t*(3.-2.*t)+h*t*(1.-t)*(m*(1.-t)-n*t)


def rim(v):
    # Match both front toes of every pier. The sections under the first
    # flight are low flush edging rather than another raised planting bed.
    points = [(*SOUTH[0],-.736)]
    for key in 'EDCAB':
        p,q = FEET[key]
        tangent = (q[0]-p[0])/(q[1]-p[1])
        points.extend(((*p,tangent),(*q,tangent)))
    points.extend(((-2.575,-1.061,.081),(-2.415,1.415,.088),
                   (-2.276,2.404,.226),(-2.067,2.964,.632),
                   (-1.743,3.221,1.875),(*CORNER,2.196),(*NORTH[0],.13)))
    return np.array([spline(points,v),v])


# Closest point on the photographed kerb to each normal section of the
# planter. Offset the endpoints longitudinally as the road bends: a constant
# v between paired points would underestimate the real width at the turn.
KERB_MAP = (
    # First cut and tangent share the miter of the V07/V53 timber apron.
    # Keep the wall and all five pier feet. Join the former curve at w=-28.491.
    (-32.0265,*SOUTH[1],-.562),
    (-30.345,-.207,-31.414,-.291),
    (-29.282,-.443,-30.523,-.271),
    (-27.04,-1.27,-28.491,-.608),
    (-24.02,-3.492,-25.485,-.478),
    (-21.561,-4.55,-22.93,-.339),
    (-18.092,-5.669,-18.814,-.209),
    (-15.44,-6.091,-15.924,-.127),
    (-11.01,-6.479,-11.143,-.023),
    (-7.50,-6.507,-7.377,.024),
    (-5.94,-6.444,-5.737,.065),
    (-3.404,-6.226,-3.06,.106),
    (-1.442,-6.021,-1.037,.119),
    (1.111,-5.601,1.669,.216),
    (2.277,-5.177,3.498,.233),
    (2.986,-4.887,4.789,.203),
    (3.323,-4.782,5.404,.118),
    (3.56821,-4.75899,5.82325,-.02))
OUTER = tuple((x,w,t) for v,x,w,t in KERB_MAP)


def graduation():
    # Monotone local derivatives for the non-uniform cross sections.
    a = [(w,v) for v,_,w,_ in KERB_MAP]
    def rate(u,v):
        return (v[0]-u[0])/(v[1]-u[1])
    for i,(w,v) in enumerate(a):
        b,c = a[max(0,i-1)],a[min(len(a)-1,i+1)]
        d = rate(b,c) if i in (0,len(a)-1) else 2./(1./rate(b,a[i])+1./rate(a[i],c))
        yield w,v,d


SHIFT = tuple(graduation())


def verge(v):
    w = spline(SHIFT,v)
    return np.array([spline(OUTER,w),w])


def course(v):
    a,b = rim(v),verge(v)
    # Match the red forecourt without moving its top. Give the seam a
    # small positive lap on that side, below its original top surface.
    z = ROAD+.00581*(1.-ease(v,-32.0265,-29.20))
    return a,b,z


def grid():
    start,end = SOUTH[0][1],NORTH[0][1]
    knots = {*[v for v,_,_,_ in KERB_MAP],CORNER[1],start,end}
    for pair in FEET.values():
        knots.update(p[1] for p in pair)
    # Drop coincident breakpoints from two independent fits.
    values = []
    for v in sorted(knots):
        if not values or v-values[-1]>.035:
            values.append(v)
    out = []
    for a,b in zip(values,values[1:]):
        d = np.linalg.norm(verge(b)-verge(a))
        n = ceil(max(d,b-a)/.248)
        out += [a+j*(b-a)/n for j in range(n)]
    out.append(end)
    return out


def panel(g,lines,mat,base):
    """Closed gridded slab, in (x,v,z). Reverse v for the wall frame."""
    n = len(lines[0])
    pts = [(float(x),-float(v),float(z)) for row in lines for x,v,z in row]
    end = len(pts)
    require(n>1 and end>n and min(p[2] for p in pts)>base,'Approach depth')
    f = []
    for a in range(0,end-n,n):
        for j in range(a,a+n-1):
            for l,k,t in ((j,j+1,j+n+1),(j,j+n+1,j+n)):
                x,y,_ = pts[l]
                r,s,_ = pts[k]
                u,v,_ = pts[t]
                require((r-x)*(v-y)-(s-y)*(u-x)>1e-9,
                        'Garden grid folded '+str((mat.name,l,k,t,pts[l],pts[k],pts[t])))
                f.append((l,k,t))
                f.append((end+t,end+k,end+l))
    outer = [*range(n),*range(2*n-1,end,n),*range(end-2,end-n-1,-1),*range(end-2*n,0,-n)]
    for a,b in zip(outer,outer[1:]+outer[:1]):
        f.append((b,a,end+a,end+b))
    g.solid(pts+[(x,y,base) for x,y,_ in pts],f,mat)


def road(put):
    g = Shape()
    lines,uv = [],[]
    rows = [course(v) for v in grid()]
    distance = 0.
    for i,(p,q,z) in enumerate(rows):
        if i:
            a,b,_ = rows[i-1]
            distance += .5*np.linalg.norm(p+q-a-b)
        width = np.linalg.norm(q-p)
        # Millimetre lap under the neighbouring stones, preserving the
        # reference grade and lowering the rain channel along the verge.
        line = []
        axis = (q-p)/width
        for t in (-.016,.037,.107,.33,.801,width*.5,width-.876,width-.479,
                  width-.167,width-.041,width+.014):
            crossfall = min(1.,i/4.,(len(rows)-1-i)/4.)
            height = z+(.0021*sin(pi*t/width)-.0014*ease(t,width-.49,width))*crossfall
            line.append((*(p+axis*t),height))
            uv.append((float(distance),float(t),float(max(0.,min(t,width-t)))))
        lines.append(line)
    # The underlying reference red and cement areas stop on a straight
    # segment. Pass under the red edge by 8 mm without a visible lip.
    lines[0] = [(x+.006,v-.005,z) for x,v,z in lines[0]]
    m = pavement().copy()
    m.name = PREFIX+'弧墙投影下的园路'
    bs = next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    base = bs.inputs['Base Color']
    mix = m.node_tree.nodes.new('ShaderNodeMixRGB')
    mix.blend_type = 'MULTIPLY'
    mix.location = bs.location.x-246.,bs.location.y+154.
    mix.inputs[0].default_value = 1.
    mix.inputs[2].default_value = (.86,.765,.824,1.)
    m.node_tree.links.new(base.links[0].from_socket,mix.inputs[1])
    m.node_tree.links.new(mix.outputs[0],base)
    panel(g,lines,m,.069)
    ob = put('弧路',PAVING,g,NOTE)
    attr = ob.data.attributes.new(LANE,'FLOAT_VECTOR','POINT')
    attr.data.foreach_set('vector',[k for xyz in uv*2 for k in xyz])
    ob['横断面数'] = len(lines)
    ob['最小断面宽'] = float(min(np.linalg.norm(p-q) for p,q,_ in rows))


def normal(fn,v):
    dx,dv = fn(v+.0004)-fn(v-.0004)
    return np.array([dv,-dx])/hypot(dx,dv)


def stone_strip(g,fn,a,b,w,base,top,mats,rng,span):
    """Joints are perpendicular to the tangent at both ends of each stone."""
    length = np.linalg.norm(fn(b)-fn(a))
    n = max(1,round(length/span))
    for i in range(n):
        s,t = a+(b-a)*i/n,a+(b-a)*(i+1)/n
        gap = .0021*(b-a)/length
        lines = []
        for v in np.linspace(s+gap,t-gap,5):
            p = fn(v)
            r = normal(fn,v)
            lines.append([(*(p+r*x),top+h) for x,h in
                          ((w,.0),(w-.004,.003),(.004,.003),(0.,0.))])
        panel(g,lines,rng.choice(mats),base)


def planting(put):
    rng = Random(83561)
    g,earth = Shape(),Shape()
    stonework = [stone('花池暖灰石'+str(i+1),(.279+k,.243+k,.224+k),.92,.159,.0013)
                 for i,k in enumerate((-.033,0.,.027))]
    pale = stone('花池顶沿',(.348,.322,.305),1.109,.16,.0013)
    joint = stone('花池老缝',(.092,.082,.076),1.15,.38,.0016)
    soil = stone('湿土与青苔',(.069,.058,.019),.71,.369,.003)
    counts = []
    for a,b in PAIRS:
        start,stop = FEET[a][1][1],FEET[b][0][1]
        # Return onto the sloping arris at the pier heads. Continue the
        # upper edge beyond the inner faces so there is no slit to the earth.
        segments = max(1,round(np.linalg.norm(rim(stop)-rim(start))/.842))
        counts.append(segments)
        def cut(s,z,u,offset=0.):
            p,q = FEET[a][1],FEET[b][0]
            x = LEDGES[a][1][0]-p[0]
            y = LEDGES[b][0][0]-q[0]
            along = ((1.-s)*(LEDGES[a][1][1]-start)+s*(LEDGES[b][0][1]-stop))*z
            v = start+s*(stop-start)
            return rim(v)+np.array([((1.-s)*x+s*y)*z,along])+np.array([u,offset])

        def part(s,t,z,Z,d,w,mat):
            lo,hi = (z-ROAD)/(BED-ROAD),(Z-ROAD)/(BED-ROAD)
            def ring(h,bottom):
                return [(*xy(cut(c,h,u)),bottom) for c,u in ((s,d),(t,d),(t,w),(s,w))]
            g.shell(ring(lo,z),ring(hi,Z),mat)
        for j in range(segments):
            # Each face is an individual dressed slab with a darker backing.
            for m in range(4):
                s,t = (j+m*.25)/segments,(j+(m+1)*.25)/segments
                part(s,t,.166,BED-.006,.012,.116,joint)
                left,right = s+(.0025 if m==0 else .0)/segments,t-(.0025 if m==3 else .0)/segments
                part(left,right,.178,BED-.059,0.,.042,stonework[j%3])
                part(left,right,BED-.057,BED,-.007,.169,pale)
        lines = []
        for f in np.linspace(0.,1.,segments*4+1):
            x,v = cut(f,.852,.085)
            lines.append([(lower(v)+.035,v,BED-.077),(x,v,BED-.084)])
        panel(earth,lines,soil,.125)

    # At the last pier the planting drops to a low unbroken edging.
    lo,hi = FEET['B'][1][1],CORNER[1]
    stone_strip(g,rim,lo,hi,.11,.167,.273,stonework,rng,.613)
    lines = []
    for v in np.linspace(lo,hi,75):
        p = rim(v)
        p += .051*normal(rim,v)
        x = lower(min(.0,v))+.021 if v<0 else .064+.34*(1.-ease(v,2.1,3.4))
        if v>=-.11:
            x = .02
        lines.append([(x,p[1],.249),(*p,.244)])
    panel(earth,lines,soil,.108)
    ob = put('弧路',FACE,g,'斜柱间为四段高花池，靠东北门一端转为低矮路边石。压沿宽度与分块依近照估计。')
    ob['分段数'] = counts
    put('弧路',CULTURE,earth,'花池顶层低于石沿，东北角转入柱边。土厚和落差为估计。')


def curb(put):
    g = Shape()
    mats = [stone('树侧花岗石'+str(i+1),(.203+k,.187+k,.168+k),.88,.188,.0014)
            for i,k in enumerate((-.026,0.,.018,.044))]
    joint = stone('路缘勾缝',(.081,.068,.056),.479,.312,.0018)
    def edge(v):
        return np.array([spline(OUTER,v),v])
    def outer(v):
        return edge(v)-.112*normal(edge,v)
    low,high = OUTER[0][1],OUTER[-1][1]
    knots = np.linspace(low,high,182)
    panel(g,[[(*(edge(v)-normal(edge,v)*a),.267) for a in (.006,.105)]
             for v in knots],joint,.113)
    stone_strip(g,outer,low,high,.112,.161,.281,mats,Random(44),.614)
    put('弧路',KERB,g,'红坪转弯至长廊台阶下的连续路缘。高度按沿线灯座与泄水槽比例估计。')


def lane_foot(w):
    """A point on the roadside edge of the small dressed kerbs."""
    return np.array([spline(OUTER,w),w])


def bank_row(w,t):
    # At the return, the back of the kerb meets a very shallow fan
    # heading to the right. Its outer boundary follows the old drive.
    left,right = OUTER[0][1],OUTER[-1][1]
    s = t/6.38
    r = lane_foot(w)
    sweep = ease(w,.89,right)
    # On the first row follow the same grass boundary as outside(d) on
    # the timber walk. Bury the lap here, before the surfaces separate.
    end = ease(w,-28.491,left)
    dx = t*(1.-.239*ease(w,-28.,-35.5))
    turn = min(1.,t/11.659)
    dy = 1.858*(1.-(1.-turn)**7)+.102*turn*(1.-turn)
    south = ease(w,-28.,-35.5)
    x = r[0]-dx*(1.-sweep)+sweep*(-.836679*t+.547694*dy)
    v = w-.657*t*south+sweep*(.547694*t+.836679*dy-.031)
    x += (dx-.794*t+.016)*end
    v += (t*(.657*south-.608)-.011)*end
    roll = ease(t,.156,1.47)
    cross = .025*sin(.68*w+1.3*t)+.034*cos(w*.33-1.1*t)
    height = .264+roll*(.06+cross+.103*ease(w,-32.,-19.)*(1.-ease(w,-17.,-10.)))
    height += roll*.027*sin(w*1.29-1.07*t)-.005*ease(t,.81,5.87)
    height += .073*ease(w,-17.,-14.61)*(1.-ease(w,-12.11,-8.))*roll
    height += (.262-height)*sweep
    # Let the far ends lie below the next bed. Leave the rest of the
    # north border just under the turf introduced by drive_edge().
    height += (.279-height)*south
    height += end*(.266-height)
    height -= .358*ease(s,.753,1.)
    return float(x),float(v),float(height)


def meadow(put):
    g = Shape()
    lines = []
    for w in np.linspace(OUTER[0][1],OUTER[-1][1],188):
        lines.append([bank_row(w,t) for t in (.081,.155,.258,.479,*np.linspace(.7,6.38,25))])
    panel(g,lines,d.materials.get(PREFIX+'短草与裸土') or sod(),-.299)
    put('弧路',GREEN,g,'近路草带在白干树下略高，靠近斜坡和旧绿地处逐渐降低。')



LIGHTS = '弧路五盏叶纹灯及绿筒'
POSTS = ((-30.401,.813),(-21.850,.454),(-14.883,.505),(-4.672,.506),(5.112,.549))
JOINTS = (-30.141,-26.341,-22.903,-19.211,-15.551,-12.442,-8.792,-5.014,-1.845,1.084)
GULLY = -31.821


def fittings(put):
    from gallery_iron import grate,light_body
    g = Shape()
    raw = stone('水泥路旧伸缩缝',(.076,.063,.046),.308,.28,.0004)
    rng = Random(3163)
    for v in JOINTS:
        a,b,z = course(v)
        rows = [[],[]]
        for t in np.linspace(.007,.993,44):
            mid = v+rng.uniform(-.0024,.0024)
            for row,h in zip(rows,(-.005,.005)):
                p,q,_ = course(mid+h)
                rise = .0021*sin(pi*t)-.0014*ease(t,1.-.49/hypot(*(q-p)),1.)
                row.append((*(p+(q-p)*t),z+rise+.00058))
        panel(g,rows,raw,z-.007)
    # A patch of pale mortar crosses the path below the paired grilles.
    # It breaks short of the stone kerb, unlike a regular concrete seam.
    for m,(lo,hi) in enumerate(((.003,.512),(.514,.787),(.789,.992))):
        patch = stone('弧道补缝'+str(m+1),((.457,.398,.341),(.381,.338,.294),
                      (.31,.275,.246))[m],.357,.31,.00092)
        rows = [[],[]]
        start = -.036+.009*m
        for t in np.linspace(lo,hi,32):
            mi = -15.551+.087*t+.004*sin(34.*t)+rng.uniform(-.002,.002)
            for row,h in zip(rows,(start,.024-.003*m)):
                p,q,z = course(mi+h+rng.uniform(-.004,.004))
                rise = .0021*sin(pi*t)-.0014*ease(t,1.-.49/hypot(*(q-p)),1.)
                row.append((*(p+(q-p)*t),z+rise+.00187))
        panel(g,rows,patch,z-.006)
    bay = Shape()
    grate(bay)
    n = normal(lane_foot,GULLY)
    # The edge bar runs along the kerb. Allow for a slight fall across
    # the channel and a lap of pavement beyond the darker casting.
    angle = atan2(n[0],n[1])
    p = lane_foot(GULLY)+n*.236
    splice(g,transform(bay,place(*xy(p),ROAD-.0013,angle)))
    put('弧路',GRILL,g,'红坪起点右边有一副双列雨篦。按路面横缝的可见间距推至台阶前。')
    fixtures = Shape()
    for w,t in POSTS:
        x,v,z = bank_row(w,t)
        # Turn the perforated leaves toward the approaching camera.
        n = normal(lane_foot,w)
        splice(fixtures,transform(light_body(.086,1.018),place(x,-v,z,atan2(n[0],n[1])-1.21)))
    x,v,z = bank_row(-31.089,2.929)
    bottle = stone('草中绿筒',(.044,.093,.061),.527,.1,.0004,.27,.53)
    dark = stone('绿筒接缝',(.012,.025,.013),.68,.19,.0001)
    for a,b,r,s,m in ((-.036,.266,.086,.086,bottle),(.265,.292,.088,.096,bottle),
                      (.292,.327,.081,.081,dark),(.327,.341,.104,.104,bottle),
                      (.341,.362,.104,.041,bottle)):
        fixtures.rod((x,-v,z+a),(x,-v,z+b),r,m,24,s)
    put('弧路',LIGHTS,fixtures,'弧墙外到台阶前的蓝绿矮灯及首灯侧旁的绿筒。前后照片交叉定位，灯帽沿用全园同款。')


def install(st):
    from lakeside import writer
    put = writer(st,frame())
    road(put)
    planting(put)
    curb(put)
    meadow(put)
    fittings(put)



def routes():
    """Three parallel walks starting on the red apron and ending on the ramp."""
    ways = {}
    for i,t in enumerate((.24,.5,.76)):
        line = []
        for v in grid():
            a,b,z = course(v)
            point = world(a+(b-a)*t,z)
            line.append(point)
        x,y,z = line[0]
        line.insert(0,(x-1.16,y-.144,z))
        x,y,z = line[-1]
        line.extend([(x,y+.35,z),(x,y+1.35,z+.006)])
        ways['garden_walk_%d'%i] = line
    return ways


def verify():
    sc = scene('31')
    names = (PAVING,FACE,CULTURE,KERB,GREEN,GRILL,LIGHTS)
    road,bed,earth,kerb,bank,drain,lights = [sc.objects[TAG+label] for label in names]
    for ob in (road,bed,earth,kerb,bank,drain,lights):
        require(list(ob.users_scene)==[sc] and not ob.hide_render,ob.name)
    vertices = road.data.vertices
    knots = grid()
    require(len(knots)==road['横断面数'] and len(vertices)==2*11*len(knots)
            and road['最小断面宽']>2.7,'Narrow walk')
    require(all(5<=k<=11 for k in bed['分段数']) and len(bed['分段数'])==4,
            'Incomplete raised planter')
    check = 0
    # Re-read both kerb and planter margins, not just the central control line.
    for i,v in enumerate(knots):
        a,b,z = course(v)
        u = (b-a)/np.linalg.norm(b-a)
        for j,p in ((0,a-.016*u),(10,b+.014*u)):
            point = road.matrix_world @ vertices[11*i+j].co
            require((point-Vector(world(p,z))).length<.009,'Shifted road margins')
            check += 1
    from gallery_grass import collider
    height = collider(bank)
    pts = np.array([tuple(lights.matrix_world@v.co) for v in lights.data.vertices])
    for w,t in POSTS:
        a,b,z = bank_row(w,t)
        x,y,z = world((a,b),z)
        q = height(x,y)[0]
        near = pts[np.linalg.norm(pts[:,:2]-[x,y],axis=1)<.105,2]
        require(q and abs(q.z-z)<.01 and len(near)>1200 and
                min(near)<q.z<max(near) and .598<max(near)-q.z<.638,'Unseated path light')
    return dict(planter_panels=list(bed['分段数']),edge_samples=check,
                lights=len(POSTS),road_width_m=round(road['最小断面宽'],3))
