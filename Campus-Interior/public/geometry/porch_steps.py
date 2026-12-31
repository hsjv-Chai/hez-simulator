# SPDX-License-Identifier: GPL-3.0-or-later
"""Door-local survey frames. +Y goes inside. The two axes are unrelated."""
from math import ceil
from kit import Shape
from survey_parts import cuboid, beam, colour

# Measured ratios from paired views. Absolute sizes inherit the old door study.
RED = dict(tag='J10·红屏·', left=-3.375, right=3.375, far=-3.280,
           depth=.325, base=.119, high=.854, wing=1.19, side=-1.747)
WOOD = dict(tag='J10·木门·', left=-.770, right=1.120, far=-2.642,
            depth=.323, base=.060, high=.840, wing=.626, side=-1.218)
RAMP = ((-10.76,.004),(-6.54,.421),(-5.29,.421),(-1.13,.840),(-.095,.840))
AXES = (-1.922,-.797)

def paint(key, rgb, rough=.68, metal=0., grain=0., glow=0.):
    """One felt or stone finish. Noise is in metres, independent of atlas scale."""
    mat = colour('J10·'+key,rgb,rough,metal,glow=glow)
    if not grain or mat.get('J10_grain'):
        return mat
    mat['J10_grain'] = grain
    nt = mat.node_tree
    bs = next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    def node(kind,x,y):
        p=nt.nodes.new('ShaderNode'+kind)
        p.location=(x,y)
        return p
    tc=node('TexCoord',-970,60)
    tex=node('TexNoise',-765,60)
    tex.inputs['Scale'].default_value=grain
    tex.inputs['Detail'].default_value=3.
    ramp=node('ValToRGB',-500,80)
    for e,f,p in zip(ramp.color_ramp.elements,(.43,1.36),(.289,.718)):
        e.color=(*[min(1.,k*f) for k in rgb],1.)
        e.position=p
    bump=node('Bump',-262,-144)
    bump.inputs['Strength'].default_value=.24
    bump.inputs['Distance'].default_value=.0014
    nt.links.new(tc.outputs['Object'],tex.inputs['Vector'])
    nt.links.new(tex.outputs['Fac'],ramp.inputs['Fac'])
    nt.links.new(tex.outputs['Fac'],bump.inputs['Height'])
    nt.links.new(ramp.outputs['Color'],bs.inputs['Base Color'])
    nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    return mat


class Finishes:
    def __init__(self):
        self.tread = paint('灰白细麻面',(.505,.444,.359),.58,grain=153.)
        self.nose = paint('磨圆边',(.535,.484,.397),.5,grain=83.)
        self.cut = paint('板缝',(.116,.107,.084))
        self.wash = paint('暖砂岩',(.468,.411,.344),grain=56.)
        self.ashlar = [paint('方石'+str(i),(.42*f,.399*f,.343*f),grain=87.)
                       for i,f in enumerate((.95,1.,.91,1.08,1.055))]
        self.frieze = paint('浅檐',(.592,.566,.49))
        self.iron = paint('乌铁',(.036,.039,.043),.48,.43)
        self.rail = paint('铁栏扶手',(.052,.049,.044),.36,.59)
        self.zinc = paint('灰锌',(.235,.227,.216),.41,.39)
        self.ramp = paint('坡面',(.419,.4,.345),grain=106.)
        self.road = paint('沥青',(.079,.082,.084),.87,grain=106.)
        self.line = paint('道牙',(.672,.665,.599),grain=86.)
        self.soil = paint('草地',(.139,.206,.058),grain=32.)
        self.gap = paint('阴角',(.029,.023,.016),.82)


def add(study, group, key, g, note=None):
    return study.add(group,key,g,note=note or study.note)


def _tiles(g,m,x0,x1,y0,y1,top,n,offset=0):
    # One continuous substrate under a few mm of visible joints.
    cuboid(g,x0+.001,y0+.008,top-.048,x1-.001,y1-.0008,top-.004,m.cut)
    step=(x1-x0)/n
    for k in range(n):
        x=x0+k*step
        cuboid(g,x+.0019,y0,top-.042,x+step-.0019,y1-.0016,top,
               m.nose if (k+offset)%9==0 else m.tread)
        if offset>=0:
            g.rod((x+.0017,y0,top-.022),(x+step-.0017,y0,top-.022),.0195,m.nose,12)


def _cheek(study,m,p,side):
    wide=p is RED
    x0,x1=(p['left']-p['wing'],p['left']) if side<0 else (p['right'],p['right']+p['wing'])
    y0=p['far']+p['depth']+.009
    y1=p['side'] if wide else -.098
    z=p['high']+.192 if wide else p['high']+.138
    u=p['base']
    g=Shape()
    cuboid(g,x0+.011,y0+.005,u-.008,x1-.011,y1-.002,z-.093,m.cut)
    for i in range(2):
        z0=u+i*(z-u-.125)*.5
        z1=u+(i+1)*(z-u-.125)*.5
        cuboid(g,x0+.005,y0,z0+.003,x1-.005,y1,z1-.002,m.ashlar[(i+1)%5])
    cuboid(g,x0+.002,y0-.012,z-.125,x1-.002,y1,z,m.tread)
    g.rod((x0+.002,y0-.012,z-.018),(x1-.002,y0-.012,z-.018),.017,m.nose,12)
    label='左' if side<0 else '右'
    add(study,'石作',label+('花台' if wide else '侧台'),g)
    if wide:
        from porch_garden import ledge
        g=ledge(x0+.01,x1-.01,y0+.016,y1-.057,z,side)
        add(study,'盆花',label+'台盆花与长叶',g,'两侧台上可见矮盆花与居后高叶。品种、色相与盆数按两张照片的可见部分概括。')


