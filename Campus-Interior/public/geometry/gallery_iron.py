# SPDX-License-Identifier: GPL-3.0-or-later
"""Two strips of drain slots, access hatches and painted garden lights."""
from math import atan2, cos, pi, sin, tau
from random import Random
from kit import Shape, material
from survey_parts import beam, place, section, transform
from gallery_surface import PREFIX, stone
from gallery_path import ROAD, TURF, append_at
from gallery_cases import splice


def rounded(x,y,w,h,r,n=3):
    points = []
    for i,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(n+1):
            t = .5*pi*(i+j/n)
            points.append((x+a*(w/2-r)+r*cos(t),y+b*(h/2-r)+r*sin(t)))
    return points


def edge(g,outline,z,rise,run,mat):
    """Closed band with a rounded/chamfered upper lip."""
    x,y = (sum(q)/len(q) for q in zip(*outline))
    top = [(a+(x-a)*run,b+(y-b)*run) for a,b in outline]
    g.shell([(a,b,z) for a,b in outline],[(a,b,z+rise) for a,b in top],mat)


def fracture(g,points,z,rng,width,mat):
    for begin,end in zip(points,points[1:]):
        a,b = begin
        u,v = end
        c,e = b-v,u-a
        d = max(.001,(c*c+e*e)**.5)
        m = width*rng.uniform(.65,1.24)/d
        c,e = c*m,e*m
        section(g,[(a+c,b+e),(a-c,b-e),(u-c,v-e),(u+c,v+e)],z-.002,z+rng.random()*.00019,mat)


def drains(arc):
    rng = Random(21848)
    g = Shape()
    shade = material(PREFIX+'泄水暗口',(.009,.008,.006),.98)
    joint = stone('填缝沥青',(.052,.047,.037),.62,.31,.0011)
    rim = stone('井圈旧铁',(.093,.081,.068),.69,.33,.00097,.42,.52)
    iron = stone('篦顶磨光',(.119,.128,.119),.61,.26,.0011,.68,.45)
    mortar = stone('检查井回填水泥',(.159,.157,.144),1.08,.374,.0016)
    oxide = stone('锈边',(.143,.069,.031),.36,.31,.0011,.22)
    tile = [stone('水泥方块'+str(i),(.197*c,.194*c,.174*c),.57,.28,.0015)
            for i,c in enumerate((.94,1.04,1.15))]
    for s in (6.96,39.508):
        bay = Shape()
        # Each photographed joint has chipped edges and local repairs. One
        # polygon, so the rough outline can also interrupt the brushed ribs.
        poly = []
        for a,b in [((-.498,-1.365),(.498,-1.365)),((.498,-1.365),(.498,.461)),
                    ((.498,.461),(-.498,.461)),((-.498,.461),(-.498,-1.365))]:
            n = 18 if a[0]==b[0] else 11
            poly.append(a)
            for i in range(1,n):
                mag = .009 if i%4 else .016
                poly.append(tuple(v+(w-v)*i/n+0. if v!=w else v+rng.uniform(-mag,mag)
                                  for v,w in zip(a,b)))
        section(bay,poly,-.003,.0023,mortar)
        fracture(bay,poly+[poly[0]],.00265,rng,.0034,joint)
        fracture(bay,[(.217,-1.37),(.305,-1.179),(.278,-.942),(.35,-.76),
                      (.314,-.61),(.35,-.54),(.486,-.428)],.00257,rng,.0021,joint)
        # Cast skirt, flush border and two banks of eleven open horizontal
        # slots. Each row spans half the width and ends with rounded cheeks.
        j_start = len(bay.verts)
        t = -1.023
        section(bay,rounded(0,t,.507,.389,.013),-.001,.0036,joint)
        section(bay,rounded(0,t,.496,.377,.012),.0034,.0059,rim)
        section(bay,rounded(0,t,.454,.337,.009),.0057,.0062,shade)
        for side in (-1,1):
            edge(bay,rounded(side*.237,t,.024,.363,.007),.0053,.006,.04,iron)
            edge(bay,rounded(0,t+side*.174,.455,.018,.006),.0053,.0059,.025,iron)
        edge(bay,rounded(0,t,.455,.021,.004),.0054,.0061,.015,iron)
        for i in range(10):
            x = (i-4.5)*.041
            edge(bay,rounded(x,t,.014,.344,.004),.0055,.006,.047,iron)
        # Small fillets cut the four corners of each slot.
        for i in range(11):
            for side in (-1,1):
                for sign in (-1,1):
                    for end in (-1,1):
                        x = (i-5)*.041+sign*.0148
                        y = t+side*.0878+end*.0785
                        section(bay,[(x,y),(x-sign*.007,y),
                                   (x-sign*.0024,y-end*.0024),(x,y-end*.007)],
                                .0059,.01123,iron)
        # The photograph shows slightly different rotations for the two irons.
        if s>30:
            for i in range(j_start,len(bay.verts)):
                x,y,z = bay.verts[i]
                bay.verts[i] = (x*1.106+.057*(y-t),y-.063*x,z)
        k_start = len(bay.verts)
        # 5 x 5 grid. The openings share one station, with three raised blocks
        # between the rims. Their sides descend into two dark lifting sockets.
        section(bay,rounded(0,0,.485,.485,.009),-.001,.0031,joint)
        edge(bay,rounded(0,0,.475,.475,.01),.003,.0046,.014,rim)
        for i in range(5):
            for j in range(5):
                x,y = (i-2)*.089,(j-2)*.089
                outline = rounded(x,y,.0805,.0805,.0043)
                if i==2 and j in (1,3):
                    section(bay,outline,.006,.00787,shade)
                    for h in (-1,1):
                        bay.box(x+h*.039,y,.00895,.0027,.074,.0024,oxide)
                        bay.box(x,y+h*.039,.00861,.076,.0025,.00194,rim)
                else:
                    edge(bay,outline,.0074,.00415+rng.uniform(-.00046,.00041),.052,rng.choice(tile))
        if s>30:
            for i in range(k_start,len(bay.verts)):
                x,y,z = bay.verts[i]
                bay.verts[i] = (x*1.103-y*.095,y*1.103+x*.095,z)
            splice(g,transform(bay,place(-46.265,114.193,ROAD,-1.121)))
        else:
            append_at(g,bay,arc,s,1.364,ROAD)
    return g


