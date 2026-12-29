# SPDX-License-Identifier: GPL-3.0-or-later
"""East lawn landmarks. Keep the two originals in the scale-study scene."""
from math import pi, cos, sin, tau
from random import Random
from mathutils import Matrix, Vector
from kit import Shape, bpy, d, scene, activate
from location_studies import STONE,TEXT
from survey_parts import (Study, place, colour, grain, check_views, require,
                          nearby, tree, transform)

KEY='J5·东园·'
LEVEL=-.0834
ROCK=place(45.3,86.5,LEVEL)
SPRINT=place(51.25,74.65,LEVEL,pi)
SAPLING=place(44.50,101.55,LEVEL)
MARKER=place(45.28,101.39,LEVEL)
POST='J1·东园 | 草坪灯 · 花瓣纹 03'
LAMP=place(45.76,84.84,LEVEL)
NOTE='在已核对的草坪范围试放。朝向依实拍，间距和尺度按路缘、草坪灯及树干估计。'
VIEWS=(
    ('题石与草坪灯',501,(45.81,80.23,1.45),(45.23,86.42,.52),44.),
    ('折面长跑像',511,(48.54,80.06,1.29),(51.44,74.69,1.21),46.),
    ('侧看金属折面',521,(47.85,76.82,1.33),(51.31,74.71,1.23),30.),
    ('弧座与树牌',551,(52.5,101.25,1.45),(40.2,100.55,1.21),41.),
)

def linked(st,src,group,name,basis):
    source=d.objects[src]
    ob=source.copy()
    ob.name=KEY+name
    ob.parent=None
    ob.matrix_parent_inverse=Matrix.Identity(4)
    ob.matrix_world=basis
    ob['HZ2_定位']=NOTE
    st.group(group).objects.link(ob)
    st.objects.append(ob.name)
    return ob

def ring(g,levels,n,m):
    # Level tuple = x,y,z, two radii, meridian phase. Hard facets are intentional.
    vs=[]
    faces=[tuple(reversed(range(n)))]
    for x,y,z,a,b,p in levels:
        j=len(vs)
        for k in range(n):
            t=p+tau*k/n
            vs.append((x+a*cos(t),y+b*sin(t),z))
            if j:
                q=j+(k+1)%n
                faces.extend(((j+k-n,q-n,j+k),(q-n,q,j+k)))
    faces.append(tuple(range(len(vs)-n,len(vs))))
    g.solid(vs,faces,m)

def shard(g,a,b,sizes,m):
    # Segment taper follows the local limb axis. The facets turn at each joint.
    start=Vector(a)
    delta=Vector(b)-start
    rot=delta.to_track_quat('Z','Y').to_matrix()
    tmp=Shape()
    ring(tmp,[(0.,0.,delta.length*t,w,h,angle) for t,w,h,angle in sizes],5,m)
    g.solid([start+(rot@Vector(v)) for v in tmp.verts],tmp.faces,m)

