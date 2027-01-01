# SPDX-License-Identifier: GPL-3.0-or-later
"""Scene 31 finishes. All image tiles are packed with the original campus.
Road coordinates are chainage, true crossfall distance, and distance to the edge.
The second coordinate follows both the curve and the straight extension.
"""
from math import tau
from kit import d, material
from survey_parts import require

PREFIX = 'J11·湖廊·'
LANE = '园路米坐标'


def plug(t, socket, value):
    if hasattr(value, 'is_output'):
        t.links.new(value, socket)
    else:
        socket.default_value = value


class Finish:
    def __init__(self, title, colour, rough=.65, metal=0.):
        self.mat = m = material(PREFIX + title, colour, rough, metal)
        self.t = m.node_tree
        self.bs = next(n for n in self.t.nodes if n.type=='BSDF_PRINCIPLED')
        self.pos = self.node('NewGeometry').outputs['Position']
        self.tint = (*colour, 1.)

    def node(self, name, *inputs):
        n = self.t.nodes.new('ShaderNode' + name)
        for s,v in zip(n.inputs,inputs):
            plug(self.t,s,v)
        return n

    def math(self, op, a, b=0.):
        n = self.node('Math',a,b)
        n.operation = op
        return n.outputs[0]

    def mul(self, *xs):
        y = xs[0]
        for x in xs[1:]:
            y = self.math('MULTIPLY',y,x)
        return y

    def add(self, a, b):
        return self.math('ADD',a,b)

    def scale(self, p, amount):
        n = self.node('VectorMath',p)
        n.operation = 'SCALE'
        plug(self.t,n.inputs['Scale'],amount)
        return n.outputs[0]

    def ramp(self, src, a, b, c, e):
        n = self.node('MapRange',src,a,b,c,e)
        n.clamp = True
        return n.outputs[0]

    def mix(self, a, b, fac=1., method='MULTIPLY'):
        n = self.node('MixRGB',fac,a,b)
        n.blend_type = method
        return n.outputs[0]

    def noise(self, size, octaves=4., gain=.61, pos=None):
        n = self.node('TexNoise')
        for k,v in [('Vector',self.pos if pos is None else pos),('Scale',size),
                    ('Detail',octaves),('Roughness',gain)]:
            plug(self.t,n.inputs[k],v)
        return n.outputs['Fac']

    def tile(self, key, period, avg, variation):
        uv = self.scale(self.pos,1./period)

        def texture(kind):
            n = self.node('TexImage',uv)
            n.image = d.images[key+'_'+kind+'.jpg']
            require(n.image.packed_file,'Missing campus finish '+key)
            n.projection = 'BOX'
            n.projection_blend = .16
            return n.outputs[0]

        value = self.node('RGBToBW',texture('color')).outputs[0]
        factor = self.ramp(value,avg*.26,avg*1.74,1.-variation,1.+variation)
        rough = self.node('RGBToBW',texture('rough')).outputs[0]
        return value,factor,rough

    def set(self,key,value):
        plug(self.t,self.bs.inputs[key],value)

    def relief(self,v,amount,strength=.55,previous=None):
        n = self.node('Bump')
        plug(self.t,n.inputs['Height'],v)
        plug(self.t,n.inputs['Distance'],amount)
        plug(self.t,n.inputs['Strength'],strength)
        if previous is not None:
            plug(self.t,n.inputs['Normal'],previous)
        self.set('Normal',n.outputs[0])
        return n.outputs[0]

    def ready(self):
        # Place deeper nodes further upstream, including shared inputs.
        tree = self.t
        root = next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
        depth = {}

        def visit(n,level):
            if depth.get(n,-1)>=level:
                return
            depth[n] = level
            for s in n.inputs:
                for link in s.links:
                    visit(link.from_node,level+1)

        visit(root,0)
        rows = {}
        for n,level in sorted(depth.items(),key=lambda it:it[1]):
            y = rows.get(level,0)
            n.location = (350-285*level,300-y)
            rows[level] = y+{'TEX_IMAGE':410,'BSDF_PRINCIPLED':720,
                             'TEX_NOISE':450,'MAP_RANGE':320}.get(n.type,260)
        return self.mat


