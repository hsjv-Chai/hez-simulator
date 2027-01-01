# SPDX-License-Identifier: GPL-3.0-or-later
"""North service court. Keep the arched polycarbonate cover and omit the temporary square tubes."""
from math import pi,sin,cos,ceil
from kit import Shape
from survey_parts import cuboid,beam,section
from international_parts import Face, gallery_wall, frame, partition, doors, mat, glazing, rail
from international_street import vents, bars, squares
from international_wings import rainpipe, coping
from international_link import sail, FLOOR, B
from international_signs import inscription

GROUP='北侧·门廊'
PLAY='北侧·小院'
WALL=154.646
JUT=156.663
WEST=-186.466
EAST=-151.921
PORCH=-156.577
BASE=.166
LOW=-142.126


def low_wing(st,m):
    """Four paired banks to east and south. Dark polished base and pale spandrels."""
    g,s,p=Shape(),Shape(),Shape()
    for f,a,b,centres in (
            (Face('E',LOW),134.432,147.491,(136.239,139.446,142.645,145.633)),
            (Face('S',134.432),-155.492,LOW-.282,(-153.484,-150.357,-147.249,-144.055)),
            (Face('N',147.491),EAST,LOW-.282,(-147.573,-144.074))):
        holes=[]
        for u in centres:
            for x in (u-.521,u+.521):
                rect=(x-.361,x+.361,3.532,7.395)
                holes.append(rect)
                f.slab(s,x-.361,x+.361,-.02,-.212,3.532,4.318,m.cream)
                frame(s,f,m,(x-.361,x+.361,4.32,6.496),1,(5.09,5.693))
                f.slab(s,x-.361,x+.361,-.029,-.24,6.493,6.76,m.brick)
                partition(s,f,m,(x-.361,x+.361,6.757,7.393),1,blind=.922 if x>u else .758)
                f.slab(s,x-.354,x+.354,-.271,-.331,4.31,6.512,m.back)
            rec=u-.659,u+.659,.314,2.802
            holes.append(rec)
            partition(s,f,m,rec,1,(1.103,),grille=True,blind=.91)
        gallery_wall(g,f,m,a,b,.054,8.2,holes,base=3.392)
        for u,v in zip(centres,centres[1:]):
            q=(u+v)*.5
            f.box(p,q,.018,2.613,.373,.039,.36,m.band)
            f.box(p,q,.043,2.613,.312,.018,.298,m.iron)
            for i in range(5):
                f.box(p,q,.062,2.512+.047*i,.302,.041,.019,m.cream)
    f=Face('W',-155.478)
    gallery_wall(g,f,m,134.616,B+.098,.054,8.222)
    cuboid(g,-155.451,134.643,3.195,LOW-.115,147.339,3.375,m.back)
    cuboid(g,-155.377,136.673,.137,LOW-2.605,146.271,8.131,m.back)
    rainpipe(p,Face('S',134.432),m,-155.266,FLOOR,8.638)
    st.add(GROUP,'北侧矮翼深灰基座与砖墙',g)
    st.add(GROUP,'矮翼竖窗白裙与上亮',s)
    st.add(GROUP,'矮翼百叶风口',p)


def stone_joints(g,f,m,a,b,holes):
    # Flush seams, interrupted at the real window openings. Bands sit forward of the stone.
    for j in range(1,round((b-a)/.855)):
        u=a+(b-a)*j/round((b-a)/.855)
        f.infill(g,u-.0034,u+.0034,.146,3.429,holes,m.iron,.004,.0021)
        for z in (.78,1.679,2.581):
            f.infill(g,u-.002,u+.002,z,z+.126,holes,m.dark,.004,.011)