def light_body():
    g = Shape()
    enamel = stone('矮灯蓝绿烤漆',(.025,.079,.072),.59,.142,.00051,.28,.39)
    brass = material(PREFIX+'矮灯旧白花纹',(.435,.441,.358),.51,.29)
    opal = material(PREFIX+'磨砂乳白灯罩',(.622,.675,.621),.35,.03)
    base = stone('灯脚',(.124,.122,.095),.57,.18,.0013)
    # Slightly eased corners on the sheath and stepped lid.
    section(g,rounded(0,0,.201,.201,.023),-.052,.009,base)
    for z0,z1,dim in ((.008,.033,.166),(.032,.527,.142),(.525,.538,.15),
                      (.607,.619,.151),(.619,.65,.159),(.65,.659,.166)):
        section(g,rounded(0,0,dim,dim,.012),z0,z1,enamel)
    edge(g,rounded(0,0,.165,.165,.014),.659,.014,.15,enamel)
    g.rod((0,0,.53),(0,0,.614),.0625,opal,24)
    for i in range(4):
        a = i*pi/2
        panel = Shape()
        for u in (-.059,.059):
            panel.rod((u,.059,.529),(u,.059,.612),.0064,enamel,7)
        # The lamp photographs show leaf cut-outs; do not infer tiny text.
        for j in range(3):
            x = (j-1)*.034
            panel.rod((x,.061,.577),(x,.063,.577),.0116,opal,12)
            for sg in (-1,1):
                beam(panel,(x,.064,.57),(x+.013*sg,.064,.553),.005,.004,enamel,(0,1,0))
        if i in (0,1,3):
            for x,z,h,v in ((-.039,.064,.267,.058),(-.029,.139,.249,-.017),
                            (.025,.114,.134,-.006)):
                panel.rod((x,.071,z),(x+v,.071,z+h),.0023,brass,6,.0011)
                for j in range(3):
                    k = .38+.21*j
                    p,q = x+v*k,z+h*k
                    sg = (-1)**j
                    tip = p+.027*sg
                    if abs(tip)>.062:
                        continue
                    outline = [(p,q),(p+.006*sg,q+.022),(tip,q+.044),
                               (p+.016*sg,q+.013)]
                    panel.shell([(l,.071,m) for l,m in outline],
                                [(l,.0722,m) for l,m in outline],brass)
        splice(g,transform(panel,place(0,0,0,a)))
    g.verts = [(x*.874,y*.874,z*.798) for x,y,z in g.verts]
    return g


def lamps(arc):
    out = Shape()
    for s,t in ((2.31,3.315),(8.15,2.47)):
        append_at(out,light_body(),arc,s,t,TURF)
    for x,y,h,angle in ((-50.93,119.68,TURF,.30),(-56.005,126.54,.268,.47),
                        (-61.45,130.94,.266,.552),
                        (-46.72,106.093,.271,-.13),(-46.194,98.074,.209,.31),
                        (-56.48,101.11,.19,.54)):
        item = light_body()
        if y<107.:
            # The front strip has a longer sleeve. Keep the base seated in turf.
            item.verts = [(u,v,z+max(0.,min(1.,(z-.035)/.34))*(.104 if y>104 else .167))
                          for u,v,z in item.verts]
        splice(out,transform(item,place(x,y,h,angle)))
    return out
