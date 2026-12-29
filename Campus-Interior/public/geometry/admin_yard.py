# SPDX-License-Identifier: GPL-3.0-or-later
"""Southwest courtyard. +X east, +Y north. The shared gate is the datum."""
from math import sin, cos, pi, tau
from random import Random
from mathutils import Vector, Matrix
from kit import Shape, bpy, d, scene, activate
from survey_parts import (Study, place, require, colour, grain, beam, ball,
                          cuboid, section, tree, nearby, check_views)

KEY='J6·西院·'
FRAME=place(-109.68,43.85,.0879)
NOTE=('西南角两路之间。南望时左手是水槽，右侧是竹丛。反拍时门框仍是同一件。'
      '围合、墙长、洞宽及日夜两段墙的接法为现场比例估计。')
VIEWS=(
    ('水槽旁向南',1,(-.061,1.439,1.497),(-.072,-.934,1.318),11.9),
    ('由门前往西北',11,(1.27,-.953,1.375),(-.875,.316,1.94),16.6),
    ('灰砖与菱花带',21,(-.67,-4.063,1.446),(1.766,-1.78,1.324),24.),
    ('从院外回望',31,(4.677,-1.118,1.599),(-.66,-.461,1.352),24.),
    ('水槽与门扇',41,(-.297,.858,1.587),(.664,.12,.817),21.),
    ('南墙和外沿',51,(-2.331,-4.96,5.32),(.558,-.122,1.12),28.))
MASTERS=(561,571,581,591,601,611)

def palette():
    vals={
        '水泥地':((.238,.22,.182),.93),'青苔':((.117,.152,.038),.88),
        '漆黑':((.023,.021,.021),.466,.455),'浅钢':((.39,.392,.371),.397,.714),
        '灰铝':((.456,.466,.448),.374,.37),'玻璃':((.579,.79,.839),.181,.155,.185),
        '玻璃门':((.528,.731,.724),.264,.08,.049),'压顶':((.118,.116,.11),.876),
        '槽边':((.181,.18,.184),.363),'石板':((.519,.552,.574),.746),
        '花岗石':((.381,.322,.273),.618),'釉盆':((.128,.133,.111),.369),
        '发光罩':((.929,.91,.801),.416,.015,1.,.05),'井盖':((.219,.175,.128),.818,.23),
        '土':((.065,.038,.019),.965),'老枝':((.122,.081,.037),.915),
        '竹节':((.273,.221,.061),.642),'嫩竿':((.312,.366,.089),.632),
        '叶0':((.022,.083,.014),.72),'叶1':((.067,.176,.023),.7),
        '叶2':((.136,.25,.041),.66),'叶3':((.229,.329,.062),.69)}
    p={k:colour(KEY+k,*v)for k,v in vals.items()}
    for k in ('水泥地','花岗石','压顶','井盖','石板','槽边'):
        grain(p[k],74 if k!='水泥地' else 38,.00135,.206)
    for i,f in enumerate((.57,.75,.87,.94,1.,1.11,1.24)):
        m=colour(KEY+'青灰砖'+str(i),tuple(v*f for v in (.334,.323,.298)),.882)
        grain(m,63,.0021,.21)
        p[i]=m
    return p