def north_wall(st,m):
    g,k,s=Shape(),Shape(),Shape()
    # The shuttered door and the stair are at opposite ends of a single recessed wall.
    f=Face('N',WALL)
    holes=[(-171.088,-169.213,BASE,2.874)]
    for x in (-173.843,-166.507):
        bars(k,f,m,x,1.935,holes,z=1.047,Z=2.891)
    doors(k,f,m,-171.088,-169.213,BASE,2.514,style='solid',metal=m.teal)
    f.slab(k,-171.088,-169.213,-.014,-.103,2.514,2.875,m.teal)
    f.box(k,-170.15,.001,2.538,1.779,.037,.039,m.green)
    squares(k,f,m,holes,(-174.123,-170.719,-167.322,-162.197),1.766,first=4.629,pitch=3.705,H=1.826)
    for rect in ((-185.275,-184.503,2.154,2.982),(-185.947,-185.112,6.164,6.832)):
        holes.append(rect)
        partition(k,f,m,rect,1,opaque=True)
    holes.extend([(-164.154,-156.577,.111,3.145),(-178.053,-175.94,3.378,5.797)])
    gallery_wall(g,f,m,WEST,EAST-.293,.057,14.745,holes,base=3.47,depth=.359)
    stone_joints(s,f,m,WEST,EAST-.293,holes)
    for a,b in ((WEST,-159.473),(-159.473,EAST-.291)):
        top=15.417 if a==WEST else 18.815
        if top>16:
            f.slab(g,a,b,0.,-.36,14.732,18.289,m.brick)
        coping(g,m,f,a,b,14.674 if top<16 else 18.199,top)
        f.slab(g,a,b,-.182,-1.077,top-.865,top-.739,m.asphalt)
    # The two-storey corner steps out from the line of the door.
    front=Face('N',JUT)
    holes=[(-155.061,-153.184,1.561,2.873)]
    for h in (4.193,6.953,9.71,12.46,15.188):
        rect=(-155.658,-153.412,h,h+1.769)
        holes.append(rect)
        partition(k,front,m,rect,2,blind=.527,opaque=True)
    stone_joints(s,front,m,PORCH,EAST,holes)
    gallery_wall(g,front,m,PORCH,EAST-.0018,.056,18.113,holes,base=3.461)
    partition(k,front,m,holes[0],2,blind=.751)
    front.slab(g,PORCH+.316,EAST-.313,-.409,-.467,1.481,2.899,m.iron)
    coping(g,m,front,PORCH,EAST,18.093,18.826)
    # Close the stepped side, with narrow lights and four small vent openings repeated upwards.
    east=Face('E',EAST)
    holes=[]
    for h in (3.457,7.648,11.832,15.356):
        rect=(147.675,149.151,h,h+2.698)
        holes.append(rect)
        frame(k,east,m,rect,2,(h+.82,h+2.172))
        east.slab(k,147.675,149.151,-.021,-.24,h,h+.684,m.cream)
    vents(k,east,m,155.169,holes,zs=(4.254,8.454,12.655,16.697),w=.424)
    gallery_wall(g,east,m,147.421,JUT-.281,.052,18.17,holes,base=3.463)
    coping(g,m,east,147.45,JUT-.296,18.118,18.827)
    for z in (.78,1.679,2.581):
        east.slab(g,JUT-.282,JUT+.009,.009,-.011,z,z+.126,m.silver)
    east.slab(g,JUT-.282,JUT+.121,.121,-.026,3.456,3.58,m.dark)
    east.slab(g,JUT-.282,JUT+.128,.128,-.027,3.58,3.603,m.silver)
    side=Face('W',PORCH)
    gallery_wall(g,side,m,WALL-.093,JUT-.282,.043,18.111,base=3.458)
    coping(g,m,side,WALL-.114,JUT-.238,18.095,18.821)
    cuboid(g,PORCH+.156,WALL-.381,18.02,EAST-.171,JUT-.103,18.19,m.asphalt)
    # Recess with an everyday clear approach, without wheeled gates, loose pipes or construction props.
    inset=Face('N',154.38)
    x1,x2=-162.925,-158.618
    inset.infill(g,-164.173,PORCH,.067,3.183,[(x1,x2,BASE,2.371)],m.dark,.309)
    doors(k,inset,m,x1,x2,BASE,2.371,n=4,style='panel',metal=m.teal)
    inset.slab(g,x1,x2,-.139,-.194,BASE,2.373,m.iron)
    inset.slab(g,-164.158,PORCH,1.524,-.217,3.071,3.447,m.dark)
    inset.box(g,-164.047,.169,1.582,.223,.423,3.163,m.dark)
    # White exposed service lines and their support clips.
    for x in (-164.874,-164.037,-172.363):
        rainpipe(s,f,m,x,BASE,3.076)
    f.rod(s,(-172.402,.081,3.036),(-163.882,.081,3.036),.029,m.band,12)
    for j in range(6):
        x=-165.239+.136*j
        f.rod(s,(x,.04,1.47),(x,.1,1.537),.009,m.alloy,6)
    f.box(s,-164.87,.033,1.485,.84,.019,.051,m.steel)
    f.slab(s,-173.673,-172.368,.117,.012,6.687,7.31,m.iron)
    st.add(GROUP,'北墙黑石凹口与高翼转角',g)
    st.add(GROUP,'北侧青绿实门及三面开窗',k)
    st.add(GROUP,'外露排水与挂钩',s)


