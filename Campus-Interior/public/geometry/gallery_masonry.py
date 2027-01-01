# SPDX-License-Identifier: GPL-3.0-or-later
"""Detailed stone profiles and the recess at the eastern return. Scene 31 only."""
from math import sin,cos,pi,tau,atan2,hypot
from random import Random
from bisect import bisect_right
from mathutils import Vector
from kit import Shape, material
from survey_parts import beam,section,place,transform,require
from gallery_fittings import TAG
from gallery_surface import PREFIX,stone
from gallery_flags import flags
from gallery_cases import splice
from gallery_bay import COLUMNS


def coping(st,deck,base):
    """Use the floor boundary itself as a template. Paired cap and fascia
    joints have different pitches. The undercut includes a recessed bed.
    """
    rng = Random(301)
    pts = [(deck.matrix_world@v.co).xy for v in deck.data.vertices[2:102]]
    terminal = pts[-1].copy()
    pts.append(terminal.lerp((deck.matrix_world@deck.data.vertices[102].co).xy,.235))
    spans = [0.]
    ns = []
    for a,b in zip(pts,pts[1:]):
        spans.append(spans[-1]+(a-b).length)
        v = (b-a).normalized()
        ns.append(Vector((v.y,-v.x)))
    last = spans[-1]
    norms = [Vector((0.,-1.))]
    for a,b in zip(ns,ns[1:]):
        m = (a+b).normalized()
        norms.append(m/m.dot(a))
    norms.append(ns[-1])

    def edge(s,e=0.):
        # At the corner the new lower flight comes up to the apron.
        # Taper the cap and bedding back to a 26 mm projection at the mitre.
        # Leave the vertical granite and the seams on the deck intact.
        if e>.014:
            weight = max(0.,1.-abs(s-spans[-2])/.44)
            e -= weight*min(.024,.76*(e-.014))
        j = max(0,min(len(pts)-2,bisect_right(spans,s)-1))
        k = (s-spans[j])/(spans[j+1]-spans[j])
        return pts[j].lerp(pts[j+1],k)+norms[j].lerp(norms[j+1],k)*e

    def run(g,start,end,profile,mat):
        stations = [start]+[x for x in spans if start+.0003<x<end-.0003]+[end]
        vs = [(*edge(s,e),z) for s in stations for e,z in profile]
        n,m = len(profile),len(vs)
        faces = [tuple(range(n-1,-1,-1)),tuple(range(m-n,m))]
        for j in range(0,m-n,n):
            for i in range(n):
                a,b = j+i,j+(i+1)%n
                faces.append((a,b,b+n,a+n))
        g.solid(vs,faces,mat)

    granite = [stone('台基芝麻灰'+str(i),(.218*k,.209*k,.175*k),1.527,.261,.0022,
                     tile='granite_tile',avg=.122) for i,k in enumerate((.884,.97,1.,1.092))]
    shadow = stone('石缝深灰',(.049,.043,.036),.89,.263)
    rim = [stone('压顶米石'+str(i),(.344*k,.326*k,.28*k),.902,.271,.0021,
                 tile='granite_tile',avg=.122) for i,k in enumerate((1.,.953,.897,1.098))]
    g = Shape()
    # The section order follows the local (inward,up) cross-section.
    run(g,0,last,((.006,.174),(-.032,.174),(-.032,.872),(.006,.872)),shadow)
    run(g,0,last,((.032,.732),(-.236,.732),(-.236,.88),(.032,.88)),shadow)
    for a,b in zip((0.,spans[-2]),(spans[-2],last)):
        count = round((b-a)/1.197)
        if b==last:
            count = 1
        length = (b-a)/count
        for i in range(count):
            start,stop = a+i*length,a+(i+1)*length
            gap = .0032 if i else .0004
            run(g,start+gap,stop-.0011,((.014,.162),(-.039,.162),(-.039,.715),
                (.011,.715),(.014,.712)),rng.choice(granite))
        count = round((b-a)/.707)
        length = (b-a)/count
        for i in range(count):
            start,stop = a+i*length,a+(i+1)*length
            rise = rng.uniform(-.00087,.00064)
            h = .89+rise
            run(g,start+.0017,stop-.0013,((.044,.7325),(-.263,.7325),
                (-.263,h-.0021),(-.26,h),(.044,h),(.05,h-.0063),(.05,.74)),rng.choice(rim))
    # The last step turns up against the short return. Carry the stone
    # base around the corner without extending the flooring over the steps.
    def endstone(y0,y1,a,b,z0,z1,mat):
        def line(y,d):
            return (pts[0].x+.00665*(y-pts[0].y)+d,y)
        section(g,[line(y0,a),line(y0,b),line(y1,b),line(y1,a)],z0,z1,mat)
    y0,y1 = pts[0].y,143.984
    endstone(y0,y1,-.007,.035,.172,.872,shadow)
    endstone(y0-.031,y1,-.034,.244,.733,.882,shadow)
    for i in range(3):
        span = (y1-y0)/3.
        endstone(y0+i*span+.001,y0+(i+1)*span-.002,-.014,.039,.16,.715,granite[i])
    for i in range(4):
        span = (y1-y0+.05)/4.
        endstone(y0-.05+i*span+.001,y0-.05+(i+1)*span-.002,-.05,.263,.734,.89,rim[i])
    st.add('廊道','外侧花岗岩与下切滴水线',g,note='台基侧面为立板和悬挑石盖。沿实模弧线重新分石，宽度、厚度和切槽据透视近似。')
    for i,m in enumerate(deck.data.materials):
        if m.name=='铺装·灰石':
            deck.data.materials[i] = base


