# SPDX-License-Identifier: GPL-3.0-or-later
"""Second residence. North-facing junction, with the visible flight and return."""
from math import pi, cos, sin
from kit import Shape
from survey_parts import (colour, grain, require, cuboid, tree, beam, ball,
                          place, transform)
from stair_detail import BASIS, CheckPath, create, flight, profile, validate

KEY='J7·公寓梯·'
NOTE=('第二学生公寓楼梯间，走廊向北。右上、左下和入口套色地面来自实拍。'
      '上行可见约十级。层高、裙墙规格和画外回折依比例试排，未推断楼层、单元和房间。')
N,RISE,GO=10,.16,.308
W,GAP=1.56,.14
RUN,H=(N-1)*GO,N*RISE
L=-W-GAP
NORTH=4.31
Y_DOOR=-3.766
DL,DR=-.943,.978
VIEWS=(
    ('走廊向北',1,(-1.037,-7.38,1.428),(-.611,-1.789,.853),28.95,3.95),
    ('右上左下',11,(-.118,-2.919,1.413),(-.083,1.46,.943),23.2,0.),
    ('踏面端带',21,(1.128,-.783,.991),(.571,1.143,.559),28.6,0.),
    ('向北上行',31,(.799,1.029,2.087),(.262,3.902,2.014),21.4,0.),
    ('半平台回身',41,(.709,3.983,3.035),(-.258,.901,1.449),19.3,0.),
    ('低处回看',51,(-1.279,3.621,.046),(-.38,.436,.348),32.8,0.),
    ('门洞与镶边',61,(-.746,-1.976,1.558),(.943,-3.332,.917),23.3,0.))

def palette():
    params={
        '底':((.793,.783,.727),.813),'白釉':((.791,.809,.772),.217),
        '框':((.741,.766,.749),.338,.241),'玻':((.65,.807,.895),.23,.08,.206),
        '砂缝':((.461,.451,.407),.732),'阴影':((.047,.046,.039),.53),
        '阶':((.487,.371,.244),.354),'立':((.51,.392,.257),.483),
        '止':((.55,.534,.443),.311,.413),'边':((.035,.034,.029),.326),
        '墨':((.039,.055,.055),.307),'地':((.598,.526,.39),.282),
        '钢':((.593,.627,.623),.223,.728),'柱':((.376,.386,.357),.324,.485),
        '黑':((.038,.033,.029),.403),'壁标':((.018,.088,.068),.328),
        '白':((.852,.881,.802),.255,.0,1.,.42),
        '浅绿':((.025,.851,.429),.281,0.,1.,1.863),
        '黄灯':((1.,.512,.031),.29,0.,1.,2.62),'红灯':((.976,.081,.034),.32,0.,1.,2.35),
        '朱红':((.393,.026,.028),.331,.202),'深红':((.224,.016,.013),.411,.212),
        '柜灰':((.527,.551,.513),.334,.345),'烟玻':((.059,.081,.086),.217,.054,.649),
        '乳白':((.772,.777,.692),.349,.0,1.,.106),'木':((.187,.056,.023),.468)}
    p={k:colour(KEY+k,*v) for k,v in params.items()}
    for k in ('阶','立','地','边','墨'):
        grain(p[k],163,.00091,.495)
    grain(p['底'],65,.000327,.068)
    grain(p['白釉'],41,.000375,.042)
    return p

def stairs(st,p):
    for j,(base,desc) in enumerate(((0.,'向北上行'),(-H,'左侧下行'),(H,'平台回折'))):
        parts=flight(0,W,0,base,N,RISE,GO,p,.143)
        for piece,suffix in zip(parts,('斜底板','踏面和黑端带','前缘压条')):
            if j:
                transform(piece,place(-GAP,RUN,0,pi))
            st.add(desc,desc+suffix,piece,
                   note='依据右跑重复级高推算。' if j else '右跑可见约十级，级高和踏深为估值。')