def wear_finish(f,name):
    """Cast iron, wet edges and worn mortar run at different scales."""
    def feed(k):
        return f.bs.inputs[k].links[0].from_socket
    base = feed('Base Color')
    rough = feed('Roughness')
    normal = feed('Normal')
    lot = f.noise(.933,4.7,.75)
    dirt = f.noise(5.63,4.76,.715)
    grain = f.noise(54.,2.24,.561)
    sand = f.noise(286.,1.05)
    crevice = f.add(dirt,f.mul(grain,.665))
    bits = f.add(grain,f.mul(sand,.875))
    freckles = f.mul(f.ramp(bits,1.074,1.184,0.,1.),f.ramp(dirt,.46,.677,0.,1.))
    mottled = f.mul(f.ramp(lot,.317,.686,.821,1.19),f.ramp(crevice,.58,1.042,.763,1.189))
    if name=='顺坡拉毛水泥':
        lane = f.node('Attribute')
        lane.attribute_name = LANE
        edge = f.node('SeparateXYZ',lane.outputs['Vector']).outputs[2]
        curb = f.ramp(f.add(edge,f.mul(grain,.078)),.083,.438,.995,.0)
        shoulder = f.ramp(f.add(edge,f.mul(dirt,.16)),.13,.291,.639,.0)
        rain = f.ramp(f.add(dirt,f.mul(lot,.516)),.604,.825,.911,.24)
        residue = f.mul(curb,rain)
        bloom = f.mul(f.ramp(f.add(lot,f.mul(grain,.16)),.631,.731,0.,1.),
                      f.ramp(crevice,.852,1.06,0.,1.))
        stain = f.ramp(f.add(crevice,f.mul(sand,.285)),.983,1.17,.886,1.162)
        factor = f.mul(stain,mottled,f.ramp(shoulder,0.,.78,1.,.677))
        stain = f.mix(base,(1.05,1.063,.961,1.))
        stain = f.mix(stain,factor,.736)
        stain = f.mix(stain,(.378,.358,.304,1.),f.mul(bloom,.76),'MIX')
        stain = f.mix(stain,(.069,.068,.043,1.),f.mul(.529,residue),'MIX')
        stain = f.mix(stain,(.492,.465,.389,1.),f.mul(freckles,.425),'MIX')
        rough = f.mul(rough,f.ramp(curb,.057,.892,1.055,.892))
        f.set('Specular IOR Level',.319)
        amp = .00118
    elif name.startswith(('检查井回填','水泥方块')):
        is_tile = name.startswith('水泥方块')
        chip = f.ramp(f.add(crevice,f.mul(sand,.478)),.919,1.167,.556,1.14)
        stain = f.mix(base,(.907,.941,.821,1.))
        stain = f.mix(stain,f.mul(chip,mottled),.627 if is_tile else .727)
        stain = f.mix(stain,(.073,.047,.019,1.),
                      f.mul(f.ramp(lot,.476,.727,0.,.401),f.ramp(grain,.34,.69,0.,.818)),'MIX')
        stain = f.mix(stain,(.386,.363,.32,1.),f.mul(freckles,.521),'MIX')
        f.set('Specular IOR Level',.315)
        amp = .00153
    else:
        # Dark ribs and a rubbed crown with irregular retained oxide.
        patina = f.ramp(f.add(dirt,f.mul(sand,.228)),.46,.719,.29,1.)
        tint = (.49,.485,.464,1.) if name=='篦顶磨光' else (.594,.567,.51,1.)
        warm = f.ramp(bits,.861,1.188,0.,1.)
        stain = f.mix(f.mix(base,tint),mottled)
        stain = f.mix(stain,(.158,.058,.022,1.),f.mul(warm,patina,.752),'MIX')
        rough = f.add(f.mul(rough,.781),f.mul(patina,.267))
        f.set('Metallic',f.ramp(patina,.239,.907,.77,.33))
        amp = .000741
    f.set('Base Color',stain)
    f.set('Roughness',rough)
    f.relief(bits,amp,.662,normal)


