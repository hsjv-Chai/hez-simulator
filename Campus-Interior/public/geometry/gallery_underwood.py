# SPDX-License-Identifier: GPL-3.0-or-later
"""Garden along the timber walk in scene 31, in the pergola's s,d,z frame.

V07 0–13.5, 27–37 and 42–54 s tie the painted stems, coping and clumps
on both sides of the path. V06 5–18 s checks the return to the pavilion.
The invisible backs of the crowns, leaf counts and species are estimates.
"""
from math import atan2, cos, hypot, pi, sin, sqrt, tau
from random import Random

import numpy as np
from mathutils import Matrix, Vector

from kit import Shape, scene
from gallery_fittings import TAG, finish
from survey_parts import require, tree

# Scene 31 replaces old bushes, one duplicate trunk in the tree slot and
# trees that cut through the lattice. The original meshes stay in scene 01.
FORMER = (
    ('长椅.001',112),
    ('香樟.028',69094),
    ('香樟.029',69094),
    ('香樟.034',69094),
    ('水杉.007',33404),
    ('水杉.012',33404),
    ('水杉.024',33404),
) + tuple((name,3236) for name in (
    '灌木 · 樟.135','灌木 · 樟.136','灌木 · 樟.137',
    '灌木 · 樟.138','灌木 · 樟.139','灌木 · 樟.140',
    '灌木 · 槭.066','灌木 · 槭.067','灌木 · 槭.068','灌木 · 槭.069',
    '灌木 · 槭.070','灌木 · 槭.071','灌木 · 石楠.058','灌木 · 石楠.059',
    '灌木 · 石楠.060','灌木 · 石楠.061','灌木 · 石楠.062','灌木 · 石楠.063',
    '灌木 · 石楠.064','灌木 · 石楠.065','灌木 · 桂.348','灌木 · 桂.349',
    '灌木 · 桂.350','灌木 · 桂.351','灌木 · 桂.356','灌木 · 桂.357',
    '灌木 · 桂.358','灌木 · 桂.359','灌木 · 桂.360','灌木 · 石楠.079',
    '灌木 · 石楠.080','灌木 · 石楠.081','灌木 · 金叶.028','灌木 · 金叶.029',
    '灌木 · 金叶.030','灌木 · 金叶.033','灌木 · 金叶.034','灌木 · 金叶.035',
    '灌木 · 金叶.036','灌木 · 槭.076','灌木 · 槭.077','灌木 · 金叶.037',
    '灌木 · 金叶.038','灌木 · 桂.373','灌木 · 桂.374','灌木 · 桂.375',
    '灌木 · 桂.376','灌木 · 金叶.049','灌木 · 金叶.050','灌木 · 桂.397',
    '灌木 · 金叶.068','灌木 · 金叶.069','灌木 · 槭.103','灌木 · 槭.104',
    '灌木 · 桂.411','灌木 · 桂.412','灌木 · 桂.415','灌木 · 金叶.073',
    '灌木 · 金叶.074','灌木 · 金叶.075','灌木 · 金叶.076',
    '灌木 · 金叶.077','灌木 · 金叶.078','灌木 · 金叶.079','灌木 · 石楠.138',
    '灌木 · 石楠.139','灌木 · 石楠.140','灌木 · 石楠.141',
    '灌木 · 樟.152','灌木 · 樟.153','灌木 · 樟.154','灌木 · 樟.155',
    '灌木 · 樟.156','灌木 · 樟.157','灌木 · 樟.158','灌木 · 樟.159',
    '灌木 · 樟.160','灌木 · 樟.161','灌木 · 金叶.007','灌木 · 金叶.008',
    '灌木 · 金叶.009','灌木 · 金叶.010','灌木 · 金叶.011','灌木 · 金叶.012',
    '灌木 · 桂.334','灌木 · 桂.335','灌木 · 桂.336','灌木 · 桂.339',
    '灌木 · 桂.340','灌木 · 桂.341','灌木 · 桂.342','灌木 · 桂.371',
    '灌木 · 桂.372','灌木 · 金叶.051','灌木 · 金叶.052','灌木 · 金叶.053',
    '灌木 · 金叶.054',
    '灌木 · 桂.352','灌木 · 桂.353','灌木 · 桂.354','灌木 · 桂.355',
    '灌木 · 桂.381','灌木 · 桂.382','灌木 · 桂.383','灌木 · 桂.384',
    '灌木 · 桂.413','灌木 · 桂.414','灌木 · 桂.416','灌木 · 樟.184',
    '灌木 · 樟.185','灌木 · 樟.186','灌木 · 樟.187','灌木 · 樟.188',
    '灌木 · 石楠.097','灌木 · 石楠.098','灌木 · 石楠.099','灌木 · 石楠.100',
    '灌木 · 石楠.101','灌木 · 石楠.121','灌木 · 石楠.122','灌木 · 石楠.123',
    '灌木 · 石楠.124','灌木 · 石楠.125','灌木 · 石楠.126','灌木 · 金叶.055',
    '灌木 · 金叶.056','灌木 · 金叶.057','灌木 · 金叶.058','灌木 · 金叶.059',
    '灌木 · 金叶.060',
    '灌木 · 石楠.085','灌木 · 石楠.086','灌木 · 石楠.087','灌木 · 石楠.088',
))


def intact(ob,count):
    # The arbor pass changes only the six tree sources, from branch-only
    # rings to their full-leaf variants. Keep the count checks elsewhere.
    if count==69094:
        return len(ob.data.vertices) in (69094,115814)
    if count==33404:
        return len(ob.data.vertices) in (33404,71505)
    return len(ob.data.vertices)==count


def ramp(x,a,b):
    t = max(0.,min(1.,(x-a)/(b-a)))
    return t*t*(3.-2.*t)


def outer_edge(s,d):
    # Spread the outer columns only. No extra topology and no displacement
    # of the cuts in the courtyard, at the T or under the path centreline.
    return s-4.318*ramp(s,-2.56,-5.96)*ramp(d,2.71,6.95)*ramp(d,30.,26.994)


def side(s,d):
    t = min(1.,max(.0,(-s-.69)*.219))
    c = .437+.036*ramp(d,6.,13.)+.018*ramp(d,16.,22.)
    y = c + t*(.421+.118*ramp(d,6.35,12.96)-.237*ramp(d,16.637,22.942))
    y += t*(.043*sin(1.711*s+.834*d)+.022*sin(s*2.29-d*.711)+.014*sin(3.767*d))
    # V07 46.23 s. A root flare halfway from the green light to the hedge.
    y += .113*ramp(hypot(s+4.074,d-8.115),.932,.133)
    y += .121*ramp(hypot(s+4.807,d-13.46),1.156,.103)
    return y


def porch_bank(s,d,old,path):
    if d<2.047 or d>16.87:
        return old
    w = ramp(d,2.047,5.58)*ramp(d,16.87,14.391)
    if s<-.84:
        raised = side(s,d)-.027
        # The outer edge has dropped below the new shoulder at d=7.
        w *= ramp(-s,.84,1.76)*ramp(s,-3.56,-2.337)
    elif s>.84:
        w *= ramp(s,.84,1.79)*ramp(d,12.832,9.331)
        raised = path+.122*(min(s,4.197)-.816)+.024*sin(s*2.761+d)
        raised += .084*ramp(hypot(s-3.04,d-8.11),.89,.012)
    else:
        return old
    return old+w*(raised-old)


# Lower-quartile turf marks in V07, rounded to centimetres. Avoid the
# standing stems and leave the landing, pavilion approach and grilles fixed.
# d = 22,24,...,36. s = 12,14,...,26.
BANK = ((139,146,150,140,123,103,99,81),
        (137,131,147,168,173,153,141,129),
        (125,106,136,177,182,178,167,135),
        (116,98,133,175,181,175,167,132),
        (98,91,119,138,149,155,149,126),
        (74,83,108,115,125,141,135,109),
        (54,64,73,89,112,119,118,91),
        (41,49,65,72,97,105,99,85))