def walk(st,p):
    g=Shape()
    # The paving stops above the existing stone and short of the curved sidewalk.
    outline=[(-1.36,1.273),(-1.36,-1.285),(.848,-1.285),(.848,-2.037),
             (3.694,-2.037),(3.694,1.273)]
    section(g,outline,-.022,0.,p['水泥地'])
    g.rod((-.748,.135,.003),(-.748,.135,.028),.179,p['井盖'],32)
    for i in range(-7,8):
        reach=(.164**2-(i*.02)**2)**.5
        g.box(-.748+i*.02,.135,.029,.004,2*reach,.0023,p['压顶'])
    for v in (-1,1):
        g.box(-.748,.135+v*.08,.03,.036,.012,.003,p['漆黑'])
    st.add('铺地','小院地坪与井盖',g)
    g=Shape()
    cuboid(g,.904,-.109,0.,1.032,1.275,2.61,p['花岗石'])
    for i in range(5):
        for j in range(2):
            g.box(.895,.237+j*.692,1.111+i*.333,.018,.687,.327,p['石板'])
    # Continue the panel returns onto the back of the splash wall.
    for j in range(2):
        for i in range(5):
            g.box(1.038,.237+j*.692,1.111+i*.333,.014,.687,.327,p['石板'])
        g.box(.967,.237+j*.692,2.628,.158,.687,.042,p['灰铝'])
    for i in range(5):
        g.box(.969,-.116,1.111+i*.333,.143,.015,.327,p['石板'])
    # Recessed counter with an uninterrupted rim and a visible drain.
    cuboid(g,.416,.081,.07,.876,1.245,.69,p['槽边'])
    for j in range(3):
        g.box(.406,.284+j*.382,.382,.025,.376,.601,p['石板'])
    g.box(.454,.661,.048,.055,1.117,.088,p['漆黑'])
    cuboid(g,.356,.046,.682,.878,1.267,.713,p['槽边'])
    for x in (.383,.851):
        g.box(x,.656,.797,.055,1.221,.169,p['槽边'])
    for y in (.077,1.236):
        g.box(.615,y,.797,.415,.062,.169,p['槽边'])
    for x in (.384,.851):
        g.box(x,.656,.892,.071,1.232,.022,p['花岗石'])
    for y in (.074,1.239):
        g.box(.616,y,.892,.398,.068,.022,p['花岗石'])
    g.rod((.579,.309,.713),(.579,.309,.717),.031,p['漆黑'],16)
    for y in (.308,1.003):
        g.rod((.91,y,1.193),(.659,y,1.193),.018,p['漆黑'],10)
        for x in (.874,.697):
            g.rod((x-.028,y,1.193),(x+.028,y,1.193),.023,p['漆黑'],10)
        g.rod((.661,y,1.147),(.661,y,1.258),.021,p['浅钢'],10)
        g.rod((.661,y,1.245),(.661,y+.077,1.245),.009,p['浅钢'],10)
    ball(g,.888,.45,1.699,.071,.103,.094,p['压顶'])
    ball(g,.839,.45,1.672,.053,.08,.018,p['发光罩'])
    st.add('水台','白色拼板与双龙头石槽',g)

