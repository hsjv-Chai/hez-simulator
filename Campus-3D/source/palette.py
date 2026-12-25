"""Physically based surface palette. Calibrated tints use the source maps'
luminance and OpenGL normals. No video pixels are used as texture images."""
from pathlib import Path
import math,bpy
root=Path(__file__).resolve().parent.parent
DB={}
def mat(key,name,color,r=.62,m=0,**kw):
    DB[key]=dict(name=name,color=color,r=r,m=m,**kw)
def palette(rows):
    for row in rows.strip().splitlines():
        bits=row.split()
        if bits:mat(*bits[:3],*map(float,bits[3:]))
palette("""
stone 石灰岩·浅米 d9cbb6 .69
coping 预制混凝土·压顶 b6aea2 .68
cap 压顶·银灰 c9c2b5 .5
ivory 象牙白·窗框 e9e4d9 .34 .17
header 泛水·粉白 e1d7c5 .57
reveal 窗套·米灰 b8ac9b .71
gutter 檐沟 77726a .63
ridge 深灰·瓦脊 54504b .71
gymRidge 铝镁锰·折边 72848b .41 .48
gymRoof 体育馆·蓝灰金属 6a767c .48 .4
pipe 雨水管 c5c0b4 .47 .24
iron 深色烤漆 302f2d .41 .57
rail 栏杆·深棕铁 493c34 .52 .53
vent 百叶·灰棕 998b7e .55 .29
filter 机组·散热片 353a3b .84
ac 外机·米灰 cccac2 .54 .15
acLabel 铭牌·孔蓝 587b84 .46 .5
alu 铝合金 a8afb1 .37 .65
darkMetal 阳极氧化铝 465056 .4 .58
steel 不锈钢 b0b7b7 .29 .81
brass 黄铜旧化 b99960 .36 .69
gold 金色字·拉丝 dcaf62 .36 .73
letter 仿铜字·深色 574834 .39 .73
gateText 石刻填字 544738 .69
recess 窗框·暗部 242528 .81
greyGlaze 中空玻璃·浅灰 5a6869 .213 .39
graphite 窗框·石墨灰 525758 .33 .32
faint 玻璃·浅中性 66767b .241 .39
shadeLight 卷帘·灰白 929c9a .53 .06
shadeWarm 卷帘·暖白 a49e95 .571 .058
glass 幕墙·蓝灰 3e5058 .182 .42
glassG 推窗·绿灰 415551 .25 .35
glassP 推窗·浅灰 6b7474 .26 .33
glassB 推窗·水蓝 455963 .225 .42
glassD 玻璃·暗面 202b33 .237 .4
wallGlass 玻璃·热反射 314550 .13 .58
curtain 窗帘·暖白 a49f92 .37 .2
blinds 百叶帘·米灰 848981 .415 .17
shutter 翻板帘·青绿 56766e .45 .3
bluePanel 靛蓝·面板 2b455b .49
seam 石材分缝 b6a999 .71
joint 接缝 67615a .72
stepEdge 细石压条 c9c4bb .64
poolGutter 水槽·内侧 302f2b .68
poolEdge 花岗岩·湿面 554f46 .28
poolLip 池畔·压边 736f65 .22
nozzle 喷头·旧铜 a29466 .31 .64
drip 滴水痕 978f7d .49
damp 水渍 5b5948 .59
wallEdge 毛石压顶 948475 .79
swimRoof 拱顶·灰银 9a9b99 .46 .25
swimEdge 铝板·灰线 787d7b .51 .31
roofGlass 天窗·烟灰 454849 .27 .52
canvasL 膜结构·亮面 e7e7e5 .59
seatA 座椅·雾蓝 6f95a5 .57
seatB 座椅·乳白 e3dfd3 .59
blueCloth 防雨棚·蓝 35598b .68
frost 白色弧顶·半哑光 d5d9d6 .37 .15
hallRoof 浅灰压型屋面 c9c4b5 .44 .33
kerbLine 路面·米白 b2a886 .76
hair 比例人·头发 2a211d .61
skin 比例人·肤色 c69472 .55
skinB 比例人·肤色浅 dca987 .58
shirtWhite 运动服·白 e6e5e1 .76
shirtGray 运动服·灰 959aa1 .76
shirtBlue 运动服·蓝 517b9e .79
navy 运动服·藏青 1e2d41 .77
slate 运动服·灰蓝 415462 .77
shoe 运动鞋·红 a44c3c .77
carGlass 车窗·烟蓝 2c3e46 .154 .52
alBronze 门框·铜棕 674b39 .41 .3
vestibule 门厅·透射玻璃 809099 .118 .052
towerSpandrel 幕墙·层间带 38434b .31 .28
hill1 山脊·近 667a6c .96
hill2 山脊·中 75868b .96
hill3 山脊·远 859294 .96
plinth 模型底座·深碳 333a3b .39 .26
trim 模型底座·黄铜 af8d56 .39 .77
studioPaper 展台·漫射灰 d3d3c9 .891
officeGlass 幕墙·冷灰 485560 .29 .46
balcony 阳台·灰蓝 738189 .26 .46
cityGlass 铝窗·蓝灰 5c6a71 .31 .38
districtCoping 周边屋顶·蓝色压顶 567d98 .44 .22
solar 光伏·硅蓝 2e394d .25 .43
whiteLine 场地线·白 e9e7dd .75
softLine 旧涂料·白 d7d1bf .73
yellow 交通黄 e8bb55 .73
scarlet 红漆 b83d32 .44 .2
red 红色织物 bf372d .68
ochre 细线·赭黄 c59156 .65
net 球网·白灰 bfc3c1 .68
fence 包塑围网 36574b .57 .2
paleBlue 灰蓝面板 afc4c6 .44
canvas 膜结构·暖白 e3e1da .59
canvasD 膜结构·背阴 c6c8c6 .56
canvasEdge 膜结构·接缝 c9c5bc .6
truss 白色氟碳漆 e2e1db .43 .24
pole 镀锌灯杆 aaaea9 .39 .55
lamp 灯罩 ede7c8 .26
rubber 轮胎 1e2121 .86
black 黑色漆 171c23 .29 .2
wood 木纹·暖棕 926343 .68
bark 深褐·树枝 544435 .86
soil 种植土 514130 .89
paleRock 白石 bfb5a2 .64
""")
TEX={'brick_wall_001':.089,'clean_asphalt':.061,'concrete_floor_03':.213,'concrete_pavement':.183,'concrete_wall_004':.17,'granite_tile':.078,'grass_ground':.122,'grey_roof_tiles':.114,'japanese_camphor_bark':.269,'leafy_grass':.247,'red_bricks_04':.063,'rubberized_track':.073,'white_plaster_02':.248}
def pbr(key,name,color,source,sz=2.4,normal=.44,amount=.46,rough=.71,weather=0):
    mat(key,name,color,rough,image=source,sz=sz,normal=normal,amount=amount,weather=weather)
