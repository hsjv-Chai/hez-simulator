# SPDX-License-Identifier: GPL-3.0-or-later
"""Glass tower over the stair landing, in the original 45 degree frame.

A through check between the fifth-floor top tread and the glass room. Two
upper steel flights are an adjustable fit, not a measured stair schedule.
No scans, legible handwriting, student names, posters or codes.
"""
from math import pi,sin,cos,tau,atan2,sqrt
from random import Random
from mathutils import Vector
from kit import Shape,scene,activate,d,bpy
from survey_parts import (Study,colour,grain,place,require,beam,cuboid,section,ball,tree,
                          clone,cut_components,on_master,check_views,nearby,transform)
KEY='J5·塔内·'
M=place(-35.0359,74.1042,0,pi/4)
OLD=16.574
BASE=16.666
TOP=20.592
N=11
A=1.097
RUN=2*A/(N-1)
UP=(TOP-BASE)/(N*2)
MID=BASE+UP*N
FIRST,SECOND=.977,1.997
WIDTH=.921
BRICK='梯厅 · 双侧砖垛与石材基脚'
CORE='坡屋面下的双层芯墙'
JUNCTION='梯厅 · 砖柱与塔冠衔接'
GLASS='上下八行玻璃 · 上行浅背衬和下部蓝绿带'
SKY='顶层衬板 · 浅色板底和周边槽'
APRON='折返梯 · 中间休息平台'
STAIR='折返梯 · 4 至 5 层'
BLIND='梯间 · 顶层加高窗'
EST='五层以上黑钢梯、洞口和歇台按现有净空试配。踏数、走向、回转位置待实测，可整组替换。'
NOTE='二中之巅 · 四面窗带、螺钉、包柱、灯具和网口来自多视角。手写痕只示意疏密。'
VIEWS=(
    ('顶窗与球灯',1,(-1.48,.125,21.94),(.75,-2.066,23.39),16.8),
    ('窗带转角',11,(-1.147,.246,22.056),(.64,-2.055,21.942),20.6),
    ('网口',21,(-.731,-2.12,22.268),(-.385,1.847,21.727),20.7),
    ('向下看钢梯',31,(1.452,1.885,22.048),(-.318,1.363,18.043),16.5),
    ('斜面留言板',41,(1.527,.051,18.181),(-.953,1.801,17.828),20.),
    ('歇台上行',51,(-1.519,2.034,20.084),(.999,2.024,21.528),16.),
    ('上层地砖',61,(1.27,-.236,22.183),(-.108,-1.307,20.62),18.2),
    ('过天窗望回廊',71,(1.573,-1.817,22.09),(-1.38,.093,23.623),17.))
MASTERS=(421,431,441,451,461,471,481,491)

def palette():
    spec={
        '灰白墙':((.739,.721,.685),.66),'窗边白':((.848,.858,.82),.53),
        '铝框':((.168,.182,.196),.36,.57),'暗胶':((.018,.023,.028),.72),
        '青瓷':((.046,.234,.241),.31,.07),'水色':((.072,.297,.302),.28,.06),
        '深青':((.012,.164,.232),.32),'雾玻':((.406,.568,.613),.23,0.,.226),
        '顶玻':((.329,.441,.435),.35,0.,.61),'压片':((.158,.536,.53),.22,.08,.124),
        '螺帽':((.547,.582,.542),.22,.8),'黑钢':((.022,.024,.025),.36,.63),
        '压纹':((.059,.058,.053),.44,.53),'黑边':((.052,.046,.043),.42),
        '灰阶':((.441,.397,.341),.56),'瓷砖':((.573,.488,.371),.52),
        '砖缝':((.156,.147,.132),.70),'褐木':((.141,.034,.011),.36),
        '橘砖':((.361,.119,.056),.58),'灯球':((.913,.884,.739),.31,.03,1.,.228),
        '网绳':((.775,.773,.689),.62),'移色':((.266,.081,.026),.58),
        '铅笔':((.126,.15,.151),.78),'褪蓝':((.048,.158,.257),.79),
        '旧墨':((.023,.043,.061),.66),'金笔':((.694,.488,.176),.68),
        '朱笔':((.354,.048,.047),.78),'银笔':((.647,.701,.635),.71),
        '椅面':((.641,.173,.039),.47),'木桌':((.17,.065,.027),.55)}
    p={k:colour(KEY+k,*v)for k,v in spec.items()}
    for s in ('瓷砖','灰阶','灰白墙'):
        grain(p[s],89.,.00071,.214)
    for s in ('青瓷','水色','深青'):
        grain(p[s],16.,.00027,.092)
    grain(p['黑钢'],123.,.00051,.313)
    return p