def pavement():
    """Faded brushed cement with patches of aggregate and damp edges."""
    if PREFIX+'顺坡拉毛水泥' in d.materials:
        return d.materials[PREFIX+'顺坡拉毛水泥']
    f = Finish('顺坡拉毛水泥',(.159,.155,.133),.82)
    n = f.node('Attribute')
    n.attribute_name = LANE
    s,t,edge = f.node('SeparateXYZ',n.outputs['Vector']).outputs[:3]
    value,level,rough = f.tile('concrete_floor_03',3.27,.28,.491)
    cloud = f.noise(.795,6)
    grit = f.noise(27.4,3)
    wear = f.noise(3.4,5)
    # Depth falloff attenuates sub-pixel grooves. The long lines do not
    # continue through the access patch or turn into a world-aligned grid.
    dist = f.node('CameraData').outputs['View Distance']
    phase = f.add(t,f.mul(wear,.0065))
    sine = f.math('SINE',f.mul(phase,tau/.0246))
    groove = f.mul(f.ramp(sine,.59,.99,0.,1.),f.ramp(dist,3.,9.,1.,0.),
                   f.ramp(cloud,.31,.675,.23,1.),f.ramp(edge,.033,.13,.08,1.))
    perimeter = f.add(edge,f.mul(grit,.15))
    residue = f.mul(f.ramp(perimeter,.065,.431,.35,1.),
                    f.ramp(f.add(edge,f.mul(wear,.067)),.038,.132,.59,1.))
    grit_value = f.ramp(grit,.29,.72,.851,1.15)
    bleach = f.mul(f.ramp(wear,.55,.667,0.,1.),f.ramp(grit,.35,.63,.02,.7))
    mottled = f.mul(level,f.ramp(cloud,.27,.71,.612,1.412),grit_value,
                    f.ramp(bleach,.0,.67,1.,1.58),residue,f.ramp(groove,.05,.85,1.,.57))
    chips = f.ramp(f.add(wear,f.mul(grit,.56)),.91,1.035,0.,1.)
    runs = f.ramp(f.add(grit,f.mul(wear,.347)),.453,.587,1.,0.)
    stains = f.mul(f.ramp(cloud,.276,.405,1.,0.),runs)
    colour = f.mix(f.tint,f.mul(mottled,f.add(1.,f.mul(.232,chips)),
                                  f.ramp(stains,0.,1.,1.,.445)))
    patina = f.mul(f.ramp(edge,.015,.185,.49,0.),f.ramp(wear,.30,.62,.08,1.))
    f.set('Base Color',f.mix(colour,(.078,.086,.042,1.),patina,'MIX'))
    f.set('Roughness',f.add(f.ramp(rough,.1,.85,.525,.764),f.mul(grit,.125)))
    normal = f.relief(f.add(value,f.mul(grit,.39)),.0031,.71)
    f.relief(f.add(f.mul(groove,-1.),f.mul(f.noise(351.,2),.35)),.00144,.83,normal)
    wear_finish(f,'顺坡拉毛水泥')
    return f.ready()


def aggregate(f, name):
    """Two mineral sizes with separate masking and relief in metric space."""
    flags = name.startswith('汀步花岗石')
    curb = name.startswith('园路缘石')
    slab = flags or curb
    def input_value(key):
        return f.bs.inputs[key].links[0].from_socket
    albedo,bump = input_value('Base Color'),input_value('Normal')
    # Chip boundaries broken along the edges by a finer high contrast mask.
    fleck = f.noise(69. if flags else 92.,1.6,.56)
    grain = f.noise(238.,1.26,.54)
    shift = f.add(fleck,f.mul(grain,.36))
    coal = f.ramp(shift,.49,.642,.178 if flags else .249,1.)
    salt = f.ramp(shift,.722,.875,1.,2.096 if slab else 1.62)
    dist = f.node('CameraData').outputs['View Distance']
    weight = f.ramp(dist,2.5,9.5,.99 if flags else (.733 if curb else .549),.18 if flags else .051)
    grit = f.mul(coal,salt,f.ramp(grain,.315,.74,.464,1.527))
    washed = f.ramp(f.noise(.683,5),.313,.713,.941,1.13)
    base = f.mix(albedo,grit,weight)
    chalk = f.mul(f.ramp(shift,.778,.967,0.,1.),f.ramp(grain,.367,.63,.24,1.),weight)
    hue = (1.061,1.068,1.018,1.) if slab else (1.011,.957,.884,1.)
    base = f.mix(f.mix(base,hue),washed)
    f.set('Base Color',f.mix(base,(.586,.558,.513,1.),chalk,'MIX'))
    f.relief(f.mul(weight,shift),.00218 if flags else .00124,.87,bump)
    f.set('Specular IOR Level',.298 if flags else .387)