def bank(s,d,z,near,idx):
    if -10.28<s<-.899 and 3.043<d<30.:
        amount = ramp(s,-.899,-1.735)*ramp(s,-10.044,-6.373)
        amount *= ramp(d,3.043,7.254)*ramp(d,30.,27.163)
        amount *= ramp(near,.864,1.274)
        y = side(s,d)
        # The cut below the path light closes under the stone footing.
        if 6.31<d<10.15:
            amount = max(amount,ramp(s,-2.975,-2.33)*ramp(s,-.945,-1.697)
                         *ramp(abs(d-8.25),1.81,.311))
        z = z+amount*(y-z)
    elif 10.981<s<28.3 and 20.67<d<36.:
        amount = ramp(s,10.981,14.146)*ramp(s,28.3,24.6)
        amount *= ramp(d,20.67,24.917)*ramp(d,36.,33.723)*ramp(near,.886,2.149)
        a,b = max(0.,min(6.999,(s-12.)*.5)),max(0.,(d-22.)*.5)
        i,j = int(a),int(b)
        def along(q):
            return .01*((1.-a+i)*q[i]+(a-i)*q[i+1])
        y = (1.-b+j)*along(BANK[j])+(b-j)*along(BANK[j+1])
        y += .019*sin(.762*d+1.738*s)+.023*sin(1.644*d-.541*s)+.018*sin(4.171*s-d)
        z = z+amount*(y-z)
    # The shot through the bend shows grass just below the paint line of
    # the distant tree. Ease the two banks back to the old ground at the
    # outer boundary, keeping every contact near a stone tread unchanged.
    if -10.2<s<-2.55 and 15.2<d<30.2:
        h = 1.467+.039*sin(.893*d-2.76*s)+.052*sin(2.33*d+.75*s)
        band = ramp(-s,4.316,7.23)*ramp(s,-10.152,-7.777)
        band *= ramp(d,16.2,20.69)*ramp(d,27.27,22.85)
        rise = ramp(hypot(s+3.29,d-27.648),2.877,.71)*ramp(d,30.123,28.017)
        z += band*max(.0,h-z)+rise*max(.0,.975-z)
    if 15.477<s<24.271 and 9.878<d<23.412:
        plateau = 1.917+.042*sin(.862*d+s*2.067)+.051*cos(1.083*d-1.447*s)
        r = hypot(s-13.18,d-15.985)
        band = ramp(s,15.477,17.031)*ramp(s,24.271,19.581)
        band *= ramp(d,9.878,13.882)*ramp(d,23.412,19.877)
        band *= ramp(r,3.316,3.961)*ramp(near,.895,2.051)
        z += max(.0,plateau-z)*band
    if 16.142<s<28.675 and 7.89<d<24.68:
        # V06 garden38/41/44 and 62/65/67 give the two high roots.
        # The grass across the road is beyond the measured area.
        back = ramp(s,16.142,17.39)*ramp(s,28.675,25.691)
        back *= ramp(d,7.89,12.653)*ramp(d,24.68,19.73)
        crest = 2.071-1.539*ramp(s,20.117,27.629)
        crest += .04*sin(.752*d-1.665*s)+.031*cos(1.761*d+2.113*s)
        z += back*(crest-z)
    if 10.47<s<24.779 and 24.41<d<33.9:
        # Break up the hard roll-over of the ridge below the large tree.
        w = ramp(s,10.47,13.45)*ramp(s,24.779,22.778)
        w *= ramp(d,24.41,26.536)*ramp(d,33.9,32.014)*ramp(near,.887,1.661)
        z += w*(.053*sin(.792*s+1.785*d)+.033*cos(2.076*s+2.258*d))
    if 21.663<s<29.039 and 7.564<d<24.066:
        edge = min(29.026,23.753+.344*d)
        grain = .036*cos(1.371*d+.923*s)+.029*sin(2.398*d-1.146*s)
        bank = .424+.778*ramp(s,27.692,23.396)+grain
        mask = ramp(s,21.663,24.883)*ramp(s,edge,edge-.894)
        mask *= ramp(d,7.564,12.116)*ramp(d,24.066,20.476)
        z += max(.0,bank-z)*mask
    if idx==0 and 16.952<d<34.121 and near<1.432:
        # A thin, rooted grass lip. Leave the upper edge of each paving
        # stone visible instead of cutting a dark channel below the tufts.
        level = .491+.012*ramp(d,17.54,29.441)+.004*sin(d*7.34+3.536*s)
        w = ramp(near,.657,.861)*ramp(near,1.432,1.05)
        w *= ramp(d,16.952,17.651)*ramp(d,34.121,33.241)
        z += w*max(.0,level-z)
    if 3.779<s<13.209 and 2.81<d<11.944:
        # V07 42–47 s. The forked sapling at (5.54,5.80) sits on a
        # raised shoulder. V06 checks the crest behind it. Lower controls
        # grade into the forecourt and leave the approach steps untouched.
        curb = ramp(s,3.779,5.094)*ramp(s,13.209,12.018)
        curb *= ramp(d,2.81,5.376)*ramp(d,11.944,10.043)
        curb *= ramp(near,.863,1.481)
        crest = .784+.302*ramp(s,4.38,6.058)+.381*ramp(s,6.058,8.667)
        crest -= .389*ramp(s,11.562,13.125)
        crest += .117*ramp(d,7.671,10.193)+.108*ramp(d,5.927,4.132)
        crest -= .086*ramp(hypot(s-5.038,d-7.477),2.141,.491)
        crest += .038*cos(1.73*d-.871*s)+.028*sin(3.774*s+.914*d)
        z += curb*max(.0,crest-z)
    if 4.937<s<17.12 and 33.731<d<41.627:
        # V07 16–23 s. Rise toward the planted strip under the windows.
        # The crowns track at .67–.82 near the posts and .89–1.03 above.
        rim = max(39.329222-.298151*(s-6.56928)-d,
                  (s-6.56928)-.298151*(d-39.329222))
        w = ramp(s,4.937,7.116)*ramp(s,17.12,15.647)
        w *= ramp(d,33.731,35.163)*ramp(d,41.627,39.932)
        w *= ramp(rim,.294,1.439)*ramp(near,.831,1.327)
        crest = .482+.231*ramp(d,34.418,40.726)
        crest += .037*sin(s*1.436-d*1.887)+.019*cos(2.147*s+2.981*d)
        z += w*(crest-z)
    return z


def stipple(f,base):
    # Chopped, pale grass on olive moss. Use absolute metres across both
    # ground meshes so the sparse brown islands continue over their join.
    patch = f.noise(1.783,5.47,.678)
    straw = f.noise(37.5,3.29,.574)
    tuft = f.noise(157.,2.77,.666)
    sparse = f.ramp(f.add(patch,f.mul(.55,straw)),.878,.994,.0,.858)
    earth = f.mix((.077,.051,.024,1.),(.239,.172,.103,1.),
                  f.ramp(straw,.252,.706,.01,.94),'MIX')
    tint = f.mix(base,earth,sparse,'MIX')
    flecks = f.ramp(f.add(straw,f.mul(tuft,.472)),.82,1.06,.01,.748)
    tint = f.mix(tint,(.302,.284,.132,1.),flecks,'MIX')
    p = f.node('TexCoord').outputs['Object']
    def zone(x,y,a,b):
        offset = f.node('VectorMath',p,(x,y,0.))
        offset.operation = 'SUBTRACT'
        stretch = f.node('VectorMath',offset.outputs[0],(1./a,1./b,.0))
        stretch.operation = 'MULTIPLY'
        dist = f.node('VectorMath',stretch.outputs[0])
        dist.operation = 'LENGTH'
        return f.ramp(f.add(dist.outputs[1],f.mul(.419,straw)),1.29,.78,.0,1.)
    moss = zone(-.687,10.46,7.146,8.931)
    under = f.mix((.038,.059,.016,1.),(.233,.216,.058,1.),
                  f.ramp(f.add(patch,f.mul(.439,straw)),.514,.91,.04,.82),'MIX')
    tint = f.mix(tint,under,moss,'MIX')
    root = f.math('MAXIMUM',zone(-4.7,13.827,1.276,3.919),zone(-4.05,8.12,1.04,.94))
    root = f.math('MAXIMUM',root,zone(17.597,19.502,.883,.866))
    pocket = f.ramp(f.add(straw,f.mul(patch,.648)),.69,.895,.11,.917)
    floor = f.math('MAXIMUM',root,zone(16.673,14.478,.596,2.174))
    tint = f.mix(tint,earth,f.mul(floor,pocket),'MIX')
    raised = zone(16.83,15.26,1.36,3.918)
    turf = f.mix((.016,.034,.011,1.),(.097,.14,.034,1.),pocket,'MIX')
    tint = f.mix(tint,turf,f.mul(raised,.86),'MIX')
    openings = f.math('MAXIMUM',zone(17.597,19.502,.843,.841),zone(16.755,14.604,.726,1.541))
    tint = f.mix(tint,earth,openings,'MIX')
    bank = f.math('MAXIMUM',zone(11.01,37.035,6.19,3.021),zone(10.396,9.92,3.117,3.029))
    tint = f.mix(tint,turf,bank,'MIX')
    meadow = zone(17.91,29.213,7.391,5.94)
    lush = f.mix((.016,.046,.021,1.),(.048,.101,.034,1.),pocket,'MIX')
    tint = f.mix(tint,lush,f.mul(meadow,.922),'MIX')
    tint = f.mix(tint,f.ramp(patch,.331,.672,.782,1.073))
    tint = f.mix(tint,f.ramp(straw,.419,.615,.628,1.314))
    return f.mix(tint,f.ramp(tuft,.292,.741,.546,1.424))



