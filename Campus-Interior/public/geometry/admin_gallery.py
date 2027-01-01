# SPDX-License-Identifier: GPL-3.0-or-later
"""Second meeting room and the connecting corridor of the administrative block.

Both rooms share one editable local scene. First door to second door follows
the same glazed dado, plinth, display brackets and suspended ceiling. The
repeat distance of the displays is the weaker link in the longitudinal fit.
The two rooms are not located in campus coordinates.
"""
from math import atan2, cos, pi, radians, sin, sqrt, tau
from random import Random

from mathutils import Matrix, Vector
from kit import Shape, bpy
from survey_parts import beam, check_views, colour, cuboid, grain, place
from survey_parts import require, transform, tree
import garden_furnishings as craft
import admin_passage as passage

TAG='二室·'
X=Vector((1,0,0))
Y=Vector((0,1,0))
Z=Vector((0,0,1))
W,E,S,H=12.132,17.913,-7.478,3.107
A,B=12.34,13.25
HALL_END=passage.END
BOARDS=(4.831,6.324,7.824,9.326,16.441,17.942,19.451,20.958,27.036,28.513,29.988,31.462)
JAMBS=((12.251,13.34),(18.222,19.311),(23.935,25.024),(29.709,30.798))
LIT=(10.414,16.61,20.29,25.03,29.71,34.13)
PANES=((12.69,14.257),(15.57,17.253))
ROWS=(13.56,16.38)
BAYS=(-1.51,-3.71,-5.906)
CX,CY,R,r=14.981,-4.295,1.6383,.9993
TOP,CREST=.771,.804
SCREEN=(17.085,-1.61,-.896)
HALL='题字廊与对门'
LINING='续廊地砖与吊顶'
THRESHOLD='门套与黑石门槛'
DOOR='门扇与五金'
WALL='围护与分缝'
FLOOR='浅木条地面'
FRAMES='十一幅素装裱'
WINDOW='双窗及上亮'
CEILING='天棚与六组格栅灯'
RING='环形桌面与内圈'
BASE='弧形桌裙与支撑'
POT='桌心垂叶'
TV='移动屏与带轮底架'
AC='窗角立柜机'
CABINET='玻璃陈列柜'
COOLER='小冰箱'
COUNTER='窗下地柜'
AREA='二室预览采光'
NOTE='第二会议室净口西边 X=12.34，朝向与第一室相同。尺寸按门高估算，陈设依现场可见状态，忽略临时物品。'


def _add(st,name,g,origin=None,group='室内围护',note=''):
    ob=st.add(TAG+group,TAG+name,g,origin,note=note)
    if name in (RING,BASE):
        ob.data.set_sharp_from_angle(angle=radians(22))
    return ob


def palette(p):
    from admin_meeting import KEY
    def swatch(k,rgb,rough=.51,metal=0.,tex=None,coat=0.,glow=0.):
        m=colour(KEY+TAG+k,rgb,rough,metal,1.,glow)
        if tex:
            grain(m,*tex)
        if coat:
            craft._finish(m,coat,.16 if k!='屏玻' else .211)
        p[k]=m
    fine=(131,.00017,.185)
    upright=(43,.00031,.226,(1.,1.,.077))
    cross=(43,.00031,.226,(.062,1.,1.))
    swatch('展板',(.328,.17,.098),.462,.091,fine)
    swatch('板侧',(.129,.065,.042),.442,.121)
    swatch('照片底',(.054,.079,.073),.461,.031,fine)
    swatch('红字',(.087,.019,.013),.484,.067,upright,.222)
    swatch('象牙墙',(.759,.736,.698),.756,tex=fine)
    swatch('深缝',(.024,.021,.023),.491)
    swatch('门板',(.451,.199,.066),.333,tex=upright,coat=.293)
    swatch('门横框',(.398,.176,.062),.415,tex=cross,coat=.24)
    swatch('绒褐',(.174,.106,.091),.766,tex=(197,.00043,.401,(1.,1.,.277)))
    swatch('窗台',(.044,.044,.036),.236,tex=(155,.00027,.326),coat=.354)
    swatch('格栅',(.398,.431,.416),.216,.772)
    swatch('灯管',(.66,.688,.677),.217,glow=.119)
    for i,k in enumerate((.846,.921,.967,1.,1.074,1.139)):
        swatch('浅木'+str(i),(.399*k,.254*k,.148*k),.403,
               tex=(76,.00028,.149,(.063,1.,.573)),coat=.202)
    swatch('红木立纹',(.091,.017,.012),.317,tex=upright,coat=.39)
    swatch('红木横纹',(.116,.021,.014),.296,tex=cross,coat=.417)
    swatch('红木框',(.118,.022,.018),.307,tex=upright,coat=.322)
    swatch('红木边',(.081,.012,.009),.292,tex=upright,coat=.386)
    swatch('红木裙',(.049,.009,.008),.34,tex=upright,coat=.269)
    for i,k in enumerate((.946,1.,1.085)):
        swatch('漆面'+str(i),(.154*k,.026*k,.022*k),.203,
               tex=(49,.00028,.176,(.078,1.,.786)),coat=.431)
    swatch('屏玻',(.004,.005,.007),.142,.057,coat=.331)
    swatch('支架',(.013,.014,.015),.363,.23,fine)
    swatch('铬条',(.524,.533,.544),.216,.612)
    swatch('装裱纸',(.653,.592,.527),.835,tex=fine)
    swatch('画心',(.49,.492,.459),.74,tex=fine)
    swatch('金漆',(.486,.262,.087),.261,.574)
    swatch('叶脉浅',(.476,.514,.184),.472)
    # The real lower panes reflect green from the trees, while the upper
    # transoms are washed by sky light. Use only that observed colour and
    # brightness transition, without projecting a photograph or inventing
    # an exterior campus view for this unlocated study.
    m=p['窗光']=p['天光'].copy()
    m.name=KEY+TAG+'窗光'
    nt=m.node_tree
    gain=next(n for n in nt.nodes if n.type=='MATH' and n.operation=='MULTIPLY_ADD'
              and abs(n.inputs[1].default_value-4.19)<.001)
    gain.inputs[1].default_value=32.
    coord=nt.nodes.new('ShaderNodeTexCoord')
    coord.location=(-931,493)
    separate=nt.nodes.new('ShaderNodeSeparateXYZ')
    separate.location=(-689,432)
    nt.links.new(coord.outputs['Generated'],separate.inputs[0])
    ramp=nt.nodes.new('ShaderNodeValToRGB')
    ramp.location=(-439,479)
    stops=ramp.color_ramp.elements
    stops[0].color=(.051,.072,.035,1.)
    stops[1].color=(.554,.594,.643,1.)
    for t,c in ((.246,(.069,.089,.048)),(.432,(.104,.125,.079)),(.628,(.173,.195,.174))):
        stops.new(t).color=(*c,1.)
    nt.links.new(separate.outputs['Z'],ramp.inputs[0])
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    nt.links.new(ramp.outputs['Color'],bs.inputs['Emission Color'])
    nt.links.new(ramp.outputs['Color'],bs.inputs['Base Color'])


def board(g,p,x):
    # Two adjacent volumes. From the gallery, camera-right points to -X.
    # Preserve the green edges and copper-coloured information field.
    # No portraits, names or biographical information.
    y,z=.328,1.838
    g.box(x,y-.009,z,.916,.035,.462,p['板侧'])
    g.box(x-.19,y+.011,z,.546,.045,.462,p['展板'])
    g.box(x+.273,y+.011,z,.377,.045,.462,p['青牌'])
    g.box(x+.275,y+.035,z,.372,.0032,.46,p['照片底'])
    g.rod((x+.043,y+.032,z+.188),(x+.043,y+.039,z+.188),.009,p['金漆'],10)


def _panel_switch(g,p,x,y,z,sign):
    g.box(x,y+sign*.005,z,.087,.012,.087,p['象牙'])
    g.box(x,y+sign*.012,z,.074,.003,.072,p['釉白'])
    g.box(x,y+sign*.015,z,.039,.008,.045,p['象牙'])
    g.box(x,y+sign*.019,z+.009,.016,.0014,.0027,p['空调灰'])


