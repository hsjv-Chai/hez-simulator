# SPDX-License-Identifier: GPL-3.0-or-later
"""Low, tiered evergreen above the bench. Positions refer to the slab.

The visible lower forks are surveyed in the crossing close-ups of V53. The
tree species, reverse branches, needle density and upper limit are estimates.
All foliage is geometry; the sprig controls also work without Cycles.
"""
from math import sin, cos, pi, tau
from random import Random
from mathutils import Matrix, Vector
from kit import bpy, d, Shape, scene
from gallery_scholar import CENTRE, ANGLE, BASE, HEIGHT
from gallery_surface import Finish, PREFIX
from gallery_grass import translucency
from survey_parts import require

UP = Vector((0.,0.,1.))
STEM = '松·白干与轮生枝'
TIPS = '松·针束'
SHOOT = '松·针叶色阶'
GROUP = '竺像旁松树'
NOTE = '下层枝条斜伸至石前，上层为横展的青灰色针叶。层高、树干和轮廓参考坐像两轮绕拍。树种、背面枝序、上缘估计。'


def frame():
    return Matrix.Translation((*CENTRE,BASE+HEIGHT)) @ Matrix.Rotation(ANGLE,4,'Z')


def fresh(label,rgb):
    f = Finish('松针·'+label,rgb,.454)
    v = f.node('Attribute')
    v.attribute_name = SHOOT
    t = v.outputs['Fac']
    c = f.mix(f.tint,f.ramp(t,.085,.866,.42,1.628))
    c = f.mix(c,(.462,.397,.178,1.),f.ramp(t,.923,.994,0.,.178),'MIX')
    f.set('Base Color',c)
    f.set('Specular IOR Level',.266)
    translucency(f,c,.376)
    # Closed triangular needles transmit diffuse light on their way in.
    # A second cuticle on the exit would make dense older growth black.
    out = next(n for n in f.t.nodes if n.type=='OUTPUT_MATERIAL').inputs['Surface']
    inner = f.node('MixShader',f.node('NewGeometry').outputs['Backfacing'],
                   out.links[0].from_socket,f.node('BsdfTransparent').outputs[0])
    f.t.links.new(inner.outputs[0],out)
    return f.ready()


def wood():
    f = Finish('松·老鳞皮',(.075,.033,.02),.783)
    macro = f.noise(22.71,4.8,.611)
    scaled = f.node('VectorMath',f.pos,(1.,1.,.463))
    scaled.operation = 'MULTIPLY'
    chips = f.noise(64.3,3.5,.573,scaled.outputs[0])
    detail = f.noise(315.,3.,.495)
    tone = f.mix((.029,.016,.014,1.),(.15,.077,.043,1.),
                 f.ramp(f.add(macro,f.mul(chips,.54)),.54,.97,0.,1.),'MIX')
    hue = f.mix(tone,f.ramp(chips,.329,.6,.45,1.076))
    chalk = f.mix((.318,.323,.31,1.),(.727,.703,.694,1.),f.ramp(macro,.28,.56,0.,1.),'MIX')
    level = f.node('SeparateXYZ',f.pos).outputs[2]
    mask = f.ramp(f.add(level,f.mul(macro,.096)),1.044,1.082,1.,0.)
    mask = f.mul(mask,f.ramp(level,.211,.326,.268,1.),f.ramp(detail,.17,.354,.155,.974))
    f.set('Base Color',f.mix(hue,chalk,mask,'MIX'))
    shape = f.relief(f.add(chips,f.mul(macro,1.16)),.0114,.697)
    f.relief(detail,.00167,.55,shape)
    twig = Finish('松·新皮',(.092,.041,.018),.725)
    speck = twig.noise(148.,2.4)
    twig.set('Base Color',twig.mix(twig.tint,twig.ramp(speck,.272,.669,.432,1.41)))
    twig.relief(speck,.0021,.554)
    return f.ready(),twig.ready()


