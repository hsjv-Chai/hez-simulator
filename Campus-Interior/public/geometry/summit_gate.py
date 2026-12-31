# SPDX-License-Identifier: GPL-3.0-or-later
"""Fifth-floor roof threshold. All sizes in metres. No image or font dependencies."""
from math import sin, cos, tau, pi
from random import Random
from mathutils import Vector
from kit import Shape
from summit_parts import pipe, smooth
from survey_parts import colour, grain, cuboid, section, ball

# Simultaneous two-view fit to V26 at 132.493 and 133.493 s.
# Checked separately against 132.892 s and the upper frame at 114.560 s.
# The structure is to scale with the rest of the tower, not a measured survey.
LEFT, RIGHT = -2.7715, -1.8265
HEAD = 2.824
WALL, OUTSIDE = 3.080, 3.375
STONE0, STONE1, LEDGE = -3.055, -1.565, .288
GROUP = '五层小门与墙角'
X, Y = 2.946, 2.102


def _palette(original):
    p = original.copy()
    # Coated folded steel. Warm flaked undercoat shows along the folded edges and
    # adjacent to the rivets.
    for name, rgb, rough, metal, coat, variation in (
        ('wine', (.065, .014, .019), .37, .42, .25, .21),
        ('plum', (.044, .010, .014), .43, .37, .18, .27),
        ('rust', (.098, .030, .024), .51, .34, .11, .27),
        ('lip', (.181, .074, .043), .32, .56, .22, .47),
        ('pin', (.203, .103, .059), .32, .63, .18, .32),
        ('chip', (.354, .25, .146), .51, .18, .05, .57),
        ('resin', (.784, .767, .7), .41, .025, .09, .089),
        ('cuff', (.71, .682, .627), .48, .03, .084, .17),
        ('noser', (.071, .065, .062), .317, .43, .06, .32),
    ):
        mat = p[name] = colour('J5·闸·'+name, rgb, rough, metal)
        grain(mat, 168., .00031, variation, (1., 1., .63))
        bs = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        bs.inputs['Coat Weight'].default_value = coat
        bs.inputs['Coat Roughness'].default_value = rough*.69
    return p


def _scumbled(stone, name):
    """Modulate stone locally with the red, cyan and yellow smudges at this door."""
    mat = stone.copy()
    mat.name = 'J5·闸·阶面'+name
    t = mat.node_tree
    bs = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    source = bs.inputs['Base Color']
    prev = source.links[0].from_socket
    uv = next(n for n in t.nodes if n.type == 'TEX_COORD').outputs['Generated']
    noise = t.nodes.new('ShaderNodeTexNoise')
    noise.location = (-880,-590)
    noise.inputs['Scale'].default_value = 47.
    noise.inputs['Detail'].default_value = 4.5
    t.links.new(uv,noise.inputs['Vector'])
    for i,(center,extent,rgb) in enumerate((
        ((.122,.596,.994),(.077,.153,.175),(.046,.37,.444)),
        ((.371,.558,.622),(.049,.097,.384),(.406,.042,.039)),
        ((.862,.120,.498),(.194,.143,.113),(.733,.527,.043)),
    )):
        y = -870-294*i
        def node(kind, x):
            n = t.nodes.new('ShaderNode'+kind)
            n.location = (x,y)
            return n
        sub = node('VectorMath',-900)
        sub.operation = 'SUBTRACT'
        sub.inputs[1].default_value = center
        t.links.new(uv,sub.inputs[0])
        scale = node('VectorMath',-700)
        scale.operation = 'DIVIDE'
        scale.inputs[1].default_value = extent
        t.links.new(sub.outputs[0],scale.inputs[0])
        fade = node('TexGradient',-485)
        fade.gradient_type = 'SPHERICAL'
        t.links.new(scale.outputs[0],fade.inputs[0])
        lift = node('Math',-280)
        lift.operation = 'MULTIPLY'
        t.links.new(noise.outputs['Fac'],lift.inputs[0])
        t.links.new(fade.outputs['Fac'],lift.inputs[1])
        mix = node('MixRGB',-58)
        t.links.new(lift.outputs[0],mix.inputs[0])
        t.links.new(prev,mix.inputs[1])
        mix.inputs[2].default_value = (*rgb,1.)
        prev = mix.outputs[0]
    t.links.new(prev,source)
    return mat


