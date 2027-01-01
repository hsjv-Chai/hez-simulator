# SPDX-License-Identifier: GPL-3.0-or-later
"""Parts for the international court. World metres, no dependency on video frames."""
from math import ceil
from survey_parts import colour, grain, beam, require, cuboid

PREFIX = 'J13·国际部·'
GROUND, DECK = .115, 3.055
W, E = -188.36, -170.76  # masonry, inside faces of the two teaching wings
YARD, NORTH = 85.95, 93.16
RAIL = -182.08
# Rectified from the bamboo court. Two wide barred lights, rain pipe, door and plain light.
# Interior and exterior share the apertures. Values are approximate, fitted to the existing court.
BAMBOO_LIGHTS = ((69.013,72.891,1.022,2.477),(75.651,79.553,1.022,2.477),
                 (82.958,84.987,1.077,2.371))
BAMBOO_DOOR = (81.252,82.242,.161,2.419)


def mat(name, rgb, rough=.6, metal=0., detail=0., variation=.19, stretch=(1.,1.,1.)):
    m = colour('J13·'+name, rgb, rough, metal)
    if detail:
        grain(m, detail, .0012, variation, stretch)
    return m


def glazing(key, tint, clarity=.75, rough=.09):
    """One optical layer per pane. Reflect the courtyard, transmit light at normal incidence."""
    m = mat(key, tint, rough)
    m.diffuse_color = (*tint, 1-clarity*.65)
    m.surface_render_method = 'DITHERED'
    m.use_transparency_overlap = True
    tree = m.node_tree
    if tree.nodes.get('ib_glass'):
        return m
    bs = next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Metallic'].default_value = .6
    out = next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
    def node(kind, x, y):
        n = tree.nodes.new('ShaderNode'+kind)
        n.location = x, y
        return n
    transparent = node('BsdfTransparent', -10, 488)
    transparent.inputs[0].default_value = tuple(.8+.2*c for c in tint)+(1.,)
    fresnel = node('Fresnel', -560, 610)
    fresnel.inputs[0].default_value = 1.49
    fade = node('Math', -340, 610)
    fade.operation = 'MULTIPLY_ADD'
    fade.inputs[1].default_value = -clarity
    fade.inputs[2].default_value = clarity
    # A single sheet has air on both sides. A bare Fresnel node treats a backface
    # as exiting solid glass and goes opaque just past 42 degrees. Keep the street
    # response, but remove that spurious internal reflection from the room side.
    geom = node('NewGeometry', -610, 1084)
    side = node('MixRGB', 6, 804)
    side.inputs[2].default_value = (clarity, clarity, clarity, 1.)
    mix = node('MixShader', 300, 365)
    mix.name = 'ib_glass'
    out.location = 535, 365
    for a,b in ((fresnel.outputs[0],fade.inputs[0]),(geom.outputs['Backfacing'],side.inputs[0]),
                (fade.outputs[0],side.inputs[1]),(side.outputs[0],mix.inputs[0]),
                (bs.outputs[0],mix.inputs[1]),(transparent.outputs[0],mix.inputs[2]),
                (mix.outputs[0],out.inputs[0])):
        tree.links.new(a,b)
    return m


def masonry(name, a, b, pointing, width=.232, height=.062, gap=.0026):
    """Alternating ceramic slips. Continuous courses around corners and across mesh boundaries."""
    m = mat(name, tuple(.6*x+.4*y for x,y in zip(a,b)),.69)
    t = m.node_tree
    if t.nodes.get('ib_courses'):
        return m
    def node(kind,x,y):
        v=t.nodes.new('ShaderNode'+kind)
        v.location=(x,y)
        return v
    link = t.links.new
    p=node('NewGeometry',-1410,210)
    split=node('SeparateXYZ',-1200,230)
    link(p.outputs['Position'],split.inputs[0])
    add=node('Math',-996,254)
    add.operation='ADD'
    for i in (0,1):
        link(split.outputs[i],add.inputs[i])
    vec=node('CombineXYZ',-795,214)
    link(add.outputs[0],vec.inputs[0])
    link(split.outputs[2],vec.inputs[1])
    brick=node('TexBrick',-551,300)
    brick.name='ib_courses'
    brick.offset=.5
    brick.offset_frequency=2
    brick.squash=1.
    for k,val in [('Scale',1.),('Color1',(*a,1)),('Color2',(*b,1)),
                  ('Mortar',(*pointing,1)),('Mortar Size',gap),('Mortar Smooth',.52),
                  ('Brick Width',width),('Row Height',height),('Bias',.075)]:
        brick.inputs[k].default_value=val
    link(vec.outputs[0],brick.inputs['Vector'])
    fleck=node('TexNoise',-540,-210)
    fleck.inputs['Scale'].default_value=53
    fleck.inputs['Detail'].default_value=2.3
    link(p.outputs['Position'],fleck.inputs['Vector'])
    mix=node('MixRGB',-238,226)
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=.19
    link(brick.outputs[0],mix.inputs[1])
    link(fleck.outputs['Fac'],mix.inputs[2])
    bump=node('Bump',-224,-121)
    bump.invert=True
    bump.inputs['Distance'].default_value=.0021
    bump.inputs['Strength'].default_value=.48
    link(brick.outputs['Fac'],bump.inputs['Height'])
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    link(mix.outputs[0],bs.inputs['Base Color'])
    link(bump.outputs[0],bs.inputs['Normal'])
    return m