# Positions and heights in the measured timber frame. Each row is a trunk,
# not a clump. The camera-side light is at (-2.277, 8.246).
# label, s,d, radius, white edge, first fork, spread, phase, growth habit
TRUNKS = (
    ('灯后树',-4.071,8.115,.139,1.034,2.462,1.92,.27,'open'),
    ('草坡对树',3.055,8.128,.101,1.119,2.613,1.51,1.83,'leaf'),
    ('低叉',-4.532,13.41,.069,.732,.699,1.251,1.02,'leaf'),
    ('坡后直干',-6.784,15.07,.196,1.045,2.962,2.104,-.51,'open'),
    ('凳外细树',-4.031,17.176,.066,.691,.858,1.283,.278,'leaf'),
    ('屏旁小树',-.748,26.529,.031,.428,.406,.621,.531,'thin'),
    ('圆篱后',5.416,29.297,.112,.937,1.483,1.677,.911,'leaf'),
    ('草丘丛生',18.414,27.434,.254,.826,.691,2.393,-.319,'broad'),
    ('石阶外直干',12.129,23.598,.174,1.36,3.037,1.723,2.796,'open'),
    ('石阶外双干',12.213,25.761,.204,1.138,2.74,1.74,2.752,'open'),
    ('小坡秋枝',10.853,24.076,.074,.536,1.981,1.799,2.286,'autumn'),
    ('石凳前细干',16.17,30.57,.042,.472,.702,.693,-.411,'bare'),
    ('格屏外',19.844,32.949,.092,.94,1.493,1.317,-.374,'leaf'),
    ('白双叉',22.408,33.312,.133,.756,.186,1.511,-1.562,'broad'),
    ('小径后',24.367,28.651,.206,1.13,2.675,2.197,.837,'open'),
    ('篱后双叉',-3.244,28.362,.102,.723,.453,1.521,1.078,'broad'),
    # V06. Two controls on the crown of the bank and the mid-height
    # sapling on the return. The row in front of the blue line is inferred
    # from gaps between the leaves and the visible lower stems.
    ('亭后白干',17.597,19.502,.208,1.073,2.538,2.399,1.841,'open'),
    ('亭后主叉',20.092,12.746,.183,.848,1.391,2.604,.093,'open'),
    ('坡顶细干',21.119,23.164,.064,.709,1.337,1.142,.955,'open'),
    ('亭后枝条',17.947,15.133,.036,.342,.193,.747,.691,'bare'),
    ('上阶外侧',17.118,6.413,.067,.658,.713,1.741,.163,'leaf'),
    ('草地前',19.594,8.874,.079,.701,.643,1.658,.354,'leaf'),
    ('草地中',22.45,8.985,.069,.762,1.023,1.788,1.212,'leaf'),
    ('草地后',24.417,11.379,.069,.767,.816,1.991,.727,'leaf'),
    ('蓝线一',26.699,12.869,.076,.754,.617,2.147,.212,'leaf'),
    ('蓝线二',27.617,14.614,.082,.641,.754,2.115,.791,'leaf'),
    ('蓝线三',27.809,16.566,.104,.78,.67,2.262,-.981,'leaf'),
    ('蓝线四',26.23,18.668,.103,.823,.672,2.211,-.478,'leaf'),
    ('窗前双干',5.463,5.854,.038,.561,.605,1.214,1.297,'leaf'),
    ('坡中三叉',9.171,8.164,.071,.41,.147,1.033,.291,'leaf'),
    ('红场旁老树',8.079,3.922,.208,1.08,3.148,2.856,2.196,'open'),
    ('阶外矮枝',12.412,9.278,.033,.556,.639,.622,-.271,'bare'),
    ('阶外细枝',12.018,6.571,.041,.608,.587,.917,-.892,'bare'),
)
PREFIX = '林下·'
BRANCH = '林下·二次分枝'
COVER = '林下·细碎落叶'


def ground(bed,x,y):
    q,n,_,_ = bed.ray_cast((x,y,2.91),(0.,0.,-1.),3.139)
    require(q is not None and n.z>.584,'Timber garden soil '+str((x,y)))
    return q


def root_paths(row,bed,rng):
    from gallery_sprays import Z,direction
    name,x,y,r,white,h,w,phase,kind = row
    where = ground(bed,x,y)
    # Keep a continuous surface from the flared roots past the first fork.
    # A dark low trunk on the return and the old many-stemmed tree have
    # different shapes, including the cut branch at the whitewash edge.
    dx,dy = ((.061,.089) if name=='灯后树' else (.044,-.095) if name=='草坡对树'
             else (-.012,-.016) if kind=='broad' else (.064*cos(phase),.061*sin(phase)))
    trunk = [(0.,0.,-.098,r*1.29),(.0,.0,.027,r*1.21),
             (.017*dx,.062*dy,.25*h,r*1.054),(.59*dx,.62*dy,.612*h,r*.963),
             (dx,dy,.944*h,r*(1.086 if kind=='broad' else .929)),(dx,dy,h,r*.938)]
    base = Vector((dx,dy,h))
    leads = []
    n = 8 if name=='草丘丛生' else 2 if name in ('石阶外双干','白双叉','篱后双叉') else 4
    branch = min(.165,r*(.476 if n==8 else .713 if n==2 else .568))
    rad = rng.uniform
    for j in range(n):
        a = phase+tau*j/n+rad(-.174,.176)
        spread = w*rad(.203,.542)
        rise = min(2.44,w*rad(.712,1.054))
        if kind=='open':
            if not j:
                spread *= .253
                rise *= 1.219
            elif j==2:
                rise *= .327
                spread *= 1.194
        if n==2:
            spread *= .691
            rise *= 1.482
        if kind=='broad':
            rise = min(2.25,1.624+rad(-.315,.647))
            if j in (0,3,5):
                spread *= .508
        c = branch*(1.393 if kind=='open' and not j else rad(.661,1.11))
        if kind=='open':
            # Unequal branch heights avoid a regular wheel of spokes.
            lower = (.0,.063,.218,.093)[j]
            base = Vector((dx*(1.-lower),dy*(1.-lower),h*(1.-lower)))
            spread *= (.41,1.05,1.153,1.14)[j]
        start = base+direction(a)*(.411*r)-Z*min(.093,h*.146)
        p = base+direction(a)*(.774*r+.069*spread)+Z*(rise*.149)
        q = base+direction(a+rad(-.21,.19))*(r+.391*spread)+Z*(rise*.47)
        top = base+direction(a+rad(-.25,.21))*(r+spread)+Z*rise
        if kind=='open' and j==2:
            q.z = base.z+rise*.481
        leads.append([(*start,c*1.135),(*p,c),(*q,c*.768),(*top,c*.475)])
    roots = []
    for j in range(8):
        a = phase+tau*j/8.+rad(-.27,.27)
        v = direction(a)
        length = r*rad(1.69,3.37)
        reach = v*length
        g = ground(bed,x+reach.x,y+reach.y).z-where.z
        roots.append([(*(v*r*.581+Z*r*.483),r*.518),
                      (*(v*r*1.153+Z*(.154*r+.341*g)),r*.336),
                      (*(v*length+Z*(g-r*.306)),r*.154)])
    # One notch remains visible on the smooth trunk in both approach views.
    spur = [(*(base-Z*h*.213),r*.401),
            (*(base+direction(phase+.928)*(r*1.331)-Z*(.19*h-.042)),r*.272)]
    return where,[np.array(p,dtype=float) for p in (trunk,*leads,spur,*roots)],len(leads)