def _treads(st, p, base):
    # The dark granite borders continue down both cheeks. Slabs project a little
    # past the risers, with a slim rounded arris and a pair of anti-slip grooves.
    a, b, g = STONE0, STONE1, Shape()
    rise = LEDGE/2
    surface = {k:_scumbled(p[k],k) for k in ('granite','inlay')}
    for i in range(2):
        y = 2.5155 + i*.300
        z = base + i*rise
        top = z + rise
        deep = WALL
        for l, r, key in ((a, a+.084, 'inlay'), (a+.084, b-.097, 'granite'),
                          (b-.097, b, 'inlay')):
            m = surface[key]
            cuboid(g, l+.00055, y+.017, z, r-.00055, WALL-.001, top-.029, m)
            # Outline runs around the nose in YZ, extruded along +X.
            profile = [(y+.0027,top-.0284),(deep,top-.0284),(deep,top),
                       (y+.026,top),(y+.026,top-.0015),(y+.022,top-.0015),
                       (y+.022,top),(y+.018,top),(y+.018,top-.0015),
                       (y+.014,top-.0015),(y+.014,top),(y+.003,top),(y+.0009,top-.00085),(y,top-.003),
                       (y,top-.0255),(y+.0008,top-.0276)]
            g.shell([(l+.00055,u,h) for u,h in profile],
                    [(r-.00055,u,h) for u,h in profile], m)
            cuboid(g, l+.0005, y+.018, top-.029, r-.0005, deep-.002,
                   top-.0284, p['joint'])
        for h in (top-.0046, top-.0115):
            g.box((a+b)/2,y+.00045,h,b-a-.003,.00188,.0034,p['noser'])
        # Rib faces end flush with the top of the stone.
        for j in range(2):
            g.box((a+b)/2,y+.016+j*.008,top-.00088,b-a-.002,.004,.00124,p['ash'])
        for x in (a+.084, b-.097):
            cuboid(g, x-.00054,y+.0176,z,x+.00054,deep-.001,top-.0004,p['joint'])
    st.add(GROUP,'屋面门前双阶',g,
           note='单独两级浅黄石阶，深灰侧条及细防滑槽。踏宽和高度按门洞比例估建。')


def _sash(st, p, bottom, top):
    """One fixed roof-side light, its high transom and rebated painted guides."""
    a, b = LEFT, RIGHT
    mid = (a+b)*.5
    width = b-a
    g = Shape()
    # The sill spans the reveal, including the part outside the sliding track.
    cuboid(g,a,WALL,bottom,b,OUTSIDE,bottom+.009,p['worn'])
    for x, sign in ((a,1),(b,-1)):
        def post(l, r, y, Y, mat, h0=bottom+.009, h1=top):
            g.box(x+sign*(l+r)*.5,(y+Y)*.5,(h0+h1)*.5,r-l,Y-y,h1-h0,p[mat])
        post(0.,.016,3.080,3.224,'plum')
        post(.016,.048,3.084,3.112,'wine')
        post(.016,.048,3.185,3.216,'wine')
        post(.016,.021,3.111,3.188,'rust')
        post(.046,.05,3.089,3.114,'lip')
        post(.046,.05,3.183,3.213,'rust')
        post(.049,.052,3.085,3.088,'plum')
        for z in (.196,.688,1.112,1.605,2.082):
            pt = x+sign*.03
            g.rod((pt,3.084,bottom+z),(pt,3.081,bottom+z),.0065,p['lip'],12,.005)
            g.box(pt,3.08093,bottom+z,.006,.00073,.0011,p['seal'])
        # Rear frame sits behind the scissor links.
        post(0.,.034,3.290,3.355,'edge')
        post(.033,.043,3.296,3.348,'alum')
        post(.042,.049,3.304,3.335,'seal')
    for z, thin, depth in [(bottom+.023,.028,.068),(top-.051,.028,.068),
                           (top-.0125,.025,.069)]:
        g.box(mid,3.149,z,width-.032,depth,thin,p['wine'])
        g.box(mid,3.149-depth/2-.00065,z+thin*.36,width-.032,.0014,.0027,p['lip'])
    lintel = top-.425
    for z, high in ((bottom+.024,.029),(lintel,.046),(top-.031,.062)):
        g.box(mid,3.323,z,width-.068,.059,high,p['alum'])
        g.box(mid,3.291,z,width-.07,.005,high-.011,p['edge'])
        for s in (-1,1):
            h = z+s*(high*.5+.003)
            if bottom+.01 < h < top:
                g.box(mid,3.32,h,width-.088,.031,.006,p['seal'])
    st.add(GROUP,'屋面门框与导轨',g,
           note='拉闸与背侧窄框、上亮分格。门洞收口、门框背面层次和五金尺寸估建。')
    glass = Shape()
    for lo, hi in ((bottom+.041,lintel-.026),(lintel+.026,top-.065)):
        cuboid(glass,a+.046,3.318,lo,b-.046,3.324,hi,p['glass'])
    st.add(GROUP,'屋面门后玻璃',glass,
           note='窗面分格依背光轮廓估建，保留单独对象便于复核。')


