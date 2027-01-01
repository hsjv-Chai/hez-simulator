# SPDX-License-Identifier: GPL-3.0-or-later
"""Teaching II, room 401, east stairs and roof exit. Independent study 57.

V28 110–229 s, V30 0–4.6 s and V31 0–31 s. East is +X. The two ends of
the court roof in V28 project much closer to the north tower than the
south one. This is a proposed alignment only. In particular, the existing
floor levels, oculus and stair enclosure are incompatible. Keep both
buildings, their windows and all circulation in scene 31 untouched.
"""
from math import ceil, cos, hypot, pi, sin, tau
from random import Random

from mathutils import Matrix, Vector

from kit import Shape, activate, d, scene
from survey_parts import Study, ball, beam, check_views, colour, cuboid, grain, require, tree


KEY = '57·教学Ⅱ·'
TITLE = '57  教学Ⅱ · 401 旁东梯与屋面出口'
NOTE = ('四层东端实拍。门楣确读教学Ⅱ 401。窗外球场脊线两端与隔院转角支持希文楼方向，'
        '楼名和整校落位仍待核实。未接入总图。墙砖按约20×30厘米换算，各级与窗洞独立拟合。')
G = .300
R = .160
COUNT = 12
RUN = G*(COUNT-1)
MID = R*COUNT
TOP = 2.*MID
BAY = 5.015
SW = 1.712
WEST = -1.895
BACK = -2.370
FRONT = -4.074
END = -12.15
GATE = -5.212
CEILING = 7.895
ORIGIN = (34.928794-BAY,116.473345,14.394-MID)
BASIS = Matrix.Translation(ORIGIN)


def paint(label,rgb,rough=.58,metal=0.,alpha=1.,glow=0.):
    return colour(KEY+label,rgb,rough,metal,alpha,glow)


def glaze(label,rgb,alpha=.145):
    m = paint(label,rgb,.137,.03,alpha)
    node = next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    node.inputs['Transmission Weight'].default_value = .83
    node.inputs['IOR'].default_value = 1.485
    node.inputs['Base Color'].default_value = (.826,.933,.922,1.)
    return m


def terrazzo(name,tint,speck,fleck,rough):
    """White aggregate, sparse darker chips and pinholes on cut and polished stone."""
    mat = paint(name,tint,rough)
    t = mat.node_tree
    bs = next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    def node(kind,x,y):
        n = t.nodes.new('ShaderNode'+kind)
        n.location = x,y
        return n
    p = node('TexCoord',-1110,210).outputs['Object']
    def noise(freq,depth,y):
        n = node('TexNoise',-874,y)
        t.links.new(p,n.inputs['Vector'])
        n.inputs['Scale'].default_value = freq
        n.inputs['Detail'].default_value = depth
        n.inputs['Roughness'].default_value = .61
        return n.outputs['Fac']
    def ramp(src,knots,x,y):
        n = node('ValToRGB',x,y)
        t.links.new(src,n.inputs[0])
        e = n.color_ramp.elements
        e[0].position,e[0].color = knots[0][0],(*knots[0][1],1.)
        e[1].position,e[1].color = knots[-1][0],(*knots[-1][1],1.)
        for u,k in knots[1:-1]:
            e.new(u).color = (*k,1.)
        return n.outputs[0]
    # Spatial cells are sectioned by the horizontal and vertical cuts.
    # Minkowski distance gives a mixture of small faceted flecks and longer chips.
    cells = node('TexVoronoi',-852,725)
    cells.voronoi_dimensions = '3D'
    cells.feature = 'F1'
    cells.distance = 'MINKOWSKI'
    cells.inputs['Exponent'].default_value = 1.703
    cells.inputs['Scale'].default_value = 94.7
    cells.inputs['Randomness'].default_value = 1.
    flakes = node('TexNoise',-1510,751)
    t.links.new(p,flakes.inputs['Vector'])
    flakes.inputs['Scale'].default_value = 162.
    flakes.inputs['Detail'].default_value = 1.72
    stretch = node('VectorMath',-1252,706)
    stretch.operation = 'SCALE'
    stretch.inputs['Scale'].default_value = .00325
    t.links.new(flakes.outputs['Color'],stretch.inputs[0])
    grain_pos = node('VectorMath',-1021,717)
    grain_pos.operation = 'ADD'
    t.links.new(p,grain_pos.inputs[0])
    t.links.new(stretch.outputs[0],grain_pos.inputs[1])
    t.links.new(grain_pos.outputs[0],cells.inputs['Vector'])
    chip = cells.outputs['Distance']
    dust = noise(336.,2.,165)
    hue = ramp(chip,[(.143,speck),(.28,speck),(.312,tint),(.986,tint),(.999,fleck)],-555,599)
    fine = ramp(dust,[(.225,(.241,)*3),(.423,(.911,)*3),(.574,(1.053,)*3),(.707,(1.81,)*3)],-555,173)
    m = node('MixRGB',-243,497)
    m.blend_type = 'MULTIPLY'
    m.inputs[0].default_value = .85
    t.links.new(hue,m.inputs[1])
    t.links.new(fine,m.inputs[2])
    t.links.new(m.outputs[0],bs.inputs['Base Color'])
    b = node('Bump',-232,146)
    t.links.new(dust,b.inputs['Height'])
    b.inputs['Strength'].default_value = .198
    b.inputs['Distance'].default_value = .00031
    t.links.new(b.outputs[0],bs.inputs['Normal'])
    return mat


class Palette:
    def __init__(self):
        self.stone = terrazzo('米黄水磨石',(.502,.355,.220),(.866,.817,.713),(.207,.138,.095),.315)
        self.salt = terrazzo('芝麻灰石带',(.096,.092,.098),(.264,.253,.249),(.021,.019,.023),.348)
        self.black = terrazzo('磨光黑石',(.025,.024,.029),(.065,.056,.056),(.009,.008,.009),.247)
        self.base = paint('楼板灰',(.339,.333,.322),.75)
        self.grout = paint('砖缝',(.368,.353,.322),.64)
        self.seam = paint('拼缝',(.111,.083,.061),.73)
        self.plaster = paint('白灰',(.723,.703,.666),.83)
        self.tile = paint('白釉',(.717,.697,.671),.196)
        self.enamel = paint('米白框',(.679,.677,.642),.283,.13)
        self.bar = paint('灰漆栏杆',(.268,.246,.221),.448,.36)
        self.iron = paint('深色铁件',(.048,.032,.027),.416,.518)
        self.latch = paint('旧铜',(.314,.213,.127),.422,.62)
        self.steel = paint('不锈钢',(.458,.441,.428),.312,.69)
        self.rail = paint('深栗木',(.147,.047,.026),.242,.06)
        self.strip = paint('磨损铜嵌条',(.393,.271,.17),.328,.599)
        self.dark = paint('胶条',(.015,.012,.013),.443)
        self.green = paint('青绿框',(.013,.064,.065),.286,.42)
        self.gate = paint('棕漆折栅',(.097,.047,.034),.358,.40)
        self.wood = paint('深色门套',(.081,.026,.014),.368)
        self.leaf = paint('木门',(.201,.067,.028),.356)
        self.slat = paint('木色格栅',(.473,.272,.129),.492)
        self.gold = paint('圆牌旧金',(.608,.354,.145),.431,.46)
        self.text = paint('白字',(.879,.865,.825),.422)
        self.ink = paint('墨字',(.040,.032,.029),.531)
        self.board = paint('门牌绿',(.013,.221,.117),.43)
        self.blue = paint('监控区蓝',(.029,.133,.231),.397)
        self.red = paint('消防红',(.458,.022,.023),.458,.16)
        self.redink = paint('消防箱字',(.552,.026,.024),.376)
        self.lit = paint('疏散灯',(.011,.61,.071),.31,glow=1.86)
        self.bulb = paint('乳白灯罩',(.802,.794,.744),.43,glow=.15)
        self.window = glaze('转角清玻',(.128,.294,.325),.137)
        self.smoke = glaze('深色玻璃',(.146,.176,.206),.401)
        self.acrylic = glaze('透明亚克力',(.617,.601,.533),.261)
        self.brick = [paint('陶砖'+str(j),rgb,.72) for j,rgb in enumerate(
            ((.481,.183,.087),(.509,.185,.095),(.503,.199,.111),(.548,.216,.129),(.463,.154,.067)))]
        self.mortar = paint('砂浆灰',(.252,.157,.112),.704)
        for mat in (self.rail,self.leaf,self.slat):
            grain(mat,9.7,.000275,.25,(.792,6.5,7.2) if mat!=self.leaf else (8.,8.,.736))
        for mat in self.brick:
            grain(mat,53.,.00057,.24)
        grain(self.plaster,211.,.00027,.070)
        grain(self.gate,25.,.00024,.15)
        grain(self.strip,137.,.00009,.24,(8.,1.,1.))
        grain(self.steel,82.,.00010,.175,(3.,2.,4.))


class Wall:
    """u runs right on the visible face. d increases out of the wall."""
    def __init__(self,xy,normal):
        self.xy = Vector((*xy,0))
        self.n = Vector((*normal,0))
        self.t = Vector((-normal[1],normal[0],0))

    def at(self,u,z,depth=0.):
        return self.xy+u*self.t+depth*self.n+Vector((0,0,z))

    def box(self,g,a,b,z,h,lo,hi,mat):
        require(b>a and h>z and hi>lo,'Reversed wall trim')
        c = self.at((a+b)/2,(z+h)/2,(lo+hi)/2)
        w = abs(self.t.x)*(b-a)+abs(self.n.x)*(hi-lo)
        t = abs(self.t.y)*(b-a)+abs(self.n.y)*(hi-lo)
        g.box(*c,w,t,h-z,mat)

    def relief(self,g,path,lo,hi,mat):
        if sum(u*v-x*z for (u,z),(x,v) in zip(path,path[1:]+path[:1]))<0:
            path = path[::-1]
        g.shell([tuple(self.at(u,z,lo)) for u,z in path],
                [tuple(self.at(u,z,hi)) for u,z in path],mat)

    def disc(self,g,u,z,r,lo,hi,mat,n=16):
        g.rod(self.at(u,z,lo),self.at(u,z,hi),r,mat,n)


