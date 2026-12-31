# SPDX-License-Identifier: GPL-3.0-or-later
"""Close-range surfaces. No downloaded or photographic textures.

All shader coordinates are in local metres. The grain group already set
by the common helpers supplies sub-millimetre roughness to the solids.
"""
class Surface:
    def __init__(self,mat):
        self.t=mat.node_tree
        self.bs=next(n for n in self.t.nodes if n.type=='BSDF_PRINCIPLED')
        self.bind=self.t.links.new
        tc=next((n for n in self.t.nodes if n.type=='TEX_COORD'),None)
        self.p=(tc or self.new('TexCoord',-7,1)).outputs['Object']
        self.b=self.bs.inputs
        self.bs.location=(830,125)
        next(n for n in self.t.nodes if n.type=='OUTPUT_MATERIAL').location=(1140,125)

    def new(self,key,x,y):
        n=self.t.nodes.new('ShaderNode'+key)
        n.location=(x*230,y*287)
        return n

    def connect(self,source,socket):
        if hasattr(source,'node'):
            self.bind(source,socket)
        else:
            socket.default_value=source

    def mix(self,fac,base,over,x,y,mode='MIX'):
        m=self.new('MixRGB',x,y)
        m.blend_type=mode
        for i,s in enumerate((fac,base,over)):
            self.connect(s,m.inputs[i])
        return m.outputs[0]

    def ramp(self,source,stops,x,y):
        n=self.new('ValToRGB',x,y)
        self.bind(source,n.inputs['Fac'])
        el=n.color_ramp.elements
        for i,(pos,c) in enumerate(stops):
            e=el[i] if i<2 else el.new(pos)
            e.position=pos
            e.color=(*(c if isinstance(c,tuple) else (c,)*3),1.)
        return n.outputs[0]

    def noise(self,scale,x,y,stretch=None,detail=3.,distort=.1):
        point=self.p
        if stretch:
            a=self.new('VectorMath',x-1,y)
            a.operation='MULTIPLY'
            self.bind(point,a.inputs[0])
            a.inputs[1].default_value=stretch
            point=a.outputs[0]
        n=self.new('TexNoise',x,y)
        self.bind(point,n.inputs['Vector'])
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.648
        n.inputs['Distortion'].default_value=distort
        return n.outputs['Fac']

    def layer(self,mask,paint,x,y,mode='MIX'):
        c=self.b['Base Color']
        current=c.links[0].from_socket if c.links else tuple(c.default_value)
        self.bind(self.mix(mask,current,paint,x,y,mode),c)

def _chips(m,mortar):
    s=Surface(m)
    # Stone fragments have a distinct albedo inside their boundary; the
    # polishing layer reflects light over both matrix and aggregates.
    cells=s.new('TexVoronoi',-5,-2.2)
    cells.feature='F1'
    cells.distance='EUCLIDEAN'
    s.bind(s.p,cells.inputs['Vector'])
    cells.inputs['Scale'].default_value=105. if mortar else 88.
    tint=s.new('SeparateColor',-3.84,-1.93)
    s.bind(cells.outputs['Color'],tint.inputs[0])
    fleck=s.ramp(tint.outputs[0],((.12,(.055,.039,.032)),(.23,(.136,.109,.074)),
                                  (.44,(.328,.292,.235)),(.72,(.789,.673,.565)),
                                  (.93,(.967,.923,.841))),-2.89,-1.91)
    # Break up the edges so the chips are neither circular nor regular.
    dust=s.noise(537.,-5,-3.92,detail=1.)
    value=s.mix(.196,cells.outputs['Distance'],dust,-3.86,-3.29)
    bits=s.ramp(value,((.307,.962),(.382,0.)),-2.88,-3.04)
    s.layer(bits,fleck,1.23,-1.44)
    rough=s.noise(3.7,-2.35,-4.07)
    polish=((.24,.146),(.53,.259),(.81,.347)) if mortar else ((.24,.119),(.53,.18),(.81,.232))
    s.bind(s.ramp(rough,polish,.12,-3.18),
           s.b['Roughness'])
    if not mortar:
        s.b['Coat Weight'].default_value=.51
        s.b['Coat Roughness'].default_value=.114

def _grime(m,clear,tinted):
    s=Surface(m)
    # Hand smears and vertical water tracks remain visible against the skyline.
    track=s.noise(5.6,-5,-2.05,(2.4,2.4,.33),detail=5.,distort=.32)
    grain=s.noise(176.,-5,-4.22,detail=1.8)
    broken=s.mix(.36,track,grain,-3.7,-3.)
    patina=((.34,.0),(.48,.037),(.576,.103),(.692,.451)) if tinted else (
        (.34,.0),(.48,.094),(.576,.217),(.692,.731))
    mask=s.ramp(broken,patina,-2.26,-2.38)
    s.layer(mask,(.50,.409,.343,1.),1.32,1.25)
    s.bind(s.ramp(broken,((.303,.121),(.457,.247),(.655,.518)),.14,-1.82),s.b['Roughness'])
    if clear:
        s.bind(s.ramp(broken,((.298,.094),(.459,.161),(.586,.238),(.713,.56)),.14,-3.06),
               s.b['Alpha'])
    else:
        s.b['Coat Weight'].default_value=.119 if tinted else .196
        s.b['Coat Roughness'].default_value=.14

