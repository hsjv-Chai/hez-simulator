# SPDX-License-Identifier: GPL-3.0-or-later
"""Locally editable seating, shelves and planted containers for scene 47."""
from math import sin, cos, pi, tau, sqrt
from random import Random
from mathutils import Matrix, Vector

from kit import Shape
from survey_parts import beam, ball, colour, grain, place, transform, section

Z=Vector((0,0,1))
X=Vector((1,0,0))
Y=Vector((0,1,0))
TABLE=(4.526,-2.451)
TOP=.763
TRAY=(4.696,-2.403)
ORCHID='长桌方盘和兰花'
WIDTH=1.028
LENGTH=2.956
MEALS='十八块浅木面和交叉桌腿'
BENCH='九条弧背三人椅'
SIDE='扶手单椅'
TEA='双层长茶几'
# Each seat is independent. The middle chairs on the south side are pushed
# farther under the table, and the western places are offset from the ends.
CHAIRS=((3.856,-1.676,-.042),(4.519,-1.712,-.026),(5.162,-1.724,.019),
        (5.781,-1.688,.04),(3.746,-2.954,pi-.064),(4.49,-2.969,pi-.058),
        (5.169,-2.997,pi-.045),(5.814,-3.21,pi+.029),
        (2.791,-2.513,pi*.5+.037),(6.169,-2.465,-pi*.5+.066))
LOUNGE=((-2.412,-1.925,pi*.5,1.779),(-1.394,-4.043,pi,.732),
        (.078,-4.031,pi,.732))
SHELVES=((-1.089,-4.982),(3.094,-5.026),(5.613,-5.003))


def _finish(m,weight,rough):
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Coat Weight'].default_value=weight
    b.inputs['Coat Roughness'].default_value=rough


def _pigments(key):
    values={
        '橡木':((.556,.293,.121),.402),'织带':((.588,.578,.544),.672),
        '包边':((.833,.804,.744),.519),'骨架':((.496,.475,.413),.345,.33),
        '螺栓':((.33,.307,.265),.241,.714),'脚垫':((.09,.075,.059),.644),
        '榉木':((.392,.148,.045),.416),'横档':((.194,.064,.026),.433),
        '侧条':((.116,.042,.019),.516),'金棕':((.369,.083,.022),.325),
        '背板':((.451,.076,.019),.239),'扶手':((.454,.067,.012),.217),
        '坐条':((.498,.086,.016),.274),'台面':((.602,.089,.009),.198),
        '框脚':((.318,.051,.012),.297),'木架':((.092,.041,.019),.603),
        '棕枝':((.107,.064,.029),.866),'花土':((.025,.015,.007),.931),
        '黑砂':((.027,.022,.017),.523),'陶白':((.778,.755,.658),.309),
        '粉绿':((.337,.423,.265),.312),'铁艺':((.156,.176,.152),.52,.57),
        '墨绿':((.021,.073,.046),.42),'青铜':((.129,.153,.068),.411,.37),
        '靛蓝':((.011,.054,.106),.234),'红盘':((.256,.035,.012),.281),
        '苔绿':((.099,.181,.038),.778),'花蕊':((.88,.374,.033),.37),
        '兰粉':((.818,.272,.362),.46),'兰白':((.948,.684,.649),.453),
        '兰心':((.641,.027,.084),.343),'浅岩':((.388,.331,.273),.782),
        '花根':((.496,.474,.274),.627),'青花':((.007,.025,.212),.253),
        '纸灰':((.682,.635,.535),.738)}
    p={k:colour(key+k,*v) for k,v in values.items()}
    for i,f in enumerate((.943,1.,1.047)):
        p['面'+str(i)]=colour(key+'面'+str(i),(.463*f,.258*f,.113*f),.481)
    for k in ('面0','面1','面2','橡木','包边','织带','榉木','横档','侧条',
              '金棕','背板','扶手','坐条','台面','框脚','棕枝','花土','木架','苔绿','浅岩','花根'):
        if k in ('织带','包边','花土','苔绿','棕枝','花根','浅岩'):
            grain(p[k],329 if k in ('织带','包边') else 56,.00078,.211)
        else:
            axis=(.056,1.,1.) if k in ('台面','坐条','横档') else (
                  (1.,.052,1.) if k.startswith('面') or k in ('扶手','橡木') else (1.,1.,.06))
            grain(p[k],39,.00031,.27,axis)
    for k in ('背板','坐条','台面','扶手','金棕','框脚'):
        _finish(p[k],.348,.162)
    for k in ('墨绿','陶白','靛蓝','粉绿','红盘','青花'):
        _finish(p[k],.281,.203)
    _greenery(key,p)
    return p


def _loft(g,rings,m):
    n=len(rings[0])
    vs=[tuple(pt) for ring in rings for pt in ring]
    fs=[(k+i,k+(i+1)%n,k+(i+1)%n+n,k+i+n)
        for k in range(0,len(vs)-n,n) for i in range(n)]
    fs.extend((tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))))
    g.solid(vs,fs,m,range(len(fs)-2))


def _round(w,d,r,n=3):
    r=min(r,w*.486,d*.486)
    return [(a*(w*.5-r)+r*cos(t),b*(d*.5-r)+r*sin(t))
            for j,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
            for i in range(n+1) for t in ((j+i/n)*pi*.5,)]


def _slab(g,x,y,z,w,d,h,r,m,b=.003,edge=None):
    b=min(b,h*.435,r*.52)
    rings=[[(x+i,y+j,v) for i,j in _round(w-2*sh,d-2*sh,r-sh)]
           for sh,v in ((b,z-h*.5),(b*.236,z-h*.5+b*.324),(0.,z-h*.5+b),
                        (0.,z+h*.5-b),(b*.236,z+h*.5-b*.324),(b,z+h*.5))]
    start=len(g.indices)
    _loft(g,rings,m)
    if edge is not None:
        n=len(rings[0])
        if edge not in g.mats:
            g.mats.append(edge)
        g.indices[start+3*n:start+5*n]=[g.mats.index(edge)]*(2*n)


def _moulding(g,pts,w,d,r,m,across=X):
    # Rounded rectangular section transported around the crest and arm bends.
    pts=[Vector(p) for p in pts]
    cross=_round(w,d,r,2)
    rings=[]
    for i,pt in enumerate(pts):
        tangent=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        u=(across-tangent*across.dot(tangent)).normalized()
        v=tangent.cross(u)
        rings.append([pt+u*a+v*b for a,b in cross])
    _loft(g,rings,m)


