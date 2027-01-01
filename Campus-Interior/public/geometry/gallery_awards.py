# SPDX-License-Identifier: GPL-3.0-or-later
"""Laboratory window inserts and handrail-height lettering in the lake walk."""
from math import cos, pi, sin, tau
from random import Random

from mathutils import Vector, Matrix
from kit import Shape, scene
from gallery_surface import Finish, PREFIX, plug
from gallery_fittings import TAG, convex_leaf, disc, face, finish
from survey_parts import beam, require, tree

LABEL = '导览板透明罩与四角螺帽'
TROPHIES = '绶带织纹、火箭涂装与奖杯棱角'
ASSEMBLY = '机器人链轮、孔带与折页'
PERSPEX = '导览牌抛光亚克力'


def tile(i, rgb):
    f = Finish('实验楼面砖'+str(i),rgb,.68)
    x,y,z = f.node('SeparateXYZ',f.pos).outputs[:3]
    vertical = f.node('CombineXYZ',f.mul(x,2.3),y,f.mul(z,.65)).outputs[0]
    run = f.noise(3.,4.,.62,vertical)
    fleck = f.noise(63.,4.2,.675)
    grit = f.noise(571.,2.)
    s = f.ramp(run,.36,.729,0.,.276)
    chalk = f.ramp(f.mul(fleck,grit),.367,.51,.003,.378)
    dust = f.mix(f.tint,(.274,.128,.067,1.),s,'MIX')
    white = f.mix(dust,(.867,.728,.545,1.),chalk,'MIX')
    f.set('Base Color',f.mix(white,f.mul(f.ramp(grit,.196,.748,.808,1.108),
                                          f.ramp(fleck,.25,.745,.886,1.09))))
    f.set('Roughness',f.ramp(fleck,.218,.735,.586,.804))
    f.relief(f.add(grit,f.mul(fleck,.761)),.00052,.346)
    return f.ready()


def lacquer():
    f = Finish('实验楼牌旧漆',(.122,.109,.123),.491,.396)
    n = f.noise(6.54,5.69,.517)
    grit = f.noise(244.,3.)
    x,y,z = f.node('SeparateXYZ',f.pos).outputs[:3]
    flow = f.node('CombineXYZ',f.mul(x,18.),y,z).outputs[0]
    wash = f.noise(4.61,5.86,.627,flow)
    stain = f.ramp(wash,.512,.71,.0,.319)
    margin = f.ramp(f.math('ABSOLUTE',f.add(n,-.558)),.001,.009,1.,0.)
    bare = f.ramp(n,.554,.562,0.,1.)
    aged = f.mix(f.tint,(.156,.138,.132,1.),bare,'MIX')
    grey = f.mix(aged,(.232,.199,.182,1.),stain,'MIX')
    colour = f.mix(grey,(.32,.276,.226,1.),margin,'MIX')
    f.set('Base Color',f.mix(colour,f.ramp(grit,.207,.773,.762,1.247)))
    f.set('Roughness',f.ramp(wash,.319,.716,.413,.634))
    f.relief(f.add(bare,f.mul(grit,.159)),.00048,.472)
    return f.ready()


def brass():
    f = Finish('学科基地拉丝黄铜',(.658,.372,.124),.453,.592)
    grit = f.noise(215.,2.76)
    spots = f.noise(28.,4.21,.649)
    mottled = f.ramp(f.mul(spots,grit),.359,.68,0.,1.)
    grain = f.ramp(grit,.28,.67,.794,1.094)
    surface = f.mix(f.tint,(.165,.067,.033,1.),mottled,'MIX')
    f.set('Base Color',f.mix(surface,grain))
    f.set('Roughness',f.ramp(spots,.23,.775,.374,.548))
    f.relief(f.add(grit,f.mul(mottled,-1.)),.00042,.328)
    return f.ready()


