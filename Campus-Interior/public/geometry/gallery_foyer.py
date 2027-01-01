# SPDX-License-Identifier: GPL-3.0-or-later
"""The first bay inside the teaching arcade, in the walkable scene only.

The 45-degree return, external pier and soil pipe identify the doorway.
The linings stop at the two existing cores. The farther lobby is unsurveyed.
"""
from math import cos, sin, pi, sqrt
from random import Random
from mathutils import Matrix, Vector

from kit import Shape, scene
from survey_parts import (Study, beam, colour, cuboid, cut_components, grain, place,
                          require, section, transform, tree)
from dafu import relief
from gallery_fittings import face, seal
from gallery_loggia import LOGGIA
from gallery_surface import PREFIX
from summit_parts import KEY as TOWER


TAG = 'J12·转角厅·'
FRONT = PREFIX+'方柱内侧与教学廊门'
SHELL = TOWER+'原墙身后片'
FLOOR = .9299
X,Y = -38.004,90.649
R = sqrt(.5)
WEST,EAST = -38.950,-37.013
SILL,HEAD = .944,2.945
BACK = 50.234
WIDTH = (EAST-WEST)*2*R
TURN = place(EAST,BACK-EAST,0.,3*pi/4)
NOTE = ('沿湖教学廊转角。门楣、窄窗、门槛和门内斜展墙据实拍，门扇按常闭状态。'
        '沿用外廊地坪与相邻主体，展墙退距、门高和顶棚尺寸为局部估计。')
LEAVES = ('西扇与窄视窗','东扇与窄视窗')


def finishes():
    def paint(name,rgb,rough=.51,metal=0.,alpha=1.,glow=0.):
        return colour(TAG+name,rgb,rough,metal,alpha,glow)

    class Surface:
        cream = paint('象牙白粉墙',(.753,.725,.641),.85)
        tile = paint('白瓷砖',(.765,.773,.761),.32)
        joint = paint('浅色灰缝',(.438,.41,.369),.8)
        skirting = paint('墨黑勒脚',(.021,.021,.018),.34)
        terrazzo = paint('浅磨石',(.535,.509,.396),.49)
        trim = paint('深色磨石',(.105,.091,.083),.48)
        red = paint('朱漆',(.411,.028,.022),.47,.15)
        crimson = paint('绛红木框',(.216,.023,.019),.42,.11)
        brass = paint('旧金边',(.537,.319,.123),.39,.41)
        silver = paint('拉丝银',(.415,.393,.361),.34,.65)
        ivory = paint('浅奶黄包口',(.769,.671,.489),.62)
        oxblood = paint('栗红护口',(.255,.071,.043),.47)
        channel = paint('上亮压条',(.056,.059,.053),.49,.41)
        frame = paint('门套灰漆',(.294,.295,.285),.44,.37)
        leaf = paint('灰紫门漆',(.134,.114,.155),.44,.37)
        glass = paint('绿视窗',(.031,.192,.114),.32,.09,.58)
        shade = paint('上亮墨绿覆片',(.014,.127,.043),.39,.025,.235)
        dark = paint('卷盘箱烟玻',(.042,.035,.038),.27,.10,.32)
        smoke = paint('展罩玻璃',(.386,.499,.434),.27,.11,.072)
        jade = paint('上亮绿',(.027,.191,.108),.44)
        fruit = paint('上亮浅绿',(.168,.405,.161),.47)
        yellow = paint('上亮淡金',(.772,.578,.301),.42,.08)
        brick = [paint('返砖'+str(j),c,.71) for j,c in enumerate(
            ((.484,.186,.076),(.574,.258,.125),(.505,.215,.112),(.588,.284,.146)))]
        ceiling = paint('格栅浅木色',(.424,.294,.165),.64)
        paper = paint('展板暖白',(.827,.761,.631),.66)
        sand = paint('展板浅金',(.545,.421,.285),.7)
        ink = paint('灰褐印色',(.207,.154,.114),.71)
        blue = paint('蓝灰印色',(.129,.233,.329),.63)
        bright = paint('磨砂灯片',(.974,.949,.858),.35,.04,1.,4.4)

    m = Surface()
    grain(m.terrazzo,142.,.00046,.23)
    grain(m.trim,132.,.00042,.20)
    grain(m.ceiling,42.,.00028,.12,(.25,1.,1.))
    grain(m.leaf,121.,.00022,.07)
    return m