def runner(st):
    base,plate,head,body,arms,legs=[Shape()for _ in range(6)]
    stone=colour(KEY+'灰砂花岗岩',(.434,.392,.345),.76)
    grain(stone,119.,.0014,.62)
    metal=colour(KEY+'暖银折面',(.786,.728,.613),.323,.62)
    foot=colour(KEY+'浅银钢底',(.602,.611,.59),.37,.52)
    # Square, slightly chamfered stone plinth. The engraving is still unclear.
    def chamfer(w,h,b):
        return [(x,y,h) for x,y in ((w-b,-w),(w,-w+b),(w,w-b),(w-b,w),
                         (-w+b,w),(-w,w-b),(-w,-w+b),(-w+b,-w))]
    base.shell(chamfer(.459,-.046,.008),chamfer(.459,.632,.008),stone)
    base.shell(chamfer(.459,.632,.008),chamfer(.451,.64,.009),stone)
    plate.shell(chamfer(.407,.64,.007),chamfer(.339,.713,.008),foot)
    plate.shell(chamfer(.339,.713,.008),chamfer(.339,.725,.008),foot)
    # Observer north, looking south. The head leads the pelvis towards the west.
    ring(head,[(-.017,.011,2.254,.046,.041,.22),(-.063,.012,2.302,.098,.086,.49),
               (-.097,.001,2.421,.124,.11,.04),(-.101,.012,2.495,.102,.086,.32),
               (-.116,.016,2.531,.048,.045,.11)],6,metal)
    ring(body,[(-.14,.012,2.161,.079,.062,.1),(-.127,.008,2.347,.068,.067,.39)],5,metal)
    ring(body,[(-.239,0.,1.597,.114,.155,.11),(-.218,0.,1.779,.105,.119,.25),
               (-.197,0.,1.877,.127,.124,.4),(-.154,0.,2.068,.154,.193,.15),
               (-.128,0.,2.171,.104,.198,.43),(-.132,0.,2.226,.067,.096,.18)],6,metal)
    ring(body,[(-.273,0.,1.47,.14,.147,.08),(-.282,0.,1.581,.177,.165,.48),
               (-.247,0.,1.688,.138,.141,.13)],6,metal)
    for shoulder,elbow,wrist,hand in (
        ((-.17,-.159,2.147),(-.536,-.155,1.978),(-.174,-.193,1.909),(-.08,-.203,1.827)),
        ((-.163,.147,2.122),(-.225,.173,1.783),(.049,.119,1.672),(.156,.106,1.67))):
        shard(arms,shoulder,elbow,[(-.09,.075,.087,.22),(.19,.085,.092,.06),(1.075,.055,.067,.41)],metal)
        shard(arms,elbow,wrist,[(-.085,.059,.069,.68),(.24,.069,.074,.36),(1.04,.037,.037,.19)],metal)
        shard(arms,wrist,hand,[(-.15,.04,.042,.57),(.38,.061,.053,.23),(1.03,.038,.049,.12)],metal)
    # The lifted foot is obscured in profile. Keep the whole leg editable.
    for hip,knee,ankle in (
        ((-.241,-.080,1.579),(.073,-.076,1.265),(.094,-.048,.861)),
        ((-.306,.091,1.571),(-.588,.092,1.263),(-.968,.125,1.398))):
        shard(legs,hip,knee,[(-.077,.107,.103,.02),(.28,.124,.107,.39),(1.072,.081,.071,.53)],metal)
        shard(legs,knee,ankle,[(-.059,.074,.072,.11),(.297,.082,.096,.32),(1.05,.044,.048,.48)],metal)
    ring(legs,[(.216,-.047,.724,.103,.061,.09),(.163,-.047,.781,.139,.062,.61),
               (.083,-.048,.895,.057,.061,.31)],5,metal)
    shard(legs,(-.952,.126,1.42),(-1.051,.092,1.174),
          [(0.,.069,.081,0.),(.286,.061,.086,.3),(1.,.053,.036,0.)],metal)
    for g,l in zip((base,plate,head,body,arms,legs),
                   ('花岗岩基座','斜边底片','折面头像','躯干','摆臂','支撑腿与后摆腿')):
        st.add('跑步雕塑',l,transform(g,SPRINT),tuple(SPRINT.translation),
               note=NOTE+' 后摆腿被遮挡，做轮廓示意。基座字样待核。')

def shrubs(st):
    # Loose arc behind the stone. Small split blades leave the strokes visible.
    g=Shape()
    stem=colour(KEY+'灌丛细枝',(.115,.074,.051),.79)
    greens=[colour(KEY+'小叶'+str(k),v,.68) for k,v in enumerate((
            (.034,.10,.023),(.084,.172,.038),(.122,.232,.045),(.183,.273,.048)))]
    rng=Random(25)
    pick=rng.uniform
    for dx,dy,h in [(-1.54,-.12,.99),(-1.31,.33,1.27),(-.89,.76,1.51),
                    (-.22,.88,1.443),(.49,.95,1.49),(1.18,.79,1.28),(1.582,.457,1.15)]:
        for _ in range(17):
            a=pick(0,tau)
            r=pick(.15,.52)
            u=Vector((cos(a),sin(a),0.))
            root=Vector((dx,dy,-.019))+u*pick(.025,.154)
            top=root+Vector((0,0,h*pick(.77,1.08)))+u*r
            fork=root.lerp(top,.31)-u*.086
            g.rod(root,fork,.013,stem,5,.008)
            g.rod(fork,top,.008,stem,5,.002)
            for j in range(6):
                v=Vector((cos(a+j*2.),sin(a+j*2.),0.))
                origin=fork.lerp(top,j*.166)
                tip=origin+v*pick(.12,.256)+Vector((0.,0.,pick(.07,.157)))
                g.rod(origin,tip,.004,stem,5,.001)
                for k in range(11):
                    base=origin.lerp(tip,k/11)
                    th=a+j*2.+k*2.391
                    l=pick(.078,.155)
                    out=Vector((cos(th),sin(th),pick(-.36,.61)))*l
                    cross=Vector((-sin(th),cos(th),pick(-.58,.58)))*l*.247
                    middle=base+out*.44
                    g.solid([base,middle+cross,base+out,middle-cross,middle+Vector((0,0,.008))],
                            [(0,3,4),(3,2,4),(2,1,4),(1,0,4)],greens[rng.randrange(4)])
    st.add('题石','题石后侧小叶丛',transform(g,ROCK),tuple(ROCK.translation))

