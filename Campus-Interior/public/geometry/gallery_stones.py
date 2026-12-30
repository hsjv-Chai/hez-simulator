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


def piece(*planes):
    s=planes[0]
    for p in planes[1:]:
        s=cut(s,p)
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


def limestone(x,y,z):
    # Crown geometry in the local frontal view. A narrow gap separates the
    # taller right spine and the short weathered ledge with a shallow socket.
    heel=piece(-z-.122,z-.512-.09*x,x-.445+.09*z,-x-.427+.08*z,
               y-.318-.19*x,-y-.321+.27*x,.66*x+.61*y-.454,
               -.47*x-.84*y-.383,.73*y-.65*x-.42,-y+.51*x-.429)
    high=piece(-z+.152,z-.999-.29*x,x+.047+.004*y-.016*z,-x-.689+.424*z,
               y-.39+.265*z-.24*x,-y-.26+.218*z+.177*x,z+.645*x-.864,
               -x+.59*y+.42*z-.694,-.57*y-.4*x+.45*z-.564)
    low=piece(-z+.203,z-.704-.23*x,.91*x+.339*z-.574,-x-.182+.292*z,
              y-.462+.224*z-.275*x,-y-.222+.33*x+.062*z,
              .82*x+.52*y+.083*z-.502,.92*z-.54*x-.615,
              .25*z-.438*x-y-.038,-y+.213*x-.122)
    spur=piece(-z+.41,z-.753-.087*y,x-.105,-x-.049+.18*y,
               y-.29+.083*z,-y+.048+.04*z,x+.69*z-.571)
    s=join(join(heel,high),join(low,spur))
    s+=irregular(x,y,z,1.16)
    # Two scallops under the short crest and a narrow re-entrant in the toe.
    for a,b,c,rx,ry,rz in ((.26,.18,.770,.046,.056,.096),(.164,.386,.217,.164,.168,.105),
                           (.052,.284,.588,.086,.101,.096),(-.285,-.314,.41,.134,.125,.101)):
        recess=np.sqrt(((x-a)/rx)**2+((y-b)/ry)**2+((z-c)/rz)**2)-1
        s=cut(s,-recess*min(rx,ry,rz),.009)
    return s


def ledge(x,y,z):
    lip=.76-.26*x-.72*y+.072*np.sin(7*x+2.3*y)
    base=piece(-z-.169,z-lip,x-.515+.036*z,-x-.55+.117*z,
               y-.458-.17*x,-y-.34+.192*x,-x+.54*y-.619,
               -.53*y+.72*x-.43,y+.38*x+.28*z-.627)
    ridge=piece(-z+.16,z-.844-.14*x+.32*y,
                x-.527+.12*z,-x-.577+.14*z,y-.272-.25*x+.053*z,
                -y-.352+.06*z-.063*x,z+.56*x-.989,-y-.55*x-.53)
    s=join(base,ridge)
    # Oblique bedding, scattered small pockets and a split on the path side.
    s+=irregular(x,y,z,2.3)+.019*np.sin(19*y+21*z-3*x)
    s+=.043*np.exp(-((z+.58*y+.126*x-.52+.061*np.sin(9*x-4*y))/.073)**2)*(1+.51*np.sin(9*y+17*x))
    cleft=piece(np.abs(x-.187+.065*y-.01*z)-.022,-y+.177-.081*z,-z+.12)
    s=cut(s,-cleft,.009)
    for a,b,c in ((.14,.31,.573),(.091,.284,.488),(-.243,.288,.754),(-.399,.031,.574)):
        s=cut(s,.047-np.sqrt((x-a)**2+(.56*(y-b))**2+(.48*(z-c))**2),.009)
    return s


def pebble(x,y,z):
    s=piece(-z-.19,z-.817-.39*x+.287*y,x-.591+.231*z,-x-.585+.198*z,
            y-.464+.276*x+.132*z,-y-.447+.106*x+.047*z,-.64*x+.51*y-.47,
            .46*y+.625*z-.674,.77*z-.56*x-.837,-y-.76*x-.554)
    s+=irregular(x,y,z,.8)+.018*np.sin(21*x-9*y+6*z)
    return cut(s,.17-np.sqrt((x+.034)**2+(y-.462)**2+(.61*z-.091)**2))


SLOPE=.816
S,C=sin(SLOPE),cos(SLOPE)
SEAT=(.006,.049,.114)


