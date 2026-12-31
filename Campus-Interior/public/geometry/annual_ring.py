# SPDX-License-Identifier: GPL-3.0-or-later
"""Scale study of the annual ring sculpture and the portico behind it."""
from math import sin, cos, pi, tau, radians
from random import Random
from mathutils import Vector, Matrix
from kit import activate, bpy, Shape
from dafu import relief
from survey_parts import Study, place, require, grain, colour, check_views, tree
KEY='J5·年轮·'
NOTE='两张正面和一张近景。可辨块面、圆纹、题名、两组年份。石座尺寸、门廊跨度与两者间距待量。'
H=1.152
W=.537
R=.653

def palette():
    p={}
    def add(name,base,rough=.65,metal=0.,alpha=1.):
        p[name]=colour(KEY+name,base,rough,metal,alpha)
    add('青铜',(.068,.079,.074),.47,.63)
    add('磨亮',(.134,.141,.119),.425,.61)
    add('深缝',(.022,.025,.021),.58,.26)
    add('弧托',(.062,.068,.055),.52,.53)
    add('碑面',(.531,.458,.362),.75)
    add('边脚',(.408,.347,.272),.81)
    add('刻痕',(.064,.084,.069),.73)
    add('沥青',(.114,.116,.119),.82)
    add('立板',(.324,.265,.209),.74)
    add('踏步',(.576,.511,.428),.62)
    add('棕框',(.142,.047,.025),.48,.27)
    add('红砖',(.373,.136,.069),.74)
    add('砖浅',(.417,.176,.101),.69)
    add('砖暗',(.309,.099,.052),.74)
    add('灰缝',(.354,.252,.187),.81)
    add('门玻',(.137,.251,.234),.21,.344,.52)
    add('反光',(.554,.644,.59),.27,.44)
    add('深绿',(.029,.088,.057),.58)
    add('叶黄',(.109,.178,.063),.56)
    add('陶盆',(.243,.083,.047),.48)
    add('绿带',(.016,.145,.116),.42)
    add('暖灰',(.269,.227,.184),.806)
    for k in ('青铜','磨亮','弧托'):
        grain(p[k],48.,.0011,.266)
    for k in ('碑面','边脚','沥青','踏步'):
        grain(p[k],109.,.00123,.36)
    return p

def sweep(g,r,R,a,b,y,Y,mat,n=48,variation=0.,phase=0.):
    # Curving bands in the x,z plane. Slice each annulus into quads so
    # even narrow incised rings read continuously at glancing angles.
    vs=[]
    for i in range(n+1):
        t=a+(b-a)*i/n
        w=variation*(sin(5*t+phase)+.6*sin(8*t+2*phase)+.42*sin(12*t-phase))
        for v in (Y,y):
            for q in (r,R):
                vs.append(((q+w)*cos(t),v,H+(q+w)*sin(t)))
    fs=[]
    for k in range(0,4*n,4):
        fs.extend([(k,k+4,k+5,k+1),(k+2,k+3,k+7,k+6),
                   (k,k+2,k+6,k+4),(k+1,k+5,k+7,k+3)])
    k=4*n
    fs.extend(((0,1,3,2),(k,k+2,k+3,k+1)))
    g.solid(vs,fs,mat)