def paving(st,p):
    slab,top,trim=Shape(),Shape(),Shape()
    def deck(x,y,u,v,h,lay=True):
        # Thin bed continuous under grout joints and the edges of the treads.
        cuboid(slab,x,y,h-.205,u,v,h-(.001 if lay else .036),p['砂缝'])
        if not lay:
            return
        n=max(1,round((u-x)/.62))
        m=max(1,round((v-y)/.62))
        for i in range(n):
            xx=x+(u-x)*i/n
            for j in range(m):
                yy=y+(v-y)*j/m
                cuboid(top,xx+.0009,yy+.0009,h-.033,xx+(u-x)/n-.0009,
                       yy+(v-y)/m-.0009,h,p['地'])
    # Walking datum. Cut the bed back for each returning top nosing.
    deck(-2.195,-8.558,.996,Y_DOOR-.192,0)
    deck(-2.195,Y_DOOR-.192,W,Y_DOOR,0)
    deck(L,Y_DOOR,W,-GO+.001,0)
    deck(L,-GO+.001,-GAP,-.022,0,False)
    deck(-GAP,-GO+.001,W,0,0)
    deck(L,RUN,0.,NORTH,H)
    deck(0,RUN+.022,W,RUN+GO-.001,H,False)
    deck(0,RUN+GO-.001,W,NORTH,H)
    deck(L,RUN,W,NORTH,-H)
    deck(L,-1.86,-GAP,-GO+.001,2*H)
    deck(L,-GO+.001,-GAP,-.022,2*H,False)
    # A shadowed landing seen below the switchback, beyond the traced route.
    def band(a,b,c,d,z=0.):
        cuboid(trim,a,b,z-.011,c,d,z+.00078,p['墨'])
    for x in (L,W-.146):
        band(x,Y_DOOR,x+.146,-.002)
        for z in (-H,H):
            band(x,RUN+.01,x+.146,NORTH,z)
    for z in (-H,H):
        band(L+.146,NORTH-.136,W-.146,NORTH,z)
    for y in (Y_DOOR-.185,Y_DOOR+.262):
        band(DL,y,DR,y+.135)
    for x in (DL,DR-.15):
        band(x,Y_DOOR-.05,x+.15,Y_DOOR+.262)
    for x in (-2.194,.843):
        band(x,-8.558,x+.153,Y_DOOR-.192)
    st.add('地面','梯口和各段平台承托',slab)
    st.add('地面','暖色石板拼缝',top)
    st.add('地面','青黑色门槛回纹与墙边',trim)

def rails(st,p):
    g=Shape()
    gapx=.07
    def rod(x,y,z,X,Y,Z,r=.019,m='钢',k=12):
        g.rod((x,y,z),(X,Y,Z),r,p[m],k)
    def post(x,y,b,t):
        rod(x,y,b-.008,x,y,t,.0265,'柱')
        rod(x,y,b,x,y,b+.016,.049)
        rod(x,y,b+.016,x,y,b+.043,.043)
        rod(x,y,t-.047,x,y,t-.012,.031)
    for label,x,sign,base in (('右跑',gapx,1,0),('左跑',-GAP-gapx,-1,-H),
                              ('上层',-GAP-gapx,-1,H)):
        g=Shape()
        def pos(v):
            return (v if sign>0 else RUN-v,base+RISE+v*RISE/GO)
        start,finish=pos(0),pos(RUN)
        rod(x,start[0],start[1]+.94,x,finish[0],finish[1]+.94,.027,k=18)
        rod(x,start[0],start[1]+.117,x,finish[0],finish[1]+.117,.014)
        for j in range(N):
            yy,z=pos(j*GO)
            if j in (0,4,N-1):
                post(x,yy,z,z+.94)
            else:
                rod(x,yy,z+.112,x,yy,z+.94,.0115,'柱')
            if j<N-1:
                for offset in (1/3,2/3):
                    yy,z=pos((j+offset)*GO)
                    rod(x,yy,z+.111,x,yy,z+.94,.011,'柱')
        st.add('栏杆',label+'扶手立杆与脚座',g)
    # Rounded returns connect the two handrails around the open well.
    g=Shape()
    for y,z,sense in ((0,.94,-1),(RUN,H+.94,1)):
        rad=(GAP*.5+gapx)
        pts=[(-GAP*.5+rad*cos(i*pi/18),
              y+sense*rad*sin(i*pi/18),z+(1-i/18 if sense<0 else i/18)*RISE)
             for i in range(19)]
        for a,b in zip(pts,pts[1:]):
            g.rod(a,b,.027,p['钢'],14)
            ball(g,*a,.027,.027,.027,p['钢'],10,5)
        for a,b in zip(pts,pts[1:]):
            g.rod((a[0],a[1],a[2]-.823),(b[0],b[1],b[2]-.823),.014,p['钢'])
        for i in (5,9,13):
            a,b,c=pts[i]
            rod(a,b,c-.823,a,b,c,.011,'柱')
    st.add('栏杆','梯井两端回弯',g)
    g=Shape()
    for z in (-H,H):
        h=z+.997
        g.box(-.07,4.196,h,W-L-.054,.082,.079,p['木'])
        g.box(-.07,4.196,z+.083,W-L-.098,.036,.036,p['柱'])
        for j in range(25):
            x=L+.072+(W-L-.144)*j/24
            if j%6==0:
                post(x,4.196,z,h-.038)
            else:
                g.box(x,4.196,z+.528,.021,.023,.876,p['柱'])
    st.add('栏杆','半平台低栏和木压顶',g)