def clearcoat():
    f = Finish(PERSPEX,(.017,.214,.129),.074)
    f.mat.diffuse_color = (.017,.214,.129,.085)
    normal = f.node('NewGeometry')
    fresnel = f.node('Fresnel',1.491).outputs[0]
    ratio = f.math('DIVIDE',f.mul(2.,fresnel),f.add(1.,fresnel))
    grit = f.noise(247.,1.5)
    waves = f.noise(3.691,2.49,.453)
    glass = f.node('BsdfTransparent',(.969,.996,.99,1.))
    leave = f.node('BsdfTransparent',(1.,1.,1.,1.))
    polish = f.node('BsdfAnisotropic',(.664,.878,.779,1.),f.ramp(grit,.4,.77,.009,.042))
    plug(f.t,polish.inputs['Normal'],f.relief(waves,.0012,.29))
    front = f.node('MixShader',ratio,glass.outputs[0],polish.outputs[0])
    mix = f.node('MixShader',normal.outputs['Backfacing'],front.outputs[0],leave.outputs[0])
    out = next(n for n in f.t.nodes if n.type=='OUTPUT_MATERIAL')
    plug(f.t,out.inputs[0],mix.outputs[0])
    return f.ready()


def plaque(st,m,p):
    from gallery_lab import MAP,sloping
    g = Shape()
    x,z = MAP
    edge = []
    for sx,sz,a in ((1,1,0),(-1,1,5),(-1,-1,10),(1,-1,15)):
        edge.extend((x+sx*.538+.025*cos(i*pi/10),z+sz*.364+.025*sin(i*pi/10))
                    for i in range(a,a+6))
    face(g,edge,.044,.0482,clearcoat())
    for u in (-.531,.531):
        for v in (-.36,.36):
            disc(g,x+u,z+v,.0138,.042,.049,m.bronze,26)
            disc(g,x+u,z+v,.0116,.0488,.051,p.silver,20)
    # Letter height and symbol are taken from the same wall, without the glass glare.
    u,v = x-.434,z+.311
    for angle in (0.,2.0944,-2.0944):
        convex_leaf(g,u,v,.0176,angle,.04,.0419,p.amber)
    for i in range(32):
        g.box(x-.399+.007*i,-.038,z+.29,.0058,.0023,.0024 if i%3==1 else .0048,p.amber)
    disc(g,x+.18,z+.061,.004,.036,.04,m.white,10)
    for j in range(5):
        u=x+.201+j*.018
        for a in (-.006,0.,.006):
            g.box(u,-.038,z+.061+a,.0125,.002,.0017,m.paper)
        g.box(u-.002,-.038,z+.061,.0016,.002,.013,m.paper)
    st.add('科技展窗',LABEL,sloping(g),note='编号导览外罩。反射来自湖侧树冠、梁和教学楼。')

def embossed(g,x,y,z,w,h,colour,seed=12):
    """Represent ink by broken lines. No names, photographs or inscriptions."""
    rng = Random(seed)
    for j in range(4):
        u = 0.
        while u<.85:
            advance = min(.99-u,rng.uniform(.067,.173))
            g.box(x+w*(u+.5*advance-.48),y,z+(.48-.296*j)*h,w*advance,.0013,h*.126,colour)
            u += advance+rng.uniform(.007,.057)


def ribbons(g,l,r,z,bands,p,m):
    for j,k in enumerate(bands):
        x = l+(r-l)*((j+.5)/len(bands) if len(bands)>1 else .191)
        end = z-(.205+.019*(j%2))
        for d in [-1.,1.]:
            for n in range(5):
                t = .168+.145*n
                a = x+d*(.031*(1.-t)+.004*t)
                v = z+.021+(end-z)*t
                y = .769-.022*t-.0033
                g.box(a,y,v,.004,.0015,.003,m.white)
                g.box(a+.002,y-.0001,v-.0045,.0076,.0016,.0012,m.paper)
            beam(g,(x+d*.043,.766,z+.02),(x+d*.013,.744,end+.021),
                 .002,.002,p.amber)
        # Connection ring, raised rim and the darker tournament face.
        g.rod((x,.746,end+.018),(x,.746,end+.035),.004,p.silver,8)
        for i in range(15):
            a = i*tau/15
            disc(g,x+.019*sin(a),end+.019*cos(a),.0012,-.7415,-.739,m.satin,5)
        disc(g,x,end,.012,-.7395,-.738,m.bronze if k!='p' else p.silver,10)
        face(g,[(x,end+.009),(x+.009,end-.007),(x-.008,end-.002)],-.7385,-.737,
             m.gold if k!='b' else m.satin)


