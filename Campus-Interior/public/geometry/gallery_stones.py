# SPDX-License-Identifier: GPL-3.0-or-later
"""Winter lakeside rock group. Local X is width, +Y faces the approach.

01347 and 01323 constrain the two crests and the slanted marker. 01328
constrains the low layered ledge. Hidden backs and dimensions are estimated.
"""
import random
from math import cos,sin,pi

import numpy as np
from mathutils import Vector

from kit import Shape
from gallery_bark import surface
from gallery_boughs import contour


def cut(a,b,w=.021):
    """Intersect two volumes with a narrow worn shoulder."""
    return np.maximum(a,b)+np.maximum(w-np.abs(a-b),0)**2*(.25/w)


def piece(*planes,w=.012):
    s=planes[0]
    for p in planes[1:]:
        s=cut(s,p,w)
    return s


def join(a,b,w=.032):
    return -cut(-a,-b,w)


def irregular(x,y,z,seed):
    # Folds and small fractures perturb the actual section, including the back.
    a=9*x+2*y+seed
    b=8*y+z-3*x
    c=6*z+3*x-7*y
    return (.022*np.sin(a)*np.cos(c)+.015*np.sin(b+c+seed)*np.cos(a*2+b)+
            .013*np.abs(np.sin(a*3-2*b-4*z))+.007*np.sin(b*4.3+3*c)*np.cos(4.3*a+1.3*c)+
            .006*np.sin(27*y-46*z+15*x)*np.cos(62*x-25*y-58*z))


def notch(s,u,v,z,c,r,skew,depth=.008):
    """A small, partly angular depression in a tilted bedding plane."""
    a,b,d=c
    i,j,k=r
    l,m,n=skew
    x=(u-a+l*(z-d))/i
    y=(v-b+m*(u-a))/j
    h=(z-d+n*(v-b))/k
    hole=(np.abs(x)**2.55+np.abs(y)**2.55+np.abs(h)**2.55)**.39216
    return cut(s,(1-hole)*min(r),depth)


def limestone(x,y,z):
    # In the 1347 sight line u grows towards the shorter left summit.
    # Its light rim folds down into the saddle before the taller rear spine.
    u=.891*x-.454*y
    v=.454*x+.891*y
    u=u+.015*np.sin(13*z+7*v)+.012*np.cos(19*v-7*z)
    v=v+.019*np.sin(9*u-10*z)+.011*np.sin(11*u+17*z)
    heel=piece(-z-.145,z-.425-.21*u,
              u-.387-.128*z,-u-.425+.079*z,
              v-.227-.13*u-.05*z,-v-.297+.14*u+.13*z,
              .72*v+.64*u-.392,-.54*u-.73*v-.364,
              -.71*u+.64*v-.343,-.79*v+.53*u-.324)
    high=piece(-z-.154-.118*u+.083*v,z-1.124-.69*u,z-.856+.851*u,
               -u-.584+.397*z,u+.038+.12*(z-.535),
               v-.324-.121*u-.173*z,-v-.292+.165*z-.063*u,
               .66*z-.31*u-.63*v-.728,-.66*u+.43*v+.43*z-.585,
               -v+.48*u+.109*z-.218,u+.633*v+.235*z-.197)
    low=piece(-z-.076,z-.692-.529*u,z-.977+.417*u+.079*v,
              u-.619+.306*z,u-.409-.186*z,
              -u-.132+.173*z+.037*v,
              v-.262-.18*u-.078*z,-v-.108-.276*u+.043*z,
              .671*u+.479*v+.116*z-.471,
              .876*u-.419*v+.208*z-.421,
              -.742*u+.84*v+.03*z-.229,
              .47*v+.81*z-.801,
              .21*u+.238*v-.596*z-.029)
    toe=piece(-z-.142,z-.177-.54*u,
              u-.419+.649*z,-u+.038+.013*z,
              v-.418+.19*u+.137*z,-v+.049-.112*u,
              .689*u+.687*v-.412,-u+.47*v-.098,
              .884*z-.91*v+.021)
    lip=piece(-z+.355,z-.783+.147*u-.103*v,
              u-.136+.097*z,-u-.013-.061*z,
              v-.401+.215*z+.28*u,-v+.023+.01*z,
              -.805*u+.60*v-.175,-.64*u+.494*v+.408*z-.482)
    s=join(join(join(heel,high,.043),low,.028),join(toe,lip,.023),.024)
    # A shallow pocket on the left peak, a notch in the neck, a worn toe.
    for center,radii,skew in (
          ((.284,.116,.857),(.053,.077,.093),(.14,.36,.135)),
          ((-.032,.279,.675),(.067,.08,.095),(-.29,.78,-.36)),
          ((.403,.28,.141),(.067,.069,.111),(-.37,.15,-.28)),
          ((-.366,-.226,.361),(.131,.086,.087),(.2,.143,.44))):
        s=notch(s,u,v,z,center,radii,skew)
    return s


