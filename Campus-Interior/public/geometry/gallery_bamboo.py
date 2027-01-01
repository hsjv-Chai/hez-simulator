# SPDX-License-Identifier: GPL-3.0-or-later
"""The small bed between the chemical laboratory and the arc, in scene 31.

A tangle of broad climbing leaves wraps the first culm. Beyond it the
view from the iron gate is filtered by upright bamboo, with small shoots
below the sill. Locations constrained by the overlapping walk views.
Plant habit, counts, leaf colours and the parts above the eave are estimates.
"""
from math import sin, cos, tau, pi
from random import Random

import numpy as np
from mathutils import Vector, Matrix
from kit import Shape, material, d, scene
from survey_parts import require, grain, tree
from gallery_court import _edge, planting, SOIL, GROUND, SCREEN, DEVICE
from gallery_lab import front
from gallery_fittings import TAG


UV = '竹叶脉络'
TINT = '竹院叶色'
STEMS = '侧院细竹与节箨'
TWIGS = '竹梢侧枝'
BLADES = '竹梢窄叶'
TWINER = '绕竿藤与须'
BROAD = '攀藤宽叶'
ANCHOR = (-64.123,147.01)
Z = Vector((0.,0.,1.))


def heading(a):
    return Vector((cos(a),sin(a),0.))


def texture(broad):
    """R, G and B store brightness, microrelief and cuticle roughness."""
    width,height = 192,384
    key = TAG+('攀藤网脉' if broad else '竹叶平行脉')
    require(key not in d.images,'Two bamboo textures')
    j,i = np.mgrid[0:height,0:width]
    x,y = 2.*(i+.5)/width-1.,(j+.5)/height
    u = np.abs(x)
    rib = np.exp(-np.square(x/(.018+(.036 if broad else .062)*(1.-y))))
    noise = np.random.default_rng(218+int(broad)).normal(0.,1.,x.shape)
    if broad:
        # Tapering branches from the midrib, with a sparse fine network.
        a = (y*6.7-.88*u-.31*u**3+.104*x)
        rays = (.5+.5*np.cos(tau*a))**24*(1.-u**1.45)
        veins = (.5+.5*np.cos(4.*tau*a+.56*np.sin(24*x)))**8
        veins *= (.51+.32*np.cos(73.*x+18*y)**4)
    else:
        a = x*(8.-.53*np.sin(3.*y))+.13*np.sin(4.*y*x)
        rays = (.5+.5*np.cos(tau*a))**8
        veins = (.5+.5*np.cos(2.65*tau*a+np.sin(x*11.)))**8
    margin = np.clip((u-.90)*10.,.0,1.)
    tone = .46+.093*y+.062*margin+.19*rib+.084*rays+.052*veins+.025*noise
    heightmap = .42+.42*rib+.16*rays+.078*veins+.036*noise
    rough = .426+.105*u+.037*rays+.036*noise
    tex = d.images.new(key,width=width,height=height,alpha=False,float_buffer=False)
    tex.colorspace_settings.name = 'Non-Color'
    values = np.stack((tone,heightmap,rough,np.ones_like(x)),axis=-1)
    tex.pixels.foreach_set(np.clip(values,.0,1.).astype('f').ravel())
    tex.update()
    tex.pack()
    return tex