def bond(g,m,w,a,b,z,h,pitch=.205,row=.056,depth=.012):
    w.box(g,a,b,z,h,-.039,-.007,m.mortar)
    rng = Random(78+round(a*170)+round(z*20))
    n = max(1,round((h-z)/row))
    for j in range(n):
        q = a-pitch*.5*(j%2)
        while q<b-.009:
            l,r=max(q,a),min(q+pitch,b)
            if r-l>.008:
                w.box(g,l+.0025,r-.0025,z+j*(h-z)/n+.002,z+(j+1)*(h-z)/n-.002,
                      -depth,rng.uniform(-.00063,.0006),rng.choice(m.brick))
            q += pitch


# Hand-drawn line paths in a 10 by 10 grid. No installed font or image planes.
SIGNS = {
    '校':'1333 2129 2416 2435 6172 4393 5445 8495 557799 857749',
    '内':'1913939989 515437 5487',
    '监':'1114 3134 6143 5292 6374 29268689 4649 6669 1999',
    '控':'1333 212919 1635 6172 44429294 6445 7485 4696 6966 3999',
    '区':'91111999 3387 8337',
    '教':'1333 2124 0444 423415 1546272919 1746 6145 5393 835748 5589',
    '学':'1122 4143 8163 15139395 2575565949 1787',
    'Ⅱ':'2171 2979 3139 6169',
    '0':'317182887939282231',
    '1':'234149 2989',
    '4':'611787 6169',
    '9':'8475352422317182886939',
    '安':'4152 14129294 533689 1595 755719',
    '全':'145194 3474 5459 2686 1999',
    '出':'12149492 5159 16199996',
    '口':'1119999111',
    '消':'1122 1425 1826 4152 8172 6164 4944848979 4686 4787',
    '火':'1325 51563719 9355 5599',
    '栓':'1333 2129 2416 2335 456194 5474 6469 4686 3999',
    '箱':'2113 1242 2233 6153 5292 7283 1545 3439 3518 3547 5459898454 5686 5787',
    '灭':'1191 51563719 1325 8255 5499',
    '器':'1113434111 6163939161 1595 514619 5597 7374 1719494717 6769999767',
    '警':'1131 2132 4142 13224344 516273 6292 827454 6294 4555 1595 2686 2777 2829797828',
    '高':'4152 1292 2324747323 1916969989 3738787737',
    '一':'1595',
    '班':'1131 2128 1535 1837 4254 515649 6191 7479 6595 5999',
    '6':'7131222839798885753526',
    '(':'61434769',
    ')':'41636749',
    'E':'81111989 1565',
    'X':'1189 8119',
    'I':'2171 5159 2979',
    'T':'1191 5159',
}


def lettering(g,w,text,x,z,width,height,front,mat,weight=.085):
    advance = width/len(text)
    for j,ch in enumerate(text):
        if ch==' ':
            continue
        x0 = x-width/2+advance*j
        for k,stroke in enumerate(SIGNS[ch].split()):
            points = [(x0+advance*(.055+.089*int(u)),z+height*(.5-.1*int(v)))
                      for u,v in zip(stroke[::2],stroke[1::2])]
            for i,((a,b),(c,e)) in enumerate(zip(points,points[1:])):
                dx,dy = c-a,e-b
                if abs(dx)+abs(dy)<1e-7:
                    continue
                t = min(height,advance)*weight*.5/hypot(dx,dy)
                u,v = t*dx,t*dy
                corners = [(a-v-u,b+u-v),(a+v-u,b-u-v),(c+u+v,e+v-u),(c+u-v,e+v+u)]
                w.relief(g,corners,front-.00017,front+.00045+.000009*(k+i),mat)


def exit_lamp(g,m,w,u,z,s=1.,direction=0):
    def plate(a,b,lo,hi,depth,mat):
        w.box(g,u+s*a,u+s*b,z+s*lo,z+s*hi,-.002,depth,mat)
    plate(-.244,.244,-.104,.104,.014,m.steel)
    plate(-.208,.208,-.072,.072,.016,m.dark)
    for x in (-.226,.226):
        w.disc(g,u+s*x,z,.0036,.014,.015,m.latch,8)
    if not direction:
        lettering(g,w,'安全出口',u,z+.021*s,.363*s,.073*s,.016,m.lit,.117)
        lettering(g,w,'EXIT',u,z-.039*s,.228*s,.034*s,.016,m.lit,.15)
        return
    lettering(g,w,'安全出口',u-.13*s,z+.016*s,.122*s,.044*s,.016,m.lit,.119)
    lettering(g,w,'EXIT',u-.13*s,z-.031*s,.104*s,.025*s,.016,m.lit,.139)
    icon = [(.006,-.064),(.006,.062),(-.055,.062),(-.055,-.055)]
    for a,b in zip(icon,icon[1:]):
        g.rod(w.at(u+s*a[0],z+s*a[1],.016),w.at(u+s*b[0],z+s*b[1],.016),.0045*s,m.lit,6)
    w.disc(g,u-.016*s,z+.032*s,.011*s,.016,.0175,m.lit)
    for a,b in [((-.016,.018),(-.033,-.018)),((-.033,-.018),(-.05,-.055)),
                ((-.033,-.018),(.02,-.052)),((-.016,.012),(.021,-.007))]:
        g.rod(w.at(u+s*a[0],z+s*a[1],.016),w.at(u+s*b[0],z+s*b[1],.016),.005*s,m.lit,6)
    path = [(.061,-.008),(.134,-.008),(.104,-.038),(.118,-.051),(.17,0),
            (.118,.051),(.104,.038),(.134,.008),(.061,.008)]
    w.relief(g,[(u+s*(.116+(q-.116)*direction),z+s*t) for q,t in path],.016,.017,m.lit)


def badge(g,m,w,center,z):
    """Amber insert under a clear disc, four slotted stand-offs, worn black serifs."""
    start = len(g.verts)
    w.disc(g,center,z,.129,.001,.009,m.latch,64)
    w.disc(g,center,z,.121,.009,.012,m.gold,64)
    w.disc(g,center,z,.138,.013,.017,m.acrylic,64)
    for j in range(4):
        a = pi*.25+j*pi*.5
        u,v = center+.128*cos(a),z+.128*sin(a)
        w.disc(g,u,v,.006,-.002,.021,m.steel,12)
        w.box(g,u-.0035,u+.0035,v-.0008,v+.0008,.021,.0215,m.dark)
    for j in range(64):
        a = j*tau/64
        rim = [(center+r*cos(t),z+r*sin(t)) for t,r in
               ((a,.114),(a,.117),(a+tau/64,.117),(a+tau/64,.114))]
        w.relief(g,rim,.012,.0125,m.ink)
    for k,p in enumerate([[(-.025,.049),(-.013,.049),(-.013,-.05),(-.031,-.05),(-.031,.036)],
              [(-.074,-.012),(-.026,.048),(-.02,.042),(-.062,-.012),(-.004,-.012),
               (-.004,-.022),(-.074,-.022)],
              [(.011,.048),(.074,.048),(.075,.026),(.069,.026),(.062,.04),(.038,.04),
               (.038,.005),(.055,.005),(.059,.015),(.064,.015),(.064,-.014),
               (.059,-.014),(.055,-.003),(.038,-.003),(.038,-.041),(.051,-.044),
               (.051,-.049),(.01,-.049),(.01,-.044),(.019,-.042),(.019,.041),(.011,.043)]]):
        w.relief(g,[(center+a,z+b) for a,b in p],.017,.0182+k*.00004,m.ink)
    rng = Random(13)
    for j in range(52):
        a,r = rng.random()*tau,rng.uniform(.106,.121)
        w.disc(g,center+r*cos(a),z+r*sin(a),rng.uniform(.0007,.0038),.016,.01763,
               m.latch if j%3 else m.grout,6)

    for i in range(start,len(g.verts)):
        x,u,t = g.verts[i]
        g.verts[i] = x,center+.884*(u-center),z+.884*(t-z)

def face_strip(g,m,x,s,y0,y1,z):
    """Brass ribs interrupted by three inlaid pairs of interlocking lozenges."""
    def block(a,b,l,r,bottom,top,mat):
        g.box(x+s*(a+b)/2,(l+r)/2,z+(bottom+top)/2,b-a,r-l,top-bottom,mat)
    block(-.014,.045,y0,y1,-.031,.0003,m.iron)
    centers = [(y0+y1)/2+(y1-y0)*i/4 for i in (-1,0,1)]
    for a,b in zip([y0]+[q+.060 for q in centers],[q-.060 for q in centers]+[y1]):
        for j in range(4):
            t = -.013+j*.0155
            block(t,t+.0095,a,b,.0003,.00158,m.strip)
    for a in centers:
        for j in (-1,1):
            u = a+.016*j
            def ring(depth,dx,dy):
                return [(x+s*.016+q0,u+q1,z+depth) for q0,q1 in
                        ((dx,0.),(0.,dy),(-dx,0.),(0.,-dy))]
            pts = []
            for h in (.00029,.00217+.00014*j):
                pts.extend(ring(h,.0227,.0369))
                pts.extend(ring(h,.0164,.0264))
            faces = []
            for v in range(4):
                e = (v+1)%4
                faces.extend(((v,e,e+8,v+8),(v+4,v+12,e+12,e+4),
                              (v,v+4,e+4,e),(v+8,e+8,e+12,v+12)))
            g.solid(pts,faces,m.strip)
        g.rod((x+s*.016,a,z+.0003),(x+s*.016,a,z+.0032),.00435,m.steel,8)
        block(.013,.019,a-.0007,a+.0007,.0032,.00349,m.iron)


def step(g,trim,m,x,s,lo,hi,z,going=G,rise=R,plain=False):
    """A tread has a projecting nose, a darker return and two cut end stones."""
    side = .172 if not plain else .292
    for a,b,mat in ((lo,lo+side,m.salt),(lo+side,hi-side,m.stone),(hi-side,hi,m.salt)):
        def block(q,r,bottom,top,mx):
            g.box(x+s*(q+r)/2,(a+b)/2,(bottom+top)/2,r-q,b-a,top-bottom,mx)
        block(0.,.019,z-rise,z-.030,mat)
        start = -.014 if mat==m.salt or plain else .045
        block(start,going,z-.030,z,mat)
        if plain:
            block(-.014,-.009,z-.028,z-.025,m.steel)
    if not plain:
        face_strip(trim,m,x,s,lo+side,hi-side,z)