def service_stairs(st,m):
    g,s=Shape(),Shape()
    f=Face('N',WALL)
    doors(s,f,m,-178.052,-175.941,3.379,5.798,style='panel')
    f.slab(g,-178.051,-175.939,-.156,-.326,3.351,5.838,m.shadow)
    f.slab(g,-178.244,-175.28,2.442,-.133,5.888,6.153,m.cream)
    x,end=-185.196,-177.829
    high=3.382
    rise=(high-.117)/20
    # Part of the horizontal landing is a roof above the protected mop recess.
    cuboid(g,end,WALL,3.153,-172.767,156.845,high-.036,m.dark)
    cuboid(g,end,WALL,.058,-177.073,156.844,3.184,m.dark)
    cuboid(g,end-.029,WALL,high-.042,-175.742,156.837,high,m.step)
    y=156.79
    d=(end-x-1.213)/18
    first=x+9*d
    second=first+1.213
    turnover=second-d
    for i,(a,b) in enumerate(((x,first),(second,end))):
        z0=.117+10*rise*i
        for j in range(10):
            q=a+d*j
            if i and j==9:
                # The top landing itself is the final tread.
                break
            Q=q+d if j<9 else second
            z=z0+rise*(j+1)
            cuboid(g,q,154.685,.041,Q,156.755,z-.036,m.dark)
            cuboid(g,q-.029,154.689,z-.042,Q,156.791,z,m.step)
            for level in (.842,1.807,2.787):
                if level+.118<z-.026:
                    cuboid(s,q,156.742,level,Q,156.768,level+.118,m.silver)
        # Sloped stone cheek, cut to the incline on the outside of both runs.
        # Extend the upper cheek one pitch onto the landing. Both handrails then meet
        # the level return at exactly the same elevation, without shortening any tread.
        lo=z0+rise
        if i:
            a,lo=turnover,z0
        c=[(a,156.827,.034),(a,156.827,lo+.087),(b,156.827,z0+10*rise+.087),(b,156.827,.034)]
        g.shell([(x,156.644,z) for x,_,z in c],c,m.dark)
        beam(s,(a,156.736,lo+.107),(b,156.736,z0+10*rise+.107),.187,.043,m.silver)
        for level in (.842,1.807,2.787):
            u=a+(level+.118-lo-.087)/(z0+10*rise-lo)*(b-a)
            if u<b:
                cuboid(s,max(a,u),156.819,level,b,156.839,level+.118,m.silver)
        rail(s,m,Face('N',y),a,b,-.081,lo+.128,z0+10*rise+.128,n=3)
    cuboid(g,first,156.644,.037,turnover,156.827,.117+10*rise+.089,m.dark)
    cuboid(s,first,156.819,.842,turnover,156.839,.960,m.silver)
    cuboid(s,first,156.644,.117+10*rise+.086,turnover,156.831,.117+10*rise+.129,m.silver)
    rail(s,m,Face('N',y),first,turnover,-.081,.117+10*rise+.128,n=1,omit=(0,1))
    cuboid(g,end,156.629,high-.006,-175.708,156.839,high+.127,m.dark)
    rail(s,m,Face('N',y),end,-175.786,-.081,high+.128,n=2,omit=(0,))
    rail(s,m,Face('E',-175.763),WALL+.061,156.692,0,high,high+.128,n=2,omit=(2,))
    # The three pale fittings visible on the side of the central landing.
    for x in (first+.184,first+.411,first+.633):
        s.rod((x,156.821,1.543),(x,156.896,1.543),.051,m.steel,12)
        s.rod((x,156.893,1.543),(x,156.935,1.506),.034,m.band,12)
    st.add(GROUP,'后门外梯双跑与侧石',g,note='有外梯方向和中间平台照片。踏步数与梯宽按影像估算。')
    st.add(GROUP,'后梯不锈钢横栏',s)