def stem_mesh(row,paths,i):
    from gallery_boughs import skin
    r = row[3]
    scale = min(1.93,.178/max(q[:,3].max() for q in paths))
    # The thickness of the terminal segment limits voxel pitch. Small
    # sprouts are handled separately so no fine twig is rasterised away.
    size = min(.036,max(.012,r*.199))
    raster = [p.copy() for p in paths]
    for p in raster:
        np.maximum(p[:,3],size*1.041,out=p[:,3])
    for j in range(6):
        offset = np.mod(np.asarray([.287,.671,.364])+.137*i+np.asarray([.337,.712,.519])*j,1.)
        mesh = skin([p*scale for p in raster],size*scale,offset)
        if mesh is not None:
            v,f = mesh
            v /= scale
            x,y,z = v.T
            t = np.arctan2(y,x)
            high = np.clip(1.-(z/row[5])**2,0.,1.)
            swell = (.036*np.sin(8.*t+i)+.017*np.sin(17.*t+.46*z))*high
            swell += .083*np.cos(6.*t-.79*i)*np.clip(1.-z/.259,0.,1.)**2
            v[:,:2] *= 1.+swell[:,None]
            return v,f
    raise ValueError('Unclean timber stem union '+row[0])


def limbs(g,pool,where,row,paths,n,roofs,rng):
    from gallery_sprays import direction,Z,unit
    name,x,y,r,white,h,w,phase,kind = row
    rad = rng.uniform
    def safe(p):
        return roofs.find_nearest(p,.096)[0] is None
    def rod(a,b,s,t):
        if not safe(b) or roofs.ray_cast(a,unit(b-a),(b-a).length+.035)[0] is not None:
            return False
        g.stem(a,b,s,t,7 if s>.029 else 5)
        return True
    for j,line in enumerate(paths[1:n+1]):
        p = where+Vector(line[-1,:3])
        v = unit(Vector(line[-1,:3]-line[-2,:3]))
        a = atan2(v.y,v.x)
        for k in range(3 if kind!='bare' else 2):
            phi = a+(.842+rad(-.31,.361))*(k-1)
            slope = rad(.262,1.218)+(1.13 if k==1 else .0)
            if kind=='open':
                slope += .82
            if kind=='autumn':
                slope *= .416
            origin = where+Vector(line[-2,:3]) if k==2 else p
            extent = w*rad(.539,.781)
            axis = unit(direction(phi,slope))
            target = origin+axis*extent
            mid = origin.lerp(target,.469)+direction(phi+.888)*rad(-.145,.179)*extent
            width = float(line[-1,3])*(.802 if not k else .493)
            if not rod(origin,mid,width,width*.731) or not rod(mid,target,width*.74,width*.372):
                continue
            for l in range(3):
                angle = phi+1.187*(l-1)+rad(-.273,.244)
                tilt = rad(.166,1.424)
                if kind=='autumn':
                    tilt *= .29
                delt = unit(direction(angle,tilt))
                base = mid.lerp(target,l*.47)
                end = base+delt*(w*rad(.19,.563))
                if not rod(base,end,width*.374,width*.131):
                    continue
                for flip in (-1,1):
                    t = angle+flip*rad(.526,1.271)
                    a0 = end if flip==1 else base.lerp(end,.562)
                    b = a0+direction(t,rad(.07,.98))*w*rad(.099,.181)
                    if not rod(a0,b,max(.0028,width*.125),.00172):
                        continue
                    if kind in ('bare','open','thin'):
                        for index in (1,2,3):
                            u = b.lerp(a0,index*.187)
                            rod(u,u+direction(t+(-1)**index*.671,.896)*rad(.107,.214),
                                .00263,.00144)
                if kind=='bare':
                    continue
                if kind=='open' and (l or k==2) and not (
                        name in ('亭后白干','亭后主叉') and (k==1 or l==1)):
                    continue
                if kind=='open' and name in ('灯后树','草坡对树') and k==0:
                    continue
                if kind=='thin' and (k==1 or l!=1):
                    continue
                if kind=='leaf' and l==2 and k==1:
                    continue
                size = min(1.237,w*rad(.404,.68))
                if kind in ('open','thin'):
                    size *= .93 if name in ('亭后白干','亭后主叉') else .583
                if kind=='autumn':
                    size *= .815
                if name=='草丘丛生':
                    size *= .744
                if roofs.find_nearest(end,size*.989)[0] is not None:
                    continue
                pool.sprays(end,delt,size,kind=='autumn',kind=='autumn')


def forest(st,add,mx,bed,roofs,pool):
    from gallery_sprays import Shoot
    from gallery_roadtrees import branch_paint, WASH, AXIS, ring_distance
    cast = [branch_paint('廊下'+key,rgb,ring) for key,rgb,ring in (
        ('老干',(.063,.04,.026),False),('灰干',(.171,.122,.093),True),
        ('青干',(.094,.076,.061),True))]
    g = Shoot(573,pool.mats)
    for i,row in enumerate(TRUNKS):
        label,x,y,r,white,h,w,phase,kind = row
        rng = Random(56727+i)
        q,paths,n = root_paths(row,bed,rng)
        v,f = stem_mesh(row,paths,i)
        model = Shape()
        material = cast[1 if i in (1,7,8,9,12) else 2 if r<.096 else 0]
        model.solid(v.tolist(),f,material,range(len(f)))
        ob = add(PREFIX+label,model)
        ob.matrix_world = mx@Matrix.Translation(q)
        a = np.arctan2(v[:,1],v[:,0])
        wav = .014*np.sin(5.*a+phase)+.009*np.cos(8.*a-phase)
        if label=='草丘丛生':
            wav += .077*np.sin(7.*a+phase)+.061*np.sin(3.*a)
        limit = np.array(2.+white+wav,dtype='f')
        me = ob.data
        me.attributes.new(name=WASH,type='FLOAT',domain='POINT').data.foreach_set('value',limit)
        fibres = ring_distance(v,paths[:n+1],len(v))
        me.attributes.new(name=AXIS,type='FLOAT',domain='POINT').data.foreach_set('value',fibres)
        me.update()
        ob['根颈基准'] = q.z
        ob['白漆上沿'] = white
        ob['低叉数'] = n
        limbs(g,pool,q,row,paths,n,roofs,rng)
    add(BRANCH,g)