def handrail(g,m,p,q,width=.107):
    """Profile of the polished wood moulding, from the narrow shoe up to the crown."""
    path = [(-.398,-.119),(.398,-.119),(.398,-.085),(.482,-.085),(.50,-.079),
            (.50,-.050),(.467,-.042),(.392,-.038),(.358,-.033),(.315,-.012),
            (.262,-.004),(.190,0.),(-.190,0.),(-.262,-.004),(-.315,-.012),
            (-.358,-.033),(-.392,-.038),(-.467,-.042),(-.50,-.050),
            (-.50,-.079),(-.482,-.085),(-.398,-.085)]
    h = Vector((q[0]-p[0],q[1]-p[1],0)).normalized()
    across = Vector((-h.y,h.x,0))
    def profile(loc):
        return [tuple(Vector(loc)+width*u*across+Vector((0,0,v))) for u,v in path]
    g.shell(profile(p),profile(q),m.rail,(3,5,6,8,9,10,12,13,14,16,17,19))
    a,b = Vector(p),Vector(q)
    beam(g,a-Vector((0,0,.124)),b-Vector((0,0,.124)),.055,.011,m.bar,across)


def picket(g,m,x,y,b,t,heavy=False):
    r = .014 if heavy else .010
    g.box(x,y,(b+t)/2,2*r,2*r,t-b,m.iron if heavy else m.bar)
    g.rod((x,y,b-.002),(x,y,b+.011),r*2.35,m.steel,12)
    g.rod((x,y,b+.0108),(x,y,b+.0201),r*1.75,m.bar,12,r2=r*1.32)


def flight(st,m,label,z,s,north):
    g,trim,iron,cap = (Shape() for _ in range(4))
    lo,hi = (.063,SW) if north else (-SW,-.063)
    x = 0. if s>0 else RUN
    y = .115 if north else -.115
    side = Wall((0,lo),(0,-1))
    core = [(x+s*.019,z-.24)]
    for i in range(COUNT):
        xx = x+i*s*G
        zz = z+(i+1)*R
        if i<COUNT-1:
            core.extend(((xx+s*.019,zz-.030),(xx+s*(G+.019),zz-.030)))
        else:
            core.extend(((xx+s*.019,zz-.030),(xx+s*.062,zz-.030),(xx+s*.062,zz-.284)))
        step(g,trim,m,xx,s,lo,hi,zz,going=G if i<COUNT-1 else .062)
    side.relief(g,core,-(hi-lo),0.,m.base)
    edge = lo if north else hi
    outer = edge-.003 if north else edge+.003
    for i in range(COUNT-1):
        xx,zz = x+i*s*G,z+(i+1)*R
        l,r = sorted((xx,xx+s*G))
        cuboid(g,l,min(edge,outer),zz-R-.043,r,max(edge,outer),zz-.002,m.salt)
    p,q = (x,y,z+1.075),(x+s*RUN,y,z+MID+.915)
    handrail(cap,m,p,q)
    dz = (q[2]-p[2])/RUN
    for i in range(COUNT-1):
        for k in (.061,.211):
            d0 = i*G+k
            picket(iron,m,x+s*d0,y,z+(i+1)*R,p[2]+d0*dz-.116)
    for ht in (.247,.459,.672):
        beam(iron,(p[0],y, p[2]-ht),(q[0],y,q[2]-ht),.013,.012,m.bar)
    st.add('梯级与楼板',label+'·石阶',g)
    st.add('梯级与楼板',label+'·双菱防滑条',trim)
    st.add('木扶手与铁栏',label+'·立杆',iron)
    st.add('木扶手与铁栏',label+'·木扶手',cap)


def return_rail(g,m,x,a,b,z,s):
    """Pair of mitred half turns linked over the stair well."""
    end = x+s*.208
    h = z+.996
    for i,y in enumerate((a,b)):
        z0 = z+(.915 if i==0 else 1.075)
        handrail(g,m,(x,y,z0),(x+s*.106,y,h))
        handrail(g,m,(x+s*.105,y,h),(end,y,h))
        picket(g,m,end,y,z,h-.114,True)
        picket(g,m,x+s*.085,y,z,h-.113)
        for off in (.247,.459,.672):
            beam(g,(x,y,z0-off),(end,y,h-off),.013,.012,m.bar)
    handrail(g,m,(end,a,h),(end,b,h))
    for off in (.247,.459,.672):
        beam(g,(end,a,h-off),(end,b,h-off),.013,.012,m.bar)
    picket(g,m,end,(a+b)/2,z,h-.114,True)


def flights(st,m):
    flight(st,m,'下行半跑',-MID,-1,True)
    flight(st,m,'东上',0.,1,False)
    flight(st,m,'西上',MID,-1,True)
    g = Shape()
    return_rail(g,m,0.,.115,-.115,0.,-1)
    return_rail(g,m,RUN,-.115,.115,MID,1)
    handrail(g,m,(0.,.115,TOP+.915),(0.,-SW,TOP+.915))
    for j in range(13):
        picket(g,m,0.,.115-j*(SW+.115-.056)/12,TOP,TOP+.8,j in (0,12))
    for off in (.247,.459,.672):
        g.box(0.,(-SW+.115)/2,TOP+.915-off,.013,SW+.115,.012,m.bar)
    st.add('木扶手与铁栏','折角与顶层横栏',g)


def pavement(g,m,x0,x1,y0,y1,z,edge=.147,nx=2,ny=2,thick=.186):
    """Load-bearing slab and a flush dark perimeter. Thin joints are recessed."""
    cuboid(g,x0,y0,z-thick,x1,y1,z-.026,m.base)
    cuboid(g,x0,y0,z-.026,x1,y1,z-.0012,m.seam)
    a,b = x0+edge,x1-edge
    l,r = y0+edge,y1-edge
    for p,q,t,v in ((x0,x1,y0,l),(x0,x1,r,y1),(x0,a,l,r),(b,x1,l,r)):
        cuboid(g,p,t,z-.015,q,v,z,m.salt)
    for i in range(nx):
        for j in range(ny):
            u,w = (b-a)/nx,(r-l)/ny
            cuboid(g,a+i*u+.001,l+j*w+.001,z-.024,a+(i+1)*u-.001,l+(j+1)*w-.001,z,m.stone)


def roof_exit(st,m):
    """Two shallow stone steps lead to a closed concertina gate."""
    g,iron,hinges,plate = (Shape() for _ in range(4))
    w = Wall((GATE,0),(1,0))
    a = .865
    sill = TOP+.304
    high = TOP+2.932
    step(g,iron,m,GATE+.62,-1,-1.086,1.086,TOP+.152,.310,.152,True)
    step(g,iron,m,GATE+.31,-1,-1.086,1.086,sill,.310,.152,True)
    cuboid(g,GATE,-1.086,TOP,GATE+.31,1.086,TOP+.152,m.base)
    st.add('屋面出口','门前两级',g)
    # A narrow upper sheet obscures the tops of the pickets in the source.
    w.box(iron,-a,a,high-.70,high,-.088,-.075,m.iron)
    for u in (-a,a):
        w.box(iron,u-.026,u+.026,sill,high,-.075,.019,m.gate)
        w.box(iron,u-.038,u+.038,sill,high,-.086,-.060,m.iron)
        for j in range(6):
            k = sill+.127+j*.467
            sign = 1 if u>0 else -1
            w.box(hinges,u-.063,u+.063,k-.013,k+.013,.012,.027,m.gate)
            w.disc(hinges,u+.042*sign,k,.006,.023,.033,m.latch,8)
    for z,depth in ((sill,.032),(high-.047,.047),(high-.720,.025)):
        w.box(iron,-a,a,z,z+depth,-.054,.015,m.gate)
    n = 13
    size = (2*a-.111)/n
    xs = [-a+.0555+i*size for i in range(n+1)]
    for i,x in enumerate(xs):
        w.box(iron,x-.013,x+.013,sill+.023,high-.026,-.037,.006,m.gate)
        w.box(iron,x-.008,x+.008,sill+.029,high-.047,.006,.0072,m.iron)
        if i%2:
            w.disc(hinges,x,sill+.054,.024,.005,.015,m.gate)
            w.disc(hinges,x,sill+.054,.007,.015,.019,m.steel,10)
    for h in (.385,1.006,1.628):
        delta = .147
        for i in range(n):
            u,v = xs[i:i+2]
            if i%2:
                u,v = v,u
            for sign in (-1,1):
                # Alternate between a hinged peak and a crossing at the next post.
                y = -.014+sign*.031
                p0 = (GATE+y,u,sill+h+sign*delta)
                pm = (GATE+y,.726*u+.274*v,sill+h+sign*.092)
                p1 = (GATE+y,v,sill+h)
                for p,q in ((p0,pm),(pm,p1)):
                    beam(iron,p,q,.010,.019,m.gate,(1,0,0))
        for i,x in enumerate(xs):
            for k in ((0.,) if i%2 else (-delta,delta)):
                w.disc(hinges,x,sill+h+k,.015,-.053,.028,m.gate,12)
                w.disc(hinges,x,sill+h+k,.006,.028,.032,m.latch,10)
    # Two different catches, with the bent loop on the right jamb.
    z = sill+.72
    w.box(hinges,-.955,-.807,z-.018,z+.018,.022,.046,m.gate)
    w.disc(hinges,-.922,z,.018,.046,.108,m.latch)
    path = [w.at(.843+.084*cos(j*tau/26),z+.107*sin(j*tau/26),.051+.034*sin(j*tau/26))
            for j in range(27)]
    for p,q in zip(path,path[1:]):
        hinges.rod(p,q,.0063,m.steel,8)
    w.disc(hinges,.841,z+.097,.018,.014,.095,m.gate)
    w.box(plate,1.086,1.486,TOP+1.540,TOP+1.701,-.002,.009,m.blue)
    lettering(plate,w,'校内监控区',1.286,TOP+1.621,.368,.104,.009,m.text,.087)
    for u in (1.097,1.475):
        for z in (TOP+1.551,TOP+1.69):
            w.disc(plate,u,z,.0024,.009,.011,m.steel,8)
    st.add('屋面出口','折栅与压轨',iron)
    st.add('屋面出口','铰钉与门扣',hinges)
    st.add('屋面出口','蓝底监控区牌',plate)
    # Cut off the view beyond the weather threshold. No access behind the gate.
    deck = Shape()
    x0,x1 = GATE-7.82,GATE-.148
    cuboid(deck,x1,-.868,sill-.037,GATE,.868,sill-.001,m.salt)
    cuboid(deck,x0,-1.84,sill-.173,x1,1.84,sill-.039,m.base)
    cuboid(deck,x0,-1.84,sill-.042,x1,1.84,sill-.003,m.seam)
    mats = [paint('旧屋砖'+str(i),v,.71) for i,v in enumerate(
        ((.286,.159,.102),(.377,.199,.136),(.221,.149,.113),(.287,.236,.19),(.37,.211,.15)))]
    rng = Random(847)
    for i in range(31):
        for j in range(15):
            x = x1-(i+.5)*(x1-x0)/31
            deck.box(x,(j-7)*.244,sill-.011,(x1-x0)/31-.006,.237,.020,rng.choice(mats))
    for side in (-1,1):
        limit = x1-.15
        y = 1.752*side
        deck.box((x0+limit)/2,y,sill+.623,limit-x0,.166,1.246,m.plaster)
        deck.box((x0+limit)/2,y,sill+1.27,limit-x0,.254,.065,m.grout)
        deck.box((x0+limit)/2,y,sill+.17,limit-x0,.226,.34,m.salt)
        for j in range(6):
            deck.box(x1-.3-1.38*j,side*1.643,sill+.53,.202,.256,1.06,m.plaster)
    st.add('屋面出口','门外屋砖与檐侧截段',deck)


