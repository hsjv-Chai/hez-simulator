# SPDX-License-Identifier: GPL-3.0-or-later
"""Zhengxing Pavilion in scene 31, positioned by the adjoining timber path.

A circle fit to six round shafts in the 340-frame V06 orbit (9.9–89 s)
determines the hexagon. Steps in the stone platform, the armrests and two
eave heights are measured separately. Hidden framing and the finial are
estimates. The ornamental paving represents the surviving six-leaf groups.
"""
from math import cos, pi, sin, sqrt, tau

from kit import Shape
from survey_parts import beam, grain, radial, require, section, tree
from gallery_fittings import finish
from gallery_paneltype import letters

BASE = '正行亭环形阶与石心'
DISC = '正行亭花叶铜盘'
FRAME = '正行亭六柱和抱鼓石'
RAILS = '正行亭弧撑及靠背'
TEXT = '正行亭匾与楹联'
TRIM = '正行亭回纹格和雀替'
BRACE = '正行亭上下枋与挑梁'
SOFFIT = '正行亭飞椽和檐板'
ROOF = '正行亭双檐和翘角'
TILES = '正行亭筒瓦与滴水'
RIDGES = '正行亭脊饰和攒尖'
ALL = (BASE,DISC,FRAME,RAILS,TEXT,TRIM,BRACE,SOFFIT,ROOF,TILES,RIDGES)
PHASE = .202
SHAFT = 1.812
SILL = 2.177


def at(p,a,r,t=.0):
    return p[0]+r*cos(a)-t*sin(a),p[1]+r*sin(a)+t*cos(a)


def plate(g,p,r,z0,z1,mat,n=84):
    g.rod((*p,z0),(*p,z1),r,mat,n)


def spin(g,p,steps,mat,n=24):
    vs = [(*at(p,j*tau/n,r),z) for r,z in steps for j in range(n)]
    faces = []
    for i in range(0,len(vs)-n,n):
        for j in range(n):
            a,b = i+j,i+(j+1)%n
            faces.append((a,b,b+n,a+n))
    faces.extend((tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))))
    g.solid(vs,faces,mat,range(len(faces)-2))


