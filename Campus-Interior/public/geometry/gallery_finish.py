# SPDX-License-Identifier: GPL-3.0-or-later
"""Materials for the two teaching galleries. Lengths for procedural maps are metres.
Only new material datablocks are touched. No textures, fonts or image links are needed.
"""
from kit import material

KEY='J6·廊材·'

def finish(name, rgb, rough=.5, metal=0, *, glow=0, wear=None, coat=0):
    mat=material(KEY+name,rgb,rough,metal)
    nt=mat.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    bs.location=(630,90)
    next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').location=(940,90)
    if glow:
        bs.inputs['Emission Color'].default_value=(*rgb,1.)
        bs.inputs['Emission Strength'].default_value=glow
    if coat:
        bs.inputs['Coat Weight'].default_value=coat
        bs.inputs['Coat Roughness'].default_value=.20
    if not wear or len(nt.nodes)>2:return mat
    def node(kind,pos):
        n=nt.nodes.new('ShaderNode'+kind)
        n.location=pos
        return n
    link=nt.links.new
    uv=node('TexCoord',(-1220,30))
    coord=uv.outputs['Object']
    def stretched(v,pt):
        n=node('VectorMath',pt);n.operation='MULTIPLY'
        n.inputs[1].default_value=v
        link(coord,n.inputs[0])
        return n.outputs[0]
    def noise(v,f,k,x,y):
        n=node('TexNoise',(x,y))
        n.inputs['Scale'].default_value=f;n.inputs['Detail'].default_value=k
        n.inputs['Roughness'].default_value=.61
        link(v,n.inputs['Vector'])
        return n.outputs['Fac']
    def ramp(fac,pairs,x,y):
        n=node('ValToRGB',(x,y));e=n.color_ramp.elements
        e.remove(e[1]);e[0].position=pairs[0][0];e[0].color=(*pairs[0][1],1.)
        for u,col in pairs[1:]:e.new(u).color=(*col,1.)
        link(fac,n.inputs[0])
        return n.outputs['Color']
    def scaled(q):
        return tuple(k*q for k in rgb)
    def emboss(tex,s,dist):
        n=node('Bump',(345,-295))
        n.inputs['Strength'].default_value=s;n.inputs['Distance'].default_value=dist
        link(tex,n.inputs['Height']);link(n.outputs['Normal'],bs.inputs['Normal'])
    def mix(f,a,b,x,y,mode='MIX'):
        n=node('MixRGB',(x,y));n.blend_type=mode
        if isinstance(f,float):n.inputs[0].default_value=f
        else:link(f,n.inputs[0])
        for idx,col in enumerate([a,b],1):
            if type(col) is tuple:n.inputs[idx].default_value=(*col,1.)
            else:link(col,n.inputs[idx])
        return n.outputs[0]
    if wear in ('cream','basalt'):
        # A cast matrix with two grades of aggregate. Vary the cell colour, not just height.
        pale=wear=='cream'
        scale=105. if pale else 149.
        grain=noise(coord,475.,2,-905,-575)
        warp=node('TexNoise',(-1100,575))
        link(coord,warp.inputs['Vector']);warp.inputs['Scale'].default_value=121.
        warp.inputs['Detail'].default_value=2.
        v=node('VectorMath',(-861,586));v.operation='MULTIPLY_ADD'
        link(warp.outputs['Color'],v.inputs[0]);v.inputs[1].default_value=(.0042,)*3
        link(coord,v.inputs[2])
        stone=node('TexVoronoi',(-674,485));stone.feature='F1';stone.distance='EUCLIDEAN'
        stone.inputs['Scale'].default_value=scale
        link(v.outputs[0],stone.inputs['Vector'])
        # Fractured chips with a band of cement between neighbouring fragments.
        # The cell edge clips off the round corners from the initial distance mask.
        stone.voronoi_dimensions='2D'
        border=node('TexVoronoi',(-676,877));border.voronoi_dimensions='2D'
        border.feature='DISTANCE_TO_EDGE';border.inputs['Scale'].default_value=scale
        link(v.outputs[0],border.inputs['Vector'])
        edges=ramp(border.outputs['Distance'],[(.050,(0.,)*3),(.095,(1.,)*3)],-390,880)
        circles=ramp(stone.outputs['Distance'],[(.481,(1.,)*3),(.563,(0.,)*3)],-391,578)
        mask=mix(1.,edges,circles,-51,641,'MULTIPLY')
        chips=ramp(stone.outputs['Color'],[
            (.11,scaled(.255)),(.29,(.335,.217,.118) if pale else scaled(.545)),
            (.36,scaled(.79)),(.43,(.473,.368,.219) if pale else scaled(.613)),
            (.505,scaled(1.46)),(.645,scaled(1.11)),(.815,scaled(.425))],-391,305)
        base=ramp(grain,[(.28,scaled(.79)),(.62,scaled(1.075)),(.76,scaled(.58))],-391,-154)
        color=mix(mask,base,chips,-54,307)
        roughvar=noise(coord,3.6,5,-889,-180)
        roughtex=ramp(roughvar,[(.22,(rough-.06,)*3),(.78,(rough+.077,)*3)],-29,-45)
        link(roughtex,bs.inputs['Roughness'])
        emboss(grain,.095,.00012)
    elif wear in ('slat','wood'):
        vector=stretched((1.,.048,1.6) if wear=='slat' else (1.,1.,.073),(-1025,223))
        fine=noise(vector,84.,3,-716,45)
        tint=noise(vector,11.2,3,-724,401)
        color=ramp(mix(.36,fine,tint,-478,250),
                   [(.21,scaled(.50)),(.36,scaled(.84)),(.55,scaled(1.04)),(.77,scaled(1.19))],-208,210)
        emboss(fine,.17,.00034)
    else:
        tex=noise(coord,{'clay':121.,'paint':163.,'metal':230.,'stone':75.}[wear],3,-766,-101)
        broad=noise(coord,3.5,5,-766,365)
        w={'clay':.25,'paint':.085,'metal':.16,'stone':.37}[wear]
        color=ramp(mix(.52,tex,broad,-419,264),[(.28,scaled(1-w)),(.62,scaled(1+w*.5))],-100,221)
        emboss(tex,.15 if wear!='metal' else .07,.0006 if wear!='metal' else .00016)
    link(color,bs.inputs['Base Color'])
    return mat

