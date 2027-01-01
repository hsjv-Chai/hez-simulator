# SPDX-License-Identifier: GPL-3.0-or-later
"""Timber walk south of the auditorium. Scene 31 only.

V53 at 58–84 s shows the flared entrance in both directions. The path
continues in gallery_wood. Survey points
are horizontal distances across the entrance and along the pergola. Apply
one similarity to the posts, their roof, the floor and the garden.
"""
from math import sin, cos, hypot, tau, pi, sqrt
from random import Random

from mathutils import Matrix, Vector
from kit import Shape, scene
from survey_parts import beam, grain, require, section, tree
from gallery_cheek import blend
from gallery_east import frame
from gallery_fittings import TAG, finish

NAME = '西南门外木廊'
POSTS = '首跨双柱与内廊方柱'
RAILS = '木廊上下横枨和承梁'
SHADE = '木廊挑头横片与树孔'
WIRE = '木廊黑线夹与檐下方灯'
GLOW = '廊口白叶纹绿灯'
EDGE = '红坪外侧石缘和草坡'
TREADS = '木廊错拼荔枝面石板'
STONE = '木廊石组与苔点'
BRUSH = '木廊蕨叶和沿阶草'

# Local x,v in gallery_east. After the SW rotation the red forecourt falls
# 1.03 m inside the measured entrance. Move the whole walk, leaving .40 m
# from the red edge to the transverse origin. No stretching of either bay.
SURVEY = (3.785,-41.052)
OFFSET = 1.423
A, B = .64531075,-.76392017
X, V = blend(SURVEY)
X += B*OFFSET
V -= A*OFFSET

# Constant grade of the old red slab, measured side of the slab in s,d.
RED = .21518
BANK = .279
TOP = .284
TURN = 1.142644
LEFT = -4.614119
LAST = 7.2611
END = 16.56
PAVERS = 17.02
# Outer/inner left, inner/outer right. Pairs 2–6 are single posts. Their
# left and right bearings were read in e24, e29, e71, e73 and e76.
ROWS = (((-2.248,.076),(-1.558,.031),(1.541,.019),(2.245,.107)),
        ((-2.023,2.200),(-1.240,2.023),(1.197,2.006),(1.803,2.059)),
        ((-1.320,4.805),(1.115,4.748)),
        ((-1.372,7.733),(1.059,7.772)),
        ((-1.379,10.833),(1.027,10.562)),
        ((-1.493,13.741),(.955,13.624)),
        ((-1.512,16.395),(.893,END)))
# At the very end a tree masks part of the last right-hand post. Align
# the remaining part with the last repeat, without guessing the turn.
Z0, BEAR, BOARD = .487,3.455,3.586
WOOD = .196
OPEN = (-1.693,1.325)
NOTE = 'V53 西南红坪与树下木廊，按两侧机位校柱脚和木梁。前坪接调整后的廊口，木廊按同一比例与转角定位。最后一对柱及地形局部按相邻尺寸估计。'


def local(s,d,z):
    return X+A*s+B*d,V+B*s-A*d,z


# V53 e+p at the hall, V07 in the trees, V11 from the bench.
# A single similarity keeps the tower-facing bays, roof and pavilion square.
# The handover note gives the independently measured control residuals.
ORIGIN = (-113.72,104.45)
TURN_DEGREES = 3.62
SCALE = .866
def basis():
    prior = baseline()
    m = Matrix.Rotation(TURN_DEGREES*pi/180.,4,'Z') @ prior
    m = m @ Matrix.Diagonal((SCALE,SCALE,SCALE,1.))
    m.translation = Vector((*ORIGIN,RED*(1.-SCALE)))
    return m


def baseline():
    return frame() @ Matrix(((A,B,0.,X),(-B,A,0.,-V),
                             (0.,0.,1.,0.),(0.,0.,0.,1.)))


def rim(s):
    return -.27461737+(s-TURN)*(.10663523 if s<TURN else -.371653)


def centre(d):
    return -.0219*d


def grade(d):
    if d<=-.404:
        return RED
    if d<=-.292:
        return TOP
    if d<=.72:
        return .303+.125*(d+.292)/1.012
    if d<=5.9:
        return .428+.0088*(d-.72)
    return .473584+.0048*(d-5.9)


