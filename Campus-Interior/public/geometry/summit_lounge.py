# SPDX-License-Identifier: GPL-3.0-or-later
"""Fourth-floor seating below the stair. All mesh coordinates are metres.

Local -Y looks through the windows. The settee faces +X, the two separate
chairs face -X. Use the inner finished wall faces for the bounds. The frame
on the window side follows the optional shallow offset in the tiled wall.
"""
from math import cos, sin, pi, tau, sqrt, exp
from random import Random
from mathutils import Vector
from kit import Shape, material
from summit_surface import Surface
from survey_parts import grain, require, place, transform, section

_PREFIX = 'J5·憩·'
_Z = Vector((0, 0, 1))


def _finish(key, rgb, rough, metal=0., texture=None, coat=0., *, specular=.5, scatter=.382):
    m = material(_PREFIX+key, rgb, rough, metal)
    if texture:
        grain(m, *texture)
    if key.startswith('阔叶') and not m.node_tree.nodes.get('lamina'):
        t=m.node_tree
        bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
        low=key.startswith('阔叶矮盆')
        bs.inputs['Sheen Weight'].default_value=.043 if low else .185
        if low:
            bs.inputs['Specular IOR Level'].default_value=.18
        bs.inputs['Coat Weight'].default_value=.046 if low else .19
        bs.inputs['Coat Roughness'].default_value=.271
        trans=t.nodes.new('ShaderNodeBsdfTranslucent')
        trans.location=(132,-245)
        # Two thin cuticles, a green-shifted transmitted lobe and leaf wax.
        trans.inputs['Color'].default_value=(rgb[0]*2.86,rgb[1]*2.79,rgb[2]*1.62,1.)
        mix=t.nodes.new('ShaderNodeMixShader')
        mix.name='lamina'
        mix.location=(478,74)
        mix.inputs[0].default_value=scatter
        output=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
        output.location=(724,74)
        t.links.new(bs.outputs[0],mix.inputs[1])
        t.links.new(trans.outputs[0],mix.inputs[2])
        # Leaves are watertight solids. A transmitted ray must not shade
        # a second identical lamina on its way back out of the thin skin.
        geom=t.nodes.new('ShaderNodeNewGeometry')
        geom.location=(119,-611)
        exit_side=t.nodes.new('ShaderNodeBsdfTransparent')
        exit_side.location=(506,-184)
        thin=t.nodes.new('ShaderNodeMixShader')
        thin.location=(741,81)
        t.links.new(geom.outputs['Backfacing'],thin.inputs[0])
        t.links.new(mix.outputs[0],thin.inputs[1])
        t.links.new(exit_side.outputs[0],thin.inputs[2])
        t.links.new(thin.outputs[0],output.inputs[0])
        # Independent large veins and faint cream flecks, carried through
        # both lobes, soften the silhouette against a very bright window.
        s=Surface(m)
        broad=s.noise(13.7,-5,-2.,(1.6,1.35,.86),4.3,.37)
        detail=s.noise(133.,-5,-4.,detail=2.4)
        tone=s.mix(.29,broad,detail,-3.58,-2.38)
        shade=s.ramp(tone,((.464,0.),(.588,.076),(.635,.393),(.69,.82)),-2.56,-2.02)
        s.layer(shade,(.467,.571,.188,1.),.11,2.08)
        tint=s.b['Base Color'].links[0].from_socket
        s.bind(s.mix(1.,tint,(2.86,2.73,1.94,1.),1.34,-2.13,'MULTIPLY'),trans.inputs['Color'])
        s.bind(s.ramp(tone,((.28,.58),(.46,.388),(.69,.271)),.09,-3.81),s.b['Roughness'])
        bs.location=(569,121)
        trans.location=(571,-256)
        mix.location=(812,184)
        exit_side.location=(822,-139)
        thin.location=(1061,92)
        output.location=(1326,92)
    if coat and m.node_tree:
        bs = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        bs.inputs['Specular IOR Level'].default_value = specular
        bs.inputs['Coat Weight'].default_value = coat
        bs.inputs['Coat Roughness'].default_value = min(.34, rough*.84)
    return m


