# SPDX-License-Identifier: GPL-3.0-or-later
"""The small bush at the path light and sparse arching shoots on the opposite bank.

Reuse the gallery's closed leaf blades, wax relief and branch collision test.
Petals, buds and fallen petals can be switched off together. Plant species,
leaf count and flowers are estimates from the approach, not a planting record.
"""
from math import sin, cos, tau, pi, atan2
from random import Random

import numpy as np
from mathutils import Vector
from kit import Shape, d, material, scene
from gallery_surface import PREFIX, Finish
from gallery_grass import translucency
from gallery_hedge import _Hedge, _BASIC, _SMALL, UV
from gallery_junction import LAMP, add, grade
from survey_parts import ball, require

Z = Vector((0.,0.,1.))
# The first pair are fading on the lamp side, the third faces the approach.
# Centre, axis, radius, and petal shade. The two smaller tips are buds.
FLOWERS = (
    ((1.302,-1.273,.837),(-.53,-.77,.15),.034,1),
    ((1.46,-1.439,.818),(-.71,-.55,-.31),.031,1),
    ((1.762,-1.299,.922),(-.37,-.79,.48),.041,0),
    ((1.883,-1.524,.792),(-.19,-1.,.19),.034,1),
    ((1.369,-1.027,.835),(-.69,-.37,.74),.017,0),
    ((1.485,-.935,.866),(-.45,.09,.87),.013,1),
)


def radial(a):
    return Vector((cos(a),sin(a),0.))


def paint_trunks():
    """An object override leaves the old bark and all the shared trees intact."""
    f = Finish('岔口白灰树皮',(.061,.047,.025),.864)
    q = f.node('TexCoord').outputs['Object']
    z = f.node('SeparateXYZ',q).outputs[2]
    v = f.node('VectorMath',q,(1.,1.,4.5))
    v.operation = 'MULTIPLY'
    grain = f.noise(24.,3.2,.61,v.outputs[0])
    mark = f.noise(9.,3.7,.55,q)
    chips = f.noise(99.,2.8,.56,q)
    boundary = f.add(z,f.mul(.081,mark))
    alpha = f.mul(f.ramp(boundary,.763,.779,1.,0.),f.ramp(z,-.004,.051,.22,1.))
    bare = f.ramp(f.add(grain,f.mul(.39,chips)),.367,.558,.159,1.)
    ivory = f.mix((.563,.567,.543,1.),f.ramp(grain,.2,.68,.55,1.05))
    bark = f.mix(f.tint,f.ramp(mark,.228,.762,.49,1.525))
    f.set('Base Color',f.mix(bark,ivory,f.mul(alpha,bare),'MIX'))
    f.set('Specular IOR Level',.269)
    f.relief(f.add(grain,f.mul(mark,.673)),.0048,.572)
    coat = f.ready()
    sc = scene('31')
    for i in (2,4):
        tree = sc.objects[PREFIX+'汀步远景%02d'%i]
        slot = tree.material_slots[0]
        slot.link = 'OBJECT'
        slot.material = coat


def petals():
    shades = []
    for i,rgb in enumerate(((.737,.018,.158),(.636,.071,.155),(.367,.017,.054),
                             (.385,.138,.076))):
        f = Finish('岔口花瓣'+str(i),rgb,.597)
        vein = f.noise(502.,2.1,.56)
        edge = f.noise(62.,3.)
        shade = f.mix(f.tint,(.907,.363,.386,1.),f.ramp(edge,.35,.78,.0,.294),'MIX')
        colour = f.mix(shade,f.ramp(vein,.27,.708,.786,1.118))
        f.set('Base Color',colour)
        f.set('Specular IOR Level',.186)
        f.relief(vein,.000154,.314)
        translucency(f,colour,.257)
        shades.append(f.ready())
    return shades