def stairs(study,m,p):
    wide=p is RED
    L,R,y,dy,H,u=[p[k] for k in ('left','right','far','depth','high','base')]
    n=11 if wide else 3
    g=Shape()
    a=L-p['wing']-.027 if wide else L
    b=R+p['wing']+.027
    # Low apron is distinct from the five regular risers, wider than the first.
    cuboid(g,a,y-(dy if wide else .227),-.023,b,-.095,u,m.tread)
    front=y
    for j in range(5):
        top=u+(j+1)*(H-u)/5.
        prev=top-(H-u)/5.
        l=L-(.868 if wide and not j else 0)
        r=R+((.866 if wide else .288) if not j else 0)
        end=(y+(j+1)*dy+.029 if j<4 else -.095)
        cuboid(g,l,front+.029,u,r,end,top-.036,m.wash)
        count=n+((4 if wide else 1) if not j else 0)
        for k in range(1,count):
            x=l+(r-l)*k/count
            cuboid(g,x-.0018,front+.026,prev+.001,x+.0018,front+.031,top-.039,m.cut)
        _tiles(g,m,l,r,front,end-.029 if j<4 else end,top,count,j)
        if j<4:
            # Keep the bedding continuous even where the next stone joint crosses the nose.
            cuboid(g,L+.002,end-.042,top-.039,R-.002,end+.002,top-.006,m.cut)
        front=y+(j+1)*dy
    ob=add(study,'石作','步行·五级石阶与下沿',g,
           '五道踢面，最下一级向花台前伸出。下缘有一层薄石板。参照门窗估计高差和进深。')
    ob['HZ2_踢面']=5
    ob['HZ2_平台高']=H
    if wide:
        _cheek(study,m,p,-1)
    _cheek(study,m,p,1)


def ramp(study,m):
    """Two sloping runs and two flat landings. Outer ends have square capped posts."""
    left,right=AXES
    g=Shape()
    guard=Shape()
    for (y,z),(Y,Z) in zip(RAMP,RAMP[1:]):
        # Sweep along positive X. Edges in YZ wind counterclockwise.
        yz=((y,-.072),(Y,-.072),(Y,Z),(y,z))
        g.shell([(left-.044,t,h)for t,h in yz],[(right+.027,t,h)for t,h in yz],m.ramp)
        at_turn=y==RAMP[-2][0]
        if at_turn:
            # Cover the narrow seam under the stone on the right, recessed 3 mm.
            cuboid(g,right-.034,y+.001,Z-.026,right+.05,Y-.001,Z-.003,m.cut)
        for x in AXES:
            if x==right and at_turn:
                continue  # Open and flush across the entire turn to the door.
            beam(g,(x,y,z+.014),(x,Y,Z+.014),.068,.044,m.zinc,across=(1,0,0))
    # Jamb-to-step join matches only the top landing.
    add(study,'坡道','步行·两段缓坡与中平台',g)
    posts=[]
    for i,((y,z),(Y,Z)) in enumerate(zip(RAMP,RAMP[1:])):
        t0=0.
        t1=.979 if i==len(RAMP)-2 else 1.
        bays=max(1,round((Y-y)/1.04))
        for j in range(bays):
            k=t0+(t1-t0)*j/bays
            posts.append((y+k*(Y-y),z+k*(Z-z)))
    posts.append((-.217,.84))
    for hand,x in enumerate(AXES):
        # Leave a full opening on the right at the upper landing.
        own=posts if not hand else posts[:-1]
        for index,(y,z) in enumerate(own):
            guard.box(x,y,z+.04,.092,.094,.093,m.iron)
            short=.018 if index==0 else 0.
            guard.box(x,y,z+.568-short/2,.062,.065,1.061-short,m.iron)
            guard.box(x,y,z+1.086-short,.075,.078,.031,m.rail)
        for i,((y,z),(Y,Z)) in enumerate(zip(own,own[1:])):
            for h,w in ((.142,.026),(.916,.033),(1.047,.054)):
                beam(guard,(x,y,z+h),(x,Y,Z+h),w,w*.86,
                     m.rail if h>1 else m.iron,across=(1,0,0))
            count=ceil((Y-y)/.11)
            for j in range(1,count):
                t=j/count
                a=y+t*(Y-y)
                b=z+t*(Z-z)
                guard.box(x,a,b+.525,.017,.017,.777,m.iron)
                if j%2:
                    guard.box(x,a,b+.98,.019,.021,.111,m.iron)
    add(study,'坡道','黑色双栏与方柱',guard,
        '黑色栏杆在中平台处转平。靠门一侧留开口，通向阶顶。栏距、坡长与坡率为局部估计。')