def _metal(m,iron):
    s=Surface(m)
    wear=s.noise(14.,-5,-2.31,(1.,1.,1.7),4.4,.31)
    pock=s.noise(186.,-5,-4.21,detail=2.)
    mix=s.mix(.44,wear,pock,-3.68,-3.02)
    rust=s.ramp(mix,((.197,(.038,.018,.017)),(.432,(.119,.049,.028)),
                       (.558,(.315,.137,.111)),(.721,(.434,.331,.309))),-2.39,-2.34)
    mask=s.ramp(mix,((.57,.0),(.61,.252),(.669,.984)) if iron else
                  ((.248,.14),(.385,.88),(.499,.51),(.659,.783)),-2.39,-3.34)
    s.layer(mask,rust,1.,-1.27)
    s.bind(s.ramp(wear,((.23,.258),(.464,.386),(.661,.737)),.31,-2.57),s.b['Roughness'])
    s.bind(s.ramp(mix,((.37,.621),(.599,.435),(.674,.091)),.31,-3.59),s.b['Metallic'])

def install(p):
    for k in ('step','granite','ivory','wax','wax2','tile','light','worn'):
        _chips(p[k],k not in ('wax','wax2','ivory'))
    for k in ('band','jade','river','opal','wave','glass'):
        _grime(p[k],k=='glass',k in ('band','jade','wave','river'))
    for k in ('iron','lower','rod','steel','bridge'):
        _metal(p[k],k not in ('steel','bridge'))
    # Paler chips interrupt the dark, thin band of polished stone.
    a=Surface(p['inlay'])
    pat=a.noise(175.,-4,-2.32,detail=2.)
    chip=a.ramp(pat,((.538,.0),(.65,.11),(.768,.86)),-2.43,-2.35)
    a.layer(chip,(.342,.322,.315,1.),1.2,-1.6)
    s=Surface(p['nose'])
    stain=s.noise(19.,-5,-2.47,(1.,1.1,.351),detail=4.3,distort=.216)
    rip=s.noise(145.,-5,-4.032,(1.,.79,.422),detail=1.8)
    wear=s.mix(.293,stain,rip,-3.81,-2.91)
    dye=s.ramp(wear,((.283,(.010,.011,.013)),(.479,(.020,.012,.017)),
                    (.556,(.041,.022,.026)),(.649,(.227,.103,.094))),-2.42,-2.29)
    s.layer(.873,dye,1.21,-1.6)
    s.bind(s.ramp(wear,((.32,.247),(.471,.538),(.648,.757)),.18,-2.91),s.b['Roughness'])
    for k in ('cord','twine','lint'):
        s=Surface(p[k])
        s.b['Sheen Weight'].default_value=.284
        s.b['Sheen Roughness'].default_value=.752
    for k in ('lamp','sky','frost','porcelain','plastic'):
        s=Surface(p[k])
        dirt=s.noise(9.6 if k!='sky' else 1.42,-5,-2.59,detail=5.)
        n=s.noise(131.,-5,-4.44,detail=1.5)
        d=s.mix(.42,dirt,n,-3.77,-2.58)
        dust_curve=((.525,.0),(.591,.022),(.678,.12),(.755,.19)) if k=='porcelain' else (
            (.525,.0),(.591,.081),(.678,.74),(.755,.88))
        spots=s.ramp(d,dust_curve,-2.5,-2.61)
        s.layer(spots,(.091,.062,.041,1.),1.4,-1.6)
        if k in ('lamp','frost','plastic','sky'):
            # Dust clusters collect on panes, pipe and globe diffuser.
            pin=s.noise(43. if k=='lamp' else 22.,-5,-5.91,detail=3.6)
            grain=s.mix(.23,pin,n,-3.74,-5.47)
            dust=s.ramp(grain,((.569,.0),(.622,.038),(.68,.487),(.737,.96)),-2.45,-5.97)
            s.layer(dust,(.152,.107,.082,1.),2.33,-.8)
        if k=='porcelain':
            s.b['Coat Weight'].default_value=.677
            s.b['Coat Roughness'].default_value=.06
        if k=='sky':
            # The roof behind the upper panes shades one edge. Use a
            # metre-space falloff rather than nine copies of the same noise.
            xyz=s.new('SeparateXYZ',-3.57,-4.36)
            s.bind(s.p,xyz.inputs[0])
            grad=s.new('MapRange',-2.49,-4.39)
            s.bind(xyz.outputs['X'],grad.inputs['Value'])
            for j,q in enumerate((-1.35,.96,.524,.001),1):
                grad.inputs[j].default_value=q
            noise=s.ramp(dirt,((.274,.0),(.53,.011),(.712,.044)),.09,-2.41)
            s.bind(s.mix(1.,grad.outputs['Result'],noise,1.4,-3.68,'ADD'),s.b['Emission Strength'])
