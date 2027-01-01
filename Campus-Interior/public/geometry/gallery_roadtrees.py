# SPDX-License-Identifier: GPL-3.0-or-later
"""Whitewashed trees on the east bend of the music hall, scene 31 only.

V53 112–135 s and V37 127–128 s give stem centres, paint edges and the
large elbows. The same turn is visible across the steps in V37 at 160 s.
Offsets in the branch survey below use world east, north and height above
each root collar. Top shoots, the reverse side and winter colour are estimates.
"""
from math import cos, hypot, pi, sin, tau
from random import Random

import numpy as np
from mathutils import Vector

from kit import bpy, scene
from survey_parts import require
from gallery_fittings import TAG
from gallery_surface import Finish, PREFIX
from gallery_bark import WASH
from gallery_grass import BLADE, collider, translucency
from gallery_verge import Planting
from gallery_approach import GREEN, POSTS, bank_row, world
import gallery_boughs as boughs


UP = Vector((0.,0.,1.))
LABEL = '低叉冬树·'
AXIS = '叉后横纹轴向'
NOTE = ('V53 112–135 秒、V37 127 秒回看与 160 秒西望。'
        '依树干白带、根颈及分杈对位，保留原地坪接口。远梢、树后、种名和叶量估计。')
# Position, diameter below the fork, limewash height, top and root rise.
SURVEY = (
    ('石旁双叉',-91.842,118.336,.418,1.088,6.861,.056),
    ('落叶下坡',-88.488,123.923,.257,.914,5.744,.055),
    ('灯后低叉',-86.791,128.221,.319,.973,5.178,.062),
    ('转角三叉',-84.251,132.565,.137,.821,4.693,.049),
    ('阶前小树',-82.993,135.447,.281,.929,5.543,.063),
    ('展廊对岸',-77.702,136.989,.268,1.061,5.390,.0))
# Hand-measured elbows and leading limbs in metres. Tree 3's lower elbow
# reaches north by over one metre before turning up beside the bent road.
LIMBS = (
    (((.016,.017,2.317,.174),(-.317,.248,2.641,.156),
      (-.752,.535,2.949,.135),(-.964,.933,3.286,.122),(-1.296,1.119,3.728,.091)),
     ((.0,.0,2.186,.172),(.137,.028,2.782,.157),(.208,.064,3.234,.128),
      (.189,.116,3.661,.106),(.282,.202,4.078,.091)),
     ((.094,.047,2.737,.125),(.373,-.339,3.036,.099),(.591,-.688,3.422,.08),
      (.853,-.911,3.662,.061)),
     ((-.725,.537,2.938,.091),(-.903,.188,3.312,.072),(-1.274,-.115,3.724,.059)),
     ((.193,.099,3.582,.083),(.443,.557,3.893,.064),(.577,.873,4.336,.053))),
    (((.029,.014,.914,.098),(-.079,.049,1.268,.088),(-.233,.163,1.837,.078),
      (-.699,.227,1.963,.064),(-.968,.259,2.063,.059),(-1.238,.379,2.141,.048),
      (-1.501,.443,2.422,.044)),
     ((.021,.019,.946,.099),(.053,-.124,1.412,.076),(.082,-.194,1.984,.068),
      (.147,-.335,2.429,.061),(.127,-.393,2.911,.046)),
     ((-.165,.138,1.566,.085),(-.249,.22,1.931,.075),(-.326,.205,2.265,.065),
      (-.428,.221,2.714,.051),(-.52,.248,3.187,.042)),
     ((-.321,.226,2.294,.046),(-.646,.349,2.451,.038),(-.792,.485,2.572,.032),
      (-.906,.781,2.899,.027)),
     ((.116,-.306,2.394,.048),(.237,-.073,2.603,.038),(.409,.103,2.979,.03)),
     ((-.673,.218,1.975,.043),(-.913,.037,2.115,.034),(-1.159,-.154,2.245,.027))),
    (((-.043,.031,.872,.127),(-.066,.294,.949,.105),
      (-.105,.548,.966,.097),(-.166,.833,1.097,.087),(-.189,1.025,1.239,.074),
      (-.355,1.122,1.484,.069),(-.499,1.163,1.736,.062),(-.578,1.291,2.109,.053),
      (-.673,1.455,2.463,.048),(-.783,1.639,2.879,.039)),
     ((-.051,.042,.862,.104),(-.105,-.059,1.219,.094),
      (-.165,-.118,1.623,.087),(-.174,-.167,1.935,.079),
      (-.224,-.113,2.319,.066),(-.293,-.05,2.623,.057)),
     ((-.041,.021,.943,.102),(.073,.312,1.177,.084),(.184,.571,1.238,.065),
      (.318,.943,1.345,.055),(.602,1.391,1.505,.047),(.783,1.581,1.786,.037),
      (.827,1.715,2.103,.028)),
     ((-.032,.037,.942,.113),(.033,.195,1.354,.083),
      (.092,.289,1.771,.072),(.069,.431,1.956,.061),(-.028,.582,2.242,.054),
      (.022,.69,2.539,.045)),
     ((-.591,1.314,2.149,.046),(-.502,1.606,2.377,.037),(-.546,1.871,2.644,.031)),
     ((.067,.401,1.958,.047),(.294,.543,2.206,.04),(.45,.871,2.464,.029)),
     ((-.155,-.12,1.628,.041),(-.064,-.337,1.876,.033),(.137,-.621,2.077,.026))),
    (((-.061,-.046,.771,.055),(-.113,-.021,1.04,.049),(-.292,.178,1.458,.041),
      (-.372,.31,1.867,.034),(-.449,.372,2.197,.031)),
     ((-.059,-.059,.795,.048),(-.047,-.132,1.271,.039),(-.126,-.231,1.675,.034),
      (-.14,-.341,2.056,.029),(-.184,-.493,2.341,.026)),
     ((-.052,-.053,.814,.046),(.092,.051,1.119,.037),(.286,.116,1.304,.03),
      (.425,.276,1.765,.026)),
     ((-.29,.176,1.459,.036),(-.491,.106,1.647,.026),(-.684,.085,1.954,.021))),
    (((.061,-.009,.872,.101),(-.014,.115,1.179,.091),
      (-.078,.361,1.409,.083),(-.172,.65,1.691,.071),(-.236,.917,1.862,.064),
      (-.338,1.268,1.927,.054),(-.485,1.527,2.057,.043)),
     ((.066,.0,.829,.091),(.165,-.036,1.147,.081),(.321,-.127,1.487,.073),
      (.546,-.242,1.842,.065),(.779,-.381,2.132,.052),(.886,-.405,2.423,.04)),
     ((.048,.038,.876,.091),(-.022,.052,1.246,.072),(-.229,.097,1.522,.064),
      (-.355,.071,1.89,.057),(-.372,.016,2.183,.049)),
     ((.073,-.011,.851,.075),(.016,-.224,1.153,.064),(-.067,-.437,1.395,.06),
      (-.213,-.617,1.681,.045),(-.309,-.857,2.046,.035)),
     ((-.166,.644,1.676,.058),(-.084,.875,1.917,.046),(.041,1.068,2.241,.033)),
     ((-.225,.103,1.518,.047),(-.471,.256,1.815,.041),(-.679,.519,2.038,.028)),
     ((.339,-.141,1.49,.043),(.663,.027,1.692,.036),(.92,.271,1.935,.026))),
    (((.018,.026,.995,.085),(-.206,.219,1.31,.077),
      (-.487,.422,1.617,.059),(-.841,.536,1.774,.053),(-1.149,.705,2.135,.042)),
     ((.031,.052,1.021,.082),(.139,.075,1.45,.071),(.216,.155,1.942,.061),
      (.414,.162,2.343,.042)),
     ((.016,.049,1.004,.073),(.247,-.112,1.401,.063),(.389,-.176,1.696,.049),
      (.444,-.317,2.096,.041),(.584,-.386,2.466,.031)),
     ((.019,.023,1.068,.074),(-.144,-.091,1.457,.061),(-.352,-.189,1.751,.053),
      (-.621,-.293,2.173,.041)),
     ((-.474,.416,1.594,.059),(-.426,.83,1.904,.046),(-.653,1.101,2.271,.031)),
     ((.144,.069,1.534,.055),(.044,.261,1.845,.042),(-.053,.411,2.276,.031))))