# View identifiers below refer to the rectified video sequences.
# s,d, transverse and longitudinal radii, height above soil, rotation.
BUSHES = (
    # back090–105. The rounded tops are separated at the two timber posts.
    (4.302,29.145,.836,1.074,1.961,-.393),
    (4.313,29.593,.588,.569,1.636,-.477),
    (3.507,27.076,.833,.887,1.823,-.456),
    (3.963,27.258,.794,.736,1.554,-.508),
    (3.221,26.42,.617,.646,1.317,-.507),
    (5.88,30.02,.887,.966,1.275,-.261),
    (-.863,29.19,.956,.844,1.023,.252),
    (-1.537,28.619,.946,.876,1.162,-.181),
    (-1.929,27.559,.718,.901,.926,-.343),
    (-1.921,26.526,.705,.824,1.178,.13),
    # back112–131. Keep the opening by the second bench.
    (-1.866,25.399,.734,.896,1.14,.534),
    (-2.608,24.811,.821,.835,1.236,-.552),
    (-3.091,23.693,.721,.887,.878,-.191),
    (-3.921,20.873,.983,1.126,1.169,.264),
    (-4.815,20.461,1.021,1.039,1.165,.461),
    (-4.69,18.027,.883,.879,.812,.428),
    (-5.616,17.626,.852,1.091,1.067,.091),
    (-5.392,16.298,.836,1.147,1.089,-.528),
    # back154–173. A green arc behind the lamp and the splayed low fork.
    (-5.413,10.066,1.045,1.097,.814,-.129),
    (-5.785,11.107,1.132,1.095,.866,.247),
    (-6.262,12.225,1.018,1.329,.869,.183),
    (-6.392,13.649,.996,1.209,.689,.399),
    (-7.482,14.758,.823,.768,.776,.614),
    # back0–36. The dark mound behind the stone landing is mostly open.
    (16.429,30.927,.693,.655,.923,-.1),
    (17.216,31.138,.654,.748,.925,.48),
    (22.482,28.018,1.134,1.253,.921,.116),
    (21.629,28.997,.966,1.123,.874,.839),
    (21.672,30.134,1.031,1.236,1.036,-.77),
    (21.941,31.017,.85,.932,1.261,-.26),
    (10.613,24.981,.805,.816,.771,-.787),
    (11.138,26.604,.926,1.027,1.061,.625),
    (11.798,27.878,.844,.975,1.073,.844),
    (12.081,28.318,.615,.673,.77,.091),
    (10.196,23.532,.88,1.039,.856,.674),
    (10.492,22.572,.861,.774,1.054,-.515),
    (11.129,21.591,.864,.936,1.342,.435),
    (17.816,7.472,.876,.943,.932,.146),
    (17.144,8.837,.879,.836,.757,.268),
    (17.048,9.922,.751,.841,.906,-.207),
    (21.009,8.057,1.287,.975,1.143,.149),
    (22.132,7.735,.977,1.122,1.105,.492),
    (23.014,7.995,1.348,1.139,1.271,.164),
    (24.714,18.174,.865,1.238,1.254,.414),
    (25.051,19.536,1.213,1.234,1.003,.093),
    (24.038,21.719,1.347,1.266,1.359,.876),
    (6.541,5.072,.796,.869,1.224,.22),
    (7.493,5.874,.956,.977,.996,-.32),
    (7.576,6.985,.881,.771,.991,.24),
    (6.718,6.983,.719,.644,1.164,.663),
    (8.384,6.825,.831,.933,.912,-.472),
    (9.056,6.492,.816,.986,.888,-.121),
    (10.243,6.195,.969,.781,.904,.238),
    (11.37,5.541,.814,.794,.792,-.297),
    (11.578,4.566,.763,.728,.713,.664),
    (11.83,3.298,.883,.743,.689,.583),
    (12.218,2.063,.715,.851,.517,.063),
)
REEDS = (
    (1.082,30.108,.462,.631,.741,-.463),
    (.914,29.791,.488,.621,.634,.321),
    (.409,29.438,.421,.532,.683,-.349),
    (.176,28.908,.512,.663,.67,-.457),
    (.033,28.371,.554,.503,.489,.622),
    (-.32,28.173,.481,.596,.542,.344),
    (-1.111,27.121,.452,.571,.578,.016),
    (-.998,25.355,.503,.441,.692,.148),
    (-1.891,24.316,.468,.612,.589,-.514),
    (-2.427,23.869,.529,.696,.628,.55),
    (-3.68,20.041,.462,.738,.476,-.352),
    (-4.553,15.301,.717,.895,.824,-.452),
    (-5.149,14.543,.704,.757,.639,.331),
    (-5.792,13.714,.781,.79,.611,-.19),
    (-5.328,12.187,.778,.941,.86,.721),
    (-5.001,11.379,.653,.805,.78,.426),
    (-4.913,10.481,.717,.674,.594,.152),
    (-4.856,9.693,.55,.727,.548,.36),
    (-5.245,9.101,.751,.684,.651,.403),
    (20.961,28.626,.705,.816,.647,-.16),
    (20.269,29.442,.526,.761,.617,-.324),
    (10.862,23.568,.679,.912,.681,.215),
    (11.763,24.843,.735,.784,.624,-.458),
    (12.287,27.676,.606,.76,.717,-.727),
    (1.576,30.498,.411,.587,.804,-.438),
    (.698,29.665,.578,.591,.902,.617),
    (.161,29.89,.568,.657,.929,.182),
    (-.064,29.377,.481,.619,.913,.292),
    (-.341,28.783,.493,.716,.94,.42),
    (4.076,5.57,.694,.611,.473,-.96),
    (4.884,5.11,.727,.753,.669,.52),
    (5.361,4.461,.721,.864,.674,.121),
    (5.994,6.303,.617,.856,.687,.333),
    (6.267,7.528,.748,.763,.627,.959),
    (7.35,7.884,.683,.672,.574,-.21),
    (9.619,7.393,.837,.749,.552,.482),
    (10.374,7.116,.777,.741,.613,.156),
    (11.317,6.32,.742,.697,.683,-.017),
)
WINDOWS = (
    (-5.36,4.02,.792,1.018,1.361,-.055),
    (-8.42,3.69,1.053,.967,1.103,-.252),
)


def bushes(pool,bed,front):
    for rows,soil,reed in ((BUSHES,bed,False),(REEDS,bed,True),(WINDOWS,front,False)):
        for x,y,u,v,h,turn in rows:
            q = ground(soil,x,y)
            ob = pool.shrub(q,u,v,h,turn,reed)
            ob['根颈基准'] = q.z


def privet(pool,bed):
    # V06 garden44–59. Low, pale hedge beyond the circular step.
    # Keep the dark space in the middle where the fern cluster emerges.
    r = Random(614286)
    for j in range(16):
        a = -.964+1.638*j/17.
        radius = 4.281+(j%2)*.817+r.uniform(-.064,.074)
        if abs(a+.19)<.126 and j%2:
            continue
        if j in (4,6,8):
            radius += .392
        q = ground(bed,13.18+radius*cos(a),15.985+radius*sin(a))
        ob = pool.shrub(q,.684,.719,r.uniform(.673,.836),a,True)
        ob['根颈基准'] = q.z
        ob['浅篱'] = True
    # The back line is higher on the inner side. A second group, offset
    # by half a crown, shows through the stems in garden67.
    for j in range(6):
        a = -.537+.195*j
        q = ground(bed,13.18+5.641*cos(a),15.985+5.641*sin(a))
        ob = pool.shrub(q,.778,.801,.826,a,True)
        ob['根颈基准'] = q.z
        ob['浅篱'] = True


def warmth(pool):
    # Separate the glossy-leaved round plants under the slats from the
    # medium green foliage of the bank. Tint each source geometry once.
    from gallery_sprays import LEAF
    for (kind,_),ob in pool.specimens.items():
        me = ob.data
        colours = me.color_attributes[LEAF].data
        buf = np.empty((len(colours),4),'f')
        colours.foreach_get('color',buf.reshape(-1))
        green = buf[:,1]>buf[:,0]*.96
        if kind in ('bush','reed','sedge'):
            tone = {'bush':(2.14,1.815,1.861),'reed':(2.03,1.841,1.35),
                    'sedge':(1.687,1.852,1.56)}[kind]
            buf[green,:3] *= tone
            buf[green,:3] += [.037,.046,.037] if kind=='bush' else [.021,.024,.013]
        elif kind=='bronze':
            buf[:,:3] *= [1.195,1.23,1.155]
        colours.foreach_set('color',buf.reshape(-1))
        me.update()


    yellow = {}
    for ob in pool.objects:
        if not ob.get('浅篱'):
            continue
        src = ob.data
        if src not in yellow:
            me = src.copy()
            me.name = src.name+'·秋梢'
            buf = np.empty((len(me.vertices),4),'f')
            colours = me.color_attributes[LEAF].data
            colours.foreach_get('color',buf.reshape(-1))
            h = np.empty((len(me.vertices),3),'f')
            me.vertices.foreach_get('co',h.reshape(-1))
            t = np.clip(h[:,2]-.332,.0,1.)**1.65
            idx = buf[:,1]>.06
            buf[idx,0] = .454*buf[idx,1]+.304*t[idx]
            buf[idx,1] = .452*buf[idx,1]+.292*t[idx]
            buf[idx,2] = .462*buf[idx,2]+.034*t[idx]
            colours.foreach_set('color',buf.reshape(-1))
            me.update()
            yellow[src] = me
        ob.data = yellow[src]