def _foot_cut(g,n,z):
    # Plane the lower end of the last beam or rod to the bearing surface.
    # Each pair of corresponding vertices lies on a longitudinal edge.
    for i in range(len(g.verts)-2*n,len(g.verts)-n):
        a,b=Vector(g.verts[i]),Vector(g.verts[i+n])
        g.verts[i]=tuple(a.lerp(b,(z-a.z)/(b.z-a.z)))


def _table(g,p):
    a,b=LENGTH*.5,WIDTH*.5
    for i in range(18):
        x=-a+(i+.5)*LENGTH/18
        _slab(g,x,0.,TOP-.014,LENGTH/18-.0052,WIDTH,.028,.0054,
              p['面'+str((i*7+i//5)%3)],.00253,p['榉木'])
        if i<17:
            g.box(x+LENGTH/36,0.,TOP-.023,.008,WIDTH-.004,.006,p['横档'])
    for s in (-1,1):
        g.box(0,s*(b-.043),TOP-.06,LENGTH-.018,.058,.083,p['骨架'])
        g.box(s*(a-.043),0,TOP-.06,.068,WIDTH-.139,.083,p['骨架'])
        for t in (-1,1):
            x=s*(a-.246)
            beam(g,(x,t*(b-.106),.012),(x,-t*(b-.118),TOP-.075),
                 .073,.065,p['骨架'],X)
            _foot_cut(g,4,.022)
            g.box(x,t*(b-.118),.013,.077,.111,.026,p['脚垫'])
        g.rod((x-.043,0,.352),(x+.043,0,.352),.022,p['螺栓'],12)
    g.box(0.,0.,.351,LENGTH-.544,.062,.078,p['骨架'])
    for i in range(-2,3):
        g.box(i*.471,0.,TOP-.055,.039,WIDTH-.142,.052,p['骨架'])


def _fabric(g,p,base,end,w,bulge):
    # A pair of tensioned fabric panels with rolled seams, hung between
    # angled, powder-coated side rails. Do not fill the gap under the back.
    a,b=Vector(base),Vector(end)
    direction=(b-a).normalized()
    normal=X.cross(direction)
    rings=[]
    for i in range(13):
        k=i/12
        x=w*(k-.5)
        curve=bulge*sin(pi*k)
        ring=[]
        for j,s in ((0.,-.004),(1.,-.004),(1.,.004),(0.,.004)):
            ring.append(a.lerp(b,j)+X*x+normal*(s+curve))
        rings.append(ring)
    _loft(g,rings,p['织带'])
    for off in (-1.,1.):
        x=X*off*(w*.5-.011)
        beam(g,a+x,b+x,.015,.011,p['包边'],X)
    for pos in (a,b):
        pts=[pos+X*((i/10-.5)*w)+normal*(bulge*sin(pi*i/10)) for i in range(11)]
        _moulding(g,pts,.014,.013,.004,p['包边'],direction)


def _dining_chair(g,p):
    for s in (-1,1):
        x=s*.24
        toe=(x,-.217,.012)
        knee=(x,-.187,.627)
        rear=(x,.221,.012)
        back=(x,.176,.449)
        top=(x,.246,.883)
        beam(g,toe,knee,.033,.031,p['骨架'],X)
        beam(g,rear,back,.032,.031,p['骨架'],X)
        _moulding(g,[back,(x,.185,.56),(x,.212,.745),top],.031,.034,.005,p['骨架'])
        beam(g,(x,-.229,.434),back,.03,.033,p['骨架'],X)
        _slab(g,x,.003,.633,.047,.439,.033,.006,p['橡木'],.003)
        for t in (toe,rear):
            g.box(t[0],t[1],.01,.033,.033,.02,p['脚垫'])
        for j in (-.185,.192):
            g.rod((x+s*.014,j,.437),(x+s*.018,j,.437),.0065,p['螺栓'],8)
    for y,z in ((-.207,.429),(.166,.444),(.191,.525),(.246,.873)):
        g.box(0,y,z,.476,.019,.023,p['骨架'])
    _fabric(g,p,(0,-.219,.449),(0,.176,.464),.464,-.013)
    _fabric(g,p,(0,.188,.512),(0,.247,.879),.464,-.014)


def _bench(g,p,w):
    # Local front faces -Y. Three vertical splats per seat and a common
    # rolled crest. The outside stile bends continuously into each arm.
    count=3 if w>1 else 1
    a=w*.5-.041
    for s in (-1,1):
        x=s*a
        for y in (-.291,.225):
            _slab(g,x,y,.18,.071,.074,.36,.009,p['框脚'],.004)
        _moulding(g,[(x,-.292,.225),(x,-.292,.437),(x,-.286,.49),
                     (x,-.263,.516),(x,-.216,.524),(x,.231,.524)],
                   .066,.064,.012,p['金棕'])
        _moulding(g,[(x,-.336,.571),(x,-.322,.577),(x,-.276,.581),
                     (x,-.202,.588),(x,-.084,.594),(x,.004,.608),
                     (x,.077,.631),(x,.134,.665),(x,.168,.715),(x,.186,.779),
                     (x,.196,.848)],.083,.057,.021,p['扶手'])
        ball(g,x,-.336,.571,.041,.016,.027,p['扶手'],12,6,.71)
        g.box(x,-.204,.547,.032,.042,.058,p['框脚'])
        g.box(x,.055,.566,.033,.044,.109,p['框脚'])
        beam(g,(x,.222,.3),(x,.176,.708),.063,.052,p['金棕'],X)
        g.box(0.,s*.262,.285,w-.09,.067,.087,p['框脚'])
    pts=[(-a,.196,.811)]
    for i in range(9):
        t=pi-i*pi/16
        pts.append((-a+.104+.104*cos(t),.198+.013*sin(t),.847+.104*sin(t)))
    for i in range(9):
        t=pi*.5-i*pi/16
        pts.append((a-.104+.104*cos(t),.198+.013*sin(t),.847+.104*sin(t)))
    pts.append((a,.196,.811))
    _moulding(g,pts,.057,.066,.019,p['扶手'],Y)
    for s in (-1,1):
        _slab(g,0,s*.248,.336,w-.17,.063,.046,.013,p['金棕'],.007)
    for j in range(count):
        u=(w-.16)/count
        c=(j-(count-1)/2)*u
        for i in range(10):
            y=-.224+.046*i
            z=.356-.013*sin(pi*i/9)
            _slab(g,c,y,z,u-.036,.042,.029,.006,p['坐条'],.003)
        for i in (-1,0,1):
            x=c+i*u*.281
            _moulding(g,[(x,.208,.327),(x,.183,.427),(x,.162,.534),
                         (x,.159,.605),(x,.177,.737),(x,.208,.92),(x,.208,.936)],
                      .095 if i==0 else .077,.031,.008,
                      p['背板' if i==0 else '金棕'])
    for i in range(count+1):
        _slab(g,(w-.17)*(i/count-.5),0,.348,.043,.554,.04,.008,p['金棕'],.004)


def _coffee(g,p,w,d):
    _slab(g,0,0,.443,w,d,.043,.027,p['台面'],.008)
    _slab(g,0,0,.423,w-.022,d-.023,.029,.021,p['金棕'],.006)
    x,y=w*.5-.046,d*.5-.049
    for s in (-1,1):
        for t in (-1,1):
            _slab(g,s*x,t*y,.209,.061,.061,.418,.009,p['框脚'],.004)
        g.box(0,s*y,.131,2*x,.053,.038,p['金棕'])
        g.box(s*x,0,.131,.051,2*y,.038,p['金棕'])
    n=19 if w>.8 else 9
    for i in range(n):
        _slab(g,-x+2*x*(i+.5)/n,0.,.144,1.09*x/n,2*y,.024,.004,p['侧条'],.002)


def seating(st,p):
    g=Shape()
    _table(g,p)
    st.add('餐桌',MEALS,transform(g,place(*TABLE,0.)),(*TABLE,0.))
    for i,(x,y,a) in enumerate(CHAIRS,1):
        g=Shape()
        _dining_chair(g,p)
        st.add('餐椅','餐椅 %02d'%i,transform(g,place(x,y,0.,a)),(x,y,0.))
    for i,(x,y,a,w) in enumerate(LOUNGE):
        g=Shape()
        _bench(g,p,w)
        st.add('木椅',BENCH if not i else SIDE+str(i),
               transform(g,place(x,y,0.,a)),(x,y,0.))
    for x,y,a,w,d,label in ((-1.372,-1.988,pi*.5,1.151,.629,TEA),
                            (-.611,-4.044,0.,.553,.548,'双层边几')):
        g=Shape()
        _coffee(g,p,w,d)
        st.add('木椅',label,transform(g,place(x,y,0.,a)),(x,y,0.))


def shelves(st,p,key):
    g=Shape()
    x,y=2.444,-.269
    w,d=1.145,.363
    for s in (-1,1):
        for t in (-1,1):
            _slab(g,x+s*w/2,y+t*d/2,.507,.031,.036,1.014,.007,p['榉木'])
        _slab(g,x+s*w/2,y,1.012,.032,d+.03,.038,.009,p['榉木'])
        for t in (-1,1):
            g.box(x+s*w/2,y+t*.064,.533,.022,.037,.953,p['榉木'])
    for level in (.051,.365,.706):
        _slab(g,x,y,level,w+.034,d+.034,.023,.007,p['榉木'])
        g.box(x,y+d/2,level+.101,w,.021,.037,p['横档'])
        for side in (-1,1):
            g.box(x+side*w/2,y,level-.013,.023,d,.046,p['榉木'])
    g.box(x,y+d/2,1.012,w,.024,.038,p['榉木'])
    st.add('书架','三层矮书架',g,(x,y,0.))
    # Plain jackets only. No image textures, lettering or source documents.
    m=[colour(key+'书衣'+str(i),c,.71) for i,c in enumerate((
        (.113,.197,.202),(.476,.272,.125),(.743,.692,.572),(.164,.254,.367),
        (.403,.482,.375),(.08,.077,.074),(.608,.471,.313),(.422,.136,.071)))]
    rng=Random(1028)
    cover=Random(3947)
    g=Shape()
    def book(point,angle,width,height,depth):
        R=Matrix.Rotation(angle,3,'Y')
        material=rng.choice(m)
        layers=[(0,0,height/2,width-.003,depth-.004,height-.005,p['纸灰']),
                (0,-depth/2,height/2,width,.004,height,material),
                (width/2,0,height/2,.002,depth,height,material),
                (-width/2,0,height/2,.002,depth,height,material)]
        # Abstract blocks of colour preserve the change of scale at the
        # end of the shelf. They carry no glyphs or identifying artwork.
        ink=m[2] if material in (m[0],m[3],m[5],m[7]) else m[0]
        for rel,scale in ((.148,.107),(.81,.019),(.85,.009)):
            if cover.random()>.69:
                continue
            layers.append((0,-depth/2-.0024,rel*height,width+.0008,.001,height*scale,ink))
        if cover.random()<.686:
            for side in (-1,1):
                layers.append((side*(width/2+.0013),0.,.167*height,.001,depth,.224*height,ink))
        for dx,dy,dz,b,h,l,mat in layers:
            vs=[tuple(point+R@Vector((dx+i*b/2,dy+j*h/2,dz+k*l/2))) for k in (-1,1)
                for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
            g.solid(vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),
                        (2,3,7,6),(3,0,4,7)],mat)
    for a,b,z,tilt in ((1.907,2.29,.063,.032),(2.371,2.904,.063,.245),
                       (1.919,2.324,.377,.03),(1.91,2.273,.718,.172),
                       (2.482,2.968,.718,-.358)):
        xx=a
        while True:
            w0=rng.uniform(.012,.04)
            if xx+w0>=b:
                break
            book(Vector((xx+w0/2,y+.009+rng.uniform(-.028,.034),
                         z+abs(sin(tilt))*w0/2)),tilt,w0,rng.uniform(.179,.281),rng.uniform(.164,.235))
            xx+=w0/cos(tilt)+.0037
    for centre in (2.515,2.813):
        z=.377
        for j in range(rng.randint(3,6)):
            h=rng.uniform(.017,.035)
            book(Vector((centre-.116+rng.uniform(-.017,.016),y+rng.uniform(-.046,.027),
                         z+h/2+.00146)),pi/2,h,rng.uniform(.207,.258),rng.uniform(.143,.203))
            z+=h+.002
    st.add('书架','随架素色书脊',g,note='按日常阅读区示意，书名、实际书目和数量均不复刻。')
    for i,(x,y) in enumerate(SHELVES):
        g=Shape()
        for s in (-1,1):
            a=x+s*.361
            beam(g,(a,y-.178,0.),(a,y-.178,.983),.029,.039,p['横档'],X)
            beam(g,(a,y+.252,.0076),(a,y-.167,.973),.032,.038,p['横档'],X)
        for j,z in enumerate((.088,.446,.788)):
            d=.462-j*.071
            b=y-.145+d/2
            for k in (-1,1):
                g.box(x,b+k*(d-.022)/2,z,.756,.026,.035,p['侧条'])
                g.box(x+k*.361,b,z,.029,d,.035,p['横档'])
            for k in range(16):
                g.box(x+(k-7.5)*.043,b,z+.024,.025,d,.013,p['横档'])
            g.box(x,y-.17,z+.118,.738,.032,.038,p['横档'])
        st.add('木架','折叠花架 '+str(i+1),g,(x,y,0.))


def _greenery(key,p):
    # Closed blades with a paler lower face. A thin exit layer keeps light
    # crossing the lamina from being attenuated twice. No image assets.
    colors=(
        ('阴叶',(.014,.071,.026)),('深叶',(.024,.125,.038)),
        ('透叶',(.044,.192,.072)),('新叶',(.095,.294,.084)),
        ('黄绿',(.201,.292,.059)),('背绿',(.078,.194,.086)),
        ('亮背',(.188,.349,.096)),('红苞',(.607,.039,.091)),
        ('霞红',(.723,.1,.19)),('胭脂',(.342,.012,.038)))
    for name,rgb in colors:
        m=p[name]=colour(key+name,rgb,.407)
        grain(m,72,.00034,.435)
        t=m.node_tree
        bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
        field=t.nodes.new('ShaderNodeTexNoise')
        field.location=(-476,-720)
        field.inputs['Scale'].default_value=9.1
        field.inputs['Detail'].default_value=3.6
        tc=next(n for n in t.nodes if n.type=='TEX_COORD')
        t.links.new(tc.outputs['Object'],field.inputs['Vector'])
        var=t.nodes.new('ShaderNodeValToRGB')
        var.location=(-223,-720)
        for k,(position,tint) in enumerate(((.317,(.472,.511,.498,1.)),
                                            (.719,(1.43,1.391,1.213,1.)))):
            var.color_ramp.elements[k].position=position
            var.color_ramp.elements[k].color=tint
        t.links.new(field.outputs['Fac'],var.inputs[0])
        tone=t.nodes.new('ShaderNodeMixRGB')
        tone.location=(132,241)
        tone.blend_type='MULTIPLY'
        tone.inputs[0].default_value=.823
        base=bs.inputs['Base Color']
        t.links.new(base.links[0].from_socket,tone.inputs[1])
        t.links.new(var.outputs[0],tone.inputs[2])
        t.links.new(tone.outputs[0],base)
        bs.location=(399,166)
        bs.inputs['Specular IOR Level'].default_value=.358
        bs.inputs['Coat Weight'].default_value=.184
        bs.inputs['Coat Roughness'].default_value=.223
        out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
        thin=t.nodes.new('ShaderNodeBsdfTranslucent')
        thin.location=(130,-213)
        thin.inputs[0].default_value=tuple(min(.86,x*1.83) for x in rgb)+(1.,)
        blend=t.nodes.new('ShaderNodeMixShader')
        blend.location=(721,93)
        blend.inputs[0].default_value=.21
        t.links.new(bs.outputs[0],blend.inputs[1])
        t.links.new(thin.outputs[0],blend.inputs[2])
        side=t.nodes.new('ShaderNodeNewGeometry')
        side.location=(416,-682)
        clear=t.nodes.new('ShaderNodeBsdfTransparent')
        clear.location=(733,-229)
        once=t.nodes.new('ShaderNodeMixShader')
        once.location=(992,74)
        t.links.new(side.outputs['Backfacing'],once.inputs[0])
        t.links.new(blend.outputs[0],once.inputs[1])
        t.links.new(clear.outputs[0],once.inputs[2])
        out.location=(1252,74)
        t.links.new(once.outputs[0],out.inputs[0])
    p['叶脉']=colour(key+'叶脉',(.202,.346,.095),.495)


def _skin(g,rows,m,back,thickness=.00056,holes=()):
    # Seal the free outer edges and the interior fenestrations. Each face
    # touches actual holes, so a leaf also casts a slotted shadow.
    w=len(rows[0])
    omit=set(holes)
    faces=[]
    edges={}
    for i in range(len(rows)-1):
        for j in range(w-1):
            if (i,j) in omit:
                continue
            k=i*w+j
            face=(k,k+w,k+w+1,k+1)
            faces.append(face)
            for a,b in zip(face,face[1:]+face[:1]):
                if (b,a) in edges:
                    del edges[b,a]
                else:
                    edges[a,b]=1
    pts=[v for row in rows for v in row]
    used=sorted(set(t for f in faces for t in f))
    remap={v:i for i,v in enumerate(used)}
    xyz=[pts[i] for i in used]
    n=len(xyz)
    count=len(faces)
    normals=[Vector((0,0,0)) for v in xyz]
    top=[]
    for face in faces:
        a,b,c,d=(remap[i] for i in face)
        top.append((a,b,c,d))
        direction=(xyz[c]-xyz[a]).cross(xyz[d]-xyz[b]).normalized()
        for i in (a,b,c,d):
            normals[i]+=direction
    underside=[pt-thickness*axis.normalized() for pt,axis in zip(xyz,normals)]
    # Keep the first corner of each quad when reversing its underside.
    # Opposite automatic diagonals can pierce the thin wall at a twist.
    if holes:
        # At a deep cut even the two Blender tessellators may choose
        # different diagonals. Lock the matching triangles there.
        top=[f for a,b,c,d in top for f in ((a,b,c),(a,c,d))]
        count=len(top)
        bottom=[(a+n,c+n,b+n) for a,b,c in top]
    else:
        bottom=[(a+n,d+n,c+n,b+n) for a,b,c,d in top]
    sides=[(remap[b],remap[a],remap[a]+n,remap[b]+n) for a,b in edges]
    k=len(g.indices)
    g.solid([tuple(v) for v in xyz+underside],top+bottom+sides,m,range(2*count))
    if back not in g.mats:
        g.mats.append(back)
    g.indices[k+count:k+count*2]=[g.mats.index(back)]*count


def _leaf(g,p,stem,az,reach,rise,bow,half,m,twist=.0,n=5,vein=False):
    span=Vector((cos(az),sin(az),0.))
    cross=Vector((-sin(az),cos(az),0.))
    rows=[]
    for i in range(n+1):
        t=i/n
        w=half*(.043+.957*sin(pi*t)**.74)
        mid=stem+span*(reach*t)+Z*(rise*t+bow*4.*t*(1.-t))
        side=(cross*cos(t*twist)+Z*sin(t*twist))*w
        rows.append((mid-side-Z*w*.263,mid,mid+side-Z*w*.263))
    _skin(g,rows,m,p['背绿'] if m in (p['阴叶'],p['深叶']) else m,
          min(.00064,half*.052))
    if vein:
        for j in range(n-1):
            g.rod(rows[j][1],rows[j+1][1],half*.017,p['叶脉'],5,half*.012)


def _tuft(g,p,rng,base,r,h,count,lance=False):
    for i in range(count):
        az=tau*(i*.618+rng.uniform(-.044,.044))
        phase=(i+.5)/count
        foot=base+Vector((r*.248*cos(az),r*.248*sin(az),0.))*phase
        reach=r*(.314+.713*phase)*rng.uniform(.824,1.14)
        up=h*(1.08-1.38*phase)*rng.uniform(.712,1.161)
        bow=h*(.171+.389*phase)*rng.uniform(.74,1.1)
        if lance:
            reach*=.863
            up=max(-base.z+.035,up-.13*h*phase)
            bow*=.968
        width=r*rng.uniform(.027,.049) if lance else r*rng.uniform(.129,.237)
        m=rng.choice([p['深叶'],p['透叶'],p['新叶'],p['阴叶']])
        _leaf(g,p,foot,az,reach,up,bow,width,m,rng.uniform(-1.,1.),
              6 if lance else 5,not lance and i%3==1)


def _pot(g,p,x,y,z,r,h,m,flared=True):
    # Turned profile with a lip and an actual inset soil level.
    radii=((.677,0.),(.735,.035),(.741,.147),(.94,.831),
           (1.02,.866),(1.,.987),(.88,.987),(.864,.851))
    if not flared:
        radii=((.634,0.),(.82,.067),(.984,.367),(.998,.673),
               (.868,.924),(.846,1.),(.758,1.),(.76,.86))
    rings=[[(x+r*a*cos(tau*i/16),y+r*a*sin(tau*i/16),z+h*b)
             for i in range(16)] for a,b in radii]
    _loft(g,rings,m)
    g.rod((x,y,z+h*.85),(x,y,z+h*.902),r*.855,p['花土'],16)
    return Vector((x,y,z+h*.901))


def _foliage_shelves(st,p):
    rng=Random(7329)
    for i,(x,y) in enumerate(SHELVES,1):
        g=Shape()
        for level,offsets,r in ((.1185,(-.186,.091),.089),(.4765,(-.064,),.087),
                                (.8185,(-.168,.151),.106)):
            for j,dx in enumerate(offsets):
                soil=_pot(g,p,x+dx,y+.097,level,r,r*1.105,p['粉绿' if level<.2 else '陶白'])
                if level<.2:
                    _red(g,p,rng,soil,.125,9)
                else:
                    _tuft(g,p,rng,soil,r*1.681,r*1.912,21)
        st.add('盆器','花架盆器 '+str(i),g,(x,y,0.))
    for i,(x,y,r,h) in enumerate(((-2.124,-4.879,.187,.373),
             (.164,-5.027,.185,.321),(2.068,-5.047,.192,.364),
             (4.054,-4.968,.19,.372),(6.568,-5.035,.191,.36),
             (-3.356,-1.953,.194,.343))):
        g=Shape()
        soil=_pot(g,p,x,y,0,r,h,p['墨绿'])
        _tuft(g,p,rng,soil,r*2.723,r*3.795,68,True)
        st.add('盆器','沿墙细叶 '+str(i+1),g,(x,y,0.))


def _monstera(g,p,rng,foot,base,tip,width,shade,turn):
    """Fan the lobes away from the midrib. Side cuts extend through the
    perimeter while the elliptical fenestrations are completely enclosed."""
    base,tip=Vector(base),Vector(tip)
    sprout=foot.lerp(base,.49)+Vector((-.026,.016,.035))
    g.rod(foot,sprout,.014,p['深叶'],8,.011)
    g.rod(sprout,base,.011,p['深叶'],8,.007)
    along=tip-base
    normal=Vector((-1.,turn,rng.uniform(.65,1.17)))
    side=normal.cross(along).normalized()
    normal=along.cross(side).normalized()
    rows=[]
    n,half=56,11
    cuts=[]
    for sign in (-1,1):
        centres=(7,14,22,30,38,45,51) if rng.random()>.45 else (8,17,25,34,43,50)
        cuts.append([(k+rng.choice((-1,0,1)),rng.uniform(.31,.496),
                      rng.uniform(.74,1.24)) for k in centres])
    holes=set()
    uv={}
    for sign in (-1,1):
        for k,depth,_ in cuts[int(sign>0)][:-1]:
            if rng.random()<(.094 if shade=='新叶' else .29):
                continue
            i=k-1
            count=3 if depth>.351 and k<39 else 2
            j=half+(1 if sign>0 else -count-1)
            b=i+rng.choice((2,3,3))
            r=j+count
            holes.update((a,c) for a in range(i,b) for c in range(j,r))
            # Project each hole boundary onto a slightly skewed oval.
            for a in range(i,b+1):
                for c in range(j,r+1):
                    u,v=(2*a-b-i)/(b-i),(2*c-r-j)/(r-j)
                    if abs(u)<1 and abs(v)<1:
                        continue
                    length=sqrt(u*u+v*v)
                    uv[a,c]=((i+b)/2+((b-i)*.5*u+sign*.313*v)/length,
                             (j+r)/2+.488*count*v/length)
    roll=rng.uniform(-.64,.64)
    phase=rng.uniform(.03,tau)
    def point(i,j):
        a,c=uv.get((i,j),(i,j))
        t=a/n
        u=(c-half)/half
        s=0 if u<0 else 1
        depth=min(1.,min(q+(1-q)*(abs(a-k)/3.64)**(.44*w) for k,q,w in cuts[s]))
        # Keep the oval holes and their bordering ribs on a constant
        # inner strip. Its outer radius is less than the deepest cut (.31),
        # so a lobe cannot fold back through the rim of a hole.
        tip_width=(.022+.978*sin(pi*t)**.599)*(1.319-.617*t)
        inside=.276
        q=(inside*abs(u)/.367 if abs(u)<.367 else
           inside+(depth-inside)*(abs(u)-.367)/.633)
        if u<0.:
            q=-q
        v=t+abs(q)**1.19*(.214*sin(t*pi)**.723-.321*(1.-t)**4)
        ripple=.061*sin(phase+a*.746)*q*q+.119*q*sin(phase+t*8.)
        ripple+=.026*sin(phase+a*.795)*abs(q)+.033*sin(phase+t*12.)*q*q
        curl=.266*sin(pi*t)-.418*abs(q)*tip_width+.197*q*q
        omega=(t-.311)*roll
        across=side*cos(omega)+normal*sin(omega)
        up=normal*cos(omega)-side*sin(omega)
        return base+along*v+across*(width*tip_width*q)+up*(width*(ripple+curl))
    for i in range(n+1):
        rows.append([point(i,j) for j in range(2*half+1)])
    _skin(g,rows,p[shade],p['背绿' if shade in ('深叶','阴叶') else '亮背'],.00081,holes)
    for i in range(0,n,4):
        a=rows[i][half]+normal*.0011
        b=rows[i+4][half]+normal*.0011
        g.rod(a,b,.0051-i*.000074,p['叶脉'],6,.0048-i*.000074)
    for s in (-1,1):
        before=1
        for k,_,_ in cuts[int(s>0)]:
            i=(before+k)//2
            before=k
            if any((i+dt,half+dx*s) in holes for dt in (-1,0) for dx in (1,2,3)):
                continue
            q=rows[i][half]+normal*.00131
            for j in range(1,8):
                end=rows[i][half+s*j]+normal*.001
                g.rod(q,end,.00241-j*.000216,p['叶脉'],5,.00219-j*.000216)
                q=end


def broad_leaves(st,p):
    g=Shape()
    rng=Random(471112)
    root=_pot(g,p,7.469,-2.498,0.,.238,.317,p['横档'])
    items=(
        ((7.426,-1.672,.858),(7.605,-1.104,1.094),.31,'阴叶',-.41),
        ((7.454,-1.633,.603),(7.330,-1.196,.391),.286,'深叶',-.26),
        ((7.458,-2.053,.486),(7.213,-1.867,.201),.188,'黄绿',-.26),
        ((7.165,-2.416,.755),(6.992,-2.536,.092),.325,'新叶',.19),
        ((7.432,-2.569,1.411),(7.198,-2.563,1.016),.273,'新叶',-.34),
        ((7.279,-2.253,1.357),(6.984,-1.766,1.026),.291,'透叶',-.17),
        ((7.256,-3.14,1.311),(6.989,-3.666,1.052),.279,'透叶',.34),
        ((7.344,-3.117,1.208),(7.146,-3.481,1.019),.203,'深叶',.18),
        ((7.061,-3.522,.891),(6.999,-3.708,.314),.265,'深叶',.37))
    for b,t,w,tint,bend in items:
        _monstera(g,p,rng,root,b,t,w*1.117,tint,bend)
    transform(g,place(.141,0.,0.))
    st.add('端墙花木','裂叶和穿孔叶脉',g,(7.61,-2.498,0.),
           note='按端墙高低三组阔叶拟合，叶片开裂与孔洞为形态近似。')


def _spray(g,p,rng,root,angle,rise,run,reach,count,light=False):
    f=Vector((cos(angle),sin(angle),0.))
    mid=root+f*run*.52+Z*rise*.67
    end=root+f*run+Z*rise
    t=max(.0024,reach*.05)
    g.rod(root,mid,t,p['棕枝'],6,t*.64)
    g.rod(mid,end,t*.64,p['棕枝'],6,.0017)
    for j in range(count):
        a=angle+j*2.44+rng.uniform(-.71,.71)
        b=rng.uniform(.27,1.)
        foot=mid.lerp(end,b)
        length=rng.uniform(.614,1.216)*reach
        tint=rng.choice(('新叶','亮背','透叶') if light else ('深叶','透叶','背绿','阴叶'))
        _leaf(g,p,foot,a,length,rng.uniform(-.537,.61)*length,.243*length,
              length*.321,p[tint],rng.uniform(-.81,.87),3)


def planters(st,p):
    rng=Random(12821)
    for i,(x,y,w,d) in enumerate(((-2.984,-4.063,1.111,1.117),(1.282,-4.118,1.092,1.115),
                                  (1.301,-.46,1.011,.663))):
        g=Shape()
        outline=_round(w,d,.296,10)
        rim=[]
        for a,b in zip(outline,outline[1:]+outline[:1]):
            count=max(1,round(((a[0]-b[0])**2+(a[1]-b[1])**2)**.5/.053))
            rim.extend([(a[0]+(b[0]-a[0])*j/count,a[1]+(b[1]-a[1])*j/count)
                        for j in range(count)])
        section(g,[(x+a*.987,y+b*.987) for a,b in outline],.001,.107,p['花土'])
        for j,(a,b) in enumerate(rim):
            if i==2 and b>.177 and abs(a)<.237:
                continue
            h=rng.uniform(.121,.192)
            g.rod((x+a,y+b,0.),(x+a,y+b,h),.024,p['横档' if j%3 else '侧条'],8)
            g.rod((x+a,y+b,h-.001),(x+a,y+b,h+.001),.021,p['榉木'],8)
            if j%2 or (i==2 and b>.17):
                continue
            pt=Vector((x+a*.83,y+b*.82,.103))
            for t in range(4):
                q=j+t*2.399
                v=pt+Vector((.058*cos(q),.052*sin(q),rng.uniform(.057,.15)))
                g.rod(pt,v,.0025,p['深叶'],4)
                for u in (q,q+2.2):
                    _leaf(g,p,v,u,.041,.016,.006,.023,
                          rng.choice((p['透叶'],p['新叶'],p['背绿'])),.27,3)
        for _ in range(87 if i<2 else 157):
            a,b=rng.uniform(-w*.422,w*.422),rng.uniform(-d*.429,d*.429)
            inside_post=(abs(a)<.317 and abs(b)<.306) if i<2 else (abs(a)<.22 and b>.182)
            if inside_post:
                continue
            q=rng.uniform(-pi,pi)
            v=Vector((x+a,y+b,rng.uniform(.161,.264)))
            g.rod((x+a,y+b,.105),v,.0029,p['深叶'],5)
            for az in (q,q+2.25,q+4.18):
                _leaf(g,p,v,az,.049,.022,.009,.028,
                      rng.choice((p['新叶'],p['背绿'],p['透叶'])),.19,3)
        st.add('柱脚','短木桩花池 '+str(i+1),g,(x,y,0.))
    g=Shape()
    rng=Random(39482)
    soil=_pot(g,p,5.186,-.389,0.,.18,.312,p['陶白'])
    g.rod((5.186,-.389,.022),(5.186,-.389,.041),.142,p['靛蓝'],20)
    g.rod((5.186,-.389,.268),(5.186,-.389,.278),.188,p['靛蓝'],20)
    # Two uneven cobalt bands on a faceted white vase. Fit the strips to
    # its actual turned profile to avoid floating marks between facets.
    def point(a,v,offset):
        radius=.18*(.741+.199*(v-.147)/.684)+offset
        return (5.186+radius*cos(a),-.389+radius*sin(a),.312*v)
    for j in range(16):
        for k,z in enumerate((.235,.47)):
            a,b=j*tau/16,(j+1)*tau/16
            def section_at(t):
                y=z+.024*sin(5*t)+.038*cos(3*t+k)
                width=.021+.094*(.5+.5*sin(t*4+k))**2
                return y,y+width
            la,ua=section_at(a)
            lb,ub=section_at(b)
            span=((a,la),(b,lb),(b,ub),(a,ua))
            g.shell([point(t,v,-.00012) for t,v in span],
                    [point(t,v,.00064) for t,v in span],p['青花'])
    _tuft(g,p,rng,soil,.357,.51,92)
    soil=_pot(g,p,6.312,-.402,0.,.156,.241,p['横档'])
    for j in range(33):
        _spray(g,p,rng,soil,j*2.399,rng.uniform(.315,.863),rng.uniform(.111,.261),.127,11)
    _tuft(g,p,rng,soil,.296,.418,15)
    st.add('盆器','隔断前两盆',g)
    g=Shape()
    x,y=7.447,-.509
    # Irregular driftwood legs carrying the raised pot at the brick corner.
    for j in range(7):
        a=2.399*j
        q=Vector((x+cos(a)*.303,y+sin(a)*.319,0.))
        v=Vector((x+.079*cos(a+.438),y+.069*sin(a+.438),.311))
        u=Vector((x+.12*cos(a),y+.117*sin(a),.84))
        g.rod(q,v,.023,p['横档'],8,.059)
        _foot_cut(g,8,0.)
        g.rod(v,u,.064,p['横档' if j%2 else '侧条'],8,.037)
    g.rod((x,y,.832),(x,y,.886),.222,p['榉木'],16)
    root=_pot(g,p,x,y,.886,.183,.28,p['粉绿'],False)
    a=root+Vector((-.026,.024,.228))
    g.rod(root,a,.026,p['木架'],8,.019)
    for j in range(21):
        az=j*2.399
        b=a+Vector((cos(az)*rng.uniform(.134,.293),sin(az)*rng.uniform(.136,.318),rng.uniform(.033,.413)))
        g.rod(a,b,.01,p['木架'],6,.006)
        for h in range(3):
            _spray(g,p,rng,b,az+2.19*h,rng.uniform(.056,.254),.091,.078,8)
    st.add('端墙花木','根雕架和高盆',g,(x,y,0.))
    g=Shape()
    # Curled wrought-iron stand at the lounge end of the opening.
    x,y=-1.616,-.409
    for j in range(3):
        a=tau*j/3
        f=Vector((cos(a),sin(a),0.))
        o=Vector((x,y,0.))
        b=o+f*.081+Z*.183
        g.rod(b,o+f*.133+Z*.466,.007,p['铁艺'],6)
        for reach,z in ((.084,.137),(.091,.1),(.102,.064),(.124,.033),
                        (.145,.012),(.163,.0076),(.184,.011),(.194,.022),
                        (.191,.039),(.179,.051),(.167,.047),(.161,.035)):
            c=o+f*reach+Z*z
            g.rod(b,c,.007,p['铁艺'],6)
            b=c
        toe=o+f*.163
        g.rod(toe,toe+Z*.009,.0092,p['铁艺'],8)
    g.rod((x,y,.454),(x,y,.472),.166,p['铁艺'],16)
    soil=_pot(g,p,x,y,.472,.138,.201,p['墨绿'])
    for j in range(83):
        az=j*2.399
        radius=rng.uniform(.117,.274)
        end=soil+Vector((cos(az)*radius,sin(az)*radius,rng.uniform(.106,.357)))
        g.rod(soil,end,.004,p['深叶'],5)
        _spray(g,p,rng,end,az,rng.uniform(-.682,.149),.057,.079,13,j%4!=0)
    # The longer trails drape in front of the stand, above its curled feet.
    for j in range(16):
        az=-pi*.81+j*.107
        start=soil+Vector((cos(az)*.264,sin(az)*.259,.164))
        g.rod(soil,start,.0036,p['深叶'],5)
        for k in range(rng.randrange(7,10)):
            next_pt=start+Vector((rng.uniform(-.018,.024),rng.uniform(-.025,.009),-.074))
            g.rod(start,next_pt,.0022,p['深叶'],5)
            for off in (-1,1):
                _leaf(g,p,next_pt,az+off*1.178,.064,-.019,.008,.023,
                      rng.choice((p['新叶'],p['透叶'],p['亮背'])),.276,3)
            start=next_pt
    soil=_pot(g,p,-2.398,-.379,0.,.174,.239,p['陶白'])
    _tuft(g,p,rng,soil,.344,.444,36)
    st.add('盆器','门边铁架和垂枝',g)


def _red(g,p,rng,root,r,n):
    for j in range(n):
        a=j*2.399
        f=Vector((cos(a),sin(a),0.))
        stem=root+f*r*rng.uniform(.23,.48)+Z*r*rng.uniform(.41,.936)
        g.rod(root,stem,.003,p['深叶'],5,.002)
        for k in range(4):
            angle=a+k*1.644
            length=r*rng.uniform(.384,.768)
            color=rng.choice(('红苞','霞红','胭脂')) if k else '阴叶'
            _leaf(g,p,stem if k else stem.lerp(root,.34),angle,length,
                  length*(.415-j/n),length*.181,length*.46,p[color],rng.uniform(-.44,.44),4)
        ball(g,*stem,.005,.005,.006,p['花蕊'],6,4)


def _orchid(g,p,c,angle,scale):
    """Five spreading segments, a raised column and a recurved lower lip."""
    normal=Vector((cos(angle),sin(angle),.33)).normalized()
    u=Z.cross(normal).normalized()
    v=normal.cross(u)
    for j,theta in enumerate((0.,2.32,-2.32,1.29,-1.29,pi)):
        along=v*cos(theta)+u*sin(theta)
        across=normal.cross(along)
        radius,half,lift=((.031,.011,-.003) if j<3 else
                          (.032,.017,.003) if j<5 else (.019,.008,.011))
        rows=[]
        for i in range(6):
            t=i/5
            w=half*(.051+.919*sin(t*pi)**.64)*(.77+.511*t)
            h=lift+.007*t-.006*sin(t*pi)-.011*t**3
            if j==5:
                h+=.011*sin(t*pi)
            mid=c+along*(t*radius*scale)+normal*h*scale
            rows.append([mid+scale*w*(across*k+normal*(k*k*.298)) for k in (-1,-.45,0.,.45,1.)])
        m=p['兰白' if j<3 else '兰粉' if j<5 else '兰心']
        _skin(g,rows,m,m,.00035)
    ball(g,*c,.007,.007,.006,p['兰白'],8,4)
    ball(g,*(c+normal*.009),.004,.004,.004,p['花蕊'],7,4)


def _orchid_tray(g,p,rng):
    # Local origin on the table. A narrow charcoal lip sits above a bed
    # of gravel, moss, exposed roots and two distinct plants.
    _slab(g,0.,0.,.0295,.449,.278,.059,.006,p['黑砂'],.003)
    _slab(g,0.,0.,.057,.426,.255,.009,.006,p['花土'])
    _slab(g,0.,0.,.061,.409,.225,.011,.021,p['苔绿'])
    for j in range(69):
        a=rng.uniform(-.182,.182)
        b=rng.uniform(-.094,.094)
        ball(g,a,b,.069,.024,.018,rng.uniform(.006,.018),p['苔绿'],7,4)
    for j in range(88):
        a=rng.uniform(-.208,.208)
        b=(-1 if j%2 else 1)*rng.uniform(.109,.124)
        ball(g,a,b,.061,.008,.005,rng.uniform(.003,.008),
             p['浅岩' if j%3 else '花土'],5,3)
    for x,y in ((-.164,-.046),(-.108,.067),(.043,-.088)):
        for j in range(3):
            ball(g,x+.016*j,y+.007*j,.074,.018,.024,rng.uniform(.016,.036),p['浅岩'],6,4,.667)
    seed=Vector((-.081,.003,.07))
    for j in range(23):
        phase=j/22
        a=j*2.399
        _leaf(g,p,seed,a,.055+phase*.127,.174-phase*.17,.034+phase*.061,.014+.007*phase,
              rng.choice((p['新叶'],p['黄绿'],p['亮背'])),rng.uniform(-1.,1.),8,j%3==0)
    orchid=Vector((.113,.012,.07))
    for j in range(7):
        a=2.399*j
        _leaf(g,p,orchid,a,.088+.036*rng.random(),.018+.032*rng.random(),.049,
              .034,p['深叶' if j%2 else '透叶'],.41,7,True)
    # Pale aerial roots drape on the moss instead of ending at the rim.
    for j in range(3):
        start=orchid+Z*.041
        for k in range(6):
            a=1.72+.69*j+sin(k*1.55)*.34
            end=start+Vector((cos(a)*.027,sin(a)*.018,-.019 if k<2 else -.001))
            g.rod(start,end,.0032,p['花根'],6,.0028)
            start=end
    for side in (-1,1):
        start=orchid
        stems=[]
        for k in range(1,8):
            a=k/7
            pt=orchid+Vector((side*.034*a-.012*sin(a*pi),side*.029*a,.298*a))
            g.rod(start,pt,.003,p['木架'],6,.0027)
            start=pt
            stems.append(pt)
        for j in range(4):
            a=side*(j*1.069+.36)+.37
            offset=Vector((cos(a)*.034,sin(a)*.028,.011-j*.016))
            centre=stems[-1]+offset
            g.rod(stems[-1-j//2],centre,.0018,p['棕枝'],6,.0014)
            _orchid(g,p,centre,a,1.-.067*j)
        bud=stems[-1]+Vector((.009,.011,.024))
        g.rod(stems[-1],bud,.0015,p['棕枝'],5)
        ball(g,*bud,.007,.007,.009,p['兰粉'],7,4)


def blooms(st,p):
    g=Shape()
    x,y=TRAY
    _orchid_tray(g,p,Random(471167))
    st.add('桌上花器',ORCHID,transform(g,place(x,y,TOP,.008)),(x,y,TOP))
    g=Shape()
    rng=Random(1167)
    x,y=-1.369,-1.979
    g.rod((x,y,.4645),(x,y,.484),.201,p['红盘'],24)
    g.rod((x,y,.481),(x,y,.495),.211,p['红盘'],24)
    root=_pot(g,p,x,y,.495,.168,.087,p['靛蓝'],False)
    _red(g,p,rng,root,.164,19)
    st.add('桌上花器','矮桌朱盘和红叶',g,(x,y,.465))
    g=Shape()
    root=_pot(g,p,-.611,-4.044,.4645,.109,.112,p['粉绿'],False)
    for j in range(16):
        _spray(g,p,rng,root,j*2.399,rng.uniform(-.046,.156),.119,.092,8,True)
    st.add('桌上花器','边几小盆',g,(-.611,-4.044,.465))


def install(st,key):
    p=_pigments(key)
    seating(st,p)
    shelves(st,p,key)
    blooms(st,p)
    planters(st,p)
    broad_leaves(st,p)
    _foliage_shelves(st,p)