def vessel(g,x,y,z,h,n,p,m):
    for k in range(n):
        a = k*tau/n
        u,v = x+.053*h*cos(a),y+.053*h*sin(a)
        for t in (.476,.511):
            r = h*(.0222 if t<.49 else .0125)
            g.rod((u,v,z+t*h),(u,v,z+(t+.005)*h),r,p.indigo,18)
        # Small stabilising fins with a raked outer edge.
        if abs(sin(a))<.7:
            d = cos(a)
            base = .105 if n==4 else .035
            face(g,[(u+d*s*h,z+(base+t)*h) for s,t in
                 ((.014,.039),(.014,.0),(.052,.0),(.052,.016))],-v-.003,-v+.003,m.white)
    for t in (.497,.684,.866):
        r = .02955 if t<.76 else .0361
        g.rod((x,y,z+t*h),(x,y,z+(t+.003)*h),h*r,p.silver,20)
    for j in range(6):
        u = z+h*(.734-.014*j)
        g.box(x,y-.0297*h,u,.008*h,.002,.006*h,p.indigo)
        g.box(x+.0017*h,y-.0303*h,u-.0043*h,.006*h,.001,.0018*h,p.indigo)
    for j in range(20):
        v = z+h*(.211+.013*j)
        beam(g,(x-.002,y-.029*h,v),(x+.002,y-.029*h,v+.007*h),.00115,.0014,p.weft)
        beam(g,(x+.002,y-.029*h,v+.007*h),(x-.002,y-.029*h,v+.013*h),.00115,.0014,p.weft)
    if n==4:
        g.rod((x,y,z+.023),(x,y,z+.026),.119,p.rail,36)


def space(g,p,m):
    from gallery_lab import BED,ROCKETS,ORBIT
    for a,b,z,keys in ORBIT:
        ribbons(g,a,b,z,keys,p,m)
        for j in range(3):
            if not keys and (a+b)*.5>-77.2 and j:
                continue
            x = a+(b-a)*(.17+.32*j)
            # Polished facets and small plinth on individual acrylic awards.
            y = .921
            ink = p.silver if j!=1 else m.paper
            v = z+.021
            left = [(x-.033,v+.008),(x-.046,v+.142),(x+.009,v+.071)]
            face(g,left,-y-.003,-y+.001,p.azure if j else p.indigo)
            for a1,a2 in zip(left,left[1:]):
                beam(g,(a1[0],y-.002,a1[1]),(a2[0],y-.002,a2[1]),.0016,.002,ink)
            embossed(g,x,.917,v+.051,.047,.016,p.silver,j+4)
            g.box(x-.009,.912,v+.003,.067,.012,.014,m.white)
            g.box(x+.019,.914,v+.002,.028,.009,.014,p.weft)
    for t in ROCKETS:
        vessel(g,t[0],t[1],BED,*t[2:],p,m)
    for j,x in enumerate((-78.144,-78.023,-77.932)):
        y = .323+.125*(j==1)
        z = BED+.208+.066*(j==1)
        g.box(x,y-.0425,BED+.024,.084,.0025,.021,p.brass)
        embossed(g,x,y-.0442,BED+.024,.059,.012,m.satin)
        for k in range(5):
            a = tau*k/5
            u = x+.032*sin(a)
            beam(g,(x+.009*sin(a),y-.009,BED+.052),(u,y-.031,z+.022+.033*cos(a)),
                 .006,.004,p.silver)
            beam(g,(x,y-.046,z+.022),(u,y-.031,z+.022+.033*cos(a)),.012,.004,p.silver)
    for i,x in enumerate((-78.38,-78.239)):
        y = .369+.314*i-.02
        g.box(x,y,BED+.154,.064,.005,.058,p.indigo if not i else m.blue)
        embossed(g,x,y-.003,BED+.15,.045,.028,m.white,2+i)
        beam(g,(x-.03,y-.004,BED+.053),(x+.028,y-.004,BED+.102),.002,.005,p.silver)
    # Folded textile on the shelf and the medals lying on top, behind the sill.
    g.box(-78.397,.539,BED+.0005,.762,.589,.002,m.red)
    for i in range(5):
        g.box(-78.63+.122*i,.318+.054*i,BED+.0025,.122,.049,.002,m.satin)
    for j in range(4):
        offset = (j-1.6)*.028
        for k in range(13):
            def line(v):
                a = pi*v/13
                return (-78.302+offset+.075*(1.-cos(a)),.266+.307*sin(a)+offset,
                        BED+.007+.009*j+.035*sin(2.*a)**2)
            beam(g,line(k),line(k+1),.019,.003,p.purple if j%2 else p.indigo,(1.,0.,.03))
        x,y,z = line(0)
        g.rod((x,y,z-.004),(x,y,z+.001),.021,m.gold if j%2 else p.silver,18)
    # Rings on the joint between the two orbital modules.
    for i in range(6):
        x = -77.66-.164+.022*i
        g.rod((x,.758,2.492),(x+.0037,.758,2.492),.0455,
              p.brass if i not in (2,5) else m.gold,22)
    for a in (-.237,-.028,.224):
        x = -77.66+a
        g.rod((x,.758,2.492),(x+.014,.758,2.492),.036,m.brass,22,.041)
    for x in (-77.827,-77.458):
        embossed(g,x,.587,BED+.129,.127,.029,m.paper)
        for j in range(8):
            a = pi*j/8.
            disc(g,x+.076*cos(a),BED+.104+.076*sin(a),.0024,-.592,-.588,m.satin,6)