def envelope(st,p):
    shell,tiles,band=Shape(),Shape(),Shape()
    def side(x,sign,a,b,z,h,skirt):
        x0,x1=sorted([x,x-.172*sign])
        cuboid(shell,x0,a,z,x1,b,h,p['底'])
        if not skirt:
            return
        count=round((b-a)/.455)
        for i in range(count):
            for j in range(4):
                yy=a+(i+.5)*(b-a)/count
                tiles.box(x+sign*.008,yy,z+.142+j*.247,.016,(b-a)/count-.002,
                          .245,p['白釉'])
        band.box(x+.012*sign,(a+b)/2,z+.056,.024,b-a,.112,p['边'])
        band.box(x+.012*sign,(a+b)/2,z+1.026,.024,b-a,.026,p['墨'])
    side(-2.195,1,-8.558,Y_DOOR,0,3.17,True)
    side(.996,-1,-8.558,Y_DOOR,0,3.17,True)
    side(L,1,Y_DOOR,0,0,5.81,True)
    side(W,-1,Y_DOOR,0,0,3.17,True)
    # The white glazed dado follows the flights, not the storey datum.
    for x,sign in ((L,1),(W,-1)):
        side(x,sign,0,NORTH,-H-.211,5.81,False)
        levels=[(H,0)] if x>0 else [(-H,0),(H,2*H)]
        for z,base in levels:
            def slope(y):
                return base+(z-base)*y/RUN
            def strip(g,a,b,c,d,m,depth):
                i,j=sorted([x,x+sign*depth])
                profile(g,i,j,[(a,slope(a)+c),(b,slope(b)+c),
                               (b,slope(b)+d),(a,slope(a)+d)],m)
            for j in range(N-1):
                a,b=j*GO+.001,(j+1)*GO-.001
                for k in range(4):
                    strip(tiles,a,b,.033+.247*k,.278+.247*k,p['白釉'],.015)
            strip(band,0,RUN,-.012,.188,p['边'],.024)
            strip(band,0,RUN,1.013,1.039,p['墨'],.023)
        for z in (-H,H):
            for j in range(5):
                for k in range(4):
                    tiles.box(x+.008*sign,RUN+(j+.5)*(NORTH-RUN)/5,
                              z+.142+.247*k,.016,(NORTH-RUN)/5-.002,.245,p['白釉'])
            band.box(x+.012*sign,(RUN+NORTH)*.5,z+.056,.024,NORTH-RUN,.112,p['边'])
            band.box(x+.012*sign,(RUN+NORTH)*.5,z+1.026,.024,NORTH-RUN,.026,p['墨'])
    for a,b in ((-2.195,DL),(DR,W)):
        cuboid(shell,a,Y_DOOR-.19,0,b,Y_DOOR,2.45,p['底'])
        for i in range(4):
            for j in range(4):
                tiles.box(a+(b-a)*(i+.5)/4,Y_DOOR-.197,.142+.247*j,
                          (b-a)/4-.002,.014,.245,p['白釉'])
        band.box((a+b)/2,Y_DOOR-.201,.056,b-a,.022,.112,p['边'])
    cuboid(shell,-2.196,Y_DOOR-.192,2.442,W,Y_DOOR+.11,3.104,p['底'])
    cuboid(shell,-2.195,-8.558,2.995,W,-1.86,3.178,p['底'])
    cuboid(shell,-GAP,-1.86,2.995,W,0,3.178,p['底'])
    cuboid(shell,L,-.181,2.638,W,.0,2.997,p['底'])
    cuboid(shell,L,-1.873,5.76,W,NORTH,5.96,p['底'])
    # The return ends at the next landing. Do not invent another corridor.
    cuboid(shell,L,-1.86,3.186,-GAP,-1.705,5.771,p['底'])
    cuboid(shell,-GAP,-.18,3.174,W,-.016,5.768,p['底'])
    cuboid(shell,L,-1.869,-H-.211,W,-1.733,-.205,p['底'])
    st.add('墙体','梯口柱梁与走廊吊顶',shell)
    st.add('墙体','斜收口白釉砖墙裙',tiles)
    st.add('墙体','黑色踢脚和压缝条',band)

