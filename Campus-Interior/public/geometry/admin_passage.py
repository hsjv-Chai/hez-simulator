# SPDX-License-Identifier: GPL-3.0-or-later
"""Continuation of the survey local to scene 55.

The passage is nearly axial up to the open glass leaves. A second
Manhattan frame, seen from both sides of the doors, fits the inscribed
wall across the landing at about 45 degrees. The returns end at the two
side openings. No further connection to the other wing is inferred.
"""
from math import cos, sin, pi, sqrt, tau
from random import Random

from mathutils import Matrix, Vector
from kit import Shape, bpy
from survey_parts import check_views, colour, cuboid, grain, place, require, transform, tree
import garden_furnishings as craft

TAG='廊尾·'
X=Vector((1,0,0))
Y=Vector((0,1,0))
Z=Vector((0,0,1))
END=35.24
ENTRIES=((22.221,23.344),(23.907,25.021),(33.684,34.794))
WEST='三处门套与门头'
ROOMS='两处前室隔墙'
LINTELS='玻璃隔断与内门'
MOTTO='大厅题墙'
GLASS='玻璃门洞和亮窗'
FOYER='转角厅地面'
TRACES='消防柜与红箱'
BOARD='铜板与绿色题板'
GROUP='走廊转角'
LIGHTS='续廊预览采光'


def _add(st,k,g,base=None,group=GROUP,note=''):
    return st.add(TAG+group,TAG+k,g,base,note=note)


def _palette(st,p):
    for key,rgb,rough,metal,alpha,glow in (
            ('朱红内门',(.196,.019,.018),.414,0.,1.,0.),
            ('酒红门板',(.132,.031,.02),.284,0.,1.,0.),
            ('百叶',(.539,.563,.55),.434,.123,1.,0.),
            ('浅钢',(.474,.506,.489),.279,.488,1.,0.),
            ('绿亮窗',(.01,.241,.119),.274,.11,.795,.221),
            ('玻璃门',(.369,.53,.455),.135,.21,.113,0.),
            ('火箱',(.354,.016,.014),.352,.188,1.,0.),
            ('墨红',(.183,.009,.012),.381,.091,1.,0.),
            ('蓝箱',(.018,.057,.103),.459,.152,1.,0.),
            ('绿箱',(.019,.107,.061),.459,.152,1.,0.),
            ('灰盖',(.081,.085,.076),.469,.199,1.,0.),
            ('配电柜',(.457,.423,.331),.36,.326,1.,0.),
            ('青字',(.009,.073,.04),.316,.163,1.,0.),
            ('绿板',(.013,.083,.051),.35,.189,1.,0.),
            ('铜本',(.461,.263,.123),.349,.289,1.,0.),
            ('压纹',(.316,.159,.078),.379,.28,1.,0.),
            ('墙脚砖',(.643,.576,.454),.182,0.,1.,0.),
            ('牌面',(.006,.157,.084),.348,.161,1.,0.),
            ('边灯',(.831,.797,.758),.412,0.,1.,2.46),
            ('壁镜',(.718,.749,.778),.059,1.,1.,0.)):
        m=p[key]=colour(st.key+TAG+key,rgb,rough,metal,alpha,glow)
        if key in ('朱红内门','酒红门板'):
            grain(m,41,.00029,.239,(1.,1.,.069))
            craft._finish(m,.211,.322)
        elif key in ('火箱','配电柜','青字','绿板','铜本','压纹','墙脚砖'):
            grain(m,217,.00023,.362 if key=='墙脚砖' else .126)


# Centre lines of the permanent signs. No raster references, portraits,
# personal names, signatures or copies of the pictures in the frames.
MARKS={
 'W':'0,0 1,10 1.5,10 3,3 4.5,10 5,10 6,0',
 '消':'.3,.8 1.2,2|.1,3.4 1.1,4.7|.2,9.7 1.2,6|1.9,.5 2.8,2.3|3.8,.1 3.8,3.2|5.8,.4 4.9,2.3|2.1,9.8 2.1,3.2 5.5,3.2 5.5,9.6 4.3,9.6|2.2,5.3 5.3,5.3|2.2,7.4 5.3,7.4',
 '火':'3.1,.2 3,4.6 2.6,6.3 1.6,8.4 .1,9.9|3,4.4 3.9,7 5.8,9.8|1.3,2.5 .3,5.8|5.5,1.8 4.2,4.7',
 '栓':'.1,2.8 2.3,2.8|1.3,.1 1.3,9.9|1.2,3 .1,6.9|1.4,3.7 2.3,5.2|2.1,3.7 3.3,2.2 4,.2 4.7,2.2 6,3.7|2.9,4.1 5.4,4.1|2.6,6.7 5.6,6.7|4,4.2 4,9.6|2,9.6 6,9.6',
 '0':'2,0 4,0 6,2 6,8 4,10 2,10 0,8 0,2 2,0',
 '3':'0,1 1.5,0 4.5,0 6,1.5 6,3 4.5,5 2,5|4.5,5 6,6.5 6,8 4.5,10 1.5,10 0,9',
 '4':'4.5,10 4.5,0 0,7 6,7',
 '办':'0,3 4.5,3 4,8.8 3.5,9.8 2.4,9|2.7,0 2.4,4 1.8,7 .5,10|.8,4.4 0,7|4.8,4 6,7',
 '公':'2,0 1.3,2.5 .1,4.9|3.9,0 4.7,2.9 5.9,4.5|3,4 1.1,9.1 5,8|4,6 5.6,9.8',
 '立':'2.6,0 3.2,1.7|.5,2.5 5.5,2.4|1.4,3.6 2.1,7.4|4.5,3.2 3.6,8.7|.1,9.1 6,9',
 '志':'0,2 6,1.9|3.1,0 3,4.8|.5,4.9 5.3,4.7|.8,6.5 .1,9.1|1.6,6.1 1.6,9 2.2,9.7 4.1,9.7 4.5,8|2.9,5.8 3.6,7.3|5,6.3 6,8.8',
 '校':'.1,3 2.1,2.4|1.5,.4 1.4,10|1.2,3.3 .1,7|1.7,4.4 2.3,5.3|3.4,0 4,1.6|2.4,2.4 5.6,1.9|3.2,2.6 2.1,4.2|4.4,2.4 5.9,4|2.9,4.5 3.9,6.8 5.3,8.4 6,9|4.7,4.3 4.1,6.2 3,8.2 1.9,9.1',
 '友':'0,3 5.4,1.5|2.9,0 2.3,3.8 1.5,6.7 .1,8.8|2.2,4.5 4.8,3.8 4,6.8 2.9,8.6 1.1,9.5|2.2,4.7 3,6.6 4.4,8.2 6,9.2',
 '风':'1,.9 1.2,4.5 .8,7.5 .1,9.7|1.1,1.2 4.6,.6 4.6,6.1 5,8.5 5.6,9.5 6,7.1|1.7,3.3 4,7.9|3.8,2.3 2.9,5.2 1.6,7.6',
 '采':'1,2.1 3.4,1.1 5.6,.1|.9,2.8 1.8,4|2.5,2 3.1,3.7|5.2,1.8 4.3,3.9|.3,5.7 5.8,4.5|3,4 3,10|2.7,5.5 1.5,7.9 .2,8.8|3.4,5.5 4.7,7.2 6,8.5',
 '高':'2.5,.2 3,1.3|.2,1.8 5.7,1.2|1.5,2.5 1.5,4.3 4.5,4.1 4.4,2.3 1.5,2.6|.6,9.5 .5,5.5 5.5,5 5.4,9.4 4.8,9.6|2,6.8 2.1,8.1 3.8,8 3.9,6.5 2,6.8',
 '远':'1.1,.4 1.7,2|.2,4.1 1.3,3.8 1,7.5 .1,8.9 1.4,8.3 3,9.2 5.9,9.4|2.5,1.6 5.1,.9|2,4.2 5.7,3.5|3.2,4 2.7,6.3 2,7.8|4.2,3.9 4.1,7 4.7,7.6 5.6,7.1 5.9,5.5',
 '正':'.8,1.8 5.3,.9|3.2,1.7 3.1,8.7|3.3,4.9 5.4,4.3|1.1,4.8 1.5,8.8|.1,9.3 5.9,8.3',
 '气':'2,.2 1.2,2.4 .1,4|1.5,1.8 5.6,1|1.4,3.7 4.8,3.1|.6,5.7 4.6,5.1 4.6,7.2 5.1,9.2 5.7,9.8 6,7.4',
 '自':'3,0 2,2.1|1,2.3 1,9.5 4.9,9.1 5,1.9 1,2.3|1.3,4.6 4,4.1|1.3,7 4.3,6.6',
 '主':'2.5,0 3.3,1.5|.7,3.1 5.4,2.1|1.1,5.9 4.8,5.2|3,2.7 3.1,8.5|.1,9.2 5.9,8.2',
 '求':'0,3.6 5.9,2.2|3,.1 3,9 2.6,9.7 1.8,8.7|.6,4.7 1.6,5.7|.1,8.4 2.6,5.7|3,4.1 4.3,6.5 5.9,8.4|5.5,3.7 4.3,5.5|4.4,0 5,1.4',
 '实':'2.5,.1 3,1.2|.3,3.5 .6,1.9 5.8,1.5 5.4,3.2|1.9,2.9 2.7,3.9|1.2,4.3 2.2,5.4|.1,6.8 5.9,6|3.9,2.8 3.7,5.8 2.4,8.3 .5,9.8|3.2,7.3 5.6,9.6'}