def _edge(m, spec, lift):
    # The rolled lip is rubbed smooth on both seats. Modulate the specular
    # level over the bend without moving the highlights with the camera.
    t=m.node_tree
    if t.nodes.get('rolled_welt'):
        return
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    coord=next(n for n in t.nodes if n.type=='TEX_COORD')
    split=t.nodes.new('ShaderNodeSeparateXYZ')
    split.location=(-722,-691)
    shape=t.nodes.new('ShaderNodeValToRGB')
    shape.name='rolled_welt'
    shape.location=(-401,-722)
    ramp=shape.color_ramp
    ramp.interpolation='EASE'
    for pt,pos in zip(ramp.elements,(.475,.55)):
        pt.position=pos
        pt.color=(spec,spec,spec,1.)
    for pos,amount in ((.504,.64),(.526,1.)):
        v=spec+lift*amount
        ramp.elements.new(pos).color=(v,v,v,1.)
    t.links.new(coord.outputs['Generated'],split.inputs[0])
    t.links.new(split.outputs['Z'],shape.inputs['Fac'])
    t.links.new(shape.outputs['Color'],bs.inputs['Specular IOR Level'])


def _leather(name, rgb, rough, coat, specular, lip=0.):
    m = _finish(name, rgb, rough, texture=(18., .00091, .103, (2.1, .8, 1.)),
                coat=coat, specular=specular)
    if lip:
        _edge(m, specular, lip)
    # A very shallow cellular grain over the broad, stretched colour variation.
    t = m.node_tree
    if not t.nodes.get('hide_cells'):
        bs = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
        tc = next(n for n in t.nodes if n.type == 'TEX_COORD')
        cell = t.nodes.new('ShaderNodeTexVoronoi')
        cell.name = 'hide_cells'
        cell.location = (-522, -448)
        cell.feature = 'DISTANCE_TO_EDGE'
        cell.inputs['Scale'].default_value = 530.
        t.links.new(tc.outputs['Object'], cell.inputs['Vector'])
        relief = t.nodes.new('ShaderNodeBump')
        relief.location = (-110, -470)
        relief.inputs['Strength'].default_value = .31
        relief.inputs['Distance'].default_value = .00032
        t.links.new(bs.inputs['Normal'].links[0].from_socket, relief.inputs['Normal'])
        t.links.new(cell.outputs['Distance'], relief.inputs['Height'])
        t.links.new(relief.outputs['Normal'], bs.inputs['Normal'])
    return m


def _foliage(short):
    hues=((.025, .103, .024), (.038, .142, .035), (.066, .185, .022),
          (.142, .311, .044), (.029, .098, .031))
    # The low plants beside the sofa keep a cool dark green. Light
    # travels further through the thinner canopy against the window.
    def dye(r,g,b):
        return (r*.538, g*.481, b*.921) if short else (r,g*1.04,b*1.64)
    name='阔叶矮盆' if short else '阔叶'
    return [_finish(name+str(j), dye(*c), .549+.021*j,
                    texture=(32., .00052, .307), scatter=.159 if short else .382)
            for j,c in enumerate(hues)]


def _palette():
    return dict(
        main=_leather('柑橘座面', (.381, .09, .01), .231, .013, .045, lip=.453),
        back=_leather('橙褐靠背', (.438, .084, .014), .245, .057, .216),
        side=_leather('陶橙围面', (.36, .044, .031), .322, .025, .098),
        pip=_finish('皮沿', (.315, .044, .009), .47),
        seam=_finish('接缝', (.155, .024, .007), .66),
        thread=_finish('压线', (.632, .207, .048), .58),
        chrome=_finish('拉丝扶手', (.718, .674, .602), .176, .903, (175., .0001, .049, (1., .87, .21))),
        foot=_finish('脚垫', (.022, .016, .013), .69),
        wood=_finish('胡桃木面', (.076, .019, .017), .35,
                     texture=(25., .00027, .21, (2.9, .19, 1.2)), coat=.01, specular=.044),
        leg=_finish('茶几方足', (.067, .018, .011), .39,
                    texture=(23., .00029, .21, (1.48, 1.48, .23)), coat=.16),
        brass=_finish('嵌牌', (.504, .289, .095), .35, .71),
        glaze=_finish('暖白釉盆', (.785, .753, .681), .295, coat=.27),
        soil=_finish('盆土', (.037, .018, .008), .94, texture=(175., .002, .42)),
        cane=_finish('棕柱', (.103, .064, .022), .91, texture=(71., .0019, .48, (2., 2., .34))),
        stem=_finish('叶柄', (.058, .138, .021), .55),
        mid=_finish('叶脉', (.118, .233, .046), .47),
        leaf=_foliage(False), low=_foliage(True),
        board=_finish('展牌面', (.828, .833, .788), .43, coat=.13),
        trim=_finish('展牌侧边', (.242, .316, .275), .36, .2),
        deep=_finish('展牌青', (.012, .129, .058), .5),
        pale=_finish('展牌浅绿', (.136, .377, .174), .53),
        print=_finish('展牌灰', (.221, .241, .205), .58),
        plate=_finish('展牌图块', (.026, .058, .087), .46))