def fittings(st,sites):
    g = Shape()
    trim = stone('柱脚磨石',(.347,.324,.282),.615,.297,.0018,
                 tile='granite_tile',avg=.122)
    brass = stone('固定帽氧化铁',(.071,.063,.059),.36,.33,.0011,.57,.48)
    groove = material(PREFIX+'石材暗槽',(.065,.056,.046),.72)
    for i,pair in enumerate(sites):
        for x,y in (pair if i else pair[:1]):
            g.rod((x,y,.8897),(x,y,.993),.2186,trim,40)
            g.rod((x,y,.993),(x,y,1.),.2186,trim,40,.209)
            g.rod((x,y,.8889),(x,y,.901),.2191,groove,40)
            g.rod((x,y,.9981),(x,y,1.0021),.207,groove,40)
            for j in range(6):
                a = j*pi/3+.071*i
                u,v = x+.2184*cos(a),y+.2184*sin(a)
                g.rod((u,v,.896),(u,v,.992),.0011,groove,6)
    # The three dark stays facing the steps are visible below handrail level.
    for z in (1.088,1.281,1.472):
        part = Shape()
        part.box(0.,-.196,z,.051,.018,.057,brass)
        part.box(.001,-.212,z,.043,.028,.031,brass)
        part.rod((0.,-.225,z),(0.,-.235,z),.009,groove,6)
        for dz in (-.021,.021):
            part.rod((0.,-.204,z+dz),(0.,-.207,z+dz),.0041,brass,7)
        splice(g,transform(part,place(*sites[-1][0],0.,.161)))
    st.add('廊道','柱脚分瓣和端柱预留卡件',g)


def niche(st,wall):
    """A cut-back on the ground floor only. Stop the east teaching return
    behind the display, keeping the original brickwork and drains upstairs.
    """
    from kit import scene
    from gallery_loggia import LOGGIA
    ob = scene('31').objects[LOGGIA]
    me = ob.data
    mat = ob.matrix_world
    inv = mat.inverted()
    require(abs((mat@me.vertices[200].co).x+39.6588)<.003,'Loggia corner')
    for v in me.vertices[200:204]:
        p = mat@v.co
        require(abs(p.z-.1791)<.003,'Unmodified footing')
        p.z = 4.266
        v.co = inv@p
    # The sources at this corner consist of a pipe, an elbow and six stays.
    for k in (len(me.vertices)-168,len(me.vertices)-84):
        require(abs((mat@me.vertices[k].co).x+39.763)<.003,'Rear drains changed')
        for v in me.vertices[k:k+9]:
            p = mat@v.co
            p.z = 4.318
            v.co = inv@p
        for v in me.vertices[k+36:k+52]:
            p = mat@v.co
            p.x += .857
            v.co = inv@p
    me.update()
    g = Shape()
    g.box(-37.966,119.642,2.222,2.126,9.101,4.09,wall)
    g.box(-39.281,115.682,2.559,.753,.609,3.415,wall)
    for y in (123.961,117.978):
        g.rod((-39.763,y,4.32),(-38.954,y,4.32),.053,wall,12)
    st.add('廊道','纪年墙后首层内凹',g,
           note='反推墙根、柱牌和后排座板，首层退进量为拟合值。上面三层保持原位。')


