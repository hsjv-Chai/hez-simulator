# SPDX-License-Identifier: GPL-3.0-or-later
"""Administrative building, conference rooms 1 and 2. A local study.

Datum at the inner west jamb. X runs along the passage towards the
display end. The windows are on the negative Y side. A fixed 2.109 m
lintel sets scale for the multiple-view fit. Do not cut a campus shell.
"""
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

from mathutils import Matrix, Vector
from kit import Shape, activate, scene, bpy
from survey_parts import Study, colour, grain, ball, cuboid, beam, tree
from survey_parts import check_views, place, require, transform
import garden_furnishings as craft
import admin_gallery as gallery

KEY='J6·会议一·'
FRAME=Matrix.Identity(4)
NOTE=('四楼两间会议室与中间走廊。第一室入口西侧门洞内边线为原点，按门高估算。沿窗、沿墙座椅可移动，'
      '遮挡处的数量及位置为估计。两处门口按连续视频复位。人物展板与墙上挂画仅保留分区与装裱。')
W,E,S,H=-.334,11.944,-7.929,3.168
L,R,N,B,Z=2.193,10.019,-2.798,-5.251,.784
MX,MY=(L+R)/2,(N+B)/2
C,D=L+.975,R-.975
DEPTH=.292
OPEN=.774
SPAN=1.548
GATE=-.273
GARDEN_PORTAL=(-.406,1.127,0.)
EDGE=1.954
RUN=7.163
WINDOWS=(1.383,4.393,7.403,10.413)
AIR=(2.931,9.017)
DISPLAY=(-6.098,-1.929)
RELIEF=(-7.434,-.373)
STEPS=tuple(-6.965+.659*i for i in range(10))
FLOOR='酒红木条地面'
TABLE='长桌与中央凹槽'
PANELS='深色显示墙'
BEVEL='木饰轮廓与装裱'
TRACK='十盏轨道灯'
LEAVES='门套和墙边开关'
SWING='已开门扇和执手'
CLOSED='闭合门扇和执手'
HINGE=(.032,-.008,0.)
WALL='四壁与门洞'
WINDOW='四组窗框和固定亮窗'
SILLS='两组窗下柜'
LIGHTS='预览采光'
X=Vector((1,0,0))
Y=Vector((0,1,0))
UP=Vector((0,0,1))

# Last column is optical roll. The sensor is 36 mm wide. Dimensions and
# optical parameters are estimates for local comparison at 1280 x 720.
LENS=746.9232*36./1280.
VIEWS=(
    ('四窗与长桌',1,(.6746,-.4383,1.6605),(2.8065,-3.2883,1.5819),.0264),
    ('入口望显示墙',11,(.9064,-.9432,1.6554),(4.3296,-1.9009,1.4599),.01154),
    ('窗边座椅',21,(1.1305,-2.5524,1.6375),(3.4512,-5.2239,1.2483),-.00228),
    ('沿窗向前',31,(2.9259,-6.7468,1.6623),(6.4526,-6.7795,1.1778),.01112),
    ('挂钟和两排椅',41,(10.4745,-6.2402,1.5704),(10.3253,-2.7198,1.0623),.039),
    ('回看入口与轨道灯',51,(7.9406,-1.4323,1.4951),(4.4161,-1.4909,.9976),-.01248),
    ('打开的门扇',61,(5.6742,-1.5089,1.5612),(2.1355,-1.5254,1.1723),-.00337),
    ('门外望向窗角',71,(.7584,.9856,1.6371),(-.601,-2.2949,1.8905),.0157),
    ('桌首与双吊灯',81,(.5999,-.3247,1.667),(1.9481,-3.6195,1.6524),.01133),
    ('显示墙与立柜',91,(5.3371,-7.1209,1.7294),(8.8588,-7.0352,1.2161),.01065),
    ('沿墙旁听席',101,(.4866,-1.2784,1.5823),(3.9114,-.5516,.937),-.0054),
    ('椅背与墙板',111,(10.4417,-3.8364,1.6207),(9.5127,-.4335,1.1405),.02486),
    ('窗下台面',121,(1.686,-6.661,1.7234),(5.1772,-7.1331,1.2113),-.00425),
    ('短廊右转',131,(.8215,1.2074,1.5687),(3.1629,-1.4742,1.5615),-.05091),
    ('门边铰链',141,(.7992,1.0921,1.6209),(.1325,-2.4043,1.5559),.01134))


