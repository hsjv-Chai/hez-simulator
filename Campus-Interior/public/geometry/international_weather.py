# SPDX-License-Identifier: GPL-3.0-or-later
"""Scale-separated surface variation for outdoor stone, stucco, brick and court floor."""
from international_parts import mat
from kit import d


def tint(m, label, scale, rgb, stretch=(1.,1.,1.), ramp=(.25,.7), contrast=1.):
    """Layer a broad exposure pattern above the grain, continuous across world-space seams."""
    t=m.node_tree
    if t.nodes.get(label):
        return
    shader=next(k for k in t.nodes if k.type=='BSDF_PRINCIPLED')
    base=shader.inputs['Base Color']
    def add(kind,x,y):
        n=t.nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        return n
    i=sum(n.name.startswith('ib_weather') for n in t.nodes)
    h=-618-390*i
    geo=add('NewGeometry',-1215,h)
    v=add('VectorMath',-1006,h)
    v.operation='MULTIPLY'
    v.inputs[1].default_value=stretch
    noise=add('TexNoise',-808,h)
    noise.name=label
    noise.inputs['Scale'].default_value=scale
    noise.inputs['Detail'].default_value=3.
    noise.inputs['Roughness'].default_value=.646
    tone=add('ValToRGB',-570,h)
    for key,p,value in zip(tone.color_ramp.elements,ramp,(rgb,(1.04,1.04,1.04))):
        key.position=p
        key.color=(*value,1.)
    mix=add('MixRGB',-258+i*214,h)
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=contrast
    if base.is_linked:
        t.links.new(base.links[0].from_socket,mix.inputs[1])
    else:
        mix.inputs[1].default_value=base.default_value
    for a,b in ((geo.outputs['Position'],v.inputs[0]),(v.outputs[0],noise.inputs['Vector']),
                (noise.outputs['Fac'],tone.inputs[0]),(tone.outputs[0],mix.inputs[2]),(mix.outputs[0],base)):
        t.links.new(a,b)


def install(st,m):
    for surface in (m.dark,m.silver):
        tint(surface,'ib_weather_polish',1.96,(.43,.445,.474),(.85,.85,1.33),(.274,.589))
        tint(surface,'ib_weather_drain',5.18,(.752,.729,.674),(2.6,2.6,.396),(.27,.48))
    for surface in (m.brick,m.red,m.cream,m.buff,m.band):
        tint(surface,'ib_weather_render',1.075,(.737,.719,.692),(2.8,2.8,.48),(.189,.524))
    for surface in [*m.paving,m.ground,m.step,m.asphalt,m.rise,m.edge]:
        tint(surface,'ib_weather_walk',1.279,(.536,.528,.503),(.811,.881,1.36),(.232,.576))
        tint(surface,'ib_weather_river',15.51,(.771,.792,.821),ramp=(.267,.538))
    for name in ('场地砖红胶粒','树下暗红胶面','球场橄榄绿短绒','后院红色胶面','草地冬黄','东沿干草坪','球场钢架旧漆'):
        surface=d.materials.get('J13·'+name)
        if surface:
            tint(surface,'ib_weather_field',.477,(.586,.517,.479),ramp=(.199,.589))
            tint(surface,'ib_weather_sand',12.389,(.718,.739,.609),ramp=(.287,.567))
    for name in ('旧阳光板','孔蓝防撞包柱','蓝色立柱包布','蓝绿立柱包布','褪色浅蓝柱套','蓝色张拉遮阳布'):
        surface=d.materials.get('J13·'+name)
        if surface:
            tint(surface,'ib_weather_fabric',2.238,(.48,.452,.412),(2.721,.487,.742),(.273,.56))


def coping_stone():
    c=mat('花台流痕石材',(.454,.369,.331),.659,detail=97,variation=.488)
    tint(c,'ib_weather_stains',2.456,(.531,.496,.514),(3.862,3.862,.474),(.286,.614))
    tint(c,'ib_weather_stripes',5.256,(.655,.662,.614),(6.433,6.433,.461),(.31,.548))
    return c
