# SPDX-License-Identifier: GPL-3.0-or-later
"""Dining hall east entrance seen together with the recharge stair, not the dorm side door.

The corner piers, door transoms and side steps identify the order in the west-facing
photos. Distances follow the existing model. Only the metalwork, condenser stack
and glass safety stripes are added to 31. All trial masonry stays in 51.
"""
from math import pi, sin, cos, tau, radians
from random import Random

from mathutils import Vector
from kit import Shape, d
from survey_parts import ball, beam, cuboid, place, radial, section, transform, require
from gallery_cycads import growing
from living_parts import LANE_Z
from living_doors import blocks

# +u north, +v west. Landing and parapet fit the existing east group in scene 31.
ORIGIN = (-92.59, 193.52, 0., pi/2)
LEVEL = .57
TREADS = 4
RUN = .326
EDGE = -2.14
RISE = (LEVEL-LANE_Z)/TREADS
GATES = ((-4.90,-.35),(.35,4.90))


def parapet(m):
    g = Shape()
    # Silver rails on the long parapet and its short return beside the downpipe.
    for z, r in ((6.346,.019),(6.593,.027)):
        g.rod((-7.475,-2.078,z),(7.477,-2.078,z),r,m.steel,12)
        g.rod((-7.475,-2.078,z),(-7.475,-.187,z),r,m.steel,12)
    for i in range(13):
        x = -7.475+i*14.952/12
        g.rod((x,-2.078,6.11),(x,-2.078,6.594),.021,m.steel,10)
        g.rod((x,-2.078,6.11),(x,-2.078,6.149),.052,m.zinc,10)
    for y in (-1.14,-.187):
        g.rod((-7.475,y,6.11),(-7.475,y,6.594),.021,m.steel,10)
    # Pipe return runs in the gap between the upper window and the porch.
    for a,b in (((-7.657,-.162,.294),(-7.657,-.162,4.211)),
                ((-7.657,-.162,4.21),(-7.657,-.723,4.516)),
                ((-7.657,-.723,4.511),(-7.657,-.723,4.658))):
        g.rod(a,b,.052,m.ivory,12)
    for z in (.966,2.32,3.981):
        g.rod((-7.657,-.162,z),(-7.657,-.162,z+.042),.063,m.zinc)
        g.box(-7.657,-.068,z+.021,.039,.118,.032,m.zinc)
    return g


def condensers(m):
    """Two cabinets at the south end. Two fans on the upper stacked unit."""
    g = Shape()
    for i,(x,z,n) in enumerate(((-6.715,5.19,1),(-6.715,6.074,2),(-5.477,5.19,2))):
        h = .726*n+.047
        y = -1.074
        g.box(x,y,z+h*.5,1.112,.477,h,m.ivory)
        g.box(x,y,z+h-.022,1.135,.492,.051,m.stone)
        g.box(x+.409,y-.246,z+h-.129,.206,.019,.067,m.blue)
        for s in (-1,1):
            g.box(x+.429*s,y,z-.061,.065,.565,.121,m.zinc)
        if not i:
            for s in (-1,1):
                g.box(x+s*.586,y,6.019,.043,.043,1.86,m.zinc)
        for j in range(n):
            u,w=x-.11,z+.389+j*.706
            g.rod((u,y-.234,w),(u,y-.248,w),.329,m.ink,24)
            g.rod((u,y-.241,w),(u,y-.267,w),.107,m.zinc,14)
            for k in range(3):
                a=k*tau/3
                beam(g,(u,y-.255,w),(u+.267*cos(a),y-.255,w+.267*sin(a)),
                     .084,.012,m.zinc,across=(0,0,1) if k==0 else (sin(a),0,-cos(a)))
            for k in range(-6,7):
                r=(.319**2-(.047*k)**2)**.5
                g.box(u,y-.276,w+.047*k,2*r,.014,.013,m.edge)
    return g


