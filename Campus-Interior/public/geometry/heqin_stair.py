# SPDX-License-Identifier: GPL-3.0-or-later
"""Heqin Academy. The visible top of the stair and the window-side stone landing."""
from kit import Shape
from survey_parts import colour, grain, require, cuboid, tree
from stair_detail import BASIS, CheckPath, create, flight, profile, validate

KEY='J7·鹤梯·'
NOTE=('鹤琴书院，两张重合的楼梯照片。仅还原平台边能辨认的七级灰石、白方栏和窗带。'
      '绝对尺寸、画外边界和玻璃后退量为估计。起点为取景切面，楼层、整跑级数和朝向未定。')
VIEWS=(
    ('窗边平台',1,(-2.056,-4.198,.224),(.146,-2.163,.293),28.66,.43),
    ('白栏与梁底',11,(-1.678,-3.815,.153),(.031,-1.623,.818),27.,.24),
    ('踏面防滑线',21,(-1.526,-2.51,.189),(-.48,-.634,-.279),32.,0.),
    ('平台回望',31,(-1.38,1.287,1.395),(-.744,-.787,-.553),31.9,0.),
    ('方杆底座',41,(-.615,-1.987,.287),(.054,-1.484,.133),36.,0.),
    ('侧看窗带',51,(-2.123,-.572,.562),(.06,-1.056,.523),21.3,0.))
N,RISE,GO=7,.149,.294
START=-(N-1)*GO
WIDTH=2.35
BAYS=((-2.70,.0,18),(-5.61,-3.11,17))

def palette():
    params={
        '底':((.704,.692,.645),.816),'砂缝':((.18,.171,.153),.604),
        '阶':((.286,.282,.268),.456),'立':((.242,.238,.224),.561),
        '止':((.135,.134,.122),.729),'地':((.46,.454,.42),.296),
        '台沿':((.394,.391,.356),.406),'木':((.43,.175,.042),.423),
        '端纹':((.318,.124,.037),.51),'方柱':((.867,.853,.797),.344,.157),
        '底脚':((.593,.586,.543),.406,.234),'玻框':((.168,.194,.211),.39,.408),
        '玻条':((.096,.109,.119),.458),'窗玻':((.61,.814,.909),.24,.085,.156),
        '漆':((.802,.789,.748),.877),'腰墙':((.686,.641,.574),.497),
        '缝':((.097,.096,.088),.687),'封边':((.506,.494,.444),.608)}
    p={k:colour(KEY+k,*v) for k,v in params.items()}
    for k in ('阶','立','地','台沿'):
        grain(p[k],212,.00115,1.18)
    grain(p['木'],24,.00056,.13,(1.52,.116,1.08))
    grain(p['底'],57,.00055,.086)
    grain(p['腰墙'],3.77,.00044,.105,(.975,.736,1.56))
    return p

def stone(st,p):
    slab,steps,lines=flight(-WIDTH,0,START,-N*RISE,N,RISE,GO,p)
    cuboid(slab,-WIDTH,.022,-.363,0,GO-.001,-.036,p['底'])
    cuboid(slab,-WIDTH,GO-.001,-.363,0,1.79,-.001,p['砂缝'])
    cuboid(slab,-WIDTH,-5.61,-N*RISE-.168,0,START,-N*RISE-.001,p['底'])
    st.add('石阶','斜板和平台承托',slab)
    st.add('石阶','临平台七级水磨石',steps,note='仅照片可见的梯段上端。')
    st.add('石阶','踏面细槽',lines)
    g=Shape()
    for a,b,z,rows,th in ((GO,1.79,0.,2,.035),(-5.61,START,-N*RISE,5,.031)):
        for j in range(rows):
            y=a+j*(b-a)/rows
            for i in range(4):
                x=-WIDTH+i*WIDTH/4
                cuboid(g,x+.00085,y+.00085,z-th,x+WIDTH/4-.00085,
                       y+(b-a)/rows-.00085,z,p['地'])
    cuboid(g,.0,.0,-.036,.316,1.79,0,p['台沿'])
    st.add('石阶','上下平台及分缝',g)
    g=Shape()
    cuboid(g,0,-5.61,-N*RISE-.169,.322,0,-.034,p['腰墙'])
    cuboid(g,-.012,-5.61,-.034,.334,0,.003,p['台沿'])
    # Narrow sloping granite skirt continuous with the riser edges.
    profile(g,-.012,0,[(START-.077,-1.06),(.023,-.152),(.023,-.046),
                        (-.316,-.046),(START-.077,-.879)],p['立'])
    cuboid(g,-.012,-5.61,-N*RISE,0,START-.077,-N*RISE+.164,p['立'])
    st.add('石阶','临窗腰墙和斜踢脚',g)