def masonry(st,p):
    rng=Random(7021)
    def block(g,x,y,z,a,b,c):
        g.box(x,y,z,a,b,c,p[rng.choice((0,1,1,2,2,3,3,4,4,5,6))])
    def courses(g,a,b,y,z,n,side=False):
        width=.255 if side else .234
        for i in range(n):
            x=a
            while x<b-.0001:
                X=min(b,x+width*(.5 if i%2 and x==a else 1.))
                if X-x>.004:
                    t=(x+X)/2; level=z+.037+i*.075
                    depth=.137+rng.uniform(-.004,.004)
                    args=(y,t,level,depth,X-x-.0025)if side else(t,y,level,X-x-.0025,depth)
                    block(g,*args,.073)
                x=X
    g=Shape()
    # Square openings are staggered on either side of a dark horizontal rail.
    x0,x1=-1.304,.96
    y=-1.194
    for base in (.048,.977):
        for j in range(6):
            z=base+j*.142
            block(g,(x0+x1)/2,y,z+.021,x1-x0,.14,.041)
            for i in range(15):
                x=x0+(i+.5*(j%2))*(x1-x0)/14
                if x<x1:
                    block(g,x,y,z+.092,.052,.136,.101)
    for z in (.024,.938,1.852):
        g.box((x0+x1)*.5,y,z,x1-x0+.084,.151,.048 if z<.1 else .077,p['压顶'])
    for x in (x0,x1):g.box(x,y,.903,.085,.168,1.806,p['花岗石'])
    st.add('围合','南端双层方孔花格',g)
    g=Shape()
    courses(g,-1.13,1.27,-1.273,0.,25,True)
    g.box(-1.273,.07,1.901,.172,2.424,.054,p['压顶'])
    courses(g,-1.96,-1.237,.96,0.,25,True)
    g.box(.96,-1.585,1.901,.167,.788,.054,p['压顶'])
    # Narrow masonry return beside the single gate leaf.
    courses(g,-1.213,-.517,.005,0.,26)
    g.box(-.865,.005,1.971,.71,.166,.041,p['压顶'])
    g.box(-1.189,.41,1.42,.062,.193,.091,p['花岗石'])
    g.box(-1.165,.41,1.391,.032,.151,.034,p['发光罩'])
    st.add('围合','转折灰砖和门侧短墙',g)
    # Separate relief from the square screen. Its distance to the screen is provisional.
    g=Shape()
    a,b=.956,3.687
    mid=(a+b)*.5
    y=-1.959
    courses(g,a,b,y,0.,18)
    courses(g,a,b,y,1.677,4)
    for i in range(13):
        x=a+(b-a)*(i+.5)/13
        for j in range(2):
            for dx in (-1.,1.):
                X=x+dx*(b-a)/26
                for z in (1.351+.163*j,1.514+.163*j):
                    beam(g,(x,y,z),(X,y-.025,1.4325+.163*j),
                         .122,.035,p[rng.randrange(6)],(0,1,0))
    for x in (a+.028,b-.03):g.box(x,y,1.51,.056,.145,.34,p['花岗石'])
    g.box(mid,y,1.997,b-a+.037,.164,.042,p['压顶'])
    st.add('围合','道路侧菱形砖带',g,note='夜景显示转角和菱形带，实心段长度与内侧方孔墙关系暂估。')

def threshold(st,p):
    g=Shape()
    for x in (-.531,.901):
        g.box(x,0,1.086,.044,.063,2.172,p['漆黑'])
        g.box(x,.008,.009,.118,.153,.018,p['漆黑'])
    g.box(.184,0,2.158,1.478,.063,.052,p['漆黑'])
    st.add('内门','通透门框',g)
    g=Shape()
    # Hinge on the bamboo side, leaf turned back into the reveal.
    for y in (.031,1.213):
        g.box(-.491,y,1.063,.04,.042,2.066,p['漆黑'])
    for z in (.055,2.076):
        g.box(-.491,.622,z,.039,1.179,.044,p['漆黑'])
    g.box(-.491,.621,1.066,.011,1.141,1.979,p['玻璃门'])
    g.rod((-.477,1.096,.839),(-.477,1.096,1.175),.012,p['浅钢'],10)
    for z in (.3,1.802):
        g.rod((-.514,.027,z),(-.514,.027,z+.109),.026,p['漆黑'],12)
    st.add('内门','靠竹丛开启的玻璃扇',g,(-.509,.026,0.))
    g=Shape()
    # A slight pitch to the bamboo-side post.
    for x in (-.881,.916):
        z=2.643+x*.058
        g.box(x,.662,z,.048,1.364,.09,p['灰铝'])
    g.box(-.881,.027,1.291,.057,.057,2.582,p['灰铝'])
    g.box(-.881,.027,.046,.113,.113,.092,p['槽边'])
    for i in range(5):
        y=.021+.319*i
        beam(g,(-.953,y,2.589),(.948,y,2.698),.045,.078,p['灰铝'])
    for i in range(4):
        y=.181+.319*i
        beam(g,(-.998,y,2.627),(.95,y,2.739),.313,.014,p['玻璃'])
    st.add('水台','单坡玻璃雨篷',g)