def lamina(broad):
    mat = material(TAG+('攀藤叶' if broad else '披针竹叶'),
                   (.058,.133,.031) if broad else (.043,.098,.027),.52)
    nt = mat.node_tree
    link = nt.links.new
    main = next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    out = next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    main.location,out.location = (-410,550),(540,480)
    main.inputs['IOR'].default_value = 1.419
    main.inputs['Specular IOR Level'].default_value = .263 if broad else .31

    def node(t,x,y):
        b = nt.nodes.new('ShaderNode'+t)
        b.location = x,y
        return b

    def scale(c,v,x,y):
        mul = node('MixRGB',x,y)
        mul.blend_type = 'MULTIPLY'
        mul.inputs[0].default_value = 1.
        if isinstance(v,tuple):
            mul.inputs[2].default_value = (*v,1.)
        else:
            link(v,mul.inputs[2])
        link(c,mul.inputs[1])
        return mul.outputs[0]

    uv = node('UVMap',-1850,250)
    uv.uv_map = UV
    atlas = node('TexImage',-1620,250)
    atlas.image = texture(broad)
    atlas.extension = 'EXTEND'
    link(uv.outputs['UV'],atlas.inputs[0])
    levels = node('SeparateColor',-1298,268)
    link(atlas.outputs[0],levels.inputs[0])
    tint = node('VertexColor',-1310,513)
    tint.layer_name = TINT
    shade = scale(tint.outputs[0],levels.outputs[0],-1050,468)
    shade = scale(shade,(1.88,1.83,1.78),-802,631)
    link(shade,main.inputs[0])
    link(levels.outputs[2],main.inputs['Roughness'])
    bump = node('Bump',-801,49)
    bump.inputs['Strength'].default_value = .27
    bump.inputs['Distance'].default_value = .00039 if broad else .00017
    link(levels.outputs[1],bump.inputs['Height'])
    link(bump.outputs[0],main.inputs['Normal'])
    lit = scale(shade,(1.81,1.936,1.41),-727,-376)
    thin = node('BsdfTranslucent',-417,-400)
    link(lit,thin.inputs[0])
    share = node('MixShader',-80,318)
    share.inputs[0].default_value = .334 if broad else .411
    link(main.outputs[0],share.inputs[1])
    link(thin.outputs[0],share.inputs[2])
    # Each blade is a closed volume. Shade just its entering face for
    # transmitted rays so the very thin rim does not black out its back.
    geo = node('NewGeometry',-58,794)
    clear = node('BsdfTransparent',-60,106)
    reverse = node('MixShader',233,506)
    link(geo.outputs['Backfacing'],reverse.inputs[0])
    link(share.outputs[0],reverse.inputs[1])
    link(clear.outputs[0],reverse.inputs[2])
    link(reverse.outputs[0],out.inputs['Surface'])
    return mat


# Bottom face follows one lip to the other before folding back on the top.
# Clockwise on screen looking from the petiole toward the tip.
ARCS = ((.0,.032),(.18,.671),(.387,1.),(.61,.856),(.82,.516),(1.,.019))
OVAL = ((.0,.039),(.102,.699),(.284,.962),(.46,1.),(.691,.746),(.842,.412),(1.,.025))


def loft(rings,sides):
    out = []
    for k in range(0,(rings-1)*sides,sides):
        for j in range(sides):
            u,v = k+j,k+(j+1)%sides
            out.append((u,v,v+sides,u+sides))
    out += [tuple(reversed(range(sides))),tuple(range((rings-1)*sides,rings*sides))]
    return out


class Blades:
    def __init__(self,rng,broad=False):
        self.rng = rng
        self.wide = broad
        self.g = Shape()
        self.count = 0
        self.mat = lamina(broad)
        self.sections = OVAL if broad else ARCS
        self.faces = loft(len(self.sections),6)
        self.tint = []
        self.st = []
        for y,_ in self.sections:
            self.st.extend((x,y) for x in (0.,.5,1.,1.,.5,.0))

    def leaf(self,start,azimuth,elevation,length,colour,curl,near=False):
        u = heading(azimuth)
        v = Z.cross(u)
        r = self.rng.uniform
        twist = r(-.432,.432)
        roll = r(-.653,.653)
        swing = r(-.193,.193)
        width = length*(r(.321,.443) if self.wide else r(.064,.101))
        thick = .000476 if self.wide else .000336
        fold = r(.079,.247)
        skew = r(.825,1.169)
        p = []
        for t,shape in self.sections:
            # Grow in the direction of the tangent at the middle of each
            # successive segment. Even trailing blades retain their length.
            if t==0.:
                q = start.copy()
            else:
                z = elevation-curl*(t+previous)*.5
                q += (cos(z)*u+sin(z)*Z+swing*(1.-t-previous)*v)*(length*(t-previous))
            previous = t
            z = elevation-curl*t
            up = cos(z)*Z-sin(z)*u
            theta = roll+twist*(t-.5)
            b = v*cos(theta)+up*sin(theta)
            n = up*cos(theta)-v*sin(theta)
            wide = shape*width
            h = fold*wide
            left = q-wide*b+(.8*h)*n
            right = q+wide*skew*b+(1.2*h)*n
            # Both sides have their own vertices, including the live edge.
            p.extend([left,q,right,right+n*thick,q+n*thick,left+n*thick])
        if near and not all(clear(a,True) for a in p[::3]):
            return
        self.g.solid(p,self.faces,self.mat,range(len(self.faces)-2))
        self.tint.append((*colour,1.))
        self.count += 1

    def install(self,st,label):
        ob = st.add('竹院',label,self.g,note='近景为贴竿阔叶藤，后排为狭长青竹叶。叶身有两面、折痕和侧缘，细脉用程序纹理。')
        me = ob.data
        ii = np.empty(len(me.loops),dtype=np.int32)
        me.loops.foreach_get('vertex_index',ii)
        tex = np.asarray(self.st,dtype='f')[ii%len(self.st)]
        me.uv_layers.new(name=UV).data.foreach_set('uv',tex.ravel())
        colour = np.repeat(np.asarray(self.tint,dtype='f'),len(self.st),axis=0)
        me.color_attributes.new(name=TINT,type='BYTE_COLOR',domain='POINT').data.foreach_set(
            'color',colour.ravel())
        me.update()
        ob['叶数'] = self.count
        return ob