# Each main stem stops inside the fork. Sawn spurs are separate survey
# controls, including the paired cuts near the low lateral in c31–35.
NECKS = ((.005,.021,2.337),(.02,.018,1.028),(-.044,.031,.961),
         (-.065,-.058,.837),(.064,.001,.958),(.019,.027,1.092))
SCARS = (
    ((0,1,(-.072,-.129,.029),.091),(1,2,(.15,-.101,.128),.073)),
    ((0,3,(.104,-.07,.099),.043),(2,3,(.085,-.097,.074),.048)),
    ((1,3,(-.105,-.094,.086),.068),(1,3,(.059,-.167,.097),.057),
     (1,2,(-.092,-.058,.039),.042),(3,1,(-.137,-.016,.066),.053),
     (3,3,(-.115,-.044,.031),.042),(0,2,(-.061,-.105,.083),.046),
     (0,4,(-.104,-.096,.053),.036),(0,6,(-.089,-.082,.076),.048),
     (0,7,(-.097,-.045,.052),.037),(2,3,(-.028,-.071,.05),.039)),
    ((0,2,(.048,-.056,.016),.033),(1,2,(-.065,-.026,.019),.027)),
    ((0,2,(-.081,-.044,.055),.044),(1,2,(.068,-.098,.036),.041),
     (0,4,(-.081,-.036,.072),.053),(2,1,(-.077,.025,.053),.041),
     (2,3,(.048,-.065,.059),.038),(3,3,(-.042,.055,.087),.035)),
    ((0,1,(.096,.083,.077),.047),(3,2,(-.012,.119,.067),.038),
     (1,2,(-.077,.076,.071),.046)))
WASH_LEVEL = '当地白漆高度'


def lower_axes(i,rng,site,cast):
    a,b,h = NECKS[i]
    w = SURVEY[i][3]*.5
    x,y,z = site
    trunk = []
    for t,r in ((-.08,1.352),(.037,1.167),(.179,1.039),(.437,.997),
                (.693,.97),(.853,1.009),(1.,1.101)):
        s = max(.0,t)
        bow = sin(pi*s)*.017
        trunk.append((a*s+bow*sin(i*1.48),b*s+bow*cos(2.87*i),
                      h*t if t>.0 else -.089,w*r))
    cuts,roots = [],[]
    for j,k,delta,r in SCARS[i]:
        start = LIMBS[i][j][k]
        end = tuple(a+b for a,b in zip(start,delta))
        cuts.append([(*start[:3],r),(*end,r*.747)])
    for j in range(10):
        a = .783*i+j*tau/10+rng.uniform(-.113,.096)
        u,v = cos(a),sin(a)
        r = 1.+.076*sin(2.*j+1.37*i)
        reach = w*r*rng.uniform(1.486,2.191)
        fall = rng.uniform(.032,.061)
        end = cast(x+u*reach,y+v*reach)[0]
        land = max(-.118,min(.069,end.z-z)) if end else -.047
        rise = w*rng.uniform(.351,.834)
        roots.append([(.478*w*u,.478*w*v,rise,w*.53),
                      (.963*w*u,.963*w*v,.291*rise+.213*land,w*.396),
                      (u*reach*.795,v*reach*.795,land*.56-.019,w*.295),
                      (u*reach,v*reach,land-fall,.022)])
    return [np.asarray(p,dtype=float) for p in [trunk,*LIMBS[i],*cuts,*roots]]


