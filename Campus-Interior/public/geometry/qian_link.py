# SPDX-License-Identifier: GPL-3.0-or-later
"""Ground-floor loggia between Xiwen and Qianning, facing in both directions."""
from math import pi,tau,cos,sin
from random import Random
from mathutils import Vector
from kit import Shape,bpy,scene,activate
from survey_parts import (Study,colour,grain,place,require,beam,ball,cuboid,section,tree,
                          nearby,check_views)

KEY='J6·连廊·'
FRAME=place(-19.92155,133.82277,1.55155)
NOTE=('希文楼到钱宁楼首层，两张相反方向的现场标注。沿用原柱网和梁底标高。'
      '柱脚、遮阳篷及饮水机按比例估。南北门洞与旧窗带有重叠，仅在局部试排。')
LINK='希文楼至钱宁楼 · 高架连廊'
BAYS=(-7.17812,0.,9.13945)
HALF=3.66678
CAP=2.73762
VIEWS=(
    ('一层朝南',1,(-1.794,5.881,1.427),(2.623,-6.92,1.102),29.7),
    ('一层朝北',11,(.211,3.664,1.39),(-.606,9.28,1.072),24.2),
    ('篷沿和白柱',21,(5.789,-5.741,1.478),(2.299,.275,1.71),26.),
    ('西侧饮水台',31,(-.471,-5.247,1.182),(-2.505,-3.839,1.003),29.),
    ('北廊门内',41,(-.587,10.829,1.625),(-.691,5.452,1.238),22.),
    ('南端回望',51,(.644,-6.299,1.317),(-.182,3.745,1.416),23.8),
    ('灯座和下水管',61,(-.336,1.724,1.37),(-3.353,-.122,1.826),24.))
MASTERS=(681,691,701,711,None,721,731)

def palette():
    args={
        '石灰':((.761,.737,.669),.785),'梁白':((.829,.802,.727),.88),
        '花岗岩':((.497,.421,.341),.492),'压边':((.247,.185,.127),.28),
        '砂缝':((.311,.271,.231),.749),'地面':((.476,.423,.346),.45),
        '拉丝钢':((.453,.452,.399),.325,.693),'暗槽':((.034,.034,.029),.431,.149),
        '米色':((.649,.564,.397),.811),'篷面':((.693,.49,.263),.877),
        '篷底':((.592,.377,.214),.758),'导轨':((.157,.136,.102),.381,.521),
        '木门':((.144,.057,.024),.323),'上亮':((.329,.489,.478),.255,.176,.321),
        '透明':((.431,.68,.714),.251,.149,.146),'红漆':((.461,.029,.012),.418),
        '蓝':((.015,.151,.437),.39),'灯':((.981,.92,.756),.467,.0,1.,.22),
        '盆':((.442,.404,.334),.398),'陶土':((.073,.039,.022),.865),
        '叶1':((.039,.102,.019),.741),'叶2':((.067,.183,.023),.659),
        '叶3':((.117,.209,.037),.693),'褐枝':((.129,.082,.036),.861)}
    p={k:colour(KEY+k,*v)for k,v in args.items()}
    for i,v in enumerate((.777,.864,.915,1.,1.06,1.162)):
        p[i]=colour(KEY+'红砖'+str(i),(.436*v,.152*v,.078*v),.826)
        grain(p[i],58,.00091,.16)
    for k in ('花岗岩','压边','地面','石灰','拉丝钢','篷面','篷底','木门'):
        grain(p[k],107 if k!='木门' else 18,.00056,
              .383 if k in ('花岗岩','压边') else .104,
              (1.,1.,.054 if k in ('木门','拉丝钢') else 1.))
    return p