def clipped(path,z,slope,sign):
    result = []
    for (x,y),(u,v) in zip(path,path[1:]+path[:1]):
        d = sign*(y-z-x*slope)
        e = sign*(v-z-u*slope)
        if d>=0.:
            result.append((x,y))
        if d*e<0.:
            f = d/(d-e)
            result.append((x+(u-x)*f,y+(v-y)*f))
    return result


def dado(g,m,w,a,b,l,r,base=.15,rows=4):
    """Clip each tile at the two inclined edges, leaving the horizontal joints level."""
    slope = (r-l)/(b-a)
    low = l-slope*a
    def stripe(q,v,near,far,mat):
        w.relief(g,[(a,l+q),(b,r+q),(b,r+v),(a,l+v)],near,far,mat)
    stripe(-.015,base,-.019,.0125,m.black)
    stripe(base,base+.3*rows,-.015,-.005,m.grout)
    stripe(base+.3*rows,base+.3*rows+.023,-.014,.005,m.black)
    n = max(1,round((b-a)/.2))
    for i in range(n):
        x = a+(b-a)*i/n+.00067
        y = a+(b-a)*(i+1)/n-.00067
        for j in range(-ceil(abs(r-l)/.30)-1,rows+ceil(abs(r-l)/.30)+1):
            h = l+base+.30*j
            points = [(x,h+.00071),(y,h+.00071),(y,h+.29929),(x,h+.29929)]
            points = clipped(points,low+base,slope,1)
            points = clipped(points,low+base+.30*rows,slope,-1)
            if len(points)>=3:
                area = sum(p*t-v*q for (p,q),(v,t) in zip(points,points[1:]+points[:1]))
                if area>.000055:
                    w.relief(g,points,-.008,0.,m.tile)


def switch(g,m,w,u,z):
    w.box(g,u-.043,u+.043,z-.043,z+.043,-.015,.009,m.enamel)
    w.box(g,u-.026,u+.026,z-.018,z+.018,.009,.016,m.plaster)
    for x in (u-.032,u+.032):
        w.disc(g,x,z,.0018,.009,.0098,m.bar,8)


def slabs(st,m):
    g = Shape()
    pavement(g,m,WEST,-.062,-SW,SW,0.,nx=2,ny=4)
    cuboid(g,-.062,-SW,-.171,0.,.063,0.,m.salt)
    pavement(g,m,GATE,-.062,-SW,SW,TOP,nx=6,ny=4)
    cuboid(g,-.062,-SW,TOP-.21,0.,.063,TOP,m.salt)
    for z in (MID,-MID):
        pavement(g,m,RUN+.062,BAY-.155,-1.733,1.733,z,nx=2,ny=4,thick=.265)
    cuboid(g,RUN,.063,MID-.265,RUN+.062,SW,MID,m.salt)
    cuboid(g,RUN,-.063,MID-.265,RUN+.062,.063,MID,m.salt)
    cuboid(g,RUN,-SW,-MID-.265,RUN+.062,SW,-MID,m.salt)
    # A short landing from the open corridor to the foot of the stairs.
    pavement(g,m,WEST,-.14,BACK,-SW,0.,edge=.093,nx=2,ny=1)
    st.add('梯级与楼板','四层与折返平台',g)


def stair_walls(st,m):
    g,trim = Shape(),Shape()
    south = Wall((0,-SW),(0,1))
    north = Wall((0,SW),(0,-1))
    jamb = 3.164
    # The south wall stops at the lobby opening below the return flight.
    south.box(g,-jamb-.04,.087,-MID-.26,CEILING,-.204,-.012,m.plaster)
    south.box(g,.14,-GATE+.104,TOP-.251,CEILING,-.204,-.012,m.plaster)
    north.box(g,0.,jamb+.04,-MID-.26,CEILING,-.204,-.012,m.plaster)
    north.box(g,GATE,0,TOP-.251,CEILING,-.204,-.012,m.plaster)
    dado(trim,m,south,-jamb,.126,MID-.122,0.)
    dado(trim,m,north,0.,jamb,0.,-MID+.154)
    dado(trim,m,north,0.,jamb,TOP,MID+.154)
    dado(trim,m,north,GATE,0.,TOP,TOP)
    dado(trim,m,south,0.,-GATE,TOP,TOP)
    switch(trim,m,south,-.363,1.754)
    switch(trim,m,north,-.228,TOP+1.414)
    for z in (TOP,0.):
        exit_lamp(trim,m,north,.833,z+.266,1.08,1)
    # The top reveal and the lower return retain the same glazed corner.
    for side in (-1,1):
        y0,y1 = sorted((side*1.494,side*(SW+.203)))
        cuboid(g,jamb+.012,y0+.011 if side==1 else y0,-MID-.265,3.38,
               y1 if side==1 else y1-.011,CEILING,m.plaster)
        w = Wall((jamb,0),(-1,0))
        a,b = sorted((-side*SW,-side*1.494))
        dado(trim,m,w,a,b,MID+(.154 if side>0 else -.122),MID+(.154 if side>0 else -.122))
        dado(trim,m,w,a,b,-MID+.154,-MID+.154)
        w = Wall((0,side*1.494),(0,-side))
        a,b = sorted((side*jamb,side*3.304))
        for z in (-MID,MID):
            dado(trim,m,w,a,b,z+.154 if side==1 else z-.122,z+.154 if side==1 else z-.122)
    # The round opening is cut into the wall in oculus().
    cuboid(g,GATE-.204,-SW-.204,CEILING,jamb+.216,SW+.204,CEILING+.155,m.plaster)
    cuboid(g,jamb+.206,-1.852,4.66,BAY+.063,1.852,4.81,m.plaster)
    cuboid(g,jamb,-1.852,.820,BAY+.063,1.852,.942,m.plaster)
    cuboid(g,jamb,-1.499,.942,jamb+.20,1.499,MID-.242,m.plaster)
    w = Wall((GATE,0),(1,0))
    for a,b in ((-SW,-.874),(.874,SW)):
        w.box(g,a-.042 if a<0 else a,b+.042 if b>0 else b,TOP-.211,CEILING,-.21,-.011,m.plaster)
        dado(trim,m,w,a,b,TOP,TOP)
    w.box(g,-.874,.874,TOP-.211,TOP+.304,-.21,-.006,m.base)
    w.box(g,-.874,.874,TOP+2.93,CEILING,-.21,-.006,m.plaster)
    for side in (-1,1):
        a,b = sorted((side*.873,side*1.152))
        w.box(trim,a,b,TOP+.126,TOP+.455,-.002,.013,m.black)
    st.add('梯厅围护','梯间墙身和顶板',g)
    st.add('梯厅围护','斜裁面砖与黑石踢脚',trim)


def oculus(st,m):
    g,frame = Shape(),Shape()
    # The inner reveal, clear aperture and cross have separate measured depths.
    front = 3.164
    zc = 6.329
    r = .714
    n = 80
    w = Wall((front,0),(-1,0))
    # A square to circle annulus avoids a backing plate in the light opening.
    for i in range(n):
        a,b = i*tau/n,(i+1)*tau/n
        def point(theta,radius):
            return radius*cos(theta),zc+radius*sin(theta)
        def edge(theta):
            return point(theta,1./max(abs(cos(theta)),abs(sin(theta))))
        w.relief(g,[point(a,r),edge(a),edge(b),point(b,r)],-.212,0.,m.plaster)
        for lo,hi,d0,d1,mat in ((.657,r,-.177,-.114,m.enamel),
                                 (.651,.664,-.182,-.163,m.bar),
                                 (.686,r+.041,-.277,-.206,m.enamel)):
            w.relief(frame,[point(a,lo),point(a,hi),point(b,hi),point(b,lo)],d0,d1,mat)
    for a,b in ((-1.497,-1.),(1.,1.497)):
        w.box(g,a,b,4.659,CEILING,-.212,0.,m.plaster)
    w.box(g,-1.,1.,4.659,zc-1.,-.212,0.,m.plaster)
    w.box(g,-1.,1.,zc+1.,CEILING,-.212,0.,m.plaster)
    w.disc(frame,0.,zc,.659,-.199,-.188,m.window,80)
    w.box(frame,-.66,.66,zc-.031,zc+.031,-.189,-.106,m.enamel)
    for a,b in ((zc-.663,zc-.031),(zc+.031,zc+.663)):
        w.box(frame,-.031,.031,a,b,-.189,-.106,m.enamel)
    st.add('梯厅围护','圆窗实孔与洞壁',g)
    st.add('梯厅围护','圆窗十字与玻璃',frame)


def overhead(st,m):
    g = Shape()
    x = -1.26
    g.rod((x,0,CEILING-.04),(x,0,CEILING),.132,m.iron,24)
    ball(g,x,0,CEILING-.035,.113,.113,.078,m.bulb,24,10)
    g.rod((x,0,CEILING-.119),(x,0,CEILING-.108),.023,m.latch,14)
    # Short white conduit, junction box and dark end fitting below the eave.
    y = -SW+.009
    g.rod((-2.31,y,CEILING-.60),(1.46,y,CEILING-.60),.0095,m.enamel,8)
    for x in (-2.29,-.63,1.41):
        g.box(x,y,CEILING-.60,.034,.027,.047,m.enamel)
    g.box(-2.29,y+.038,CEILING-.633,.094,.083,.105,m.enamel)
    g.rod((-2.29,y+.054,CEILING-.63),(-2.29,y+.162,CEILING-.716),.018,m.steel,8)
    g.box(-2.29,y+.17,CEILING-.714,.083,.069,.062,m.iron)
    st.add('梯厅围护','吸顶灯与明管',g)