def mechanics(g,p,m):
    from gallery_lab import BED, ROBOT
    for a,b,z,keys in ROBOT:
        ribbons(g,a,b,z,keys,p,m)
        for j in (0,2):
            x = a+(b-a)*(.17+.32*j)
            for k in range(6):
                for u in range(11):
                    if k>1 and (u+k)%3!=1:continue
                    r = .0041-.0005*k
                    face(g,[(x+.0113*(u-5)+s*r,z+.092+k*.009+t*r)
                            for s,t in ((0,1),(1,0),(0,-1),(-1,0))],
                         -.933,-.929,p.rim if k<3 else p.rail)
            for d in (-1.,1.):
                beam(g,(x+d*.044,.93,z+.219),(x+d*.023,.93,z+.199),.004,.004,p.rail)
                beam(g,(x+d*.023,.93,z+.199),(x+d*.002,.93,z+.219),.004,.004,p.rail)
            embossed(g,x,.93,z+.173,.107,.014,p.rail,j+30)
    for x,y,s in ((-74.908,.586,-1.),(-73.883,.643,1.)):
        # Tyres with solid webs, shoulder blocks, fasteners, and paired gears.
        for d in (-1.,1.):
            u,v = x+d*.159,BED+.116
            for k in range(18):
                a = k*tau/18.
                def on(r,theta=a):
                    return (u+r*cos(theta),y-.118,v+r*sin(theta))
                beam(g,on(.069),on(.069,a+.16),.012,.039,p.rail,(0.,1.,0.))
                if not k%3:
                    beam(g,(u,y-.131,v),(u+.047*cos(a),y-.131,v+.047*sin(a)),
                         .008,.004,m.iron,(0.,0.,1.))
                disc(g,u+.029*cos(a),v+.029*sin(a),.0027,-y+.129,-y+.133,p.rim,6)
            disc(g,u,v,.011,-y+.128,-y+.137,m.bronze,6)
            disc(g,u,v,.0063,-y+.136,-y+.14,p.silver,6)
            for i in range(14):
                t = (i+.5)/14
                g.box(u+s*.027*t,y-.132,v+.016+t*.254,.008,.004,.008,p.rim)
                g.box(x+.19*d*t,y-.129,BED+.16+.181*t,.007,.004,.007,p.rail)
            a,b = u+s*.012,y-.139
            for i in range(3):
                v = BED+.373-.038*i
                g.box(a,b,v,.091,.027,.021,p.red if i==0 and s>0 else m.iron)
                for k in (-1.,1.):
                    disc(g,a+k*.031,v,.0068,-b+.013,-b+.016,p.silver,8)
            beam(g,(a,b,BED+.378),(x-d*.034,b,BED+.422),.012,.013,m.blue)
            for i in range(21):
                def wire(k):
                    t = k/21.
                    return (u-.014*d+.084*d*sin(pi*t),y-.13+.054*sin(2*pi*t),
                            BED+.221+.161*t+.018*cos(2*pi*t))
                g.rod(wire(i),wire(i+1),.0031,p.red if d>0 else p.rail,6)
        for i in range(9):
            u = x-.144+.036*i
            g.box(u,y-.131,BED+.158,.025,.041,.037,p.rail)
            disc(g,u,BED+.158,.006,-y+.151,-y+.155,p.silver,9)
        for d in (-1,1):
            a = x-.065+.115*d
            beam(g,(a,.296,BED+.188),(a,.359,BED+.001),.005,.009,p.silver)
        embossed(g,x-.065,.285,BED+.058,.132,.018,m.white)
    # Half-tone inlays and page edges stand in for small print. No photo is embedded.
    for s in (-1.,1.):
        def page(u,v,w=0.):
            return (-74.411+s*u+.124*v,.276+.174*v+.089*u+w,BED+.013+.26*v+.078*u)
        for i in range(4):
            beam(g,page(.196,.0,.003*i),page(.196,1.,.003*i),.001,.001,p.grey)
        for i in range(21):
            v = .061+.043*i
            if i in (4,5,6,13,14,15):continue
            for j in (0,1):
                a = .025+.078*j
                beam(g,page(a,v,-.006),page(a+.049+.004*(i%5),v,-.006),
                     .0016,.002,p.rail,(.124,.174,.26))
        for i in (4,13):
            v = .061+.043*i
            for k in range(9):
                a = .043+.013*k
                beam(g,page(a,v,-.008),page(a,v+.101*(.55+.4*cos(k*1.2)),-.008),
                     .006,.002,p.indigo if s>0 else p.weft,(1.,0.,0.))