def palette():
    m={}
    def put(k,*args,**kwargs):
        m[k]=finish(*args,**kwargs)
    put('tile','米黄水磨石',(.650,.535,.351),.172,wear='cream',coat=.20)
    put('black','花岗石嵌带',(.056,.055,.054),.236,wear='basalt',coat=.185)
    put('sill','深色磨光压边',(.030,.029,.032),.235,.045,wear='stone',coat=.23)
    put('line','水磨石细分格',(.144,.114,.076),.46,.12)
    put('lime','暖白粉墙',(.773,.783,.738),.77,wear='paint')
    put('shadow','凹口背面',(.021,.016,.012),.83)
    put('bed','砖缝',(.222,.151,.118),.86)
    for i,col in enumerate([(.528,.211,.118),(.567,.241,.136),(.519,.199,.103),
                            (.463,.176,.098),(.602,.274,.158),(.485,.201,.126)]):
        put('brick'+str(i),'陶红面砖 '+str(i+1),col,.54,wear='clay')
    for i,col in enumerate([(.526,.386,.238),(.558,.411,.258),(.51,.368,.219),(.54,.395,.26)]):
        put('batten'+str(i),'白橡木格条 '+str(i+1),col,.55,wear='slat')
    put('wood','深色门套',(.074,.030,.015),.39,.04,wear='wood',coat=.16)
    put('door','胡桃木门板',(.121,.045,.021),.41,wear='wood',coat=.1)
    put('iron','锻铁竖条',(.036,.032,.029),.34,.55,wear='metal')
    put('rail','棕铜压顶',(.087,.050,.035),.296,.49,wear='metal',coat=.12)
    put('leaf','三瓣铸花',(.076,.060,.045),.356,.52,wear='metal')
    put('vein','花脉',(.124,.084,.054),.325,.63)
    put('al','米白烤漆铝',(.720,.750,.727),.287,.17,coat=.22)
    put('edge','窗槽密封胶',(.024,.022,.022),.58)
    put('steel','发纹不锈钢',(.34,.331,.298),.28,.71)
    put('jade','窗下磨砂夹胶',(.148,.214,.197),.30,.05,coat=.33)
    put('pane','庭树反射',(.069,.112,.099),.103,.31,coat=.44)
    put('felt','暗帘',(.113,.122,.109),.74)
    put('glass','通透窗玻璃',(.349,.45,.413),.12,.04,coat=.21)
    glass=m['glass']
    bs=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Alpha'].default_value=.276
    glass.diffuse_color=(.349,.45,.413,.276)
    glass.surface_render_method='DITHERED';glass.use_transparency_overlap=False
    put('green','珐琅绿班牌',(.014,.146,.077),.36,.07,coat=.24)
    put('label','牌边象牙白',(.855,.838,.700),.44,.11)
    put('light','日光灯管',(.863,.934,.915),.26,.03,glow=.34)
    put('end','灯脚',(.747,.646,.436),.50)
    put('mat','门口红毯',(.444,.027,.024),.83,wear='paint')
    put('pipe','象牙白雨管',(.646,.621,.551),.46)
    return m