def connect(st,p):
    # Only the walkable collection path changes. Preserve every release overview,
    # classroom window view, lower flight and external roof element.
    pier=clone(BRICK,KEY+'两侧原砖垛')
    cut_components(pier,range(120,152),152)
    back=clone(JUNCTION,KEY+'旧塔檐口')
    cut_components(back,range(32),48)
    cover=clone(SKY,KEY+'顶格压边')
    cut_components(cover,range(8),120)
    panes=clone(GLASS,KEY+'外窗通透层')
    require(len(panes.data.vertices)==1344,GLASS)
    for i,mat in enumerate(panes.data.materials):
        if mat.name in ('梯塔·下层青玻','梯塔·四面夹胶玻璃'):
            panes.data.materials[i]=p['雾玻']
    # Two rectangular masonry volumes serving the neighbouring roof used to
    # run right across the stair. Crop their west ends and replace the returns.
    core=clone(CORE,KEY+'邻屋墙芯西段')
    require(len(core.data.vertices)==32,CORE)
    old_to_tower=M.inverted()@core.matrix_world
    inv=old_to_tower.inverted()
    add=Shape()
    for start in (0,8):
        vs=list(core.data.vertices)[start:start+8]
        pts=[old_to_tower@v.co for v in vs]
        x,y,z=(min(a)for a in zip(*pts))
        X,Y,H=(max(a)for a in zip(*pts))
        require(x<-30 and 7<X<8 and 16.65<z<16.67 and 17.2<H<17.7,'Unexpected roof core')
        for v,t in zip(vs,pts):
            if t.x>0:
                t.x=-2.04
                v.co=inv@t
        cuboid(add,2.04,y,z,X,Y,H,core.data.materials[0])
        if Y>3.32:
            cuboid(add,-2.04,3.32,z,2.04,Y,H,core.data.materials[0])
    core.data.update()
    st.add('外皮衔接','邻屋墙芯回接',add,master=True)
    # End the upper guard and side stringer at the preceding post. Preserve
    # the actual original granite treads and the complete opposite rail.
    blind=clone(BLIND,KEY+'保留旧梯高窗')
    cut_components(blind,range(80,136),144)
    stair=clone(STAIR,KEY+'原四至五层梯段')
    tr=M.inverted()@stair.matrix_world
    to_mesh=tr.inverted()
    verts=list(stair.data.vertices)
    for v in verts[1930:1938]+verts[2258:2312]:
        t=tr@v.co
        if t.x>1.6:
            t.x-=.904
            t.z-=.5
            v.co=to_mesh@t
    cut_components(stair,range(2182,2258),2312)
    # The return used to cover 19 cm of the penultimate tread. Its new
    # edge abuts the top nosing, leaving that lower tread exposed.
    apron=clone(APRON,KEY+'原五层歇台收口')
    require(len(apron.data.vertices)==384,'Landing changed')
    tr=M.inverted()@apron.matrix_world
    inv=tr.inverted()
    for v in list(apron.data.vertices)[328:336]:
        t=tr@v.co
        if t.x<1.4:
            t.x=1.49
            v.co=inv@t
    apron.data.update()
    return on_master({APRON:apron,BRICK:pier,JUNCTION:back,SKY:cover,GLASS:panes,CORE:core,STAIR:stair,BLIND:blind})

