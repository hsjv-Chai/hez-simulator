# SPDX-License-Identifier: GPL-3.0-or-later
"""Static bronze and stone seat beside the west path, for scene 31.

The four corners of the slab define local axes. Profiles, garment ridges
and contact positions were measured against the front and both sides
of the cast in V53, particularly 206–214 and 219–226 seconds. The back
of the figure and details under the seat are estimated. No plate, photo,
source texture or movable item on the hands is part of this sculpture.
"""
from math import cos, pi, sin, tau

import numpy as np
from mathutils import Matrix, Vector

from kit import Shape, bpy, scene
from survey_parts import require, tree
from gallery_fittings import TAG
from gallery_surface import Finish
from gallery_canopy import cloth

# Adjust these three values as a group when registering the new path.
CENTRE = (-73.6821,114.6463)
ANGLE = -1.858
BASE = .215
HEIGHT = .635
GROUP = '湖畔坐像'
SOURCE = ('竺可桢坐像 · 静态近似','石座 · 薄板侧撑')
SEAT = '坐像·凿纹石凳与双撑'
FACE = '坐像·面部与颈'
HAIR = '坐像·分缝与发束'
SPEC = '坐像·圆镜与镜腿'
COAT = '坐像·中山装与双袋'
ARMS = '坐像·衣袖和袖口'
LEGS = '坐像·交叠裤腿'
SHOES = '坐像·皮鞋与鞋底'
HANDS = '坐像·相叠双手'
NOTE = ('V53 湖边坐像的正面、两侧及近景。以石凳四角建局部坐标，'
        '据可见截面、衣褶和接触点塑形。背面、遮挡部位和氧化色分布为近似。')


def originals():
    sc,old = scene('31'),scene('01')
    for key,nv in zip(SOURCE,(6125,48)):
        ob = sc.objects[key]
        require(key in old.objects and len(ob.data.vertices)==nv,
                'Existing lakeside sculpture changed '+key)
    return dict.fromkeys(SOURCE)


def put(st,name,g):
    # All construction profiles are in millimetres above the seat top.
    # +X runs to the viewer's right and -Y points to the front of the seat.
    g.verts = [(x*.001,y*.001,z*.001) for x,y,z in g.verts]
    ob = st.add(GROUP,name,g,(0.,0.,0.),angle=ANGLE,note=NOTE)
    ob.location = (*CENTRE,BASE+HEIGHT)
    return ob


def skin(g,rows,mat,smooth=False,loop=False):
    """Watertight sweep. Section winding faces the advancing tangent."""
    n,m = len(rows[0]),len(rows)
    vs = [tuple(p) for row in rows for p in row]
    fs = []
    for k in range(m if loop else m-1):
        a,b = k*n,((k+1)%m)*n
        for i in range(n):
            j = (i+1)%n
            fs.append((a+i,a+j,b+j,b+i))
    side = len(fs)
    if not loop:
        fs.extend((tuple(range(n-1,-1,-1)),tuple(range(len(vs)-n,len(vs)))))
    g.solid(vs,fs,mat,range(side) if smooth else ())


def curve(data,steps=3):
    """Limited Hermite interpolation for hand-fitted profiles."""
    a = np.asarray(data,float)
    d = np.diff(a,axis=0)
    l,r = d[:-1],d[1:]
    den = np.where(l*r>0.,l+r,1.)
    tangent = np.vstack((d[:1],np.where(l*r>0.,2.*l*r/den,0.),d[-1:]))
    t = np.arange(steps,dtype=float)[None,:,None]/steps
    v = a[:-1,None]+t*(1.-t)**2*tangent[:-1,None]+t*t*(3.-2.*t)*d[:,None]
    v -= t*t*(1.-t)*tangent[1:,None]
    return np.vstack((v.reshape(-1,a.shape[1]),a[-1:]))


def cord(g,data,mat,n=8,steps=3,axis=None,smooth=True):
    """Variable-section strokes. Optional fifth coordinate is depth."""
    sampled = curve(data,steps)
    rows = []
    u = Vector(axis) if axis else None
    for k,p in enumerate(sampled):
        a = sampled[max(0,k-1)]
        b = sampled[min(len(sampled)-1,k+1)]
        t = Vector(b[:3]-a[:3]).normalized()
        if u is None:
            u = t.orthogonal().normalized()
        u = (u-t*t.dot(u)).normalized()
        v = t.cross(u)
        q = Vector(p[:3])
        rows.append([q+u*(p[3]*cos(tau*i/n))+v*(p[-1]*sin(tau*i/n)) for i in range(n)])
    skin(g,rows,mat,smooth)



def oxide(label,base,shade,blue,bright,rough,metal):
    f = Finish('坐像·'+label,base,rough,metal)
    cloud = f.noise(6.74,4.,.617)
    scratch = f.noise(25.1,4.,.577)
    spot = f.noise(87.,3.,.68)
    grit = f.noise(311.,2.,.56)
    patches = f.add(f.add(f.mul(.49,cloud),f.mul(.37,scratch)),f.mul(.14,spot))
    mix = f.mix((*shade,1.),(*base,1.),f.ramp(patches,.383,.493,0.,1.),'MIX')
    green = f.ramp(patches,.533,.605,0.,1.)
    pale = f.mix(mix,(*blue,1.),green,'MIX')
    flecks = f.ramp(f.add(spot,f.mul(.475,scratch)),.895,1.045,0.,.81)
    rgb = f.mix(pale,(*bright,1.),flecks,'MIX')
    f.set('Base Color',f.mix(rgb,f.ramp(grit,.281,.744,.69,1.238)))
    f.set('Roughness',f.ramp(scratch,.363,.707,rough-.138,rough+.145))
    f.set('Metallic',f.ramp(patches,.392,.593,metal+.154,metal-.143))
    coarse = f.relief(f.ramp(scratch,.453,.579,.25,.75),.0065,.596)
    macro = f.relief(f.add(f.mul(.28,scratch),spot),.0026,.61,coarse)
    f.relief(grit,.00051,.53,macro)
    return f.ready()


class Cast:
    def __init__(self):
        self.blue = oxide('青铜',(.078,.118,.136),(.018,.028,.039),
                          (.123,.215,.226),(.236,.301,.32),.428,.618)
        self.dark = oxide('衣褶深处',(.033,.051,.055),(.018,.023,.029),
                          (.077,.138,.149),(.124,.161,.161),.569,.447)
        self.edge = oxide('凸棱和擦亮处',(.157,.191,.202),(.051,.062,.065),
                          (.223,.316,.314),(.349,.412,.397),.386,.671)
        self.worn = oxide('露铜',(.216,.137,.089),(.097,.064,.043),
                          (.176,.199,.191),(.429,.306,.162),.318,.762)
        self.cut = Finish('坐像·凹纹',(.009,.016,.021),.704,.211).ready()


def granite():
    f = Finish('坐像·石凳斧剁纹',(.318,.296,.274),.771)
    grain = f.noise(240.,2.,.65)
    damp = f.noise(6.,5.,.69)
    fine = f.noise(73.,3.,.641)
    # The marks across the seat are almost perpendicular to its long edge.
    vec = f.node('VectorMath',f.node('TexCoord').outputs['Object'],(1.,.088,.071))
    vec.operation = 'MULTIPLY'
    chisel = f.noise(172.,1.7,.54,vec.outputs[0])
    x = f.node('SeparateXYZ',vec.outputs[0]).outputs['X']
    teeth = f.math('SINE',f.add(f.mul(1454.,x),f.mul(3.4,fine)))
    groove = f.ramp(teeth,.241,.738,1.,.52)
    score = f.mix(f.ramp(chisel,.33,.594,.63,1.08),groove,.56)
    stain = f.ramp(f.add(f.mul(.77,damp),f.mul(.23,fine)),.44,.555,1.,0.)
    tint = f.mix((.654,.585,.547,1.),(.151,.115,.113,1.),stain,'MIX')
    f.set('Base Color',f.mix(tint,f.mul(f.ramp(grain,.32,.714,.56,1.33),score)))
    macro = f.relief(score,.0032,.64)
    f.relief(grain,.00104,.52,macro)
    return f.ready()