def stripes(m):
    """Read the master door panes, leaving hinges, handles and the transom clear."""
    group=d.objects['J1·食堂东门 · 末阶接平台']
    mat=place(*ORIGIN).inverted() @ group.matrix_world
    g=Shape()
    count=0
    for p in group.data.polygons:
        if group.material_slots[p.material_index].name!='室内 · 玻璃':
            continue
        pts=[mat@group.data.vertices[i].co for i in p.vertices]
        x,y,z=zip(*pts)
        # Only the outer east-facing side of the twelve full height glass panes.
        if min(z)>.18+LEVEL or max(z)<2.95 or max(y)-min(y)>.001:
            continue
        if (mat.to_3x3()@p.normal).y>-.99:
            continue
        w = max(x)-min(x)-.014
        require(.65<w<.86,'Dining pane size changed')
        cx=(min(x)+max(x))*.5
        g.box(cx,min(y)-.003,1.706,w,.006,.145,m.green)
        g.box(cx,min(y)-.008,1.754,w-.016,.004,.009,m.ivory)
        g.box(cx,min(y)-.008,1.658,w-.016,.004,.009,m.ivory)
        count+=1
    require(count==12,'Review dining door glass and bands')
    return transform(g,place(*ORIGIN))


def trial_steps(m):
    """The fourth visible lip is retained in this study. The original 27 is unaltered."""
    g=Shape()
    cuboid(g,-7.63,.02,.009,7.58,5.815,LEVEL-.029,m.edge)
    cuboid(g,-7.63,EDGE,.016,7.58,.04,LEVEL-.026,m.granite)
    for i in range(10):
        g.box(-7.578+(i+.5)*1.512,1.829,LEVEL-.016,
              1.507,7.938,.032,m.stone if i%3 else m.lightblock)
    for j in range(TREADS):
        rear = EDGE-(TREADS-1-j)*RUN
        z=LANE_Z+RISE*(j+1)
        g.box(0,rear-.5*RUN,(z+.004)/2,11.44,RUN+.004,z-.004,m.edge)
        for i in range(8):
            g.box((i-3.5)*1.43,rear-.5*RUN-.009,z-.015,1.426,RUN+.014,.03,m.stone)
        g.box(0,rear-RUN-.009,z-.042,11.45,.023,.024,m.granite)
    for s in (-1,1):
        x=6.624*s
        g.box(x,EDGE-.593,LEVEL/2,1.757,1.209,LEVEL,m.edge)
        g.box(x,EDGE-.593,LEVEL-.029,1.81,1.233,.058,m.granite)
        for i in range(10):
            g.box((5.778+i*.178)*s,EDGE-.456,1.045,.021,.026,.951,m.iron)
        for z in (.652,1.278,1.511):
            g.box(s*6.577,EDGE-.456,z,1.67,.045,.045,m.iron)
        g.box(5.775*s,EDGE-.456,1.082,.062,.061,1.082,m.iron)
        pot = growing(449+s,([m.slat,m.post,m.beam],m.zinc,m.soil,m.slat,m.leaves))
        pot.verts=[tuple(1.16*v for v in p) for p in pot.verts]
        # Merge using immutable per-face materials.
        extend(g,pot,place(x,-1.528,LEVEL))
    return g


def extend(dst,src,matrix):
    offset=len(dst.verts)
    dst.verts.extend(tuple(matrix@Vector(p)) for p in src.verts)
    for mat in src.mats:
        if mat not in dst.mats:
            dst.mats.append(mat)
    lookup=[dst.mats.index(mat) for mat in src.mats]
    dst.faces.extend(tuple(v+offset for v in face) for face in src.faces)
    dst.indices.extend(lookup[i] for i in src.indices)
    dst.smooth.extend(src.smooth)