def landing(st,p):
    g,tile,strip=Shape(),Shape(),Shape()
    # clear width 0.90 at the exit, fully open over the turning platform
    deck=[(-2.645,-2.739),(2.645,-2.739),(2.645,2.738),(A,2.738),(A,.455),
          (-1.94,.455),(-1.94,2.738),(-2.645,2.738)]
    section(g,deck,TOP-.151,TOP-.014,p['砖缝'])
    # Seat the grille posts on each visible edge, including the narrow
    # rear strip between the upper flight and the north clerestory.
    cuboid(g,-1.941,2.495,TOP-.151,A,2.739,TOP-.014,p['砖缝'])
    cuboid(strip,-1.972,2.495,TOP-.018,A+.021,2.739,TOP+.004,p['灰阶'])
    cuboid(strip,-1.972,.414,TOP-.056,-1.888,2.565,TOP+.018,p['黑钢'])
    cuboid(strip,-1.944,.414,TOP-.061,A+.027,.485,TOP+.018,p['黑钢'])
    cuboid(strip,A-.028,.424,TOP-.061,A+.027,1.52,TOP+.018,p['黑钢'])
    # Grid is clipped against the stair well, including both side strips.
    edge_x=[-2.645,-1.94,-1.584,-1.056,-.528,0.,.528,1.056,A,1.584,2.112,2.645]
    edge_y=[-2.739,-2.196,-1.666,-1.136,-.606,-.076,.455,.986,1.517,2.048,2.579,2.738]
    for i,(x,X) in enumerate(zip(edge_x,edge_x[1:])):
        for j,(y,Y) in enumerate(zip(edge_y,edge_y[1:])):
            if x>=-1.94 and X<=A and y>=.455:
                continue
            cuboid(tile,x+.0016,y+.0016,TOP-.014,X-.0016,Y-.0016,TOP,p['瓷砖'])
    for sign in (-1,1):
        strip.box(2.516*sign,.042,TOP+.028,.219,4.036,.056,p['灰阶'])
        strip.box(sign*2.411,.042,TOP+.058,.017,4.036,.019,p['铝框'])
    strip.box(.0,-2.633,TOP+.028,4.,.228,.056,p['灰阶'])
    strip.box(.0,-2.52,TOP+.059,4.,.016,.019,p['铝框'])
    strip.box(1.524,2.617,TOP+.029,.818,.207,.058,p['灰阶'])
    st.add('顶层','洞口承台',g)
    st.add('顶层','米色方砖与窄缝',tile)
    st.add('顶层','窗脚与压条',strip)

def rail(g,a,b,p,spacing=.119,height=.967,wood=False):
    a,b=Vector(a),Vector(b)
    off=Vector((0,0,height))
    n=round((a-b).xy.length/spacing)
    for k in range(n+1):
        base=a.lerp(b,k/n)
        g.rod(base,base+off,.021 if k in (0,n) else .011,p['黑钢'],8)
    beam(g,a+off,b+off,.066 if wood else .047,.055 if wood else .043,p['褐木' if wood else '黑钢'])
    if wood:
        for dz in (.243,.547):
            v=Vector((0.,0.,dz))
            g.rod(a+v,b+v,.009,p['黑钢'],8)

def plates(g,x,y,z,dx,dy,p):
    # Alternating raised lozenges on folded steel; the pattern is real geometry.
    nx=max(1,round(dx/.064))
    ny=max(1,round(dy/.062))
    for i in range(nx):
        for j in range(ny):
            a=x+dx*((i+.5)/nx-.5)
            b=y+dy*((j+.5)/ny-.5)
            s=1 if (i+j)%2 else -1
            pts=[(a-.016,b-.016*s,z),(a+.005*s,b-.005,z),
                 (a+.016,b+.016*s,z),(a-.005*s,b+.005,z),(a,b,z+.0026)]
            g.solid(pts,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],p['压纹'])