def sedges(pool,bed,hard,knots):
    from gallery_sprays import Z
    rng = Random(628)
    u = rng.uniform
    def clump(x,y,a,k,h,depth):
        q,n,_,_ = bed.ray_cast((x,y,2.74),(0.,0.,-1.),2.63)
        if q is None or n.z<.763 or hard.find_nearest(q,.198*k)[0] is not None:
            return
        lean = Z.rotation_difference(n).to_matrix().to_4x4()
        rot = Matrix.Rotation(a+u(-.14,.14),4,'Z')
        size = Matrix.Diagonal((k,depth,h,1.))
        frame = Matrix.Translation(q)@lean@rot@size
        ob = pool.instance('sedge',frame)
        if not ob.data.get('麦冬根深'):
            # Recess the tips of the basal stalks a few centimetres below
            # the actual surface. Check leaves only after this adjustment.
            me = ob.data
            v = np.empty((len(me.vertices),3),'f')
            me.vertices.foreach_get('co',v.reshape(-1))
            v[:,2] += .027
            # Individual basal tips close into the soil on a curved slope.
            # Leave the arch of the visible blade above the soil unchanged.
            root = v.reshape(-1,14,3)
            root[:,0,2] -= .023
            root[:,1:4,2] -= .006
            me.vertices.foreach_set('co',v.reshape(-1))
            me['麦冬根深'] = .057
            me.update()
        if hard.find_nearest(q,.531)[0] is not None:
            # Taper the few tufts that reach a post or a seat. Shortening
            # leaves about their crown keeps the root on the same triangle.
            for f in (1.,.876,.749,.614,.467):
                ob.matrix_world = pool.mx@frame@Matrix.Diagonal((f,f,sqrt(f),1.))
                if not hard.overlap(tree([ob],pool.mx)):
                    break
            else:
                raise ValueError('Sedge at a post '+ob.name)
    for sign,y0,y1,offset,gap,v in (
            (1,17.28,23.08,1.121,.193,1.541),
            (1,17.32,22.48,1.573,.329,1.24),
            (1,23.13,23.4,1.279,.251,1.34),
            (1,25.939,30.536,1.064,.163,1.617),
            (1,26.066,30.484,1.436,.387,1.142),
            (1,30.831,33.517,1.197,.319,1.191),
            (-1,29.718,30.859,1.166,.328,.845),
            (-1,31.373,33.692,1.146,.291,1.064),
            (-1,19.462,19.983,1.304,.245,1.041)):
        y = y0
        while y<=y1:
            p,q = next((a,b) for a,b in zip(knots,knots[1:]) if a[1]<=y<=b[1])
            slope = (q[0]-p[0])/(q[1]-p[1])
            x = p[0]+slope*(y-p[1])
            d = sign*(offset+u(-.041,.034))/hypot(1.,slope)
            clump(x+d,y-d*slope,atan2(1.,slope),u(.78,1.141),v*u(.84,1.142),u(.639,.77))
            y += gap*u(.798,1.23)
    for i in range(64):
        a = -.87+2.97*i/63.
        r = u(3.634,4.129)
        if .42<a<1.825 or 1.9<a<2.094 or -.45<a<.3:
            clump(13.18+r*cos(a),15.985+r*sin(a),a+pi*.5,u(.76,1.113),u(.937,1.331),.779)
    for i in range(52):
        x = u(16.043,18.177)
        y = u(18.251,20.413)
        r = hypot(x-17.597,y-19.502)
        if r>.806+.067*cos(3.9*x+2.921*y):
            clump(x,y,u(.0,tau),u(.78,1.13),u(.987,1.352),u(.648,.933))
    # V06 garden8–18. A narrow wedge of long grass descends from the steps.
    # Interleave exposed leaf litter instead of covering the worn path.
    for j in range(12):
        for i in range(10):
            a = 9.16+.377*i+u(-.136,.127)
            b = 7.807+.373*j+u(-.131,.124)
            if a>12.477 or (a<10.135 and b>10.363):
                continue
            clump(a,b,u(-1.45,1.759),u(1.084,1.378),u(.873,1.303),u(1.082,1.458))
    for x,y,count,spread,z in ((4.693,6.618,13,1.237,.782),(5.564,7.788,12,1.282,.733),
                                (3.466,5.386,11,.991,.697),(9.258,7.785,12,1.383,.791),
                                (16.624,18.468,7,.614,.975),(-4.989,10.399,4,.402,.623),(-5.476,12.179,6,.643,.597),
                                (-5.312,15.663,7,.973,.782),(-3.262,19.696,6,1.223,.527),
                                (16.271,30.846,6,.612,.816),(12.068,28.481,8,.962,.838),
                                (22.276,29.353,8,1.363,.838)):
        for j in range(count):
            t = u(0.,tau)
            r = spread*sqrt(rng.random())
            clump(x+cos(t)*r,y+sin(t)*r,t,u(.583,.984),z*u(.763,1.19),u(.63,.948))


def litter(add,bed,hard,mats):
    from gallery_sprays import RUST,Shoot
    g = Shoot(5357,mats)
    rng = g.rng
    u = rng.uniform
    # Fallen leaves occur in pockets under a canopy. Project the whole
    # folded surface onto the soil so the ridges persist at the root flare.
    for x,y,rx,ry,num in (
            (-3.65,8.26,2.213,2.179,192),(-4.465,13.507,2.118,4.149,439),
            (-2.102,20.781,1.281,3.184,133),(-1.063,25.833,1.275,2.47,113),
            (.841,29.633,1.008,2.558,91),(3.474,27.174,1.753,3.137,117),
            (18.16,27.721,3.177,4.16,217),(12.097,24.513,2.489,3.431,126),
            (17.703,30.627,2.537,2.671,93),(4.119,8.238,2.247,2.79,178),(17.639,19.465,1.195,1.103,367),
            (16.716,14.548,.491,1.914,332),
            (5.476,6.091,1.901,2.641,129),(11.417,7.011,1.569,2.953,188),
            (19.413,12.62,1.327,2.832,131),(6.075,16.832,4.458,3.168,122)):
        for j in range(num):
            a = u(.0,tau)
            r = rng.random()**.601
            p,n,_,_ = bed.ray_cast((x+rx*cos(a)*r,y+ry*sin(a)*r,2.64),(0.,0.,-1.),2.47)
            if p is None or n.z<.883 or hard.find_nearest(p,.096)[0] is not None:
                continue
            size = u(.038,.124)
            begin = len(g.verts)
            curl = u(-.48,-.173)
            g.blade(p,u(.0,tau),size*.793,size*u(.283,.476),3,rng.choice(RUST),
                    curl+u(-.094,.095),curl,u(-.558,.356),u(-.612,.613))
            v = g.verts[begin:]
            floor = min(z for _,_,z in v)-u(.0008,.0016)
            for k,(a,b,z) in enumerate(v,begin):
                s = bed.ray_cast((a,b,p.z+.12),(0.,0.,-1.),.31)[0]
                h = s.z if s else p.z
                g.verts[k] = a,b,h+z-floor
    ob = add(COVER,g)
    g.annotate(ob)