class Finishes:
    def __init__(self):
        self.brick=masonry('小条砖·暖砂',(.477,.335,.228),(.289,.189,.125),(.459,.392,.311))
        self.buff=masonry('竖砌浅砖带',(.649,.499,.355),(.511,.381,.274),(.663,.574,.46),.061,.222)
        self.red=masonry('陶土面砖',(.407,.19,.131),(.242,.098,.069),(.386,.247,.179),.222,.054)
        self.cream=mat('白粉刷',(.762,.744,.681),.72,detail=76,variation=.06)
        self.band=mat('白铝包边',(.726,.742,.713),.38,.17)
        self.dark=mat('抛光灰麻石',(.084,.068,.073),.28,detail=135,variation=.5)
        self.silver=mat('花岗石腰线',(.287,.263,.258),.4,detail=112,variation=.38)
        self.black=mat('金属收口',(.037,.032,.032),.31,.4)
        self.shadow=mat('内衬',(.028,.029,.032),.91)
        self.back=mat('背墙',(.292,.28,.234),.92)
        self.blind=mat('米灰百叶',(.444,.429,.361),.77,detail=84,variation=.22,stretch=(.12,.12,2.4))
        self.iron=mat('深灰烤漆',(.067,.082,.085),.32,.42)
        self.green=mat('青绿铝窗',(.063,.173,.169),.34,.42)
        self.teal=mat('实色青绿门',(.033,.166,.146),.37,.22)
        self.sea=mat('孔雀绿栏杆',(.035,.268,.244),.34,.37)
        self.steel=mat('拉丝不锈钢',(.549,.56,.559),.267,.83)
        self.alloy=mat('银灰铝框',(.33,.364,.366),.346,.62)
        self.glass=glazing('明玻璃',(.23,.273,.283),.887,.057)
        self.smoke=glazing('灰青窗玻璃',(.174,.272,.273),.628,.08)
        self.fog=glazing('横纹夹胶玻璃',(.354,.473,.427),.763,.151)
        self.shed=glazing('磨砂篷板',(.549,.63,.581),.62,.26)
        self.joint=mat('石缝',(.082,.067,.05),.88)
        self.paving=[mat('旧灰麻·'+str(i),(.437*k,.364*k,.287*k),.57,detail=94,variation=.33)
                     for i,k in enumerate((.945,1.,.861,1.095,1.051,.904))]
        self.step=mat('浅麻踏面',(.51,.46,.383),.51,detail=136,variation=.29)
        self.rise=mat('湿灰踢面',(.251,.213,.183),.7,detail=105,variation=.43)
        self.edge=mat('花岗石圆口',(.495,.452,.391),.49,detail=102)
        self.earth=mat('腐殖土',(.091,.066,.041),.96,detail=35,variation=.42)
        self.deck=mat('枣红户外木',(.171,.05,.035),.413,detail=19,stretch=(.3,4.,3.))
        self.bench=mat('红木条凳',(.193,.047,.029),.407,detail=26,stretch=(.37,3.,2.))
        self.lacquer=mat('暗红漆木',(.145,.032,.022),.371,detail=24,variation=.12)
        self.rafter=mat('檐下木',(.086,.017,.015),.523)
        self.pan=[mat('筒瓦·'+str(i),(.21*k,.057*k,.041*k),.47,detail=91)
                  for i,k in enumerate((.86,1.,1.14))]
        self.grate=mat('铸铁箅',(.096,.067,.051),.567,.34)
        self.ground=mat('院落铺地',(.316,.287,.25),.82,detail=46,variation=.39)
        self.asphalt=mat('院路',(.166,.152,.133),.88,detail=92,variation=.39)