def disk(st,p):
    rng=Random(85)
    pedestal,core,cradle,rings,letters=[Shape() for _ in range(5)]
    # Smooth title plane and chipped edges, with fully volumetric stone behind.
    shape=[(-.454,-.363),(.424,-.363),(.475,-.331),(.508,.011),(.474,.339),
           (.426,.363),(-.407,.363),(-.483,.308),(-.498,.085),(-.488,-.293)]
    def loop(k,z):
        return [(k*x+(rng.random()-.5)*.009,k*y if i<2 else k*y+(rng.random()-.5)*.019,z)
                for i,(x,y) in enumerate(shape)]
    a,b,c,e=loop(.916,-.015),loop(1.,.043),loop(1.,.501),loop(.949,.534)
    for A,B,k in ((a,b,'边脚'),(b,c,'碑面'),(c,e,'边脚')):
        pedestal.shell(A,B,p[k])
    relief(letters,'蕙兰',(-.202,-.364,.341),(1,0,0),.078,p['刻痕'],1.25,False,.002)
    relief(letters,'年轮',(.092,-.364,.341),(1,0,0),.078,p['刻痕'],1.25,False,.002)
    letters.rod((-.002,-.364,.346),(-.002,-.367,.346),.006,p['刻痕'],14)
    for x in (-.215,.215):
        cradle.box(x,0,.56,.128,.23,.073,p['深缝'])
    core.rod((0,.093,H),(0,-.094,H),W,p['青铜'],144)
    sweep(core,W-.005,W+.004,0,tau,-.089,.08,p['磨亮'],144)
    # Set the upper two sectors proud of the ring and lift a lower wedge.
    for i,(a,b,depth) in enumerate(((.09,.947,.132),(2.394,3.137,.142),
                                    (3.153,5.119,.123),(5.131,6.359,.107))):
        sweep(core,.122 if i<2 else .035,W,a,b,-depth,-.093,p['青铜'],48)
        for j in range(7 if i<2 else 9):
            r=.482-j*.052
            if r<.13 and i<2:
                continue
            sweep(rings,r-.0045,r+.001,a+.003,b-.003,-depth-.0023,-depth+.001,
                  p['磨亮'if j%3 else '深缝'],36,.004,j*.4)
    for j in range(8):
        r=.110+j*.051
        sweep(rings,r,r+.004,0,tau,-.096,-.0936,p['磨亮'],132,.004,j*.4)
    for i,(a,b) in enumerate(((.93,2.21),(pi,4.425),(5.011,tau))):
        sweep(cradle,.493,R,a,b,-.058,.142,p['弧托'],48)
        sweep(cradle,R-.007,R+.002,a,b,-.05,.135,p['磨亮'],48)
        for j in range(4):
            q=.559+j*.023
            sweep(cradle,q-.003,q+.001,a+.034,b-.034,-.061,-.057,p['磨亮'],36,.005,j*.57)
    # Two clearly readable dates. Leave smaller and obstructed lettering off.
    relief(letters,'2005',(-.103,-.124,H-.397),(1,0,0),.098,p['磨亮'],.68,False,.005)
    date=Shape()
    relief(date,'1985',(-.095,0,0),(1,0,0),.083,p['磨亮'],.704,False,.004)
    m=place(.341,-.132,H+.214)@Matrix.Rotation(1.073,4,'Y')
    letters.solid([tuple(m@Vector(v))for v in date.verts],date.faces,p['磨亮'])
    for g,k in zip((pedestal,cradle,core,rings,letters),('凿边浅石座','三段弧托','切面铜盘','同心刻纹','题名与年款')):
        st.add('年轮',k,g,(0,0,H))

APRON=6.88
DECK=.798
DOOR=10.61
STEPS=6
NOTE2='旧照可见三跨、红框门、白蓝售货柜和两盆苏铁。位置、台阶高度及纵深按对照试配，未推定建筑内部。'

