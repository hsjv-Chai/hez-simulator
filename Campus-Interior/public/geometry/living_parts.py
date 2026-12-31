"""R13. Fixed fittings along the residential walk. Dimensions are in metres."""
from math import pi, sin, cos
from random import Random
from types import SimpleNamespace

from kit import Shape
from survey_parts import colour, grain, section, beam, ball, place, transform

# Separate prefix keeps changes to the walk independent of the teaching gallery.
KEY = 'J8·'
WAY = KEY + '生活区·'
BOOTH = KEY + '书亭·'
COURT = KEY + '后街·'
LANE_Z = .046
FLOWERS = (-79.15, -77.55, -75.26)
FLOWER_Y = 224.72


def finishes():
    def paint(key, rgb, rough=.6, metal=0., alpha=1., glow=0.):
        return colour(KEY + key, rgb, rough, metal, alpha, glow)

    def stone(key, rgb, scale=120):
        mat = paint(key, rgb, .78)
        grain(mat, scale, .001, .26)
        return mat

    def timber(key, rgb, axis):
        mat = paint(key, rgb, .54)
        grain(mat, 50, .0014, .28, axis)
        return mat

    return SimpleNamespace(
        sky=paint('湖蓝烤漆', (.155, .39, .48), .32, .3),
        blue=paint('背板蓝', (.035, .19, .24), .53),
        brass=paint('香槟铝', (.44, .277, .14), .36, .47),
        steel=paint('拉丝钢', (.47, .50, .52), .27, .78),
        zinc=paint('灰锌', (.23, .272, .27), .43, .48),
        iron=paint('青黑铁', (.025, .042, .044), .56, .50),
        ivory=paint('白漆', (.74, .744, .68), .46),
        chalk=paint('灰白墙', (.69, .66, .56), .75),
        felt=paint('墨色', (.016, .018, .02), .84),
        roof=paint('乳白透光板', (.62, .76, .76), .39, .03, .74),
        glass=paint('橱窗玻璃', (.42, .64, .68), .2, .09, .16),
        dark=paint('暗玻璃', (.045, .086, .094), .22, .26),
        green=paint('松绿标牌', (.014, .093, .083), .42),
        paper=paint('纸面', (.84, .838, .74)),
        mist=paint('水青', (.24, .496, .51)),
        ink=paint('蓝灰', (.202, .268, .315)),
        red=paint('朱砂', (.50, .055, .026)),
        vermilion=paint('小红花', (.83, .048, .028)),
        amber=paint('浅琥珀', (.83, .416, .09)),
        opal=paint('白玻灯', (.91, .846, .667), .34, glow=.36),
        stone=stone('石阶', (.476, .461, .415)),
        edge=stone('踏步立面', (.345, .33, .31)),
        granite=stone('灰石收边', (.23, .216, .20)),
        black=stone('乌金石', (.040, .043, .041)),
        tile=stone('米色地砖', (.673, .531, .317), 210),
        sand=stone('水磨石', (.50, .344, .17)),
        paving=stone('混凝土', (.369, .365, .328)),
        slabs=[stone('拉毛水泥'+str(i), (v, .99*v, .902*v)) for i, v in
               enumerate((.421, .408, .433, .414, .402))],
        lightblock=stone('浅色砌块', (.544, .524, .455), 79),
        mortar=stone('砖缝', (.31, .212, .157)),
        brick=[stone('陶砖'+str(i), (v, .398*v, .215*v), 91) for i, v in
               enumerate((.457, .516, .413, .498, .482, .543))],
        post=timber('木柱', (.119, .055, .026), (1, 1, .082)),
        beam=timber('木梁', (.164, .076, .034), (.08, 1, 1)),
        slat=timber('栅条', (.081, .04, .021), (1, 1, .09)),
        plank=timber('木条', (.174, .076, .035), (1, .09, 1)),
        weathered=[timber('木板'+str(i), (v, .821*v, .637*v), (1,.082,1))
                   for i,v in enumerate((.22,.19,.221,.205,.214))],
        ash=timber('旧木', (.23, .176, .102), (1, 1, .08)),
        soil=paint('花土', (.063, .037, .021), .92),
        leaves=[paint('叶'+str(i), c, .7) for i, c in enumerate((
            (.026, .097, .032), (.042, .175, .041), (.073, .218, .048),
            (.116, .294, .071), (.179, .337, .058)))],
    )