def spray(index,mats,twig):
    """Five curved needles in each fascicle; older needles open out."""
    rng = Random(7333+537*index)
    u = rng.uniform
    g = Shape()
    dry = index==4
    height = u(.068,.086) if not dry else .084
    n = (51,59,64,55,28)[index]
    g.rod((0.,0.,-.002),(0.,0.,height+.009),.0031,twig,7,.00191)
    g.rod((0.,0.,height-.001),(0.,0.,height+.014),.0039,twig,6,.00068)
    layer = [.19]*len(g.verts)
    for j in range(n):
        t = j/n
        phi = j*2.399963+u(-.155,.155)
        root = Vector((.0023*cos(phi),.0023*sin(phi),.002+t*height))
        opening = (1.36-.96*t if not dry else 1.69-.713*t)+u(-.248,.236)
        mat = mats[4] if dry else mats[rng.choice((0,0,1,2,3,2))]
        for k in range(5):
            beta = phi+.078*(k-2)+u(-.128,.148)
            alpha = opening+u(-.216,.21)
            r = Vector((cos(beta),sin(beta),0.))
            ax = r*sin(alpha)+UP*cos(alpha)
            side = Vector((-sin(beta),cos(beta),0.))
            normal = ax.cross(side)
            run = u(.044,.081)*(.69+.31*sin(pi*t))*(.775 if dry else 1.)
            a = root+normal*u(-.0012,.0012)
            b = a+ax*run*.59+normal*(run*.058)
            tip = a+ax*run-normal*(run*u(-.075,.052))
            v = u(.00049,.00079)
            half = v*.79
            m = [a-side*v,a+side*v,a+normal*v,
                 b-side*half,b+side*half,b+normal*half,tip]
            g.solid(m,((0,2,1),(0,1,4,3),(1,2,5,4),(2,0,3,5),
                       (3,4,6),(4,5,6),(5,3,6)),mat)
            layer.extend((.047,.047,.07,.558,.607,.73,.991))
    mesh = d.meshes.new(PREFIX+TIPS+str(index+1))
    mesh.from_pydata(g.verts,[],g.faces)
    for mat in g.mats:
        mesh.materials.append(mat)
    mesh.polygons.foreach_set('material_index',g.indices)
    mesh.attributes.new(SHOOT,'FLOAT','POINT').data.foreach_set('value',layer)
    require(not mesh.validate(verbose=False),'Needles at the bench')
    mesh.update()
    return mesh,n*5


def radial(t):
    return Vector((cos(t),sin(t),0.))


