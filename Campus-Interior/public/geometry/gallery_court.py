# SPDX-License-Identifier: GPL-3.0-or-later
"""Bamboo court between the chemistry windows and the curved walk.

The upper equipment stays with the shifted walls. Only the grille and the
windows closest to the corridor have independent near-view observations.
"""
from math import atan, cos, sin
from random import Random

from mathutils import Matrix, Vector

from kit import Shape, scene
from gallery_cases import rim
from gallery_fittings import TAG, finish
from gallery_lab import B, FACET, JUNCTION, POCKET, YAW, WINDOW, Skin, front, infill, sloping
from survey_parts import cuboid, grain, require, section, tree


SASHES = (429,430,431)
UNITS = (0,5,6,16,17,28,29,40)
DEVICE = '竹院窗外机组'
WALL = '竹院红砖窗间墙与磨石台'
LIGHTS = '竹院白框推窗及上亮'
SCREEN = '竹院墨绿百叶与横撑'
BORDER = '竹院弧边与西侧磨石面'
GROUND = '竹院土面和枯叶'
NEAR = (-65.273,-59.664)
FAR = (-59.198,-57.255)
UPPER = ((-65.273,-62.495),(-62.196,-59.664),FAR)
BOTTOM,HEAD = 2.273,3.834
LOW,HIGH = 4.127,4.823
BASE = (-64.674,1.326)


def _unit(i):
    return '室外机'+(f'.{i:03}' if i else '')


def _location(old,i):
    x,z = (old.x,old.z) if i else BASE
    # Original .016 and .017 overlap by 165 mm. Keep their midpoint and
    # the original storey heights, with a narrow service gap between pads.
    if i in (16,17):
        x += -.109 if i==16 else .109
    y = front(x)+(old.y-143.619 if i else .006)
    return Vector((x,y,z))


def originals():
    sc,base = scene('31'),scene('01')
    swaps = {WINDOW+str(i):None for i in SASHES}
    for i in UNITS:
        name = _unit(i)
        src = sc.objects[name]
        old = src.matrix_world.translation
        require(src==base.objects[name] and -66.1<old.x<-59.8 and abs(old.y-143.61)<.02,
                'Laboratory air conditioner')
        dst = src.copy()
        dst.name = TAG+DEVICE+f'·{i:03}'
        dst.matrix_world = (Matrix.Translation(_location(old,i)) @ Matrix.Rotation(atan(YAW),4,'Z') @
                            Matrix.Translation(-old) @ src.matrix_world)
        dst['HZ2_基准'] = name
        dst['HZ2_原机位'] = tuple(old)
        dst['HZ2_依据'] = ('跟随原楼层墙面移位，上层各机组没有单独复测。' if i else
                         '窗下可见绿色横百叶，后方机组位置按罩体和原机型估计。')
        if i in (16,17):
            dst['HZ2_依据'] += ' 两台原有交叠，各沿窗向外让开约 11 厘米。'
        swaps[name] = dst
    return swaps


def grille(st,p):
    g = Shape()
    green = finish('竹院百叶绿漆',(.011,.108,.097),.39,.41)
    top = finish('竹院百叶亮边',(.027,.157,.135),.34,.39)
    shade = finish('竹院百叶阴面',(.008,.047,.044),.47,.22)
    x,_ = BASE
    w = .617
    # A folded angle on each side, open at the top. A thin return on every
    # blade keeps the sawtooth profile visible in the reverse view.
    # Mounting pads close the gap between the machine's original landing
    # and the stone wall. The screen hangs on separate anchor straps.
    for a in (-.291,.344):
        g.box(x+a,-.023,1.244,.107,.027,.174,p.plinth)
    for a in (-w,w):
        g.box(x+a,-.403,1.633,.019,.693,.039,green)
        g.box(x+a,-.739,1.647,.037,.032,.973,green)
        g.box(x+a,-.747,1.647,.041,.021,.952,shade)
        g.box(x+a,-.053,1.639,.036,.038,1.002,green)
        for z in (1.194,2.119):
            g.box(x+a,-.391,z,.035,.701,.027,green)
            g.box(x+a,-.036,z,.047,.063,.057,green)
            g.box(x+a,-.737,z,.055,.066,.041,top)
            g.rod((x+a,-.779,z),(x+a,-.765,z),.009,p.silver,8)
    for j in range(11):
        z = 1.229+j*.084
        for sign in (-1,1):
            u = x+w*sign
            pairs = [(u+.017*sign,-.74,z-.028),(u+.017*sign,-.051,z-.028),
                     (u-.041*sign,-.051,z+.012),(u-.041*sign,-.74,z+.012)]
            if sign<0:
                pairs.reverse()
            g.shell(pairs,[(a,b,c+.007) for a,b,c in pairs],green)
            g.box(u+.017*sign,-.397,z-.029,.008,.698,.016,top)
        g.shell([(x-w,-.773,z-.028),(x+w,-.773,z-.028),
                 (x+w,-.714,z+.012),(x-w,-.714,z+.012)],
                [(x-w,-.773,z-.022),(x+w,-.773,z-.022),
                 (x+w,-.714,z+.018),(x-w,-.714,z+.018)],green)
        g.box(x,-.773,z-.03,2*w,.008,.016,top)
        g.box(x,-.716,z+.011,2*w,.006,.011,shade)
    for z in (1.186,2.128):
        g.box(x,-.748,z,2*w,.049,.028,green)
        g.box(x,-.759,z+.013,2*w,.031,.006,top)
    st.add('竹院',SCREEN,sloping(g),
           note='落水管后窗下可见绿百叶和侧翼，按半遮挡视角估计横片节距和宽度。')