pbr('brick','面砖·暖陶','bc8672','red_bricks_04',(2.34,2.23),.498,.632,.68,.164)
pbr('redTile','面砖·赤陶','a87561','red_bricks_04',(2.16,2.13),.56,.724,.71,.124)
pbr('rose','面砖·浅红','b9927f','red_bricks_04',(1.97,2.12),.42,.49,.61,.119)
pbr('oldBrick','褐色砖墙','93604b','brick_wall_001',1.14,.39,.33,.69,.16)
pbr('sandBrick','西区·浅色面砖','c3b4a0','red_bricks_04',(1.88,1.96),.3,.32,.65,.08)
pbr('whBrick','西区·灰面砖','9e9688','red_bricks_04',(1.88,1.96),.3,.33,.65,.15)
pbr('sandstone','砂岩·米色','bda997','concrete_wall_004',3,.28,.36,.66)
pbr('wall','白灰泥','d8d3c9','white_plaster_02',1.7,.28,.23,.78,.11)
pbr('plaster','灰泥·杏色','d4c4ab','white_plaster_02',2.2,.22,.35,.78,.1)
pbr('tile','挂瓦·青灰','504b49','grey_roof_tiles',(1.91,2.88),.8,.47,.66,.14)
pbr('roof','屋面防水卷材','635f5c','concrete_floor_03',5.8,.43,.46,.77,.28)
pbr('roofLight','屋面·浅色','a49f96','concrete_floor_03',5.1,.44,.47,.76,.21)
pbr('concrete','灰混凝土','99968e','concrete_wall_004',3.3,.48,.64,.8,.24)
pbr('gateStone','刻石·米灰','b5a997','concrete_wall_004',2.12,.48,.41)
pbr('step','踏步·花岗岩','bcb3a4','concrete_floor_03',2.55,.38,.29,.72,.14)
pbr('granite','铺装·灰石','a49d90','granite_tile',2.54,.38,.32,.69,.16)
pbr('square','广场·大理石','bdb5a7','granite_tile',2.44,.46,.32,.62,.21)
pbr('tilePale','广场·浅砖','c4bcb0','granite_tile',2.44,.46,.32,.68,.16)
pbr('tileDull','广场·暗砖','b3ab9e','granite_tile',2.44,.46,.32,.61,.19)
pbr('path','人行道·水泥砖','b2a998','concrete_pavement',1.95,.48,.39,.78,.22)
pbr('road','细沥青','565759','clean_asphalt',2.84,.39,.57,.78,.19)
pbr('yard','混凝土场地','938f82','concrete_floor_03',4.4,.34,.45,.76,.25)
pbr('waterWall','滴水壁·湿石','807565','concrete_wall_004',(1.5,4.7),.74,.89,.53,.29)
pbr('stoneRock','天然毛石','856f57','concrete_wall_004',.92,.75,.86,.72,.45)
pbr('taiRock','泰山石','645442','concrete_floor_03',.72,.88,.86,.52,.45)
pbr('track','塑胶·绛红','a25648','rubberized_track',2.28,.36,.56,.81,.22)
pbr('court','球场·墨绿','517061','rubberized_track',2.67,.44,.54,.74,.21)
pbr('courtB','球场·松绿','62867c','rubberized_track',2.67,.41,.52,.74,.18)
pbr('courtR','球场·砖红','9e6154','rubberized_track',2.67,.54,.43,.72,.17)
pbr('pine','树皮·香樟','605346','japanese_camphor_bark',2.2,.6,.66,.84,.3)
pbr('grass','园区·草坪','727940','leafy_grass',2.68,.65,.65,.9,.37)
pbr('roughGrass','草地·林下','62633d','grass_ground',2.9,.6,.83,.89,.45)
pbr('pitch','天然草场','728044','grass_ground',3.57,.56,.59,.9,.39)
pbr('pitchL','草场·条带','79844b','grass_ground',3.57,.51,.6,.89,.39)
mat('water','池水·浅纹','474636',.208,.047,liquid=1)
mat('pond','湖水·深绿','243f36',.19,.20,liquid=2)
mat('river','远景·江面','677f84',.313,.073,liquid=2)
mat('polished','水滴·镜面不锈钢','e0ded6',.112,.963,liquid=4)
mat('mirrorRock','不锈钢·锤面','b7b6b1',.267,.895,liquid=3)
for i,col in enumerate(['425728','52662a','6a7733','768339','879440','3d5d34','5b7638','708445','869449','a4a54a','364528','425834','686d2d','973f36','b65949','bec45f','e4b748','8b594c','ccd2a9','dfc0b3']):
    mat('leaf%d'%i,'叶片 · %02d'%i,col,.61,leaf=True)