def core(st,p):
    g=Shape()
    cuboid(g,-4.582,-7.701,CAP,4.356,10.046,CAP+.356,p['梁白'])
    cuboid(g,-5.935,-10.852,-.193,5.828,12.782,0.,p['地面'])
    for x in (-HALF,HALF):
        for y in BAYS:
            g.box(x,y,CAP/2,.91837,.84836,CAP,p['石灰'])
    st.add('剖面参照','原柱网与板底截段',g,local=True)
    g=Shape()
    for s in (-1,1):
        x=s*HALF
        for y in BAYS:
            # The historic northwest pier touches an old projecting lab
            # window on its rear face. Stop the stone return at the jamb.
            north=(x<0 and y==BAYS[2])
            y=y-.13 if north else y
            reduce=.26 if north else 0.
            g.box(x,y,.431,.956,.882-reduce,.862,p['砂缝'])
            for j in range(2):
                g.box(x,y,.213+j*.426,.967,.894-reduce,.423,p['花岗岩'])
            for z,w,h in ((.036,.991,.072),(.843,1.012,.043),(.885,1.057,.049)):
                g.box(x,y,z,w,w-.073-reduce,h,p['压边'])
            for side in (-1,1):
                if side<0 or not north:
                    g.box(x,y+side*(.427-reduce/2),1.812,.931,.019,1.809,p['石灰'])
                g.box(x+side*.462,y,1.812,.012,.844-reduce,1.81,p['石灰'])
            g.box(x,y,2.689,1.01,.919-reduce,.089,p['梁白'])
    st.add('架空层','六组包石柱脚与白柱',g)
    g=Shape()
    for x in (-HALF,HALF):
        g.box(x,.986,CAP-.123,.387,17.633,.261,p['梁白'])
    for y in BAYS:
        g.box(0,y,CAP-.081,7.016,.312,.18,p['梁白'])
    for y in (-4.089,-1.619,2.416,5.024,7.416):
        x=-.429
        g.rod((x,y,CAP-.044),(x,y,CAP),.13,p['压边'],22,.144)
        g.rod((x,y,CAP-.066),(x,y,CAP-.041),.156,p['拉丝钢'],28,.14)
        ball(g,x,y,CAP-.063,.144,.144,.069,p['灯'],22,10)
    for y in (0.,BAYS[2]-.603):
        x=-HALF+.53
        g.rod((x,y+.31,.17),(x,y+.31,CAP-.206),.045,p['石灰'],14)
        for z in (.32,.799,1.72,2.356):
            g.rod((x,y+.31,z),(x,y+.31,z+.054),.054,p['梁白'],16)
            g.box(x-.045,y+.31,z+.026,.128,.028,.019,p['导轨'])
        g.rod((x,y+.31,.17),(x+.093,y+.31,.086),.045,p['石灰'],14)
        g.rod((x+.093,y+.31,.086),(x+.133,y+.31,.036),.046,p['石灰'],14)
        g.box(x+.136,y+.31,.009,.193,.162,.018,p['暗槽'])
        for k in range(-3,4):
            g.box(x+.135+k*.024,y+.31,.02,.006,.161,.005,p['拉丝钢'])
    st.add('架空层','梁下五盏吸顶灯和落水',g)

def shades(st,p):
    # Warm tan fabric and a continuous scalloped edge outside the east beam.
    # The next bay overlaps a rising stone stair. Keep its overhead clear.
    u,v=BAYS[:2]
    a,b=u+.467,v-.467
    g=Shape()
    def h(x):return 2.547-(x-3.74)*.171
    x,X=3.733,5.518
    g.rod((x,a,2.518),(x,b,2.518),.068,p['导轨'],16)
    for k in range(4):
        t=a+(b-a)*(k+.5)/4
        beam(g,(x,t,h(x)),(X,t,h(X)),(b-a)/4-.003,.021,p['篷面'],(0,1,0))
    for k in range(5):
        t=a+(b-a)*k/4
        beam(g,(x,t,h(x)-.026),(X,t,h(X)-.026),.028,.038,p['导轨'],(0,1,0))
        beam(g,(x,t,2.262),(x+.794,t,h(x+.794)-.043),.023,.026,p['米色'])
    g.rod((X,a,h(X)-.022),(X,b,h(X)-.022),.031,p['导轨'],12)
    scallops=round((b-a)/.237)
    w=(b-a)/scallops
    for j in range(scallops):
        y=a+j*w
        shape=[(y,h(X)),(y,h(X)-.079)]+[
            (y+w*q/10,h(X)-.078-.049*sin(pi*q/10))for q in range(1,11)]+[(y+w,h(X))]
        g.shell([(X+.014,v,z)for v,z in shape],[(X+.029,v,z)for v,z in shape],p['篷底'])
    st.add('遮阳','东侧波边布篷',g,note='照片朝南时在左。伸出量和纵向覆盖范围待核。')