def stairs(st,p):
    foot,landing,tread,guards,ribs,wall=[Shape()for _ in range(6)]
    # The last granite tread runs into an old metal upright. A short stone
    # return joins its top, including the existing 92 mm rear floor upstand.
    cuboid(foot,-1.99,.33,BASE-.084,1.99,3.069,BASE,p['灰阶'])
    cuboid(foot,-1.951,.343,BASE,-1.808,3.023,BASE+.102,p['黑边'])
    # The original high window on the far side remains in the recess.
    for side in (-1,1):
        x=side*1.988
        wall.box(x,1.698,18.543,.045,2.87,3.792,p['灰白墙'])
        wall.box(x,-1.41,19.474,.045,3.67,1.928,p['灰白墙'])
        wall.box(x,1.698,BASE+.081,.063,2.806,.162,p['黑边'])
    wall.box(0,-3.282,19.469,4.,.179,1.943,p['橘砖'])
    wall.box(0,-3.171,19.477,3.911,.058,1.915,p['灰白墙'])
    for l,r,z,h in ((-2.,2.,17.610,2.25),(-2.,2.,20.054,.894),(-1.74,2.,19.172,.866)):
        wall.box((l+r)*.5,3.216,z,r-l,.302,h,p['橘砖'])
    wall.box(.028,3.054,18.525,3.894,.036,3.826,p['灰白墙'])
    wall.box(-1.891,2.964,18.55,.072,.072,3.816,p['窗边白'])
    wall.rod((-1.855,2.942,BASE),(-1.855,2.942,TOP-.154),.059,p['窗边白'],16)
    cuboid(landing,-1.941,.455,MID-.109,-A,2.517,MID,p['黑钢'])
    plates(ribs,(-1.934-A)/2,1.49,MID,1.934-A,2.036,p)
    # Alternate flights. Each last rise lands directly on its platform.
    for j,cy in enumerate((FIRST,SECOND)):
        s=-1 if j==0 else 1
        x0=-s*A
        base=BASE if j==0 else MID
        for k in range(N):
            x=x0+s*k*RUN
            z=base+UP*(k+1)
            tread.box(x,cy,z-UP*.5,.018,WIDTH,UP,p['黑钢'])
            if k==N-1:
                continue
            tread.box(x+s*(RUN*.5-.008),cy,z-.012,RUN+.016,WIDTH,.024,p['黑钢'])
            beam(tread,(x-.011*s,cy-WIDTH*.5,z-.009),(x-.011*s,cy+WIDTH*.5,z-.009),
                 .018,.018,p['压纹'])
            plates(ribs,x+s*RUN*.5,cy,z,RUN*.912,WIDTH-.032,p)
        for side in (-1,1):
            y=cy+side*(WIDTH/2-.016)
            a=(x0,y,base+.014)
            b=(-x0,y,base+N*UP-.071)
            beam(tread,a,b,.058,.147,p['黑钢'])
            rail(guards,(x0,y,base+.085),(-x0,y,base+N*UP-.073),p)
    rail(guards,(-1.896,.49,MID),(-1.896,2.468,MID),p)
    for y in (.532,2.441):
        rail(guards,(-1.896,y,MID),(-A,y,MID),p)
    rail(guards,(-1.912,.455,TOP),(A,.455,TOP),p)
    rail(guards,(A,.455,TOP),(A,1.512,TOP),p)
    rail(guards,(-1.92,2.536,TOP),(A,2.536,TOP),p)
    rail(guards,(-1.926,.455,TOP),(-1.926,2.536,TOP),p)
    rail(guards,(A,2.45,TOP),(1.936,2.45,TOP),p)
    st.add('试配钢梯','五层转接',foot,note=EST)
    st.add('试配钢梯','黑钢两跑',tread,note=EST)
    st.add('试配钢梯','半层钢平台',landing,note=EST)
    st.add('试配钢梯','花纹钢板凸棱',ribs,note=EST)
    st.add('试配钢梯','钢栏与洞口',guards,note=EST)
    st.add('试配钢梯','井壁与明管',wall,note=EST)

def net(st,p):
    # Leave the stair and the top exit free. Net drape is a removable detail.
    g=Shape()
    def point(i,j):
        u=i/14
        v=j/18
        return (-1.904+1.471*u,.476+2.021*v,TOP+.957+.268*v*v-.39*sin(u*pi)*sin(v*pi))
    for i in range(14):
        for j in range(18):
            k=(i+j)%2
            g.rod(point(i,j+k),point(i+1,j+1-k),.0057,p['网绳'],6)
    for i in range(14):
        for j in (0,18):
            g.rod(point(i,j),point(i+1,j),.009,p['网绳'],7)
    for i in (0,14):
        for j in range(18):
            g.rod(point(i,j),point(i,j+1),.009,p['网绳'],7)
        g.rod(point(i,18),(-1.91+1.47*(i/14),2.53,TOP+.931),.01,p['网绳'],7)
    st.add('可隐藏绳网','洞口白色菱网',g,note='实拍可见白色绳网和黑色栏杆。网的跨度及悬挂状态未量测。')