def clear(p,leaf=False):
    """Side limits include the frame, grille and the corridor soffit."""
    x,y,z = p
    if not -64.623<x<-57.519 or y>front(x)-(.176 if z<5.25 else .362):
        return False
    if x<-63.854 and y>147.209 and z<2.395:
        return False
    if z>8.26 and y>front(x)-.788:
        return False
    if 4.96<z<6.575 and (-64.61<x<-63.163 or -60.64<x<-59.21) and y>front(x)-.819:
        return False
    back = _edge(x)
    # The higher branches can fan out over the top of the eave.
    lower = -.46 if z>5.956 else (.20 if z>4.425 else .153)
    return y>back+lower and z>SOIL+(.021 if leaf else .01)


def colour(base,f):
    return tuple(c*f for c in base)


def stations():
    # A climbing vine and two ochre stems stand ahead of the denser growth.
    points = [(ANCHOR[0],ANCHOR[1],.024,.067,.005),
              (-63.679,146.695,.020,.057,-.091),
              (-63.427,146.622,.025,.012,.016)]
    rng = Random(303234)
    for _ in range(2600):
        if len(points)>=86:
            break
        x = rng.uniform(-64.389,-57.826)
        a,b,_ = planting(x)
        y = rng.uniform(a+.16,b-.167)
        if (-64.596<x<-63.154 or -60.652<x<-59.224) and y>front(x)-.918:
            continue
        if min((x-u)**2+(y-v)**2 for u,v,*_ in points)<.298**2:
            continue
        points.append((x,y,rng.uniform(.012,.031),rng.uniform(-.103,.103),
                       rng.uniform(-.118,.118)))
    return points


def culm(g,axis,height,radius,seed,palette):
    """Grow each internode with a slight taper and a raised collar."""
    wood,node,paper = palette
    rng = Random(seed)
    z = -.052
    levels = []
    k = 0
    while z < height-.136:
        start = z
        z = min(height,z+rng.uniform(.306,.49)*(1.-.203*(z/height)**2))
        a,b = axis(start),axis(z)
        top = radius*(1.-.74*(z/height)**2)
        low = radius*(1.-.74*(start/height)**2)
        n = 9 if z<4.1 else 7
        g.rod(a,b,low,wood,n,top)
        if z<4.8:
            g.rod(b-.009*Z,b-.002*Z,top*1.016,paper,n,top*1.148)
            g.rod(b-.002*Z,b+.0047*Z,top*1.148,node,n,top*1.059)
        if z>.33 and z<height-.19:
            levels.append((z,b,k))
        k += 1
    return levels