def _loft(g, rings, mat, smooth=True):
    """Closed sweep. Keep separate cap normals on flat cuts."""
    m, n = len(rings), len(rings[0])
    p0, p1 = rings[:2]
    c = Vector(p0[0])
    normal = sum(((Vector(a)-c).cross(Vector(b)-c) for a, b in zip(p0, p0[1:]+p0[:1])), Vector())
    forward = sum((Vector(b)-Vector(a) for a,b in zip(p0,p1)), Vector())
    if normal.dot(forward) < 0:
        rings = [r[::-1] for r in rings]
    faces = [(j+i, j+(i+1)%n, j+(i+1)%n+n, j+i+n)
             for j in range(0, (m-1)*n, n) for i in range(n)]
    faces += [tuple(reversed(range(n))), tuple(range((m-1)*n, m*n))]
    g.solid([v for r in rings for v in r], faces, mat, range(len(faces)-2) if smooth else ())


def _wire(g, pts, r, mat, sides=6, guide=None, strip=None):
    """Parallel-transported section for welt, leaf rib or rolled steel."""
    pts = [Vector(v) for v in pts]
    rings = []
    u = Vector(guide) if guide else (pts[1]-pts[0]).orthogonal()
    for j, p in enumerate(pts):
        w = (pts[min(len(pts)-1,j+1)]-pts[max(0,j-1)]).normalized()
        u = (u-w*u.dot(w)).normalized()
        v = w.cross(u)
        radius = r(j/(len(pts)-1)) if callable(r) else r
        if strip:
            a,b = strip[0]*.5, strip[1]*.5
            e = min(b*.28, .0016)
            profile = list(_rect(a,b,e,3))
        else:
            profile = [(radius*cos(tau*k/sides),radius*sin(tau*k/sides)) for k in range(sides)]
        rings.append([tuple(p+u*x+v*y) for x,y in profile])
    _loft(g, rings, mat)


def _rect(a,b,r,n=4):
    r = min(r, a*.94, b*.94)
    for j,(i,k) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for s in range(n+1):
            t = pi*.5*(j+s/n)
            yield i*(a-r)+r*cos(t), k*(b-r)+r*sin(t)


def _eased(g, x, y, z0, z1, w, d, radius, mat, bevel=.003):
    e = min(bevel, radius*.8, (z1-z0)*.31)
    rings = []
    for z,r in ((z0,e),(z0+e*.33,e*.26),(z0+e,0),
                (z1-e,0),(z1-e*.33,e*.26),(z1,e)):
        rings.append([(x+a,y+b,z) for a,b in _rect(w*.5-r,d*.5-r,radius-r,3)])
    _loft(g, rings, mat)


def _curve(parts, count=5):
    for a,b,c,d in parts:
        for j in range(count):
            t = j/count
            yield tuple(x*(1-t)**3+3*y*t*(1-t)**2+3*z*t*t*(1-t)+w*t**3
                        for x,y,z,w in zip(a,b,c,d))