def _private(name,n):
    ob = scene('31').objects[name]
    require(len(ob.users_scene)==1 and ob.data.users==1 and len(ob.data.vertices)==n,
            'Expected the private arcade copy '+name)
    return ob


def _points(ob,start):
    return [ob.matrix_world@v.co for v in ob.data.vertices[start:start+8]]


def _open(st):
    """Restrict the recess to three private meshes already built in 31."""
    wall = _private(LOGGIA,19024)
    blind = _private(FRONT,1272)
    old = _private(SHELL,1700)
    for ob,start,a,b,material in (
        (wall,432,(-39.7484,90.7036,.1467),(-36.9892,90.5389,15.7374),'面砖·暖陶'),
        (blind,16,(-39.1135,90.6985,.929),(-37.0725,90.7915,3.803),PREFIX+'深色门框'),
        (blind,24,(-39.0505,90.777,.9395),(-37.1495,90.817,3.5505),PREFIX+'廊门上亮'),
        (old,188,(-58.1124,48.9376,1.2561),(-39.5889,90.9016,1.6030),'踏步·花岗岩'),
        (old,196,(-59.4556,50.2808,1.5670),(-39.5889,90.9016,1.7389),'踏步·花岗岩'),
    ):
        pts = _points(ob,start)
        require((pts[0]-Vector(a)).length<.001 and (pts[6]-Vector(b)).length<.001,
                'Check arcade component '+ob.name)
        inside = [p for p in ob.data.polygons if start<=p.vertices[0]<start+8]
        require(len(inside)==6 and all(ob.data.materials[p.material_index].name==material and
                all(start<=v<start+8 for v in p.vertices) for p in inside),'Arcade component material')

    # Preserve the exact outer edges of the two plinths. Their plan edges 1–2
    # lie on x+y=51.313. Recess only the neck spanning the door reveals.
    patch = Shape()
    for start in (188,196):
        p = _points(old,start)
        u,v = p[1],p[2]
        def edge(x):
            return x,u.y+(x-u.x)*(v.y-u.y)/(v.x-u.x)
        left,right = WEST-.029,EAST+.009
        q = [p[0].xy,p[1].xy,edge(right),(right,50.108-right),
             (left,50.108-left),edge(left),p[2].xy,p[3].xy]
        section(patch,q,p[0].z,p[4].z,old.data.materials['踏步·花岗岩'])

    for ob in (wall,blind,old):
        ob.data = ob.data.copy()
    cut_components(old,range(188,204),1700)
    cut_components(blind,range(16,32),1272)
    # Only the bottom of the solid end wall moves. Rebuild the jambs below.
    inv = wall.matrix_world.inverted()
    for v in wall.data.vertices[432:436]:
        p = wall.matrix_world@v.co
        require(abs(p.z-.1467)<.001,'Teaching return footing')
        p.z = 3.704
        v.co = inv@p
    wall.data.update()
    st.add('原位收口','门后双层石台回边',patch,
           note='仅将两层石台的内侧局部退到展墙背面，原边线、外部踏面和上部楼层均保留。')


def _portal(st,m):
    g = Shape()
    a,b = X-.761,X+.761
    masonry = scene('31').objects[LOGGIA].data.materials['面砖·暖陶']
    for l,r in ((-39.7484,a),(b,-36.9892)):
        cuboid(g,l,90.5389,.1467,r,90.7036,3.704,masonry)
    cuboid(g,a,90.5389,.1467,b,90.7036,.925,masonry)
    cuboid(g,a,90.5389,3.646,b,90.7036,3.704,m.cream)

    for s in (-1,1):
        # Cream return, red-brown jamb guard and narrow inner stop.
        g.box(X+s*.749,90.646,2.282,.024,.181,2.718,m.cream)
        g.box(X+s*.744,90.695,1.566,.03,.111,1.277,m.brick[0])
        g.box(X+s*.715,90.659,2.285,.047,.120,2.718,m.frame)
        g.box(X+s*.682,90.693,1.938,.024,.033,2.014,m.frame)
        for z in (1.16,1.94,2.737):
            x = X+s*.693
            for j in range(3):
                h = z+j*.038
                g.rod((x,Y-.028,h),(x,Y-.028,h+.037),.008,m.silver,12)
            g.box(x+s*.014,Y-.02,z+.057,.031,.014,.114,m.frame)
    for z,h in ((2.980,.070),(3.594,.058)):
        g.box(X,90.65,z,1.386,.139,h,m.frame)
    _outside(g,m)

    # Short external pier and white pipe at the turn.
    for l,r in ((-39.088,a),(b,-37.055)):
        cuboid(g,l,90.705,.927,r,90.752,3.72,m.cream)
    x,y = -38.917,90.861
    g.rod((x,y,.93),(x,y,4.138),.052,m.cream,28)
    for z in (1.503,1.712,2.363,3.618):
        g.rod((x,y,z),(x,y,z+.027),.058,m.cream,24)
        g.box(x,y-.074,z+.013,.042,.083,.026,m.frame)
    g.rod((x,y,1.61),(x+.094,y+.046,1.61),.055,m.cream,24)
    g.rod((x+.087,y+.043,1.61),(x+.113,y+.057,1.61),.063,m.cream,12)
    st.add('门口','砖角白管与门套',g)

    _fanlight(st,m)