def corridor(st,p,first):
    a,edge,d=first.RUN,first.EDGE,first.DEPTH
    b=HALL_END
    g=Shape()
    # The wall of the first room already backs the first 4.78 m here.
    j=a
    for k,l in ((A-.103,B+.103),*passage.ENTRIES,(b,b)):
        first._wainscot(g,p,j,k,d,1)
        cuboid(g,j,d-.001,1.39,k,d+.012,2.757,p['白墙'])
        j=l
    # At the opposite doorways observations support the lined openings
    # but not the contents or extent of those rooms.
    j=a
    for k,l in JAMBS:
        cuboid(g,j,edge,-.012,k,edge+.152,2.757,p['白墙'])
        first._wainscot(g,p,j,k,edge,-1)
        cuboid(g,k,edge,2.174,l,edge+.152,2.757,p['白墙'])
        for x,sign in ((k,1),(l,-1)):
            g.box(x+sign*.048,edge+.094,1.089,.096,.269,2.178,p['门板'])
            g.box(x+sign*.093,edge+.032,1.037,.033,.125,2.074,p['门楣'])
            g.box(x+sign*.05,edge-.045,1.089,.097,.017,2.178,p['门板'])
        g.box((k+l)*.5,edge+.094,2.126,l-k-.192,.269,.104,p['门横框'])
        g.box((k+l)*.5,edge-.047,2.126,l-k-.197,.018,.104,p['门横框'])
        g.box((k+l)*.5,edge+.093,-.026,l-k-.192,.271,.052,p['墨带'])
        g.box((k+l)*.5,edge-.046,2.137,.171,.015,.061,p['青牌'])
        j=l
    cuboid(g,j,edge,-.012,b,edge+.152,2.757,p['白墙'])
    first._wainscot(g,p,j,b,edge,-1)
    _panel_switch(g,p,15.272,d+.012,1.46,1)
    _add(st,HALL,g,group='续廊',note='沿原墙裙续铺，左手门洞止于门套。远端接玻璃门。')
    g=Shape()
    cuboid(g,a,d,-.073,b,edge,-.008,p['墙缝'])
    for j in range(11,int(b/.633)+1):
        l=max(a,.014+j*.633)
        u=min(b,.014+(j+1)*.633)
        for y,v,key in ((d,.483,'墨带'),(.483,1.124,'走廊砖'),
                        (1.124,1.765,'走廊砖'),(1.765,edge,'墨带')):
            g.box((l+u)*.5,(y+v)*.5,-.004,u-l-.0018,v-y-.0018,.008,p[key])
    cuboid(g,a,d,2.764,b,edge,2.891,p['机壳'])
    n=round((b-a)/.618)
    for i in range(3):
        h=(edge-d)/3
        for j in range(n):
            w=(b-a)/n
            g.box(a+(j+.5)*w,d+(i+.5)*h,2.761,w-.00076,h-.00076,.008,p['白墙'])
    for x in LIT:
        g.box(x,1.123,2.747,.595,.514,.023,p['灯轨'])
        g.box(x,1.123,2.731,.575,.492,.014,p['灯板'])
    for x in (9.299,26.298):
        g.rod((x,1.123,2.742),(x,1.123,2.758),.091,p['机壳'],18)
        g.rod((x,1.123,2.738),(x,1.123,2.744),.066,p['空调灰'],18)
    # Two views of the short hanging cylinder locate the black tip
    # 0.24 m below the ceiling, separately from the round flush discs.
    x,y=18.336,1.079
    for z0,z1,r0,r1,material in (
            (2.744,2.758,.041,.041,'空调灰'),(2.729,2.745,.014,.014,'灯轨'),
            (2.634,2.731,.008,.008,'灯轨'),(2.621,2.642,.036,.031,'空调灰'),
            (2.531,2.623,.035,.036,'灯轨'),(2.524,2.535,.039,.038,'机壳'),
            (2.515,2.526,.032,.033,'支架')):
        g.rod((x,y,z0),(x,y,z1),r0,p[material],16,r1)
    cable=[(x-.009,y+dy,z) for dy,z in ((.026,2.751),(.044,2.723),(.033,2.693),
                                         (.042,2.663),(.026,2.631))]
    for a,b in zip(cable,cable[1:]):
        g.rod(a,b,.0023,p['铁脚'],8)
    _add(st,LINING,g,group='续廊')
    g=Shape()
    for x in BOARDS[2:]:
        board(g,p,x)
    _add(st,'续廊分区展板',g,group='续廊',note='按紧邻门洞的两段画面估计节距，铜板及照片仅留底色。')


# Small hand-drawn profiles of the public architectural lettering. The two
# characters in a pair are staggered on the wall with the English lines set
# to their lower left. The coordinates below are in reading order, y down.
RELIEF={
    '为':(
        ((16,12),(26,15),(33,21),(34,28),(31,34),(26,33),(23,22)),
        ((6,40),(70,30),(77,24),(93,31),(87,37),(83,71),(78,83),(70,90),
         (58,94),(54,87),(43,82),(43,79),(60,81),(65,79),(71,71),(77,36),(11,46)),
        ((42,3),(56,6),(60,10),(55,14),(53,28),(47,48),(39,62),(27,77),
         (15,88),(5,94),(3,91),(18,75),(26,63),(34,48),(39,32),(42,13)),
        ((47,50),(57,53),(63,59),(65,67),(61,72),(57,71),(54,63))),
    '公':(
        ((25,9),(41,14),(45,18),(40,20),(31,32),(18,46),(5,55),(3,53),(14,38),(21,22)),
        ((52,6),(66,6),(66,10),(69,18),(76,29),(87,37),(99,42),(98,44),
         (91,47),(86,53),(77,49),(69,42),(62,30),(54,10)),
        ((39,39),(56,46),(56,49),(51,51),(32,75),(67,73),(59,59),(62,57),
         (75,63),(84,72),(88,82),(86,90),(81,93),(76,92),(71,80),(47,84),
         (26,89),(19,93),(15,90),(12,78),(20,74),(30,61))),
    '努':(
        ((2,20),(32,15),(35,8),(45,13),(48,16),(44,19),(36,31),(29,39),
         (18,45),(5,48),(4,46),(17,40),(27,32),(34,20),(5,24)),
        ((21,1),(32,4),(29,8),(18,28),(32,31),(40,35),(43,41),(41,44),(37,43),
         (29,37),(16,32),(9,31),(8,28),(14,22)),
        ((51,11),(78,8),(83,5),(93,12),(88,16),(78,29),(68,38),
         (50,46),(42,48),(42,45),(56,37),(69,26),(78,13),(54,17)),
        ((53,19),(57,17),(63,24),(74,30),(86,35),(98,37),(98,39),(91,45),
         (89,48),(78,44),(66,35),(59,27)),
        ((12,59),(70,54),(76,50),(88,56),(83,60),(78,79),(74,88),(68,94),
         (59,97),(54,91),(44,86),(45,84),(61,85),(66,81),(72,59),(15,64)),
        ((43,42),(55,46),(51,50),(46,67),(40,77),(29,87),(16,94),(4,97),(3,95),
         (16,88),(29,75),(36,63))),
    '力':(
        ((6,35),(72,27),(79,21),(94,30),(88,35),(83,64),(78,82),(71,90),(59,95),
         (53,88),(40,81),(41,78),(61,81),(65,77),(70,66),(76,33),(10,41)),
        ((40,2),(57,7),(52,12),(48,36),(43,54),(34,70),(20,84),(4,94),(2,91),
         (16,77),(26,63),(33,45),(38,20)))}

# Centre lines in a compact 6 x 10 grid. Pipes separate strokes.
ALPHA={
 'A':'0,10 2.7,0 3.5,0 6,10|1,7 5,7','B':'0,0 0,10 4,10 6,9 6,6.5 4,5 0,5|0,0 4,0 5.5,1.5 5.5,4 4,5',
 'C':'6,1.5 4.5,0 1.6,0 0,2 0,8 1.5,10 4.5,10 6,8.5',
 'D':'0,0 0,10 3.5,10 5.5,8.5 6,6 6,3 5,1 3.5,0 0,0','E':'6,0 0,0 0,10 6,10|0,4.8 5,4.8',
 'F':'6,0 0,0 0,10|0,4.8 5,4.8','G':'6,2 4.5,0 2,0 0,2 0,8 2,10 4.5,10 6,9 6,5.5 3.4,5.5',
 'H':'0,0 0,10|6,0 6,10|0,4.8 6,4.8','I':'3,0 3,10','K':'0,0 0,10|6,0 0,6|2.5,4 6,10',
 'L':'0,0 0,10 6,10','M':'0,10 0,0 3,6 6,0 6,10','N':'0,10 0,0 6,10 6,0',
 'O':'2,0 4,0 6,2 6,8 4,10 2,10 0,8 0,2 2,0',
 'P':'0,10 0,0 4.5,0 6,1.5 6,4 4.5,5.5 0,5.5','R':'0,10 0,0 4.5,0 6,1.5 6,4 4.5,5.5 0,5.5|3.5,5.5 6,10',
 'S':'6,1.8 4.5,0 1.6,0 0,1.7 0,3 1.5,4.5 4.6,5.5 6,7 6,8.5 4.5,10 1.5,10 0,8.5',
 'T':'0,0 6,0|3,0 3,10','U':'0,0 0,8 2,10 4,10 6,8 6,0','V':'0,0 2.9,10 3.4,10 6,0',
 'Y':'0,0 3,5 6,0|3,5 3,10','2':'0,1.7 1.6,0 4.5,0 6,1.7 6,3 0,10 6,10',
 '1':'1,2 3.5,0 3.5,10|1,10 6,10','一':'0,5 6,5',
 '第':'1,0 0,2|1,1 2.9,1|1.8,1 2.2,2|4.3,0 3.45,2|4,1 6,1|5,1 5.4,2|.3,3 5.4,3 5.4,5 .7,5 .4,7 5.8,7 5.6,9 5,9|3,3 3,10|3,7 1.7,8.7 0,9.6',
 '二':'.7,2 5.3,2|0,8 6,8','会':'0,4 1.6,2.5 3,0 4.4,2.5 6,4|1.25,4 4.75,4|0,6 6,6|2.5,6 .7,9.4 5,9|4,7.3 5.6,10',
 '议':'1,0 1.7,1.5|0,3 1.4,3 1.4,9 2.4,7.75|3.4,.1 4.1,1.5|2.6,2.2 3.1,5 4.6,8.4 6,10|5.7,1.6 5.3,5 4.4,7.5 2.6,10',
 '室':'2.7,0 3.3,1.2|0,3 0,1.5 6,1.5 6,3|.8,3 5.2,3|2.6,3 .9,5.5 5,5.2|4.3,4 5.5,6|3,5.5 3,9.6|.6,7.5 5.4,7.5|0,10 6,10'}