def windows(st,p):
    wall,pane,rail=Shape(),Shape(),Shape()
    for base in (-H,H):
        y=NORTH
        cuboid(wall,L,y,base-.212,W,y+.163,base+.121,p['底'])
        cuboid(wall,L,y,base+2.427,W,y+.163,base+2.992,p['底'])
        cuboid(wall,L,y-.044,base+.106,W,y+.145,base+.134,p['边'])
        for a,b in ((L,L+.13),(W-.13,W)):
            cuboid(wall,a,y,base+.119,b,y+.163,base+2.431,p['底'])
        for x in (L+.153,-.066,W-.153):
            rail.box(x,y+.039,base+1.28,.051,.078,2.292,p['框'])
        for h in (.16,.953,2.403):
            rail.box(-.07,y+.039,base+h,W-L-.269,.079,.052,p['框'])
        for a,b in ((L+.178,-.092),(-.04,W-.178)):
            for z,h in ((.186,.927),(.979,2.379)):
                cuboid(pane,a,y+.032,z+base,b,y+.043,h+base,p['玻'])
    cuboid(wall,L,NORTH,4.59,W,NORTH+.163,5.776,p['底'])
    st.add('窗带','采光窗上下沿',wall)
    st.add('窗带','窗扇内框',rail)
    st.add('窗带','半平台玻璃',pane,note='按窗后亮区和中横框估计分格。')