def trunk_mesh(i,paths):
    # Surface nets on tapered capsules. Scale the broadest trunks down to
    # fit the margin of air in the original gallery_boughs mesher.
    pitch = (.023,.017,.016,.014,.018,.017)[i]
    scale = min(1.,.19/max(p[:,3].max() for p in paths))
    scaled = [q*scale for q in paths]
    for j in range(7):
        bias = np.mod(np.array([.284,.808,.719])+.31*i+j*np.array([.797,.287,.625]),1.)
        model = boughs.skin(scaled,pitch*scale,bias)
        if model is not None:
            p,f = model
            p /= scale
            # Low, longitudinal ridges above an irregular root flare. Ease
            # them out below the old graft and leave the crotch unbroken.
            q = p[:,2]
            angle = np.arctan2(p[:,1],p[:,0])
            taper = np.clip(1.-q/(NECKS[i][2]*.74),0.,1.)
            ripple = (.021*np.sin(11.*angle+.75*q+i)+.017*np.sin(19.*angle-1.1*q))
            ripple += .079*np.sin(7.*angle+i*1.75)*np.clip(1.-q/.239,0.,1.)**2
            p[:,:2] *= (1.+ripple*taper)[:,None]
            return boughs.Mesh(p,f)
    raise ValueError('Ambiguous root union '+SURVEY[i][0])


def cuts(mesh,i):
    for j,k,delta,r in SCARS[i]:
        start = Vector(LIMBS[i][j][k][:3])
        axis = Vector(delta).normalized()
        tip = start+Vector(delta)
        # Rounded collar and dark ring at the shallow saw cut. Butt the
        # small cut back into the union so no severed facets are exposed.
        ts = (.163,.514,.681,.758,.806,.821,.802)
        mesh.tube([tip+axis*(h*r) for h in ts],
                  [r*k for k in (.761,.757,.69,.631,.527,.431,.393)],
                  18,0,2,axis)


def curled_leaf(mesh,start,direction,length,color):
    u = boughs.right(direction)
    v = direction.cross(u)
    n = len(mesh.v)
    for t,f in ((.0,.049),(.27,.716),(.53,1.),(.811,.675)):
        q = start+direction*(length*t)-UP*(length*.22*t*t)
        for x,y in ((-.203,.069),(.0,-.014),(.217,.041),(.0,.038)):
            mesh.v.append(tuple(q+length*f*(x*u+y*v)))
    for j in range(3):
        for k in range(4):
            a,b = n+j*4+k,n+j*4+(k+1)%4
            mesh.face((a,b,b+4,a+4),color)
    tip = n+16
    mesh.v.append(tuple(start+length*(direction-.216*UP)))
    for k in range(4):
        mesh.face((n+12+k,n+12+(k+1)%4,tip),color)
    mesh.face((n+3,n+2,n+1,n),color)
    mesh.leaves += 1