def _text(g,s,x,y,z,width,h,m,depth,alphabet=ALPHA):
    step=width/len(s)
    wide=any(ord(c)>128 for c in s)
    r=h*(.032 if wide else .059)
    for i,c in enumerate(s):
        if c==' ':
            continue
        xc=x-(i+.5-len(s)*.5)*step
        for k,line in enumerate(alphabet[c].split('|')):
            pts=[]
            for pair in line.split():
                a,b=map(float,pair.split(','))
                pts.append((xc-(a-3)*step*(.122 if wide else .110),z+(.5-b*.1)*h))
            for j,((x0,z0),(x1,z1)) in enumerate(zip(pts,pts[1:])):
                dx,dz=x1-x0,z1-z0
                weight=r/sqrt(dx*dx+dz*dz)
                dx*=weight
                dz*=weight
                q=[(xp+end*.53*dx-side*dz,zp+end*.53*dz+side*dx)
                   for xp,zp,side,end in ((x0,z0,1,-1),(x1,z1,1,1),(x1,z1,-1,1),(x0,z0,-1,-1))]
                g.shell([(a,y-.0006,b) for a,b in q],[(a,y+depth+.000004*(j+12*k),b) for a,b in q],m)


def room_plate(g,p,n,x,y,z):
    title={1:'第一会议室',2:'第二会议室'}[n]
    _text(g,title,x,y,z+.017,.216,.031,p['釉白'],.0007)
    _text(g,'MEETING ROOM '+str(n),x,y,z-.024,.194,.013,p['釉白'],.0007)


def lettering(st,p):
    for name,x,low,up,top,bottom in (
            ('为公',3.229,3.565,2.965,'AND HEARTILY','SERVE THE PUBLIC'),
            ('努力',15.181,15.362,14.839,'MAKE GREAT','EFFORTS')):
        g=Shape()
        for c,xc,zt,w,h in ((name[0],x,2.221,.36,.378),(name[1],up,2.001,.419,.454)):
            for i,path in enumerate(RELIEF[c]):
                q=[(xc+w*(.5-u*.01),zt-h*v*.01) for u,v in path]
                if sum(a*d-b*c_ for (a,b),(c_,d) in zip(q,q[1:]+q[:1]))>0:
                    q.reverse()
                g.shell([(a,.303,b) for a,b in q],[(a,.335+.00043*i,b) for a,b in q],p['红字'])
        for words,z in ((top,1.748),(bottom,1.608)):
            width=len(words)*.0409
            _text(g,words,low+.5*width-.251,.304,z,width,.059,p['墨带'],.009)
        _add(st,'木刻'+name,g,group='续廊',note='公共题字及外文为手绘凸字轮廓。')


HINGE=(12.346,.005,0.)
ANGLE=-1.758
WIDTH=.894


def door(st,p,first):
    g=Shape()
    c=(A+B)/2
    d=first.DEPTH
    g.box(c,d/2,-.027,B-A,d,.054,p['墨带'])
    for x,t in ((A,-1),(B,1)):
        g.box(x+t*.0515,d*.5,1.0545,.103,d+.009,2.109,p['门板'])
        g.box(x+t*.049,d+.013,1.108,.118,.031,2.216,p['门板'])
        g.box(x+t*.06,-.017,1.108,.095,.041,2.216,p['门板'])
        for y in (-.039,d+.03):
            g.box(x+t*.096,y,1.106,.012,.009,2.212,p['门横框'])
        g.box(x+t*.002,.177,1.054,.012,.224,2.108,p['门板'])
    g.box(c,d*.5,2.1625,B-A+.211,d+.009,.107,p['门横框'])
    for y in (-.016,d+.013):
        g.box(c,y,2.1625,B-A+.215,.039,.107,p['门横框'])
    g.box(B-.006,.033,1.021,.016,.047,.174,p['铰钢'])
    g.box(B-.014,.026,1.039,.003,.019,.038,p['铁脚'])
    _panel_switch(g,p,13.551,0.,1.417,-1)
    for z in (.251,.875,1.846):
        g.box(A+.001,.023,z,.007,.044,.101,p['金漆'])
        g.rod((HINGE[0],HINGE[1],z-.054),(HINGE[0],HINGE[1],z+.054),.0085,p['古铜'],14)
        for dz in (-.059,.052):
            g.rod((HINGE[0],HINGE[1],z+dz),(HINGE[0],HINGE[1],z+dz+.007),.01,p['金漆'],12)
    _add(st,THRESHOLD,g,group='单扇门')
    g=Shape()
    # The outside top tip triangulates at (12.225, -.879, 2.096).
    # In the closed profile the plaque is on +Y. Leave the exposed edge
    # and door lever on independent plies, clear of the passage wall.
    g.box(WIDTH*.5,.022,1.055,WIDTH,.044,2.082,p['门板'])
    for z in (.251,.875,1.846):
        g.box(.026,.045,z,.056,.004,.101,p['金漆'])
        for dz in (-.037,-.012,.012,.037):
            x=.037 if abs(dz)>.021 else .019
            g.rod((x,.047,z+dz),(x,.049,z+dz),.0046,p['古铜'],9)
    for y,s in ((.044,1),(.0,-1)):
        u=.808
        g.box(u,y+s*.004,1.016,.055,.013,.21,p['哑银'])
        g.box(u,y+s*.011,1.016,.048,.004,.202,p['铰钢'])
        for z in (.922,1.106):
            g.rod((u,y+s*.012,z),(u,y+s*.015,z),.0039,p['哑银'],8)
        for z,r0 in ((.974,.011),(1.026,.017)):
            g.rod((u,y+s*.012,z),(u,y+s*.018,z),r0,p['哑银'],14)
        reach=.081 if s==1 else .045
        g.rod((u,y+s*.014,1.026),(u,y+s*reach,1.026),.014,p['铰钢'],13)
        g.rod((u+.009,y+s*reach,1.026),(u-.124,y+s*reach,1.026),.011,p['哑银'],12)
        g.box(u,y+s*.019,.969,.004,.003,.011,p['深缝'])
    for w,h,r0,d0,mat in ((.286,.103,.009,.049,'古铜'),(.281,.097,.008,.052,'青牌')):
        xy=craft._round(w,h,r0)
        g.shell([(.446+x,.042,1.853-z) for x,z in xy],
                [(.446+x,d0,1.853-z) for x,z in xy],p[mat])
    room_plate(g,p,2,.446,.052,1.853)
    _add(st,DOOR,transform(g,place(*HINGE,ANGLE)),HINGE,'单扇门',
         'V24 门楣、门上标牌与外上角配准。向内开约 101°。')


def floor(st,p):
    g=Shape()
    cuboid(g,W,S,-.081,E,0.,-.012,p['墙缝'])
    rng=Random(5513)
    n=72
    pitch=-S/n
    for i in range(n):
        y=S+(i+.5)*pitch
        x=W
        while x<E-.004:
            x1=min(E,x+(rng.uniform(.166,1.11) if x==W else 1.213))
            g.box((x+x1)*.5,y,-.006,x1-x-.00129,pitch-.0011,.012,
                  p['浅木'+str(rng.choice((0,1,2,2,3,3,3,4,4,5)))])
            x=x1
    _add(st,FLOOR,g)