def stair_bay(st,m,z,label):
    frame,light,rails,sills = (Shape() for _ in range(4))
    y = 1.745
    for i,(w,a,b) in enumerate([
            (Wall((BAY,0),(-1,0)),-y,y),
            (Wall((0,y),(0,-1)),3.38,BAY),
            (Wall((0,-y),(0,1)),-BAY,-3.38)]):
        # One central sliding pair on the long face, the returns are fixed.
        s,t = a+.021,b-.021
        marks = [s,(a+b)/2,t] if i else [s,-.865,.865,t]
        w.box(sills,a,b,z-.267,z+.122,-.064,.155,m.grout)
        w.box(sills,a,b,z-.016,z+.122,-.064,.165,m.black)
        for j in range(6 if not i else 3):
            e = (b-a)/(6 if not i else 3)
            w.box(sills,a+j*e+.001,a+(j+1)*e-.001,z+.122,z+.149,-.046,.171,m.black)
        # The low infill below the upper slab is visible from the lower side.
        if z<0:
            w.box(sills,a,b,z+2.742,MID-.261,-.033,.068,m.plaster)
        bottom,sill,head,top = z+.178,z+1.203,z+2.268,z+2.709
        for h in (bottom,sill,head,top):
            w.box(frame,a,b,h-.031,h+.031,-.039,.033,m.green)
        for x in marks:
            w.box(frame,x-.029,x+.029,bottom+.031,top-.031,-.039,.034,m.green)
        for j,(l,r) in enumerate(zip(marks,marks[1:])):
            for k,(base,high) in enumerate(((bottom,sill),(sill,head),(head,top))):
                u,v = l+.026,r-.026
                if not i and j==1 and k==1:
                    # Lower left sash is partly slid open in V31.
                    left = .124 if z<0 else .004
                    for leaf,(p,q) in enumerate(((u+left,.014+left),(-.014,v))):
                        h0,h1 = base+.036,high-.036
                        depth = .032 if leaf==0 else -.009
                        for x in (p+.028,q-.028):
                            w.box(frame,x-.028,x+.028,h0,h1,depth-.019,depth+.019,m.green)
                        for h in (h0+.026,h1-.026):
                            w.box(frame,p+.056,q-.056,h-.026,h+.026,depth-.019,depth+.019,m.green)
                        w.box(light,p+.052,q-.052,h0+.052,h1-.052,depth-.004,depth+.004,m.window)
                        w.box(frame,p+.06,p+.127,h0-.004,h0+.003,depth+.012,depth+.021,m.steel)
                    x,h = left+.001,z+1.701
                    w.box(frame,x-.009,x+.009,h-.037,h+.032,.045,.066,m.iron)
                    frame.rod(w.at(x,h,.063),w.at(x+.023,h+.008,.114),.009,m.iron,10)
                    frame.rod(w.at(x+.023,h+.008,.114),w.at(x+.023,h-.064,.114),.009,m.iron,10)
                else:
                    w.box(light,u,v,base+.03,high-.03,-.009,-.001,m.window)
        # Stainless rail with a broad cap, a second rectangular bar and three rods.
        u,v = (a+.106,b-.106) if not i else ((a,b-.106) if i==1 else (a+.106,b))
        for j,(h,width,thick) in enumerate(((1.162,.068,.061),(1.022,.044,.043),
                                           (.764,.023,.022),(.536,.023,.022),(.269,.023,.022))):
            w.box(rails,u-.014,v+.014,z+h-thick/2,z+h+thick/2,.106-width/2,.106+width/2,m.steel)
            if j<2:
                w.box(rails,u-.012,v+.012,z+h-thick/2-.0018,z+h-thick/2,.091,.132,m.bar)
        posts = [u,-.544,.544,v] if not i else [(u+v)/2]
        for q in posts:
            w.box(rails,q-.014,q+.014,z+.149,z+1.15,.092,.120,m.steel)
            w.box(rails,q-.049,q+.049,z+.149,z+.161,.060,.152,m.bar)
            for x in (-.032,.032):
                rails.rod(w.at(q+x,z+.161,.135),w.at(q+x,z+.164,.135),.005,m.steel,8)
    for side in (-1,1):
        w = Wall((3.395,0),(1,0))
        a,b = sorted((side*1.508,side*1.835))
        bond(sills,m,w,a,b,z+.122,z+2.721,.188,.052)
        w = Wall((0,side*1.494),(0,-side))
        a,b = sorted((side*3.305,side*3.396))
        bond(sills,m,w,a,b,z+.122,z+2.721,.188,.052)
    st.add('三面窗',label+'·石台与红砖',sills)
    st.add('三面窗',label+'·铝合金推窗',frame)
    st.add('三面窗',label+'·玻璃',light)
    st.add('三面窗',label+'·横栏与脚板',rails)


def service(st,m):
    walls,fixtures,g,labels = (Shape() for _ in range(4))
    ww = Wall((WEST,0),(1,0))
    ww.box(walls,BACK,SW+.044,-.16,TOP-.16,-.22,-.012,m.plaster)
    dado(fixtures,m,ww,BACK,SW,0.,0.)
    badge(labels,m,ww,.082,2.341)
    north = Wall((0,SW),(0,-1))
    x = WEST+.85
    north.box(walls,x,0.,-.16,TOP-.18,-.19,-.012,m.plaster)
    north.box(walls,WEST-.042,x,2.671,TOP-.18,-.19,-.012,m.plaster)
    dado(fixtures,m,north,x,0.,0.,0.)
    switch(g,m,north,-.138,1.455)
    # Shadowed recess, tiled threshold and a few service details behind the door.
    cuboid(walls,WEST,SW,-.12,x,SW+.79,0.,m.tile)
    cuboid(walls,WEST,SW+.764,-.12,x,SW+.848,2.73,m.base)
    cuboid(walls,WEST,SW,2.671,x,SW+.765,2.711,m.plaster)
    for a in (WEST,x):
        cuboid(walls,a-.014,SW,0.,a+.014,SW+.764,2.67,m.base)
        north.box(g,a-.029,a+.029,0.,2.682,-.091,.012,m.wood)
    for h in (2.052,2.626):
        north.box(g,WEST,x,h,h+.052,-.073,.012,m.wood)
    north.box(g,WEST+.029,x-.029,2.103,2.626,-.04,-.031,m.smoke)
    north.box(g,WEST+.03,x-.03,.016,2.052,-.029,-.013,m.smoke)
    for xx in (WEST+.057,x-.057):
        north.box(g,xx-.025,xx+.025,.009,2.05,-.026,.014,m.wood)
        for h in (.142,.673,1.536,1.858):
            north.box(g,xx-.030,xx+.030,h-.042,h+.042,.014,.021,m.steel)
            north.disc(g,xx,h,.005,.021,.024,m.iron,8)
    for h in (.034,2.016):
        north.box(g,WEST+.079,x-.079,h-.024,h+.024,-.03,.018,m.wood)
    u = WEST+.179
    north.box(g,u-.016,u+.016,.922,1.087,-.006,.029,m.latch)
    g.rod(north.at(u,1.027,.029),north.at(u,1.027,.079),.013,m.latch)
    g.rod(north.at(u,1.027,.079),north.at(u+.115,1.027,.079),.012,m.latch)
    g.rod((WEST+.207,SW+.581,.002),(WEST+.207,SW+.581,2.65),.046,m.enamel)
    for h in (.36,1.94):
        g.rod((WEST+.207,SW+.581,h),(WEST+.207,SW+.581,h+.07),.055,m.grout,12)
    # Steel fire-hose cabinet. No names, tags, photographs or QR codes.
    u,z = -.629,1.363
    north.box(g,u-.306,u+.306,z-.38,z+.38,-.018,.012,m.iron)
    for xx in (-.279,.279):
        north.box(g,u+xx-.028,u+xx+.028,z-.38,z+.38,.012,.062,m.steel)
    for dz in (-.353,.353):
        north.box(g,u-.252,u+.252,z+dz-.026,z+dz+.026,.012,.062,m.steel)
    north.disc(g,u,z+.106,.174,.013,.029,m.grout,32)
    north.disc(g,u,z+.103,.137,.029,.031,m.enamel,32)
    north.disc(g,u+.167,z-.217,.064,.013,.049,m.steel)
    north.disc(g,u+.167,z-.217,.043,.049,.05,m.iron)
    north.box(g,u-.251,u+.251,z-.327,z+.327,.052,.059,m.smoke)
    north.box(g,u-.282,u-.256,z-.037,z+.037,.062,.074,m.latch)
    lettering(labels,north,'消火栓箱',u,z+.104,.352,.123,.06,m.redink)
    lettering(labels,north,'119',u+.029,z-.071,.127,.054,.06,m.redink)
    north.box(g,u-.141,u+.141,z+.381,z+.482,-.003,.013,m.board)
    north.box(g,u-.173,u+.173,z-.541,z-.388,-.003,.014,m.red)
    for j in range(4):
        a = u-.156+j*.079
        north.box(g,a,a+.067,z-.516,z-.45,.014,.0149,m.text)
        north.disc(g,a+.031,z-.49,.013,.015,.016,m.redink,8)
    north.box(g,u-.132,u+.112,z-.43,z-.421,.014,.015,m.text)
    st.add('四层梯口','西墙与暗室切口',walls)
    st.add('四层梯口','白砖与踢脚',fixtures)
    st.add('四层梯口','暗门与消火栓箱',g)
    st.add('四层梯口','四层圆牌与箱字',labels)