def sprays(mesh,i,rng):
    # A shorter dead spur, a leader and an outward fork are different
    # generations. Do not grow a radial crown above every pruned end.
    u = rng.uniform
    remnant = Random(12151731+938*i)
    foliage = (.224,.127,.031,.106,.011,.029)[i]
    def grow(p,forward,R,length,order):
        tangent = forward.normalized()
        axis = boughs.right(tangent)
        count = (9,6,4,3)[order]
        sides = (9,6,4,3)[order]
        outward = Vector((p.x,p.y,.0)).normalized()
        aim = (.82*tangent+.19*outward+UP*(.18 if not order else .061)).normalized()
        path,radii = [p],[R]
        phase = u(.0,tau)
        for k in range(count):
            s = (k+1)/count
            skew = u(-.131,.138)+.065*sin(9.01*s+phase)
            tangent = (tangent*.821+aim*.179+UP*(.039 if not order else .003)
                       +boughs.right(tangent)*skew+axis*u(-.088,.073)).normalized()
            if i==4:
                # Train clear of the stair-side kerb. Ease the leading
                # shoot up as it approaches the outer trim, leaving its
                # measured elbow in place.
                edge = Vector((-.587,.81,.0))
                reach = path[-1].dot(edge)
                towards = max(.0,tangent.dot(edge))
                if reach>1.146 and towards:
                    trim = min(.876,(reach-1.146)/.728)*towards
                    tangent = (tangent+trim*(UP*.82-edge)).normalized()
            point = path[-1]+tangent*(length/count*u(.769,1.127))
            path.append(point)
            radii.append(max(.00084,R*(1.-.943*s)*u(.973,1.077)))
        mesh.tube(path,radii,sides,0 if order<1 else 1)
        if order>=2:
            if u(.0,1.)<.54:
                a = path[-1]-tangent*.0027
                mesh.tube([a,a+tangent*.0039,a+tangent*.0092],
                          [.0017,.00279,.00091],4,3)
                mesh.buds += 1
            if remnant.random()<foliage:
                for j in range(remnant.randint(1,4)):
                    t = remnant.randint(1,count)
                    at = path[t].lerp(path[t-1],.047+j*.192)
                    d = (tangent*.276+axis*((-1)**j)*.67-UP*remnant.uniform(.2,.97)).normalized()
                    color = 4 if i in (2,4,5) or remnant.random()<.411 else 5
                    curled_leaf(mesh,at,d,remnant.uniform(.043,.084),color)
            if order==3 or u(.0,1.)>.421:
                return
        n = rng.randint(4,6) if not order else (rng.randint(2,4) if order==1 else 1)
        n = min(n,count-1)
        for k in sorted(rng.sample(range(1,count),n)):
            v = (path[k+1]-path[k-1]).normalized()
            normal = boughs.right(v)
            phase += u(2.025,3.054)
            side = normal*cos(phase)+v.cross(normal)*sin(phase)
            angle = u(.413,.889)
            direction = (v*cos(angle)+side*sin(angle)+UP*u(.029,.256)).normalized()
            size = length*u(.281,.583)*(1.29-.68*k/count)
            if order:
                size = min(size,.692 if order==1 else .316)
            if size>.076:
                base = min(size*u(.014,.028),radii[k]*u(.52,.82))
                grow(path[k],direction,max(.00166,base),size,order+1)

    for j,path in enumerate(LIMBS[i]):
        tip,prev = Vector(path[-1][:3]),Vector(path[-2][:3])
        d = (tip-prev).normalized()
        crown = SURVEY[i][5]-tip.z
        outward = Vector((tip.x,tip.y,.0)).normalized()
        source = tip-d*.048
        for sign in (-1,1):
            steer = .691*d+UP*u(.212,.692)+outward*.12
            steer += boughs.right(d)*(sign*u(.214,.52))
            if i==4 and j==0:
                steer.z += .44
            L = crown*u(.748,1.192) if j<3 else min(2.065,crown*u(.609,.88))
            grow(source,steer,path[-1][3]*(.851 if sign>0 else .637),L,0)
        # Short, uneven side twigs start below the junction. Most of the
        # visible terminal wood in V53 122–128 s is bare.
        for k in range(1,len(path)-1):
            if k==1 and len(path)>4 and i not in (0,1):
                continue
            root = Vector(path[k][:3])
            v = (Vector(path[k+1][:3])-root).normalized()
            s = boughs.right(v)
            d = .718*v+UP*.377+outward*.188+s*u(-.912,.89)
            if i==2 and j==0 and k<4:
                continue
            if i==2 and j==0 and k<9:
                d += Vector((.357,-.251,.273))
            grow(root,d,u(.006,.019),u(.256,.903),1)


def branch_paint(label,color,ring):
    # Two directions of grain. Broad, old trunks have raised longitudinal
    # ridges. Newer bark on the low trunks has many short horizontal flecks.
    bark = Finish('弧路'+label,color,.817)
    p = bark.node('TexCoord').outputs['Object']
    z = bark.node('SeparateXYZ',p).outputs['Z']
    worn = bark.node('Attribute')
    worn.attribute_name = WASH
    def anisotropic(stretch,freq,n):
        line = bark.node('VectorMath',p,stretch)
        line.operation = 'MULTIPLY'
        return bark.noise(freq,n,.625,line.outputs[0])
    grain = anisotropic((1.,1.,.18 if not ring else .716),51.,3.7)
    axis = bark.node('Attribute')
    axis.attribute_name = AXIS
    tangent = bark.node('CombineXYZ',.0,.0,axis.outputs['Fac'])
    along = bark.scale(tangent.outputs[0],11.91 if ring else 2.16)
    drift = bark.node('VectorMath',p,along)
    drift.operation = 'ADD'
    flakes = bark.noise(24.7,2.1,.592,drift.outputs[0])
    dots = bark.noise(189.,2.67,.578,p)
    chips = bark.noise(47.,3.7,.631,p)
    islands = bark.noise(8.,3.7,.728,p)
    grey = bark.mix(bark.tint,(.221,.212,.193,1.),
                    bark.ramp(islands,.536,.727,.0,.451),'MIX')
    skin = bark.mix(grey,bark.ramp(grain,.287,.69,.616,1.238))
    ridges = bark.ramp(flakes,.463,.679,.0,.881)
    skin = bark.mix(skin,(.292,.239,.206,1.),
                    bark.mul(ridges,bark.ramp(islands,.315,.624,.012,.476)),'MIX')
    skin = bark.mix(skin,(.016,.009,.008,1.),
                    bark.ramp(flakes,.613,.696,.0,.84),'MIX')
    pale = bark.mix((.367,.361,.337,1.),(.727,.721,.688,1.),
                    bark.ramp(dots,.261,.721,.0,1.),'MIX')
    peel = bark.ramp(bark.add(flakes,bark.mul(.331,islands)),.741,.849,.0,.717)
    chalk = bark.mix(pale,(.079,.059,.045,1.),peel,'MIX')
    # Object-local height in metres, sharing the 2 + h convention of WASH.
    gap = bark.math('SUBTRACT',worn.outputs['Fac'],z)
    top = bark.ramp(bark.add(gap,bark.mul(chips,.054)),2.024,2.035,.0,1.)
    mud = bark.ramp(bark.add(z,bark.mul(islands,.247)),.138,.202,.0,1.)
    layer = bark.mix(skin,chalk,bark.mul(top,mud),'MIX')
    layer = bark.mix(layer,bark.ramp(z,-.036,.134,.333,1.))
    bark.set('Base Color',layer)
    bark.set('Roughness',bark.ramp(chips,.24,.79,.731,.963))
    bark.set('Specular IOR Level',.302)
    normal = bark.relief(grain,.008,.551)
    bark.relief(bark.add(flakes,bark.mul(peel,.727)),.0028,.657,normal)
    return bark.ready()