def slab(g,x,y,z,a,b,h,r,m):
    rows = []
    for k,d in ((0.,r),(.28,.273*r),(1.,0.),(h/r-1.,0.),(h/r-.28,.273*r),(h/r,r)):
        u,v = a*.5-d,b*.5-d
        c = r-.58*d
        rows.append([(x+q,y+s,z+k*r) for q,s in (
            (-u+c,-v),(u-c,-v),(u,-v+c),(u,v-c),
            (u-c,v),(-u+c,v),(-u,v-c),(-u,-v+c))])
    skin(g,rows,m)


def seat(st):
    g = Shape()
    m = granite()
    mortar = Finish('坐像·座下灰浆',(.362,.332,.283),.872).ready()
    slab(g,0.,0.,-129.5,1596.,562.,129.5,3.2,m)
    for x in (-550.,540.):
        slab(g,x,-6.,-653.,173.,568.,526.,3.1,m)
        # The support ends lap the slab at the two front notches.
        slab(g,x,-279.,-172.,178.,25.,63.,1.4,m)
        slab(g,x,-8.,-134.,179.,572.,7.5,1.3,mortar)
    # Thin irregular cement fillet visible around the casting at its seat.
    rows = []
    for z,r in ((-6.,.974),(1.,1.),(4.5,.986),(5.4,.864)):
        ring = []
        for i in range(64):
            t = tau*i/64
            a = r*(1.+.027*cos(12.*t)+.019*sin(9.*t))
            ring.append((a*276.*cos(t)-12.,a*202.*sin(t)-49.,z))
        rows.append(ring)
    skin(g,rows,mortar)
    put(st,SEAT,g)



# Horizontal sections of the head. Each line gives height, axis, then
# radii at 0, 20, 40, 60, 80, 100, 130 and 180 degrees from the nose.
# The nose, eye sockets, folds and swept hairline have their own relief.
SKULL = (
    (878,23,-177,18,18,18,16,15,15,18,18),
    (882,22,-165,39,38,34,31,31,31,36,46),
    (889,22,-146,65,62,54,47,47,47,52,74),
    (899,21,-127,88,81,69,62,57,59,69,91),
    (914,21,-112,103,94,82,73,68,73,85,103),
    (926,22,-104,112,104,96,81,78,79,92,114),
    (940,22,-97,124,114,100,87,84,82,103,127),
    (953,22,-96,131,119,106,93,89,86,107,138),
    (969,22,-96,130,121,112,99,94,91,113,146),
    (982,22,-96,126,123,119,104,99,95,118,155),
    (997,21,-96,123,124,126,112,104,101,123,160),
    (1012,21,-96,120,124,132,117,107,104,129,163),
    (1027,21,-96,122,124,130,118,108,108,135,165),
    (1040,21,-96,124,123,127,117,110,111,139,165),
    (1056,21,-96,125,125,129,119,110,112,138,163),
    (1070,21,-96,130,130,132,120,112,115,137,159),
    (1086,21,-96,130,132,132,118,115,119,138,151),
    (1099,21,-96,129,130,125,117,118,123,137,149),
    (1124,21,-96,126,127,122,117,121,128,136,143),
    (1140,21,-96,124,124,122,119,121,128,135,137),
    (1156,20,-96,116,116,116,118,121,125,132,131),
    (1172,19,-96,110,108,108,111,117,122,127,124),
    (1188,16,-96,105,103,101,109,115,120,121,118),
    (1204,14,-96,105,102,97,99,101,105,111,110),
    (1220,12,-96,96,93,84,85,84,88,94,97),
    (1231,10,-96,81,78,65,63,64,69,83,85),
    (1241,10,-96,54,46,42,40,42,45,49,54),
    (1246,10,-96,11,11,11,11,11,11,11,11),
)


def skull_profile():
    a = curve(SKULL,6)
    t = np.arange(152)*tau/152-pi
    t = t-.508*np.sin(t)
    w = np.abs(np.degrees(t))
    az = (0.,20.,40.,60.,80.,100.,130.,180.)
    radius = np.array([np.interp(w,az,values) for values in a[:,3:]])
    # At the side part the temple is higher on the left of the cast.
    radius += np.sin(t)*np.interp(a[:,0],(878,910,959,1020,1087,1157,1194,1238),
                                 (0,1.4,3.7,6.2,4.8,4.7,-4.1,0))[:,None]
    radius = .5*radius+.25*(np.roll(radius,1,axis=1)+np.roll(radius,-1,axis=1))
    z = np.broadcast_to(a[:,0,None],radius.shape).copy()
    x = a[:,1,None]+radius*np.sin(t)
    y = a[:,2,None]-radius*np.cos(t)
    # The plane of the spectacles and the chin are not square to the slab.
    y -= np.sin(t)*np.interp(z,(878,960,1037,1090,1160,1246),(0.,5.,6.,4.,1.,0.))
    return x,y,z,np.broadcast_to(t,z.shape)


def chisel(x,y,z):
    return (.59*np.sin(.319*x+.046*z)*np.cos(.23*z-.157*y)+
            .36*np.cos(.633*x+.491*y+.284*z)*np.sin(.618*z-.521*y)+
            .82*np.sin(.133*y+.073*z)*np.cos(.145*x-.077*z))