for i,col in enumerate(['ba4435','e7bb47','e4d3b1','b24466','e79d95','a2697b']):
    mat('petal%d'%i,'花瓣 · %02d'%i,col,.66)
for i,col in enumerate(['dbdcdb','17212d','515459','b1aca0','a53b33','959994','edece6','344859']):
    mat('car%d'%i,'汽车漆 · %02d'%i,col,.231,.38)
for i,col in enumerate(['b5ad9f','bfb8ad','cec4b5','969998','a99d8e','9d9390','b5a590','aaa697','817b75','d7d5cb']):
    mat('city%d'%i,'周边墙体 · %02d'%i,col,.73)
def linear(s):
    def cv(channel):
        x=int(channel,16)/255.
        return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
    return (*[cv(s[i:i+2]) for i in [0,2,4]],1.)
CACHE={};IMAGES={}
def loaded(key):
    if key in CACHE:return CACHE[key]
    spec=DB[key];color=linear(spec['color'])
    m=bpy.data.materials.new(spec['name'])
    m.diffuse_color=color;m.roughness=spec['r'];m.metallic=spec['m'];m.use_nodes=True
    m['key']=key
    tree=m.node_tree;nodes=tree.nodes;link=tree.links.new
    bs=nodes.get('Principled BSDF');bs.location=(500,210)
    out=nodes.get('Material Output');out.location=(1100,180)
    def node(id,x,y,label=''):
        nd=nodes.new('ShaderNode'+id);nd.location=(x,y);nd.label=label;return nd
    def put(v,sk):
        if isinstance(v,bpy.types.NodeSocket):link(v,sk)
        else:sk.default_value=v
    def mathnode(op,x,y,*args):
        nd=node('Math',x,y);nd.operation=op
        for j,v in enumerate(args):put(v,nd.inputs[j])
        return nd.outputs[0]
    def multiply(x,y,a,b):
        nd=node('MixRGB',x,y);nd.blend_type='MULTIPLY';nd.inputs[0].default_value=1.
        put(a,nd.inputs[1]);put(b,nd.inputs[2])
        return nd.outputs[0]
    def noise(obj,x,y,scale,detail=4,dist=0.):
        no=node('TexNoise',x,y)
        no.inputs['Scale'].default_value=scale;no.inputs['Detail'].default_value=detail
        no.inputs['Roughness'].default_value=.62;no.inputs['Distortion'].default_value=dist
        put(obj,no.inputs['Vector'])
        return no.outputs[0]
    rough=spec['r']
    def bump(val,x,y,strength,distance):
        b=node('Bump',x,y)
        b.inputs['Strength'].default_value=strength;b.inputs['Distance'].default_value=distance
        put(val,b.inputs['Height']);return b.outputs[0]
    if 'image' in spec:
        tex=spec['image'];sz=spec['sz']
        sx,sy=sz if isinstance(sz,tuple) else (sz,sz)
        coords=node('TexCoord',-1300,310);mp=node('VectorMath',-1070,350);mp.operation='MULTIPLY'
        put(coords.outputs['UV'],mp.inputs[0]);mp.inputs[1].default_value=(1./sx,1./sy,1.)
        def bitmap(kind,y):
            key=tex+'_'+kind
            if key not in IMAGES:
                im=bpy.data.images.load(str(root/'textures'/(key+'.jpg')),check_existing=True)
                if kind!='color':im.colorspace_settings.name='Non-Color'
                IMAGES[key]=im
            nd=node('TexImage',-830,y,kind);nd.image=IMAGES[key]
            put(mp.outputs[0],nd.inputs['Vector']);return nd.outputs[0]
        a=spec['amount']
        shading=mathnode('MULTIPLY_ADD',-486,543,bitmap('color',560),a/TEX[tex],1.-a)
        color=multiply(-245,500,color,shading)
        rough=mathnode('MULTIPLY_ADD',-240,125,bitmap('rough',185),.27,rough-.165)
        normal=node('NormalMap',-260,-138);normal.inputs[0].default_value=spec['normal']
        put(bitmap('nor',-173),normal.inputs[1]);put(normal.outputs[0],bs.inputs['Normal'])
        if spec.get('weather',0)>0:
            w=spec['weather']
            mod=mathnode('MULTIPLY_ADD',-68,-425,noise(coords.outputs['Object'],-414,-453,.278,4,.21),w*3,1.-w*1.5)
            color=multiply(163,460,color,mod)
    if key=='poolEdge':
        xyz=node('NewGeometry',-1334,-141).outputs['Position']
        streaks=node('VectorMath',-1117,-626);streaks.operation='MULTIPLY'
        put(xyz,streaks.inputs[0]);put((12.,12.,.492),streaks.inputs[1])
        grain=noise(streaks.outputs[0],-892,-625,1.72,5,.26)
        a=noise(xyz,-851,-1035,2.82,3,.16)
        lum=mathnode('MULTIPLY_ADD',-481,-612,grain,7.34,-3.95)
        streak=mathnode('ADD',-257,-949,lum,a)
        blend=node('MixRGB',31,-854,'池边 · 矿物水垢')
        put(streak,blend.inputs[0]);put(color,blend.inputs[1]);put((.341,.316,.244,1.),blend.inputs[2])
        color=blend.outputs[0]
        rough=mathnode('MULTIPLY_ADD',74,-514,grain,.732,.119)
        put(bump(grain,-319,-310,.35,.011),bs.inputs['Normal'])
    if key=='waterWall':
        xyz=node('NewGeometry',-1390,-939).outputs['Position']
        streak=node('VectorMath',-1130,-950);streak.operation='MULTIPLY'
        put(xyz,streak.inputs[0]);put((1.9,1.9,.18),streak.inputs[1])
        grain=noise(streak.outputs[0],-835,-1032,2.1,5,.431)
        sep=node('SeparateXYZ',-1055,-762);put(xyz,sep.inputs[0])
        # Mineral tide line and wet darkening, varying slowly along the wall.
        edge=mathnode('MULTIPLY_ADD',-646,-1041,grain,1.071,.414)
        wet=mathnode('SUBTRACT',-417,-946,edge,sep.outputs[2])
        stain=mathnode('MULTIPLY_ADD',-211,-942,wet,6.,.354)
        blend=node('MixRGB',214,-871)
        put(stain,blend.inputs[0]);put(color,blend.inputs[1])
        put(multiply(-62,-1177,color,(.264,.309,.275,1.)),blend.inputs[2])
        color=blend.outputs[0]
        rough=mathnode('MULTIPLY_ADD',44,-1428,grain,.594,.197)
    if key in ('stoneRock','taiRock'):
        grain=node('TexCoord',-1320,-902).outputs['Object']
        keyTone=noise(grain,-881,-894,3.51,6,.61)
        tone=mathnode('MULTIPLY_ADD',-503,-899,keyTone,2.871,-.416)
        color=multiply(51,-789,color,tone)
        j=bump(noise(grain,-766,-1182,49.,4,.19),-165,-1138,.643,.037)
        put(j,bs.inputs['Normal'])
    if 'liquid' in spec:
        li=spec['liquid'];ob=node('TexCoord',-1150,23).outputs['Object']
        if li==4:
            b=bump(noise(ob,-772,280,4.16,3,.17),-303,220,.143,.009)
            bs.inputs['Coat Weight'].default_value=.27
        elif li==3:
            b=bump(noise(ob,-772,280,2.24,4,.28),-303,220,.391,.168)
            bs.inputs['Coat Weight'].default_value=.16
        else:
            b=bump(noise(ob,-790,280,8.3 if li==1 else 2.5,4,.41),-321,270,.24 if li==1 else .245,.04)
            bs.inputs['IOR'].default_value=1.333
            bs.inputs['Coat Weight'].default_value=.29
            bs.inputs['Coat Roughness'].default_value=.072
        put(b,bs.inputs['Normal'])
    put(color,bs.inputs['Base Color']);put(rough,bs.inputs['Roughness']);bs.inputs['Metallic'].default_value=spec['m']
    if spec.get('leaf',False):
        # A thin translucent component provides backlight without alpha cards.
        trans=node('BsdfTranslucent',515,-441);trans.inputs[0].default_value=tuple(min(1,c*1.853) for c in color)
        mix=node('MixShader',865,-80);mix.inputs[0].default_value=.297
        put(bs.outputs[0],mix.inputs[1]);put(trans.outputs[0],mix.inputs[2]);put(mix.outputs[0],out.inputs['Surface'])
    if key in ('canvas','canvasL','canvasD'):
        # The PTFE roof transmits diffuse daylight. On its inner skin
        # use transparent BSDF so the outer layer controls the diffuse lobe.
        trans=node('BsdfTranslucent' if key!='canvasD' else 'BsdfTransparent',519,-228)
        trans.inputs[0].default_value=(.932,.945,.958,1.)
        mix=node('MixShader',878,4)
        mix.inputs[0].default_value=.839 if key=='canvasD' else .284
        put(bs.outputs[0],mix.inputs[1]);put(trans.outputs[0],mix.inputs[2]);put(mix.outputs[0],out.inputs['Surface'])
    if key=='vestibule':
        bs.inputs['Transmission Weight'].default_value=.689
        bs.inputs['IOR'].default_value=1.47
        bs.inputs['Coat Weight'].default_value=.21
    if key in ('glass','faint','greyGlaze','glassB','glassG','glassP','glassD','wallGlass'):
        bs.inputs['Coat Weight'].default_value=.48
        bs.inputs['Coat Roughness'].default_value=.12
    CACHE[key]=m
    return m