def walk(d):
    """World XYZ of the stone walk, d in metres from the first posts."""
    return tuple(basis()@Vector((centre(d),d,grade(d))))


def clamp(t):
    return min(1.,max(0.,t))


def smooth(t):
    t = clamp(t)
    return t*t*(3.-2.*t)


def outside(d):
    # Continue the surveyed grass return from the curved path. Hide the
    # initial section of its obsolete stone strip. Fade out past d=6 m.
    if d<4.138:
        return LEFT+.010756*(d+.88849)-.096*smooth((d-3.67)/.42)
    if d<5.78:
        return -4.65605-.67154*(d-4.138)
    return -5.75871+2.93871*smooth((d-5.78)/1.94)


def right(d):
    return 5.57-1.31*smooth((d-.34)/4.45)+(LAST+.039-5.57)*smooth((.72-d)/3.12)


def lawn(s,d):
    # The old red edge is flat. Rise towards the flanks of the stone path,
    # then roll down to the pre-existing turf and the adjacent stone lane.
    x = s-centre(d)
    up = smooth((d-rim(s)-.113)/.54)
    base = grade(d)-.017
    rise = (.128+.017*sin(2.7*d+4.2*s)+.013*sin(3.41*s-d))*smooth((abs(x)-.72)/.76)
    rise += .068*smooth((s-1.03)/1.2)*(.5+.5*sin(.74*d))
    middle = base+rise
    if s<0.:
        edge = .279-.334*smooth((d-5.65)/1.96)
        left = outside(d)
        f = smooth((s-left)/max(.34,-left-1.98))
        body = edge+f*(middle-edge)
    else:
        # Bring the soil back down to the old base beneath the bin.
        side = right(d)
        fall = smooth((d+.15)/.92)*(1.-smooth((d-1.51)/1.46))
        side += (3.57-side)*fall
        body = middle+(-.065-middle)*smooth((s-2.25)/(side-2.25))
    z = BANK+(body-BANK)*up
    # Let the outer row lap *under* the approach grass beyond the
    # prescribed common edge. Avoid coincident faces at the return.
    z -= .006*smooth((d-3.68)/.36)*smooth((LEFT+.010756*(d+.88849)-s)/.061)
    from gallery_underwood import porch_bank
    z = porch_bank(s,d,z,grade(d))
    return z+(-.066-z)*smooth((d-PAVERS)/2.56)

# The originals stay on their original scenes. These 31-only copies retain
# their mesh data. Locations beside the path are constrained estimates.
# (original name, s, d, z, yaw adjustment, source s, source d)
SHIFTS = (
    ('水杉.009', 5.7200,20.3190,0.7337,0.150, 0.3466,17.0491),
    ('香樟.054', -1.6900,1.4790,0.5124,1.980, 1.2493,1.8886),
)

def originals():
    """Change 31 object transforms only. The mesh and the other scenes stay intact."""
    src = scene('31')
    out, mx = {},basis()
    inv = mx.inverted()
    for name,s,d,z,turn,old_s,old_d in SHIFTS:
        ob = src.objects[name]
        require(not ob.parent and scene('01').objects.get(name)==ob,
                'Shared garden source changed '+name)
        old = baseline().inverted()@ob.matrix_world
        require(hypot(old.translation.x-old_s,old.translation.y-old_d)<.009,
                'Moved garden source '+name)
        dup = ob.copy()
        dup.name = TAG+'木廊旁'+name
        local_rot = Matrix.Rotation(turn,4,'Z')
        delta = local_rot @ old
        delta.translation = Vector((s,d,z))
        dup.matrix_world = mx@delta
        dup['HZ2_基准'] = name
        dup['HZ2_依据'] = '木廊柱脚、石路和草坡避让。在原路旁留出通行空间，树、灌丛和长椅位置为估计。'
        out[name] = dup
    return out


def wood_set(key,tones):
    from gallery_joinery import paints
    return paints('木廊'+key,tones)