def porch(st,p):
    # Context only, based on the two older views with dark asphalt in front.
    floor,front,brick,frames,pane=[Shape()for _ in range(5)]
    floor.box(0.,2.32,-.075,12.31,18.74,.15,p['沥青'])
    for k in range(STEPS):
        z=DECK*(k+1)/STEPS
        y=APRON+.304*k
        floor.box(0,y+.152,z/2,11.046,.304,z,p['立板'])
        floor.box(0,y+.146,z-.017,11.051,.319,.034,p['踏步'])
    y0=APRON+.304*STEPS
    floor.box(0,(y0+DOOR+1)/2,(DECK-.028)/2,11.05,DOOR+1-y0,DECK-.028,p['立板'])
    floor.box(0,(y0+DOOR+1)/2,DECK-.014,11.05,DOOR+1-y0,.028,p['踏步'])
    for x in (-4.,-2.,0.,2.,4.):
        floor.box(x,(y0+DOOR)/2,DECK+.00022,.006,DOOR-y0,.0011,p['立板'])
    for sign in (-1,1):
        x=sign*5.573
        front.box(x,7.471,.796,.258,7.54,1.592,p['立板'])
        front.box(x,7.471,1.606,.318,7.54,.097,p['踏步'])
    front.box(0,9.869,4.73,11.61,2.67,.27,p['踏步'])
    front.box(0,10.86,4.285,11.52,.516,.864,p['红砖'])
    rng=Random(1985)
    def face(x,w,y,z,h):
        row=0
        while z<h:
            base=x-w/2
            v=base
            while v<x+w/2-.01:
                a=min(x+w/2-v,.128 if row%2 and v==base else .255)
                mat=rng.choice(('红砖','红砖','红砖','砖浅','砖暗'))
                brick.box(v+a/2,y-.012,z+.035,a-.006,.036,.067,p[mat])
                v+=a
            z+=.073
            row+=1
    for x,w in ((-5.56,.46),(-1.752,.512),(1.752,.581),(5.56,.46)):
        front.box(x,9.647,2.88,w,1.824,2.69,p['灰缝'])
        front.box(x,9.647,4.418,w,1.824,.49,p['灰缝'])
        front.box(x,9.611,.814,w+.091,2.073,1.628,p['立板'])
        front.box(x,9.587,1.635,w+.144,2.123,.067,p['踏步'])
        face(x,w,8.732,1.664,4.593)
        if x==1.752:
            front.box(x,8.685,3.149,.125,.049,2.94,p['砖暗'])
    face(0,11.55,10.605,3.868,4.6)
    front.box(0,8.67,5.134,11.60,.284,1.078,p['灰缝'])
    face(0,11.59,8.531,4.607,5.67)
    for x in (-3.599,0.,3.599):
        for z,h in ((DECK+.027,.055),(3.057,.081),(3.878,.062)):
            frames.box(x,DOOR,z,3.52,.106,h,p['棕框'])
        for dx in (-1.731,-.873,0,.873,1.731):
            frames.box(x+dx,DOOR,3.46,.049,.086,.811,p['棕框'])
        pane.box(x,DOOR+.015,3.465,3.446,.023,.762,p['门玻'])
        for k in range(4):
            u=x+(k-1.5)*.861
            if x==0 and k in (1,2):
                u+=(-.715 if k==1 else .715)
                y=DOOR-.104
            else:
                y=DOOR
            for s in (-1,1):
                frames.box(u+s*.416,y,1.939,.034,.078,2.199,p['棕框'])
            pane.box(u,y+.008,1.939,.816,.017,2.19,p['门玻'])
            frames.box(u,y-.005,1.819,.834,.032,.104,p['绿带'])
            for j in range(8):
                frames.box(u-.331+j*.093,y-.023,1.82,.029,.008,.011,p['反光'])
            if x!=0 and k in (1,2):
                v=u+(.31 if k==1 else -.31)
                frames.rod((v,y-.083,1.644),(v,y-.083,2.033),.017,p['磨亮'])
                for a in (1.674,2.008):
                    frames.rod((v,y-.088,a),(v,y,a),.012,p['磨亮'])
    # Model only the short return visible beyond the open leaves.
    front.box(0,DOOR+1.86,2.642,11.55,.071,3.88,p['暖灰'])
    front.box(0,DOOR+1.412,DECK-.04,10.92,.85,.08,p['踏步'])
    for x in (-1.124,1.124):
        front.box(x,DOOR+.84,2.275,.104,1.71,2.973,p['暖灰'])
    for x in (-.85,-.614,-.378):
        for j in range(3):
            front.box(x,DOOR+1.769,2.217+j*.213,.202,.048,.152,p['棕框'])
            front.box(x,DOOR+1.745,2.217+j*.213,.17,.009,.124,p['立板'])
    floor.box(0,DOOR-.234,DECK+.006,1.56,.427,.012,p['砖暗'])
    for g,k in zip((floor,front,brick,frames,pane),('门前六级与铺地','门廊三跨','砖面与灰缝','红框推拉门','门廊玻璃')):
        st.add('位置待复核的门廊',k,g,local=True,note=NOTE2)