def borders(pool,bed,hard,knots,arm):
    from gallery_sprays import LEAF,Z
    from mathutils import Matrix
    rng = Random(480625)
    u = rng.uniform
    stock = {}
    crown = {}
    def fringe(src):
        # A single-sided tuft. Compress its basal shoot and turn a small
        # proportion of the tips over the paving. Keep the leaf surfaces
        # clear of hard edges, including the riser and the timber footing.
        if src not in stock:
            me = src.copy()
            me.name = src.name+'·探石'
            buf = np.empty((len(me.vertices),3),'f')
            me.vertices.foreach_get('co',buf.reshape(-1))
            v = buf.reshape(-1,14,3)
            basal = v[:,0,:].copy()
            v[:,:,1] -= .646*basal[:,1,None]
            v[:,:,0] -= .217*basal[:,0,None]
            v[:,:,1] -= np.linspace(0.,.069,14)[None,:]
            offset = np.clip(-v[:,:,1]-.033,.0,.116)
            v[:,:,2] = np.maximum(v[:,:,2],.936*offset-.036)
            me.vertices.foreach_set('co',buf.reshape(-1))
            me.update()
            stock[src] = me
        return stock[src]

    def carpet(src):
        # Keep three linked, warmer variants for the open light on the
        # administrative side and the return bank above the pavilion.
        if src not in crown:
            me = src.copy()
            me.name = src.name+'·坡脚'
            colours = me.color_attributes[LEAF].data
            col = np.empty((len(colours),4),'f')
            colours.foreach_get('color',col.reshape(-1))
            fresh = col[:,1]>col[:,0]
            col[fresh,:3] *= [1.419,1.011,.661]
            colours.foreach_set('color',col.reshape(-1))
            p = np.empty((len(me.vertices),3),'f')
            me.vertices.foreach_get('co',p.reshape(-1))
            v = p.reshape(-1,14,3)
            root = v[:,0,:].copy()
            v[:,:,0] += root[:,0,None]*.191
            v[:,:,1] += root[:,1,None]*.576
            v[:,:,2] = (v[:,:,2]+.034)*.954-.059
            me.vertices.foreach_set('co',p.reshape(-1))
            me.update()
            crown[src] = me
        return crown[src]

    def clump(x,y,theta,size,h,edge=False):
        p,n,_,_ = bed.ray_cast((x,y,2.88),(0.,0.,-1.),2.811)
        if p is None or n.z<.87:
            return
        dist = .106 if edge else .211*size
        if hard.find_nearest(p,dist)[0] is not None:
            return
        if not edge:
            # Fold a shallow variation into the tips, so the verge does
            # not read as rows of disconnected, upright balls.
            h *= 1.+.07*sin(2.45*x-.836*y)+.061*cos(5.68*y+1.129*x)
        scale = Matrix.Diagonal((size,.912 if edge else size*.974,h,1.))
        spin = Matrix.Rotation(theta,4,'Z')
        tilt = Z.rotation_difference(n).to_matrix().to_4x4()
        if edge:
            tilt = Z.rotation_difference(n.lerp(Z,.817).normalized()).to_matrix().to_4x4()
        frame = Matrix.Translation(p)@tilt@spin@scale
        ob = pool.instance('sedge',frame)
        ob.data = fringe(ob.data) if edge else carpet(ob.data)
        ob['种植类'] = 'fringe' if edge else 'carpet'
        if hard.find_nearest(p,.789)[0] is not None:
            for f in (1.,.912,.763,.572,.436,.354,.276,.191):
                ob.matrix_world = pool.mx@frame@Matrix.Diagonal((f,f,sqrt(f),1.))
                if not hard.overlap(tree([ob],pool.mx)):
                    break
            else:
                raise ValueError('Unseated border '+ob.name+' '+str(tuple(p)))

    def ribbon(path,side,intervals):
        for a,b in zip(path,path[1:]):
            dx,dy = b[0]-a[0],b[1]-a[1]
            length = hypot(dx,dy)
            dx,dy = dx/length,dy/length
            n = 1+int(length/.187)
            for i in range(n):
                t = length*(i+u(.307,.747))/n
                s,d = a[0]+dx*t,a[1]+dy*t
                v = s if path is arm else d
                if not any(lo<v<hi for lo,hi in intervals):
                    continue
                theta = atan2(dy,dx)+(pi if side<0 else 0.)
                for j in (0,1):
                    if j==1 and i%2:
                        continue
                    dist = side*(.958+u(-.029,.026)+j*.285)
                    clump(s-dy*dist,d+dx*dist,theta+u(-.103,.104),
                          u(.867,1.064) if not j else u(.934,1.164),
                          u(1.431,1.706) if not j else u(1.346,1.717),not j)

    ribbon(arm,1,((3.227,5.213),(6.294,12.618),(14.847,16.379)))
    ribbon(arm,-1,((7.129,10.031),(12.139,13.653)))
    ribbon(knots,-1,((17.103,23.617),(25.843,32.938)))
    ribbon(knots,1,((19.326,19.692),(30.69,33.41)))

    def verge(x,y):
        d = x-11.355
        lower = 34.461-.183*d+.044*d*d
        if x<6.581:
            lower = 36.33-.399*(x-5.)
        outer = 40.083+.258*sin(1.465*x)-.058*(x-11.623)**2
        if x<7.817:
            outer = min(outer,38.347)
        return lower<y<outer

    def slope(x,y):
        left = 15.37+.714*sin(.561*y)
        right = 22.37+1.139*sin(.396*y+.312)
        return left<x<right and y>23.407+.838*cos(x*1.413) and y<32.479+.583*(x-17.042)

    for x0,x1,y0,y1,step,test,size,h in (
            (4.98,16.286,34.02,40.376,.397,verge,1.122,1.277),
            (1.12,4.033,17.912,25.507,.381,
             lambda x,y:x>.967+.367*max(.0,y-21.052),1.056,1.204),
            (14.844,23.478,22.624,33.061,.491,slope,1.414,.929)):
        y = y0
        while y<y1:
            x = x0+u(.0,step)
            while x<x1:
                a,b = x+u(-.142,.14),y+u(-.142,.147)
                if test(a,b):
                    clump(a,b,u(-pi,pi),size*u(.873,1.183),h*u(.796,1.227))
                x += step*u(.866,1.118)
            y += step*u(.87,1.128)


# A single small, winter-flowering bush in V06 94.5–96.2 s. The visible
# red tips track to (16.08–16.14,13.76–13.90). The count is seasonal.
WINTER_BLOOMS = 12
FLOWER = '林下·亭边冬花小株'


def winter_colour(add,bed,mats):
    from gallery_sprays import Shoot,Z,direction,HEAVY
    from survey_parts import ball
    g = Shoot(99206,mats)
    r = g.rng
    u = r.uniform
    base = ground(bed,16.269,13.813)
    h = min(.911,max(.593,2.68-base.z))
    core = base+Z*(h*.351)
    g.stem(base-Z*.064,core,.019,.013,7)
    centres = []
    for j in range(7):
        a = j*2.3999
        dest = core+direction(a)*u(.075,.151)+Z*u(.028,.169)
        g.stem(core,dest,.009,.0049)
        centres.append(dest)
    shoots = []
    for j in range(87):
        a = j*2.39996
        z = -.822+1.821*(j+r.random())/87.
        ray = direction(a)
        q = base+ray*(.242*sqrt(1.-z*z))+Z*(h*(.631+.285*z))
        p = min(centres,key=lambda s:(q-s).length_squared)
        k = p.lerp(q,.652)+direction(a+.97)*u(.018,.043)
        g.stem(p,k,.0038,.0028)
        g.stem(k,q,.0029,.0017)
        for l in range(8):
            v = (l+.121)/8.
            start = p.lerp(k,v*2.) if v<.5 else k.lerp(q,2.*v-1.)
            tint = tuple(1.21*c for c in HEAVY[r.randrange(5)])
            phi = a+(-1)**l*u(.4,1.291)
            g.blade(start,phi,u(.058,.089),u(.023,.034),0,tint,
                    u(.147,.815),u(.204,.636),u(-.797,.897),u(-.362,.446))
        shoots.append((q,ray+Z*(z+.487)))
    # Open cups with two staggered whorls and a raised central boss.
    colours = [finish('亭旁花瓣'+str(i),shade,.637)
               for i,shade in enumerate(((.521,.022,.084),(.388,.008,.039),
                                          (.675,.067,.181),(.779,.203,.284)))]
    centre = finish('亭旁花芯',(.801,.514,.146),.771)
    keep = []
    for q,ray in sorted(shoots,key=lambda pair:pair[0].x-.331*pair[0].y):
        if len(keep)>=WINTER_BLOOMS:
            break
        if q.z<base.z+.417*h or any((q-p).length<.083 for p in keep):
            continue
        keep.append(q)
        normal = (ray+Vector((-.513,.265,.193))).normalized()
        e = normal.orthogonal().normalized()
        f = normal.cross(e)
        p = q+normal*.039
        g.stem(q,p,.0023,.00177)
        radius = u(.031,.046)
        for l in range(11):
            a = l*tau/6+(1.783 if l>=6 else .0)
            length = radius*u(.89,1.113)*(.714 if l>=6 else 1.)
            outward = (e*cos(a)+f*sin(a))*length
            side = (f*cos(a)-e*sin(a))*length
            cup = normal*(length*(.968 if l>=6 else .548))
            vs = [tuple(p)]
            fs = []
            for i,(t,w) in enumerate(((.336,.232),(.75,.489),(.969,.336))):
                for x,y in ((-w,.044),(.0,-.018),(w,.068)):
                    vs.append(tuple(p+outward*t+side*x+cup*(t*t+y)))
                for k in range(3):
                    b,c = 1+3*i+k,1+3*i+(k+1)%3
                    fs.append((0,c,b) if not i else (b-3,c-3,c,b))
            vs.append(tuple(p+outward*1.09+cup*1.194))
            fs.extend(((7,8,10),(8,9,10),(9,7,10)))
            g.solid(vs,fs,r.choice(colours[:3] if l<6 else colours[1:]),range(len(fs)))
        ball(g,*(p+normal*.009),.007,.007,.008,centre,7,4)
    ob = add(FLOWER,g)
    ob['冬花数'] = len(keep)
    ob['根颈基准'] = base.z
    g.annotate(ob)