def _words(g,p,phrase,x,y,z,w,h,mat,depth):
    from admin_gallery import ALPHA, _text
    _text(g,phrase,x,y,z,w,h,p[mat],depth,ALPHA|MARKS)


def signs(st,p):
    g=Shape()
    _ink(g,'立',25.692,.304,2.026,.328,.0,p['红字'])
    _ink(g,'志',25.401,.304,1.722,.409,.0,p['红字'])
    for words,z,w in (('HERE WE LEARN',1.719,.614),('TO SET HIGH AIM',1.586,.677)):
        _words(g,p,words,25.695+w*.5,.304,z,w,.061,'墨带',.009)
    _add(st,'木刻立志',g)
    g=Shape()
    for c,x,h,aspect in (('校',33.263,.321,1.086),('友',32.933,.292,.894),
                         ('风',32.617,.284,1.048),('采',32.283,.389,.758)):
        _ink(g,c,x,.304,1.866,h,.0,p['青字'],aspect)
    _add(st,'校友风采',g)
    g=Shape()
    x=18.765
    g.box(x,.316,1.708,.448,.042,.621,p['配电柜'])
    g.box(x,.339,1.707,.401,.011,.579,p['铁脚'])
    g.box(x,.349,1.707,.396,.015,.574,p['配电柜'])
    g.rod((x-.152,.35,1.712),(x-.152,.368,1.712),.018,p['哑银'],14)
    for z in (1.522,1.888):
        g.rod((x+.194,.353,z-.026),(x+.194,.353,z+.026),.006,p['铰钢'],8)
    g.box(x,.359,1.846,.184,.007,.079,p['釉白'])
    g.box(x,.364,1.822,.174,.006,.018,p['青牌'])
    g.box(x,.359,1.595,.221,.008,.081,p['象牙'])
    g.box(x,.364,1.571,.218,.004,.018,p['火箱'])
    g.box(x-.116,.315,2.391,.013,.022,.756,p['象牙'])
    _add(st,'展板间配电箱',g,note='保留浅色箱体、检修门、锁、上引线与色条。标贴细字略去。')


def reveals(st,p,gallery):
    g=Shape()
    x0=gallery.E+.139
    for j,(a,b) in enumerate(ENTRIES):
        h=2.071
        c=(a+b)*.5
        cuboid(g,x0,0.,0.,a,.292,2.764,p['象牙墙'])
        cuboid(g,a,0.,h+.108,b,.292,2.764,p['白墙'])
        x0=b
        for x,s in ((a,1),(b,-1)):
            g.box(x+s*.052,.144,h*.5,.104,.305,h,p['门板'])
            g.box(x+s*.052,.306,(h+.108)*.5,.105,.033,h+.108,p['门板'])
            g.box(x+s*.011,.323,(h+.108)*.5,.013,.006,h+.108,p['门横框'])
        g.box(c,.149,h+.054,b-a,.343,.108,p['门横框'])
        g.box(c,.147,-.026,b-a-.203,.294,.052,p['墨带'])
        g.box(c,.326,h+.054,.169,.013,.057,p['牌面'])
        _words(g,p,'BG 40'+str(3-j),c,.332,h+.054,.142,.024,'釉白',.001)
        for z in (.239,.891,1.822):
            g.rod((b-.098,.009,z-.051),(b-.098,.009,z+.051),.007,p['古铜'],9)
        if j==2:
            g.box(c,.021,1.037,b-a-.22,.046,2.052,p['门板'])
            g.box(c,.049,1.815,.293,.014,.101,p['青牌'])
            _words(g,p,'办公室',c,.056,1.832,.152,.031,'釉白',.001)
            _words(g,p,'ADMINISTRATION OFFICE',c,.056,1.787,.243,.012,'釉白',.001)
            u=a+.189
            g.box(u,.055,1.009,.054,.026,.183,p['铰钢'])
            g.rod((u,.054,1.035),(u,.123,1.035),.012,p['哑银'],12)
            g.rod((u,.123,1.035),(u+.116,.123,1.035),.011,p['哑银'],12)
    cuboid(g,x0,0.,0.,END,.292,2.764,p['象牙墙'])
    for u in (26.661,32.194,33.598):
        gallery._panel_switch(g,p,u,.304,1.478,1)
    _add(st,WEST,g,note='前两处开口只延伸至玻璃隔断与内门。走廊尽头办公室见门缝，按近闭合处理。')