def stone(name, rgb, period=1.66, var=.2, grain=.0012, metal=0., roughness=.73,
          tile='concrete_floor_03', avg=.28):
    if PREFIX+name in d.materials:
        return d.materials[PREFIX+name]
    f = Finish(name,rgb,roughness,metal)
    image,level,rough = f.tile(tile,period,avg,var)
    a = f.noise(1.68,6.)
    b = f.noise(21.,3.)
    micro = f.noise(393.,2.)
    stain = f.mul(level,f.ramp(a,.3,.685,1.-var,1.+var),
                  f.ramp(b,.27,.75,1.-var*.77,1.+var*.62),
                  f.ramp(micro,.29,.74,.80,1.21))
    if name.startswith(('园路缘石','台基芝麻灰','压顶米石','柱脚磨石','汀步花岗石','检查井回填')):
        z = f.node('SeparateXYZ',f.pos).outputs[2]
        chips = f.ramp(f.add(b,f.mul(micro,.571)),.894,1.054,0.,1.)
        if name.startswith('台基'):
            foot = f.ramp(f.add(z,f.mul(b,.127)),.288,.402,.403,1.)
            lip = f.ramp(f.add(z,f.mul(micro,.068)),.639,.765,1.,.458)
        elif name.startswith('园路'):
            foot = f.ramp(f.add(z,f.mul(b,.086)),.252,.343,.346,.982)
            lip = f.ramp(f.add(a,f.mul(b,.46)),.559,.856,.64,1.04)
        elif name.startswith('柱脚'):
            foot,lip = f.ramp(z,.881,1.026,.465,1.),1.
        elif name.startswith('检查井'):
            foot,lip = f.ramp(a,.362,.613,.64,1.207),f.ramp(b,.27,.695,.669,1.35)
        else:
            foot,lip = 1.,f.ramp(a,.267,.68,.81,1.053)
        stain = f.mul(stain,foot,lip,f.add(1.,f.mul(chips,.773)))
    f.set('Base Color',f.mix(f.tint,stain))
    f.set('Roughness',f.add(f.ramp(rough,.15,.91,roughness-.15,roughness+.03),
                            f.mul(b,.096)))
    normal = f.relief(f.add(image,f.mul(b,.45)),grain*1.72,.72)
    f.relief(micro,grain*.62,.58,normal)
    if name.startswith(('汀步花岗石','园路缘石','台基芝麻灰','压顶米石','柱脚磨石')):
        aggregate(f,name)
    elif name.startswith(('检查井回填','水泥方块','井圈旧铁','篦顶磨光')):
        wear_finish(f,name)
    return f.ready()


def sod():
    f = Finish('短草与裸土',(.132,.136,.047),.92)
    a = f.noise(1.512,6.)
    b = f.noise(12.5,4.)
    raw,detail,rough = f.tile('grass_ground',1.84,.185,.58)
    colour = f.mix((.102,.078,.043,1.),f.tint,f.ramp(a,.28,.56,.12,1.),'MIX')
    f.set('Base Color',f.mix(colour,f.mul(detail,f.ramp(b,.26,.71,.641,1.178))))
    f.set('Specular IOR Level',.14)
    f.relief(f.add(raw,f.mul(f.noise(167.,3),1.2)),.008,.71)
    return f.ready()