def dressed(g,p,q,z,b,h,mat,first=.0,last=.0,endgrain=None):
    """Beam with a small lip and the concave cut visible at the eaves."""
    (x,y),(X1,Y1) = p,q
    length = hypot(X1-x,Y1-y)
    ux,uy = (X1-x)/length,(Y1-y)/length

    def curl(run):
        if not run:
            return [(0.,0.)]
        return [(run*(1.-cos(pi*i/16)),(h-.018)*(1.-sin(pi*i/16)))
                for i in range(9)]

    outline = curl(first)+[(length-a,c) for a,c in reversed(curl(last))]
    outline.extend(((length,h),(0.,h)))
    def side(k):
        return [(x+ux*u+k*uy*b*.5,y+uy*u-k*ux*b*.5,z+v) for u,v in outline]
    if endgrain is None:
        g.shell(side(-1.),side(1.),mat)
        return

    # A rounded arris leaves the transverse gaps legible from below.
    # Expose the dark cut end and a paler weathered soffit.
    dark,pale = endgrain
    n = len(outline)
    vs,fs = [],[]
    for y0,dz in ((-1.,.011),(-1.+.021/b,.0),(1.-.021/b,.0),(1.,.011)):
        vs.extend((u,v,w+dz*(1.-1.31*(w-z)/h)) for u,v,w in side(y0))
    for j in range(3):
        for i in range(n):
            a = j*n+i
            c = j*n+(i+1)%n
            fs.append((a,c,c+n,a+n))
    fs.extend((tuple(reversed(range(n))),tuple(range(3*n,4*n))))
    index = len(g.faces)
    g.solid(vs,fs,mat)
    for surface in (dark,pale):
        if surface not in g.mats:
            g.mats.append(surface)
    for j in range(3):
        for i,(u,v) in enumerate(zip(outline,outline[1:]+outline[:1])):
            if j!=1 or abs(v[0]-u[0])<length*.36:
                m = dark
            elif v[0]>u[0]:
                m = pale
            else:
                m = mat
            g.indices[index+j*n+i] = g.mats.index(m)


def pillars(add):
    g,h = Shape(),Shape()
    timber = wood_set('旧柱',
                      ((.187,.081,.052),(.121,.049,.036),(.154,.067,.043),
                       (.102,.041,.028),(.203,.094,.065)))
    ties = wood_set('榫枨',((.110,.052,.033),(.143,.061,.043)))
    beams = wood_set('顺梁',((.082,.034,.023),(.129,.064,.042)))
    cnt = 0
    for i,row in enumerate(ROWS):
        for j,(s,d) in enumerate(row):
            a,r = WOOD*.5,.006
            xy = [(s+u,d+v) for u,v in ((-a+r,-a),(a-r,-a),(a,-a+r),(a,a-r),
                                        (a-r,a),(-a+r,a),(-a,a-r),(-a,-a+r))]
            col = (2,3,4,0)[j] if not i else (3*i+j)%len(timber)
            section(g,xy,min(lawn(s,d)-.14,.297),BEAR,timber[col])
            cnt += 1
        if i>1:
            continue
        for left,right in (row[:2],row[2:]):
            for z in ((1.514,3.174) if not i else (1.56,3.228)):
                beam(h,(*left,z),(*right,z),.104,.136,ties[i])
    col = add(POSTS,g)
    col['柱数'] = cnt
    col['柱行'] = [len(row) for row in ROWS]

    # The four entrance runners change bearing over the second set of posts.
    # From that junction the inner pair alone carries the regular bays.
    for j in range(4):
        (x,y),(u,v) = ROWS[0][j],ROWS[1][j]
        k = (u-x)/(v-y)
        p = x-.337*k,y-.337
        last = .082 if j in (1,2) else .175
        q = u+last*k,v+last
        dressed(h,p,q,BEAR,.166,BOARD-BEAR,beams[j%2],.222)
        if j in (0,3):
            beam(h,(x,y,3.174),(u,v,3.174),.109,.131,beams[0])
    for k in (0,1):
        seq = [ROWS[1][1+k]]+[row[k] for row in ROWS[2:]]
        for i,((x,y),(u,v)) in enumerate(zip(seq,seq[1:])):
            # Keep joint faces inside the post outline.
            slope = (u-x)/(v-y)
            a = -.016
            b = .015 if i<4 else .332
            z = BEAR-.0016*(1+i%2)
            dressed(h,(x+a*slope,y+a),(u+b*slope,v+b),z,.148,
                    BOARD-z+.001*(1+i%2),beams[k],0.,.196 if i==4 else 0.)
            beam(h,(x,y,3.210),(u,v,3.210),.099,.127,beams[1-k])
    ob = add(RAILS,h)
    ob['双柱横枨'] = 8