def ledge(x,y,z):
    # 1328 shows a shallow stone tapering into the turf. On the back keep
    # the earlier footprint near the willow. Only weather the exposed side.
    t=z+.59*y+.16*x
    shell=piece(-z-.165,z-.797+.227*x+.91*y,
               x-.51+.023*z,-x-.55+.103*z,y-.447-.133*x,
               -y-.324+.193*x,-x+.474*y-.623,-.543*y+.702*x-.438,
               y+.399*x+.229*z-.572,z-.88+.49*x+.414*y)
    cap=piece(-z+.137,z-.803+.25*x+.389*y,
             z-.943-.448*x+.241*y,-x-.57+.122*z,
             x-.551+.131*z,y-.422-.087*x+.262*z,
             -y-.309+.072*z-.09*x,-.751*y+.803*x-.475,
             -.452*y-.48*x+.841*z-.997)
    tip=piece(-z+.17,z-.912+.46*y-.15*x,-x+.2+.079*z,
              x-.565+.112*z,y-.277+.068*z,-y-.239+.149*z,
              z-.526-.91*x+.24*y,z-.735-.344*x-.899*y)
    s=join(shell,join(cap,tip,.019),.036)
    seam=t-.537+.077*np.sin(8.3*x-4*y)
    s+=.047*np.maximum(0.,1.-np.abs(seam)/.085)*(.72+.49*np.cos(21*x-4.7*y))
    cleft=piece(np.abs(x-.194+.063*y-.029*z)-.014,-y+.225-.146*z,-z+.067)
    s=cut(s,-cleft,.006)
    for c,r,k in (
            ((.115,.247,.625),(.065,.096,.146),(.063,.42,-.62)),
            ((.062,.319,.43),(.073,.124,.128),(-.038,-.3,.12)),
            ((.244,.182,.762),(.032,.083,.142),(-.088,.57,-.41)),
            ((-.079,.34,.552),(.099,.064,.061),(.46,-.47,-.71)),
            ((-.416,.03,.57),(.076,.11,.146),(-.13,-.414,.194))):
        s=notch(s,x,y,z,c,r,k)
    return s


def pebble(x,y,z):
    # The low stone lies broadside to the tufts, chipped across the lower lip.
    u=.57*x-.8216*y
    v=.8216*x+.57*y
    h=z+.481*v-.18*u
    s=piece(-z-.22,h-.831-.51*u,h-.763+.643*u,
            u-.645+.375*z,-u-.689+.348*z,-u-.509-.136*z,
            v-.353-.241*u+.081*z,-v-.351+.147*z+.155*u,
            .73*u+.591*v+.091*z-.451,.69*v-.59*u+.15*z-.399,
            -.841*u-.583*v+.101*z-.47,.61*u-.868*v+.211*z-.511,
            z+.75*v+.12*u-.788,z-.467*v-.267*u-.828)
    s=notch(s,u,v,z,(.077,.331,.195),(.233,.178,.139),(.26,-.08,.83))
    s=notch(s,u,v,z,(-.296,.252,.275),(.12,.091,.148),(.05,.24,-.16))
    return s