def _sill(g,a,b,p):
    # Narrow sloping drip edge in a continuous line under both banks.
    g.shell([(a,-.127,2.129),(b,-.127,2.129),(b,.149,2.129),(a,.149,2.129)],
            [(a,-.127,2.156),(b,-.127,2.156),(b,.149,2.187),(a,.149,2.187)],p.cream)
    g.box((a+b)*.5,-.114,2.122,b-a,.017,.016,p.seam)
    cuboid(g,a,-.012,2.166,b,.115,BOTTOM,p.plinth)
    for z in (2.189,2.252):
        g.box((a+b)*.5,-.015,z,b-a,.011,.006,p.seam)


def _parapet(g,p,rng):
    # The header over the high windows is a shallow brick band. Its lower
    # edge sits a little forward of the pier and casts a visible shadow.
    for a,b in (NEAR,FAR):
        infill(g,p,a,b,HEAD,LOW,rng)
        g.box((a+b)*.5,-.008,HEAD+.009,b-a,.027,.018,p.seam)
    infill(g,p,UPPER[0][1],UPPER[1][0],LOW,HIGH,rng)
    start = -65.588
    infill(g,p,B,start,2.131,HIGH,rng)
    for a,b in ((start,NEAR[0]),(NEAR[1],FAR[0]),(FAR[1],JUNCTION)):
        infill(g,p,a,b,BOTTOM,HIGH,rng)
    for x in (NEAR[1]+.101,FAR[1]+.054):
        cuboid(g,x-.052,-.031,2.17,x+.052,.018,HIGH,p.joint)
        for j in range(46):
            g.box(x,-.032,2.17+(j+.5)*.05762,.109,.012,.0538,rng.choice(p.bricks))
    cuboid(g,B,-.018,.637,JUNCTION,POCKET+.042,2.129,p.plinth)
    cuboid(g,B,-.062,2.036,start,.018,2.064,p.seam)
    cuboid(g,B,-.073,2.051,start,.097,2.088,p.plinth)
    cuboid(g,B,-.082,2.087,start,.185,2.131,p.plinth)
    cuboid(g,start,.209,2.129,JUNCTION,POCKET+.042,BOTTOM,p.plinth)
    for a,b in ((start,NEAR[0]),(NEAR[1],FAR[0]),(FAR[1],JUNCTION)):
        cuboid(g,a,-.007,2.165,b,.21,BOTTOM,p.joint)
    cuboid(g,B,-.028,.846,JUNCTION,-.015,.938,p.seam)
    cuboid(g,B,-.023,.932,JUNCTION,-.012,.965,p.plinth)
    for j in range(1,8):
        x = B+j*(JUNCTION-B)/8
        g.box(x,-.019,1.545,.004,.004,1.157,p.seam)
    _sill(g,start,JUNCTION,p)
    cuboid(g,B,-.027,HIGH,JUNCTION,.052,5.145,p.joint)
    cuboid(g,B,.041,HIGH,JUNCTION,POCKET+.046,4.951,p.cream)
    for j in range(5):
        a = B-.111*(j%2)
        while a<JUNCTION:
            u,v = max(B,a),min(a+.2244,JUNCTION)
            if v-u>.014:
                g.box((u+v)*.5,-.031,HIGH+(j+.5)*.061,v-u-.003,.012,.057,rng.choice(p.bricks))
            a += .2244
    cuboid(g,B,-.041,HIGH,JUNCTION,.017,HIGH+.053,p.bricks[1])
    cuboid(g,B,-.037,5.126,JUNCTION,.05,5.151,p.cream)
    cuboid(g,B,-.014,5.147,JUNCTION,.031,5.291,p.cream)