class Grove:
    def __init__(self):
        self.rng = Random(421531)
        self.canopy = Blades(self.rng)
        self.climber = Blades(self.rng,True)
        self.reeds,self.hair,self.cane = Shape(),Shape(),Shape()
        self.poles = []
        for k,t in enumerate(((.096,.186,.042),(.207,.283,.073),(.173,.249,.072),
                              (.074,.102,.034),(.039,.097,.024),(.18,.201,.080))):
            m = material(TAG+'竹青'+str(k),t,.392)
            grain(m,89.,.00042,.208)
            self.poles.append(m)
        self.node = material(TAG+'青竹节',(.083,.102,.044),.45)
        self.band = material(TAG+'竹箨脱痕',(.302,.236,.128),.72)
        self.twig = material(TAG+'竹叶细枝',(.105,.118,.048),.67)
        self.vine = material(TAG+'攀缘藤茎',(.104,.121,.033),.62)
        self.joints = self.branches = self.sprays = 0

    def tuft(self,axis,z,angle,vigour,young):
        """Paired fork and sprays alternate along each branch, leaving gaps."""
        rng,r = self.rng,self.rng.uniform
        origin = axis(z)
        start = origin
        a = angle
        shade = rng.choice(((.046,.115,.039),(.032,.085,.028),(.052,.149,.041),
                            (.078,.161,.036),(.089,.162,.045),(.037,.106,.02)))
        n = rng.choice((3,4,5))
        for j in range(n):
            a += r(-.122,.122)
            side = (-1)**j
            tip = start+vigour*(r(.081,.149)*heading(a)+r(.079,.143)*Z*(1.18-j*.247))
            if not clear(tip):
                return
            self.hair.rod(start,tip,.00291-.000464*j,self.twig,5,.00246-.000464*j)
            self.branches += 1
            if j or young:
                direction = a+side*r(.271,.527)
                bud = tip+(heading(direction)*r(.056,.089)+Z*r(.015,.088))*vigour
                if clear(bud):
                    self.hair.rod(tip,bud,.00158,self.twig,5,.00079)
                    self.sprays += 1
                    count = rng.randint(4,7)
                    for k in range(count):
                        t = k/(count-1)
                        age = (.78+.34*t)*r(.873,1.23)
                        b = direction+(-1)**k*r(.7,1.36)*(1.-.76*t)
                        e = r(.03,.55)+.405*t-(.31 if j>2 else 0.)
                        colour0 = (.284,.218,.083) if rng.random()<.033 else shade
                        self.canopy.leaf(tip.lerp(bud,t),b,e,r(.152,.275)*vigour,
                                         colour(colour0,age),r(.69,1.48),True)
            start = tip

    def bamboo(self):
        rng,r = self.rng,self.rng.uniform
        for i,(x,y,radius,dx,dy) in enumerate(stations()):
            base = Vector((x,y,SOIL))
            length = r(5.867,8.076) if i else 7.32
            bend = Vector((dx,dy,0.))
            sway = heading(r(.0,tau))*r(.04,.087)
            def pole(h):
                t = h/length
                return base+h*Z+bend*t+sway*(t*t-.29*t)
            palette = (self.poles[(2,1,5)[i] if i<3 else rng.randrange(6)],self.node,self.band)
            levels = culm(self.reeds,pole,length,radius,3105+i,palette)
            self.joints += len(levels)
            a = r(.0,tau)
            for z,p,k in levels:
                low = z<2.241
                chance = .205 if low else .522 if z<3.27 else .532 if z<5.23 else .093
                if (i==0 and z<3.71) or rng.random()>chance:
                    continue
                az = a+k*3.084
                for sign in (1,-1):
                    strength = r(.584,.825) if low else r(.824,1.143)
                    self.tuft(pole,z,az+sign*r(.343,.941),strength,low)
            if not i:
                self.wrap(pole)
        # Younger sprays at the sightline immediately beneath the grille.
        for j in range(136):
            x = r(-64.421,-59.813)
            lo,hi,_ = planting(x)
            y = r(lo+.088,hi-.108)
            base = Vector((x,y,SOIL))
            self.tuft(lambda k:base+k*Z,-.012,r(.0,tau),r(.696,1.126),True)

    def wrap(self,pole):
        rng,r = self.rng,self.rng.uniform
        for j in range(6):
            a = j*tau/6.
            end = (3.544,3.272,3.083,3.407,2.711,2.947)[j]
            count = round(end/.043)
            p = pole(-.027)+heading(a)*.029
            for k in range(1,count+1):
                t = k/count
                a += r(.201,.419)
                z = t*end
                q = pole(z)+heading(a)*(.029+.009*sin(k*.18))
                self.cane.rod(p,q,.0044-.0027*t,self.vine,6,.0043-.00272*t)
                p = q
                if z<.48 and rng.random()<.63:
                    continue
                d = a+r(-.445,.445)
                e = r(.04,.45)
                size = r(.071,.219)*(1.092+.244*sin(t*14.)-.43*t**5)
                for h in range(rng.choice((1,2,2,2,3))):
                    angle = d+r(-.197,.197)
                    b = q+size*(heading(angle)*.57+Z*e)
                    if not clear(b):
                        break
                    self.cane.rod(q,b,.0021-.00044*h,self.vine,5,.0018-.00042*h)
                    q = b
                    az = angle+(-1)**(k+h)*r(.31,1.22)
                    fresh = t>.83 and rng.random()>.18
                    tone = rng.choice(((.063,.178,.018),(.046,.133,.023),(.074,.153,.019),
                                       (.031,.106,.018),(.084,.169,.034)))
                    if fresh:
                        tone = rng.choice(((.138,.264,.027),(.181,.285,.041),(.189,.299,.054)))
                    tint = colour(tone,r(.918,1.42)*(.92+t*.611))
                    self.climber.leaf(b,az,r(.158,.99) if fresh else r(-.432,.624),
                                      r(.087,.149)*(.814 if fresh else 1.),tint,r(.48,1.248),True)
                    e -= .211


    def install(self,st):
        self.bamboo()
        reeds = st.add('竹院',STEMS,self.reeds,note='由院口两侧镜头估计近端竹竿、爬藤的位置，密度和高处枝叶为近似。')
        reeds['竿数'] = len(stations())
        reeds['侧枝候选节'] = self.joints
        hair = st.add('竹院',TWIGS,self.hair)
        hair['梢数'] = self.sprays
        hair['枝段'] = self.branches
        st.add('竹院',TWINER,self.cane)
        self.canopy.install(st,BLADES)
        self.climber.install(st,BROAD)