def mineral(x,y,z,key):
    """Trilinear noise in a rotated rock frame. The indices are local to the stone."""
    grid=np.random.default_rng(key).uniform(-1,1,(41,43,47)).astype('f')
    a,b,c=(np.floor(d).astype(np.int32) for d in (x,y,z))
    dx,dy,dz=x-a,y-b,z-c
    def row(i,j):
        l=grid[(a+i)%41,(b+j)%43,c%47]
        r=grid[(a+i)%41,(b+j)%43,(c+1)%47]
        return l+dz*(r-l)
    return ((1-dx)*((1-dy)*row(0,0)+dy*row(0,1))+
            dx*((1-dy)*row(1,0)+dy*row(1,1)))


def striae(x,y,z,kind):
    """Bedding planes. A few intermittent cross-cuts are visible on the frontal side."""
    u,v=.891*x-.454*y,.454*x+.891*y
    warp=.014*mineral(x*7.,y*11.,z*9.,103)+.008*mineral(x*21.,y*29.,z*17.,173)
    if kind==0:
        h=z+warp
        a=h-.378-.91*u-.128*v
        b=h-.476-.229*u-.213*v
        c=h-.793-.26*u+.17*v
        strength=np.clip(.65+v*2.-2.91*np.abs(u-.15),0,1)
        return np.minimum(np.abs(a),np.minimum(np.abs(b),np.abs(c)+np.maximum(0,u+.033))),strength
    if kind==1:
        return np.abs(z-.246+.177*x+.154*y+1.73*warp),np.clip(1.4+.327*x+3.2*y,0,1)
    return np.abs(z+.59*y+.16*x-.537+.077*np.sin(8.3*x-4*y)+2.1*warp),np.clip(.69+x+1.5*y,0,1)


def erode(field,axes,kind):
    """Carve through local shelves at several scales while preserving a solid foot."""
    where=np.where(np.abs(field)<.126)
    x,y,z=(a[i] for a,i in zip(axes,where))
    seed=265+97*kind
    u=.91*x+.41*y-.28*z
    v=.73*y-.414*x+.19*z
    w=z-.218*x-.319*y
    if kind==2:
        u*=1.92
        w=.656*z+.359*y+.184*x
    bend=mineral(2.93*u,4.1*v,3.68*w,seed)
    tilt=mineral(5.71*u,6.93*v,8.62*w,seed+1)
    fault=mineral(13.16*u,11.3*v,17.3*w,seed+2)
    rough=mineral(25.84*u,24.9*v,31.39*w,seed+3)
    cleave=np.abs(mineral(5.6*v-3.17*u,5.43*u+5.27*v,9.45*w,seed+4))
    rind=-.039*bend+.041*tilt-.024*fault+.011*rough+.029*(cleave-.298)
    # Solution pockets cluster on softer strata and near the soil.
    broken=np.clip(.39+.841*tilt-.538*bend+.31*np.maximum(.46-z,0.),0,1)
    chip=np.maximum(.0,fault+.51*rough-.307)
    erosion=broken*np.minimum(.071,.101*chip)
    gap,front=striae(x,y,z,kind)
    seam=np.maximum(0.,1.-gap/.029)*(.016+.012*cleave)*front
    foot=np.clip((z+.115)*6.5,0.,1.)
    amount=foot*(rind+erosion+seam)
    field[where]+=(.901,.908,.479)[kind]*amount


SLOPE=.816
S,C=sin(SLOPE),cos(SLOPE)
SEAT=(.006,.049,.114)


def bed(x,y,z):
    # Input coordinates in units of 40 cm. The milled bedding plane stays
    # flat throughout the footprint of the zinc-coloured tag.
    shell=piece(-z-.165,z-.632-.105*x+.122*y,x-.549+.075*z,-x-.544+.183*z,
                y-.5-.068*x,-y-.36+.23*z+.09*x,-.55*x+.58*y-.442,
                .73*x-.49*y+.28*z-.52,z+.26*x-.676,z-.41*x-.686,
                -.58*y-.32*x+.25*z-.325,w=.021)
    shell+=irregular(x,y,z,3.55)*.66
    return cut(shell,S*(y-SEAT[1]/.4)+C*(z-SEAT[2]/.4),.045)


PATINA='石面·蚀斑与裂理'