def _outside(g,m):
    # Keep the earlier brick core. Raise only its surface finish between
    # the return and first doorway. The projecting notice board stays put.
    a,b = 90.748,94.014
    sill,cap = 1.0666,2.209
    cuboid(g,-37.142,a,sill,-37.116,b,cap,m.joint)
    cuboid(g,-37.151,a,cap,-37.051,b,2.229,m.skirting)
    cuboid(g,-37.163,a,.929,-37.155,b,sill,m.skirting)
    cuboid(g,-37.259,90.795,.9286,-37.158,b,.9305,m.trim)
    cuboid(g,-38.859,90.881,.9286,-37.259,90.929,.9299,m.trim)
    for l,r in ((-39.086,X-.835),(X+.835,-37.14)):
        cuboid(g,l,90.745,.929,r,90.767,sill,m.skirting)
        cuboid(g,l,90.745,cap,r,90.769,2.229,m.skirting)

    pitch = .232
    height = (cap-sill)/21
    rng = Random(417)
    for j in range(21):
        z = sill+(j+.5)*height
        y = a-(j%2)*pitch*.5
        while y<b:
            u,v = max(y,a),min(y+pitch,b)
            if v-u>.015:
                g.box(-37.145,(u+v)*.5,z,.009,v-u-.003,height-.003,rng.choice(m.brick))
            y += pitch
        for x,w in ((-38.967,.235),(-37.154,.026)):
            g.box(x,90.756,z,w,.013,height-.003,rng.choice(m.brick))

    # Three shallow folds of the jamb return. The red-brown lower finish
    # is continuous to floor level, and the fanlight has an ivory surround.
    for s in (-1,1):
        for offset,w,y in ((.819,.068,90.771),(.783,.044,90.758),(.747,.028,90.741)):
            for z0,z1,col in ((.93,2.229,m.oxblood),(2.229,3.687,m.ivory)):
                cuboid(g,X+s*offset-w*.5,90.704,z0,X+s*offset+w*.5,y,z1,col)
        g.box(X+s*.684,90.68,3.29,.012,.024,.551,m.channel)
    for z in (3.021,3.559):
        g.box(X,90.68,z,1.383,.024,.012,m.channel)
    g.box(X,90.737,3.707,1.695,.067,.014,m.ivory)
    for z,h,y,w in ((3.641,.026,90.742,1.546),(3.664,.021,90.758,1.600),
                     (3.688,.027,90.773,1.691)):
        cuboid(g,X-w*.5,90.704,z-h*.5,X+w*.5,y,z+h*.5,m.ivory)


