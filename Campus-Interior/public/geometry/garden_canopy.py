# SPDX-License-Identifier: GPL-3.0-or-later
"""Fourth-floor garden. The north wall and the left jamb are the local datum.

The continuous walk from the fourth-floor doors establishes the storey.
Architectural dimensions are a fit to the old lintel, not a surveyed roof cut.
"""
from math import pi, tau, cos, sin
from random import Random

from mathutils import Vector, Matrix
from kit import Shape, activate, scene, bpy
from survey_parts import Study, colour, grain, cuboid, beam, tree, check_views, require
import garden_furnishings as furniture

KEY='J6·花园·'
FRAME=Matrix.Identity(4)
NOTE=('行政楼四楼西南角小花园。以原门洞西边线、门楣高度估算隔断、六段卷帘、'
      '檐下斜墙、木地板和两组桌椅。桌椅可移动，柱后、门内及檐外收边为估计，暂不裁整校屋顶。')
VIEWS=(
    ('西北仰看',1,(1.909,-2.373,1.309),(.256,-.251,2.845),21.3),
    ('门口回廊',11,(-1.912,-2.728,1.385),(.142,-.099,1.945),18.3),
    ('木柱卷帘',21,(1.417,-.984,2.209),(.718,-.114,3.225),31.),
    ('采光顶接头',31,(-.269,-2.441,2.31),(-.787,-1.72,3.691),33.),
    ('门内朝外',41,(-.697,1.201,1.425),(.568,-1.369,2.277),15.6),
    ('玻璃顶局部',51,(4.479,-6.378,5.832),(-.035,-.435,1.775),28.))
# Common horizontal focal length 749 px at 1280 x 720. The final column
# is roll in radians about the viewing direction, not about world Z.
FIELD=(
    ('从入口看餐桌',61,(.9836,-1.3133,1.6525),(4.2101,-2.583,1.1757),.0222),
    ('从书架回望木椅',71,(3.5055,-1.0778,1.6005),(.0624,-1.1542,.9766),.0065),
    ('六跨采光顶',81,(5.3458,-3.6976,1.9212),(2.3412,-2.1404,2.8142),.0479),
    ('隔断和餐桌',91,(1.447,-2.7323,1.7155),(4.6287,-1.3905,1.1443),-.0407),
    ('门洞与书架',101,(4.4973,-1.1114,1.6108),(1.0572,-1.2643,.9846),.0032),
    ('木椅和茶几',111,(2.2107,-1.1915,1.5887),(-1.2094,-1.1242,.8482),.0059),
    ('端墙裂叶',121,(5.5163,-1.0977,1.6275),(7.7008,-2.4658,.6688),.0111),
    ('包柱与弧背单椅',131,(-1.0781,-1.6807,1.566),(-2.3099,-4.035,.8571),.022),
    ('兰花与长桌分缝',141,(5.5972,-1.3103,1.5885),(3.162,-2.3505,.8466),-.0033))
LENS=21.069
A,B,H=-1.207,1.082,2.266
E,W,S=7.99,-4.94,-5.68
BX,BY=-3.002,-3.865
X=tuple(-3.206+i*1.862 for i in range(7))
Y=(-3.882,-1.883,-.056)
WIN=tuple(1.658+i*1.551 for i in range(5))
RAIL=1.156
GLASS='两列六跨夹胶玻璃'
DECK='通长深色木地板'