def traces(g,p,rng,origin,u,v,width,height,n):
    """Small interrupted pen marks in local panel coordinates. No written strings."""
    origin,u,v=map(Vector,(origin,u,v))
    inks=('铅笔','褪蓝','旧墨','金笔','朱笔','银笔','旧墨','铅笔')
    for k in range(n):
        size=rng.uniform(.014,.043) if k%16 else rng.uniform(.066,.113)
        count=rng.randint(2,6)
        a=rng.uniform(-.183,.183)
        if k%9==3:
            a+=1.55
        d=(cos(a)*u+sin(a)*v)*size
        h=(-sin(a)*u+cos(a)*v)*size
        color=p[rng.choice(inks)]
        x=rng.uniform(-.46,.46)*width
        y=rng.uniform(-.46,.46)*height
        vs=[];faces=[]
        for j in range(count):
            center=origin+u*x+v*y+d*(j-count/2)*.659+h*rng.uniform(-.132,.132)
            offset=center-origin
            if abs(offset.dot(u))+size*.6>width/2 or abs(offset.dot(v))+size*.6>height/2:
                continue
            left=rng.uniform(-.34,-.1)
            q=center+d*left+h*rng.uniform(-.27,.32)
            for i in range(rng.randint(2,5)):
                end=center+d*rng.uniform(-.29,.31)+h*rng.uniform(-.45,.47)
                if (q-end).length<.001:
                    continue
                delta=(end-q).cross(u.cross(v)).normalized()*size*rng.uniform(.016,.05)
                faces.append(tuple(range(len(vs),len(vs)+4)))
                vs.extend(tuple(t)for t in (q-delta,end-delta,end+delta*.54,q+delta))
                q=end
        if faces:
            g.solid(vs,faces,color)

def side(st,p,rng,i):
    angle=i*pi/2
    frame=place(0,0,0,angle)
    g,h,ink,lamps=Shape(),Shape(),Shape(),Shape()
    # The blue-green band is immediately inside the retained ceramic backing.
    dist=2.572 if i%2==0 else 2.468
    for j in range(3):
        x=(j-1)*1.326
        m='深青' if i==0 and j==0 else ('水色','青瓷')[(i+j)%2]
        g.box(x,-dist,22.077,1.318,.019,1.006,p[m])
        g.box(x,-dist+.012,22.077,1.318,.005,1.006,p['压片'])
        for dx in (-.62,.62):
            for dz in (-.464,.464):
                a,b=x+dx,22.077+dz
                g.rod((a,-dist+.013,b),(a,-dist+.023,b),.014,p['螺帽'],12)
                g.rod((a,-dist+.023,b),(a,-dist+.025,b),.004,p['铝框'],8)
        traces(ink,p,rng,(x,-dist+.0153,22.077),(-1,0,0),(0,0,1),1.321,.979,106)
    for sign in (-1,1):
        side_d=2.633 if i%2 else 2.548
        length=side_d-1.96
        g.box(sign*1.956,-(side_d+1.96)/2,22.134,.035,length,3.143,p['青瓷'])
        for z in (21.572,22.58):
            g.box(sign*1.933,-(side_d+1.96)/2,z,.012,length,.009,p['铝框'])
        for z in (20.65,21.529,21.613,22.54,22.62,23.63):
            for y in (2.004,side_d-.052):
                g.rod((sign*1.945,-y,z),(sign*1.931,-y,z),.013,p['螺帽'])
        traces(ink,p,rng,(sign*1.9373,-(side_d+1.96)/2,22.128),(0,sign,0),(0,0,1),
               length,3.01,129)
    # Upper white ring with the five globe brackets seen across the corner.
    h.box(0,-2.244,23.88,4.674,.492,.456,p['窗边白'])
    h.box(-2.124,-2.117,25.92,.309,.31,4.53,p['窗边白'])
    for x in ((-.966,1.118),(-1.508,.696),(1.63,),())[i]:
        lamps.rod((x,-2.014,23.796),(x,-1.94,23.796),.056,p['黑钢'])
        lamps.rod((x,-1.949,23.796),(x,-1.909,24.016),.025,p['黑钢'])
        lamps.rod((x,-1.909,24.016),(x,-1.717,24.071),.028,p['黑钢'])
        ball(lamps,x,-1.645,24.112,.156,.156,.15,p['灯球'],20,12)
    # For the component library only. The campus has its own curtain wall and parapet.
    glass=Shape()
    depth=2.738 if i%2==0 else 2.644
    for k,(a,b) in enumerate(((20.597,21.56),(21.563,22.576),(22.58,23.61),(23.618,24.638),
                              (24.651,25.572),(25.581,26.465),(26.477,27.38),(27.39,28.209))):
        width=3.99 if k<4 else 5.355
        glass.box(0,-depth,(a+b)/2,width,.015,b-a-.02,p['雾玻'])
        rim=p['铝框']
        glass.box(0,-depth+.016,a,width+.021,.081,.063,rim)
        for j in (1,2):
            glass.box((j-1.5)*width/3,-depth+.009,(a+b)/2,.012,.023,b-a,p['铝框'])
    glass.box(-2.496,-2.43,22.595,1.019,.888,4.05,p['橘砖'])
    glass.box(-2.504,-2.526,26.416,.283,.29,3.6,p['铝框'])
    if i%2==0:
        glass.box(1.556,-depth+.069,24.33,.569,.143,7.53,p['铝框'])
    num=str(i+1)
    st.add('玻璃留言板','留言板和包柱'+num,transform(g,frame))
    st.add('可隐藏笔触','板面抽象笔触'+num,transform(ink,frame))
    st.add('塔顶','白梁与立柱'+num,transform(h,frame))
    if lamps.verts:
        st.add('塔顶','球形壁灯'+num,transform(lamps,frame))
    st.add('独立场景参照','幕墙参照'+num,transform(glass,frame),local=True)