def front(g, xz, y, depth, m):
    """Profile on x,z with front at negative y."""
    if sum(x*Z-X*z for (x,z), (X,Z) in zip(xz, xz[1:]+xz[:1])) < 0:
        xz = xz[::-1]
    g.shell([(x, y+depth, z) for x,z in xz], [(x, y, z) for x,z in xz], m)


def strip(g, x0, y0, x1, y1, z, w, m):
    beam(g, (x0,y0,z), (x1,y1,z), w, .004, m)


def well(g, m, x, y, z, r=.305):
    g.rod((x,y,z-.006), (x,y,z+.0015), r+.022, m.granite, 40)
    g.rod((x,y,z), (x,y,z+.004), r, m.iron, 40)
    g.rod((x,y,z+.003), (x,y,z+.006), r-.019, m.zinc, 40)
    for sign in (-1, 1):
        g.box(x+sign*r*.74, y, z+.007, .018, .055, .003, m.iron)
    for i in range(-3,4):
        t = i*r/6
        strip(g, x-.42*r, y+t, x+.42*r, y+t, z+.007, .009, m.iron)


def drain(g, m, x, y, z):
    g.box(x, y, z-.002, .54, .455, .008, m.granite)
    g.box(x, y, z+.002, .47, .39, .004, m.iron)
    for i in range(12):
        g.box(x+(i-5.5)*.039, y, z+.005, .025, .391, .004, m.zinc)
    g.box(x, y, z+.006, .48, .023, .005, m.zinc)