class Face:
    """Elevation in metres, u increases with world X (N/S) or Y (E/W). d is positive outside."""
    def __init__(self, side, coord):
        self.ns=side in 'NS'
        self.sign=1 if side in 'NE' else -1
        self.coord=coord
    def xyz(self, u,d,z):
        v=self.coord+self.sign*d
        return (u,v,z) if self.ns else (v,u,z)
    def box(self,g,u,d,z,w,depth,h,finish):
        g.box(*self.xyz(u,d,z),*( (w,depth,h) if self.ns else (depth,w,h) ),finish)
    def slab(self,g,a,b,front,back,z0,z1,finish):
        self.box(g,(a+b)*.5,(front+back)*.5,(z0+z1)*.5,b-a,front-back,z1-z0,finish)
    def rod(self,g,p,q,r,finish,n=10,r2=None):
        g.rod(self.xyz(*p),self.xyz(*q),r,finish,n,r2)
    def beam(self,g,p,q,w,h,finish):
        beam(g,self.xyz(*p),self.xyz(*q),w,h,finish)
    def infill(self,g,a,b,z0,z1,holes,finish,thick=.28,d=0.):
        """Rectangular masonry piers and lintels with real openings."""
        holes=[(max(a,x),min(b,X),max(z0,z),min(z1,Z)) for x,X,z,Z in holes
               if min(b,X)-max(a,x)>.0001 and min(z1,Z)-max(z0,z)>.0001]
        heights=sorted({z0,z1}|{h for rect in holes for h in rect[2:]})
        for low,high in zip(heights,heights[1:]):
            if high-low<.0002:
                continue
            p=a
            for x,X,z,Z in sorted(holes):
                if z>=high or Z<=low:
                    continue
                if x-p>.0002:
                    self.slab(g,p,x,d,d-thick,low,high,finish)
                p=max(X,p)
            if b-p>.0002:
                self.slab(g,p,b,d,d-thick,low,high,finish)


def pane(g,f,a,b,z,Z,d,finish):
    """Single interface prevents doubled absorption and coplanar refraction artefacts."""
    require(b-a>0. and Z>z,'Bad pane')
    vs=[f.xyz(x,d,y) for x,y in ((a,z),(b,z),(b,Z),(a,Z))]
    if f.ns==(f.sign>0):
        vs.reverse()
    g.solid(vs,[(0,1,2,3)],finish)


def frame(g,f,m,rect,cols=2,rows=(),d=-.104,metal=None,glass=None,rim=.048,depth=.081):
    a,b,z,Z=rect
    metal=metal or m.green
    for x in (a+rim*.5,b-rim*.5):
        f.box(g,x,d,(z+Z)/2,rim,depth,Z-z,metal)
    for h in (z+rim*.5,Z-rim*.5):
        f.box(g,(a+b)/2,d,h,b-a-2*rim,depth,rim,metal)
    cuts=[a+(b-a)*i/cols for i in range(1,cols)] if isinstance(cols,int) else cols
    for x in cuts:
        f.box(g,x,d,(z+Z)/2,rim*.87,depth*.95,Z-z-2*rim,metal)
    for h in rows:
        f.box(g,(a+b)/2,d+.005,h,b-a-2*rim,depth,rim*.83,metal)
    if glass is not False:
        pane(g,f,a+rim*.9,b-rim*.9,z+rim*.9,Z-rim*.9,d-.012,glass or m.smoke)


def partition(g,f,m,rect,cols=2,rows=(),grille=False,blind=0.,metal=None,opaque=False):
    a,b,z,Z=rect
    frame(g,f,m,rect,cols,rows,metal=metal)
    f.box(g,(a+b)/2,-.104,z+.006,b-a+.042,.295,.034,m.silver)
    if opaque:
        f.slab(g,a,b,-.31,-.36,z,Z,m.shadow)
    if blind:
        top=Z-.059
        bottom=Z-(Z-z)*blind
        f.slab(g,a+.06,b-.06,-.216,-.227,bottom,top,m.blind)
        f.box(g,(a+b)/2,-.216,bottom,b-a-.086,.026,.026,m.alloy)
    if grille:
        n=max(3,round((Z-z)/.196))
        for i in range(1,n):
            f.box(g,(a+b)/2,-.014,z+(Z-z)*i/n,b-a,.047,.031,m.green)
        for j in range(1,ceil((b-a)/1.04)):
            f.box(g,a+j*(b-a)/ceil((b-a)/1.04),-.037,(z+Z)/2,.027,.037,Z-z,m.green)