def frames(m):
    g=Shape()
    for i,(a,b) in enumerate(GATES):
        for x in (a,b):
            g.box(x,.012,2.192,.071,.121,3.263,m.brass)
        mid=(a+b)*.5
        w=b-a
        for z in (3.124,3.818):
            g.box(mid,.004,z,w,.126,.076,m.brass)
        g.box(mid,-.011,3.47,.074,.084,.677,m.brass)
        g.box(mid,.042,3.469,w-.062,.018,.621,m.dark)
        g.box(mid,-.003,.58,w,.181,.022,m.steel)
        for k in range(4):
            # Open the two outer leaves of the southern group, as in the oblique view.
            # A pair in the middle remains folded away from the approach.
            w0=(w-.08)/4
            hinge=a+.04+k*w0
            sign=1
            angle=0
            if i==0:
                angle=(-82,78,-74,84)[k]
                if k in (1,3):
                    sign=-1
                    hinge+=w0
            leaf=Shape()
            cx=sign*w0/2
            for x in (.035*sign,(w0-.035)*sign):
                leaf.box(x,0,1.843,.056,.058,2.479,m.steel)
            for z in (.639,3.038):
                leaf.box(cx,0,z,w0-.024,.06,.067,m.steel)
            leaf.box(cx,.006,1.841,w0-.108,.014,2.346,m.glass)
            leaf.box(cx,-.005,1.692,w0-.108,.012,.148,m.green)
            for z in (1.646,1.737):
                leaf.box(cx,-.015,z,w0-.129,.006,.01,m.mist)
            x = sign*(w0-.132) if i==0 or k%2==0 else .132
            for side in (-1,1):
                leaf.rod((x,.085*side,1.273),(x,.085*side,2.44),.018,m.steel)
                for z in (1.362,2.359):
                    leaf.rod((x,.015*side,z),(x,.084*side,z),.014,m.steel)
            extend(g,leaf,place(hinge,0,0,radians(angle)))
    return g