def fittings(st,p):
    # The service recess and the stainless unit are on the west in the south view.
    g=Shape()
    x=-2.749
    y=-3.457
    cuboid(g,-3.712,y-1.843,0.,-3.54,y+1.776,CAP,p['石灰'])
    for off in (-1.748,1.69):
        g.box(-3.417,y+off,1.346,.372,.131,2.692,p['石灰'])
        g.box(-3.409,y+off,.351,.405,.145,.703,p['花岗岩'])
    g.box(-3.532,y,1.001,.042,3.294,1.98,p['梁白'])
    g.box(-3.45,y,2.561,.289,3.311,.294,p['梁白'])
    st.add('供水','西边浅凹位',g)
    g=Shape()
    for dy in (-.528,.528):
        for dx in (-.247,-.638):
            g.box(x+dx,y+dy,.062,.052,.052,.124,p['暗槽'])
        g.box(x-.426,y+dy,1.119,.557,.033,.67,p['拉丝钢'])
    g.box(x-.439,y,.469,.552,1.159,.762,p['拉丝钢'])
    g.box(x-.153,y,.479,.024,1.112,.702,p['拉丝钢'])
    for j in range(8):
        g.box(x-.139,y+.277,.291+j*.022,.008,.357,.008,p['暗槽'])
    g.box(x-.698,y,1.181,.045,1.121,.754,p['拉丝钢'])
    g.box(x-.477,y,1.539,.515,1.154,.26,p['拉丝钢'])
    g.box(x-.211,y,1.537,.021,1.095,.18,p['暗槽'])
    g.box(x-.352,y,.844,.432,1.037,.022,p['暗槽'])
    for j in range(23):
        g.box(x-.344,y+(j-11)*.044,.864,.398,.009,.012,p['拉丝钢'])
    for dy,col in ((-.302,'红漆'),(0.,'红漆'),(.302,'蓝')):
        g.rod((x-.326,y+dy,1.443),(x-.326,y+dy,1.303),.021,p['拉丝钢'],14)
        g.rod((x-.216,y+dy,1.542),(x-.174,y+dy,1.542),.026,p[col],16)
        g.rod((x-.173,y+dy,1.544),(x-.161,y+dy,1.544),.014,p['灯'],14)
    g.rod((x-.602,y+.604,.61),(x-.602,y+.604,.173),.021,p['拉丝钢'],10)
    g.rod((x-.602,y+.604,.173),(x-.789,y+.604,.173),.021,p['拉丝钢'],10)
    st.add('供水','饮水台和沥水槽',g,note='柜体、出水口和接水格栅为近似造型。')
    rng=Random(1366)
    g=Shape()
    x,y=2.896,-.936
    g.rod((x,y,.007),(x,y,.336),.156,p['盆'],22,.289)
    g.rod((x,y,.334),(x,y,.416),.289,p['盆'],22,.321)
    g.rod((x,y,.392),(x,y,.418),.291,p['陶土'],20)
    for j in range(104):
        q=2.4*j
        a=Vector((x,y,.413))
        d=.422*(j/104)**.5
        h=.062+.391*(1.-j/104)**.5
        b=Vector((x+d*cos(q),y+d*sin(q),.417+h))
        g.rod(a,b,.0059,p['褐枝'],5,.002)
        for _ in range(11):
            base=a.lerp(b,rng.uniform(.704,1.083))
            ang=rng.uniform(0,tau)
            v=Vector((cos(ang),sin(ang),rng.uniform(-.808,.822)))
            w=Vector((-v.y,v.x,.037))*.03
            tip=base+v*rng.uniform(.084,.139)
            mid=base.lerp(tip,.543)+Vector((0,0,.019))
            g.solid([base,mid-w,tip,mid+w,mid+Vector((0,0,.011))],
                    [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],p['叶'+str(rng.randrange(1,4))])
    st.add('架空层','东侧柱边绿植',g)