def inner(st,p):
    g,h,ink=Shape(),Shape(),Shape()
    rng=Random(209118)
    for i in range(4):
        side(st,p,rng,i)
    # Recessed glass beneath the intact folded cap, not a hole through its exterior.
    for sign in (-1,1):
        g.box(1.991*sign,0,28.058,1.389,5.52,.25,p['窗边白'])
        g.box(0,sign*2.047,28.058,2.626,1.43,.25,p['窗边白'])
        g.box(sign*1.296,0,28.074,.052,2.717,.139,p['铝框'])
        g.box(0,sign*1.328,28.074,2.593,.064,.139,p['铝框'])
    g.box(0,0,28.108,2.554,2.65,.024,p['顶玻'])
    for a in (-.424,.424):
        g.box(a,0,28.096,.033,2.656,.041,p['铝框'])
    g.box(0,0,28.083,2.654,.033,.042,p['铝框'])
    st.add('塔顶','内凹顶窗与十字格',g)
    traces(ink,p,rng,(0,-1.003,TOP+.00089),(1,0,0),(0,1,0),4.057,2.775,426)
    traces(ink,p,rng,(1.569,.991,TOP+.00089),(1,0,0),(0,1,0),.82,2.803,117)
    st.add('可隐藏笔触','地砖抽象笔触',ink)
    # Lower landing. Level, then rising, then level again.
    g=Shape()
    x0=-1.902
    for i in range(4):
        z0=BASE+.86+.736*i
        g.box(x0,1.526,z0+.336,.032,2.612,.665,p['水色' if not i%2 else '青瓷'])
        for y in (.256,1.532,2.784):
            for z in (z0+.036,z0+.624):
                g.rod((x0+.015,y,z),(x0+.023,y,z),.012,p['铝框'],8)
        g.box(x0+.017,1.528,z0+.337,.008,.013,.665,p['铝框'])
    for i in range(5):
        x=-A+i*RUN*2
        z=MID+1.108+i*UP*2
        beam(g,(x,2.941,z),(x+RUN*2-.007,2.941,z+UP*2),.027,.609,
             p['青瓷' if i%2 else '水色'],across=(0,1,0))
    for x,y,z in ((1.915,.973,19.113),(-1.86,2.833,20.129)):
        side_x=1 if x>0 else -1
        g.rod((x+side_x*.049,y,z-.178),(x-side_x*.073,y,z-.178),.043,p['黑钢'])
        g.rod((x-side_x*.068,y,z-.178),(x-side_x*.154,y,z),.025,p['黑钢'])
        ball(g,x-side_x*.194,y,z,.136,.136,.136,p['灯球'],16,9)
    st.add('试配钢梯','梯间玻璃带与壁灯',g,note=EST)