def sharpen(v,f,kind):
    """Recover chipped edges after sampling. Bound relief by local mesh resolution."""
    a=f.ravel();b=np.roll(f,-1,axis=1).ravel()
    count=np.bincount(a)
    p=np.cross(v[f[:,2]]-v[f[:,0]],v[f[:,3]]-v[f[:,1]])
    n=np.column_stack([np.bincount(a,np.repeat(d,4)) for d in p.T])
    n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1.e-9)
    edge=np.linalg.norm(v[a]-v[b],axis=1)
    radius=np.full(len(v),np.inf)
    np.minimum.at(radius,a,edge)
    lap=v
    for i in range(5):
        lap=.32*lap+.68*np.column_stack([np.bincount(a,d[b])/count for d in lap.T])
    sharp=np.einsum('ij,ij->i',v-lap,n)
    x,y,z=v.T
    chip=mineral(17.3*x-8*y,22.8*y+4.62*z,29.85*z,813+kind)
    tooth=mineral(31.3*x,27.9*y,36.7*z+13.7*x,77+kind)
    spur=.6*sharp+.0035*chip+.00165*tooth
    v+=n*np.clip(spur,-.224*radius,.224*radius)[:,None]


def patina(v,f,kind):
    """Store local shelter, seam and iron staining in a point colour layer."""
    src=f.ravel()
    dst=np.roll(f,-1,axis=1).ravel()
    count=np.bincount(src)
    face_n=np.cross(v[f[:,2]]-v[f[:,0]],v[f[:,3]]-v[f[:,1]])
    normal=np.column_stack([np.bincount(src,np.repeat(d,4)) for d in face_n.T])
    normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1.e-9)
    # Difference relative to two concentric Laplacian neighbourhoods. This
    # lets soil build up under actual overhangs irrespective of rotation.
    acc=v.copy()
    concavity=[]
    for i in range(18):
        lap=np.column_stack([np.bincount(src,d[dst])/count for d in acc.T])
        acc=acc*.315+lap*.685
        if i in (2,17):
            concavity.append(np.einsum('ij,ij->i',(acc-v),normal))
    near,far=concavity
    x,y,z=v.T
    seam,visible=striae(x,y,z,kind)
    stain=mineral(7.71*x+2*y,11.4*y,13.55*z,543+kind)
    scratch=mineral(23.1*x,17.94*y,28.03*z,590+kind)
    stain=.514+.47*stain+.33*scratch
    shelter=np.clip(near*62.+far*13.7+(.096-.208*normal[:,2])+.243*(stain-.5),0.,1.)
    line=np.exp(-np.square(seam/.0128))*visible
    a=np.ones_like(shelter)
    return np.clip(np.column_stack((shelter,line,stain,a)),0.,1.).astype('f')


def form(fn,step,dims):
    # All sides of the field have an air margin, including the buried foot.
    origin=np.array([-.776,-.761,-.342],dtype='f')
    axes=[np.arange(lo,hi,step,dtype='f') for lo,hi in zip(origin,(.79,.784,1.32))]
    field=fn(*np.ix_(*axes))
    if dims is not None:
        erode(field,axes,{limestone:0,pebble:1,ledge:2}[fn])
    # Remove erosion smaller than the voxel scale before extracting the skin.
    for axis in range(3):
        field=.678*field+.161*(np.roll(field,1,axis)+np.roll(field,-1,axis))
    result=contour(field,step,origin)
    if result is None:
        raise ValueError('Unexpected stone topology '+fn.__name__)
    v,f=result
    if dims is None:
        return v*.4,f,None
    # Use the full visible dimensions above the buried footing.
    kind={limestone:0,pebble:1,ledge:2}[fn]
    sharpen(v,f,kind)
    attrs=patina(v,f,kind)
    if kind==2:
        # A broken lip on the back face leaves room around the willow roots.
        mask=np.clip(1.-v[:,2]/.389,0.,1.)
        v[:,:2]*=1.-.102*mask[:,None]**2
    top=v[v[:,2]>=0]
    v[:,:2]-=(top[:,:2].min(0)+top[:,:2].max(0))*.5
    v*=np.asarray(dims)/[np.ptp(top[:,0]),np.ptp(top[:,1]),top[:,2].max()]
    if kind==1:
        # Tuck a broken facet into the narrow-leaf hedge at the rear.
        x,y,z=v.T
        a=np.clip((.086-x)*4.5,0,1)*np.clip((z-.016)/.148,0,1)
        x+=a*.058
        y-=a*.047
        z*=1.-.514*np.clip((.061-x)*5.48,0,1)
        z*=.801+.199*np.exp(-((x-.032)**2/.0161+(y-.013)**2/.0126))
        y+=.044*np.clip(z/.264,0,1)*np.clip((-y-.008)*8.,0,1)
        x-=.018*np.clip(z/.217,0,1)
        top=v[v[:,2]>=0]
        v[:,:2]-=(top[:,:2].min(0)+top[:,:2].max(0))*.5
        v*=np.asarray(dims)/[np.ptp(top[:,0]),np.ptp(top[:,1]),top[:,2].max()]
    return v,f,attrs