def paints():
    from kit import material
    old = branch_paint('褐色纵裂皮',(.059,.045,.037),False)
    red = branch_paint('横纹和石灰层',(.086,.058,.053),True)
    pale = branch_paint('灰枝与新涂层',(.159,.137,.121),True)
    fine = [material(PREFIX+'弧路'+label,tint,rough) for label,tint,rough in (
        ('末级细枝',(.055,.031,.019),.871),('锯口边皮',(.051,.023,.012),.837),
        ('小冬芽',(.161,.064,.028),.748),('残黄叶',(.301,.177,.048),.713),
        ('越冬绿叶',(.122,.168,.047),.752))]
    return [[base,*fine] for base in (old,old,red,pale,red,red)]


def paint_levels(i,points):
    x,y,z = points.T
    a,b,_ = NECKS[i]
    angle = np.arctan2(y-b,x-a)
    band = SURVEY[i][4]+.012*np.sin(angle*3.+.79*i)
    band += .01*np.cos(7.*angle-1.676*i)+.007*np.sin(17.*angle)
    if i==2:
        # The low horizontal limb stays dark even where its underside is
        # below the white line on the upright trunk.
        band -= .239*np.clip((y-.123)/.18,.0,1.)
    return np.asarray(2.+band,dtype='f')


def ring_distance(p,paths,core):
    # Follow the surveyed centreline, rather than the world horizon.
    # Blend the two nearest axes around elbows so the marks continue.
    xyz = p[:core]
    uv = p[:,2].astype('f')
    total = np.zeros(core)
    weighted = np.zeros(core)
    for path in paths:
        start = path[0,2]
        for a,b in zip(path,path[1:]):
            axis = b[:3]-a[:3]
            length = np.linalg.norm(axis)
            xyz0 = xyz-a[:3]
            along = np.sum(xyz0*(axis/length),axis=1)
            ratio = np.clip(along/length,.0,1.)
            dr = xyz0-ratio[:,None]*axis
            gap = np.sqrt(np.sum(dr*dr,axis=1))-(a[3]+ratio*(b[3]-a[3]))
            weight = np.exp(-np.clip(91.*gap,-14.,57.))
            total += weight
            weighted += (start+along)*weight
            start += length
    uv[:core] = weighted/total
    return uv


DRY = '根旁枯草'
MOUND = '树下微坡'
BLEND = '原岸草交界'
MATS = (TAG+GREEN,TAG+'花栏外侧石和草沿',PREFIX+'湖畔汀步·两侧草坡')


def smooth(distance,lo,hi):
    t = np.clip((distance-lo)/(hi-lo),0.,1.)
    return t*t*(3.-2.*t)


def positions(ob):
    points = np.empty((len(ob.data.vertices),3),dtype='f')
    ob.data.vertices.foreach_get('co',points.ravel())
    matrix = np.asarray(ob.matrix_world)
    return points,points@matrix[:3,:3].T+matrix[:3,3]


def root_zone(points):
    x,y = points[:,:2].T
    bare = np.zeros(len(points))
    lift = np.zeros(len(points))
    for i,(_,a,b,d,_,_,rise) in enumerate(SURVEY):
        u,v = x-a,y-b
        r = np.hypot(u,v)
        dapple = 1.+.098*np.sin(7.31*u+2.*v+i)+.072*np.cos(3.73*v-7.2*u)
        ring = r*dapple
        bare = np.maximum(bare,1.-smooth(ring,d*.72,.62+d*1.56))
        lift += rise*(1.-smooth(ring,.203,.934+.336*d))
    return bare,lift


def verge_sod():
    # On the turn a narrow, pale strip remains mossy through winter.
    # Retain the original packed campus texture under the winter colours.
    g = Finish('弧路短苔与根旁枯斑',(.179,.173,.058),.916)
    dry = g.node('Attribute')
    dry.attribute_name = DRY
    patch = g.noise(1.658,5.,.645)
    fringe = g.noise(8.713,4.,.687)
    blade = g.noise(91.3,2.58,.642)
    raw,detail,rough = g.tile('grass_ground',1.84,.185,.58)
    moss = g.mix((.094,.105,.033,1.),(.241,.234,.083,1.),
                 g.ramp(patch,.274,.711,.0,1.),'MIX')
    straw = g.mix(moss,(.261,.193,.088,1.),g.ramp(fringe,.531,.727,.0,.825),'MIX')
    bare = g.add(dry.outputs['Fac'],g.mul(.56,fringe))
    ground = g.mix(straw,(.083,.058,.033,1.),g.ramp(bare,.837,1.189,.0,.92),'MIX')
    speck = g.ramp(blade,.23,.761,.611,1.288)
    # Ease back to gallery_surface.sod() where the sloping verge rises
    # out of the old turf and where the red apron leaves the frame.
    mix = g.node('Attribute')
    mix.attribute_name = BLEND
    old = g.mix((.102,.078,.043,1.),(.132,.136,.047,1.),
                g.ramp(g.noise(1.512,6.),.28,.56,.12,1.),'MIX')
    tone = g.mix(old,g.ramp(g.noise(12.5,4.),.26,.71,.641,1.178))
    colour = g.mix(tone,g.mix(ground,speck),mix.outputs['Fac'],'MIX')
    g.set('Base Color',g.mix(colour,detail))
    g.set('Roughness',g.ramp(rough,.11,.89,.835,.965))
    g.set('Specular IOR Level',.139)
    g.relief(g.add(raw,g.mul(blade,1.249)),.0091,.664)
    return g.ready()


