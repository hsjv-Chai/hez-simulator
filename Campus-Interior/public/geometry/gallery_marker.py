# SPDX-License-Identifier: GPL-3.0-or-later
"""Standing stone by the west fork, scene 31 only.

V53, 144.83–150 s and 169.5–178 s. X follows the carved rows to
the viewer's right, +Y enters the stone. The front plane was fitted
to the multiview survey, registered to the fork and the lake edge.
The reverse bevel and unseen foot follow the observed outline.
"""
from math import atan2, cos, sin, tau
from random import Random

from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from kit import Shape, bpy, material, scene
from survey_parts import ball, place, require, tree
from gallery_fittings import TAG
from gallery_surface import Finish

ORIGIN = (-72.159,127.515,1.17)
ANGLE = atan2(-.3508,-.9365)
LEAN = .0984
THICK = .455
DEPTH = (.0026,.008)
STONE = '西汊·双面刻石'
BANK = '西汊·刻石根土'
TUFT = '西汊·沿阶草'
PLUMES = '西汊·穗状蕨'
CANES = '西汊·石旁疏枝'
HEDGE = '西汊·石旁绿篱'
MULCH = '西汊·短草与落叶'
FRUIT = '西汊·冬果'
NOTE = ('西汊小径与湖岸夹角。双面凹字沿实拍可见笔画描摹，保留风化缺笔。'
        '位置由三维解算回贴模型汀步与水线，厚度、埋深和株形按可见比例估计。')


def put(st,name,g):
    ob = st.add('西汊刻石',name,g,(0.,0.,0.),angle=ANGLE,note=NOTE)
    ob.location = ORIGIN
    return ob


def rock_finish():
    # Fine crystalline grains over dark vertical runnels and bleached veins.
    f = Finish('西汊·岩面',(.281,.255,.235),.77)
    streak = f.node('VectorMath',f.pos,(1.,1.,.138))
    streak.operation = 'MULTIPLY'
    plume = f.noise(7.,5.,.57,streak.outputs[0])
    cloud = f.noise(3.8,4.,.62)
    dirt = f.ramp(f.add(plume,f.mul(.48,cloud)),.585,.88,1.,0.)
    grain = f.noise(487.,2.,.59)
    pit = f.noise(89.,3.,.64)
    shade = f.ramp(f.add(f.mul(grain,.51),pit),.473,1.01,.613,1.3)
    alb = f.mix((.299,.279,.257,1.),(.123,.113,.101,1.),dirt,'MIX')
    # Water streaks under the lower rows of the inscription.
    p = f.node('VectorMath',f.pos,ORIGIN)
    p.operation = 'SUBTRACT'
    dot = f.node('VectorMath',p.outputs[0],(cos(ANGLE),sin(ANGLE),.094))
    dot.operation = 'DOT_PRODUCT'
    x = f.add(dot.outputs['Value'],f.mul(.115,f.add(plume,-.5)))
    z = f.node('SeparateXYZ',p.outputs[0]).outputs['Z']
    low = f.ramp(z,-.668,.044,1.,.0)
    vein = f.ramp(f.math('ABSOLUTE',x),.044,.121,1.,0.)
    salt = f.ramp(f.add(plume,f.mul(.45,pit)),.626,.761,0.,1.)
    alb = f.mix(alb,(.613,.569,.504,1.),f.mul(low,vein,salt),'MIX')
    bank = f.ramp(x,.279,.521,0.,1.)
    decay = f.ramp(f.add(plume,f.mul(.566,pit)),.674,.892,.0,1.)
    stain = f.ramp(f.add(bank,f.mul(low,.917)),.143,1.37,.0,.914)
    fleck = f.ramp(f.add(pit,f.mul(grain,.354)),.649,.836,0.,1.)
    alb = f.mix(alb,(.051,.047,.039,1.),f.mul(stain,decay),'MIX')
    alb = f.mix(alb,(.024,.019,.012,1.),f.mul(stain,fleck,dirt),'MIX')
    f.set('Base Color',f.mix(alb,shade))
    f.set('Roughness',f.ramp(cloud,.25,.72,.66,.89))
    n = f.relief(f.add(f.mul(.47,plume),cloud),.029,.62)
    n = f.relief(f.add(pit,f.mul(stain,fleck,.61)),.0039,.72,n)
    f.relief(grain,.00079,.56,n)
    return f.ready()


def pigment(title,rgb):
    f = Finish('西汊·'+title,rgb,.73)
    n = f.noise(139.,2.,.62)
    f.set('Base Color',f.mix(f.tint,f.ramp(n,.313,.689,.55,1.85)))
    f.relief(n,.00056,.51)
    return f.ready()


def rectangle(x0,x1,z0,z1):
    corners = [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
    return [(x+(xx-x)*i/24,z+(zz-z)*i/24)
            for (x,z),(xx,zz) in zip(corners,corners[1:]+corners[:1])
            for i in range(24)]


def carved(g,reverse,patch,strokes):
    # Parity in the planar subdivision preserves counters in small glyphs.
    # Rim and floor share edges with the sidewalls. No decals or floating text.
    points = list(patch)
    loops = []
    for raw in strokes:
        q = list(zip(raw[::2],raw[1::2]))
        if sum(x*Z-z*X for (x,z),(X,Z) in zip(q,q[1:]+q[:1])) < 0:
            q.reverse()
        loops.append(list(range(len(points),len(points)+len(q))))
        points.extend((x*.00005,z*.00005) for x,z in q)
    xy,_,faces,source,_,masks = delaunay_2d_cdt(points,[],loops,0,.000001,True)
    require(len(xy)==len(points) and all(len(s)==1 for s in source),
            'Unresolved marker contours')
    surf = len(g.verts)
    depth = DEPTH[reverse]*(-1 if reverse else 1)
    offset = THICK if reverse else 0.
    for x,z in xy:
        g.verts.append((x,offset+LEAN*z,z))
    inside = {}
    edges = set()
    for tri,ancestors in zip(faces,masks):
        cut = len(ancestors)%2
        if reverse:
            tri = tuple(reversed(tri))
        if cut:
            for i,j in zip(tri,tri[1:]+tri[:1]):
                if (j,i) in edges:
                    edges.remove((j,i))
                else:
                    edges.add((i,j))
                if i not in inside:
                    inside[i] = len(g.verts)
                    x,y,z = g.verts[surf+i]
                    g.verts.append((x,y+depth,z))
        g.faces.append(tuple(inside[i] if cut else surf+i for i in tri))
        g.indices.append((1+2*reverse) if cut else 0)
        g.smooth.append(False)
    require(len(edges)==len(points)-len(patch)==len(inside),'Carving rim count')
    for i,j in sorted(edges):
        g.faces.append((surf+i,surf+j,inside[j],inside[i]))
        g.indices.append(2+2*reverse)
        g.smooth.append(False)
    ids = {s[0]:surf+i for i,s in enumerate(source) if s[0]<len(patch)}
    return [ids[i] for i in range(len(patch))]


def silhouette(i):
    # Four chains of hewn edges, clockwise from the bottom left when
    # seen from the reverse. The high corner sits on the lakeside.
    bottom = ((-.463,-1.205),(-.14,-1.193),(.13,-1.23),(.495,-1.19),(.621,-1.143))
    right = (bottom[-1],(.647,-.97),(.666,-.86),(.639,-.53),(.684,-.404),
             (.687,-.081),(.692,.086),(.704,.238),(.677,.365),(.628,.50),
             (.617,.552),(.539,.678),(.473,.727))
    top = (right[-1],(.421,.76),(.288,.789),(.16,.838),(.041,.888),
           (-.102,.90),(-.283,.972),(-.477,1.067),(-.535,1.043),(-.652,.973))
    left = (top[-1],(-.666,.894),(-.64,.635),(-.613,.439),(-.585,.162),
            (-.57,-.015),(-.543,-.313),(-.526,-.502),(-.50,-.654),(-.487,-.742),
            (-.465,-.814),(-.472,-1.035),bottom[0])
    side,k = divmod(i,24)
    q = (bottom,right,top,left)[side]
    t = k*(len(q)-1)/24.
    x,z = q[int(t)]
    X,Z = q[int(t)+1]
    return (x+(X-x)*(t%1.), z+(Z-z)*(t%1.))


def rib(i):
    x,z = silhouette(i)
    return (.027*sin(i*.46)+.009*cos(i*1.44)+.012*sin(x*31+z*2.7))


def stitch(g,a,b,reverse=False,smooth=False):
    for i in range(len(a)):
        q = (a[i-1],b[i-1],b[i],a[i])
        if reverse:
            q = q[::-1]
        # Choose the shorter diagonal on each twisted flake.
        p,r,s,t = (Vector(g.verts[k]) for k in q)
        if (p-s).length_squared > (r-t).length_squared:
            q = q[1:]+q[:1]
        g.faces.extend((q[:3],(q[0],q[2],q[3])))
        g.indices.extend((0,0))
        g.smooth.extend((smooth,smooth))


def shoulder(g,reverse):
    patch = (rectangle(-.182,.327,-.66,.63) if reverse
             else rectangle(-.425,.376,-.461,.326))
    inner = carved(g,reverse,patch,REVERSE if reverse else WALL_TEXT)
    rng = Random(285+int(reverse))
    courses = ((.101,.173,.193,.219,.338,.579,.835,1.) if reverse
               else (.141,.291,.369,.402,.439,.512,.645,.839,1.))
    for u in courses:
        outer = []
        for i,(x,z) in enumerate(patch):
            X,Z = silhouette(i)
            wear = max(0.,min(1.,(-.32-Z)*3.))*max(0.,min(1.,-X*3.))
            if reverse:
                X = X*.864+.045*wear
                Z = Z*.968
            noise = rng.uniform(-1.,1.)
            v = .005 if u<.559 else .044
            t = u + (rng.uniform(-v,v) if u<1. else 0.)
            # A narrow delamination below the last green stroke. The
            # fracture rises toward the right, then dies in the uncut edge.
            split = max(0.,min(1.,min(i-1.,23.-i)*.433)) if reverse else 0.
            if split and u<.5:
                shift = .045*sin(.358*i-2.414)+.012*sin(2.143*i)
                t += shift*split*min(1.,u/.18,(.45-u)/.218)
            k = (x+(X-x)*t)+noise*.006*t
            h = (z+(Z-z)*t)+rng.uniform(-.012,.012)*t
            # Cleavage just above the right-hand end of the inscription.
            step = max(0.,min(1.,(k+.13)*3.7))*max(0.,min(1.,(h-.625+.344*k)*24.))
            cut = max(0.,min(1.,(.493-h)*8.))*max(0.,min(1.,(h+.788)*5.))
            plane = max(0.,min(1.,(k-.481+.022*sin(h*8.)) * 21.))
            seam = max(0.,min(1.,min(i-23.,49.-i)*.25)) if not reverse else 0.
            flake = {.291:-.007,.369:-.022,.402:.016,.439:.006}.get(u,0.)*seam
            y = (.012*noise*t*t + (.018 + rib(i))*t**3 + .027*t*t +
                 (.024*t*t if reverse else .055)*step +
                 (.016*t*t*plane if reverse else (.052*plane+flake))*cut)
            if split:
                y += split*{.173:-.011,.193:.048,.219:.009,.338:.016}.get(u,0.)
            y = (THICK-y if reverse else y) + LEAN*h
            outer.append(len(g.verts))
            g.verts.append((k,y,h))
        smooth = u>=.338 if reverse else (u<.369 or u>=.512)
        stitch(g,inner,outer,reverse,smooth)
        inner = outer
    return inner


def stone(st):
    g = Shape()
    g.mats.extend((rock_finish(),pigment('风化墨迹',(.021,.016,.013)),
                   pigment('阴刻槽壁',(.042,.031,.022)),
                   pigment('石绿',(.024,.16,.116)),
                   pigment('绿字沟沿',(.034,.104,.079))))
    front,back = shoulder(g,False),shoulder(g,True)
    prev = front
    rng = Random(5308)
    for t,s in ((.22,.79),(.54,1.),(.84,.52)):
        ids = []
        for i,(a,b) in enumerate(zip(front,back)):
            x,y,z = Vector(g.verts[a]).lerp(Vector(g.verts[b]),t)
            width = s*(.039+.014*sin(i*.78)+rng.uniform(-.011,.011))
            if x<0 and z<-.36:
                width *= .36
            ids.append(len(g.verts))
            g.verts.append((x*(1.+width),y+rng.uniform(-.012,.012),z*(1.+width*.41)))
        stitch(g,prev,ids)
        prev = ids
    stitch(g,prev,back)
    return put(st,STONE,g)




UP = Vector((0.,0.,1.))


def radial(a):
    return Vector((cos(a),sin(a),0.))


def colours(label,shades,rough=.63):
    return [material(TAG+'西汊·'+label+str(i),v,rough) for i,v in enumerate(shades)]


def bank(st):
    # Roll down to the sampled lawn beyond the buried base.
    rim = ((1.264,-.248),(1.287,.024),(1.201,.421),(.965,.712),(.614,.832),
           (.211,.868),(-.433,.81),(-.918,.573),(-1.264,.25),(-1.308,-.177),
           (-1.242,-.423),(-1.046,-.717),(-.754,-.914),(-.458,-1.014),
           (-.081,-1.063),(.24,-1.123),(.569,-1.157),(.847,-1.075),
           (1.021,-.924),(1.126,-.664),(1.19,-.542))
    soil = Finish('刻石下的褐土',(.077,.047,.026),.92)
    patches = soil.noise(8.,5.)
    mulch = soil.noise(137.,2.)
    colour = soil.mix((.052,.033,.021,1.),(.081,.09,.028,1.),
                      soil.ramp(patches,.34,.65,.02,.88),'MIX')
    soil.set('Base Color',soil.mix(colour,soil.ramp(mulch,.32,.69,.411,1.54)))
    soil.relief(mulch,.004,.72)
    rng = Random(173)
    # Ring heights at the shoulder make a shallow plateau, then meet
    # the bank below the surrounding grass without a vertical curb.
    vs,fs = [(0.,0.,.184-ORIGIN[2])],[]
    n = 3*len(rim)
    for k,(r,drop) in enumerate(((.39,.0),(.678,.004),(.803,.016),(.909,.079),
                                  (.962,.164),(1.,.312),(.86,.399))):
        for i in range(n):
            a = Vector(rim[i//3])
            b = Vector(rim[((i//3)+1)%len(rim)])
            x,y = a.lerp(b,(i%3)/3.)*(r+rng.uniform(-.012,.012))
            toward_lake = min(1.,max(0.,-x+.255*y-.352))
            z = (.181+.018*x-.023*y-drop+rng.uniform(-.014,.014)
                 -min(1.,max(0.,r-.48)*3.)*.131*toward_lake)
            vs.append((x,y,z-ORIGIN[2]))
            p,q = k*n+i+1,k*n+(i+1)%n+1
            if k==0:
                fs.append((0,p,q))
            else:
                fs.extend(((p-n,p,q),(p-n,q,q-n)))
    fs.append(tuple(reversed(range(len(vs)-n,len(vs)))))
    g = Shape()
    g.solid(vs,fs,soil.ready(),range(len(fs)-1))
    ob = put(st,BANK,g)
    bpy.context.view_layer.update()
    ground = tree([ob],place(*ORIGIN,ANGLE))

    def root(x,y,d=.009):
        hit = ground.ray_cast((x,y,0.),(0.,0.,-1.),1.6)[0]
        if d is None:
            return hit
        require(hit and hit.z+ORIGIN[2]>.013,'Marker root off bank')
        return hit-UP*d

    return root


def stem(g,path,radii,m,n=5):
    # A continuous tapered branch with the ring frame transported along it.
    verts,faces = [],[]
    for i,p in enumerate(path):
        tangent = (path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        side = tangent.orthogonal() if not i else side-tangent*side.dot(tangent)
        side.normalize()
        axis = tangent.cross(side)
        for j in range(n):
            u = tau*j/n
            verts.append(tuple(p+(side*cos(u)+axis*sin(u))*radii[i]))
            if i:
                q = n*i+j
                j1 = n*i+(j+1)%n
                faces.append((q-n,j1-n,j1,q))
    faces.extend((tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))))
    g.solid(verts,faces,m,range(len(faces)-2))


def grass(st,root):
    rng = Random(1519)
    u = rng.uniform
    blades = colours('麦冬',((.014,.042,.011),(.023,.076,.028),(.031,.103,.041),
                            (.048,.138,.056),(.063,.159,.044),(.069,.118,.022),
                            (.107,.116,.034),(.133,.087,.038)))
    arc = ((-1.011,-.314),(-.81,-.483),(-.58,-.642),(-.327,-.729),
           (-.113,-.77),(.075,-.808),(.271,-.894),(.517,-.928),(.777,-.849),
           (.88,-.698),(.959,-.479),(1.027,-.268),(1.055,-.059),
           (1.024,.15),(.945,.315),(.801,.451),(.592,.534),(.386,.582),
           (.172,.64),(-.023,.62),(-.276,.591),(-.49,.471))
    g = Shape()
    inside = ((-.968,-.354),(-.702,-.306),(-.502,-.418),(-.248,-.499),
              (.034,-.477),(.292,-.329),(.516,-.33),(.779,-.216),(.891,.005),
              (.817,.23),(.561,.506))
    for chain in (arc,inside):
        crowns = []
        for (x,y),(X,Y) in zip(chain,chain[1:]):
            for t in (0.,.371,.769):
                crowns.append((x+(X-x)*t+u(-.034,.034),y+(Y-y)*t+u(-.039,.039)))
        for x,y in crowns:
            p = root(x,y,.027)
            size = (1. if p.x>.754 else .81)*u(.917,1.16)
            for _ in range(rng.randrange(39,59)):
                a = u(0.,tau)
                tip = radial(a)
                across = UP.cross(tip)
                start = p+tip*u(0.,.036)
                sweep = u(.117,.289)*size
                h = u(.196,.32)*size
                width = u(.00196,.00398)
                lean = u(-.86,.86)
                bend = u(.51,.96) if sweep<.153 else u(-.063,.485)
                turn = u(-.24,.24)
                verts = []
                for r in (0.,.26,.427,.572,.693,.819,.926,1.):
                    z = h*(r*(3.15-bend*1.36)-r*r*(3.15-bend*2.36))
                    v = start+UP*z+tip*(sweep*r**1.47)+across*(turn*sweep*r*r)
                    side = across*cos(lean*r)+tip*sin(lean*r)
                    w = width*(1.-.929*r**2.7)
                    verts.extend((tuple(v-side*w),tuple(v+side*w)) if r<1. else (tuple(v),))
                fs = [(i,i+1,i+3,i+2) for i in range(0,12,2)]+[(12,13,14)]
                mat = rng.choice(blades[5:]) if rng.random()<.046 else rng.choice(blades[:5])
                # Tuck long blades into the verge at the cast curb.
                if any(-.534<x<.702 and -.149<y<.442 for x,y,z in verts):
                    continue
                clip = min(1.393+.246*y-x for x,y,z in verts)
                if clip<.06:
                    room = 1.393+.246*start.y-start.x
                    factor = (room-.063)/(room-clip)
                    verts = [(start.x+(x-start.x)*factor,start.y+(y-start.y)*factor,z)
                             for x,y,z in verts]
                g.solid(verts,fs,mat,range(7))
    return put(st,TUFT,g)


def plumes(st,root):
    """Arching sprays on a spiral, with fine tapered green cladodes."""
    g = Shape()
    rng = Random(86577)
    u = rng.uniform
    mids = colours('穗梗',((.122,.126,.021),(.078,.083,.017),(.098,.048,.015)))
    greens = colours('狐尾',((.047,.096,.009),(.078,.144,.013),(.111,.187,.009),
                           (.144,.237,.025),(.185,.269,.035),(.249,.311,.069),
                           (.268,.253,.062)))
    count = 23
    for i in range(count):
        a = i*2.39996+.181
        forward = radial(a)
        side = UP.cross(forward)
        t = (i+.7)/count
        p = root(.488+u(-.033,.033),-.629+u(-.037,.037),.018)
        length = u(.471,.642)*(1.-.106*t)
        high = (1.-.93*t**1.72)*length
        lean = length*(.14+.89*t)
        if forward.y>0:
            lean = min(lean,.38)
        turn = u(-.132,.132)
        fall = u(.067,.161)*(t**1.3)
        def point(s):
            return (p+UP*(high*s+4.*s*(1.-s)*fall)
                    +forward*(lean*(.65*s+.35*s*s))+side*(turn*length*s*s))
        path = [point(k/11) for k in range(12)]
        stem(g,path,[.0039-.00331*k/11 for k in range(12)],
             mids[2] if i>18 else mids[i%2])
        dry = i in (18,21)
        n = int(84*length)
        for j in range(n):
            r = .133+.834*(j+u(.07,.8))/n
            centre = point(r)
            tangent = (point(r+.002)-point(r-.002)).normalized()
            normal = side.cross(tangent).normalized()
            perp = tangent.cross(normal)
            az = a+2.39996*j+u(-.303,.303)
            ray = cos(az)*normal+sin(az)*perp
            across = ray.cross(tangent)
            spread = (.013+.051*sin((r-.09)*3.45)**.758)*u(.77,1.13)
            end = centre+spread*(ray*(1.-.47*r)+tangent*(.409+.484*r))
            m = int(u(0.,2.45)+1.61*r+(1.88 if dry else .0))
            m = min(m,len(greens)-2)
            # A flattened twig bears successive paired sprays.
            # The lower pair overlap where the petiole fans out.
            rail = across*(.169*spread)
            swell = centre.lerp(end,.523)
            g.solid([tuple(centre),tuple(swell+rail),tuple(end),tuple(swell-rail)],
                    [(0,1,2,3)],greens[m])
            for k in range(12):
                s = (k+u(.15,.86))/12
                start = centre.lerp(end,s)
                direction = ((end-centre).normalized()*u(.32,1.12)
                             +across*(-1 if k%2 else 1)*u(.44,.936)
                             +tangent*u(-.29,.54)).normalized()
                height = u(.018,.036)*(1.-.183*r)
                tip = start+height*direction
                mid = start.lerp(tip,.44)+tangent*(height*.082)
                w = direction.cross(tangent).normalized()*u(.00113,.00249)
                g.solid([tuple(start),tuple(mid+w),tuple(tip),tuple(mid-w)],
                        [(0,1,2,3)],greens[m+rng.randrange(2)])
    return put(st,PLUMES,g)


def blade(g,start,direction,side,length,width,curl,twist,mat):
    normal = direction.cross(side).normalized()
    side = normal.cross(direction)
    verts = [tuple(start)]
    for t in (.236,.53,.788):
        p = start+direction*(length*t)+UP*(length*curl*t*(.62-t))
        w = width*sin(t*2.92)**.79
        drift = side*(w*cos(t*twist))+normal*(w*sin(t*twist))
        verts.extend((tuple(p-drift),tuple(p+normal*w*.21),tuple(p+drift)))
    verts.append(tuple(start+length*(direction-UP*(curl*.38))))
    faces = [(0,1,2),(0,2,3),(1,4,5,2),(2,5,6,3),
             (4,7,8,5),(5,8,9,6),(7,10,8),(8,10,9)]
    g.solid(verts,faces,mat,range(8))


def rachis(g,rng,p,heading,reach,angle,wood,leaves,slender=False):
    # Leaflets follow each bending side branch and have a folded midrib.
    u = rng.uniform
    axis = radial(heading)
    side = UP.cross(axis)
    direction = axis*cos(angle)+UP*sin(angle)
    apex = p+direction*reach
    bow = u(.092,.218)
    mid = p.lerp(apex,.53)+UP*(reach*bow)
    stem(g,[p,mid,apex],[.00157,.00104,.00058],wood,4)
    for i in range(6):
        s = .184+.153*i
        sign = -1 if i%2 else 1
        base = p.lerp(mid,s*2) if s<.5 else mid.lerp(apex,(s-.5)*2)
        shoot = ((axis*u(.34,.78)+side*sign*u(.619,.914))
                 +UP*u(-.45,.55)).normalized()
        if i==5:
            shoot = (direction+UP*u(-.22,.14)).normalized()
        length = u(.062,.104) if slender else u(.075,.126)
        width = length*(u(.097,.156) if slender else u(.186,.273))
        blade(g,base,shoot,UP.cross(shoot),length,width,u(-.18,.54),
              u(-.64,.6),rng.choice(leaves))


def shrub(st,root,is_cane):
    g = Shape()
    rng = Random(392+int(is_cane))
    u = rng.uniform
    if is_cane:
        colours_ = ((.031,.058,.012),(.053,.099,.037),(.101,.152,.066),
                    (.157,.149,.038),(.177,.078,.025),(.21,.056,.022),
                    (.302,.077,.031),(.29,.11,.03))
        label,cx,cy,n = CANES,.897,.049,13
    else:
        colours_ = ((.016,.045,.014),(.043,.086,.036),(.051,.088,.023),
                    (.079,.13,.045),(.081,.124,.024),(.112,.142,.042),
                    (.151,.179,.041),(.192,.118,.045))
        label,cx,cy,n = HEDGE,-.937,-.225,8
    leaves = colours('疏叶' if is_cane else '篱叶',colours_,.542)
    trunk = colours('斑皮',((.061,.027,.011),(.121,.071,.039),(.097,.064,.044)),.811)
    joints = []
    for i in range(n):
        a = 2.39996*i
        x,y = cx+.085*cos(a),cy+.071*sin(a)
        base = root(x,y,.027)
        h = (u(1.061,1.374) if i<8 else u(.475,.913)) if is_cane else u(.612,.794)
        spread = radial(a)*u(.062,.171) if is_cane else radial(a)*u(.107,.185)
        if is_cane:
            if i in (2,5,7):
                spread.y -= .172
            if spread.y>-.114:
                spread.x = max(-.034,spread.x)
            spread.x = min(.089,spread.x)
        apex = base+UP*h+spread
        main = [base]
        for k in range(1,6):
            t = k/5
            v = (base+UP*(h*t)+spread*t**1.47+radial(u(0.,tau))*u(.012,.037))
            main.append(v)
        main.append(apex+UP*.056)
        r = u(.006,.011) if is_cane else u(.013,.023)
        stem(g,main,[r,r*.89,r*.81,r*.669,r*.488,r*.347,.00183],rng.choice(trunk),6)
        for j in range(5):
            level = (4+j%3) if is_cane else (1+j)
            b = main[level]
            heading = a+2.39996*j+u(-.27,.27)
            reach = u(.057,.116) if is_cane else u(.084,.153)
            if is_cane and cos(heading)<-.1 and b.y>-.148:
                heading = -.971
            if not is_cane and cos(heading)>.0 and b.x>-.902:
                heading = -2.52
            high = (u(.057,.122) if is_cane else u(.15,.224))
            branch = b+radial(heading)*reach+UP*high
            if is_cane:
                joints.extend((b,branch))
            stem(g,[b,b.lerp(branch,.43)+UP*.013,branch],
                 [.00293,.00223,.00131],rng.choice(trunk),5)
            for k in range(4):
                at = branch.lerp(b,k*.17)
                theta = heading+(k-.69)*1.29
                if is_cane and cos(theta)<0 and at.y>-.184:
                    theta = -.953
                if not is_cane and cos(theta)>.0 and at.x>-.862:
                    theta = -2.123
                if is_cane and at.z>.05:
                    palette = leaves[3:] if rng.random()<.72 else leaves[1:5]
                else:
                    palette = leaves[1:6] if at.z>-.33 else leaves[:4]
                rachis(g,rng,at,theta,u(.078,.152),u(-.343,.68),trunk[1],palette,is_cane)
    if is_cane:
        fruit(st,joints)
        # Short, broad green shoots visible against the reverse cheek.
        for i in range(3):
            p = root(.497+i*.062,.566-i*.019,.021)
            path = [p+Vector((.027*sin(i+k),.014*cos(k),(.212+.027*i)*k)) for k in range(4)]
            stem(g,path,[.006,.005,.0037,.0015],trunk[0])
            for k in range(2,11):
                a = k*2.39996+i
                point = path[k//4].lerp(path[k//4+1],(k%4)/4.)
                rachis(g,rng,point,a,u(.047,.071),u(.257,.83),trunk[1],leaves[1:4])
    return put(st,label,g)


def fruit(st,joints):
    # Match visible panicles, not individual fruit counts. A separately
    # switchable winter detail, attached at actual cane branch junctions.
    g = Shape()
    rng = Random(14953)
    stalk = material(TAG+'西汊·细梗',(.162,.041,.009),.63)
    reds = colours('浆果',((.31,.017,.008),(.406,.021,.009),(.21,.008,.004)),.378)
    for x,y,z,n in ((.741,-.106,.292,7),(.762,-.114,.12,4),(.796,-.095,.097,3)):
        bunch = Vector((x,y,z))
        joint = min(joints,key=lambda p:(p-bunch).length_squared)
        g.rod(joint,bunch,.0015,stalk,5,.0009)
        for k in range(n):
            r = rng.uniform(.0042,.00566)
            p = bunch+radial(k*2.39996)*rng.uniform(.007,.016)-UP*(.006+.004*k)
            g.rod(bunch,p,.00064,stalk,4,.00043)
            ball(g,*p,r,r,r*1.053,rng.choice(reds),8,5)
    ob = st.add('西汊冬果',FRUIT,g,(0.,0.,0.),angle=ANGLE,
                note='V53 149.5 秒。冬季叶间的三处红果，数量与尺寸近似，可整组关闭。')
    ob.location = ORIGIN


def litter(st,root):
    # Probe at each leaf edge so the litter rests against the actual slope.
    g = Shape()
    rng = Random(14483)
    u = rng.uniform
    tan = colours('片叶',((.089,.042,.017),(.154,.081,.038),(.197,.109,.049),
                         (.223,.145,.076),(.279,.191,.084),(.203,.124,.033)),.84)
    grass = colours('短草',((.046,.086,.012),(.054,.091,.026),(.108,.119,.036),
                           (.109,.096,.032),(.084,.098,.012)),.691)
    for _ in range(187):
        x,y = u(-1.24,.966),u(-1.099,-.207)
        if x>-.43 and y<-.812 and rng.random()<.42:
            continue
        a = u(0.,tau)
        along = radial(a)*u(.035,.112)
        across = UP.cross(radial(a))*u(.0096,.031)
        points = (Vector((x,y,0.))+along*t+across*w for t,w in
                  ((0.,0.),(.32,-.81),(.47,-.078),(.34,.841),(.76,-.59),
                   (.72,.0),(.68,.721),(1.,0.)))
        verts = [root(p.x,p.y,None) for p in points]
        if not all(verts) or min(v.z for v in verts)<-1.168:
            continue
        lift = (0.,.0018,.0046,.0048,.0038,.006,.0031,.001)
        vs = [tuple(p+UP*h) for p,h in zip(verts,lift)]
        fs = [(0,1,2),(0,2,3),(1,4,5,2),(2,5,6,3),(4,7,5),(5,7,6)]
        g.solid(vs,fs,rng.choice(tan),range(6))
    for _ in range(490):
        x,y = u(-1.357,.887),u(-1.127,-.414)
        if x>-.425 or y>-.517:
            if rng.random()<.619:
                continue
        p = root(x,y,None)
        if not p or p.z<-1.238:
            continue
        p -= UP*.004
        for j in range(rng.randint(5,11)):
            a = u(0.,tau)
            v = radial(a)
            start = p+v*u(.0,.008)
            side = UP.cross(v)*u(.001,.00242)
            mid = start+v*u(.003,.019)+UP*u(.012,.029)
            tip = mid+v*u(.008,.025)+UP*u(-.003,.019)
            g.solid([tuple(start-side),tuple(start+side),tuple(mid+side*.72),
                     tuple(mid-side*.72),tuple(tip)],[(0,1,2,3),(3,2,4)],
                    rng.choice(grass),range(2))
    return put(st,MULCH,g)


def install(st):
    stone(st)
    root = bank(st)
    grass(st,root)
    plumes(st,root)
    shrub(st,root,True)
    shrub(st,root,False)
    litter(st,root)


def verify():
    sc,src = scene('31'),scene('01')
    bpy.context.view_layer.update()
    def obj(label):
        return sc.objects[TAG+label]

    basis = place(*ORIGIN,ANGLE)
    stone = obj(STONE)
    mesh = stone.data
    require(len(mesh.vertices)-len(mesh.edges)+len(mesh.polygons)==2 and
            len(mesh.polygons)==54788,'Broken marker surface')
    require(obj(FRUIT).users_collection[0]!=obj(CANES).users_collection[0],
            'Winter fruit switch')
    require(len(obj(TUFT).data.vertices)==4055*15 and
            len(obj(PLUMES).data.vertices)==53848,'Lost marker planting')

    # Half-planes inside the sampled approach and fork curbs. Check the
    # entire projected silhouette including the canopy, not only the roots.
    shoulder = 99.
    distance = 99.
    for name in (STONE,BANK,TUFT,PLUMES,CANES,HEDGE,FRUIT,MULCH):
        ob = obj(name)
        require(ob.name not in src.objects and
                (ob.matrix_world.translation-Vector(ORIGIN)).length<.0001 and
                max(abs(v) for row in ob.matrix_world-basis for v in row)<.0001,
                'West fork registration '+name)
        for vert in ob.data.vertices:
            x,y,z = vert.co
            d = min((1.39+.246*y-x)/1.03,(2.316-1.453*y-x)/1.764)
            shoulder = min(shoulder,d)
            if name==STONE:
                distance = min(distance,d)
    require(shoulder>.048 and distance>.58,'Marker encroaches on paving')

    # Ray probes on both faces, including the worn explanation and the
    # smaller signature. Each ray must land on the bottom of a real cut.
    probes = (((-.303783,.02285),(-.2583,-.343017),(-.185083,-.32535),
               (-.065783,-.075467),(.08345,-.436567),(.196117,-.189867),(.20775,.02655)),
              ((-.097617,-.520983),(.0088,-.448517),(-.047533,-.132583),
               (.0695,.09715),(-.000617,.133017),(-.054717,.464633)))
    rock = tree([stone],basis)
    for reverse,samples in enumerate(probes):
        sign = -1 if reverse else 1
        for x,z in samples:
            base = LEAN*z+THICK*reverse
            q,n,k,_ = rock.ray_cast((x,base-.056*sign,z),(0.,sign,0.),.086)
            require(q and abs(sign*(q.y-base)-DEPTH[reverse])<.00011 and
                    mesh.polygons[k].material_index==1+2*reverse,
                    'Missing engraved recess '+str((x,z)))
    soil = tree([obj(BANK)],basis)
    for x in (-.34,.0,.41):
        for y in (.002,.203):
            bottom = rock.ray_cast((x,y,-1.44),(0.,0.,1.),.49)[0]
            top = soil.ray_cast((x,y,-.702),(0.,0.,-1.),.55)[0]
            require(bottom and top and top.z-bottom.z>.078,'Stone foot above grade')
    return dict(strokes=(len(WALL_TEXT),len(REVERSE)),grooves=sum(map(len,probes)),
                foot=6,curb=round(shoulder,3),stone=round(distance,3),sprays=23)



# Boundaries of the surviving strokes (0.05 mm). Nested rings retain counters.
WALL_TEXT = (
    (-7722,5498,-7639,5487,-7638,5487,-7640,5464,-7591,5430,-7583,5386,-7561,5366,-7506,5378,-7423,5342,
     -7424,5337,-7761,5308,-7777,5323,-7777,5325,-7757,5340,-7648,5352,-7634,5370,-7684,5392,-7682,5414,
     -7753,5478,-7779,5478,-7807,5458,-7829,5386,-7831,5385,-7873,5409,-7896,5471,-7862,5508,-7817,5508,
     -7779,5486),
    (-7714,5638,-7706,5593,-7709,5591,-7761,5624,-7817,5624,-7859,5648,-7859,5652,-7811,5678,-7713,5690,
     -7685,5710,-7681,5733,-7649,5746,-7575,5680,-7439,5682,-7383,5658,-7383,5653,-7430,5640,-7645,5672),
    (-7443,4404,-7475,4402,-7515,4438,-7526,4474,-7502,4544,-7536,4596,-7588,4585,-7680,4500,-7797,4486,
     -7812,4501,-7807,4539,-7719,4554,-7571,4659,-7536,4715,-7530,4758,-7554,4778,-7673,4788,-7706,4763,
     -7707,4763,-7744,4811,-7739,4851,-7738,4852,-7492,4822,-7269,4838,-7253,4825,-7276,4774,-7412,4794,
     -7465,4781,-7474,4704,-7450,4580,-7462,4476,-7442,4406),
    (-7203,2173,-7204,2174,-7228,2210,-7420,2224,-7478,2208,-7630,2226,-7703,2210,-7746,2234,-7736,2427,
     -7779,2548,-7778,2549,-7715,2564,-7675,2542,-7578,2534,-7550,2510,-7548,2414,-7487,2372,-7178,2362,
     -7152,2338,-7148,2251,-7169,2189),
    (-7561,2336,-7590,2363,-7586,2399,-7617,2479,-7667,2498,-7694,2476,-7690,2288,-7667,2268,-7387,2270,
     -7333,2248,-7237,2240,-7196,2264,-7194,2284,-7255,2328,-7436,2318,-7504,2340),
    (-7234,4002,-7122,4018,-7084,3969,-7086,3943,-7134,3928,-7135,3928,-7145,3962,-7291,3970,-7339,3945,
     -7376,3978,-7441,3988,-7531,3950,-7557,3974,-7637,3970,-7756,3944,-7757,3944,-7766,3984,-7703,4024,
     -7566,4016,-7550,4048,-7563,4071,-7561,4074,-7529,4074,-7467,4018,-7372,4022,-7354,4056,-7323,4058,
     -7272,4011),
    (-7309,3618,-7236,3676,-7244,3846,-7279,3866,-7483,3872,-7511,3849,-7490,3820,-7338,3814,-7312,3777,
     -7320,3720,-7293,3697,-7293,3695,-7313,3680,-7509,3684,-7576,3720,-7576,3721,-7556,3779,-7590,3822,
     -7702,3806,-7704,3807,-7702,3837,-7641,3862,-7571,3864,-7479,3926,-7422,3915,-7398,3894,-7205,3888,
     -7205,3887,-7178,3640,-7226,3601,-7284,3588,-7397,3607,-7397,3613,-7336,3628),
    (-7370,3718,-7362,3773,-7386,3794,-7507,3800,-7518,3790,-7526,3736,-7503,3716,-7381,3708),
    (-7493,2792,-7559,2824,-7689,2808,-7691,2811,-7670,2839,-7552,2880,-7524,2870,-7484,2894,-7524,3020,
     -7502,3079,-7538,3125,-7528,3210,-7511,3224,-7315,3208,-7262,3172,-7268,3112,-7238,3019,-7242,2868,
     -7207,2836,-7025,2844,-7023,2842,-7043,2789,-7160,2770,-7280,2812),
    (-7267,2857,-7295,2942,-7443,2948,-7456,2938,-7462,2893,-7426,2861,-7346,2842),
    (-7305,2974,-7292,2984,-7288,3016,-7324,3048,-7417,3054,-7458,3032,-7462,2999,-7440,2980),
    (-7305,3080,-7292,3090,-7301,3132,-7336,3164,-7445,3172,-7456,3162,-7462,3117,-7426,3086),
    (-7633,1648,-7644,1688,-7643,1690,-7611,1692,-7522,1599,-7477,1589,-7478,1581,-7582,1601),
    (-7596,5538,-7609,5565,-7607,5568,-7580,5568,-7566,5585,-7603,5607,-7601,5612,-7461,5591,-7460,5591,
     -7456,5523,-7364,5514,-7324,5479,-7347,5406,-7349,5405,-7379,5417,-7399,5485,-7489,5494,-7520,5481,
     -7523,5484,-7504,5531,-7513,5538),
    (-7254,5335,-7192,5361,-7190,5358,-7214,5267,-7201,5255,-7201,5253,-7221,5238,-7274,5250,-7372,5224,
     -7602,5279,-7602,5295,-7601,5296,-7555,5298,-7503,5276,-7327,5278),
    (-7311,4523,-7409,4638,-7407,4642,-7322,4632,-7225,4518,-7214,4480,-7215,4478,-7247,4478),
    (-7149,1793,-7209,1742,-7256,1753,-7257,1756,-7192,1821,-7198,1895,-7195,1897,-7139,1860,-7129,1824,
     -7052,1755,-7087,1580,-7090,1579,-7141,1626,-7199,1610,-7239,1660,-7238,1663,-7164,1679,-7120,1716,
     -7116,1751),
    (-6554,5738,-6542,5712,-6573,5666,-6552,5637,-6406,5615,-6405,5612,-6424,5586,-6477,5586,-6504,5566,
     -6510,5515,-6510,5512,-6511,5507,-6520,5436,-6397,5372,-6301,5361,-6290,5336,-6306,5314,-6283,5269,
     -6286,5266,-6328,5277,-6377,5320,-6431,5308,-6492,5374,-6528,5374,-6559,5329,-6603,5306,-6673,5304,
     -6721,5348,-6915,5334,-6916,5336,-6911,5363,-6773,5378,-6743,5400,-6677,5390,-6662,5403,-6660,5402,
     -6640,5347,-6602,5357,-6574,5378,-6566,5443,-6603,5488,-6601,5492,-6547,5482,-6518,5513,-6535,5597,
     -6568,5606,-6634,5506,-6727,5516,-6740,5506,-6742,5488,-6720,5467,-6677,5457,-6677,5452,-6752,5426,
     -6821,5437,-6822,5438,-6820,5464,-6776,5507,-6864,5550,-6865,5551,-6826,5639,-6847,5658,-6889,5648,
     -6943,5683,-6942,5687,-6854,5712,-6677,5702,-6668,5664,-6669,5662,-6777,5660,-6804,5640,-6814,5563,
     -6793,5544,-6660,5546,-6615,5602,-6585,5736),
    (-6342,4380,-6320,4360,-6253,4351,-6251,4349,-6272,4298,-6274,4297,-6325,4330,-6419,4338,-6495,4394,
     -6549,4380,-6574,4403,-6658,4346,-6660,4327,-6567,4296,-6568,4290,-6627,4288,-6667,4310,-6802,4318,
     -6817,4345,-6816,4346,-6783,4360,-6677,4352,-6657,4425,-6731,4434,-6763,4397,-6766,4398,-6810,4488,
     -6920,4474,-6922,4475,-6924,4583,-6920,4585,-6881,4552,-6854,4552,-6794,4485,-6729,4464,-6583,4468,
     -6564,4521,-6577,4531,-6576,4535,-6529,4548,-6456,4470,-6376,4462,-6350,4438),
    (-6452,4415,-6401,4370,-6378,4380,-6385,4421,-6447,4452,-6539,4450,-6565,4429,-6557,4411,-6467,4402),
    (-6821,3067,-6822,3067,-6887,3126,-6909,3186,-6907,3188,-6874,3190,-6838,3144,-6783,3146,-6782,3144,
     -6786,3106),
    (-6361,3512,-6334,3488,-6337,3458,-6341,3457,-6366,3493,-6430,3512,-6498,3498,-6579,3508,-6590,3498,
     -6601,3415,-6601,3414,-6621,3414,-6650,3534,-6649,3536,-6512,3530,-6497,3559,-6505,3568,-6738,3548,
     -6808,3569,-6814,3645,-6811,3647,-6707,3592,-6531,3598,-6500,3623,-6447,3590,-6258,3596,-6188,3575,
     -6188,3574,-6193,3533,-6194,3532,-6422,3560,-6435,3541,-6389,3510),
    (-6744,2216,-6743,2218,-6685,2220,-6654,2247,-6650,2245,-6652,2216,-6696,2190,-6700,2158,-6607,2114,
     -6608,2109,-6713,2092,-6761,2148,-6791,2135,-6792,2136,-6805,2163,-6803,2166,-6748,2158,-6734,2179),
    (-6599,4028,-6690,3976,-6733,4000,-6733,4003,-6625,4078,-6594,4066),
    (-6324,2825,-6330,2766,-6255,2709,-6256,2704,-6409,2698,-6436,2674,-6442,2620,-6304,2521,-6106,2447,
     -6106,2446,-6109,2432,-6154,2404,-6276,2445,-6339,2491,-6374,2546,-6398,2546,-6410,2534,-6422,2431,
     -6410,2406,-6430,2378,-6473,2376,-6556,2410,-6553,2427,-6455,2443,-6432,2535,-6467,2566,-6669,2462,
     -6701,2460,-6712,2502,-6635,2542,-6566,2557,-6519,2594,-6479,2596,-6462,2640,-6506,2706,-6687,2708,
     -6698,2736,-6681,2763,-6648,2778,-6583,2744,-6504,2748,-6488,2780,-6498,2818,-6497,2820,-6478,2820,
     -6440,2771,-6442,2749,-6407,2740,-6328,2827),
    (-6543,4211,-6545,4213,-6529,4247,-6541,4260,-6540,4263,-6465,4288,-6427,4256,-6401,4256,-6372,4231,
     -6404,4071,-6317,3993,-6318,3990,-6350,3976,-6404,3997,-6467,4068,-6452,4090,-6512,4108,-6568,4096,
     -6677,4115,-6692,4234,-6692,4235,-6644,4251,-6642,4249,-6640,4144,-6581,4115,-6569,4133,-6593,4155,
     -6592,4159,-6544,4172,-6543,4172,-6535,4126,-6443,4142,-6416,4162,-6414,4182,-6436,4202),
    (-6342,1652,-6319,1630,-6264,1646,-6158,1604,-6116,1618,-6045,1609,-6044,1608,-6067,1517,-6100,1504,
     -6191,1558,-6233,1556,-6311,1600,-6366,1609,-6393,1646,-6393,1647,-6362,1674,-6354,1731,-6388,1761,
     -6428,1738,-6422,1679,-6470,1627,-6631,1570,-6659,1608,-6658,1611,-6572,1627,-6467,1716,-6451,1751,
     -6459,1758,-6542,1742,-6599,1753,-6610,1792,-6609,1794,-6552,1798,-6430,1768,-6304,1786,-6152,1772,
     -6125,1731,-6127,1728,-6264,1758,-6277,1737,-6213,1693,-6214,1688,-6313,1694,-6340,1672),
    (-6353,-1846,-6450,-1854,-6480,-1882,-6482,-1902,-6459,-1924,-6402,-1906,-6347,-1926,-6348,-1932,-6431,-1930,
     -6473,-1945,-6505,-2102,-6568,-2159,-6617,-2178,-6659,-2141,-6659,-2139,-6534,-2048,-6532,-2027,-6630,-2011,
     -6631,-2006,-6566,-1986,-6541,-1996,-6512,-1970,-6510,-1949,-6592,-1944,-6621,-1917,-6620,-1913,-6545,-1895,
     -6525,-1829,-6367,-1812,-6349,-1772,-6300,-1768,-6264,-1830,-6180,-1822,-6109,-1841,-6095,-1869,-6097,-1872,
     -6184,-1856,-6299,-1866),
    (-6629,3263,-6610,3224,-6531,3226,-6504,3250,-6502,3385,-6522,3445,-6503,3473,-6501,3473,-6416,3382,
     -6349,3384,-6281,3337,-6281,3335,-6345,3284,-6375,3282,-6377,3285,-6360,3321,-6369,3330,-6448,3326,
     -6462,3305,-6458,3224,-6491,3196,-6615,3192,-6656,3229,-6633,3304,-6632,3304,-6572,3293,-6572,3292,
     -6575,3277),
    (-6158,-1192,-6223,-1160,-6256,-1189,-6257,-1189,-6282,-1152,-6320,-1156,-6354,-1185,-6355,-1185,-6380,-1148,
     -6404,-1152,-6434,-1178,-6438,-1212,-6415,-1232,-6372,-1216,-6325,-1245,-6326,-1250,-6360,-1248,-6649,-1272,
     -6651,-1269,-6632,-1238,-6474,-1224,-6460,-1212,-6465,-1144,-6536,-1150,-6563,-1109,-6561,-1106,-6490,-1112,
     -6475,-1077,-6497,-1058,-6539,-1062,-6568,-1036,-6566,-1005,-6520,-989,-6408,-891,-6405,-892,-6397,-941,
     -6331,-972,-6151,-970,-6105,-953,-6103,-954,-6092,-995,-6126,-1049,-6132,-1110,-6092,-1132,-6091,-1133,
     -6111,-1175),
    (-6221,-1010,-6234,-1022,-6244,-1106,-6195,-1124,-6166,-1100,-6158,-1015),
    (-6293,-1120,-6279,-1108,-6258,-1035,-6280,-1001,-6360,-984,-6431,-990,-6474,-1016,-6476,-1038,-6389,-1116),
    (-6520,-453,-6500,-388,-6512,-239,-6495,-215,-6569,-162,-6626,-153,-6641,-125,-6640,-123,-6451,-84,
     -6403,-55,-6401,-56,-6390,-98,-6451,-140,-6458,-198,-6431,-221,-6431,-222,-6463,-262,-6440,-297,
     -6450,-397,-6438,-409,-6447,-488,-6481,-504),
    (-6082,-2714,-6081,-2717,-6132,-2763,-6308,-2821,-6338,-2848,-6340,-2872,-6316,-2893,-6152,-2940,-5979,-2936,
     -5922,-2958,-5921,-2961,-5971,-2994,-6116,-3022,-6188,-3003,-6267,-2948,-6339,-2942,-6447,-2888,-6547,-2898,
     -6625,-2933,-6627,-2932,-6638,-2889,-6620,-2873,-6443,-2840,-6252,-2756,-6261,-2726,-6473,-2748,-6520,-2778,
     -6578,-2742,-6576,-2711,-6498,-2690,-6400,-2692,-6384,-2656,-6406,-2591,-6406,-2590,-6372,-2572,-6273,-2645,
     -6274,-2649,-6364,-2658,-6377,-2681,-6369,-2690,-6153,-2680),
    (-6277,317,-6278,316,-6324,325,-6324,326,-6310,463,-6332,508,-6398,493,-6448,426,-6518,422,
     -6567,369,-6612,394,-6618,470,-6599,486,-6501,480,-6320,638,-6316,671,-6352,714,-6388,712,
     -6406,674,-6438,672,-6450,696,-6535,690,-6546,744,-6545,746,-6346,760,-6039,742,-6037,739,
     -6059,684,-6159,678,-6185,700,-6224,698,-6270,637,-6276,589,-6252,555,-6272,493,-6260,481),
    (-6463,-1316,-6514,-1376,-6605,-1384,-6607,-1381,-6587,-1349,-6509,-1304,-6464,-1313),
    (-6138,-3852,-6175,-3871,-6204,-3844,-6208,-3741,-6290,-3723,-6318,-3698,-6324,-3619,-6347,-3587,-6373,-3601,
     -6411,-3685,-6592,-3706,-6604,-3675,-6572,-3644,-6570,-3622,-6598,-3610,-6590,-3527,-6570,-3496,-6392,-3490,
     -6368,-3528,-6296,-3506,-6239,-3512,-6210,-3484,-6204,-3417,-6155,-3397,-6153,-3399,-6144,-3478,-6121,-3500,
     -6048,-3492,-5996,-3555,-6027,-3721,-6074,-3740,-6101,-3730,-6130,-3758),
    (-6078,-3600,-6049,-3573,-6070,-3528,-6138,-3549,-6131,-3606),
    (-6056,-3656,-6079,-3634,-6135,-3653,-6138,-3688,-6113,-3710,-6088,-3706,-6058,-3678),
    (-6216,-3694,-6187,-3668,-6221,-3624,-6290,-3645,-6283,-3702),
    (-6287,-3597,-6191,-3573,-6188,-3552,-6238,-3520,-6296,-3552),
    (-6410,-3613,-6417,-3554,-6499,-3550,-6528,-3578,-6532,-3614,-6481,-3646,-6440,-3640),
    (-6545,5818,-6589,5818,-6591,5821,-6555,5881,-6522,5893,-6521,5892,-6512,5842),
    (-6239,1837,-6239,1831,-6328,1814,-6380,1834,-6438,1820,-6492,1841,-6542,1913,-6531,2001,-6531,2002,
     -6446,2006,-6351,1976,-6243,1968,-6214,1944,-6223,1866,-6225,1865,-6291,1910,-6442,1891,-6455,1871,
     -6433,1852,-6338,1856),
    (-6436,1974,-6473,1962,-6464,1946,-6427,1958),
    (-5841,-4315,-5832,-4386,-5833,-4387,-5925,-4400,-6022,-4357,-6101,-4286,-6143,-4292,-6205,-4340,-6261,-4345,
     -6283,-4415,-6450,-4436,-6451,-4436,-6509,-4277,-6508,-4275,-6400,-4248,-6311,-4250,-6311,-4251,-6301,-4305,
     -6262,-4324,-6188,-4265,-6200,-4226,-6199,-4225,-6151,-4218,-6070,-4289,-5987,-4318,-5841,-4314),
    (-6418,-4324,-6422,-4372,-6343,-4374,-6325,-4324,-6389,-4294),
    (-6334,4821,-6356,4741,-6343,4731,-6344,4728,-6419,4702,-6434,4714,-6426,4783,-6470,4874,-6452,4900,
     -6408,4902),
    (-6023,-2102,-6000,-2181,-6050,-2226,-6082,-2230,-6083,-2230,-6094,-2188,-6076,-2148,-6121,-2067,-6162,-2094,
     -6152,-2144,-6153,-2145,-6172,-2148,-6222,-2076,-6246,-2078,-6312,-2162,-6341,-2164,-6420,-2225,-6438,-2210,
     -6417,-2023,-6344,-2016,-6286,-1963,-6333,-1933,-6332,-1928,-6192,-1938,-6035,-1922,-6017,-1937,-6017,-1939,
     -6036,-1956,-6152,-1968,-6235,-1950,-6263,-1976,-6266,-1999,-6229,-2030,-6101,-2032),
    (-6331,-2048,-6400,-2067,-6402,-2088,-6367,-2119,-6341,-2105,-6322,-2057),
    (-6278,-1563,-6277,-1566,-6342,-1627,-6418,-1646,-6432,-1618,-6411,-1563,-6350,-1544),
    (-6199,-258,-6228,-284,-6232,-318,-6209,-338,-6110,-318,-6027,-324,-5997,-349,-6018,-394,-6019,-395,
     -6061,-372,-6130,-390,-6185,-382,-6212,-406,-6210,-518,-6229,-534,-6274,-525,-6274,-524,-6260,-371,
     -6294,-299,-6282,-200,-6318,-180,-6394,-211,-6397,-207,-6294,-46,-6246,-57,-6246,-58,-6252,-108,
     -6229,-128,-5961,-122,-5959,-126,-5994,-168,-6093,-164,-6139,-193,-6141,-192,-6151,-156,-6188,-158,
     -6231,-196,-6198,-238,-6073,-228,-6043,-255,-6044,-258,-6077,-274),
    (-6333,-6437,-6312,-6392,-6323,-6354,-6393,-6307,-6392,-6303,-6312,-6278,-6269,-6284,-6258,-6272,-6298,-6238,
     -6293,-6205,-6259,-6200,-6230,-6227,-6234,-6268,-6191,-6290,-6192,-6295,-6269,-6319,-6285,-6347,-6230,-6378,
     -6238,-6463,-6238,-6466,-6239,-6470,-6240,-6479,-6173,-6538,-6162,-6594,-6181,-6650,-6143,-6670,-5981,-6646,
     -5953,-6670,-5913,-6665,-5895,-6627,-6082,-6583,-6082,-6582,-6076,-6525,-6123,-6405,-6122,-6404,-6087,-6383,
     -6083,-6386,-6101,-6431,-6038,-6474,-5995,-6455,-5990,-6404,-6031,-6382,-6038,-6325,-6034,-6323,-5998,-6357,
     -5939,-6322,-5936,-6298,-5974,-6267,-6032,-6300,-6032,-6315,-6036,-6317,-6065,-6292,-6140,-6302,-6142,-6301,
     -6137,-6253,-6106,-6248,-6076,-6218,-6071,-6189,-6039,-6184,-5985,-6246,-5944,-6241,-5926,-6207,-5923,-6207,
     -5870,-6270,-5812,-6276,-5783,-6304,-5784,-6307,-5874,-6320,-5952,-6397,-5915,-6414,-5825,-6416,-5823,-6419,
     -5895,-6569,-5841,-6615,-5841,-6616,-5872,-6649,-5793,-6689,-5770,-6791,-5773,-6793,-5941,-6690,-6117,-6702,
     -6151,-6721,-6152,-6720,-6188,-6656,-6292,-6672,-6352,-6651,-6356,-6533,-6278,-6509,-6247,-6467,-6272,-6446,
     -6331,-6439),
    (-6003,-6516,-6025,-6508,-6053,-6547,-6018,-6554),
    (-6278,-6558,-6325,-6603,-6302,-6638,-6230,-6626,-6201,-6598,-6238,-6552),
    (-6042,-7320,-6046,-7357,-6021,-7366,-6004,-7348,-5999,-7352,-6020,-7398,-5997,-7464,-5971,-7486,-5927,-7478,
     -5840,-7524,-5839,-7526,-5859,-7546,-6004,-7512,-6094,-7526,-6180,-7496,-6238,-7506,-6288,-7542,-6376,-7496,
     -6374,-7463,-6373,-7462,-6254,-7458,-6237,-7442,-6214,-7343,-6243,-7319,-6243,-7317,-6194,-7280,-6190,-7243,
     -6227,-7236,-6309,-7304,-6372,-7299,-6373,-7295,-6292,-7224,-6296,-7132,-6321,-7110,-6352,-7114,-6354,-7113,
     -6352,-7079,-6351,-7079,-6242,-7062,-6156,-7090,-6110,-7084,-6096,-7114,-6113,-7145,-6090,-7165,-6062,-7148,
     -6056,-7078,-6020,-7055,-6018,-7056,-5968,-7135,-5894,-7151,-5894,-7171,-5956,-7195,-5962,-7260,-5909,-7292,
     -5806,-7292,-5792,-7323,-5826,-7358,-5859,-7362,-5885,-7338,-5916,-7344,-5942,-7290,-6010,-7288),
    (-6090,-7201,-6174,-7309,-6186,-7451,-6177,-7460,-6120,-7438,-6126,-7357,-5965,-7192,-5987,-7159),
    (-6077,-5854,-6081,-5855,-6120,-5804,-6322,-5818,-6339,-5834,-6372,-5823,-6370,-5790,-6321,-5742,-6260,-5423,
     -6275,-5411,-6275,-5410,-6254,-5377,-6191,-5368,-6107,-5413,-6096,-5456,-6116,-5511,-6091,-5532,-6020,-5522,
     -5961,-5542,-5859,-5542,-5858,-5543,-5858,-5563,-5919,-5585,-5922,-5608,-5852,-5640,-5880,-5781,-5814,-5853,
     -5821,-5914,-5825,-5915,-5904,-5816,-5958,-5824,-5990,-5856,-6024,-5860,-6026,-5859,-6024,-5826,-5976,-5792,
     -5968,-5708,-5907,-5673,-5929,-5642,-6004,-5665,-6007,-5661,-5954,-5572,-5964,-5550,-6048,-5548,-6093,-5592,
     -6041,-5654,-6041,-5655,-6058,-5670),
    (-6172,-5742,-6173,-5741,-6192,-5616,-6191,-5615,-6130,-5606,-6100,-5576,-6098,-5552,-6121,-5530,-6219,-5530,
     -6290,-5795,-6279,-5804,-6160,-5774,-6119,-5782,-6088,-5752,-6080,-5658,-6117,-5626,-6158,-5631,-6174,-5656,
     -6148,-5693,-6153,-5739),
    (-6209,-5432,-6200,-5451,-6145,-5432,-6154,-5413),
    (-6036,-1224,-5992,-1248,-5994,-1279,-5995,-1280,-6153,-1280,-6207,-1260,-6314,-1251,-6315,-1246,-6261,-1218,
     -6080,-1242),
    (-5943,-8454,-6030,-8585,-6094,-8596,-6108,-8564,-6091,-8533,-6119,-8509,-6119,-8508,-6084,-8470,-6038,-8464,
     -5974,-8396,-5970,-8358,-6022,-8326,-6097,-8365,-6135,-8458,-6204,-8528,-6284,-8526,-6285,-8521,-6137,-8394,
     -6102,-8333,-6098,-8306,-6157,-8271,-6156,-8267,-6108,-8261,-6059,-8185,-6095,-8152,-6139,-8158,-6189,-8195,
     -6193,-8192,-6118,-8045,-6115,-8045,-6062,-8125,-6005,-8144,-5901,-8140,-5797,-8184,-5798,-8189,-5909,-8206,
     -5964,-8172,-6051,-8201,-6058,-8267,-5944,-8307,-5916,-8347),
    (-6191,4663,-6238,4650,-6239,4650,-6250,4689,-6215,4739,-6214,4739,-6173,4701),
    (-6063,-4496,-6181,-4510,-6224,-4471,-6219,-4442,-6186,-4422,-6131,-4456,-6001,-4454,-5956,-4478,-5979,-4552,
     -6086,-4632,-6095,-4715,-6096,-4717,-6130,-4705,-6130,-4704,-6108,-4618,-6121,-4591,-6041,-4516),
    (-6068,1125,-6093,1012,-6183,956,-6215,954,-6217,956,-6197,1011,-6153,1036,-6150,1058,-6204,1077,
     -6208,1179,-6131,1196),
    (-6107,416,-6169,472,-6190,560,-6189,562,-6157,564,-5963,391,-5964,387,-6066,368,-6097,379),
    (-6156,-1311,-6062,-1394,-6067,-1438,-6070,-1439,-6151,-1381,-6179,-1342,-6157,-1311),
    (-5887,-5397,-5878,-5470,-5878,-5471,-5958,-5496,-6019,-5489,-6020,-5488,-6009,-5399,-6009,-5398,-5887,-5396),
    (-5990,-5444,-5968,-5476,-5902,-5454,-5924,-5422),
    (-5915,-5219,-5974,-5182,-5952,-5083,-5976,-5047,-5972,-4989,-5952,-4959,-5919,-4954,-5850,-5016,-5844,-5111,
     -5910,-5188,-5912,-5217),
    (-5933,5450,-5951,5450,-5952,5451,-5935,5623,-5868,5635,-5870,5733,-5866,5735,-5826,5700,-5820,5635,
     -5794,5624,-5793,5623,-5832,5521,-5842,5422,-5806,5263,-5810,5261,-5849,5298,-5872,5353,-5850,5543,
     -5881,5593,-5905,5583),
    (-5913,3340,-5860,3439,-5855,3438,-5828,3282,-5829,3280,-5862,3280),
    (-5646,4475,-5642,4521,-5660,4562,-5835,4512,-5878,4512,-5905,4548,-5904,4551,-5739,4580,-5623,4651,
     -5622,4650,-5600,4606,-5445,4598,-5416,4610,-5364,4576,-5372,4496,-5360,4485,-5379,4422,-5608,4428),
    (-5414,4548,-5436,4568,-5603,4574,-5616,4566,-5597,4490,-5563,4460,-5419,4485),
    (-5903,-3995,-5902,-3991,-5808,-3966,-5771,-4047,-5773,-4050,-5805,-4052),
    (-5341,4785,-5343,4782,-5518,4778,-5699,4796,-5741,4774,-5811,4772,-5847,4804,-5874,4804,-5889,4831,
     -5887,4834,-5700,4828,-5686,4858,-5697,4881,-5695,4884,-5679,4884,-5605,4818,-5541,4820,-5516,4840,
     -5511,4877,-5505,4877,-5497,4831,-5356,4811),
    (-5872,2023,-5871,2024,-5851,2024,-5850,2023,-5850,1903,-5793,1784,-5796,1781,-5852,1805,-5878,1841),
    (-5855,-7753,-5854,-7750,-5803,-7727,-5800,-7729,-5794,-7817,-5831,-7868,-5864,-7857,-5864,-7856,-5840,-7765),
    (-5781,4660,-5837,4658,-5838,4659,-5836,4688,-5763,4724,-5631,4728,-5588,4753,-5537,4708,-5287,4702,
     -5286,4701,-5289,4673,-5346,4660,-5436,4680,-5608,4686,-5631,4708,-5723,4696),
    (-5763,5935,-5806,5960,-5804,5987,-5776,5997,-5782,6075,-5779,6077,-5749,6063,-5740,6016,-5761,5936),
    (-5582,3916,-5569,3935,-5603,3954,-5698,3950,-5734,3995,-5788,4005,-5788,4006,-5785,4023,-5740,4036,
     -5716,4026,-5659,4062,-5631,4062,-5581,4030,-5525,4032,-5524,4030,-5527,4013,-5527,4012,-5594,4010,
     -5607,3991,-5489,3896,-5465,3907,-5446,3962,-5469,4007,-5468,4009,-5328,4026,-5327,4026,-5309,3934,
     -5274,3903,-5239,3894,-5194,3929,-5193,3929,-5167,3892,-5167,3891,-5199,3864,-5294,3872,-5362,3984,
     -5425,3971,-5430,3904,-5478,3854,-5509,3854,-5510,3855,-5508,3878,-5555,3910,-5575,3909,-5575,3908,
     -5580,3908,-5583,3908,-5699,3904,-5740,3870,-5745,3830,-5749,3829,-5801,3894,-5800,3897,-5712,3924),
    (-5437,2565,-5459,2555,-5494,2495,-5562,2479,-5635,2428,-5761,2410,-5791,2435,-5791,2436,-5772,2463,
     -5645,2494,-5562,2533,-5489,2595,-5428,2677,-5435,2730,-5607,2722,-5636,2708,-5666,2722,-5667,2724,
     -5648,2751,-5566,2766,-5538,2788,-5535,2814,-5532,2815,-5481,2770,-5159,2772,-5157,2770,-5177,2718,
     -5324,2722,-5352,2688,-5376,2444,-5348,2314,-5349,2312,-5381,2312,-5444,2371,-5420,2490),
    (-5495,3651,-5499,3647,-5561,3691,-5625,3597,-5628,3597,-5660,3665,-5756,3616,-5786,3630,-5787,3633,
     -5714,3694,-5712,3712,-5763,3734,-5763,3738,-5703,3764,-5650,3766,-5639,3785,-5671,3802,-5726,3802,
     -5739,3816,-5738,3820,-5603,3824,-5573,3836,-5549,3814,-5523,3816,-5507,3800,-5509,3796,-5588,3806,
     -5614,3775,-5581,3754,-5571,3722,-5544,3724),
    (-5763,5888,-5760,5891,-5716,5877,-5718,5844,-5673,5800,-5662,5752,-5664,5749,-5707,5763),
    (-5754,5308,-5756,5309,-5754,5336,-5685,5389,-5731,5409,-5745,5435,-5713,5460,-5657,5462,-5633,5440,
     -5609,5440,-5584,5460,-5577,5505,-5560,5508,-5559,5507,-5552,5436,-5622,5390,-5626,5349,-5594,5307,
     -5527,5284,-5527,5280,-5601,5244,-5656,5244,-5669,5271,-5640,5294,-5636,5324,-5645,5332),
    (-5653,5542,-5654,5544,-5651,5561,-5650,5562,-5468,5542,-5453,5580,-5487,5600,-5668,5596,-5699,5551,
     -5701,5551,-5716,5567,-5709,5625,-5709,5626,-5460,5630,-5447,5647,-5455,5654,-5533,5654,-5571,5676,
     -5717,5662,-5733,5678,-5732,5681,-5649,5694,-5610,5714,-5607,5737,-5607,5738,-5576,5738,-5530,5672,
     -5385,5664,-5384,5662,-5412,5517,-5399,5507,-5400,5504,-5432,5490,-5493,5534),
    (-5294,1779,-5122,1614,-4961,1599,-4960,1598,-4965,1570,-5026,1517,-5078,1562,-5170,1568,-5217,1649,
     -5319,1728,-5328,1777,-5313,1801,-5335,1820,-5454,1803,-5467,1781,-5393,1715,-5394,1712,-5450,1684,
     -5442,1630,-5433,1620,-5392,1634,-5296,1628,-5284,1601,-5300,1584,-5450,1588,-5660,1552,-5662,1554,
     -5657,1582,-5616,1608,-5603,1718,-5600,1719,-5537,1662,-5499,1675,-5484,1710,-5526,1798,-5661,1778,
     -5707,1751,-5709,1752,-5720,1794,-5659,1822,-5387,1836,-5360,1859,-5378,1966,-5376,1968,-5331,1957,
     -5301,1852,-5195,1846,-5139,1824,-5139,1819,-5200,1804,-5279,1810,-5291,1800),
    (-5385,819,-5386,816,-5460,785,-5471,767,-5396,760,-5316,789,-5314,808,-5364,843,-5365,844,
     -5316,910,-5270,901,-5269,900,-5288,849,-5262,827,-5297,741,-5263,734,-5178,798,-5170,879,
     -5194,913,-5176,963,-5212,1009,-5212,1157,-5209,1159,-5131,1114,-5047,1120,-5036,1078,-5037,1076,
     -5107,1072,-5148,1036,-5150,1013,-5129,983,-5088,998,-4965,967,-4965,962,-5037,933,-5040,901,
     -5006,831,-5030,709,-5005,674,-5006,672,-5053,653,-5054,654,-5068,681,-5068,825,-5102,868,
     -5126,866,-5154,831,-5160,759,-5196,694,-5304,722,-5456,700,-5509,722,-5566,718,-5590,767,
     -5578,889,-5599,908,-5642,894,-5684,918,-5685,919,-5664,960,-5662,961,-5625,926,-5600,938,
     -5628,1082,-5626,1084,-5581,1073,-5570,1033,-5586,1009,-5554,916,-5558,868,-5513,839,-5465,903,
     -5463,903,-5439,878,-5409,880,-5408,879,-5412,842),
    (-5085,944,-5119,952,-5145,918,-5113,890),
    (-5143,-3022,-5209,-2978,-5376,-2970,-5441,-2988,-5405,-3022,-5406,-3025,-5480,-3034,-5524,-3023,-5562,-2976,
     -5633,-2972,-5634,-2970,-5608,-2848,-5640,-2748,-5633,-2679,-5530,-2656,-5485,-2665,-5450,-2741,-5456,-2805,
     -5433,-2826,-5235,-2806,-5194,-2841,-5112,-2859,-5074,-2921,-5095,-3005),
    (-5498,-2722,-5520,-2701,-5576,-2744,-5564,-2906,-5527,-2940,-5400,-2926,-5153,-2964,-5126,-2950,-5135,-2918,
     -5203,-2914,-5283,-2856,-5464,-2850,-5504,-2799),
    (-5270,-6797,-5295,-6776,-5355,-6784,-5357,-6782,-5335,-6718,-5333,-6717,-5249,-6762,-5179,-6764,-5087,-6724,
     -5032,-6773,-4859,-6803,-4860,-6810,-4948,-6808,-4961,-6820,-4910,-6881,-4931,-6944,-4933,-6945,-5019,-6901,
     -5030,-6877,-5057,-6894,-5262,-6923,-5291,-6965,-5241,-6996,-5108,-6962,-5075,-6974,-5075,-6979,-5198,-7012,
     -5240,-7004,-5256,-7043,-5245,-7052,-5100,-7030,-5016,-7046,-4985,-6999,-4935,-6977,-4934,-6978,-4920,-7009,
     -4951,-7040,-4929,-7060,-4872,-7052,-4797,-7069,-4786,-7114,-4787,-7115,-4863,-7128,-4903,-7092,-4944,-7097,
     -4992,-7173,-4998,-7230,-5048,-7269,-5103,-7220,-5128,-7224,-5161,-7257,-5162,-7257,-5181,-7241,-5181,-7239,
     -5130,-7189,-5056,-7177,-5028,-7146,-5022,-7080,-5059,-7060,-5511,-7114,-5557,-7136,-5605,-7127,-5619,-7096,
     -5615,-7093,-5599,-7106,-5483,-7088,-5421,-7051,-5321,-7024,-5332,-6999,-5299,-6964),
    (-5046,-6822,-5025,-6853,-4974,-6832,-4994,-6801),
    (-5270,-543,-5304,-599,-5307,-599,-5334,-559,-5302,-371,-5325,-352,-5351,-354,-5483,-450,-5583,-458,
     -5612,-434,-5607,-391,-5606,-389,-5550,-410,-5496,-395,-5320,-260,-5328,-199,-5313,-175,-5321,-168,
     -5443,-176,-5485,-203,-5503,-241,-5608,-275,-5610,-273,-5608,-244,-5562,-195,-5600,-174,-5601,-172,
     -5535,-102,-5453,-132,-5083,-116,-5014,-150,-5019,-193,-5020,-194,-5116,-176,-5196,-182,-5254,-234,
     -5264,-344,-5246,-429,-5260,-444),
    (-5443,1887,-5445,1884,-5571,1878,-5612,1902,-5610,1931,-5578,1944,-5539,1924,-5458,1916),
    (-5097,-2035,-5095,-2035,-5041,-2100,-5073,-2153,-5051,-2172,-4981,-2166,-4924,-2188,-4923,-2189,-4942,-2220,
     -4943,-2221,-4985,-2200,-5080,-2196,-5093,-2217,-5003,-2272,-4990,-2311,-5038,-2367,-5040,-2404,-4949,-2485,
     -4950,-2488,-4984,-2506,-5068,-2472,-5062,-2396,-5085,-2374,-5180,-2384,-5228,-2454,-5342,-2452,-5355,-2452,
     -5431,-2499,-5435,-2496,-5400,-2428,-5434,-2355,-5430,-2305,-5466,-2298,-5555,-2332,-5572,-2318,-5567,-2275,
     -5494,-2266,-5450,-2226,-5446,-2178,-5483,-2158,-5569,-2166,-5571,-2162,-5536,-2118,-5480,-2112,-5452,-2086,
     -5449,-2059,-5448,-2057,-5415,-2069,-5405,-2120,-5369,-2152,-5314,-2135,-5251,-2063,-5250,-2063,-5197,-2098,
     -5158,-2094),
    (-5066,-2325,-5040,-2300,-5038,-2278,-5073,-2259,-5099,-2295),
    (-5206,-2130,-5175,-2160,-5123,-2142,-5132,-2112),
    (-5218,-2396,-5255,-2362,-5254,-2359,-5154,-2348,-5140,-2336,-5138,-2314,-5164,-2290,-5170,-2203,-5305,-2192,
     -5356,-2160,-5382,-2172,-5372,-2373,-5340,-2444,-5244,-2421),
    (-5549,-1213,-5510,-1116,-5451,-1125,-5450,-1125,-5452,-1156,-5482,-1183,-5474,-1212,-5402,-1157,-5399,-1158,
     -5388,-1199,-5447,-1266,-5409,-1300,-5410,-1303,-5515,-1312,-5516,-1311,-5508,-1223,-5548,-1215),
    (-5476,-1466,-5429,-1436,-5332,-1440,-5274,-1422,-5230,-1446,-5232,-1471,-5210,-1492,-5115,-1496,-5105,-1486,
     -5135,-1460,-5134,-1456,-5095,-1456,-5075,-1543,-5010,-1575,-4957,-1636,-4959,-1640,-5032,-1634,-5044,-1610,
     -5321,-1624,-5375,-1602,-5515,-1616,-5545,-1588,-5544,-1584,-5331,-1578,-5305,-1563,-5287,-1516,-5314,-1507,
     -5315,-1505,-5297,-1467,-5319,-1446,-5397,-1465,-5375,-1526,-5377,-1528,-5438,-1519,-5477,-1468),
    (-5122,-1540,-5159,-1520,-5254,-1528,-5265,-1538,-5244,-1570,-5137,-1574,-5124,-1562),
    (-5400,1371,-5399,1367,-5461,1326,-5506,1322,-5532,1361,-5538,1434,-5505,1451,-5502,1449,-5504,1412,
     -5482,1391),
    (-5383,1001,-5289,970,-5290,965,-5475,952,-5475,953,-5482,1026,-5508,1051,-5502,1102,-5469,1130,
     -5425,1132),
    (-5428,1003,-5463,992,-5454,975,-5419,986),
    (-5493,5461,-5491,5464,-5374,5444,-5357,5467,-5353,5466,-5334,5384,-5334,5383,-5376,5371,-5389,5353,
     -5329,5298,-5330,5294,-5375,5292,-5451,5325,-5462,5372,-5443,5425,-5479,5435),
    (-4766,-5492,-4765,-5492,-4752,-5534,-4771,-5567,-4864,-5620,-4894,-5608,-4895,-5605,-4865,-5587,-4874,-5568,
     -4913,-5573,-4932,-5616,-4935,-5617,-5000,-5544,-5100,-5529,-5138,-5481,-5178,-5474,-5248,-5482,-5328,-5562,
     -5417,-5572,-5475,-5523,-5474,-5519,-5324,-5471,-5245,-5406,-5199,-5415,-5189,-5454,-5150,-5448,-5120,-5418,
     -5116,-5368,-5171,-5333,-5170,-5329,-5093,-5320,-5053,-5340,-4910,-5348,-4881,-5376,-4882,-5379,-4929,-5386,
     -4956,-5362,-5010,-5356,-5038,-5396,-4973,-5425,-4963,-5491,-4840,-5514),
    (-5120,-7820,-5014,-7900,-4886,-7922,-4797,-7906,-4752,-7930,-4756,-7962,-4822,-8046,-4973,-8056,-4973,-8055,
     -4983,-7998,-5090,-7919,-5176,-7889,-5204,-7864,-5202,-7822,-5239,-7788,-5294,-7795,-5342,-7859,-5349,-7917,
     -5413,-7942,-5444,-7915,-5363,-7687,-5330,-7682,-5329,-7682,-5306,-7747,-5218,-7720,-5135,-7763,-5106,-7732,
     -5096,-7604,-5045,-7579,-5044,-7580,-5004,-7647,-5008,-7694,-5118,-7796),
    (-5312,3665,-5383,3606,-5426,3606,-5441,3633,-5440,3634,-5382,3670,-5380,3691,-5427,3771,-5423,3775,
     -5347,3731,-5320,3763,-5318,3793,-5433,3811,-5434,3811,-5431,3841,-5431,3842,-5294,3846,-5280,3831,
     -5304,3717,-5293,3697,-5233,3666,-5179,3668,-5127,3634,-5118,3583,-5121,3581,-5161,3604,-5239,3612),
    (-5287,-8520,-5315,-8496,-5376,-8520,-5421,-8511,-5422,-8510,-5418,-8464,-5293,-8398,-5129,-8400,-5087,-8422,
     -4737,-8434,-4737,-8435,-4728,-8524,-4729,-8525,-4792,-8536,-4891,-8496,-5009,-8502,-5077,-8470,-5123,-8506),
    (-5233,-4634,-5408,-4670,-5409,-4670,-5420,-4624,-5371,-4590,-5328,-4584,-5188,-4622,-4861,-4620,-4792,-4654,
     -4791,-4656,-4842,-4731,-4901,-4740,-4995,-4672,-5067,-4680,-5121,-4648,-5191,-4656),
    (-5400,-5347,-5236,-5310,-5175,-5332,-5176,-5337,-5371,-5376,-5401,-5351),
    (-5305,-3280,-5249,-3301,-5240,-3370,-5290,-3391,-5293,-3388,-5272,-3333,-5282,-3325,-5327,-3369,-5328,-3369,
     -5387,-3332,-5387,-3329,-5338,-3282),
    (-5329,1150,-5307,1092,-5279,1092,-5277,1090,-5295,1042,-5257,1020,-5257,1017,-5275,1002,-5318,1011,
     -5344,1049,-5342,1084,-5379,1119,-5379,1120,-5360,1148),
    (-5367,-4340,-5366,-4337,-5260,-4310,-5204,-4330,-5104,-4306,-5063,-4326,-4948,-4326,-4907,-4378,-4909,-4382,
     -5069,-4388,-5095,-4366,-5178,-4362,-5338,-4382),
    (-5271,-1123,-5262,-1201,-5279,-1225,-5265,-1237,-5265,-1239,-5298,-1270,-5331,-1272,-5333,-1269,-5301,-1215,
     -5339,-1181,-5339,-1179,-5308,-1150,-5305,-1125,-5305,-1124,-5271,-1122),
    (-5025,-1150,-5024,-1152,-5046,-1243,-4982,-1298,-4974,-1364,-4974,-1365,-5049,-1384,-5076,-1350,-5113,-1354,
     -5244,-1402,-5300,-1394,-5329,-1368,-5327,-1364,-5257,-1370,-5213,-1342,-5144,-1334,-5117,-1311,-5140,-1277,
     -5118,-1199,-5158,-1165,-5153,-1137,-5081,-1130,-5055,-1152),
    (-5297,-4505,-5279,-4464,-5320,-4441,-5317,-4435,-5175,-4474,-4961,-4474,-4932,-4486,-4934,-4516,-4984,-4551,
     -5023,-4516,-5109,-4526,-5149,-4504,-5264,-4518,-5296,-4507),
    (-5318,2580,-5231,2584,-5081,2434,-5082,2430,-5127,2428,-5242,2495,-5319,2576),
    (-5156,3197,-5152,3090,-5227,3028,-5258,3040,-5238,3111,-5300,3167,-5281,3217,-5237,3242,-5194,3244),
    (-5294,-5117,-5201,-5090,-5187,-5102,-5088,-5090,-4960,-5115,-4934,-5153,-4957,-5269,-4957,-5270,-5061,-5268,
     -5103,-5248,-5245,-5252,-5288,-5216),
    (-5053,-5192,-5000,-5173,-4998,-5150,-5021,-5130,-5086,-5150),
    (-5227,1976,-5225,1977,-5168,1952,-5189,1886,-5191,1885,-5248,1910),
    (-5180,3407,-5190,3441,-5211,3432,-5202,3398,-5203,3396,-5221,3396,-5236,3409,-5215,3470,-5198,3485,
     -5161,3452,-5092,3466,-5091,3465,-5084,3391,-5087,3389,-5150,3432,-5174,3422,-5174,3408),
    (-5129,-316,-5023,-383,-4974,-455,-4979,-497,-4979,-498,-5023,-500,-5130,-447,-5204,-351,-5202,-324,
     -5171,-308),
    (-5124,228,-5173,274,-5184,314,-5183,316,-5070,310,-5009,201,-5101,118,-5132,130),
    (-5178,-8742,-5179,-8740,-5094,-8649,-5090,-8651,-5114,-8774,-5104,-8816,-5104,-8817,-5140,-8824,-5141,-8823,
     -5149,-8753),
    (-4646,-6448,-4707,-6456,-4736,-6430,-4738,-6280,-4776,-6246,-4903,-6238,-4942,-6216,-5031,-6242,-5128,-6158,
     -5120,-6070,-5104,-6052,-4959,-6033,-4941,-5989,-4892,-5982,-4891,-5983,-4883,-6051,-4573,-6074,-4572,-6075,
     -4584,-6229,-4558,-6267,-4585,-6411,-4614,-6416),
    (-4874,-6084,-5032,-6106,-5045,-6118,-5022,-6153,-4897,-6188,-4712,-6202,-4684,-6228,-4669,-6375,-4645,-6384,
     -4616,-6354,-4604,-6204,-4637,-6104,-4720,-6116),
    (-4935,-3677,-4936,-3676,-4960,-3626,-5030,-3634,-5071,-3582,-5071,-3581,-5038,-3548,-4935,-3550,-4902,-3658),
    (-5058,-3762,-5026,-3730,-4923,-3718,-4856,-3778,-4862,-3848,-4922,-3896,-4924,-3922,-4956,-3954,-5033,-3962,
     -5034,-3961,-5030,-3902,-4999,-3885,-4981,-3836,-5062,-3792),
    (-4906,-7658,-4880,-7714,-4948,-7826,-4949,-7827,-4996,-7804,-4990,-7729,-4940,-7663),
    (-4926,-7479,-4822,-7449,-4842,-7354,-4807,-7333,-4804,-7335,-4800,-7466,-4831,-7485,-4866,-7549,-4869,-7549,
     -4927,-7482),
    (-4654,38,-4497,48,-4496,47,-4499,17,-4499,16,-4609,8,-4626,-5,-4627,-5,-4655,35),
    (-4598,2115,-4508,2034,-4511,2005,-4512,2004,-4568,2015,-4596,2038,-4602,2113),
    (-4599,5553,-4599,5554,-4543,5554,-4542,5553,-4536,5461,-4538,5459,-4570,5472,-4566,5504,-4602,5526),
    (-4549,5956,-4519,5956,-4470,5912,-4472,5874,-4476,5873,-4552,5928,-4549,5955),
    (-4542,3217,-4543,3220,-4510,3259,-4470,3271,-4386,3344,-4357,3346,-4328,3321,-4349,3259,-4459,3208),
    (-4436,2491,-4452,2617,-4436,2652,-4458,2683,-4452,2768,-4420,2793,-4366,2808,-4261,2800,-4220,2766,
     -4218,2648,-4275,2620,-4367,2616,-4378,2606,-4378,2467,-4426,2383,-4539,2364,-4541,2367,-4520,2408,
     -4494,2410,-4467,2432),
    (-4272,2700,-4373,2696,-4384,2686,-4386,2666,-4365,2646,-4276,2650,-4251,2672),
    (-4268,2760,-4289,2780,-4378,2765,-4380,2736,-4359,2716,-4309,2718,-4270,2742),
    (-4508,3588,-4477,3612,-4125,3614,-4060,3570,-4087,3417,-4130,3402,-4195,3422,-4337,3418,-4378,3404,
     -4415,3426,-4456,3424,-4516,3515),
    (-4402,3532,-4418,3487,-4386,3446,-4293,3460,-4281,3450,-4179,3454,-4154,3476,-4148,3550,-4169,3570,
     -4375,3574,-4411,3553),
    (-4270,1792,-4140,1764,-3861,1768,-3859,1765,-3878,1736,-3980,1754,-3994,1723,-3957,1689,-3957,1687,
     -3975,1672,-4053,1690,-4092,1666,-4094,1636,-4047,1606,-3932,1588,-3784,1608,-3745,1560,-3746,1558,
     -3791,1530,-3868,1550,-3948,1544,-4066,1573,-4115,1606,-4229,1622,-4367,1556,-4464,1550,-4479,1577,
     -4478,1579,-4338,1623,-4253,1700,-4221,1700,-4221,1699,-4213,1642,-4139,1657,-4120,1736,-4155,1756,
     -4409,1730,-4411,1733,-4395,1761,-4323,1790),
    (-4306,5506,-4392,5548,-4433,5525,-4448,5540,-4452,5630,-4424,5652,-4422,5681,-4474,5802,-4458,5843,
     -4454,5843,-4406,5759,-4402,5675,-4332,5666,-4303,5701,-4301,5701,-4287,5686,-4261,5556,-4226,5513,
     -4229,5486,-4234,5485,-4254,5530,-4277,5528),
    (-4281,4746,-4270,4710,-4289,4654,-4319,4628,-4411,4626,-4451,4650,-4472,4718,-4439,4787,-4355,4802),
    (-4230,874,-4200,930,-4222,962,-4344,942,-4359,969,-4358,971,-4248,991,-4207,1038,-4227,1056,
     -4400,1032,-4469,1041,-4470,1041,-4470,1059,-4469,1059,-4291,1084,-4252,1108,-4247,1157,-4246,1158,
     -4175,1149,-4174,1149,-4176,811,-4211,759,-4216,760,-4212,810,-4233,830,-4449,816,-4451,818,
     -4431,872),
    (-4290,5383,-4227,5327,-4262,5268,-4329,5266,-4377,5298,-4414,5287,-4458,5240,-4463,5244,-4446,5280,
     -4466,5345,-4393,5404),
    (-4420,4980,-4455,5049,-4367,5120,-4288,5122,-4228,5055,-4230,5030,-4258,5006,-4261,4983,-4261,4982,
     -4289,4982,-4313,5004,-4374,5002,-4390,4980),
    (-4084,-744,-4098,-717,-4084,-557,-4093,-548,-4132,-552,-4204,-619,-4444,-689,-4447,-686,-4427,-629,
     -4328,-585,-4296,-544,-4229,-552,-4074,-418,-4072,-394,-4043,-369,-4052,-350,-4311,-382,-4313,-380,
     -4291,-312,-3834,-312,-3752,-331,-3754,-362,-3785,-378,-3957,-368,-4025,-420,-4050,-553,-4026,-587,
     -4036,-713,-4052,-742),
    (-4304,-1577,-4340,-1545,-4434,-1515,-4432,-1471,-4431,-1470,-4374,-1466,-4330,-1424,-4177,-1412,-4124,-1458,
     -4126,-1487,-4190,-1582,-4270,-1578,-4283,-1599,-4245,-1618,-4246,-1623,-4305,-1630,-4320,-1615),
    (-4176,-1536,-4164,-1525,-4173,-1478,-4221,-1448,-4261,-1452,-4300,-1478,-4304,-1512,-4269,-1544),
    (-4364,-1516,-4351,-1482,-4371,-1474,-4397,-1508),
    (-3822,-3844,-3868,-3864,-4004,-3842,-4115,-3854,-4129,-3844,-4224,-3854,-4240,-3881,-4286,-3888,-4288,-3887,
     -4286,-3859,-4321,-3826,-4364,-3832,-4416,-3757,-4408,-3664,-4430,-3600,-4395,-3517,-4293,-3504,-4224,-3538,
     -4218,-3631,-4233,-3657,-4210,-3677,-4144,-3694,-4045,-3682,-3979,-3714,-3869,-3702,-3828,-3738),
    (-4037,-3728,-4190,-3720,-4213,-3698,-4270,-3704,-4271,-3703,-4289,-3575,-4325,-3568,-4352,-3594,-4362,-3710,
     -4341,-3783,-4222,-3808,-4124,-3796,-3974,-3818,-3922,-3810,-3894,-3784,-3892,-3762,-3915,-3740,-3982,-3748),
    (-4278,4352,-4322,4350,-4418,4451,-4414,4488,-4369,4536,-4290,4526,-4240,4470,-4234,4401),
    (-4274,4106,-4356,4116,-4416,4183,-4397,4244,-4368,4268,-4287,4282,-4248,4248,-4242,4155),
    (-4305,-1104,-4301,-1103,-4288,-1125,-4193,-1141,-4192,-1141,-4195,-1171,-4195,-1172,-4304,-1170,-4317,-1191,
     -4308,-1200,-4173,-1200,-4131,-1238,-4132,-1242,-4381,-1250,-4399,-1237,-4399,-1235,-4323,-1178),
    (-4095,-2274,-4121,-2430,-4125,-2431,-4178,-2369,-4170,-2268,-4179,-2260,-4205,-2262,-4278,-2319,-4377,-2342,
     -4395,-2327,-4395,-2326,-4376,-2297,-4276,-2261,-4204,-2192,-4202,-2158,-4225,-2138,-4309,-2146,-4310,-2144,
     -4307,-2125,-4209,-2091,-4196,-2069,-4274,-2066,-4289,-2037,-4288,-2035,-4006,-1994,-3991,-2023,-3992,-2025,
     -4129,-2064,-4084,-2117,-4041,-2125,-4041,-2131,-4084,-2136,-4113,-2173,-4011,-2263,-4011,-2265,-4029,-2283,
     -4030,-2283,-4057,-2260,-4082,-2262),
    (-4257,-3062,-4049,-3040,-4007,-3062,-4008,-3067,-4302,-3100,-4327,-3090,-4343,-3104,-4388,-3095,-4389,-3093,
     -4370,-3060,-4271,-3050),
    (-4003,1881,-4102,1898,-4193,1894,-4305,1852,-4306,1852,-4342,1911,-4336,1986,-4319,2000,-4027,2016,
     -3973,1993,-3950,1957,-3940,1899,-3974,1836,-3976,1835,-3989,1846,-4015,1834,-4226,1822,-4271,1831,
     -4270,1837,-4016,1852),
    (-4035,1922,-4024,1932,-4022,1964,-4056,1982,-4096,1968,-4160,1976,-4279,1947,-4280,1930,-4259,1910),
    (-3981,-2886,-3997,-2925,-4030,-2930,-4032,-2929,-4028,-2888,-4051,-2868,-4187,-2882,-4242,-2901,-4304,-2986,
     -4337,-2988,-4338,-2986,-4311,-2836,-4310,-2836,-4188,-2862,-4120,-2854,-4088,-2801,-4029,-2782,-3966,-2864,
     -3747,-2854,-3747,-2855,-3736,-2921,-3756,-2965,-3761,-2964,-3771,-2926,-3835,-2884),
    (-3630,-6442,-3602,-6484,-3638,-6560,-3837,-6519,-3860,-6470,-3931,-6466,-3932,-6465,-3930,-6436,-3954,-6414,
     -4026,-6412,-4027,-6407,-3952,-6354,-3950,-6330,-4000,-6300,-4054,-6320,-4046,-6399,-4143,-6525,-4144,-6525,
     -4183,-6490,-4299,-6492,-4301,-6489,-4283,-6455,-4180,-6427,-4092,-6347,-4101,-6314,-4230,-6332,-4257,-6291,
     -4255,-6288,-4141,-6284,-4038,-6256,-3984,-6276,-3856,-6258,-3727,-6296,-3728,-6301,-3829,-6315,-3847,-6359,
     -3876,-6363,-3890,-6388,-3842,-6460),
    (-4280,-5521,-4104,-5482,-3872,-5546,-3788,-5534,-3619,-5553,-3618,-5553,-3612,-5651,-3614,-5652,-3848,-5590,
     -3919,-5600,-3971,-5566,-4223,-5574,-4268,-5609,-4271,-5608,-4280,-5522),
    (-4110,-7973,-4205,-8058,-4265,-8054,-4266,-8053,-4264,-8020,-4218,-7997,-4156,-7919,-4158,-7749,-4036,-7716,
     -3996,-7722,-3948,-7646,-3820,-7681,-3753,-7740,-3710,-7732,-3670,-7813,-3674,-7858,-3708,-7881,-3711,-7880,
     -3733,-7798,-3757,-7776,-3798,-7795,-3842,-7844,-3846,-7868,-3822,-7876,-3791,-7857,-3789,-7858,-3776,-7904,
     -3777,-7905,-3812,-7910,-3824,-7884,-3865,-7890,-3947,-7834,-4006,-7829,-4007,-7825,-3960,-7789,-3971,-7754,
     -4066,-7756,-4094,-7786,-4104,-7910,-4022,-7984,-4026,-7989,-4071,-7966),
    (-4079,2444,-4214,2450,-4264,2496,-4257,2571,-4176,2586,-4082,2580,-4056,2555),
    (-4177,2544,-4201,2523,-4168,2482,-4134,2484,-4109,2507,-4128,2546),
    (-3794,-3141,-3793,-3144,-3827,-3188,-3847,-3268,-4110,-3272,-4249,-3247,-4250,-3247,-4246,-3191,-4212,-3134,
     -3908,-3126),
    (-3862,-3200,-3860,-3178,-3897,-3158,-4140,-3160,-4168,-3199,-4159,-3232,-3998,-3238,-3890,-3226),
    (-3979,-5306,-3839,-5300,-3783,-5336,-3772,-5378,-3773,-5380,-3942,-5362,-4012,-5372,-4208,-5315,-4208,-5314,
     -4203,-5269,-4203,-5268,-4019,-5284),
    (-4096,3235,-4181,3326,-4181,3327,-4163,3342,-4098,3319,-4012,3267,-3900,3226,-3861,3250,-3831,3252,
     -3830,3251,-3830,3234,-3872,3210,-3872,3187,-3873,3186,-3981,3192),
    (-3893,-2984,-3892,-2986,-3895,-3003,-3895,-3004,-4175,-3008,-4176,-3006,-4173,-2989,-4003,-2958,-3963,-2992),
    (-3825,-6234,-4004,-6192,-4106,-6206,-4171,-6087,-4108,-6036,-4034,-6026,-3952,-6054,-3884,-6044,-3836,-5997,
     -3832,-5999,-3834,-6027,-3784,-6087,-3792,-6200),
    (-3881,-6157,-3907,-6133,-3906,-6130,-3851,-6109,-3885,-6080,-3941,-6088,-3982,-6066,-4064,-6091,-4066,-6114,
     -4043,-6134,-4012,-6130,-4011,-6131,-4001,-6184,-3894,-6182),
    (-4079,-6954,-4151,-6950,-4152,-6949,-4152,-6929,-4073,-6904,-4034,-6954,-3962,-6956,-3961,-6962,-4010,-6984),
    (-3837,-7934,-3829,-8014,-3756,-7949,-3738,-7962,-3740,-7996,-3786,-8043,-3775,-8065,-3652,-8086,-3564,-8072,
     -3563,-8073,-3552,-8132,-3553,-8133,-3656,-8150,-3811,-8106,-4022,-8098,-4107,-8111,-4124,-8159,-4129,-8158,
     -4140,-8085,-4122,-8064,-4051,-8066,-4023,-8049,-3970,-7941,-3967,-7941,-3926,-7995,-3943,-8037,-3905,-8044,
     -3878,-8012,-3874,-7956,-3839,-7933),
    (-3918,2582,-3927,2614,-3950,2634,-4094,2640,-4130,2699,-4136,2782,-4105,2796,-3908,2804,-3872,2735,
     -3876,2677,-3854,2643,-3862,2529,-3850,2517,-3891,2350,-3911,2350,-3912,2351,-3914,2467,-3938,2501),
    (-4096,2699,-4087,2669,-4026,2662,-3938,2688,-3958,2714,-4071,2720),
    (-3768,-1320,-3830,-1314,-3876,-1401,-3878,-1601,-3896,-1630,-3982,-1623,-3983,-1621,-3936,-1553,-3932,-1505,
     -3968,-1446,-3936,-1391,-3916,-1306,-3927,-1298,-4102,-1326,-4133,-1314,-4133,-1310,-4073,-1278,-3966,-1268,
     -3953,-1256,-3934,-1194,-3958,-1149,-3954,-1096,-3937,-1080,-3893,-1089,-3868,-1139,-3878,-1250,-3843,-1282,
     -3695,-1268,-3640,-1290,-3639,-1292,-3686,-1362,-3783,-1370,-3801,-1357,-3800,-1354,-3759,-1338),
    (-3900,978,-3887,949,-3889,946,-4019,950,-4040,872,-4006,852,-3950,868,-3751,856,-3750,854,
     -3768,780,-3757,744,-3761,741,-3803,764,-3813,811,-4018,832,-4046,785,-4040,687,-4043,685,
     -4099,709,-4108,771,-4094,786,-4080,950,-4116,1152,-4115,1154,-4071,1156,-4010,1101,-3960,1080,
     -3865,1098,-3849,1085,-3868,1042,-3974,1060,-4025,1045,-4028,1013,-3994,972),
    (-3945,-4178,-3943,-4181,-3962,-4213,-3990,-4218,-4021,-4248,-4093,-4244,-4094,-4243,-4092,-4209),
    (-4067,3885,-4065,3887,-4025,3864,-3972,3878,-3971,3877,-3963,3821,-3912,3811,-3918,3728,-3935,3714,
     -3963,3725,-3983,3790,-4007,3790,-4072,3834),
    (-3929,368,-3845,362,-3766,318,-3791,180,-3838,137,-3893,172,-3893,174,-3820,253,-3828,272,
     -4043,268,-4044,270,-4041,287,-4040,288,-3973,280,-3947,304),
    (-3963,4062,-3947,4107,-3983,4117,-3995,4143,-3994,4145,-3922,4171,-3921,4169,-3914,4087,-3930,4060,
     -3961,4060),
    (-3479,-7440,-3550,-7408,-3556,-7295,-3540,-7253,-3549,-7244,-3664,-7276,-3804,-7256,-3890,-7270,-3947,-7249,
     -3986,-7185,-3980,-7097,-3903,-7070,-3889,-7082,-3776,-7064,-3679,-7092,-3424,-7094,-3360,-7181,-3289,-7197,
     -3289,-7203,-3348,-7213,-3376,-7244,-3405,-7429),
    (-3457,-7134,-3528,-7144,-3778,-7114,-3876,-7130,-3906,-7160,-3908,-7184,-3857,-7216,-3700,-7192,-3604,-7218,
     -3531,-7206,-3502,-7232,-3514,-7384,-3450,-7386,-3420,-7357,-3434,-7156),
    (-3877,-2384,-3822,-2344,-3820,-1965,-3818,-1964,-3760,-1972,-3733,-1997,-3733,-1998,-3750,-2025,-3742,-2112,
     -3762,-2188,-3740,-2262,-3750,-2392,-3811,-2450,-3976,-2401,-3977,-2399,-3958,-2368),
    (-3884,4627,-3973,4705,-3972,4709,-3928,4722,-3902,4711,-3866,4667,-3866,4642),
    (-3825,-570,-3723,-661,-3724,-664,-3756,-680,-3821,-648,-3862,-652,-3962,-535,-3960,-507,-3914,-490,
     -3874,-499),
    (-3947,-2063,-3904,-2088,-3902,-2243,-3903,-2243,-3934,-2248,-3948,-2221,-3950,-2065),
    (-3696,-3097,-3697,-3098,-3949,-3073,-3949,-3067,-3737,-3044,-3694,-3066),
    (-3863,-4545,-3866,-4544,-3917,-4439,-3916,-4437,-3814,-4412,-3770,-4434,-3779,-4533,-3779,-4534,-3848,-4528),
    (-3798,-4594,-3758,-4645,-3764,-4713,-3809,-4783,-3745,-4841,-3745,-4842,-3795,-4905,-3798,-4904,-3860,-4777,
     -3854,-4711,-3906,-4663,-3902,-4620,-3869,-4588),
    (-3591,-5693,-3589,-5694,-3544,-5868,-3546,-5871,-3580,-5859,-3580,-5858,-3576,-5817,-3628,-5757,-3624,-5714),
    (-3076,5498,-3025,5531,-3033,5547,-3131,5589,-3143,5615,-3141,5618,-3099,5618,-3053,5576,-3018,5576,
     -2979,5657,-3009,5686,-3135,5684,-3136,5685,-3134,5712,-3119,5724,-2991,5726,-2942,5694,-2948,5615,
     -2989,5541,-2899,5482,-2812,5472,-2786,5449,-2803,5400,-2804,5400,-2942,5441,-2999,5482,-3023,5482,
     -3101,5416,-3177,5416,-3216,5393,-3265,5436,-3427,5412,-3480,5390,-3518,5401,-3533,5424,-3533,5425,
     -3516,5440,-3314,5464,-3252,5516,-3269,5532,-3367,5532,-3408,5497,-3410,5498,-3434,5544,-3416,5609,
     -3460,5670,-3485,5670,-3486,5671,-3484,5692,-3532,5724,-3530,5761,-3529,5762,-3238,5776,-3196,5765,
     -3196,5764,-3199,5739,-3236,5727,-3236,5571,-3206,5519,-3142,5509,-3141,5505,-3208,5460,-3199,5434,
     -3116,5446,-3078,5476),
    (-3263,5630,-3359,5628,-3396,5608,-3398,5579,-3378,5560,-3268,5562,-3258,5571),
    (-3286,5678,-3284,5717,-3304,5736,-3389,5734,-3412,5716,-3405,5676,-3371,5646,-3335,5648),
    (-3479,4496,-3514,4707,-3498,4734,-3433,4734,-3396,4756,-3400,4863,-3385,4878,-3343,4867,-3325,4790,
     -3228,4716,-3212,4594,-3232,4506,-3224,4448,-3240,4435,-3253,4446,-3457,4452,-3458,4453,-3456,4476),
    (-3260,4568,-3281,4588,-3430,4584,-3440,4575,-3434,4512,-3389,4472,-3254,4497),
    (-3328,4628,-3279,4618,-3268,4627,-3283,4730,-3343,4728,-3433,4695,-3448,4633,-3429,4614),
    (-3174,3650,-3236,3672,-3328,3646,-3378,3654,-3432,3642,-3433,3642,-3444,3682,-3443,3683,-3351,3698,
     -3270,3734,-3195,3702,-2993,3710,-2932,3690,-2779,3706,-2739,3671,-2739,3668,-2783,3642,-2872,3640,
     -2996,3668),
    (-2858,3941,-2927,3926,-2939,3936,-3280,3926,-3424,3898,-3426,3900,-3407,3974,-3316,3976,-3307,3984,
     -3341,4015,-3324,4045,-3321,4045,-3274,3978,-3022,3976,-3011,3964,-2923,3978,-2857,3946),
    (-3250,2877,-3234,2921,-3243,2928,-3267,2928,-3321,2892,-3364,2901,-3362,2930,-3279,2990,-3265,3021,
     -3273,3030,-3364,3026,-3391,3062,-3389,3066,-3261,3072,-3244,3123,-3253,3132,-3345,3128,-3346,3129,
     -3343,3157,-3169,3210,-3141,3187,-3141,3186,-3198,3124,-3200,3094,-3178,3073,-3144,3065,-3143,3060,
     -3192,3034,-3194,3016,-3145,2971,-3145,2969,-3186,2932,-3188,2751,-3191,2749,-3244,2784),
    (-3359,3805,-3328,3832,-3236,3846,-3044,3842,-3034,3830,-2895,3846,-2879,3833,-2879,3830,-2923,3804,
     -3289,3802,-3316,3790,-3358,3801),
    (-3192,2212,-3218,2168,-3208,2146,-3223,2119,-3307,2056,-3350,2067,-3350,2068,-3348,2096,-3268,2134,
     -3266,2154,-3291,2178,-3290,2182,-3262,2182,-3234,2217,-3153,2234,-3093,2180,-3072,2190,-3083,2224,
     -3080,2227,-3024,2204,-3045,2095,-3045,2094,-3179,2098,-3180,2099,-3180,2117,-3179,2118,-3087,2110,
     -3062,2134,-3060,2153,-3069,2162,-3163,2156,-3165,2159,-3149,2195,-3169,2214),
    (-3348,1945,-3260,2011,-3232,1985,-3236,1946,-3308,1896,-3335,1907),
    (-3024,1400,-3135,1418,-3146,1406,-3152,1328,-3140,1318,-3148,1208,-3206,1145,-3289,1126,-3304,1141,
     -3302,1168,-3204,1256,-3202,1453,-3170,1516,-3053,1512,-3016,1525,-3002,1547,-3012,1582,-3011,1583,
     -2983,1586,-2883,1522,-2769,1516,-2716,1495,-2716,1477,-2717,1476,-2821,1482,-2831,1473,-2800,1423,
     -2761,1436,-2733,1411,-2734,1407,-2790,1392,-2815,1402,-2870,1340,-2991,1332,-3001,1380),
    (-2980,1395,-2971,1364,-2883,1370,-2872,1379,-2883,1410,-2955,1416),
    (-2913,1500,-3001,1494,-3012,1485,-3003,1455,-2944,1426,-2880,1451,-2878,1482),
    (-3022,1474,-3029,1482,-3118,1476,-3141,1447,-3059,1442),
    (-3280,2302,-3281,2305,-3183,2382,-3155,2382,-3139,2369,-3139,2367,-3194,2319,-3185,2290,-3099,2294,
     -3074,2315,-3086,2349,-3086,2350,-3053,2365,-3052,2364,-3017,2281,-3019,2279,-3191,2258),
    (-3227,-1183,-3226,-1180,-3060,-1115,-2974,-1031,-2971,-1032,-2961,-1082,-2935,-1108,-2936,-1112,-2978,-1114,
     -3076,-1210,-3185,-1218),
    (-2852,-3146,-2897,-3150,-2898,-3148,-2872,-2967,-2906,-2924,-2957,-2928,-3165,-3028,-3224,-3019,-3225,-3015,
     -3149,-2954,-3109,-2950,-2958,-2871,-2887,-2802,-2856,-2736,-2878,-2706,-2995,-2706,-3010,-2720,-3135,-2732,
     -3137,-2729,-3120,-2699,-2954,-2668,-2822,-2680,-2581,-2654,-2564,-2666,-2569,-2709,-2569,-2710,-2782,-2720,
     -2809,-2748,-2830,-2847,-2816,-2858,-2834,-3115),
    (-2627,-166,-2858,-136,-3204,-174,-3216,-148,-3186,-106,-2999,-92,-2987,-102,-2830,-90,-2766,-110,
     -2711,-92,-2698,-104,-2490,-100,-2478,-127,-2534,-181,-2576,-198),
    (-2653,-3612,-2651,-3616,-2684,-3650,-2871,-3658,-2887,-3697,-2967,-3731,-2935,-3760,-2732,-3736,-2708,-3745,
     -2693,-3707,-2622,-3684,-2592,-3696,-2614,-3828,-2600,-3839,-2619,-3896,-2648,-3928,-2851,-3926,-2906,-3944,
     -3043,-3921,-3056,-3880,-3032,-3750,-3044,-3724,-3028,-3694,-2973,-3689,-2959,-3652,-3087,-3592,-3182,-3577,
     -3183,-3572,-3109,-3536,-2909,-3552,-2882,-3524,-2880,-3485,-2879,-3485,-2835,-3480,-2771,-3536,-2689,-3514,
     -2677,-3526,-2516,-3506,-2473,-3515,-2462,-3543,-2478,-3562,-2626,-3552,-2708,-3574,-2800,-3560,-2934,-3576,
     -2961,-3613,-2901,-3654,-2875,-3650),
    (-2982,-3894,-2838,-3902,-2729,-3890,-2678,-3861,-2711,-3832,-2807,-3842,-2819,-3832,-2889,-3852,-2901,-3842,
     -2994,-3852,-3005,-3862),
    (-2988,-3797,-2977,-3830,-2712,-3798,-2699,-3787,-2708,-3766,-2960,-3772),
    (-3015,-4777,-3060,-4782,-3086,-4730,-3070,-4674,-3077,-4613,-3104,-4603,-3102,-4552,-3168,-4548,-3183,-4519,
     -3182,-4518,-3052,-4461,-2977,-4397,-2973,-4400,-3006,-4473,-3012,-4564,-2995,-4689,-2973,-4698,-2917,-4640,
     -2883,-4543,-2835,-4538,-2834,-4539,-2840,-4621,-2857,-4664,-2931,-4728,-2997,-4722),
    (-3118,4467,-3117,4468,-3087,4470,-3063,4448,-2954,4450,-2900,4525,-2914,4657,-2887,4720,-2943,4738,
     -3053,4746,-3106,4691,-3174,4667,-3177,4671,-3104,4793,-3100,4860,-3070,4874,-3017,4863,-3009,4809,
     -2864,4757,-2838,4736,-2844,4669,-2822,4637,-2844,4502,-2900,4435,-2965,4410,-3067,4418,-3118,4440),
    (-2572,-981,-2786,-1000,-2797,-1021,-2789,-1028,-2681,-1032,-2680,-1034,-2683,-1051,-2776,-1060,-2803,-1095,
     -2743,-1134,-2666,-1140,-2466,-1110,-2465,-1111,-2456,-1187,-2502,-1256,-2504,-1257,-2543,-1232,-2553,-1174,
     -2616,-1180,-2694,-1162,-2843,-1188,-2845,-1186,-2828,-1147,-2837,-1138,-2860,-1141,-2877,-1167,-2879,-1167,
     -2931,-1106,-2930,-1103,-2888,-1098,-2862,-1074,-2860,-1039,-2894,-998,-3144,-1032,-3174,-1020,-3175,-1017,
     -3115,-972,-3036,-964,-2944,-982,-2613,-952,-2571,-977),
    (-2832,2057,-2830,2055,-2834,2004,-2860,1979,-2852,1962,-2657,1984,-2656,1983,-2658,1943,-2742,1914,
     -2817,1934,-2983,1936,-3174,2008,-3175,2011,-3157,2026,-3068,1996,-3017,2000,-2955,1968,-2907,1972,
     -2877,2041),
    (-2910,-7723,-2954,-7685,-2918,-7569,-2941,-7548,-2981,-7556,-3083,-7612,-3141,-7622,-3171,-7595,-3171,-7593,
     -3124,-7556,-3082,-7549,-2937,-7419,-2946,-7398,-3073,-7404,-3074,-7403,-3074,-7383,-3003,-7358,-3013,-7325,
     -3054,-7317,-3055,-7314,-3022,-7278,-2836,-7250,-2835,-7251,-2824,-7322,-2825,-7323,-2882,-7333,-2909,-7362,
     -2888,-7395,-2816,-7413,-2816,-7414,-2837,-7488,-2896,-7553,-2890,-7703,-2909,-7723),
    (-2750,-5940,-2695,-5972,-2695,-5976,-2801,-6035,-2802,-6034,-2828,-5966,-2794,-5869,-2830,-5824,-2869,-5828,
     -2999,-5928,-3155,-5936,-3157,-5932,-3108,-5883,-3010,-5855,-2938,-5791,-2882,-5771,-2824,-5697,-2822,-5659,
     -2843,-5638,-2992,-5646,-3007,-5663,-3063,-5630,-3093,-5632,-3094,-5631,-3092,-5599,-3090,-5598,-3047,-5606,
     -3034,-5590,-2936,-5578,-2828,-5602,-2734,-5602,-2720,-5586,-2525,-5600,-2523,-5602,-2542,-5650,-2705,-5634,
     -2758,-5666),
    (-2886,-6517,-2942,-6564,-2948,-6674,-3023,-6752,-3043,-6836,-3075,-6871,-3078,-6870,-3092,-6843,-3080,-6462,
     -3149,-6430,-3148,-6424,-2977,-6414,-2911,-6472,-2798,-6428,-2768,-6440,-2767,-6441,-2814,-6517,-2822,-6858,
     -2841,-6876,-2872,-6865,-2862,-6713,-2886,-6649,-2878,-6525),
    (-3007,-6648,-2980,-6619,-3002,-6530,-2972,-6459,-3019,-6456,-3032,-6468,-3038,-6576,-3031,-6639),
    (-3144,-4386,-3142,-4355,-3141,-4355,-3085,-4346,-2957,-4291,-2954,-4293,-2956,-4338,-3016,-4385,-3102,-4410),
    (-2997,3036,-2939,3062,-2914,3040,-2788,3036,-2762,3012,-2764,2975,-2793,2938,-2794,2930,-2796,2893,
     -2797,2892,-2913,2898,-2921,2889,-2900,2857,-2906,2780,-2871,2760,-2744,2778,-2668,2770,-2617,2712,
     -2620,2707,-2672,2728,-2710,2714,-2773,2734,-2875,2730,-2887,2740,-3117,2730,-3133,2743,-3133,2745,
     -3115,2760,-2950,2768,-2926,2789,-2935,2817,-2984,2804,-3036,2826,-3036,2843,-3035,2844,-2957,2848,
     -2932,2869,-2940,2895,-2978,2884,-3032,2893,-3033,2897,-3016,2912,-2924,2928,-2837,2910,-2803,2931,
     -2811,2949,-2859,2968,-3033,2972,-3063,2959,-3065,2960,-3074,3010,-3074,3011,-3031,3024,-3006,2992,
     -2960,2994,-2947,3021,-2996,3031),
    (-2600,1113,-2601,1112,-2747,1114,-2859,1178,-2881,1176,-3017,1086,-3125,1090,-3126,1092,-3123,1109,
     -3030,1128,-2964,1176,-2964,1196,-2986,1217,-3026,1227,-3027,1230,-2999,1264,-3034,1273,-3035,1276,
     -3019,1292,-2915,1286,-2901,1300,-2847,1279,-2838,1220,-2792,1177,-2718,1160,-2639,1164,-2600,1142),
    (-2893,1242,-2883,1251,-2892,1268,-2979,1274,-2988,1265,-2979,1236),
    (-3009,3093,-3009,3087,-3121,3070,-3123,3075,-3077,3102),
    (-3117,4640,-3114,4645,-3023,4613,-3012,4574,-3014,4572,-3068,4583),
    (-3064,-761,-2913,-736,-2901,-746,-2676,-740,-2662,-755,-2694,-843,-2701,-919,-2702,-920,-2742,-912,
     -3049,-938,-3050,-937,-3042,-836,-3064,-762),
    (-2753,-852,-2828,-846,-2986,-860,-2996,-868,-2951,-910,-2756,-892,-2744,-881),
    (-2778,-820,-2753,-797,-2761,-779,-2810,-772,-3006,-788,-3018,-800,-3020,-820,-2999,-840),
    (-3035,3152,-3051,3165,-3050,3168,-2931,3210,-2837,3212,-2835,3209,-2854,3170),
    (-2667,3080,-2668,3076,-2737,3074,-2799,3094,-2979,3086,-2981,3089,-2962,3130,-2810,3112,-2707,3118),
    (-2701,2088,-2883,2090,-2933,2136,-2956,2182,-2938,2251,-2972,2307,-2970,2357,-2968,2358,-2924,2347,
     -2924,2346,-2940,2299,-2907,2270,-2764,2264,-2763,2259,-2807,2232,-2907,2238,-2924,2172,-2915,2140,
     -2881,2110,-2700,2132,-2698,2131,-2700,2089),
    (-2616,-4413,-2653,-4406,-2706,-4450,-2710,-4499,-2674,-4544,-2606,-4534,-2579,-4575,-2581,-4578,-2650,-4574,
     -2690,-4616,-2694,-4666,-2671,-4686,-2591,-4688,-2551,-4710,-2433,-4695,-2418,-4657,-2445,-4634,-2443,-4630,
     -2371,-4634,-2370,-4635,-2370,-4666,-2472,-4760,-2611,-4764,-2756,-4703,-2784,-4680,-2782,-4650,-2754,-4621,
     -2760,-4506,-2743,-4452,-2816,-4412,-2902,-4451,-2905,-4448,-2855,-4334,-2825,-4302,-2767,-4309,-2765,-4311,
     -2797,-4378,-2723,-4419,-2668,-4349,-2666,-4309,-2604,-4287,-2602,-4289,-2608,-4368,-2531,-4424,-2517,-4451,
     -2519,-4453,-2565,-4458),
    (-2760,2326,-2880,2320,-2895,2347,-2894,2349,-2811,2376,-2759,2330),
    (-2223,-2204,-2183,-2188,-2165,-2203,-2166,-2207,-2304,-2234,-2386,-2215,-2383,-2185,-2302,-2176,-2276,-2151,
     -2296,-2054,-2274,-1917,-2297,-1898,-2768,-1920,-2810,-1983,-2801,-2014,-2700,-2016,-2686,-2002,-2592,-1994,
     -2514,-2010,-2419,-2002,-2354,-2046,-2358,-2114,-2390,-2143,-2415,-2120,-2442,-2124,-2443,-2123,-2453,-2050,
     -2541,-2046,-2596,-2064,-2674,-2048,-2833,-2050,-2861,-2026,-2882,-1939,-2836,-1882,-2754,-1874,-2664,-1890,
     -2544,-1866,-2440,-1880,-2346,-1858,-2292,-1866,-2228,-1925,-2248,-2026,-2226,-2110,-2244,-2185),
    (-2812,754,-2718,737,-2682,689,-2676,568,-2758,504,-2761,465,-2767,465,-2776,541,-2720,617,
     -2718,637,-2819,653,-2820,653,-2814,753),
    (-2766,-7389,-2510,-7348,-2509,-7348,-2476,-7484,-2511,-7589,-2595,-7604,-2668,-7642,-2698,-7618,-2698,-7590,
     -2761,-7532,-2782,-7407),
    (-2581,-7538,-2540,-7507,-2561,-7416,-2585,-7396,-2666,-7408,-2695,-7438,-2712,-7507,-2688,-7528),
    (-2759,-6818,-2758,-6815,-2646,-6797,-2618,-6768,-2592,-6563,-2627,-6532,-2769,-6552,-2771,-6549,-2752,-6517,
     -2613,-6495,-2598,-6456,-2623,-6391,-2622,-6390,-2561,-6365,-2559,-6367,-2550,-6474,-2515,-6508,-2430,-6496,
     -2429,-6496,-2418,-6540,-2531,-6585,-2560,-6641,-2556,-6774,-2573,-6834,-2635,-6913,-2718,-6869),
    (-2689,3890,-2756,3912,-2757,3916,-2688,3952,-2658,3940,-2660,3914),
    (-2523,-3033,-2567,-3050,-2618,-2992,-2671,-2985,-2695,-2925,-2733,-2902,-2744,-2849,-2727,-2831,-2504,-2950),
    (-2633,-5112,-2538,-5141,-2498,-5204,-2531,-5264,-2605,-5342,-2663,-5335,-2664,-5334,-2662,-5316,-2590,-5240,
     -2588,-5219,-2695,-5207,-2696,-5207,-2694,-5162),
    (-2448,-5928,-2509,-5952,-2574,-5894,-2643,-5890,-2644,-5889,-2642,-5847,-2680,-5799,-2678,-5755,-2677,-5755,
     -2645,-5750,-2447,-5925),
    (-2678,-8168,-2676,-8123,-2644,-8086,-2584,-8092,-2531,-8140,-2518,-8182,-2536,-8267,-2523,-8279,-2523,-8280,
     -2587,-8350,-2618,-8339,-2614,-8254,-2640,-8230,-2638,-8202),
    (-1882,5622,-1885,5597,-1885,5596,-1982,5604,-2005,5576,-1962,5527,-1916,5517,-1831,5440,-1833,5435,
     -1945,5469,-2013,5507,-2078,5423,-2218,5366,-2280,5377,-2295,5403,-2294,5405,-2203,5428,-2092,5483,
     -2067,5504,-2052,5554,-2061,5582,-2215,5580,-2243,5567,-2246,5569,-2244,5607,-2191,5630,-2057,5622,
     -2048,5630,-2044,5681,-2086,5740,-2132,5731,-2171,5698,-2224,5709,-2225,5713,-2121,5789,-2082,5851,
     -2075,5920,-2070,5921,-2038,5841,-2042,5778,-1987,5750,-1863,5739,-1862,5738,-1865,5713,-1865,5712,
     -1989,5710,-1998,5702,-2002,5652,-1980,5634,-1883,5623),
    (-2156,4883,-2082,4895,-2076,5012,-2059,5024,-2008,5015,-1964,4940,-1916,4942,-1890,4907,-1894,4647,
     -1911,4600,-2099,4596,-2162,4617,-2158,4683,-2180,4715,-2198,4825),
    (-2083,4626,-1974,4640,-1937,4670,-1922,4743,-1929,4752,-1991,4738,-2004,4750,-2087,4748,-2110,4728,
     -2114,4656),
    (-1940,4829,-1960,4868,-2081,4856,-2103,4866,-2126,4846,-2132,4774,-2123,4766,-1942,4791),
    (-2049,4884,-2033,4877,-2011,4902,-2038,4910),
    (-1562,2216,-1689,2210,-1702,2222,-1926,2220,-1988,2206,-2128,2222,-2154,2246,-2160,2337,-2194,2415,
     -2186,2531,-2129,2546,-2117,2536,-2031,2540,-2004,2516,-1998,2416,-1953,2386,-1564,2394,-1540,2369,
     -1558,2266,-1548,2231),
    (-2042,2410,-2040,2455,-2060,2496,-2118,2483,-2120,2443,-2098,2397,-2104,2295,-2072,2256,-1625,2256,
     -1590,2278,-1588,2309,-1620,2350,-1892,2346,-1994,2365),
    (-1902,3942,-1930,3895,-1932,3852,-1912,3776,-1916,3707,-1919,3705,-1971,3727,-1982,3786,-1966,3839,
     -1997,3889,-2109,3832,-2176,3841,-2177,3846,-2058,3907,-1996,3961,-2005,3988,-2115,3986,-2116,3987,
     -2116,4015,-2001,4039,-1981,4183,-1981,4184,-1938,4184,-1926,4161,-1930,4084,-1921,4076,-1887,4087,
     -1858,4144,-1829,4144,-1827,4140,-1882,4073,-1872,4028,-1923,3995),
    (-2037,-4079,-2048,-4056,-2031,-4012,-1876,-3877,-1871,-3879,-1889,-3936,-1970,-3998,-1974,-4050,-2042,-4096,
     -2044,-4134,-2102,-4182,-2147,-4188,-2149,-4184,-2049,-4091),
    (-1649,2930,-1650,2932,-1634,3013,-1654,3031,-1754,3061,-1755,3065,-1736,3081,-1735,3081,-1724,3070,
     -1641,3072,-1628,3101,-1660,3142,-1695,3140,-1773,3091,-1774,3092,-1818,3202,-1851,3200,-1888,3178,
     -1890,3149,-1865,3114,-1894,3079,-1896,3047,-1874,3003,-1876,2957,-1907,2864,-1909,2863,-1938,2876,
     -1938,2898,-1972,2931,-1928,3068,-1936,3085,-2049,3036,-2085,3034,-2139,2997,-2143,3000,-2125,3063,
     -1998,3113,-1934,3169,-1943,3196,-2041,3192,-2057,3207,-2057,3209,-2040,3224,-1912,3240,-1851,3220,
     -1803,3222,-1739,3258,-1679,3260,-1666,3299,-1689,3334,-1688,3336,-1634,3362,-1594,3338,-1598,3284,
     -1576,3264,-1430,3258,-1416,3234,-1444,3187,-1436,3110,-1453,3041,-1479,3028,-1565,3034,-1576,3025,
     -1556,2949,-1598,2888,-1627,2888,-1629,2891,-1615,2925,-1623,2932),
    (-1563,3076,-1485,3089,-1525,3136,-1595,3123,-1596,3106),
    (-1501,3177,-1498,3218,-1519,3236,-1590,3234,-1613,3203,-1571,3164),
    (-1647,3162,-1624,3182,-1622,3202,-1622,3212,-1644,3232,-1739,3238,-1762,3219,-1753,3178,-1731,3158),
    (-2110,5968,-2109,5970,-2091,5970,-2073,5924,-2076,5921,-2099,5931),
    (-2108,3354,-1931,3338,-1881,3317,-1867,3280,-1869,3278,-2009,3294,-2109,3349),
    (-1991,-197,-1993,-199,-2037,-204,-2076,-167,-2059,-126,-2030,-124),
    (-1937,-1641,-1952,-1643,-1980,-1684,-2038,-1675,-2039,-1673,-2020,-1630,-1938,-1634),
    (-1704,-738,-1840,-736,-1841,-730,-1801,-715,-1788,-694,-1872,-667,-2009,-545,-2008,-542,-1950,-521,
     -1948,-523,-1950,-560,-1928,-580,-1724,-588,-1697,-614,-1698,-618,-1866,-620,-1876,-637,-1739,-663,
     -1729,-710,-1703,-734),
    (-1866,793,-1856,942,-1868,952,-1864,1037,-1852,1057,-1896,1064,-1988,1036,-2000,1062,-1985,1089,
     -1943,1116,-1893,1108,-1841,1146,-1749,1152,-1748,1151,-1748,1122,-1802,1084,-1808,978,-1822,966,
     -1786,702,-1787,701,-1830,696,-1880,768),
    (-1570,-935,-1504,-917,-1465,-878,-1450,-821,-1459,-812,-1610,-837,-1651,-901,-1745,-946,-1886,-946,
     -1913,-973,-1957,-950,-1956,-945,-1876,-925,-1850,-901,-1858,-817,-1842,-790,-1723,-792,-1650,-822,
     -1485,-772,-1495,-744,-1557,-750,-1585,-724,-1584,-721,-1441,-708,-1390,-668,-1388,-636,-1435,-608,
     -1547,-627,-1562,-667,-1567,-666,-1578,-600,-1577,-598,-1499,-604,-1486,-592,-1396,-584,-1385,-563,
     -1405,-546,-1637,-564,-1639,-560,-1610,-530,-1508,-522,-1496,-500,-1507,-477,-1505,-474,-1438,-480,
     -1391,-524,-1327,-518,-1286,-542,-1289,-559,-1352,-575,-1342,-633,-1370,-694,-1348,-752,-1361,-775,
     -1353,-784,-1251,-774,-1186,-808,-1185,-811,-1214,-838,-1214,-863,-1215,-864,-1258,-866,-1294,-821,
     -1393,-806,-1416,-832,-1420,-903,-1464,-958,-1531,-962,-1571,-940),
    (-1802,-830,-1827,-863,-1781,-904,-1731,-900,-1696,-875,-1742,-824),
    (-1890,141,-1888,178,-1939,224,-1938,228,-1757,228,-1727,243,-1726,242,-1714,215,-1728,200,
     -1856,190,-1867,169,-1835,152,-1730,172,-1728,171,-1731,141,-1731,140,-1889,140),
    (-1770,-1594,-1766,-1594,-1359,-1604,-1332,-1628,-1338,-1754,-1354,-1770,-1563,-1802,-1625,-1760,-1692,-1754,
     -1718,-1730,-1724,-1621,-1770,-1602,-1929,-1638,-1931,-1635,-1890,-1572,-1903,-1549,-1902,-1548,-1857,-1518,
     -1726,-1492,-1675,-1512,-1573,-1502,-1549,-1489,-1537,-1467,-1611,-1426,-1611,-1423,-1570,-1394,-1566,-1333,
     -1565,-1333,-1496,-1326,-1495,-1327,-1485,-1388,-1451,-1406,-1334,-1396,-1319,-1423,-1321,-1425,-1489,-1442,
     -1502,-1475,-1492,-1484,-1187,-1490,-1134,-1512,-1133,-1515,-1177,-1546,-1268,-1554,-1496,-1516,-1793,-1544,
     -1867,-1574,-1859,-1592,-1774,-1594),
    (-1382,-1695,-1403,-1639,-1514,-1614,-1616,-1624,-1668,-1676,-1670,-1710,-1649,-1730,-1406,-1718),
    (-1706,-79,-1736,-132,-1737,-133,-1789,-112,-1854,-118,-1904,-59,-1898,29,-1897,30,-1777,38,
     -1714,6),
    (-1736,-35,-1770,8,-1816,4,-1870,-57,-1859,-86,-1761,-90,-1738,-66),
    (-1516,-7792,-1475,-7757,-1496,-7726,-1585,-7755,-1576,-7790,-1592,-7847,-1565,-7886,-1566,-7888,-1629,-7927,
     -1632,-7925,-1626,-7829,-1679,-7823,-1680,-7823,-1680,-7803,-1623,-7781,-1609,-7744,-1698,-7746,-1724,-7775,
     -1714,-7855,-1730,-7872,-1736,-7998,-1808,-8078,-1810,-8107,-1811,-8108,-1899,-8108,-1901,-8105,-1868,-8055,
     -1840,-8050,-1799,-8002,-1768,-7929,-1772,-7739,-1740,-7705,-1710,-7698,-1630,-7726,-1550,-7714,-1492,-7661,
     -1438,-7710,-1400,-7716,-1316,-7688,-1220,-7701,-1219,-7705,-1288,-7746,-1292,-7827,-1321,-7872,-1298,-7904,
     -1242,-7911,-1241,-7916,-1330,-7944,-1355,-7936,-1409,-7984,-1437,-8041,-1403,-8072,-1364,-8066,-1294,-7987,
     -1262,-7980,-1259,-7982,-1290,-8057,-1267,-8078,-1174,-8062,-1142,-8071,-1144,-8104,-1175,-8124,-1310,-8106,
     -1378,-8118,-1542,-8046,-1542,-8027,-1541,-8026,-1472,-8030,-1430,-7969,-1440,-7917,-1368,-7836,-1364,-7756,
     -1400,-7738,-1467,-7761,-1485,-7848,-1488,-7849,-1518,-7822),
    (-1899,-3527,-1882,-3511,-1747,-3468,-1639,-3456,-1637,-3460,-1692,-3519,-1686,-3887,-1687,-3887,-1732,-3894,
     -1746,-3867,-1738,-3725,-1762,-3677,-1742,-3537,-1802,-3534,-1884,-3556),
    (-1767,-7127,-1767,-7126,-1726,-7081,-1789,-7080,-1790,-7078,-1787,-7059,-1703,-7044,-1636,-7007,-1555,-6918,
     -1600,-6902,-1762,-6914,-1820,-7018,-1822,-7019,-1840,-7004,-1832,-6863,-1831,-6863,-1801,-6858,-1747,-6890,
     -1614,-6869,-1586,-6838,-1529,-6830,-1476,-6888,-1333,-6892,-1248,-6866,-1247,-6866,-1234,-6922,-1251,-6969,
     -1297,-6991,-1300,-6989,-1296,-6934,-1319,-6912,-1344,-6915,-1385,-6974,-1390,-6988,-1391,-6989,-1389,-6989,
     -1418,-7085,-1394,-7104,-1124,-7131,-1123,-7134,-1154,-7170,-1319,-7182,-1479,-7082,-1479,-7080,-1395,-6987,
     -1415,-6955,-1485,-6993,-1511,-6968,-1547,-6975,-1564,-7041,-1500,-7111,-1506,-7236,-1564,-7287,-1637,-7314,
     -1667,-7287,-1666,-7284,-1594,-7259,-1553,-7212,-1536,-7159,-1546,-7151,-1685,-7226,-1836,-7236,-1865,-7196,
     -1864,-7193,-1817,-7184,-1779,-7206,-1711,-7194,-1575,-7133,-1560,-7094,-1607,-7025,-1712,-7079,-1675,-7126,
     -1676,-7129,-1749,-7142),
    (-1654,-2278,-1718,-2260,-1810,-2282,-1852,-2260,-1853,-2259,-1836,-2228,-1640,-2256,-1510,-2232,-1422,-2234,
     -1396,-2209,-1406,-2148,-1405,-2146,-1375,-2144,-1348,-2168,-1339,-2251,-1263,-2230,-1235,-2255,-1235,-2257,
     -1252,-2274,-1341,-2283,-1356,-2344,-1334,-2385,-1301,-2371,-1284,-2332,-1240,-2341,-1242,-2382,-1283,-2424,
     -1313,-2510,-1228,-2549,-1175,-2595,-1192,-2625,-1222,-2630,-1235,-2605,-1298,-2587,-1345,-2544,-1492,-2584,
     -1494,-2583,-1474,-2455,-1495,-2436,-1518,-2438,-1544,-2464,-1548,-2550,-1579,-2580,-1654,-2564,-1696,-2618,
     -1803,-2616,-1832,-2592,-1826,-2476,-1796,-2446,-1753,-2442,-1728,-2464,-1661,-2471,-1653,-2545,-1605,-2550,
     -1580,-2524,-1582,-2312,-1575,-2311,-1565,-2376,-1531,-2406,-1495,-2403,-1465,-2271,-1588,-2260),
    (-1449,-2558,-1426,-2556,-1385,-2504,-1370,-2443,-1395,-2421,-1395,-2419,-1380,-2404,-1376,-2309,-1410,-2266,
     -1431,-2268,-1460,-2354,-1438,-2427,-1466,-2456,-1470,-2538),
    (-1807,-2551,-1735,-2590,-1701,-2587,-1684,-2527,-1732,-2472,-1754,-2474),
    (-1849,3755,-1849,3756,-1767,3850,-1752,3925,-1722,3974,-1721,3975,-1692,3962,-1694,3928,-1675,3910,
     -1579,3912,-1568,3921,-1577,3949,-1677,3967,-1676,3974,-1562,3978,-1553,3995,-1583,4014,-1659,4010,
     -1660,4011,-1660,4029,-1659,4030,-1411,4026,-1395,4013,-1396,4009,-1543,3983,-1535,3967,-1486,3946,
     -1492,3825,-1469,3791,-1470,3789,-1496,3786,-1524,3763,-1584,3816,-1692,3824,-1728,3813,-1820,3731),
    (-1698,3878,-1709,3861,-1691,3842,-1558,3848,-1546,3875,-1567,3894,-1601,3892,-1615,3882),
    (-1602,-5346,-1624,-5327,-1677,-5370,-1722,-5443,-1788,-5453,-1804,-5481,-1834,-5486,-1848,-5457,-1736,-5373,
     -1611,-5253,-1620,-5234,-1795,-5258,-1811,-5242,-1810,-5240,-1725,-5200,-1632,-5202,-1575,-5141,-1573,-5141,
     -1534,-5188,-1507,-5184,-1505,-5189,-1548,-5222,-1552,-5285,-1525,-5322,-1568,-5369,-1564,-5511,-1594,-5557,
     -1624,-5562,-1625,-5561,-1636,-5467,-1606,-5409),
    (-1358,-4482,-1367,-4409,-1442,-4394,-1585,-4400,-1624,-4430,-1618,-4557,-1663,-4629,-1775,-4708,-1846,-4704,
     -1847,-4698,-1776,-4663,-1707,-4590,-1678,-4523,-1670,-4403,-1668,-4401,-1640,-4412,-1575,-4378,-1522,-4384,
     -1493,-4341,-1492,-4341,-1453,-4376,-1404,-4368,-1323,-4297,-1332,-4278,-1594,-4311,-1607,-4339,-1649,-4358,
     -1733,-4354,-1734,-4353,-1734,-4336,-1676,-4288,-1408,-4242,-1317,-4242,-1274,-4225,-1272,-4227,-1274,-4256,
     -1314,-4288,-1304,-4350,-1332,-4366,-1300,-4542,-1301,-4544,-1476,-4528,-1542,-4550,-1573,-4538,-1573,-4534,
     -1529,-4514,-1373,-4518),
    (-1682,4552,-1749,4550,-1750,4551,-1748,4586,-1772,4596,-1769,4621,-1584,4638,-1548,4670,-1528,4818,
     -1537,4858,-1558,4879,-1664,4896,-1721,4896,-1735,4863,-1802,4830,-1842,4841,-1843,4845,-1789,4890,
     -1773,4954,-1748,4976,-1746,5018,-1705,5054,-1665,5054,-1664,5053,-1668,4977,-1636,4926,-1517,4918,
     -1444,4876,-1443,4875,-1472,4819,-1454,4712,-1483,4646,-1561,4576,-1659,4574),
    (-1799,5720,-1579,5712,-1518,5669,-1517,5669,-1544,5623,-1540,5485,-1541,5484,-1775,5470,-1801,5492,
     -1830,5622,-1828,5666,-1802,5686,-1800,5719),
    (-1786,5600,-1778,5540,-1746,5510,-1665,5500,-1605,5532,-1590,5604,-1597,5654,-1619,5672,-1761,5670,
     -1771,5662),
    (-1735,292,-1817,288,-1828,340,-1826,342,-1747,323,-1733,295),
    (-1685,-2197,-1820,-2159,-1820,-2158,-1817,-2139,-1761,-2122,-1683,-2192),
    (-1639,4076,-1653,4066,-1767,4062,-1768,4063,-1766,4097,-1789,4130,-1788,4133,-1701,4147,-1685,4192,
     -1632,4194,-1610,4162,-1561,4164,-1536,4139,-1538,4106,-1540,4070,-1555,4058),
    (-1621,4111,-1614,4096,-1548,4109,-1554,4122),
    (-1696,4092,-1724,4117,-1757,4097,-1748,4082),
    (-1550,1742,-1592,1704,-1657,1700,-1681,1722,-1732,1720,-1768,1777,-1749,1873,-1645,1892,-1558,1826),
    (-1697,1769,-1679,1743,-1620,1766,-1629,1806,-1660,1802),
    (-1666,-1341,-1638,-1366,-1640,-1418,-1751,-1467,-1752,-1466,-1767,-1439,-1667,-1341),
    (-1480,919,-1478,957,-1437,1029,-1458,1046,-1505,1054,-1529,1032,-1547,936,-1550,935,-1578,960,
     -1576,994,-1609,1026,-1644,1022,-1655,1003,-1644,994,-1648,899,-1628,857,-1567,850,-1432,790,
     -1240,850,-1239,850,-1228,798,-1309,756,-1449,746,-1521,788,-1622,805,-1672,860,-1678,976,
     -1700,996,-1764,1005,-1765,1009,-1686,1062,-1682,1121,-1679,1123,-1651,1111,-1641,1054,-1608,1056,
     -1582,1101,-1590,1195,-1588,1197,-1533,1175,-1513,1086,-1402,1092,-1376,1057,-1380,984,-1477,917),
    (-1765,-6344,-1678,-6316,-1584,-6328,-1492,-6314,-1408,-6250,-1363,-6244,-1361,-6248,-1403,-6294,-1380,-6326,
     -1248,-6320,-1231,-6349,-1232,-6351,-1304,-6362,-1409,-6338,-1479,-6427,-1563,-6480,-1648,-6492,-1650,-6491,
     -1648,-6459,-1536,-6415,-1496,-6370,-1494,-6350,-1764,-6350),
    (-1759,4796,-1707,4796,-1680,4774,-1672,4705,-1674,4703,-1727,4725,-1761,4793),
    (-1648,1340,-1665,1278,-1696,1249,-1697,1249,-1735,1298,-1735,1299,-1679,1340,-1649,1342),
    (-1349,-6122,-1335,-6072,-1413,-6044,-1413,-6039,-1318,-6011,-1316,-5990,-1357,-5970,-1356,-5964,-1229,-5972,
     -1227,-5975,-1301,-6131,-1239,-6188,-1240,-6192,-1323,-6192,-1389,-6162,-1685,-6192,-1726,-6168,-1708,-6084,
     -1720,-6046,-1689,-5988,-1646,-5940,-1587,-5932,-1585,-5936,-1644,-6011,-1613,-6160,-1550,-6150,-1492,-6090,
     -1435,-6082,-1433,-6086,-1462,-6117,-1452,-6148,-1413,-6118),
    (-1465,-5070,-1597,-5114,-1723,-5130,-1724,-5128,-1721,-5109,-1449,-5034,-1343,-5127,-1344,-5131,-1444,-5144,
     -1446,-5143,-1442,-5090),
    (-1613,-8014,-1661,-8123,-1707,-8147,-1709,-8146,-1722,-8101,-1691,-8053,-1617,-8011),
    (-1667,2678,-1701,2721,-1698,2725,-1620,2682,-1624,2619,-1626,2618,-1667,2629,-1680,2654),
    (-1668,281,-1551,313,-1535,352,-1493,354,-1421,312,-1369,316,-1320,295,-1293,257,-1295,254,
     -1460,290,-1653,264,-1669,277),
    (-1232,44,-1231,43,-1222,-33,-1226,-35,-1252,-12,-1425,-2,-1448,-26,-1452,-83,-1480,-123,
     -1614,-146,-1616,-145,-1614,-116,-1584,-88,-1508,-82,-1485,-49,-1541,-10,-1632,-18,-1645,11,
     -1644,13,-1576,30,-1490,26,-1451,83,-1459,90,-1561,82,-1600,118,-1608,201,-1593,229,
     -1553,244,-1397,232,-1397,231,-1368,76,-1369,75,-1394,72,-1417,41,-1286,28),
    (-1454,208,-1551,212,-1562,203,-1553,162,-1514,164,-1513,158,-1565,142,-1555,113,-1458,98,
     -1388,114),
    (-1256,-3659,-1339,-3668,-1377,-3648,-1413,-3651,-1430,-3725,-1419,-3734,-1314,-3708,-1170,-3743,-1169,-3748,
     -1266,-3786,-1344,-3758,-1406,-3765,-1419,-3787,-1393,-3811,-1393,-3812,-1436,-3869,-1426,-3917,-1443,-3937,
     -1445,-3937,-1473,-3909,-1458,-3882,-1508,-3813,-1516,-3736,-1492,-3533,-1525,-3526,-1566,-3569,-1636,-3591,
     -1639,-3587,-1509,-3415,-1466,-3438,-1468,-3489,-1447,-3510,-1171,-3490,-1169,-3492,-1185,-3538,-1383,-3536,
     -1445,-3555,-1425,-3634,-1300,-3630,-1285,-3615,-1283,-3615,-1255,-3657),
    (-1622,-4724,-1587,-4587,-1528,-4578,-1526,-4579,-1528,-4610,-1584,-4670,-1586,-4708,-1619,-4727),
    (-1561,-4847,-1570,-4754,-1553,-4684,-1549,-4683,-1512,-4744,-1483,-4740,-1481,-4743,-1512,-4787,-1514,-4850,
     -1476,-4870,-1478,-4900,-1478,-4910,-1440,-4945,-1457,-5004,-1458,-5004,-1504,-4995,-1504,-4994,-1486,-4901,
     -1520,-4855),
    (-1179,-5507,-1166,-5550,-1167,-5551,-1252,-5562,-1280,-5522,-1250,-5465,-1258,-5359,-1191,-5337,-1177,-5313,
     -1187,-5304,-1263,-5302,-1399,-5374,-1470,-5369,-1471,-5364,-1414,-5343,-1357,-5294,-1291,-5298,-1228,-5266,
     -1236,-5165,-1260,-5129,-1241,-5032,-1238,-5031,-1196,-5066,-1194,-5274,-1131,-5302,-985,-5296,-983,-5299,
     -1014,-5346,-1106,-5320,-1170,-5341,-1174,-5432,-1216,-5478,-1218,-5499),
    (-1359,-3081,-1360,-3081,-1414,-3046,-1415,-3045,-1384,-2986,-1289,-2976,-1262,-3000,-1264,-3053,-1240,-3087,
     -1242,-3140,-1339,-3204,-1383,-3208,-1384,-3206,-1381,-3188,-1314,-3132,-1312,-3073,-1345,-3066),
    (-1170,-4547,-1174,-4627,-1217,-4687,-1273,-4720,-1329,-4728,-1371,-4703,-1370,-4699,-1274,-4675,-1247,-4646,
     -1232,-4569,-1245,-4543,-1243,-4540,-1171,-4547),
    (-1209,-6268,-1232,-6188,-1231,-6186,-1187,-6191,-1186,-6191,-1188,-6249,-1205,-6269),
    (-1151,-6710,-1178,-6686,-1172,-6562,-1113,-6497,-1110,-6498,-1096,-6526,-1126,-6599,-1128,-6664,-1102,-6686,
     -1104,-6716,-1133,-6748,-1135,-6759,-1140,-6759,-1135,-6761,-1151,-6819,-1208,-6828,-1225,-6797,-1224,-6795,
     -1168,-6786,-1141,-6759),
    (-1203,-5870,-1214,-5815,-1198,-5797,-1141,-5788,-1139,-5790,-1154,-5834,-1141,-5859,-1142,-5861,-1202,-5870),
    (-1179,-7235,-1177,-7233,-1145,-7228,-1116,-7252,-1120,-7334,-1044,-7403,-1120,-7585,-1125,-7584,-1134,-7443,
     -1105,-7437,-1093,-7413,-1156,-7356,-1154,-7301),
    (-1153,-8408,-1106,-8324,-1105,-8323,-1048,-8346,-1047,-8349,-1149,-8411),
    (-1150,-6417,-1150,-6373,-1104,-6298,-1038,-6300,-1022,-6285,-1019,-6286,-1006,-6341,-1066,-6432,-1149,-6417),
    (-1110,-5888,-1040,-5878,-1038,-5879,-1040,-5912,-1126,-5979,-1127,-5979,-1142,-5963,-1140,-5920),
    (-1050,-7790,-1051,-7791,-1135,-7746,-1135,-7742,-1064,-7717,-1035,-7683,-1032,-7684,-1018,-7712),
    (-838,1132,-968,1136,-993,1172,-992,1175,-861,1196,-859,1194,-873,1160,-837,1137),
    (-711,5508,-758,5529,-805,5594,-805,5595,-789,5608,-561,5622,-550,5612,-399,5614,-372,5591,
     -389,5522,-459,5518,-461,5522,-430,5560,-428,5576,-437,5584,-575,5582,-588,5571,-613,5592,
     -681,5592,-738,5550,-740,5535,-675,5516,-627,5548,-590,5548,-477,5523,-478,5517,-553,5510,
     -565,5484,-511,5456,-217,5460,-204,5425,-218,5410,-339,5408,-397,5428,-547,5426,-570,5406,
     -572,5344,-601,5329,-604,5331,-602,5396,-621,5414,-738,5412,-932,5368,-955,5426,-953,5428,
     -773,5440,-736,5462,-689,5442,-644,5442,-597,5501,-605,5508,-670,5508,-678,5508),
    (-908,47,-833,-8,-822,-70,-823,-71,-865,-76,-915,-42,-926,32),
    (-172,4826,-200,4803,-261,4780,-262,4780,-275,4801,-319,4820,-447,4850,-539,4900,-561,4900,
     -721,4790,-745,4790,-793,4756,-878,4744,-918,4755,-918,4781,-853,4806,-805,4806,-770,4839,
     -660,4883,-584,4970,-559,4972,-454,4888,-258,4852,-198,4864,-172,4852),
    (-822,-513,-807,-541,-808,-543,-863,-560,-917,-525,-916,-522,-872,-504),
    (-240,2188,-268,2162,-440,2152,-536,2170,-829,2166,-855,2188,-866,2236,-860,2335,-905,2425,
     -866,2460,-866,2485,-865,2486,-713,2492,-676,2457,-692,2367,-661,2328,-564,2356,-420,2330,
     -370,2342,-285,2336,-246,2314),
    (-822,2436,-822,2216,-801,2198,-569,2210,-557,2200,-318,2200,-296,2222,-294,2265,-314,2294,
     -703,2284,-703,2285,-733,2440,-813,2446),
    (-683,5666,-682,5672,-504,5674,-493,5692,-524,5728,-639,5728,-712,5673,-759,5704,-855,5682,
     -893,5717,-893,5719,-877,5732,-760,5734,-722,5786,-695,5786,-660,5756,-523,5748,-487,5778,
     -461,5780,-414,5747,-365,5737,-365,5731,-438,5720,-497,5670,-497,5669,-500,5667,-503,5664,
     -512,5656,-620,5644),
    (-711,3655,-684,3711,-678,3806,-686,3813,-833,3722,-862,3722,-887,3758,-886,3759,-833,3796,
     -785,3798,-676,3864,-685,3912,-829,3896,-831,3900,-789,3938,-693,3930,-684,3939,-702,4069,
     -673,4105,-647,4093,-634,4058,-650,3992,-628,3941,-632,3876,-597,3845,-598,3841,-646,3827,
     -640,3701,-680,3642,-681,3641,-710,3654),
    (-880,-6001,-879,-6001,-848,-5996,-846,-5997,-848,-6050,-825,-6072,-785,-6066,-743,-6103,-744,-6107,
     -804,-6116,-828,-6080,-853,-6084,-882,-6058),
    (-856,-7505,-853,-7503,-759,-7570,-704,-7547,-702,-7549,-704,-7583,-817,-7614,-846,-7590),
    (-855,2937,-815,2964,-765,2966,-631,3079,-638,3096,-785,3090,-787,3094,-758,3122,-573,3140,
     -560,3128,-552,3014,-578,2990,-601,2778,-604,2777,-642,2812,-650,2902,-636,2967,-643,2976,
     -816,2912,-855,2934),
    (-801,-6366,-855,-6317,-812,-6244,-825,-6218,-822,-6215,-777,-6237,-740,-6314,-757,-6345),
    (-764,-7129,-783,-7231,-828,-7238,-830,-7237,-824,-7113,-851,-7076,-834,-7056,-788,-7050,-786,-7051,
     -788,-7093),
    (-254,816,-569,910,-632,837,-709,808,-837,800,-839,805,-758,869,-696,885,-566,977,
     -563,976,-553,918,-458,926,-252,870,-166,888,-116,880,-89,855,-90,852,-143,824),
    (-602,-7571,-587,-7582,-479,-7552,-467,-7564,-346,-7544,-345,-7544,-333,-7583,-306,-7594,-305,-7596,
     -350,-7660,-417,-7658,-455,-7677,-484,-7721,-473,-7755,-437,-7773,-412,-7745,-412,-7716,-406,-7715,
     -393,-7754,-319,-7741,-306,-7716,-331,-7677,-330,-7675,-233,-7660,-166,-7719,-182,-7817,-147,-7848,
     -54,-7846,-25,-7886,-26,-7888,-57,-7908,-214,-7868,-412,-7874,-455,-7961,-595,-8027,-598,-8025,
     -596,-7980,-472,-7891,-483,-7858,-679,-7903,-692,-7943,-667,-7968,-668,-7971,-700,-7976,-724,-7926,
     -806,-7926,-833,-7884,-832,-7882,-778,-7846,-776,-7804,-772,-7803,-705,-7860,-560,-7837,-534,-7807,
     -544,-7687,-516,-7618,-604,-7620,-621,-7592,-603,-7571),
    (-242,-7799,-252,-7778,-408,-7792,-420,-7805,-409,-7839,-346,-7854,-282,-7845),
    (-772,-5273,-818,-5280,-819,-5280,-831,-5238,-827,-5235,-771,-5269),
    (-732,4566,-784,4554,-785,4555,-802,4685,-825,4719,-823,4722,-581,4716,-560,4628,-588,4560),
    (-613,4598,-603,4608,-590,4659,-621,4686,-714,4684,-725,4674,-738,4625,-718,4606),
    (-752,1821,-753,1823,-738,1860,-747,1889,-809,1922,-808,1927,-765,1940,-643,1831,-644,1827,
     -724,1812),
    (-682,-5888,-686,-5889,-751,-5832,-804,-5840,-806,-5838,-787,-5739,-690,-5697,-687,-5700,-729,-5799,
     -680,-5830),
    (-804,-826,-801,-797,-662,-773,-624,-723,-622,-688,-642,-625,-755,-656,-771,-643,-770,-640,
     -654,-593,-629,-568,-614,-511,-623,-504,-751,-514,-762,-474,-761,-473,-661,-464,-648,-418,
     -658,-382,-657,-381,-579,-374,-540,-409,-568,-497,-572,-564,-548,-587,-576,-687,-582,-781,
     -595,-809,-646,-836,-649,-861,-741,-870),
    (-735,-6898,-797,-6800,-779,-6780,-736,-6789,-738,-6831,-714,-6864,-687,-6860,-685,-6864,-726,-6900,
     -730,-6981,-732,-6982,-778,-6973,-776,-6942),
    (-613,-6415,-670,-6466,-740,-6476,-767,-6409,-766,-6408,-721,-6386,-695,-6422,-629,-6398,-613,-6413),
    (-281,946,-282,940,-459,952,-460,953,-458,1000,-503,1018,-765,1000,-766,1001,-766,1018,
     -711,1058,-685,1060,-649,1038,-194,1046,-181,1019,-182,1017,-259,1000,-295,1020,-415,1024,
     -437,1001,-418,962,-333,968),
    (-754,-2430,-751,-2412,-701,-2382,-712,-2348,-712,-2347,-621,-2325,-593,-2261,-563,-2243,-561,-2244,
     -538,-2345,-592,-2400,-594,-2474,-731,-2553,-733,-2552,-744,-2498,-677,-2465,-653,-2429,-661,-2422,
     -697,-2438,-753,-2431),
    (-634,-2359,-676,-2372,-659,-2401,-625,-2386),
    (-483,-1391,-483,-1392,-521,-1432,-488,-1462,-429,-1468,-406,-1442,-404,-1422,-428,-1399,-414,-1363,
     -436,-1344,-501,-1337,-502,-1336,-499,-1319,-421,-1310,-397,-1332,-296,-1310,-194,-1339,-196,-1393,
     -237,-1410,-329,-1406,-329,-1399,-252,-1390,-241,-1371,-274,-1340,-370,-1338,-382,-1350,-386,-1455,
     -353,-1507,-279,-1454,-249,-1450,-247,-1452,-262,-1491,-253,-1498,-164,-1502,-140,-1539,-144,-1639,
     -187,-1656,-202,-1644,-196,-1536,-217,-1516,-367,-1518,-392,-1532,-431,-1512,-542,-1522,-580,-1571,
     -582,-1619,-624,-1688,-704,-1682,-753,-1597,-752,-1596,-721,-1579,-720,-1580,-698,-1626,-650,-1622,
     -626,-1596,-622,-1511,-532,-1477,-532,-1447,-579,-1429,-592,-1402,-575,-1336,-574,-1336,-534,-1347),
    (-732,3215,-730,3253,-729,3254,-689,3256,-593,3215,-579,3189,-580,3188,-610,3174),
    (-726,-2121,-727,-2116,-672,-2097,-631,-2043,-580,-2064,-490,-2042,-462,-2054,-464,-2094,-491,-2122,
     -505,-2173,-599,-2182,-660,-2128),
    (-554,-2106,-565,-2137,-536,-2144,-513,-2111),
    (-255,-1236,-67,-1230,-40,-1242,-42,-1283,-44,-1284,-194,-1262,-280,-1270,-293,-1283,-333,-1262,
     -417,-1258,-455,-1274,-543,-1270,-556,-1284,-697,-1296,-713,-1283,-712,-1280,-645,-1248,-534,-1248,
     -494,-1189,-507,-1152,-505,-1150,-487,-1150,-475,-1198,-417,-1238,-344,-1232,-318,-1207,-291,-1202),
    (-691,-6540,-687,-6539,-598,-6678,-614,-6710,-616,-6711,-710,-6627),
    (-215,-4226,-252,-4206,-327,-4227,-340,-4289,-319,-4308,-216,-4296,-163,-4315,-150,-4341,-144,-4520,
     -184,-4552,-186,-4579,-295,-4606,-345,-4574,-408,-4570,-487,-4592,-540,-4558,-538,-4493,-562,-4459,
     -558,-4369,-571,-4357,-555,-4327,-515,-4308,-424,-4308,-400,-4282,-398,-4234,-419,-4214,-494,-4212,
     -508,-4226,-598,-4237,-626,-4280,-681,-4286,-708,-4262,-708,-4233,-679,-4189,-637,-4170,-534,-4182,
     -482,-4164,-404,-4180,-276,-4164,-225,-4182,-32,-4196,-5,-4234,-6,-4237,-74,-4246,-162,-4220),
    (-236,-4412,-212,-4385,-221,-4341,-320,-4328,-486,-4349,-512,-4388,-490,-4420,-338,-4424),
    (-367,-4518,-303,-4548,-242,-4540,-216,-4513,-216,-4478,-275,-4438,-427,-4444,-503,-4503,-482,-4532),
    (-301,-6978,-324,-6920,-358,-6948,-340,-7104,-355,-7149,-439,-7162,-521,-7120,-520,-7115,-438,-7101,
     -412,-7059,-408,-6968,-429,-6949,-629,-7059,-658,-7105,-660,-7105,-702,-7068,-700,-7023,-550,-6973,
     -522,-6928,-457,-6944,-418,-6899,-427,-6813,-540,-6804,-551,-6829,-526,-6850,-528,-6910,-532,-6911,
     -589,-6848,-561,-6816,-581,-6798,-635,-6806,-651,-6791,-651,-6789,-634,-6773,-580,-6762,-528,-6782,
     -436,-6767,-410,-6725,-422,-6674,-421,-6672,-363,-6676,-363,-6677,-353,-6769,-305,-6774,-253,-6726,
     -237,-6683,-169,-6646,-22,-6636,4,-6673,77,-6700,103,-6672,116,-6618,108,-6513,150,-6453,
     220,-6442,222,-6443,218,-6562,269,-6610,268,-6613,226,-6620,174,-6668,146,-6672,121,-6700,
     105,-6756,64,-6789,-5,-6814,-21,-6799,-21,-6798,8,-6766,10,-6715,-13,-6683,-105,-6724,
     -132,-6688,-180,-6696,-231,-6741,-221,-6761,-141,-6777,-141,-6782,-236,-6811,-224,-6873,-278,-6921,
     -269,-6956,-232,-6988,-101,-7008,-22,-7050,-37,-7099,-105,-7135,-148,-7195,-164,-7198,-166,-7196,
     -150,-7127),
    (-328,-6797,-368,-6855,-370,-6880,-336,-6911,-244,-6832,-244,-6810,-279,-6790),
    (-697,-5430,-681,-5383,-534,-5337,-467,-5264,-410,-5164,-409,-5163,-378,-5176,-377,-5177,-435,-5278,
     -532,-5395,-694,-5432),
    (-690,-6176,-656,-6025,-682,-6004,-680,-5931,-679,-5930,-647,-5928,-582,-5972,-581,-5973,-610,-6033,
     -614,-6108,-591,-6130,-471,-6071,-468,-6073,-470,-6118,-526,-6180,-593,-6176,-648,-6198),
    (-352,1164,-485,1156,-497,1166,-593,1160,-632,1133,-634,1134,-670,1216,-640,1290,-639,1291,
     -577,1260,-430,1270,-295,1255,-284,1183,-325,1099,-438,1078,-579,1093,-579,1100,-391,1102,
     -342,1115,-330,1136),
    (-352,1194,-352,1212,-372,1232,-432,1238,-590,1228,-600,1219,-591,1180,-363,1184),
    (-558,-3338,-610,-3405,-612,-3457,-613,-3458,-643,-3460,-660,-3448,-656,-3357,-626,-3315,-508,-3288,
     -420,-3314,-111,-3292,-111,-3293,-100,-3394,-115,-3450,-135,-3450,-157,-3364,-205,-3334,-370,-3354),
    (-654,4809,-506,4824,-443,4802,-444,4797,-640,4782,-655,4807),
    (-325,-5032,-400,-5042,-452,-5111,-454,-5165,-456,-5166,-497,-5158,-547,-5202,-509,-5248,-510,-5251,
     -580,-5260,-636,-5240,-637,-5237,-513,-5127,-459,-5059,-469,-5052,-584,-5068,-614,-5057,-614,-5025,
     -613,-5025,-336,-4988,-166,-5002,-151,-5033,-152,-5035,-232,-5046,-284,-5089,-272,-5124,-285,-5163,
     -253,-5168,-186,-5134,-156,-5146,-158,-5176,-227,-5212,-277,-5219,-290,-5270,-281,-5329,-182,-5366,
     -50,-5334,-36,-5362,-144,-5495,-144,-5504,-144,-5508,-144,-5511,-145,-5512,-146,-5519,-119,-5541,
     -120,-5545,-167,-5552,-169,-5550,-152,-5509,-163,-5500,-345,-5500,-347,-5498,-331,-5450,-240,-5452,
     -215,-5425,-225,-5405,-303,-5389,-350,-5277,-330,-5105,-303,-5051),
    (-562,-5731,-545,-5745,-545,-5746,-586,-5793,-574,-5831,-591,-5848,-622,-5836,-622,-5835,-608,-5795,
     -632,-5773,-617,-5712,-613,-5711,-587,-5747),
    (-269,4064,-159,4066,-158,4065,-161,4039,-161,4038,-531,4026,-595,3989,-610,4005,-608,4028,
     -582,4054,-413,4058,-392,4078,-390,4113,-362,4124,-324,4113),
    (-289,3688,-407,3694,-409,3697,-394,3724,-392,3725,-379,3714,-288,3718,-265,3748,-283,3764,
     -448,3758,-524,3647,-590,3623,-592,3625,-590,3662,-501,3740,-461,3864,-459,3865,-421,3842,
     -229,3850,-206,3782,-224,3641,-213,3631,-213,3629,-250,3604,-240,3572,-241,3570,-269,3570,
     -319,3615,-319,3617,-280,3651),
    (-262,3803,-271,3830,-433,3824,-443,3815,-422,3787,-378,3780,-284,3782),
    (-534,-3707,-501,-3738,-462,-3720,-369,-3748,-370,-3753,-462,-3766,-489,-3795,-490,-3795,-570,-3737,
     -571,-3737,-556,-3710,-580,-3675,-586,-3537,-543,-3467,-515,-3450,-357,-3458,-357,-3465,-526,-3483,
     -537,-3507,-515,-3528,-505,-3588,-261,-3596,-261,-3604,-506,-3608,-532,-3633,-520,-3668),
    (-428,-6223,-347,-6146,-318,-6079,-283,-5887,-241,-5867,-239,-5869,-228,-5977,-272,-6087,-274,-6142,
     -342,-6203,-330,-6254,-330,-6255,-494,-6294,-544,-6288,-559,-6305,-563,-6304,-574,-6233,-571,-6231,
     -518,-6264),
    (-522,-2436,-495,-2434,-453,-2469,-470,-2500,-512,-2504,-538,-2466),
    (-71,24,-139,74,-423,76,-487,95,-508,201,-531,235,-530,237,-291,256,-279,246,
     -120,258,67,248,88,154,86,61,121,18,121,17,82,-22,80,-71,79,-72,
     -37,-68),
    (0,202,-96,194,-280,214,-416,192,-441,201,-464,169,-464,148,-407,108,-186,126,
     -62,111,-38,63,-29,-27,39,-32,50,-21,28,56,32,161),
    (-527,-3376,-227,-3405,-227,-3411,-308,-3422,-359,-3402,-527,-3398,-528,-3397,-528,-3377),
    (-272,-1617,-297,-1594,-525,-1616,-526,-1615,-526,-1598,-497,-1582,-293,-1562,-266,-1586,-269,-1616),
    (-516,-7330,-443,-7304,-414,-7328,-416,-7360,-460,-7395,-461,-7395,-517,-7332),
    (-514,4739,-343,4754,-272,4700,-276,4634,-353,4566,-423,4564,-444,4545,-436,4502,-477,4475,
     -479,4476,-498,4598,-492,4703,-515,4737),
    (-411,4594,-366,4594,-318,4645,-339,4695,-371,4714,-427,4712,-440,4642,-431,4612),
    (-508,-5911,-491,-5826,-490,-5826,-458,-5835,-460,-5902,-396,-5932,-395,-5934,-424,-5965,-424,-5988,
     -385,-6023,-385,-6024,-403,-6045,-404,-6045,-433,-6020,-443,-5970,-482,-5976,-484,-5975,-482,-5934),
    (-169,3926,-129,3904,-130,3899,-183,3886,-195,3896,-493,3886,-507,3899,-507,3901,-492,3916,
     -240,3914),
    (-360,-652,-358,-632,-379,-612,-453,-620,-507,-598,-506,-593,-392,-582,-380,-572,-380,-552,
     -414,-522,-502,-515,-503,-510,-413,-479,-385,-392,-384,-392,-340,-403,-340,-404,-358,-514,
     -328,-688,-332,-797,-333,-797,-350,-800,-351,-799,-361,-740,-384,-720,-498,-705,-499,-702,
     -484,-684,-384,-676),
    (-293,2747,-318,2783,-300,2916,-322,2934,-407,2942,-419,2969,-417,2972,-187,2970,-154,3002,
     -152,3020,-207,3050,-459,3038,-473,3050,-494,3141,-468,3166,-371,3170,-336,3192,-334,3233,
     -356,3265,-343,3304,-340,3305,-279,3260,-245,3185,-165,3168,-116,3136,-136,2947,-123,2925,
     -125,2922,-224,2938,-268,2927,-262,2807,-290,2747),
    (-171,3130,-191,3148,-273,3144,-282,3137,-263,3087,-230,3068,-162,3090),
    (-306,3083,-325,3132,-405,3128,-428,3108,-428,3090,-409,3070,-316,3074),
    (-343,3996,-212,4000,-197,3975,-199,3972,-274,3970,-343,3988,-379,3966,-466,3962,-479,3989,
     -477,3991,-355,4006),
    (-449,-3656,-306,-3664,-244,-3668,-220,-3643,-230,-3596,-216,-3557,-237,-3538,-331,-3536,-331,-3529,
     -171,-3510,-156,-3522,-180,-3792,-210,-3811,-261,-3766,-311,-3772,-353,-3750,-352,-3745,-235,-3731,
     -223,-3696,-305,-3671,-396,-3682,-451,-3675,-452,-3674,-449,-3657),
    (-256,-2347,-240,-2344,-216,-2320,-216,-2287,-278,-2271,-279,-2267,-238,-2236,-238,-2216,-287,-2183,
     -286,-2180,-209,-2147,-193,-2072,-163,-2070,-148,-2083,-161,-2121,-117,-2150,-90,-2148,-77,-2175,
     -79,-2177,-168,-2188,-192,-2212,-192,-2232,-171,-2252,-120,-2248,-80,-2297,-85,-2302,-123,-2268,
     -169,-2272,-182,-2306,-173,-2340,-151,-2360,-88,-2342,-60,-2351,-60,-2383,-62,-2384,-151,-2368,
     -174,-2394,-176,-2438,-141,-2456,11,-2452,13,-2455,-16,-2500,-133,-2500,-169,-2480,-345,-2486,
     -372,-2503,-373,-2503,-388,-2487,-370,-2351,-382,-2339,-376,-2206,-412,-2174,-410,-2144,-319,-2061,
     -280,-2011,-277,-1985,-259,-1982,-257,-1984,-272,-2024,-262,-2085,-342,-2203,-340,-2432,-319,-2452,
     -246,-2444,-220,-2418,-220,-2384,-257,-2351),
    (-315,1696,-240,1690,-192,1609,-184,1519,-238,1456,-303,1465,-304,1465,-302,1491,-264,1539,
     -262,1580,-346,1632,-344,1670),
    (-113,-612,-141,-628,-213,-611,-228,-667,-207,-684,-95,-676,-32,-708,-31,-710,-59,-740,
     -217,-718,-233,-788,-263,-805,-266,-803,-270,-614,-282,-601,-268,-564,-288,-449,-313,-414,
     -284,-372,-216,-393,-216,-394,-232,-467,-211,-484,-161,-480,-109,-502,-110,-507,-210,-516,
     -234,-539,-225,-592,-153,-586,-113,-608),
    (-241,-3967,-296,-3944,-279,-3874,-278,-3874,-234,-3883,-238,-3965),
    (-73,-3004,-49,-3067,-50,-3069,-119,-3090,-193,-3036,-217,-3038,-294,-2982,-292,-2941,-291,-2941,
     -226,-2932,-110,-2971),
    (-258,-7907,-202,-7927,-149,-7988,-150,-7991,-221,-8004,-249,-7980,-260,-7909),
    (-247,2511,-218,2572,-217,2573,-189,2561,-178,2489,-180,2487,-246,2509),
    (-195,-6294,-143,-6298,-130,-6263,-206,-6208,-206,-6182,-245,-6147,-244,-6144,-199,-6124,-99,-6226,
     -36,-6216,18,-6171,126,-6140,128,-6141,128,-6160,34,-6201,-113,-6354,-130,-6398,-131,-6399,
     -185,-6377,-196,-6296),
    (-218,-8193,-226,-8037,-223,-8035,-139,-8095,-139,-8097,-182,-8131,-170,-8183,-187,-8202),
    (-205,-7510,-204,-7507,-125,-7493,-110,-7455,-137,-7418,-137,-7417,-80,-7366,-76,-7245,-75,-7244,
     -3,-7246,-1,-7249,-31,-7321,-6,-7343,-53,-7503,-189,-7526),
    (-142,-6445,-148,-6571,-149,-6571,-166,-6574,-204,-6484,-174,-6436),
    (51,-6436,-1,-6430,-70,-6481,-72,-6480,-99,-6440,-98,-6438,-5,-6397,39,-6323,44,-6324,
     44,-6352,82,-6386,80,-6416),
    (534,5352,531,5320,526,5319,494,5406,506,5468,487,5536,470,5536,423,5473,349,5420,
     301,5420,263,5453,263,5454,278,5477,394,5501,416,5519,406,5562,407,5563,488,5573,
     488,5590,469,5608,426,5608,401,5576,350,5598,353,5623,353,5624,377,5624,401,5646,
     459,5636,468,5644,484,5765,471,5786,471,5787,487,5802,538,5791,536,5757,555,5731,
     613,5763,613,5762,639,5728,638,5727,544,5662,544,5613,565,5582,528,5539,558,5375),
    (345,-299,362,-296,363,-296,376,-334,361,-409,361,-410,329,-412,318,-374),
    (370,3594,323,3650,324,3652,505,3736,567,3738,568,3737,568,3710,508,3666,504,3571,
     526,3519,522,3422,534,3411,507,3330,477,3328,476,3329,472,3547,440,3586),
    (828,4722,739,4730,726,4719,623,4780,604,4780,594,4762,614,4711,622,4571,621,4570,
     567,4568,546,4636,562,4738,553,4746,415,4690,353,4690,327,4713,342,4740,390,4730,
     529,4795,543,4827,575,4847,568,4862,416,4848,415,4848,404,4886,405,4888,465,4888,
     535,4922,585,4922,632,4890,618,4827,683,4758,740,4770,828,4750,849,4778,808,4816,
     743,4824,730,4813,729,4813,704,4847,719,4925,719,4926,813,4928,822,4936,822,4975,
     799,5006,799,5007,814,5022,863,5022,887,5000,909,4940,1022,4932,1078,4869,1078,4835,
     1042,4793,1050,4697,1048,4696,944,4724,890,4713,898,4600,864,4568,861,4544,856,4543,
     832,4589,848,4705),
    (1022,4802,1002,4820,915,4828,882,4808,891,4782,935,4754,1022,4775),
    (1001,4866,972,4903,917,4912,896,4892,896,4876,927,4848,981,4848),
    (757,4908,736,4888,734,4863,833,4844,864,4876,866,4912,848,4920,790,4898),
    (452,5679,334,5732,334,5787,337,5789,421,5747,455,5683),
    (994,2504,952,2513,956,2593,934,2659,946,2672,952,2852,921,2870,767,2864,757,2874,
     594,2866,572,2846,552,2627,528,2593,526,2547,523,2545,501,2556,439,2508,355,2504,
     339,2517,353,2545,404,2579,450,2593,498,2649,480,2778,484,2890,499,2902,710,2902,
     722,2914,807,2916,864,2898,969,2914,1018,2880,1012,2652,1024,2642,1020,2551),
    (535,-6399,532,-6403,388,-6357,359,-6318,359,-6317,377,-6300,457,-6315,469,-6353,521,-6371),
    (570,-691,579,-700,662,-692,688,-666,736,-662,763,-635,799,-656,970,-630,994,-640,
     1015,-627,1026,-606,981,-578,689,-592,688,-591,688,-561,689,-560,728,-558,737,-538,
     678,-521,677,-518,703,-483,679,-460,680,-457,742,-452,766,-429,757,-386,720,-354,
     722,-304,750,-287,778,-313,764,-359,809,-402,822,-439,822,-440,781,-468,722,-472,
     713,-493,732,-510,820,-514,821,-518,795,-544,815,-562,848,-558,871,-537,847,-504,
     886,-453,888,-393,889,-392,930,-390,964,-432,1038,-438,1051,-465,1050,-466,1014,-482,
     1012,-549,1031,-604,1029,-605,1031,-606,1033,-616,1083,-659,1083,-661,1044,-688,1044,-712,
     1018,-738,1016,-804,1025,-812,1144,-802,1166,-778,1168,-729,1169,-729,1199,-726,1200,-727,
     1198,-803,1146,-867,1093,-897,1058,-864,1010,-855,986,-824,913,-842,897,-827,897,-825,
     936,-786,938,-739,940,-738,988,-744,1024,-676,1014,-658,946,-652,924,-676,922,-712,
     918,-713,883,-680,860,-682,836,-708,808,-710,796,-688,714,-696,704,-706,704,-726,
     725,-746,797,-726,821,-748,859,-744,860,-746,831,-883,741,-916,717,-894,685,-897,
     671,-946,653,-946,642,-895,668,-856,778,-858,814,-820,816,-779,760,-762,683,-768,
     673,-722,616,-728,594,-752,590,-865,603,-878,602,-880,535,-911,534,-910,519,-883,
     532,-870,550,-697,519,-688,430,-757,427,-756,416,-692,528,-645,530,-580,485,-552,
     452,-554,398,-607,394,-605,396,-553,422,-506,402,-476,376,-478,375,-471,453,-452,
     512,-505,520,-496,524,-413,526,-412,568,-421,566,-492,613,-535,612,-538,575,-555,
     560,-621,584,-643),
    (927,-494,992,-478,984,-462,927,-456,918,-465),
    (934,-525,905,-538,914,-553,943,-540),
    (430,-2151,379,-2065,381,-2062,469,-2064,497,-2049,500,-2051,498,-2105,497,-2105,472,-2109,
     433,-2151),
    (1112,878,1049,828,997,824,995,829,1045,867,1036,882,968,890,958,870,971,847,
     969,844,952,844,905,921,836,971,781,990,706,917,636,901,634,826,647,815,
     647,813,631,798,602,810,602,832,577,855,577,857,603,881,594,897,513,870,
     428,864,403,827,399,828,388,877,414,904,573,926,656,977,704,1023,695,1053,
     612,1081,544,1167,506,1177,508,1216,559,1242,644,1248,799,1236,849,1215,872,1157,
     809,1096,796,1041,840,1001,1076,937,1114,906),
    (584,1152,630,1111,710,1072,756,1085,780,1119,780,1138,713,1178,664,1174,652,1196,
     586,1181),
    (713,2031,728,2046,809,2050,823,2108,852,2108,887,2053,935,2021,934,2016,908,2016,
     885,1994,873,1953,927,1936,938,1948,1047,1954,1096,1932,1096,1906,1068,1892,998,1910,
     942,1897,940,1868,962,1848,1059,1844,1059,1837,986,1832,949,1798,938,1755,948,1746,
     946,1664,910,1628,908,1582,904,1581,846,1635,763,1652,713,1685,714,1690,859,1676,
     916,1733,908,1817,865,1836,711,1826,684,1838,683,1840,698,1856,888,1856,910,1878,
     910,1896,879,1914,632,1900,611,1869,622,1860,618,1781,643,1747,641,1744,530,1760,
     445,1756,396,1800,390,1969,419,2039,482,2054,552,2036,625,2040,638,2027,612,1947,
     632,1918,808,1940,830,1961,819,1990,799,2010,726,2006),
    (571,2009,469,2024,448,2014,457,1962,502,1922,583,1916,592,1925),
    (588,1814,590,1866,568,1886,476,1902,443,1889,430,1849,474,1788,541,1780),
    (1001,22,1013,10,1083,16,1134,55,1136,54,1146,32,1171,34,1172,33,1172,6,
     1095,-36,1060,-40,1011,-103,1009,-103,948,-35,879,-8,759,6,617,52,546,-10,
     544,-80,503,-118,474,-109,473,-105,511,-76,524,-21,517,-14,435,-31,422,-64,
     435,-87,433,-90,416,-90,402,-64,414,-40,391,5,392,7,528,29,630,131,
     634,130,634,82,665,64,698,66,722,90,724,156,699,177,700,181,767,188,
     802,155,899,127,910,66,909,64,842,71,841,76,877,90,870,106,775,110,
     743,77,762,47,880,12),
    (1056,-2350,1032,-2373,1040,-2569,1038,-2570,983,-2561,982,-2561,984,-2476,951,-2444,818,-2460,
     768,-2526,713,-2530,711,-2526,814,-2393,816,-2359,782,-2277,842,-2234,807,-2203,808,-2200,
     857,-2182,848,-2155,788,-2172,753,-2164,728,-2192,654,-2186,632,-2212,630,-2232,652,-2252,
     704,-2259,705,-2262,668,-2301,726,-2343,727,-2343,710,-2374,708,-2375,683,-2352,661,-2356,
     626,-2381,648,-2449,646,-2538,629,-2552,588,-2543,588,-2542,606,-2382,586,-2365,471,-2460,
     445,-2462,391,-2430,391,-2426,594,-2320,585,-2266,511,-2274,509,-2270,538,-2239,599,-2221,
     615,-2075,616,-2074,659,-2083,669,-2142,813,-2138,903,-2091,939,-2124,1021,-2117,1034,-2033,
     1063,-1991,1064,-1991,1080,-2004,1063,-2143,998,-2162,963,-2154,953,-2164,974,-2194,1009,-2190,
     1058,-2232,1121,-2238,1156,-2322,1142,-2352),
    (944,-2330,1064,-2316,1087,-2293,1078,-2273,982,-2260,896,-2282,861,-2274,850,-2285,861,-2315),
    (952,-2385,909,-2400,918,-2415,961,-2402),
    (874,-2240,907,-2237,917,-2204,899,-2198,865,-2223),
    (622,-1359,631,-1366,726,-1370,749,-1346,765,-1282,795,-1280,795,-1281,805,-1364,837,-1381,
     858,-1358,862,-1268,849,-1257,849,-1256,865,-1237,866,-1237,930,-1282,916,-1355,936,-1386,
     1009,-1378,1048,-1400,1048,-1417,1047,-1418,948,-1416,926,-1439,935,-1468,1007,-1462,1035,-1487,
     1035,-1489,1006,-1518,932,-1524,897,-1583,929,-1612,1112,-1606,1151,-1667,1150,-1669,1036,-1704,
     963,-1664,839,-1688,827,-1678,679,-1692,647,-1662,624,-1694,647,-1741,645,-1743,617,-1746,
     566,-1712,582,-1556,549,-1538,423,-1562,421,-1559,437,-1529,477,-1512,550,-1506,574,-1482,
     574,-1438,517,-1398,418,-1430,417,-1430,404,-1378,406,-1375,431,-1385,482,-1310,512,-1308,
     524,-1334,513,-1367,555,-1374,578,-1351,570,-1231,571,-1231,600,-1228,636,-1287),
    (755,-1503,756,-1499,855,-1477,879,-1432,824,-1404,749,-1422,715,-1390,692,-1392,656,-1430,
     654,-1489,628,-1538,639,-1582,683,-1624,840,-1597,864,-1572,864,-1552,833,-1522,783,-1526),
    (538,2217,484,2202,413,2303,415,2306,469,2297,470,2297,470,2274,527,2245,539,2219),
    (612,4958,481,4964,419,4996,420,5002,553,5006,613,4963),
    (939,-5839,957,-5836,1017,-5904,1071,-5896,1073,-5901,1010,-5937,1044,-5981,1044,-6006,1079,-6024,
     1167,-6012,1195,-6037,1194,-6040,1092,-6082,1104,-6143,1076,-6198,1100,-6246,1058,-6348,1057,-6349,
     1026,-6337,1030,-6246,1007,-6224,908,-6240,859,-6285,871,-6309,870,-6310,813,-6333,812,-6332,
     786,-6280,852,-6165,869,-6095,1074,-6076,1083,-6066,1039,-6026,849,-6042,822,-6059,821,-6059,
     805,-6043,805,-6042,872,-5967,872,-5944,851,-5924,790,-5934,727,-5992,763,-6038,762,-6040,
     724,-6058,722,-6081,785,-6152,783,-6156,731,-6150,720,-6161,732,-6212,715,-6280,660,-6331,
     659,-6331,644,-6315,658,-6234,626,-6152,590,-6158,484,-6241,465,-6225,465,-6223,599,-6123,
     652,-6052,642,-6032,608,-6037,594,-6054,478,-6070,435,-6104,430,-6099,538,-5991,528,-5926,
     558,-5907,620,-5963,642,-5937,644,-5869,645,-5869,675,-5864,716,-5901,700,-5966,720,-5973,
     760,-5904,925,-5892),
    (977,-6135,999,-6154,1019,-6151,1031,-6114,1001,-6097),
    (870,190,870,212,838,243,804,250,589,246,579,217,677,191,676,185,573,176,
     434,119,431,122,447,173,534,203,558,225,548,305,560,328,526,371,541,410,
     567,437,605,416,893,414,932,392,933,391,906,331,890,217,912,198,983,192,
     999,179,998,176,932,146),
    (682,341,683,341,711,344,759,324,852,332,861,351,842,368,749,372,722,360,
     664,378,606,363,606,344,643,323,642,319,614,316,593,285,623,256,838,262,
     859,282,829,310,758,304,682,323),
    (1214,-4369,1188,-4397,1199,-4435,1194,-4437,1156,-4390,1108,-4398,1058,-4377,997,-4324,950,-4329,
     923,-4373,919,-4372,907,-4334,874,-4339,850,-4366,848,-4425,882,-4432,921,-4414,960,-4448,
     960,-4486,1034,-4553,1018,-4646,990,-4678,888,-4690,763,-4670,725,-4688,673,-4682,632,-4658,
     634,-4582,597,-4549,597,-4548,612,-4531,679,-4508,695,-4524,694,-4526,656,-4542,656,-4564,
     677,-4584,742,-4576,743,-4576,753,-4613,774,-4621,823,-4543,787,-4511,788,-4507,852,-4499,
     876,-4462,814,-4447,814,-4446,828,-4404,806,-4356,817,-4332,782,-4312,782,-4260,761,-4242,
     740,-4244,716,-4270,714,-4322,674,-4352,674,-4387,708,-4428,742,-4424,769,-4368,775,-4371,
     760,-4424,787,-4434,787,-4439,680,-4466,593,-4464,564,-4481,560,-4476,626,-4417,604,-4357,
     653,-4302,634,-4296,521,-4360,454,-4356,439,-4341,439,-4339,456,-4322,544,-4312,580,-4282,
     582,-4262,531,-4216,533,-4212,687,-4218,791,-4165,828,-4212,1015,-4176,1069,-4223,1068,-4226,
     1029,-4243,1006,-4280,1136,-4322,1175,-4306,1214,-4340),
    (962,-4537,953,-4507,858,-4542,867,-4607),
    (897,-4316,932,-4288,934,-4266,899,-4248,864,-4253,840,-4279,840,-4300,861,-4320),
    (713,-3377,689,-3343,656,-3368,656,-3391,692,-3435,690,-3472,714,-3494,712,-3597,682,-3652,
     642,-3643,615,-3606,615,-3605,655,-3574,668,-3512,658,-3483,621,-3499,618,-3497,622,-3371,
     600,-3325,600,-3296,638,-3268,640,-3245,608,-3206,569,-3244,439,-3221,439,-3215,530,-3193,
     630,-3120,621,-3077,532,-3063,531,-3058,621,-3024,611,-2994,575,-2998,535,-2963,552,-2932,
     554,-2931,603,-2962,679,-2966,680,-2968,666,-3019,692,-3040,688,-3156,662,-3170,658,-3279,
     680,-3311,720,-3319,718,-3376),
    (455,-7033,442,-6990,442,-6989,574,-6966,664,-6889,654,-6857,578,-6882,551,-6871,535,-6844,
     552,-6824,698,-6816,726,-6853,710,-6923,749,-6970,749,-6971,722,-6990,718,-7069,674,-7170,
     671,-7171,609,-7102,583,-7106,520,-7049),
    (860,-5043,940,-5018,964,-5027,989,-4962,1028,-4919,1028,-4884,994,-4854,942,-4847,941,-4844,
     997,-4781,998,-4781,1037,-4816,1049,-4866,1111,-4921,1070,-4996,1032,-5000,993,-5042,968,-5107,
     1004,-5139,990,-5192,1021,-5208,1063,-5027,1094,-5022,1108,-5049,1090,-5255,1114,-5291,1122,-5457,
     1079,-5505,1038,-5482,1044,-5249,1023,-5219,959,-5253,959,-5252,934,-5218,870,-5214,855,-5199,
     855,-5198,893,-5154,884,-5136,838,-5142,800,-5183,812,-5219,812,-5220,756,-5257,730,-5234,
     645,-5220,622,-5247,618,-5337,563,-5448,521,-5482,470,-5476,448,-5483,445,-5479,560,-5315,
     580,-5070,570,-5006,571,-5004,702,-5000,779,-5015,792,-5043,766,-5062,766,-5081,861,-5118,
     897,-5078,859,-5047),
    (704,-5166,706,-5145,680,-5137,682,-5072,663,-5065,626,-5117,622,-5190,680,-5194),
    (574,-3508,575,-3509,586,-3575,572,-3592,505,-3585,503,-3583,531,-3513),
    (692,-2735,682,-2662,683,-2660,715,-2658,716,-2659,712,-2775,711,-2776,659,-2780,621,-2810,
     579,-2814,578,-2813,580,-2750,520,-2720,520,-2703,521,-2702,609,-2704,624,-2691,629,-2693,
     615,-2743,671,-2760),
    (628,629,600,602,523,596,522,598,551,710,552,710,617,689),
    (669,-4129,550,-4091,550,-4047,551,-4046,581,-4044,671,-4124),
    (553,-6734,621,-6694,715,-6721,728,-6764,727,-6765,646,-6778,553,-6738),
    (880,3388,717,3380,670,3369,658,3347,597,3334,558,3356,560,3392,611,3418,763,3412,
     822,3436,880,3418,1042,3434,1091,3425,1102,3367,1064,3329,1061,3330,1049,3374,959,3358,
     934,3380),
    (597,-3744,652,-3699,705,-3678,732,-3703,716,-3829,752,-3862,752,-3904,687,-3948,671,-4012,
     644,-4031,642,-4030,627,-4003,680,-3945,669,-3889,612,-3884,572,-3929,568,-3928,568,-3897,
     622,-3827,660,-3821,685,-3794,698,-3759,676,-3728,599,-3749),
    (948,5432,946,5339,907,5295,905,5295,880,5329,894,5400,841,5438,742,5436,658,5343,
     608,5332,606,5333,606,5378,679,5432,692,5531,681,5555,710,5579,766,5528,844,5518,
     875,5529,876,5544,845,5562,775,5560,773,5564,789,5580,868,5570,915,5582,929,5568,
     960,5443),
    (798,5500,743,5508,734,5501,753,5456,875,5458,895,5475,876,5510),
    (877,2783,634,2748,633,2748,622,2786,622,2787,696,2802,877,2789),
    (631,3739,716,3754,844,3738,949,3740,974,3718,970,3590,983,3579,942,3486,697,3478,
     671,3465,669,3466,630,3738),
    (871,3514,926,3546,928,3574,904,3584,906,3610,930,3632,930,3661,898,3700,715,3702,
     706,3694,706,3666,749,3626,841,3630,878,3608,878,3593,877,3592,839,3590,827,3600,
     703,3596,690,3525,709,3508),
    (638,2577,650,2622,642,2690,670,2704,704,2694,859,2724,884,2699,855,2553,855,2552,
     662,2542),
    (838,2612,840,2641,808,2680,706,2676,684,2654,682,2626,714,2596,793,2590),
    (689,5742,770,5744,780,5761,770,5802,771,5804,810,5804,854,5754,924,5745,925,5741,
     886,5716,863,5726,845,5709,862,5682,909,5684,911,5680,887,5648,906,5631,950,5622,
     1008,5644,1056,5622,1057,5619,1041,5606,950,5614,939,5614,903,5604,857,5636,847,5665,
     816,5674,790,5663,787,5667,799,5687,771,5714,689,5714,688,5715,688,5741),
    (825,-1884,827,-1888,788,-1930,786,-1991,784,-1993,754,-1983,753,-1981,768,-1943,733,-1912,
     720,-1860,721,-1858,751,-1856,785,-1888),
    (924,-3401,884,-3366,874,-3277,887,-3253,867,-3234,806,-3242,740,-3223,740,-3222,768,-3132,
     746,-3046,773,-3028,835,-3034,884,-2994,863,-2854,816,-2812,766,-2805,765,-2799,854,-2777,
     881,-2735,886,-2736,882,-2885,942,-2977,940,-3011,1072,-3045,1098,-3081,1081,-3233,1081,-3234,
     932,-3240,920,-3251,944,-3320,927,-3400),
    (974,-3064,951,-3086,972,-3116,1007,-3112,1042,-3086,1042,-3066),
    (946,-3139,923,-3176,944,-3206,1026,-3185,1028,-3152,1005,-3132),
    (809,-3121,892,-3089,894,-3060,825,-3056,789,-3092),
    (808,-3196,890,-3175,881,-3134,810,-3144,787,-3166),
    (887,4356,877,4345,876,4345,817,4386,757,4395,758,4402,842,4404,948,4375,949,4372,
     923,4346),
    (872,2295,870,2246,842,2232,806,2243,767,2275,768,2278,796,2292,843,2274,868,2297),
    (836,3052,808,3050,807,3050,783,3120,785,3122,896,3126,909,3101,893,3086,860,3096),
    (918,-7036,883,-7018,843,-7024,816,-7000,796,-6799,797,-6798,889,-6798,927,-6768,941,-6699,
     1023,-6657,1025,-6658,1047,-6749,1149,-6797,1162,-6825,1146,-6961,1090,-7052,1089,-7053,1049,-7030,
     1000,-7037,976,-7079,974,-7148,929,-7168,914,-7156),
    (992,-6933,992,-6968,1038,-6998,1086,-6978,1075,-6920,1004,-6920),
    (1003,-6898,1076,-6873,1065,-6816,1007,-6814,982,-6879),
    (911,-6908,888,-6912,839,-6957,860,-6988,896,-6982,932,-6950,934,-6928),
    (856,-6862,875,-6891,920,-6874,901,-6845),
    (1079,-180,1095,-193,1094,-197,1006,-216,956,-197,922,-154,859,-160,858,-158,861,-141,
     937,-122,996,-198),
    (1046,4145,1017,4033,944,3998,894,4009,894,4010,910,4095,864,4136,864,4162,900,4194,
     902,4227,904,4228,976,4220),
    (929,4100,947,4092,974,4118,940,4126),
    (943,-3966,884,-3833,899,-3815,1051,-3899,1098,-3994,1084,-4026,980,-3999),
    (1001,537,1085,508,1147,571,1148,571,1165,557,1165,555,1101,492,1077,446,1113,404,
     1113,403,1084,376,1055,374,1054,376,1070,481,1048,510,1025,508,999,532),
    (1118,-4194,1117,-4195,1100,-4198,1098,-4197,1098,-4146,1053,-4116,1014,-4122,1013,-4122,1000,-4080,
     1001,-4079,1081,-4068,1108,-4092),
    (1138,-3687,1149,-3667,1124,-3646,1126,-3615,1169,-3597,1170,-3598,1182,-3625,1158,-3653,1158,-3662,
     1158,-3663,1158,-3666,1158,-3669,1157,-3670,1156,-3677,1192,-3708,1192,-3763,1191,-3764,1117,-3760,
     1103,-3812,1072,-3814,1010,-3733,1012,-3705,1040,-3662,1079,-3658),
    (1104,772,1145,774,1146,773,1144,746,1109,710,1144,667,1138,662,1079,727,1055,713,
     1017,750,1019,755,1079,736),
    (1049,5292,1072,5323,1074,5352,1028,5383,1031,5389,1094,5367,1092,5335,1137,5282,1135,5278,
     1050,5289),
    (1189,-542,1240,-549,1241,-555,1162,-574,1116,-508,1079,-512,1077,-510,1091,-468,1120,-466,
     1121,-466,1133,-502),
    (1137,-5538,1244,-5550,1283,-5587,1283,-5588,1254,-5619,1186,-5630,1135,-5541),
    (1772,-8709,1717,-8803,1650,-8830,1625,-8820,1558,-8887,1553,-8885,1569,-8824,1594,-8793,1570,-8730,
     1598,-8591,1538,-8510,1461,-8510,1460,-8509,1460,-8482,1421,-8447,1421,-8445,1466,-8407,1491,-8430,
     1578,-8415,1604,-8385,1604,-8333,1541,-8250,1582,-8201,1582,-8159,1583,-8159,1688,-8141,1698,-8127,
     1688,-7995,1730,-7945,1861,-7910,1885,-7932,1972,-7930,2000,-7897,2004,-7899,1988,-7983,1999,-7992,
     2039,-7986,2041,-7990,1924,-8091,1935,-8139,2020,-8148,2132,-8129,2155,-8100,2105,-8057,2105,-8055,
     2132,-8036,2122,-8005,2090,-8022,2090,-8051,2088,-8053,2056,-8040,2055,-8038,2082,-8007,2072,-7986,
     2045,-7992,2043,-7988,2070,-7955,2058,-7916,2059,-7914,2165,-7910,2205,-7947,2178,-7993,2164,-8099,
     2187,-8120,2277,-8116,2278,-8117,2276,-8243,2236,-8292,2019,-8278,1957,-8340,1929,-8413,1835,-8444,
     1781,-8368,1799,-8347,1864,-8378,1911,-8369,1924,-8317,1889,-8286,1777,-8320,1700,-8320,1662,-8365,
     1662,-8389,1687,-8437,1726,-8458,1727,-8460,1698,-8493,1722,-8582,1720,-8661,1772,-8679),
    (2232,-8258,2242,-8245,2244,-8208,2159,-8146,2124,-8151,2086,-8195,2086,-8232,2133,-8262),
    (1966,-8179,1935,-8196,1944,-8215,1977,-8198),
    (1903,-8177,1801,-8223,1800,-8222,1764,-8160,1652,-8181,1640,-8194,1640,-8258,1675,-8290,1888,-8278,
     1912,-8249),
    (1732,-8134,1791,-8162,1852,-8151,1890,-8079,1892,-8043,1870,-8036,1792,-8076,1769,-8067,1732,-8111),
    (1830,-7959,1819,-7950,1796,-7955,1760,-7999,1771,-8057,1815,-8037),
    (1990,618,2033,590,2115,596,2128,583,2079,440,2030,390,1923,392,1886,377,1883,381,
     1908,419,1908,451,1849,516,1850,519,1934,537,1945,555,1937,564,1902,560,1810,554,
     1801,545,1824,502,1800,465,1785,394,1780,393,1756,442,1792,501,1792,532,1772,553,
     1726,560,1646,554,1573,435,1464,392,1424,401,1423,405,1533,473,1606,601,1608,703,
     1621,729,1672,744,1766,728,1836,744,1918,728,1991,732,2002,696),
    (1964,487,1961,485,1926,504,1916,465,1947,436,2014,442,2048,487,2050,539,1964,566,
     1952,545),
    (1958,625,1970,680,1927,710,1878,696,1921,657,1921,655,1905,640,1736,651,1735,657,
     1800,674,1821,664,1854,697,1846,714,1708,704,1662,637,1662,606,1682,585,1762,570,
     1901,568,1969,605),
    (1441,1617,1441,1618,1471,1658,1557,1616,1556,1611,1457,1604),
    (1587,1997,1581,1997,1560,2133,1596,2213,1588,2295,1568,2304,1524,2291,1499,2268,1448,2277,
     1447,2281,1591,2388,1601,2437,1451,2463,1451,2469,1594,2488,1604,2498,1606,2585,1607,2585,
     1634,2588,1635,2588,1657,2510,1727,2459,1725,2454,1645,2460,1632,2420,1653,2368,1723,2317,
     1721,2311,1651,2330,1630,2308,1626,2101,1601,2066),
    (1580,-1884,1569,-1918,1592,-1928,1590,-1969,1587,-1971,1526,-1940,1451,-1961,1449,-1956,1487,-1926,
     1513,-1850,1569,-1846),
    (1581,3370,2048,3368,2070,3390,2166,3404,2188,3374,2257,3388,2259,3385,2245,3359,2185,3334,
     2072,3330,1982,3346,1617,3332,1560,3309,1525,3274,1484,3285,1486,3322,1512,3345),
    (1519,1263,1517,1264,1484,1424,1485,1426,1665,1436,1701,1414,1713,1373,1768,1388,1796,1376,
     1794,1350,1736,1302,1734,1266,1730,1265,1707,1286,1545,1276),
    (1560,1400,1527,1356,1581,1308,1636,1312,1658,1333,1637,1404),
    (2161,3860,2059,3858,2025,3876,1641,3874,1490,3825,1488,3827,1488,3854,1512,3877,1583,3912,
     1652,3924,1721,3896,1993,3926,2005,3916,2163,3922,2188,3898,2188,3874),
    (1766,-3312,1726,-3355,1722,-3354,1714,-3170,1693,-3150,1672,-3154,1584,-3236,1506,-3246,1504,-3245,
     1506,-3214,1532,-3187,1644,-3125,1691,-3073,1682,-3054,1547,-3070,1545,-3067,1559,-3037,1619,-3006,
     1598,-2936,1599,-2935,1628,-2932,1664,-2976,1684,-2974,1694,-2963,1696,-2875,1697,-2875,1725,-2872,
     1751,-2896,1763,-2928,1782,-2926,1806,-2886,1849,-2882,1851,-2884,1797,-3042,1772,-3044,1750,-3068,
     1844,-3140,1844,-3169,1840,-3171,1803,-3138,1770,-3142,1746,-3167,1756,-3284,1777,-3304,1836,-3285,
     1897,-3218,1923,-3104,1996,-3106,2009,-3093,2011,-3093,2035,-3126,2118,-3105,2139,-3081,2129,-3061,
     2036,-3038,1878,-3068,1838,-3059,1838,-3041,1839,-3041,1915,-3032,1947,-3007,1875,-2918,1876,-2915,
     1940,-2908,1976,-2869,2004,-2864,2040,-2908,2113,-2912,2115,-2915,2101,-2945,2054,-2962,2063,-3004,
     2086,-3024,2155,-3028,2182,-3012,2258,-3042,2256,-3073,2255,-3073,2158,-3084,2148,-3095,2156,-3300,
     2144,-3349,2157,-3359,2156,-3363,2127,-3368,2089,-3332,2077,-3274,2055,-3254,2019,-3258,1983,-3238,
     1926,-3246,1864,-3314,1776,-3312),
    (2034,-3212,2056,-3233,2090,-3208,2090,-3174,2070,-3157,2047,-3170,1987,-3166,1953,-3191,1962,-3208),
    (1973,-1248,1911,-1254,1910,-1253,1910,-1236,1961,-1206,2011,-1202,2038,-1224,2036,-1252,2013,-1276,
     2033,-1292,2058,-1290,2083,-1328,2082,-1330,2055,-1346,1997,-1340,1976,-1362,1974,-1410,1933,-1428,
     1905,-1403,1905,-1402,1955,-1327,1923,-1310,1878,-1315,1844,-1375,1842,-1419,1864,-1450,1911,-1456,
     1981,-1508,2041,-1514,2198,-1571,2196,-1612,2170,-1640,2084,-1636,1930,-1497,1875,-1480,1866,-1490,
     1862,-1607,1837,-1671,1760,-1692,1759,-1692,1747,-1658,1700,-1662,1687,-1639,1637,-1618,1637,-1613,
     1704,-1594,1761,-1612,1796,-1576,1798,-1475,1767,-1466,1707,-1508,1672,-1512,1612,-1573,1622,-1608,
     1598,-1624,1598,-1642,1624,-1666,1620,-1671,1566,-1651,1566,-1650,1577,-1601,1507,-1598,1506,-1597,
     1508,-1520,1522,-1506,1644,-1494,1668,-1469,1752,-1449,1788,-1412,1788,-1334,1769,-1314,1688,-1322,
     1677,-1342,1713,-1386,1713,-1387,1659,-1430,1620,-1421,1620,-1420,1632,-1347,1613,-1328,1551,-1334,
     1550,-1333,1550,-1304,1576,-1278,1638,-1272,1687,-1290,1769,-1294,1778,-1284,1780,-1189,1781,-1189,
     1810,-1186,1880,-1284,1970,-1274,1981,-1255),
    (1740,-4087,1764,-4121,1748,-4221,1761,-4234,1760,-4237,1734,-4241,1695,-4284,1654,-4275,1654,-4236,
     1629,-4213,1629,-4212,1694,-4129,1696,-4032,1675,-4012,1651,-4016,1550,-4079,1549,-4079,1509,-4028,
     1538,-3997,1650,-3971,1698,-3906,1688,-3886,1565,-3902,1564,-3900,1577,-3846,1615,-3804,1629,-3739,
     1695,-3730,1758,-3762,1759,-3763,1733,-3827,1780,-3858,1766,-3947,1776,-3969,1816,-3975,1817,-3978,
     1799,-3996,1764,-3990,1740,-4027),
    (1694,-4186,1676,-4197,1686,-4224,1703,-4214),
    (1827,-2265,1776,-2294,1799,-2369,1852,-2353,1854,-2269,1855,-2268,1917,-2264,1919,-2268,1898,-2293,
     1907,-2322,2013,-2322,2053,-2357,2038,-2388,2037,-2389,1987,-2358,1906,-2354,1897,-2375,1941,-2402,
     2014,-2406,2036,-2428,2181,-2424,2218,-2446,2218,-2473,2180,-2528,2128,-2534,2092,-2489,2059,-2482,
     2034,-2496,1901,-2426,1840,-2420,1807,-2388,1736,-2396,1637,-2480,1535,-2478,1524,-2438,1524,-2437,
     1648,-2399,1733,-2342,1744,-2285,1735,-2276,1590,-2304,1588,-2303,1588,-2274,1627,-2244,1691,-2238,
     1727,-2258,1826,-2260),
    (1673,1701,1685,1668,1731,1624,1730,1620,1607,1614,1597,1648,1527,1724,1528,1726,1566,1740,
     1637,1721),
    (1715,4149,1713,4149,1693,4179,1625,4148,1531,4154,1529,4157,1544,4183,1646,4198,1718,4263,
     1801,4199,1800,4194,1752,4192),
    (2048,-6628,2122,-6642,2248,-6622,2275,-6662,2275,-6663,2222,-6712,2143,-6724,1971,-6622,1870,-6612,
     1833,-6578,1798,-6583,1773,-6627,1695,-6678,1566,-6672,1539,-6646,1540,-6643,1668,-6622,1782,-6517,
     1772,-6485,1672,-6512,1632,-6505,1618,-6477,1634,-6458,1763,-6452,1812,-6470,1873,-6460,1977,-6444,
     1978,-6446,1966,-6489,1975,-6496,2124,-6434,2178,-6453,2178,-6454,2165,-6502,2163,-6503,2112,-6484,
     2065,-6491,2051,-6531,2000,-6539,1977,-6577),
    (1826,-6549,1861,-6580,1882,-6577,1906,-6549,1908,-6486,1874,-6468,1839,-6498),
    (1542,-582,1607,-528,1645,-526,1682,-548,1683,-550,1646,-590,1644,-632,1715,-697,1714,-701,
     1640,-720,1590,-711,1576,-686,1588,-651,1542,-610),
    (1777,-4539,1778,-4540,1839,-4637,1838,-4639,1698,-4670,1675,-4660,1638,-4692,1560,-4702,1559,-4702,
     1546,-4660,1559,-4631,1626,-4622,1735,-4632,1758,-4607,1746,-4556),
    (1754,843,1711,850,1689,839,1675,780,1671,779,1626,834,1566,830,1553,857,1555,859,
     2028,904,2053,868,2052,865,2006,849,2016,784,2016,783,1927,766,1925,770,1974,829,
     1963,858,1874,862,1829,849,1818,785,1829,774,1828,771,1812,768),
    (1824,-7337,1822,-7389,1846,-7438,1819,-7539,1763,-7548,1747,-7533,1774,-7487,1790,-7355,1769,-7336,
     1708,-7359,1642,-7424,1561,-7436,1559,-7433,1588,-7385,1626,-7378,1691,-7329,1767,-7238,1782,-7159,
     1723,-7106,1671,-7129,1670,-7128,1655,-7099,1656,-7097,1748,-7068,1799,-7072,1877,-7033,1879,-7034,
     1892,-7090,1891,-7091,1864,-7095,1840,-7125,1840,-7148,1929,-7186,1928,-7192,1875,-7186,1838,-7218,
     1838,-7241,1913,-7322,1911,-7327,1847,-7310),
    (1773,-5398,1785,-5448,1841,-5487,1864,-5462,1879,-5356,1883,-5355,1936,-5414,1945,-5499,2030,-5474,
     2082,-5494,2083,-5495,2069,-5527,2040,-5532,1992,-5514,1933,-5521,1921,-5556,1967,-5586,2103,-5566,
     2142,-5600,2142,-5631,2141,-5631,2087,-5640,2025,-5610,1967,-5619,1956,-5642,1979,-5726,2063,-5776,
     2262,-5734,2263,-5734,2276,-5775,2210,-5838,2097,-5842,2023,-5802,1949,-5800,1920,-5776,1911,-5690,
     1878,-5695,1764,-5816,1688,-5826,1650,-5869,1622,-5874,1569,-5788,1586,-5769,1748,-5744,1823,-5672,
     1836,-5621,1815,-5602,1664,-5624,1663,-5624,1650,-5583,1650,-5582,1700,-5548,1690,-5487,1769,-5397),
    (1862,-5542,1829,-5512,1757,-5510,1722,-5537,1733,-5568,1852,-5576,1862,-5565),
    (1596,4058,1621,4072,1812,4066,1824,4078,1984,4082,2021,4073,2033,4047,2031,4044,1839,4050,
     1828,4038,1645,4032,1632,4021,1595,4055),
    (1598,-3474,1626,-3455,1627,-3456,1652,-3490,1700,-3484,1712,-3508,1738,-3504,1775,-3591,1774,-3593,
     1718,-3613,1716,-3611,1718,-3537,1686,-3530,1635,-3548,1596,-3514),
    (1602,-7197,1684,-7170,1725,-7179,1739,-7207,1738,-7209,1616,-7242,1615,-7242,1602,-7198),
    (1769,-969,1769,-975,1617,-1000,1615,-997,1656,-930,1658,-929,1696,-962),
    (1688,-2110,1678,-2091,1645,-2084,1619,-2099,1616,-2097,1616,-2080,1652,-2064,1654,-2027,1656,-2026,
     1742,-2042,1827,-2032,1875,-2052,1971,-2042,2034,-2084,2032,-2147,1994,-2202,1736,-2204,1676,-2137),
    (1780,-2152,1780,-2170,1799,-2190,1966,-2184,1976,-2175,1955,-2075,1927,-2088,1936,-2122,1935,-2124,
     1813,-2126),
    (1850,-2074,1802,-2056,1747,-2083,1777,-2110,1838,-2090,1908,-2096,1917,-2086,1908,-2068),
    (1617,3030,1667,3032,1723,3002,1813,2994,1836,3018,1883,3020,1915,3041,1950,3095,1964,3285,
     1953,3296,1954,3298,1981,3313,1982,3312,2006,3257,2004,3117,1980,3073,1978,3028,1954,3005,
     1883,2968,1756,2962,1699,2972,1616,3012,1616,3029),
    (1854,3158,1856,3157,1856,3107,1855,3106,1749,3112,1726,3102,1678,3111,1632,3175,1632,3232,
     1683,3268,1867,3264,1892,3242,1890,3183,1889,3182,1862,3182,1830,3234,1708,3228,1686,3199,
     1695,3139,1760,3132),
    (1649,346,1652,347,1737,281,1737,279,1648,211,1645,212,1634,262),
    (2092,-4902,2104,-4963,2090,-4981,2013,-5004,1999,-4994,1914,-5006,1866,-4986,1778,-5012,1700,-4970,
     1692,-4819,1668,-4758,1683,-4703,1711,-4698,1735,-4720,1868,-4703,1880,-4678,1855,-4644,1856,-4641,
     1955,-4615,1994,-4535,2036,-4530,2050,-4558,2025,-4609,2045,-4628,2082,-4610,2141,-4628,2152,-4614,
     2242,-4602,2243,-4602,2256,-4656,2255,-4657,2230,-4661,2204,-4690,2141,-4686,2043,-4648,1936,-4652,
     1901,-4690,1922,-4720,2081,-4724,2108,-4749),
    (2048,-4931,2048,-4908,2027,-4888,1912,-4892,1911,-4886,1992,-4848,2027,-4867,2048,-4843,2039,-4772,
     1993,-4744,1822,-4742,1786,-4793,1786,-4815,1835,-4821,1836,-4821,1834,-4864,1760,-4924,1758,-4944,
     1827,-4946,1854,-4930,1941,-4968,2024,-4956),
    (1772,-257,1670,-278,1668,-277,1670,-236,1698,-222,1773,-252),
    (1820,2132,1786,2096,1711,2094,1709,2098,1746,2134,1746,2167,1747,2167,1880,2186,1882,2185,
     1882,2158,1856,2134),
    (1963,-6312,1861,-6314,1860,-6313,1860,-6295,1861,-6295,1928,-6284,2001,-6298,2009,-6288,1976,-6245,
     1904,-6232,1806,-6246,1794,-6259,1803,-6357,1881,-6384,1880,-6389,1747,-6398,1746,-6397,1736,-6239,
     1764,-6207,1831,-6196,1867,-6216,1926,-6207,2002,-6095,2002,-6068,2044,-6033,2048,-6035,2034,-6132,
     1984,-6191,1982,-6214,2017,-6244,2055,-6238,2106,-6272,2091,-6395,2091,-6396,1946,-6404,1945,-6397,
     2012,-6389,2033,-6350),
    (1902,2488,1902,2492,1903,2492,1904,2499,1870,2528,1870,2564,1896,2590,1947,2592,1947,2591,
     1958,2510,1911,2486,1920,2472,1987,2476,2116,2426,2117,2425,2092,2377,2077,2233,2077,2232,
     1852,2242,1851,2246,1866,2262,1982,2268,2015,2260,2048,2282,2048,2298,2017,2316,1834,2308,
     1815,2307,1802,2255,1815,2245,1814,2242,1785,2228,1760,2250,1764,2426,1751,2437,1752,2442,
     1801,2444,1902,2481,1902,2485),
    (2048,2345,2039,2372,1854,2374,1853,2378,1881,2404,2039,2402,2050,2431,2042,2438,1918,2452,
     1807,2425,1816,2386,1804,2343,1835,2316,2040,2336),
    (1998,1358,2054,1437,2056,1460,2082,1475,2110,1452,2108,1414,2049,1377,2027,1345,2057,1328,
     2140,1334,2165,1298,2164,1295,2090,1278,1950,1315,1882,1377,1836,1385,1799,1431,1802,1435,
     1862,1416,1906,1418,1929,1440,1940,1506,1929,1529,1931,1532,2012,1536,2034,1558,2048,1677,
     2029,1694,1974,1690,1891,1555,1829,1516,1755,1502,1753,1505,1780,1543,1840,1557,1908,1649,
     1899,1687,1831,1694,1793,1717,1794,1721,1856,1736,1938,1718,2099,1728,2126,1716,2112,1625,
     2053,1531,1994,1484,1994,1453,1947,1385,1977,1356),
    (2224,-847,2248,-820,2250,-778,2229,-760,1813,-762,1813,-761,1802,-688,1816,-607,1803,-597,
     1804,-592,2174,-584,2232,-600,2281,-586,2293,-596,2375,-588,2402,-612,2420,-926,2379,-942,
     2357,-920,2273,-940,2237,-906),
    (2006,-628,1997,-618,1904,-626,1882,-649,1882,-692,1925,-720,2268,-714,2294,-749,2292,-852,
     2334,-879,2366,-856,2368,-697,2324,-636,2244,-642,2185,-624),
    (1825,4132,1814,4180,1815,4182,1850,4184,1918,4258,1943,4260,2114,4178,2114,4143,2113,4143,
     2085,4140,2019,4180,1964,4190,1897,4176,1827,4131),
    (2043,-4201,2014,-4204,1988,-4167,2002,-4042,1969,-4012,1871,-4024,1844,-4001,1858,-3937,1844,-3926,
     1848,-3811,1849,-3811,1960,-3796,1982,-3771,1970,-3722,1971,-3721,2025,-3714,2086,-3780,2109,-3778,
     2158,-3809,2232,-3889,2205,-3980,2180,-4009,2129,-4030,2069,-4024,2046,-4049,2044,-4201),
    (2038,-3853,2036,-3888,2060,-3909,2048,-3961,2081,-3990,2137,-3983,2150,-3949,2113,-3904,2137,-3865,
     2095,-3824,2060,-3828),
    (1915,-3954,1935,-3983,1992,-3954,1981,-3913,1936,-3929),
    (1904,-3847,1902,-3880,1937,-3898,1958,-3895,1980,-3869,1971,-3827),
    (2025,-1911,2024,-1913,1987,-1917,1975,-1954,1972,-1955,1909,-1910,1898,-1836,1938,-1807,1941,-1808,
     1953,-1855,2011,-1885),
    (1966,-149,1965,-145,2026,-92,2028,-63,1981,-55,1980,-55,1980,-31,1911,56,1912,59,
     1986,66,2058,47,2116,-5,2184,-22,2215,-10,2203,11,2204,11,2240,38,2228,94,
     2229,95,2257,98,2284,75,2258,-8,2270,-78,2241,-92,2225,-79,2250,-30,2241,-16,
     2209,-50,2116,-34,2091,-104,2031,-156),
    (2173,-7531,2131,-7540,2101,-7513,2101,-7511,2116,-7496,2118,-7354,2109,-7344,1918,-7390,1915,-7388,
     1931,-7342,1983,-7306,2071,-7316,2106,-7300,2098,-7065,2113,-7048,2155,-7055,2156,-7055,2152,-7295,
     2162,-7316,2352,-7337,2353,-7340,2312,-7389,2271,-7396,2209,-7354,2186,-7357,2164,-7387,2162,-7410,
     2188,-7432),
    (1923,-7093,1989,-7082,2054,-7139,2028,-7210,2053,-7247,2051,-7250,1957,-7252,1956,-7251,1956,-7218,
     1996,-7186,1996,-7164,1920,-7124,1922,-7093),
    (2103,-2296,2101,-2298,1927,-2271,1928,-2264,2089,-2256),
    (1976,2168,2016,2184,2121,2133,2133,2096,2130,2094,2046,2113,1975,2165),
    (2171,2538,2197,2527,2208,2491,2193,2478,2113,2506,2055,2504,1983,2534,1983,2539,2034,2554,
     2091,2534),
    (2290,-6010,2322,-6019,2323,-6022,2256,-6099,2139,-6118,2137,-6115,2154,-6083,2265,-6065),
    (2247,2709,2245,2706,2207,2704,2170,2726,2170,2727,2183,2765,2221,2778,2237,2765,2224,2742),
    (2271,271,2269,271,2246,294,2186,301,2185,303,2212,344,2237,346,2286,314,2286,286),
    (2227,-5531,2224,-5530,2198,-5465,2226,-5435,2254,-5430,2256,-5431,2256,-5485),
    (2477,3572,2478,3574,2515,3588,2593,3516,2618,3518,2619,3511,2558,3496,2534,3507),
    (2911,4798,2876,4755,2876,4686,2884,4677,2982,4660,3100,4664,3111,4675,3114,4675,3128,4651,
     3116,4608,3146,4551,3210,4544,3278,4567,3280,4565,3280,4541,3244,4477,3187,4464,3152,4495,
     3099,4512,2970,4530,2913,4518,2881,4558,2827,4536,2672,4542,2526,4518,2525,4518,2514,4553,
     2526,4566,2617,4568,2660,4579,2680,4599,2658,4648,2702,4749,2631,4756,2610,4736,2584,4734,
     2583,4734,2572,4770,2572,4771,2654,4796,2755,4787,2756,4786,2710,4590,2739,4572,2803,4564,
     2911,4625,2892,4651,2847,4671,2836,4714,2849,4799,2849,4800,2909,4802),
    (2937,4546,2992,4558,3035,4540,3077,4540,3115,4559,3023,4644,2941,4642,2929,4601,2908,4590,
     2908,4574),
    (3054,4058,3024,3998,3033,3981,3064,3972,3170,3976,3183,3999,3188,3998,3188,3950,3163,3926,
     3105,3946,3051,3944,3017,3964,2969,3953,2977,3916,3019,3888,3143,3882,3145,3879,3130,3854,
     2977,3868,2966,3841,2998,3814,3109,3808,3110,3807,3110,3781,3050,3768,2986,3776,2976,3758,
     2997,3719,3028,3712,3193,3718,3260,3742,3286,3730,3286,3704,3262,3684,3262,3661,3261,3660,
     3125,3666,3060,3684,2883,3678,2871,3688,2785,3684,2727,3649,2726,3650,2713,3677,2714,3678,
     2783,3724,2862,3716,2938,3729,2969,3768,2960,3784,2883,3772,2857,3796,2858,3799,2936,3811,
     2936,3857,2874,3876,2831,3874,2729,3785,2725,3788,2771,3878,2819,3925,2820,3925,2865,3894,
     2917,3896,2938,3914,2938,3942,2919,3960,2764,3944,2734,3954,2712,3915,2700,3789,2666,3735,
     2666,3702,2572,3643,2571,3643,2523,3689,2523,3691,2649,3810,2672,3946,2662,3977,2675,3991,
     2711,3972,2833,3986,2843,3976,2950,3980,3004,4041,3004,4058,2985,4076,2878,4072,2857,4054,
     2845,4010,2844,4010,2806,4019,2806,4052,2787,4070,2642,4034,2640,4035,2640,4073,2743,4108,
     2865,4102,2896,4120,2884,4172,2911,4187,2999,4106,3098,4108,3198,4092,3223,4069,3223,4067,
     3207,4052),
    (2653,5568,2561,5568,2559,5570,2573,5606,2651,5606,2728,5647,2770,5685,2761,5720,2644,5710,
     2606,5719,2605,5722,2630,5758,2797,5760,2822,5748,2810,5668,2882,5621,2888,5628,2890,5725,
     2878,5746,2892,5769,2925,5780,3001,5782,3011,5790,3020,5838,3009,5870,3011,5872,3047,5872,
     3081,5840,3103,5793,3141,5784,3177,5805,3232,5752,3232,5590,3210,5580,3210,5539,3207,5537,
     3141,5566,3091,5566,3080,5540,3090,5479,3056,5414,3055,5413,3029,5425,3006,5539,3027,5558,
     3020,5564,2923,5562,2898,5574,2900,5594,2881,5612,2849,5612,2827,5632,2788,5621,2796,5433,
     2784,5410,2783,5409,2745,5432,2734,5485,2746,5496,2746,5563,2728,5599),
    (3013,5744,2929,5752,2920,5707,2937,5692,3035,5702,3054,5693,3064,5712,3066,5713,3111,5684,
     3151,5684,3171,5702,3182,5738,3153,5756,3047,5764),
    (3172,5594,3180,5602,3180,5629,3150,5666,3068,5664,3060,5657,3069,5620,3099,5594),
    (3049,5619,3022,5674,2927,5672,2908,5655,2917,5618,2947,5602,3032,5602),
    (2643,4858,2596,4890,2596,4915,2644,4928,2713,4897,2725,4873,2699,4850),
    (2720,5375,2720,5339,2674,5327,2639,5275,2634,5276,2634,5353,2718,5376),
    (2723,5878,2798,5850,2828,5859,2851,5891,2856,5890,2856,5813,2855,5812,2663,5831,2662,5832,
     2675,5878),
    (2736,3295,2722,3292,2721,3292,2710,3350,2710,3456,2725,3470,2751,3459,2774,3415,2762,3339),
    (2789,3009,2716,3062,2719,3089,2720,3090,2769,3079,2793,3012),
    (2932,4835,2794,4822,2781,4847,2782,4848,2840,4872,2933,4840),
    (3203,4822,3079,4839,3067,4869,2982,4899,2939,4936,2923,4928,2933,4909,2920,4897,2850,4884,
     2848,4885,2848,4953,2849,4953,2960,4966,2982,5006,3007,5008,3052,4968,3161,4960,3172,4925,
     3140,4892,3140,4866,3159,4848,3192,4850,3205,4825),
    (3022,4931,3061,4896,3090,4898,3109,4915,3090,4941,3051,4950),
    (3135,3256,3215,3205,3248,3163,3213,3008,3212,3008,3121,3036,3032,3042,2986,3107,2986,3183,
     3009,3227,3057,3252),
    (3111,3074,3163,3118,3174,3157,3111,3214,3091,3214,3037,3170,3026,3131,3068,3083),
    (3065,4802,3066,4806,3115,4806,3150,4786,3150,4730,3126,4708,3089,4706,3057,4726,3024,4726,
     3009,4751,3011,4754,3100,4746,3109,4761),
    (3470,4307,3467,4308,3454,4352,3477,4397,3503,4411,3504,4410,3536,4357,3620,4342,3653,4382,
     3680,4373,3680,4337,3646,4282,3598,4282,3566,4323,3515,4340),
    (3874,3978,3924,3962,4270,3984,4282,3959,4270,3944,4002,3946,3983,3919,4055,3864,4076,3864,
     4110,3824,4301,3810,4348,3791,4348,3766,4301,3730,4235,3728,4117,3786,4063,3784,3997,3846,
     3975,3916,3945,3944,3893,3942,3851,3912,3830,3781,3891,3774,3948,3799,3951,3796,3916,3726,
     3882,3726,3851,3696,3841,3662,3803,3660,3758,3693,3780,3737,3780,3819,3790,3831,3781,3888,
     3749,3916,3675,3914,3643,3892,3608,3890,3593,3917,3630,3951,3686,3964,3771,3956,3800,3986,
     3802,4107,3780,4158,3791,4192,3792,4192,3902,4176,4161,4194,4175,4181,4175,4180,4143,4128,
     4165,4098,4164,4094,3882,4076,3874,4067,3883,4022,3923,4024,3956,4044,4001,4026,4130,4040,
     4143,4015,4141,4012,3901,4004,3883,4013),
    (4020,4118,4105,4112,4132,4138,4115,4154,3988,4140,3935,4148,3916,4130,3916,4112,3946,4096),
    (3901,4715,3868,4756,3849,4756,3830,4738,3820,4575,3798,4535,3798,4507,3821,4476,3820,4473,
     3793,4470,3767,4493,3767,4495,3780,4506,3768,4667,3780,4680,3780,4745,3742,4754,3733,4733,
     3621,4679,3608,4692,3608,4716,3632,4737,3706,4769,3768,4839,3759,4875,3673,4885,3672,4885,
     3672,4911,3759,4943,3781,5014,3782,5014,3819,5005,3830,4942,3850,4915,3907,4905,3907,4899,
     3850,4889,3830,4868,3830,4852,3873,4812,3916,4742,3904,4716),
    (3848,5575,3825,5596,3807,5596,3798,5588,3798,5381,3786,5366,3760,5366,3738,5389,3748,5547,
     3710,5554,3668,5545,3647,5524,3610,5535,3610,5570,3686,5611,3716,5649,3716,5695,3642,5713,
     3642,5749,3738,5771,3738,5878,3761,5901,3762,5901,3788,5878,3798,5770,3828,5743,3872,5733,
     3872,5717,3871,5716,3796,5714,3788,5707,3809,5642,3863,5591,3863,5589,3849,5575),
    (3625,2018,3612,2074,3647,2155,3685,2179,3687,2178,3698,2099,3676,2065,3676,2031,3626,2018),
    (4002,-1096,4003,-1097,3968,-1159,3968,-1239,3944,-1290,3942,-1291,3914,-1268,3914,-1174,3936,-1081,
     3894,-1020,3864,-1022,3842,-1045,3842,-1089,3866,-1169,3739,-1274,3727,-1357,3689,-1373,3687,-1371,
     3674,-1265,3686,-1251,3686,-1012,3675,-959,3629,-951,3617,-925,3618,-924,3667,-896,3758,-888,
     3840,-903,3874,-956,3905,-954,3973,-902,4010,-898,4012,-899,4012,-950,3956,-999,3967,-1076),
    (3780,-1160,3800,-1137,3800,-1118,3748,-1081,3728,-1102,3728,-1132,3759,-1162),
    (3748,-1035,3800,-1000,3800,-970,3781,-950,3750,-954,3728,-976,3728,-1018),
    (3964,1263,3953,1237,3828,1207,3795,1171,3792,1171,3777,1196,3777,1197,3812,1233,3812,1267,
     3813,1268,3892,1262,3912,1284,3922,1390,3903,1408,3872,1394,3825,1424,3806,1424,3787,1395,
     3831,1353,3831,1351,3808,1328,3808,1306,3772,1290,3749,1299,3717,1254,3691,1265,3678,1301,
     3755,1380,3724,1418,3623,1412,3622,1413,3622,1471,3636,1496,3695,1500,3818,1453,3851,1424,
     3914,1449,3934,1481,3923,1520,3903,1537,3882,1526,3837,1556,3691,1558,3690,1559,3690,1583,
     3712,1607,3712,1641,3713,1641,3761,1646,3849,1564,3913,1568,3934,1620,3922,1674,3923,1675,
     3962,1680,3986,1645,3986,1592,4005,1574,4029,1576,4030,1575,4030,1547,3974,1533,3974,1504,
     4053,1466,4052,1461,3996,1447,3964,1403),
    (3801,2291,3801,2292,3836,2294,3858,2325,3902,2339,3978,2397,4043,2462,4088,2540,4125,2542,
     4126,2540,4116,2507,4212,2419,4333,2373,4346,2317,4322,2290,4275,2288,4222,2306,4058,2276,
     3989,2305,3978,2344,3927,2302,3850,2298,3842,2280,3864,2229,3864,2186,3886,2166,3873,2032,
     3869,2031,3834,2075,3834,2213,3795,2229,3774,2196,3647,2213,3636,2247,3690,2294,3690,2335,
     3623,2418,3625,2422,3682,2424,3780,2523,3817,2538,3830,2526,3830,2500,3752,2421,3711,2399,
     3740,2352,3770,2354,3847,2432,3874,2423,3874,2386,3828,2339,3710,2270,3710,2252,3729,2234,
     3791,2238),
    (4113,2340,4166,2322,4218,2335,4218,2362,4111,2438,4092,2438,4061,2395,4007,2361,4016,2336),
    (4214,-94,4214,-121,4211,-123,4155,-95,4134,-125,4134,-156,4214,-228,4214,-255,4180,-269,
     4180,-310,4246,-369,4350,-418,4337,-479,4266,-498,4232,-489,4152,-430,4107,-421,4096,-392,
     4044,-439,3918,-462,3816,-436,3714,-446,3643,-427,3629,-401,3654,-375,3768,-343,3847,-258,
     3902,-143,3902,-101,3812,-75,3811,-73,3823,-47,3907,-28,3941,-46,4121,-32),
    (3944,-194,4031,-252,4105,-268,4116,-215,4070,-163,4082,-108,4039,-80,3976,-86,3954,-108),
    (4016,-283,3929,-237,3897,-270,3887,-316,3829,-366,3820,-409,3827,-416,3939,-406,4017,-367,
     4047,-322),
    (3673,4426,3649,4504,3652,4506,3711,4495,3712,4494,3701,4429,3674,4426),
    (4106,720,4162,736,4254,707,4254,706,4243,668,4194,664,4141,682,4119,668,4041,686,
     4020,665,4031,637,4285,480,4354,474,4378,451,4355,390,4271,384,4260,434,4231,401,
     4171,431,4149,476,4027,596,3997,583,3941,470,3874,419,3817,392,3726,384,3667,403,
     3654,475,3657,477,3705,446,3735,450,3815,488,3848,492,3935,574,3968,640,3948,668,
     3883,662,3796,635,3771,609,3770,609,3713,662,3655,656,3654,658,3667,730,3692,744,
     3749,704,3882,726,3948,720,3968,751,3956,828,3956,829,4018,846,4042,811,4044,735,
     4052,726),
    (3989,-3562,3887,-3564,3779,-3613,3778,-3612,3764,-3586,3777,-3546,3824,-3493,3812,-3423,3827,-3405,
     3828,-3405,3902,-3472,3902,-3508,3921,-3528,3976,-3520,3998,-3497,3986,-3400,4037,-3380,4088,-3436,
     4099,-3518,4249,-3510,4250,-3511,4250,-3540,4225,-3558,4074,-3564,4064,-3575,4075,-3628,4239,-3620,
     4250,-3660,4249,-3662,4075,-3672,4064,-3741,4085,-3760,4307,-3744,4317,-3754,4364,-3736,4402,-3745,
     4402,-3785,4366,-3827,4260,-3854,4165,-3806,4120,-3798,3659,-3846,3657,-3843,3696,-3785,3745,-3766,
     3988,-3748,3998,-3737,3998,-3692,3978,-3672,3812,-3668,3811,-3664,3826,-3648,3999,-3627,4010,-3581),
    (3981,3208,4021,3210,4072,3251,4063,3286,4031,3286,4030,3287,4030,3334,4076,3358,4120,3338,
     4184,3352,4251,3344,4328,3315,4328,3314,4307,3206,4228,3148,4184,3169,4159,3203,4161,3206,
     4217,3198,4246,3227,4235,3286,4205,3304,4186,3302,4023,3150,4000,3158,3957,3135,3954,3137,
     3954,3190,3914,3227,3842,3164,3842,3136,3883,3110,4119,3110,4208,3134,4254,3061,4254,2965,
     4234,2943,4234,2920,4188,2874,4153,2872,4121,2892,3979,2886,3967,2896,3793,2876,3758,2908,
     3768,3098,3749,3116,3695,3104,3680,3117,3715,3311,3892,3360,3972,3353,3973,3351,3948,3314,
     3849,3308,3765,3285,3744,3236,3753,3198,3815,3200,3867,3223,3890,3266,3915,3268),
    (4163,3028,4190,3047,4151,3091,4131,3082,4119,3092,4036,3088,4026,3078,4026,3039,4046,3012),
    (4141,2922,4171,2941,4162,2959,4118,2967,4096,2996,4058,2994,4038,2956,4046,2938,4089,2940),
    (3964,3027,3964,3076,3945,3094,3850,3090,3842,3081,3842,3052,3872,3026,3956,3018),
    (3943,3000,3862,2996,3852,2986,3852,2948,3872,2930,3925,2922,3954,2944),
    (4361,-4429,4360,-4432,4310,-4453,4278,-4491,4278,-4574,4324,-4614,4407,-4629,4408,-4629,4408,-4683,
     4334,-4706,4296,-4700,4215,-4624,4182,-4629,4148,-4671,4087,-4704,4030,-4700,3993,-4743,3991,-4743,
     3967,-4718,3943,-4650,3865,-4661,3853,-4687,3817,-4704,3744,-4714,3682,-4697,3682,-4696,3693,-4653,
     3802,-4637,3824,-4611,3812,-4482,3790,-4462,3729,-4458,3728,-4457,3728,-4415,3729,-4415,3802,-4404,
     3834,-4365,3834,-4243,3848,-4226,3956,-4212,4239,-4224,4266,-4246,4266,-4347,4242,-4409,4251,-4416,
     4333,-4406),
    (3876,-4438,3854,-4463,3844,-4621,3872,-4626,3908,-4560,3909,-4559,3945,-4579,3976,-4542,3965,-4523,
     3906,-4507,3906,-4475,3907,-4475,3947,-4470,4020,-4536,4020,-4683,4039,-4690,4141,-4594,4093,-4538,
     4094,-4535,4120,-4532,4143,-4503,4146,-4503,4158,-4526,4189,-4523,4199,-4490,4175,-4480,4176,-4475,
     4247,-4467,4257,-4446,4200,-4416,4210,-4341,4179,-4312,4147,-4315,4135,-4368,4134,-4368,4011,-4345,
     4011,-4339,4071,-4331,4081,-4309,4073,-4302,3912,-4300,3903,-4321,3949,-4351,3948,-4354,3889,-4375,
     3879,-4397,3887,-4404,4099,-4400,4148,-4419,4148,-4437,4147,-4438,4087,-4434,4050,-4452,4015,-4432),
    (4190,-4290,4210,-4266,4200,-4248,4126,-4270,4146,-4296),
    (3799,-2731,3883,-2709,3892,-2665,3885,-2658,3772,-2672,3762,-2682,3750,-2810,3762,-2820,3762,-2904,
     3793,-2934,3872,-2924,3892,-2901,3892,-2868,3860,-2838,3802,-2832,3787,-2805,3789,-2802,3921,-2800,
     3948,-2822,3948,-2882,3964,-2889,4008,-2815,4033,-2693,4114,-2682,4124,-2672,4124,-2616,4103,-2598,
     3985,-2610,3983,-2607,3998,-2579,4163,-2560,4175,-2570,4359,-2560,4372,-2599,4360,-2616,4301,-2610,
     4276,-2626,4209,-2598,4178,-2624,4189,-2698,4290,-2686,4304,-2711,4316,-2913,4305,-2939,4264,-2944,
     4240,-2909,4250,-2744,4197,-2717,4178,-2739,4178,-2836,4166,-2847,4178,-2990,4128,-3033,4124,-3031,
     4124,-2837,4136,-2813,4125,-2746,4093,-2716,4062,-2730,4062,-2800,4039,-2886,3991,-2918,3955,-2910,
     3922,-2950,3744,-2970,3706,-2923,3718,-2780,3696,-2626,3768,-2593,3800,-2555,3800,-2531,3801,-2531,
     3830,-2526,3876,-2604,3909,-2600,3946,-2622,3946,-2695,3910,-2750,3800,-2737),
    (4589,-1742,4547,-1757,4515,-1842,4434,-1838,4399,-1879,4398,-1879,4341,-1826,4320,-1828,4288,-1897,
     4290,-1993,4289,-1994,4082,-1992,4060,-2016,4050,-2147,4049,-2148,4011,-2150,3972,-2130,3984,-2011,
     3953,-1982,3838,-2006,3756,-2002,3720,-1957,3732,-1777,3734,-1776,3838,-1800,3961,-1777,3973,-1706,
     4010,-1677,4011,-1677,4047,-1722,4059,-1780,4091,-1808,4112,-1806,4143,-1771,4132,-1750,4145,-1723,
     4259,-1677,4305,-1589,4310,-1590,4300,-1686,4334,-1716,4334,-1752,4411,-1810,4430,-1808,4486,-1733,
     4534,-1716,4555,-1725,4598,-1677,4665,-1657,4676,-1627,4651,-1604,4652,-1600,4688,-1598,4733,-1546,
     4784,-1565,4784,-1613,4831,-1678,4772,-1758,4746,-1760,4733,-1737,4691,-1720,4661,-1723,4650,-1789,
     4663,-1812,4650,-1828,4599,-1821,4598,-1820,4608,-1759),
    (4776,-1638,4767,-1608,4738,-1612,4695,-1646,4737,-1695,4755,-1683),
    (4226,-1814,4172,-1820,4150,-1846,4081,-1842,4047,-1866,4038,-1932,4093,-1960,4214,-1946,4236,-1922,
     4246,-1843),
    (3962,-1950,3984,-1927,3984,-1860,3941,-1820,3840,-1832,3796,-1891,3796,-1924,3829,-1952),
    (4272,-5988,4259,-6033,4215,-6052,4225,-6083,4282,-6098,4391,-6094,4393,-6097,4366,-6144,4272,-6134,
     4250,-6160,4238,-6249,4190,-6321,4190,-6342,4212,-6362,4271,-6366,4298,-6388,4298,-6430,4257,-6453,
     4137,-6344,4055,-6356,3995,-6303,3964,-6320,3976,-6393,3961,-6410,3824,-6379,3823,-6376,3862,-6328,
     3910,-6334,3920,-6321,3920,-6299,3884,-6253,3884,-6140,3863,-6120,3730,-6167,3728,-6165,3728,-6110,
     3767,-6090,3849,-6090,3860,-6054,3848,-5979,3862,-5960,3913,-5954,3970,-5982,4066,-5942,4115,-5972,
     4186,-5962,4272,-5987),
    (4138,-6044,4192,-6024,4173,-5996,4095,-6020,4104,-6039),
    (4160,-6306,4182,-6281,4182,-6118,4137,-6090,4041,-6092,3981,-6064,3926,-6060,3904,-6087,3904,-6122,
     3925,-6142,3997,-6118,4032,-6162,4117,-6162,4118,-6163,4118,-6207,4117,-6208,4034,-6208,4025,-6230,
     4083,-6257,4095,-6304),
    (3904,-6023,3914,-6042,3992,-6042,4002,-6031,3991,-6000,3914,-6011),
    (3983,-6152,3939,-6171,3928,-6258,3948,-6275,3980,-6248,3992,-6161),
    (3875,-5666,3801,-5676,3799,-5672,3838,-5624,3874,-5620,3894,-5595,3894,-5571,3848,-5515,3837,-5381,
     3741,-5371,3740,-5371,3740,-5339,3741,-5338,3826,-5340,3848,-5313,3836,-5228,3837,-5226,3932,-5224,
     3953,-5189,3933,-5170,3806,-5201,3770,-5267,3742,-5272,3741,-5272,3728,-5208,3753,-5138,3755,-5137,
     3793,-5158,3968,-5144,3992,-5105,4042,-5098,4043,-5098,4055,-5133,4089,-5152,4301,-5134,4315,-5146,
     4328,-5208,4315,-5250,4222,-5361,4222,-5397,4258,-5453,4236,-5595,4296,-5697,4296,-5751,4292,-5753,
     4146,-5623,4077,-5584,4040,-5590,4029,-5569,3936,-5682,3897,-5686),
    (4271,-5190,4253,-5163,4207,-5180,4138,-5178,4128,-5189,4139,-5220,4242,-5216,4252,-5215),
    (4184,-5274,4228,-5268,4250,-5243,4240,-5225,4166,-5248),
    (4204,-5293,4166,-5310,4185,-5335,4213,-5322),
    (4146,-5350,4145,-5350,4133,-5292,4105,-5306,4117,-5340,4116,-5341,4062,-5350,4061,-5349,4048,-5235,
     4070,-5198,4018,-5182,3984,-5187,3962,-5213,3962,-5239,3938,-5267,3950,-5326,3937,-5355,3879,-5388,
     3889,-5418,4006,-5400,4088,-5426,4099,-5424,4194,-5411,4213,-5386,4182,-5344),
    (4083,-5558,4093,-5577,4123,-5582,4155,-5566,4146,-5549,4113,-5542),
    (4069,-5503,4132,-5481,4132,-5462,4099,-5432,4058,-5450),
    (3919,-5525,3954,-5473,3944,-5443,3891,-5462,3902,-5494,3879,-5535,3887,-5542),
    (3762,2035,3758,2035,3734,2091,3734,2159,3774,2173,3775,2171,3786,2094),
    (3872,-6827,3872,-6775,3899,-6743,3900,-6743,3964,-6786,3964,-6849,3995,-6856,4020,-6839,4021,-6840,
     4069,-6907,4113,-6875,4172,-6791,4184,-6715,4171,-6703,4171,-6702,4186,-6685,4214,-6680,4215,-6680,
     4251,-6814,4270,-6811,4294,-6781,4390,-6767,4402,-6750,4449,-6756,4459,-6729,4487,-6724,4535,-6780,
     4560,-6776,4562,-6777,4551,-6876,4546,-6877,4509,-6794,4478,-6823,4408,-6847,4432,-6980,4422,-7073,
     4360,-7175,4336,-7179,4311,-7211,4274,-7190,4225,-7212,4201,-7190,4177,-7194,4113,-7137,4113,-7136,
     4129,-7115,4202,-7156,4245,-7136,4200,-7059,4167,-7054,4129,-7072,4102,-7034,4125,-6978,4147,-6961,
     4126,-6906,4072,-6915,4058,-6917,4024,-6973,4050,-7123,4021,-7156,3972,-7138,3827,-7176,3788,-7127,
     3800,-7046,3762,-6870,3762,-6869,3828,-6846,3851,-6854),
    (4346,-6836,4377,-6831,4387,-6797,4358,-6792,4336,-6818),
    (4242,-6975,4255,-7027,4250,-7029,4216,-6997,4206,-7043,4264,-7120,4283,-7117,4295,-7052,4319,-7034,
     4328,-6985,4272,-6935),
    (4317,-6892,4328,-6843,4295,-6814,4236,-6838,4202,-6830,4169,-6932,4199,-6949,4246,-6892),
    (4004,-7076,3981,-7031,3912,-7006,3866,-7027,3844,-7053,3855,-7099,3912,-7114,3982,-7103),
    (3992,-6974,3992,-6900,3959,-6882,3854,-6899,3832,-6927,3843,-6984,3900,-6974,3948,-6992),
    (3785,-7580,3803,-7559,3804,-7559,3892,-7639,3880,-7707,3901,-7726,3922,-7723,3946,-7681,3944,-7563,
     3945,-7563,3988,-7556,3990,-7557,3990,-7674,3998,-7683,4018,-7668,4018,-7643,4057,-7593,4086,-7606,
     4087,-7607,4050,-7667,4062,-7743,4038,-7773,4038,-7841,4036,-7842,4000,-7834,3978,-7863,3978,-8045,
     3963,-8065,3959,-8064,3922,-7948,3934,-7856,3924,-7848,3878,-7869,3790,-7951,3762,-7925,3775,-7879,
     3886,-7833,3934,-7762,3921,-7741,3895,-7732,3876,-7726,3827,-7746,3811,-7733,3811,-7731,3860,-7696,
     3860,-7674,3825,-7654,3813,-7604,3785,-7581),
    (4103,5718,4207,5708,4242,5688,4242,5570,4255,5559,4255,5557,4232,5536,4232,5485,4189,5475,
     4181,5459,4253,5411,4282,5375,4324,5415,4327,5414,4338,5379,4326,5366,4252,5357,4242,5335,
     4237,5336,4227,5376,4207,5394,4185,5383,4182,5385,4182,5406,4131,5444,4121,5473,4040,5480,
     4032,5464,4055,5436,4055,5435,3997,5390,3901,5378,3869,5357,3866,5359,3877,5405,3962,5437,
     3991,5464,3918,5530,3918,5692,3973,5716,4016,5716,4034,5733,4012,5800,4025,5883,4025,5884,
     4049,5884,4073,5862,4083,5824,4103,5806,4291,5808,4316,5796,4317,5794,4292,5760,4228,5760,
     4092,5788,4065,5743),
    (4081,5520,4113,5500,4174,5500,4192,5519,4172,5566,4182,5605,4153,5630,4076,5630,4075,5634,
     4101,5658,4152,5658,4159,5672,4089,5700,4019,5698,3970,5671,3991,5642,3991,5641,3968,5620,
     3968,5584,3987,5568,4092,5578,4127,5569,4126,5563,4028,5550,3976,5560,3959,5533,3987,5508),
    (4447,4658,4449,4654,4428,4633,4438,4532,4371,4497,4367,4500,4389,4565,4418,4576,4390,4618,
     4362,4618,4353,4599,4220,4564,4177,4625,4093,4692,4064,4681,4022,4641,3901,4586,3876,4608,
     3876,4633,3954,4655,4035,4715,3994,4763,3994,4787,3995,4788,4083,4780,4112,4810,4139,4812,
     4140,4810,4120,4728,4191,4681,4306,4654),
    (4044,4896,4054,4865,4020,4830,3952,4820,3951,4820,3940,4856,3940,4857,3996,4877,4013,4905,
     3997,4920,3932,4920,3917,4945,3919,4948,4027,4950,4047,5030,4048,5030,4084,5019,4169,4952,
     4233,4954,4279,4913,4266,4886,4241,4886,4167,4914,4052,4912),
    (4095,-6599,4120,-6635,4108,-6701,4121,-6725,4119,-6728,4018,-6720,3944,-6639,3944,-6610,3982,-6576,
     4033,-6568),
    (3967,2225,4125,2246,4135,2236,4224,2240,4248,2207,4248,2087,4224,2030,4112,2046,3981,2038,
     3954,2060,3966,2225),
    (3996,2086,4003,2078,4091,2094,4103,2084,4176,2088,4186,2098,4184,2190,4166,2208,4016,2210,
     3996,2190),
    (4274,1250,4237,1224,4200,1233,4200,1234,4220,1474,4201,1492,4151,1469,4140,1405,4073,1289,
     4002,1261,4000,1263,4000,1301,4078,1413,4066,1456,4088,1576,4078,1610,4078,1611,4156,1637,
     4233,1696,4270,1698,4295,1651,4225,1590,4139,1596,4130,1535,4149,1518,4403,1534,4404,1533,
     4404,1487,4379,1460,4303,1476,4284,1466),
    (4063,-1162,4027,-1081,4029,-1079,4055,-1076,4138,-1150,4138,-1189,4137,-1189,4099,-1194),
    (4218,-1308,4159,-1348,4111,-1354,4039,-1276,4041,-1272,4145,-1284,4164,-1262,4176,-1048,4155,-1030,
     4054,-1050,4028,-1038,4039,-987,4154,-976,4164,-966,4164,-877,4151,-853,4153,-850,4192,-848,
     4250,-926,4229,-973,4247,-990,4349,-980,4386,-1002,4387,-1004,4349,-1044,4238,-1032,4218,-1055,
     4228,-1179,4218,-1191),
    (4259,-7821,4260,-7819,4352,-7804,4378,-7841,4390,-7959,4366,-8003,4366,-8069,4365,-8070,4311,-8065,
     4310,-8065,4310,-7998,4288,-7978,4158,-7964,4098,-8040,4058,-8033,4041,-8006,4129,-7910,4141,-7842,
     4179,-7808,4233,-7813,4233,-7819,4206,-7823,4184,-7851,4184,-7874,4217,-7892,4262,-7885,4283,-7858),
    (4091,-7253,4120,-7248,4156,-7292,4204,-7298,4231,-7324,4229,-7328,4169,-7324,4133,-7432,4096,-7466,
     4057,-7472,4042,-7460,4042,-7366,4090,-7344,4078,-7284),
    (4303,-7651,4292,-7687,4313,-7706,4361,-7698,4463,-7761,4462,-7765,4362,-7784,4252,-7750,4143,-7770,
     4103,-7748,4103,-7745,4140,-7712,4140,-7671,4142,-7670,4179,-7678,4200,-7651,4188,-7614,4214,-7569,
     4266,-7558,4291,-7595,4352,-7624,4352,-7641),
    (4211,5206,4209,5205,4175,5225,4130,5287,4130,5361,4133,5363,4170,5340,4171,5339,4151,5299,
     4224,5252),
    (4131,4879,4145,4892,4235,4853,4247,4818,4244,4816,4166,4835,4131,4878),
    (4322,-6662,4416,-6672,4443,-6711,4440,-6715,4380,-6686,4306,-6710,4305,-6710,4281,-6637,4208,-6611,
     4208,-6553,4211,-6551,4250,-6573),
    (4252,-3145,4240,-3122,4265,-3057,4324,-3036,4375,-3068,4385,-3126,4434,-3169,4410,-3233,4410,-3294,
     4350,-3326,4317,-3299,4307,-3355,4256,-3362,4255,-3361,4240,-3228),
    (4400,-5498,4372,-5517,4371,-5517,4346,-5491,4369,-5385,4409,-5365,4412,-5367,4412,-5395,4376,-5439,
     4401,-5497),
    (4480,-1483,4481,-1485,4454,-1526,4407,-1530,4370,-1508,4369,-1506,4407,-1466),
    (4458,-563,4474,-576,4474,-646,4439,-663,4429,-685,4389,-690,4387,-688,4410,-629,4375,-597,
     4375,-596,4423,-531,4427,-532,4438,-574),
    (4547,-3042,4497,-3036,4448,-3004,4446,-2952,4487,-2934,4512,-2958,4512,-2993,4549,-3038),
    (5277,-4892,5274,-4893,5251,-4870,5046,-4888,5036,-4910,5049,-4933,5048,-4935,5020,-4940,5006,-4912,
     5017,-4888,4961,-4862,4893,-4860,4869,-4840,4766,-4866,4704,-4849,4702,-4553,4738,-4496,4739,-4495,
     4799,-4524,4845,-4518,4871,-4540,4895,-4648,4939,-4676,5123,-4674,5159,-4694,5238,-4682,5306,-4708,
     5344,-4704,5345,-4710,5309,-4727),
    (5018,-4708,4866,-4718,4830,-4672,4818,-4588,4797,-4568,4756,-4587,4746,-4755,4790,-4806,5008,-4824,
     5090,-4812,5136,-4830,5238,-4816,5258,-4791,5258,-4758,5237,-4738,5145,-4740,5120,-4718),
    (5411,3894,5304,3920,5032,3920,4990,3910,4956,3919,4932,3951,4940,4153,4929,4175,4930,4177,
     4999,4190,5009,4182,5090,4184,5118,4213,5109,4270,5067,4296,4985,4294,4974,4303,4959,4295,
     4969,4275,4956,4262,4817,4248,4791,4271,4791,4273,4879,4338,5203,4338,5224,4350,5267,4330,
     5351,4342,5361,4334,5453,4336,5494,4369,5495,4369,5552,4307,5541,4281,5506,4270,5308,4304,
     5261,4283,5252,4217,5281,4190,5405,4204,5439,4184,5450,4141,5440,4129,5444,3929),
    (5033,3960,5201,3966,5212,3956,5376,3952,5394,3978,5364,4024,5304,4012,5270,4021,5227,4051,
     5193,4113,5194,4114,5229,4128,5294,4060,5342,4062,5382,4100,5380,4148,5363,4164,5281,4162,
     5237,4139,5227,4150,5126,4146,5118,4139,5128,4090,5117,4058,5086,4025,5023,4013,5014,3975),
    (5212,4273,5193,4290,5167,4290,5138,4203,5155,4186,5184,4188,5202,4206),
    (5050,4051,5100,4101,5089,4147,5029,4154,5002,4125,5002,4058,5021,4040),
    (5011,5614,4969,5594,4924,5594,4923,5598,4957,5632,5049,5622,5098,5660,5098,5686,5090,5694,
     4892,5700,4880,5723,4878,5882,4913,5904,5326,5898,5348,5867,5331,5658,5329,5657,5352,5636,
     5354,5613,5335,5585,5393,5550,5494,5562,5571,5532,5570,5526,5525,5524,5455,5474,5351,5482,
     5267,5510,5033,5506,4981,5486,4899,5486,4813,5453,4811,5454,4800,5518,4801,5520,4865,5522,
     4927,5542,5196,5546,5266,5557,5283,5583,5255,5608,5172,5606,5163,5616,5101,5606,5091,5616,
     5054,5614,5050,5614,5046,5614),
    (5285,5686,5154,5684,5146,5677,5148,5652,5166,5634,5316,5636,5324,5644,5324,5655,5328,5657),
    (5134,5816,5163,5790,5203,5800,5215,5790,5282,5792,5300,5810,5300,5834,5272,5862,5142,5860,
     5134,5852),
    (5284,5714,5292,5722,5292,5756,5263,5774,5144,5772,5136,5764,5136,5730,5154,5712),
    (4948,5788,5078,5798,5096,5816,5096,5842,5057,5868,4976,5858,4945,5866,4928,5850,4928,5813),
    (5077,5712,5095,5755,5057,5780,5019,5780,4958,5761,4941,5744,4958,5719,4989,5710),
    (5172,5016,5240,5084,5250,5174,5282,5206,5306,5206,5330,5173,5320,5115,5328,5108,5462,5090,
     5506,5049,5488,4970,5490,4829,5398,4706,5291,4712,5204,4772,5204,4817,5207,4819,5282,4769,
     5353,4752,5400,4802,5418,4930,5448,4959,5439,5016,5408,5043,5288,5087,5279,5062,5228,5009,
     5174,4998,5143,5006,5137,4999,5146,4983,5150,4812,5139,4770,5116,4748,4969,4734,4938,4754,
     4906,4731,4861,4764,4848,4854,4805,4893,4805,4894,4848,4945,4836,5097,4841,5099,4873,5059,
     4911,5080,4951,5071,4960,5137,4992,5200,4993,5201,5039,5179,5050,5157,5042,5089,5059,5072,
     5112,5074,5154,5014),
    (4997,4962,5077,4964,5086,4990,5077,5018,5057,5034,4916,5022,4896,5005,4920,4876,4910,4827,
     4928,4810,5071,4794,5090,4813,5079,4908,5049,4926,4988,4914,4943,4923,4942,4923,4942,4938),
    (4880,2396,4836,2405,4811,2427,4811,2430,5049,2570,5085,2572,5086,2571,5086,2544,5034,2500,
     5048,2261,5035,2225,5011,2213,4974,2257,4994,2395,4973,2443,4957,2451,4936,2421),
    (5408,3135,5408,3152,5379,3168,5243,3172,5222,3162,5197,3171,5187,3214,5154,3232,5153,3234,
     5174,3266,5166,3281,5070,3237,5066,3242,5141,3316,5110,3345,5128,3479,5085,3530,5085,3531,
     5098,3544,5249,3550,5259,3540,5459,3548,5482,3539,5482,3511,5481,3510,5398,3508,5391,3492,
     5462,3465,5464,3421,5445,3372,5486,3354,5487,3353,5466,3301,5521,3240,5520,3236,5483,3234,
     5426,3286,5426,3316,5407,3334,5391,3334,5362,3213,5391,3188,5453,3210,5455,3210,5468,3166,
     5458,3135,5477,3120,5531,3122,5542,3087,5476,3040,5443,3058,5379,3046,5377,3049,5387,3069,
     5380,3076,5266,3082,5096,3114,4863,3104,4839,3091,4835,3094,4849,3131,4934,3155,4964,3187,
     4962,3246,4879,3303,4855,3336,4855,3337,4878,3360,5019,3366,5043,3357,5054,3320,5002,3288,
     5014,3178,5065,3142,5171,3136,5254,3110,5390,3116),
    (5414,3391,5414,3409,5394,3446,5378,3446,5357,3426,5348,3388,5397,3372),
    (5300,3362,5299,3364,5330,3397,5330,3445,5262,3450,5244,3402,5267,3361,5266,3361,5202,3316,
     5204,3260,5243,3232,5284,3244,5323,3236,5333,3287,5352,3296,5352,3334),
    (5283,3512,5275,3489,5310,3482,5326,3505),
    (5187,3364,5214,3384,5214,3439,5165,3446,5148,3428,5148,3380,5167,3362),
    (4865,-2657,4866,-2656,4892,-2640,4913,-2649,4921,-2619,4889,-2613,4888,-2613,4888,-2564,4841,-2523,
     4866,-2480,4957,-2470,5046,-2425,5109,-2340,5079,-2312,4934,-2340,4908,-2331,4908,-2330,4919,-2289,
     4979,-2282,5024,-2300,5183,-2282,5193,-2292,5282,-2260,5338,-2288,5450,-2264,5497,-2271,5498,-2271,
     5498,-2311,5496,-2312,5428,-2298,5284,-2302,5254,-2349,5244,-2429,5252,-2436,5386,-2456,5576,-2434,
     5603,-2482,5556,-2538,5454,-2548,5362,-2523,5307,-2472,5264,-2478,5242,-2504,5215,-2506,5214,-2504,
     5224,-2467,5217,-2460,5171,-2464,5137,-2434,5117,-2436,4952,-2570,4952,-2593,4931,-2616,4954,-2650,
     4940,-2678,4880,-2684),
    (5165,-2358,5142,-2385,5142,-2403,5181,-2410,5190,-2399,5188,-2322,5169,-2302,5151,-2305,5140,-2326),
    (5130,-3002,5153,-2927,5180,-2922,5181,-2922,5194,-2960,5162,-3025,5162,-3042,5162,-3050,5162,-3056,
     5215,-3082,5259,-3078,5321,-3037,5314,-3020,5256,-3026,5255,-3020,5301,-3003,5321,-2969,5303,-2952,
     5243,-2958,5242,-2957,5242,-2939,5243,-2939,5312,-2931,5356,-2853,5359,-2853,5418,-2930,5532,-2928,
     5533,-2933,5476,-2976,5466,-3056,5479,-3067,5479,-3070,5456,-3084,5456,-3104,5490,-3134,5506,-3419,
     5505,-3420,5436,-3418,5413,-3445,5408,-3444,5408,-3414,5442,-3387,5429,-3322,5353,-3274,5288,-3293,
     5234,-3357,5234,-3383,5231,-3385,5158,-3354,5157,-3353,5224,-3237,5224,-3191,5246,-3130,5235,-3100,
     5181,-3106,5146,-3088,5118,-3102,5129,-3142,5175,-3186,5174,-3189,5116,-3198,5096,-3221,5098,-3397,
     5073,-3429,5071,-3429,5044,-3391,5054,-3190,5045,-3182,5026,-3184,4958,-3263,4911,-3294,4851,-3300,
     4849,-3297,4885,-3241,4954,-3209,5007,-3157,4986,-3118,4909,-3128,4894,-3115,4905,-3085,4961,-3056,
     4926,-2980,4940,-2952,4941,-2952,4967,-2961,4992,-3007,4992,-3054,5033,-3081,5040,-3071,5028,-2931,
     5039,-2905,5077,-2900,5105,-2923,5105,-2924,5092,-2939,5094,-3043,5114,-3072,5143,-3069,5154,-3046),
    (5425,-3166,5406,-3137,5358,-3131,5357,-3128,5382,-3098,5428,-3104,5435,-3094,5416,-3066,5274,-3084,
     5265,-3094,5311,-3133,5310,-3137,5286,-3141,5267,-3164,5288,-3195,5299,-3262,5418,-3258,5437,-3236,
     5418,-3208,5327,-3206,5326,-3205,5326,-3187,5327,-3186,5406,-3188),
    (5045,-1634,5045,-1630,5094,-1612,5148,-1618,5179,-1582,5190,-1550,5167,-1488,5127,-1492,4971,-1600,
     4881,-1608,4853,-1585,4853,-1584,4878,-1555,4990,-1521,5025,-1494,5081,-1488,5198,-1410,5198,-1379,
     5154,-1318,5059,-1339,5050,-1359,5097,-1412,5095,-1416,5044,-1410,5020,-1386,5020,-1364,4951,-1313,
     4951,-1311,4999,-1270,5100,-1294,5166,-1286,5186,-1265,5184,-1208,5223,-1189,5224,-1190,5259,-1267,
     5291,-1286,5378,-1266,5455,-1270,5514,-1312,5514,-1339,5513,-1339,5487,-1342,5443,-1312,5388,-1306,
     5258,-1320,5250,-1329,5240,-1476,5264,-1588,5253,-1626,5208,-1666,5139,-1674),
    (4891,1438,5020,1446,5060,1489,5052,1504,4989,1500,4956,1475,4955,1475,4942,1488,4928,1681,
     4898,1730,4862,1728,4861,1733,4909,1760,5035,1768,5045,1794,4995,1810,4917,1806,4915,1809,
     4938,1846,5145,1858,5199,1884,5224,1848,5212,1824,5156,1830,5105,1817,5096,1768,5137,1752,
     5217,1745,5216,1738,5107,1742,5098,1716,5131,1695,5130,1690,5096,1688,5077,1670,5118,1624,
     5146,1626,5166,1645,5154,1688,5154,1689,5203,1704,5216,1691,5205,1589,5203,1587,5147,1618,
     5088,1603,5088,1588,5119,1560,5172,1562,5197,1528,5196,1526,5159,1512,5149,1522,5077,1516,
     5068,1489,5076,1483,5095,1494,5165,1487,5166,1487,5166,1470,5087,1432,5002,1416,4969,1392,
     4936,1400,4858,1384,4856,1385,4856,1412),
    (4970,1608,4979,1572,5040,1576,5058,1595,5049,1623,5009,1630),
    (4969,1674,4999,1648,5048,1661,5046,1676,5027,1694,4988,1692),
    (4993,1544,5000,1531,5036,1542,5028,1556),
    (4924,-4114,4924,-4134,4994,-4186,4994,-4215,4931,-4236,4930,-4236,4894,-4152,4904,-4103,4881,-4067,
     4882,-4065,4940,-4047,4962,-4019,5042,-3997,5074,-3959,5063,-3928,4975,-3940,4926,-3908,4925,-3906,
     4938,-3890,5149,-3898,5151,-3902,5128,-3931,5128,-3998,5165,-4032,5163,-4037,5127,-4028,5106,-4053,
     5110,-4233,5095,-4250,5044,-4230,5054,-4084,5022,-4055),
    (4918,5359,4883,5401,4886,5405,4929,5386,4968,5426,5004,5426,5029,5373,5004,5350,4952,5348),
    (4886,2566,4885,2568,4930,2635,4994,2649,5027,2672,5064,2663,5065,2661,5020,2593,4956,2569,
     4933,2546),
    (4898,6005,4896,6097,4899,6099,4966,6058,4958,5927,4956,5926,4920,5935,4918,5977),
    (5043,3446,5020,3420,4995,3420,4963,3438,4919,3436,4906,3494,4906,3495,4965,3508,5019,3479),
    (5382,-5934,5335,-5930,5241,-5882,5218,-5886,5216,-5885,5214,-5854,5242,-5835,5268,-5859,5393,-5888,
     5426,-5871,5470,-5815,5468,-5769,5445,-5725,5401,-5696,5341,-5692,5340,-5690,5350,-5602,5307,-5574,
     5264,-5580,5242,-5608,5232,-5670,5058,-5886,4927,-5892,4911,-5879,4911,-5878,4936,-5849,4934,-5821,
     5054,-5779,5188,-5611,5178,-5571,5122,-5615,5075,-5572,5003,-5570,5002,-5569,5002,-5527,5014,-5511,
     5098,-5498,5308,-5542,5424,-5536,5462,-5583,5452,-5657,5508,-5673,5567,-5726,5582,-5815,5499,-5917,
     5498,-5917,5485,-5906),
    (5545,690,5540,687,5484,738,5390,742,5380,719,5376,719,5364,740,5261,742,5244,583,
     5333,503,5332,500,5305,485,5261,536,5194,520,5193,520,5170,600,5178,718,5159,736,
     4965,710,4940,732,4926,897,4940,921,5018,940,5157,928,5187,950,5196,1002,5185,1026,
     5188,1029,5257,1009,5290,926,5506,974,5540,919,5532,725),
    (5250,791,5269,774,5440,776,5460,796,5458,858,5438,876,5393,883,5384,904,5268,896,
     5260,886),
    (5011,891,5020,874,5043,876,5045,871,5000,834,5002,794,5032,766,5137,764,5188,798,
     5188,880,5169,898,5019,898),
    (4930,-4377,4943,-4335,4993,-4328,5018,-4351,4995,-4419,4969,-4424),
    (5276,-6654,5192,-6666,5171,-6633,5055,-6716,4970,-6728,4943,-6665,4945,-6663,5088,-6650,5180,-6561,
     5207,-6556,5232,-6581,5223,-6606,5276,-6632,5346,-6608,5430,-6647,5469,-6681,5468,-6685,5418,-6694),
    (5112,-3785,5139,-3820,5138,-3822,5077,-3844,5075,-3844,5063,-3810,4972,-3822,4957,-3793,4972,-3778,
     5054,-3766),
    (5061,-8106,5142,-8092,5229,-8115,5243,-8143,5242,-8144,5168,-8172,5084,-8148,5049,-8156,4975,-8195,
     4973,-8194,4960,-8126,4960,-8125,5049,-8096),
    (5609,-7667,5606,-7665,5616,-7611,5607,-7602,5526,-7616,5456,-7590,5383,-7604,5347,-7584,5304,-7592,
     5257,-7626,5121,-7636,5109,-7587,4980,-7622,4978,-7621,4978,-7578,5075,-7534,5138,-7536,5161,-7569,
     5218,-7533,5243,-7556,5421,-7550,5455,-7570,5630,-7552,5658,-7561,5658,-7562,5647,-7646),
    (5369,-2054,5405,-2076,5418,-2122,5408,-2194,5384,-2222,5325,-2228,5310,-2215,5320,-2179,5291,-2150,
     5170,-2164,5160,-2176,5093,-2172,5083,-2253,5081,-2255,5031,-2235,5018,-2201,5018,-2082,5065,-2052,
     5134,-2044,5212,-2060),
    (5341,-2118,5301,-2080,5090,-2092,5070,-2126,5092,-2154,5292,-2142,5322,-2140),
    (5022,1036,5047,1060,5073,1051,5097,993,5095,990,5047,988,5022,1010),
    (5490,-7410,5517,-7448,5516,-7451,5428,-7466,5426,-7465,5424,-7427,5378,-7411,5378,-7410,5388,-7343,
     5367,-7325,5333,-7343,5332,-7342,5308,-7296,5285,-7300,5261,-7278,5240,-7281,5222,-7317,5254,-7325,
     5254,-7326,5244,-7378,5280,-7398,5281,-7400,5265,-7418,5194,-7406,5172,-7435,5121,-7444,5085,-7424,
     5038,-7432,5036,-7431,5036,-7413,5168,-7377,5199,-7348,5178,-7318,5132,-7326,5072,-7309,5045,-7272,
     5046,-7270,5203,-7204,5299,-7278,5342,-7269,5389,-7209,5390,-7209,5439,-7240,5463,-7236,5513,-7282,
     5511,-7286,5476,-7280,5453,-7308,5432,-7399,5453,-7416),
    (5349,-7300,5358,-7317,5387,-7302,5378,-7285),
    (5303,-6330,5304,-6327,5426,-6306,5474,-6377,5463,-6445,5402,-6456,5374,-6447,5373,-6444,5397,-6415,
     5377,-6398,5179,-6442,5146,-6423,5138,-6446,5162,-6493,5089,-6546,5038,-6552,5036,-6551,5036,-6522,
     5094,-6474,5070,-6329,5107,-6294,5265,-6309,5265,-6316,5168,-6318,5149,-6355,5193,-6382,5317,-6374,
     5326,-6351),
    (5153,-4329,5155,-4330,5168,-4381,5134,-4412,5134,-4448,5097,-4478,5059,-4471,5058,-4470,5068,-4359,
     5043,-4310,5047,-4307,5106,-4348),
    (5196,-8376,5184,-8392,5082,-8369,5082,-8248,5132,-8224,5169,-8242,5289,-8234,5339,-8253,5352,-8277,
     5329,-8392,5327,-8393,5277,-8374),
    (5308,-8287,5287,-8255,5252,-8275,5239,-8264,5158,-8277,5126,-8309,5137,-8340,5231,-8336,5278,-8365,
     5308,-8336),
    (5123,-8460,5174,-8479,5201,-8517,5199,-8520,5109,-8522,5096,-8481),
    (5246,2286,5285,2299,5294,2391,5324,2455,5324,2506,5305,2522,5221,2518,5135,2482,5109,2505,
     5123,2531,5209,2568,5348,2564,5412,2578,5563,2565,5565,2564,5543,2504,5475,2500,5412,2528,
     5384,2518,5398,2374,5377,2256,5323,2210,5256,2216,5212,2257,5136,2286,5135,2288,5159,2314),
    (5566,-971,5576,-891,5522,-832,5360,-848,5250,-836,5161,-844,5135,-822,5122,-754,5132,-684,
     5146,-670,5246,-660,5356,-672,5675,-654,5734,-696,5726,-899,5750,-964,5737,-990,5702,-1017,
     5699,-1016,5687,-974,5591,-994),
    (5610,-712,5554,-696,5380,-722,5335,-704,5216,-704,5186,-748,5197,-778,5239,-806,5393,-792,
     5403,-802,5579,-796,5616,-830,5628,-940,5657,-957,5676,-935,5682,-747,5650,-708),
    (5126,-5335,5225,-5308,5263,-5357,5261,-5360,5227,-5352,5215,-5389,5189,-5394,5125,-5339),
    (5693,1820,5688,1819,5676,1842,5626,1828,5570,1847,5548,1876,5477,1882,5448,1851,5450,1780,
     5470,1762,5534,1756,5558,1722,5548,1701,5558,1691,5527,1558,5476,1490,5465,1436,5401,1388,
     5322,1394,5278,1444,5260,1442,5218,1398,5186,1396,5163,1371,5162,1371,5135,1395,5135,1397,
     5265,1514,5316,1601,5316,1643,5349,1690,5358,1729,5349,1736,5261,1730,5260,1731,5260,1748,
     5294,1771,5357,1787,5377,1893,5440,1918,5438,1971,5439,1972,5476,1974,5529,1914,5572,1928,
     5665,1912,5677,1922,5773,1928,5808,1898,5812,1770,5854,1732,5856,1658,5866,1648,5868,1613,
     5835,1567,5762,1519,5704,1504,5672,1566,5609,1562,5593,1575,5594,1580,5672,1584,5680,1593,
     5680,1623,5657,1654,5681,1681,5683,1681,5696,1667,5687,1646,5713,1631,5784,1695,5772,1746,
     5781,1767,5741,1794,5718,1863,5703,1855),
    (5497,1734,5457,1732,5405,1750,5386,1731,5398,1700,5304,1491,5306,1472,5325,1456,5396,1460,
     5457,1536,5508,1666),
    (5232,2624,5212,2589,5209,2589,5161,2644,5162,2647,5389,2680,5424,2660,5424,2635,5423,2634,
     5338,2640,5328,2628),
    (5424,-4074,5392,-4123,5394,-4243,5382,-4260,5342,-4251,5350,-4115,5339,-4095,5298,-4078,5227,-4088,
     5203,-4064,5190,-4015,5200,-4001,5200,-3867,5304,-3843,5335,-3804,5347,-3740,5349,-3739,5387,-3761,
     5409,-3818,5443,-3848,5498,-3840,5556,-3857,5581,-3880,5594,-3928,5584,-4012,5596,-4047,5582,-4063,
     5524,-4084),
    (5508,-4021,5508,-4000,5486,-3980,5422,-3978,5402,-4001,5402,-4034,5435,-4052,5488,-4044),
    (5485,-3885,5419,-3870,5400,-3895,5402,-3928,5421,-3946,5486,-3948,5496,-3939),
    (5255,-4033,5264,-4050,5330,-4054,5349,-4030,5328,-4002,5286,-4008),
    (5348,-3935,5348,-3890,5327,-3870,5250,-3880,5242,-3891,5242,-3936,5285,-3976,5316,-3972),
    (5273,1226,5289,1213,5289,1210,5243,1186,5233,1142,5198,1105,5193,1107,5227,1213),
    (5318,-6844,5320,-6900,5315,-6901,5279,-6857,5208,-6893,5205,-6889,5252,-6817,5252,-6789,5253,-6789,
     5280,-6784,5282,-6785,5284,-6824),
    (5228,-8494,5229,-8493,5372,-8467,5394,-8425,5402,-8257,5390,-8232,5411,-8153,5281,-8125,5281,-8119,
     5475,-8096,5582,-8140,5642,-8117,5644,-8119,5646,-8189,5645,-8189,5618,-8194,5479,-8157,5458,-8247,
     5448,-8442,5461,-8453,5461,-8455,5388,-8523,5307,-8565,5295,-8608,5292,-8609,5241,-8574),
    (5334,4927,5323,4882,5320,4881,5255,4932,5241,4976,5244,4978,5300,4967),
    (5291,-2350,5397,-2350,5399,-2353,5374,-2396,5328,-2400,5303,-2391,5289,-2352),
    (5568,-5207,5570,-5210,5549,-5315,5502,-5323,5445,-5380,5384,-5363,5349,-5334,5302,-5353,5300,-5351,
     5300,-5285,5443,-5250,5474,-5279,5483,-5233),
    (5542,-4407,5505,-4362,5382,-4392,5334,-4385,5307,-4335,5309,-4332,5450,-4326,5533,-4341,5546,-4405),
    (5609,-1577,5539,-1632,5493,-1636,5323,-1492,5309,-1456,5312,-1453,5493,-1526,5582,-1541,5609,-1576),
    (5326,-7081,5401,-7056,5402,-7056,5416,-7082,5393,-7153,5364,-7158,5326,-7111),
    (5401,-1184,5414,-1223,5400,-1237,5330,-1256,5327,-1254,5341,-1213,5399,-1183),
    (5485,-6737,5495,-6715,5471,-6693,5472,-6690,5510,-6670,5570,-6686,5628,-6676,5629,-6677,5644,-6767,
     5596,-6815,5570,-6820,5531,-6770,5533,-6766,5592,-6770,5612,-6744,5602,-6726,5502,-6730,5491,-6742,
     5467,-6774,5467,-6775,5429,-6754,5383,-6762,5331,-6716,5333,-6711,5454,-6742),
    (5340,118,5340,188,5363,202,5419,208,5464,187,5500,156,5500,123,5522,90,5469,7,
     5423,-20,5387,-22,5386,-21,5386,5,5427,71),
    (5390,1105,5443,1119,5452,1170,5344,1248,5344,1286,5348,1287,5414,1213,5480,1197,5513,1167,
     5512,1164,5470,1147,5449,1114,5429,1081,5403,1065,5401,1066,5390,1104),
    (5415,-4935,5437,-4968,5481,-4925,5483,-4925,5498,-4941,5487,-5043,5459,-5048,5437,-5026,5389,-5034,
     5387,-5031,5410,-4990,5398,-4953,5413,-4935),
    (5430,-6176,5403,-6112,5405,-6110,5458,-6114,5495,-6162,5481,-6180,5445,-6163,5433,-6177),
    (5484,-5523,5482,-5524,5442,-5515,5440,-5451,5414,-5417,5419,-5412,5484,-5468),
    (5571,-6528,5508,-6552,5433,-6511,5434,-6506,5570,-6523),
    (5508,-7096,5466,-7089,5465,-7087,5502,-7012,5504,-7011,5557,-7060,5556,-7063,5530,-7067),
    (5612,-3101,5611,-3101,5578,-3106,5543,-3134,5504,-3125,5503,-3121,5537,-3093,5528,-3076,5505,-3078,
     5503,-3074,5516,-3059,5597,-3036,5612,-3050),
    (5603,1410,5639,1377,5638,1374,5606,1360,5618,1308,5618,1307,5542,1291,5520,1266,5514,1271,
     5556,1329,5567,1395),
    (5609,5524,5610,5522,5602,5463,5622,5444,5622,5423,5599,5389,5596,5390,5576,5438,5535,5428,
     5521,5439,5521,5440,5542,5471,5542,5503,5543,5504,5574,5504,5584,5524),
    (5596,1228,5597,1228,5611,1190,5609,1188,5565,1186,5530,1171,5527,1174,5539,1213),
    (5643,2285,5643,2283,5590,2248,5590,2220,5612,2199,5601,2162,5598,2161,5530,2225,5540,2290,
     5562,2316,5618,2308),
    (5677,-5931,5643,-6068,5641,-6069,5554,-6030,5554,-6029,5565,-5997,5647,-5973,5671,-5928),
    (5605,5196,5583,5173,5581,5173,5558,5206,5588,5270,5589,5271,5616,5258),
    (6065,3218,6088,3218,6096,3219,6114,3238,6120,3458,6109,3469,6109,3471,6122,3484,6197,3488,
     6227,3468,6328,3482,6400,3466,6480,3470,6491,3480,6564,3462,6627,3464,6651,3443,6638,3418,
     6576,3434,6474,3430,6380,3446,6188,3438,6170,3420,6172,3342,6205,3313,6205,3312,6175,3270,
     6192,3244,6244,3256,6246,3255,6246,3219,6245,3219,6176,3205,6176,3177,6145,3134,6135,3092,
     6064,3026,6041,3024,5986,3075,5944,3093,5911,3124,5888,3176,5898,3225,5885,3235,5886,3238,
     5919,3251,5928,3268,5898,3305,5863,3316,5863,3321,5910,3334,5933,3323,5977,3253,6020,3224,
     6010,3191,6053,3125,6069,3117,6097,3146,6106,3195,6088,3210,6067,3199,6064,3201,6064,3217),
    (6024,3138,6011,3144,6002,3100,6015,3095),
    (5928,3188,5943,3182,5960,3200,5960,3218,5935,3232),
    (6026,-3688,6050,-3725,6040,-3797,6053,-3821,6051,-3824,5923,-3828,5911,-3781,5876,-3762,5874,-3734,
     5955,-3686),
    (5887,-674,5907,-637,5875,-606,5877,-602,5959,-606,5970,-644,5969,-645,5914,-652,5892,-678),
    (6348,-4938,6338,-5002,6350,-5036,6330,-5123,6411,-5268,6467,-5330,6510,-5323,6562,-5245,6560,-5199,
     6527,-5156,6500,-5072,6500,-5071,6524,-5067,6545,-5040,6555,-4999,6561,-4999,6575,-5061,6598,-5069,
     6598,-5070,6590,-5157,6624,-5188,6628,-5322,6617,-5363,6582,-5369,6560,-5395,6479,-5408,6419,-5366,
     6407,-5320,6349,-5268,6292,-5157,6264,-5172,6258,-5405,6255,-5407,6204,-5374,6224,-5224,6210,-5152,
     6220,-5091,6189,-5062,6144,-5082,6076,-5044,6033,-5074,5984,-5080,5938,-5026,5878,-5021,5877,-5016,
     6016,-4971,6092,-4926,6102,-4844,6056,-4827,6054,-4762,6109,-4719,6085,-4673,6088,-4669,6145,-4686,
     6198,-4633,6184,-4539,6206,-4501,6204,-4467,6197,-4458,6166,-4463,6089,-4547,6088,-4547,6038,-4514,
     6049,-4461,6128,-4425,6202,-4368,6202,-4324,6181,-4306,6081,-4332,6055,-4306,6056,-4304,6115,-4282,
     6170,-4286,6178,-4277,6176,-4221,6098,-4197,6098,-4196,6109,-4153,6225,-4124,6247,-4145,6313,-4112,
     6360,-4179,6404,-4196,6458,-4176,6514,-4192,6593,-4170,6618,-4192,6610,-4279,6564,-4336,6428,-4320,
     6419,-4320,6389,-4336,6410,-4386,6611,-4382,6613,-4385,6580,-4438,6593,-4474,6591,-4476,6546,-4470,
     6506,-4544,6526,-4572,6590,-4576,6600,-4563,6714,-4546,6761,-4565,6783,-4605,6813,-4568,6867,-4583,
     6876,-4539,6863,-4514,6867,-4511,6917,-4545,6917,-4546,6850,-4629,6771,-4654,6747,-4632,6637,-4660,
     6593,-4630,6395,-4636,6386,-4680,6400,-4740,6378,-4801,6400,-4820,6446,-4825,6447,-4831,6320,-4862,
     6263,-4835,6241,-4863,6202,-4840,6201,-4838,6224,-4811,6214,-4792,6195,-4796,6186,-4797,6143,-4850,
     6134,-4897,6166,-4926,6245,-4939,6268,-4996,6288,-4993,6308,-4967,6306,-4929,6308,-4928,6348,-4937),
    (6546,-4297,6546,-4264,6503,-4226,6428,-4224,6399,-4260,6430,-4312,6538,-4308),
    (6385,-4396,6281,-4434,6293,-4455,6258,-4484,6260,-4529,6304,-4580,6434,-4563,6442,-4551,6442,-4518,
     6374,-4480,6373,-4478,6406,-4437,6406,-4416),
    (6390,-4601,6341,-4618,6350,-4633,6399,-4616),
    (6294,-4218,6274,-4243,6288,-4326,6254,-4342,6256,-4374,6299,-4402,6328,-4397,6370,-4357,6346,-4279,
     6344,-4232,6325,-4214),
    (6303,-5073,6332,-5060,6332,-5040,6290,-5012,6262,-5025),
    (6312,-4713,6301,-4672,6284,-4675,6252,-4713,6263,-4742,6292,-4738),
    (6212,-4754,6192,-4737,6174,-4750,6176,-4770,6194,-4787,6212,-4774),
    (6425,-7952,6400,-7985,6365,-7991,6355,-8045,6309,-8067,6287,-8122,6232,-8170,6222,-8261,6177,-8402,
     6176,-8402,6140,-8396,6117,-8427,6115,-8427,6055,-8360,5964,-8375,5930,-8409,5892,-8416,5890,-8415,
     5888,-8384,5971,-8341,6016,-8257,6014,-8228,6020,-8227,6047,-8290,6104,-8342,6136,-8348,6156,-8321,
     6156,-8301,6099,-8298,6098,-8297,6096,-8192,6096,-8182,6061,-8163,6048,-8123,6048,-8122,6107,-8082,
     6177,-8082,6257,-8031,6290,-7984,6347,-7986,6359,-7946,6423,-7948),
    (6168,-8223,6141,-8238,6150,-8255,6177,-8240),
    (6142,-8184,6133,-8166,6104,-8193,6113,-8220),
    (5908,-4095,5931,-4115,5932,-4114,5935,-4117,5937,-4119,5937,-4120,5944,-4127,5976,-4097,5980,-4099,
     5980,-4128,5943,-4147,5942,-4146,5930,-4124,5908,-4128,5907,-4127,5904,-4097),
    (5952,-8246,5966,-8283,5926,-8319,5923,-8318,5910,-8277,5944,-8231,5944,-8206,5994,-8155,5997,-8156,
     6011,-8198,6009,-8200,5972,-8194),
    (5946,-7739,5951,-7737,6002,-7811,5992,-7863,6029,-7910,6028,-7912,5982,-7932,5982,-7954,6020,-7975,
     6017,-7981,5951,-7951,5939,-7900,5913,-7877,5913,-7875,5960,-7829),
    (5956,51,5989,10,5988,7,5963,4,5938,26,5936,71,5913,113,5914,115,5995,124,
     5997,120,5954,71),
    (6024,838,6024,812,5993,789,6005,769,6002,765,5962,786,5971,819,5942,827,5917,861,
     5919,864,5987,858),
    (5927,3745,5927,3746,5958,3789,5956,3851,5957,3852,5973,3852,5973,3851,5986,3758,5975,3725,
     5951,3722),
    (6606,4223,6607,4221,6595,4197,6532,4184,6320,4206,6283,4156,6245,4065,6226,4056,6238,3958,
     6228,3920,6256,3902,6326,3926,6387,3918,6394,3925,6383,4002,6363,4018,6291,4016,6290,4017,
     6290,4032,6361,4074,6379,4146,6424,4148,6466,4089,6538,4071,6572,4042,6572,4017,6569,4015,
     6526,4034,6459,4023,6442,3927,6461,3910,6478,3910,6498,3932,6675,3917,6676,3917,6678,3883,
     6628,3831,6630,3750,6605,3737,6592,3751,6600,3830,6571,3856,6399,3860,6348,3878,6236,3864,
     6209,3871,6199,3823,6199,3822,6174,3822,6150,3873,6158,3964,6141,3980,6122,3980,6102,3960,
     5976,3944,5975,3944,5962,4000,5963,4002,6057,4006,6108,4027,6227,4140,6234,4187,6227,4194,
     6167,4192,6074,4157,6072,4159,6070,4204,6123,4238,6266,4242,6304,4302,6327,4304,6352,4282,
     6352,4252,6401,4226,6491,4230,6530,4261,6564,4231),
    (6609,-2408,6746,-2498,6746,-2525,6745,-2526,6675,-2522,6596,-2463,6568,-2456,6549,-2491,6474,-2534,
     6474,-2564,6495,-2582,6635,-2566,6659,-2588,6674,-2680,6646,-2835,6624,-2874,6556,-2860,6497,-2866,
     6496,-2865,6496,-2840,6477,-2822,6415,-2829,6406,-2849,6414,-2856,6472,-2863,6473,-2869,6391,-2890,
     6369,-2870,6326,-2886,6290,-2879,6254,-2846,6240,-2674,6219,-2656,6122,-2680,6080,-2674,6046,-2713,
     6042,-2711,6052,-2662,6005,-2631,6006,-2627,6174,-2597,6184,-2584,6230,-2590,6348,-2543,6356,-2531,
     6354,-2404,6377,-2388,6415,-2397,6427,-2466,6446,-2483,6563,-2414),
    (6338,-2745,6347,-2772,6540,-2772,6559,-2750,6538,-2722,6346,-2734),
    (6290,-2612,6301,-2662,6482,-2640,6489,-2632,6470,-2603,6372,-2582),
    (6418,-286,6333,-282,6270,-256,6242,-267,6242,-289,6241,-289,6214,-292,6182,-252,6123,-258,
     6115,-274,6137,-284,6136,-290,6067,-284,6033,-298,6007,-262,6032,-235,6160,-213,6188,-181,
     6176,-105,6195,-71,6189,-64,6027,-78,6026,-77,6024,-39,6025,-39,6157,-16,6191,-36,
     6223,-32,6258,-65,6250,-152,6278,-169,6359,-110,6368,-79,6345,-59,6346,-55,6420,-37,
     6420,-10,6375,32,6377,36,6443,30,6470,51,6461,89,6411,96,6360,37,6272,-5,
     6269,-1,6449,205,6453,204,6465,160,6496,131,6582,105,6670,46,6670,31,6669,30,
     6634,28,6582,43,6566,3,6566,-28,6586,-47,6662,-73,6663,-75,6650,-102,6607,-94,
     6600,-103,6600,-135,6645,-186,6643,-191,6606,-181,6565,-142,6536,-144,6486,-201,6486,-241,
     6526,-258,6740,-228,6742,-229,6744,-287,6721,-323,6689,-338,6630,-331,6629,-327,6661,-303,
     6652,-287,6592,-314,6558,-296,6528,-310,6494,-290,6441,-306),
    (6565,48,6546,75,6506,92,6488,82,6490,54,6519,26,6548,28),
    (6538,-2,6495,-16,6520,-39,6547,-19),
    (6495,-77,6486,-63,6456,-74,6417,-68,6407,-122,6366,-159,6322,-173,6304,-195,6306,-223,
     6375,-248,6476,-123,6474,-88),
    (6464,1,6439,-10,6447,-23,6471,-12),
    (6451,-207,6424,-237,6439,-243,6466,-213),
    (6222,868,6179,876,6157,852,6110,861,6109,863,6141,923,6195,960,6294,978,6326,926,
     6418,934,6482,916,6577,934,6592,922,6592,865,6589,863,6545,892,6484,876,6443,884,
     6434,875,6457,808,6571,828,6595,805,6595,803,6561,776,6517,794,6437,788,6428,749,
     6457,722,6708,730,6752,723,6776,678,6765,653,6700,636,6669,644,6659,634,6624,643,
     6602,672,6540,656,6530,678,6470,682,6422,607,6422,577,6445,546,6414,499,6424,466,
     6423,465,6398,462,6362,539,6370,666,6351,684,6204,652,6132,668,6101,601,6077,587,
     6076,588,6054,631,6009,639,6008,639,6008,676,6053,702,6180,712,6198,743,6186,807,
     6199,820,6355,812,6364,861,6323,898,6233,900,6223,868),
    (6376,787,6369,794,6247,784,6229,734,6257,718,6348,714,6368,736),
    (6491,-1672,6697,-1662,6698,-1663,6702,-1759,6701,-1759,6654,-1764,6600,-1746,6544,-1764,6522,-1710,
     6473,-1715,6463,-1740,6426,-1742,6360,-1727,6348,-1706,6287,-1712,6277,-1735,6200,-1766,6157,-1760,
     6113,-1788,6067,-1792,6021,-1773,6010,-1748,6031,-1709,6065,-1694,6231,-1666,6263,-1684,6314,-1678,
     6334,-1657,6320,-1566,6320,-1565,6369,-1550,6427,-1602,6449,-1643),
    (6351,-3777,6352,-3777,6354,-3853,6330,-3882,6285,-3888,6240,-3917,6218,-3897,6200,-3908,6202,-3965,
     6236,-4032,6224,-4062,6165,-4058,6097,-4018,6049,-4013,6048,-4012,6071,-3933,6097,-3928,6143,-3982,
     6173,-3977,6182,-3945,6135,-3890,6168,-3849,6140,-3574,6119,-3554,6100,-3557,6077,-3585,6075,-3585,
     6014,-3495,6014,-3456,6062,-3413,6078,-3427,6068,-3474,6085,-3480,6150,-3427,6203,-3407,6212,-3375,
     6199,-3365,6199,-3364,6221,-3338,6212,-3321,6152,-3351,6130,-3378,6079,-3371,6078,-3371,6078,-3342,
     6200,-3279,6246,-3237,6247,-3237,6284,-3284,6252,-3346,6276,-3377,6276,-3416,6212,-3482,6202,-3575,
     6250,-3675,6242,-3782,6272,-3809,6302,-3770),
    (6214,-3815,6186,-3828,6196,-3867,6224,-3854),
    (6152,2611,6151,2614,6175,2639,6177,2639,6244,2547,6240,2293,6239,2293,6090,2274,6045,2283,
     6044,2283,6028,2577,6041,2590,6113,2584,6133,2596,6174,2588,6181,2602),
    (6182,2328,6200,2347,6189,2386,6137,2422,6110,2420,6070,2379,6081,2342,6101,2324),
    (6088,2448,6178,2452,6196,2471,6185,2510,6155,2536,6116,2524,6085,2532,6077,2524,6068,2475),
    (6121,1171,6032,1144,6031,1145,6028,1170,6028,1171,6093,1187,6113,1230,6145,1254,6195,1247,
     6195,1241,6161,1238,6153,1210,6206,1193,6207,1191,6194,1164,6146,1173,6129,1190),
    (6156,-1079,6156,-1055,6260,-1034,6261,-1034,6295,-1142,6422,-1118,6462,-1124,6504,-1041,6507,-1041,
     6529,-1073,6582,-1045,6585,-1049,6564,-1075,6584,-1114,6681,-1104,6682,-1105,6684,-1177,6563,-1202,
     6541,-1180,6335,-1202,6313,-1182,6281,-1184,6245,-1151,6245,-1149,6266,-1134,6266,-1116,6238,-1100,
     6220,-1110,6222,-1165,6187,-1217,6184,-1217,6160,-1171,6158,-1128,6140,-1110,6100,-1157,6042,-1174,
     6040,-1172,6061,-1066,6090,-1029,6101,-937,6140,-924,6122,-897,6078,-891,6053,-856,6053,-855,
     6097,-816,6179,-679,6145,-649,6146,-645,6170,-642,6204,-605,6208,-607,6198,-665,6217,-682,
     6241,-680,6243,-684,6232,-697,6234,-771,6287,-777,6288,-778,6277,-848,6246,-874,6248,-936,
     6323,-1004,6352,-1002,6370,-981,6370,-950,6336,-920,6336,-895,6388,-823,6388,-804,6344,-776,
     6343,-775,6365,-722,6568,-714,6580,-702,6667,-696,6705,-729,6705,-731,6651,-780,6632,-825,
     6634,-910,6678,-951,6659,-1048,6657,-1049,6599,-1020,6464,-1022,6431,-1071,6428,-1071,6406,-1026,
     6321,-1024,6298,-1004,6236,-1000,6226,-1012,6128,-1020,6110,-1043,6121,-1093,6139,-1100),
    (6546,-1157,6554,-1172,6621,-1155,6614,-1140),
    (6560,-874,6602,-804,6593,-779,6535,-836,6525,-882,6523,-883,6501,-874,6484,-895,6484,-913,
     6514,-921,6569,-982,6598,-978,6616,-957,6616,-938,6585,-919),
    (6462,-830,6435,-815,6408,-847,6410,-933,6452,-992,6489,-989,6498,-958,6477,-918,6464,-895),
    (6342,-1166,6350,-1180,6406,-1166,6398,-1150),
    (6161,-976,6178,-974,6198,-953,6188,-927,6151,-950),
    (6156,-784,6139,-836,6186,-861,6193,-834,6172,-824,6181,-791),
    (6208,-7394,6170,-7312,6118,-7321,6071,-7369,6070,-7369,6053,-7355,6053,-7354,6099,-7280,6159,-7230,
     6205,-7234,6238,-7217,6282,-7159,6340,-7149,6374,-7092,6376,-7091,6426,-7124,6426,-7151,6380,-7212,
     6333,-7208,6300,-7239,6208,-7267,6188,-7295,6188,-7316,6221,-7346,6303,-7344,6304,-7345,6304,-7365),
    (6638,1453,6638,1429,6541,1400,6497,1440,6351,1430,6332,1440,6301,1416,6165,1418,6121,1393,
     6119,1394,6096,1459,6094,1522,6072,1542,6060,1639,6080,1671,6080,1701,6057,1743,6154,1827,
     6157,1826,6169,1774,6365,1776,6377,1766,6605,1792,6648,1771,6672,1739,6674,1676,6646,1548,
     6658,1475),
    (6480,1702,6461,1720,6434,1671,6445,1622,6507,1586,6524,1586,6554,1620,6586,1622,6604,1641,
     6602,1712,6583,1730,6566,1728,6535,1694),
    (6517,1525,6513,1528,6523,1551,6515,1558,6434,1562,6424,1540,6422,1539,6399,1562,6374,1688,
     6382,1731,6375,1738,6312,1724,6341,1697,6341,1695,6318,1673,6320,1641,6267,1572,6235,1580,
     6154,1524,6156,1486,6175,1468,6415,1484,6457,1466,6570,1464,6598,1495,6596,1535,6576,1572,
     6560,1570,6541,1539),
    (6210,1738,6200,1716,6168,1714,6140,1673,6142,1621,6162,1574,6200,1585,6258,1673,6258,1712,
     6229,1738),
    (6222,24,6176,32,6100,16,6099,16,6076,96,6076,97,6123,112,6155,82,6221,88,
     6222,87,6224,25),
    (6151,-1976,6080,-1972,6079,-1967,6158,-1923,6252,-1810,6299,-1804,6324,-1828,6326,-1876,6282,-1917),
    (6132,1995,6131,1994,6115,1994,6102,2050,6112,2081,6089,2113,6091,2116,6144,2108,6164,2163,
     6168,2163,6192,2105,6132,2048),
    (6144,-2562,6094,-2555,6093,-2553,6115,-2511,6237,-2428,6274,-2437,6274,-2438,6265,-2500,6229,-2528,
     6164,-2536),
    (6210,-7475,6265,-7441,6301,-7396,6352,-7414,6353,-7416,6226,-7544,6105,-7552,6104,-7551,6104,-7507),
    (6196,-6948,6194,-6909,6195,-6908,6242,-6912,6277,-6867,6316,-6890,6318,-6933,6317,-6934,6246,-6932,
     6192,-6989,6206,-7076,6205,-7077,6178,-7082,6176,-7081,6174,-7018,6153,-6999,6124,-7014,6124,-7041,
     6120,-7043,6104,-7029,6117,-6984,6118,-6984,6153,-6990),
    (6589,3342,6619,3344,6645,3320,6644,3316,6550,3312,6544,3299,6582,3292,6646,3242,6648,3208,
     6613,3193,6611,3195,6608,3216,6579,3242,6523,3231,6512,3210,6510,3209,6477,3238,6441,3227,
     6432,3200,6452,3164,6576,3160,6609,3126,6607,3122,6455,3126,6446,3089,6466,3062,6513,3056,
     6522,3066,6645,3072,6652,3097,6641,3108,6642,3112,6667,3112,6692,3092,6683,3005,6683,3004,
     6558,2998,6474,3024,6403,3002,6381,3020,6364,3020,6356,3002,6367,2981,6365,2978,6350,2978,
     6329,3016,6311,2996,6282,3005,6272,2984,6225,2982,6223,2985,6234,3007,6227,3014,6210,3012,
     6200,2992,6153,3001,6140,3035,6152,3047,6206,3060,6257,3054,6265,3062,6283,3156,6285,3157,
     6309,3147,6323,3074,6341,3058,6370,3058,6398,3087,6386,3126,6406,3169,6404,3206,6384,3224,
     6326,3232,6308,3199,6304,3199,6280,3253,6278,3302,6262,3310,6228,3297,6225,3302,6256,3335,
     6256,3352,6223,3372,6223,3375,6236,3388,6355,3392,6356,3391,6356,3359,6376,3332,6493,3328,
     6502,3365,6495,3370,6431,3368,6430,3369,6430,3385,6431,3385,6558,3402,6559,3402,6571,3360),
    (6505,3310,6346,3304,6339,3296,6387,3242,6458,3266,6497,3258,6514,3275),
    (6239,1995,6218,1961,6218,1907,6216,1905,6195,1914,6188,1907,6198,1874,6198,1873,6150,1859,
     6147,1863,6167,1905,6147,1925,6147,1927,6208,1974,6208,1997,6209,1998,6237,1998),
    (6561,-5863,6556,-5862,6560,-5637,6495,-5565,6454,-5594,6456,-5639,6492,-5683,6482,-5747,6493,-5757,
     6493,-5758,6436,-5831,6355,-5844,6331,-5824,6297,-5828,6224,-5764,6224,-5701,6202,-5657,6163,-5651,
     6163,-5645,6190,-5641,6256,-5545,6357,-5504,6470,-5500,6481,-5486,6482,-5485,6578,-5546,6578,-5585,
     6626,-5639,6616,-5749,6628,-5774),
    (6334,-5778,6386,-5782,6428,-5717,6426,-5633,6392,-5580,6340,-5589,6276,-5646,6266,-5719),
    (6613,-6440,6640,-6589,6572,-6678,6513,-6674,6456,-6696,6374,-6684,6328,-6642,6292,-6635,6256,-6575,
     6243,-6481,6183,-6452,6183,-6449,6355,-6330,6483,-6348,6564,-6385),
    (6328,-6441,6342,-6548,6400,-6598,6477,-6610,6520,-6591,6552,-6549,6539,-6456,6437,-6388,6393,-6382,
     6360,-6399),
    (6520,-6623,6495,-6637,6513,-6665,6531,-6653),
    (6232,-6093,6230,-5997,6197,-5991,6196,-5991,6196,-5961,6368,-5908,6472,-5940,6564,-5926,6600,-5973,
     6630,-6194,6629,-6195,6581,-6204,6515,-6252,6433,-6264,6363,-6226,6306,-6222,6221,-6108),
    (6422,-6037,6422,-6079,6420,-6080,6340,-6068,6299,-6122,6342,-6173,6432,-6206,6476,-6200,6562,-6101,
     6560,-6056,6483,-5973,6451,-5990,6351,-5980,6340,-6015,6373,-6044,6420,-6036),
    (6255,396,6254,396,6216,407,6216,408,6237,490,6238,490,6298,483,6299,480,6265,442),
    (6632,-8430,6595,-8452,6551,-8448,6540,-8476,6537,-8477,6498,-8418,6469,-8423,6459,-8477,6410,-8500,
     6337,-8462,6302,-8468,6301,-8468,6289,-8431,6218,-8404,6217,-8403,6241,-8357,6314,-8315,6318,-8320,
     6283,-8352,6304,-8382,6440,-8382,6472,-8341,6470,-8292,6445,-8268,6446,-8265,6509,-8254,6619,-8364),
    (6286,-7827,6248,-7725,6262,-7708,6313,-7713,6314,-7714,6304,-7769,6317,-7779,6290,-7827),
    (6722,-7258,6762,-7280,6751,-7375,6751,-7376,6636,-7382,6604,-7426,6558,-7422,6548,-7433,6550,-7482,
     6681,-7599,6681,-7601,6630,-7639,6626,-7637,6626,-7598,6568,-7545,6534,-7539,6510,-7495,6470,-7512,
     6486,-7662,6459,-7680,6410,-7690,6409,-7690,6397,-7630,6342,-7665,6268,-7610,6268,-7579,6269,-7579,
     6353,-7564,6377,-7586,6396,-7583,6418,-7555,6414,-7416,6447,-7396,6437,-7365,6366,-7353,6365,-7350,
     6398,-7308,6317,-7272,6318,-7267,6368,-7258,6426,-7284,6457,-7279,6466,-7194,6453,-7183,6453,-7182,
     6467,-7163,6470,-7163,6505,-7232,6538,-7201,6588,-7245,6666,-7280),
    (6588,-7396,6618,-7343,6618,-7320,6597,-7300,6509,-7315,6469,-7420,6497,-7435,6530,-7392),
    (6659,2538,6774,2587,6814,2633,6818,2631,6809,2584,6780,2553,6794,2461,6754,2417,6756,2318,
     6775,2300,6819,2302,6820,2300,6810,2267,6859,2222,6903,2224,6905,2220,6884,2196,6876,2117,
     6906,2079,6970,2063,6970,2062,6962,1998,7016,1960,7016,1935,6971,1920,6970,1920,6957,1951,
     6928,1969,6902,1950,6904,1902,6927,1880,6925,1876,6883,1884,6874,1857,6887,1847,6887,1845,
     6825,1799,6854,1766,6882,1766,6914,1802,6919,1798,6898,1763,6900,1720,6866,1696,6798,1734,
     6808,1779,6796,1800,6817,1845,6837,1856,6844,1917,6874,1961,6872,1980,6854,1997,6811,2005,
     6810,2005,6810,2033,6811,2034,6904,2028,6911,2045,6831,2098,6792,2087,6772,2064,6748,2062,
     6736,2086,6784,2153,6784,2193,6733,2267,6713,2258,6698,2270,6696,2335,6726,2377,6726,2416,
     6666,2450,6636,2438,6585,2446,6578,2438,6578,2410,6608,2384,6661,2375,6662,2375,6662,2359,
     6661,2358,6600,2354,6581,2334,6572,2284,6584,2221,6552,2166,6470,2170,6450,2138,6449,2138,
     6371,2167,6361,2187,6306,2216,6306,2231,6307,2231,6333,2234,6364,2214,6395,2226,6417,2206,
     6506,2212,6524,2232,6532,2323,6512,2361,6462,2368,6366,2342,6383,2319,6448,2280,6449,2279,
     6436,2252,6391,2260,6346,2290,6356,2333,6324,2362,6324,2388,6328,2389,6339,2378,6483,2398,
     6503,2389,6530,2417,6528,2436,6510,2452,6410,2458,6390,2437,6304,2420,6279,2454,6280,2457,
     6407,2476,6434,2496,6434,2522,6414,2540,6331,2546,6331,2547,6328,2562,6328,2563,6402,2587,
     6442,2653,6444,2653,6520,2583,6575,2564,6575,2559,6532,2547,6504,2517,6504,2488,6523,2472,
     6725,2472,6732,2499,6704,2525,6660,2533),
    (6648,-3440,6592,-3424,6562,-3428,6542,-3451,6558,-3587,6578,-3618,6596,-3615,6616,-3591,6604,-3534,
     6605,-3533,6718,-3518,6745,-3554,6743,-3558,6654,-3556,6634,-3581,6638,-3695,6660,-3741,6637,-3769,
     6632,-3768,6632,-3757,6594,-3752,6584,-3774,6597,-3796,6571,-3827,6568,-3826,6555,-3792,6524,-3796,
     6522,-3795,6522,-3770,6501,-3752,6401,-3766,6399,-3762,6432,-3733,6422,-3705,6391,-3720,6367,-3700,
     6322,-3706,6285,-3658,6309,-3630,6329,-3546,6371,-3481,6401,-3466,6394,-3450,6328,-3458,6314,-3432,
     6327,-3413,6328,-3413,6341,-3424,6438,-3400,6481,-3406,6492,-3394,6592,-3382,6658,-3396,6735,-3363,
     6737,-3364,6762,-3448,6736,-3465,6735,-3465,6703,-3434),
    (6459,-3482,6502,-3453,6492,-3425,6442,-3443,6422,-3467,6433,-3508,6449,-3505),
    (6456,-3680,6486,-3666,6494,-3551,6464,-3512,6388,-3581,6364,-3560,6348,-3581,6348,-3602,6414,-3663),
    (6398,-3169,6362,-3136,6360,-3108,6395,-3080,6457,-3098,6456,-3103,6432,-3106,6411,-3130,6401,-3168),
    (6656,-3312,6600,-3294,6548,-3301,6529,-3334,6551,-3342,6550,-3347,6513,-3352,6469,-3322,6414,-3330,
     6366,-3311,6364,-3283,6379,-3267,6381,-3267,6391,-3278,6587,-3264,6652,-3247,6685,-3218,6827,-3212,
     6894,-3192,6895,-3192,6909,-3273,6942,-3279,6964,-3310,6974,-3310,6975,-3315,6956,-3330,6948,-3444,
     6971,-3466,6970,-3469,6923,-3476,6864,-3422,6862,-3388,6845,-3381,6835,-3395,6831,-3394,6828,-3368,
     6764,-3331,6731,-3290),
    (6868,-3305,6878,-3333,6902,-3321,6883,-3295),
    (6767,-3241,6758,-3292,6773,-3299,6782,-3246),
    (6479,-7107,6478,-7107,6451,-7083,6451,-7080,6488,-7060,6509,-7067,6519,-7017,6536,-7014,6537,-7014,
     6562,-7091,6549,-7108,6548,-7109,6501,-7079),
    (6506,-7749,6502,-7747,6512,-7665,6546,-7593,6550,-7593,6566,-7634,6544,-7699,6581,-7732,6579,-7736,
     6520,-7734),
    (6601,-4759,6520,-4823,6519,-4823,6504,-4808,6504,-4745,6506,-4744,6600,-4755),
    (6560,-6903,6558,-6833,6560,-6832,6610,-6839,6624,-6864,6614,-6880,6626,-6914,6616,-6965,6629,-6991,
     6628,-6993,6610,-6996,6609,-6996,6596,-6932,6606,-6894,6589,-6888,6563,-6905),
    (6635,480,6587,478,6586,480,6595,549,6596,550,6643,543,6644,542,6635,481),
    (6642,-3938,6672,-3934,6693,-3907,6696,-3907,6711,-3935,6710,-3936,6667,-3954,6679,-3986,6677,-3988,
     6595,-3988,6594,-3986,6613,-3869,6619,-3870,6622,-3909),
    (6776,-8170,6730,-8260,6620,-8239,6619,-8237,6643,-8192,6712,-8138,6750,-8132),
    (6626,-7723,6686,-7659,6714,-7654,6750,-7701,6752,-7742,6704,-7778,6661,-7785,6648,-7812,6646,-7813,
     6629,-7799,6629,-7798,6666,-7751,6721,-7729,6731,-7707,6667,-7694,6631,-7728),
    (6702,-5231,6696,-5230,6705,-5149,6749,-5131,6772,-5091,6798,-5086,6800,-5088,6790,-5153,6778,-5170,
     6732,-5164),
    (6746,-2898,6746,-2924,6767,-2942,6822,-2934,6837,-2961,6836,-2962,6810,-2979,6787,-2958,6733,-2964,
     6717,-2951,6740,-2897),
    (6762,-5567,6760,-5508,6758,-5447,6720,-5403,6725,-5398,6784,-5451,6805,-5436,6856,-5456,6845,-5510,
     6770,-5582,6759,-5671,6731,-5674,6730,-5673,6730,-5633),
    (6806,-5520,6838,-5494,6836,-5474,6817,-5454,6798,-5457,6769,-5507,6787,-5524),
    (6763,-6863,6815,-6827,6818,-6829,6818,-6879,6851,-6885,6864,-6912,6843,-6981,6800,-7000,6800,-7034,
     6825,-7055,6825,-7057,6764,-7109,6760,-7107,6758,-7027,6780,-6999,6778,-6936,6812,-6905,6810,-6884,
     6791,-6864,6765,-6868),
)

REVERSE = (
    (-1934,-8629,-1963,-8655,-1991,-8896,-1411,-9313,-1159,-9530,-1167,-9547,-1194,-9551,-1340,-9511,-1752,-9243,
     -1778,-9233,-1819,-9243,-1907,-11066,-1991,-11259,-2026,-11271,-2045,-11255,-2131,-10950,-1967,-9222,-2055,-9067,
     -2486,-8979,-2692,-8814,-2673,-8793,-2382,-8745,-2119,-8591,-2119,-8590,-2131,-8555,-2377,-8367,-2413,-8274,
     -2396,-8263,-2368,-8267,-2184,-8389,-2123,-8391,-2085,-8026,-2109,-7989,-2660,-7765,-2699,-7783,-2779,-7901,
     -2818,-7907,-2935,-7754,-2823,-7587,-2792,-7577,-2548,-7623,-2148,-7805,-2099,-7807,-2079,-7778,-2119,-7350,
     -2107,-7335,-2016,-7305,-1999,-7319,-1875,-7704,-1793,-8019,-1371,-8237,-1031,-8469,-1029,-8497,-1058,-8501,
     -1370,-8417,-1760,-8205,-1786,-8197,-1825,-8207,-1839,-8462,-1451,-8830,-1463,-8847,-1492,-8847,-1700,-8747,
     -1888,-8637),
    (-241,2207,-243,2181,-618,1961,-1238,1781,-1910,1699,-2216,1797,-2883,2161,-2894,2176,-2746,2241,
     -1800,2161,-922,2143,-268,2215),
    (-2706,-1731,-2801,-1632,-2799,-1609,-2678,-1517,-2638,-1517,-2407,-1655,-2225,-1878,-2233,-1903,-2272,-1897,
     -2478,-1707),
    (-2286,-4093,-2431,-3846,-2463,-3306,-2697,-2582,-2725,-2294,-2713,-2277,-2522,-2203,-2206,-2251,-1735,-2499,
     -1653,-3080,-1525,-3658,-1503,-4110,-1515,-4127,-1542,-4127,-1653,-4021,-1789,-3327,-1818,-3299,-2008,-3309,
     -2258,-3245,-2315,-3259,-2199,-3869,-2166,-3899,-1986,-3873,-1954,-3884,-2037,-3985),
    (-1809,-3189,-1787,-3158,-1807,-3019,-1850,-2987,-2303,-2953,-2323,-2986,-2285,-3151,-2246,-3165),
    (-1857,-2662,-1873,-2635,-2168,-2435,-2409,-2465,-2425,-2492,-2405,-2849,-2346,-2865,-2154,-2817,-1864,-2949,
     -1825,-2933,-1821,-2914),
    (-2083,-1855,-2048,-1847,-2027,-1853,-2027,-1852,-2053,-1818,-1913,-1682,-1911,-1647,-2229,-1519,-2399,-1397,
     -2407,-1379,-2376,-1365,-2194,-1389,-1876,-1571,-1826,-1577,-1803,-1546,-1839,-1349,-1942,-1257,-1943,-1257,
     -1931,-1399,-1958,-1419,-2149,-1335,-2213,-989,-2550,-800,-2509,-743,-2486,-733,-2272,-825,-2223,-827,
     -2203,-798,-2231,-476,-2130,-403,-2102,-407,-2007,-471,-1951,-1169,-1908,-1159,-1359,-1427,-1349,-1452,
     -1787,-1899,-1829,-1950,-1437,-2287,-792,-2615,336,-3227,1278,-3657,1767,-3785,1785,-3810,1649,-4035,
     1252,-4021,865,-3757,390,-3469,342,-3461,317,-3488,325,-3507,663,-3893,783,-4172,779,-4189,
     756,-4195,163,-3541,142,-3527,99,-3527,79,-3556,123,-4206,105,-4486,93,-4501,66,-4501,
     51,-4485,-57,-4058,-5,-3634,-73,-3501,-74,-3501,-133,-3559,-596,-3701,-630,-3695,-713,-3626,
     -701,-3429,-336,-3395,-119,-3415,-119,-3414,-259,-3139,-1801,-2201,-2083,-1872),
    (-2322,9203,-2351,9209,-2357,9230,-2187,9525,-1922,9635,-1685,9593,-1661,9570,-1721,9387,-2122,9241),
    (-2305,11923,-2012,12039,-1842,12015,-1821,12003,-1825,11985,-2182,11669,-2270,11651,-2299,11659),
    (-1036,3025,-1005,3049,-923,3383,-905,3389,-905,3390,-1141,3551,-1941,3919,-2071,4056,-2073,4075,
     -2036,4083,-1810,4001,-1286,3753,-505,3305,379,2773,945,2357,1905,1791,1911,1764,1752,1619,
     1320,1681,625,2027,395,2247,372,2259,327,2255,317,2222,607,1630,649,1372,637,1355,
     609,1355,149,1979,-145,2326,-271,2882,-455,3087,-768,3297,-769,3297,-725,2626,-791,2301,
     -822,2285,-845,2299,-919,2426,-1011,2839,-1597,3073,-1721,3228,-1703,3245,-1434,3301,-1082,3037),
    (-1732,5621,-1248,5517,-1229,5500,-1441,5134,-1315,4552,-1049,4089,-777,4091,-673,4385,-418,4589,
     -279,4537,-265,4522,-223,4084,-339,3773,-778,3705,-1091,3823,-1107,3846,-1027,3914,-1035,3941,
     -1359,4285,-1833,5010,-1989,5418,-1762,5615),
    (-1855,10494,-1781,10695,-1546,10699,-1519,10683,-1317,10252,-1261,9894,-1271,9879,-1298,9877,-1405,9955),
    (-1150,8703,-1163,8718,-1197,10020,-1185,10623,-903,10841,-895,10872,-1116,11019,-1394,11083,-1743,11185,
     -1761,11210,-1584,11327,-1116,11271,-1077,11277,-1065,11306,-1117,11529,-796,11619,-773,11603,-653,11280,
     -665,10940,-649,10913,-272,10819,-230,10821,120,10933,149,10931,161,10914,133,10521,-80,10361,
     -108,10365,-474,10587,-778,10697,-835,10689,-909,10234,-923,9140,-1031,8779,-1112,8705),
    (-1225,4504,-1115,4605,-1090,4611,-866,4579,-795,4508,-793,4488,-897,4339,-924,4329,-1213,4487),
    (-1186,-2328,-1168,-2315,-826,-2253,-511,-2375,-496,-2392,-522,-2411,-904,-2397,-1163,-2351),
    (-1163,-9083,-1171,-8943,-920,-8789,-706,-8795,-681,-8809,-685,-8827,-950,-9057,-1134,-9091),
    (-1077,-1737,-1077,-1720,-979,-1605,-754,-1559,-727,-1563,-477,-2054,-496,-2077,-524,-2071,-671,-1947),
    (-438,-9477,-560,-9509,-595,-9499,-597,-9482,-489,-9327,-272,-9265,-125,-9313,-107,-9330,-121,-9347),
    (859,-10853,419,-10242,257,-9796,27,-9365,-321,-8965,-553,-8750,-529,-8555,-494,-8549,-284,-8633,
     594,-9067,1120,-9259,1471,-9273,1475,-9290,1367,-9493,1066,-9557,688,-9377,246,-9215,218,-9211,
     183,-9232,443,-9760,1211,-11086,1301,-11358,1276,-11381,1249,-11369),
    (-266,9971,-492,9945,-519,9953,-525,9972,-423,10133,-162,10279,224,10227,247,10212,239,10193,
     32,10069),
    (-263,-1529,-149,-1638,-93,-2113,82,-2155,123,-2151,143,-2063,262,-1985,294,-1983,577,-2322,
     579,-2342,411,-2575,384,-2585,-32,-2343,-58,-2335,-99,-2347,-77,-2866,-89,-2881,-114,-2883,
     -239,-2843,-269,-2346,-363,-1852,-297,-1521),
    (-321,-7725,-357,-7572,-114,-7425,121,-7459,159,-7576,147,-7593,-132,-7719,-294,-7733),
    (-55,8905,-213,9190,-327,9442,-319,9461,-280,9459,-35,9275,251,9117,261,9094,109,8841,
     78,8841),
    (344,-10107,367,-10132,259,-10337,40,-10409,25,-10393,1,-10268,192,-10095),
    (3810,-12345,2931,-12041,2913,-12024,2953,-11979,2984,-11973,4034,-12263,4780,-12353,4801,-12364,4787,-12389,
     4454,-12475),
    (3250,-11719,3558,-11747,3581,-11759,3579,-11777,3508,-11831,3146,-11831,3118,-11816),
    (4137,-10963,4112,-10971,3630,-10921,3403,-10857,3402,-10858,3455,-10906,3509,-11456,3495,-11473,3362,-11521,
     3325,-11515,3187,-11054,3263,-10781,3284,-10767,3311,-10775,3354,-10813,3407,-10737,3438,-10727,3852,-10823,
     4127,-10937),
    (5265,-6087,5234,-6089,4641,-5895,4001,-5369,3371,-5035,3203,-4901,3197,-4881,3222,-4869,3290,-4875,
     4131,-5301,4793,-5765,5263,-6059),
    (3771,-2447,4127,-2856,4107,-3001,4082,-3017,3782,-2911,3457,-2743,3451,-2714,3560,-2621,3736,-2673,
     3762,-2677,3797,-2661,3789,-2625,3625,-2488,3625,-2463,3738,-2437),
    (3507,-11104,3722,-10985,3753,-10985,3985,-11276,3983,-11294,3885,-11404,3885,-11405,4170,-11431,4172,-11431,
     4382,-11409,4419,-11386,4197,-10906,4247,-10683,4270,-10675,4644,-10713,4667,-10725,4665,-10743,4497,-10795,
     4471,-10826,4489,-11246,4751,-11734,4749,-11751,4726,-11759,4311,-11599,4174,-11475,4071,-11563,3852,-11661,
     3826,-11661,3669,-11605,3667,-11582,3881,-11410,3881,-11409,3845,-11415,3775,-11237,3736,-11225,3642,-11269,
     3607,-11267),
    (3745,-11913,3599,-11736,3599,-11719,3634,-11711,3752,-11751,4237,-12081,4245,-12101,4220,-12113,3992,-12107),
    (3777,-8284,3849,-7939,4084,-7937,4107,-7947,4148,-7983,4268,-7955,4641,-8099,4656,-8116,4632,-8135,
     4317,-8143,4317,-8144,4567,-8384,4577,-8622,4562,-8639,4523,-8625,4313,-8203,4114,-8145,4069,-8149,
     3989,-8292,4049,-9138,4083,-9173,4328,-9231,4347,-9248,4333,-9265,4018,-9371,3845,-9235),
    (3809,-3339,3801,-3320,3861,-3215,4058,-3147,4087,-3151,4099,-3170,4053,-3291,3838,-3345),
    (4013,-5703,4153,-6081,4177,-6107,4431,-6233,4437,-6262,4348,-6323,4202,-6303,4173,-6329,4125,-6625,
     4265,-6683,4281,-6708,4262,-6719,3975,-6749,4003,-6184,3893,-5758,3978,-5687),
    (3978,-7701,4172,-7689,4639,-7847,4655,-7870,4601,-7997,4442,-8001,3965,-7733,3955,-7714),
    (3977,-4117,4060,-4043,4442,-4057,4469,-4073,4487,-4118,4466,-4141,4144,-4171,3973,-4133),
    (4248,-3663,4487,-3723,4523,-3778,4517,-3795,4492,-3801,4124,-3751,4101,-3730,4113,-3717),
    (4108,-8800,4132,-8783,4392,-8785,4515,-8861,4523,-8882,4502,-8893,4434,-8883,4196,-8909),
    (4445,-8587,4420,-8595,4235,-8579,4120,-8441,4314,-8409,4445,-8568),
    (4236,-5865,4448,-5865,4775,-5975,4793,-5992,4807,-6177,4696,-6235,4671,-6229,4663,-6212,4679,-6098,
     4552,-6009,4500,-6001,4479,-6015,4376,-6131,4201,-6003,4209,-5883),
    (4902,-3951,4871,-3943,4597,-3691,4379,-3436,4377,-3417,4414,-3411,4550,-3461,5129,-3869,5137,-3886,
     5122,-3899),
    (4830,-11809,4856,-11809,5213,-12159,5609,-12359,5623,-12378,5606,-12393,5424,-12369,5383,-12377,5297,-12599,
     5280,-12613,5254,-12609,5137,-12535,5013,-12069,4730,-12029,4569,-11949,4559,-11925),
    (4617,-8971,5057,-8877,5093,-9025,5395,-9326,5391,-9351,5354,-9349,5054,-9163,5028,-9153,4987,-9167,
     5023,-9644,4967,-9805,4932,-9817,4913,-9799,4783,-9067,4751,-9037,4617,-8995),
    (5063,-11524,5063,-11525,5097,-11529,5119,-11558,5039,-11669,5010,-11679,4769,-11647,4632,-11478,4664,-11461,
     4889,-11497,4889,-11495,4753,-11465,4685,-11266,4697,-11247,4932,-11141,5157,-11229,5171,-11250),
    (5131,-3408,4970,-3585,4720,-3521,4852,-3379,5106,-3377,5131,-3389),
    (5923,-8995,5938,-9012,5910,-9031,5426,-8981,5032,-8739,4860,-8787,4824,-8779,4907,-8640,4915,-8262,
     4931,-8247,5028,-8215,5055,-8235,5103,-8665,5494,-8833),
    (5391,-3645,5221,-3474,5271,-3129,5296,-3121,5319,-3131,5545,-3391,5725,-3423,5747,-3448,5655,-3607,
     5422,-3653),
)
