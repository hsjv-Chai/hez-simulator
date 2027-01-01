# SPDX-License-Identifier: GPL-3.0-or-later
"""Small shared sprays for the approach to Zhengxing Pavilion, scene 31.

Fine folded leaves on tapered shoots. The clipped shrubs, the narrow-leaf
border and the sward each use their own growth habit. Colours and the exact
leaf distribution are estimates from V06 and V07.
"""
from math import atan2, cos, pi, sin, sqrt, tau
from random import Random

import numpy as np
from mathutils import Matrix, Vector

from gallery_fittings import TAG, finish
from gallery_grass import translucency
from gallery_surface import Finish, PREFIX
from kit import Shape, d
from survey_parts import require


Z = Vector((0.,0.,1.))
LEAF = '叶面浓淡'
RIB = '主脉亮线'
STOCK = '廊侧·'
NOTE = 'V06 和 V07，按林下的宽叶、窄叶、麦冬和残叶分组。枝向、叶色及遮挡侧的分布为估计。'


def direction(a,z=.0):
    return Vector((cos(a),sin(a),z))


def unit(a):
    return a.normalized()


def skin(name,rgb,amount,roughness):
    saved = d.materials.get(PREFIX+'林下·'+name)
    if saved:
        return saved
    f = Finish('林下·'+name,rgb,roughness)
    leaves = f.node('Attribute')
    leaves.attribute_name = LEAF
    vein = f.node('Attribute')
    vein.attribute_name = RIB
    wax = f.noise(98.3,3.17,.55)
    pore = f.noise(386.,2.77,.627)
    strip = f.ramp(vein.outputs['Fac'],.779,.952,.0,1.)
    pocket = f.ramp(f.noise(1.48,4.26,.683),.267,.659,.59,1.31)
    light = f.ramp(f.node('ObjectInfo').outputs['Random'],.0,1.,.759,1.26)
    shade = f.mul(f.ramp(wax,.19,.811,.754,1.237),pocket,light)
    leaf = f.mix(leaves.outputs['Color'],shade)
    midrib = f.mix(leaf,(.352,.431,.236,1.),f.mul(strip,.307),'MIX')
    f.set('Base Color',midrib)
    f.set('Roughness',f.ramp(pore,.296,.751,roughness-.098,roughness+.14))
    f.set('Specular IOR Level',.351)
    f.relief(f.add(pore,f.mul(strip,1.26)),.00046,.48)
    translucency(f,midrib,amount)
    return f.ready()


def palette():
    return [skin(*args) for args in (
        ('蜡面叶',(.056,.139,.061),.307,.459),
        ('窄尖叶',(.074,.179,.079),.356,.56),
        ('宿叶',(.06,.177,.079),.41,.627),
        ('枯叶',(.269,.158,.072),.171,.821))]


HEAVY = ((.023,.069,.028),(.047,.129,.058),(.027,.097,.041),
         (.058,.147,.063),(.078,.184,.089),(.127,.234,.105),(.21,.272,.086))
NEW = ((.032,.09,.037),(.061,.157,.066),(.079,.139,.027),
       (.058,.187,.065),(.095,.225,.076),(.126,.239,.113),(.192,.281,.064))
GRASS = ((.019,.089,.043),(.038,.136,.061),(.039,.148,.064),
         (.06,.163,.067),(.052,.184,.086),(.083,.198,.107),(.119,.238,.107))
RUST = ((.116,.071,.037),(.254,.159,.088),(.362,.244,.105),(.329,.166,.073),
        (.465,.242,.126),(.461,.318,.212),(.269,.126,.062))