def west_return(st,m):
    f=Face('W',WEST)
    g,k=Shape(),Shape()
    holes=[]
    for y in (142.936,146.186,149.44,152.68):
        bars(k,f,m,y,2.562,holes,z=.994,Z=2.986,cols=3)
    squares(k,f,m,holes,(142.956,146.178,149.402,152.655),1.817,first=4.403,pitch=3.896,H=1.866)
    gallery_wall(g,f,m,B,WALL-.359,.05,14.73,holes,base=3.468)
    coping(g,m,f,B,WALL-.316,14.67,15.408)
    south=Face('S',B)
    gallery_wall(g,south,m,WEST+.282,-183.599,.05,14.673,base=3.468)
    coping(g,m,south,WEST+.283,-183.599,14.618,15.471)
    cuboid(g,WEST+.321,B+.353,.083,-183.567,WALL-.208,14.684,m.back)
    cuboid(g,WEST+.098,B+.192,14.50,-183.612,WALL-.246,14.72,m.asphalt)
    st.add(GROUP,'北翼西侧转角',g)
    st.add(GROUP,'西侧分格窗与底层防护',k)


def arch(st,m):
    """Only the permanent green round columns carry the curved canopy."""
    g,s,k=Shape(),Shape(),Shape()
    x,X,y,Y=-165.1,-154.33,154.561,162.036
    teal=mat('雨棚圆柱青灰漆',(.09,.253,.262),.458,.16,detail=69,variation=.14)
    board=glazing('旧阳光板',(.457,.322,.142),.442,.316)
    rust=mat('雨棚压条铜色',(.215,.129,.081),.52,.24,detail=90)
    def top(i):
        a=i/32
        return x+(X-x)*a,4.746-.94*(2*a-1)**2
    for i in range(32):
        a,z=top(i)
        b,Z=top(i+1)
        s.solid([(a,y,z),(b,y,Z),(b,Y,Z),(a,Y,z)],[(0,1,2,3)],board)
        if i%4==0:
            g.box(a,(y+Y)/2,z-.029,.066,Y-y,.067,m.green)
            k.box(a,(y+Y)/2,z+.016,.043,Y-y,.016,rust)
        for j in range(7):
            v=y+.044+(Y-y-.088)*j/6
            beam(g,(a,v,z-.07),(b,v,Z-.07),.084,.118,m.green)
    for a in (x,X):
        g.box(a,(y+Y)/2,3.736,.091,Y-y,.149,m.green)
    for a in (-154.623,-164.59):
        z=top(32*(a-x)/(X-x))[1]
        g.rod((a,161.457,.071),(a,161.457,z-.117),.113,teal,24)
        g.rod((a,161.457,.103),(a,161.457,.195),.13,m.green,24)
        g.box(a,161.457,z-.114,.381,.36,.097,m.green)
        g.box(a,(y+Y)/2,z-.091,.113,Y-y,.122,m.green)
    st.add(PLAY,'弧形雨棚固定青色圆柱与曲梁',g)
    st.add(PLAY,'雨棚半透阳光板',s)
    st.add(PLAY,'顶板接缝压条',k)
    g=Shape()
    cloth=mat('米褐遮阳布',(.261,.183,.113),.86,detail=55,variation=.37)
    sail(g,m,-176.799,154.789,-165.515,161.82,3.355,.588,cloth)
    for a in (-176.799,-165.515):
        g.rod((a,161.82,.157),(a,161.82,3.491),.092,m.band,16)
        g.rod((a,161.82,3.355),(a,161.82,3.396),.119,m.silver)
        g.box(a,154.733,3.338,.138,.178,.146,m.steel)
    st.add(PLAY,'浅褐色遮阳布',g)


