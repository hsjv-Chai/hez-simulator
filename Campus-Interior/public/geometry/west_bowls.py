# SPDX-License-Identifier: GPL-3.0-or-later
"""Two paired groups at the west portico. Local axes follow the column line."""
from math import cos, sin, tau, pi, sqrt
from random import Random

from mathutils import Matrix, Vector
from kit import Shape, material, scene
from survey_parts import grain, require, tree
from gallery_surface import stone, PREFIX
from gallery_fittings import TAG

URNS = '西阶四只波口石花器'
BOXES = '西阶两排浅盆与叶盆'
BLOOM = '西阶石盆红花与矮紫花'
GREEN = '西阶柱前宽叶与低叶'
NOTE = ('V11 51.1–51.7、63.1–66.8 秒。两侧各一对浅色波口大盆，'
        '中间前低后高，近侧前排七盆可辨。远侧数量、花叶品种、背排分盆和凹凸细节按比例拟合。')
# a increases along the portico. The first pair is drawn in slightly
# because the low splayed foot must stand entirely on the retained pad.
PAIRS = ((.543,3.562),(10.964,14.036))
B = 93.120
R = sqrt(.5)
Z = Vector((0.,0.,1.))


def pos(a,b,z):
    return Vector(((a-b)*R,(a+b)*R,z))


def radial(t):
    return Vector((cos(t),sin(t),0.))


def turn(g,origin,profile,mat,n,flutes=16):
    """Full radial sections. The rim waves in height as well as in plan.
    The last ring is inside the cup, below the surface of the growing mix.
    """
    vs,fs = [],[]
    for i,row in enumerate(profile):
        r,h,*detail = row
        dr,dz = detail or (0.,0.)
        for k in range(n):
            theta = tau*k/n
            f = cos(flutes*theta)
            p = origin+radial(theta)*(r+dr*f)+Z*(h+dz*f)
            vs.append(tuple(p))
            if i:
                u,v = (i-1)*n+k,(i-1)*n+(k+1)%n
                fs.append((u,v,v+n,u+n))
    smooth = range(len(fs))
    fs += [tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))]
    g.solid(vs,fs,mat,smooth)


def cup(g,p,m,earth):
    # The feet have finer reeds than the bowl. The neck is continuous
    # into the pedestal, with a rolled band above the converging flutes.
    turn(g,p,[(.344,0.),(.378,.004),(.394,.014),(.396,.038),(.390,.044),
              (.360,.048),(.359,.059),(.363,.066),(.360,.073),
              (.337,.076),(.327,.084,.004,0.),(.312,.109,.0053,0.),
              (.277,.156,.0063,0.),(.258,.176,.0041,0.),(.232,.180),
              (.229,.187),(.241,.198),(.238,.208),(.218,.212),
              (.207,.218),(.207,.228),(.228,.234),(.232,.247),
              (.228,.259),(.237,.270),(.263,.295),(.285,.335),
              (.301,.384),(.300,.397),(.294,.404),(.228,.408)],m,120,24)
    turn(g,p,[(.223,.406),(.235,.414),(.285,.430,.0016,0.),
              (.351,.449,.0025,0.),(.414,.478,.004,0.),(.468,.511,.005,0.),
              (.518,.555,.006,.0017),(.561,.616,.0068,.004),
              (.598,.676,.007,.008),(.617,.721,.007,.013),
              (.623,.736,.007,.014),(.638,.741,.0075,.015),
              (.646,.751,.0075,.016),(.649,.766,.0075,.0165),
              (.647,.778,.007,.0165),(.640,.786,.006,.0165),
              (.631,.788,.005,.0165),(.611,.788,.005,.0165),
              (.603,.782,.004,.0165),(.598,.772,.004,.016),
              (.588,.734,.004,.011),(.563,.679,.003,.004),
              (.529,.621,.001,0.),(.476,.583)],m,128)
    turn(g,p,[(.482,.601),(.57,.705),(.555,.724),(.485,.739)],earth,48)