class Shoot(Shape):
    """Closed sections fold out from the rib. No flat alpha cards."""
    def __init__(self,seed,mats):
        super().__init__()
        self.rng = Random(seed)
        self.leaf = mats
        self.bark = finish('木廊细枝',(.073,.043,.021),.807)
        self.neck = finish('木廊青梗',(.111,.117,.032),.691)
        self.tints = []
        self.widths = []
        self.count = 0

    def stem(self,p,q,r,R,n=4):
        self.rod(p,q,r,self.neck if r<.004 else self.bark,n,R)

    def leaf_surface(self,points,faces,weights,rgb,slot):
        gap = len(self.verts)-len(self.tints)
        if gap:
            self.tints.extend([(.04,.026,.009,1.)]*gap)
            self.widths.extend([.0]*gap)
        self.solid(points,faces,self.leaf[slot],range(len(faces)))
        root = tuple(.68*q for q in rgb)+(1.,)
        top = tuple(1.224*q for q in rgb)+(1.,)
        self.tints.extend([root]+[(*rgb,1.)]*(len(points)-2)+[top])
        self.widths.extend(weights)
        self.count += 1

    def annotate(self,ob):
        me = ob.data
        gap = len(self.verts)-len(self.tints)
        colours = me.color_attributes.new(name=LEAF,type='BYTE_COLOR',domain='POINT')
        values = self.tints+[(.04,.026,.009,1.)]*gap
        colours.data.foreach_set('color',np.asarray(values,'f').ravel())
        ribs = me.attributes.new(name=RIB,type='FLOAT',domain='POINT')
        ribs.data.foreach_set('value',np.asarray(self.widths+[.0]*gap,'f'))
        ob['折叶数'] = self.count
        me.update()

    def blade(self,p,a,length,width,slot,colour,tilt,curl,roll,twist):
        # A shallow triangular midrib. Turning the second section away from
        # the first makes the tip curl even on a horizontal spray.
        v = direction(a)
        up = direction(a+pi*.5)
        pts = [tuple(p)]
        for t,size in ((.27,.751),(.643,1.)):
            q = p+length*t*(v+Z*(tilt-t*curl))
            normal = Z-v*(tilt-2.*t*curl)
            angle = roll+t*twist
            side = (up*cos(angle)+normal*sin(angle))*(width*size)
            fold = (normal*cos(angle)-up*sin(angle))*(width*size)
            pts += [tuple(q-.477*side+.048*fold),tuple(q-.091*fold),
                    tuple(q+.516*side+.044*fold)]
        pts.append(tuple(p+length*(v+Z*(tilt-curl))))
        faces = ((0,2,1),(0,3,2),(0,1,3),(1,2,5,4),(2,3,6,5),(3,1,4,6),
                 (4,5,7),(5,6,7),(6,4,7))
        self.leaf_surface(pts,faces,(.0,.0,1.,.0,.0,1.,.0,.1),colour,slot)

    def shoot(self,p,q,n,narrow,dark=.0):
        r = self.rng
        a = (q-p).xy
        theta = atan2(a.y,a.x)
        self.stem(p,q,.00274,.00113)
        for j in range(n):
            t = (j+r.uniform(.33,.967))/n
            age = 1.-t
            angle = theta+(-1 if j%2 else 1)*r.uniform(.14,1.227)
            size = r.uniform(.84,1.149)*(.718+.43*age)
            if narrow:
                reach = size*.164
                width = .035*r.uniform(.833,1.115)*size
            else:
                reach = size*.129
                width = .055*r.uniform(.734,1.123)*size
            rgb = (NEW if narrow else HEAVY)[min(6,r.randrange(4)+int(t*3.38))]
            shade = r.uniform(.791,1.092)*(1.-dark)
            rgb = tuple(c*shade for c in rgb)
            if r.random()<.019:
                rgb = r.choice(RUST)
            self.blade(p.lerp(q,t),angle,reach,width,int(narrow),rgb,
                       r.uniform(.036,.937)+.227*t,r.uniform(.316,.911)+.219*age,
                       r.uniform(-1.148,.906),r.uniform(-.765,.697))