def _fanlight(st,m):
    g = Shape()
    g.box(X,90.664,3.290,1.385,.014,.553,m.jade)
    for side in (-1,1):
        start = len(g.verts)
        # Diagonal strips are clipped at both verticals, leaving a straight edge.
        for left,right in ((-.691,-.316),(.499,.691)):
            for j in range(-4,10):
                x = left+.041*j
                poly = [(x,3.175),(x+.013,3.175),(x+.167,3.371),(x+.154,3.371)]
                poly = _trim_polygon(poly,1.,0.,left)
                poly = _trim_polygon(poly,-1.,0.,-right)
                if len(poly)>2:
                    face(g,[(-side*x,z) for x,z in poly],.007,.0084,m.yellow)
        g.box(.207*side,-.0077,3.526,.195,.002,.075,m.yellow)
        g.box(0.,-.0077,3.464,.208,.002,.194,m.fruit)
        g.box(0.,-.0077,3.094,.205,.002,.128,m.fruit)
        for x,z,sign in ((.405,3.372,1),(.405,3.166,-1)):
            face(g,[(-side*(x+.099*cos(j*pi/20)),z-sign*.099*sin(j*pi/20))
                    for j in range(21)],.0082,.009,m.yellow if sign>0 else m.fruit)
        for x,z,s,t in ((-.691,3.562,1,-1),(.310,3.562,-1,-1),
                        (-.519,3.019,-1,1),(.322,3.019,1,1)):
            poly = [(x,z)]+[(x+s*.154*cos(j*pi/24),z+t*.139*sin(j*pi/24))
                            for j in range(13)]
            face(g,[(-side*u,v) for u,v in poly],.007,.0084,m.fruit)
        k = len(g.verts)
        seal(g,-.222,3.272,.034,0.,m.yellow,m.jade)
        g.verts[k:] = [(u,v*.06-.0078,z) for u,v,z in g.verts[k:]]
        relief(g,'浙江省杭州第二中学',(-.149,-.009,3.275),(1,0,0),.0345,
               m.yellow,advance=1.18,vertical=False,thick=.0015)
        g.box(0.,-.012,3.291,1.377,.0015,.547,m.shade)
        g.verts[start:] = [(X+side*u,90.664+side*v,z) for u,v,z in g.verts[start:]]
    st.add('门口','绿上亮与校名',g,
           note='上亮绿色图案与校名据正反向可见部分近似，沿用工程已有题字字形。')


def _leaf(st,m,s,name):
    g = Shape()
    hinge = X-s*.687
    height = HEAD-.007
    end = .684
    def plate(u,v,z,h,mat,width=.045,off=0.):
        g.box(hinge+s*(u+v)*.5,Y+off,(z+h)*.5,v-u,width,h-z,mat)

    a,b = .259,.493
    low,high = 1.782,2.731
    for u,v,p,q in ((0.,a,SILL,height),(b,end,SILL,height),(a,b,SILL,low),(a,b,high,height)):
        plate(u,v,p,q,m.leaf)
    for u,v,p,q in ((a-.009,a+.011,low,high),(b-.011,b+.009,low,high),
                    (a-.009,b+.009,low-.01,low+.01),(a-.009,b+.009,high-.01,high+.01)):
        plate(u,v,p,q,m.frame,.051)
    plate(a+.006,b-.006,low+.006,high-.006,m.glass,.008)
    # A red-bordered warning plaque, abstract strokes for the small print.
    for sign in (-1,1):
        plate(.033,.238,2.319,2.452,m.red,.003,sign*.0232)
        plate(.039,.232,2.372,2.446,m.paper,.0012,sign*.025)
        for z in (2.394,2.423):
            for i in range(7):
                u = .052+i*.024
                plate(u,u+.016,z,z+.011,m.red,.001,sign*.026)
        for i,col in enumerate((m.jade,m.cream,m.silver,m.jade)):
            u = .045+.046*i
            plate(u,u+.039,2.328,2.364,col,.0012,sign*.025)
    if s<0:
        x = hinge+s*.603
        for j in (-1,1):
            for z in (1.809,1.941):
                g.rod((x,Y+j*.022,z),(x,Y+j*.042,z),.026,m.silver,16)
            g.rod((x,Y+j*.039,1.809),(x,Y+j*.081,1.809),.012,m.silver,12)
            g.rod((x,Y+j*.081,1.809),(x-s*.108,Y+j*.074,1.811),.011,m.silver,12)
    g.box(hinge+s*.194,Y-.032,height-.064,.259,.019,.058,m.frame)
    g.rod((hinge+s*.088,Y-.043,height-.053),(hinge+s*.316,Y-.071,height-.006),
          .006,m.silver,10)
    ob = st.add('门口',name,g,origin=(hinge,Y-.028,FLOOR),
                note='窄绿视窗，门轴在外侧。实拍推开，按告示保持常闭。')
    ob['内开示意角'] = -s*78
    ob['实拍敞开角'] = -s*105


def _trim_polygon(poly,a,b,c):
    edge = []
    for p,q in zip(poly,poly[1:]+poly[:1]):
        x,y = p
        X,Y = q
        h,k = a*x+b*y-c,a*X+b*Y-c
        if h>=0:
            edge.append(p)
        if h*k<0:
            t = h/(h-k)
            edge.append((x+(X-x)*t,y+(Y-y)*t))
    return edge