def _rail(g,x,z,width,material):
    # Two narrow grooves on the projecting aluminium rail.
    for dz in (-.018,.018):
        g.box(x,.034,z+dz,width,.017,.006,material)


def _bank(g,p,a,b,n,colours,white,seal):
    w,h = b-a,HEAD-BOTTOM
    x,z = (a+b)*.5,(BOTTOM+HEAD)*.5
    cuboid(g,a,.269,BOTTOM,b,POCKET+.05,HEAD,p.toplight)
    rim(g,x,z,w,h,.099,.132,.037,p.rim)
    rim(g,x,z,w-.012,h-.01,.091,.135,.034,white)
    # Alternate runners and paired uprights. The sashes are shut. The solid
    # shade behind the second skin gives the glazing depth without a room.
    for j,y in enumerate((.111,.066,.102,.054,.064,.122,.125,.073)[:n]):
        width = (w-.058)/n
        k = a+.029+(j+.5)*width
        rim(g,k,z,width,h-.07,y+.012,.062,.043,white)
        rim(g,k,z,width-.084,h-.155,y+.026,.01,.007,seal)
        g.box(k,y+.036,z,width-.095,.009,h-.166,colours[j%3])
        g.box(k,y+.123,z,width-.085,.010,h-.157,p.grey)
        g.box(k,y-.014,BOTTOM+.067,width-.087,.018,.028,white)
        if j in (1,3,6):
            xh = k-width*.5+.048
            for dz in (.035,.272):
                g.box(xh,y-.022,z+dz,.033,.021,.021,p.silver)
                g.rod((xh,y-.031,z+dz),(xh+.098,y-.031,z+dz),.008,white,9)
        if j in (2,4,7):
            for z0 in (BOTTOM+.112,HEAD-.131):
                g.rod((k-width*.5+.031,y-.019,z0),(k-width*.5+.031,y-.019,z0+.036),
                      .006,p.brass,8)
    for z0 in (BOTTOM+.037,HEAD-.037):
        g.box(x,.061,z0,w-.048,.047,.061,white)
        _rail(g,x,z0,w-.05,p.plinth)
    for a0 in (a+.018,b-.018):
        g.box(a0,.046,z,.032,.06,h-.024,white)


def _upper(g,p,a,b,colours,white,seal):
    w,h = b-a,HIGH-LOW
    x,z = (a+b)*.5,(LOW+HIGH)*.5
    cuboid(g,a,.211,LOW,b,POCKET+.051,HIGH,p.toplight)
    rim(g,x,z,w,h,.131,.094,.049,white)
    g.box(x,.124,z,.068,.072,h-.097,white)
    g.box(x,.088,z,.012,.012,h-.101,p.plinth)
    for j in (-1,1):
        k = x+j*(w-.029)*.25
        width = w*.5-.082
        rim(g,k,z,width,h-.097,.126,.011,.006,seal)
        g.box(k,.146,z,width-.01,.01,h-.105,colours[j+1])
    g.box(x,.094,LOW+.029,w,.042,.059,white)


def windows(st,p):
    g = Shape()
    _parapet(g,p,Random(8237))
    st.add('竹院',WALL,sloping(g),
           note='近景可见下窗通长、上亮由一根面砖柱分隔。磨石窗台带滴水线。')
    g = Shape()
    white = finish('竹院铝框粉白',(.766,.788,.795),.32,.28)
    seal = finish('竹院玻璃胶条',(.067,.092,.092),.49)
    colours = [finish('竹院薄青玻璃'+str(j),c,.29,.29,.808) for j,c in enumerate((
        (.192,.321,.341),(.163,.289,.316),(.169,.293,.31)))]
    _bank(g,p,*NEAR,8,colours,white,seal)
    _bank(g,p,*FAR,3,colours,white,seal)
    for a,b in UPPER:
        _upper(g,p,a,b,colours,white,seal)
    st.add('竹院',LIGHTS,sloping(g),
           note='近排六扇可交叉定位，左端两扇按分格补齐。东段受竹遮挡，到既有墙角前按邻跨延续。')