def install(st,m,p):
    from gallery_lab import sloping
    plaque(st,m,p)
    for fn,label,note in (
        (space,TROPHIES,'火箭细节与绶带从近景辨认，背面及下沿遮挡处简化。'),
        (mechanics,ASSEMBLY,'可见金属条、车轮、折页。细小文字用短线，非机械复原。')):
        g = Shape()
        fn(g,p,m)
        st.add('科技展窗',label,sloping(g),note=note)


def verify():
    from gallery_lab import MAP, front, BAYS, LEVELS
    sc = scene('31')
    parts = [sc.objects[TAG+t] for t in (LABEL,TROPHIES,ASSEMBLY)]
    for ob in parts:
        require(list(ob.users_scene)==[sc] and ob.data.users==1,ob.name+' single scene')
    bounds = []
    for ob,(left,right) in zip(parts[1:],BAYS):
        v = [ob.matrix_world@a.co for a in ob.data.vertices]
        y = [a.y-front(a.x) for a in v]
        require(min(y)>.14 and max(y)<1.108 and
                min(a.x for a in v)>left and max(a.x for a in v)<right and
                min(a.z for a in v)>LEVELS[0][0] and max(a.z for a in v)<LEVELS[0][1],
                ob.name+' outside exhibit case')
        bounds.append([round(min(y),4),round(max(y),4)])
    panel = tree([parts[0]],Matrix.Identity(4))
    x,z = MAP
    for dx in (-.47,0.,.47):
        for dz in (-.33,.0,.33):
            u = x+dx
            hit = panel.ray_cast(Vector((u,front(u)-.5,z+dz)),Vector((0,1,0)),.52)[0]
            require(hit and abs(hit.y-front(u)+.0482)<.0002,'Clear display panel')
    return dict(acrylic_rays=9,depths=bounds,objects=len(parts))