def doors(g,f,m,a,b,z,Z,*,n=2,metal=None,d=-.076,style='clear',cap=.074):
    """Door leaves with real hinges, backplates and pulls, independently divided from fanlights."""
    metal=metal or m.green
    u=(b-a)/n
    for i in range(n):
        x=a+i*u+.004
        X=x+u-.008
        hand=1 if i%2==0 else -1
        handle=X-.115 if hand>0 else x+.115
        hinge=x if hand>0 else X
        if style=='slit':
            v=handle-hand*.121
            lo,hi=Z-1.107,Z-.276
            f.infill(g,x,X,z,Z,[(v-.102,v+.102,lo,hi)],metal,.049,d+.028)
            frame(g,f,m,(v-.102,v+.102,lo,hi),1,(),d,m.iron,m.glass,.021,.056)
            f.box(g,(x+X)/2,d+.036,z+.93,X-x,.016,.032,metal)
            f.rod(g,(handle,d-.015,z+1.04),(handle,d-.101,z+1.04),.014,m.steel)
            f.rod(g,(handle,d-.101,z+1.04),(handle-.126*hand,d-.101,z+1.04),.013,m.black)
        elif style=='solid':
            f.slab(g,x,X,d+.028,d-.02,z,Z,metal)
            v=handle-hand*.073
            f.box(g,v,d+.029,Z-.655,.158,.017,.934,m.iron)
            f.box(g,v,d+.038,Z-.655,.113,.012,.859,m.shadow)
            f.box(g,(x+X)/2,d+.036,z+.93,X-x,.016,.032,metal)
        elif style=='plain':
            pane(g,f,x,X,z+.024,Z-.021,d,m.glass)
            for v in (x+.016,X-.016):
                f.box(g,v,d,(z+Z)/2,.032,.048,Z-z,metal)
            for h in (z+.022,Z-.022):
                f.box(g,(x+X)/2,d,h,X-x,.049,.044,metal)
        else:
            frame(g,f,m,(x,X,z,Z),1,(),d,metal,m.glass if style=='clear' else m.smoke,cap,.070)
            f.box(g,(x+X)/2,d+.006,z+.994,X-x-2*cap,.073,.126,metal)
            if style=='panel':
                for h in (.439,.709,1.305,1.599):
                    f.box(g,(x+X)/2,d+.006,z+h,X-x-2*cap,.068,.032,metal)
        for h in (.235,(Z-z)*.5,Z-z-.225):
            f.box(g,hinge,d+.053,z+h,.077,.025,.071,m.steel)
            f.rod(g,(hinge,d+.073,z+h-.045),(hinge,d+.073,z+h+.045),.011,m.alloy)
        if style in ('panel','clear','solid','slit'):
            f.box(g,handle,d+.058,z+1.021,.036,.025,.195,m.iron)
            f.rod(g,(handle,d+.064,z+1.04),(handle,d+.119,z+1.04),.012,m.steel)
            f.rod(g,(handle,d+.119,z+1.04),(handle-.122*hand,d+.119,z+1.04),.012,m.black)
        else:
            for sign in (-1,1):
                for h in (.79,1.43):
                    f.rod(g,(handle,d,z+h),(handle,d+.106*sign,z+h),.012,m.steel)
                    f.rod(g,(handle,d+.019*sign,z+h),(handle,d+.035*sign,z+h),.026,m.alloy)
                f.rod(g,(handle,d+.106*sign,z+.60),(handle,d+.106*sign,z+1.62),.016,m.steel,16)


def paving(g,m,x,y,X,Y,z,step=.6,*,start=(0.,0.),seam=.004):
    """Joint bed under individual granite pavers. Match courses on adjoining landings."""
    from math import floor
    cuboid(g,x,y,z-.085,X,Y,z-.012,m.joint)
    def ranges(lo,hi,offset):
        for i in range(floor((lo-offset)/step),ceil((hi-offset)/step)):
            a=max(lo,offset+i*step+seam/2)
            b=min(hi,offset+(i+1)*step-seam/2)
            if b-a>.001:
                yield i,a,b
    for i,a,b in ranges(x,X,start[0]):
        for j,c,d in ranges(y,Y,start[1]):
            k=(i*47+j*73+i*j*13+i**2*7)%17
            cuboid(g,a,c,z-.015,b,d,z,m.paving[k%len(m.paving)])