def _blinds(g,p,a,b,y,z0,z1,open_top=False):
    if b<=a:
        return
    g.box((a+b)/2,y,(z0+z1)/2,b-a,.009,z1-z0,p['窗玻璃'])
    if not open_top:
        n=round((z1-z0)/.032)
        for i in range(n):
            z=z0+(i+.5)*(z1-z0)/n
            g.box((a+b)/2,y-.021,z,b-a,.014,(z1-z0)/n-.003,p['百叶'])
    g.box((a+b)/2,y-.058,(z0+z1)/2,b-a+.012,.017,z1-z0+.021,
          p['窗光'] if open_top else p['冷灰'])


def _screen(g,p,a,b,y,left,right,bright):
    z=2.223
    for h in (.045,z,3.042):
        g.box((a+b)*.5,y,h,b-a,.053,.044,p['浅钢'])
    for l,u in ((a,left),(left,right),(right,b)):
        n=max(1,round((u-l)/.886))
        step=(u-l)/n
        for j in range(n):
            x=l+j*step
            g.box(x,y,1.538,.038,.055,3.033,p['浅钢'])
            _blinds(g,p,x+.013,x+step-.013,y,z+.019,3.028,bright)
            if l!=left:
                _blinds(g,p,x+.013,x+step-.013,y,.048,z-.017)
    g.box(b,y,1.538,.038,.055,3.033,p['浅钢'])
    g.box((left+right)/2,y+.017,1.104,right-left-.039,.053,2.187,
          p['朱红内门'] if bright else p['酒红门板'])
    for sign in (-1,1):
        x=(left+right)/2+sign*((right-left)*.5-.073)
        g.box(x,y+.046,1.123,.004,.004,2.114,p['红木边'])
    u=left+.141
    g.box(u,y+.058,1.047,.068,.016,.222,p['浅钢'])
    g.rod((u,y+.061,1.054),(u,y+.123,1.054),.016,p['铰钢'],10)
    g.rod((u,y+.123,1.054),(u+.121,y+.123,1.054),.011,p['哑银'],10)
    g.box(left-.242,y+.034,1.833,.242,.014,.068,p['牌面'])


def _frontcase(g,p,x0,x1,y,h,n):
    # The same cabinet type appears on either side of the dividing wall.
    # Glass doors above solid base cupboards, three visible shelf rows.
    center=(x0+x1)/2
    w=x1-x0
    g.box(center,y-.313,h*.5,w,.038,h,p['红木立纹'])
    g.box(center,y-.171,.051,w-.042,.313,.102,p['红木边'])
    g.box(center,y-.171,h-.028,w+.012,.35,.056,p['红木横纹'])
    pitch=w/n
    levels=(.894,1.229,1.568,h-.037)
    for z in levels[:-1]:
        g.box(center,y-.155,z,w,.311,.024,p['红木横纹'])
    for j in range(n):
        x=x0+pitch*(j+.5)
        g.box(x-pitch*.5,y-.159,h*.5,.024,.313,h-.011,p['红木立纹'])
        g.box(x,y,.47,pitch-.013,.029,.835,p['红木立纹'])
        g.box(x+.113*(-1)**j,y+.021,.819,.103,.016,.011,p['支架'])
        for t in (-1,1):
            g.box(x+t*(pitch-.07)*.5,y,(h+.861)*.5,.055,.033,h-.895,p['红木立纹'])
        for z in (.924,h-.067):
            g.box(x,y,z,pitch-.069,.039,.067,p['红木横纹'])
        g.box(x,y-.004,(h+.858)*.5,pitch-.086,.01,h-1.004,p['框玻璃'])
        for k,z in enumerate(levels[:-1]):
            tone=('象牙','衬纸','装裱纸','浅布')[(k+j)%4]
            if k==1 and j==n-2:
                for x0_,r0,d in ((x,.127,-.161),(x,.097,-.143),(x,.064,-.126)):
                    g.rod((x0_,y+d,z+.157),(x0_,y+d+.018,z+.157),r0,
                          p['金漆'] if r0!=.097 else p['古铜'],20)
                g.box(x,y-.179,z+.039,.117,.116,.065,p['深边'])
            elif (k+2*j)%5==2:
                g.box(x,y-.169,z+.132,.281,.033,.251,p['深边'])
                g.box(x,y-.147,z+.132,.243,.014,.214,p[tone])
            else:
                for t in range(7):
                    u=x+(t-3)*.048
                    z0=z+.017
                    h0=.186+.011*((2*t+j+3*k)%6)
                    g.box(u,y-.169,z0+h0*.5,.043,.156,h0,p[tone if t%3 else '木浅'])
                    g.box(u,y-.091,z0+h0*.714,.042,.006,.009,p['装裱纸'])
    g.box(x1,y-.16,h*.5,.027,.313,h-.011,p['红木立纹'])