def reference(st,p):
    # Local equivalent of the existing top approach. No clone of the full school.
    g=Shape()
    for sign in (-1,1):
        g.box(2.051*sign,-1.026,17.108,.116,4.631,6.702,p['橘砖'])
    g.box(0,-3.081,16.449,3.98,.062,4.113,p['雾玻'])
    for x in (-1.967,0,1.967):
        g.box(x,-3.087,16.456,.043,.077,4.124,p['铝框'])
    for z in (14.54,16.68,18.468):
        g.box(0,-3.063,z,3.98,.091,.08,p['铝框'])
    for i in range(12):
        g.box(1.646-.302*i,-.654,OLD-.088-i/6,.302,1.655,.176,p['灰阶'])
        g.box(1.793-.302*i,-.654,OLD-.008-i/6,.015,1.668,.016,p['黑边'])
    cuboid(g,1.794,-1.493,OLD-.22,1.992,.333,OLD,p['灰阶'])
    cuboid(g,-1.944,.17,OLD-.228,1.797,.333,OLD-.0001,p['灰阶'])
    rail(g,(-1.799,-1.507,OLD-2.),(1.807,-1.507,OLD),p,.15,1.046,True)
    rail(g,(-1.799,.212,OLD-2.),(.904,.212,OLD-.5),p,.15,1.046,True)
    st.add('独立场景参照','五层末跑参照',g,local=True,note='原四至五层末跑的简化对位参照，整校仍用原梯段。')

def apply(full):
    st=Study('43  二中之巅 · 钢梯与留言窗',KEY,M,full,NOTE)
    st.s['试配']=EST
    st.s['说明']='1 顶窗，11 玻璃转角，21 网口，31 俯看梯段，41 五楼，51 半层，61 地面，71 回望'
    p=palette()
    old=connect(st,p) if full else []
    for make in (landing,stairs,net,inner,reference):
        make(st,p)
    for (label,f,a,b,lens),k in zip(VIEWS,MASTERS,strict=True):
        st.view(label,f,a,b,lens,k)
    report=st.record()
    report.update(replaced=old,checks=verify(full))
    return report

def path(dx=0.):
    # Walk from the old granite stair, around each end post and back to the windows.
    for k in range(7):
        yield 1.646-(6-k)*.3015,-.631+dx,OLD-(6-k)/6
    for k in range(11):
        yield 1.737+.941*dx,-.60+k*.086,OLD
    for k in range(8):
        yield 1.572+dx,.405+k*.083,BASE
    for k in range(10):
        yield A-(k+.5)*RUN,FIRST+dx,BASE+(k+1)*UP
    for k in range(12):
        yield -1.491+dx,.93+k*.103,MID
    for k in range(10):
        yield -A+(k+.5)*RUN,SECOND+dx,MID+(k+1)*UP
    for k in range(35):
        yield 1.507+dx,2.05-k*.106,TOP
    for k in range(29):
        yield 1.513-.104*k,-1.617+dx,TOP

def verify(full):
    previous=bpy.context.scene
    try:
        room=activate('43')
        check_views(room,KEY,[r[1] for r in VIEWS])
        sc=activate('31') if full else room
        if full:
            check_views(sc,KEY,MASTERS)
            for n in (BRICK,CORE,JUNCTION,GLASS,SKY,STAIR,BLIND,APRON):
                require(n in scene('01').objects and n not in sc.objects,'Tower remnant '+n)
            require(all((o.name in sc.objects)==('参照' not in o.name) for o in room.objects),'Tower membership')
        local=nearby(sc,M,(-1.96,-2.27,15.2),(1.96,2.57,22.745))
        bvh=tree(local,M)
        mins=3.
        count=0
        for off in (-.231,-.138,0.,.138,.231):
            prev=None
            for x,y,z in path(off):
                ground=bvh.ray_cast(Vector((x,y,z+.029)),Vector((0,0,-1)),.071)[0]
                require(ground and abs(ground.z-z)<.015, f'Tower step {x} {y} {z} {ground}')
                ceiling=bvh.ray_cast(Vector((x,y,z+.026)),Vector((0,0,1)),3.)[0]
                if ceiling:
                    mins=min(mins,ceiling.z-z)
                    require(ceiling.z-z>=2.01,f'Tower clearance {x} {y} {z} {ceiling.z-z}')
                eye=Vector((x,y,z+1.604))
                if prev:
                    v=eye-prev
                    require(not bvh.ray_cast(prev,v.normalized(),v.length)[0],f'Tower path {x} {y} {z}')
                count+=1
                prev=eye
        return dict(probes=count,upper_flights=2,estimated_rises_per_flight=N,
                    min_overhead_m=round(mins,3),top_m=TOP,panels=12,globe_lamps=5)
    finally:
        bpy.context.window.scene=previous