def decor(st,p):
    g=Shape()
    metal=colour(KEY+'柜面',(.789,.821,.824),.38,.22)
    blue=colour(KEY+'柜下蓝板',(.027,.035,.165),.52)
    for j in range(2):
        x=2.907+j*1.155
        y=9.94
        for dx in (-.404,.404):
            for dy in (-.31,.31):
                g.box(x+dx,y+dy,DECK+.079,.066,.081,.147,p['深缝'])
        g.box(x,y,DECK+.992,1.138,.869,1.783,metal)
        g.box(x+.063,y-.44,DECK+1.31,.949,.028,.999,p['深缝'])
        g.box(x+.063,y-.44,DECK+.468,.949,.028,.588,blue)
        g.box(x+.063,y-.467,DECK+.445,.373,.044,.164,metal)
        g.box(x+.063,y-.484,DECK+.445,.334,.021,.128,p['深缝'])
        g.box(x-.476,y-.443,DECK+1.263,.085,.029,.127,blue)
        for row in range(4):
            z=DECK+.888+row*.231
            g.box(x+.063,y-.466,z,.923,.032,.018,metal)
            for i in range(8):
                a=x-.327+i*.111
                tint=(metal,p['绿带'],p['反光'],p['陶盆'])[(i//3+row+j)%4]
                g.rod((a,y-.492,z+.008),(a,y-.492,z+.152),.037,tint,8)
                g.rod((a,y-.492,z+.144),(a,y-.492,z+.175),.016,metal,8)
        g.box(x+.063,y-.535,DECK+1.31,.952,.012,1.006,p['门玻'])
    st.add('可移动陈设','白蓝售货柜',g,local=True,note=NOTE2)
    rng=Random(1985)
    g=Shape()
    for x,y in ((-2.358,9.105),(3.412,9.006)):
        g.rod((x,y,DECK),(x,y,DECK+.332),.159,p['陶盆'],18,.271)
        g.rod((x,y,DECK+.325),(x,y,DECK+.393),.287,p['磨亮'],20)
        g.rod((x,y,DECK+.39),(x,y,DECK+.407),.239,p['深缝'],20)
        g.rod((x,y,DECK+.39),(x,y,DECK+1.355),.103,p['弧托'],12,.087)
        for k in range(17):
            a=k*2.4
            dx=Vector((cos(a),sin(a),0.))
            dy=Vector((-sin(a),cos(a),0.))
            h=Vector((0,0,1))
            def center(t):
                return Vector((x,y,DECK+1.298))+dx*(.905-.02*k)*t+h*(.291*sin(t*pi)+(.043*k-.41)*t)
            green=p['叶黄' if k%4==1 else '深绿']
            for step in range(13):
                t=step/13
                a0=center(t)
                b=center(t+1/13)
                g.rod(a0,b,.007,green,5)
                for s in (-1,1):
                    w=sin(pi*(t+.038))**.62*rng.uniform(.096,.165)
                    tip=b+dy*w*s+dx*.033-h*(.019+.041*t)
                    g.solid([a0,tip,b,tip+h*.013+dx*.02],[(0,1,2),(0,3,1)],green)
    st.add('可移动陈设','两盆苏铁',g,local=True,note=NOTE2)

VIEWS=(
    ('三段弧托',1,(1.017,-3.81,1.334),(.023,0,.937),42.),
    ('石座与年轮',11,(-.293,-2.04,.919),(.008,-.102,.883),32.),
    ('门前合影位',21,(-.731,-6.16,1.58),(.151,7.124,2.231),32.),
    ('回廊和双柱',31,(2.395,1.097,1.479),(.02,9.561,2.48),28.),
    ('铜盘刻纹',41,(.476,-1.43,1.262),(.0,-.125,1.167),42.),
)
def apply(full):
    # Keep this local until the recess and column grid have been confirmed.
    st=Study('44  蕙兰 · 年轮与三跨门廊',KEY,Matrix.Identity(4),False,NOTE)
    st.s['说明']='单独核对入口。未接入校园，背景可分组隐藏。'
    p=palette()
    disk(st,p)
    porch(st,p)
    decor(st,p)
    for title,f,eye,target,lens in VIEWS:
        st.view(title,f,eye,target,lens)
    record=st.record()
    record['checks']=verify(full)
    return record

def verify(full):
    before=bpy.context.scene
    try:
        sc=activate('44')
        check_views(sc,KEY,[v[1]for v in VIEWS])
        items=[o for o in sc.objects if o.type=='MESH']
        require(len(items)==12,'Annual ring assembly')
        require(all(o.name.startswith(KEY) and len(o.users_scene)==1 for o in items),'Shared porch')
        core=[sc.objects[KEY+k] for k in ('凿边浅石座','三段弧托','切面铜盘','同心刻纹','题名与年款')]
        bodies=[tree([o],Matrix.Identity(4))for o in core]
        for i,j in ((0,1),(1,2),(2,3),(2,4)):
            require(bodies[i].overlap(bodies[j]),'Annual ring joint '+str(i))
        stair=tree(items,Matrix.Identity(4))
        hits=0
        for j in range(-3,4):
            for i in range(-1,STEPS+2):
                z=DECK*min(1.,(i+1)/STEPS)
                point=Vector((j*.181,APRON+.304*(i+.5),z+.022))
                hit=stair.ray_cast(point,Vector((0,0,-1)),.04)[0]
                require(hit and abs(hit.z-z)<.003,'Porch tread')
                require(not stair.ray_cast(point,Vector((0,0,1)),2.08)[0],'Porch headroom')
                hits+=1
            require(not stair.ray_cast(Vector((j*.19,9.,DECK+1.61)),Vector((0,1,0)),2.)[0],
                    'Central doorway')
        return dict(meshes=len(items),porch_probes=hits,risers=STEPS,estimated_height_m=H+R)
    finally:
        bpy.context.window.scene=before