def relief(x,y,z,theta):
    """Carve the cast. The eyelids and mouth are part of the face skin."""
    q = x-22.-3.*np.exp(-((z-984.)/33.)**2)
    a = np.abs(q)
    def bump(h,r):
        return np.exp(-((z-h)/r)**2)
    def ridge(c,r):
        return np.exp(-((a-c)/r)**2)
    nose = np.interp(z,(957,968,975,982,990,1006,1025,1042,1068,1081),
                    (0.,.8,26.5,34.,31.,27.,18.,8.,3.,0.))
    width = np.interp(z,(966,976,989,1006,1042),(8.,13.,17.,14.,11.))
    f = nose*np.exp(-np.abs(q/width)**2.65)
    f += 25.1*bump(983.,10.5)*ridge(19.,9.5)
    f -= 11.3*bump(976.,3.6)*ridge(17.6,7.1)
    f -= 4.2*bump(987.,15.)*ridge(29.-.29*(z-976.),2.7)
    f += 1.9*bump(961.,10.)*ridge(7.,3.9)
    f += 7.1*bump(986.,27.)*ridge(71.,19.1)
    # A pair of long diagonal planes and a short, deep smile crease.
    fold = 33.+.344*(977.-z)+3.7*np.sin(.066*(977.-z))
    f -= (9.2*ridge(fold,5.4)+2.2*ridge(fold+8.,7.))*bump(954.,35.)
    f += 7.3*ridge(fold+8.7,6.2)*bump(966.,26.)
    f -= 5.5*ridge(77.,7.)*bump(960.,23.)
    lip = 940.6+4.4*(a/47.)**2+.025*q
    band = np.clip((49.8-a)/16.,0.,1.)
    f += band*(4.2*bump(lip+6.+1.3*np.sin(.13*a),5.5)
               +5.8*bump(lip-8.,5.3)-5.4*bump(lip,2.9))
    f -= 4.5*bump(920.,6.)*ridge(0.,31.)
    f += 3.8*bump(900.,13.)*ridge(0.,30.)
    f -= 2.8*bump(899.,16.)*ridge(19.,4.)
    dx = a-52.
    slit = 1038.4-3.6*(dx/23.)**2-.044*dx+.012*q
    eyelid = np.clip((26.8-np.abs(dx))/10.,0.,1.)
    f -= 8.6*ridge(51.,31.)*bump(1039.,22.)
    f += eyelid*(6.8*bump(slit+6.1,8.)+3.8*bump(slit-7.9,5.)-4.8*bump(slit,2.9))
    f -= 2.4*ridge(51.,24.)*bump(1019.+.009*dx*dx,3.2)
    f += 8.5*bump(1080.+.066*dx,6.9)*ridge(53.,33.)
    f -= 6.6*bump(1070.+.092*dx,6.1)*ridge(52.,29.)
    f -= 1.8*bump(1100.+.004*q*q,2.8)*ridge(0.,43.)
    f -= 4.3*bump(1117.,9.)*np.exp(-((q+47.)/12.)**2)
    f += 1.9*bump(1125.,16.)*ridge(29.,31.)
    r = np.clip(1.52*np.cos(theta),0.,1.)
    surface = y-f*r
    cut = ((np.abs(z-976.)<2.61)&(np.abs(a-17.6)<5.3))&(r>.7)
    return surface,cut


def ears(g,m):
    for s in (-1.,1.):
        def point(r,t,h):
            u,v = cos(t),sin(t)
            return (22.+s*(106.+h+r*(13.*v-3.*u)),
                    -82.-s*13.+r*(29.*u*(1.+.089*v)+9.*v),1020.+r*43.1*v)
        # A raised rim enclosing a real concave concha.
        rows = []
        for r,h in ((.32,-23.),(.87,-11.),(1.,4.),(.982,12.),(.829,16.6),
                    (.74,14.),(.586,3.),(.29,-1.4)):
            rows.append([point(r,s*tau*i/28,h) for i in range(28)])
        skin(g,rows,m.blue,True)
        data = []
        for a,b,r in ((-.94,.41,2.4),(-.52,.43,5.2),(-.04,.35,4.3),
                      (.7,.54,3.9),(1.34,.62,2.2)):
            data.append((*point(b,a,6.6),r))
        cord(g,data,m.blue)
        data = [(*point(r,a,h),w) for r,a,h,w in (
            (.77,3.58,9.,3.6),(.52,3.28,11.1,7.1),(.58,2.99,10.,5.),(.72,2.91,8.1,3.))]
        cord(g,data,m.blue)


def bust(st,m):
    g = Shape()
    # Tuck the lower neck behind the turned-down points of the collar.
    neck = []
    for z,rx,ry,x,y in curve(((739,95,94,16,9),(822,89,96,19,-6),
                              (872,79,94,22,-15),(911,85,98,22,-19),
                              (959,93,103,22,-30),(993,85,93,22,-48)),3):
        neck.append([(x+rx*sin(t),y-ry*cos(t)-5.*cos(7.*t+z*.014),z)
                     for t in np.arange(44)*tau/44])
    skin(g,neck,m.dark,True)
    x,y,z,t = skull_profile()
    y,cut = relief(x,y,z,t)
    relief_map = chisel(x,y,z)
    amount = np.interp(z,(878.,933.,960.,1100.,1144.,1220.,1246.),(.1,.49,.83,1.01,1.49,.86,.04))
    weather = amount*relief_map
    x += weather*np.sin(t)
    y -= weather*np.cos(t)
    x,y,hair = forelock(x,y,z,t)
    start = len(g.indices)
    skin(g,np.stack((x,y,z),axis=2),m.blue,True)
    # Small dark undercuts. The rear of the hair cap is hidden in most views.
    for mask,mat in ((cut,m.dark),):
        if mat not in g.mats:
            g.mats.append(mat)
        index = g.mats.index(mat)
        for j in np.flatnonzero(mask[:-1].ravel()):
            g.indices[start+j] = index
    ears(g,m)
    expression(g,m,x,y,z)
    put(st,FACE,g)
    comb(st,m,x,y,z,t)


def expression(g,m,x,y,z):
    # Narrow wedges under the cast lids and lips have tapered ends.
    # Shape the shadow with the geometry instead of painting mesh edges.
    a,b = x.shape[1]//3,(x.shape[1]*2)//3
    def plane(p,h):
        i = int(np.searchsorted(z[:,0],h))
        l = (h-z[i-1,0])/(z[i,0]-z[i-1,0])
        left = np.interp(p,x[i-1,a:b],y[i-1,a:b])
        right = np.interp(p,x[i,a:b],y[i,a:b])
        return left*(1.-l)+right*l
    def stroke(data,profile,mat):
        rows = []
        for p,h,u in data:
            rows.append([(p,plane(p,h+v*u)+d*u,h+v*u) for d,v in profile])
        skin(g,rows,mat,True)
    bevel = ((4.,-1.5),(4.,2.7),(-1.8,2.8),(-3.6,1.),(-2.4,-1.5))
    lid = ((5.,-.7),(5.,10.),(-.7,9.7),(-4.,5.1),(-5.1,.3),(-4.7,-.9))
    under = ((4.,-7.),(4.,1.),(-3.7,.4),(-3.3,-3.8),(-1.8,-6.6))
    for s in (-1.,1.):
        rows = []
        for u in np.linspace(-1.,1.,33):
            p = 22.+52.*s+26.8*u
            h = 1038.9-u*u*4.6-1.8*u*s+1.5*s
            rows.append((p,h,.054+.946*(1.-u*u)**.66))
        stroke(rows,bevel,m.dark)
        stroke([(p,h+3.*r,r) for p,h,r in rows],lid,m.blue)
        stroke([(p,h-5.6*r,r) for p,h,r in rows],under,m.blue)
        stroke([(p,1084.+(p-22.-s*52.)*s*.093,r) for p,h,r in rows],
               ((4.,-4.),(4.,6.),(-.9,6.),(-2.9,2.),(-3.4,-2.6)),m.blue)
    lips = [(22.+u*49.,940.7+4.2*u*u+1.2*u,.08+.92*(1.-u*u)**.54)
            for u in np.linspace(-1.,1.,41)]
    stroke(lips,bevel,m.dark)
    stroke([(p,h+2.7*r,r) for p,h,r in lips],lid,m.blue)
    stroke([(p,h-5.8*r,r) for p,h,r in lips],under,m.blue)



def hairline(t):
    return np.interp(t,(-pi,-2.38,-1.91,-1.53,-1.29,-1.081,-.898,-.653,-.411,
                        -.262,.087,.346,.581,.872,1.125,1.236,1.54,1.99,2.38,pi),
                     (984,1002,1032,1064,1072,1097,1127,1152,1168,
                      1173,1164,1181,1168,1137,1093,1072,1066,1029,997,984))