def walls(st,p,first):
    g=Shape()
    # Shared partition: the first conference room already contains the
    # structural thickness. Add only the finish on this side.
    cuboid(g,first.E+.171,S,0.,W,0.,H,p['象牙墙'])
    cuboid(g,E,S,0.,E+.139,0.,H,p['象牙墙'])
    for x,X1,z in ((first.E,A-.103,0.),(A-.103,B+.103,2.216),(B+.103,E+.139,0.)):
        cuboid(g,x,0.,z,X1,first.DEPTH,H,p['象牙墙'])
    j=W
    for a,b in PANES:
        cuboid(g,j,S-.177,0.,a,S,H,p['象牙墙'])
        cuboid(g,a,S-.177,0.,b,S,.904,p['象牙墙'])
        cuboid(g,a,S-.177,3.015,b,S,H,p['象牙墙'])
        j=b
    cuboid(g,j,S-.177,0.,E,S,H,p['象牙墙'])
    for x,t in ((W,1),(E,-1)):
        g.box(x+t*.009,S/2,.064,.018,-S,.128,p['深缝'])
        g.box(x+t*.012,S/2,.13,.022,-S,.006,p['台石'])
        g.box(x+t*.001,S/2,1.123,.003,-S,.009,p['深缝'])
    for j,k,y,t in ((W,A-.108,0.,-1),(B+.108,E,0.,-1),(W,E,S,1)):
        g.box((j+k)*.5,y+t*.009,.064,k-j,.018,.128,p['深缝'])
        if not y:
            g.box((j+k)*.5,-.001,1.123,k-j,.003,.009,p['深缝'])
    for x,t,y in ((W,1,-2.916),(W,1,-4.908),(E,-1,-5.902)):
        g.box(x+t*.007,y,.357,.014,.086,.087,p['象牙'])
        for dz,sy in ((.028,.0),(-.016,-.012),(-.016,.012)):
            g.box(x+t*.015,y+sy,.357+dz,.003,.005,.013,p['空调灰'])
    _add(st,WALL,g,note='西侧沿用第一室东端隔墙。窗间、侧墙和标高由多个室内视角估计。')
    g=Shape()
    for x,side,y,z,w in [(W,1,-2.63-1.105*i,2.065,.709) for i in range(5)]+[
            (E,-1,-1.109-1.144*i,2.086,.726) for i in range(5)]+[(14.975,0,S,1.924,.992)]:
        h=Shape()
        edge=w*.031
        h.box(0.,.013,0.,w,.023,w,p['深边'])
        h.box(0.,.025,0.,w-edge,.005,w-edge,p['装裱纸'])
        h.box(0.,.028,0.,w*.704,.002,w*.478,p['画心'])
        h.box(0.,.032,0.,w-edge,.004,w-edge,p['框玻璃'])
        for t in (-1,1):
            h.box(t*(w-edge)/2,.028,0.,edge,.031,w,p['深缝'])
            h.box(0.,.028,t*(w-edge)/2,w-2*edge,.031,edge,p['深缝'])
            h.box(t*(w*.5-edge),.042,0.,.003,.004,w-2*edge,p['古铜'])
            h.box(0.,.042,t*(w*.5-edge),w-2*edge,.004,.003,p['古铜'])
        first._join(g,transform(h,place(x,y,z,-side*pi/2)))
    _add(st,FRAMES,g,note='仅装裱、卡纸及玻璃。画心为中性色，无图文。')


def windows(st,p,first):
    g=Shape()
    for i,(a,b) in enumerate(PANES):
        x=(a+b)*.5
        cut=2.378 if i==0 else 2.309
        for u in (a+.028,b-.028):
            g.box(u,S-.071,1.959,.056,.122,2.111,p['窗框'])
        for z in (.971 if i else .945,cut,2.559,2.989):
            g.box(x,S-.048,z,b-a-.062,.13,.047,p['窗框'])
        g.box(x,S-.037,(cut+2.559)*.5,b-a-.082,.114,2.526-cut,
              p['象牙'] if i else p['窗框'])
        for u in (a,b):
            g.box(u,S+.013,1.988,.044,.035,2.054,p['门横框'])
        if i:
            for z in (cut+.017,2.557):
                g.box(x,S+.013,z,b-a,.033,.043,p['门横框'])
        for t in (-1,1):
            cy=S-.055+t*.018
            center=x+t*(b-a-.098)*.25
            w=(b-a-.084)*.5
            top=cut-.026
            for u in (center-w*.5+.018,center+w*.5-.018):
                g.box(u,cy,(top+.961)*.5,.039,.031,top-.961,p['窗框'])
            for z in (.982,top-.019):
                g.box(center,cy,z,w,.032,.036,p['窗框'])
            g.box(center,cy-.004,(top+.961)*.5,w-.047,.009,top-.998,p['窗玻璃'])
        g.box(x,S-.058,2.772,b-a-.108,.011,.396,p['窗玻璃'])
        g.box(x,S-.148,1.961,b-a-.018,.019,2.101,p['窗光'])
        if not i:
            g.box(x,S+.038,.916,b-a+.086,.217,.024,p['窗台'])
    g.box((E+W)*.5,S+.291,3.027,E-W-.126,.05,.121,p['门横框'])
    for y in (S+.123,S+.211):
        g.box((E+W)*.5,y,3.056,E-W-.282,.029,.021,p['窗框'])
    _add(st,WINDOW,g,note='西窗浅色横带，东窗上亮与下窗之间为较高实段。窗外保留漫射天光。')
    for i,(a,b) in enumerate(PANES):
        g=Shape()
        side=1 if i else -1
        center=b-.354 if i else a+.055
        bottom=1.029 if i else .753
        first._cloth(g,center,.552,S+.211,3.047,bottom,p['绒褐'],i+.517,side,7)
        first._cloth(g,center-.287*side,.369,S+.123,3.04,1.027 if i else .986,
                     p['窗纱'],.55+2.33*i,side,5)
        for j in range(9):
            u=center-.27+.068*j
            g.box(u,S+.209,3.044,.018,.052,.038,p['古铜'])
        _add(st,('西' if not i else '东')+'侧绒帘与纱帘',g,group='窗边设备')
    g=Shape()
    l,u=15.338,17.236
    c=(l+u)/2
    # Stone with a thin underside and a recessed plinth below the doors.
    g.box(c,S+.278,.051,u-l-.061,.486,.102,p['深边'])
    g.box(c,S+.278,.448,u-l,.51,.745,p['象牙'])
    g.box(c,S+.279,.868,u-l+.021,.55,.093,p['象牙'])
    craft._slab(g,c,S+.3,.929,u-l+.075,.597,.035,.015,p['窗台'],.006)
    g.box(c,S+.599,.921,u-l+.04,.004,.005,p['台石'])
    d=(u-l-.133)*.25
    for j in range(4):
        x=l+.066+(j+.5)*d
        g.box(x,S+.521,.451,d-.005,.027,.72,p['橡木'])
        g.box(x,S+.535,.781,d-.012,.004,.005,p['门楣'])
        q=x+(.5-j%2)*(d-.092)
        g.rod((q,S+.535,.761),(q,S+.558,.761),.01,p['哑银'],9,.014)
    _add(st,COUNTER,g,group='窗边设备')
    g=Shape()
    x,y=17.606,S+.312
    g.box(x,y,.037,.457,.342,.074,p['空调灰'])
    craft._slab(g,x,y,.913,.529,.443,1.744,.041,p['机壳'],.014)
    g.box(x,y+.221,1.564,.433,.007,.329,p['空调灰'])
    for j in range(9):
        g.box(x,y+.223,1.426+.033*j,.409,.021,.03,p['机壳'])
    g.box(x,y+.229,1.252,.078,.009,.105,p['空调灰'])
    g.box(x,y+.233,1.269,.052,.004,.025,p['台石'])
    for j in range(3):
        g.rod((x-.02+.02*j,y+.233,1.237),(x-.02+.02*j,y+.236,1.237),.006,p['象牙'],7)
    for s in (-1,1):
        g.box(x+s*.231,y+.215,.942,.009,.009,1.521,p['哑银'])
        g.box(x+s*.264,y+.067,.432,.004,.181,.685,p['空调灰'])
        for j in range(21):
            g.box(x+s*.266,y+.067,.113+.031*j,.006,.175,.017,p['机壳'])
    _add(st,AC,g,(x,y,0.),'窗边设备')