# Retain the northern paving line from the curved walk, sampled at the
# original joints. This strip ends at the current return of the laboratory.
WEST = -65.565
SOIL = .835
LIP = .8848
EDGE = ((WEST,146.37924),(-65.53908,146.37308),(-65.49215,146.36187),
        (-64.80618,146.19722),(-64.76182,146.18655),(-64.08809,146.02550),
        (-64.04289,146.01472),(-63.36044,145.85196),(-63.31469,145.84100),
        (-62.62867,145.67558),(-62.58281,145.66442),(-61.89815,145.49534),
        (-61.85257,145.48391),(-61.17435,145.31019),(-61.12939,145.29842),
        (-60.46253,145.11910),(-60.41851,145.10693),(-59.768,144.92104),
        (-59.72528,144.90839),(-59.09620,144.71497),(-59.05510,144.70181),
        (-58.45243,144.49988),(-58.41329,144.48612),(-57.84201,144.27472),
        (-57.80518,144.26033),(-57.2698,144.03858),(-57.23541,144.02354),
        (JUNCTION,143.97035))


def _edge(x):
    require(WEST<=x<=JUNCTION,'Bamboo border station')
    for (u,y),(v,z) in zip(EDGE,EDGE[1:]):
        if x<=v:
            return y+(z-y)*(x-u)/(v-u)


def planting(x):
    """Recommended stem centres, including clearance under the screen."""
    if not -64.51<=x<=-57.605:
        return None
    upper = front(x)-.36
    if x<=-63.94:
        upper = min(upper,147.29)
    return _edge(x)+.20,upper,SOIL


def _fall(g,x,y,z,angle,length,curl,width,colour):
    # Slim folded blades on the soil. A shallow closed prism gives them
    # a visible edge from the low camera at the gate.
    u,v = cos(angle),sin(angle)
    outline = [(-.48,.0),(-.22,-.46),(.12,-.51),(.46,-.12),(.53,.0),
               (.22,.36),(-.031,.51),(-.296,.27)]
    def point(i,j,h):
        return (x+u*i*length-v*j*width,y+v*i*length+u*j*width,
                z+curl*(i+.48)+h)
    g.shell([point(i,j,.0) for i,j in outline],
            [point(i,j,.00078) for i,j in outline],colour)


def garden(st,p):
    g = Shape()
    stone = finish('竹院边石',(.347,.307,.254),.74)
    grain(stone,84.,.0011,.21)
    bed = finish('竹院边石底',(.244,.195,.151),.92)
    moss = finish('竹院散落叶下腐殖土',(.115,.073,.041),.93)
    grain(moss,75.,.0031,.46)
    lo,hi = -64.693,JUNCTION-.314
    # The west paving ties into the landing at x=-65.587. The first stem
    # grows beyond a flat margin of roughly 85 cm inside the short iron rail.
    a = WEST-.024
    west = [(a,_edge(WEST)-.018),(lo,_edge(lo)-.011),
            (lo,front(lo)+.013),(a,front(a)+.013)]
    section(g,west,.027,LIP-.034,bed)
    section(g,west,LIP-.035,LIP,stone)
    for u,v in ((lo,hi),(hi,JUNCTION)):
        x0 = _edge(u)+.137 if u==hi else front(u)-.164
        x1 = _edge(v)+.137 if u==hi else front(v)-.164
        strip = [(u,x0),(v,x1),(v,front(v)+.016),(u,front(u)+.016)]
        section(g,strip,.037,LIP-.029,bed)
        section(g,strip,LIP-.03,LIP-.005,stone)
    curb = [(lo,_edge(lo)),*[(x,y) for x,y in EDGE if lo<x<JUNCTION],(JUNCTION,_edge(JUNCTION))]
    for j,((x,y),(a,b)) in enumerate(zip(curb,curb[1:])):
        edge = [(x,y-.014),(a,b-.014),(a,b+.142),(x,y+.142)]
        section(g,edge,.036,LIP-.041,bed)
        section(g,edge,LIP-.042,LIP-.001,(stone,p.plinth,stone)[j%3])
        if j:
            g.box(x,y+.065,LIP-.002,.003,.148,.002,p.seam)
    st.add('竹院',BORDER,g,note='西侧土石交线由贴近栏杆的两帧反投到廊面。沿线边石宽度与地基厚度估计。')
    g = Shape()
    raw = [(lo,_edge(lo)+.141),*[(x,y+.141) for x,y in EDGE if lo<x<hi],
           (hi,_edge(hi)+.141),(hi,front(hi)-.163),(lo,front(lo)-.163)]
    section(g,raw,.028,SOIL,moss)
    colours = [finish('竹院宿叶'+str(j),c,.87) for j,c in enumerate((
        (.222,.158,.074),(.388,.263,.145),(.151,.139,.046),
        (.401,.317,.171),(.111,.081,.037),(.219,.187,.114)))]
    rng = Random(3760)
    for j in range(357):
        x = rng.uniform(lo+.066,min(hi-.079,lo+2.3) if j<132 else hi-.079)
        y = rng.uniform(_edge(x)+.225,front(x)-.246)
        _fall(g,x,y,SOIL+.00013,rng.uniform(-3.14,3.14),rng.uniform(.046,.127),
              rng.uniform(.001,.007),rng.uniform(.01,.023),rng.choice(colours))
    st.add('竹院',GROUND,g,note='竹下散落的窄枯叶随土面分布。土高及远离短栏的院角范围按相邻台基估计。')