def metal(name,rgb,rough,metallic):
    m,bs=surface('树旁铭牌·'+name,rgb,rough)
    m.metallic=metallic
    bs.inputs['Metallic'].default_value=metallic
    return m


def marker(g,mats):
    """Tilt towards local +Y. The contact face penetrates the seat by 2 mm."""
    stain,silver,pin,ink=mats
    first=len(g.verts)
    a,b=.079,.066
    def bevel(dx,dy,r):
        verts=[]
        for p,q,k in ((dx-r,dy-r,0),(-dx+r,dy-r,1),(-dx+r,-dy+r,2),(dx-r,-dy+r,3)):
            for j in range(4):
                t=(k+j/3)*pi*.5
                verts.append((p+r*cos(t),q+r*sin(t)))
        return verts
    vs=[];fs=[]
    for k,(d,z) in enumerate(((.001,-.002),(0,.0007),(0,.0024),(.0008,.0032))):
        vs.extend([(u,v,z) for u,v in bevel(a-d,b-d,.0035)])
        if k:
            for j in range(16):
                n=(k-1)*16
                i=(j+1)%16
                fs.append((n+j,n+i,n+16+i,n+16+j))
    fs.extend([tuple(range(15,-1,-1)),tuple(range(48,64))])
    g.solid(vs,fs,silver,range(48))
    # Four shallow screw heads. An irregular rhythm suggests unreadable lines.
    for u in (a-.006,.006-a):
        for v in (b-.006,.006-b):
            g.rod((u,v,.0026),(u,v,.0048),.0024,pin,12,.0018)
            g.box(u,v,.00484,.0025,.00055,.00042,stain)
    rng=random.Random(1347)
    for row,count in enumerate((7,13,14,13,10,14,9,6)):
        title=row==0
        step=.012 if title else .0086
        start=-.059 if row<7 else .001
        for j in range(count):
            x=start+j*step
            y=.043-row*.0115-(.006 if row else 0)
            width=step*rng.uniform(.47,.9)
            height=(.008 if title else .0038)*rng.uniform(.76,1.)
            g.box(x,y,.00324,width,height,.00039,ink if rng.random()<.84 else stain)
    basis=Vector(SEAT)
    g.verts[first:]=[tuple(basis+Vector((-u,-C*v+S*h,S*v+C*h))) for u,v,h in g.verts[first:]]