def _leaves(st, p, bottom):
    """Three courses, seven intervals. The last half of each repeat ends in the jamb."""
    g, links, hardware = Shape(), Shape(), Shape()
    left, right = LEFT+.0405, RIGHT-.0405
    pitch = (right-left)/7
    posts = [left+i*pitch for i in range(8)]
    rows = [bottom+h for h in (.504,1.261,2.018)]
    half = .169
    rng = Random(86131)

    def pin(x, z, outer=False):
        y = 3.084 if outer else 3.119
        # Washer, convex head and a darker centre on the visible side.
        hardware.rod((x,y+.001,z),(x,y-.0012,z),.0092,p['rust'],12)
        hardware.rod((x,y-.0012,z),(x,y-.0044,z),.0069,p['pin'],12,.0052)
        hardware.rod((x,y-.0044,z),(x,y-.0047,z),.0025,p['plum'],8)

    for i, x in enumerate(posts):
        if i in (0,7):
            x += .0095*(1 if i==0 else -1)
        # Folded lips make the narrow highlight on either side of each stile.
        for side, y in enumerate((3.119,3.166)):
            key = ('wine','plum','wine','rust')[i%4] if not side else 'plum'
            w = .011
            profile = [(x-w+.0014,y),(x+w-.0014,y),(x+w,y+.0014),
                       (x+w,y+.010),(x+w-.0018,y+.010),(x+w-.0018,y+.0022),
                       (x-w+.0018,y+.0022),(x-w+.0018,y+.010),
                       (x-w,y+.010),(x-w,y+.0014)]
            section(g,profile,bottom+.033,bottom+HEAD-LEDGE-.017,p[key])
        for z in (bottom+.064,*rows,bottom+HEAD-LEDGE-.084):
            g.box(x,3.148,z,.009,.043,.016,p['rust'])
            if z in rows and (i+rows.index(z))%2==1:
                continue
            pin(x,z)
        for z in (bottom+.067,bottom+HEAD-LEDGE-.097):
            if i in (0,3,6):
                hardware.rod((x,3.132,z),(x,3.160,z),.026,p['old'],20)
                hardware.rod((x,3.129,z),(x,3.134,z),.022,p['edge'],20)
        for _ in range(9):
            size = rng.uniform(.0017,.007)
            ball(hardware,x+rng.choice((-.009,.009)),3.1193,
                 bottom+rng.uniform(.071,HEAD-LEDGE-.092),.00135,.00091,size,
                 p[rng.choice(('lip','rust','chip'))],7,4)

    def strap(x, row, sign, y, stop, key, mirror):
        # Each link is a continuous die-formed strip. Flattening at the cross
        # and curvature towards each pin are both visible in the close-up.
        plus, minus = [], []
        for j in range(17):
            f = stop*j/16
            X = x+pitch*2*f
            z = row+sign*half*(1-2*f)*(1-.88*f*(1-f))
            dz = sign*half*(-2-.88*(1-6*f+6*f*f))
            v = Vector((-dz,pitch*2)).normalized()*.0096
            plus.append((X+v.x,z+v.y))
            minus.append((X-v.x,z-v.y))
        path = plus+minus[::-1]
        if mirror:
            # Reflect about the door centre, reversing the loop to preserve normals.
            path = [(left+right-X,z) for X,z in reversed(path)]
        links.shell([(a,y,h) for a,h in path],[(a,y+.0042,h) for a,h in path],
                    p[key], tuple(range(16))+tuple(range(17,33)))

    # The lower and upper courses start with a half diamond on the left.
    # The centre course starts on a pair of pins (V26 114.560 and 133.493).
    for j, row in enumerate(rows):
        mirror = (j != 1)
        for i in (0,2,4,6):
            for side in (-1,1):
                y = 3.135 if side==1 else 3.145
                for dy in (0.,.0064):
                    strap(posts[i],row,side,y+dy,.5 if i==6 else 1.,
                          ('wine','rust','plum')[(j+i+(dy>0))%3],mirror)
                z = row + side*half
                x = posts[i]
                if i == 0:
                    x += .003
                if mirror:
                    x = left+right-x
                hardware.rod((x,3.120,z),(x,3.169,z),.0053,p['pin'],10)
                pin(x,z)
    st.add(GROUP,'酒红拉闸竖梃',g,note='六根中梃、两侧收口，七格。闸门保持关闭。')
    st.add(GROUP,'三道弧边菱花',links,
           note='每道三个整菱加边部半菱，前后双层折片。弯度、错距及厚度为估建。')
    st.add(GROUP,'闸门铆钉与磨痕',hardware,
           note='以近景节点为依据。漆层缺口作程序化近似，未临摹留言。')