def palette():
    params={
        '石缝':((.716,.589,.512),.88),'铝白':((.757,.764,.715),.31,.285),
        '晶玻':((.66,.802,.85),.244,.117,.188),'封条':((.046,.042,.037),.489),
        '紧固':((.384,.368,.345),.273,.742),'钉帽':((.611,.604,.566),.374,.366),'漆梁':((.115,.042,.021),.452),
        '米墙':((.8,.799,.757),.792),'白釉':((.692,.723,.688),.29),
        '地砖':((.546,.474,.384),.393),'墨边':((.024,.026,.029),.266),
        '柜':((.444,.471,.485),.493,.289),'红漆':((.295,.021,.013),.363),
        '柜玻璃':((.141,.179,.182),.391,.29,.558),'细索':((.236,.096,.041),.579),
        '卷尾':((.488,.361,.251),.759),'帘芯':((.054,.034,.025),.45),
        '隔断上':((.513,.665,.696),.129,.14,.095),
        '隔断下':((.372,.551,.549),.483,.052,.911),
        '内窗':((.14,.202,.217),.523,.012),'石脚':((.042,.039,.041),.615),
        '铁灰':((.079,.082,.091),.38,.32),'门楣绿':((.028,.212,.163),.31),
        '门板':((.414,.166,.056),.324),'底灰':((.015,.011,.008),.831),
        '帘边':((.12,.095,.082),.333,.287),'收条':((.436,.334,.232),.373,.48)}
    p={k:colour(KEY+k,*v) for k,v in params.items()}
    def swatch(name,rgb,fac,rough,texture=None):
        m=colour(KEY+name,tuple(c*fac for c in rgb),rough)
        if texture:
            grain(m,*texture)
        p[name]=m
    for i,f in enumerate((.694,.824,.947,1.,1.067,1.186)):
        swatch('砖'+str(i),(.499,.191,.112),f,.774,(47,.00085,.24))
        swatch('木'+str(i),(.104,.031,.023),f,.429,(18,.00078,.494,(1.29,1.16,.069)))
        swatch('帘'+str(i),(.218,.093,.046),f,.652)
        swatch('板'+str(i),(.042,.036,.033),f,.511,(53,.0013,.584,(.053,1.17,.77)))
        bs=next(n for n in p['板'+str(i)].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Specular IOR Level'].default_value=.197
    for name,args in (
        ('漆梁',(12,.00081,.43,(.091,1.,1.319))),('晶玻',(71,.000068,.078)),
        ('地砖',(69,.00123,.205)),('石脚',(28,.00098,.738)),
        ('米墙',(74,.00043,.072)),('墨边',(133,.00038,.496)),
        ('门板',(24,.00043,.351,(1.,1.,.057))),('隔断下',(169,.00023,.093))):
        grain(p[name],*args)
    # Small mineral spots and broad patches of residue are strongest against
    # the sky. Keep the texture in object space so the pattern never follows
    # a particular camera or screen position.
    t=p['晶玻'].node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    tex=next(n for n in t.nodes if n.type=='TEX_COORD')
    fields=[]
    for i,(scale,k) in enumerate(((3.08,3.),(61.,2.37))):
        n=t.nodes.new('ShaderNodeTexNoise')
        n.location=(-798,-566-i*291)
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=k
        t.links.new(tex.outputs['Object'],n.inputs['Vector'])
        fields.append(n.outputs['Fac'])
    mix=t.nodes.new('ShaderNodeMixRGB')
    mix.location=(-491,-524)
    mix.inputs[0].default_value=.65
    t.links.new(fields[0],mix.inputs[1])
    t.links.new(fields[1],mix.inputs[2])
    spots=t.nodes.new('ShaderNodeValToRGB')
    spots.location=(-227,-616)
    for v,q in zip(spots.color_ramp.elements,(.554,.664)):
        v.position=q
    t.links.new(mix.outputs[0],spots.inputs[0])
    base=bs.inputs['Base Color']
    tone=t.nodes.new('ShaderNodeMixRGB')
    tone.location=(167,-63)
    tone.inputs[2].default_value=(.089,.085,.067,1.)
    t.links.new(spots.outputs[0],tone.inputs[0])
    t.links.new(base.links[0].from_socket,tone.inputs[1])
    t.links.new(tone.outputs[0],base)
    alpha=t.nodes.new('ShaderNodeMath')
    alpha.location=(159,-474)
    alpha.operation='MULTIPLY_ADD'
    alpha.inputs[1].default_value=.766
    alpha.inputs[2].default_value=.142
    t.links.new(spots.outputs[0],alpha.inputs[0])
    t.links.new(alpha.outputs[0],bs.inputs['Alpha'])
    bs.location=(451,212)
    next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL').location=(796,176)
    return p


def paving(st,p):
    # The image-space seam period rectifies to 0.114 m. The paired heads
    # repeat every 0.434 m along X. The jamb strip is flush with the deck.
    g=Shape()
    cuboid(g,W,S,-.143,E,.006,-.012,p['底灰'])
    cuboid(g,W,.006,-.143,E,1.938,-.006,p['石缝'])
    for i in range(21):
        a=W+i*(E-W)/21
        for j in range(3):
            g.box(a+(E-W)/42,.593+j*.534,-.003,(E-W)/21-.002,.532,.006,p['地砖'])
    for a,b in ((W,A),(B,E)):
        cuboid(g,a,.006,-.006,b,.326,0.,p['墨边'])
    for i in range(4):
        g.box((A+B)/2,-.088+i*.118,-.006,B-A,.116,.012,p['墨边'])
    st.add('地面','门内石材及黑色过门石',g)
    g=Shape()
    pins=Shape()
    rng=Random(4601)
    for j in range(50):
        y=.012-.114*(j+.5)
        y0,y1=max(S,y-.0528),min(.005,y+.0528)
        for a,b in (((W,A),(B,E)) if j==0 else ((W,E),)):
            if j==1:
                spans=((W,A,y1),(A,B,-.149),(B,E,y1))
            else:
                spans=((a,b,y1),)
            for x,u,v in spans:
                # Break the long runs at staggered support lines.
                z0=-.012
                ends=[x]+[t for t in (-2.397+(j%3)*.434,1.511+(j%3)*.434,
                                    5.419+(j%3)*.434) if x+.2<t<u-.2]+[u]
                for l,r in zip(ends,ends[1:]):
                    cuboid(g,l+.0014,y0,z0,r-.0014,v,0.,p['板'+str(rng.choice((0,1,2,2,3,3,4,5)))])
        for k in range(-12,18):
            x=.213+k*.434
            if not W+.025<x<E-.025 or (j<2 and A<x<B):
                continue
            for side in (-1.,1.):
                b=y+side*.035
                pins.rod((x+.009,b,-.001),(x+.009,b,.0012),.0055,p['钉帽'],7)
    st.add('地面',DECK,g)
    st.add('地面','双排螺钉',pins)


def masonry(st,p):
    rng=Random(601)
    g=Shape()
    pitch=H/32
    mod=.264
    def courses(a,b,z0,z1,east=False):
        if east:
            cuboid(g,E+.002,a,z0,E+.241,b,z1,p['石缝'])
        else:
            cuboid(g,a,.002,z0,b,.237,z1,p['石缝'])
        for j in range(round(z0/pitch),round(z1/pitch)):
            z=j*pitch+.0017
            t=a
            while t<b-.001:
                end=min(t+(mod*.5 if t==a and j%2 else mod),b)
                if end-t>.006:
                    m=p['砖'+str(rng.choice((0,1,2,2,3,3,3,4,4,5)))]
                    face=rng.uniform(-.0014,.0011)
                    if east:
                        cuboid(g,E+face,t+.0016,z,E+.013,end-.0016,z+pitch-.0034,m)
                    else:
                        cuboid(g,t+.0016,face,z,end-.0016,.013,z+pitch-.0034,m)
                t=end
    lo=48*pitch
    for a,b in ((W,A),(B,WIN[0]),(WIN[-1],E)):
        courses(a,b,0.,H)
    courses(W,E,H,lo)
    courses(S,0.,0.,lo,True)
    # The top course visible across the brick end has vertical joints.
    cuboid(g,E+.002,S,lo,E+.241,0.,lo+.215,p['石缝'])
    for j in range(80):
        g.box(E+.006,S+(j+.5)*(-S)/80,lo+.108,.014,(-S)/80-.003,.212,p['砖'+str(rng.randrange(6))])
    for x,s in ((A,-1),(B,1),(WIN[0],-1),(WIN[-1],1)):
        for j in range(32):
            g.box(x+.003*s,.113,(j+.5)*pitch,.014,.227,pitch-.0036,p['砖'+str(rng.randrange(6))])
    for a,b in ((A,B),(WIN[0],WIN[-1])):
        g.box((a+b)*.5,.115,H+.008,b-a,.23,.016,p['砖2'])
    g.box(E-.072,-2.8,.048,.036,5.6,.096,p['漆梁'])
    g.rod((E-.045,-.04,.083),(E-.045,-.04,3.425),.012,p['铝白'],10)
    st.add('墙体','错缝红砖及门洞',g)
    g=Shape()
    for x,y,z,w,d,h in (((W+E)*.5,.68,4.232,E-W,.14,1.65),(E+.394,-2.,4.232,.173,4.52,1.65)):
        g.box(x,y,z,w,d,h,p['米墙'])
    for z in (4.785,4.829):
        g.box((W+E)/2,.561,z,E-W,.453,.043,p['铝白'])
        g.box(E+.276,-2.0,z,.448,4.39,.043,p['铝白'])
    cuboid(g,W,.009,lo,E,.77,lo+.065,p['米墙'])
    cuboid(g,E+.238,-4.1,lo,E+.54,.16,lo+.041,p['米墙'])
    st.add('墙体','透过玻璃的浅色檐边',g,note='仅补玻璃边缘露出的檐口，外部坡屋面未据此移动。')


def partition(st,p):
    # Continuous four-light screen. Only the middle pair shares a doubled
    # mullion. Its back is seen from the adjacent wood door.
    g=Shape()
    for k,x in enumerate(WIN):
        offsets=(-.031,.031) if k==2 else (0.,)
        for off in offsets:
            g.box(x+off,.137,H*.5,.059,.082,H,p['铝白'])
    for z,h in ((.062,.074),(RAIL,.067),(H-.021,.042)):
        g.box((WIN[0]+WIN[-1])/2,.134,z,WIN[-1]-WIN[0],.084,h,p['铝白'])
    for i,(x,u) in enumerate(zip(WIN,WIN[1:])):
        a,b=x+(.06 if i==2 else .03),u-(.06 if i==1 else .03)
        for z,v in ((.096,RAIL-.033),(RAIL+.033,H-.039)):
            for t in (a,b):
                g.box(t,.128,(z+v)*.5,.009,.027,v-z,p['封条'])
            for t in (z,v):
                g.box((a+b)/2,.127,t,b-a,.027,.009,p['封条'])
    g.box((WIN[0]+WIN[-1])/2,.104,.017,WIN[-1]-WIN[0],.214,.034,p['墨边'])
    g.rod((WIN[0],-.075,.025),(WIN[-1],-.075,.025),.0145,p['收条'],10)
    st.add('玻璃隔断','四格白框和中间双竖料',g)
    for label,za,zb,mat in (('下部磨砂',.095,RAIL-.032,'隔断下'),('上部透明',RAIL+.032,H-.04,'隔断上')):
        g=Shape()
        for i,(x,u) in enumerate(zip(WIN,WIN[1:])):
            a,b=x+(.06 if i==2 else .03),u-(.06 if i==1 else .03)
            cuboid(g,a,.126,za,b,.137,zb,p[mat])
        st.add('玻璃隔断',label,g)


def entry(st,p):
    # The return behind the glass stops at the door into the long corridor.
    g=Shape()
    cuboid(g,W-.098,.0,-.1,W,1.946,2.716,p['米墙'])
    cuboid(g,E+.808,.2,-.081,E+.936,2.27,2.758,p['米墙'])
    cuboid(g,E-.02,.12,-.117,E+.94,2.16,-.003,p['地砖'])
    cuboid(g,E-.017,.11,2.47,E+.907,2.11,2.594,p['米墙'])
    cuboid(g,W,.237,2.594,E,1.948,2.733,p['米墙'])
    for a,b,z in ((W,-2.87,0.),(-2.87,-1.68,2.404),(-1.68,E,0.)):
        cuboid(g,a,1.807,z,b,1.965,2.594,p['米墙'])
    # A short recess behind the open door terminates this separate study.
    cuboid(g,-3.453,1.849,-.121,-1.563,2.692,0.,p['地砖'])
    cuboid(g,-3.453,1.862,2.388,-1.563,2.744,2.54,p['米墙'])
    cuboid(g,-3.453,2.684,0.,-1.563,2.775,2.428,p['米墙'])
    for x in (-3.34,-1.624):
        g.box(x,2.318,1.212,.116,.885,2.424,p['米墙'])
    for z,h in ((.064,.128),(1.209,.025)):
        g.box(-2.484,2.674,z,1.702,.045,h,p['墨边'])
    for a,b in ((W,-2.873),(-1.67,2.895),(3.89,E)):
        g.box((a+b)/2,1.792,.653,b-a,.032,1.138,p['白釉'])
        for z,h in ((1.221,.027),(.062,.124)):
            g.box((a+b)/2,1.767,z,b-a,.046,h,p['墨边'])
    for a,b in ((W,A),(B,WIN[0]),(WIN[-1],E)):
        cuboid(g,a,.238,.0,b,.264,1.184,p['白釉'])
        for z,h in ((1.185,.03),(.051,.102)):
            g.box((a+b)*.5,.257,z,b-a,.032,h,p['墨边'])
    for x in (A+.02,B-.02):
        g.box(x,.306,1.136,.061,.177,2.272,p['米墙'])
        for j in range(4):
            g.box(x,.314,.149+j*.294,.064,.173,.291,p['白釉'])
        g.box(x,.325,1.187,.069,.199,.03,p['墨边'])
    g.box((A+B)*.5,.293,2.237,B-A,.144,.056,p['米墙'])
    # Keep the cabinet and line of sight through the approach without
    # adding a connection to the independent stair study.
    g.box(-1.295,1.718,1.084,.67,.116,1.076,p['柜'])
    g.box(-1.295,1.639,1.084,.581,.034,.982,p['红漆'])
    g.box(-1.295,1.609,1.084,.568,.021,.958,p['柜玻璃'])
    g.box(-1.059,1.586,1.189,.027,.037,.153,p['紧固'])
    for a,w in ((-2.275,1.191),(3.39,.988)):
        if a>0:
            g.box(a,1.786,1.072,w,.055,2.144,p['铁灰'])
            g.box(a,1.737,1.096,w-.121,.052,2.09,p['柜'])
        else:
            g.box(a,1.754,.008,w,.173,.016,p['墨边'])
            for side in (-1,1):
                x=a+side*(w/2-.038)
                g.box(x,2.084,.957,.042,.565,1.901,p['铁灰'])
                g.box(x-side*.024,2.139,1.417,.011,.208,.622,p['门楣绿'])
            g.box(a,1.743,1.936,w,.129,.064,p['铁灰'])
            g.box(a,1.718,2.191,w,.084,.452,p['铁灰'])
            g.box(a,1.663,2.187,w-.132,.046,.371,p['门楣绿'])
        for x in (a-w*.5,a+w*.5):
            g.box(x,1.736,1.077,.058,.168,2.154,p['铁灰'])
    for a in (1.837,5.174):
        g.box(a,1.728,1.692,2.012,.093,.924,p['内窗'])
        for j in range(5):
            g.box(a-.966+.483*j,1.665,1.69,.047,.092,.915,p['铝白'])
        for z in (1.24,2.145):
            g.box(a,1.664,z,2.04,.106,.053,p['铝白'])
        g.box(a,1.621,1.202,2.08,.176,.034,p['白釉'])
    # East wall of the short return. The open leaf turns against the inner
    # wall. No wall lettering, photographs or speculative room numbers.
    for a,b,z in ((.174,.649,0.),(.649,1.49,2.113),(1.49,1.961,0.)):
        cuboid(g,E-.111,a,z,E+.121,b,2.608,p['米墙'])
    for y in (.631,1.522):
        g.box(E-.128,y,1.073,.195,.104,2.146,p['门板'])
    g.box(E-.128,1.082,2.109,.196,.986,.101,p['门板'])
    g.box(E-.615,1.481,1.027,.903,.053,2.042,p['门板'])
    g.box(E-1.023,1.446,.984,.053,.033,.244,p['封条'])
    g.rod((E-1.025,1.429,.996),(E-1.025,1.376,.996),.013,p['紧固'],8)
    g.rod((E-1.032,1.376,.996),(E-.905,1.376,.996),.011,p['紧固'],8)
    st.add('墙体','室内短墙和嵌柜',g,note='隔断内侧可见磨砂窗、开门和嵌柜，墙后进深及窗口距离估算。')


def eaves(st,p):
    # The two soffits fold down beyond the white beams. Join at the diagonal
    # valley, leaving a clear slot for the inside of the glass roof.
    g=Shape()
    low,high=1.446,2.313
    stage=3.271
    sx,sy=BX-.296,BY-.296
    cuboid(g,BX-.312,BY-.314,high,BX,.01,stage,p['米墙'])
    cuboid(g,BX,BY-.314,high,E,BY,stage,p['米墙'])
    cuboid(g,BX-.299,BY-.291,stage,BX-.065,.0,3.481,p['铝白'])
    cuboid(g,BX-.06,BY-.298,stage,E,BY-.088,3.453,p['铝白'])
    def slope(xy):
        g.shell(xy,[(x,y,z+.148) for x,y,z in xy],p['米墙'])
    slope([(W,S,low),(sx,sy,high),(sx,0.,high),(W,0.,low)])
    slope([(W,S,low),(E,S,low),(E,sy,high),(sx,sy,high)])
    for a,b,m in ((0.,.578,'石脚'),(.578,low+.054,'米墙')):
        cuboid(g,W-.111,S-.112,a-.004,W,.018,b,p[m])
        cuboid(g,W,S-.112,a-.004,E+.069,S,b,p[m])
    for x in (BX,1.286):
        beam(g,(x,S,low-.05),(x,sy,high-.05),.232,.187,p['米墙'],(1,0,0))
    beam(g,(W,BY,low-.05),(sx,BY,high-.05),.237,.185,p['米墙'],(0,1,0))
    st.add('檐下','白色下挂梁与两侧斜墙',g)
    g=Shape()
    for x,y,dx,dy,z,n in ((1.288,-.127,.38,.228,3.398,4),
                          (-2.984,-4.063,.596,.596,high,6),
                          (1.282,-4.118,.582,.582,high,6)):
        g.box(x,y,z/2,dx-.017,dy-.017,z,p['漆梁'])
        for j in range(n):
            ix=x-dx/2+(j+.5)*dx/n
            iy=y-dy/2+(j+.5)*dy/n
            for sign in (-1,1):
                m=p['木'+str((3*j+sign)%6)]
                g.box(ix,y+sign*(dy/2-.005),z/2,dx/n-.0027,.014,z,m)
                g.box(x+sign*(dx/2-.005),iy,z/2,.014,dy/n-.0027,z,m)
                for level in (.285,1.323,2.204,2.983):
                    if level>=z:
                        continue
                    for side in (-1,1):
                        c=ix+side*dx/n*.328
                        y0=y+sign*(dy/2+.002)
                        g.rod((c,y0,level),(c,y0+sign*.002,level),.0038,p['紧固'],6)
                        c=iy+side*dy/n*.328
                        x0=x+sign*(dx/2+.002)
                        g.rod((x0,c,level),(x0+sign*.002,c,level),.0038,p['紧固'],6)
    g.box(1.505,-.141,1.68,.056,.097,.136,p['铁灰'])
    g.box(E-.061,-.093,2.867,.112,.112,1.359,p['漆梁'])
    g.box((E+W)/2,-.094,3.407,E-W,.173,.161,p['漆梁'])
    st.add('木作','木包柱与檐口',g)


# Bearing level of the crossbeams. The glass is carried above the beam
# by four diagonal arms per panel, with a separate collar at each disc.
LIFT=.204

def height(y):
    return 3.743+y*.047


def cover(st,p):
    g=Shape()
    for x in X:
        beam(g,(x,Y[0]-.044,height(Y[0]-.044)),(x,.024,height(.024)),
             .062,.114,p['铝白'],(1,0,0))
        # The thin paired guides stop at a round cap on the white-beam side.
        a,b=Y[0]+.059,-.258
        beam(g,(x,a,height(a)-.077),(x,b,height(b)-.077),
             .084,.037,p['帘边'],(1,0,0))
        for dx in (-.016,.016):
            beam(g,(x+dx,a,height(a)-.094),(x+dx,b,height(b)-.094),
                 .009,.011,p['铝白'],(1,0,0))
        g.rod((x,a,height(a)-.113),(x,a,height(a)-.055),.043,p['铝白'],20)
    for y in Y:
        g.box((X[0]+X[-1])*.5,y,height(y)-.009,X[-1]-X[0]+.064,.057,.095,p['铝白'])
        g.box((X[0]+X[-1])*.5,y,height(y)+.048,X[-1]-X[0]+.017,.029,.018,p['封条'])
    g.box((X[0]+X[-1])*.5,Y[0],3.476,X[-1]-X[0]+.041,.138,.071,p['铝白'])
    st.add('采光顶','方管和密封槽',g)
    g=Shape()
    panel=Shape()
    for x,u in zip(X,X[1:]):
        for y,v in zip(Y,Y[1:]):
            beam(panel,((x+u)/2,y+.007,height(y+.007)+LIFT+.0095),
                       ((x+u)/2,v-.007,height(v-.007)+LIFT+.0095),
                       (u-x)-.013,.019,p['晶玻'],(1,0,0))
            for a,dx in ((x,1),(u,-1)):
                for b,dy in ((y,1),(v,-1)):
                    i,j=a+dx*.113,b+dy*.108
                    z=height(j)+LIFT-.001
                    g.rod((a,b,height(b)+.045),(i,j,z-.069),.010,p['紧固'],10)
                    g.rod((i,j,z-.073),(i,j,z),.010,p['紧固'],10)
                    g.rod((i,j,z-.074),(i,j,z-.059),.014,p['紧固'],8)
                    for k in (-.018,-.029,.027):
                        g.rod((i,j,z+k),(i,j,z+k+.009),.03,p['紧固'],16)
                    g.rod((i,j,z-.009),(i,j,z+.003),.032,p['封条'],16)
                    g.rod((i,j,z-.004),(i,j,z+.033),.008,p['紧固'],8)
    for x in X:
        beam(g,(x,Y[0],height(Y[0])+LIFT+.005),(x,Y[-1],height(Y[-1])+LIFT+.005),
             .017,.013,p['封条'],(1,0,0))
        for y in Y:
            g.rod((x,y,height(y)+.037),(x,y,height(y)+.118),.018,p['紧固'],10)
    for y in Y:
        g.box((X[0]+X[-1])*.5,y,height(y)+LIFT+.005,X[-1]-X[0],.016,.014,p['封条'])
    st.add('采光顶',GLASS,panel,note='两端接拍可见六段竹帘与分跨，纵向中梁分成两列。坡度、玻璃厚度按比例估计。')
    st.add('采光顶','玻璃角码与驳接件',g)


def shades(st,p):
    rng=Random(6082)
    for idx,(start,end) in enumerate(zip(X,X[1:]),1):
        g=Shape()
        a,b=start+.025,end-.025
        y,z=-.309,3.423+(.009 if idx%2 else 0.)
        g.rod((a,y,z),(b,y,z),.089,p['帘芯'],28)
        for j in range(38):
            q=j*tau/38
            g.rod((a+.003,y+.088*cos(q),z+.088*sin(q)),
                  (b-.003,y+.088*cos(q),z+.088*sin(q)),.0072,
                  p['帘'+str(rng.randrange(6))],6)
        for j in range(15):
            g.box((a+b)*.5,y-.088,z+.009+j*.0124,b-a,.009,.0116,p['帘'+str(rng.randrange(6))])
        for x in (a,b):
            g.box(x,-.278,z+.189,.027,.284,.049,p['铝白'])
            g.box(x,y,z+.096,.021,.031,.199,p['卷尾'])
            g.rod((x-.014,y,z),(x+.014,y,z),.076,p['卷尾'],20)
            for k in range(6):
                g.box(x,y-.063,z-.039+k*.014,.029,.018,.006,p['帘2'])
        for j in range(22):
            x=a+(b-a)*(j+.5)/22
            g.box(x,y-.094,z+.101,.004,.003,.199,p['细索'])
        for x in (a+.145,(a+b)*.5,b-.145):
            for j in range(16):
                q,Q=j*tau/16,(j+1)*tau/16
                g.rod((x,y+.094*cos(q),z+.094*sin(q)),
                      (x,y+.094*cos(Q),z+.094*sin(Q)),.0038,p['细索'],5)
        st.add('卷帘','竹卷帘 '+str(idx),g)


def daylight(st):
    # An optional room-local light group. These stand for diffuse sky through
    # the skylight and ambient light in the short return, not physical lamps.
    for label,point,size,power,rgb,up in (
            ('玻璃顶漫射',(2.372,-2.01,3.338),(10.41,3.259),457.,(.888,.957,1.),False),
            ('短墙返光',(1.173,1.107,2.525),(11.48,1.004),48.,(.963,.997,1.),False),
            ('檐下返光',(1.604,-4.171,.188),(9.323,1.058),26.,(.846,.929,1.),True)):
        name=KEY+label
        data=bpy.data.lights.new(name,'AREA')
        data.shape='RECTANGLE'
        data.size,data.size_y=size
        data.energy=power
        data.color=rgb
        data.specular_factor=.27
        obj=bpy.data.objects.new(name,data)
        obj.location=point
        if up:
            obj.rotation_euler.x=pi
            obj.visible_glossy=False
        obj['HZ2_依据']='局部预览漫射采光，可整组关闭，照度未量。'
        st.group('预览采光').objects.link(obj)


def apply(full):
    st=Study('47  行政楼 · 四楼玻璃顶花园',KEY,FRAME,False,NOTE)
    p=palette()
    paving(st,p)
    masonry(st,p)
    partition(st,p)
    entry(st,p)
    eaves(st,p)
    cover(st,p)
    shades(st,p)
    furniture.install(st,KEY)
    daylight(st)
    for label,f,eye,target,lens in VIEWS:
        st.view(label,f,eye,target,lens)
    # The six original local cameras retain their old poses and frame numbers.
    for label,f,eye,target,roll in FIELD:
        cam=st.view(label,f,eye,target,LENS)
        cam.matrix_world=cam.matrix_world@Matrix.Rotation(-roll,4,'Z')
        cam['HZ2_画幅']='16:9'
    st.s.render.resolution_x,st.s.render.resolution_y=1920,1080
    info=st.record()
    info['checks']=verify(full)
    return info


def _aisles():
    # Separate the old doorway grid from the added path around the furniture.
    for a,b,width in (((0.,-.22),(0.,-3.092),.334),
                      ((0.,-1.087),(6.727,-1.087),.271),
                      ((6.727,-1.087),(6.727,-4.019),.247),
                      ((6.727,-4.019),(2.196,-4.019),.286),
                      ((2.196,-4.019),(2.196,-1.087),.252),
                      ((0.,-3.092),(-1.672,-3.092),.307)):
        start,end=Vector(a),Vector(b)
        n=max(1,round((end-start).length/.063))
        normal=(end-start).normalized()
        across=Vector((-normal.y,normal.x))
        for j in range(n+1):
            for k in range(-5,6):
                x,y=start.lerp(end,j/n)+across*(width*k/5)
                yield (x,y,.019)


def _interior(sc,all_meshes):
    def part(label):
        return tree([sc.objects[KEY+label]],FRAME)
    def screen(t,x,z):
        return t.ray_cast((x,-.09,z),(0.,1.,0.),.33)[0]
    high,low,rails=map(part,('上部透明','下部磨砂','四格白框和中间双竖料'))
    for label,clear in (('上部透明',True),('下部磨砂',False)):
        mat=sc.objects[KEY+label].data.materials[0]
        bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        a=bs.inputs['Alpha'].default_value
        require(0.<a<.2 if clear else .8<a<=1.,'Screen finish '+label)
    glass=0
    for a,b in zip(WIN,WIN[1:]):
        for x in (a+.152,(a+b)/2,b-.152):
            for section,other,z in ((low,high,.628),(high,low,1.681)):
                hit=screen(section,x,z)
                require(hit and abs(hit.y-.126)<.001 and not screen(other,x,z)
                        and not screen(rails,x,z),'Split glazing')
                glass+=1
            require(screen(rails,x,RAIL),'Horizontal glazing rail')
    for x in WIN:
        require(screen(rails,x+.028,1.81),'Glazing mullion')
    # Read the saved tabletop and joist geometry, not a planned furniture count.
    table=part(furniture.MEALS)
    floor=tree([sc.objects[KEY+DECK],sc.objects[KEY+'门内石材及黑色过门石']],FRAME)
    chair_trees=[]
    feet=seats=pullback=0
    def support(x,y,item):
        a=item.ray_cast((x,y,-.013),(0.,0.,1.),.053)[0]
        b=floor.ray_cast((x,y,.012),(0.,0.,-1.),.036)[0]
        require(a and abs(a.z)<.001 and b and b.z>-.013,'Furniture foot '+str((x,y,a,b)))
    def occupied(x,y,item,lo,hi):
        hit=item.ray_cast((x,y,.592),(0.,0.,-1.),.315)[0]
        require(hit and lo<hit.z<hi,'Seat missing '+str((x,y,hit)))
        require(not all_meshes.ray_cast((x,y,hit.z+.026),(0.,0.,1.),1.372)[0],
                'Obstructed seating '+str((x,y)))
    for dx in (-1.232,1.232):
        for dy in (-.396,.396):
            support(furniture.TABLE[0]+dx,furniture.TABLE[1]+dy,table)
    for i,(x,y,a) in enumerate(furniture.CHAIRS,1):
        chair=part('餐椅 %02d'%i)
        require(not chair.overlap(table),'Chair meets table '+str(i))
        require(not any(chair.overlap(other) for other in chair_trees),'Chair overlap '+str(i))
        chair_trees.append(chair)
        for j in (-.24,.24):
            for k in (-.217,.221):
                support(x+j*cos(a)-k*sin(a),y+j*sin(a)+k*cos(a),chair)
                feet+=1
        for dx in (-.155,0.,.155):
            occupied(x+dx*cos(a)-.096*sin(a),y+dx*sin(a)+.096*cos(a),chair,.414,.479)
        # Reserve a 32 cm strip behind each backrest so the chairs can be
        # pulled out individually. These rays run from floor to back height.
        for dx in (-.243,-.118,0.,.118,.243):
            for j in range(7):
                dy=.281+j*.054
                pt=(x+dx*cos(a)-dy*sin(a),y+dx*sin(a)+dy*cos(a),.019)
                require(not all_meshes.ray_cast(pt,(0,0,1),.919)[0],'Blocked pull-out '+str((i,pt)))
                pullback+=1
        seats+=1
    for i,(x,y,a,w) in enumerate(furniture.LOUNGE):
        chair=part(furniture.BENCH if not i else furniture.SIDE+str(i))
        for j in (-w/2+.041,w/2-.041):
            for k in (-.291,.225):
                support(x+j*cos(a)-k*sin(a),y+j*sin(a)+k*cos(a),chair)
                feet+=1
        for dx in ((0.,) if i else (-.539,0.,.539)):
            occupied(x+dx*cos(a)+.04*sin(a),y+dx*sin(a)-.04*cos(a),chair,.317,.393)
            seats+=1
    planks=0
    for i in range(18):
        x=furniture.TABLE[0]+((i+.5)/18-.5)*furniture.LENGTH
        y=furniture.TABLE[1]+.36
        hit=table.ray_cast((x,y,.813),(0.,0.,-1.),.081)[0]
        require(hit and abs(hit.z-furniture.TOP)<.001,'Slatted tabletop')
        if i<17:
            require(not table.ray_cast((x+furniture.LENGTH/36,y,.771),(0.,0.,-1.),.021)[0],
                    'Closed table seam')
        planks+=1
    require((feet,seats,planks)==(52,15,18),'Seating totals')
    return dict(glass_probes=glass,seat_places=seats,foot_probes=feet,
                pullback_probes=pullback,table_boards=planks,table_feet=4)


def _supports(sc):
    """Check contact with the table and open shelves, including their gaps."""
    def contact(pot,shelf,x,y,z):
        a=pot.ray_cast((x,y,z-.008),(0,0,1),.016)[0]
        b=shelf.ray_cast((x,y,z+.008),(0,0,-1),.016)[0]
        require(a and b and abs(a.z-z)<.0007 and abs(a.z-b.z)<.0007,
                'Container support '+str((x,y,z,a,b)))
    def part(label):
        return tree([sc.objects[KEY+label]],FRAME)
    count=0
    for vase,support,x,y,z in ((furniture.ORCHID,furniture.MEALS,4.71,-2.402,.763),
                               ('矮桌朱盘和红叶',furniture.TEA,-1.369,-1.979,.4645),
                               ('边几小盆','双层边几',-.611,-4.044,.4645)):
        contact(part(vase),part(support),x,y,z)
        count+=1
    for i,(x,y) in enumerate(furniture.SHELVES,1):
        pots=part('花架盆器 '+str(i))
        rack=part('折叠花架 '+str(i))
        for z,offsets in ((.1185,(-.186,.091)),(.4765,(-.064,)),(.8185,(-.168,.151))):
            for dx in offsets:
                slat=(round(dx/.043+7.5)-7.5)*.043
                contact(pots,rack,x+slat,y+.097,z)
                count+=1
    require(count==18,'Potted arrangements')
    return count


def _detail(sc):
    pins=tree([sc.objects[KEY+'双排螺钉']],FRAME)
    screws=0
    for j in (8,26,41):
        for k in range(-3,15):
            for side in (-1.,1.):
                x=.222+.434*k
                y=.012-.114*(j+.5)+side*.035
                hit=pins.ray_cast((x,y,.012),(0,0,-1),.03)[0]
                require(hit and abs(hit.z-.0012)<.0005,'Deck screw')
                screws+=1
    rolls=0
    for idx,(x,u) in enumerate(zip(X,X[1:]),1):
        part=tree([sc.objects[KEY+'竹卷帘 '+str(idx)]],FRAME)
        for a in (x+.17,(x+u)/2,u-.17):
            hit=part.ray_cast((a,-.59,3.421),(0,1,0),.4)[0]
            require(hit and -.416<hit.y<-.389,'Missing blind')
        rolls+=1
    require(rolls==6,'Shade count')
    return dict(blinds=rolls,screw_probes=screws)


def _field_error(sc):
    # Pixel centres refer to 1280 x 720 frames. Check two opposite ends of
    # the camera path, using only actual hits on the saved mesh.
    panels=tree([sc.objects[KEY+furniture.MEALS]],FRAME)
    wall=tree([sc.objects[KEY+'错缝红砖及门洞']],FRAME)
    eaves_mesh=tree([sc.objects[KEY+'白色下挂梁与两侧斜墙']],FRAME)
    errors=[]
    def sample(frame,point,u,v):
        require(point is not None,'No reference intersection')
        cam=next(m.camera for m in sc.timeline_markers if m.frame==frame)
        x,y,z=cam.matrix_world.inverted()@point
        require(z<0.,'Camera direction')
        factor=cam.data.lens*1280/cam.data.sensor_width
        errors.append(((640-factor*x/z-u)**2+(360+factor*y/z-v)**2)**.5)
    for x,y,a,b in ((3.054,-1.944,(586,557),(587,611)),(3.054,-2.896,(848,512),(1000,718)),
                    (5.997,-1.944,(449,396),(809,401)),(5.997,-2.958,(600,384),(990,419))):
        point=panels.ray_cast((x,y,.829),(0,0,-1),.093)[0]
        sample(61,point,*a)
        sample(91,point,*b)
    jamb=wall.ray_cast((-.9,.007,2.259),(-1,0,0),.375)[0]
    beam_end=eaves_mesh.ray_cast((-2.835,-.014,2.32),(-1,0,0),.465)[0]
    for frame,a,b in ((71,(835,112),(785,137)),(81,(676,521),(601,525)),
                      (101,(828,131),(790,150)),(111,(901,35),(803,85))):
        sample(frame,jamb,*a)
        sample(frame,beam_end,*b)
    # The edges on the return pass remain visible up to the tenth joint.
    # Sample a few millimetres inside each bevel instead of hitting the gap.
    seams=((743,400),(728,415),(716,430),(697,449),(677,471),
           (656,497),(629,529),(596,562),(558,606),(507,661))
    for i,uv in enumerate(seams,1):
        x=3.048+i*2.956/18-.0068
        point=panels.ray_cast((x,-1.944,.811),(0,0,-1),.066)[0]
        sample(141,point,*uv)
    vase=tree([sc.objects[KEY+furniture.ORCHID]],FRAME)
    for i,j,u,v in ((1,1,248,662),(-1,1,431,532),(-1,-1,328,501),(1,-1,132,620)):
        start=(4.696+i*.220-j*.00108,-2.403+j*.135+i*.00176,.829)
        point=vase.ray_cast(start,(0,0,-1),.013)[0]
        require(point and abs(point.z-.822)<.001,'Orchid tray')
        sample(141,point,u,v)
    require(max(errors)<11.,'Garden camera alignment '+str(errors))
    return dict(field_probes=len(errors),field_max_px=round(max(errors),2))


def verify(full):
    orig=bpy.context.scene
    try:
        sc=activate('47')
        check_views(sc,KEY,[v[1] for v in VIEWS+FIELD])
        if full:
            require(not any(o.name.startswith(KEY) for o in scene('31').objects),'Unlocated roof')
        panels=tree([sc.objects[KEY+GLASS]],FRAME)
        joints=tree([sc.objects[KEY+'玻璃角码与驳接件']],FRAME)
        count=fixings=0
        for x,u in zip(X,X[1:]):
            for y,v in zip(Y,Y[1:]):
                a,b=(x+u)*.5,(y+v)*.5
                hit=panels.ray_cast((a,b,3.),(0,0,1),1.1)[0]
                require(hit and abs(hit.z-height(b)-LIFT)<.001,'Glazing height')
                count+=1
                for xx in (x+.113,u-.113):
                    for yy in (y+.108,v-.108):
                        pin=joints.ray_cast((xx,yy,4.16),(0,0,-1),.63)[0]
                        require(pin and abs(pin.z-height(yy)-LIFT-.035)<.002,'Missing fixing')
                        fixings+=1
        require((count,fixings)==(12,48),'Canopy grid')
        bvh=tree(sc.objects,FRAME)
        def clear(pt):
            require(bvh.ray_cast(pt,(0,0,-1),.037)[0] is not None,'Porch deck '+str(pt))
            obstruction=bvh.ray_cast(pt,(0,0,1),2.084)[0]
            require(obstruction is None,'Porch opening '+str((pt,obstruction)))
        tests=0
        for i in range(39):
            for j in range(11):
                clear((-.846+j*.108,-2.987+.115*i,.019))
                tests+=1
        aisle=0
        for pt in _aisles():
            clear(pt)
            aisle+=1
        return dict(panes=count,fixings=fixings,passage_probes=tests,
                    aisle_probes=aisle,container_probes=_supports(sc),**_detail(sc),
                    **_interior(sc,bvh),**_field_error(sc))
    finally:
        bpy.context.window.scene=orig