def shell(m):
    g=Shape()
    for a,b in ((-8.057,-4.898),(-.363,.363),(4.898,7.688)):
        blocks(g,m,a,b,LEVEL,3.86,-.139)
    blocks(g,m,-8.057,7.688,3.817,4.733,-.14)
    cuboid(g,-8.04,-2.152,4.398,7.65,5.798,5.101,m.chalk)
    for x in (-6.729,-4.061,-1.381,1.327,3.965,6.54):
        g.box(x,-1.035,4.336,1.117,.127,.124,m.ivory)
        g.box(x,-1.035,4.267,1.075,.10,.019,m.opal)
    blocks(g,m,-7.637,7.596,4.571,6.059,-2.22)
    cuboid(g,-7.686,-2.237,6.034,7.634,-1.912,6.118,m.stone)
    g.box(-7.502,-1.09,5.328,.241,2.106,1.481,m.brick[1])
    g.box(-7.498,-1.082,6.084,.327,2.187,.064,m.stone)
    g.box(.008,5.752,2.522,15.442,.218,3.971,m.chalk)
    for s in (-1,1):
        g.box(7.583*s,2.898,2.497,.22,5.817,3.994,m.chalk)
    # A short projecting bay, with a low stone plinth and a white concrete cap.
    cuboid(g,7.554,-4.453,.007,11.839,-.024,6.616,m.mortar)
    cuboid(g,7.481,-4.536,.005,11.898,-.002,.361,m.granite)
    cuboid(g,7.425,-4.809,6.534,12.741,.113,6.778,m.chalk)
    cuboid(g,7.4,-4.884,6.752,12.756,.113,6.879,m.stone)
    for a,b in ((.339,.99),(3.101,4.806),(6.24,6.553)):
        blocks(g,m,7.528,11.846,a,b,-4.508)
    for a,b in ((7.528,7.946),(11.383,11.846)):
        for l,h in ((.973,3.118),(4.784,6.247)):
            blocks(g,m,a,b,l,h,-4.507)
    for l,h in ((.968,3.125),(4.776,6.253)):
        g.box(9.665,-4.476,(l+h)*.5,3.464,.078,h-l,m.ivory)
        g.box(9.665,-4.529,(l+h)*.5,3.318,.032,h-l-.146,m.dark)
        g.box(9.665,-4.548,l,3.508,.277,.078,m.stone)
        for j in range(1,4):
            g.box(8.003+.831*j,-4.56,(l+h)*.5,.047,.061,h-l-.064,m.ivory)
        g.box(9.665,-4.564,h-.487,3.36,.056,.051,m.ivory)
    # The south-facing wall has a narrow dark window behind the clipped crowns.
    wall=Shape()
    for a,b in ((.353,2.195),(2.978,6.544)):
        blocks(wall,m,0.,4.409,a,b,0.)
    for a,b in ((0.,1.097),(3.263,4.409)):
        blocks(wall,m,a,b,2.194,2.98,0.)
    wall.box(2.18,.01,2.578,2.182,.051,.821,m.brass)
    wall.box(2.18,-.031,2.578,2.028,.061,.681,m.dark)
    wall.box(2.18,-.073,2.578,.041,.045,.705,m.brass)
    wall.box(2.18,-.064,2.181,2.228,.202,.077,m.granite)
    extend(g,wall,place(7.512,-.092,0.,-pi/2))
    # Frame the open upper bay in the stair return. Only the stair study uses it.
    cheek=Shape()
    blocks(cheek,m,0.,3.583,.318,6.55,0.)
    blocks(cheek,m,3.583,5.773,.323,4.86,.001)
    cuboid(cheek,-.078,-.049,.009,5.799,.174,.355,m.granite)
    cuboid(cheek,3.541,-.039,4.825,5.799,.149,4.921,m.stone)
    cuboid(cheek,0.,-.096,6.503,6.443,.213,6.773,m.chalk)
    cuboid(cheek,0.,-.15,6.738,6.51,.217,6.873,m.stone)
    extend(g,cheek,place(12.405,-2.091,0.,-pi/2))
    # Tie the intervening corner pier and roof into the stair.
    cuboid(g,11.81,-4.422,.008,12.491,-2.098,6.565,m.brick[1])
    blocks(g,m,11.796,12.481,.36,6.527,-4.512)
    cuboid(g,11.749,-4.524,.013,12.481,-2.098,.373,m.granite)
    cuboid(g,12.236,-8.668,6.516,20.987,-1.949,6.791,m.chalk)
    cuboid(g,12.198,-8.724,6.767,21.042,-8.576,6.881,m.stone)
    for x,y in ((7.351,-.387),(11.863,-4.61)):
        g.rod((x,y,.092),(x,y,6.581),.049,m.ivory,12)
        for z in (.292,2.263,4.264,6.197):
            g.rod((x,y,z),(x,y,z+.037),.067,m.zinc,12)
            g.box(x+.033,y+.071,z+.018,.085,.151,.026,m.zinc)
    # A recessed black guard rail on the inside of the turn.
    for y in (-4.513,-5.653,-6.767,-7.903):
        g.box(11.66,y,.611,.063,.061,1.151,m.iron)
    for j in range(21):
        g.box(11.658,-4.596-.161*j,.657,.022,.033,.906,m.iron)
    for z in (.196,.939,1.124):
        g.box(11.66,-6.218,z,.043,3.443,.049,m.iron)
    # White-framed second-storey window runs and brick piers.
    for i in range(4):
        cx=-5.68+i*3.784
        g.box(cx,.04,6.648,3.842,.197,3.297,m.brick[2])
        g.box(cx,-.073,6.67,3.401,.12,2.752,m.ivory)
        g.box(cx,-.15,6.674,3.292,.052,2.631,m.dark)
        for z in (5.44,7.244,7.956):
            g.box(cx,-.183,z,3.336,.069,.057,m.ivory)
        for j in range(1,4):
            g.box(cx-1.672+j*.836,-.189,6.664,.057,.078,2.642,m.ivory)
    # The adjoining wing is shown only as far as the windows seen past the shrubs.
    for i in range(2):
        x=-10.473-4.342*i
        g.box(x,.039,4.121,4.54,.27,8.215,m.brick[1])
        for z in (2.328,6.657):
            g.box(x,-.125,z,3.912,.155,2.686,m.ivory)
            g.box(x,-.218,z,3.757,.041,2.53,m.dark)
            for j in range(4):
                g.box(x-1.145+j*.764,-.265,z,.046,.074,2.576,m.ivory)
            g.box(x,-.252,z+.682,3.836,.062,.057,m.ivory)
            g.box(x,-.203,z-1.358,3.995,.394,.082,m.stone)
    blocks(g,m,-8.392,-7.543,4.731,8.217,-.127)
    cuboid(g,-8.392,-.123,.047,-7.958,.214,4.758,m.brick[1])
    g.box(-4.664,.132,8.351,24.697,1.16,.292,m.chalk)
    g.box(-4.664,-.389,8.535,24.728,.176,.087,m.stone)
    return g