def _floor(st,m):
    g = Shape()
    stop = 90.673
    shell = [(WEST,stop),(WEST,BACK-WEST),(EAST,BACK-EAST),(EAST,stop)]
    section(g,shell,.763,FLOOR-.006,m.joint)
    # A diagonal grid with its dark border cut back to the existing end wall.
    for i in range(-4,5):
        for j in range(-4,5):
            cell = [(X+R*.83*(u-v),90.591-R*.83*(u+v)) for u,v in (
                (i+.0015,j+.0015),(i+.9985,j+.0015),(i+.9985,j+.9985),(i+.0015,j+.9985))]
            for a,b,c in ((1.,0.,WEST+.115),(-1.,0.,-EAST+.115),
                          (1.,1.,BACK+.176),(0.,-1.,-90.439)):
                cell = _trim_polygon(cell,a,b,c)
            if len(cell)>=3:
                section(g,cell,FLOOR-.006,FLOOR,m.terrazzo)
    for l,r in ((WEST,WEST+.115),(EAST-.115,EAST)):
        section(g,[(l,90.439),(l,BACK-l),(r,BACK-r),(r,90.439)],
                FLOOR-.006,FLOOR,m.trim)
    l,r = WEST+.115,EAST-.115
    section(g,[(l,BACK-l),(r,BACK-r),(r,BACK+.176-r),(l,BACK+.176-l)],
            FLOOR-.006,FLOOR,m.trim)
    cuboid(g,WEST,90.439,FLOOR-.006,EAST,90.570,FLOOR,m.trim)
    cuboid(g,WEST,90.570,FLOOR-.006,EAST,stop,FLOOR,m.terrazzo)
    cuboid(g,X-.698,90.673,FLOOR,X+.698,90.791,FLOOR+.0034,m.frame)
    for i in range(28):
        for j in range(3):
            a = pi/4 if (i+j)%2 else -pi/4
            x,y = X-.657+.0486*i,90.696+.036*j
            section(g,[(x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)) for u,v in (
                    (-.018,0.),(0.,-.004),(.018,0.),(0.,.004))],
                    FLOOR+.0033,FLOOR+.0043,m.silver)
    st.add('内衬','斜缝磨石与门槛压花',g)


def _sides(st,m):
    g = Shape()
    for s,x in ((1,WEST),(-1,EAST)):
        front = 90.5389
        back = BACK-x-.042
        length = front-back
        g.box(x+s*.019,(front+back)/2,2.507,.04,length,3.158,m.cream)
        g.box(x+s*.044,(front+back)/2,1.01,.021,length,.163,m.skirting)
        g.box(x+s*.04,(front+back)/2,1.686,.004,length,1.189,m.joint)
        n = round(length/.199)
        for j in range(4):
            for i in range(n):
                g.box(x+s*.044,back+length*(i+.5)/n,1.239+j*.298,.012,
                      length/n-.0034,.2946,m.tile)
        g.box(x+s*.045,(front+back)/2,2.29,.015,length,.016,m.skirting)
    # Returns which complete the wall above and below the recessed transom.
    for l,r in ((WEST,X-.761),(X+.761,EAST)):
        cuboid(g,l,90.503,FLOOR,r,90.54,4.089,m.cream)
        cuboid(g,l,90.491,FLOOR,r,90.505,FLOOR+.162,m.skirting)
    cuboid(g,X-.762,90.512,3.646,X+.762,90.54,4.089,m.cream)
    st.add('内衬','洞口白釉砖包边',g)


def _ceiling(st,m):
    g = Shape()
    end = 90.532
    section(g,[(WEST,end),(WEST,BACK-WEST),(EAST,BACK-EAST),(EAST,end)],
            4.056,4.14,m.ink)
    # Each batten lies parallel to the display.
    for j in range(32):
        s = BACK+.081+j*.108
        poly = [(WEST,s-WEST),(EAST,s-EAST),(EAST,s+.067-EAST),(WEST,s+.067-WEST)]
        poly = _trim_polygon(poly,0.,-1.,-end)
        if len(poly)>=3:
            section(g,poly,3.979,4.058,m.ceiling)
    st.add('内衬','斜格栅与暗色背板',g)

    g = Shape()
    g.box(1.42,-.368,3.919,1.971,.043,.072,m.cream)
    for u in (.581,.998,1.463,1.941):
        g.rod((u,-.366,3.91),(u,-.366,3.844),.017,m.silver)
        g.rod((u,-.366,3.855),(u,-.302,3.731),.047,m.cream,18)
        g.rod((u,-.304,3.732),(u,-.298,3.721),.04,m.bright,18)
    g.box(1.755,-1.143,3.952,1.068,.121,.065,m.cream)
    g.box(1.755,-1.143,3.919,1.008,.096,.01,m.bright)
    st.add('内衬','展墙轨灯与条灯',transform(g,TURN))