def prepare():
    # Run before Planting makes the bank collider. Keep both boundaries,
    # kerbs, lights and all the underside vertices exactly where they are.
    bpy.context.view_layer.update()
    ob = scene('31').objects[TAG+GREEN]
    me = ob.data
    require(me.users==1 and len(me.vertices)==188*29*2 and
            me.attributes.get(MOUND) is None,'Bend grass source')
    p,q = positions(ob)
    bare,lift = root_zone(q)
    i,j = np.divmod(np.arange(len(p)),29)
    x,y = q[:,:2].T
    protected = (i<3)|(i>185)|(j<=3)|(j>=24)
    for w,t in POSTS:
        a,b,z = bank_row(w,t)
        a,b,_ = world((a,b),z)
        protected |= np.hypot(x-a,y-b)<.526
    lift[protected] = 0.
    p += np.outer(lift,np.asarray(ob.matrix_world.to_3x3().inverted()@UP))
    me.vertices.foreach_set('co',p.ravel())
    under = collider(*(scene('31').objects[k] for k in MATS[1:]))
    blend = smooth(y,112.8,117.3)
    for k in np.flatnonzero((i<188)&(blend>.0)&(y>121.)):
        old = under(x[k],y[k])[0]
        if old is not None:
            h = q[k,2]+lift[k]-old.z
            blend[k] *= smooth(h,.018,.119)
    for name,a in ((MOUND,lift),(DRY,bare),(BLEND,blend)):
        attr = me.attributes.new(name,'FLOAT','POINT')
        attr.data.foreach_set('value',np.asarray(a,dtype='f'))
    me.materials[0] = verge_sod()
    me.update()
    bpy.context.view_layer.update()


def soil():
    objs = scene('31').objects
    return collider(*(objs[name] for name in MATS))


# The clipped crowns hide each other in V53 but the reverse view in V37
# separates the short exposed stems on both. Horizontal radii, rz and yaw.
HEDGES = ((-81.529,136.607,.887,.644,.731,-.167),
          (-79.141,136.916,1.137,.797,.826,.197))
# In V53 the low hedge stays behind the dark stem and its tapered bed
# ends short of the white lateral. Old XY, new XY, radius and yaw.
TRIM = ((-85.674,126.747,-85.470,126.624,.789,.686,.646,-1.25),
        (-85.404,127.876,-84.686,127.317,.892,.675,.798,-.844),
        (-84.135,129.600,-84.054,128.164,.785,.657,.869,-.417),
        (-83.293,129.618,-83.177,128.566,.654,.604,.823,-.239))


def root(cast,x,y):
    p,n,_,_ = cast(x,y)
    require(p is not None and n.z>.66,'Bend root '+str((x,y)))
    return (x,y,p.z-.012)


def plant_bend(st):
    cast = soil()
    plants = []
    mats = paints()
    for i,(label,x,y,diameter,paint,height,_) in enumerate(SURVEY):
        site = root(cast,x,y)
        rng = Random(162353+i)
        paths = lower_axes(i,rng,site,cast)
        tree = trunk_mesh(i,paths)
        cuts(tree,i)
        sprays(tree,i,rng)
        p = np.asarray(tree.v)
        z = p[:,2]
        limit = max(path[-1][2] for path in LIMBS[i])+.099
        require(np.isfinite(p).all() and z.max()>limit+.35,'Bend crown '+label)
        high = z>limit
        z[high] = limit+(z[high]-limit)*(height-limit)/(z.max()-limit)
        tree.verts = p.tolist()
        tree.faces,tree.indices,tree.mats = tree.f,tree.mi,mats[i]
        ob = st.add('近树',LABEL+label,tree,(0.,0.,0.),note=NOTE)
        ob.location = Vector(site)
        attr = ob.data.attributes.new(name=WASH,type='FLOAT',domain='POINT')
        attr.data.foreach_set('value',paint_levels(i,p))
        fibre = ob.data.attributes.new(name=AXIS,type='FLOAT',domain='POINT')
        fibre.data.foreach_set('value',ring_distance(p,paths[:len(LIMBS[i])+1],tree.core[0]))
        ob['HZ2_连续树干面数'] = tree.core[1]
        ob['HZ2_分枝与芽体'] = tree.stems
        ob['HZ2_冬芽'] = tree.buds
        ob['HZ2_残叶'] = tree.leaves
        ob['HZ2_树高估计'] = height
        ob[WASH_LEVEL] = paint
        ob['根上干径'] = diameter
        plants.append(ob)
    return plants