def ceiling(st,p):
    g=Shape()
    # Three bays of two louvred fittings. The suspended grid in the hall
    # does not carry into either meeting room.
    cuboid(g,W,S,H,E,0.,H+.114,p['白墙'])
    w,d=1.189,.307
    for x in ROWS:
        for y in BAYS:
            g.box(x,y,H-.01,w,d,.017,p['铁脚'])
            for t in (-1,1):
                g.box(x+t*(w-.019)*.5,y,H-.024,.019,d,.046,p['机壳'])
                g.box(x,y+t*(d-.019)*.5,H-.024,w,.019,.046,p['机壳'])
                g.rod((x-.54,y+t*.067,H-.025),(x+.54,y+t*.067,H-.025),.012,p['灯管'],9)
            for i in range(13):
                u=x+(i-6)*.094
                g.box(u,y,H-.037,.007,d-.024,.032,p['格栅'])
            g.box(x,y,H-.035,w-.031,.009,.032,p['格栅'])
    _add(st,CEILING,g,note='按实拍金属格栅与日间关闭状态表现。')


def _at(a,d,z):
    return (CX+d*cos(a),CY+d*sin(a),z)


def _bend(g,pairs,a,b,m,n=36):
    # Clockwise section in the radius/height plane. Join the four quadrants
    # only through the underside; real cut lines remain in the lacquer.
    n0=len(pairs)
    points=[_at(a+(b-a)*i/n,d,h) for i in range(n+1) for d,h in pairs]
    quads=[]
    for i in range(n):
        for j in range(n0):
            u=i*n0+j
            v=i*n0+(j+1)%n0
            quads.append((u,v,v+n0,u+n0))
    sides=set(range(n*n0))
    quads.extend((tuple(reversed(range(n0))),tuple(range(n*n0,(n+1)*n0))))
    g.solid(points,quads,m,sides)


def table(st,p):
    g=Shape()
    bottom=Shape()
    for i in range(4):
        a=radians(55+90*i)
        b=a+pi/2
        eps=.00093
        _bend(g,((r,.715),(r,.769),(r+.007,TOP),(R-.003,TOP),(R-.001,.769),
                 (R,.764),(R,.732),(R-.004,.726),(R-.01,.723),(R-.012,.718),(R-.017,.715)),
              a+eps,b-eps,p['漆面'+str((0,1,2,1)[i])],54)
        _bend(g,((r-.014,.69),(r-.014,.793),(r-.01,.801),(r,CREST),
                 (r+.014,CREST),(r+.022,.801),(r+.061,.779),(r+.069,.771),
                 (r+.068,.766),(r+.011,.766),(r+.011,.69)),
              a+eps,b-eps,p['红木横纹'],54)
        _bend(g,((R-.074,.697),(R-.074,.718),(R-.014,.718),
                 (R-.012,.71),(R-.017,.702),(R-.023,.697)),
              a+eps,b-eps,p['红木边'],54)
        # Outer fascia and recessed structural foot keep the knee recess
        # free. The concealed framing is a simplified construction.
        _bend(bottom,((r+.012,.136),(r+.012,.715),(r+.041,.715),(r+.041,.136)),
              a+.001,b-.001,p['红木立纹'])
        _bend(bottom,((r+.016,.024),(r+.016,.674),(r+.072,.674),(r+.072,.024)),
              a+.001,b-.001,p['红木裙'])
        _bend(bottom,((1.345,.399),(1.345,.715),(1.377,.715),(1.377,.397),
                      (1.374,.391),(1.35,.391)),
              a+.001,b-.001,p['红木裙'])
        _bend(bottom,((1.042,.653),(1.042,.715),(1.345,.715),(1.345,.653)),
              a+.001,b-.001,p['红木边'])
        for j in range(3):
            t=a+(j+.5)*pi/6
            g.rod(_at(t,r+.039,.783),_at(t,r+.042,.791),.009,p['古铜'],12,.0075)
            bottom.rod(_at(t,r+.045,0.),_at(t,r+.045,.037),.019,p['铁脚'],10)
    _add(st,RING,g,(CX,CY,0.),'环桌',
         '按三个视角拟合，名义直径 3.277 / 1.999 米，内圈略高。四处拼接缝与外缘分层。')
    _add(st,BASE,bottom,(CX,CY,0.),'环桌',
         '外侧桌裙、内筒和收进的支脚。被挡住的承重构造简化。')


def _strap(g,p,rng,base,a,d,h,bow,w):
    # Long, mildly twisted, arching leaves filling the well. Model each
    # blade with an upper and a lower side, a V-fold and a slender rib.
    e=Vector((cos(a),sin(a),0.))
    v=Z.cross(e)
    phase=rng.uniform(0.,tau)
    twist=rng.uniform(-1.369,1.369)
    drift=rng.uniform(-.118,.118)
    rows=[]
    for i in range(11):
        t=i*.1
        arc=d*t**1.22
        mid=base+e*arc+v*(drift*t*t)+Z*(t*h+bow*4.*t*(1.-t))
        tangent=(e*max(.0001,1.22*d*t**.22)+v*(2.*drift*t)+Z*(h+4.*bow*(1.-2.*t))).normalized()
        lateral=v-tangent*tangent.dot(v)
        lateral.normalize()
        norm=tangent.cross(lateral)
        phi=twist*t+.232*sin(phase+4*t)
        side=lateral*cos(phi)+norm*sin(phi)
        roll=norm*cos(phi)-lateral*sin(phi)
        half=max(.00042,w*(.64+.363*sin(pi*t)-.634*t**4))
        rows.append((mid-half*side+.206*half*roll,mid,mid+half*side+.197*half*roll))
    m=p[rng.choice(('透叶','透叶','新叶','深叶','阴叶'))]
    craft._skin(g,rows,m,p['背绿'],.00047)
    if rng.random()<.38:
        width=.00072
        for j in range(1,9):
            g.rod(rows[j][1],rows[j+1][1],width,p['叶脉浅'],5,width*.93)
            width*=.93


def planting(st,p):
    rng=Random(24055)
    g=Shape()
    foot=craft._pot(g,p,CX,CY,0.,.314,.467,p['花器'],False)
    for i in range(5):
        a=tau*i/5
        base=foot+Vector((.123*cos(a),.123*sin(a),.043 if i%2 else 0.))
        g.rod(foot,base+Z*.026,.011,p['深叶'],7)
        for j in range(12):
            angle=a+rng.uniform(-1.69,1.69)
            t=(j+.5)/12
            h=.529-.643*t+rng.uniform(-.106,.07)
            _strap(g,p,rng,base,angle,rng.uniform(.216,.347)+.15*t,h,
                   (.128+.273*t)*rng.uniform(.704,1.135),rng.uniform(.008,.016))
    _add(st,POT,g,(CX,CY,0.),'环桌',note='实拍桌心可见下垂的长叶，桌面以下的盆器按遮挡范围简置。')
    for i,(x,y,h) in enumerate(((12.634,-6.864,1.783),(14.77,-7.047,1.478))):
        g=Shape()
        root=craft._pot(g,p,x,y,0.,.198,.345,p['白陶'])
        stems=[]
        for j in range(4):
            a=tau*j/4+.346*i
            pt=root+Vector((.067*cos(a),.067*sin(a),h*.413))
            top=pt+Vector((.027*cos(a),.027*sin(a),h*(.192+.069*(j%2))))
            g.rod(root,pt,.013,p['棕枝'],8,.008)
            g.rod(pt,top,.008,p['棕枝'],7,.004)
            stems.append((pt,top))
        for j in range(81):
            t=j/80
            a=2.39996*j+.21*i
            u,v=stems[j%4]
            stem=root.lerp(u,t*1.94) if t<.51 else u.lerp(v,(t-.51)/.49)
            length=rng.uniform(.062,.107)
            base=stem+Vector((cos(a)*length,sin(a)*length,rng.uniform(.005,.079)))
            g.rod(stem,base,.0038,p['深叶'],6,.0022)
            m=p[rng.choice(('阴叶','透叶','深叶','深叶','新叶'))]
            craft._leaf(g,p,base,a,rng.uniform(.13,.212),rng.uniform(-.147,.029),
                        rng.uniform(.031,.086),rng.uniform(.051,.084),m,
                        rng.uniform(-.917,.917),6,j%4==0)
        _add(st,'窗边阔叶 '+str(i+1),g,(x,y,0.),'窗边设备')


# Three views distinguish nine broad black backs and two narrower chairs
# with an exposed red wood frame. The chairs are movable. Irregular spacing
# on the two sides of the opening is intentional.
SEATS=((68.8,2.165),(27.6,2.156),(-5.4,2.104),(-36.6,2.159),(-71.9,1.992),
       (-107.6,1.994),(-140.8,2.041),(-170.2,1.978),(156.3,2.038),
       (132.8,2.089),(107.5,2.109))