def liren(st):
    # The small foreground tree, NOT the taller trunk seen through it.
    g=Shape()
    bark=colour(KEY+'茶褐树皮',(.114,.071,.038),.82)
    white=colour(KEY+'石灰白',(.53,.512,.421),.88)
    leaf=[colour(KEY+'窄叶'+str(i),c,.66) for i,c in enumerate((
        (.026,.092,.029),(.045,.129,.036),(.121,.188,.046),(.212,.313,.082)))]
    trunk=[(0,0,-.032),(.035,-.028,.264),(.034,-.051,.67),(.012,-.037,1.14),
           (.024,.096,1.89),(-.007,.042,2.55),(-.132,.085,3.16)]
    radius=(.084,.052,.048,.044,.032,.018,.004)
    for i,(a,b) in enumerate(zip(trunk,trunk[1:])):
        g.rod(a,b,radius[i],white if i<2 else bark,9,radius[i+1])
    rng=Random(433)
    pick=rng.uniform
    def sprig(a,b):
        g.rod(a,b,.004,bark,4,.001)
        for k in range(13):
            p=a.lerp(b,k/12.)
            angle=k*2.4+pick(-.32,.32)
            length=pick(.087,.149)
            tip=p+Vector((cos(angle),sin(angle),pick(-.31,.81)))*length
            h=p.lerp(tip,.59)
            edge=Vector((-sin(angle),cos(angle),pick(-.57,.57)))*length*.112
            g.solid([p,h+edge,tip,h-edge,h+Vector((0,0,.006))],
                    [(0,3,4),(3,2,4),(2,1,4),(1,0,4)],rng.choice(leaf))
    for i in range(21):
        t=i*2.398
        r=pick(.72,1.13)*(1.-.64*i/20)
        u=Vector((cos(t),sin(t),0))
        v=Vector((-sin(t),cos(t),0))
        h=2.+i*.17
        a=Vector(trunk[int(h)]).lerp(Vector(trunk[int(h)+1]),h%1.)
        b=a+u*r*.40+Vector((0,0,pick(.22,.42)))
        c=b+u*r*.6+Vector((0,0,pick(.095,.264)))
        g.rod(a,b,.022-i*.00068,bark,6,.009)
        g.rod(b,c,.009,bark,5,.003)
        for k in range(8):
            p=b.lerp(c,(k+.5)/8.)
            q=p+u*pick(.05,.18)+v*pick(.102,.242)*(-1)**k+Vector((0,0,pick(.018,.168)))
            g.rod(p,q,.006,bark,5,.002)
            for j in range(4):
                sprig(p.lerp(q,(j+1)/4.),q+u*pick(.04,.16)+v*pick(-.139,.128)+Vector((0,0,pick(-.02,.147))))
    st.add('弧座外侧','立人前小树',transform(g,SAPLING),tuple(SAPLING.translation),
           note='树冠与斜石重叠，分枝与高度为估计。树牌正对道路。')
    g=Shape()
    rock=colour(KEY+'树牌灰石',(.126,.117,.089),.865)
    plate=colour(KEY+'树牌浅面',(.606,.639,.563),.48)
    ring(g,[(0,0,-.026,.144,.229,0),(-.011,.001,.106,.155,.207,.23),
            (-.016,-.018,.227,.125,.167,-.05),(-.013,-.042,.3,.05,.079,.09)],9,rock)
    # The two lines on the photograph cannot be transcribed reliably.
    g.box(.143,0,.114,.024,.205,.102,plate)
    st.add('弧座外侧','树下铭牌',transform(g,MARKER),tuple(MARKER.translation),
           note='可见石块和嵌牌，字迹待核对。')