def entries(st,p):
    # Study only. Neither older classroom windows nor the lab facade is removed.
    rng=Random(1367)
    for s,c,span in ((-1,.321,1.899),(1,-.658,2.039)):
        y=BAYS[2] if s==1 else BAYS[0]
        g=Shape()
        a,b=c-span/2,c+span/2
        for lo,hi,h in ((-3.19,a,0.),(b,3.19,0.),(a,b,2.197 if s<0 else 2.634)):
            g.box((lo+hi)/2,y,(CAP+h)*.5,hi-lo,.311,CAP-h,p['砂缝'])
            for j in range(round(h/.0732),37):
                x=lo
                while x<hi-.002:
                    X=min(hi,x+(.123 if j%2 and x==lo else .246))
                    if X-x>.006:
                        g.box((x+X)/2,y-s*.159,(j+.5)*.0732,
                              X-x-.004,.026,.069,p[rng.randrange(6)])
                    x=X
            if not h:
                g.box((lo+hi)/2,y,.067,hi-lo,.369,.134,p['压边'])
        for x in (a,b):
            g.box(x,y+s*1.812,1.335,.137,3.398,2.68,p['石灰'])
            g.box(x,y+s*1.812,.079,.168,3.398,.158,p['压边'])
        g.box(c,y+s*1.812,2.583,span,3.392,.167,p['梁白'])
        g.box(c,y+s*3.515,1.272,span,.12,2.544,p['石灰'])
        g.box(c,y+s*3.449,1.124,span-.344,.029,2.247,p['木门'])
        g.box(c,y+s*3.427,1.348,span-.473,.026,1.518,p['上亮'])
        if s>0:
            for j in range(3):
                g.box(a+.081,y+.727+.911*j,1.524,.037,.633,.716,p['压边'])
                g.box(a+.109,y+.727+.911*j,1.524,.022,.572,.65,p['米色'])
        else:
            g.box(b+.463,y+.192,1.64,.386,.086,.552,p['米色'])
            g.rod((b+.463,y+.189,1.905),(b+.463,y+.189,2.461),.019,p['梁白'],8)
            g.rod((b+.463,y+.189,2.461),(c,y+.189,2.461),.019,p['梁白'],8)
        st.add('廊口推演',('北'if s>0 else'南')+'端砖墙及短廊',g,local=True,
               note='门宽和内侧短廊的进深仅作示意，未替换全校窗带。')
    y=BAYS[2]
    c=-.658
    g=Shape()
    for x in (c-.971,c+.971):
        g.box(x,y,1.319,.106,.209,2.637,p['木门'])
    for z in (2.124,2.603):
        g.box(c,y,z,1.942,.153,.074,p['木门'])
    g.box(c,y,2.357,1.889,.021,.408,p['上亮'])
    for a,b in (((0,.087),(.087,0)),((.087,0),(0,-.087)),
                ((0,-.087),(-.087,0)),((-.087,0),(0,.087))):
        beam(g,(c+a[0],y-.043,2.324+a[1]),(c+b[0],y-.043,2.324+b[1]),.021,.012,p['红漆'])
    g.box(c,y,.013,1.878,.214,.026,p['暗槽'])
    st.add('廊口推演','北门上亮与门槛',g,local=True)
    for side in (-1,1):
        g=Shape()
        x=c+.898*side
        for v in (.051,.875):
            g.box(x,y+v,1.052,.063,.085,2.053,p['木门'])
        for z in (.119,2.034):
            g.box(x,y+.459,z,.067,.754,.111,p['木门'])
        g.box(x,y+.46,1.072,.012,.769,1.838,p['透明'])
        g.rod((x-side*.086,y+.821,.815),(x-side*.086,y+.821,1.258),.016,p['拉丝钢'],14)
        for z in (.839,1.244):
            g.rod((x,y+.821,z),(x-side*.09,y+.821,z),.013,p['拉丝钢'],10)
        st.add('廊口推演','北门'+('左'if side<0 else'右')+'扇',g,(x,y+.013,0.),local=True)

