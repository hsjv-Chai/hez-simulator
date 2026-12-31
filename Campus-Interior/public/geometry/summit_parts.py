# SPDX-License-Identifier: GPL-3.0-or-later
"""Metre-space fittings for the glass lookout. Private footage is never read."""
from math import sin, cos, pi, tau, sqrt, atan2
from mathutils import Vector
from kit import Shape
from survey_parts import beam, ball, colour, cuboid, grain, require, section

KEY = 'J5·塔内·'
F4, BASE, TOP = 12.573, 16.574, 20.592
NX, NY = 3.055, 3.08
STONE = (7, 12, 7)
RISE = (BASE-F4)/sum(STONE)
MID1, MID2 = F4+STONE[0]*RISE, BASE-STONE[2]*RISE
# Facing the square = -Y. The open flight ascends toward +X.
X0, X1, NS = -1.937, 1.756, 17
GO, UP = (X1-X0)/NS, (TOP-BASE)/(NS+1)
SOUTH, NORTH = 1.355, 2.198
Y0 = (SOUTH+NORTH)*.5
# Guard stand-off from both stringers. Opening is narrower than the top room.
W, E, S, N = -.639, X1+.018, 1.192, 2.334
UPRIGHT = (0,0,1)
NOTE = '二中之巅。四层梯下休息区、沿窗转两次的石梯、单跑黑钢梯、上口白网和四面留言窗。'
EST = '楼层标高沿用原版。钢踏板 17 块，另有楼口收边。石梯分段、步宽、门洞、管线和网绳为估建。'

def _finish(mat, scale, bump, contrast, stretch=(1.,1.,1.)):
    # Separate slow wear from the fine surface. The coordinates are metres,
    # independent of bounding box and unaffected by changes to the world origin.
    grain(mat,scale,bump,contrast,stretch)
    t=mat.node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    col=bs.inputs['Base Color'].links[0].from_socket
    tc=next(n for n in t.nodes if n.type=='TEX_COORD')
    noise=t.nodes.new('ShaderNodeTexNoise')
    noise.location=(-600,500)
    noise.inputs['Scale'].default_value=3.72
    noise.inputs['Detail'].default_value=5.
    noise.inputs['Roughness'].default_value=.69
    t.links.new(tc.outputs['Object'],noise.inputs['Vector'])
    mult=t.nodes.new('ShaderNodeMixRGB')
    mult.location=(50,550)
    mult.blend_type='MULTIPLY'
    mult.inputs[0].default_value=contrast*.72
    t.links.new(col,mult.inputs[1])
    t.links.new(noise.outputs[0],mult.inputs[2])
    t.links.new(mult.outputs[0],bs.inputs['Base Color'])
    return mat