def apply(full):
    require(full,'Garden needs the campus')
    st=Study(None,KEY,Matrix.Identity(4),True,NOTE)
    stone=linked(st,STONE,'题石','含英咀华与双垫石',ROCK)
    # Per-object colour and grain. Leave the linked study in 40 intact.
    for i,slot in enumerate(stone.material_slots):
        c=(.172,.147,.141) if not i else (.128,.114,.099)
        mat=colour(KEY+'风化细粒'+str(i),c,.84)
        grain(mat,63.,.0019,.26)
        slot.link='OBJECT'
        slot.material=mat
    linked(st,TEXT,'题石','石面朱字',ROCK)
    linked(st,POST,'题石','石前花瓣灯',LAMP)
    shrubs(st)
    runner(st)
    liren(st)
    for label,frame,eye,look,lens in VIEWS:
        st.view(label,frame,eye,look,lens,frame)
    report=st.record()
    report.update(checks=verify(full))
    return report

def verify(full=True):
    require(full,'Campus only')
    sc=scene('31')
    check_views(sc,KEY,[it[1] for it in VIEWS])
    for old,new in ((STONE,'含英咀华与双垫石'),(TEXT,'石面朱字'),(POST,'石前花瓣灯')):
        ob=sc.objects[KEY+new]
        require(ob.data==d.objects[old].data and ob.name not in scene('40').objects,new)
        if old!=POST:
            require(old in scene('40').objects and old not in sc.objects,old)
    # Use the grass, asphalt, kerbs, tree bark and existing lamp meshes.
    local=nearby(sc,Matrix.Identity(4),(42.,73.,-.29),(53.,88.,2.61))
    src=[ob for ob in local if not ob.name.startswith(KEY)]
    lawn=[ob for ob in src if ob.name=='场地基底']
    floor=tree(lawn,Matrix.Identity(4))
    obstacles=tree([ob for ob in src if ob not in lawn],Matrix.Identity(4))
    n=0
    for mat,x,y in ((SPRINT,.459,.459),(ROCK,1.295,.397),(LAMP,.088,.088)):
        for i in range(-5,6):
            for j in range(-4,5):
                point=mat@Vector((x*i/5,y*j/4,.32))
                hit=floor.ray_cast(point,Vector((0,0,-1)),.356)[0]
                require(hit and abs(hit.z-LEVEL)<.0015,'Garden ground '+str(point))
                require(not obstacles.ray_cast(point,Vector((0,0,-1)),.354)[0],
                        'Not grass '+str(point))
                n+=1
    meshes=[ob for ob in local if ob.name.startswith(KEY)]
    require(len(meshes)==10,'Garden assembly')
    require(not obstacles.overlap(tree(meshes,Matrix.Identity(4))),'Tree or path interference')
    statue=[sc.objects[KEY+k]for k in ('花岗岩基座','斜边底片','支撑腿与后摆腿','躯干','摆臂','折面头像')]
    def zrange(ob):
        values=[(ob.matrix_world@v.co).z for v in ob.data.vertices]
        return min(values),max(values)
    for a,b in zip(statue,statue[1:3]):
        require(abs(zrange(a)[1]-zrange(b)[0])<.002,'Floating plinth')
    for a,b in ((2,3),(3,4),(3,5)):
        require(tree([statue[a]],SPRINT).overlap(tree([statue[b]],SPRINT)),'Loose runner')
    around=nearby(sc,Matrix.Identity(4),(42.6,99.8,-.29),(46.,103.2,3.84))
    detail=[sc.objects[KEY+k] for k in ('立人前小树','树下铭牌')]
    neighbours=[ob for ob in around if ob not in detail and ob not in lawn]
    close=tree(neighbours,Matrix.Identity(4))
    require(not close.overlap(tree(detail,Matrix.Identity(4))),'Garden tree interference')
    for mat,r in ((SAPLING,.086),(MARKER,.208)):
        for i in range(12):
            t=tau*i/12
            point=mat@Vector((r*cos(t),r*sin(t),.32))
            hit=floor.ray_cast(point,Vector((0,0,-1)),.356)[0]
            require(hit and abs(hit.z-LEVEL)<.0015,'Tree marker ground')
            require(not close.ray_cast(point,Vector((0,0,-1)),.354)[0],'Tree marker site')
            n+=1
    return dict(probes=n,height_m=round(zrange(statue[5])[1]-LEVEL,3),
                meshes=len(meshes)+len(detail),shared_meshes=3)