def petal(g,p,axis,u,v,r,k,phase,mat,flat=False):
    """A cupped petal. Curl the free rim and the two sides independently."""
    vs,fs = [],[]
    for j in range(7):
        t = j/6
        for m in range(7):
            s = m/3.-1.
            w = (.057+.557*sin(2.38*t)**.82)*s
            a = w+.14*t+.047*sin(3.2*t+phase)
            reach = (.086+.926*t)*(1.-.19*s*s+.041*sin(6.*s+phase)*t)
            h = (.08+.13*k+.07*sin(phase))*(t-.2)+.156*w*w
            h += (.19*t*t-.062*t*t*t)+.058*t*t*sin(6.5*s+phase)
            if flat:
                h = .004+.11*s*s+.075*(1.-t)**2+.053*t*t*(1.+sin(phase))
            vs.append(p+r*(reach*(cos(a)*u+sin(a)*v)+axis*h))
            i = j*7+m
            if j and m:
                fs.extend(((i-8,i-1,i),(i-8,i,i-7)))
    g.solid(vs,fs,mat,range(len(fs)))


def bloom(st):
    rng = Random(123108)
    colours = petals()
    yellow = material(PREFIX+'岔口花蕊',(.668,.302,.043),.57)
    green = material(PREFIX+'岔口花萼',(.071,.117,.028),.676)
    g = Shape()
    for xyz,aim,r,tint in FLOWERS:
        tip,direction = Vector(xyz),Vector(aim).normalized()
        u = direction.orthogonal().normalized()
        v = direction.cross(u)
        base = tip-.012*direction
        g.rod(base-.005*direction,base+.007*direction,.004,green,9,.008)
        if r<.022:
            ball(g,*tip,r*.72,r*.713,r*.975,colours[tint],10,7)
            continue
        for k,n in enumerate((6,5,4,3)):
            for j in range(n):
                phase = k*1.46+j*tau/n+rng.uniform(-.11,.11)
                blade = u*cos(phase)+v*sin(phase)
                p = tip+direction*(k*.0036-.0083)
                hue = 2 if k==3 and j==0 else tint
                petal(g,p,direction,blade,direction.cross(blade),r*(1.-k*.192),
                      k,phase,colours[hue])
        for j in range(9):
            stem = tip+.0037*(u*cos(.698*j)+v*sin(.698*j))
            end = stem+direction*rng.uniform(.007,.013)
            g.rod(stem,end,.00046,yellow,4,.00036)
            ball(g,*end,.00087,.00094,.00118,yellow,6,4)
    for i in range(17):
        a = rng.uniform(-pi,pi)
        p = Vector((1.334,-1.376,0.))+radial(a)*rng.uniform(.145,.36)
        p.z = grade(p.x,p.y)+.008
        if (p.x-LAMP[0])**2+(p.y-LAMP[1])**2<.014:
            continue
        u = radial(rng.random()*tau)
        petal(g,p,Z,u,Z.cross(u),rng.uniform(.021,.034),0,a,colours[rng.choice((1,2,2,3))],True)
    ob = add(st,'灯旁零星花与落瓣',g,group='可隐藏·花期',
             note='十二月沿石径回拍可见几朵粉花、较小花苞和落瓣。花量与花色仅供本次季相对照。')
    ob['花头数'] = sum(r>.022 for _,_,r,_ in FLOWERS)
    ob['花苞数'] = sum(r<.022 for _,_,r,_ in FLOWERS)


def foliage(seed):
    leaves = [d.materials[PREFIX+'绿篱叶修剪'+str(i)] for i in range(9)]
    wood = material(PREFIX+'岔口浅褐木质枝',(.092,.051,.029),.799)
    return _Hedge(seed,'修剪',leaves,wood,close=True)


def leaf(h,p,heading,elevation,small,tint):
    u = cos(elevation)*radial(heading)+sin(elevation)*Z
    side = radial(heading+pi/2)
    rand = h.rng.uniform
    length = rand(.041,.072) if small else rand(.049,.09)
    width = length*(rand(.088,.143) if small else rand(.19,.275))
    h.broadleaf(p,u,side,u.cross(side),length,width,rand(.066,.217),
                rand(-.65,.67),rand(-.55,.59),rand(.129,.225),tint,
                _SMALL if small else _BASIC)