def corridor_end(st,m):
    g,fixtures,labels = Shape(),Shape(),Shape()
    wall = Wall((-.14,0),(-1,0))
    cuboid(g,-.127,-SW-.063,-.169,-.052,-SW-.011,3.195,m.plaster)
    tail = 4.328
    wall.box(g,SW+.013,tail+.024,-.212,3.29,-.174,-.012,m.plaster)
    dado(g,m,wall,SW,tail,0.,0.)
    exit_lamp(labels,m,wall,3.002,.56,1.04)
    for h0,h1,r in ((0.,3.08,.055),(1.67,1.95,.065),(1.665,1.695,.073),(1.91,1.953,.073)):
        fixtures.rod(wall.at(4.234,h0,.073),wall.at(4.234,h1,.073),r,m.enamel,18)
    for z in (1.342,2.705):
        fixtures.rod(wall.at(4.234,z,.073),wall.at(4.234,z+.024,.073),.063,m.grout,16)
        wall.box(fixtures,4.18,4.29,z,z+.025,-.002,.071,m.enamel)
    for u,width,h,d0 in ((2.44,.342,.622,.221),(3.712,.658,.807,.264)):
        for x in (u-width*.35,u+width*.35):
            wall.box(fixtures,x-.026,x+.026,0.,.06,.032,d0-.014,m.red)
        wall.box(fixtures,u-width/2,u+width/2,.052,h,.019,d0,m.red)
        wall.box(fixtures,u-width/2+.007,u+width/2-.007,.061,h-.011,d0,d0+.006,m.iron)
        wall.box(fixtures,u-width/2+.011,u+width/2-.011,.064,h-.015,d0+.006,d0+.015,m.redink)
        if width>.5:
            wall.box(fixtures,u-.252,u+.252,.125,.729,d0+.015,d0+.017,m.smoke)
            wall.box(fixtures,u-.28,u-.26,.327,.416,d0+.016,d0+.034,m.steel)
            wall.disc(fixtures,u-.272,.45,.010,d0+.015,d0+.018,m.latch,10)
            for j in range(2):
                wall.box(fixtures,u-.14,u+.14,.439-.112*j,.446-.112*j,d0+.018,d0+.019,m.grout)
        else:
            lettering(labels,wall,'灭火器',u,.458,.214,.063,d0+.016,m.text)
            for x in (-.101,.101):
                wall.box(fixtures,u+x-.0015,u+x+.0015,.171,.357,d0+.015,d0+.017,m.text)
            for z in (.171,.357):
                wall.box(fixtures,u-.102,u+.102,z-.0015,z+.0015,d0+.015,d0+.017,m.text)
        for j in range(ceil(width/.09)):
            wall.box(fixtures,u-width/2+.038+j*.088,u-width/2+.083+j*.088,
                     .001,.004,d0+.03,d0+.064,m.gold)
    wall.box(fixtures,3.615,3.767,.935,1.015,-.002,.005,m.grout)
    wall.box(fixtures,3.615,3.767,.996,1.015,.005,.006,m.board)
    st.add('四层梯口','廊尽端与砖墙',g)
    st.add('四层梯口','白管与双红箱',fixtures)
    st.add('四层梯口','廊尽端出口灯',labels)


DOORS = ((-11.283,-10.235),(-3.458,-2.410))
WINDOWS = ((-9.855,-7.578),(-6.414,-4.154))
OPENINGS = ((-10.631,-7.387),(-6.605,-3.268))


def veneer(g,m,w,a,b,top=1.353):
    w.box(g,a,b,0.,.132,-.135,.012,m.black)
    w.box(g,a,b,.132,top,-.155,-.025,m.base)
    bond(g,m,w,a,b,.132,top)
    if top>1.:
        w.box(g,a,b,top,top+.022,-.131,.007,m.black)
        w.box(g,a,b,top+.022,3.162,-.151,-.01,m.plaster)


def classroom_window(g,m,w,a,b):
    veneer(g,m,w,a,b,.852)
    for i in range(44):
        x = a+i*(b-a)/44
        w.box(g,x+.001,x+(b-a)/44-.001,.852,.863,-.153,.004,m.brick[i%4])
    w.box(g,a,b,2.405,3.161,-.161,-.01,m.plaster)
    for z in (.863,1.243,2.356):
        w.box(g,a,b,z,z+.051,-.152,-.066,m.enamel)
    for i in range(4):
        u,v = a+i*(b-a)/4,a+(i+1)*(b-a)/4
        d0 = -.096 if i%2 else -.126
        for x in (u+.018,v-.018):
            w.box(g,x-.018,x+.018,.914,1.243,-.128,-.092,m.enamel)
            w.box(g,x-.018,x+.018,1.294,2.356,d0-.025,d0+.019,m.enamel)
        for z in (1.295,2.318):
            w.box(g,u+.036,v-.036,z,z+.037,d0-.025,d0+.019,m.enamel)
        w.box(g,u+.035,v-.035,.913,1.244,-.119,-.109,m.frost)
        w.box(g,u+.035,v-.035,1.332,2.318,d0-.004,d0+.004,m.window)
        w.box(g,u+.031,v-.031,1.477,2.314,-.211,-.204,m.curtain)
        for j in range(4):
            q = u+.067+j*(v-u)*.236
            w.box(g,q,q+.054,1.339,2.319,-.21,-.186,m.curtain)
    for x in (a+.021,b-.021):
        w.box(g,x-.021,x+.021,1.295,2.364,-.114,-.050,m.enamel)