def inside(m):
    """Only the first glimpse into the occupied space, no signage text."""
    g=Shape()
    for i,x in enumerate((-3.314,2.354)):
        for j in range(2):
            y=1.791+j*2.326
            g.box(x,y,1.323,2.473,.747,.077,m.plank)
            for s in (-1,1):
                g.box(x,y+s*.712,.979,2.473,.299,.059,m.plank)
                for t in (-1,1):
                    g.box(x+t*.904,y+s*.284,.932,.072,.081,.734,m.zinc)
                    g.box(x+t*.904,y+s*.694,.78,.072,.069,.416,m.zinc)
    # Bench frames and the narrow band along the far end of the visible floor.
    for x in (-3.314,2.354):
        for y in (1.791,4.117):
            for sign in (-1,1):
                g.box(x+.904*sign,y,.745,.064,1.383,.051,m.zinc)
    g.box(.001,5.637,.682,14.938,.033,.22,m.granite)
    # One red drape visible just behind the first open door.
    g.box(-1.425,.934,1.276,1.342,.613,.045,m.red)
    for x in (-1.972,-.878):
        for y in (.724,1.161):
            g.box(x,y,.917,.053,.049,.698,m.zinc)
    for j in range(33):
        g.box(-2.09+j*.041,.634+.016*sin(j*1.422),.93,.044,.036,.699,
              m.red if j%3 else m.vermilion)
    # Upright notice and unlettered colour blocks.
    g.box(.003,-.199,2.043,.538,.118,1.192,m.ivory)
    for j in range(5):
        g.box(-.013,-.264,2.431-j*.166,.356,.015,.039,m.green if not j else m.blue)
    g.box(-6.291,-.153,2.183,.861,.062,.524,m.blue)
    # Waste bin in the dark recess, visible in both views of the recharge stair.
    g.box(19.918,-6.168,.774,.765,.514,.816,m.felt)
    for i in range(2):
        g.box(19.737+i*.361,-6.437,.681,.318,.055,.546,m.blue if not i else m.iron)
        g.box(19.737+i*.361,-6.429,1.074,.263,.026,.12,m.black)
    return g


def forecourt(m):
    g=Shape()
    def slab(u,U,v,V,n,b):
        cuboid(g,u,v,-.098,U,V,LANE_Z-.004,m.paving)
        du,dv=(U-u)/n,(V-v)/b
        for i in range(n):
            for j in range(b):
                g.box(u+(i+.5)*du,v+(j+.5)*dv,LANE_Z-.023,
                      du-.009,dv-.009,.046,m.slabs[(i*4+2*j)%5])
    slab(-15.213,3.84,-19.326,.067,5,5)
    slab(3.84,11.784,-8.999,.067,2,2)
    # The outside of the return opens onto a paved strip beside the stair.
    slab(11.784,12.378,-8.961,-4.519,1,2)
    # Curved curbs follow the two clipped beds where the footpath widens.
    for a,b,l,r,radius,side in ((-15.066,-6.035,-10.144,-.195,2.162,1),
                             (1.17,3.788,-11.56,-3.95,.967,-1)):
        cx=(b if side>0 else a)-side*radius
        cy=l+radius
        angle=-pi/2 if side>0 else pi
        arc=[(cx+radius*cos(angle+j*pi/32),cy+radius*sin(angle+j*pi/32))
             for j in range(17)]
        ends=[(b,r),(a,r),(a,l)] if side>0 else [(b,l),(b,r),(a,r)]
        section(g,arc+ends,.016,.122,m.leaves[0])
        radial(g,cx,cy,angle,angle+pi/2,radius-.056,radius+.056,.019,.153,m.edge)
        for u,v in zip([arc[-1]]+ends,ends+[arc[0]]):
            beam(g,(*u,.096),(*v,.096),.112,.112,m.edge)
    cuboid(g,3.793,-8.88,.015,7.491,-3.969,.123,m.leaves[0])
    for y in (-8.903,-3.961):
        g.box(5.627,y,.096,3.698,.112,.114,m.edge)
    g.box(7.471,-6.428,.096,.109,4.969,.114,m.edge)
    return g


