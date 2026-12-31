# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent, one-sided, removable pen layers for the tower study.

Pen gestures are invented. There is no alphabet, image input, tracing, font,
text corpus or date/name seed. Coordinates are metres in Study's local frame.
Only the generated indexed PNGs are packed. They need no files on disk.
"""
from copy import copy
from math import cos, sin, pi
from random import Random
from struct import pack
from zlib import compress, crc32

import numpy as np
from mathutils import Vector
from kit import Shape, d
from survey_parts import require

PREFIX = 'J5·墨·'
GROUP = '匿名笔触（整组可隐藏）'
# width, height, pixels/metre, relative density, visual role
SHEETS = {
    'panel': (6272, 3328, 1536, 2.836, '青板'),
    'tile': (3328, 2176, 1344, 1.587, '白墙'),
    'floor': (2688, 1792, 768, .418, '地砖'),
    'window': (4096, 2048, 1320, 1.91, '窗带'),
    'accent': (3072, 2048, 1024, 1., '大笔与涂鸦'),
    'rail': (5120, 384, 2048, 1.00, '扶栏'),
}
# Faded black, graphite, blue-black, ink, purple, cinnabar, pink, green,
# petrol, turquoise, oxidised brass, gold, cream, silver, light blue, chalk.
_PAINT = np.array([
    (22, 24, 29), (80, 79, 84), (30, 43, 63), (25, 65, 148),
    (88, 60, 125), (170, 39, 51), (199, 88, 128), (26, 92, 69),
    (30, 93, 116), (44, 184, 170), (144, 109, 50), (221, 175, 74),
    (245, 215, 137), (188, 195, 202), (129, 188, 219), (244, 243, 220),
], dtype='uint8')
_PENS = {
    'panel': (0,0,0,0,0,1,2,2,2,3,3,3,4,5,6,7,8,8,9,10,11,11,12,12,13,14,15,15),
    'tile': (0,0,0,0,1,1,1,2,2,3,3,4,5,5,7,8,8,10,10,11,11,11,11,13,14),
    'window': (0,0,0,0,1,2,2,3,3,3,4,5,5,7,8,10,10,11,11,12,13),
    'floor': (0,0,1,1,1,2,3,4,5,7,8,8,9,10,10,11,13),
    'accent': (3,0,1,5),
    'rail': (3,5,6,8,9,9,11,11,11,12,12,13,13,14,15,15,15,15),
}


def _png(sheet):
    """Four-bit pigment and four-bit coverage, straight sRGB alpha."""
    def block(tag, data):
        return pack('>I', len(data)) + tag + data + pack('>I', crc32(tag+data))
    height, width = sheet.shape
    hdr = pack('>2I5B', width, height, 8, 3, 0, 0, 0)
    alpha = np.repeat(np.arange(16, dtype='uint8')*17, 16)
    rows = np.zeros((height, width+1), 'uint8')
    rows[:, 1:] = sheet
    return (b'\x89PNG\r\n\x1a\n'+block(b'IHDR', hdr)
            +block(b'PLTE', _PAINT.tobytes()*16)+block(b'tRNS', alpha.tobytes())
            +block(b'IDAT', compress(rows, 4))+block(b'IEND', b''))


def _over():
    """Lookup for a new partly transparent ink wash over an older one."""
    front, back = np.mgrid[:256, :256]
    src = (front >> 4)/15.
    dst = (back >> 4)/15.*(1.-src)
    total = src + dst
    col = (_PAINT[front & 15]*src[..., None]+_PAINT[back & 15]*dst[..., None])
    col /= np.maximum(.0001, total[..., None])
    best = np.full(total.shape, np.inf)
    nearest = np.zeros_like(front)
    for ink, swatch in enumerate(_PAINT):
        dist = np.square(col-swatch).sum(axis=2)
        nearest[dist<best] = ink
        best = np.minimum(dist, best)
    return ((np.rint(total*15).astype('uint8') << 4) | nearest.astype('uint8'))


def _paint(image, lines, rng):
    """Rasterise smooth pressure ramps with rounded, slightly oblique nibs.

    Stamps are batched by radius. Max coverage within a stroke layer keeps
    narrow tails even when a diagonal stroke crosses a pixel more than once.
    """
    w = image.shape[1]
    h = image.shape[0]
    flat = image.ravel()
    for start in range(0, len(lines), 4096):
        x, y, u, v, p, q, col, strength = np.array(lines[start:start+4096], 'f').T
        steps = np.ceil(np.hypot(u-x,v-y)/(.65+.31*np.minimum(p,q))).astype('i')
        count = steps+1
        ids = np.repeat(np.arange(len(x), dtype='i'), count)
        base = np.cumsum(count, dtype='i')-count
        t = ((np.arange(len(ids), dtype='i')-base[ids])/np.maximum(1,steps[ids])).astype('f')
        def along(a, b):
            return a[ids]+(b-a)[ids]*t
        xx, yy = along(x,u), along(y,v)
        r = along(p,q)
        # Variable ink load at dry points. Avoid white noise on bare substrate.
        alpha = strength[ids]*(.94+.12*rng.random(len(t),dtype='f'))
        # Fractional caps use a narrow coverage ramp, supersampled by pressure.
        extent = np.ceil(r*1.13+.05).astype('i')
        for radius in np.unique(extent):
            i = np.flatnonzero(extent==radius)
            j, k = np.mgrid[-radius:radius+1,-radius:radius+1].reshape(2,-1).astype('i')
            batch = max(1, 120000//len(j))
            for first in range(0, len(i), batch):
                ix = i[first:first+batch]
                cx, cy = xx[ix,None], yy[ix,None]
                px, py = np.rint(cx).astype('i')+k, np.rint(cy).astype('i')+j
                dx, dy = px.astype('f')-cx, py.astype('f')-cy
                dist = np.sqrt((dx+.13*dy)**2+1.12*dy**2)
                amount = np.clip(r[ix,None]+.54-dist, 0, 1)*alpha[ix,None]
                a = np.clip(amount*15+.5,0,15).astype('uint8')
                rows, cols = np.nonzero(a)
                idx = (py[rows,cols]%h)*w+(px[rows,cols]%w)
                code = (a[rows,cols]<<4) | col[ids[ix[rows]]].astype('uint8')
                np.maximum.at(flat,idx,code)


# Open strokes in the rectangular movement envelope of a pen. Stroke endpoints
# are independently perturbed and may merge or trail off. No stored characters.
_MOTIONS = (
    ((.03,.29),(.38,.22),(.93,.20),(.88,.31)),
    ((.37,.05),(.45,.16),(.43,.79),(.32,.94)),
    ((.64,.06),(.69,.42),(.75,.94),(.60,.83)),
    ((.77,.12),(.68,.39),(.43,.69),(.06,.89)),
    ((.19,.23),(.38,.47),(.59,.72),(.98,.84)),
    ((.11,.44),(.35,.39),(.9,.33)),
    ((.12,.71),(.44,.65),(.92,.60)),
    ((.18,.8),(.33,.76),(.73,.76),(1.,.70)),
    ((.28,.24),(.48,.19),(.83,.15),(.76,.62),(.68,.75)),
    ((.18,.30),(.20,.52),(.26,.74),(.41,.59)),
    ((.49,.12),(.38,.57),(.42,.79),(.74,.83),(.91,.68)),
    ((.60,.32),(.49,.43),(.84,.42),(.69,.77)),
    ((.08,.12),(.19,.18),(.26,.29)),
    ((.21,.56),(.11,.73),(.02,.80)),
    ((.83,.07),(.75,.17),(.66,.25)),
    ((.75,.57),(.88,.63),(.94,.79)),
    ((.49,.22),(.37,.47),(.56,.49),(.41,.84),(.27,.91)),
    ((.29,.44),(.69,.31),(.81,.37),(.63,.56),(.26,.52),(.31,.36)),
)


class _Pen:
    def __init__(self, kind):
        self.kind = kind
        self.w,self.h,self.ppm,self.density,_ = SHEETS[kind]
        key = 93521+list(SHEETS).index(kind)*707
        self.r = Random(key)
        self.noise = np.random.default_rng(key+111)
        self.layers = [[],[],[],[]]

    def stroke(self, points, radius, pigment, opacity, layer):
        """Piecewise pen path, softened corners, pressure and dry skips."""
        r = self.r
        if len(points)<2:
            return
        # Round the bends with a variable quadratic fillet. Some emphatic
        # marker corners stay square, while quick loops use the full fillet.
        if len(points)>2:
            fillet = r.uniform(.30,.49) if len(points)>6 else r.uniform(.06,.39)
            curve = [points[0]]
            for (x,y),(u,v),(a,b) in zip(points,points[1:],points[2:]):
                dx,dy = (x-u)*fillet,(y-v)*fillet
                ex,ey = (a-u)*fillet,(b-v)*fillet
                if radius>2.6:
                    curve.extend(((u+dx,v+dy),(u+.5625*dx+.0625*ex,v+.5625*dy+.0625*ey),
                                  (u+.25*(dx+ex),v+.25*(dy+ey)),
                                  (u+.0625*dx+.5625*ex,v+.0625*dy+.5625*ey),(u+ex,v+ey)))
                else:
                    curve.extend(((u+dx,v+dy),(u+.25*(dx+ex),v+.25*(dy+ey)),(u+ex,v+ey)))
            points = curve+[points[-1]]
        n = len(points)-1
        p = radius*r.uniform(.54,1.08)
        gaps = r.random()<(.13 if layer<2 else .06)
        for index, ((x,y),(u,v)) in enumerate(zip(points,points[1:])):
            q = radius*r.uniform(.21,.88) if index==n-1 else radius*r.uniform(.78,1.24)
            if gaps and r.random()<.29:
                t = r.uniform(.14,.61)
                self.layers[layer].append((x,y,x+(u-x)*t,y+(v-y)*t,p,p*.54,pigment,opacity))
                x,y = x+(u-x)*(t+.21),y+(v-y)*(t+.21)
                p *= .42
            self.layers[layer].append((x,y,u,v,p,q,pigment,opacity))
            p = q

    def note(self, x, y, size, count, angle, opacity, layer, broad=False, pigment=None):
        """One writer's slant, line drift, spacing, pressure and cadence."""
        r = self.r
        color = r.choice(_PENS[self.kind])
        if broad and self.kind!='rail':
            color = r.choice((0,0,2,3,3,5,8,10,11))
        if pigment is not None:
            color=pigment
        thick = r.uniform(.023,.047) if broad else r.uniform(.015,.035)
        radius = max(.41,size*thick)
        slant = r.uniform(-.29,.16)
        pitch = r.uniform(.72,1.14)
        cursive = r.random()<.145
        if cursive:
            pitch *= .66
        cosine,sine = cos(angle),sin(angle)
        def xy(a,b):
            return x+cosine*a-sine*b, y+sine*a+cosine*b
        cursor = 0.
        tail = None
        phase = r.uniform(-pi,pi)
        # An imperfect line, with a variable rising/falling baseline.
        for j in range(count):
            h = size*r.uniform(.73,1.19)
            w = pitch*h*r.uniform(.75,1.18)
            base = size*(.265+.094*sin(j*.82+phase)+r.uniform(-.087,.083))
            skew = slant+r.uniform(-.13,.13)
            def point(a,b):
                return xy(cursor+w*(a+skew*(b-.54)),base+(b-.36)*h)
            if cursive:
                curl = r.uniform(-.2,.2)
                offsets = [(-.08,.74),(.13,.47),(.34,.19+curl),(.57,.35),
                           (.29,.76),(.06,.66),(.21,.4),(.77,.49+curl),(.53,.84),
                           (.74,.69),(1.08,.56)]
                if r.random()<.32:
                    offsets = [(.02,.72),(.21,.68),(.46,-.18),(.58,.01),
                               (.23,.87),(.74,.48),(.61,.85),(.81,.68),(1.02,.57)]
                elif r.random()<.52:
                    offsets = [(-.11,.61),(.10,.47),(.15,.84),(.45,.32),
                               (.49,.67),(.8,.44),(.76,.71),(1.08,.42)]
                path = [point(a+r.uniform(-.072,.083),b+r.uniform(-.072,.097)) for a,b in offsets]
                if tail and r.random()<.81:
                    path.insert(0,tail)
                self.stroke(path,radius*.91,color,opacity,layer)
                tail = path[-1]
                if r.random()<.32:
                    self.stroke([point(.61,.14),point(.66,.24)],radius,color,opacity,layer)
            else:
                # Unequal clusters of broken stems, bent bars and ticks.
                split = r.random()<.59
                if split:
                    pivot = r.uniform(.23,.47)
                    fields = [(0.,pivot,r.randint(1,3)),(pivot+.024,1.-pivot,r.randint(3,6))]
                else:
                    fields = [(0.,1.,r.randint(4,8))]
                for left,span,total in fields:
                    for no in r.sample(range(len(_MOTIONS)),total):
                        off = r.uniform(-.12,.10)
                        curve = []
                        for a,b in _MOTIONS[no]:
                            curve.append(point(left+(a+r.uniform(-.095,.081))*span,
                                               off+b+r.uniform(-.081,.077)))
                        if tail and r.random()<.09:
                            self.stroke([tail,curve[0]],radius*.52,color,opacity*.73,layer)
                        self.stroke(curve,radius*r.uniform(.69,1.34),color,opacity,layer)
                        tail = curve[-1]
            cursor += w+size*r.uniform(.04,.28)
            if r.random()<.067:
                cursor += size*r.uniform(.17,.61)
        roll = r.random()
        if roll<.12 or (broad and roll<.26):
            sweep = [xy(cursor*(j/10-.035), size*(1.06+.095*sin(phase+j*.64))) for j in range(12)]
            self.stroke(sweep,radius*.64,color,opacity*.92,layer)
        elif roll<.16:
            for i in range(r.randint(1,3)):
                self.stroke([xy(cursor+i*size*.15,.62*size), xy(cursor+i*size*.15,.69*size)],
                            radius*1.27,color,opacity,layer)
        return cursor

    def flourish(self, x, y, size, a, opacity):
        """Tiny marginal ornaments. Never letter outlines or portrait features."""
        r = self.r
        color = r.choice(_PENS[self.kind])
        def point(xi,yi):
            return x+size*(xi*cos(a)-yi*sin(a)), y+size*(xi*sin(a)+yi*cos(a))
        motif = r.randrange(4)
        if motif==0:
            path = [point(.46*sin(j*4*pi/5),.46*cos(j*4*pi/5)) for j in range(6)]
        elif motif==1:
            path = [point(-.9,.3),point(-.15,-.03),point(.81,-.12),point(.54,-.31),
                    point(.81,-.12),point(.54,.08)]
        elif motif==2:
            path = [point(.68*cos(.36*j),.36*sin(.36*j)+.003*j) for j in range(23)]
        else:
            path = [point(j*.14,.22*sin(.98*j)) for j in range(11)]
        self.stroke(path,max(.65,.018*size),color,opacity,3)

    def accents(self):
        """Twelve freely invented broad strokes and figures, in separate cells."""
        r=self.r
        for n,color in enumerate((3,5,0,5,2,0,4,7,12,15,15,2)):
            x,y=(n%3)*1024,(n//3)*512
            def stroke(points,radius,pigment=color):
                self.stroke([(x+a*1024,y+b*512)for a,b in points],radius,pigment,.971,3)
            if n==6:
                # An open curl and a row of upright looped strokes.
                pts=[]
                for j in range(87):
                    rad=.025+j*.00373
                    pts.append((.167+.342*rad*cos(j*.159),.464+rad*sin(j*.159)))
                stroke(pts+[(.218,.768),(.554,.809),(.871,.672)],7,3)
                for i in range(3):
                    u=.541+i*.123
                    stroke([(u,.76),(u-.018,.235),(u+.088,.278),(u+.094,.691),
                            (u+.05,.491),(u-.022,.49)],12)
                    stroke([(u-.01,.74),(u+.094,.716)],6,0)
            elif n==9:
                # Low-contrast chalk clusters on the central high window.
                for j in range(4):
                    self.note(x+112+r.uniform(-37,172),y+54+j*104,r.uniform(68,88),
                              5+j%3,-.038,.885,3,True,15)
            elif n==10:
                for k,col in enumerate((3,9)):
                    self.note(x+104+k*64,y+84+195*k,167.,4,.03,.862,3,True,col)
            elif n==7:
                # Pen loops, spots and a broken underline.
                for k in range(3):
                    points=[(.222+k*.256+.128*cos(.197*j),.404+k*.1+.287*sin(.197*j))for j in range(33)]
                    stroke(points,6)
                    stroke([(.171+k*.256,.39+k*.1),(.189+k*.256,.35+k*.1)],11,0)
                stroke([(.139,.739),(.359,.861),(.671,.748),(.782,.836)],6,3)
            else:
                self.note(x+83,y+127,r.uniform(228,268),3,r.uniform(-.063,.039),.976,3,True,color)
                if n%3==0:
                    stroke([(.186,.776),(.486,.707),(.846,.791),(.936,.825)],8)
                for _ in range(4):
                    u,v=r.uniform(.113,.839),r.uniform(.10,.789)
                    stroke([(u,v),(u+.016,v+.064),(u+.088,v-.021)],r.uniform(2.3,5.4))
                if n in (0,3,11):
                    stroke([(.317,.097),(.239,.58),(.698,.417),(.523,.825),(.787,.57)],13)
    def sheet(self):
        r = self.r
        if self.kind=='accent':
            self.accents()
        elif self.kind=='rail':
            # Periodic rows of metallic pen on narrow steel and timber strips.
            for row in range(5):
                x = r.uniform(-80,0)
                while x<self.w:
                    size = self.ppm*r.uniform(.012,.021)
                    y = self.h*(row+.5)/5-size*.41
                    x += self.note(x,y,size,r.randint(4,14),r.uniform(-.025,.025),
                                   r.uniform(.64,.99),1+row%2)
                    x += r.uniform(.7,2.9)*size
        else:
            area = self.w*self.h/self.ppm**2
            worn = {'panel':1.,'tile':.976,'floor':.99,'window':.965}[self.kind]
            # Density in notes/m². Most are small; the larger signatures are
            # sparse. Faint traces and the bolder marks cross over older ink.
            for layer, (density,lo,hi,low,high) in enumerate((
                    (47,.013,.025,.18,.46),(52,.019,.035,.45,.88),
                    (17,.030,.057,.51,.94),(1.4,.067,.128,.78,.99))):
                for _ in range(round(density*area*self.density)):
                    size = r.uniform(lo,hi)*self.ppm
                    x,y = r.random()*self.w,r.random()*self.h
                    if self.kind=='floor':
                        angle = r.uniform(-pi,pi)
                        size *= 1.16
                    elif r.random()<.054:
                        angle = r.choice((-1.,1.))*pi/2+r.uniform(-.039,.039)
                    else:
                        angle = r.uniform(-.206,.144) if layer>1 else r.uniform(-.105,.098)
                    if self.kind=='window' and layer==3:
                        size *= 1.286
                    op = min(.99,r.uniform(low,high)*worn)
                    count = r.randint(2,5) if layer==3 else r.randint(3,13)
                    self.note(x,y,size,count,angle,op,layer,layer==3)
            for _ in range(round(area*self.density*7)):
                self.flourish(self.w*r.random(),self.h*r.random(),
                              r.uniform(.018,.088)*self.ppm,r.uniform(-1,1),r.uniform(.28,.81)*worn)
        if self.kind=='window':
            # A broad, broken flourish along the lower panes.
            for f in range(2):
                x0,y0 = self.w*(.26+.48*f),self.h*(.16+.58*f)
                span = self.ppm*r.uniform(.127,.193)
                for offset in (0.,.72,1.64):
                    path = [(x0+span*(offset+u),y0+span*v)
                            for u,v in ((-.12,.3),(.16,.18),(.8,.30),(.48,.05),(.19,.88),
                                        (.71,.39),(.49,.24),(.72,.94),(.98,.81))]
                    self.stroke(path,span*.022,(3,5)[f],.78,3)
        lut = _over()
        sheet = np.zeros((self.h,self.w),'uint8')
        for lines in self.layers:
            if not lines:
                continue
            new = np.zeros_like(sheet)
            _paint(new,lines,self.noise)
            for y in range(0,self.h,192):
                part = slice(y,y+192)
                sheet[part] = lut[new[part],sheet[part]]
            lines.clear()
        # Local abrasion and wiped-away zones matter most on the floor.
        if self.kind in ('floor','window','tile','panel'):
            amount = {'floor':.91,'tile':.437,'window':.277,'panel':.286}[self.kind]
            noise = self.noise
            for step,depth in ((19,.63),(5,.36)):
                # Bilinear patches soften rubbed ink at two scales.
                grid = noise.random((2+self.h//step,2+self.w//step),dtype='f')
                y_weight = np.arange(step,dtype='f')[:,None]/step
                x_weight = np.arange(self.w,dtype='f')%step/step
                ix = np.arange(self.w)//step
                rows = grid[:,ix]*(1.-x_weight)+grid[:,ix+1]*x_weight
                for y in range(0,self.h,step):
                    seg = sheet[y:y+step]
                    wy = y_weight[:len(seg)]
                    fade = (1.-wy)*rows[y//step]+wy*rows[y//step+1]
                    a = (seg>>4)*(1.08-amount*depth*fade)
                    a = np.minimum(15,a+.5).astype('uint8')
                    seg[:] = np.where(a, (a<<4)|(seg&15), 0)
        return sheet


def _material(kind):
    width,height,_,_,title = SHEETS[kind]
    name = PREFIX+title
    require(name not in d.images and name not in d.materials,'Duplicate ink '+name)
    payload = _png(_Pen(kind).sheet())
    im = d.images.new(name,width=width,height=height,alpha=True,float_buffer=False)
    im.filepath_raw = '//summit-'+kind+'.png'
    im.source = 'FILE'
    im.pack(data=payload,data_len=len(payload))
    im.alpha_mode = 'STRAIGHT'
    im.colorspace_settings.name = 'sRGB'
    require(im.packed_file and im.packed_file.size==len(payload)
            and tuple(im.size)==(width,height),'Ink map not packed '+kind)

    mat = d.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    mat.diffuse_color = (.19,.21,.22,.065)
    mat.surface_render_method = 'DITHERED'
    mat.use_transparency_overlap = True
    mat.use_backface_culling = True
    nodes,link = mat.node_tree.nodes,mat.node_tree.links.new
    bs = next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value = .51 if kind!='floor' else .74
    bs.inputs['Specular IOR Level'].default_value = .25
    def node(t,x,y):
        n = nodes.new('ShaderNode'+t)
        n.location=(bs.location.x+x,bs.location.y+y)
        return n
    uv = node('UVMap',-1050,300)
    uv.uv_map = 'Ink'
    tex = node('TexImage',-800,300)
    tex.image,tex.interpolation,tex.extension = im,'Linear','REPEAT'
    link(uv.outputs[0],tex.inputs[0])
    link(tex.outputs['Color'],bs.inputs['Base Color'])
    # The second UV set keeps a fine blank margin regardless of the random
    # atlas offset. The material remains front-facing even for Cycles rays.
    edge = node('UVMap',-1220,-160)
    edge.uv_map = 'Edge'
    sine = node('VectorMath',-1020,-160)
    sine.operation = 'SINE'
    link(edge.outputs[0],sine.inputs[0])
    sep = node('SeparateXYZ',-815,-160)
    link(sine.outputs[0],sep.inputs[0])
    fade = node('Math',-615,-160)
    fade.operation,fade.use_clamp = 'MULTIPLY',True
    fade.inputs[1].default_value = 32
    minimum = node('Math',-620,-345)
    minimum.operation = 'MINIMUM'
    link(sep.outputs[0],minimum.inputs[0])
    link(sep.outputs[1],minimum.inputs[1])
    link(minimum.outputs[0],fade.inputs[0])
    cut = node('Math',-412,-200)
    cut.operation = 'MULTIPLY'
    link(fade.outputs[0],cut.inputs[0])
    link(tex.outputs['Alpha'],cut.inputs[1])
    geo = node('NewGeometry',-409,-420)
    mask = node('Math',-210,-208)
    mask.operation,mask.use_clamp = 'SUBTRACT',True
    link(cut.outputs[0],mask.inputs[0])
    link(geo.outputs['Backfacing'],mask.inputs[1])
    if kind in ('window','panel','rail'):
        # A little extra pigment keeps fine pen tips present at grazing angles.
        density=node('Math',-52,-282)
        density.operation,density.use_clamp='MULTIPLY',True
        link(mask.outputs[0],density.inputs[0])
        density.inputs[1].default_value={'window':1.038,'panel':1.067,'rail':.871}[kind]
        if kind=='window':
            coverage=node('Attribute',-292,-551)
            coverage.attribute_name='pen_opacity'
            alpha=node('Math',-52,-501)
            alpha.operation='MULTIPLY'
            link(coverage.outputs['Fac'],alpha.inputs[0])
            link(density.outputs[0],alpha.inputs[1])
            link(alpha.outputs[0],bs.inputs['Alpha'])
        else:
            link(density.outputs[0],bs.inputs['Alpha'])
    else:
        link(mask.outputs[0],bs.inputs['Alpha'])
    return mat,len(payload)


class Writer:
    """Collect all patches, then emit one shared mesh per surface family.

    origin is the bottom-left corner including any stand-off from the surface.
    u and v are right and up unit vectors, so u cross v faces the visitor.
    A small positive stand-off (typically one millimetre) avoids z-fighting.
    """
    def __init__(self, st):
        self.st = copy(st)
        self.st.key,self.st.groups = PREFIX,{}
        self.patches = {kind:[] for kind in SHEETS}
        self.done = False

    def patch(self, origin, u, v, width, height, kind='panel', seed=0, *, rise=0., opacity=1.):
        require(not self.done and kind in SHEETS,'Invalid pen patch '+str(kind))
        o,a,b = Vector(origin),Vector(u),Vector(v)
        require(min(width,height)>0 and abs(a.length-1)<.005 and abs(b.length-1)<.005
                and abs(a.dot(b))<.01,'Non-orthonormal pen axes')
        a,b = a.normalized()*width+b.normalized()*rise,b.normalized()*height
        corners = tuple(tuple(c) for c in (o,o+a,o+a+b,o+b))
        w,h,ppm,_,_ = SHEETS[kind]
        # Different windows on a periodic sheet, preserving metric pen size.
        r = Random(str(kind)+'/'+str(seed)+'/'+str(len(self.patches[kind])))
        scale = r.uniform(.91,1.09)*ppm
        x,y = r.random(),r.random()
        if kind=='rail':
            # Preserve aspect and centre a single line on this strip.
            scale = min(max(.151*h/height,scale),.193*h/height)
            y = 1.-(.10+.2*r.randrange(5))-.5*height*scale/h
        dx,dy = width*scale/w,height*scale/h
        if kind in ('window','panel','tile') and r.random()<.48:
            dx=-dx
        if kind=='floor' and r.random()<.5:
            dx,dy = -dx,-dy
        if kind=='accent':
            # Top row first, with four pixels of atlas padding.
            x,y=((seed%3)*1024+4)/w,1.-((seed//3+1)*512-4)/h
            dx,dy=1016/w,504/h
        uv = ((x,y),(x+dx,y),(x+dx,y+dy),(x,y+dy))
        require(0.<=opacity<=1. and (kind=='window' or opacity==1.),'Pen opacity')
        self.patches[kind].append((corners,uv,opacity))

    def finish(self):
        require(not self.done,'Pen layers already built')
        self.done = True
        report = dict(patches=0,packed_bytes=0,objects=[])
        for kind,patches in self.patches.items():
            if not patches:
                continue
            mat,size = _material(kind)
            g = Shape()
            for corners,_,_ in patches:
                g.solid(corners,[(0,1,2,3)],mat)
            ob = self.st.add(GROUP,SHEETS[kind][4],g,
                             note='笔迹由随机笔势生成，只按实拍估计疏密、色调和笔画大小。整组可隐藏。')
            ob.visible_shadow = False
            ob['覆盖片数'] = len(patches)
            ob['图集字节'] = size
            mesh = ob.data
            if kind=='window':
                attr=mesh.attributes.new('pen_opacity','FLOAT','FACE')
                attr.data.foreach_set('value',np.array([p[2] for p in patches],dtype='f'))
            mesh.uv_layers.new(name='Ink')
            edge = mesh.uv_layers.new(name='Edge')
            ink = mesh.uv_layers['Ink']
            require(len(mesh.loops)==len(patches)*4,'Pen topology')
            values = np.array([p[1] for p in patches],dtype='f').ravel()
            ink.data.foreach_set('uv',values)
            edge.data.foreach_set('uv',np.tile(np.array([0,0,pi,0,pi,pi,0,pi],'f'),len(patches)))
            mesh.uv_layers.active_index = 0
            ink.active_render = True
            mesh.update()
            report['patches'] += len(patches)
            report['packed_bytes'] += size
            report['objects'].append(ob.name)
        return report