def palette():
    specs={
        'plaster':((.806,.779,.743),.72),'lime':((.884,.865,.842),.63),
        'base':((.226,.237,.244),.7),'putty':((.449,.441,.418),.54),
        'soffit':((.624,.574,.514),.71),'return':((.699,.653,.593),.67),
        'joint':((.083,.068,.045),.598),'bed':((.144,.103,.077),.62),
        'porcelain':((.846,.833,.79),.14),'plinth':((.018,.018,.023),.32),
        'ash':((.082,.073,.073),.38),'inlay':((.061,.061,.062),.25),
        'alum':((.421,.41,.388),.35,.54),'edge':((.125,.124,.116),.38,.55),
        'seal':((.012,.013,.012),.63),'cap':((.518,.536,.54),.22,.84),
        'topcoat':((.81,.772,.697),.39,.1),'post':((.077,.082,.088),.48,.61),
        'step':((.5,.39,.295),.41),'granite':((.553,.461,.347),.28),
        'ivory':((.732,.53,.306),.29),'worn':((.531,.444,.361),.39),
        'tile':((.517,.432,.298),.43),'light':((.587,.501,.38),.41),
        'wax':((.741,.485,.277),.16),'wax2':((.741,.507,.328),.17),
        'wood':((.088,.022,.014),.249,.055),'gilt':((.317,.179,.101),.33,.29),
        'ridge':((.248,.084,.033),.237),'paint':((.042,.019,.013),.29),
        'lower':((.010,.016,.021),.366,.397),'iron':((.013,.017,.021),.31,.55),
        'rod':((.017,.019,.024),.396,.53),'weld':((.067,.061,.056),.5,.37),
        'nose':((.064,.030,.028),.495,.29),'ridgewear':((.162,.093,.078),.328,.61),
        'steel':((.096,.056,.043),.476,.41),'oxide':((.147,.047,.024),.76,.18),
        'check':((.245,.193,.176),.341,.57),'peel':((.335,.31,.296),.28,.67),
        'bridge':((.278,.185,.155),.545,.18),'fold':((.083,.03,.019),.38,.35),
        'old':((.074,.036,.024),.59,.38),'blue':((.007,.057,.104),.32,.395),
        'red':((.531,.014,.026),.299),'rare':((.828,.3,.152),.37),
        'cord':((.747,.71,.621),.81),'twine':((.856,.812,.731),.87),
        'lint':((.653,.601,.505),.72),'black':((.009,.011,.011),.58),
        'glass':((.319,.434,.477),.17,.097,.091),'frost':((.696,.731,.723),.377,.04,.235,.118),
        'sky':((.189,.185,.182),.526,.029,.984,.12),
        'band':((.061,.342,.327),.259,.06,.866),'wave':((.079,.389,.379),.274,.062,.853),
        'jade':((.084,.385,.371),.215,.057,.914),'river':((.082,.244,.243),.26,.046),
        'opal':((.226,.417,.351),.207,.044),'glint':((.316,.622,.622),.245,.19),
        'lamp':((.771,.713,.614),.31,0.,1.,.041),'plastic':((.739,.714,.625),.41),
        'oat':((.885,.828,.72),.55),
        'blush':((.801,.328,.388),.62),
        'mark':((.337,.024,.013),.43),'tag':((.972,.553,.303),.49),
    }
    p={k:colour(KEY+k,*v) for k,v in specs.items()}
    for keys,scale,bump,contrast in (
        ('step granite ivory wax wax2',310.,.00045,.56),
        ('tile light worn',194.,.00069,.561),
        ('steel oxide bridge check nose ridgewear',86.,.00084,.628),
        ('plaster lime soffit return',83.,.00049,.105),
        ('base inlay plinth',231.,.00078,.47),
        ('lower iron rod peel weld old fold post',127.,.00059,.43),
        ('opal river jade band wave sky',19.,.00019,.196),
        ('cord twine lint',380.,.00062,.511),
        ('alum edge topcoat',172.,.00033,.207)):
        for key in keys.split():
            _finish(p[key],scale,bump,contrast)
    for key in ('wood','paint','ridge'):
        _finish(p[key],7.4,.00044,.39,(1.,1.,35.))
        bs=next(n for n in p[key].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Coat Weight'].default_value=.445
        bs.inputs['Coat Roughness'].default_value=.217
    from summit_surface import install
    install(p)
    return p

def pipe(g, points, radius, material, sides=10):
    """Parallel-transported tube with end caps and smooth longitudinal faces."""
    path=list(map(Vector,points))
    rings=[]
    for i,c in enumerate(path):
        axis=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
        if not i:
            u=axis.orthogonal()
        u=(u-axis*axis.dot(u)).normalized()
        v=axis.cross(u)
        require(v.length>.99,'Tube corner')
        rings.extend(tuple(c+radius*(cos(tau*j/sides)*u+sin(tau*j/sides)*v))for j in range(sides))
    fs=[]
    for h in range(0,len(rings)-sides,sides):
        for j in range(sides):
            l,r=h+j,h+(j+1)%sides
            fs.append((l,r,r+sides,l+sides))
    fs.extend((tuple(reversed(range(sides))),tuple(range(len(rings)-sides,len(rings)))))
    g.solid(rings,fs,material,range(len(fs)-2))

def smooth(a,b,c,r=6):
    a,b,c=map(Vector,(a,b,c))
    return [(1-i/r)**2*a+2*i/r*(1-i/r)*b+(i/r)**2*c for i in range(r+1)]

def fastener(g,point,normal,p,r=.011):
    a,u=Vector(point),Vector(normal)
    g.rod(a-u*.001,a+u*.0021,r*1.17,p['edge'],12)
    g.rod(a+u*.0021,a+u*.0058,r,p['cap'],12,r*.87)

def globe(g,anchor,normal,p,r=.182,empty=False,stem=.336):
    # Black pipe with a ninety degree elbow. Normal points into the stair hall.
    a,n,z=Vector(anchor),Vector(normal),Vector(UPRIGHT)
    g.rod(a,a+n*.018,.069,p['alum'] if empty else p['iron'],20)
    if empty:
        g.rod(a+n*.016,a+n*.027,.042,p['edge'],16)
        return
    u=a+n*.082
    end=a+n*stem+z*.208
    bend=min(.112,stem-.092)
    require(bend>.032,'Insufficient space for the elbow')
    pipe(g,[u-z*.111,*smooth(u+z*(.208-bend),u+z*.208,u+n*bend+z*.208),end],
         .032,p['iron'],16)
    g.rod(a,u,.035,p['iron'],16)
    g.rod(end-n*.044,end+n*.036,.041,p['lower'],20,.082)
    centre=end+n*(r*.933)
    ball(g,*centre,r*1.007,r,r*.98,p['lamp'],32,20)