def shrubs(garden):
    # Retain the old planting sequence for all the other beds.
    cast = soil()
    sites = [(*root(cast,x,y),a,b,c,r) for x,y,a,b,c,r in HEDGES]
    index, = [j for j,(x,y,*_) in enumerate(garden.regular)
              if hypot(x+81.285,y-136.765)<.026]
    garden.regular[index] = sites[0]
    garden.regular.append(sites[1])
    for a,b,x,y,rx,ry,rz,yaw in TRIM:
        j, = [k for k,(u,v,*_) in enumerate(garden.regular) if hypot(u-a,v-b)<.024]
        garden.regular[j] = (*root(cast,x,y),rx,ry,rz,yaw)
    # Patchy low strap leaves on the side away from the kerb, stopping
    # short of the bare collars in both directions.
    u = Random(87521).uniform
    for w,t,n in ((-2.478,2.091,17),(-.738,2.643,19),(.314,3.512,16),(.646,2.331,12)):
        for i in range(n):
            angle = i*2.39996+u(-.451,.451)
            r = ((i+.5)/n)**.5
            a,b,z = bank_row(w+.849*r*sin(angle),t+.573*r*cos(angle))
            x,y,_ = world((a,b),z)
            if any(hypot(x-p,y-q)<.297+d*.5 for _,p,q,d,*_ in SURVEY):
                continue
            if any(hypot(x-p,y-q)<.133 for p,q,*_ in garden.sedges):
                continue
            x,y,z = root(cast,x,y)
            garden.sedges.append((x,y,z+.007,u(.69,1.379),u(-pi,pi)))


def install(st,arc,earlier,garden):
    require(len(earlier)==16 and len(garden.trees)==8,'Existing bend tree order')
    usual = boughs.install(st,arc,earlier+garden.trees[:3])
    shrubs(garden)
    return usual+plant_bend(st)


def crowns():
    # Stretch only the first few centimetres of wood to lift the skirts.
    # These two crowns share a local copy, all other hedges remain intact.
    selected = []
    for x,y,*_ in HEDGES:
        ob, = [o for o in scene('31').objects if o.name.startswith(PREFIX+'修剪绿篱')
               and hypot(o.location.x-x,o.location.y-y)<.012]
        selected.append(ob)
    require(selected[0].data==selected[1].data,'Clipped crown prototype')
    me = selected[0].data.copy()
    me.name = PREFIX+'弧路绿篱高脚'
    p = np.empty((len(me.vertices),3),dtype='f')
    me.vertices.foreach_get('co',p.ravel())
    h = p[:,2]
    h += .227*smooth(h,.009,.134)*(1.-h/h.max())
    me.vertices.foreach_set('co',p.ravel())
    me.update()
    for ob in selected:
        ob.data = me
        ob['HZ2_依据'] = 'V37 回望与 V53 131–134 秒，常绿篱露出小枝，冠幅与枝量估计。'
    # These four broadleaf clumps are paler in all six approach views.
    # Reuse selected olive tones. The atlas is attached later by bind(),
    # so do not copy the materials or edit the shared leaf mesh.
    sc = scene('31')
    for _,_,x,y,*_ in TRIM:
        ob, = [o for o in sc.objects if o.name.startswith(PREFIX+'修剪绿篱')
               and hypot(o.location.x-x,o.location.y-y)<.018]
        require(list(ob.users_scene)==[sc],'Trimmed greens in another scene')
        for slot in ob.material_slots:
            key = slot.material.name
            if key.startswith(PREFIX+'绿篱叶修剪') and key[-1] in '3456':
                slot.link = 'OBJECT'
                slot.material = bpy.data.materials[PREFIX+'绿篱叶金边'+str(int(key[-1])-2)]
        ob['HZ2_依据'] = 'V53 117–123 秒弧向绿篱，叶面黄绿色。叶色与品种估计。'


class Bend(Planting):
    def __init__(self):
        prepare()
        super().__init__()

    def autumn(self,leaves):
        # Preserve the order of existing windrows and the change of colour
        # along the path. Dry, desaturated leaves sit close to the turf.
        first = len(leaves.g.verts)
        count = super().autumn(leaves)
        cast = soil()
        u = Random(221685).uniform
        seen = set()
        for (_,x,y,d,*_),n in zip(SURVEY,(49,41,73,55,43,27)):
            for k in range(n):
                angle = u(.0,tau)
                distance = u(.881*d,1.27 if k%3 else 1.732)
                a,b = x+cos(angle)*distance,y+sin(angle)*distance
                cell = (int(a*15),int(b*15))
                if cell in seen:
                    continue
                p,normal,_,_ = cast(a,b)
                if p is None or p.z<.16 or normal.z<.956:
                    continue
                seen.add(cell)
                start = len(leaves.g.verts)
                leaves.leaf(a,b,p.z+u(.003,.011),u(.033,.084),u(.112,.557),u(-pi,pi))
                for j in range(start,len(leaves.g.verts)):
                    X,Y,Z = leaves.g.verts[j]
                    leaves.g.verts[j] = (X,Y,Z-((X-a)*normal.x+(Y-b)*normal.y)/normal.z)
                count += 1
        for j in range(first,len(leaves.g.verts)):
            x,y,z = leaves.g.verts[j]
            t = max(0.,min(1.,(y-115.)*.37))
            if t:
                r,g,b,a = leaves.colour[j]
                leaves.colour[j] = (r*(1.-.284*t),g+.049*t*r,b+.134*t*r,a)
        return count


def straw():
    f = Finish('弧路褪绿的草梢',(.122,.129,.038),.848)
    blade = f.node('Attribute')
    blade.attribute_name = BLADE
    h = blade.outputs['Fac']
    islands = f.node('NewGeometry').outputs['Random Per Island']
    area = f.noise(.713,5.)
    stress = f.add(islands,f.mul(.73,area))
    tint = f.mix((.138,.183,.047,1.),(.311,.236,.082,1.),
                 f.ramp(stress,.684,1.465,.0,1.),'MIX')
    base = f.mix((.031,.034,.011,1.),tint,h,'MIX')
    colour = f.mix(base,f.ramp(f.noise(6.682,3.),.261,.739,.792,1.261))
    f.set('Base Color',colour)
    f.set('Specular IOR Level',.191)
    translucency(f,colour,.331)
    return f.ready()