def boxes(g,p,front,m,earth):
    if front:
        profile = [(.083,.001),(.089,.007),(.092,.019),(.108,.105),
                   (.114,.106),(.115,.123),(.112,.128),(.103,.128),
                   (.099,.124),(.096,.092),(.083,.057)]
        radii = [(.090,.081),(.099,.113),(.092,.118)]
    else:
        profile = [(.112,0.),(.117,.006),(.143,.171),(.151,.178),
                   (.151,.197),(.142,.204),(.133,.201),(.129,.186),(.123,.137)]
        radii = [(.12,.142),(.131,.184),(.123,.188)]
    turn(g,p,profile,m,24)
    turn(g,p,radii,earth,20)


def centres(z):
    for a,b in PAIRS:
        mid = (a+b)*.5
        for u in (a,b):
            yield 'urn',pos(u,B,z)
        for i in range(7):
            yield 'small',pos(mid+(i-3)*.274,B+.237,z)
        for i in range(6):
            yield 'tall',pos(mid+(i-2.5)*.319,B-.175,z)


def leaf_colour(name,rgb,trans):
    # Slightly lighter lower surface and weak transmitted daylight. Leaf
    # curvature comes from the mesh, the material only handles the thin sheet.
    key = PREFIX+'西阶叶·'+name
    m = material(key,rgb,.51)
    t = m.node_tree
    if t.nodes.get('western blade'):
        return m
    grain(m,238.,.00025,.11)
    bs = next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    out = next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
    thin = t.nodes.new('ShaderNodeBsdfTranslucent')
    thin.name = 'western blade'
    thin.location = (12,-245)
    thin.inputs['Color'].default_value = (*[min(1.,x*1.65) for x in rgb],1.)
    mix = t.nodes.new('ShaderNodeMixShader')
    mix.location = (302,0)
    out.location = (530,0)
    bs.location = (0,480)
    side = t.nodes.new('ShaderNodeNewGeometry')
    side.location = (-370,-220)
    power = t.nodes.new('ShaderNodeMath')
    power.operation = 'MULTIPLY_ADD'
    power.location = (-151,-170)
    power.inputs[1].default_value = .12
    power.inputs[2].default_value = trans
    t.links.new(side.outputs['Backfacing'],power.inputs[0])
    t.links.new(power.outputs[0],mix.inputs[0])
    t.links.new(bs.outputs[0],mix.inputs[1])
    t.links.new(thin.outputs[0],mix.inputs[2])
    t.links.new(mix.outputs[0],out.inputs['Surface'])
    return m


def blade(g,p,angle,reach,height,width,bow,twist,m,rows=5,vein=None):
    r,q = radial(angle),radial(angle+pi*.5)
    columns = (-1.,-.028,.028,1.) if vein else (-1.,0.,1.)
    n = len(columns)
    vs,fs = [],[]
    for i in range(rows+1):
        t = i/rows
        mid = p+r*reach*(.35*t+.65*t*t)+Z*(t*height+4*bow*t*(1.-t))
        if i==rows:
            j = len(vs)
            vs.append(tuple(mid))
            fs.extend((j-n+k,j,j-n+k+1) for k in range(n-1))
            break
        size = width*(.067+.933*max(0.,sin(pi*t))**.77)
        across = q*cos(t*twist)+Z*sin(t*twist)
        for k in columns:
            crease = .028 if vein and abs(k)<.03 else abs(k)*.225
            vs.append(tuple(mid+size*(across*k+Z*crease)))
        if i:
            j = n*i
            fs.extend((j-n+k,j+k,j+k+1,j-n+k+1) for k in range(n-1))
    start = len(g.indices)
    g.solid(vs,fs,m,range(len(fs)))
    if vein:
        if vein not in g.mats:
            g.mats.append(vein)
        k = g.mats.index(vein)
        for i in range(start+1,start+len(fs),3):
            g.indices[i] = k