def install(st):
    Grove().install(st)


def verify():
    sc = scene('31')
    items = [sc.objects[TAG+label] for label in (STEMS,TWIGS,TWINER,BLADES,BROAD)]
    require(not any(o.name in scene('01').objects for o in items),'Culms reached legacy scene')
    for ob,n in zip(items[-2:],(len(ARCS),len(OVAL))):
        mesh = ob.data
        require(UV in mesh.uv_layers and TINT in mesh.color_attributes and
                ob['叶数']*n*6==len(mesh.vertices),'Blade attributes')
        maps = [v.image for v in mesh.materials[0].node_tree.nodes if v.type=='TEX_IMAGE']
        require(len(maps)==1 and maps[0].packed_file and tuple(maps[0].size)==(192,384),
                'Unpacked bamboo relief')
    for x,y,*_ in stations():
        a,b,_ = planting(x)
        require(a<y<b,'Outside the bed')
    soil = tree([sc.objects[TAG+GROUND]],Matrix.Identity(4))
    for x,y,*_ in stations():
        hit = soil.ray_cast(Vector((x,y,1.093)),Vector((0.,0.,-1.)),.5)[0]
        require(hit is not None and abs(hit.z-SOIL)<.015,'Ungrounded bamboo')
    # Keep the screened equipment visible. Never put a stalk through it.
    device = tree([sc.objects[TAG+SCREEN]]+
                  [sc.objects[TAG+DEVICE+f'·{i:03}'] for i in (0,5,6)],Matrix.Identity(4))
    require(not device.overlap(tree(items[:3],Matrix.Identity(4))),'Culm through grille')
    return dict(stems=items[0]['竿数'],sprays=items[1]['梢数'],bamboo=items[3]['叶数'],
                twiner=items[4]['叶数'],maps=2)