def _pad(g, half, double, back, m):
    # Different cross sections for the roll of the back and the turned-down
    # front edge of the seat. A broad low hollow surrounds the stitched seam.
    if back:
        shape = [((.008,.225),(.000,.32),(.002,.565),(.013,.669)),
                 ((.013,.669),(.015,.726),(.027,.747),(.054,.747)),
                 ((.054,.747),(.103,.747),(.186,.633),(.224,.563)),
                 ((.224,.563),(.249,.517),(.239,.473),(.222,.422)),
                 ((.222,.422),(.192,.361),(.18,.29),(.168,.225)),
                 ((.168,.225),(.148,.199),(.021,.201),(.008,.225))]
        cx,cz,mat = .109,.492,m['back']
    else:
        shape = [((.129,.238),(.115,.264),(.133,.351),(.151,.395)),
                 ((.151,.395),(.17,.428),(.262,.44),(.39,.443)),
                 ((.39,.443),(.514,.446),(.635,.451),(.687,.435)),
                 ((.687,.435),(.734,.424),(.732,.38),(.73,.343)),
                 ((.73,.343),(.729,.277),(.732,.231),(.708,.223)),
                 ((.708,.223),(.514,.217),(.15,.217),(.129,.238))]
        cx,cz,mat = .425,.329,m['main']
    section = list(_curve(shape,6))
    steps = [-half+.004, -half+.013, -half+.025, -half+.042]
    steps += [(-1+2*i/90)*(half-.058) for i in range(91)]
    if double:
        steps += [s*t for s in (-1,1) for t in (.0015,.003,.006,.013,.025)]
    steps += [half-.042,half-.025,half-.013,half-.004]
    def mark(x,y,z):
        end = (half-abs(y))/.049
        k = max(0,1-end)**1.63
        x -= (x-cx)*(.312 if back else .039)*k
        z -= (z-cz)*(.12 if back else .136)*k
        fold = (.0014*exp(-(y/.022)**2)+.0023*exp(-(y/.0027)**2)) if double else 0
        # Very shallow compression across the inside edge of the upholstery.
        phase = z if back else x
        a = abs(y) / half
        ripple = (.49*sin(108*y+8*phase+1.9*sin(17*y))+.38*sin(169*y-11*phase)+.21*sin(214*y+3*phase))
        if back:
            crease=.0018*ripple*exp(-((z-.546)/.06)**2)
            pull=.0031*sin(y*124.+15.*z+2.4*sin(12.*y))*exp(-((abs(y)-half+.089)/.126)**2)
            x -= min(1,max(0,(x-.089)/.105))*(fold+crease+pull)
            z -= max(0,(z-.62)/.126)*fold
        else:
            z -= .029*max(0,min(1,(z-.226)/.173))
            z -= max(0,(z-.32)/.12)*(fold+.00327*ripple*exp(-((x-.344)/.151)**2)+.0037*sin(a*pi)**2)
            x -= max(0,(x-.62)/.109)*(fold+.00123*ripple)
        return (x,y,z)
    _loft(g, [[mark(x,y,z) for x,z in section] for y in sorted(steps)], mat)
    if double:
        for y in (-.0043,.0043):
            line = [mark(x,y,z) for x,z in (section[8:23] if back else section[8:29])]
            _wire(g,line,.00079,m['pip'],5)
            # Small saddle stitches follow the actual turned seam, including
            # the downward roll of the front edge. No decal texture is needed.
            for a,b in zip(line,line[1:]):
                a,b = Vector(a),Vector(b)
                n = max(1,round((b-a).length/.009))
                for k in range(n):
                    g.rod(a.lerp(b,(k+.16)/n),a.lerp(b,(k+.74)/n),.00092,m['thread'],5)