def _hydrant_mark(g,m,u):
    # Three legible red characters on the smoked glass, drawn as short strokes.
    glyphs = (
        ('01 22','04 25','09 27','31 42','50 53','81 72','39 33 83 89 79',
         '35 85','37 87'),
        ('12 14','82 64','40 44 36 28 09','44 56 68 89'),
        ('02 32','10 19','12 05','12 35','33 60 93','43 83','45 85',
         '38 98','63 68'))
    for j,glyph in enumerate(glyphs):
        for path in glyph:
            points = [(u-.145+.104*j+.009*int(i),-.122,2.521-.010*int(k))
                      for i,k in path.split()]
            for p,q in zip(points,points[1:]):
                beam(g,p,q,.0014,.0075,m.red,(0,1,0))


def _extinguisher(g,m):
    # Small freestanding case against the side return. Keep clear of the leaf.
    x,y = WEST+.18,BACK-WEST+.257
    floor = FLOOR
    for i in (-1,1):
        for j in (-1,1):
            g.box(x+i*.106,y+j*.149,floor+.021,.027,.029,.042,m.crimson)
    g.box(x,y,floor+.295,.241,.325,.512,m.crimson)
    g.box(x+.121,y,floor+.295,.009,.311,.499,m.red)
    g.box(x,y,floor+.553,.253,.338,.023,m.red)
    g.box(x-.016,y+.163,floor+.446,.11,.003,.033,m.yellow)
    for dz,width in ((.436,.205),(.409,.17),(.267,.182),(.151,.182)):
        g.box(x+.126,y,floor+dz,.002,width,.006,m.paper)
    for j in range(4):
        g.box(x+.126,y-.083+j*.055,floor+.479,.002,.039,.025,m.paper)
        g.box(x+.126,y-.066+j*.044,floor+.209,.002,.003,.111,m.paper)