def fence(g,m,f,a,b,z,h=.977):
    """Turquoise rails to the edges of the children's yard. An opening is left at the door."""
    length=b-a
    n=ceil(length/2.1)
    f.rod(g,(a-.021,0,z+h),(b+.021,0,z+h),.028,m.sea,12)
    for dist in (.078,h-.164):
        f.box(g,(a+b)*.5,0,z+dist,length,.032,.035,m.sea)
    count=ceil(length/n/.139)
    for j in range(n+1):
        u=a+j*length/n
        f.box(g,u,0,z+h*.5,.042,.042,h+.013,m.sea)
        if j==n:
            break
        for k in range(1,count):
            f.box(g,u+length/n*k/count,0,z+(h-.086)/2,.021,.024,h-.242,m.sea)


def edging(g,m,x,y,z,turn=0.,r=.333):
    tyre=mat('半埋旧轮胎',(.03,.026,.025),.86,detail=88,variation=.24)
    for j in range(14):
        a,b=pi*j/14,pi*(j+1)/14
        def pt(t,dy,R):
            return x+R*cos(t)*cos(turn)-dy*sin(turn),y+R*cos(t)*sin(turn)+dy*cos(turn),z+R*sin(t)
        beam(g,pt(a,0,r),pt(b,0,r),.172,.091,tyre,across=(-sin(turn),cos(turn),0))
        for dy in (-.065,-.022,.022,.065):
            across=(-sin(turn),cos(turn),0)
            beam(g,pt(a,dy,r+.044),pt(b,dy,r+.044),.036,.014,tyre,across=across)
            for u in (a+.035,a+.144):
                beam(g,pt(u,dy-.017,r+.051),pt(u+.034,dy+.017,r+.051),.009,.007,tyre)


def yard(st,m):
    g,s,k=Shape(),Shape(),Shape()
    rubber=mat('后院红色胶面',(.349,.075,.049),.825,detail=93,variation=.36)
    grass=mat('草地冬黄',(.317,.267,.108),.95,detail=93,variation=.86)
    sand=mat('细砂',(.437,.366,.292),.935,detail=107,variation=.68)
    oak=mat('旧木挡板',(.286,.165,.109),.774,detail=43,variation=.52,stretch=(1.7,1.7,.07))
    for x,X,y,Y in ((PORCH,EAST,JUT,163.25),(EAST,-141.03,147.493,163.25)):
        cuboid(g,x,y,-.079,X,Y,.128,grass)
    garden(st,m,g,k,grass)
    cuboid(g,-180.843,154.595,.026,-164.128,163.251,BASE,rubber)
    cuboid(g,-164.129,154.312,-.036,PORCH,163.393,BASE,m.paving[2])
    cuboid(g,-198.433,163.25,-.141,-135.05,167.27,.117,m.asphalt)
    for y in (163.499,167.045):
        g.box(-162.914,y,.117,55.702,.064,.005,m.cream)
    for a,b in ((-190.775,-164.126),(PORCH,-141.03)):
        n=ceil(b-a)
        for j in range(n):
            dx=(b-a)/n
            g.box(a+dx*(j+.5),163.284,.106,dx-.006,.13,.153,m.rise)
    # Short return against the plinth, two low hinged gates and a break at the pedestrian entrance.
    for f,a,b in ((Face('E',PORCH),JUT,162.89),(Face('W',-164.129),154.701,163.133),
                  (Face('N',163.148),-180.697,-171.293),(Face('N',163.148),-171.226,-164.122),
                  (Face('W',-180.719),159.58,163.149),(Face('W',-180.719),156.708,158.454),
                  (Face('N',163.117),PORCH,-153.464),(Face('N',163.117),-151.493,-141.137),
                  (Face('E',-141.132),147.496,163.112)):
        fence(s,m,f,a,b,.14)
    for x in (-171.26,-153.46):
        for h in (.372, .892):
            s.box(x,163.141,h,.164,.037,.073,m.sea)
            s.rod((x,163.159,h-.063),(x,163.159,h+.063),.015,m.steel)
    st.add(PLAY,'后院草坪与红色胶地',g)
    st.add(PLAY,'固定孔雀绿围栏及小门',s)
    st.add(PLAY,'草地半埋胎边界',k,note='草坪转角和轮胎方向根据树位、台阶和路缘拟合，个数与间距为近似。')
    g=Shape()
    x,X,y,Y=-168.9,-165.28,155.702,160.104
    cuboid(g,x,y,.169,X,Y,.335,sand)
    for f,a,b in ((Face('N',Y),x,X),(Face('S',y),x,X),(Face('W',x),y,Y),(Face('E',X),y,Y)):
        n=ceil((b-a)/.121)
        f.slab(g,a-.061,b+.061,.072,-.08,.454,.513,m.rise)
        for j in range(n):
            f.box(g,a+(b-a)*(j+.5)/n,0,.318,(b-a)/n-.002,.107,.306,oak)
    st.add(PLAY,'木围砂池与压边',g,note='根据北侧视频可见的浅色砂面和围板推定，池内细节简化。')