def _arm(g, half, sign, m):
    # The leather wraps the round rear corner and scoops below the open
    # stainless loop at the front; there is daylight in the opening.
    samples = [.004,.009,.017,.031,.048,.074,.105,.148,.196,.254,.318,
               .353,.411,.471,.498,.513,.519,.522,.525]
    samples.extend(.525+.192*(1-cos(pi*.5*j/15)) for j in range(1,16))
    rings, welt = [], []
    for x in samples:
        radius = min(1,x/.091)
        edge = .075*(1-radius)**2
        thick = .078+.023*exp(-((x-.16)/.25)**2)-.029*(1-radius)**2
        h = .623+.107*exp(-((x-.083)/.131)**2)-.016*exp(-((x-.32)/.15)**2)
        if x>.525:
            h -= .125*sqrt(max(0,1-((x-.717)/.192)**2))
        base = .127+.008*edge
        y = sign*(half-edge-.5*thick)
        rings.append([(x,y+dy,(base+h)/2+dz) for dy,dz in _rect(thick*.5,(h-base)/2,.034,5)])
        if x<.525:
            welt.append((x,y+sign*.007,h-.0006))
    _loft(g,rings,m['side'])
    _wire(g,welt,.00159,m['pip'])
    cy = sign*(half-.038)
    outer = [(.719,cy,.005),(.719,cy,.022),(.719,cy,.484),(.719,cy,.545),(.719,cy,.548)]
    outer += [(.642+.077*cos(j*pi/64),cy,.548+.077*sin(j*pi/64)) for j in range(1,33)]
    outer += [(.639,cy,.625),(.606,cy,.625),(.568,cy,.625),(.52,cy,.625)]
    _wire(g,outer,.001,m['chrome'],guide=(0,1,0),strip=(.058,.013))
    inside = [(.717-.192*cos(pi*j/52),cy,.623-.125*sin(pi*j/52)) for j in range(27)]
    _wire(g,inside,.001,m['chrome'],guide=(0,1,0),strip=(.054,.011))
    _eased(g,.719,cy,0,.008,.015,.056,.003,m['foot'],.001)
    _eased(g,.069,cy,.004,.145,.044,.044,.005,m['chrome'])
    _eased(g,.069,cy,0,.009,.043,.043,.004,m['foot'],.001)


def _chair(m, width, double):
    g = Shape()
    half = width*.5
    _eased(g,.37,0,.127,.227,.684,width-.111,.024,m['side'],.007)
    _pad(g,half-.065,double,False,m)
    _pad(g,half-.048,double,True,m)
    for sign in (-1,1):
        _arm(g,half,sign,m)
    return g


def _table(m,w,d):
    g = Shape()
    # Near-flush apron, small brass insert and end grain on four separate feet.
    _eased(g,0,0,.413,.447,w,d,.017,m['wood'],.007)
    _eased(g,0,0,.408,.415,w-.016,d-.016,.008,m['leg'],.002)
    for s in (-1,1):
        x,y = s*(w/2-.042),s*(d/2-.042)
        _eased(g,x,0,.355,.413,.063,d-.159,.005,m['wood'])
        _eased(g,0,y,.355,.413,w-.159,.063,.005,m['leg'])
        for j in (-1,1):
            px = j*(w/2-.042)
            _eased(g,px,y,.004,.415,.076,.076,.006,m['leg'])
            _eased(g,px,y,0,.008,.068,.068,.004,m['foot'],.001)
        g.box(s*(w/2-.0097),0,.383,.0021,.054,.011,m['brass'])
    return g


def _pot(g,r,h,m,rng):
    # The inner glaze returns below the visible soil line.
    profile = [(.703,0),(.754,.005),(.77,.021),(.831,.198),
               (.964,.737),(.997,.926),(1.,.97),(.988,.991),(.968,1.),
               (.928,1.),(.913,.988),(.909,.968),(.861,.788),(.846,.76)]
    _loft(g,[[(r*a*cos(j*tau/36),r*a*sin(j*tau/36),h*b) for j in range(36)]
             for a,b in profile],m['glaze'])
    g.rod((0,0,h*.766),(0,0,h*.858),.855*r,m['soil'],36,.885*r)
    for _ in range(23):
        d = rng.uniform(.05,.80)*r
        a = rng.uniform(0,tau)
        x,y = d*cos(a),d*sin(a)
        g.rod((x,y,h*.852),(x+.001,y,h*rng.uniform(.861,.878)),rng.uniform(.003,.008),
              m['soil'] if rng.random()<.81 else m['cane'],5,.002)