class Crown:
    def __init__(self):
        self.rng = Random(531357)
        self.crowd = Random(26950)
        self.spurs = Random(39349)
        self.new = Random(97229)
        self.wood,self.twig = wood()
        self.sprays = [[] for _ in range(5)]
        self.g = Shape()

    def branch(self,coords,radii,sides=8):
        # Parallel transport the cambium sections. The extra base ring
        # sinks into the parent; a small shoulder survives the transition.
        pts = [Vector(p) for p in coords]
        vs,fs = [],[tuple(range(sides-1,-1,-1))]
        last = None
        for j,(p,r) in enumerate(zip(pts,radii)):
            tangent = (pts[min(len(pts)-1,j+1)]-pts[max(0,j-1)]).normalized()
            if last is None:
                u = tangent.orthogonal().normalized()
            else:
                u = (last-tangent*last.dot(tangent)).normalized()
            last = u
            v = tangent.cross(u)
            for k in range(sides):
                t = tau*k/sides
                width = r*(1.+.064*cos(5.*t+.34*j)+.048*cos(t*3.))
                vs.append(tuple(p+width*(cos(t)*u+sin(t)*v)))
                if j:
                    a,b = sides*(j-1)+k,sides*(j-1)+(k+1)%sides
                    fs.append((a,b,b+sides,a+sides))
        fs.append(tuple(range(len(vs)-sides,len(vs))))
        self.g.solid(vs,fs,self.wood if radii[0]>.012 else self.twig,range(1,len(fs)-1))
        return pts

    def tuft(self,p,axis,scale,dry=False):
        u = self.rng.uniform
        i = 4 if dry else self.rng.randrange(4)
        scale *= self.spurs.uniform(.708,.937) if not dry else self.spurs.uniform(.84,.946)
        angle = axis.normalized().to_track_quat('Z','Y').to_matrix()
        roll = Matrix.Rotation(u(-pi,pi),3,'Z')
        self.sprays[i].append((p,tuple((angle@roll).to_euler()),
                               (scale,scale,scale*u(.876,1.156))))

    def panicle(self,start,axis,length,cover):
        # Short side shoots crowd the tip of each annual extension.
        u = self.rng.uniform
        e = axis.normalized()
        forward = e.lerp(UP,u(.286,.571)).normalized()
        elbow = start+e*length*.556
        end = elbow+forward*length*.444
        self.branch([start,elbow,end],[.0067,.0042,.0027],5)
        self.tuft(end,forward,u(.872,1.248)*cover)
        for j in range(self.rng.randint(2,4)):
            z = u(.32,.95)
            p = start.lerp(elbow,2.*z) if z<=.5 else elbow.lerp(end,2.*z-1.)
            t = u(-.522,.523)+j*2.398+e.x*11.
            growth = (e*.449+UP*u(.487,1.42)+radial(t)*.687).normalized()
            q = p+growth*length*u(.363,.657)
            self.g.rod(p,q,.0031,self.twig,5,.002)
            self.tuft(q,growth,u(.772,1.094)*cover)
        st = self.rng.getstate()
        for i in range(2 if self.crowd.random()<.491 else 1):
            reset = self.crowd.uniform(-pi,pi)
            growth = (e*.491+UP*.571+radial(reset)*.734).normalized()
            self.tuft(elbow,growth,self.crowd.uniform(.786,1.163)*cover,i>0)
        self.rng.setstate(st)
        if u(0.,1.)<.661:
            self.tuft(start.lerp(elbow,.351),e+radial(u(-pi,pi))*.238,.924,True)

    def fan(self,axis,radius,count,cover=1.):
        u = self.rng.uniform
        nodes = self.branch(axis,[radius+(.0048-radius)*k/(len(axis)-1) for k in range(len(axis))],10)
        self.panicle(nodes[-1],nodes[-1]-nodes[-2],.114,cover)
        # Behind each flush of blue-green candles the older, lower fans
        # keep a few rusty, drooping fascicles. Their fine bare wood shows
        # through to the branch. Use an independent stream for the spurs.
        u2 = self.spurs.uniform
        state = self.rng.getstate()
        for j in range(2*count+1):
            t = u2(.087,.912)*(len(nodes)-1)
            k = int(t)
            a,b = nodes[k:k+2]
            root = a.lerp(b,t-k)
            side = (b-a).cross(UP).normalized()*(1. if j%2 else -1.)
            ax = ((b-a).normalized()*.448+side*u2(.161,1.14)-UP*u2(-.208,.57)).normalized()
            spur = root+ax*u2(.043,.146)
            elbow = root.lerp(spur,.657)-UP*u2(.001,.024)
            self.branch((root,elbow,spur),(.0037,.0024,.0012),5)
            if self.spurs.random()<.573:
                self.tuft(spur,ax+UP*.551,u2(.617,.947),True)
            if self.new.random()<.92:
                nub = root.lerp(elbow,.733)+side*self.new.uniform(.016,.047)
                self.g.rod(elbow,nub,.00203,self.twig,5,.00105)
                self.tuft(nub,ax+UP*self.new.uniform(.039,.89),self.new.uniform(.661,1.01),True)
            if self.spurs.random()<.728:
                lateral = elbow+side*u2(.016,.046)+UP*u2(.012,.063)
                self.g.rod(elbow,lateral,.00156,self.twig,5,.00081)
                self.tuft(lateral,side*.487+UP,u2(.51,.961),True)
        self.rng.setstate(state)
        for j in range(count):
            t = (.286+.661*(j+.5)/count)*(len(nodes)-1)
            k = int(t)
            a,b = nodes[k:k+2]
            foot = a.lerp(b,t-k)
            f = (b-a).normalized()
            side = f.cross(UP).normalized()*(1. if j%2 else -1.)
            shoot = (f*.412+side*u(.294,.892)+UP*u(.267,.739)).normalized()
            elbow = foot+shoot*u(.074,.17)
            tip = elbow+shoot*u(.034,.106)+UP*u(.017,.103)
            self.branch((foot,elbow,tip),(.0093,.0069,.0041),6)
            self.panicle(tip,shoot,u(.073,.133),cover)
            if u(0.,1.)<.612:
                self.panicle(elbow,UP+side*.353-f*.174,u(.056,.099),cover*.9)

    def form(self):
        # Bent stem behind the high stone. First bough reaches across
        # the brow of the stone, then continues downstage of the joint.
        trunk = [(2.372,.703,-.78),(2.394,.71,-.445),(2.396,.709,.06),
                 (2.394,.676,.32),(2.338,.654,.594),(2.406,.597,.826),
                 (2.395,.562,.957),(2.289,.599,1.281),(2.362,.618,1.46),
                 (2.26,.55,1.71),(2.239,.583,2.006),(2.307,.604,2.342)]
        self.branch(trunk,(.138,.087,.081,.074,.07,.058,.054,.046,.041,.032,.022,.012),18)
        for j,(bough,n) in enumerate((
            ((trunk[3],(2.258,.169,.337),(2.061,-.095,.48),
              (1.777,-.192,.608),(1.476,-.32,.791),(1.223,-.366,1.087)),12),
            (((2.061,-.095,.48),(2.017,-.273,.506),(1.999,-.429,.532),(1.983,-.65,.72)),7),
            (((1.777,-.192,.608),(1.63,-.158,.65),(1.426,-.145,.875),(1.318,.035,1.014)),5),
            ((trunk[3],(2.703,.493,.396),(2.854,.354,.529),(3.108,.084,.581),(3.39,-.09,.794)),10),
            ((trunk[4],(2.582,.974,.558),(2.63,1.309,.638),(2.515,1.668,.826)),6),
            ((trunk[5],(1.987,.83,.841),(1.749,1.14,1.066),(1.459,1.32,1.302)),9),
            ((trunk[5],(2.147,.467,.902),(1.944,.384,1.026),(1.522,.322,1.342)),10),
            ((trunk[5],(2.233,.233,.882),(2.192,-.181,1.042),(2.157,-.521,1.173)),10),
            ((trunk[6],(2.721,.281,.927),(2.986,.209,.979),(3.264,.091,1.1),(3.479,-.04,1.375)),11),
            ((trunk[6],(2.749,.843,1.013),(3.159,1.031,1.165),(3.422,1.174,1.406)),7),
            ((trunk[6],(2.33,1.021,1.058),(2.302,1.301,1.274),(2.131,1.63,1.485)),6))):
            self.fan(bough,.035 if j in (0,3,6,8) else .023,n)
        for layer,number,start,rise,radius in ((7,6,.21,.28,.751),(9,6,.64,.302,.539),(10,5,.8,.225,.336)):
            p = Vector(trunk[layer])
            for k in range(number):
                a = start+tau*k/number+self.rng.uniform(-.178,.172)
                r = radial(a)*radius*self.rng.uniform(.854,1.143)
                self.fan((p,p+r*.379+UP*.073,
                          p+r*.642+UP*(rise*.451),p+r+UP*rise),
                         .021 if layer==7 else .015,6 if layer==7 else 4,.947)
        self.fan(trunk[-2:],.018,4,.879)