def forelock(x,y,z,t):
    v = z-hairline(t)
    fill = np.clip((v+4.)/9.,0.,1.)
    sweep = t+.008*(z-1170.)
    crown = np.exp(-((sweep+.15)/.863)**2)
    comb = np.sin(v*.482+3.78*t)+.41*np.cos(v*1.18+6.2*t)
    groove = np.exp(-((t-.38-.004*(z-1172.))/.049)**2)
    r = fill*(3.4+4.8*crown+comb-4.1*groove)
    r *= np.clip((1245.-z)/25.,0.,1.)
    return x+r*np.sin(t),y-r*np.cos(t),v>=0.


def comb(st,m,x,y,z,t):
    """Raised, tapered runs follow the cast from its asymmetric part."""
    g = Shape()
    az,h = t[0],z[:,0]
    def sample(a,b):
        u = np.interp(a,az,np.arange(len(az)))
        v = np.interp(b,h,np.arange(len(h)))
        i,j = min(int(u),len(az)-2),min(int(v),len(h)-2)
        def lerp(q):
            x0 = q[j,i]+(q[j,i+1]-q[j,i])*(u-i)
            x1 = q[j+1,i]+(q[j+1,i+1]-q[j+1,i])*(u-i)
            return x0+(x1-x0)*(v-j)
        return Vector((lerp(x),lerp(y),b))
    def lock(nodes,shade):
        path = curve(nodes,6)
        p = [sample(a,b) for a,b,w in path]
        rows = []
        for i,(a,b,w) in enumerate(path):
            w = float(w)
            n = (sample(a+.022,b)-sample(a-.022,b)).cross(
                sample(a,b+3.)-sample(a,b-3.)).normalized()
            along = (p[min(i+1,len(p)-1)]-p[max(i-1,0)]).normalized()
            side = n.cross(along).normalized()
            up = along.cross(side)
            rows.append([p[i]+w*u*side+(w*max(0.,v)+min(0.,v))*up
                         for u,v in ((-.87,-1.9),(.91,-2.1),(.99,.07),(.22,.54),
                                     (-.38,.45),(-1.,.03))])
        skin(g,rows,shade)
    for i in range(7):
        d = i*8.
        lock(((.363+.0022*d,1180.+.82*d,1.3),(.082,1169.+1.075*d,6.4),
              (-.317,1179.+d,7.95),(-.625,1160.+d,7.1),(-.90,1136.+1.296*d,6.4),
              (-1.191,1111.+1.631*d,4.36),(-1.43-.015*d,1088.+1.716*d,1.37)),
             m.dark if i in (1,4) else m.blue)
    for i in range(6):
        d = i*10.4
        lock(((.424+.002*d,1181.+d,1.3),(.682,1165.+1.073*d,6.86),
              (.918,1131.+1.391*d,6.7),(1.125,1106.+1.419*d,6.5),
              (1.612,1062.+1.95*d,2.1)),m.dark if i%3 else m.blue)
    for s in (-1.,1.):
        for i in range(8):
            d = i*14.
            lock(((s*1.292,1089.+1.24*d,1.1),(s*1.817,1081.+1.19*d,6.91),
                  (s*2.173,1052.+1.34*d,7.96),(s*2.556,1024.+1.31*d,6.14),
                  (s*2.965,1003.+1.25*d,1.9)),m.dark if i%3 else m.blue)
    put(st,HAIR,g)



def spectacles(st,m):
    """Both circular rims are open, with a swept brow bridge and two arms."""
    g = Shape()
    for sign in (-1.,1.):
        rim = []
        for k in range(56):
            t = tau*k/56
            row = []
            for r,d in ((-1.72,-3.26),(1.85,-3.26),(2.42,-2.44),
                        (2.42,2.88),(1.69,3.62),(-1.96,3.62),
                        (-2.26,3.11),(-2.26,-2.78)):
                dx = sign*52.1+(30.64+r)*cos(t)
                z = 1038.9+(29.41+r)*sin(t)+.013*dx
                y = -230.+.00249*dx*dx-.057*dx+.068*(z-1039.)
                row.append((22.+dx,y+d,z))
            rim.append(row)
        skin(g,rim,m.edge,True,True)
        cord(g,[(22.+sign*x,y-sign*r,z,w,h) for x,y,z,r,w,h in (
            (82.,-212.,1045.,4.6,4.4,3.9),(94.,-194.,1047.,5.,4.66,3.4),
            (109.,-148.,1055.,7.,4.55,3.3),(117.,-105.,1060.,12.,4.6,3.6),
            (119.,-80.,1061.,13.,4.7,3.6),(109.,-56.,1047.,14.,3.7,3.3))],
            m.edge,8,3,(0.,0.,1.))
    cord(g,[(x,y,z,r,h) for x,y,z,r,h in (
        (1.,-229.,1044.,4.1,3.9),(8.,-232.,1046.7,3.9,3.7),
        (22.,-233.8,1048.1,3.8,3.7),(37.,-233.,1047.6,3.9,3.7),
        (44.,-230.,1045.,4.1,3.9))],m.edge,10,3,(0.,0.,1.))
    put(st,SPEC,g)



# Height, centre line, half-width and the front/back planes. The right
# shoulder sits further forward; the seam follows the same quarter-turn.
SHIRT = np.array((
    (55.,-7.,222.,-138.,169.),
    (102.,-5.,234.,-158.,206.),
    (147.,-3.,247.,-173.,205.),
    (235.,-3.,221.,-174.,206.),
    (276.,-2.,227.,-171.,208.),
    (318.,-1.,227.,-137.,198.),
    (367.,0.,211.,-121.,209.),
    (409.,0.,201.,-137.,224.),
    (451.,1.,208.,-132.,236.),
    (498.,2.,216.,-125.,242.),
    (590.,6.,224.,-117.,232.),
    (675.,12.,242.,-97.,216.),
    (733.,18.,262.,-84.,189.),
    (771.,23.,276.,-70.,166.),
    (793.,28.,270.,-54.,149.),
    (819.,29.,217.,-39.,132.),
    (856.,26.,130.,-21.,104.),
    (873.,20.,81.,-18.,78.)))


def chest(z):
    return [np.interp(z,SHIRT[:,0],v) for v in SHIRT.T[1:]]


def chest_plane(x,z,a):
    # Finite facets over the sternum with shorter valleys under both arms.
    y = a-.162*x
    y += 7.2*np.sin(.033*x+.047*z)*np.exp(-((z-423.)/137.)**2)
    y -= 5.7*np.sin(.055*x+.022*z)*np.exp(-((z-790.)/139.)**2)
    edge = np.clip((np.abs(x)-41.)/116.,0.,1.)
    line = np.abs(x-.283*(874.-z)*np.sign(x))-106.
    y += 16.2*np.exp(-(line/16.)**2)*edge*np.exp(-((z-779.)/112.)**2)
    y -= 13.4*np.exp(-((line+19.)/19.)**2)*edge*np.exp(-((z-779.)/127.)**2)
    # The low, broad diagonal above the lap has a pronounced undercut.
    for h,r,w,k in ((422.,.121,13.,14.),(394.,.129,21.,-11.6),
                    (351.,.142,17.,12.4),(331.,.147,9.,-9.1)):
        y -= k*np.exp(-((z-h-r*x)/w)**2)
    return y+.93*chisel(x,y,z)


def front(x,z):
    c,w,a,b = chest(z)
    d = np.clip((x-c)/w,-1.,1.)
    depth = chest_plane(x,z,a)
    back = b-.146*x
    return depth+(back-depth)*.5*(1.-np.sqrt(1.-np.abs(d)**3.9))