def fittings(st,p):
    # Position the cabinet group on the wall to the left of the entrance.
    g,face,frame=Shape(),Shape(),Shape()
    x,y=-1.496,Y_DOOR-.19
    g.box(x,y-.021,1.224,.641,.038,.822,p['柜灰'])
    for dx in (-.312,.312):
        g.box(x+dx,y-.111,1.224,.017,.149,.82,p['柜灰'])
    for h in (.818,1.627):
        g.box(x,y-.113,h,.61,.148,.017,p['柜灰'])
    for dx in (-.298,.298):
        frame.box(x+dx,y-.202,1.224,.046,.048,.826,p['框'])
    for h in (.837,1.611):
        frame.box(x,y-.202,h,.551,.048,.048,p['框'])
    face.box(x,y-.205,1.224,.55,.012,.729,p['烟玻'])
    for i in range(5):
        a=.081+i*.015
        for j in range(24):
            def q(t):
                return (x-.081+a*cos(t),y-.116,1.237+a*sin(t))
            g.rod(q(2*pi*j/24),q(2*pi*(j+1)/24),.008,p['乳白'],6)
    g.rod((x+.14,y-.091,.741),(x+.14,y-.091,1.07),.041,p['深红'])
    g.rod((x+.14,y-.091,1.019),(x+.14,y-.159,1.019),.046,p['朱红'])
    frame.box(x-.298,y-.235,1.236,.022,.02,.082,p['钢'])
    frame.box(x,y-.208,1.637,.065,.027,.016,p['柱'])
    g.box(-1.703,y-.137,.37,.625,.274,.74,p['朱红'])
    g.box(-1.178,y-.14,.279,.337,.28,.558,p['深红'])
    face.box(-1.703,y-.278,.383,.503,.009,.58,p['烟玻'])
    for xx in (-1.918,-1.272):
        frame.box(xx,y-.294,.363,.03,.017,.083,p['钢'])
    frame.box(-1.885,y-.013,1.762,.284,.026,.107,p['黑'])
    frame.box(-2.04,y-.005,1.036,.183,.01,.168,p['朱红'])
    badge=Shape()
    # Four hand-drawn service glyphs on the smoke glass, no external fonts.
    letters=(
        (((1,1),(3,3)),((0,5),(2,6)),((1,12),(3,8)),((5,1),(6,3)),((8,0),(8,4)),
         ((11,1),(10,3)),((5,12),(5,4),(11,4),(11,12),(9.5,12)),
         ((5,6.55),(11,6.55)),((5,9.12),(11,9.12))),
        (((1,3),(2,7)),((6,0),(5.7,6),(4,9.6),(1,12)),((9.9,2.5),(8,6)),
         ((6,5),(7,8.4),(9,10.6),(11.4,12))),
        (((0,4),(5,4)),((2.5,0),(2.5,12)),((2.5,4),(1.6,7.3),(0,9)),
         ((2.5,5),(4.4,7.5)),((4.8,4.6),(7.8,.5),(11.8,4.6)),((5.6,5),(10.6,5)),
         ((5.6,8),(10.6,8)),((4.8,11.6),(11.5,11.6)),((8.1,5),(8.1,11.6))),
        (((2,0),(.1,3.5)),((1.4,1.2),(5.6,1.2)),((3.5,1.2),(4.3,3.3)),((7.3,0),(5.9,3)),
         ((6.7,1.2),(11.9,1.2)),((9,1.2),(9.9,3.3)),((0,6),(5.5,6)),((3,3.5),(3,12)),
         ((3,6),(.2,10.5)),((3,6.9),(5.6,9.4)),((6.6,12),(6.6,4.4),(11.3,4.4),(11.3,12)),
         ((6.6,6.9),(11.3,6.9)),((6.6,9.15),(11.3,9.15)),((6.6,11.6),(11.3,11.6))))
    for k,paths in enumerate(letters):
        for path in paths:
            pts=[(x-.132+.071*k+.00454*a,y-.213,1.349-.00635*b) for a,b in path]
            for m,n in zip(pts,pts[1:]):
                beam(badge,m,n,.0011,.0043,p['朱红'],(0,1,0))
    st.add('廊口','消火栓箱红色标字',badge)
    st.add('廊口','左侧柜体和卷盘',g)
    st.add('廊口','白边框拉手和牌位',frame)
    st.add('廊口','柜门深色玻璃',face)
    g,knobs=Shape(),Shape()
    x,y=1.271,Y_DOOR+.623
    g.box(x,y+.156,1.033,.526,.312,2.066,p['柜灰'])
    g.box(x+.268,y+.141,1.033,.013,.282,2.066,p['柱'])
    g.box(x-.241,y+.315,1.033,.018,.014,2.063,p['框'])
    for j in range(5):
        g.box(x,y+.314,.361+j*.032,.325,.009,.011,p['柱'])
    g.box(x,y+.314,1.95,.468,.008,.023,p['柱'])
    g.box(x,y-.002,2.016,.524,.013,.083,p['朱红'])
    g.box(x,y-.011,.069,.527,.026,.138,p['柱'])
    g.box(x,y-.012,1.204,.524,.022,.011,p['黑'])
    g.box(x-.026,y-.018,1.349,.043,.04,.154,p['黑'])
    for i,m in enumerate(('黄灯','浅绿','红灯')):
        xx=x-.159+i*.085
        g.box(xx,y-.014,1.827,.057,.028,.101,p['柱'])
        g.box(xx,y-.031,1.836,.039,.009,.069,p['框'])
        g.rod((xx,y,1.626),(xx,y-.026,1.626),.024,p['黑'],14)
        ball(knobs,xx,y-.029,1.626,.015,.014,.015,p[m])
    for piece in (g,knobs):
        piece.verts=[(a,b,h*.895) for a,b,h in piece.verts]
    st.add('廊口','右侧高柜与面板',g)
    st.add('廊口','三色指示灯',knobs)
    g=Shape()
    for x,y in ((-.1,-2.476),(-.706,-6.492)):
        g.rod((x,y,2.95),(x,y,2.996),.143,p['柱'],22)
        ball(g,x,y,2.947,.147,.147,.081,p['乳白'],22,10)
        g.rod((x,y,2.865),(x,y,2.879),.022,p['钢'])
    g.box(.135,Y_DOOR-.266,2.467,.061,.166,.051,p['底'])
    g.box(.135,Y_DOOR-.381,2.414,.076,.074,.145,p['柜灰'])
    ball(g,-.691,Y_DOOR-.277,2.481,.058,.059,.056,p['柱'])
    ball(g,-.691,Y_DOOR-.277,2.443,.049,.049,.041,p['黑'])
    st.add('廊口','吸顶灯与梁侧小构件',g)
    g=Shape()
    for x,sign,y,z in ((W,-1,RUN+.812,H+.535),(L,1,RUN+.812,-H+.535),(W,-1,-1.884,.819)):
        g.box(x+sign*.034,y,z,.036,.285,.145,p['框'])
        g.box(x+sign*.055,y,z,.012,.257,.12,p['壁标'])
        g.box(x+sign*.064,y,z,.006,.113,.019,p['浅绿'])
        for j in (-1,1):
            beam(g,(x+sign*.064,y-.073,z),(x+sign*.064,y-.034,z+j*.034),
                 .006,.016,p['浅绿'],(1,0,0))
    st.add('墙体','墙角浅绿指示牌',g)