def bed(x,y,z):
    # Input coordinates in units of 40 cm. The milled bedding plane stays
    # flat throughout the footprint of the zinc-coloured tag.
    shell=piece(-z-.165,z-.632-.105*x+.122*y,x-.549+.075*z,-x-.544+.183*z,
                y-.5-.068*x,-y-.36+.23*z+.09*x,-.55*x+.58*y-.442,
                .73*x-.49*y+.28*z-.52,z+.26*x-.676,z-.41*x-.686,
                -.58*y-.32*x+.25*z-.325)
    shell+=irregular(x,y,z,3.55)*.66
    return cut(shell,S*(y-SEAT[1]/.4)+C*(z-SEAT[2]/.4),.045)


def form(fn,step,dims):
    # All sides of the field have an air margin, including the buried foot.
    origin=np.array([-.776,-.761,-.342],dtype='f')
    axes=[np.arange(lo,hi,step,dtype='f') for lo,hi in zip(origin,(.79,.784,1.32))]
    field=fn(*np.ix_(*axes))
    # Remove erosion smaller than the voxel scale before extracting the skin.
    for axis in range(3):
        field=.678*field+.161*(np.roll(field,1,axis)+np.roll(field,-1,axis))
    result=contour(field,step,origin)
    if result is None:
        raise ValueError('Unexpected stone topology '+fn.__name__)
    v,f=result
    if dims is None:
        return v*.4,f
    # Match the full visible dimensions rather than the extents of the footing.
    top=v[v[:,2]>=0]
    v[:,:2]-=(top[:,:2].min(0)+top[:,:2].max(0))*.5
    v*=np.asarray(dims)/[np.ptp(top[:,0]),np.ptp(top[:,1]),top[:,2].max()]
    return v,f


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
    # Two independently tilted, broken seams. Neither repeats across the rock.
    wobble=calc('SUBTRACT',mica,.5,-1925,115)
    offset=calc('MULTIPLY',wobble,.087,-1712,109)
    def fracture(direction,level,y):
        line=node('VectorMath',-2180,y,'薄层')
        line.operation='DOT_PRODUCT'
        connect(line,[local,direction])
        v=calc('ADD',line.outputs['Value'],offset,-1470,y)
        edge=calc('SUBTRACT',v,level,-1280,y)
        return calc('ABSOLUTE',edge,0.,-1090,y)
    if kind==0:
        a=fracture((-.74,.014,1.),.319,50)
        b=fracture((-.25,-.19,1.),.373,-210)
    else:
        scale=(.0,.081,.17,.172)[kind]
        a=fracture((-.171,.51,1.),scale*.85,50)
        b=fracture((.104,.41,1.),scale*1.75,-210)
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
    rough_n=bump(h,.012,.53,None,42,-149)
    detail=bump(fine,.0025,.36,rough_n,265,-125)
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
        v,f=form(fn,step,dims)
        g.solid(v.tolist(),f.tolist(),cache[kind],range(len(f)))
        return g
    def add(name,g,site,note):
        ob=st.add('园石',name,g,(0.,0.,0.),angle=site[-1],note=note)
        ob.location=Vector(site[:3])
        objects.append(ob)
    if len(labels):
        hardware=[metal('旧缝',(.052,.046,.039),.66,.21),
                  metal('哑银面',(.423,.442,.466),.53,.32),
                  metal('钉',(.21,.201,.188),.39,.81),
                  metal('行迹',(.119,.091,.101),.75,0.)]
        for i,site in enumerate(labels):
            g=shape(bed,.034,3,None)
            marker(g,hardware)
            add('斜置铭牌石%02d'%(i+1),g,site,
                '01347、01348、01323。牌面仅留模糊行列和四角固定钉，铭文未核。')
    for i,site in enumerate(rocks):
        sx,sy,sz=site[3:6]
        if min(sx,sy,sz)<=0:raise ValueError('Expected positive stone dimensions')
        if sx>2.8*sz:
            g=shape(ledge,.024,2,(sx,sy,sz))
            name='树旁横湖石'
        elif sz>.51:
            g=shape(limestone,.020,0,(sx,sy,sz))
            name='双峰湖石'
        else:
            g=shape(pebble,.035,1,(sx,sy,sz))
            name='点苔小石'
        add(name+'%02d'%(i+1),g,site,'01347、01328、01323。出草尺寸、背面和未见处按轮廓估建。')
    return objects