def _display(st,m):
    g = Shape()
    # The raised cores stay behind the lining. A small return covers their seam.
    g.box(WIDTH*.5,.033,2.502,WIDTH,.067,3.167,m.cream)
    g.box(WIDTH*.5,-.006,1.010,WIDTH,.034,.164,m.skirting)
    g.box(WIDTH*.5,-.001,1.686,WIDTH,.004,1.189,m.joint)
    for u in range(14):
        for j in range(4):
            g.box(WIDTH*(u+.5)/14,-.005,1.239+.298*j,
                  WIDTH/14-.0034,.012,.2946,m.tile)
    g.box(WIDTH*.5,-.008,2.290,WIDTH,.016,.016,m.skirting)
    st.add('展墙','斜墙与四行瓷片',transform(g,TURN))

    g = Shape()
    # Fire cupboard on the short end, with the reel behind smoked glass.
    u = 2.238
    g.box(u,-.045,2.266,.623,.089,.836,m.ink)
    for s in (-1,1):
        g.box(u+s*.296,-.098,2.266,.039,.036,.841,m.silver)
        g.box(u,-.098,2.266+s*.401,.555,.036,.039,m.silver)
    for i,r in enumerate((.185,.158,.148,.135,.124,.111,.10,.087,.065,.026)):
        d = .091+.002*i
        col = m.red if i in (0,8) else (m.joint if i%2 else m.ink)
        g.rod((u+.039,-d+.0025,2.242),(u+.039,-d,2.242),r,col,32)
    g.rod((u-.166,-.092,1.955),(u-.166,-.092,2.178),.023,m.silver)
    g.rod((u-.208,-.092,2.153),(u-.121,-.092,2.153),.019,m.red)
    g.box(u,-.118,2.266,.557,.005,.766,m.dark)
    _hydrant_mark(g,m,u)
    g.box(u-.236,-.13,2.255,.018,.021,.121,m.frame)
    g.box(u,-.017,1.778,.405,.013,.111,m.red)
    for j in range(4):
        g.box(u-.144+j*.096,-.025,1.778,.074,.004,.077,m.tile)
    # The small green placard is intentionally unlettered.
    g.box(1.992,-.021,2.749,.335,.023,.111,m.jade)
    g.box(1.897,-.018,2.376,.066,.017,.079,m.tile)
    g.verts[:] = [(2.414+(a-u)*.862,b,z) for a,b,z in g.verts]
    g = transform(g,TURN)
    _extinguisher(g,m)
    st.add('展墙','银框消防箱与卷盘',g)

    g = Shape()
    # The narrow side panel returns along the retained school wing. The
    # illustrated sheets are reduced to their actual columns and colour bands.
    g.box(1.168,-.034,2.988,1.898,.069,1.393,m.crimson)
    g.box(1.168,-.073,2.988,1.799,.019,1.293,m.paper)
    g.box(2.104,-.072,2.988,.045,.035,1.396,m.brass)
    for s in (-1,1):
        g.box(1.168,-.098,2.988+s*.671,1.868,.02,.041,m.red)
        g.box(1.168+s*.915,-.098,2.988,.038,.02,1.310,m.red)
    rng = Random(302)
    # Beige footer and five framed cards.
    for j in range(6):
        h = 2.457+j*.174
        g.box(.624,-.085,h,.634,.008,.159,m.ink if j else m.sand)
        g.box(.624,-.090,h,.62,.004,.146,m.tile if j else m.brass)
        for k in range(4):
            w = rng.uniform(.371,.589) if j else rng.uniform(.278,.518)
            g.box(.331+w*.5,-.093,h+.042-.028*k,w,.003,.006,
                  m.ink if j else m.paper)
    for i in range(7):
        g.box(.353+i*.089,-.089,3.536,.053,.012,.043,m.crimson)
    # Circular seal, three small cards, one long article and a red photo field.
    g.rod((1.135,-.082,3.299),(1.135,-.086,3.299),.103,m.ink,28)
    g.rod((1.135,-.085,3.299),(1.135,-.088,3.299),.092,m.paper,28)
    g.rod((1.135,-.087,3.299),(1.135,-.091,3.299),.044,m.ink,24)
    g.box(1.134,-.085,2.734,.246,.01,.696,m.sand)
    for j in range(3):
        h = 2.504+j*.190
        g.box(1.134,-.091,h,.217,.004,.157,m.tile)
        g.box(1.069,-.095,h,.068,.004,.131,m.blue)
        for k in range(4):
            g.box(1.17,-.095,h+.038-.025*k,.112,.004,.006,m.ink)
    g.box(1.524,-.086,2.65,.469,.009,.524,m.sand)
    for j in range(14):
        w = rng.uniform(.308,.435)
        g.box(1.308+w*.5,-.093,2.876-.034*j,w,.004,.006,m.ink)
    for j in range(3):
        w = rng.uniform(.506,.735)
        g.box(1.292+w*.5,-.087,3.027-.035*j,w,.01,.007,m.ink)
    for i in range(3):
        u = 1.408+i*.242
        g.box(u,-.085,3.275,.233,.008,.261,m.blue if i!=2 else m.sand)
        g.box(u,-.091,3.221,.233,.008,.103,m.ink)
        g.box(u,-.095,3.266,.233,.006,.026,m.red)
    for i in range(7):
        g.box(1.366+i*.093,-.089,3.530,.057,.012,.043,m.crimson)
    g.box(1.914,-.086,2.65,.267,.009,.524,m.red)
    for j in range(2):
        g.box(1.914,-.092,2.522+j*.258,.234,.004,.234,m.ink)
        g.box(1.914,-.095,2.571+j*.258,.224,.003,.086,m.blue)
    g.box(1.957,-.098,2.507,.131,.003,.145,m.paper)
    g.box(1.168,-.107,2.988,1.781,.004,1.308,m.smoke)
    g = transform(g,TURN)
    x,y = EAST-.079,88.604
    g.box(x,y,2.988,.062,2.095,1.393,m.brass)
    g.box(x-.032,y,2.988,.006,2.053,1.334,m.sand)
    for j in range(15):
        w = rng.uniform(1.39,1.873)
        g.box(x-.036,89.583-.5*w,3.471-j*.064,.003,w,.011,m.ink)
    for i in range(24):
        h = rng.uniform(.018,.073)
        g.box(x-.036,y-.966+i*.084,2.345+h*.5,.004,.083,h,m.ink)
    g.box(x-.039,y,2.988,.003,2.054,1.344,m.smoke)
    st.add('展墙','红框玻璃展陈与金边',g,
           note='为避让现有教学楼主体，金色侧页暂沿左墙折回。保留色块、分栏与装框，不推定公告文字及人员。')