def path(extensions):
    y0,y1=(-9.86,11.829) if extensions else (-7.527,8.905)
    for j in range(202):
        y=y0+j*(y1-y0)/201
        c=.321 if y<-2 else (-.658 if y>3.131 else .321-.979*(y+2.)/5.131)
        yield c,y

def apply(full):
    st=Study('48  希文楼至钱宁楼 · 首层连廊',KEY,FRAME,full,NOTE)
    p=palette()
    core(st,p)
    shades(st,p)
    fittings(st,p)
    entries(st,p)
    for (label,f,eye,target,lens),mf in zip(VIEWS,MASTERS):
        st.view(label,f,eye,target,lens,mf)
    info=st.record()
    info['checks']=verify(full)
    return info

def travel(sc,extended):
    bvh=tree(nearby(sc,FRAME,(-4.35,-10.88,-.128),(5.69,12.819,2.961)),FRAME)
    cap=9.
    n=0
    for x,y in path(extended):
        for i in range(-4,5):
            a=(x+i*.139,y,.042)
            ground=bvh.ray_cast(a,(0,0,-1),.052)[0]
            require(ground is not None and -.002<ground.z<.031,'Loggia floor '+str(a))
            hit=bvh.ray_cast(a,(0,0,1),4.2)[0]
            if hit:
                cap=min(cap,hit.z-ground.z)
                require(cap>2.048,'Loggia headroom '+str(a)+' '+str(hit))
            n+=1
    return dict(probes=n,min_headroom_m=round(cap,3))

def verify(full):
    before=bpy.context.scene
    try:
        room=activate('48')
        check_views(room,KEY,[f[1] for f in VIEWS])
        info=dict(local=travel(room,True))
        if full:
            sc=activate('31')
            check_views(sc,KEY,[m for m in MASTERS if m is not None])
            require(LINK in sc.objects,'Existing structure missing')
            for name in ('铝合金窗组.347','铝合金窗组.444'):
                require(name in sc.objects,'Missing old window '+name)
            for name in ('北门上亮与门槛','北端砖墙及短廊','南端砖墙及短廊','原柱网与板底截段'):
                require(KEY+name not in sc.objects,'Unlocated door '+name)
            old=tree([sc.objects[LINK]],FRAME)
            for x in (-HALF,HALF):
                for y in BAYS:
                    hit=old.ray_cast((x-1.,y,1.06),(1,0,0),.977)[0]
                    require(hit and abs(hit.x-x+.459185)<.003,'Pier changed '+str((x,y)))
            pier=tree([sc.objects[KEY+'六组包石柱脚与白柱']],FRAME)
            win=tree([sc.objects['铝合金窗组.442']],FRAME)
            require(not pier.overlap(win),'Northwest trim in old glass')
            east=tree([sc.objects[KEY+'东侧波边布篷']],FRAME)
            for i in range(66):
                y=.417+i*.13
                require(not east.ray_cast((5.223,y,.03),(0,0,1),4.)[0],'Awning above stair')
            info['stair_probes']=66
            info['campus']=travel(sc,False)
        return info
    finally:
        bpy.context.window.scene=before