def corner(st,m):
    from survey_parts import place,transform
    g=Shape()
    black=mat('庭院路灯黑漆',(.058,.056,.055),.414,.264,detail=52,variation=.315)
    for x,y in ((-146.39,158.29),(-168.317,162.626),(-190.49,162.209)):
        for a,b,r,R,finish,n in ((.077,.561,.082,.082,black,12),(.558,.633,.087,.048,m.alloy,12),
                                (.62,2.922,.048,.031,black,12),(2.917,2.982,.069,.072,black,6),
                                (2.978,3.207,.083,.142,m.fog,6),(3.202,3.239,.161,.161,black,6),
                                (3.235,3.328,.162,.034,black,6),(3.32,3.362,.027,.019,black,8)):
            g.rod((x,y,a),(x,y,b),r,finish,n,R)
        for j in range(6):
            u,v=cos(j*pi/3),sin(j*pi/3)
            g.rod((x+.081*u,y+.081*v,2.978),(x+.142*u,y+.142*v,3.212),.008,black,6)
    st.add(PLAY,'院角六方灯柱',g)
    g=Shape()
    red=mat('限速牌外圈',(.578,.021,.032),.399)
    blue=mat('禁停蓝底',(.015,.039,.299),.429)
    f=Face('N',0.)
    f.rod(g,(0,0,.025),(0,0,2.635),.032,m.alloy)
    for z,colour in ((2.313,m.band),(1.718,blue)):
        for d,r,finish in ((.038,.295,m.band),(.044,.286,red),(.049,.224,colour)):
            f.rod(g,(0,d,z),(0,d+.004,z),r,finish,48)
    for sign in (-1,1):
        f.beam(g,(-.159,.055,1.718-.159*sign),(.159,.055,1.718+.159*sign),.006,.041,red)
    inscription(g,f,'5',0,.055,2.313,.363,.353,m.black)
    transform(g,place(-139.779,160.2,0,-.737))
    st.add(PLAY,'转弯限速与禁停标志',g,note='路牌位置依东侧视频估计，未补写遮挡的辅牌。')


def install(st,m):
    low_wing(st,m)
    north_wall(st,m)
    west_return(st,m)
    service_stairs(st,m)
    arch(st,m)
    yard(st,m)
    corner(st,m)