def _blade(g, m, rng, foot, base, angle, length, width, pitch, turn, heart, colour):
    """A dished blade with a rolled midrib, parallel side veins and a tapered tip."""
    d = Vector((cos(angle),sin(angle),0))
    b = _Z.cross(d)
    phase, twist = rng.uniform(-pi,pi), rng.uniform(-.44,.44)
    curl = rng.uniform(-.14,.14) if heart else rng.uniform(-.29,.29)
    if not heart:
        twist *= 1.68
    v = base-foot
    stem = [foot+v*s+_Z*(.045*sin(pi*s)) for s in (0.,.27,.55,.8,1.)]
    _wire(g,stem,lambda t:.0038-.0022*t,m['stem'],5)
    rings, spine = [], []
    centre = base.copy()
    count = 22 if heart else 20
    for k in range(count+1):
        t = k/count
        theta = pitch-turn*t
        if k:
            mid = pitch-turn*((k-.5)/count)
            centre += (d*cos(mid)+_Z*sin(mid)+b*(curl*cos(t*pi)))*(length/count)
        tangent = d*cos(theta)+_Z*sin(theta)
        bank = twist*(.26+.74*t)+.063*sin(phase+4*t)
        side = b*cos(bank)+tangent.cross(b)*sin(bank)
        normal = tangent.cross(side)
        amplitude = max(.008,sin(pi*(t**(.68 if heart else .93))))**(.58 if heart else .83)
        w = width*amplitude
        notch = .207*w*exp(-((t-.094)/.125)**2) if heart else 0.
        def surface(u):
            a = abs(u)
            vein = sin(52*t-5*a+phase)
            ripple = (.011*vein+.014*sin(24*t+u+phase))*a*a
            if not heart:
                ripple += (.07*sin(19*t+4*u+phase)+.064*sin(27*t-3*u+phase))*a*a
            bevel = .105*a-.251*a*a+.024*exp(-(u/.107)**2)
            drift = u*w*(1+.06*sin(phase+u*2+4*t)+ripple)
            return centre+side*drift+normal*(w*(bevel+ripple))-tangent*(a*notch)
        # Two skins share the perimeter. Narrow end cuts close the petiole and point.
        face = [surface(u) for u in (-1.,-.8,-.55,-.29,-.095,0.,.095,.29,.55,.8,1.)]
        face += [face[i]-normal*(.00087+.00034*amplitude) for i in (9,7,5,3,1)]
        rings.append([tuple(p) for p in face])
        spine.append(surface(0.))
    _loft(g,rings,m['leaf'][colour])
    _wire(g,spine[:-2:2],lambda t:.00139-.00112*t,m['mid'],5)
    if heart and length>.13:
        for i in (3,6,9,12,15):
            for sign in (-1,1):
                path=[spine[i]]
                for j,dist in enumerate((1,2,3,4)):
                    q=Vector(rings[i+1+j][5+dist*sign])
                    q.z+=.00036
                    path.append(q)
                _wire(g,path,lambda t:.00063-.000516*t,m['mid'],4)