def _water(st, p, base):
    """Service pipe with a wall return below and a second, offset ceiling return."""
    g, collars = Shape(), Shape()
    z = base+.401
    h = base+3.673
    y = 2.68
    r = .051
    # Seen from both the stair and the gate, the offset points away
    # from the wall. It passes BELOW the deep beam before rising,
    # with an inspection boss facing the flight on the inner elbow.
    bend = 2.103
    level = base+2.842
    path = [
        (3.055,Y,z),
        *smooth((X+.087,Y,z),(X,Y,z),(X,Y,z+.087),10),
        *smooth((X,Y,level-.108),(X,Y,level),(X-.108,Y,level),10),
        *smooth((bend+.104,Y,level),(bend,Y,level),(bend,Y,level+.104),10),
        *smooth((bend,Y,h-.119),(bend,Y,h),(bend,Y+.119,h),10),
        *smooth((bend,y-.119,h),(bend,y,h),(bend-.119,y,h),10),
        *smooth((.839,y,h),(.720,y,h),(.720,y+.119,h),10),
        *smooth((.720,y+.127,h),(.720,y+.165,h),(.720,y+.197,h-.031),5),
        *smooth((.720,y+.265,h-.099),(.720,y+.297,h-.13),(.720,y+.335,h-.13),5),
        (.720,WALL,h-.13),
    ]
    pipe(g,path,r,p['resin'],32)

    def band(point, axis, radius=.057, width=.052, key='cuff'):
        u = Vector(axis).normalized()
        c = Vector(point)
        a,b = c-u*width*.5,c+u*width*.5
        collars.rod(a,b,radius,p[key],32)
        collars.rod(a-u*.003,a,r+.0005,p[key],32,radius)
        collars.rod(b,b+u*.003,radius,p[key],32,r+.0005)
        collars.rod(a+u*.004,a+u*.008,radius+.0009,p['resin'],32)
    for height in (z+.116, base+1.684, level-.143):
        band((X,Y,height),(0,0,1))
    band((bend,Y,level+.177),(0,0,1))
    band((bend,Y,level+.324),(0,0,1),.064,.083)
    for x in (bend+.151,X-.159):
        band((x,Y,level),(1,0,0))
    band((bend-.166,y,h),(1,0,0))
    band((.891,y,h),(1,0,0))
    band((.720,3.046,h-.130),(0,1,0))
    # Support above the offset, with a narrow, darker strip along the
    # horizontal barrel. The fastening details are estimated.
    anchor = 2.519
    band((anchor,Y,level),(1,0,0),.056,.027)
    collars.box(anchor,Y,19.586,.081,.07,.015,p['cuff'])
    collars.rod((anchor,Y,level+.047),(anchor,Y,19.582),.008,p['edge'],10)
    collars.rod((bend+.081,Y,level+.052),(X-.067,Y,level+.052),.0044,p['ash'],8)
    # A second, smaller return can be seen beside the upper collar.
    lift = level+.334
    collars.box(2.342,Y,lift,.016,.097,.084,p['resin'])
    collars.rod((bend+.052,Y,lift),(2.338,Y,lift),.013,p['cuff'],12)
    collars.rod((bend+.061,Y,lift-.012),(2.332,Y,lift-.012),.004,p['ash'],8)
    for center,axis in [((3.055,Y,z),(-1,0,0)),((.720,WALL,h-.13),(0,-1,0))]:
        c, u = Vector(center), Vector(axis)
        collars.rod(c,c+u*.007,.076,p['cuff'],36,.073)
        collars.rod(c+u*.007,c+u*.013,.062,p['resin'],36,.060)
    # Inspection boss faces the stair, together with a concentric recessed plug.
    k = level+.026
    for d0,d1,radius,key in ((-.044,.072,.037,'resin'),(.072,.075,.033,'cuff'),
                              (.075,.078,.028,'edge'),(.078,.080,.021,'cuff')):
        collars.rod((bend-d0,Y,k),(bend-d1,Y,k),radius,p[key],24)
    # One painted saddle is backed by a wall anchor. The two small retaining
    # screws are offset from the pipe, clear of the glass panel above.
    k = base+1.089
    band((X,Y,k),(0,0,1),.055,.022,'resin')
    collars.box(3.049,Y,k,.012,.139,.033,p['cuff'])
    collars.box(3.017,Y,k,.059,.037,.024,p['resin'])
    for offset in (-.056,.056):
        collars.rod((3.044,Y+offset,k),(3.039,Y+offset,k),.005,p['alum'],10)
    # Faded, invented marker fragments around the cylinder, with no letter data.
    rng = Random(713)
    for i in range(11):
        a = pi+.165+rng.uniform(-.13,.13)
        h0 = base+2.50-i*.041
        for j in range(rng.randint(2,5)):
            angle = a+rng.uniform(-.207,.207)
            h1 = h0+rng.uniform(-.015,.014)
            da = rng.uniform(-.4,.4)
            dh = rng.uniform(-.019,.017)
            stroke = []
            for q in (0., .25, .5, .75, 1.):
                t = angle + q*da + .102*sin(q*pi)
                stroke.append((X+.0511*cos(t),Y+.0511*sin(t),h1+q*dh))
            if abs(da)+abs(dh)*20>.104 and abs(dh)>.003:
                pipe(g,stroke,rng.uniform(.00085,.00145),p['ash'],5)
    st.add(GROUP,'白管与错弯',g,note='V26 约 119、123、137、149 秒。梁下横弯按两侧试配，遮挡段与接头估建。')
    st.add(GROUP,'白管接箍与管卡',collars,note='可见承插宽边和侧接头，细小五金按比例补全。')


def gate(st, p, base):
    """Build the shut threshold and service riser for both scenes."""
    p = _palette(p)
    _treads(st,p,base)
    _sash(st,p,base+LEDGE,base+HEAD)
    _leaves(st,p,base+LEDGE)
    _water(st,p,base)