def _palette():
    p={}
    def swatch(name,rgb,rough=.5,metal=0.,alpha=1.,emit=0.,tex=None):
        m=colour(KEY+name,rgb,rough,metal,alpha,emit)
        if tex:
            grain(m,*tex)
        p[name]=m
    data={
        '暖墙':((.624,.559,.459),.76),'墙缝':((.286,.223,.164),.72),
        '白墙':((.82,.823,.806),.69),'走廊砖':((.586,.516,.402),.147),
        '釉白':((.696,.731,.742),.21),'墨带':((.021,.019,.022),.276),
        '地缝':((.033,.008,.006),.761),'窗框':((.58,.562,.49),.323,.298),
        '包边':((.11,.039,.02),.332),'深边':((.032,.012,.008),.375),
        '橡木':((.526,.251,.084),.407),'饰框':((.241,.081,.027),.381),
        '木底':((.297,.109,.029),.473),'木浅':((.407,.184,.058),.547),
        '木深':((.196,.066,.023),.447),'深棕':((.101,.047,.019),.356),
        '台面':((.262,.095,.041),.327),'木口':((.337,.113,.038),.309),
        '桌芯':((.096,.028,.011),.396),'垫条':((.069,.021,.012),.403),
        '椅木':((.164,.058,.021),.289),'曲扶手':((.056,.009,.006),.235),
        '椅面':((.007,.009,.011),.379),'椅背':((.005,.007,.011),.339),
        '椅缝':((.003,.003,.004),.638),'椅边':((.031,.028,.024),.492),
        '幕面':((.019,.021,.023),.733),'幕框':((.007,.008,.009),.409),
        '浅布':((.646,.513,.393),.745),'绒帘':((.252,.175,.135),.721),
        '象牙':((.741,.697,.596),.485),'台石':((.059,.062,.065),.236),
        '哑银':((.412,.412,.392),.247,.728),'铰钢':((.271,.26,.256),.312,.69),
        '古铜':((.201,.121,.058),.294,.598),'铁脚':((.094,.089,.074),.371,.53),
        '机壳':((.694,.682,.631),.42),'空调灰':((.249,.252,.25),.434),
        '青牌':((.025,.183,.115),.473),'灯罩':((.759,.722,.577),.279),
        '灯轨':((.84,.831,.797),.325,.19),'风孔':((.074,.063,.055),.514),
        '衬纸':((.73,.676,.563),.724),'冷灰':((.237,.263,.237),.773),
        '花土':((.027,.016,.007),.812),'棕枝':((.097,.052,.025),.746),
        '白陶':((.708,.663,.57),.289),'花器':((.008,.009,.009),.253)}
    for k,a in data.items():
        swatch(k,*a)
    swatch('窗纱',(.789,.715,.583),.682,0.,.413)
    swatch('窗玻璃',(.491,.621,.681),.203,.04,.104)
    swatch('框玻璃',(.548,.563,.585),.148,.239,.134)
    swatch('天光',(.743,.865,.975),.857,0.,1.,.146)
    # A distant bright sky in the glass, with the indirect part supplied
    # by the local rectangular lights. Avoid double lighting the interior.
    nt=p['天光'].node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    lp=nt.nodes.new('ShaderNodeLightPath')
    lp.location=(-736,-206)
    reflected=nt.nodes.new('ShaderNodeMath')
    reflected.operation='MULTIPLY_ADD'
    reflected.location=(-513,-226)
    nt.links.new(lp.outputs['Is Glossy Ray'],reflected.inputs[0])
    reflected.inputs[1].default_value=4.19
    reflected.inputs[2].default_value=.146
    sky=nt.nodes.new('ShaderNodeMath')
    sky.operation='MULTIPLY_ADD'
    sky.location=(-295,-167)
    nt.links.new(lp.outputs['Is Camera Ray'],sky.inputs[0])
    sky.inputs[1].default_value=18.71
    nt.links.new(reflected.outputs[0],sky.inputs[2])
    nt.links.new(sky.outputs[0],bs.inputs['Emission Strength'])
    screen=next(n for n in p['幕面'].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    screen.inputs['Specular IOR Level'].default_value=.229
    swatch('灯板',(.847,.812,.748),.371,0.,1.,1.83)
    swatch('门楣',(.427,.183,.057),.486,tex=(41,.00031,.152,(.068,1.,1.)))
    for i,k in enumerate((.711,.879,.941,1.,1.047,1.151)):
        swatch('地板'+str(i),(.084*k,.017*k,.013*k),.306,
               tex=(44,.00046,.26,(1.,.057,.471)))
    for k in ('椅面','椅背','椅边','白墙','暖墙','绒帘','浅布','窗纱','走廊砖',
              '幕面','台石','花土','棕枝','木底','木浅','木深','饰框','橡木',
              '木口','台面','桌芯','包边','深边','椅木','曲扶手','冷灰'):
        if k in ('椅面','椅背','椅边'):
            grain(p[k],427,.00034,.209)
            craft._finish(p[k],.212,.372)
        elif k in ('绒帘','浅布','窗纱'):
            grain(p[k],177,.00041,.464,(1.,1.,.195))
        elif k in ('暖墙','幕面','白墙','走廊砖','台石','冷灰'):
            if k=='走廊砖':
                grain(p[k],236,.00017,.269)
                craft._finish(p[k],.421,.131)
            else:
                grain(p[k],107,.00031,.105 if k!='台石' else .413)
        elif k in ('棕枝','花土'):
            grain(p[k],49,.001,.429)
        else:
            direction=((1.,.053,1.) if k in ('木浅','木深','木底','饰框','曲扶手')
                       else (.059,1.,1.) if k in ('台面','桌芯','木口') else (1.,1.,.082))
            strength=.115 if k=='橡木' else .173 if k in ('台面','桌芯') else .291
            grain(p[k],49,.00036,strength,direction)
            craft._finish(p[k],.212,.268)
    craft._greenery(KEY,p)
    return p


def floor(st,p):
    g=Shape()
    cuboid(g,W,S,-.081,E,0.,-.012,p['地缝'])
    rng=Random(53047)
    n=126
    pitch=(E-W)/n
    for j in range(n):
        x=W+(j+.5)*pitch
        a=S
        while a<-.001:
            b=min(0.,a+(rng.uniform(.24,1.018) if a==S else 1.137))
            if b-a>.004:
                g.box(x,(a+b)/2,-.006,pitch-.00142,b-a-.0018,.012,
                      p['地板'+str(rng.choice((0,1,2,2,3,3,4,4,5)))])
            a=b
    st.add('地面',FLOOR,g)
    g=Shape()
    # Two columns of speckled stone with dark perimeter strips. The short
    # return stops at the west doorway. Do not bridge to the garden study.
    cuboid(g,GATE-1.183,DEPTH,-.073,RUN,EDGE,-.008,p['墙缝'])
    g.box(SPAN/2,DEPTH/2,-.004,SPAN,DEPTH,.008,p['墨带'])
    for j in range(-3,12):
        a=max(GATE-1.183,.014+j*.633)
        b=min(RUN,.014+(j+1)*.633)
        for y,v,key in ((DEPTH,.483,'墨带'),(.483,1.124,'走廊砖'),
                        (1.124,1.765,'走廊砖'),(1.765,EDGE,'墨带')):
            g.box((a+b)/2,(y+v)/2,-.004,b-a-.0018,v-y-.0018,.008,p[key])
    g.box(GATE-.133,1.127,.004,.266,.827,.008,p['墨带'])
    st.add('门前短廊','黑边地砖及门槛',g)


def _panelling(g,p):
    # Shallow reveals between acoustic wall panels and dark baseboards.
    for a,b in ((W,-.103),(SPAN+.111,5.694),(6.589,E)):
        n=max(1,round((b-a)/.623))
        for j in range(n):
            for z,h in ((.134,.521),(.655,.117),(.772,1.714),(2.486,.124),(2.61,.428)):
                g.box(a+(j+.5)*(b-a)/n,-.012,z+h/2,(b-a)/n-.0026,.024,h-.0023,p['暖墙'])
        for z,h in ((.07,.14),(H-.071,.142)):
            g.box((a+b)/2,-.019,z,b-a,.043,h,p['深边'])
    # Dark vertical return over the two leaves.
    g.box(SPAN*.5,-.013,2.688,SPAN,.026,.962,p['深边'])
    for j in range(24):
        g.box(SPAN*(j+.5)/24.,-.031,2.683,SPAN/24.-.004,.013,.935,p['深棕'])
    for x,t,ranges in ((W,1,((S,0.),)),(E,-1,((S,DISPLAY[0]),(DISPLAY[1],0.)))):
        for a,b in ranges:
            n=round((b-a)/.612)
            for j in range(n):
                for z,h in ((.13,.525),(.655,.113),(.768,1.751),(2.519,.123),(2.642,.397)):
                    g.box(x+t*.011,a+(j+.5)*(b-a)/n,z+h/2,.022,
                          (b-a)/n-.0024,h-.0025,p['暖墙'])
        for z,h in ((.073,.146),(H-.072,.144)):
            g.box(x+t*.02,S/2,z,.042,-S,h,p['深边'])
    for x,y in ((W+.045,-.046),(W+.044,S+.041),(E-.051,-.051),(E-.051,S+.051)):
        g.box(x,y,H/2,.096,.095,H,p['深边'])
    # Central piers hold the clock and the smaller frame between the windows.
    for y,sign in ((-.104,-1),(S+.104,1)):
        g.box(6.145,y,H/2,.892,.209,H,p['深边'])
        g.box(6.145,y+sign*.11,H/2,.675,.021,H-.338,p['暖墙'])
    for x in (W+.269,E-.281):
        g.box(x,S+.096,H/2,.432,.19,H,p['暖墙'])
    for t in (-.369,S+.363):
        g.box(E-.116,t,H/2,.231,.571,H-.241,p['暖墙'])


def walls(st,p):
    g=Shape()
    for a,b,z in ((W,-.094,0.),(-.094,SPAN+.094,2.207),(SPAN+.094,E,0.)):
        cuboid(g,a,0.,z,b,DEPTH,H,p['墙缝'])
    cuboid(g,W-.127,S,-.072,W,0.,H,p['墙缝'])
    cuboid(g,E,S,-.072,E+.171,0.,H,p['墙缝'])
    prev=W
    for x in WINDOWS:
        cuboid(g,prev,S-.187,0.,x-.877,S,H,p['暖墙'])
        cuboid(g,x-.877,S-.187,0.,x+.877,S,.891,p['暖墙'])
        cuboid(g,x-.877,S-.187,2.994,x+.877,S,H,p['暖墙'])
        prev=x+.877
    cuboid(g,prev,S-.187,0.,E,S,H,p['暖墙'])
    for z,h in ((.068,.136),(H-.085,.17)):
        g.box((W+E)/2,S+.042,z,E-W,.127,h,p['深边'])
    _panelling(g,p)
    st.add('室内围护',WALL,g)
    g=Shape()
    low,high=.848,3.031
    a,b=DISPLAY
    g.box(E-.041,(a+b)/2,(low+high)/2,.083,b-a,high-low,p['幕框'])
    g.box(E-.083,(a+b)/2,(low+high)/2,.015,b-a-.055,high-low-.05,p['幕面'])
    for z,h in ((.472,.688),(.084,.125)):
        g.box(E-.039,(a+b)/2,z,.078,b-a,h,p['深边'])
    st.add('室内围护',PANELS,g)


def doorway(st,p):
    g=Shape()
    # Two leaves. The garden-side leaf turns into the room. The other
    # leaf bears the bilingual room label visible from the passage.
    for x in (-.038,SPAN+.047):
        g.box(x,DEPTH/2+.012,1.069,.113 if x<0 else .095,DEPTH+.014,2.138,p['橡木'])
        g.box(x,DEPTH+.02,1.101,.13,.044,2.202,p['橡木'])
    for a,b in ((-.106,-.034),(SPAN+.002,SPAN+.113)):
        g.box((a+b)/2,-.021,1.101,b-a,.044,2.202,p['橡木'])
    g.box(SPAN/2,DEPTH/2,2.158,SPAN+.21,DEPTH+.044,.098,p['门楣'])
    for y in (-.026,DEPTH+.023):
        g.box(SPAN/2,y,2.163,SPAN+.223,.031,.109,p['门楣'])
    for z in (.231,1.413,1.862):
        g.rod((.032,-.008,z-.057),(.032,-.008,z+.057),.009,p['铰钢'],12)
        g.box(.021,.019,z,.007,.045,.097,p['哑银'])
        for dz in (-.027,0.,.027):
            g.rod((.024,.019,z+dz),(.027,.019,z+dz),.004,p['铁脚'],8)
        g.box(.024,-.006,z,.025,.021,.083,p['铰钢'])
    g.box(1.894,-.034,1.229,.152,.031,.091,p['象牙'])
    for dx in (-.035,.035):
        g.box(1.894+dx,-.053,1.23,.059,.018,.064,p['釉白'])
    g.box(2.444,DEPTH+.031,1.454,.086,.024,.087,p['象牙'])
    g.box(2.444,DEPTH+.044,1.454,.052,.013,.066,p['釉白'])
    g.box(W+.029,-1.625,.536,.018,.089,.092,p['釉白'])
    for offset in (-.016,.016):
        g.box(W+.039,-1.625+offset,.54,.005,.008,.017,p['铁脚'])
    st.add('双扇门',LEAVES,g)

    g=Shape()
    g.box(OPEN*1.5,.028,1.055,OPEN-.008,.057,2.085,p['橡木'])
    g.box(OPEN+.013,.062,1.056,.021,.012,2.092,p['包边'])
    for w,d,r,y,m in ((.311,.105,.014,.066,'古铜'),(.301,.096,.012,.069,'青牌')):
        xy=craft._round(w,d,r)
        g.shell([(1.16+x,.055,1.916-z) for x,z in xy],
                [(1.16+x,y,1.916-z) for x,z in xy],p[m])
    gallery.room_plate(g,p,1,1.16,.069,1.916)
    for sign in (-1,1):
        g.box(OPEN+.069,.027+sign*.033,.984,.052,.013,.188,p['哑银'])
        g.rod((OPEN+.069,.027,1.021),(OPEN+.069,.027+sign*.09,1.021),.017,p['铰钢'])
        g.rod((OPEN+.058,.027+sign*.089,1.021),(OPEN+.196,.027+sign*.089,1.021),.012,p['哑银'])
    st.add('双扇门',CLOSED,g,(SPAN-.004,.028,0.))

    # The aisle and the reverse views agree on the outer edge near
    # (-.187,-.756). Give the open leaf and its lever their own pivot.
    g=Shape()
    g.box(0.,-.3815,1.061,.046,.763,2.087,p['橡木'])
    for z in (.231,1.413,1.862):
        g.box(.024,-.018,z,.007,.058,.097,p['哑银'])
        for dz in (-.027,0.,.027):
            g.rod((.027,-.023,z+dz),(.03,-.023,z+dz),.004,p['铁脚'],8)
    for sign in (-1,1):
        g.box(sign*.028,-.692,.983,.013,.055,.192,p['哑银'])
        g.rod((0.,-.69,1.019),(sign*.091,-.69,1.019),.017,p['铰钢'])
        g.rod((sign*.09,-.705,1.019),(sign*.09,-.56,1.019),.011,p['哑银'])
        g.rod((sign*.034,-.692,.948),(sign*.037,-.692,.948),.011,p['铰钢'],9)
    st.add('双扇门',SWING,transform(g,place(HINGE[0]-.0225,HINGE[1]-.0158,0.)),
           HINGE,angle=-.281)


def _wainscot(g,p,a,b,y,sign):
    # The return has a much narrower module than the interior panels.
    # Opposite views give about .19 m spacing and .29 m per full course.
    joints=[a]+[.174+.19*j for j in range(int(a/.19)-3,int(b/.19)+2) if a+.007<.174+.19*j<b-.007]+[b]
    for t,r in zip(joints,joints[1:]):
        for z,h in ((.086,.126),(.212,.301),(.513,.291),(.804,.29),(1.094,.279)):
            g.box((t+r)/2,y+sign*.009,z+h/2,r-t-.0016,.019,h-.0017,p['釉白'])
    for z,h in ((.043,.086),(1.384,.023)):
        g.box((a+b)/2,y+sign*.015,z,b-a,.031,h,p['墨带'])


def _gate(g,p):
    # Near wall of the cross-passage and the leaf visible from the glass
    # partition. The opening is about .83 m clear. Only this reveal and
    # the visible return are backed by the continuous camera move.
    west=GATE-.264
    for a,b,z in ((DEPTH,.714,0.),(.714,1.54,2.061),(1.54,EDGE,0.)):
        cuboid(g,west,a,z,GATE,b,2.757,p['白墙'])
    for y in (.678,1.576):
        g.box(GATE-.133,y,1.063,.286,.077,2.126,p['橡木'])
        for x in (west-.018,GATE+.012):
            g.box(x,1.127+(y-1.127)*1.044,1.089,.034,.128,2.178,p['橡木'])
            g.box(x-.012,1.127+(y-1.127)*1.169,1.089,.017,.013,2.178,p['门楣'])
    g.box(GATE-.133,1.127,2.105,.284,1.003,.092,p['门楣'])
    for x in (west-.018,GATE+.012):
        g.box(x,1.127,2.121,.033,1.073,.123,p['橡木'])
    for a,b in ((DEPTH,.604),(1.649,EDGE)):
        n=max(1,round((b-a)/.19))
        for j in range(n):
            for i in range(5):
                g.box(west-.011,a+(j+.5)*(b-a)/n,.202+i*.259,
                      .021,(b-a)/n-.0016,.2575,p['釉白'])
        g.box(west-.017,(a+b)/2,1.376,.034,b-a,.023,p['墨带'])
    g.box(west-.018,.477,1.448,.034,.086,.086,p['象牙'])
    g.box(west-.039,.477,1.448,.014,.034,.031,p['釉白'])
    for side in (-1,1):
        g.rod((west-.041,.477+side*.03,1.448),(west-.031,.477+side*.03,1.448),.003,p['铰钢'],8)
    g.box(west-.415,1.547,1.032,.829,.049,2.042,p['橡木'])
    for z in (.218,1.058,1.896):
        g.rod((west-.009,1.522,z-.052),(west-.009,1.522,z+.052),.009,p['古铜'],9)
    for sign in (-1,1):
        u=west-.756
        g.box(u,1.547+sign*.032,1.019,.064,.019,.277,p['古铜'])
        g.box(u,1.547+sign*.044,1.063,.054,.013,.172,p['墨带'])
        g.rod((u,1.547,1.007),(u,1.547+sign*.102,1.007),.016,p['铁脚'],10)
        g.rod((u-.006,1.547+sign*.102,1.007),(u+.121,1.547+sign*.102,1.007),.012,p['铁脚'],10)


def corridor(st,p):
    g=Shape()
    # First stretch up to the jamb opposite the displays. The second
    # stretch in admin_gallery uses the same tile and floor datums.
    for a,b in ((GATE,-.103),(1.661,RUN)):
        cuboid(g,a,DEPTH-.001,1.39,b,DEPTH+.012,2.757,p['白墙'])
    for a,b,z in ((GATE,5.814,0.),(5.814,6.889,2.176),(6.889,RUN,0.)):
        cuboid(g,a,EDGE,-.012 if not z else z,b,EDGE+.152,2.757,p['白墙'])
    for a,b,y,sign in ((GATE,-.111,DEPTH,1),(1.662,RUN,DEPTH,1),
                       (GATE,5.814,EDGE,-1),(6.889,RUN,EDGE,-1)):
        _wainscot(g,p,a,b,y,sign)
    _gate(g,p)
    for x in (5.856,6.847):
        g.box(x,EDGE+.094,1.089,.086,.269,2.178,p['橡木'])
        g.box(x,EDGE-.038,1.089,.092,.018,2.178,p['门楣'])
    g.box(6.3515,EDGE+.094,2.128,1.076,.269,.1,p['门楣'])
    g.box(6.3515,EDGE+.114,-.026,.911,.25,.052,p['墨带'])
    st.add('门前短廊','至花园木门的短廊',g,
           note='按转身连续镜头估算木门洞、门前墙段、腰线和对门边框，沿廊续接第二会议室，对门止于门套。')
    g=Shape()
    # The low green insert and the wall-mounted pairs retain their outlines.
    g.box(3.108,EDGE-.031,.645,.528,.027,.199,p['象牙'])
    g.box(3.108,EDGE-.046,.645,.417,.009,.119,p['青牌'])
    for x in gallery.BOARDS[:2]:
        gallery.board(g,p,x)
    st.add('门前短廊','低位面板与两组展示板',g,note='仅还原分格和安装厚度，保留素面。')
    g=Shape()
    cuboid(g,GATE,DEPTH,2.764,RUN,EDGE,2.891,p['机壳'])
    for i in range(3):
        for j in range(12):
            w=(RUN-GATE)/12
            g.box(GATE+(j+.5)*w,DEPTH+(i+.5)*(EDGE-DEPTH)/3,2.761,
                  w-.00076,(EDGE-DEPTH)/3-.00076,.008,p['白墙'])
    for x in (1.631,5.298):
        g.box(x,1.123,2.747,.595,.514,.023,p['灯轨'])
        g.box(x,1.123,2.731,.575,.492,.014,p['灯板'])
    g.rod((4.326,1.123,2.746),(4.326,1.123,2.762),.11,p['机壳'],18)
    g.rod((4.326,1.123,2.745),(4.326,1.123,2.751),.082,p['空调灰'],18)
    st.add('门前短廊','分缝吊顶和方灯',g)


def wall_art(st,p):
    g=Shape()
    a,b=RELIEF
    lo,hi=1.088,3.154
    g.box(W+.041,(a+b)/2,(lo+hi)/2,.059,b-a,hi-lo,p['木底'])
    for y in (a+.081,b-.081):
        g.box(W+.059,y,(lo+hi)/2,.051,.162,hi-lo,p['饰框'])
    for z in (lo+.048,hi-.048):
        g.box(W+.059,(a+b)/2,z,.051,b-a,.096,p['饰框'])
        g.box(W+.088,(a+b)/2,z,.012,b-a,.012,p['木浅'])
    # A non-figurative grain study occupies the observed relief frame.
    # Its contours are generated in metres, with no tracing or source art.
    for i in range(13):
        xy=[]
        for j in range(67):
            t=j/66
            y=a+.165+(b-a-.33)*t
            h=1.264+i*.137
            h+=sin(pi*i/12)*sin(pi*t)*(.186*sin(9*t+.329*i)+.058*cos(17*t-.104*i))
            h+=.038*cos(4*t+.409*i)
            xy.append((y,h))
        width=.028 if i%3 else .046
        path=xy+[(y,z+width) for y,z in reversed(xy)]
        raised=W+.082+.004*(i%4)
        g.shell([(W+.066,y,z) for y,z in path],[(raised,y,z) for y,z in path],
                p['木浅' if i%3 else '木深'])
    st.add('室内围护',BEVEL,g,note='保留木雕墙所占的范围和装裱尺度，内部用原创抽象木纹替代图文。')
    g=Shape()
    for x,y,dy,w,h in ((2.987,-.027,-1,1.817,.914),(9.304,-.027,-1,1.817,.914),
                       (6.145,S+.226,1,.624,.682)):
        z=2.21
        g.box(x,y+dy*.014,z,w,.026,h,p['衬纸'])
        g.box(x,y+dy*.029,z,w*.745,.009,h*.719,p['冷灰'])
        for k in (-1,1):
            g.box(x+k*w/2,y+dy*.025,z,.028,.049,h+.031,p['包边'])
            g.box(x,y+dy*.025,z+k*h/2,w,.049,.028,p['包边'])
        g.box(x,y+dy*.037,z,w-.02,.005,h-.021,p['框玻璃'])
    st.add('室内围护','素色装裱框',g)
    g=Shape()
    x,z=6.145,2.363
    for y,r,d,m in ((-.208,.251,.07,'包边'),(-.262,.229,.018,'古铜'),
                    (-.271,.215,.013,'衬纸'),(-.282,.017,.021,'铁脚')):
        g.rod((x,y,z),(x,y-d,z),r,p[m],48)
    for i in range(60):
        v=Vector((sin(tau*i/60),0.,cos(tau*i/60)))
        center=Vector((x,-.286,z))
        beam(g,center+v*(.163 if i%5==0 else .189),center+v*.202,
             .003,.012 if i%5==0 else .004,p['深边'],Y)
    for i,length in ((-11.,.112),(8.,.16)):
        a=tau*i/60
        g.rod((x,-.291,z),(x+length*sin(a),-.291,z+length*cos(a)),.007,p['铁脚'],8,.004)
    g.rod((x,-.299,z),(x,-.305,z),.214,p['框玻璃'],36)
    st.add('室内围护','挂钟',g)


def _cloth(g,x,width,y,top,bottom,m,phase,side=0,pleats=5):
    # Closed folds with a gathered waist and an irregular weighted hem.
    rows=[]
    for i in range(15):
        t=i/14
        gathered=sin(t*pi)**2
        center=x+side*.084*gathered
        size=width*(1.-.153*gathered+.16*t**4)
        row=[]
        for j in range(pleats*6+1):
            u=j/(pleats*6)
            angle=tau*pleats*u+phase+.313*t*sin(5.*u+t+phase)
            depth=.034*sin(angle)+.009*cos(angle*2)+.009*sin(phase+t*4+u)
            h=top+(bottom-top)*t+t**6*(.019*cos(angle)+.021*sin(phase+u*7))
            row.append(Vector((center+size*(u-.5),y+depth+.014*t*t,h)))
        rows.append(row)
    craft._skin(g,rows,m,m,.0021)


def windows(st,p):
    g=Shape()
    for x in WINDOWS:
        for j in (-1,1):
            g.box(x+j*.851,S-.046,1.942,.056,.109,2.101,p['窗框'])
        for z,h in ((.912,.046),(2.431,.062),(2.971,.051)):
            g.box(x,S-.046,z,1.702,.113,h,p['窗框'])
        for j in (-1,0,1):
            g.box(x+j*.406,S-.044,1.667,.028,.063,1.476,p['窗框'])
        g.box(x,S+.008,.883,1.877,.243,.041,p['台石'])
        for z0,z1 in ((.942,2.394),(2.467,2.942)):
            g.box(x,S-.078,(z0+z1)/2,1.684,.012,z1-z0,p['窗玻璃'])
        g.box(x,S-.168,1.949,1.784,.021,2.088,p['天光'])
    st.add('窗墙',WINDOW,g)
    for i,x in enumerate(WINDOWS):
        g=Shape()
        g.rod((x-1.23,S+.138,2.994),(x+1.23,S+.138,2.994),.016,p['古铜'])
        for sign in (-1,1):
            _cloth(g,x+sign*.837,.439,S+.207,2.991,.964,p['绒帘'],1.186*i+sign,sign)
            if i%2:
                _cloth(g,x+sign*.635,.252,S+.091,2.985,.973,p['浅布'],.519*i,sign,4)
            else:
                _cloth(g,x+sign*.39,.783,S+.091,2.985,.958,p['窗纱'],.823*i,0,8)
            for j in range(6):
                a=x+sign*(.623+j*.083)
                g.box(a,S+.177,2.994,.017,.097,.041,p['古铜'])
        if i%2:
            for z in (2.448,2.603):
                g.box(x,S-.002,z,1.367,.08,.059,p['深边'])
            g.box(x,S+.023,2.535,1.348,.036,.121,p['浅布'])
        st.add('窗墙','窗帘 '+str(i+1),g,(x,S+.141,2.994))
    g=Shape()
    for i,x in enumerate((4.393,7.596)):
        # Trim the east cabinet at the side of the central column.
        w=2.293 if i==0 else 1.918
        g.box(x,S+.305,.436,w,.338,.872,p['深边'])
        g.box(x,S+.319,.892,w+.06,.376,.042,p['台石'])
        g.box(x,S+.464,.057,w-.052,.078,.114,p['墨带'])
        for k in (-1,1):
            for s in (-1,1):
                a=x+k*w*.25+s*w*.125
                g.box(a,S+.483,.472,w*.25-.004,.019,.776,p['包边'])
                handle=a-s*(w*.125-.062)
                for z in (.588,.687):
                    g.rod((handle,S+.489,z),(handle,S+.521,z),.005,p['铰钢'],7)
                g.rod((handle,S+.521,.582),(handle,S+.521,.694),.006,p['哑银'],7)
    st.add('窗墙',SILLS,g)
    for j,x in enumerate(AIR,1):
        g=Shape()
        y=S+.311
        craft._slab(g,x,y,.943,.492,.393,1.886,.031,p['机壳'],.008)
        g.box(x,y+.196,1.592,.413,.016,.406,p['风孔'])
        for i in range(6):
            beam(g,(x-.211,y+.198,1.404+i*.063),(x+.211,y+.198,1.404+i*.063),
                 .056,.014,p['机壳'],(0.,.827,.562))
        g.box(x,y+.199,1.236,.062,.011,.164,p['空调灰'])
        g.box(x,y+.203,.064,.442,.008,.024,p['空调灰'])
        for side in (-1,1):
            for k in range(21):
                g.box(x+side*.247,y-.129+k*.012,.323,.002,.003,.391,p['空调灰'])
        st.add('窗墙','立柜空调 '+str(j),g,(x,y,0.))


def _bowl(g,x,y,z,r,h,m):
    rings=[]
    for ratio,height in ((.089,.0),(.31,.083),(.742,.397),(.984,.911),
                         (1.,1.),(.921,1.),(.844,.801),(.424,.389),(.091,.246)):
        rings.append([(x+ratio*r*cos(k*tau/24),y+ratio*r*sin(k*tau/24),z+h*height)
                      for k in range(24)])
    craft._loft(g,rings,m)


def ceiling(st,p):
    g=Shape()
    left,right=1.988,9.777
    sy,ny=-5.232,-2.639
    for a,b in ((W,left),(5.698,6.309),(right,E)):
        cuboid(g,a,S,H,b,0.,H+.171,p['白墙'])
    for a,b in ((left,5.698),(6.309,right)):
        for c,d in ((S,sy),(ny,0.)):
            cuboid(g,a,c,H,b,d,H+.171,p['白墙'])
        cuboid(g,a,sy,H+.146,b,ny,H+.204,p['白墙'])
        for k in (a+.026,b-.026):
            g.box(k,(sy+ny)/2,H+.024,.052,ny-sy,.048,p['象牙'])
        for k in (sy+.026,ny-.026):
            g.box((a+b)/2,k,H+.024,b-a,.052,.048,p['象牙'])
    for x in (1.202,2.734,4.267,5.8,7.333,8.866,10.399,11.626):
        for y in (-1.288,-6.658):
            g.rod((x,y,H-.012),(x,y,H+.002),.082,p['灯轨'],16)
            g.rod((x,y,H-.013),(x,y,H-.009),.062,p['灯罩'],16)
    for x in (3.844,8.042):
        for y in (-.871,-7.01):
            g.rod((x,y,H-.018),(x,y,H+.002),.126,p['象牙'],20)
            g.rod((x,y,H-.0186),(x,y,H-.012),.108,p['空调灰'],20)
    g.box(6.003,MY,H-.024,.574,.762,.051,p['象牙'])
    for k in range(3):
        g.box(6.003,MY,H-.054-k*.008,.494-.071*k,.687-.07*k,.009,p['空调灰' if k%2==0 else '象牙'])
    st.add('吊顶','两处凹顶与周边筒灯',g)
    g=Shape()
    x=.592
    g.box(x,MY,H-.018,.035,6.356,.029,p['灯轨'])
    for y in STEPS:
        g.rod((x,y,H-.116),(x,y,H-.025),.018,p['铰钢'],8)
        direction=Vector((-.661,0,-.75))
        a=Vector((x,y,H-.107))-direction*.048
        b=a+direction*.217
        g.rod(a,b,.052,p['灯轨'],14)
        g.rod(b-.001*direction,b+direction*.004,.044,p['风孔'],14)
        g.rod(b+.004*direction,b+direction*.006,.033,p['灯罩'],14)
    st.add('吊顶',TRACK,g)
    g=Shape()
    for x,y,d in ((11.422,-3.822,(.546,.004,-.838)),
                  (6.016,-7.395,(.008,-.597,-.802)),
                  (6.003,-.592,(.0,.559,-.829))):
        a=Vector((x,y,H-.058))
        axis=Vector(d).normalized()
        g.rod((x,y,H-.024),(x,y,H+.001),.086,p['幕框'],16)
        g.rod((x,y,H-.072),(x,y,H-.011),.02,p['铁脚'],9)
        g.rod(a-axis*.026,a+axis*.109,.054,p['铁脚'],12)
        g.rod(a+axis*.102,a+axis*.128,.056,p['幕框'],12)
        g.rod(a+axis*.126,a+axis*.13,.037,p['风孔'],12)
    st.add('吊顶','三个深色筒形吊件',g,note='按轮廓复原，不假定设备用途。')
    for i,x in enumerate((3.843,8.043),1):
        y=(sy+ny)/2
        z=H+.146
        g=Shape()
        g.rod((x,y,z-.046),(x,y,z),.117,p['古铜'],18)
        g.rod((x,y,z-.439),(x,y,z),.017,p['古铜'],12)
        ball(g,x,y,z-.371,.111,.111,.061,p['古铜'],16,8)
        for j in range(6):
            f=Vector((cos(tau*j/6),sin(tau*j/6),0.))
            o=Vector((x,y,z-.391))
            a=o
            for k in range(1,8):
                t=k/7
                b=o+f*(.443*t)-UP*(.065*sin(t*pi)+.012*t)
                g.rod(a,b,.013,p['古铜'],7)
                a=b
            g.rod(a,a+UP*.046,.038,p['古铜'],10)
            _bowl(g,a.x,a.y,a.z+.035,.099,.128,p['灯罩'])
            g.rod(o+UP*.185,o+f*.344-UP*.049,.008,p['古铜'],7)
        _bowl(g,x,y,z-.624,.262,.153,p['灯罩'])
        g.rod((x,y,z-.486),(x,y,z-.466),.269,p['古铜'],22)
        g.rod((x,y,z-.616),(x,y,z-.38),.014,p['古铜'],10)
        ball(g,x,y,z-.63,.031,.031,.037,p['古铜'],10,6)
        st.add('吊顶','六臂吊灯 '+str(i),g,(x,y,z))


def _top(g,p):
    # Sloping rim of the central tray. The middle strip is recessed and
    # the end panels have mitred reveals rather than a flat painted line.
    w,d=R-L,N-B
    a=(D-C)/2
    b=.367
    craft._slab(g,MX,MY,Z-.017,w,d,.034,.051,p['台面'],.006,p['木口'])
    craft._slab(g,MX,MY,Z-.041,w-.052,d-.052,.02,.039,p['垫条'],.004)
    craft._slab(g,MX,MY,Z-.069,w-.011,d-.012,.041,.042,p['桌芯'],.004,p['木口'])
    outer=[(MX+dx*a,MY+dy*b,Z-.008) for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1))]
    inner=[(MX+dx*(a-.047),MY+dy*(b-.047),Z+.027) for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for j in range(4):
        q=(j+1)%4
        g.shell([outer[j],outer[q],inner[q],inner[j]],
                [(x,y,z+.007) for x,y,z in (outer[j],outer[q],inner[q],inner[j])],p['木口'])
    for t in (-1,1):
        g.box(MX,MY+t*(b-.055),Z+.011,2*a-.086,.021,.043,p['桌芯'])
        g.box(MX+t*(a-.055),MY,Z+.011,.021,2*b-.091,.043,p['桌芯'])
    craft._slab(g,MX,MY,Z+.0016,2*a-.111,2*b-.111,.006,.009,p['桌芯'])
    # Full-height end cheeks and a long central modesty panel.
    for sign in (-1,1):
        x=MX+sign*(w/2-.332)
        craft._slab(g,x,MY,.356,.128,d-.316,.711,.011,p['桌芯'])
        craft._slab(g,x,MY,.034,.181,d-.263,.068,.016,p['木口'])
        for off in (-1,1):
            g.box(x+off*.064,MY,.356,.006,d-.362,.544,p['台面'])
    for y in (MY-.421,MY+.421):
        g.box(MX,y,.372,w-.699,.052,.648,p['桌芯'])
        g.box(MX,y,.073,w-.714,.071,.051,p['木口'])
    for x in (L+1.042,R-1.042):
        for a,b in ((B+.063,MY-.369),(MY+.369,N-.063)):
            g.box(x,(a+b)/2,Z+.0004,.002,b-a,.0012,p['木口'])


def table(st,p):
    g=Shape()
    _top(g,p)
    st.add('长桌',TABLE,g,(MX,MY,0.))
    g=Shape()
    for x in (C-.141,D+.141):
        _ports(g,p,x,MY,pi*.5)
    for x in (C+.781,MX,D-.781):
        for t in (-1,1):
            _ports(g,p,x,MY+t*.51,0.)
    for side in (-1,1):
        x=MX+side*1.117
        g.rod((x,MY,Z+.004),(x,MY,Z+.013),.046,p['古铜'],18)
        g.rod((x,MY,Z+.013),(x,MY,Z+.015),.036,p['铰钢'],18)
    st.add('长桌','桌面线盒与孔盖',g,(MX,MY,Z))


def _ports(g,p,x,y,a):
    part=Shape()
    craft._slab(part,0.,0.,.002,.338,.117,.007,.006,p['铰钢'])
    craft._slab(part,0.,0.,.006,.312,.095,.004,.004,p['台石'])
    part.box(-.008,-.037,.009,.181,.016,.004,p['风孔'])
    for s in (-1,1):
        part.rod((s*.121,.006,.008),(s*.121,.006,.012),.017,p['哑银'],10)
        part.rod((s*.121,.006,.012),(s*.121,.006,.013),.011,p['风孔'],10)
    _join(g,transform(part,place(x,y,Z,a)))


def _join(g,h):
    base=len(g.verts)
    ids=[]
    for m in h.mats:
        if m not in g.mats:
            g.mats.append(m)
        ids.append(g.mats.index(m))
    g.verts.extend(h.verts)
    g.faces.extend(tuple(i+base for i in f) for f in h.faces)
    g.indices.extend(ids[i] for i in h.indices)
    g.smooth.extend(h.smooth)


def _upholstery(g,p,large):
    # One closed loft per back. The raised wings turn forwards; a curved
    # seam separates the head roll from the pleated lumbar cushion. The
    # low chairs have a smaller double fold and a broader round crown.
    z0,z1=(.398,1.206) if large else (.367,.953)
    width=.588 if large else .521
    levels=(0.,.011,.033,.073,.146,.235,.302,.328,.36,.413,.475,.518,
            .544,.576,.619,.637,.652,.669,.683,.729,.753,.778,.831,.889,
            .916,.944,.968,.986,.997,1.)
    angles=[-pi/2,-1.347,-1.197,-1.043,-.906,-.783,-.688,-.602,-.521,
            -.449,-.376,-.306,-.245,-.183,-.119,-.06,0.]
    angles.extend(-a for a in angles[-2::-1])
    angles.extend(pi*.5+pi*i/10 for i in range(1,10))
    def surface(t,a):
        u,s=sin(a),cos(a)
        edge=min(t,1.-t)
        shape=sqrt(max(0.,1.-max(0.,1.-edge/(.087 if large else .161))**2))
        w=width*(.77+.23*shape if large else .644+.356*shape)
        w*=1.-(.041 if large else .02)*t
        x=w*u*.5
        shoulder=exp(-((t-.655)/.206)**2)
        belt=(1.-abs(u)**1.46)*shoulder
        h=z0+(z1-z0)*(t-.074*belt*sin(pi*t))
        h-=u*u*.024*t*shape
        center=.209+(.082 if large else .071)*t-.049*u*u
        depth=.083 if large else .097
        if s>=0:
            # The longitudinal folds fade out beside the padded wings.
            middle=exp(-(u/.526)**6)
            channel=exp(-((abs(u)-.564)/.061)**2)
            if large:
                depth+=.059*exp(-((t-.268)/.28)**2)+.029*shoulder
                depth+=.017*exp(-((t-.862)/.141)**2)
                depth-=.023*channel*exp(-((t-.365)/.269)**4)
                depth-=.024*exp(-((t-.652)/.019)**2)
                depth-=.025*exp(-((t-.328)/.025)**2)*middle
                depth+=.012*cos(32*u+.571*sin(31*t))*middle*exp(-((t-.392)/.24)**4)
            else:
                depth+=.042*exp(-((t-.272)/.273)**2)
                depth-=.038*middle*exp(-((t-.641)/.179)**2)
                depth-=.017*channel*shoulder
                depth-=.014*middle*(exp(-((t-.544)/.027)**2)+exp(-((t-.753)/.022)**2))
        else:
            depth=.067 if large else .054
            if large:
                depth-=.016*exp(-((t-.889)/.017)**2)
        d=(.397+.603*shape)*depth*abs(s)**.574
        return (x,center+(-d if s>=0 else d),h)
    rings=[[surface(t,a) for a in angles] for t in levels]
    craft._loft(g,rings,p['椅背'])
    creases=((.328,.596),(.652,1.148)) if large else ((.544,.644),(.753,.644))
    for t,extent in creases:
        points=[surface(t,a) for a in angles if abs(a)<extent]
        craft._moulding(g,points,.004,.004,.0016,p['椅缝'],Y)
    if large:
        points=[surface(.889,pi+pi*j/10) for j in range(-4,5)]
        craft._moulding(g,points,.004,.004,.0017,p['椅缝'],Y)


def _seat(g,p,large):
    w=.665 if large else .613
    a=w*.5-.033
    h=.449 if large else .428
    d=.521 if large else .464
    # The two chair families have different arm and leg construction.
    arm='椅木' if large else '曲扶手'
    for side in (-1,1):
        x=side*a
        for front in (-1,1):
            toe=(x,front*(.247 if large else .226),0.)
            end=(x,front*.183,h-.057)
            beam(g,toe,end,.041,.044,p[arm],X)
            craft._foot_cut(g,4,.009)
            g.box(*toe[:2],.007,.043,.045,.014,p['铁脚'])
        beam(g,(x,-.196,h-.073),(x,.215,h-.073),.042,.068,p[arm],X)
        if large:
            beam(g,(x,-.19,h-.104),(x,-.162,.648),.04,.039,p[arm],X)
            beam(g,(x,.186,h-.077),(x,.246,.796),.047,.049,p[arm],X)
            path=[(x,-.293,.654),(x,-.256,.661),(x,-.154,.665),(x,-.036,.652),
                  (x,.057,.646),(x,.149,.654),(x,.203,.663),(x,.253,.675)]
            craft._moulding(g,path,.068,.036,.014,p[arm])
            ball(g,x,-.294,.654,.034,.018,.018,p[arm],9,5)
            g.rod((x+side*.011,.194,.407),(x+side*.026,.194,.407),.006,p['古铜'],7)
        else:
            path=[(x,-.181,.36),(x,-.201,.471),(x,-.236,.539),(x,-.243,.58),
                  (x,-.232,.608),(x,-.202,.62),(x,-.148,.613),(x,-.048,.596),
                  (x,.057,.595),(x,.154,.62),(x,.216,.668)]
            craft._moulding(g,path,.046,.033,.012,p[arm])
            beam(g,(x,.177,.348),(x,.229,.664),.039,.037,p[arm],X)
    for y in (-.186,.18):
        g.box(0.,y,h-.084,w-.063,.039,.062,p[arm])
    craft._slab(g,0.,-.025,h-.048,w-.079,d,.104,.065,p['椅面'],.034)
    craft._slab(g,0.,-.025,h-.099,w-.103,d-.043,.053,.034,p['椅背'],.013)
    for side in (-1,1):
        craft._moulding(g,[(side*(w*.5-.074),-.241,h-.006),
                          (side*(w*.5-.085),-.09,h+.008),
                          (side*(w*.5-.081),.129,h+.006)],.031,.028,.011,p['椅面'])
    _upholstery(g,p,large)
    g.box(0.,.256 if large else .231,.593,w-.065,.051,.072 if large else .053,p[arm])
    for side in (-1,1):
        x=side*a
        g.rod((x,.197,.593),(x,.285 if large else .262,.593),.009,p['古铜'],8)


def places():
    # Two rows of eight high backs, plus the single seat at the relief end.
    for j,u in enumerate((2.913,3.849,4.784,5.731,6.674,7.705,8.665,9.518)):
        yield '窗侧席 %02d'%(j+1),2.921+.927*j,-5.959,pi,True
        yield '门侧席 %02d'%(j+1),u,-2.536,0.,True
    yield '桌首席',1.861,-3.993,pi*.5,True
    for j,x in enumerate((1.386,2.145,9.816,10.569),1):
        yield '窗下席 '+str(j),x,-7.293,pi,True
    for j in range(9):
        yield '显示墙席 '+str(j+1),11.514,-1.006-.702*j,-pi*.5,False
    for j,x in enumerate((2.103,2.813,3.523,4.233,4.943,7.237,7.94,8.643,9.346,10.049,10.752),1):
        yield '旁听席 %02d'%j,x,-.383,0.,False


def seating(st,p):
    blueprints={}
    for large in (True,False):
        g=Shape()
        _seat(g,p,large)
        blueprints[large]=g
    for label,x,y,a,large in places():
        # The generated seat remains a separate editable object with a
        # local pivot. Share only a construction profile during generation.
        profile=blueprints[large]
        item=Shape()
        _join(item,profile)
        st.add('高背会议椅' if large else '旁听椅',label,
               transform(item,place(x,y,0.,a)),(x,y,0.))


def planting(st,p):
    rng=Random(5309)
    for j,(x,y,h,r) in enumerate(((.502,-7.076,1.631,.211),(11.333,-7.347,1.809,.152))):
        g=Shape()
        root=craft._pot(g,p,x,y,0.,r,.374,p['白陶'])
        a=root+Vector((-.057,.027,h*.294))
        b=root+Vector((-.088,.218,h*.712) if j else (.027,.003,h*.657))
        g.rod(root,a,.024,p['棕枝'],8,.019)
        g.rod(a,b,.019,p['棕枝'],8,.014)
        for k in range(49):
            az=k*2.399
            t=rng.uniform(.493,.978) if j else rng.uniform(-.287,1.)
            source=a.lerp(b,t)
            radius=(rng.uniform(.12,.253) if j else rng.uniform(.15,.347))
            z=(rng.uniform(.031,.139) if j else rng.uniform(-.109,.166))
            end=source+Vector((cos(az)*radius,sin(az)*radius,z))
            if j:
                end.y+=.037*cos(az*.41)
                end.z+=.049*sin(az*3.15)
            g.rod(source,end,.009,p['棕枝'],6,.004)
            for side in (-1,1):
                rise=rng.uniform(-.047,.122) if j else rng.uniform(-.29,.245)
                craft._spray(g,p,rng,end,az+side*.576,rise,.081,.098,9,j==1 and k%3==0)
        st.add('室内花木','窗角高盆 '+str(j+1),g,(x,y,0.))
    for i,(x,y) in enumerate(((5.553,-.552),(11.319,-.369),(6.041,-7.398))):
        g=Shape()
        base=craft._pot(g,p,x,y,0.,.148,.284,p['白陶'])
        shoot=1.341 if i==2 else 1.057 if i==0 else 1.163
        g.rod(base,base+UP*shoot,.024,p['棕枝'],8)
        for j in range(74):
            az=j*2.399
            source=base+UP*rng.uniform(.024,shoot-.036)
            reach=rng.uniform(.183,.298)
            craft._leaf(g,p,source,az,reach,rng.uniform(-.163,.135),.073,
                        reach*.378,rng.choice((p['阴叶'],p['深叶'],p['透叶'])),
                        rng.uniform(-.613,.731),7,j%2==0)
        st.add('室内花木','沿墙阔叶 '+str(i+1),g,(x,y,0.))
    for i,x in enumerate((4.152,6.106,8.06),1):
        g=Shape()
        h=Z+.0046
        craft._slab(g,x,MY,h+.029,.427,.274,.058,.012,p['花器'])
        craft._slab(g,x,MY,h+.056,.399,.248,.011,.012,p['花土'])
        for j in (-1,0,1):
            base=Vector((x+.116*j,MY,h+.061))
            craft._tuft(g,p,rng,base,.127,.114,17)
        st.add('长桌','长桌花盘 '+str(i),g,(x,MY,h))


def lighting(st):
    # Optional diffuse preview fill, isolated from every other scene.
    def area(label,pt,rotation,w,h,watts,rgb):
        name=KEY+label
        data=bpy.data.lights.new(name,'AREA')
        data.shape='RECTANGLE'
        data.size,data.size_y=w,h
        data.energy=watts
        data.color=rgb
        data.specular_factor=.291
        o=bpy.data.objects.new(name,data)
        o.rotation_euler=rotation
        o.location=pt
        o['HZ2_依据']='局部预览补光，可整体关闭，亮度未量。'
        st.group(LIGHTS).objects.link(o)
    for i,x in enumerate(WINDOWS):
        area('窗外漫射 '+str(i+1),(x,S+.313,1.97),(pi*.5,0,0),
             1.151,1.89,86. if i%2 else 68.,(.866,.923,1.))
    area('天花漫反射',(MX,MY,3.023),(0,0,0),9.382,5.502,31.,(1.,.956,.916))
    area('门外返光',(1.112,1.094,2.706),(0,0,0),2.416,1.175,34.,(.922,.976,1.))
    area('短廊反光',(4.716,1.123,2.617),(0,0,0),4.242,1.248,85.,(.871,.957,1.))
    area('木门返光',(-.98,1.059,2.351),(0,0,0),.939,1.171,37.,(.91,.978,1.))
    area('木饰洗墙',(.882,MY,2.782),(0,pi*.276,0),.444,5.692,16.,(1.,.887,.742))


def apply(full):
    st=Study('55  行政楼 · 第一、第二会议室与题字廊',KEY,FRAME,False,NOTE)
    p=_palette()
    gallery.palette(p)
    floor(st,p)
    walls(st,p)
    doorway(st,p)
    corridor(st,p)
    wall_art(st,p)
    windows(st,p)
    ceiling(st,p)
    table(st,p)
    seating(st,p)
    planting(st,p)
    lighting(st)
    st.s['HZ2_花园木门局部基点']=GARDEN_PORTAL
    st.s['HZ2_花园木门说明']='门套中面净口中线落地，局部 +X 由花园向短廊。所在楼层可确认，校区基准未确认。'
    seconds=(13.36,14.76,20.61,35.73,45.01,51.70,53.89,8.48,12.76,
             38.43,17.23,47.61,33.92,5.44,6.31)
    for (label,f,eye,target,roll),t in zip(VIEWS,seconds,strict=True):
        cam=st.view(label,f,eye,target,LENS)
        cam.matrix_world=cam.matrix_world@Matrix.Rotation(-roll,4,'Z')
        cam['HZ2_画幅']='16:9'
        cam['HZ2_参考秒']=t
    st.s.render.resolution_x,st.s.render.resolution_y=1920,1080
    gallery.install(st,p)
    result=st.record()
    result['checks']=verify(full)
    return result


def _probe(sc,*labels):
    return tree([sc.objects[KEY+key] for key in labels],FRAME)


def _hit(mesh,pt,direction,reach,label):
    hit=mesh.ray_cast(pt,direction,reach)[0]
    require(hit is not None,label+' '+str(pt))
    return hit


def _parts(sc):
    walls=_probe(sc,WALL)
    glass=_probe(sc,WINDOW)
    tracks=_probe(sc,TRACK)
    coffers=_probe(sc,'两处凹顶与周边筒灯')
    screen=_probe(sc,PANELS)
    desk=_probe(sc,TABLE)
    door=_probe(sc,LEAVES,SWING,CLOSED)
    relief=_probe(sc,BEVEL)
    for x in WINDOWS:
        for z in (1.667,2.711):
            seed=(x+.17,S+.387,z)
            require(walls.ray_cast(seed,-Y,.544)[0] is None,'Window opening')
            pane=_hit(glass,seed,-Y,.478,'Window glass')
            require(abs(pane.y-S+.072)<.001,'Window setback')
        bar=_hit(glass,(x+.17,S+.257,2.431),-Y,.293,'Window transom')
        require(abs(bar.y-S-.0105)<.001,'Transom depth')
        sill=_hit(glass,(x+.17,S+.058,1.),-UP,.141,'Missing sill')
        require(abs(sill.z-.9035)<.001,'Sill height')
    for y in STEPS:
        _hit(tracks,(.719,y,H-.068),-X,.163,'Missing track spot')
    for i,x in enumerate((3.843,8.043),1):
        spot=_hit(coffers,(x+.611,MY,2.915),UP,.447,'Ceiling opening')
        require(abs(spot.z-H-.146)<.001,'Coffer depth')
        lamp=_probe(sc,'六臂吊灯 '+str(i))
        for j in range(6):
            seed=(x+.443*cos(tau*j/6),-3.9355+.443*sin(tau*j/6),H-.062)
            _hit(lamp,seed,-UP,.253,'Chandelier arm')
    for y in (DISPLAY[0]+.034,MY,DISPLAY[1]-.034):
        for z in (.901,1.849,2.987):
            face=_hit(screen,(E-.269,y,z),X,.208,'Display face')
            require(abs(face.x-E+.0905)<.001,'Panel setback')
    for x,y in ((L+.072,B+.068),(R-.072,N-.068),(MX,N-.067),(MX,B+.067),
                (L+.081,MY),(R-.081,MY),(L+.072,N-.068),(R-.072,B+.068)):
        top=_hit(desk,(x,y,.873),-UP,.157,'Desk edge')
        require(abs(top.z-Z)<.001,'Desk height')
    for i,x in enumerate((4.152,6.106,8.06),1):
        base=_hit(desk,(x,MY,.857),-UP,.143,'Inlay')
        pot=_hit(_probe(sc,'长桌花盘 '+str(i)),(x,MY,.754),UP,.116,'Plant tray')
        require(abs(base.z-Z-.0046)<.001 and abs(pot.z-base.z)<.001,'Tray contact')
    leaf=_probe(sc,SWING)
    require(not leaf.overlap(relief) and not leaf.overlap(walls),'Door swing clearance')
    require(not leaf.overlap(_probe(sc,CLOSED)),'Two leaves')
    for y in (RELIEF[0]+.035,MY,RELIEF[1]-.035):
        _hit(relief,(W+.273,y,1.141),-X,.319,'Relief frame')
    require((sc.objects[KEY+SWING].matrix_world.translation-Vector(HINGE)).length<.001,
            'Hinge origin')
    for y in (-.186,-.683):
        _hit(leaf,(.226,y,.872),-X,.459,'Open leaf')
    corner=_hit(leaf,(.094,-.754,1.494),-X,.313,'Free edge')
    require(abs(corner.x+.187)<.01,'Open leaf angle')
    lintel=_hit(door,(.386,.171,2.002),UP,.166,'Lintel')
    require(abs(lintel.z-2.109)<.001,'Door scale')
    _hit(door,(1.17,.277,1.603),-Y,.274,'Closed leaf')
    for i,x in enumerate(AIR,1):
        _hit(_probe(sc,'立柜空调 '+str(i)),(x,S+.647,.752),-Y,.271,'AC cabinet')
    return dict(windows=len(WINDOWS),track_spots=len(STEPS),coffers=2,
                chandelier_arms=12,display_probes=9,desk_probes=8,trays=3)


def _passage(sc):
    lining=_probe(sc,'至花园木门的短廊')
    ceiling_mesh=_probe(sc,'分缝吊顶和方灯')
    plaque=_probe(sc,'低位面板与两组展示板')
    # Probe both the glazed faces and the narrow vertical and horizontal
    # joints on the two walls, independently of the surface material.
    count=0
    for y,normal in ((DEPTH,Y),(EDGE,-Y)):
        def tile(x,z):
            p=Vector((x,y,z))+normal*.193
            return lining.ray_cast(p,-normal,.184)[0]
        for i in range(9,15):
            x=.174+.19*i
            for j,z in enumerate((.212,.513,.804,1.094)):
                require(tile(x,z+.107) is None and tile(x-.071,z) is None,'Tile reveal')
                require(tile(x-.071,z+.107) is not None,'Glazed tile')
                count+=3
        _hit(lining,(4.17,1.124,1.384),-normal,.856,'Dado')
    for x in (1.631,5.298):
        face=_hit(ceiling_mesh,(x,1.123,2.45),UP,.314,'Hall light')
        require(abs(face.z-2.724)<.001,'Hall light depth')
    _hit(plaque,(3.108,1.471,.645),Y,.452,'Low wall insert')
    for x in (4.679,6.192):
        _hit(plaque,(x,.604,1.831),-Y,.287,'Mounting plate')
    reveal=_hit(lining,(GATE-.127,1.121,1.963),UP,.122,'Garden return')
    require(abs(reveal.z-2.059)<.003,'Garden jamb')
    port=Vector(sc['HZ2_花园木门局部基点'])
    require((port-Vector(GARDEN_PORTAL)).length<.001,'Garden datum')
    base=port+UP*1.492
    left=_hit(lining,base,Y,.46,'Left return')
    right=_hit(lining,base,-Y,.46,'Right return')
    require(abs(left.y-right.y-.821)<.001 and abs((left.y+right.y)*.5-port.y)<.001,
            'Measured garden opening')
    return dict(tile_probes=count,hall_lights=2,display_pairs=2,
                portal_width=round(left.y-right.y,3),portal_height=round(reveal.z,3))


def _aisles(bvh):
    # Sweep bands through the door, the short passage and all four table
    # aisles. Validate the floor below every point as well as headroom.
    def sweep(a,b,width):
        count=0
        axis=Vector(b)-Vector(a)
        across=Vector((-axis.y,axis.x,0.)).normalized()
        n=int(axis.length/.073)+1
        for i in range(n+1):
            for j in range(-4,5):
                pt=Vector(a)+axis*(i/n)+across*(j*width/8)
                _hit(bvh,pt,-UP,.037,'No floor')
                obstacle=bvh.ray_cast(pt,UP,2.015)[0]
                require(obstacle is None,'Aisle '+str((tuple(pt),obstacle)))
                count+=1
        return count
    entrance=sweep((.399,1.37,.019),(.399,-1.551,.019),.607)
    entrance+=sweep((GATE-1.113,1.11,.019),(.661,1.11,.019),.604)
    entrance+=sweep((.361,1.124,.019),(RUN-.041,1.124,.019),1.026)
    route=sweep((.314,-1.357,.019),(10.911,-1.357,.019),.708)
    route+=sweep((10.626,-1.173,.019),(10.626,-6.874,.019),.711)
    route+=sweep((1.067,-6.638,.019),(10.813,-6.638,.019),.536)
    route+=sweep((1.131,-6.628,.019),(1.131,-1.216,.019),.624)
    return dict(entry_probes=entrance,aisle_probes=route)


def _seats(sc,bvh):
    pads=feet=occupied=large_count=pullback=0
    ground=_probe(sc,FLOOR)
    fixed=tree([ob for ob in sc.objects if ob.type=='MESH'
                and ob.name.startswith(tuple(KEY+k for k in
                    (WALL,PANELS,LEAVES,SWING,CLOSED,BEVEL,TABLE,SILLS,'立柜空调','窗帘','窗角高盆','沿墙阔叶')))],FRAME)
    previous=[]
    for name,x,y,a,large in places():
        seat=_probe(sc,name)
        require(not fixed.overlap(seat) and not any(other.overlap(seat) for other in previous),
                'Chair intersection '+name)
        previous.append(seat)
        basis=place(x,y,0.,a)
        large_count+=int(large)
        for u in (-.127,0.,.127):
            start=basis@Vector((u,-.073,.615))
            surface=_hit(seat,start,-UP,.276,name+' cushion')
            require(abs(surface.z-(.453 if large else .432))<.003,name+' seat height')
            occupied+=1
            point=surface+UP*.027
            require(bvh.ray_cast(point,UP,1.004)[0] is None,name+' occupied')
        for i in (-1,1):
            for j in (-1,1):
                pt=basis@Vector((i*(.2995 if large else .2735),j*(.247 if large else .226),-.029))
                toe=_hit(seat,pt,UP,.049,name+' foot')
                floor_hit=_hit(ground,pt+UP*.054,-UP,.041,name+' ground')
                require(abs(toe.z)<.001 and -.001<toe.z-floor_hit.z<.014,name+' foot height')
                feet+=1
        if large and not name.startswith('窗下席'):
            for u in (-.296,-.148,0.,.148,.296):
                for j in range(6):
                    point=basis@Vector((u,.386+.067*j,.018))
                    _hit(ground,point,-UP,.038,name+' pullback ground')
                    require(bvh.ray_cast(point,UP,1.371)[0] is None,name+' pullback')
                    pullback+=1
        pads+=1
    require((pads,large_count,feet)==(41,21,164),'Seating layout')
    return dict(chairs=pads,high_backs=large_count,chair_feet=feet,
                seated_probes=occupied,pullback_probes=pullback)


def _field_error(sc):
    # 1280 x 720 control pixels. Use actual saved mesh intersections,
    # slightly inside the bevels. This checks fit consistency, not scale.
    desk=_probe(sc,TABLE)
    display=_probe(sc,PANELS)
    clock=_probe(sc,'挂钟')
    leaves=_probe(sc,LEAVES,SWING,CLOSED)
    anchors={}
    for i,x in enumerate((L+.021,R-.021)):
        for j,y in enumerate((N-.021,B+.021)):
            anchors['t'+'ns'[j]+'we'[i]]=_hit(desk,(x,y,.883),-UP,.131,'Corner')
    for side,y in (('n',DISPLAY[1]-.009),('s',DISPLAY[0]+.009)):
        anchors['d'+side]=_hit(display,(E-.187,y,3.017),X,.157,'Display corner')
    anchors['clk']=_hit(clock,(6.145,-.481,2.363),Y,.252,'Clock face')
    for key,z in (('h1',1.862),('h2',1.413)):
        anchors[key]=_hit(leaves,(.032,.096,z),-Y,.142,'Hinge')
    anchors['lintel']=_hit(leaves,(.03,.011,2.023),UP,.156,'Door head')
    anchors['leaf']=_hit(leaves,(-.188,-.748,2.192),-UP,.157,'Door leaf')
    for side,x in (('l',1.311),('r',1.01)):
        for edge,z in (('t',1.964),('b',1.868)):
            anchors[side+edge]=_hit(leaves,(x,.179,z),-Y,.18,'Door insert')
    panels=_probe(sc,'低位面板与两组展示板')
    for i,(x,z) in enumerate(((4.372,2.066),(4.372,1.611),(5.288,1.611))):
        anchors['s'+str(i)]=_hit(panels,(x,.424,z),-Y,.102,'Corridor panel')
    anchors['sw']=_hit(leaves,(2.444,.409,1.454),-Y,.097,'Rocker')
    points={
        1:dict(tnw=(696,575),tsw=(907,472),tse=(281,422)),
        11:dict(tne=(591,391),tnw=(1246,678),tse=(770,383),dn=(499,223),ds=(762,231)),
        21:dict(tsw=(897,504),tse=(175,362),ds=(179,169)),
        31:dict(tse=(474,354),dn=(219,141),ds=(577,140)),
        41:dict(tne=(575,418),clk=(117,174)),
        51:dict(tnw=(475,345),tsw=(170,338),lintel=(793,196),leaf=(717,198)),
        61:dict(tnw=(373,439),lintel=(846,204),leaf=(742,207)),
        71:dict(h1=(821,270),h2=(828,554)),
        81:dict(tnw=(504,586),tsw=(700,482)),
        91:dict(tse=(370,403),dn=(51,104),ds=(537,97)),
        101:dict(tne=(928,296),dn=(849,119),ds=(1189,108)),
        111:dict(clk=(98,150)),
        121:dict(tse=(410,338),dn=(151,144),ds=(491,154)),
        131:dict(s0=(126,207),s1=(126,323),s2=(69,325),sw=(342,390),
                 lt=(898,124),lb=(898,189),rt=(1119,80),rb=(1119,151)),
        141:dict(h1=(973,199),h2=(978,467),lt=(61,68),rt=(329,78),lb=(60,148),rb=(329,158))}
    errors=[]
    for frame,pts in points.items():
        cam=next(m.camera for m in sc.timeline_markers if m.frame==frame)
        factor=cam.data.lens*1280/cam.data.sensor_width
        inv=cam.matrix_world.inverted()
        for k,(u,v) in pts.items():
            x,y,z=inv@anchors[k]
            require(z<0.,'Camera direction')
            px=sqrt((640-factor*x/z-u)**2+(360+factor*y/z-v)**2)
            require(px<18.,f'View {frame} {k} {px:.2f} px')
            errors.append(px)
    # Compare the same outer edge from both sides of the door, even
    # where the top or foot is cropped by the lens.
    leaf=_probe(sc,SWING)
    line=[_hit(leaf,(.094,-.754,z),-X,.313,'Open leaf edge') for z in (.28,1.832)]
    for frame,u,v in ((71,727,490),(141,872,460),(51,714,285),(61,739,333)):
        cam=next(m.camera for m in sc.timeline_markers if m.frame==frame)
        factor=cam.data.lens*1280/cam.data.sensor_width
        ends=[]
        for point in line:
            x,y,z=cam.matrix_world.inverted()@point
            ends.append((640-factor*x/z,360+factor*y/z))
        (a,b),(c,d)=ends
        offset=abs(a+(c-a)*(v-b)/(d-b)-u)
        require(offset<13.,f'Door edge {frame} {offset:.2f} px')
        errors.append(offset)
    return dict(field_probes=len(errors),field_max_px=round(max(errors),2),
                field_rms_px=round(sqrt(sum(e*e for e in errors)/len(errors)),2))


def verify(full):
    orig=bpy.context.scene
    try:
        sc=activate('55')
        check_views(sc,KEY,[v[1] for v in VIEWS])
        if full:
            require(not any(o.name.startswith(KEY) for o in scene('31').objects),'Unlocated conference room')
        require(sc.render.resolution_x*9==sc.render.resolution_y*16,'Camera aspect ratio')
        bvh=tree(sc.objects,FRAME)
        return dict(**_parts(sc),**_passage(sc),**_aisles(bvh),
                    **_seats(sc,bvh),**_field_error(sc),second=gallery.verify(sc,bvh))
    finally:
        bpy.context.window.scene=orig