def gutter(g,m,f,a,b,d,z,w=.18):
    f.slab(g,a,b,d+w/2,d-w/2,z-.019,z-.003,m.shadow)
    for v in (d-w/2,d+w/2):
        f.slab(g,a,b,v+.012,v-.012,z-.036,z+.002,m.grate)
    n=ceil((b-a)/.032)
    for k in range(n):
        f.box(g,a+(k+.5)*(b-a)/n,d,z-.0065,.018 if k%20 else .029,w,.015,m.grate)


def bench(g,m,f,a,d,z,length=1.64):
    """Three bolted lacquered slats on two light, thick stone end boards."""
    for side in (-1,1):
        x=a+side*(length-.123)*.5
        f.box(g,x,d,z+.224,.123,.448,.448,m.step)
        f.box(g,x-side*.084,d,z+.346,.066,.383,.064,m.iron)
    for off in (-.133,0,.133):
        f.box(g,a,d+off,z+.411,length-.239,.122,.064,m.bench)
        for sign in (-1,1):
            x=a+sign*(length/2-.156)
            f.rod(g,(x,d+off,z+.442),(x,d+off,z+.446),.009,m.steel,10)


def rail(g,m,f,a,b,d,z,Z=None,*,frost=False,n=0,h=1.085,omit=()):
    """Steel shoe plates, five wires or striped glass, and a continuous round handrail."""
    if Z is None:
        Z=z
    n=n or max(1,round((b-a)/1.17))
    pitch=(b-a)/n
    def height(u):
        return z+(Z-z)*(u-a)/(b-a)
    for i in range(n+1):
        u=a+i*pitch
        k=height(u)
        if i not in omit:
            f.box(g,u,d,k+.022,.105,.121,.044,m.steel)
            f.box(g,u,d,k+(h-.018)/2,.046,.073,h-.018,m.alloy)
        if i and frost:
            x=u-pitch+.036
            y=u-.036
            for j in range(6):
                p=.112+j*.134
                g.solid([f.xyz(v,d,height(v)+p+t) for v,t in
                         ((x,0),(y,0),(y,.131),(x,.131))],[(0,1,2,3)],m.fog)
                f.rod(g,(x,d,height(x)+p),(y,d,height(y)+p),.0046,m.band,6)
    if not frost:
        for j in range(6):
            offset=.146+.153*j
            f.rod(g,(a,d,z+offset),(b,d,Z+offset),.011,m.steel,8)
    f.rod(g,(a-.032,d,z+h),(b+.032,d,Z+h),.036,m.steel,18)


def gallery_wall(g,f,m,a,b,z,Z,holes=(),base=3.17,depth=.282):
    """Striped polished plinth with projecting cap, pale string courses, brick upper floors."""
    f.infill(g,a,b,z,min(Z,base),holes,m.dark,depth)
    for line in (.78,1.679,2.581):
        if z<line and Z>line+.13:
            f.infill(g,a,b,line,line+.126,holes,m.silver,.013,.009)
    if Z>base:
        f.infill(g,a,b,base,Z,holes,m.brick,depth)
        f.infill(g,a,b,base-.008,base+.119,holes,m.dark,.154,.121)
        f.infill(g,a,b,base+.116,base+.14,holes,m.silver,.151,.128)
        for line in (6.77,10.70,14.61):
            if line+.22<=Z:
                f.infill(g,a,b,line,line+.216,holes,m.buff,.017,.012)


def shade(g,m,f,a,b,z,reach=1.52,n=5):
    for i in range(n):
        u=a+.068+(b-a-.136)*i/(n-1)
        f.box(g,u,.038,z-.131,.172,.08,.424,m.alloy)
        f.beam(g,(u,0,z-.099),(u,reach,z-.199),.071,.133,m.iron)
        f.beam(g,(u,.085,z-.334),(u,reach-.211,z-.201),.046,.078,m.alloy)
        for j in (.18,reach-.136):
            f.box(g,u,j,z-.012-j*.1/reach,.123,.083,.049,m.steel)
    for j in (.024,reach-.024):
        f.box(g,(a+b)/2,j,z-.025-j*.1/reach,b-a,.049,.056,m.alloy)
    for i in range(n-1):
        x=a+(b-a)*i/(n-1)+.006
        X=x+(b-a)/(n-1)-.012
        g.solid([f.xyz(u,d,z+.02-d*.1/reach) for u,d in
                 ((x,0),(x,reach),(X,reach),(X,0))],[(0,1,2,3)],m.shed)
        f.beam(g,(x,0,z+.02),(x,reach,z-.08),.018,.022,m.alloy)