def apply():
    st = Study(None,TAG,Matrix.Identity(4),True,NOTE)
    _open(st)
    m = finishes()
    _portal(st,m)
    for s,name in zip((1,-1),LEAVES):
        _leaf(st,m,s,name)
    _floor(st,m)
    _sides(st,m)
    _ceiling(st,m)
    _display(st,m)
    out = st.record()
    out['checks'] = verify()
    return out


def verify():
    sc = scene('31')
    items = [ob for ob in sc.objects if ob.type=='MESH' and ob.name.startswith(TAG)]
    require(len(items)==12 and all(len(ob.users_scene)==1 for ob in items),
            'Foyer pieces belong in the walkable scene only')
    wall = _private(LOGGIA,19024)
    blind = _private(FRONT,1256)
    old = _private(SHELL,1684)
    h = _points(wall,432)
    require(all(abs(a.z-3.704)<.0002 for a in h[:4]) and
            all(abs(a.z-15.7374)<.001 for a in h[4:]),'Foyer lintel and upper wall')
    require(abs(_points(old,8)[2].y-90.301)<.001,'Tower core')
    for s,name in zip((1,-1),LEAVES):
        ob = sc.objects[TAG+name]
        hinge = Vector((X-s*.687,Y-.028,FLOOR))
        require((ob.matrix_world.translation-hinge).length<.0001 and
                abs(ob.rotation_euler.z)<.001 and ob['内开示意角']==-s*78 and
                ob['实拍敞开角']==-s*105,
                'Fire door pivot and normal state')

    # Check actual surfaces: outside the door, at the tread plate, and
    # inside the former stone projection, where the floor must stay clear.
    bvh = tree(items+[wall,blind,old],Matrix.Identity(4))
    def trace(x,y,z,vec):
        p,_,_,_ = bvh.ray_cast(Vector((x,y,z)),Vector(vec),8.)
        require(p is not None,'Foyer open seam')
        return p

    floor = []
    for dx in (-.485,.186,.471):
        for y in (91.081,90.723,90.493,89.911,89.473):
            p = trace(X+dx,y,1.768,(0.,0.,-1.))
            require(abs(p.z-FLOOR)<.006,f'Foyer floor {dx} {y} {p.z}')
            floor.append(p.z)
        q = trace(X+dx,90.37,1.566,(0.,-1.,0.))
        require(abs(q.x+q.y-BACK)<.051,'White tile return')
        top = trace(X+dx,89.972,2.14,(0.,0.,1.))
        require(3.81<top.z<4.09,'Foyer ceiling')
    for z in (1.44,2.223,3.313):
        for s in (-1,1):
            p = trace(X+s*.322,91.34,z,(0.,-1.,0.))
            require(90.627<p.y<90.738,'Foyer door, glass or fanlight')
    # Sample along the display normal to distinguish the two glass fronts
    # and verify each row against the visible tile face, including its seam.
    for u,z,depth in ((1.001,2.724,.109),(2.237,2.267,.1205),
                      *((.892,1.239+.298*j,.011) for j in range(4))):
        start = TURN@Vector((u,-.56,z))
        end = trace(*start,(-R,-R,0.))
        require(abs((end.x+end.y-BACK)*R-depth)<.001,'Display and porcelain wall')
    # The front of the folded brass page stays on the foyer side of the
    # old teaching wing. No wall behind it is opened or displaced.
    p = trace(-37.761,88.597,2.719,(1.,0.,0.))
    require(abs(p.x-(EAST-.1195))<.001,'Foyer display return')
    for z,x in ((.993,-37.163),(1.219,-37.1495),(2.219,-37.151)):
        p = trace(-37.923,91.031,z,(1.,0.,0.))
        require(abs(p.x-x)<.001,'Arcade red brick and black borders')
    return dict(pieces=len(items),door_leaves=2,closed=True,
                threshold=[round(min(floor),4),round(max(floor),4)],
                floor_samples=len(floor),head=HEAD,display_plane=BACK,white_tile_rows=4,brick_rows=21)