def foliage(st,p):
    rng=Random(405)
    pick=rng.uniform
    green=[p['叶'+str(i)] for i in range(4)]
    def blade(g,a,d,l,w):
        # Folded lanceolate leaves. Tip and centre vein slope independently.
        side=Vector((-sin(d),cos(d),pick(-.95,.95)))
        tip=a+Vector((cos(d),sin(d),pick(-1.16,-.18)))*l
        mid=a.lerp(tip,.47)+Vector((0,0,l*.193))
        left=mid+side*w
        right=mid-side*w
        g.solid([a,left,tip,right,mid+Vector((0,0,.01))],
                [(0,3,4),(3,2,4),(2,1,4),(1,0,4)],rng.choice(green))
    g=Shape()
    cuboid(g,-1.2,.083,.001,-.594,1.265,.027,p['土'])
    for i in range(26):
        x,y=pick(-1.162,-.638),pick(.122,1.22)
        a=Vector((x,y,.013))
        b=Vector((x+pick(-.193,.163),y+pick(-.286,.153),pick(2.43,3.886)))
        # Bend the growing culms outboard, past the eave.
        m=Vector((pick(-1.215,-1.062),min(y,1.18),2.38))
        b.x=min(b.x,-1.081)
        g.rod(a,m,.0137,p['竹节'if i%2 else '嫩竿'],7,.0099)
        g.rod(m,b,.0099,p['嫩竿'],7,.004)
        for j in range(1,11):
            v=a.lerp(m,j/11.)
            g.rod(v,v+Vector((0,0,.014)),.0154,p['竹节'],7)
        for j in range(6):
            v=a.lerp(m,.49+.163*j)if j<3 else m.lerp(b,(j-2)/3.)
            angle=pick(0,tau)
            q=v+Vector((pick(.151,.387)*cos(angle),pick(.197,.499)*sin(angle),pick(.148,.286)))
            g.rod(v,q,.0045,p['嫩竿'],5,.001)
            for k in range(13):
                blade(g,v.lerp(q,k/13),angle+pick(-1.13,1.13),pick(.139,.322),pick(.012,.028))
    # Pull only the outermost tips back from the west-wing return.
    g.verts=[(x,1.282+(y-1.282)*.214 if y>1.282 else y,z) for x,y,z in g.verts]
    st.add('竹丛','分节竹竿与垂叶',g)
    g=Shape()
    for i,(x,y,r,h) in enumerate([(-.904,-.461,.273,.512),(-.578,-.743,.166,.302),
                                 (.652,-.981,.119,.236),(1.296,-1.715,.151,.269)]):
        if i==0:
            g.box(x,y,h*.48,.427,.487,h*.955,p['花岗石'])
            g.box(x,y,h,.459,.513,.041,p['压顶'])
        else:
            g.rod((x,y,0.),(x,y,h),r*.68,p['釉盆'],16,r)
            g.rod((x,y,h*.873),(x,y,h),r*1.064,p['釉盆'],16)
        g.rod((x,y,h),(x,y,h+.02),r*.859,p['土'],16)
        a=Vector((x,y,h+.014))
        for j in range(32):
            t=pick(0,tau);k=r*pick(.34,1.061)
            b=a+Vector((cos(t)*k,sin(t)*k,r*pick(.961,2.238)))
            g.rod(a,b,.008,p['老枝'],5,.002)
            for q in range(16):
                base=a.lerp(b,.442+.55*q/16)
                angle=pick(0,tau)
                blade(g,base,angle,pick(.07,.124),pick(.018,.041))
    st.add('围合','花槽及三只盆栽',g)
    # Low shoots soften the return. Keep the actual passage and openings clear.
    g=Shape()
    for x,y in ((-1.176,-.406),(-1.173,-.714),(-1.167,-1.01)):
        for k in range(5):
            a=Vector((x,y+pick(-.085,.085),.009))
            b=a+Vector((pick(.032,.186),pick(-.108,.16),pick(.726,1.801)))
            c=b+Vector((pick(-.061,.243),pick(-.133,.241),pick(.101,.298)))
            g.rod(a,b,.009,p['老枝'],6,.005)
            g.rod(b,c,.005,p['老枝'],5,.002)
            for _ in range(5):
                u=b.lerp(c,pick(-.68,.74))
                angle=pick(0,tau)
                v=u+Vector((.135*cos(angle),.199*sin(angle),.095))
                g.rod(u,v,.003,p['嫩竿'],5,.002)
                for j in range(12):
                    blade(g,u.lerp(v,j/12.),angle+pick(-1.44,1.44),pick(.053,.126),pick(.019,.039))
    st.add('围合','墙脚细枝',g)