def _plant(m, seed, tall):
    g, rng = Shape(), Random(seed)
    if not tall:
        m=dict(m,leaf=m['low'])
    r,h = (.162,.306) if tall else (.158,.266)
    _pot(g,r,h,m,rng)
    if tall:
        g.rod((0,0,h*.825),(-.004,.006,1.196),.031,m['cane'],14,.023)
        for i in range(3):
            path = [(.029*cos(.33*j+i*2.1),.028*sin(.33*j+i*2.1),h*.84+j*.0274) for j in range(36)]
            _wire(g,path,.0053,m['stem'],6)
        for i in range(76):
            a = i*2.39996+rng.uniform(-.24,.24)
            tier = ((i+.34)/76)**.49
            stem = Vector((cos(a),sin(a),0))
            foot = stem*.017+_Z*(h*.85+.922*tier)
            base = foot+stem*rng.uniform(.061,.132)+_Z*rng.uniform(.039,.147)
            young = i>58
            _blade(g,m,rng,foot,base,a,rng.uniform(.158,.275),rng.uniform(.063,.107),
                   rng.uniform(.22,.89) if young else rng.uniform(-.34,.36),
                   rng.uniform(.74,1.14) if young else rng.uniform(1.09,1.74),
                   True,rng.choice((1,2,3,3)) if young else rng.choice((0,1,2,0,4,1)))
        # One of the larger leaves projects out on the room side of the cane.
        for i in range(4):
            a=-2.42+.28*i
            tip=Vector((cos(a),sin(a),0))
            height=.914+.119*i
            foot=tip*.021+_Z*height
            base=foot+tip*.182+_Z*.123
            _blade(g,m,rng,foot,base,a,.33-i*.01,.126,.269,1.118,True,(1,2,3,1)[i])
        # A few lighter vines turn down and branch away from the centre.
        for i in range(5):
            a=1.27*i+.492
            d=Vector((cos(a),sin(a),0))
            side=_Z.cross(d)
            root=_Z*(1.026+.084*sin(a))
            path=[root]
            for k in range(6):
                v=root+d*(.268-.176*exp(-1.07*k)) + side*(.061*sin(1.37*k+a)) - _Z*(.113*k)
                path.append(v)
                az=a+(-1 if k%2 else 1)*rng.uniform(.58,1.12)
                along=Vector((cos(az),sin(az),0))
                _blade(g,m,rng,v,v+along*.051+_Z*.041,az,.148,.079,
                       -.217+.172*sin(k),1.181,True,(i+k)%3)
            _wire(g,path,.0033,m['stem'],6)
        for i in range(7):
            a = i*2.39996
            d = Vector((cos(a),sin(a),0))
            foot = d*.045+_Z*(h*.83)
            base = foot+d*.028+_Z*rng.uniform(.055,.102)
            _blade(g,m,rng,foot,base,a,.112,.042,rng.uniform(.55,1.34),1.28,True,i%4)
    else:
        # Five overlapping fans. Older leaves hang past the rim while
        # the short new spears are held up by the inner stalks.
        for j in range(5):
            facing=j*2.39996+rng.uniform(-.41,.41)
            offset=Vector((cos(facing),sin(facing),0))*(.074 if j else .009)
            roll=rng.uniform(-.18,.18)
            count=14 if j==0 else 12
            for i in range(count):
                growth=(i+rng.random()*.45)/count
                a=facing+2.39996*i+rng.uniform(-.42,.42)
                d=Vector((cos(a),sin(a),0))
                foot=offset+d*.014+_Z*(h*.823)
                height=.111+.153*growth+rng.uniform(-.024,.032)
                base=foot+d*(.073-.045*growth)+_Z*height
                pitch=-.207+growth*1.22+rng.uniform(-.17,.26)+roll
                turn=rng.uniform(1.25,2.09) if growth<.75 else rng.uniform(.55,1.86)
                _blade(g,m,rng,foot,base,a,rng.uniform(.193,.295),rng.uniform(.029,.055),
                       pitch,turn,False,rng.choice((0,4,1,4,0,2)))
    return g


def _plaque(m, width, height, right):
    # Abstract blocks only. Wall cameras do not need legible notices or images.
    g = Shape()
    def panel(d,u,v,w,h,c,th=.001):
        g.box(d, u*width, v*height, th, w*width, h*height, c)
    panel(.009,0,.5,1,1,m['trim'],.006)
    panel(.0125,0,.5,.991,.994,m['board'],.002)
    for a in (-1,1):
        for k in (.059,.941):
            y,z = .449*a*width, k*height
            g.rod((0,y,z),(.015,y,z),.009,m['chrome'],12)
            g.rod((.015,y,z),(.017,y,z),.007,m['chrome'],12,.006)
    for v,s in ((.018,1),(.982,-1)):
        for j,c in enumerate(('pale','deep')):
            wave = []
            for i in range(17):
                t = i/16
                u = (t-.5)*.98
                w = (.029+.019*sin(4.9*t+j*2+v*4)+.026*t)
                wave.append((.014+j*.0015,u*width,(v+s*w)*height))
            rim = wave+[(wave[-1][0],wave[-1][1],height*v),(wave[0][0],wave[0][1],height*v)]
            if s>0:
                rim= rim[::-1]
            g.shell(rim,[(x+.0009,y,z) for x,y,z in rim],m[c])
    for j in range(5):
        panel(.0144,-.38,.806-.058*j,.042,.031,m['deep'])
    panel(.0144,-.129,.827,.336,.019,m['deep'])
    for j in range(10):
        length = (.71,.60,.65,.38,.69,.59,.67,.56,.61,.43)[j]
        for k in range(7):
            # Printed columns broken into tonal blocks below the green strip.
            y0=(-.295+length*k/7)
            l=length/7-.003*(1+(k+j)%3)
            panel(.0143,y0+l/2,.756-j*.046,l,.012 if k%3 else .009,m['print'])
    if right:
        for v in (.82,.844,.865):
            panel(.015,.248,v,.092,.021,m['brass'])
    if right:
        panel(.0145,.057,.192,.531,.129,m['plate'])
        for j in range(6):
            panel(.0153,-.14+.08*j,.189,.03,.035+.057*sin(j*.7),m['trim'])
    else:
        for j in range(3):
            for k in range(5):
                panel(.0145,.284-.253*j-k*.043,.195,.042,.103,m[('trim','deep','plate','pale')[(j+k)%4]])
        panel(.0145,-.054,.267,.691,.012,m['pale'])
    return g