def season():
    bpy.context.view_layer.update()
    crowns()
    mat = straw()
    for i in range(6):
        ob = scene('31').objects[PREFIX+'地被丛·弧路'+str(i)]
        me = ob.data
        require(me.users==1,'Grass template shared')
        _,points = positions(ob)
        grow = np.empty(len(points),dtype=bool)
        me.attributes['生长点'].data.foreach_get('value',grow)
        attr = me.attributes['草丛比例']
        scales = np.empty((len(points),3),dtype='f')
        attr.data.foreach_get('vector',scales.ravel())
        x,y = points[grow,:2].T
        bare,_ = root_zone(points[grow])
        in_bend = smooth(y,113.,118.)
        clump = .5+.281*np.sin(7.413*x+2.2*np.sin(2.71*y))+.216*np.cos(5.822*y+2.013*x)
        size = 1.-in_bend*(.919*bare+.169-.186*clump)
        scales[grow,:2] *= np.maximum(.231,size)[:,None]
        scales[grow,2] *= np.maximum(.161,size-(.071+.27*clump)*in_bend)
        attr.data.foreach_set('vector',scales.ravel())
        me.materials[0] = mat
        ob['根旁短草'] = int(np.count_nonzero(size<.713))
        me.update()
    bpy.context.view_layer.update()


def verify():
    from gallery_approach import routes
    from mathutils.kdtree import KDTree
    bpy.context.view_layer.update()
    sc = scene('31')
    bank = sc.objects[TAG+GREEN]
    cast = soil()
    lift = np.empty(len(bank.data.vertices),dtype='f')
    bank.data.attributes[MOUND].data.foreach_get('value',lift)
    m = lift[:188*29].reshape(188,29)
    require(.04<m.max()<.07 and m.min()==0. and not lift[188*29:].any()
            and not m[:,:4].any() and not m[:,24:].any()
            and not m[:3].any() and not m[186:].any(),'Root rise at verge edge')
    xyz = positions(bank)[1]
    for w,t in POSTS:
        a,b,z = bank_row(w,t)
        a,b,_ = world((a,b),z)
        require(not lift[np.hypot(xyz[:,0]-a,xyz[:,1]-b)<.484].any(),'Raised post')
    path = [p for line in routes().values() for p in line]
    index = KDTree(len(path))
    for j,(x,y,z) in enumerate(path):
        index.insert((x,y,.0),j)
    index.balance()
    gap = 50.
    buds = painted = 0
    for label,x,y,width,paint,height,rise in SURVEY:
        ob = sc.objects[PREFIX+LABEL+label]
        p,q = positions(ob)
        location = Vector(root(cast,x,y))
        band = ob.data.attributes.get(WASH)
        require(list(ob.users_scene)==[sc] and not ob.hide_render and ob.data.users==1
                and (ob.matrix_world.translation-location).length<.002
                and abs(p[:,2].max()-height)<.007 and p[:,2].min()<-.01
                and band and len(band.data)==len(p) and ob.data.attributes.get(AXIS),
                'New stem placement '+label)
        ring = p[np.abs(p[:,2]-.463)<.033]
        span = np.ptp(ring[:,:2],axis=0)
        require(len(ring)>8 and np.all(np.abs(span-width)<.25*width)
                and ob['HZ2_连续树干面数']>3700 and ob['HZ2_冬芽']>54,'Tree structure '+label)
        low = q[(q[:,2]<2.462)&(q[:,2]>.125)]
        gap = min(gap,min(index.find((a,b,.0))[2] for a,b,_ in low))
        buds += ob['HZ2_冬芽']
        painted += 1
    hedges = [o for o in sc.objects if o.name.startswith(PREFIX+'修剪绿篱') and
              o.data.name==PREFIX+'弧路绿篱高脚']
    require(len(hedges)==2 and hedges[0].data==hedges[1].data,'Hedge pair')
    for ob in hedges:
        x,y,z = ob.matrix_world.translation
        require(abs(root(cast,x,y)[2]-z)<.002,'Hedge feet')
        local = positions(ob)[0]@np.asarray(ob.matrix_world.to_3x3()).T
        radius = float(np.hypot(local[:,0],local[:,1]).max())
        gap = min(gap,index.find((x,y,.0))[2]-radius)
    for _,_,x,y,*_ in TRIM:
        ob, = [o for o in sc.objects if o.name.startswith(PREFIX+'修剪绿篱')
               and hypot(o.location.x-x,o.location.y-y)<.018]
        alternates = [s for s in ob.material_slots if s.link=='OBJECT']
        require(len(alternates)==4 and all(s.material.name.startswith(PREFIX+'绿篱叶金边')
                for s in alternates) and abs(root(cast,x,y)[2]-ob.location.z)<.002,
                'Bend leaf variation')
    shorter = sum(sc.objects[PREFIX+'地被丛·弧路'+str(i)]['根旁短草'] for i in range(6))
    require(gap>.524 and shorter>25,'Bend walk clearance '+str((gap,shorter)))
    return dict(stems=painted,buds=buds,shrubs=len(hedges)+len(TRIM),short_grass=shorter,
                route_clearance_m=round(float(gap),3),root_rise_m=round(float(m.max()),3))