def lane(m, cross, along, start, end, count):
    """Two separately cast strips, narrow filled joints over the existing substrate."""
    g = Shape()
    def point(a, t):
        u = cross(a)+t
        return (u,a) if along=='N' else (a,u)
    half = 2.943 if along=='N' else 3.058
    def panel(a, b, u, v, z):
        section(g, [point(a,u),point(b,u),point(b,v),point(a,v)], .008, z, m.paving)
    panel(start,end,-half,half,LANE_Z-.003)
    size = (end-start)/count
    for i in range(count):
        for j in (0,1):
            a, b = start+size*i+.005, start+size*(i+1)-.005
            u, v = half*(j-1)+.004, half*j-.004
            section(g, [point(a,u),point(b,u),point(b,v),point(a,v)],
                    LANE_Z-.004, LANE_Z, m.slabs[(i*2+j+i//3)%5])
    return g


def poster(g, m, x, y, z, w, h, index):
    """Stylised editorial blocks. No text or crops from the photographs."""
    rnd = Random(index+817)
    accent = (m.mist, m.red, m.blue, m.amber, m.sky)[index%5]
    def block(u,v,du,dv,mat):
        g.box(x+w*u,y-.002,z+h*v,w*du,.004,h*dv,mat)
    g.box(x,y+.004,z,w,.008,h,m.paper)
    block(0, .442, 1, .116, accent)
    block(-.165, .317, .55, .029, accent)
    if index%3 == 2:
        block(-.226, .092, .401, .321, m.mist)
        for j in range(6):
            block(.229, .239-j*.056, rnd.uniform(.27,.393), .011, m.ink)
    else:
        for j in range(6):
            block(0, .239-j*.056, rnd.uniform(.68,.897), .011, m.ink)
    block(0, -.137, .865, .012, accent)
    if index%2:
        for j in range(4):
            block((j-1.5)*.221,-.310,.207,.229,(m.ink,m.sky,m.mist,accent)[j])
    else:
        for j in range(4):
            block(-.008,-.21-j*.056,rnd.uniform(.62,.852),.012,m.ink)


def boards(m, n, span, seed, plain=False):
    g,inside = Shape(),Shape()
    col = m.zinc if plain else m.sky
    frame = m.zinc if plain else m.brass
    end = n*span*.5
    for i in range(n+1):
        x = -end+i*span
        g.box(x,0,1.00,.076,.112,2.06,col)
        g.box(x,0,.035,.165,.204,.092,col)
        if plain:
            continue
        # A curved knee rolls the upright into the thin raking roof.
        g.box(x,0,2.095,.076,.112,.17,col)
        k = [(x, -.226+.226*cos(j*pi/16), 2.17+.226*sin(j*pi/16)) for j in range(9)]
        for a,b in zip(k, k[1:]):
            beam(g, a, b, .076, .119, col, (1,0,0))
        beam(g, k[-1], (x,-1.015,2.53), .076,.103,col)
        g.box(x,-.105,.666,.057,.217,.042,col)
        g.box(x,-.105,1.927,.057,.217,.042,col)
    for z in (.674,1.92):
        g.box(0,0,z,end*2+.11,.074,.08,col)
    if not plain:
        beam(g, (0,-1.068,2.602),(0,.227,2.382),2*end+.392,.029,m.roof)
        for y in (-1.062,.218,-.338):
            g.box(0,y,2.415-y*.17,end*2+.42,.057,.076,col)
        for i in (-1,1):
            beam(g, (i*(end+.185),-1.082,2.599),(i*(end+.185),.226,2.378), .057,.077,col)
    for j in range(n):
        x = -end+(j+.5)*span
        w = span-.065
        # Rounded outer frame, recessed felt, float glazing and two latches.
        r = .087
        corners = [(x+sx*(w*.5-r),1.297+sz*(.621-r),i*pi/2)
                   for i,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))]
        profile = [(cx+r*cos(t+a*pi/8),cz+r*sin(t+a*pi/8))
                   for cx,cz,t in corners for a in range(5)]
        front(g,profile,-.168,.114,frame)
        g.box(x,-.17,1.297,w-.081,.011,1.153,m.blue if seed%2 else m.green)
        for i in (-1,1):
            g.box(x+i*w*.307,-.2,.719,.088,.033,.022,m.iron)
        for i in range(3):
            poster(inside,m,x+(i-1)*(w-.146)/3,-.188,1.3,(w-.205)/3,1.009,seed+j*3+i)
        inside.box(x,-.196,1.30,w-.081,.005,1.143,m.glass)
    return g,inside


def lamp(m):
    g = Shape()
    g.box(0,0,1.04,.286,.181,2.135,m.iron)
    g.box(0,0,.023,.325,.22,.072,m.black)
    g.box(0,0,2.12,.313,.212,.04,m.iron)
    for sign in (-1,1):
        y = sign*.091
        g.box(0,y,1.147,.216,.005,1.28,m.opal)
        for i in range(-5,6):
            g.box(i*.019,y*1.038,1.147,.004,.006,1.28,m.zinc)
        g.rod((0,y,1.95),(0,sign*.101,1.95),.085,m.paper,20)
        g.rod((0,y,1.95),(0,sign*.104,1.95),.065,m.green,20)
        for i in (-1,0,1):
            t=i*2*pi/3
            ball(g,.029*sin(t),sign*.105,1.95+.029*cos(t),.019,.003,.019,m.ivory,8,4)
        # 1899, small perforated figures down the face.
        for j,digit in enumerate(('bc','abcdefg','abcdfg','abcdfg')):
            top=1.72-j*.151
            for l,(u,v,U,V) in zip('abcdefg',(
                    (-1,0,1,0),(1,0,1,-1),(1,-1,1,-2),(-1,-2,1,-2),
                    (-1,-1,-1,-2),(-1,0,-1,-1),(-1,-1,1,-1))):
                if l in digit:
                    g.rod((.035*u,sign*.1,top+.051*v),(.035*U,sign*.1,top+.051*V),.005,m.iron,6)
    return g


def fireplug(m):
    g = Shape()
    g.rod((0,0,-.06),(0,0,.555),.076,m.red,16)
    for z,r in ((.035,.12),(.116,.083),(.431,.098),(.535,.103)):
        g.rod((0,0,z-.017),(0,0,z+.017),r,m.red,16)
    ball(g,0,0,.544,.091,.091,.079,m.red)
    g.box(0,0,.626,.057,.059,.043,m.iron)
    g.rod((0,.085,.372),(0,-.117,.372),.057,m.red,12)
    g.rod((0,-.096,.372),(0,-.123,.372),.064,m.iron,12)
    return g


def flower_box(m, seed):
    rng = Random(seed)
    g = Shape()
    for x in (-.25, .25):
        g.box(x,0,.024,.08,.549,.048,m.slat)
    g.box(0,0,.256,.556,.556,.422,m.slat)
    g.box(0,0,.458,.551,.551,.055,m.soil)
    for s in (-1,1):
        for j in range(10):
            k = (j-4.5)*.0607
            g.box(s*.294,k,.274,.032,.055,.46,rng.choice((m.post,m.ash,m.ash)))
            g.box(k,s*.294,.274,.055,.032,.46,rng.choice((m.post,m.ash,m.ash)))
        for h in (.092,.462):
            g.box(s*.314,0,h,.01,.64,.026,m.zinc)
            g.box(0,s*.314,h,.623,.01,.026,m.zinc)
    # Each small crown grows away from its own stem. Folded leaves are closed.
    for j in range(17):
        a = j*2.40
        r = .315*(j/17)**.5
        x,y = r*cos(a),r*sin(a)
        z = rng.uniform(.765,.923)-r*.45
        g.rod((x*.63,y*.63,.46),(x,y,z),.007,m.leaves[0],5,.003)
        for i in range(6):
            t = a+i*2.4
            f = .42+.082*i
            p = (x*(.63+.37*f),y*(.63+.37*f),.46+(z-.46)*f)
            q = (p[0]+.082*cos(t),p[1]+.082*sin(t),p[2]+rng.uniform(-.018,.067))
            u,v = (p[0]+q[0])/2,(p[1]+q[1])/2
            h = (p[2]+q[2])/2+.009
            g.solid([p,(u+.026*sin(t),v-.026*cos(t),h), q,(u-.026*sin(t),v+.026*cos(t),h),
                     (u,v,h+.012),(u,v,h-.009)],
                    [(l,(l+1)%4,4) for l in range(4)]+[((l+1)%4,l,5) for l in range(4)],
                    m.leaves[rng.randrange(1,5)])
        if j%3 != 2:
            for i in range(5):
                t = a+i*2*pi/5
                ball(g,x+.021*cos(t),y+.021*sin(t),z+.005,.019,.019,.019,
                     m.vermilion if i%2 else m.red,6,3)
            ball(g,x,y,z+.018,.012,.012,.009,m.amber,6,3)
    return g


def north_walk(st, m):
    g = lane(m,lambda y: -77.1+.0066*(y-198),'N',197.36,226.74,7)
    for x,y,r in ((-75.49,202.13,.293),(-77.87,203.47,.328),(-78.7,221.85,.29)):
        well(g,m,x,y,LANE_Z,r)
    st.add('路面','水泥路与井盖',g)
    for label,x,y,side,n,w,seed in (
        ('东南栏',-73.06,202.9,-1,3,2.04,31),
        ('东北栏',-73.06,216.6,-1,3,2.04,14),
        ('西双栏',-80.87,216.7,1,2,2.13,52),
    ):
        frame, sheets = boards(m,n,w,seed,side>0)
        world = place(x,y,.074,side*pi/2)
        st.add('宣传栏', label+'·展柜',transform(frame,world))
        st.add('宣传栏', label+'·版面',transform(sheets,world))
    st.add('街角','红栓',transform(fireplug(m),place(-73.28,212.99,.074,-pi/2)))
    for j,x in enumerate(FLOWERS):
        st.add('街角','花箱'+str(j+1),transform(flower_box(m,j+1709),place(x,FLOWER_Y,LANE_Z)))


def east_walk(st, m):
    g = lane(m,lambda x: 186.35-.006*(x+56),'E',-73.67,-43.04,7)
    # Surveyed bend of the existing road. Preserve the asphalt on the south fork.
    stations = [(183.42,-84.02,-73.67),(186.44,-84.168,-73.67),
                (187.917,-84.12,-73.67),(189.512,-82.466,-73.67),
                (190.118,-80.91,-74.021),(191.143,-80.45,-74.583),
                (194.177,-80.171,-74.384),(197.36,-80.047,-74.162)]
    for j,((y,l,r),(Y,L,R)) in enumerate(zip(stations,stations[1:])):
        mid = -77.51 if j<4 else (l+r)/2
        end = -77.51 if j<3 else (L+R)/2
        section(g,[(l,y),(r,y),(R,Y),(L,Y)],.008,LANE_Z-.004,m.paving)
        for k,(a,b,A,B) in enumerate(((l,mid,L,end),(mid,r,end,R))):
            section(g,[(a+.005,y+.004),(b-.005,y+.004),(B-.005,Y-.004),(A+.005,Y-.004)],
                    LANE_Z-.006,LANE_Z,m.slabs[(j+k)%5])
    well(g,m,-64.65,188.03,LANE_Z)
    drain(g,m,-43.67,183.85,LANE_Z)
    drain(g,m,-43.67,188.89,LANE_Z)
    st.add('林荫路','水泥路与侧沟',g)
    for j,x in enumerate((-48.7,-59.2)):
        frame,sheets = boards(m,3,2.48,28-j*16)
        world = place(x,190.91,-.083,-.006)
        st.add('林荫路', '长栏骨架'+str(j+1),transform(frame,world))
        st.add('林荫路', '长栏展页'+str(j+1),transform(sheets,world))
    st.add('林荫路','竖灯箱',transform(lamp(m),place(-44,182.19,.074,pi*.79)))


def bookstall(st, m):
    # R12 already has the slab, timber frame, corner braces and four front bays.
    g = Shape()
    x0,x1 = -16.206,-11.286
    w = (x1-x0)/6
    for j in range(7):
        g.box(x0+j*w,194.462,1.564,.054,.072,2.833,m.post)
        if j<6:
            for a,b in ((.207,1.17),(1.225,2.916)):
                g.box(x0+(j+.5)*w,194.467,(a+b)/2,w-.048,.015,b-a,m.glass)
    for z in (.178,1.199,2.949):
        g.box((x0+x1)/2,194.461,z,x1-x0,.085,.063,m.beam)
    st.add('书亭细部','北侧六扇玻璃',g)
    g = Shape()
    for i in range(4):
        x = -15.626+1.048*i
        g.box(x,193.651,1.515,.965,.066,1.112,m.zinc)
        for col in range(4):
            u = x+(col-1.5)*.233
            for row in range(5):
                z = 1.088+.214*row
                g.box(u,193.611,z,.222,.018,.201,m.ivory if (row+col+i)%3 else m.mist)
                g.box(u,193.600,z+.037,.133,.006,.016,m.ink)
                g.box(u+.067,193.593,z-.031,.021,.013,.038,m.brass)
        g.box(x,193.58,1.504,.977,.008,1.122,m.glass)
        g.box(x,193.617,2.125,1.02,.115,.094,m.red)
    st.add('书亭细部','分格展柜',g)
    g = Shape()
    for y in (192.52,193.55):
        g.rod((-11.219,y,2.69),(-11.219,y,3.071),.011,m.iron,8)
    for z in (1.556,2.718):
        g.rod((-11.22,192.405,z),(-11.22,193.658,z),.022,m.ash)
    g.box(-11.22,193.032,2.135,.017,1.197,1.152,m.paper)
    for off,rad,c in ((.012,.172,m.mist),(.017,.164,m.paper),(.021,.135,m.sky)):
        g.rod((-11.22,193.032,2.289),(-11.22+off,193.032,2.289),rad,c,28)
    for j in range(3):
        t = j*2*pi/3
        ball(g,-11.196,193.032+.059*sin(t),2.289+.059*cos(t),.007,.043,.043,m.paper,10,6)
    st.add('书亭细部','东檐挂帘',g)
    g = Shape()
    ball(g,0,0,.653,.273,.329,.418,m.ivory,20,12)
    ball(g,0,0,1.177,.366,.382,.369,m.felt,24,16)
    for j in (-1,1):
        ball(g,0,j*.295,1.468,.095,.105,.113,m.felt)
        ball(g,.015,j*.301,.75,.131,.127,.24,m.felt)
        ball(g,-.055,j*.153,.182,.183,.133,.182,m.felt)
    g.rod((0,0,.001),(0,0,.042),.32,m.black,24)
    st.add('书亭细部','黑白圆耳摆件',transform(g,place(-11.899,192.737,.14,.027)),
           note='仅据背向照片取黑白轮廓，正面与用途待核。')