def lounge(st, p, z, x0, x1, y0, y1, *, recess=0., split=None, placard_bottom=1.491):
    """Build the alcove only. x0 is the aisle-side wall surface. For y below
    split, the frame back sits at x0-recess. z is the finished floor level.
    The project-wide material palette p is not modified or required.
    """
    dx,dy = x1-x0,y1-y0
    require(dx>2.1 and dy>1.8, 'Lounge requires clear bounds')
    middle = -1.131
    split = middle if split is None else split
    require(y0+.37 < split < y1-.37, 'Invalid break between frames')
    m = _palette()
    sx,sy = min(1.,dx/2.58),min(1.,dy/2.61)
    left = -2.922
    start = len(st.objects)
    def insert(label,g,x,y,angle=0.,scale=(1.,1.,1.),lift=0.,note=''):
        a,b,c = scale
        g.verts = [(u*a,v*b,k*c) for u,v,k in g.verts]
        return st.add('楼梯下休息区',label,transform(g,place(x,y,z+lift,angle)),
                      note='四层梯下实拍。'+note+' 位置、尺度及背面为估建。')
    insert('窗侧双人沙发',_chair(m,1.795,True),left,middle,-.007,scale=(1.04*sx,sy,1.),
           note='橘色双座，坐面和靠背有中缝，不锈钢环形扶手。')
    # The chairs do not form a rigid pair. The front feet of the nearer
    # seat are skew to the aisle, and both are independent of the table.
    for x,y,theta,label in ((.209,-1.882,3.107,'近窗单人椅'),(.239,-1.091,2.950,'近廊单人椅')):
        insert(label,_chair(m,.776,False),x,y,theta,(1.03*sx,sy,1.),
               note='两张独立单人椅面向双人座，椅间可见双扶手。')
    insert('胡桃木矮茶几',_table(m,.635*sx,1.179*sy),-1.387,-1.344,-.025,scale=(1.,1.,.926),
           note='深色长方木几，长边平行沙发，两端四方足。')
    for j,(x,y,label) in enumerate(((-2.64,-2.54,'靠窗白盆阔叶'),
                                     (-2.65,.18,'靠廊白盆阔叶'),
                                     (1.018,-.698,'梯边攀缘绿植'))):
        g = _plant(m,739+j*17,j==2)
        # Keep the planter round except for compact diagnostic bounds.
        size = min(sx,sy)
        wx = .45 if j==2 else min(.98*(x-x0),.98*(x1-x),.38*sx)
        wy = (.405 if j==2 else .304)*sy
        def bent(u,s):
            # Compress only the last few centimetres of overhanging leaf tips.
            a = abs(u)
            if a<=s*.74:
                return u
            q = s*.26
            return (1 if u>0 else -1)*(s-q*exp(-(a-s*.74)/q))
        g.verts = [(bent(u*size,wx),bent(v*size,wy),
                    k+max(0.,k-.306)*.173 if j==2 else k*1.056) for u,v,k in g.verts]
        insert(label,g,x,y,note='长座两侧低盆，梯边另有攀缘绿植。叶姿、品种和株数为近似。')
    for j,(lo,hi,wall) in enumerate(((y0,split,x0-recess),(split,y1,x0))):
        insert(('近窗展牌','近廊展牌')[j],_plaque(m,min(.524,.69*(hi-lo)),.68,bool(j)),
               wall+.002,(-1.97,.045)[j],lift=placard_bottom,
               note='两张竖牌分别挂在墙面两段，绿边、四角安装件及内容分区作简化。')
    return st.objects[start:]