def shrub(seed,mats,narrow,compact):
    g = Shoot(seed,mats)
    r = g.rng
    # Visible brown inner forks with a little daylight below the lower
    # shoots. Trim the outer leaders only, leaving uneven fresh growth.
    n = 9 if narrow else 7
    count = 93 if narrow else (129 if compact else 161)
    centers = []
    for j in range(n):
        a = tau*(j+.13*r.random())/n
        start = direction(a)*r.uniform(.012,.079)-Z*.148
        elbow = direction(a)*r.uniform(.074,.199)+Z*r.uniform(.252,.394)
        crown = direction(a+r.uniform(-.276,.276))*r.uniform(.193,.365)+Z*r.uniform(.526,.739)
        g.stem(start,elbow,.022,.017,7)
        g.stem(elbow,crown,.017,.009,6)
        centers.append(crown)
    for j in range(count):
        a = (j+seed)*2.399963+r.uniform(-.054,.054)
        z = -.847+1.851*(j+r.random())/count
        radius = sqrt(max(.013,1.-z*z))**.78
        distal = direction(a)*radius*r.uniform(.572,.692)+Z*(.774+.454*z)
        c = min(centers,key=lambda p:(p-distal).length_squared)
        k = c.lerp(distal,r.uniform(.44,.677))+direction(a+pi*.5)*r.uniform(-.103,.103)
        g.stem(c,k,.009,.006,5)
        g.stem(k,distal,.006,.0039)
        for l in (-1,0,1):
            b = a+l*r.uniform(.691,1.568)
            delta = direction(b,r.uniform(.331,.767)+.575*z)
            start = k.lerp(distal,r.uniform(.381,.74)) if l else distal
            end = start+unit(delta)*r.uniform(.154,.244)
            g.shoot(start,end,r.randrange(6,10),narrow,.084 if compact else .0)
    return g


def palm_leaf(g,p,a,rgb):
    # The thin autumn spray at V07 0–3 s has broken lobes at its edge.
    # An uneven closed fan around the petiole gives the five larger ones
    # individual fold angles. No species identification from the video.
    r = g.rng
    span = r.uniform(.076,.119)
    u = unit(direction(a,r.uniform(-.591,.489)))
    across = direction(a+pi*.5)
    tilt = r.uniform(-.913,.8)
    v = across*cos(tilt)+u.cross(across)*sin(tilt)
    n = u.cross(v)
    pts = []
    for angle,size in ((-pi,.241),(-2.37,.146),(-1.925,.463),(-1.665,.212),
                       (-1.28,.307),(-.937,.702),(-.68,.314),(-.339,.387),
                       (.0,.826),(.347,.412),(.682,.336),(.971,.641),
                       (1.313,.316),(1.622,.216),(1.985,.454),(2.33,.158)):
        if not pts:
            pts.append(tuple(p))
            continue
        x = size*r.uniform(.884,1.116)*cos(angle)
        y = size*r.uniform(.874,1.071)*sin(angle)
        z = .113*abs(y)-.32*x*x+r.uniform(-.056,.04)
        pts.append(tuple(p+(u*(.241+x)+v*y+n*z)*span))
    top = p+u*(.241*span)
    pts.extend((tuple(top+n*(.037*span)),tuple(top-n*(.034*span))))
    faces = []
    for i in range(16):
        j = (i+1)%16
        faces.extend(((16,i,j),(17,j,i)))
    ribs = [.021,.0,.412,.0,.0,.616,.0,.0,.863,.0,.0,.582,.0,.0,.463,.0,.95,.902]
    g.leaf_surface(pts,faces,ribs,rgb,3)


def crown(seed,mats,autumn):
    g = Shoot(seed,mats)
    r = g.rng
    # A spray grows upward in local Z. Several sizes of split are retained
    # between the thick branch, last two forks and the paired leaf stalks.
    for j in range(6):
        a = j*2.4+r.uniform(-.11,.154)
        p = direction(a,r.uniform(.472,1.438))*r.uniform(.191,.298)
        g.stem(-Z*.016,p,.012,.007,5)
        for h in (-1,0,1):
            b = a+h*.937+r.uniform(-.363,.215)
            q = p+direction(b,r.uniform(.319,.887))*r.uniform(.162,.284)
            g.stem(p,q,.007,.0041,4)
            for t in (-1,0,1):
                start = p.lerp(q,r.uniform(.41,.86)) if t else q
                angle = b+t*r.uniform(.787,1.353)
                end = start+direction(angle,r.uniform(-.334,.501))*r.uniform(.167,.28)
                if autumn:
                    g.stem(start,end,.0038,.0018,4)
                    for m in range(7):
                        y = (m+.48)/7.
                        c = r.choice(RUST)
                        rgb = c[0]*1.186,c[1]*r.uniform(.233,.70),c[2]*.351
                        a0 = angle+(-1)**m*r.uniform(.496,1.064)
                        palm_leaf(g,start.lerp(end,y),a0,rgb)
                else:
                    g.shoot(start,end,r.randrange(7,11),False,.147)
    return g