def garden(st,m,g,k,grass):
    """Foot of the rear stair. Fit the road bend, old tyres and meandering ribbon of pavers."""
    from random import Random
    from mathutils import Vector
    from international_green import palette, tuft, litter, shrub
    from international_weather import tint
    palette(m)
    rng=Random(14071)
    p,l=Shape(),Shape()
    concrete=mat('后门浅混凝土',(.291,.263,.233),.857,detail=126,variation=.74)
    tint(concrete,'ib_weather_seam',1.632,(.412,.357,.289),ramp=(.206,.612))
    tint(grass,'ib_weather_tuft',3.673,(.202,.267,.152),ramp=(.33,.663))
    tint(grass,'ib_weather_yard',85.643,(.519,.502,.319),ramp=(.357,.691))
    # The narrow west road widens on approach. Retain clearance from the neighbouring hall.
    left=[(-193.912,140.522),(-194.273,142.916),(-197.964,152.071),(-198.433,154.51)]
    right=[(-189.366,140.522),(-189.727,142.916),(-193.418,152.071),(-193.887,154.51)]
    section(p,left+[(-198.433,163.25),(-190.774,163.25),(-192.103,162.883),
                    (-193.129,162.165),(-193.687,161.261),(-193.887,160.184)]+right[::-1],
            -.094,.121,concrete)
    section(p,right+[(-186.456,154.51),(-186.456,140.522)],-.078,.129,grass)
    section(p,[(-193.887,154.51),(-186.456,154.51),(-186.456,154.635),
               (-180.679,154.635),(-180.679,156.79),(-193.887,156.79)],-.079,.117,concrete)
    section(g,[(-193.887,156.79),(-180.842,156.79),(-180.842,163.25),(-190.774,163.25),
               (-192.103,162.883),(-193.129,162.165),(-193.687,161.261),(-193.887,160.184)],
            -.079,.128,grass)
    for route in (right+[(-186.48,154.51)],[(-193.827,156.79),(-185.237,156.79)],
                  [(-190.775,163.25),(-192.103,162.883),(-193.129,162.165),
                   (-193.687,161.261),(-193.887,160.184),(-193.887,156.794)]):
        for a,b in zip(route,route[1:]):
            beam(p,(*a,.142),(*b,.142),.089,.09,m.rise)
    # The tyres follow the verge round the corner rather than fanning across the path.
    for i in range(14):
        edging(k,m,-181.226-i*.723,162.899+rng.uniform(-.039,.045),rng.uniform(-.067,-.016))
    for i in range(6):
        a=.197+i*.271
        edging(k,m,-190.874-2.664*sin(a),160.229+2.664*cos(a),rng.uniform(-.044,-.018),a)
    for i in range(2):
        edging(k,m,-193.548,159.848-.73*i,-.026,pi*.5)
    for x in (-193.711,-193.349):
        for y in (157.825,158.474):
            p.rod((x,y,.119),(x,y,.346),.019,m.iron,8)
        p.rod((x,157.825,.346),(x,158.474,.346),.021,m.iron,8)
    p.box(-193.53,158.151,.37,.447,.786,.043,m.bark)
    cobble=mat('树下卵石砖',(.167,.141,.099),.934,detail=74,variation=.88)
    def axis(t):
        return Vector((-181.14-9.11*t,158.936+.989*sin(t*pi*1.29)-.813*t))
    def position(t,r):
        tangent=(axis(t+.001)-axis(t-.001)).normalized()
        return tuple(axis(t)+r*Vector((tangent.y,-tangent.x)))
    for j in range(68):
        a,b=(j+.02)/68,(j+.98)/68
        for u,v in ((-.318,-.217),(-.213,.213),(.217,.318)):
            finish=rng.choice(m.paving[:4]) if u!=-.213 else cobble
            section(p,[position(a,u),position(b,u),position(b,v),position(a,v)],
                    .095,rng.uniform(.135,.143),finish)
    for i in range(1233):
        x,y=rng.uniform(-193.748,-180.899),rng.uniform(156.889,163.112)
        if x<-190.775 and y>160.214 and (x+190.775)**2+(y-160.214)**2>7.411:
            continue
        if x>-190.31 and abs(axis((-181.14-x)/9.11).y-y)<.289:
            continue
        tuft(l,m,rng,x,y,.123,rng.uniform(.114,.315),m.dry if i%3==0 else m.grass)
    litter(l,m,rng,-193.142,156.88,-186.081,161.654,.141,811)
    litter(l,m,rng,-193.731,154.642,-186.541,156.688,.117,173)
    for i,(x,y,r,h) in enumerate(((-192.936,153.633,.796,1.138),(-191.383,153.528,.911,1.082),
                                  (-190.203,152.26,.976,1.299),(-189.721,150.153,.864,1.272),
                                  (-189.626,148.401,.972,1.141),(-188.61,146.619,.71,.837))):
        shrub(l,m,rng,x,y,.129,r,r*.864,h,m.wine if i<2 else m.leaf,.051,density=.784)
    for j in range(279):
        x,y=rng.uniform(-189.243,-186.698),rng.uniform(141.155,154.313)
        tuft(l,m,rng,x,y,.133,rng.uniform(.284,.782),m.dry if j%2 else m.lime)
    st.add(PLAY,'后门弯道和树下砖径',p,note='按连续视角拟合弯道和树位，西侧接旧场馆的路宽为过渡估计。')
    st.add(PLAY,'后梯草坡与紫叶灌木',l)