def stone_material(kind):
    # Local metric noise keeps the crystalline grain at the same size across
    # the group. Ground tint follows actual height rather than the bounding box.
    name,dark,mid,light,wet=(
        ('页理浅灰',(.113,.112,.099),(.301,.301,.276),(.494,.494,.456),.19),
        ('苔斑',(.072,.069,.057),(.184,.182,.16),(.308,.305,.292),.106),
        ('层状灰岩',(.084,.084,.093),(.177,.185,.197),(.289,.294,.312),.103),
        ('斜座',(.141,.116,.084),(.255,.224,.169),(.361,.342,.284),.042)
    )[kind]
    m,bs=surface('汀旁石·'+name,mid,.72)
    nt=m.node_tree
    link=nt.links.new
    def node(kind,x,y,label):
        n=nt.nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        n.label=label
        return n
    def connect(n,inputs):
        for i,v in enumerate(inputs):
            if hasattr(v,'node'):link(v,n.inputs[i])
            else:n.inputs[i].default_value=v
        return n.outputs[0]
    def calc(op,a,b,x,y,clip=False):
        n=node('Math',x,y,'')
        n.operation=op
        n.use_clamp=clip
        return connect(n,[a,b])
    def noise(freq,detail,h):
        n=node('TexNoise',-2520,h,'石面颗粒')
        link(local,n.inputs['Vector'])
        n.inputs['Scale'].default_value=freq
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.631
        n.inputs['Distortion'].default_value=.23
        return n.outputs['Fac']
    def ramp(src,points,x,y,label):
        n=node('ValToRGB',x,y,label)
        stops=n.color_ramp.elements
        for i,(v,col) in enumerate(points):
            e=stops[i] if i<2 else stops.new(v)
            e.position=v
            e.color=(*col,1.)
        return connect(n,[src])
    def mix(f,a,b,x,y,label):
        return connect(node('MixRGB',x,y,label),[f,a,b])
    local=node('TexCoord',-2810,95,'米').outputs['Object']
    coarse=noise(5.37,5.6,880)
    grain=noise(74.,4.3,516)
    fine=noise(338.,2.4,144)
    znode=node('SeparateXYZ',-2360,-560,'离地')
    link(local,znode.inputs[0])
    z=znode.outputs['Z']
    mica=mix(.35,coarse,grain,-2200,740,'风化')
    minerals=ramp(mica,[(.251,dark),(.52,mid),(.713,light)],-1930,742,'石基')
    quartz=calc('SUBTRACT',grain,.62,-2010,452)
    flecks=calc('MULTIPLY',quartz,2.86,-1780,433,True)
    dust=mix(flecks,minerals,(.539,.534,.506,1.),-1480,701,'石英')

    wobble=calc('SUBTRACT',mica,.5,-1925,115)
    if kind<3:
        attrib=node('VertexColor',-2280,85,'真实凹口和细裂')
        attrib.layer_name=PATINA
        sep=node('SeparateColor',-2070,62,'背阴 / 岩层 / 沉积')
        sep.mode='RGB'
        link(attrib.outputs['Color'],sep.inputs[0])
        pocket,vein,rust=sep.outputs[:3]
        # The chipped surface alternates exposed limestone, dark inclusions
        # and fine grit. Pits follow softer regions rather than all edges.
        flake=noise(21.3,4.55,1340)
        cluster=mix(.336,flake,rust,-1920,1125,'铁斑')
        mottled=ramp(cluster,[(.277,(.045,.037,.03)),(.416,(.158,.147,.128)),
                     (.545,mid),(.61,(.413,.414,.381)),(.72,(.57,.562,.529))],
                     -1660,1114,'砂核 / 灰白结晶')
        dust=mix(.361,dust,mottled,-1350,1089,'新旧石皮')
        seed=mix(.427,flake,grain,-1800,298,'凹蚀分布')
        pit=calc('SUBTRACT',.409,seed,-1570,294)
        pit=calc('MULTIPLY',pit,16.4,-1380,299,True)
        hollow=calc('MULTIPLY',pocket,.72,-1580,15)
        cavity=calc('MAXIMUM',hollow,pit,-1190,210)
        vein_noise=calc('ADD',vein,grain,-1510,-145)
        line=calc('SUBTRACT',vein_noise,1.019,-1280,-144)
        line=calc('MULTIPLY',line,2.49,-1080,-140,True)
        crack=calc('MAXIMUM',cavity,line,-912,186)
        grime=calc('MULTIPLY',crack,.75,-710,243)
        stone=mix(grime,dust,(.024,.017,.012,1.),-276,724,'受蚀层积土')
    else:
        # The sloping marker keeps the original material and geometry.
        offset=calc('MULTIPLY',wobble,.087,-1712,109)
        def fracture(direction,level,y):
            line=node('VectorMath',-2180,y,'薄层')
            line.operation='DOT_PRODUCT'
            connect(line,[local,direction])
            v=calc('ADD',line.outputs['Value'],offset,-1470,y)
            edge=calc('SUBTRACT',v,level,-1280,y)
            return calc('ABSOLUTE',edge,0.,-1090,y)
        a=fracture((-.171,.51,1.),.172*.85,50)
        b=fracture((.104,.41,1.),.172*1.75,-210)
        gaps=calc('MINIMUM',a,b,-889,45)
        width=calc('MULTIPLY',gaps,241.,-708,50)
        depth=calc('SUBTRACT',1.,width,-534,50,True)
        crack=calc('MULTIPLY',depth,grain,-367,50)
        stone=mix(crack,dust,(.016,.011,.008,1.),-105,692,'细裂隙')
    # The small footstone has patchy olive moss. The larger stone has a
    # narrow line of splash staining and brighter upper planes.
    puddle=calc('MULTIPLY',wobble,4.87*wet,-1570,-533)
    mark=calc('ADD',puddle,z,-1387,-570)
    rim=calc('SUBTRACT',wet,mark,-1196,-575)
    factor=calc('MULTIPLY',rim,(2.71 if kind==1 else 1.69)/wet,-1018,-554,True)
    moss=ramp(grain,[(.28,(.022,.024,.012)),(.543,(.069,.079,.032)),(.746,(.142,.159,.052))],
              -880,-351,'苔斑')
    shade=calc('MULTIPLY',factor,.84 if kind==1 else .61,-661,-519)
    final=mix(shade,stone,moss,128,593,'近地湿痕')
    rough=calc('ADD',grain,.236,-506,-298,True)
    def bump(source,distance,strength,normal,x,y):
        n=node('Bump',x,y,'粗糙与石英')
        link(source,n.inputs['Height'])
        n.inputs['Distance'].default_value=distance
        n.inputs['Strength'].default_value=strength
        if normal is not None:link(normal,n.inputs['Normal'])
        return n.outputs['Normal']
    h=calc('SUBTRACT',grain,crack,-168,-49)
    rough_n=bump(h,.012 if kind==3 else .014,.53 if kind==3 else .566,None,42,-149)
    detail=bump(fine,.0025,.36 if kind==3 else .352,rough_n,265,-125)
    bs.location=(590,396)
    link(detail,bs.inputs['Normal'])
    link(final,bs.inputs['Base Color'])
    link(rough,bs.inputs['Roughness'])
    next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').location=(944,393)
    return m