def sedge(seed,mats):
    g = Shoot(seed,mats)
    r = g.rng
    for k in range(13):
        h = 2.39996*k
        q = direction(h)*(.192*sqrt(k/13.))
        q.y *= .633
        for j in range(14):
            a = j*2.39996+h
            u = (j+r.random())/14
            length = r.uniform(.198,.304)+.136*u
            w = r.uniform(.0064,.0113)
            sag = r.uniform(1.068,1.64)+u*1.307
            twist = r.uniform(-.633,.62)
            p = q+direction(a)*(.014*u)-.061*Z
            v = [tuple(p)]
            faces = []
            rib = [.0]
            for i,t in enumerate((.108,.358,.651,.877)):
                phi = a+twist*t*t
                side = direction(phi+pi*.5)
                q0 = p+(direction(phi)*(1.-cos(sag*t))+Z*sin(sag*t))*(length/sag)
                bend = Z*sin(sag*t)-direction(phi)*cos(sag*t)
                width = w*(1.-.76*t*t)
                v.extend(tuple(q0+width*(x*side+y*bend))
                         for x,y in ((-.49,.059),(.0,-.119),(.51,.039)))
                rib += [.0,.816,.0]
                for l in range(3):
                    b,d = 3*i+l+1,3*i+(l+1)%3+1
                    if not i:
                        faces.append((0,d,b))
                    else:
                        faces.append((b-3,d-3,d,b))
            v.append(tuple(p+(direction(a+twist)*(1.-cos(sag))+Z*sin(sag))*(length/sag)))
            faces.extend(((10,11,13),(11,12,13),(12,10,13)))
            dry = r.random()<.065*u
            colour = r.choice(RUST[:3] if dry else GRASS)
            g.leaf_surface(v,faces,rib+[.01],colour,3 if dry else 2)
    return g


class Stock:
    def __init__(self,st,mx,group,stem=STOCK):
        self.stem = stem
        self.st,self.mx,self.group = st,mx,group
        self.mats = palette()
        self.specimens = {}
        self.count = self.leaves = 0
        self.rng = Random(147035)
        self.objects = []

    def instance(self,kind,frame):
        number = self.rng.randrange(3 if kind in ('shoot','sedge') else 2)
        key = kind,number
        name = self.stem+f'{self.count+1:04d}'
        if key not in self.specimens:
            if kind=='sedge':
                g = sedge(614+number,self.mats)
            elif kind in ('shoot','bronze'):
                g = crown(452+number,self.mats,kind=='bronze')
            else:
                g = shrub(712+number,self.mats,kind=='reed',number==0)
            ob = self.st.add(self.group,name,g,(0.,0.,0.),note=NOTE)
            g.annotate(ob)
            self.specimens[key] = ob
        else:
            ob = self.specimens[key].copy()
            ob.name = TAG+name
            require(ob.name==TAG+name,'Underwood instance '+name)
            self.st.group(self.group).objects.link(ob)
            self.st.objects.append(ob.name)
        ob.matrix_world = self.mx@frame
        ob['种植类'] = kind
        self.count += 1
        self.leaves += ob['折叶数']
        self.objects.append(ob)
        return ob

    def shrub(self,p,rx,ry,h,a,narrow=False):
        weight = Matrix.Diagonal((rx,ry,h/1.49,1.))
        frame = Matrix.Translation(p)@Matrix.Rotation(a,4,'Z')@weight
        return self.instance('reed' if narrow else 'bush',frame)

    def sprays(self,p,direction,size,flat=False,autumn=False):
        facing = Z.rotation_difference(unit(direction)).to_matrix().to_4x4()
        scale = Matrix.Diagonal((size,size,size*(.481 if flat else 1.),1.))
        spin = Matrix.Rotation(self.rng.uniform(-pi,pi),4,'Z')
        m = Matrix.Translation(p)@facing@spin@scale
        return self.instance('bronze' if autumn else 'shoot',m)