def places():
    for j,(a,d) in enumerate(SEATS):
        wood=j in (8,9)
        label=('木框席' if wood else '皮扶手席')+' %02d'%(j+1)
        t=radians(a)
        yield label,*_at(t,d,0.)[:2],t-pi/2,wood


def _timber_chair(g,p):
    for t in (-1,1):
        x=t*.237
        for j in (-1,1):
            y=.216*j
            beam(g,(x,y,0.),(x,.188*j,.405),.038,.038,p['红木框'],X)
            craft._foot_cut(g,4,.009)
            g.box(x,y,.006,.038,.041,.012,p['铁脚'])
        beam(g,(x,.179,.362),(x,.267,.936),.046,.047,p['红木框'],X)
        g.box(x,0.,.354,.039,.42,.087,p['红木框'])
        g.box(x,0.,.186,.027,.407,.029,p['红木边'])
        g.rod((x,.187,.43),(x,.211,.611),.014,p['红木框'],9)
    for y in (-.19,.188):
        g.box(0.,y,.363,.469,.04,.075,p['红木框'])
    craft._slab(g,0.,-.022,.408,.508,.457,.056,.044,p['浅布'],.016)
    craft._slab(g,0.,-.022,.388,.511,.456,.014,.043,p['椅边'],.003)
    for z in (.537,.904):
        y=.208+(z-.537)*.145
        path=[(x,y+.019*(1.-(x/.256)**2),z) for x in (-.256,-.137,0.,.137,.256)]
        craft._moulding(g,path,.058,.052,.011,p['红木框'],Z)
    h=Shape()
    craft._slab(h,0.,0.,0.,.443,.361,.038,.027,p['椅背'],.01)
    craft._slab(h,0.,0.,.016,.431,.337,.044,.026,p['椅面'],.017)
    from admin_meeting import _join
    _join(g,transform(h,Matrix.Translation((0.,.251,.725))@Matrix.Rotation(1.43,4,'X')))


def seating(st,p,first):
    black=Shape()
    first._seat(black,p,False)
    # The backs in this room extend a little above the earlier low type.
    black.verts=[(x,y,z+.031*max(0.,(z-.662)/.291)) for x,y,z in black.verts]
    wood=Shape()
    _timber_chair(wood,p)
    for name,x,y,a,timber in places():
        g=Shape()
        first._join(g,wood if timber else black)
        _add(st,name,transform(g,place(x,y,0.,a)),(x,y,0.),'环桌座椅',
             '按背顶与扶手位置估算。移动枢轴设在座面中线下方。')


def _trophy(g,p,x,y,z):
    craft._slab(g,x,y,z+.017,.121,.103,.034,.008,p['深边'])
    g.rod((x,y,z+.034),(x,y,z+.103),.022,p['金漆'],11,.012)
    rings=[[(x+r0*cos(i*tau/16),y+r0*sin(i*tau/16),z+h) for i in range(16)]
           for r0,h in ((.017,.084),(.043,.102),(.061,.153),(.064,.182),
                        (.059,.182),(.053,.157),(.031,.113))]
    craft._loft(g,rings,p['金漆'])
    for s in (-1,1):
        path=[(x+s*d,y,z+h) for d,h in ((.059,.164),(.083,.181),(.091,.162),
                                         (.083,.134),(.037,.101))]
        for a,b in zip(path,path[1:]):
            g.rod(a,b,.004,p['金漆'],7)


def _books(g,p,first,amount,x,y,z,h,w,angle,colour):
    for i in range(amount):
        q=Shape()
        height=h*(.974+.022*(i%3))
        q.box(0.,0.,height*.5,w-.004,.143,height-.004,p['装裱纸'])
        q.box(0.,-.073,height*.5,w-.001,.006,height,p[colour])
        for t in (-1,1):
            q.box(t*(w*.5-.0017),0.,height*.5,.0018,.147,height,p[colour])
        first._join(g,transform(q,Matrix.Translation((x+i*w,y,z+.002))@Matrix.Rotation(angle,4,'Y')))


def display(st,p,first):
    x0,x1=14.657,17.762
    x=(x0+x1)*.5
    y=-.197
    g=Shape()
    g.box(x,-.039,1.011,x1-x0,.027,1.964,p['红木立纹'])
    g.box(x,y,.031,x1-x0-.058,.292,.062,p['红木边'])
    g.box(x,y,.073,x1-x0,.321,.031,p['红木横纹'])
    g.box(x,y,1.997,x1-x0,.321,.034,p['红木横纹'])
    craft._slab(g,x,y-.011,2.026,x1-x0+.028,.356,.028,.009,p['红木横纹'])
    pitch=(x1-x0)/6
    shelf=(.803,1.192,1.585)
    for j in (0,1,3,5,6):
        u=x0+pitch*j
        g.box(u,y,1.022,.027,.324,1.969,p['红木立纹'])
    for z in shelf:
        g.box(x,y+.003,z,4*pitch,.302,.026,p['红木横纹'])
    for j in range(6):
        u=x0+(j+.5)*pitch
        t=1 if j%2 else -1
        if j in (0,5):
            g.box(u,-.36,1.031,pitch-.009,.027,1.946,p['红木立纹'])
            g.box(u-t*.191,-.382,1.023,.012,.019,.116,p['深边'])
        else:
            g.box(u,-.359,.434,pitch-.011,.027,.733,p['红木立纹'])
            g.box(u+t*.105,-.385,.74,.116,.024,.011,p['深边'])
            for s in (-1,1):
                g.box(u+s*(pitch-.065)*.5,-.359,1.398,.055,.027,1.178,p['红木立纹'])
            for z in (.837,1.959):
                g.box(u,-.359,z,pitch-.104,.027,.056,p['红木横纹'])
            g.box(u,-.362,1.399,pitch-.114,.007,1.079,p['框玻璃'])
            g.box(u+t*.221,-.382,1.328,.012,.017,.136,p['深边'])
        lockz=.496 if j not in (0,5) else .922
        g.rod((u-t*.191,-.373,lockz),(u-t*.191,-.381,lockz),.009,p['古铜'],10)
    _trophy(g,p,x0+pitch*1.668,-.211,1.599)
    _books(g,p,first,9,x0+2.179*pitch,-.208,1.206,.267,.038,-.19,'象牙')
    _books(g,p,first,12,x0+2.078*pitch,-.219,.817,.221,.024,.167,'衬纸')
    # Neutral plaques on stands. Leave portraits, certificates and all
    # personal information off the shelves, including behind the screen.
    for j,z,tone in ((1,.817,'装裱纸'),(2,1.599,'台石'),(3,1.599,'金漆'),
                     (3,.817,'哑银'),(4,.817,'金漆')):
        u=x0+(j+.5)*pitch
        g.box(u,-.18,z+.014,.231,.126,.028,p['红木边'])
        g.box(u,-.188,z+.129,.197,.035,.212,p['深边'])
        g.box(u,-.208,z+.129,.156,.014,.16,p[tone])
    _add(st,CABINET,g,(x,y,0.),'陈设',note='高柜可见区按玻璃格、搁板、书脊及无字陈列物表现，电视后方按相同分格收尾。')
    g=Shape()
    x,y=14.316,-.241
    for u in (-.201,.201):
        for v in (-.156,.156):
            g.rod((x+u,y+v,0.),(x+u,y+v,.039),.019,p['空调灰'],9)
    craft._slab(g,x,y+.022,.459,.49,.372,.846,.021,p['机壳'],.017)
    g.box(x,y-.166,.441,.476,.012,.793,p['空调灰'])
    craft._slab(g,x,y-.187,.444,.488,.052,.809,.014,p['象牙'],.006)
    g.box(x,y-.216,.816,.277,.009,.032,p['空调灰'])
    g.box(x,y-.223,.812,.249,.008,.023,p['机壳'])
    g.box(x+.177,y-.216,.724,.067,.004,.095,p['釉白'])
    _add(st,COOLER,g,(x,y,0.),'陈设')