def blossom(g,p,r,rot,tilt,m,eye):
    u = radial(rot)
    v = radial(rot+pi*.5)*cos(tilt)+Z*sin(tilt)
    n = u.cross(v)
    vs,fs = [],[]
    for i in range(5):
        t = i*tau/5.
        axis = (cos(t)*u+sin(t)*v)*r
        side = (-sin(t)*u+cos(t)*v)*r
        j = len(vs)
        vs.extend([tuple(p+axis*a+side*b+n*r*h) for a,b,h in
                   ((.05,0.,0.),(.40,-.38,.01),(.86,-.38,.14),
                    (1.,0.,.28),(.86,.38,.14),(.40,.38,.01),(.63,0.,.065))])
        fs.extend((j+6,j+k,j+(k+1)%6) for k in range(6))
    g.solid(vs,fs,m,range(len(fs)))
    center = p+n*r*.056
    g.solid([tuple(center+(u*cos(k*tau/6)+v*sin(k*tau/6))*r*.164)
             for k in range(6)],[tuple(range(6))],eye)



def leafy(g,p,rng,shades):
    # Alternating upright strap leaves. Keep their roots within the pot.
    for j in range(22):
        t = 2.39996*j+rng.uniform(-.23,.23)
        base = p+radial(t)*rng.uniform(.017,.093)+Z*.176
        if j<5:
            length,reach = rng.uniform(.045,.122),rng.uniform(.14,.204)
        elif j<14:
            length,reach = rng.uniform(.199,.396),rng.uniform(.117,.237)
        else:
            length,reach = rng.uniform(.328,.504),rng.uniform(.035,.136)
        width = rng.uniform(.043,.071)
        bow = rng.uniform(.073,.128)
        blade(g,base,t,reach,length,width,bow,rng.uniform(-.68,.58),
              rng.choice(shades[:-1]),7,shades[-1])


def crown(g,f,p,rng,high,greens,colours,eye):
    # Each planted head has its own base, fan of leaves and one or two blooms.
    soil,extent,n = (.733,.552,44) if high else (.116,.102,7)
    for i in range(n):
        radius = sqrt((i+.25)/n)
        t = i*2.39996+rng.uniform(-.168,.168)
        base = p+radial(t)*extent*radius+Z*(soil-.024)
        height = ((.098+.060*(1.-radius)) if high else .091)*rng.uniform(.79,1.12)
        head = base+Z*height+radial(t)*rng.uniform(.009,.040)
        g.rod(base,head,.0038,greens[0],5,.0023)
        for j in range(8):
            a = t+j*2.39996+rng.uniform(-.206,.206)
            h = rng.uniform(.24,.85) if high else rng.uniform(.13,.65)
            root = base.lerp(head,h)
            blade(g,root,a,rng.uniform(.071,.113) if high else rng.uniform(.051,.079),
                  rng.uniform(.013,.090),rng.uniform(.032,.053) if high else rng.uniform(.018,.039),
                  rng.uniform(.022,.057),rng.uniform(-.47,.47),rng.choice(greens),4)
        for j in range(2):
            arm = radial(t+j*2.82)
            tip = head+arm*rng.uniform(.010,.042)+Z*rng.uniform(.022,.066)
            g.rod(head,tip,.0025,greens[1],4,.0018)
            blossom(f,tip,rng.uniform(.020,.033) if high else rng.uniform(.014,.026),
                    t-.75+j*.93,rng.uniform(.11,1.23),rng.choice(colours),eye)