def route():
    for j in range(53):
        yield 3.64-j*.07,-.493,0.
    for j in range(28):
        yield 0.,-.435+j*.056,0.

def apply(full):
    st=Study('45  行政楼 · 西南角小院',KEY,FRAME,full,NOTE)
    p=palette()
    walk(st,p)
    masonry(st,p)
    threshold(st,p)
    foliage(st,p)
    # Reference planes in the sectional scene only. Campus uses the existing west wing.
    g=Shape()
    g.box(.41,1.44,.388,5.25,.292,.776,p['花岗石'])
    g.box(.41,1.713,2.577,5.25,.243,3.596,p['石板'])
    st.add('对照底景','西翼石脚局部',g,local=True)
    for (label,f,eye,look,lens),mf in zip(VIEWS,MASTERS):
        st.view(label,f,eye,look,lens,mf)
    info=st.record()
    info['checks']=verify(full)
    return info

def verify(full):
    before=bpy.context.scene
    try:
        room=activate('45')
        check_views(room,KEY,[p[1]for p in VIEWS])
        sc=activate('31') if full else room
        if full:
            check_views(sc,KEY,MASTERS)
            require(KEY+'西翼石脚局部'not in sc.objects,'Section backdrop in master')
        selected=nearby(sc,FRAME,(-1.75,-2.23,-.14),(3.94,1.33,3.89))
        system=tree(selected,FRAME)
        checks=0
        for i,(x,y,z)in enumerate(route()):
            for k in range(-3,4):
                pt=Vector((x if i<53 else x+k*.084,y+k*.084 if i<53 else y,z+.026))
                hit=system.ray_cast(pt,Vector((0,0,-1)),.052)[0]
                require(hit and abs(hit.z-z)<.002,'Missing yard ground '+str(pt))
                require(not system.ray_cast(pt,Vector((0,0,1)),2.025)[0],'Yard access '+str(pt))
                checks+=1
        # The two masonry patterns have real openings, not painted squares.
        screen=tree([sc.objects[KEY+'南端双层方孔花格']],FRAME)
        slots=0
        for start in (.048,.977):
            for row in range(6):
                for i in range(13):
                    pt=Vector((-1.304+(i+.5+(row%2)*.5)*2.264/14,-1.42,start+.089+row*.142))
                    require(not screen.ray_cast(pt,Vector((0,1,0)),.47)[0],'Blocked opening')
                    slots+=1
        feet=0
        if full:
            paving=tree([sc.objects['入口硬地与楼前小径']],FRAME)
            for name in ('道路侧菱形砖带','南端双层方孔花格','转折灰砖和门侧短墙','小院地坪与井盖'):
                ob=sc.objects[KEY+name]
                mat=FRAME.inverted()@ob.matrix_world
                for v in ob.data.vertices:
                    a=mat@v.co
                    if a.z>.12:continue
                    hit=paving.ray_cast(Vector((a.x,a.y,.234)),Vector((0,0,-1)),.283)[0]
                    require(hit and -.024<hit.z<-.02,'Keep clear of sidewalk '+str(a))
                    feet+=1
            require(feet>60,'No boundary checks')
        return dict(path_probes=checks,screen_probes=slots,paving_probes=feet)
    finally:
        bpy.context.window.scene=before