def garden_tree(g,m,x,y,height,seed):
    """Low fork, splayed stems and overlapping sprays, outside the sight line to the gates."""
    rng=Random(seed)
    fork=Vector((x+.073,y+.014,height*.337))
    g.rod((x,y,.087),fork,.119,m.slat,10,.091)
    g.rod((x,y,.104),(x+.014,y,.323),.158,m.slat,10,.118)
    for i in range(9):
        ang=2.4*i
        r=height*(.232-i*.019)
        tip=Vector((x+cos(ang)*r,y+sin(ang)*r,height*(.556+.041*i)))
        knee=fork.lerp(tip,.441)+Vector((0.,0.,.078 if i>3 else -.081))
        g.rod(fork,knee,.056,m.slat,8,.039)
        g.rod(knee,tip,.041,m.slat,7,.017)
        for j in range(3):
            a=ang+j*2.1
            c=tip+Vector((.343*cos(a),.304*sin(a),.184*j))
            g.rod(tip,c,.021,m.slat,7,.01)
            scale=height*rng.uniform(.084,.144)
            ball(g,*c,scale,scale*.86,scale*.841,
                 rng.choice(m.leaves[:3] if i>3 else m.leaves[:2]),9,5)
            for k in range(22):
                t=rng.uniform(-.631,.991)
                d=2.4*k
                h=(1-t*t)**.5
                v=Vector((cos(d)*h,sin(d)*h,t))
                loc=c+v*scale*.897
                e=Vector((-sin(d),cos(d),.12))*scale*.217
                f=v*scale*.294
                n=f.cross(e).normalized()*scale*.103
                g.solid([tuple(w) for w in (loc-e,loc+f,loc+e,loc-f,loc+n,loc-n)],
                        [(l,(l+1)%4,4) for l in range(4)]+[((l+1)%4,l,5) for l in range(4)],
                        rng.choice(m.leaves[:4 if t>0 else 2]))


def shrubs(m):
    g=Shape()
    garden_tree(g,m,-9.429,-4.645,5.472,957)
    garden_tree(g,m,3.274,-6.174,4.387,612)
    rng=Random(7812)
    for i,(x,y,r) in enumerate(((-6.98,-4.4,.96),(-7.68,-6.58,1.132),
               (-8.734,-8.373,1.144),(-10.28,-6.634,1.321),(-12.46,-3.844,1.4),
               (-12.29,-7.958,1.26),(-14.128,-9.126,.954),(2.63,-10.164,1.184),
               (2.313,-7.757,1.012),(4.781,-6.849,1.042),(6.041,-5.09,1.117))):
        z=.143+.534*r
        ball(g,x,y,z,.971*r,.913*r,.653*r,m.leaves[0],14,8)
        # Compact clipped crowns, with small folded leaf clusters on the lit side.
        for j in range(189):
            h=rng.uniform(-.52,1.)
            t=2.4*j
            width=rng.uniform(.039,.109)*r
            stem=Vector((x+.925*r*cos(t)*(1-h*h)**.5,
                         y+.883*r*sin(t)*(1-h*h)**.5,z+.643*h*r))
            axis=Vector((cos(t),sin(t),h+.37)).normalized()*width
            normal=Vector((-sin(t),cos(t),.061))*width*.55
            face=Vector((0,0,.039*r))
            # Two tapered lobes, each one closed at the crease.
            for sign in (-1,1):
                mid=stem+axis*.69+normal*.42*sign
                a=axis*.811+normal*sign*.694
                b=Vector((-a.y,a.x,.009)).normalized()*width*.45
                vs=[mid-a,mid-b,mid+a,mid+b,mid+face,mid-face*.48]
                g.solid([tuple(v)for v in vs],[(k,(k+1)%4,4) for k in range(4)]+
                        [((k+1)%4,k,5)for k in range(4)],rng.choice(m.leaves[:4] if h>0 else m.leaves[:2]))
    return g


def install(st,m,full):
    def add(label,shape,shared=False):
        st.add('东门栏杆' if shared else '直阶门厅',label,
               transform(shape,place(*ORIGIN)),local=not shared)
    add('直阶挑台栏杆',parapet(m),True)
    add('挑台南端风机',condensers(m),True)
    add('直阶与苏铁',trial_steps(m))
    add('两组玻璃门',frames(m))
    add('转角窗与挑台',shell(m))
    add('用餐区近景',inside(m))
    add('直阶前路面',forecourt(m))
    add('入口球形绿篱',shrubs(m))
    if full:
        st.add('东门横条','直阶玻璃横条',stripes(m),master=True)