def install(st):
    from gallery_grass import grouped
    c = Crown()
    c.form()
    g = c.g
    ob = st.add(GROUP,STEM,g,(0.,0.,0.),note=NOTE)
    place = frame()
    ob.matrix_world = place
    mats = [fresh(s,t) for s,t in (
        ('墨',(.048,.131,.071)),('黛',(.085,.154,.103)),('粉青',(.133,.238,.147)),
        ('梢',(.175,.293,.183)),('老',(.133,.048,.019)))]
    col = st.group(GROUP)
    # One native instance on each surveyed or inferred twig, all in bench
    # coordinates. No hidden scene or separate prototype object is needed.
    tree = grouped()
    tree.name = PREFIX+'松·着生针叶'
    for i,pts in enumerate(c.sprays):
        mesh,count = spray(i,mats,c.twig)
        n = len(mesh.vertices)
        mesh.vertices.add(len(pts))
        for j,(p,_,_) in enumerate(pts,n):
            mesh.vertices[j].co = p
        attr = mesh.attributes.new('生长点','BOOLEAN','POINT')
        attr.data.foreach_set('value',[False]*n+[True]*len(pts))
        for j,label in enumerate(('草丛方向','草丛比例'),1):
            attr = mesh.attributes.new(label,'FLOAT_VECTOR','POINT')
            attr.data.foreach_set('vector',[0.]*(n*3)+[v for pt in pts for v in pt[j]])
        mesh.update()
        ob = d.objects.new(mesh.name,mesh)
        col.objects.link(ob)
        ob.matrix_world = place
        ob.modifiers.new('松梢着针','NODES').node_group = tree
        ob['松梢数'] = len(pts)
        ob['每梢针叶'] = count
        ob['HZ2_依据'] = NOTE
        st.objects.append(ob.name)


def verify():
    sc = scene('31')
    stem = sc.objects[PREFIX+STEM]
    leaves = [sc.objects[PREFIX+TIPS+str(i+1)] for i in range(5)]
    for o in leaves:
        attr = o.data.attributes['生长点']
        require(sum(p.value for p in attr.data)==o['松梢数'] and
                SHOOT in o.data.attributes and o.name not in scene('01').objects,'Pine instancing')
    roots = sum(o['松梢数'] for o in leaves)
    needles = sum(o['松梢数']*o['每梢针叶'] for o in leaves)
    require(roots>920 and needles>185000 and stem.name not in scene('01').objects,
            'Pine shoot count '+str((roots,needles)))
    return dict(sprays=roots,needles=needles)