def install(st):
    p = Skin()
    windows(st,p)
    grille(st,p)
    garden(st,p)


def verify():
    sc,src = scene('31'),scene('01')
    parts = [sc.objects[TAG+k] for k in (WALL,LIGHTS,SCREEN,BORDER,GROUND)]
    require(all(list(a.users_scene)==[sc] for a in parts),'Bamboo court links')
    for i in SASHES:
        key = WINDOW+str(i)
        require(key in src.objects and key not in sc.objects,'Superseded classroom window')
    for i in UNITS:
        name = _unit(i)
        source = src.objects[name]
        ob = sc.objects[TAG+DEVICE+f'·{i:03}']
        # The inactive 01 scene can have unevaluated world matrices on load.
        want = _location(Vector(ob['HZ2_原机位']),i)
        require(name not in sc.objects and ob.data==source.data and
                list(ob.users_scene)==[sc] and ob.parent==source.parent and
                (ob.matrix_world.translation-want).length<.0001 and
                abs(ob.matrix_world.col[0].y-ob.matrix_world.col[0].x*YAW)<.0001,
                'Bamboo air conditioner')
    pair = [sc.objects[TAG+DEVICE+f'·{i:03}'] for i in (16,17)]
    ends = [[(ob.matrix_world@Vector(v)).x for v in ob.bound_box] for ob in pair]
    require(min(ends[1])-max(ends[0])>.025,'Bamboo mounting clearance')
    facade = tree(parts[:2]+[sc.objects[TAG+FACET]],Matrix.Identity(4))
    shield = tree([parts[2]],Matrix.Identity(4))
    base = tree(parts[3:],Matrix.Identity(4))

    def probe(group,x,z,expected,message):
        y = front(x)
        q = group.ray_cast(Vector((x,y-1.,z)),Vector((0.,1.,0.)),1.72)[0]
        require(q and abs(q.y-y-expected)<.001,message)

    for (a,b),n in ((NEAR,8),(FAR,3)):
        for j,depth in enumerate((.111,.066,.102,.054,.064,.122,.125,.073)[:n]):
            x = a+.029+(j+.5)*(b-a-.058)/n
            probe(facade,x,3.294,depth+.0315,'Bamboo sliding sashes')
    for a,b in UPPER:
        for t in (.27,.72):
            probe(facade,a+t*(b-a),4.433,.141,'Bamboo high panes')
    for x in (-64.33,-61.709,-58.984):
        probe(facade,x,2.147,-.127,'Stone sill depth')
    for j in range(11):
        probe(shield,BASE[0],1.199+j*.084,-.777,'Louver leading edge')
    for x in (-64.377,-63.095,-61.317,-58.236):
        a,b,z = planting(x)
        for y in (a,(a+b)*.5,b):
            q = base.ray_cast(Vector((x,y,1.12)),Vector((0.,0.,-1.)),.6)[0]
            require(q and z-.0002<q.z<z+.009,'Bamboo soil')
        q = base.ray_cast(Vector((x,_edge(x)+.066,1.12)),Vector((0.,0.,-1.)),.6)[0]
        require(q and abs(q.z-LIP+.001)<.001,'Bamboo stone edge')
    return dict(retired_windows=len(SASHES),screened_unit=1,other_units=len(UNITS)-1,
                banks=(NEAR,FAR),sashes=(8,3),transoms=(2,2,2),levels=((BOTTOM,HEAD),(LOW,HIGH)),
                leaves=357,soil=SOIL,margin=(WEST,-64.693))