def television(st,p):
    g=Shape()
    width,height=2.153,1.168
    z=1.377
    g.box(0.,.035,z,width,.072,height,p['支架'])
    g.box(0.,-.004,z+.009,width-.063,.012,height-.078,p['屏玻'])
    for t in (-1,1):
        g.box(t*(width*.5-.017),-.006,z,.034,.022,height-.004,p['幕框'])
        g.box(0.,-.006,z+t*(height*.5-.015),width-.051,.029,.028,p['幕框'])
    g.box(0.,-.017,z-height*.5+.043,width-.076,.019,.033,p['铬条'])
    g.box(0.,-.027,z-height*.5+.042,.095,.004,.036,p['幕框'])
    g.rod((.021,-.029,.836),(.021,-.032,.836),.0037,p['红字'],8)
    g.box(0.,.078,1.492,.974,.042,.537,p['幕框'])
    g.box(0.,.118,1.353,.912,.046,.338,p['支架'])
    craft._slab(g,0.,-.061,.527,1.026,.298,.019,.036,p['支架'],.005)
    craft._slab(g,0.,.029,.128,1.296,.601,.054,.047,p['支架'],.012)
    g.box(0.,.133,.489,.806,.029,.05,p['支架'])
    for t in (-1,1):
        u=.432*t
        g.box(u,.13,.841,.052,.066,1.406,p['支架'])
        beam(g,(u,-.164,.149),(u,-.062,.529),.038,.038,p['铬条'],X)
        beam(g,(u,.251,.149),(u,.146,.658),.042,.048,p['支架'],X)
        g.box(u,-.055,.484,.041,.244,.042,p['支架'])
        for s in (-1,1):
            a,b=.543*t,.038+.224*s
            g.rod((a,b,.067),(a,b,.106),.016,p['铰钢'],11)
            g.box(a,b,.064,.065,.031,.029,p['支架'])
            for dx in (-.021,.021):
                g.rod((a+dx-.007,b,.036),(a+dx+.007,b,.036),.036,p['墨带'],16)
                g.rod((a+dx-.009,b,.036),(a+dx+.009,b,.036),.012,p['铰钢'],12)
    for u,v in ((-.74,-.376),(.783,-.372)):
        points=[(u,.049,.949),(u,.056,.722),(v,.135,.403),(v,.125,.147)]
        for a,b in zip(points,points[1:]):
            g.rod(a,b,.003,p['墨带'],6)
    x,y,a=SCREEN
    _add(st,TV,transform(g,place(x,y,0.,a)),(x,y,0.),'陈设',
         '按顶角与前轮交会。真实玻璃反射，屏幕关闭。轮组和支撑为同一可移动物件。')


# World camera centres, aim, optical roll, focal length (36 mm sensor)
# and reference timestamps. Marker 171 is an additional navigation view.
VIEWS=(
    ('沿廊望两室',151,(.1477,1.2021,1.602),(3.6964,1.013,1.3908),.00256,20.832,'V23',4.2075),
    ('为公与展板',161,(2.2187,1.3849,1.6267),(4.2551,-1.5091,2.0162),.02807,21.5921,'V24',.125),
    ('廊中至二室',171,(10.687,1.336,1.568),(13.792,.136,1.404),0.,23.4,'',0.),
    ('二室门口',181,(12.7323,.9047,1.6556),(12.6127,-2.6511,1.7813),-.03031,20.9418,'V24',18.5167),
    ('二室门把及地面',191,(12.6988,.8766,1.4938),(12.5498,-2.5147,.4212),-.0362,20.9418,'V24',20.0167),
    ('二室门扇与窗',201,(12.7586,.3764,1.6303),(12.551,-3.177,1.565),-.00404,20.9418,'V24',22.1833),
    ('二室木框椅',211,(13.0399,-.546,1.653),(14.1185,-3.9359,1.517),-.012,20.9418,'V24',24.6833),
    ('二室环桌',221,(13.0585,-.6891,1.6543),(14.6185,-3.8856,1.5028),-.0132,20.9418,'V24',25.0167),
    ('二室沿墙回看',231,(13.3104,-.9637,1.6527),(16.4783,-2.5779,1.4724),-.01575,20.9418,'V24',26.0167),
    ('二室移动屏',241,(13.1347,-1.141,1.6399),(16.6142,-.4818,1.2764),-.02339,20.9418,'V24',27.1833),
    ('二室柜边',251,(13.053,-1.3117,1.4522),(15.9815,-.1003,-.1696),.01592,20.9418,'V24',28.85),
    ('努力与廊灯',261,(13.7585,.9546,1.569),(17.2815,1.4516,1.6906),-.03773,20.9824,'V25',1.625))


def lighting(st):
    for i,(pt,w,h,tilt,watts) in enumerate((
            ((13.431,S+.323,1.947),1.389,1.783,pi*.5,77.),
            ((16.39,S+.323,1.947),1.556,1.736,pi*.5,69.),
            ((14.936,-3.692,3.007),5.065,5.687,0.,16.),
            ((9.798,1.124,2.66),5.035,1.212,0.,78.),
            ((14.181,1.124,2.66),3.838,1.212,0.,49.),
            ((17.808,1.124,2.66),3.188,1.212,0.,45.))):
        name=st.key+TAG+'柔光 '+str(i+1)
        data=bpy.data.lights.new(name,'AREA')
        data.shape='RECTANGLE'
        data.size,data.size_y=w,h
        data.energy=watts
        data.color=(.879,.944,1.) if i!=2 else (1.,.982,.959)
        data.specular_factor=.245
        ob=bpy.data.objects.new(name,data)
        ob.location=pt
        ob.rotation_euler.x=tilt
        ob.visible_glossy=i<2
        ob['HZ2_依据']='室内日间预览补光，可整体关闭。光照强度为估计。'
        st.group(AREA).objects.link(ob)


def install(st,p):
    import admin_meeting as first
    corridor(st,p,first)
    lettering(st,p)
    floor(st,p)
    walls(st,p,first)
    door(st,p,first)
    windows(st,p,first)
    ceiling(st,p)
    table(st,p)
    planting(st,p)
    seating(st,p,first)
    display(st,p,first)
    television(st,p)
    lighting(st)
    passage.install(st,p,first)
    st.s['HZ2_第二室入口']=(A,0.,0.)
    st.s['HZ2_第二室说明']=NOTE
    for name,f,eye,target,roll,lens,clip,t in VIEWS:
        cam=st.view(name,f,eye,target,lens)
        cam.matrix_world=cam.matrix_world@Matrix.Rotation(roll,4,'Z')
        cam['HZ2_画幅']='16:9'
        if clip:
            cam['HZ2_片段']=clip
            cam['HZ2_参考秒']=t


def verify(sc,bvh):
    import admin_meeting as first
    check_views(sc,first.KEY,[v[1] for v in VIEWS])
    def obj(k):
        return sc.objects[first.KEY+TAG+k]
    def probe(*names):
        return tree([obj(k) for k in names],first.FRAME)
    area=[o for o in sc.objects if o.name.startswith(first.KEY+TAG+'柔光 ')]
    require(len(area)==6 and all(o.type=='LIGHT' and o.data.type=='AREA' for o in area),'Window lighting')
    return dict(views=len(VIEWS),preview_area=len(area),extension=passage.verify(sc,bvh,first),
                **_route(sc,bvh,first,probe),
                **_chairs(probe,bvh,first),**_fixtures(sc,first,probe,obj),
                **_fit(sc,obj))


def _route(sc,bvh,first,probe):
    port=Vector(sc['HZ2_第二室入口'])
    require((port-Vector((A,0.,0.))).length<.0001,'Second door datum')
    def sweep(a,b,w):
        axis=Vector(b)-Vector(a)
        side=Z.cross(axis).normalized()
        n=int(axis.length/.057)+1
        for i in range(n+1):
            for j in range(-5,6):
                seed=Vector(a)+axis*(i/n)+side*(w*j/10)
                floor=first._hit(bvh,seed,-Z,.037,'Passage floor')
                require(abs(floor.z)<.014,'Step in passage')
                obstacle=bvh.ray_cast(seed,Z,2.012)[0]
                require(obstacle is None,'Passage obstruction '+str((tuple(seed),obstacle)))
        return 11*(n+1)
    # Begin at the long table, out through its open leaf, right along
    # the hall then turn through the second door to the window-side seats.
    count=sweep((.399,-1.33,.019),(.399,1.131,.019),.607)
    count+=sweep((.383,1.124,.019),(HALL_END-.167,1.124,.019),1.063)
    count+=sweep((12.83,1.2,.019),(12.83,-1.847,.019),.729)
    count+=sweep((12.442,-1.567,.019),(15.835,-1.567,.019),.573)
    count+=sweep((12.439,-1.461,.019),(12.439,-6.303,.019),.514)
    door=probe(THRESHOLD)
    a=first._hit(door,(12.835,.144,1.57),-X,.573,'Second hinge jamb')
    b=first._hit(door,(12.835,.144,1.57),X,.471,'Second latch jamb')
    head=first._hit(door,(12.835,.144,1.971),Z,.159,'Door head')
    require(abs(b.x-a.x-.902)<.001 and abs(head.z-2.109)<.001,'Second clear opening')
    return dict(walk_probes=count,second_width=round(b.x-a.x,3),second_height=round(head.z,3))