def slat(i):
    d = -.300+i*.412
    mid = centre(d+.19)
    span = 2.716-.154*(d+.196) if i<6 else 2.026
    return mid-span,mid+span,d,d+.368


def canopy(add):
    g = Shape()
    boards = wood_set('横片',
                      ((.185,.098,.066),(.158,.080,.059),(.141,.067,.043),
                       (.213,.112,.082),(.116,.061,.046)))
    # Two closely spaced boards leave a small slot for the whitewashed
    # entrance tree. Keep each of the four cut ends supported by a runner.
    count = 42
    dark = wood_set('端面',((.051,.020,.014),(.088,.039,.024)))
    pale = wood_set('风化板底',
                    ((.198,.126,.094),(.232,.168,.137),(.164,.107,.086)))
    for j in range(count):
        a,b,y,Y = slat(j)
        m = boards[(j*11+j//4)%len(boards)]
        ends = [(a,b,.342,.342)]
        if j in (3,4):
            ends = [(a,OPEN[0]-.229,.342,.0),(OPEN[0]+.229,b,.0,.342)]
        for x,u,f,l in ends:
            dressed(g,(x,(y+Y)/2),(u,(y+Y)/2),BOARD,Y-y,.154,m,f,l,(dark[j%2],pale[j%3]))
    ob = add(SHADE,g)
    ob['挑头横片'] = count
    ob['树孔分片'] = [4,5]

def mineral(key,rgb,size=124.):
    m = finish('木廊'+key,rgb,.89)
    grain(m,size,.00163,.284)
    return m


def turf():
    from gallery_surface import Finish
    f = Finish('木廊树下杂色短草',(.145,.156,.047),.94)
    broad = f.noise(1.66,3.,.71)
    fine = f.noise(139.,2.,.56)
    base = f.mix((.077,.075,.021,1.),(.241,.265,.070,1.),
                 f.ramp(broad,.282,.709,.0,1.),'MIX')
    from gallery_underwood import stipple
    base = stipple(f,base)
    f.set('Base Color',f.mix(base,f.ramp(fine,.27,.69,.58,1.36)))
    f.relief(fine,.006,.58)
    return f.ready()


def grass_grid(g,mat):
    # Fit both the oblique front stones and the common boundary of the
    # curved path. The far and east edges sink into the old turf.
    n = 81
    ys = [(.72,i/8.) for i in range(9)]
    ys.extend((.72+.18*i,1.) for i in range(1,106))
    vs,faces = [],[]
    for j,(depth,f) in enumerate(ys):
        left = outside(depth)
        for i in range(n+1):
            a = i/n
            x0 = LEFT-.014094
            start = x0+(LAST+.039-x0)*a
            if i==0:
                d0 = rim(LEFT)+.111102
            else:
                d0 = min(-.274617+(start-TURN)*k+.111*sqrt(1.+k*k)
                         for k in (.10663523,-.371653))
            d = d0+(depth-d0)*f
            s = start+(left+a*(right(depth)-left)-start)*f
            if i==0 and j:
                s = outside(d)
            z = lawn(s,d)
            vs.append((s,d,z))
            if not (i and j):
                continue
            u = len(vs)-1
            p,q,r,t = u-n-2,u-n-1,u,u-1
            faces.extend(((p,q,t),(q,r,t)) if (i+j)%2 else ((p,q,r),(p,r,t)))
    count = len(vs)
    vs.extend((x,y,-.146) for x,y,z in vs[:count])
    top = len(faces)
    faces.extend(tuple(count+i for i in reversed(f)) for f in faces[:top])
    edge = (list(range(n))+list(range(n,count-n-1,n+1))+
            list(range(count-1,count-n-1,-1))+list(range(count-n-1,0,-n-1)))
    for p,q in zip(edge,edge[1:]+edge[:1]):
        faces.append((p,p+count,q+count,q))
    g.solid(vs,faces,mat,range(top))


def front_band(add):
    g = Shape()
    grass_grid(g,turf())
    kerbs = [mineral('斑灰条石'+str(j),col) for j,col in enumerate((
        (.198,.160,.137),(.236,.214,.181),(.237,.196,.158),(.191,.166,.153)))]
    dark = mineral('石缘细灰缝',(.080,.065,.052))
    # The first end cut is shared with gallery_approach. The second is
    # the miter at the existing red slab vertex 214.
    base = ((LEFT,rim(LEFT)),(TURN,rim(TURN)),(LAST,rim(LAST)))
    back = ((LEFT-.014094,rim(LEFT)+.111102),(TURN+.01436,-.160455),
            (LAST+.039,-.274617+(LAST+.039-TURN)*(-.371653)+.119484))
    count = 0
    for i in (0,1):
        def end(t):
            return [tuple(a+t*(b-a) for a,b in zip(row[i],row[i+1]))
                    for row in (base,back)]
        length = hypot(*(b-a for a,b in zip(base[i],base[i+1])))
        n = round(length/.641)
        for j in range(n):
            t0,t1 = j/n,(j+1)/n
            xa,xb = end(t0)
            ya,yb = end(t1-(.008/length if j<n-1 else .0))
            section(g,[xa,ya,yb,xb],.172,TOP,kerbs[(j*3+i)%4])
            if j<n-1:
                za,zb = end(t1)
                section(g,[ya,za,zb,yb],.184,TOP-.006,dark)
            count += 1
    ob = add(EDGE,g)
    ob['石缘段数'] = count


# d at each transverse gap. A zero entry in the second table is a full
# slab. The broken runs in the foreground follow the view down the path.
GAPS = (-.283,.269,.696,1.110,1.540,1.996,2.471,2.969,3.449,
        3.933,4.437,4.921,5.437,5.932,6.438,6.959,7.474,
        7.983,8.488,8.976,9.484,9.991,10.495,10.985,11.472,
        11.947,12.426,12.947,13.453,13.977,14.49,14.986,15.494,
        16.005,16.51,PAVERS)
JOINTS = (0,0,.38,0,.30,.633,0,.855,.136,0,.43,.641,.20,.599,.325,
          .463,0,.28,.699,.45,.613,.18,.67,.393,.73,0,.49,.241,
          .59,.366,.65,.25,.539,.72,.382)


def paving(add):
    g = Shape()
    from gallery_meadow import stone_palette
    stone,_ = stone_palette()
    rng = Random(531229)
    require(len(JOINTS)+1==len(GAPS),'Unknown path course')
    count = 0
    for i,ratio in enumerate(JOINTS):
        y,Y = GAPS[i:i+2]
        left,right = -.814+rng.uniform(-.036,.036),.807+rng.uniform(-.032,.039)
        mid = left+ratio*(right-left)
        runs = [(left,right)] if not ratio else [(left,mid-.019),(mid+.019,right)]
        for x,X1 in runs:
            width = X1-x
            front,back = y+.018,Y-.017
            oblique = rng.uniform(-.006,.006)
            def point(a,b):
                d = front+b*(back-front)+oblique*(a-.5)
                s = x+a*width+centre(d)
                if i==0:
                    # The first front edge follows the curb.
                    d += (1.-b)*(s*.10663523)
                return s,d
            outline = [point(a,b) for a,b in (
                (.036,0.),(.67,.005),(.97,.0),(1.,.043),(.995,.475),
                (1.,.953),(.962,1.),(.342,.998),(.039,1.),(.0,.951),
                (.007,.397),(0.,.079))]
            h0 = .303 if i==0 else grade(y)
            h1 = grade(Y)
            level = rng.uniform(-.003,.003)
            def z(s,d):
                return h0+(h1-h0)*(d-y)/(Y-y)+level
            cx,cy = point(.5,.5)
            bottom = [(u,v,z(u,v)-.086) for u,v in outline]
            shoulder = [(u,v,w+.078) for u,v,w in bottom]
            cap = [(u+.018*(cx-u),v+.033*(cy-v)) for u,v in outline]
            vs = bottom+shoulder+[(u,v,z(u,v)) for u,v in cap]
            n = len(cap)
            fs = [tuple(reversed(range(n))),tuple(range(n*2,n*3))]
            for a in range(n):
                b = (a+1)%n
                fs.extend(((a,b,b+n,a+n),(a+n,b+n,b+2*n,a+2*n)))
            g.solid(vs,fs,rng.choice(stone))
            count += 1
    ob = add(TREADS,g)
    ob['石板行数'] = len(JOINTS)
    ob['石板块数'] = count

def lighting(add):
    wire = Shape()
    coat = finish('梁下黑漆小灯',(.019,.022,.025),.48,.28)
    jacket = finish('木廊包线',(.017,.014,.011),.73)
    tin = finish('木廊包线卡',(.533,.494,.422),.37,.54)
    diffuser = finish('木廊灯底磨砂片',(.463,.447,.365),.43)
    x,y = 1.649,.100
    wire.rod((x,y,.334),(x,y,BOARD-.018),.012,jacket,10)
    for z in (.523,.884,1.251,1.616,1.976,2.346,2.715,3.077,3.402):
        wire.rod((x,y,z-.009),(x,y,z+.009),.015,tin,12)
        wire.box(x-.011,y,z,.012,.043,.014,tin)
    # Short return to the square box beneath the second cross panel.
    turns = ((x,y,BOARD-.021),(1.605,.159,BOARD-.026),(.32,.17,BOARD-.029),
             (.09,.24,BOARD-.125),(-.123,.364,BOARD-.076),(-.253,.547,BOARD-.068))
    for a,b in zip(turns,turns[1:]):
        wire.rod(a,b,.0065,jacket,8)
    x,y = -.263,.577
    wire.box(x,y,BOARD-.044,.129,.125,.089,coat)
    # A small tilted rectangular fitting. No inferred night brightness.
    c,s = cos(.503),sin(.503)
    def box(a,b,t,u,w,h,m):
        p = (x+a,y+c*b-s*t,BOARD-.192+s*b+c*t)
        q = (0.,-s*h*.5,c*h*.5)
        beam(wire,tuple(k-j for k,j in zip(p,q)),tuple(k+j for k,j in zip(p,q)),
             u,w,m,(1.,0.,0.))
    box(0.,0.,0.,.159,.051,.251,coat)
    box(0.,.026,.0,.121,.006,.213,diffuser)
    for j in range(6):
        box(.0,-.027,.032*(j-2.5),.133,.009,.005,coat)
    ob = add(WIRE,wire)
    ob['抱箍'] = 9

    # The other approach lights use the same die-cut sleeve. The
    # trefoil centres seen in e39 sit on either side of the camera.
    from gallery_iron import light_body
    x,y,z = 1.093,.093,.336
    g = light_body(.124,-1.582)
    g.verts = [(u+x,v+y,w+z) for u,v,w in g.verts]
    ob = add(GLOW,g)
    ob['叶纹组'] = 4


def garden(add):
    rng = Random(531526)
    stone = [mineral('青灰石'+str(i+1),v,62.) for i,v in enumerate((
        (.115,.105,.103),(.178,.169,.149),(.135,.133,.114)))]
    for mat in stone:
        t = mat.node_tree
        bs = next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
        col = bs.inputs['Base Color']
        spot = t.nodes.new('ShaderNodeTexNoise')
        spot.inputs['Scale'].default_value = 12.
        spot.inputs['Detail'].default_value = 4.1
        xyz = next(n for n in t.nodes if n.type=='TEX_COORD')
        t.links.new(xyz.outputs['Object'],spot.inputs[0])
        patch = t.nodes.new('ShaderNodeMapRange')
        t.links.new(spot.outputs[0],patch.inputs[0])
        patch.inputs[1].default_value,patch.inputs[2].default_value = .584,.682
        mix = t.nodes.new('ShaderNodeMixRGB')
        t.links.new(patch.outputs[0],mix.inputs[0])
        t.links.new(col.links[0].from_socket,mix.inputs[1])
        mix.inputs[2].default_value = (.048,.070,.011,1.)
        t.links.new(mix.outputs[0],col)
        spot.location,patch.location = (-470.,558.),(-230.,561.)
        mix.location,bs.location = (15.,402.),(248.,261.)
    g = Shape()
    samples = ((2.044,.710,.192,.279,.257),(2.301,.405,.195,.194,.110),
               (2.431,.783,.332,.168,.116),(2.518,1.29,.229,.163,.087),
               (1.668,.598,.125,.148,.069),(-1.369,.784,.171,.134,.145),
               (-1.256,1.048,.086,.067,.035),(-1.286,.461,.110,.128,.089),
               (-1.528,2.401,.211,.180,.112),(-1.547,2.708,.131,.149,.069))
    for k,(x,y,r,a,h) in enumerate(samples):
        z = lawn(x,y)
        vs = []
        for dz,R in ((-.64,.69),(-.09,1.),(.54,.79),(.83,.42)):
            for j in range(9):
                u = tau*(j+rng.uniform(-.17,.17))/9.
                q = R*rng.uniform(.79,1.17)
                vs.append((x+r*(q*cos(u)+.22*dz),y+a*q*sin(u),
                           z+h*(dz+rng.uniform(-.17,.17))))
        fs = [tuple(range(8,-1,-1)),tuple(range(27,36))]
        for j in range(27):
            i = j+1 if j%9<8 else j-8
            fs.extend(((j,i,i+9),(j,i+9,j+9)))
        g.solid(vs,fs,stone[k%3])
    ob = add(STONE,g)
    ob['石数'] = len(samples)
    g = Shape()
    fern = [finish('木廊蕨片'+str(j+1),v,.68) for j,v in enumerate((
        (.069,.154,.013),(.125,.235,.026),(.186,.304,.031),(.102,.212,.026)))]
    tufts = [finish('木廊细草'+str(j+1),v,.76) for j,v in enumerate((
        (.034,.070,.018),(.053,.115,.028),(.074,.137,.042),(.086,.115,.035)))]

    def blade(x,y,z,angle,width,r,h,arch,leaf):
        ct,st = cos(angle),sin(angle)
        vs,fs = [],[]
        n = 9 if leaf else 6
        for j in range(n+1):
            u = j/n
            curl = .040*sin(u*pi*1.72) if leaf else .011*sin(u*pi)
            cx = x+ct*r*u-st*curl
            cy = y+st*r*u+ct*curl
            cz = z+h*u+arch*u*(1.-u)
            slope = h+arch*(1.-2.*u)
            w = width*(sin(pi*(.07+u*.916))**.66)
            w *= 1.+.074*sin(u*18.3)
            ridge = w*(.23 if leaf else .29)/hypot(slope,r)
            for a,b in ((1,0),(0,1),(-1,0),(0,-.32)):
                vs.append((cx-st*w*a-ct*slope*ridge*b,cy+ct*w*a-st*slope*ridge*b,
                           cz+r*ridge*b))
            if j:
                for i in range(4):
                    p,q = (j-1)*4+i,(j-1)*4+(i+1)%4
                    fs.append((p,q,q+4,p+4))
        fs.extend(((3,2,1,0),tuple(range(n*4,n*4+4))))
        g.solid(vs,fs,rng.choice(fern if leaf else tufts),range(len(fs)-2))

    x,y = 2.202,1.104
    z = lawn(x,y)
    for j in range(37):
        u = j/36.
        r = rng.uniform(.27,.486)*(1.-.78*u)
        blade(x,y,z-.024,j*2.40,.018+rng.uniform(.009,.032),r,
              .101+.426*u+rng.uniform(-.032,.066),.472-.25*u,True)
    clumps = ((1.551,.971,.202),(1.89,1.296,.216),(2.280,1.849,.173),
              (1.169,1.672,.178),(-1.242,2.875,.217),(-1.625,3.053,.217),
              (-1.116,.32,.089),(-1.109,1.243,.096),(-1.026,1.889,.071),
              (.936,14.74,.202),(.812,15.123,.241),(-1.625,12.04,.173))
    for x,y,r in clumps:
        for j in range(46):
            a = j*2.399
            u = rng.uniform(.04,.865)
            px,py = x+.32*r*cos(a),y+.32*r*sin(a)
            blade(px,py,lawn(px,py)-.029,a,.0098,r*(1.-.83*u),
                  .024+u*r,.88*r*(3.3-2.*u),False)
    ob = add(BRUSH,g)
    ob['阔叶'] = 37
    ob['草丛'] = len(clumps)

def install(st):
    mx = basis()
    def add(key,g):
        ob = st.add(NAME,key,g,(0.,0.,0.),note=NOTE)
        ob.matrix_world = mx
        return ob
    front_band(add)
    paving(add)
    pillars(add)
    canopy(add)
    lighting(add)
    garden(add)


def verify():
    sc,src = scene('31'),scene('01')
    mx = basis()
    inv = mx.inverted()
    def get(key):
        ob = sc.objects[TAG+key]
        require(list(ob.users_scene)==[sc] and
                (ob.matrix_world.translation-mx.translation).length<.001,
                'Pergola reference moved '+key)
        return ob
    posts,rails,roof,lights,cable = map(get,(POSTS,RAILS,SHADE,GLOW,WIRE))
    turf,stone,fern,rock = map(get,(EDGE,TREADS,BRUSH,STONE))
    require(list(posts['柱行'])==[4,4,2,2,2,2,2] and posts['柱数']==18 and
            rails['双柱横枨']==8 and roof['挑头横片']==42 and
            list(roof['树孔分片'])==[4,5],'Timber frame')
    require(lights['叶纹组']==4 and cable['抱箍']==9 and
            rock['石数']==10 and fern['阔叶']==37 and fern['草丛']==12,
            'Entry fittings')
    for name,s,d,z,turn,u,v in SHIFTS:
        ob = sc.objects[TAG+'木廊旁'+name]
        orig = src.objects[name]
        # Scene 01 may be unevaluated just after opening the file.
        require(orig.parent is None,'Shared garden parent '+name)
        old = baseline().inverted()@orig.location
        require(name not in sc.objects and list(ob.users_scene)==[sc] and
                ob.data==orig.data and hypot(old.x-u,old.y-v)<.009 and
                (inv@ob.matrix_world.translation-Vector((s,d,z))).length<.002,
                'Pergola tree or furnishing '+name)
    col = tree([posts],mx)
    for row in ROWS:
        for s,d in row:
            for h in (.89,2.35,3.4):
                p = col.ray_cast((s-.19,d,h),(1.,0.,0.),.27)[0]
                require(p is not None and abs(p.x-s+WOOD*.5)<.001,'Post face')
    leaves = tree([roof],mx)
    for j in range(42):
        a,b,y,Y = slat(j)
        for s in (.0,b-.036):
            hit = leaves.ray_cast((s,(y+Y)*.5,4.),(0.,0.,-1.),.75)[0]
            require(hit is not None and abs(hit.z-BOARD-.154)<.001,'Missing eave')
    for i in (-1.,.0,1.):
        for j in (-1.,0.,1.):
            p = OPEN[0]+i*.167,OPEN[1]+j*.148,4.
            require(leaves.ray_cast(p,(0.,0.,-1.),.9)[0] is None,'Tree slot')
    path = tree([stone,turf],mx)
    clear = tree([posts,rails,roof,lights,cable,fern,rock],mx)
    height_error,samples = 0.,0
    require(stone['石板行数']==len(JOINTS) and
            stone['石板块数']==sum(1+bool(r) for r in JOINTS),'Paving count')
    for i,(y,Y) in enumerate(zip(GAPS,GAPS[1:])):
        for k in (.22,.52,.78):
            d = y+k*(Y-y)
            for x in (-.54,-.28,.0,.28,.54):
                s = centre(d)+x
                p = path.ray_cast((s,d,1.),(0.,0.,-1.),1.1)[0]
                require(p is not None and abs(p.z-grade(d))<.048,'Path gap')
                require(clear.ray_cast((s,d,p.z+.011),(0.,0.,1.),2.47)[0] is None,
                        'Pergola headroom')
                height_error = max(height_error,abs(p.z-grade(d)))
                samples += 1
    return dict(posts=18,slats=42,stone_rows=len(JOINTS),
                stones=stone['石板块数'],path_samples=samples,
                stone_deviation=round(height_error,4),old_copies=len(SHIFTS),
                last_pair=END,backset=OFFSET)