def foot(g,x,y,material):
    def pts(w,h):
        return [(x+i*w,y+j*w,h)for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    g.box(x,y,.007,.096,.096,.008,material)
    g.shell(pts(.046,.011),pts(.029,.032),material)
    g.box(x,y,.035,.061,.061,.006,material)

def guard(st,p):
    for i,(a,b,count) in enumerate(BAYS):
        rail,posts,bases=Shape(),Shape(),Shape()
        cuboid(rail,.018,a,.994,.097,b,1.048,p['木'])
        cuboid(rail,.031,a,.983,.084,b,.994,p['端纹'])
        if not i:
            cuboid(rail,.021,b-.059,.003,.094,b,.994,p['木'])
        else:
            cuboid(rail,.028,b-.034,.948,.093,b,1.014,p['木'])
        cuboid(rail,.018,b,.994,.097,b+.002,1.048,p['端纹'])
        for j in range(count):
            y=b-.158-j*.145
            foot(bases,.06,y,p['底脚'])
            posts.box(.06,y,.509,.046,.049,.942,p['方柱'])
            posts.box(.06,y,.983,.056,.059,.008,p['方柱'])
        kind=('长窗','邻窗')[i]
        st.add('白栏',kind+'木色压顶',rail)
        st.add('白栏',kind+'白色方杆',posts)
        st.add('白栏',kind+'斜口脚座',bases)
    g=Shape()
    for a,b in ((-2.7,1.79),(-5.61,-3.11)):
        cuboid(g,.247,a,.893,.299,b,.935,p['木'])
        n=round((b-a)/.161)
        for i in range(n):
            g.box(.272,a+(i+.5)*(b-a)/n,.4465,.021,.022,.893,p['方柱'])
    st.add('窗边','靠窗护栏和木横档',g)

def envelope(st,p):
    g=Shape()
    cuboid(g,-WIDTH-.16,-5.61,-N*RISE-.165,-WIDTH,1.79,2.876,p['底'])
    cuboid(g,-WIDTH,1.79,-.37,.47,1.99,2.876,p['底'])
    cuboid(g,-WIDTH,1.772,.0,.318,1.79,.159,p['立'])
    cuboid(g,.0,-3.11,.003,.474,-2.70,2.744,p['漆'])
    for y in (-3.11,1.317):
        cuboid(g,-.009,y-.006,.003,.327,y+.416,.164,p['立'])
    cuboid(g,0,1.317,.164,.477,1.79,2.744,p['漆'])
    cuboid(g,.316,-5.61,1.264,.491,1.79,2.767,p['底'])
    st.add('窗边','窗间柱与抹灰墙',g)
    g,panes=Shape(),Shape()
    for a,b in [(-2.7,1.317),(-5.61,-3.11)]:
        n=4 if b>0 else 2
        span=(b-a)/n
        for j in range(n+1):
            y=a+span*j
            g.box(.366,y,.632,.089,.051,1.264,p['玻框'])
        for h in (.025,.48,1.239):
            g.box(.366,(a+b)/2,h,.092,b-a,.05,p['玻框'])
        for j in range(n):
            y=a+j*span
            for bottom,top in ((.05,.455),(.505,1.214)):
                cuboid(panes,.362,y+.025,bottom,.37,y+span-.025,top,p['窗玻'])
                for z in (bottom+.003,top-.003):
                    g.box(.345,y+span/2,z,.027,span-.05,.006,p['玻条'])
    st.add('窗边','灰铝分格和嵌条',g)
    st.add('窗边','窗内玻璃',panes)
    g=Shape()
    cuboid(g,-WIDTH,-5.61,2.69,.49,1.79,2.878,p['底'])
    cuboid(g,-WIDTH,-3.122,2.315,.486,-2.684,2.69,p['漆'])
    cuboid(g,-WIDTH,1.25,2.345,.49,1.79,2.69,p['漆'])
    cuboid(g,-WIDTH,-.14,2.52,0,.18,2.69,p['漆'])
    cuboid(g,-WIDTH,-2.695,2.663,-.11,-2.671,2.69,p['缝'])
    cuboid(g,-.15,-2.68,2.656,-.119,.036,2.69,p['缝'])
    cuboid(g,-.114,-5.61,1.287,.317,1.79,2.69,p['漆'])
    cuboid(g,-.693,-3.112,1.216,0,-2.694,2.336,p['漆'])
    cuboid(g,-.106,-2.702,1.264,.318,1.317,1.287,p['封边'])
    cuboid(g,-.106,-5.61,1.264,.318,-3.101,1.287,p['封边'])
    st.add('梁板','窗顶梁和板底接缝',g)

def make(st):
    p=palette()
    stone(st,p)
    guard(st,p)
    envelope(st,p)

def apply(full):
    return create('49  鹤琴书院 · 临窗石阶与白栏',KEY,NOTE,VIEWS,make,verify,full)

def probes(sc,bvh):
    walk=CheckPath(bvh)
    walk.strip(-2.169,-.188,-4.71,START-.034,-N*RISE)
    for i in range(N):
        y=START+i*GO
        walk.strip(-2.169,-.188,y+.016,y+GO-.022,(-N+i+1)*RISE)
    walk.strip(-2.169,-.188,GO,1.646,0.)
    bars=tree([o for o in sc.objects if o.name.endswith('白色方杆')],BASIS)
    feet=tree([o for o in sc.objects if o.name.endswith('斜口脚座')],BASIS)
    total=0
    for a,b,n in BAYS:
        for j in range(n):
            y=b-.158-j*.145
            for h in (.121,.49,.935):
                require(bars.ray_cast((-.034,y,h),(1,0,0),.133)[0] is not None,'Missing picket')
                require(bars.ray_cast((-.034,y+.07,h),(1,0,0),.133)[0] is None,'Blocked gap')
            require(feet.ray_cast((.083,y,.049),(0,0,-1),.053)[0] is not None,'Missing shoe')
            total+=1
    return dict(**walk.report(),visible_risers=N,pickets=total)

def verify(full):
    return validate('49',KEY,VIEWS,full,probes)