def _chairs(probe,bvh,first):
    ground=probe(FLOOR)
    fixed=probe(WALL,THRESHOLD,DOOR,TV,CABINET,COOLER,AC,COUNTER,
                '窗边阔叶 1','窗边阔叶 2',BASE,RING)
    prior=[]
    feet=pads=backs=wooden=knees=0
    for name,x,y,a,wood in places():
        chair=probe(name)
        require(not fixed.overlap(chair) and all(not other.overlap(chair) for other in prior),
                'Chair intersection '+name)
        prior.append(chair)
        wooden+=int(wood)
        basis=place(x,y,0.,a)
        for u in (-.127,0.,.127):
            seed=basis@Vector((u,-.073,.615))
            surface=first._hit(chair,seed,-Z,.284,name+' seat')
            require(abs(surface.z-(.436 if wood else .432))<.003,'Wrong seat height '+name)
            require(bvh.ray_cast(surface+Z*.026,Z,1.011)[0] is None,'Blocked seat '+name)
            pads+=1
            for v in (-.306,-.401,-.489):
                pt=basis@Vector((u,v,.066))
                require(bvh.ray_cast(pt,Z,.537)[0] is None,'Knee space '+name)
                knees+=1
        for s in (-1,1):
            for t in (-1,1):
                pt=basis@Vector((s*(.237 if wood else .2735),t*(.216 if wood else .226),-.02))
                toe=first._hit(chair,pt,Z,.039,name+' foot')
                floor=first._hit(ground,pt+Z*.053,-Z,.053,'Ground under '+name)
                require(abs(toe.z)<.001 and -.001<toe.z-floor.z<.014,'Floating chair '+name)
                feet+=1
        for u in (-.266,-.123,0.,.123,.266):
            for j in range(6):
                pt=basis@Vector((u,.359+j*.052,.019))
                first._hit(ground,pt,-Z,.041,name+' pullback ground')
                require(bvh.ray_cast(pt,Z,1.296)[0] is None,'Pullback '+str((name,u,j)))
                backs+=1
    require((len(prior),wooden,feet)==(11,2,44),'Second room seating')
    return dict(chairs=len(prior),wooden=wooden,feet=feet,occupied=pads,knees=knees,pullback=backs)


def _fixtures(sc,first,probe,obj):
    door=probe(DOOR)
    frame=probe(WALL)
    require(not frame.overlap(door),'Hinged leaf hits side wall')
    # Assert that the raised room identifiers have not been lost on
    # either door, including after the second leaf is rotated.
    one=first._hit(first._probe(sc,first.CLOSED),(1.2032,.102,1.933),-Y,.056,'Room one label')
    hinge=place(*HINGE,ANGLE)
    two=first._hit(door,hinge@Vector((.4892,.089,1.8793)),hinge.to_3x3()@(-Y),.056,'Room two label')
    require(abs(one.y-.0697)<.0001 and abs((hinge.inverted()@two).y-.0527)<.0001,
            'Raised room identifiers')
    tip=first._hit(door,(12.22,-.873,2.156),-Z,.08,'Leaf tip')
    require(abs(tip.z-2.096)<.001,'Leaf height')
    glass=probe(WINDOW)
    for a,b in PANES:
        for z in (1.653,2.746):
            seed=(a+.337,S+.271,z)
            require(frame.ray_cast(seed,-Y,.441)[0] is None,'Window blocked')
            hit=first._hit(glass,seed,-Y,.396,'Second glazing')
            require(.022<S-hit.y<.094,'Glazing setback')
    ceil=probe(CEILING)
    for x in ROWS:
        for y in BAYS:
            grille=first._hit(ceil,(x,y,H-.154),Z,.173,'Ceiling row')
            require(abs(grille.z-H+.053)<.001,'Missing louvre')
    separate=(TV,COOLER,CABINET,AC,COUNTER,'东侧绒帘与纱帘','西侧绒帘与纱帘',
              '窗边阔叶 1','窗边阔叶 2',DOOR,FRAMES)
    prior=[frame]
    for k in separate:
        part=probe(k)
        require(not any(o.overlap(part) for o in prior),'Furniture overlap '+k)
        prior.append(part)
    skirt=probe(BASE)
    ring=probe(RING)
    require(not ring.overlap(probe(POT)),'Plant intersects table')
    for j in range(36):
        angle=tau*j/36
        edge=first._hit(ring,_at(angle,R+.023,.746),Vector((-cos(angle),-sin(angle),0.)),.06,'Outer edge')
        require(abs(sqrt((edge.x-CX)**2+(edge.y-CY)**2)-R)<.0005,'Outer radius')
        for d,z in ((1.271,TOP),(r+.009,CREST)):
            plane=first._hit(ring,_at(angle,d,.926),-Z,.196,'Table plane')
            require(abs(plane.z-z)<.001,'Table level')
        panel=first._hit(skirt,_at(angle,1.354,.181),Z,.435,'Apron')
        require(abs(panel.z-.391)<.001,'Apron lower edge')
    lights=probe(LINING)
    for x in LIT:
        level=first._hit(lights,(x,1.123,2.461),Z,.303,'Gallery light')
        require(abs(level.z-2.724)<.001,'Gallery light height')
    tip=first._hit(lights,(18.336,1.079,2.373),Z,.25,'Suspended cylinder')
    require(abs(tip.z-2.515)<.001,'Suspended cylinder lower edge')
    for x in BOARDS:
        panels=first._probe(sc,'低位面板与两组展示板') if x<first.RUN else probe('续廊分区展板')
        for t in (-.172,.28):
            face=first._hit(panels,(x+t,.553,1.878),-Y,.265,'Exhibit')
            require(abs(face.y-(.3615 if t<0 else .3646))<.001,'Exhibit depth')
    return dict(windows=2,ceiling_lights=6,ring_probes=144,display_pairs_all=len(BOARDS),
                preview_furniture=len(separate),gallery_lights=len(LIT),door_labels=2,hanging_tip=round(tip.z,3))


# Saved mesh reprojection on three views of the outer and inner rim.
# In the final view the first sample uses the red edge at (39,394);
# the dark line seven pixels above it belongs to the chair behind.
PIXELS={221:(1536,
 [(347,625),(419,579),(545,548),(623,537),(731,530),(864,533),(996,550),(1059,568),(1118,612),(1093,651),(1010,680),(862,706),(710,714),(580,705),(433,686),(365,661)],
 [(510,598),(536,575),(638,550),(805,542),(917,555),(960,582),(932,609),(772,637),(643,636),(565,622)]),
 211:(1066,[(143,448),(174,417),(308,383),(390,373),(506,370),(619,384),(668,403),(677,422),(632,453),(545,474),(346,493),(241,485),(177,469)],
 [(269,418),(285,406),(357,385),(467,379),(560,390),(575,407),(538,425),(390,443),(316,440)]),
 201:(1066,[(39,394),(134,380),(268,375),(374,378),(421,398),(400,418),(352,435),(234,454),(157,465),(38,471)],
 [(18,421),(44,402),(147,386),(263,382),(326,390),(335,405),(298,416),(174,433),(49,431)])}

def _fit(sc,obj):
    ob=obj(RING)
    points=[ob.matrix_world@v.co for v in ob.data.vertices]
    contours=[]
    for radius,z in ((R-.003,TOP),(r,CREST)):
        ring=[pt for pt in points if abs(pt.z-z)<.0001
              and abs(sqrt((pt.x-CX)**2+(pt.y-CY)**2)-radius)<.0002]
        require(len(ring)==220,'Incomplete rim outline')
        contours.append(sorted(ring,key=lambda v:atan2(v.y-CY,v.x-CX)))
    errors=[]
    for frame,(width,outer,inner) in PIXELS.items():
        cam=next(m.camera for m in sc.timeline_markers if m.frame==frame)
        inv=cam.matrix_world.inverted()
        f=cam.data.lens*1536/cam.data.sensor_width
        def project(pt):
            x,y,z=inv@pt
            require(z<0.,'Ring behind camera')
            w=f*(1.-.00504*(x*x+y*y)/(z*z))
            return Vector((768.-x*w/z,432.+y*w/z))
        for contour,samples in zip(contours,(outer,inner)):
            uv=[project(pt) for pt in contour]
            path=[(a,b-a) for a,b in zip(uv,uv[1:]+uv[:1])]
            for pt in samples:
                p=Vector(pt)*(1536./width)
                best=1e9
                for a,u in path:
                    t=max(0.,min(1.,u.dot(p-a)/u.length_squared))
                    best=min(best,(p-a-u*t).length_squared)
                errors.append(sqrt(best))
    rms=sqrt(sum(x*x for x in errors)/len(errors))
    require(len(errors)==67 and max(errors)<9. and rms<3.5,'Ring reproduction')
    return dict(ring_samples=len(errors),ring_max_px=round(max(errors),2),ring_rms_px=round(rms,2))