def tunic(g,m):
    t = np.arange(72)*tau/72
    pieces = []
    for a,b in zip(SHIRT,SHIRT[1:]):
        pieces.extend(np.linspace(a[0],b[0],max(2,int((b[0]-a[0])//13)),endpoint=False))
    z = np.array([*pieces,SHIRT[-1,0]])[:,None]
    c,w,a,b = chest(z)
    x = c+w*np.sign(np.sin(t))*np.abs(np.sin(t))**(2./3.9)
    near = chest_plane(x,z,a)
    far = b-.146*x+2.63*chisel(x,x*.163,z)
    y = .5*((near+far)+(near-far)*np.cos(t))
    z = np.broadcast_to(z,x.shape)
    skin(g,np.stack((x,y,z),axis=2),m.blue,True)


def button(g,m,x,y,z,r):
    # Cast in one piece with a shallow central dish and a thin raised lip.
    rows = []
    for v,h in ((.77,-5.),(.97,-.3),(1.,3.8),(.91,5.3),(.68,5.8),
                (.57,4.1),(.44,3.5),(.21,4.4)):
        rows.append([(x+r*v*cos(t),y-h-r*v*.176*cos(t),z+r*v*sin(t))
                     for t in np.arange(18)*tau/18])
    skin(g,rows,m.edge,True)


def fastening(g,m):
    def seam(u,v):
        z = 347.+v*429.
        x = 9.+.051*(z-347.)+(u-.519)*43.
        return x,front(x,z)-4.9-2.91*sin(pi*u)+1.21*cos(z*.127),z
    cloth(g,m.blue,seam,5,43,(0.,9.,0.))
    for h in (451.,603.):
        x = 9.+.051*(h-347.)
        y = front(x,h)-9.2
        button(g,m,x,y,h,16.)
    for sign in (-1.,1.):
        cx,top = (-119.,667.) if sign<0 else (158.,670.)
        # Offset one flap to clear the sleeve. The casings project from
        # the chest and turn into the shadows under each sleeve.
        def cover(u,v):
            x = cx+(2.*u-1.)*67.
            z = top-120.+114.*v
            return x,front(x,z)-(5.+3.3*sin(u*pi)),z
        cloth(g,m.blue,cover,12,11,(0.,10.,0.))
        def flap(u,v):
            x = cx+(2.*u-1.)*72.-4.*sign*(1.-v)
            notch = max(0.,1.-abs(u-.5)*4.)
            z = top+6.*sin(pi*u)-77.*(1.-v)-17.*notch*(1.-v)
            z += (u-.5)*(-11.*sign)+1.49*cos(9.*u)
            y = front(x,z)-(15.+3.26*sin(u*pi)-4.*v)
            return x,y,z
        cloth(g,m.blue,flap,16,11,(0.,20.,0.))
        x,y,z = flap(.5,.286)
        button(g,m,x,y,z,14.1)
        cord(g,[(*flap(u,.95),2.11) for u in np.linspace(.013,.987,10)],m.blue,7,1)


def collar(g,m):
    ring = []
    for f in (0.,.06,.68,.92,1.):
        row = []
        for t in np.arange(46)*tau/46:
            a,b = sin(t),cos(t)
            w = 135.-35.*f
            x = 19.+w*a
            y = 8.-23.*f-(121.-21.*f)*b-.15*w*a
            z = 815.-42.*b+f*(70.-12.*b)
            row.append((x,y,z))
        ring.append(row)
    skin(g,ring,m.blue)
    for s in (-1.,1.):
        # Two pointed leaves. Each meets both the neck band and the coat.
        def tip(u,v):
            q = u if s>0 else 1.-u
            hem = np.interp(q,(0.,.306,.651,1.),(792.,750.,779.,814.))
            z = (1.-v)*hem+v*(825.+51.*q)
            p = 22.+s*(9.-7.*v+q*(104.-9.*v))
            y = -126.+83.*q*q-5.*s-5.*sin(q*pi)+14.*v-.152*(p-22.)
            return p,y,z
        cloth(g,m.blue,tip,13,8,(0.,28.,0.))
        cord(g,[(*tip(u,.019),1.98) for u in np.linspace(.019,.98,9)],m.edge,7,1)


def shoulder_folds(g,m):
    # Paired high planes on the shoulders, with shorter wedge cuts beside
    # the placket. These edges follow the coat surface into the collar.
    profile = ((-.99,4.),(-1.,-.13),(-.23,-.87),(.26,-1.),
               (.90,-.16),(1.,3.7))
    for sign in (-1.,1.):
        for samples in (
            ((665.,154.,4.,1.4),(703.,145.,25.,8.),(765.,109.,19.,16.),
             (821.,98.,11.,7.1),(854.,73.,2.,.9)),
            ((691.,218.,3.,1.1),(716.,191.,19.,11.1),(784.,141.,24.,14.8),
             (830.,112.,6.,3.),(848.,94.,3.,.8))):
            rows = []
            for z,p,w,h in curve(samples,4):
                row = []
                for u,r in profile:
                    x = 23.+sign*p+u*w
                    y = front(x,z)+r*(h if r<0. else 1.)
                    row.append((x,y,z))
                rows.append(row)
            skin(g,rows,m.blue)
    # Short valleys on the belly end before the pockets. Each lip is
    # broader near its high end, where the sleeve bears on the tunic.
    for seq in (((-158,487,2.5),(-112,473,13.),(-49,455,8.),(-14,446,2.)),
                ((33,503,2.),(76,498,8.),(112,509,13.),(147,529,1.8)),
                ((24,405,2.),(58,432,10.),(114,440,14.),(149,435,1.5)),
                ((-142,373,3.),(-68,396,16.),(-9,412,2.1))):
        rows = []
        for x,h,w in curve(seq,4):
            row = []
            for u,r in profile[::-1]:
                z = h+w*u
                row.append((x,front(x,z)+r*(w*.86 if r<0. else 1.7),z))
            rows.append(row)
        skin(g,rows,m.blue)


def coat(st,m):
    g = Shape()
    tunic(g,m)
    shoulder_folds(g,m)
    fastening(g,m)
    collar(g,m)
    put(st,COAT,g)



# The two shoulders and the creases below them are deliberately asymmetric.
SLEEVES = (
    ((256,-225,-83,44,35),(285,-247,-57,68,81),(319,-257,-41,83,97),
     (375,-263,-21,93,110),(426,-265,-2,96,120),(477,-260,14,90,102),
     (523,-254,21,85,96),(566,-245,35,86,94),(622,-235,47,78,93),
     (680,-215,61,77,98),(734,-205,74,73,91),(779,-193,70,71,76),
     (806,-181,68,65,58),(830,-155,72,39,29)),
    ((281,204,-119,33,42),(307,215,-129,52,86),(353,229,-124,65,104),
     (396,229,-129,83,102),(442,240,-116,80,103),(479,239,-82,87,113),
     (539,252,-61,90,113),(590,258,-49,91,107),(630,267,-25,89,115),
     (704,276,-24,88,114),(741,281,-22,86,104),(773,271,-14,84,91),
     (793,241,3,76,81),(810,206,13,69,57),(832,154,29,44,31)))


def drape(lo,hi,u,v,ridges,mask):
    # Transport each ring along the slant of its fold. The front and the
    # back of a valley remain distinct even where their slopes converge.
    span = hi-lo
    limit = .039*span
    centres = [lo+0.*u]
    for i,(z,tilt,wrap,width,amp) in enumerate(ridges):
        row = np.maximum(centres[-1]+limit,z+tilt*u+wrap*v)
        centres.append(np.minimum(row,hi-limit*(len(ridges)-i)))
    centres.append(hi+0.*u)
    height,delta = [centres[0]],[u*0.]
    before = lo
    for i,(z,tilt,wrap,width,amp) in enumerate(ridges):
        middle = centres[i+1]
        left = np.minimum(width,.87*(middle-centres[i]))
        right = np.minimum(width,.87*(centres[i+2]-middle))
        # Additional rings between folds follow broad upper-arm contours.
        q = height[-1]
        for f in np.linspace(0.,1.,max(3,round((z-before)/span*27.)))[1:-1]:
            height.append(q*(1.-f)+(middle-.44*left)*f)
            delta.append(0.*u)
        # A fold dies out before circling the arm. Alternate the exposed
        # facet, as in the view looking along each forearm.
        tip = (1. if i%2 else -1.)*(1. if tilt>0. else -1.)
        local = np.clip(.47+.26*tip*u+.26*np.sin(3.71*u+2.84*v+i*1.91),.06,.98)
        for k,a in ((-.46,0.),(-.167,-.47),(.046,.99),(.29,.68),(.612,.06)):
            height.append(middle+(left if k<0 else right)*k)
            delta.append(amp*a*mask*local)
        before = z
    q = height[-1]
    for f in np.linspace(0.,1.,max(4,round((hi-before)/span*37.)))[1:]:
        height.append(q*(1.-f)+hi*f)
        delta.append(0.*u)
    return np.asarray(height),np.asarray(delta)


def sleeve(g,m,index):
    folds = (((393,46,20,26,17),(423,-39,7,24,21),(477,-19,11,25,27),
              (521,59,-13,24,21),(583,8,27,23,18),(658,-42,33,28,14)),
             ((388,-62,-25,25,15),(420,39,0,20,18),(462,-69,5,32,22),
              (545,49,-48,27,23),(588,-45,29,27,16),(660,26,13,25,11)))
    t = np.arange(44)*tau/44
    u,v = np.sin(t),-np.cos(t)
    data = np.array(SLEEVES[index])
    hit = np.clip(.62-.57*v,0.,1.)
    z,amount = drape(data[0,0],data[-1,0],u,v,folds[index],hit)
    a,b,w,d = [np.interp(z,data[:,0],row) for row in data.T[1:]]
    weather = 2.25*chisel(u*w,v*d,z)+3.31*np.sin(7.*t+.018*z)
    dx = amount+weather
    x = a+(w+dx)*u
    y = b+(d+dx)*v
    skin(g,np.stack((x,y,np.broadcast_to(z,x.shape)),axis=2),m.blue,False)


ELBOWS = ((-258.,-29.,373.),(222.,-114.,382.))
WRISTS = ((-172.,-372.,254.),(25.,-396.,244.))


def forearm(g,m,index):
    elbow,wrist = np.array(ELBOWS[index]),np.array(WRISTS[index])
    direction = wrist-elbow
    length = np.linalg.norm(direction)
    axis = direction/length
    across = np.cross((0.,0.,1.),axis)
    across /= np.linalg.norm(across)
    up = np.cross(axis,across)
    # All rings stay perpendicular to the wrist axis, including the tight
    # creases at the elbow. The inside of the elbow cannot fold into itself.
    t = np.arange(38)*tau/38.
    u,v = np.cos(t),np.sin(t)
    creases = (((.27,-.049,.031,.091,12.),(.413,.066,-.04,.055,16.),
                (.46,-.063,.083,.057,14.),(.628,-.019,-.049,.063,9.)),
               ((.247,.115,.116,.086,16.),(.397,-.062,.042,.091,12.),
                (.535,.091,-.074,.090,23.),(.601,-.047,.019,.066,19.),
                (.695,-.068,.034,.039,12.)))
    def trace(q,r,w,shift,wave=0.):
        offset = wave+chisel(r*u,w*v,q*length)*1.76+3.82*np.sin(7.*t+2.63*q)
        pp = elbow+np.outer(q,direction)+np.outer(shift,across)
        a = np.sign(u)*np.abs(u)**.81
        b = np.sign(v)*np.abs(v)**.77
        return pp+np.outer((r+offset)*a,across)+np.outer((w+offset)*b,up)
    data = ((-.149,47.,65.,0.),(-.052,81.,92.,0.),(.076,92.,108.,-4.),
            (.266,92.,104.,-12.),(.513,82.,92.,-13.),(.707,75.,82.,-6.),
            (.882,68.,73.,0.),(.977,59.,64.,0.))
    data = np.array(data)
    q,d = drape(data[0,0],data[-1,0],u,v,creases[index],np.clip(.675+.52*v,.1,1.))
    r,w,shift = [np.interp(q,data[:,0],row) for row in data.T[1:]]
    skin(g,[trace(*p) for p in zip(q,r,w,shift,d)],m.blue)
    # The doubled cuff has a narrow revealed rim around the opening.
    skin(g,[trace(*p) for p in ((.858,75.,82.,0.),(.872,76.,82.,0.),
                                  (.994,71.,72.,0.),(1.008,69.,71.,0.),
                                  (1.009,57.,62.,0.),(.946,54.,59.,0.))],m.blue)


def arms(st,m):
    g = Shape()
    for index in (0,1):
        sleeve(g,m,index)
        forearm(g,m,index)
    put(st,ARMS,g)



# Z is measured up from the seat. The loaded leg passes beneath the
# crossed knee. Its heel and the outer corner of its toe meet the paving.
KNEES = (
    ((-542,-108,-622,76,89),(-528,-108,-618,82,103),
     (-490,-105,-612,81,104),(-436,-92,-601,76,107),
     (-356,-78,-578,91,115),(-272,-68,-563,102,118),
     (-211,-61,-556,108,115),(-141,-52,-539,105,117),
     (-79,-39,-512,111,113),(-26,-31,-483,114,117),
     (40,-25,-466,107,113),(78,-27,-463,76,89)),
    ((-338,84,-785,79,102),(-324,86,-782,87,114),
     (-277,83,-777,84,109),(-215,71,-749,89,122),
     (-163,54,-724,93,120),(-86,24,-675,107,120),
     (-17,4,-641,109,124),(43,-14,-607,111,119),
     (82,-30,-574,111,124),(145,-42,-541,102,123),
     (193,-54,-531,94,107),(221,-59,-520,73,91),
     (243,-70,-490,36,62)))


def shins(g,m,index):
    data = np.array(KNEES[index])
    t = np.arange(42)*tau/42
    u,v = np.sin(t),-np.cos(t)
    ridges = (((-493.,18.,-23.,17.,15.),(-438.,-26.,15.,25.,9.),
               (-223.,17.,-12.,26.,12.),(-143.,-54.,-36.,32.,11.),
               (-73.,54.,4.,23.,13.)),
              ((-281.,27.,-21.,19.,12.),(-206.,-18.,27.,20.,16.),
               (-123.,25.,18.,22.,12.),(-63.,-32.,-15.,28.,14.),
               (12.,41.,7.,28.,21.),(55.,-25.,-17.,24.,19.),
               (147.,24.,13.,36.,12.)))
    c = .535 if index else -.286
    a = np.abs(u)**.874*np.sign(u)
    b = np.abs(v)**.911*np.sign(v)
    def profile(z,k):
        x,y,w,d = [np.interp(z,data[:,0],row) for row in data.T[1:]]
        if index:
            taper = np.interp(z,(-338.,-228.,12.,147.,218.),(.33,1.,1.,.54,.12))
            w = w-6.*taper
            d = d-11.*taper
            y = y+5.1*taper
        fy = np.cos(t+.0014*z)
        knife = np.clip((fy-.951)/.05,0.,1.)
        delta = k+3.1*np.sin(6.*t+.01*z)+2.03*chisel(u*w,v*d,z)+13.6*knife
        left = (w+delta)*a
        front = (d+delta)*b
        slope = (np.clip((-z-173.)/149.,0.,1.) if index else 0.)
        return np.stack((x+left*cos(c)-front*sin(c),y+left*sin(c)+front*cos(c),
                         z-slope*(.303*left+.249*front)),axis=-1)
    z,k = drape(data[0,0],data[-1,0],u,v,ridges[index],np.maximum(.47,-v))
    skin(g,profile(z,k),m.blue)
    # Separate turned-up hem with an irregular lower edge.
    end = data[0,0]
    rows = [profile(end+h+u*3.1,k) for h,k in (
        (-4.,2.),(-1.,6.),(7.,5.8),(49.,6.),(52.,4.),(54.,-.6))]
    skin(g,rows,m.blue)


def thigh(g,m,index):
    # A lower thigh extends from the right hip. The other tilts up to the
    # hand and crosses in front of it, with a flatter bearing surface.
    stations = (((155,101,81,92,59),(92,115,94,127,92),(-45,119,114,138,112),
                 (-171,113,116,133,113),(-270,101,109,121,105),(-331,74,83,120,108),
                 (-402,27,37,117,102),(-469,-21,14,106,97),(-528,-29,6,73,71)),
                ((159,-122,88,79,56),(72,-131,103,124,101),(-74,-138,125,129,124),
                 (-169,-150,134,130,124),(-261,-157,137,119,129),(-332,-141,139,103,125),
                 (-405,-108,154,98,116),(-493,-72,159,99,94),(-553,-41,157,84,78),
                 (-622,-14,149,46,50)))
    rows = []
    t = np.arange(36)*tau/36
    a,b = np.cos(t),np.sin(t)
    for y,x,z,w,h in curve(stations[index],5):
        fold = (7.24*np.sin(.051*y+3.16*t)+2.19*chisel(w*a,y,h*b))
        xx = x+(w+fold)*a
        hh = z+(h+fold)*np.sign(b)*np.abs(b)**.85
        clearance = min(3.,3.+min(0.,y+281.)*.97)
        hh = np.maximum(clearance,hh)
        rows.append(list(zip(xx,np.full_like(xx,y),hh)))
    skin(g,rows,m.blue)


def pants(st,m):
    g = Shape()
    for index in (0,1):
        thigh(g,m,index)
        shins(g,m,index)
    put(st,LEGS,g)



# Both shoes follow the worn casting, with the raised foot tipped forward.
# The first centre line is the contact strip on the pavement, heel to toe.
FEET = (((-72.,-513.),(-226.,-899.)),((68.,-707.),(277.,-1057.)))


def leather(g,m,index):
    a,b = map(np.asarray,FEET[index])
    along = b-a
    normal = np.array((-along[1],along[0]))/np.linalg.norm(along)
    def high(u):
        return (-462.+102.*u if index else -HEIGHT*1000.-.26)
    def widths(u):
        return np.interp(u,(0.,.049,.164,.31,.426,.627,.78,.902,.976,1.),
                           (29.,56.,61.,59.,58.,69.,67.,61.,42.,19.))
    def point(u,r,h):
        mid = a+u*along+normal*(r+6.3*sin(5.31*u))
        return (*mid,high(u)+h)
    def arch(u):
        return np.interp(u,(0.,.229,.386,.547,.689,.831,.944,1.),
                          (18.,18.,24.,4.,.1,.1,7.,14.))
    sole = []
    upper = []
    for u in np.linspace(0.,1.,34):
        w = widths(u)
        rise = arch(u)
        sole.append([point(u,d*(w+k),rise+h) for d,k,h in (
            (-1.,-4.,0.),(1.,-4.,0.),(1.,.6,3.3),(1.,1.4,12.5),
            (1.,-2.,16.),(-1.,-2.,16.),(-1.,1.4,12.5),(-1.,.6,3.3))])
        h = np.interp(u,(0.,.058,.16,.28,.393,.537,.684,.878,.975,1.),
                       (65.,83.,126.,144.,117.,79.,61.,49.,41.,31.))
        q = max(14.,h-rise-13.)
        edge = []
        for d,v in ((-.874,0.),(.874,0.),(.97,.17),(.937,.46),(.836,.76),
                    (.539,.94),(.17,1.),(-.293,1.),(-.72,.912),(-.933,.633),
                    (-.965,.321),(-.94,.107)):
            crease = (2.65*sin(51.*u+1.72*d)+3.14*sin(84.*u-2.7*d))
            p = np.clip(1.-abs(u-.495)*4.7,0.,1.)
            edge.append(point(u,d*w,rise+11.9+v*(q+crease*p)))
        upper.append(edge)
    skin(g,sole,m.dark)
    skin(g,upper,m.blue)
    # Proud welts, a solid rear block, and a broad rubbed toe.
    for s in (-1.,1.):
        cord(g,[(*point(u,s*widths(u),arch(u)+13.87),2.52)
                for u in np.linspace(.017,.985,19)],m.edge,7,2)
    rows = []
    for u in (.009,.029,.12,.214,.269):
        w = widths(u)-3.
        rows.append([point(u,r*w,h) for r,h in ((-.91,0.),(.91,0.),(1.,2.9),
            (1.,24.),(.93,28.),(-.93,28.),(-1.,24.),(-1.,2.9))])
    skin(g,rows,m.dark)
    rows = []
    for u in np.linspace(.889,.993,11):
        w = widths(u)
        z = np.interp(u,(.684,.878,.975,1.),(61.,49.,41.,31.))-.44
        k = np.interp(u,(.889,.937,.98,1.),(.081,.377,.43,.22))
        rows.append([point(u,r*w*k,z+v) for r,v in (
            (-.77,-8.),(.77,-8.),(.98,-5.),(.91,-.41),
            (.34,.13),(-.4,-.29),(-1.,-1.97))])
    skin(g,rows,m.edge)
    cord(g,[(*point(.982-.014*u*u,u*widths(.982),38.5),1.91)
            for u in np.linspace(-.705,.74,9)],m.worn,7,1)


def shoes(st,m):
    g = Shape()
    leather(g,m,0)
    leather(g,m,1)
    put(st,SHOES,g)



# The two wrists emerge at different angles. The lower hand comes up
# round the outside of the upper one. Fingers and both thumbs are full
# sweeps and meet the palms, including the portions hidden by the cuffs.
FINGERS = ((-167.,-450.,269.,-112.,-534.,241.,11.9),
           (-145.,-455.,279.,-85.,-547.,247.,13.2),
           (-123.,-456.,282.,-58.,-556.,255.,13.6),
           (-102.,-450.,285.,-40.,-550.,264.,12.5))


def finger(g,m,i,data):
    x,y,z,a,b,c,w = data
    start,end = np.array([x,y,z]),np.array([a,b,c])
    direction = end-start
    axis = direction/np.linalg.norm(direction)
    u = np.cross((0.,0.,1.),axis)
    u /= np.linalg.norm(u)
    v = np.cross(axis,u)
    rows = []
    for q,k,h in ((-.06,.81,0.),(.084,1.07,2.2),(.214,1.056,2.1),(.302,1.,2.6),
                  (.329,.84,1.1),(.347,.975,2.8),(.413,1.051,2.4),(.478,.948,2.6),
                  (.563,.881,2.8),(.651,.943,2.6),(.669,.82,1.51),(.682,.916,2.8),
                  (.715,.791,1.9),(.731,.91,2.7),(.786,.893,2.3),(.887,.78,1.5),
                  (.971,.628,.72),(1.,.239,0.)):
        centre = start+direction*q+v*(h+7.62*sin(pi*q))+u*(1.7*i*sin(tau*q))
        rows.append([centre+u*w*k*p+v*w*k*r for p,r in (
            (-.63,-.86),(.57,-.89),(.949,-.41),(.991,.313),(.699,.79),
            (.12,.923),(-.646,.868),(-.953,.411),(-.936,-.344))])
    skin(g,rows,m.edge)
    # A low facet for the nail, just under the rolled fingertip.
    rows = []
    for q,k,r,f in ((.802,.875,2.3,.27),(.833,.841,1.9,.57),
                    (.887,.78,1.5,.62),(.957,.657,.7,.43)):
        mid = start+q*direction+u*(1.7*i*sin(tau*q))
        h = 7.62*sin(pi*q)+k*w*.923+r+1.
        wid = w*f
        rows.append([mid+(a*wid)*u+(h+b)*v for a,b in (
            (-1.,-4.7),(1.,-4.7),(1.,-.74),(.61,0.),(-.49,.07),(-1.,-1.05))])
    skin(g,rows,m.blue)


def hands(st,m):
    g = Shape()
    # The two palms meet above the raised thigh.
    cord(g,((-183.,-338.,262.,38.,38.),(-179.,-363.,271.,49.,35.),
            (-162.,-393.,276.,57.,34.),(-149.,-423.,280.,57.,30.),
            (-139.,-454.,278.,52.,27.),(-132.,-469.,272.,39.,20.)),
         m.blue,15,3,(1.,0.,.18),False)
    cord(g,((52.,-365.,245.,42.,42.),(18.,-395.,236.,47.,44.),
            (-41.,-428.,236.,49.,40.),(-84.,-448.,232.,54.,36.),
            (-124.,-451.,229.,52.,36.),(-157.,-449.,226.,43.,31.),
            (-178.,-443.,224.,32.,21.)),m.blue,15,3,(0.,1.,.095),False)
    for k,data in enumerate(FINGERS):
        finger(g,m,k,data)
    # Thumb of the upper hand, in front of the edge of the other thumb.
    cord(g,((-159.,-398.,282.,20.,17.),(-127.,-422.,297.,18.,16.),
            (-104.,-443.,301.,18.,16.),(-82.,-455.,305.,15.,14.),
            (-64.,-467.,303.,14.,12.),(-52.,-467.,301.,8.,9.)),
         m.edge,11,3,(0.,0.,1.),False)
    cord(g,((-15.,-418.,251.,18.,22.),(-31.,-439.,266.,18.,21.),
            (-38.,-459.,282.,16.,17.),(-51.,-467.,296.,16.,16.),
            (-62.,-472.,301.,9.,10.)),m.blue,11,3,(0.,1.,0.),False)
    for k in range(4):
        p = np.array([-198.+18.3*k,-427.-19.7*k,213.+4.1*k])
        pts = [(*(p+(16.-25.*sin(t),4.-8.3*t,22.4-22.4*cos(t))),
                13.1-4.5*max(0.,t-1.5)) for t in np.linspace(-.94,2.48,18)]
        cord(g,pts,m.blue,10,1,(0.,1.,0.),False)
    put(st,HANDS,g)



def install(st):
    m = Cast()
    seat(st)
    bust(st,m)
    spectacles(st,m)
    coat(st,m)
    arms(st,m)
    pants(st,m)
    shoes(st,m)
    hands(st,m)


def verify():
    sc,old = scene('31'),scene('01')
    bpy.context.view_layer.update()
    for name in SOURCE:
        require(name in old.objects and name not in sc.objects,'Source statue state '+name)
    placement = Matrix.Translation((*CENTRE,BASE+HEIGHT)) @ Matrix.Rotation(ANGLE,4,'Z')
    keys = (SEAT,FACE,HAIR,SPEC,COAT,ARMS,LEGS,SHOES,HANDS)
    own = {k:sc.objects[TAG+k] for k in keys}
    # Only the two eyeglass rims have a through-hole. All other parts
    # are individually closed surfaces, from the minute nails to the slab.
    counts = (8,19,29,5,25,6,6,14,16)
    for k,n in zip(keys,counts):
        ob = own[k]
        m = ob.data
        require(ob.name not in old.objects and not ob.hide_render,
                'Shared or hidden scholar part '+k)
        require(max(abs(x-y) for a,b in zip(ob.matrix_world,placement)
                    for x,y in zip(a,b))<.00018,'Displaced scholar part '+k)
        require(len(m.vertices)-len(m.edges)+len(m.polygons)==2*(n-2*(k==SPEC)),
                'Broken scholar surface '+k)
    volumes = {k:tree([ob],placement) for k,ob in own.items()}
    for a,b in ((SEAT,LEGS),(LEGS,SHOES),(LEGS,HANDS),(HANDS,ARMS),
                (ARMS,COAT),(LEGS,COAT),(COAT,FACE),(FACE,SPEC),(FACE,HAIR)):
        require(volumes[a].overlap(volumes[b]),'Lost contact '+a+' / '+b)
    for a,b in ((SEAT,SHOES),(SEAT,HANDS),(SHOES,HANDS),(SPEC,COAT)):
        require(not volumes[a].overlap(volumes[b]),'Scholar clash '+a+' / '+b)
    def cast(k,p,d,length=1.):
        return volumes[k].ray_cast(p,d,length)[0]
    for s in (-1.,1.):
        for t in (-1.,1.):
            p = (s*.789,t*.27,.041)
            q = cast(SEAT,p,(0.,0.,-1.))
            require(q and abs(q.z)<.00025,'Seat top corner')
        x = .022+s*.0521
        require(not cast(SPEC,(x,-.34,1.039),(0.,1.,0.)),'Occluded spectacle rim')
        for h in (1.0095,1.0683):
            q = cast(SPEC,(x,-.34,h),(0.,1.,0.))
            require(q and -.24<q.y<-.19,'Open spectacle rim')
        p = cast(FACE,(x,-.34,1.039),(0.,1.,0.))
        require(p and -.23<p.y<-.16,'Missing bronze eyelid')
    for x in (-.55,.54):
        for y in (-.212,.198):
            p = cast(SEAT,(x,y,-.711),(0.,0.,1.))
            require(p and abs(p.z+.653)<.00024,'Stone foot')
    for u in (.119,.764):
        a,b = FEET[0]
        x,y = ((l+u*(r-l))*.001 for l,r in zip(a,b))
        p = cast(SHOES,(x,y,-.766),(0.,0.,1.))
        require(p and abs(p.z+HEIGHT)<.00065,'Grounded shoe')
    p = cast(SHOES,(.194,-.987,-.71),(0.,0.,1.))
    require(p and .194<p.z+HEIGHT<.362,'Crossed foot')
    q = cast(FACE,(.026,-.34,.985),(0.,1.,0.))
    require(q and -.27<q.y<-.24,'Facial projection')
    top = max(v.co.z for v in own[FACE].data.vertices)
    require(abs(top-1.246)<.002,'Scholar height')
    return dict(surfaces=sum(counts),objects=len(own),height=round(top+HEIGHT,4),
                seat=HEIGHT,rims=2,locks=counts[2],fingers=10)