def finish(st,h,label,note):
    h.space_leaves()
    require(h.count>180 and len(h.uv)==len(h.g.verts),'Check rooted leaf sprays')
    ob = add(st,label,h.g,group='岔口花木',note=note)
    mesh = ob.data
    mesh.set_sharp_from_angle(angle=1.17)
    uv = mesh.uv_layers.new(name=UV,do_init=False)
    ids = np.empty(len(mesh.loops),dtype='i')
    mesh.loops.foreach_get('vertex_index',ids)
    uv.data.foreach_set('uv',np.asarray(h.uv,dtype='f')[ids].ravel())
    uv.active_render = True
    mesh.update()
    ob['HZ2_叶片数'] = h.count


def bush(st):
    h = foliage(753191)
    rand = h.rng.uniform
    root = Vector((1.642,-1.292,grade(1.642,-1.292)-.013))
    start = root+Vector((-.029,.013,.158))
    h.stem(root,start,.027,.019,9)
    forks = []
    for i in range(7):
        a = i*tau/7+.262
        p = start+radial(a)*rand(.089,.134)+Z*rand(.092,.16)
        h.stem(start,p,.012,.0073,6)
        forks.append(p)
    def nearest(pt):
        return min(forks,key=lambda q:(q-pt).length_squared)
    for xyz,aim,_,_ in FLOWERS:
        p = Vector(xyz)-Vector(aim).normalized()*.013
        q = nearest(p)
        bend = q.lerp(p,.64)-Z*.019
        h.stem(q,bend,.0052,.0039,5)
        h.stem(bend,p,.0039,.0027,5)
        for j in range(5):
            a = atan2(p.y-q.y,p.x-q.x)+(-1 if j%2 else 1)*rand(.57,1.42)
            leaf(h,bend.lerp(p,.06+.161*j),a,rand(-.461,.198),False,h.rng.randrange(2,7))
    for layer,(count,z,r) in enumerate(((11,.528,.84),(16,.649,1.),(14,.746,.91),(9,.797,.59))):
        for i in range(count):
            a = tau*(i+.37*layer+rand(-.118,.118))/count
            p = Vector((1.591+.367*r*cos(a),-1.29+.259*r*sin(a),z+rand(-.031,.036)))
            # Leave a hand-width pocket around the outside of the path light.
            if (p.x-LAMP[0])**2+(p.y-LAMP[1])**2<.025:
                p.x += .132
            if p.y>-1.059 and p.x>1.57:
                p.y = -1.064
            q = nearest(p)
            shoulder = q.lerp(p,.57)-Z*.017
            h.stem(q,shoulder,.0051,.0036,5)
            for k in (-1,1):
                tip = p+radial(a+pi/2)*k*rand(.024,.048)+Z*rand(-.033,.028)
                h.stem(shoulder,tip,.0034,.0013,4)
                for j in range(9):
                    b = a+(-1 if j%2 else 1)*rand(.22,1.28)
                    point = shoulder.lerp(tip,.126+.105*j)
                    tint = h.rng.choice((1,2,2,3,4,5,5,6))
                    if h.rng.random()<.016 and j>5:
                        tint = 7
                    leaf(h,point,b,rand(-.65,.342)+layer*.096,False,tint)
    # Trim only foliage entering the lamp, flowers or the face of the high stone.
    def fits(p):
        if (p.x-LAMP[0])**2+(p.y-LAMP[1])**2<.012 and p.z<.812:
            return False
        if p.x>1.48 and p.y>-.999:
            return False
        return all((p-Vector(c)).length_squared>(r+.008)**2 for c,_,r,_ in FLOWERS)
    h.pending = [b for b in h.pending if all(fits(p) for p in b[0])]
    finish(st,h,'灯旁低灌和花枝','灯后的低灌与后方常绿圆灌分株。矮粗干靠近斜石，细枝略高于灯盖。树种及背面未核。')