def install(st,group,z):
    white = stone('西阶乳白石盆',(.736,.674,.551),1.03,.067,.00045,roughness=.565)
    earth = stone('西阶盆泥',(.064,.038,.018),.739,.275,.0023)
    glaze = material(PREFIX+'西阶青白陶盆',(.476,.562,.541),.371)
    green = material(PREFIX+'西阶墨绿育苗盆',(.026,.062,.052),.562)
    stem = [leaf_colour('低叶'+str(i),col,.084) for i,col in enumerate(
            ((.034,.083,.023),(.038,.119,.033),(.085,.145,.031),(.098,.163,.038)))]
    leafy_green = [leaf_colour('宽叶'+str(i),col,.178) for i,col in enumerate(
                   ((.074,.171,.035),(.168,.285,.046),(.234,.357,.072),
                    (.299,.429,.087),(.405,.483,.167)))]
    pink = [material(PREFIX+'西阶红花'+str(i),col,.65) for i,col in enumerate(
            ((.492,.038,.061),(.645,.097,.079),(.719,.185,.217)))]
    violets = [material(PREFIX+'西阶紫花'+str(i),col,.63) for i,col in enumerate(
               ((.133,.086,.29),(.251,.174,.391),(.452,.305,.564)))]
    eye = material(PREFIX+'西阶花心',(.646,.337,.055),.55)
    g,h,leaves,petals = (Shape() for _ in range(4))
    rng = Random(330245)
    for kind,p in centres(z):
        if kind=='urn':
            cup(g,p,white,earth)
            crown(leaves,petals,p,rng,True,stem,pink,eye)
        elif kind=='small':
            boxes(h,p,True,glaze,earth)
            crown(leaves,petals,p,rng,False,stem,violets,eye)
        else:
            boxes(h,p,False,green,earth)
            leafy(leaves,p,rng,leafy_green)
    for name,shape in ((URNS,g),(BOXES,h),(BLOOM,petals),(GREEN,leaves)):
        st.add(group,name,shape,note=NOTE)



def verify(z,base):
    sc = scene('31')
    objs = [sc.objects[TAG+name] for name in (URNS,BOXES,BLOOM,GREEN)]
    require(all(len(o.users_scene)==1 for o in objs),'West pot isolation')
    support = tree([base],Matrix.Identity(4))
    vessels = tree(objs[:2],Matrix.Identity(4))
    plants = tree(objs[2:],Matrix.Identity(4))
    held,flutes,small,tall = 0,0,0,0
    for kind,p in centres(z):
        radius = {'urn':.338,'small':.080,'tall':.108}[kind]
        for i in range(8):
            pt = p+radius*radial(i*tau/8)
            hit = support.ray_cast(pt+Z*.033,-Z,.056)[0]
            require(hit is not None and abs(hit.z-z)<.0012,'Unseated pot')
            held += 1
        bottom = vessels.ray_cast(p-Z*.012,Z,.033)[0]
        require(bottom is not None and abs(bottom.z-z)<.0012,'West pot foot')
        canopy = plants.ray_cast(p+Z*1.34,-Z,1.26)[0]
        if kind=='urn':
            h = []
            for j in range(32):
                at = p+radial(j*tau/32)*.622+Z*.941
                neck = vessels.ray_cast(at,-Z,.268)[0]
                require(neck is not None,'Missing fluted rim')
                h.append(neck.z-z)
            require(.025<max(h)-min(h)<.039 and all(
                    h[i]-h[i-1]>.022 for i in range(0,32,2)),'Scallop count')
            require(canopy is not None and .775<canopy.z-z<1.09,'Empty urn')
            flutes += len(h)//2
        elif kind=='small':
            require(canopy is not None and canopy.z>z+.115,'Empty flower pot')
            small += 1
        else:
            # A centre ray can miss an open clump. Check the distribution
            # of leaf hits across the actual mouth instead.
            dots = [p+radial(i*tau/8)*.081+Z for i in range(8)]
            n = sum(plants.ray_cast(a,-Z,.697)[0] is not None for a in dots)
            require(n>=3,'Empty foliage pot')
            tall += 1
    clear = [pos(a,B+u,z) for a in (4.59,5.8,7.25,9.,9.86) for u in (-.52,.03,.68)]
    for p in clear:
        require(not any(bvh.ray_cast(p+Z*.015,Z,2.10)[0] for bvh in (vessels,plants)),
                'West pot obstructs entry')
    return dict(urns=flutes//16,crests=flutes,front=small,rear_fit=tall,
                supported=held,clear_points=len(clear))
