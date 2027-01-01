# SPDX-License-Identifier: GPL-3.0-or-later
"""Flamed stone in V37, with two observed joint grids.

Project along surveyed building axes. The platform and the arc have slightly
different pitches in the solved frames. Keep a break at the last column.
World space makes diagonal cuts against the curving fascia and pillars.
"""
from math import cos, sin
from kit import d
from gallery_surface import PREFIX, Finish

GALLERY = (-64.315,143.197,.785,.718,.01990)
TERRACE = (-79.061,145.681,.688,.687,.03051)
STONE = ('廊下暖灰火烧面','厅前石坪·分格')


def flags(apron=False):
    label = STONE[int(apron)]
    if PREFIX+label in d.materials:
        return d.materials[PREFIX+label]
    x0,y0,a,b,angle = TERRACE if apron else GALLERY
    tint = (.386,.323,.269) if apron else (.301,.231,.185)
    f = Finish(label,tint,.641)
    x,y,z = f.node('SeparateXYZ',f.pos).outputs[:3]
    x,y = f.add(x,-x0),f.add(y,-y0)
    ca,sa = cos(angle),sin(angle)
    u = f.add(f.mul(x,ca),f.mul(y,sa))
    v = f.add(f.mul(x,-sa),f.mul(y,ca))
    def cut(p,pitch):
        q = f.mul(p,1./pitch)
        cell = f.math('FLOOR',q)
        s = f.math('ABSOLUTE',f.add(f.math('FRACT',q),-.5))
        return cell,f.add(.5*pitch,f.mul(s,-pitch))
    col,along = cut(u,a)
    row,across = cut(v,b)
    edge = f.math('MINIMUM',along,across)
    cell = f.node('CombineXYZ',col,row,1.83).outputs[0]
    colour = f.node('TexWhiteNoise',cell).outputs['Value']
    level = f.ramp(colour,.0,1.,.882,1.108)
    val,scale,rough = f.tile('granite_tile',2.124,.122,.417)
    haze,grit = f.noise(.83,5.),f.noise(87.,3.)
    mica = f.noise(564.,1.75)
    swell = f.mul(scale,level,f.ramp(haze,.31,.72,.836,1.161),f.ramp(grit,.28,.69,.686,1.321),
                  f.ramp(mica,.22,.71,.47,1.57))
    vein = f.noise(13.8,3.9)
    base = f.mix(f.tint,(.191,.157,.131,1.),f.ramp(vein,.472,.756,.0,.261),'MIX')
    # Intact stones, a pale worn rim, and narrow dark infill. Broaden
    # distant joints gently and reduce contrast as they become sub-pixel.
    dist = f.node('CameraData').outputs['View Distance']
    footprint = f.ramp(dist,1.,19.,.00019,.0046)
    chipped = f.add(edge,f.mul(f.add(grit,-.5),.0027))
    profile = f.ramp(chipped,.00059,f.add(footprint,.00308),1.,0.)
    mortar = f.mul(profile,f.ramp(dist,1.,21.,.89,.377))
    shoulder = f.ramp(edge,.003,.0086,.277,0.)
    wear = f.ramp(edge,.012,.056,.911,1.)
    exposed = f.mix(f.mix(base,f.mul(swell,wear)),(.452,.411,.362,1.),shoulder,'MIX')
    void = f.mix((.036,.031,.027,1.),(.109,.077,.061,1.),grit,'MIX')
    f.set('Base Color',f.mix(exposed,void,mortar,'MIX'))
    gloss = f.add(f.ramp(rough,.16,.87,.388,.65),f.mul(grit,.086))
    f.set('Roughness',f.add(gloss,f.mul(profile,.186)))
    f.set('Specular IOR Level',.318)
    normal = f.relief(f.add(f.mul(val,.571),f.add(f.mul(grit,.407),f.mul(mica,.209))),.00198,.626)
    f.relief(f.ramp(chipped,.0011,.0062,0.,1.),.0016,.591,normal)
    m = f.ready()
    m['石板模数估计'] = [a,b]
    m['资料'] = 'V37，走廊展板旁与音乐厅外石坪分别反投。分缝宽、表面起伏及被遮挡区间距均为估计。'
    return m