def bank(st):
    h = foliage(53191)
    rand = h.rng.uniform
    for x,y,size in ((-1.306,-3.021,.984),(-1.613,-2.716,1.103),(-1.184,-2.448,.764),
                     (-1.496,-1.961,1.02),(-1.293,-1.398,.884),(-1.382,-.973,.682)):
        root = Vector((x,y,grade(x,y)-.019))
        for i in range(11):
            a = i*2.399963+rand(-.291,.291)
            side = radial(a+pi/2)
            spread = rand(.492,.911)*size
            height = rand(.531,1.138)*size
            base = root+radial(a)*rand(.007,.142)
            end = base+radial(a)*spread
            end.x = min(-.842,end.x)
            end.y = max(-3.302,min(-.578,end.y))
            curvature = rand(.472,1.413)
            skew = rand(-.168,.163)
            old = base
            for k in range(1,8):
                t = k/7
                rise = height*(t*(.852+curvature)-curvature*t*t*t)
                p = base.lerp(end,t**1.41)+Z*rise+side*skew*sin(pi*t)
                p.x = min(p.x,-.813)
                h.stem(old,p,.0011+.0062*(8-k)/7,.0011+.0062*(7-k)/7,5 if k<3 else 4)
                if k>=3:
                    for sign in (-1,1):
                        b = a+sign*rand(.31,1.61)
                        s = old.lerp(p,rand(.15,.999))
                        q = s+rand(.147,.326)*radial(b)+Z*(rand(-.125,.17)-.106*t)
                        q.x = min(q.x,-.779)
                        q.y = max(-3.369,min(-.439,q.y))
                        h.stem(s,q,.00166,.00061,3)
                        for j in range(h.rng.randint(5,9)):
                            c = b+(-1 if j%2 else 1)*rand(.44,1.64)
                            leaf(h,s.lerp(q,rand(.079,.987)),c,rand(-.95,.134),True,
                                 h.rng.choice((2,4,5,5,6,6,6,6,6,6,6,7)))
                old = p
    finish(st,h,'临水弓枝与疏叶','临水凳之后见细木枝跨出岸石，远端见水。枝梢和零星残叶密度为冬季估计。')


def litter(st):
    """Sparse curled fragments on the soil between the arching stems."""
    from gallery_junction import soil
    rng = Random(63571)
    colours = [material(PREFIX+'灌下落叶'+str(i),rgb,.78) for i,rgb in enumerate(
               ((.157,.077,.034),(.214,.114,.052),(.318,.178,.071),(.304,.149,.038)))]
    g = Shape()
    for j in range(461):
        x,y = ((rng.uniform(1.011,2.997),rng.uniform(-1.834,-.49)) if j<298 else
               (rng.uniform(-1.815,-.936),rng.uniform(-3.51,-.741)))
        if soil(x,y)<rng.uniform(-.071,.635) or (x-LAMP[0])**2+(y-LAMP[1])**2<.013:
            continue
        axis = radial(rng.uniform(0.,tau))
        side = Z.cross(axis)
        length = rng.uniform(.036,.092)
        width = rng.uniform(.12,.264)*length
        bend = rng.uniform(-.227,.15)
        verts,faces = [],[]
        for k in range(6):
            t = k/5
            for m in (-1,0,1):
                q = axis*((t-.5)*length)+side*(width*(m*(.033+sin(t*pi)**.765)+bend*t*t))
                a,b = x+q.x,y+q.y
                h = .0037+length*(.077*t*t+.052*abs(m))
                verts.append((a,b,grade(a,b)+h))
                n = len(verts)-1
                if k and m>-1:
                    faces.extend(((n-4,n-1,n),(n-4,n,n-3)))
        g.solid(verts,faces,rng.choice(colours))
    add(st,'岔口灌下落叶',g,group='可隐藏·落叶',
        note='两侧灌根、旧花和草间的薄层落叶。卷曲、色泽与位置随季节估计。')


def install(st):
    paint_trunks()
    bank(st)
    bush(st)
    bloom(st)
    litter(st)