def classroom_door(g,m,labels,w,a,b,first):
    c = (a+b)/2
    for u in (a,b-.067):
        w.box(g,u,u+.067,0.,2.704,-.17,.014,m.wood)
    for u in (a+.038,b-.038):
        for k in (.249,1.846,2.236):
            w.box(g,u-.013,u+.013,k,k+.087,-.062,-.011,m.latch)
    w.box(g,a,b,2.704,3.164,-.13,-.01,m.plaster)
    w.box(g,a,b,0.,.018,-.21,.024,m.salt)
    for h in (2.053,2.639):
        w.box(g,a+.067,b-.067,h,h+.064,-.121,-.026,m.wood)
    w.box(g,a+.069,b-.069,2.116,2.64,-.081,-.072,m.smoke)
    for u in (a+.084,c,b-.084):
        w.box(g,u-.019,u+.019,2.117,2.639,-.106,-.056,m.wood)
    # Solid leaf with a glazed viewing panel.
    l,r = c-.269,c+.269
    for x,y in ((a+.068,l),(r,b-.068)):
        w.box(g,x,y,.018,2.05,-.125,-.075,m.leaf)
    for x,y in ((.018,1.485),(1.773,2.05)):
        w.box(g,l,r,x,y,-.125,-.075,m.leaf)
    w.box(g,l,r,1.485,1.773,-.106,-.099,m.smoke)
    for u in (l,r):
        w.box(g,u-.008,u+.008,1.477,1.781,-.098,-.069,m.wood)
    for z in (1.485,1.773):
        w.box(g,l,r,z-.008,z+.008,-.098,-.069,m.wood)
    # A short shadow panel bounds the study behind the door.
    w.box(g,a,b,.018,2.704,-.283,-.26,m.shadow)
    u = a+.149 if first else b-.149
    w.box(g,u-.019,u+.019,.868,1.082,-.075,-.058,m.steel)
    g.rod(w.at(u,1.023,-.059),w.at(u,1.023,.009),.013,m.steel)
    g.rod(w.at(u,1.023,.009),w.at(u+(.119 if first else -.119),1.023,.009),.012,m.steel)
    w.disc(g,u,.937,.013,-.058,-.051,m.latch)
    w.box(g,c-.085,c+.085,1.411,1.468,-.075,-.073,m.board)
    w.box(g,c-.074,c+.056,1.430,1.434,-.073,-.072,m.text)
    w.box(g,c-.083,c+.083,2.069,2.102,-.026,-.025,m.board)
    if first:
        lettering(labels,w,'教学Ⅱ 401',c,2.086,.149,.024,-.025,m.text,.091)
        u = a-.106
        switch(g,m,w,u,1.432)
        w.box(g,u-.144,u+.146,1.523,1.896,-.01,.009,m.board)
        # Abstract colour fields in place of individual class displays.
        for i,col in enumerate((m.enamel,m.gold,m.blue,m.grout)):
            x0 = u-.125+(i%2)*.132
            z0 = 1.583+(i//2)*.146
            w.box(g,x0,x0+.117,z0,z0+.126,.009,.0102,col)
        for x in (-.132,.133):
            for z in (1.537,1.882):
                w.disc(g,u+x,z,.005,.009,.015,m.steel,8)
        for depth in (.0,.106):
            w.box(g,u-.012,u+.012,1.933,2.365,depth,depth+.012,m.strip)
        for z in (1.923,2.364):
            w.box(g,u-.012,u+.012,z,z+.011,-.003,.118,m.strip)
        w.box(g,u-.009,u+.009,1.934,2.364,-.001,.109,m.board)
        for side in (-1,1):
            face = Wall((u,BACK-.053),(side,0))
            for i,ch in enumerate('高一(6)班'):
                lettering(labels,face,ch,0.,2.261-i*.045,.033,.035,.0093,m.text)
            face.disc(g,0.,2.323,.020,.009,.010,m.strip)
            face.disc(g,0.,2.323,.013,.010,.011,m.board)


def hallway(st,m):
    g,glazing,labels,top = (Shape() for _ in range(4))
    m.frost = paint('磨砂下窗',(.319,.414,.395),.34)
    m.curtain = paint('米灰窗帘',(.455,.418,.347),.85)
    m.shadow = paint('门后阴影',(.047,.036,.033),.83)
    pavement(g,m,END,-.14,FRONT,BACK,0.,edge=.126,nx=16,ny=2)
    pavement(g,m,-3.268,-.14,-4.328,FRONT,0.,edge=.055,nx=4,ny=1)
    w = Wall((0,BACK),(0,-1))
    d0,d1 = DOORS
    w0,w1 = WINDOWS
    for a,b in ((END,d0[0]),(d0[1],w0[0]),(w0[1],w1[0]),(w1[1],d1[0]),(d1[1],WEST)):
        veneer(g,m,w,a,b)
    for a,b in WINDOWS:
        classroom_window(glazing,m,w,a,b)
    for i,(a,b) in enumerate(DOORS):
        classroom_door(glazing,m,labels,w,a,b,bool(i))
    cuboid(top,END,FRONT,3.099,-.14,BACK,3.303,m.base)
    cuboid(top,-3.268,-4.328,3.099,-.14,FRONT,3.303,m.base)
    cuboid(top,WEST,BACK,3.099,-.14,SW,TOP-.18,m.base)
    for j in range(171):
        x = END+(j+.5)*(-.14-END)/171
        low = FRONT if x<-3.268 else -4.328
        hi = BACK-.141 if x<WEST else BACK
        cuboid(top,x-.016,low,3.018,x+.016,hi,3.099,m.slat)
    for j in range(58):
        y = BACK+(j+.5)*(SW-BACK)/58
        cuboid(top,WEST,y-.016,3.018,-.14,y+.016,3.1,m.slat)
    cuboid(top,END,BACK-.156,2.861,WEST,BACK,3.1,m.plaster)
    for x in (-11.1,-8.497,-5.880,-3.303,-1.427):
        top.box(x,-3.209,3.010,.049,1.17,.026,m.enamel)
        top.rod((x,-3.734,2.993),(x,-2.684,2.993),.013,m.bulb,10)
    st.add('四层外廊','门外铺石与墙面',g)
    st.add('四层外廊','两端木门和两组四格窗',glazing)
    st.add('四层外廊','教学Ⅱ401门牌',labels)
    st.add('四层外廊','横向格栅与条灯',top)


def leaflet(g,base,tip,mat,angle):
    axis = tip-base
    across = axis.cross(Vector((0,0,1))).normalized()
    normal = axis.cross(across).normalized()
    v = .015*(cos(angle)*across+sin(angle)*normal)
    n = .0014*(cos(angle)*normal-sin(angle)*across)
    ring = [base,base+.297*axis-v*.88+n,base+.66*axis-v+n,
            tip,base+.68*axis+v+n*1.3,base+.342*axis+v*.95+n]
    spine = base+.47*axis-1.1*n
    pts = [tuple(r) for r in ring]+[tuple(spine),tuple(spine+1.55*n)]
    fs = [(i,(i+1)%6,6) for i in range(6)]+[((i+1)%6,i,7) for i in range(6)]
    g.solid(pts,fs,mat,range(12))


def rose_baskets(st,m):
    posts,rails,green = Shape(),Shape(),Shape()
    w = Wall((0,FRONT),(0,1))
    for a,b in ((END,OPENINGS[0][0]),(OPENINGS[0][1],OPENINGS[1][0]),
                (OPENINGS[1][1],-1.728)):
        veneer(posts,m,w,-b,-a)
        for x,sign in ((a,-1),(b,1)):
            side = Wall((x,0),(sign,0))
            u,v = sorted((sign*FRONT,sign*(FRONT-.251)))
            veneer(posts,m,side,u,v)
        cuboid(posts,a,FRONT-.251,0.,b,FRONT-.152,3.15,m.base)
    g = Wall((0,-4.328),(0,1))
    g.box(posts,.14,1.728,0.,3.127,-.176,-.012,m.plaster)
    dado(posts,m,g,.14,1.728,0.,0.)
    w.box(posts,11.166,11.819,1.546,2.472,-.006,.012,m.blue)
    for i in range(6):
        w.box(posts,11.238,11.762,1.673+i*.093,1.717+i*.093,.012,.013,
              (m.tile,m.grout,m.mortar)[i%3])
    leaves = [paint('冬叶'+str(i),c,.637) for i,c in enumerate(
              ((.157,.208,.041),(.088,.141,.026),(.192,.174,.041),(.108,.195,.041)))]
    twig = paint('小枝',(.135,.073,.035))
    buds = [paint('蔷薇'+str(i),c,.64) for i,c in enumerate(
            ((.670,.044,.154),(.647,.328,.231),(.723,.567,.344)))]
    soil = paint('花槽土',(.061,.032,.021))
    rng = Random(100)
    for i,(a,b) in enumerate(OPENINGS):
        y = FRONT-.119
        wy = y-.21
        veneer(posts,m,w,-b,-a,.793)
        cuboid(posts,a,FRONT-.177,.792,b,FRONT+.004,.817,m.black)
        for h in (.854,.931,1.126):
            rails.box((a+b)/2,y,h,b-a,.067,.046,m.iron)
        for x in (a,b):
            rails.box(x,y,1.126,.011,.135,.104,m.iron)
            for v in (y-.045,y+.045):
                rails.rod((x-.014,v,1.114),(x+.017,v,1.114),.006,m.steel,8)
        for j in range(12):
            x = a+(j+.5)*(b-a)/12
            rails.box(x,y,.986,.021,.028,.232,m.iron)
            rails.box(x,y-.135,1.132,.021,.347,.042,m.iron)
            rails.box(x,wy-.117,.962,.012,.012,.381,m.iron)
            rails.box(x,wy,.761,.016,.262,.018,m.iron)
            for sign in (-1,1):
                q = [(x,y-.028,.967),(x+.067*sign,y-.028,1.044),
                     (x+.059*sign,y-.028,1.079),(x+.027*sign,y-.028,1.064),
                     (x+.043*sign,y-.028,1.04)]
                for p,s in zip(q,q[1:]):
                    rails.rod(p,s,.0037,m.iron,6)
        for z in (.766,.914,1.064):
            rails.box((a+b)/2,wy-.117,z,b-a,.012,.012,m.iron)
        # Small independent trays and varied woody stems, as in the winter view.
        for j in range(5):
            center = a+(j+.5)*(b-a)/5
            rails.box(center,wy,.846,.593,.199,.148,m.grout)
            rails.box(center,wy,.921,.611,.217,.017,m.enamel)
            rails.box(center,wy,.93,.564,.188,.009,soil)
            for branch in range(5):
                p = Vector((center+rng.uniform(-.24,.24),wy+rng.uniform(-.079,.079),.932))
                tip = p+Vector((rng.uniform(-.194,.194),rng.uniform(-.126,.045),rng.uniform(.174,.489)))
                bend = p.lerp(tip,.478)+Vector((.048,-.031,.012))
                green.rod(p,bend,.0049,twig,6,r2=.003)
                green.rod(bend,tip,.003,twig,6,r2=.0013)
                for k in range(8):
                    q = (p.lerp(bend,(k+1)/3) if k<3 else bend.lerp(tip,(k-2)/5))
                    t = rng.uniform(0.,tau)
                    tip0 = q+Vector((cos(t)*.054,sin(t)*.054,rng.uniform(-.036,.047)))
                    green.rod(q,q.lerp(tip0,.441),.0015,twig,5)
                    leaflet(green,q.lerp(tip0,.282),tip0,rng.choice(leaves),rng.uniform(-1.17,1.17))
                if j in (1,3) and branch==2:
                    mat = buds[(j+i)%3]
                    for k in range(5):
                        angle = tau*k/5
                        ball(green,tip.x+.011*cos(angle),tip.y+.011*sin(angle),
                             tip.z+.009,.015,.016,.018,mat,6,4)
    st.add('四层外廊','红砖窗台与方柱',posts)
    st.add('四层外廊','双跨栏杆和花槽',rails)
    st.add('四层外廊','花槽冬枝',green)


# Sampling times and local OpenCV extrinsics. Resolution 1280 x 720.
# Correspondence keys are study indices, not frame numbers of the videos.
# All lenses are recorded before the conversion to 36 mm sensor width.
SHOTS = (
    ('V28-0105','外廊',145.15887,1078.6740,0.0067619,
     (-10.619117, -3.003874, 1.612105),
     (0.0119839, -0.9998051, -0.015689, -0.0536615, 0.0150245, -0.9984461, 0.9984873, 0.0128072, -0.053471)),
    ('V28-0112','廊尽端',147.49160,1078.6740,0.0067619,
     (-8.320813, -3.044167, 1.624217),
     (-0.073869, -0.9966123, -0.0361578, 0.0085006, 0.0356263, -0.999329, 0.9972317, -0.0741268, 0.0058401)),
    ('V28-0139','门楣',156.50282,970.5775,-0.0472656,
     (-3.094, -3.2441, 1.7893),
     (0.9946492, -0.0020171, -0.1032901, -0.1016156, 0.161218, -0.9816736, 0.0186324, 0.9869168, 0.1601504)),
    ('V28-0153','梯口',161.16513,1067.4006,0.0061957,
     (-1.500632, -2.321602, 1.560706),
     (0.8965475, -0.440118, -0.0499875, -0.1200007, -0.132704, -0.9838646, 0.426383, 0.8880798, -0.1717899)),
    ('V28-0164','四层圆牌',164.83069,1067.4006,0.0061957,
     (-1.488533, -0.752816, 1.828264),
     (0.9937293, 0.089525, -0.0669881, -0.0925609, 0.3225541, -0.9420145, -0.0627266, 0.9423079, 0.3288179)),
    ('V28-0024','双菱嵌条',189.90213,740.6568,-0.0057366,
     (-1.135675, -0.676435, 1.386117),
     (-0.1875097, -0.9817073, 0.0330287, -0.46427, 0.058945, -0.8837301, 0.8656174, -0.1810422, -0.46683)),
    ('V28-0038','首跑',192.70203,740.6568,-0.0057366,
     (-1.042074, -0.611372, 1.689816),
     (-0.2371573, -0.9714666, 0.0030036, -0.0504256, 0.0092223, -0.9986852, 0.9701617, -0.236997, -0.0511739)),
    ('V28-0061','十字圆窗',197.30179,740.6568,-0.0057366,
     (0.115613, -0.81197, 1.997329),
     (-0.1402514, -0.9900056, -0.0147823, 0.5918165, -0.0718531, -0.8028639, 0.7937775, -0.1213512, 0.5959791)),
    ('V28-0092','转角窗',203.50138,740.6568,-0.0057366,
     (2.88857, -0.968258, 2.849086),
     (-0.1316119, -0.9912973, 0.002806, -0.1602626, 0.0184841, -0.9869013, 0.9782608, -0.1303377, -0.1613007)),
    ('V28-0099','球场南侧',204.90128,740.6568,-0.0057366,
     (3.586115, -0.930629, 3.226283),
     (-0.1635816, -0.9861942, -0.0257286, -0.1714697, 0.0541056, -0.9837026, 0.9715139, -0.156504, -0.1779531)),
    ('V28-0106','球场北侧',206.30128,740.6568,-0.0057366,
     (4.11053, -0.492537, 3.326606),
     (0.376437, -0.9261635, -0.0227256, -0.1743279, -0.0467208, -0.9835786, 0.9098929, 0.3742171, -0.1790436)),
    ('V28-0135','返跑',212.10093,739.5497,-0.0025409,
     (3.489251, 0.592752, 3.583843),
     (0.2058047, 0.9781348, -0.0299459, -0.0263945, -0.0250415, -0.9993379, -0.9782371, 0.2064588, 0.0206637)),
    ('V28-0148','扶手收口',214.70079,739.5497,-0.0025409,
     (2.704062, 0.556054, 3.963315),
     (0.0526696, 0.9986012, -0.0046536, -0.2012999, 0.0060526, -0.979511, -0.9781126, 0.0525272, 0.2013371)),
    ('V28-0175','屋面平台',220.10047,739.5497,-0.0025409,
     (1.100362, 0.691441, 4.704483),
     (0.007804, 0.9999544, -0.0055007, -0.1526057, -0.0042454, -0.988278, -0.9882563, 0.0085519, 0.1525656)),
    ('V28-0190','两级折栅',223.10026,739.5497,-0.0025409,
     (-0.608552, 0.474208, 5.332121),
     (-0.0240057, 0.9996882, -0.0068736, 0.0955821, -0.0045489, -0.9954112, -0.995132, -0.0245525, -0.0954431)),
    ('V28-0203','门扣',225.70006,739.5497,-0.0025409,
     (-3.203457, -0.220288, 5.3529),
     (0.1029093, 0.9945686, -0.0155897, 0.0639766, -0.0222585, -0.9977031, -0.9926312, 0.1016755, -0.0659198)),
    ('V30-0018','回望平台',2.63324,739.6100,-0.0086600,
     (1.120332, 0.622344, 4.93849),
     (-0.1994555, -0.9784888, 0.0526982, -0.5153662, 0.0590083, -0.8549361, 0.8334358, -0.1976806, -0.5160496)),
    ('V31-0019','下层推窗',4.86514,1101.0000,0.0170000,
     (0.153231, 1.27077, 1.27029),
     (-0.2673635, -0.9621872, 0.0520816, -0.3654728, 0.0512467, -0.9294102, 0.8915976, -0.2675248, -0.3653548)),
)
FILM = ('V28-0105','V28-0139','V28-0153','V28-0164','V28-0024','V28-0061',
        'V28-0092','V30-0018','V28-0135','V28-0148','V28-0190','V28-0203','V31-0019')


def cameras():
    result = {}
    for key,label,t,f,k,center,r in SHOTS:
        rotation = [list(r[i:i+3]) for i in (0,3,6)]
        result[key] = dict(label=label,video=key[:3],t=t,frame=int(key[4:]),
                           C=[x+y for x,y in zip(center,ORIGIN)],R=rotation,
                           size=[1280,720],radial=k,K=[[f,0,640],[0,f,360],[0,0,1]])
    return result


def add_views(st):
    shots = cameras()
    st.s.render.resolution_x,st.s.render.resolution_y = 1680,945
    for frame,key in enumerate(FILM,1):
        rec = shots[key]
        o = st.view(rec['label'],frame,(0,0,1),(1,0,1),rec['K'][0][0]*36/1280)
        o.data.sensor_width = 36
        r = Matrix(rec['R']).transposed().to_4x4()
        o.matrix_world = Matrix.Translation(rec['C']) @ r @ Matrix.Diagonal((1,-1,-1,1))
        o['HZ2_片段'] = rec['video']
        o['HZ2_参考秒'] = rec['t']
        o['HZ2_画幅'] = '16:9'
    for i,(key,eye,target,lens) in enumerate((
            ('四层楼牌正视',(-1.057,.082,2.298),(WEST,.082,2.341),48),
            ('嵌条近看',(-.299,-.741,.571),(.018,-.888,.159),44),
            ('转弯处',(-.785,-1.537,1.434),(.882,.047,1.082),27),
            ('平台窗台',(3.847,-.131,MID+.914),(4.919,-.722,MID+.613),24),
            ('横栏端头',(1.288,.981,TOP+.954),(.006,.021,TOP+.853),38)
    ),len(FILM)+1):
        st.view(key,i,eye,target,lens)
    st.s['HZ2_路段'] = '外廊至屋面闭栅。另含下行半跑、转角窗切口和门外可见屋砖。'
    st.s['HZ2_旧窗差异'] = '圆窗净半径约0.65、交点相对四层高6.33米。保留总图旧开口。'

def lighting(st):
    # Separate study-only lights. Simulate the broad diffuse wash visible in V28.
    for label,p,axis,size,depth,power,tint in (
            ('平台天光',(BAY+.13,0.,3.49),(-1.,0.,-.184),2.8,2.25,196.,(.916,.945,1.)),
            ('下层窗光',(BAY+.13,0.,-.271),(-1.,0.,-.11),2.6,2.2,84.,(.871,.927,1.)),
            ('梯口漫反射',(-.712,-.231,2.905),(0.,0.,-1.),1.21,1.56,33.,(1.,.919,.826)),
            ('顶层反光',(-2.852,0.,7.34),(0.,0.,-1.),2.62,2.34,157.,(1.,.948,.892)),
            ('廊外天光',(-6.52,-4.69,2.204),(0.,1.,-.31),7.09,1.27,132.,(.918,.957,1.))):
        lamp = d.lights.new(KEY+label,'AREA')
        lamp.shape = 'RECTANGLE'
        lamp.size,lamp.size_y = size,depth
        lamp.color,lamp.energy = tint,power
        ob = d.objects.new(KEY+label,lamp)
        ob.matrix_world = BASIS @ Matrix.Translation(p) @ Vector(axis).to_track_quat('-Z','Y').to_matrix().to_4x4()
        ob['HZ2_依据'] = '仅供独立场景预览，可按组关闭。亮度与色温为估计。'
        st.group('预览补光').objects.link(ob)


def apply():
    st = Study(TITLE,KEY,BASIS,False,NOTE)
    m = Palette()
    slabs(st,m)
    flights(st,m)
    stair_walls(st,m)
    oculus(st,m)
    overhead(st,m)
    stair_bay(st,m,MID,'上层')
    stair_bay(st,m,-MID,'下层')
    roof_exit(st,m)
    service(st,m)
    corridor_end(st,m)
    hallway(st,m)
    rose_baskets(st,m)
    lighting(st)
    add_views(st)
    return st.record()


def route_lines():
    """Center lines in study metres. Each piece has a constant transverse axis."""
    base = [(END+.264,-3.204,0.),(-1.14,-3.204,0.)]
    up = [(-1.14,-.895,0.),(-.145,-.895,0.)]
    up.extend(((i+.5)*G,-.895,(i+1)*R) for i in range(COUNT))
    up.append((4.156,-.895,MID))
    back = [(4.156,.891,MID),(RUN+.145,.891,MID)]
    back.extend((RUN-(i+.5)*G,.891,MID+(i+1)*R) for i in range(COUNT))
    back.append((-1.195,.891,TOP))
    roof = [(-1.195,0.,TOP),(GATE+.76,0.,TOP),
            (GATE+.465,0.,TOP+.152),(GATE+.198,0.,TOP+.304)]
    lower = [(-1.14,.891,0.),(-.145,.891,0.)]
    lower.extend(((i+.5)*G,.891,-(i+1)*R) for i in range(COUNT))
    lower.append((4.156,.891,-MID))
    return (base,[base[-1],up[0]],up,[up[-1],back[0]],back,[back[-1],roof[0]],roof,
            [up[0],lower[0]],lower)


def verify():
    # Refresh local-to-world transforms after the file reopens in 24 or 31.
    sc = activate('57')
    require(sc.name==TITLE,'Wrong roof study')
    check_views(sc,KEY,range(1,len(FILM)+6))
    meshes = [ob for ob in sc.objects if ob.type=='MESH']
    require(sum(o.type=='LIGHT' for o in sc.objects)==5,'Roof study lighting')
    require(len(meshes)==46 and all(ob.name.startswith(KEY) and list(ob.users_scene)==[sc]
            for ob in sc.objects),'Shared or incomplete teaching study')
    cast = tree(meshes,BASIS)
    samples = 0
    max_jump = 0.
    headroom = 10.
    for k,line in enumerate(route_lines()):
        transverse = Vector((1,0,0) if k in (1,3,5,7) else (0,1,0))
        for offset in (-.575,-.29,0.,.29,.575):
            last = None
            for p,q in zip(line,line[1:]):
                a,b = Vector(p),Vector(q)
                n = max(1,ceil((b-a).length/.029))
                for j in range(n+1):
                    at = a.lerp(b,j/n)+transverse*offset
                    foot,normal,_,_ = cast.ray_cast(at+Vector((0,0,.237)),(0,0,-1),.466)
                    require(foot is not None and abs(foot.z-at.z)<.114 and normal.z>.78,
                            ('Missing tread',k,offset,tuple(at),foot))
                    if j==n or j==0:
                        require(abs(foot.z-at.z)<.005,('Measured step height',k,j,tuple(foot)))
                    if last is not None:
                        max_jump = max(max_jump,abs(last-foot.z))
                    last = foot.z
                    _,_,_,h = cast.ray_cast(foot+Vector((0,0,.011)),(0,0,1),9.98)
                    if h is not None:
                        headroom = min(headroom,h+.011)
                        require(h>2.012,('Low soffit',k,offset,tuple(foot),h))
                    samples += 1
    require(.157<=max_jump<.165 and samples>3750,'Stair rise or coverage')
    # The gate closes the view. The circular opening has clear quadrants,
    # with two opaque crossing bars in front of the glass.
    for u in (-.24,.24):
        for t in (-.24,.24):
            p = (2.76,u,6.329+t)
            a = cast.ray_cast(p,(1,0,0),.86)[0]
            require(a is not None and 3.34<a.x<3.37,'Oculus pane')
    for u,t in ((0.,.24),(.24,0.)):
        a = cast.ray_cast((2.76,u,6.329+t),(1,0,0),.86)[0]
        require(a is not None and 3.25<a.x<3.28,'Oculus frame')
    for z in (-MID,MID):
        for dz in (.269,.536,.764,1.022,1.162):
            a = cast.ray_cast((4.57,.276,z+dz),(1,0,0),.65)[0]
            require(a is not None and 4.86<a.x<4.921,'Low rail')
    for i in range(14):
        y = -.865+.0555+i*(1.73-.111)/13
        a = cast.ray_cast((GATE+.389,y,TOP+.995),(-1,0,0),.57)[0]
        require(a is not None and abs(a.x-GATE)<.06,'Gate bar')
    require(len(sc.objects[KEY+'西上·双菱防滑条'].data.vertices)==3648,'Metal tread inserts')
    return dict(meshes=len(meshes),lights=5,views=len(FILM)+5,risers=[12,12,2],lower=12,
                samples=samples,half_width=.575,highest_rise=round(max_jump,5),
                headroom=round(headroom,4),source_views=len(SHOTS))
