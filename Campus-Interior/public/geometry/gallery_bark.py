# SPDX-License-Identifier: GPL-3.0-or-later
"""Small deciduous stems in winter. All input maps are packed in the release."""
import bpy

PREFIX='J11·湖廊·'
# metres above the grass. Weathering is controlled independently of fork height.
PAINT_HEIGHT = .716
WASH='树干留灰'


def surface(label, rgb, roughness):
    mat=bpy.data.materials.new(PREFIX+label)
    mat.diffuse_color=(*rgb,1.)
    mat.roughness=roughness
    if not mat.node_tree:
        mat.use_nodes=True
    bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(*rgb,1.)
    bs.inputs['Roughness'].default_value=roughness
    return mat,bs


def winter_bark(deciduous=False):
    # Smooth forks have no preferred tangent at a crotch. Project the same
    # colour and roughness in object space across the seam and under the wash.
    mat,bs=surface('老树·斑驳的涂白',(.103,.082,.065),.81)
    nt=mat.node_tree
    link=nt.links.new
    def node(kind,label,x,y):
        n=nt.nodes.new('ShaderNode'+kind)
        n.label=label
        n.location=(x,y)
        return n
    def scale(data,xyz,x,y):
        n=node('VectorMath','树皮尺度',x,y)
        n.operation='MULTIPLY'
        link(data,n.inputs[0])
        n.inputs[1].default_value=xyz
        return n.outputs[0]
    def texture(uv,layer,y):
        n=node('TexImage','原件中的树皮',-1550,y)
        n.image=bpy.data.images['japanese_camphor_bark_'+layer+'.jpg']
        if not n.image.packed_file:
            raise ValueError('Expected embedded bark')
        n.projection='BOX'
        n.projection_blend=.37
        link(uv,n.inputs['Vector'])
        return n.outputs['Color']
    def noise(vec,freq,detail,x,y):
        n=node('TexNoise','风化与斑点',x,y)
        n.hide=deciduous
        n.inputs['Scale'].default_value=freq
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.655
        link(vec,n.inputs['Vector'])
        return n.outputs['Fac']
    def calc(op,a,b,x,y,label=''):
        n=node('Math',label,x,y)
        n.operation=op
        for i,s in enumerate((a,b)):
            if hasattr(s,'node'):link(s,n.inputs[i])
            else:n.inputs[i].default_value=s
        return n.outputs[0]
    def tint(kind,weight,a,b,x,y,label=''):
        n=node('MixRGB',label,x,y)
        n.blend_type=kind
        for i,s in enumerate((weight,a,b)):
            if hasattr(s,'node'):link(s,n.inputs[i])
            else:n.inputs[i].default_value=s
        return n.outputs[0]
    def ramp(f,left,right,a,b,x,y,label):
        n=node('ValToRGB',label,x,y)
        for el,k,rgb in zip(n.color_ramp.elements,(left,right),(a,b)):
            el.position=k
            el.color=(rgb,rgb,rgb,1.)
        link(f,n.inputs[0])
        return n.outputs[0]
    p=node('TexCoord','每株局部米',-2020,70).outputs['Object']
    uv=scale(p,(1.11,1.11,1.11),-1810,680)
    base=texture(uv,'color',855)
    rough=texture(uv,'rough',1160)
    # Horizontal flecks over the darker grooves visible on both sides of the stem.
    compressed=scale(p,(1.,1.,6.),-1810,-680)
    dash=noise(compressed,32.,3.,-1550,-610)
    patches=noise(p,8.5,4.,-1545,483)
    chips=noise(p,74.,3.,-1545,-206)
    if deciduous:
        # Aged brush marks are more conspicuous than the upper boundary.
        # On the taped stem the camera side has almost no limewash left.
        paint=node('Attribute','每株留灰',-1835,1378)
        paint.attribute_name=WASH
        weather=noise(p,4.6,5.,-1545,-982)
        pores=noise(scale(p,(1.,1.,3.6),-1810,-1534),19.,3.,-1545,-1380)
        marks=ramp(pores,.513,.638,.0,1.,-1280,-1297,'裂片和横向老皮')
        scratch=ramp(dash,.563,.665,.0,1.,-1278,-856,'细皮孔')
        trunk=tint('MULTIPLY',.991,base,(.151,.212,.236,1.),-1160,883,'冷暗老皮')
        trunk=tint('MULTIPLY',marks,trunk,(.48,.41,.38,1.),-850,932,'横裂')
        stain=ramp(weather,.41,.58,.0,.47,-1197,1281,'受潮色差')
        trunk=tint('MIX',stain,trunk,(.027,.032,.026,1.),-594,953,'老斑')
        skin=tint('MIX',scratch,trunk,(.129,.113,.086,1.),-346,924,'翘边')
        # Sporadic bleached flakes sit on the high wood in 01327.
        flake=ramp(patches,.596,.68,0.,1.,-647,1416,'旧皮剥片')
        lip=ramp(pores,.352,.557,.78,.035,-370,1384,'皮孔边')
        pale=calc('MULTIPLY',flake,lip,-85,1377)
        skin=tint('MIX',pale,skin,(.119,.111,.092,1.),171,1299,'枝头灰斑')
        chips0=calc('MULTIPLY',patches,.32,-1180,448)
        chips1=calc('MULTIPLY',chips,.23,-1180,228)
        chips2=calc('MULTIPLY',weather,.28,-1180,28)
        chips3=calc('MULTIPLY',pores,.17,-1180,-164)
        grain=calc('ADD',calc('ADD',chips0,chips1,-930,330),
                   calc('ADD',chips2,chips3,-930,-32),-727,158)
        damage=ramp(grain,.427,.573,.0,.98,-443,282,'剥落的灰浆')
        wash=calc('MULTIPLY',damage,paint.outputs['Fac'],-119,248)
        z=node('SeparateXYZ','根颈',-1822,327)
        link(p,z.inputs[0])
        line=calc('ADD',calc('MULTIPLY',weather,.68,-1160,-451),
                  calc('MULTIPLY',patches,.31,-1160,-667),-853,-483)
        limit=calc('SUBTRACT',line,z.outputs['Z'],-677,-476)
        upper=ramp(calc('ADD',limit,.696,-502,-548),.382,.672,0.,1.,-277,-548,'刷痕上缘')
        bank=calc('ADD',z.outputs['Z'],calc('MULTIPLY',weather,.151,-935,-1007),-707,-991)
        root=ramp(bank,.069,.214,.19,1.,-490,-991,'泥迹')
        weight=calc('MULTIPLY',calc('MULTIPLY',upper,root,23,-434),wash,216,-126)
        chalk=tint('MIX',weight,skin,(.258,.279,.274,1.),436,639,'斑驳涂白')
        chalk=tint('MULTIPLY',marks,chalk,(.44,.34,.23,1.),693,661,'露底')
        chalk=tint('MULTIPLY',scratch,chalk,(.71,.67,.59,1.),925,715,'碎屑')
        # Fresh brushwork on the recently visited bank. The height in
        # metres is stored as 2 + height. Older trunks retain worn patches.
        fresh=ramp(calc('SUBTRACT',paint.outputs['Fac'],2.,-82,1687),.1,.3,0.,1.,132,1703,'新灰')
        edge=calc('SUBTRACT',paint.outputs['Fac'],z.outputs['Z'],367,1732)
        edge=calc('ADD',edge,calc('MULTIPLY',weather,.064,396,1882),617,1802)
        upper=ramp(calc('SUBTRACT',edge,1.76,591,2036),.253,.275,0.,1.,831,1872,'刷口')
        pale=tint('MIX',grain,(.28,.305,.294,1.),(.639,.61,.57,1.),662,1645,'润白')
        paint=tint('MULTIPLY',marks,pale,(.74,.71,.67,1.),959,1704,'薄裂')
        brushed=tint('MIX',upper,skin,paint,932,1555,'石灰浆')
        chalk=tint('MIX',fresh,chalk,brushed,1124,1113,'旧树新刷')
        mud=tint('MIX',root,(.023,.017,.011,1.),chalk,1153,751,'土痕')
        link(mud,bs.inputs['Base Color'])
        link(rough,bs.inputs['Roughness'])
        bs.inputs['Specular IOR Level'].default_value=.365
        lip=tint('ADD',.31,marks,scratch,306,-692,'卷起老皮')
        groove=tint('ADD',.46,base,lip,535,-736,'横皮孔')
        worn=tint('ADD',.56,groove,weight,781,-352,'浮灰厚度')
        bump=node('Bump','斑痕与裂纹',1073,-302)
        bump.inputs['Distance'].default_value=.0045
        bump.inputs['Strength'].default_value=.517
        link(worn,bump.inputs['Height'])
        link(bump.outputs[0],bs.inputs['Normal'])
        bs.location=(1432,732)
        next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').location=(1794,732)
        return mat
    fleck=ramp(dash,.584,.698,.0,.294,-1110,-641,'横向细斑')
    dark=tint('MULTIPLY',.983,base,(.17,.243,.271,1.),-1140,784,'湿暗树皮')
    skin=tint('MIX',fleck,dark,(.267,.215,.202,1.),-826,668,'皮孔')
    z=node('SeparateXYZ','地下暗根',-1525,72)
    link(p,z.inputs[0])
    # A wavering upper edge with distinguishable worn bark, not an overlaid sleeve.
    line=calc('MULTIPLY',patches,.44,-1295,360)
    height=calc('ADD',line,PAINT_HEIGHT-.22,-1115,362,'涂白高度')
    delta=calc('SUBTRACT',height,z.outputs['Z'],-889,362)
    normalized=calc('ADD',delta,.5,-685,362)
    below=ramp(normalized,.469,.532,0.,1.,-468,361,'刷痕边界')
    damage=calc('ADD',calc('MULTIPLY',patches,.30,-1240,-66),
                calc('MULTIPLY',chips,.70,-1240,-239),-1041,-55)
    wear=ramp(damage,.343,.622,.18,.89,-845,-42,'旧涂层')
    ground=ramp(z.outputs['Z'],0.,.162,.25,1.,-1100,-398,'根颈积土')
    alpha=calc('MULTIPLY',calc('MULTIPLY',wear,ground,-565,-70),below,-111,241)
    chalk=tint('MIX',alpha,skin,(.397,.405,.407,1.),107,471,'褪白')
    # Fade small horizontal lenticels under worn limewash.
    scuff=tint('MULTIPLY',fleck,chalk,(.67,.605,.54,1.),364,656,'横向剥落')
    link(scuff,bs.inputs['Base Color'])
    link(rough,bs.inputs['Roughness'])
    bump=node('Bump','树皮裂纹与石灰层',86,-27)
    bump.inputs['Distance'].default_value=.0062
    bump.inputs['Strength'].default_value=.61
    grain=tint('ADD',.15,skin,alpha,-166,-251)
    link(grain,bump.inputs['Height'])
    link(bump.outputs[0],bs.inputs['Normal'])
    bs.location=(626,421)
    next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').location=(940,421)
    return mat


def palette():
    mats=[winter_bark(deciduous=True)]
    for name,color,rough in (
        ('冬树·深栗梢',(.022,.014,.012),.85),
        ('冬树·旧锯口',(.021,.013,.009),.9),
        ('冬树·细芽',(.156,.087,.045),.65),
        ('冬树·残黄',(.386,.195,.035),.74),
        ('冬树·晚绿',(.222,.191,.055),.75),
        ('冬树·绷带',(.194,.195,.182),.67),
        ('冬树·束带压痕',(.132,.127,.109),.72)):
        material,_=surface(name,color,rough)
        mats.append(material)
    return mats