def make(st):
    p=palette()
    stairs(st,p)
    paving(st,p)
    envelope(st,p)
    windows(st,p)
    rails(st,p)
    fittings(st,p)

def apply(full):
    return create('50  第二学生公寓 · 朝北的楼梯口',KEY,NOTE,VIEWS,make,verify,full)

def probes(sc,bvh):
    walk=CheckPath(bvh)
    walk.strip(-1.84,.565,-7.582,Y_DOOR-.596,0)
    walk.strip(-.706,.719,Y_DOOR-.596,-.344,0)
    walk.strip(.259,W-.257,-.857,-.035,0)
    walk.strip(L+.257,-GAP-.26,-.933,-.035,0)
    for i in range(N):
        y=GO*i
        walk.strip(.25,W-.25,y+.023,y+GO-.022,(i+1)*RISE)
        for base in (-H,H):
            walk.strip(L+.25,-GAP-.25,RUN-y-GO+.022,RUN-y-.023,base+(i+1)*RISE)
    for z in (-H,H):
        walk.strip(L+.252,W-.252,RUN+.353,NORTH-.391,z)
    walk.strip(L+.247,-GAP-.252,-1.383,-.338,2*H)
    guard=tree([o for o in sc.objects if o.name.endswith('扶手立杆与脚座')],BASIS)
    for i in range(N):
        for x,y,z in ((.07,i*GO,(i+1)*RISE),(-GAP-.07,RUN-i*GO,(i+1)*RISE-H),
                      (-GAP-.07,RUN-i*GO,(i+1)*RISE+H)):
            require(guard.ray_cast((x-.061,y,z+.623),(1,0,0),.125)[0] is not None,
                    'Guard station '+str(i))
    return dict(**walk.report(),risers_observed=N,assumed_returns=2,guard_stations=3*N)

def verify(full):
    return validate('50',KEY,VIEWS,full,probes)