def rooms(st,p,first):
    g,h=Shape(),Shape()
    data=((19.229,23.539,-4.528,21.329,22.419),(23.784,29.237,-4.188,27.309,28.233))
    for j,(a,b,y,left,right) in enumerate(data):
        cuboid(g,a,y,-.059,b,0.,0.,p['走廊砖'])
        cuboid(g,a,y,3.063,b,0.,3.165,p['白墙'])
        for x,sign in ((a,1),(b,-1)):
            g.box(x-sign*.042,y*.5,1.534,.084,-y,3.068,p['象牙墙'])
            g.box(x+sign*.008,y*.5,.058,.016,-y,.116,p['深缝'])
            g.box(x+sign*.001,y*.5,1.114,.003,-y,.009,p['深缝'])
        for x in (a+1.21,b-1.149):
            for v in (-1.261,y+1.137):
                g.box(x,v,3.052,.604,.597,.022,p['灯轨'])
                g.box(x,v,3.039,.568,.556,.009,p['边灯'])
        _screen(h,p,a,b,y+.036,left,right,j==0)
    _add(st,ROOMS,g,group='门内借景',note='两侧各自的可见前室，远离门口的侧界估计。背面止于浅钢框隔墙。')
    _add(st,LINTELS,h,group='门内借景')
    g=Shape()
    _frontcase(g,p,19.551,21.021,-4.081,1.927,3)
    _frontcase(g,p,23.834,26.739,-3.805,1.973,6)
    g.box(25.439,-3.991,2.208,1.553,.087,.473,p['深边'])
    g.box(25.439,-3.942,2.208,1.487,.023,.412,p['装裱纸'])
    g.box(23.811,-1.994,2.053,.044,1.538,.651,p['深边'])
    g.box(23.837,-1.994,2.053,.015,1.477,.583,p['装裱纸'])
    g.box(23.517,-1.371,1.163,.027,.837,1.072,p['壁镜'])
    _add(st,'两处木柜与装裱',g,group='门内借景',
         note='保留可见格层、图书色块、镜面与装裱，不描摹题字和照片。')
    g=Shape()
    craft._slab(g,24.011,-2.255,.817,.437,1.825,.056,.013,p['红木横纹'])
    g.box(23.998,-2.255,.397,.395,1.779,.791,p['红木框'])
    for i in range(4):
        g.box(24.203,-2.255+(i-1.5)*.412,.443,.021,.407,.573,p['红木横纹'])
    craft._slab(g,20.17,-2.86,.401,.835,1.71,.172,.094,p['浅布'],.039)
    craft._slab(g,19.827,-2.86,.611,.175,1.71,.481,.07,p['浅布'],.047)
    for y in (-3.639,-2.081):
        for x in (19.874,20.484):
            g.box(x,y,.248,.053,.054,.496,p['橡木'])
        craft._slab(g,20.188,y,.592,.73,.091,.072,.031,p['橡木'],.02)
    _add(st,'边柜与浅色座椅',g,group='门内借景',note='只保留经门洞能辨认的固定布置。')
    g=Shape()
    rng=Random(2502)
    base=craft._pot(g,p,23.253,-3.982,0.,.142,.261,p['白陶'])
    for i in range(3):
        stem=base+Vector((.074*cos(i*tau/3),.099*sin(i*tau/3),.463+i*.135))
        g.rod(base,stem,.012,p['棕枝'],8,.008)
        craft._tuft(g,p,rng,stem,.20,.358,18,True)
    for x,y,z in ((24.063,-2.86,.845),(26.942,-3.741,.414)):
        if z<.8:
            for j in range(4):
                g.box(x+.089*(-1)**j,y+.089*(-1)**(j//2),.201,.021,.022,.402,p['红木立纹'])
            craft._slab(g,x,y,z-.015,.244,.236,.03,.034,p['红木框'])
        a=craft._pot(g,p,x,y,z,.113,.125,p['白陶'])
        craft._tuft(g,p,rng,a,.167,.226,14)
        if z>.8:
            for j in range(9):
                craft._leaf(g,p,a+Z*.143,j*2.4,.127,.056,.024,.043,p['红苞'])
    _add(st,'门内花器与叶丛',g,group='门内借景')


# The green and copper reliefs share this 45-degree wall. Coordinates in
# this wall's frame run left from the centre when viewed from the landing.
ANGLE=pi/4
AXIS=(38.83,-.755)
DIAG=place(*AXIS,0.,ANGLE)
LOW,HIGH=-2.476,3.024
EXTENT=1.627
HEIGHT=2.765


def _xy(t,d=0.):
    q=DIAG@Vector((t,d,0.))
    return (q.x,q.y)


NEAR=_xy(LOW-EXTENT)
FAR=_xy(HIGH)
TURN=_xy(HIGH,EXTENT)
LOOP=((END,NEAR[1]),NEAR,FAR,TURN,(38.829,TURN[1]),(38.829,1.954),(END,1.954))


def _runs(q):
    for a,b in zip(q,q[1:]+q[:1]):
        direction=(Vector(b)-Vector(a)).normalized()
        yield Vector(a),Vector(b),direction,Vector((-direction.y,direction.x))


def _margin(q,width):
    out=[]
    edges=list(_runs(q))
    for i,(a,b,e,v) in enumerate(edges):
        u=edges[i-1][-1]
        out.append(a+(u+v)*(width/(1.+u.dot(v))))
    return out


def _band(g,outer,inner,low,high,mat):
    for j,a in enumerate(outer):
        k=(j+1)%len(outer)
        line=(a,outer[k],inner[k],inner[j])
        g.shell([(*v,low) for v in line],[(*v,high) for v in line],mat)


def landing(st,p):
    from survey_parts import section
    g=Shape()
    section(g,LOOP,-.088,0.,p['走廊砖'])
    _band(g,LOOP,_margin(LOOP,.163),.0001,.0012,p['墨带'])
    # Trim the seam layout to the angled wall and side returns.
    for j in range(10):
        x=END+.139+j*.633
        low=max(NEAR[1],AXIS[1]+x-AXIS[0])
        high=min(1.954 if x<38.829 else TURN[1],FAR[1]+FAR[0]-x)
        if high-low>.005:
            g.box(x,(low+high)/2,.00014,.0014,high-low,.00028,p['墙缝'])
    for j in range(10):
        y=1.124+(j-7)*.633
        if y>=TURN[1] or y<=NEAR[1]:
            continue
        low=END if y<=1.954 else 38.829
        high=min(y-AXIS[1]+AXIS[0],FAR[0]+FAR[1]-y)
        if high-low>.003:
            g.box((low+high)*.5,y,.00014,high-low,.0014,.00028,p['墙缝'])
    _add(st,FOYER,g,note='沿两侧门槛收黑边，接续原廊地坪。厅角按视频折线估计。')
    g=Shape()
    section(g,LOOP,3.032,3.155,p['白墙'])
    _band(g,LOOP,_margin(LOOP,.264),HEIGHT,2.918,p['象牙墙'])
    _band(g,_margin(LOOP,.178),_margin(LOOP,.201),2.906,2.949,p['边灯'])
    _band(g,_margin(LOOP,.238),_margin(LOOP,.265),2.907,2.969,p['白墙'])
    _band(g,_margin(LOOP,.014),_margin(LOOP,.098),2.908,3.034,p['白墙'])
    g.box(36.224,.604,3.029,.444,.44,.012,p['机壳'])
    g.box(36.224,.604,3.021,.422,.419,.007,p['象牙'])
    _add(st,'转角暗槽天花',g)


def _tile(g,p,first,a,b,y,sign=1):
    if b-a<.02:
        return
    cuboid(g,a,y-.138 if sign>0 else y-.0014,0.,b,y+.0014 if sign>0 else y+.138,HEIGHT,p['白墙'])
    first._wainscot(g,p,a,b,y,sign)


def wall(st,p,first):
    # The entrance and the wall with the paired office signs are orthogonal.
    # The motto face belongs to the second pair of principal directions.
    g=Shape()
    d=Shape()
    _tile(d,p,first,LOW,HIGH,.0)
    first._join(g,transform(d,DIAG))
    d=Shape()
    _tile(d,p,first,NEAR[1],.292,0.,-1)
    first._join(g,transform(d,place(END,0.,0.,pi*.5)))
    for a,b in ((END,36.124),(37.756,38.829)):
        _tile(g,p,first,a,b,1.954,-1)
    cuboid(g,36.124,1.954,2.157,37.756,2.092,HEIGHT,p['白墙'])
    _tile(g,p,first,38.829,TURN[0],TURN[1],-1)
    _tile(g,p,first,END,NEAR[0],NEAR[1])
    d=Shape()
    _tile(d,p,first,1.956,TURN[1],0.,-1)
    first._join(g,transform(d,place(38.829,0.,0.,pi*.5)))
    _add(st,MOTTO,g,note='入厅后对应两组轴线。按正反视角复核，铜色题墙与入口墙约成 45°。')


def office(st,p):
    g=Shape()
    for x,sign in ((36.124,1),(37.756,-1)):
        g.box(x+sign*.051,2.025,1.079,.102,.233,2.158,p['门板'])
        g.box(x+sign*.017,1.906,1.079,.016,.009,2.158,p['门横框'])
    g.box(36.94,2.023,2.106,1.459,.233,.102,p['门横框'])
    g.box(36.94,1.902,2.104,.194,.009,.051,p['青牌'])
    g.box(36.94,2.095,-.023,1.445,.315,.046,p['墨带'])
    for t in (-1,1):
        x=36.94+t*.376
        g.box(x,2.064,1.029,.685,.052,2.041,p['酒红门板'])
        g.box(x-t*.26,2.027,1.041,.044,.026,.207,p['古铜'])
        g.rod((x-t*.26,2.032,1.034),(x-t*.26,1.959,1.034),.012,p['铰钢'],10)
        g.rod((x-t*.26,1.961,1.034),(x-t*.357,1.961,1.034),.011,p['深边'],10)
    g.box(36.94,2.195,1.029,1.455,.026,2.068,p['冷灰'])
    g.box(36.562,2.031,1.848,.212,.014,.189,p['青牌'])
    for z in (1.598,1.998):
        h=Shape()
        craft._slab(h,0.,0.,0.,.581,.383,.029,.034,p['金漆'],.007)
        craft._slab(h,0.,0.,.015,.565,.368,.017,.025,p['牌面'],.004)
        from admin_meeting import _join
        _join(g,transform(h,Matrix.Translation((38.088,1.935,z))@Matrix.Rotation(pi*.5,4,'X')))
        for u in (-.23,.23):
            for v in (-.148,.148):
                g.rod((38.088+u,1.912,z+v),(38.088+u,1.907,z+v),.005,p['金漆'],7)
    g.box(35.698,1.931,1.856,.394,.044,.944,p['绿板'])
    g.box(35.698,1.907,1.856,.328,.009,.791,p['衬纸'])
    _add(st,'双扇木门与绿牌',g,note='按门缝、色条、两组绿牌及展示框布置。牌文、内部房间不展开。')


def glass(st,p):
    g=Shape()
    for y in (.324,1.922):
        g.box(END,y,1.375,.152,.064,2.75,p['铰钢'])
        g.box(END+.064,y,1.367,.026,.067,2.729,p['哑银'])
    for z in (2.164,2.724):
        g.box(END,1.123,z,.152,1.548,.071,p['铰钢'])
    g.box(END,1.123,2.446,.012,1.545,.489,p['玻璃门'])
    g.box(END+.082,1.123,2.119,.072,.381,.043,p['铰钢'])
    g.box(END+.086,1.123,2.104,.074,.104,.027,p['铁脚'])
    g.rod((END-.379,1.125,2.714),(END-.379,1.125,2.765),.104,p['机壳'],16)
    g.rod((END-.379,1.125,2.693),(END-.379,1.125,2.718),.092,p['边灯'],16)
    _add(st,GLASS,g,note='双扇无框玻璃门带上亮，留开门后净通过空间。')
    for j,(y,t) in enumerate(((.38,.015),(1.851,-.029))):
        g=Shape()
        h=2.111
        w=.748
        g.box(w*.5,.0,1.068,w,.012,h-.016,p['玻璃门'])
        g.box(w*.5,.0,.957,w,.014,.096,p['牌面'])
        g.box(w*.5,.0,1.015,w,.014,.006,p['青牌'])
        for z in (.052,2.082):
            for x in (.071,w-.066):
                g.box(x,.0,z,.117,.039,.044,p['哑银'])
            g.rod((.028,0.,z-.044),(.028,0.,z+.044),.014,p['铁脚'],12)
        for s in (-1,1):
            for z in (.615,1.128):
                g.rod((w-.083,.0,z),(w-.083,s*.08,z),.009,p['铰钢'],12)
            g.rod((w-.083,s*.08,.50),(w-.083,s*.08,1.237),.012,p['哑银'],13)
        _add(st,'玻璃门扇 '+str(j+1),transform(g,place(END+.012,y,0.,t)),
             (END+.012,y,0.),note='双面长柄及绿色防撞条，短接头与上下夹件。')


def _ink(g,word,u,y,z,h,step,m,aspect=1.):
    # Curving strokes on the green raised characters, with rounded caps.
    # The path is drawn for this study and works in the local wall frame.
    for n,c in enumerate(word):
        x=u-(n-(len(word)-1)*.5)*step
        for k,line in enumerate(MARKS[c].split('|')):
            path=[]
            for pair in line.split():
                i,j=map(float,pair.split(','))
                path.append(Vector((x+(3.-i)*h*aspect*(.132 if h<.25 else .157),z+(.5-j*.1)*h)))
            for j in range(2):
                q=[path[0]]
                for a,b in zip(path,path[1:]):
                    q.extend((a.lerp(b,.164),a.lerp(b,.836)))
                path=q+[path[-1]]
            run=[0.]
            for a,b in zip(path,path[1:]):
                run.append(run[-1]+(a-b).length)
            for j,(a,b) in enumerate(zip(path,path[1:])):
                e=(b-a).normalized()
                v=Vector((-e.y,e.x))
                width=h*(.049+.008*cos(2.1*k))
                wa=width*(.422+.664*max(0.,sin(pi*run[j]/run[-1]))**.54)
                wb=width*(.422+.664*max(0.,sin(pi*run[j+1]/run[-1]))**.54)
                q=(a+v*wa-e*wa*.36,b+v*wb+e*wb*.36,
                   b-v*wb+e*wb*.36,a-v*wa-e*wa*.36)
                g.shell([(pt.x,y-.001,pt.y) for pt in q],
                        [(pt.x,y+(.014 if h<.25 else .029)+.000038*(k*32+j),pt.y) for pt in q],m)


def plaques(st,p):
    g=Shape()
    # The green panel is hung proud of a longer copper backing. The body
    # text and emblem of the smaller plaque are deliberately omitted.
    for a,b,z0,z1,y,key in ((-2.35,.894,1.793,2.405,.037,'铜本'),
                           (-.369,1.797,1.668,2.302,.086,'绿板')):
        h=z1-z0
        g.box((a+b)*.5,y*.5,(z0+z1)*.5,b-a,y,h,p[key])
        border='压纹' if key=='铜本' else '青字'
        for x in (a+.007,b-.007):
            g.box(x,y+.004,(z0+z1)*.5,.013,.017,h,p[border])
        for z in (z0+.007,z1-.007):
            g.box((a+b)*.5,y+.004,z,b-a,.017,.013,p[border])
    for j,text in enumerate(('高远','正气','自主','求实')):
        _ink(g,text,-.713-.418*j,.037,2.177,.185,.178,p['青字'])
    _add(st,BOARD,transform(g,DIAG),note='铜底公共题字、重叠的绿色板及挂边。细字、标识和底图均省略。')
    g=Shape()
    # The framed strip on the return is only a layout marker. Leave out
    # literal text rather than inventing a dedication.
    g.box(END+.019,-1.864,1.58,.041,1.936,.127,p['压纹'])
    for z in (1.523,1.638):
        g.box(END+.041,-1.822,z,.005,1.924,.005,p['金漆'])
    _add(st,'回墙小铜板',g)


def side_doors(st,p):
    # The fire doors on both sides of the landing have the same green
    # glazed transom and two small vertical lights in the leaves.
    for j,(start,yaw) in enumerate(((NEAR,ANGLE),(FAR,ANGLE+pi/2))):
        frame=place(*start,0.,yaw)
        w=EXTENT
        g=Shape()
        for x in (.026,w-.026):
            g.box(x,-.051,1.385,.051,.113,2.77,p['铁脚'])
        g.box(w*.5,-.066,2.683,w,.134,.164,p['白墙'])
        for z in (2.095,2.591):
            g.box(w*.5,-.048,z,w,.128,.053,p['铁脚'])
        g.box(w*.5,-.047,2.342,.032,.086,.466,p['铁脚'])
        for x in (w*.254,w*.746):
            g.box(x,-.053,2.342,w*.5-.052,.017,.461,p['绿亮窗'])
            for i in (-1,1):
                for k in (-1,1):
                    g.box(x+i*.18,-.061,2.342+k*.1,.331,.009,.181,p['绿亮窗'])
        if j==0:
            g.box(.631,.039,2.498,.293,.04,.13,p['牌面'])
            for dx in (-.089,.089):
                for t in (-1,1):
                    u=.631+dx
                    v=u+(.036 if dx<0 else -.036)
                    g.rod((u,.063,2.498),(v,.063,2.498+t*.028),.006,p['灯管'],7)
            g.rod((.641,.029,2.54),(.664,.039,2.756),.005,p['深缝'],7)
        _add(st,'侧门上亮 '+str(j+1),transform(g,frame))
        for k,t in enumerate((1,-1)):
            # Hinges stay inside their reveals, with both leaves open.
            v=Shape()
            width=.747
            u=.242 if k else .501
            cuboid(v,0.,-.019,.017,width,.019,.677,p['空调灰'])
            cuboid(v,0.,-.019,1.814,width,.019,2.062,p['空调灰'])
            for a,b in ((.0,u-.117),(u+.117,width)):
                cuboid(v,a,-.019,.677,b,.019,1.814,p['空调灰'])
            v.box(u,.0,1.245,.237,.011,1.137,p['绿亮窗'])
            for x in (u-.122,u+.122):
                v.box(x,.0,1.246,.014,.047,1.155,p['铁脚'])
            for z in (.679,1.811):
                v.box(u,.0,z,.247,.046,.013,p['铁脚'])
            for s in (-1,1):
                v.box(u,s*.025,1.928,.255,.009,.147,p['火箱'])
                v.box(u,s*.032,1.872,.212,.003,.009,p['象牙'])
                v.rod((.629,s*.019,.959),(.629,s*.071,.959),.016,p['哑银'])
                v.rod((.629,s*.071,.959),(.514,s*.071,.959),.013,p['哑银'])
            # The north leaf folds against the feature wall. The south
            # opening has doors on the far side of its threshold.
            hinge=.139 if k==0 else w-.139
            yaw0=pi*.5 if j else -pi*.5
            target=frame@place(hinge,.011 if j else -.119,0.,yaw0+t*.018)
            _add(st,'防火门扇 '+str(2*j+k+1),transform(v,target),target.translation)
        g=Shape()
        g.box(w*.5,-.45,-.036,w,.901,.072,p['走廊砖'])
        for y in (-.126,-.807):
            g.box(w*.5,y,.0006,w,.115,.0012,p['墨带'])
        for x in (.016,w-.016):
            g.box(x,-.496,1.384,.032,.807,2.767,p['白墙'])
        g.box(w*.5,-.471,2.796,w,.894,.063,p['白墙'])
        _add(st,'侧门过渡 '+str(j+1),transform(g,frame),note='两侧均止于门内短返，不推定远处走廊连接。')


def fire(st,p):
    g=Shape()
    x,y=END,-.553
    g.box(x+.074,y,1.393,.142,.511,.724,p['机壳'])
    g.box(x+.142,y,1.386,.018,.446,.614,p['深缝'])
    for sign in (-1,1):
        g.box(x+.169,y+sign*.197,1.383,.027,.029,.59,p['铰钢'])
    g.rod((x+.144,y,1.547),(x+.157,y,1.547),.121,p['装裱纸'],24)
    g.box(x+.168,y,1.383,.008,.386,.584,p['框玻璃'])
    for sy in (-.143,.14):
        g.rod((x+.165,y+sy,1.201),(x+.179,y+sy,1.201),.021,p['铰钢'],12)
        g.rod((x+.179,y+sy,1.201),(x+.183,y+sy,1.201),.013,p['火箱'],12)
    for side in (-1,1):
        g.box(x+.161,y,1.384+side*.302,.043,.431,.031,p['浅钢'])
    g.box(x+.163,y-.226,1.386,.019,.021,.083,p['古铜'])
    marks=Shape()
    _words(marks,p,'消火栓',0.,.0,0.,.181,.064,'墨红',.0014)
    from admin_meeting import _join
    _join(g,transform(marks,place(x+.173,y,1.547,-pi*.5)))
    g.box(x+.073,y,1.798,.093,.248,.097,p['绿板'])
    g.box(x+.149,y,.438,.299,.579,.876,p['火箱'])
    g.box(x+.304,y,.435,.011,.464,.612,p['墨红'])
    g.box(x+.319,y,.411,.012,.211,.058,p['古铜'])
    g.box(x+.336,y+.194,.434,.038,.029,.091,p['哑银'])
    g.box(x+.311,y,.435,.011,.451,.577,p['框玻璃'])
    for z in (.914,.986):
        g.box(x+.117,y,z,.023,.319,.075,p['火箱'])
    for j in range(2):
        v=-.995-.294*j
        g.box(x+.154,v,.365,.287,.288,.73,p['火箱'])
        g.box(x+.154,v,.724,.304,.289,.036,p['火箱'])
        g.box(x+.302,v,.395,.009,.261,.508,p['火箱'])
        g.box(x+.31,v,.634,.006,.133,.015,p['哑银'])
    for j in range(18):
        g.box(x+.372,-.293-j*.075,.002,.048,.0375,.002,p['橡木'] if j%2 else p['墨带'])
    _add(st,TRACES,g,note='按回看可辨的上下柜、检修门和红箱布置，仅保留消火栓通用标识。')
    g=Shape()
    for j,name in enumerate(('灰盖','蓝箱','绿箱')):
        u,v=35.374+j*.222,NEAR[1]+.202
        craft._slab(g,u,v,.03,.182,.284,.06,.03,p['深缝'],.008)
        craft._slab(g,u,v,.272,.211,.32,.456,.033,p[name],.021)
        craft._slab(g,u,v,.523,.216,.326,.054,.038,p['灰盖'],.016)
        g.box(u,v+.161,.461,.103,.013,.03,p['支架'])
    _add(st,'角部带盖分类桶',g,note='三个常设分类容器，省略图案及印字。')


VIEWS=(
    ('展板廊尽端',271,(14.7237,1.0149,1.5886),(18.2454,.5265,1.7693),-.0117,20.9824,2.875),
    ('展板与检修门',281,(18.8912,.9014,1.6669),(18.5907,-2.5641,2.4241),-.05572,20.9824,10.625),
    ('第一处玻璃隔断',291,(22.7923,.9436,1.6669),(23.1176,-2.5674,2.1569),-.05668,20.9824,17.875),
    ('隔墙另一侧木柜',301,(24.3393,.896,1.6935),(24.849,-2.6109,2.0337),-.05937,20.9824,19.875),
    ('立志',311,(25.3845,1.0358,1.7002),(26.0232,-2.4221,2.2556),-.03781,20.9824,21.875),
    ('绿字与木门',321,(33.469,1.0828,1.7406),(34.1477,-2.4117,1.7099),-.03251,20.9824,34.625),
    ('穿过玻璃门',331,(34.288,1.0982,1.5696),(37.4387,-.5581,1.5132),-.06911,20.9531,36.15),
    ('大厅与两侧出口',341,(35.3078,1.1259,1.6218),(38.258,-.8638,1.5165),-.05606,20.9531,36.95),
    ('抬头看题板',351,(35.7612,.6826,1.6888),(38.3895,-1.7133,1.8462),-.04453,20.9531,37.55),
    ('高远正气自主求实',361,(36.8685,-.186,1.7522),(39.1568,-2.8781,2.1881),.00193,20.9531,39.65),
    ('两面绿牌',371,(38.971,.5009,1.557),(36.9113,3.394,1.3089),.00568,20.9531,50.75),
    ('大厅回望长廊',381,(38.8095,.1165,1.6354),(35.2514,.2169,1.6895),-.0316,20.9531,52.55),
    ('回墙消防柜',391,(38.7634,.0498,1.6404),(35.4094,-1.1358,1.7755),-.01236,20.9531,54.25))

LIGHTING=(
    (20.847,1.123,2.703,4.108,1.194,71.,0.),
    (25.38,1.123,2.703,4.542,1.194,93.,0.),
    (29.934,1.123,2.703,4.224,1.194,74.,0.),
    (33.811,1.123,2.703,2.442,1.194,52.,0.),
    (21.359,-2.414,2.978,3.392,3.245,122.,0.),
    (26.329,-2.388,2.978,4.286,3.115,137.,0.),
    (36.62,-.933,2.86,2.029,3.316,59.,0.),
    (38.467,.754,2.846,1.797,1.259,43.,ANGLE))


def install(st,p,first):
    from admin_meeting import gallery
    _palette(st,p)
    reveals(st,p,gallery)
    signs(st,p)
    rooms(st,p,first)
    landing(st,p)
    wall(st,p,first)
    office(st,p)
    glass(st,p)
    plaques(st,p)
    side_doors(st,p)
    fire(st,p)
    for label,frame,eye,target,roll,lens,t in VIEWS:
        cam=st.view(label,frame,eye,target,lens)
        cam.matrix_world=cam.matrix_world@Matrix.Rotation(roll,4,'Z')
        cam['HZ2_画幅']='16:9'
        cam['HZ2_片段']='V25'
        cam['HZ2_参考秒']=t
    for i,(x,y,z,w,h,watts,angle) in enumerate(LIGHTING):
        name=st.key+TAG+'柔光 '+str(i+1)
        data=bpy.data.lights.new(name,'AREA')
        data.shape='RECTANGLE'
        data.size,data.size_y=w,h
        data.energy=watts
        data.color=(.944,.967,1.)
        ob=bpy.data.objects.new(name,data)
        ob.location=(x,y,z)
        ob.rotation_euler.z=angle
        ob.visible_glossy=False
        ob['HZ2_依据']='局部日间预览采光，功率为估值，可整体关闭。'
        st.group(LIGHTS).objects.link(ob)


def verify(sc,bvh,first):
    check_views(sc,first.KEY,[v[1] for v in VIEWS])
    def probe(*keys):
        return tree([sc.objects[first.KEY+TAG+k] for k in keys],first.FRAME)
    previews=[o for o in sc.objects if o.name.startswith(first.KEY+TAG+'柔光 ')]
    require(len(previews)==len(LIGHTING) and all(o.type=='LIGHT' and o.data.type=='AREA'
            for o in previews),'Landing local lights')
    return dict(views=len(VIEWS),preview_area=len(previews),**_clearances(probe,bvh,first),
                **_field(sc,probe,first))



def _clearances(probe,bvh,first):
    def sweep(a,b,w,head=2.007):
        a,b=Vector((*a,.019)),Vector((*b,.019))
        count=int((b-a).length/.048)+1
        left=Z.cross(b-a).normalized()
        for j in range(count+1):
            for k in range(-5,6):
                pos=a.lerp(b,j/count)+left*(k*w/10)
                floor=first._hit(bvh,pos,-Z,.041,'Landing floor')
                require(abs(floor.z)<.015,'Landing step')
                top=bvh.ray_cast(pos,Z,head)[0]
                require(top is None,'Landing obstruction '+str((tuple(pos),top)))
        return (count+1)*11
    points=0
    for a,b in ENTRIES[:2]:
        mid=(a+b)*.5
        points+=sweep((mid,1.143),(mid,-.538),.712)
        points+=sweep((mid,-.526),(mid+.218,-1.794),.712)
    points+=sweep((34.127,1.123),(38.603,1.123),1.166)
    points+=sweep((36.717,1.24),(36.717,-2.16),.844)
    points+=sweep((37.516,1.202),(39.76,1.21),.732)
    for a,b in ((NEAR,FAR),(FAR,TURN)):
        t=(Vector(b)-Vector(a)).normalized()
        normal=Vector((-t.y,t.x))
        center=Vector(a)+t*(EXTENT*.5)
        points+=sweep(center+normal*.77,center-normal*.66,.873)
    walls=probe(MOTTO,WEST,ROOMS)
    for i in (1,2):
        leaf=probe('玻璃门扇 '+str(i))
        require(not walls.overlap(leaf),'Glass collides with landing wall')
        reveal=probe('侧门过渡 '+str(i))
        for j in (2*i-1,2*i):
            door=probe('防火门扇 '+str(j))
            require(not reveal.overlap(door) and not walls.overlap(door),'Door leaf hits reveal')
    hall=probe(GLASS)
    left=first._hit(hall,(END,1.123,1.629),Y,.857,'North frame')
    right=first._hit(hall,(END,1.123,1.629),-Y,.857,'South frame')
    require(abs(left.y-right.y-1.534)<.001,'Glazed opening width')
    head=first._hit(hall,(END,1.123,1.958),Z,.275,'Transom')
    require(abs(head.z-2.1285)<.001,'Glazed opening height')
    side=probe(MOTTO)
    normal=Vector((-.5**.5,.5**.5,0.))
    for u in (-1.931,.218,1.671,2.811):
        pt=Vector((*_xy(u,.387),1.384))
        hit=first._hit(side,pt,-normal,.399,'Dado on oblique wall')
        require(abs((pt-hit).length-.3565)<.002,'Motto wall plane')
    return dict(landing_samples=points,door_width=round(left.y-right.y,3),
                head=round(head.z,4),hall_angle=45,interior_jambs=2)


def _field(sc,probe,first):
    # Check actual saved meshes across both portal views. The small audit
    # raster is 505 px wide and preserves the 16:9 field of view.
    def hit(k,pt,axis,length=.2):
        return first._hit(probe(k),pt,axis,length,k)
    def from_wall(u,z):
        return first._hit(board,Vector((*_xy(u,.187),z)),toward,.208,'Plaques')
    toward=Vector((.7071068,-.7071068,0.))
    board=probe(BOARD)
    key={}
    for k,u,z in (('left',1.789,2.296),('gt',-.361,2.296),('gb',-.361,1.677),
                  ('bt',.885,2.397),('rt',-2.341,2.397),('rb',-2.341,1.804)):
        key[k]=from_wall(u,z)
    key['dado']=first._hit(probe(MOTTO),Vector((*_xy(LOW+.006,.189),1.384)),
                                toward,.232,'Right end')
    knob=probe('玻璃门扇 1')
    for i in range(2):
        key['knob'+str(i)]=first._hit(knob,(35.916,.47-.16*i,1.291),-Z,.073,'Glazed lever')
    for k,x,z in (('ol',36.131,2.147),('or',37.749,2.147),
                  ('pl',37.817,1.411),('pr',38.353,1.411)):
        key[k]=hit('双扇木门与绿牌',(x,1.802,z),Y)
    for k,y,z in (('gl',.307,2.739),('gr',1.939,2.739),('tl',.39,2.159),('tr',1.847,2.159)):
        key[k]=hit(GLASS,(END+.153,y,z),-X)
    for k,y,z in (('fl',-.796,1.739),('fr',-.311,1.739),('red',-1.423,.737)):
        key[k]=hit(TRACES,(END+.418,y,z),-X,.431)
    for k,x,y,z in (('403l',22.41,-4.366,2.226),('403r',21.336,-4.366,2.226),
                    ('402l',27.312,-4.017,2.223)):
        key[k]=hit(LINTELS,(x,y,z),-Y)
    for k,x,y,z in (('s1',21.009,-3.956,1.919),('s2',26.728,-3.676,1.957),
                    ('s3',23.851,-3.676,1.957),('p2',26.201,-3.881,2.433),
                    ('p3',24.682,-3.881,2.433)):
        key[k]=hit('两处木柜与装裱',(x,y,z),-Y)
    targets={
        291:{'403l':(303,151),'403r':(359,145),'s1':(391,159)},
        301:{'s2':(155,159),'s3':(338,148),'402l':(132,146),'p2':(183,128),'p3':(274,123)},
        331:{'left':(129,106),'gt':(240,94),'gb':(242,132),'bt':(169,95),
             'knob0':(223,195),'knob1':(246,192)},
        341:{'left':(100,94),'gt':(240,79),'gb':(241,130),'bt':(154,82),'rt':(408,58),
             'rb':(408,109),'dado':(422,145),'knob0':(325,257),'knob1':(368,245)},
        361:{'gt':(130,84),'gb':(124,189),'rt':(440,81),'rb':(447,172),'dado':(468,239)},
        371:{'ol':(96,58),'or':(228,28),'pl':(233,147),'pr':(320,150)},
        381:{'gl':(258,58),'gr':(382,56),'tl':(264,102),'tr':(383,100),
             'fl':(162,142),'fr':(210,139),'red':(108,230)},
        391:{'gl':(379,57),'tl':(387,105),'fl':(277,143),'fr':(324,143),'red':(229,230)}}
    misses=[]
    for f,pts in targets.items():
        cam=next(m.camera for m in sc.timeline_markers if m.frame==f)
        inv=cam.matrix_world.inverted()
        factor=505*cam.data.lens/cam.data.sensor_width
        for k,(u,v) in pts.items():
            x,y,z=inv@key[k]
            require(z<0.,'Behind lens')
            px=sqrt((252.5-factor*x/z-u)**2+(505*9/32+factor*y/z-v)**2)
            require(px<12.,f'Gallery field {f} {k} {px:.2f} px')
            misses.append(px)
    return dict(reference_points=len(misses),width_px=505,max_px=round(max(misses),2),
                rms_px=round(sqrt(sum(x*x for x in misses)/len(misses)),2))