def recess(st,base,arc):
    wall = stone('白色粉刷',(.573,.57,.52),1.73,.084,.00083,
                 tile='concrete_wall_004',avg=.185)
    niche(st,wall)
    dark = stone('内沿滴水',(.219,.21,.188),.84,.122)
    g = Shape()
    pts = [(-44.881,124.08),(-39.047,124.08),(-39.047,115.066),
           (-41.989,115.327),(-44.601,120.66)]
    section(g,pts,-.084,.8839,base)
    section(g,pts,4.2927,4.687,wall)
    beam(g,(-44.89,123.931,4.207),(-39.117,123.931,4.207),.273,.253,wall)
    beam(g,(-44.89,124.062,4.62),(-39.117,124.062,4.62),.074,.239,dark)
    beam(g,(-44.11,117.885,4.207),(-39.117,117.885,4.207),.262,.247,wall)
    for j in range(9):
        a = -44.648+.625*j
        g.box(a,124.022,.846,.622,.136,.081,base)
    st.add('廊道','展墙前廊与转向坐凳下的石坪',g,note='牌匾近景可见凳、红筒与奖牌墙在同一廊下。展墙背后结构与屋面待补拍。')
    # The hairline bed behind the five name tablets was also visible as
    # a broad black band all the way across the underside. Plaster only
    # that rear face and soffit. Preserve the cut joints on the front.
    g = Shape()
    stop = 3.309
    for y0,y1,z0,z1 in ((.103,.113,4.134,4.414),(-.015,.115,4.134,4.143)):
        section(g,[arc.end(x+(y*arc.back.y/arc.back.x if x==stop else 0.),y,0.)[:2]
                   for x,y in ((-.032,y0),(stop,y0),(stop,y1),(-.032,y1))],z0,z1,wall)
    st.add('廊道','题名梁背部粉刷',g)
    pendants(st,arc)


def pendants(st,arc):
    """The opal bowls are closer together than the structural beams."""
    from gallery_bay import advance
    from gallery_sweep import point,rise
    mount = material(PREFIX+'灯盘旧铜',(.085,.072,.051),.44,.48)
    bulb = material(PREFIX+'未点亮乳白罩',(.589,.513,.408),.37)
    cap = material(PREFIX+'珠头与压环',(.041,.035,.025),.44,.37)
    g = Shape()
    # Adjust by the bowl centres in three overlapping views, then
    # return to the older column spacing as the canopy turns southeast.
    along = ((.366,-2.321),(1.974,-2.321),(3.845,-2.435),
             (6.296,-2.474),(7.913,-2.28),(9.604,-2.128),
             (12.116,-2.202),(14.203,-2.167),(16.203,-2.291)) + tuple(
             (s,advance(s)-2.321) for s in (18.85,22.593,24.89,28.11,30.964,33.806))
    # Separate ceiling plate and ferrule. No imposed glow in the daylight rig.
    for x,y,h in [point(arc,s,d,rise(s)) for s,d in along]+[(-41.975,121.177,0.)]:
        def band(a,b,r1,r2,m,n=32):
            def z(t):
                return 4.262+.45918*(t-4.209) if t>=4.209 else 4.262+.702*(t-4.209)
            g.rod((x,y,z(a)+h),(x,y,z(b)+h),.885*r1,m,n,.885*r2)
        band(4.243,4.307,.143,.148,mount)
        band(4.254,4.274,.167,.161,cap)
        band(4.227,4.258,.182,.156,mount)
        band(4.216,4.228,.182,.182,cap)
        band(4.209,4.217,.169,.181,mount)
        profile = ((4.047,.021),(4.062,.053),(4.091,.093),(4.123,.124),
                   (4.156,.144),(4.186,.153),(4.214,.158))
        for (a,r1),(b,r2) in zip(profile,profile[1:]):
            band(a,b,r1,r2,bulb)
        band(4.037,4.053,.024,.04,mount,16)
        band(4.018,4.038,.011,.014,cap,12)
        band(4.008,4.018,.009,.017,mount,12)
    st.add('廊道','弧形廊下与长凳前半碗灯',g,
           note='按廊内外同一组相邻灯位核对节奏，靠西远端依次补齐为估计。')


def install(st,deck,sites,arc):
    base = flags()
    coping(st,deck,base)
    fittings(st,sites)
    recess(st,base,arc)