def slab(g,p,phase,q,r,h,n,j,mat):
    # True arc cuts. The inset joints expose the slightly lower setting bed.
    a = phase+j*tau/n+.0021/q
    b = phase+(j+1)*tau/n-.0021/q
    cuts = max(4,144//n)
    if q<.5:
        c = p[0]+.014,p[1]+.032
        outer = [at(p,a+(b-a)*k/cuts,r-.0019) for k in range(cuts+1)]
        inner = [at(c,b+(a-b)*k/cuts,q+.0019) for k in range(cuts+1)]
        section(g,outer+inner,h-.052,h,mat)
    else:
        radial(g,*p,a,b,q+.0019,r-.0019,h-.052,h,mat,cuts)


def mineral_tile(name,rgb):
    from gallery_surface import Finish
    stone = Finish(name,rgb,.761)
    drift = stone.noise(13.,4.,.681)
    grains = stone.noise(432.,1.7,.462)
    flecks = stone.noise(296.,1.,.571)
    # A milky quartz aggregate flecked by both mica and darker minerals.
    base = stone.mix(stone.tint,stone.ramp(drift,.28,.69,.759,1.181))
    base = stone.mix(base,stone.ramp(grains,.278,.696,.241,1.754))
    base = stone.mix(base,(.041,.033,.031,1.),stone.ramp(flecks,.588,.739,.0,.844),'MIX')
    stone.set('Base Color',base)
    stone.set('Roughness',stone.ramp(grains,.432,.7,.865,.543))
    stone.relief(grains,.00136,.571)
    return stone.ready()


def old_metal(name,tone,polished,ox,wear):
    from gallery_surface import Finish
    metal = Finish(name,tone,.531,.68)
    patches = metal.noise(9.,3.6,.611)
    oxides = metal.noise(45.,3.2,.618)
    specks = metal.noise(241.,1.53,.475)
    fine = metal.noise(583.,1.3,.545)
    # Localised, asymmetric rubbing. Dry pitting lowers the glints in the
    # grooves, where water darkens the alloy and leaves pale, chalky flecks.
    edge = metal.add(metal.mul(.66,patches),metal.mul(.34,oxides))
    smooth = metal.ramp(edge,.428,.624,.0,wear)
    tint = metal.mix(metal.tint,(*ox,1.),metal.ramp(oxides,.492,.698,.0,.796),'MIX')
    tint = metal.mix(tint,(*polished,1.),smooth,'MIX')
    tint = metal.mix(tint,metal.ramp(specks,.297,.738,.448,1.469))
    salt = metal.ramp(metal.add(specks,metal.mul(.34,patches)),.885,.952,.0,.859)
    tint = metal.mix(tint,(.711,.691,.633,1.),salt,'MIX')
    metal.set('Base Color',tint)
    metal.set('Roughness',metal.ramp(metal.add(smooth,metal.mul(.34,fine)),.163,.89,.672,.237))
    metal.set('Metallic',metal.ramp(smooth,.0,.743,.482,.821))
    normal = metal.relief(oxides,.00079,.48)
    metal.relief(metal.add(fine,salt),.00042,.532,normal)
    return metal.ready()


def paving(add,p,R,z,Z,mineral):
    g = Shape()
    mats = [mineral_tile('亭基芝麻石'+str(j),rgb) for j,rgb in enumerate((
        (.43,.397,.355),(.361,.339,.313),(.386,.375,.362),(.444,.411,.383)))]
    band = mineral('亭基侧石',(.326,.298,.26),178.)
    seam = finish('亭基石缝',(.122,.108,.092),.85)
    plate(g,p,R-.004,z-.379,z-.054,band,144)
    plate(g,p,R-.004,z-.056,z-.006,seam,144)
    plate(g,p,SILL-.004,z-.006,Z-.051,band,144)
    plate(g,p,SILL-.004,Z-.052,Z-.006,seam,144)
    # A narrow dark outline and two rings of broad stone round the inner floor.
    edges = (.449,.912,1.323,1.727,2.085,SILL,2.616,3.062,R)
    count = 0
    for k,n in enumerate((12,18,24,24,24,30,36,42)):
        phase = PHASE+.5*(k%2)*tau/n
        h = Z if k<5 else z
        for j in range(n):
            mat = band if k in (4,7) else mats[(j*3+k+j//3)%len(mats)]
            slab(g,p,phase,edges[k],edges[k+1],h,n,j,mat)
            count += 1
    ob = add(BASE,g)
    ob['扇形石'] = count
    ob['内外阶差'] = Z-z
    medallion(add,p,Z)


def medallion(add,p,h):
    g = Shape()
    oxide = old_metal('地纹氧化银灰',(.119,.123,.127),(.335,.354,.38),(.083,.085,.086),.861)
    bronze = old_metal('地纹陈铜',(.116,.077,.053),(.305,.271,.232),(.102,.103,.093),.567)
    gilt = old_metal('地纹磨亮棱',(.418,.241,.102),(.811,.671,.432),(.232,.166,.101),.847)
    bright = old_metal('地纹年份',(.361,.358,.351),(.836,.813,.786),(.291,.273,.251),.914)
    # V06 72.80 s rectified at the inner pavement level. The pattern axis
    # follows the passage between posts, not the radial line to a post.
    p = p[0]+.014,p[1]+.032
    a0 = -.318
    plate(g,p,.446,h-.012,h+.0013,oxide,108)
    for k,(r,R) in enumerate(((.393,.405),(.411,.427),(.433,.448))):
        radial(g,*p,0.,tau-.0006,r,R,h+.001,h+.0052,
               (bronze,bright,bronze)[k],96)

    def raised(poly,mat,depth=.0028):
        if sum(x*b-y*a for (x,y),(a,b) in zip(poly,poly[1:]+poly[:1]))<0:
            poly = poly[::-1]
        centre = [sum(v)/len(poly) for v in zip(*poly)]
        vs,fs,n = [],[],len(poly)
        for scale,z in ((1.,.0012),(.986,.0052),(.94,.0064),
                        (.867,.0056),(.612,.0057+depth*.5),(.192,.0057+depth)):
            for j,(x,y) in enumerate(poly):
                u = (1.-scale)*centre[0]+x*scale
                v = (1.-scale)*centre[1]+y*scale
                dz = .00053*sin(j*3.97) if z>.0055 else .0
                vs.append((u,v,h+z+dz))
        for i in range(0,len(vs)-n,n):
            for j in range(n):
                a,b = i+j,i+(j+1)%n
                fs.append((a,b,b+n,a+n))
        fs.extend((tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))))
        g.solid(vs,fs,mat,range(len(fs)-2))
        if gilt not in g.mats:
            g.mats.append(gilt)
        slot = g.mats.index(gilt)
        start = len(g.indices)-len(fs)+n
        g.indices[start:start+2*n] = [slot]*(2*n)

    for j in range(6):
        a = a0+j*tau/6
        def leaf(shape,s=1,d=.0029):
            raised([at(p,a,r,t*s) for r,t in shape],bronze,d)
        half = ((.121,.013),(.133,.045),(.152,.062),(.175,.068),(.201,.062),
                (.226,.049),(.249,.032),(.264,.019))
        leaf([(.106,0.)]+list(half)+[(.27,0.)]+[(r,-t) for r,t in half[::-1]])
        for s in (-1,1):
            leaf(((.272,.008),(.296,.021),(.310,.044),(.318,.067),(.317,.096),
                  (.309,.117),(.289,.151),(.286,.163),(.276,.148),(.259,.128),
                  (.249,.096),(.248,.075),(.254,.043),(.266,.024)),s)
            leaf(((.269,.019),(.257,.059),(.241,.086),(.224,.096),(.198,.09),
                  (.207,.069),(.227,.059),(.242,.047)),s,.0011)
        leaf(((.276,.0),(.302,.019),(.311,.012),(.314,-.009),(.302,-.022)))
    flower = []
    for j in range(84):
        a = a0+j*tau/84
        r = .074+.041*abs(sin(3.*(a-a0)))**.59
        flower.append(at(p,a,r))
    raised(flower,bronze,.0018)

    # The short bright strokes in the centre read 2011 in V06 at 72.80 s.
    a = a0
    for j,lines in enumerate((((.11,.76),(.24,.94),(.66,.97),(.87,.78),(.78,.61),
                                (.14,.12),(.14,.04),(.86,.04),(.91,.2)),
                               ((.21,.20),(.14,.49),(.26,.86),(.45,.98),(.73,.93),
                                (.84,.76),(.77,.30),(.59,.08),(.36,.03),(.21,.20)),
                               ((.27,.73),(.72,.96),(.45,.05),(.19,.04),(.75,.04)),
                               ((.27,.73),(.72,.96),(.45,.05),(.19,.04),(.75,.04)))):
        path = [(*at(p,a,.042*(y-.50),-.042*(j+x-2.+.205*(y-.5))),h+.0086) for x,y in lines]
        for u,v in zip(path,path[1:]):
            beam(g,u,v,.0061,.0024,bright)
    add(DISC,g)['花叶组'] = 6


def timber():
    def finish_wood(key,rgb,across,rough):
        from gallery_surface import Finish
        s = Finish('正行'+key,rgb,rough)
        stretch = (1.56,1.56,.036) if across else (.291,.296,1.36)
        vector = s.node('VectorMath',s.pos,stretch)
        vector.operation = 'MULTIPLY'
        pos = vector.outputs[0]
        dark = s.noise(19.,3.,.67,pos)
        pores = s.noise(124.,2.,.7,pos)
        streak = s.ramp(pores,.665,.795,.0,.273)
        tint = s.mix(s.tint,(.299,.144,.067,1.),streak,'MIX')
        s.set('Base Color',s.mix(tint,s.ramp(dark,.273,.731,.565,1.239)))
        s.relief(pores,.00042,.337)
        return s.ready()
    return (finish_wood('圆柱',(.078,.018,.012),True,.427),
            finish_wood('坐凳',(.162,.042,.022),False,.348),
            finish_wood('曲栏',(.113,.035,.023),True,.532),
            finish_wood('木枋',(.069,.019,.013),False,.537),
            finish_wood('匾底',(.063,.014,.012),True,.463),
            finish_wood('飞椽',(.051,.022,.019),False,.703),
            finish_wood('磨棱',(.223,.091,.057),False,.491))


def curved(g,p,a,t,profile,w,mat):
    """Carved vertical plank, cut in radial section and mirrored in depth."""
    if sum(r*v-u*z for (r,z),(u,v) in zip(profile,profile[1:]+profile[:1]))>0:
        profile = profile[::-1]
    row = lambda k:[(*at(p,a,r,t+k*w*.5),z) for r,z in profile]
    g.shell(row(-1),row(1),mat)


def back(g,p,a,h,mats,i):
    oak,seat,red,dark,panel,shade,worn = mats
    # Rounded seat corners are mitred around the shafts. The edge at the
    # front opening stops short to leave the two vertical inscriptions clear.
    qi,qo = 1.302,1.816
    def half(r,s):
        return r/sqrt(3.) if (i,s) not in ((1,1),(3,-1)) else min(r/sqrt(3.),.876)
    poly = [at(p,a,r,half(r,s)*s) for r,s in ((qi,-1),(qo,-1),(qo,1),(qi,1))]
    section(g,poly,h+.388,h+.445,seat)
    for r,m in ((qi+.008,worn),(qo-.011,dark)):
        beam(g,(*at(p,a,r,-half(r,-1)),h+.430),
             (*at(p,a,r,half(r,1)),h+.430),.020,.009,m)
    # The pierced bracket has a wide foot and narrow central waist.
    def edge(s):
        return [(1.556+s*r,h+z) for r,z in ((.154,.0),(.154,.056),(.131,.073),
                 (.11,.117),(.093,.174),(.089,.218),(.092,.252),(.105,.287),
                 (.131,.334),(.168,.350),(.168,.391))]
    curved(g,p,a,0.,edge(-1)+edge(1)[::-1],.051,red)
    for r,z,b,d,mat in ((1.756,.468,.106,.058,red),(1.872,.886,.073,.068,red),
                        (1.872,1.041,.084,.071,seat),(1.872,1.076,.073,.005,worn)):
        beam(g,(*at(p,a,r,-half(r,-1)),h+z),(*at(p,a,r,half(r,1)),h+z),b,d,mat)
    # Ten individual S-shaped splats under two narrow horizontal rails.
    left,right = -half(1.849,-1)+.037,half(1.849,1)-.037
    for k in range(1,11):
        t = left+(right-left)*k/11
        poly = []
        for q in range(11):
            u = q/10
            r = 1.754+.119*u*u*(3.-2.*u)-.022*sin(tau*u)
            poly.append((r,h+.496+.36*u))
        curved(g,p,a,t,[(r-.022,z) for r,z in poly]+[(r+.022,z) for r,z in poly[::-1]],
               .04,red)
        if k in (1,5,6,10):
            beam(g,(*at(p,a,1.874,t),h+.91),(*at(p,a,1.874,t),h+1.025),
                 .041,.045,red,(cos(a),sin(a),0.))
    for s in (-1,1):
        if s==-1 and i!=3:
            continue
        if (i,s) in ((1,1),(3,-1)):
            A = a
            Q = at(p,a,.0,.876*s)
            f = 1.
        else:
            A = a+s*pi/6
            Q = p
            f = 2./sqrt(3.)
        profile = [(r*f,h+z) for r,z in
                   ((1.716,.465),(1.765,.465),(1.791,.612),(1.839,.733),
                    (1.902,.877),(1.902,1.101),(1.884,1.119),(1.904,1.136),
                    (1.904,1.213),(1.895,1.223),(1.833,1.223),(1.823,1.213),
                    (1.823,1.138),(1.839,1.119),(1.823,1.103),(1.823,.887),
                    (1.785,.756),(1.731,.623))]
        curved(g,Q,A,.0,profile,.082,red)


def plaque(g,p,a,z,w,h,depth,mat):
    beam(g,(*at(p,a,0.,-w*.5),z),(*at(p,a,0.,w*.5),z),depth,h,mat)


def signs(g,p,z,mats):
    gold = finish('正行旧金箔',(.725,.414,.087),.336,.676)
    grain(gold,129.,.00021,.331)
    a = PHASE+5*pi/6
    v = cos(a),sin(a)
    for j,body in enumerate(('行遠登高濟民報國明日棟梁材','正心誠意格物致知今朝鴻鵠志')):
        q = at(p,PHASE+(j+2)*pi/3,SHAFT)
        base = at(q,a,.157,(.061 if j==0 else -.061))
        plaque(g,base,a,z+1.665,.286,2.104,.060,mats[4])
        for k,key in enumerate(body):
            u = at(base,a,.0296,.026 if not j else -.026)
            letters(g,key,(*u,z+2.548-k*.147),v,.114,.0073,gold)
    base = at(p,a,1.663)
    mid = z+3.557
    plaque(g,base,a,mid,1.260,.562,.069,mats[4])
    for sign in (-1,1):
        plaque(g,at(base,a,.033),a,mid+.253*sign,1.235,.028,.021,mats[3])
        plaque(g,at(base,a,.033,.606*sign),a,mid,.027,.492,.021,mats[3])
    for j,key in enumerate(('亭','_行','_正')):
        q = at(base,a,.034,.323*(j-1))
        letters(g,key,(*q,mid),v,.204,.0102,gold)


def benches(add,p,z,mats,mineral):
    g,rail,text = Shape(),Shape(),Shape()
    stone = mineral('正行亭白石鼓',(.417,.423,.392),169.)
    ring = mineral('鼓底灰',(.252,.236,.214),135.)
    for i in range(6):
        a = PHASE+i*pi/3
        q = at(p,a,SHAFT)
        spin(g,q,[(r,z+h) for r,h in ((.163,-.008),(.166,.018),(.184,.040),
             (.201,.076),(.210,.116),(.211,.15),(.203,.181),(.191,.216),
             (.169,.247),(.166,.257),(.17,.262),(.17,.269))],stone,28)
        plate(g,q,.160,z+.266,z+.279,ring,32)
        plate(g,q,.157,z+.278,z+3.271,mats[0],36)
        if i!=2:
            back(rail,p,a+pi/6,z,mats,i)
    signs(text,p,z,mats)
    add(FRAME,g)['柱根'] = 6
    add(RAILS,rail)['凳面'] = 5
    add(TEXT,text)['金字数'] = 29


def lattice(g,p,a,z,mats):
    # From outside the six return patterns form a stepped lower edge. Both
    # faces remain open so the opposite fret is legible from inside.
    r = SHAFT*sqrt(3.)/2.
    def bars(path):
        q = [(*at(p,a,r,u*.116),z-.099*v) for u,v in path]
        for u,v in zip(q,q[1:]):
            beam(g,u,v,.041,.024,mats[2],(cos(a),sin(a),0.))
    bars(((-7,0.),(7,0.)))
    bars(((-1,0.),(-1,1.),(1,1.),(1,0.)))
    for s in (-1,1):
        for path in (((.0,.0),(.0,.5),(2.,.5),(2.,1.5),(4.,1.5),(4.,.5),(5.,.5),(5.,0.)),
                     ((3.,0.),(3.,2.5),(5.,2.5),(5.,1.5),(6.,1.5),(6.,0.)),
                     ((4.,1.5),(4.,2.),(7.,2.)),((6.5,0.),(6.5,3.5),(4.5,3.5),(4.5,2.5)),
                     ((1.,1.),(1.,2.),(3.,2.))):
            bars([(u*s,v) for u,v in path])


def bracket(g,p,a,z,mats):
    s = SHAFT
    oak,seat,red,dark,panel,shade,worn = mats
    # Small squared spiral under each corner block. The outside cheek is
    # cut away at the lower and forward arrises.
    profile = [(s+r,z+k) for r,k in ((-.165,.0),(.375,.0),(.454,.043),(.473,.13),
               (.527,.183),(.616,.217),(.665,.289),(.771,.342),(.771,.421),(-.165,.421))]
    curved(g,p,a,0.,profile,.151,dark)
    path = ((.156,.051),(.373,.051),(.410,.078),(.410,.233),(.365,.256),
            (.217,.256),(.209,.119),(.330,.119),(.330,.197),(.277,.197))
    for direction in (-.076,.076):
        for (x,y),(u,v) in zip(path,path[1:]):
            beam(g,(*at(p,a,s+x,direction),z+y),(*at(p,a,s+u,direction),z+v),
                 .012,.025,red,(-sin(a),cos(a),0.))
    beam(g,(*at(p,a,s-.26),z+.446),(*at(p,a,s+.963),z+.446),.181,.141,dark)


def framing(add,p,z,mats):
    trim,load = Shape(),Shape()
    for j in range(6):
        a = PHASE+j*pi/3
        b = a+pi/3
        c = a+pi/6
        lattice(trim,p,c,z+2.988,mats)
        bracket(trim,p,a,z+2.757,mats)
        for r,h,width,depth,mat in ((SHAFT,3.115,.141,.279,mats[3]),
                (SHAFT,3.327,.186,.154,mats[5]),(SHAFT,3.582,.168,.392,mats[3]),
                (1.524,3.824,.196,.180,mats[0]),(1.49,4.742,.127,.133,mats[3]),
                (1.49,5.334,.138,.169,mats[3]),(1.49,5.509,.194,.178,mats[3])):
            beam(load,(*at(p,a,r),z+h),(*at(p,b,r),z+h),width,depth,mat)
        q = at(p,a,1.49)
        plate(load,q,.103,z+3.779,z+5.78,mats[0],20)
        for radius,base,height in ((1.419,4.18,.64),(1.392,4.98,.813)):
            beam(load,(*at(p,a,radius),z+base+height/2),
                 (*at(p,b,radius),z+base+height/2),.069,height,mats[5])
        beam(load,(*at(p,a,1.1),z+5.432),(*at(p,a,2.151),z+5.755),.139,.16,mats[2])
        for t in range(7):
            v = (t-3)*.183
            q = at(p,c,1.285,v)
            beam(load,(*q,z+4.766),(*q,z+5.331),.044,.044,mats[2],
                 (cos(c),sin(c),0.))
    add(BRACE,load)
    add(TRIM,trim)['回纹格'] = 6


def roof_materials():
    tones = ((.123,.123,.126),(.084,.087,.091),(.105,.109,.109),
             (.156,.151,.139),(.065,.069,.071),(.202,.198,.189))
    mats = [finish('正行瓦'+str(j),rgb,.797) for j,rgb in enumerate(tones)]
    for m in mats:
        grain(m,58.,.00095,.362)
    return mats


def surface(p,a,z,top,t,u,shift=.0):
    # Radial concavity and lift toward each of the two corners are separate.
    # The ridge tips are independently swept beyond the first row of tiles.
    if top:
        r = .071+2.125*t+.126*abs(u)**3*t*t
        h = 5.892+.171*(1.-t)+1.592*(1.-t)**2+.785*abs(u)**2.48*t**2.33
    else:
        r = 1.231+1.687*t+.148*abs(u)**3*t*t
        h = 3.661+.086*(1.-t)+.983*(1.-t)**2+.939*abs(u)**2.61*t**2.27
    return *at(p,a,r,r*u/sqrt(3.)),z+h+shift


def sector(g,p,a,z,j,top,n,mats,tones):
    # One sealed corrugated tile field. Each band has a flat pan between
    # successive convex rolls. Tint the individual courses on the top only.
    num = n*6
    radial = 8
    stride = num+1
    vs,fs,index = [],[],[]
    for h in (0,1):
        for i in range(radial+1):
            t = i/radial
            for k in range(num+1):
                u = 2.*k/num-1.
                lift = (-.103 if not h else
                        (.062,.041,.004,.0,.004,.041)[k%6]*(.62+.38*t))
                vs.append(surface(p,a,z,top,t,u,lift))
    d = stride*(radial+1)
    for i in range(radial):
        for k in range(num):
            q = i*stride+k
            fs.append((q,q+1,q+1+stride,q+stride))
            index.append(0)
            t = d+q
            fs.append((t,t+stride,t+1+stride,t+1))
            index.append(1+((k//6*3+i//3+j+i//7)%4 if k%6 in (1,2,3,4) else 0))
    ring = [i*stride for i in range(radial)]+list(range(d-stride,d-1))
    ring += [k*stride-1 for k in range(radial+1,1,-1)]+list(range(stride-1,0,-1))
    for i,k in zip(ring,ring[1:]+ring[:1]):
        fs.append((i,k,k+d,i+d))
        index.append(4)
    colors = [mats[5],*tones[:4]]
    g.solid(vs,fs,colors[0],range(radial*num*2))
    for mat in colors:
        if mat not in g.mats:
            g.mats.append(mat)
    slots = [g.mats.index(mat) for mat in colors]
    g.indices[-len(fs):] = [slots[k] for k in index]


def eave(face,tile,p,a,z,top,n,mats,tones):
    # Individual rafters run behind the fascia. At each roll end a ceramic
    # disc projects slightly further than its white-grey worn centre.
    def edge(u,s):
        return surface(p,a,z,top,.979,u,s)
    for j in range(n*2):
        u,v = j/n-1.,(j+1)/n-1.
        beam(face,edge(u,-.125),edge(v,-.125),.092,.119,mats[2])
        if j%2:
            u = .5*(u+v)
            points = [surface(p,a,z,top,t,u,-.136) for t in (.028,.301,.577,.794,.973)]
            for b,c in zip(points,points[1:]):
                beam(face,b,c,.066,.094,mats[3],(-sin(a),cos(a),0.))
    for j in range(1,n):
        u = j*2./n-1.
        x,y,h = surface(p,a,z,top,1.,u,.031)
        q = x,y
        b = a+.33*u
        def pos(r):
            return *at(q,b,r),h-.17*r
        tile.rod(pos(-.026),pos(.017),.050,tones[5],12)
        tile.rod(pos(.016),pos(.021),.038,tones[0],12)
        tile.rod(pos(.0205),pos(.025),.013,tones[3],8)


def ridge(g,soffit,p,a,z,top,mats,tones):
    path = []
    for k in range(13):
        t = k/12
        x,y,h = surface(p,a+pi/6,z,top,t,-1.)
        path.append((x,y,h))
    # Timber hip and the raised grey ridge moulding immediately above it.
    lateral = -sin(a),cos(a),0.
    for k,(u,v) in enumerate(zip(path,path[1:])):
        def dz(q,h):
            return q[0],q[1],q[2]+h
        beam(soffit,dz(u,-.147),dz(v,-.147),.161,.205,mats[3],lateral)
        beam(g,dz(u,.105),dz(v,.105),.124,.221,tones[2],lateral)
        g.rod(dz(u,.203),dz(v,.203),.043,tones[5 if k%4==1 else 3],9)
    u = path[6]
    r = 1.49 if top else SHAFT
    beam(soffit,(*at(p,a,r),z+(5.441 if top else 3.269)),dz(u,-.161),
         .157,.184,mats[3],lateral)
    tip = path[-1]
    shape = ((-.024,-.054),(.021,-.018),(.052,.099),(.060,.207),(.055,.346),
             (.034,.466),(.09,.482),(.078,.523),(-.011,.519),(-.039,.483),
             (-.006,.351),(-.023,.244),(-.082,.186))
    scale = .903 if top else 1.
    curved(g,tip,a,0.,[(x*scale,tip[2]+y*scale) for x,y in shape],.112,tones[2])
    g.rod((*at(tip,a,-.007),tip[2]+.527*scale),
          (*at(tip,a,.082),tip[2]+.527*scale),.031,tones[3],8)


def roofs(add,p,z,mats):
    face,tile,shell,ribs = Shape(),Shape(),Shape(),Shape()
    tones = roof_materials()
    for top,n in ((False,21),(True,16)):
        for i in range(6):
            a = PHASE+i*pi/3
            b = a+pi/6
            sector(shell,p,b,z,i,top,n,mats,tones)
            eave(face,tile,p,b,z,top,n,mats,tones)
            ridge(ribs,face,p,a,z,top,mats,tones)
    spin(ribs,p,[(r,z+h) for r,h in ((.182,7.328),(.221,7.391),(.218,7.488),
         (.259,7.628),(.213,7.691),(.128,7.714),(.093,7.816),(.131,7.901),
         (.119,7.987),(.067,8.043),(.023,8.119))],tones[2],21)
    add(SOFFIT,face)
    add(ROOF,shell)['檐面'] = 12
    add(TILES,tile)['瓦当'] = 210
    add(RIDGES,ribs)['飞角'] = 12


def build(add,p,r,z,h,mineral):
    mats = timber()
    paving(add,p,r,z,h,mineral)
    benches(add,p,h,mats,mineral)
    framing(add,p,h,mats)
    roofs(add,p,h,mats)


def verify(get,p,r,z,h,mx):
    base,disc,post,rail,text,trim,load,face,roof,tiles,ridges = map(get,ALL)
    require(base['扇形石']==210 and abs(base['内外阶差']-.121)<.0001 and
            disc['花叶组']==6 and post['柱根']==6 and rail['凳面']==5 and
            text['金字数']==29 and trim['回纹格']==6 and roof['檐面']==12 and
            tiles['瓦当']==210 and ridges['飞角']==12,'Pavilion components')
    wood = tree([post],mx)
    fence = tree([rail,text],mx)
    ground = tree([base,disc],mx)
    canopy = tree([roof],mx)
    for j in range(6):
        a = PHASE+j*pi/3
        b = a+pi/6
        q = at(p,a,SHAFT)
        hit = wood.ray_cast((*at(q,a,.221),h+1.366),(-cos(a),-sin(a),0.),.15)[0]
        require(hit is not None and abs((hit.x-q[0])**2+(hit.y-q[1])**2-.157**2)<.00022,
                'Pavilion shaft')
        hit = fence.ray_cast((*at(p,b,1.482),h+.712),(0.,0.,-1.),.637)[0]
        require(hit is None if j==2 else hit is not None and abs(hit.z-h-.445)<.002,
                'Pavilion seating')
        for radius,expected in ((.188,h),(.89,h),(2.152,h),(2.238,z),(r-.017,z)):
            hit = ground.ray_cast((*at(p,b,radius),h+.12),(0.,0.,-1.),.42)[0]
            require(hit is not None and abs(hit.z-expected)<.012,'Pavilion step')
        for top in (False,True):
            for u in (.0,.867):
                q = surface(p,b,h,top,.946,u,.141)
                hit = canopy.ray_cast(q,(0.,0.,-1.),.31)[0]
                require(hit is not None and .042<q[2]-hit.z<.161,'Pavilion eave')
    return dict(hexagon_radius=SHAFT,entry=round(PHASE+5*pi/6,4),seats=5,
                raised_letters=29,inner=h,outer=z,roof_panels=12)