def install(st,arc,labels,rocks):
    """Install sloped markers and rocks at world ground points. Return the objects."""
    objects=[]
    cache={}
    def shape(fn,step,kind,dims):
        if kind not in cache:cache[kind]=stone_material(kind)
        g=Shape()
        v,f,attrs=form(fn,step,dims)
        g.solid(v.tolist(),f.tolist(),cache[kind],range(len(f)))
        return g,attrs
    def add(name,g,attrs,site,note):
        ob=st.add('园石',name,g,(0.,0.,0.),angle=site[-1],note=note)
        ob.location=Vector(site[:3])
        if attrs is not None:
            layer=ob.data.color_attributes.new(name=PATINA,type='FLOAT_COLOR',domain='POINT')
            layer.data.foreach_set('color',attrs.ravel())
            ob.data.update()
        objects.append(ob)
    if len(labels):
        hardware=[metal('旧缝',(.052,.046,.039),.66,.21),
                  metal('哑银面',(.423,.442,.466),.53,.32),
                  metal('钉',(.21,.201,.188),.39,.81),
                  metal('行迹',(.119,.091,.101),.75,0.)]
        for i,site in enumerate(labels):
            g,attrs=shape(bed,.034,3,None)
            marker(g,hardware)
            add('斜置铭牌石%02d'%(i+1),g,attrs,site,
                '01347、01348、01323。牌面仅留模糊行列和四角固定钉，铭文未核。')
    for i,site in enumerate(rocks):
        sx,sy,sz=site[3:6]
        if min(sx,sy,sz)<=0:raise ValueError('Expected positive stone dimensions')
        if sx>2.8*sz:
            g,attrs=shape(ledge,.019,2,(sx,sy,sz))
            name='树旁横湖石'
        elif sz>.51:
            g,attrs=shape(limestone,.014,0,(sx,sy,sz))
            name='双峰湖石'
        else:
            g,attrs=shape(pebble,.021,1,(sx,sy,sz))
            name='点苔小石'
        add(name+'%02d'%(i+1),g,attrs,site,'01347、01328、01323。出草尺寸、背面和未见处按轮廓估建。')
    return objects