def install(st,add,bed,hard):
    import gallery_pergola as pg
    import gallery_wood as w
    import gallery_pavilion as pv
    from gallery_sprays import Stock
    mx = pg.basis()
    sc = scene('31')
    roofs = tree([sc.objects[TAG+key] for key in (pg.SHADE,pg.POSTS,pg.RAILS,
                  w.BEAMS,w.EAVES,w.SCREENS,w.POSTS,w.LAMPS,*pv.ALL)],mx)
    pool = Stock(st,mx,w.NAME)
    forest(st,add,mx,bed,roofs,pool)
    import gallery_approach as app
    front = tree([sc.objects[TAG+app.GREEN]],mx)
    bushes(pool,bed,front)
    privet(pool,bed)
    sedges(pool,bed,hard,w.cross_rows()[0])
    warmth(pool)
    knots,arm = w.cross_rows()[:2]
    borders(pool,bed,hard,knots,arm)
    winter_colour(add,bed,pool.mats)
    litter(add,bed,hard,pool.mats)
    a = sc.objects[TAG+BRANCH]
    a['树干'] = len(TRUNKS)
    a['叶丛'] = pool.count
    a['枝叶数'] = pool.leaves


def verify():
    import gallery_approach as app
    import gallery_pergola as pg
    import gallery_wood as w
    import gallery_pavilion as pv
    from gallery_roadtrees import WASH, AXIS
    from gallery_sprays import LEAF, RIB, STOCK
    sc = scene('31')
    mx = pg.basis()
    inv = mx.inverted()
    def get(key):
        ob = sc.objects[TAG+key]
        require(list(ob.users_scene)==[sc] and not ob.hide_render,
                'Garden scene ownership '+key)
        return ob
    a = get(BRANCH)
    soil = tree([get(w.MOUND),get(pg.EDGE)],mx)
    front = tree([get(app.GREEN)],mx)
    paving = tree([get(pg.TREADS),get(w.FLOOR),get(w.STEPS)],mx)
    hard = tree([get(key) for key in (pg.POSTS,pg.TREADS,pg.SHADE,pg.RAILS,
                w.FLOOR,w.POSTS,w.STEPS,w.SEATS,w.SCREENS,w.LAMPS,w.BEAMS,
                w.EAVES,pv.BASE,pv.FRAME,pv.RAILS,pv.ROOF,pv.TILES)],mx)
    flower = get(FLOWER)
    unique = {a.data,get(COVER).data,flower.data}
    require(flower['冬花数']==WINTER_BLOOMS and flower['折叶数']>600 and
            abs(flower['根颈基准']-ground(soil,16.269,13.813).z)<.002 and
            not hard.overlap(tree([flower],mx)),'Winter flowering shrub')
    require(a['树干']==len(TRUNKS) and get(COVER)['折叶数']>=1500 and
            not hard.overlap(tree([a],mx)),'Timber branches and verge')
    for row in TRUNKS:
        name,x,y,_,white,h,*_ = row
        ob = get(PREFIX+name)
        local = inv@ob.matrix_world
        q = ground(soil,x,y)
        me = ob.data
        attrs = me.attributes
        require((local.translation-q).length<.002 and abs(ob['根颈基准']-q.z)<.002 and
                abs(ob['白漆上沿']-white)<.0001 and ob['低叉数']>=2 and
                min(v[2] for v in ob.bound_box)<-.054 and max(v[2] for v in ob.bound_box)>h,
                'Timber trunk or paint '+name)
        require(len(me.vertices)+len(me.polygons)-len(me.edges)==2 and
                all(k in attrs and len(attrs[k].data)==len(me.vertices) for k in (WASH,AXIS)),
                'Timber trunk continuity '+name)
        require(not hard.overlap(tree([ob],mx)),'Timber planting collision '+name)
        unique.add(me)
    groups = {}
    count = {}
    total = 0
    near = 0
    roots = tips = 0
    border = {tuple(round(k,2) for k in p[:2]) for p in WINDOWS}
    for i in range(a['叶丛']):
        ob = get(STOCK+f'{i+1:04d}')
        local = inv@ob.matrix_world
        p = local.translation
        kind = ob['种植类']
        total += ob['折叶数']
        require(local.to_3x3().determinant()>.001 and ob['折叶数']>100,
                'Timber plant transform '+ob.name)
        if kind in ('bush','reed','sedge','fringe','carpet'):
            bed = front if (round(p.x,2),round(p.y,2)) in border else soil
            q = ground(bed,p.x,p.y)
            require(abs(p.z-q.z)<.002,'Unrooted plant '+ob.name)
            if kind in ('sedge','fringe','carpet'):
                near += 1
                # Test each of the 13 shoots, even on the outward side of
                # a tilted clump. Also sample overhanging tips along the T.
                verts = ob.data.vertices
                require(len(verts)==13*14*14,'Border leaf section '+ob.name)
                for j in range(13):
                    v = local@verts[j*196].co
                    q = soil.ray_cast((v.x,v.y,v.z+.323),(0.,0.,-1.),.512)[0]
                    require(q is not None and q.z-v.z>.002,'Exposed root '+ob.name)
                    roots += 1
                    if kind=='fringe':
                        v = local@verts[j*196+13+14*(j%14)].co
                        if paving.ray_cast(v,(0.,0.,-1.),.37)[0] is not None:
                            tips += 1
            elif abs(p.x)<5. and abs(p.y-27.5)<3.1:
                # The two tightly framed screens, seats and their end posts.
                require(not hard.overlap(tree([ob],mx)),'Plant at bench '+ob.name)
        groups.setdefault(kind,set()).add(ob.data)
        count[kind] = count.get(kind,0)+1
    for kind,n in (('bush',2),('reed',4),('sedge',3),('shoot',3),('bronze',2),
                   ('fringe',3),('carpet',3)):
        require(len(groups[kind])==n and count[kind]>=n,'Linked plant stock '+kind)
        for me in groups[kind]:
            require(LEAF in me.color_attributes and RIB in me.attributes,
                    'Fold shading '+me.name)
            unique.add(me)
    require(total==a['枝叶数'] and near>1150 and tips>390 and
            count['bush']==len(BUSHES)+len(WINDOWS),'Timber garden leaf counts')
    return dict(trees=a['树干'],sprays=a['叶丛'],leaves=total,sedges=near,
                root_checks=roots,overhanging_samples=tips,
                fallen=get(COVER)['折叶数'],blossoms=flower['冬花数'],
                stock=sum(len(v) for v in groups.values()),
                vertices=sum(len(me.vertices) for me in unique))
