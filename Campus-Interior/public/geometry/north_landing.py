# SPDX-License-Identifier: GPL-3.0-or-later
"""North landing of the west administrative stair. Local north is +Y."""
from math import sin,cos,pi,tau,sqrt
from random import Random
import bmesh
from mathutils import Vector
from kit import Shape,bpy,scene,activate
from survey_parts import (Study,place,require,colour,grain,beam,ball,cuboid,tree,nearby,
                          check_views,on_master,clone,cut_components)

KEY='J6·圆窗·'
FRAME=place(-107.82216,61.74915,9.445)
NOTE=('行政楼北向，参照原北窗、圆窗中心和楼梯间实景。半平台与上下两跑可试走。'
      '级数、起步方向、层高及栏杆尺寸为试排，未接办公层。')
TOWER='圆窗楼梯间'
WING='行政西翼'
ROOF='西翼坡屋面及设备层'
WINDOW='铝合金窗组.224'
RISE=1.842
COUNT=11
START=-4.638
END=-1.734
TREAD=(END-START)/COUNT
CIRCLE=4.91742
VIEWS=(
    ('北向梯窗',1,(.661,-3.891,2.213),(.009,-.15,2.402),13.68),
    ('窗边回望',11,(-.463,-.664,1.56),(.003,-4.54,1.161),18.2),
    ('下跑望圆窗',21,(.958,-5.217,-.184),(.09,-.14,2.198),16.8),
    ('半层回身',31,(.951,-1.242,1.58),(-1.144,-3.648,1.74),17.6),
    ('球形壁灯',41,(-.452,-2.185,1.935),(1.624,-.391,2.395),27.),
    ('北面窗套',51,(.618,7.231,4.406),(.001,.042,2.476),24.))
MASTERS=(621,631,641,651,661,671)

def palette():
    spec={
        '灰缝':((.304,.263,.203),.836),'抹灰':((.739,.734,.676),.871),
        '墙砖':((.742,.763,.744),.275),'窗框':((.584,.574,.512),.326,.294),
        '窗胶':((.023,.028,.031),.525),'透玻':((.545,.758,.804),.215,.11,.108),
        '护窗栏':((.126,.131,.127),.386,.682),'底座':((.015,.017,.018),.298),
        '黑铁':((.024,.021,.016),.27,.52),'暖木':((.237,.104,.041),.253),
        '米黄水磨石':((.566,.472,.369),.291),'边带':((.216,.225,.221),.336),
        '齿纹':((.139,.116,.087),.626),'灯罩':((.914,.886,.775),.514,.02,1.,.27)}
    p={k:colour(KEY+k,*v)for k,v in spec.items()}
    grain(p['米黄水磨石'],144,.00067,.488)
    grain(p['边带'],124,.00064,.686)
    grain(p['暖木'],21,.00036,.32,(1.6,.11,2.34))
    brick(p)
    return p

def brick(p):
    for i,f in enumerate((.721,.84,.96,1.,1.06,1.165)):
        p[i]=colour(KEY+'陶砖'+str(i),(.469*f,.147*f,.068*f),.72)
        grain(p[i],49,.00086,.124)

def notch(ob):
    # Subdivide just the faces meeting the chamber. Older exterior UVs remain
    # interpolated on the surviving fragments of the original walls and roof.
    lo=(-2.218,-6.126,-2.062)
    hi=(2.218,.078,6.101)
    mat=FRAME.inverted()@ob.matrix_world
    inv=mat.inverted()
    bm=bmesh.new()
    try:
        bm.from_mesh(ob.data)
        def meet(f):
            return all(max(v)>a and min(v)<b for a,b,v in
                       zip(lo,hi,zip(*(mat@k.co for k in f.verts))))
        for j,v in ((0,lo[0]),(0,hi[0]),(1,lo[1]),(2,lo[2]),(2,hi[2])):
            faces=[f for f in bm.faces if meet(f)]
            edges={e for f in faces for e in f.edges}
            verts={k for e in edges for k in e.verts}
            n=Vector((int(j==0),int(j==1),int(j==2)))
            bmesh.ops.bisect_plane(bm,geom=faces+list(edges)+list(verts),dist=.000002,
                plane_co=inv@(n*v),plane_no=(mat.to_3x3().transposed()@n).normalized())
        drop=[f for f in bm.faces if all(a<t<b for a,t,b in
              zip(lo,mat@f.calc_center_median(),hi))]
        require(drop,ob.name+' empty cut')
        bmesh.ops.delete(bm,geom=drop,context='FACES')
        bm.to_mesh(ob.data)
    finally:
        bm.free()
    ob.data.update()

def hollow():
    # Only the walk-through scene is forked. Keep the old backing behind
    # the second-storey glazing below the landing.
    specs=[(TOWER,450,'北墙留洞'),(WING,712,'西翼留洞'),(ROOF,8994,'塔内剪裁坡檐')]
    changes={WINDOW:None}
    for name,n,label in specs:
        ob=clone(name,KEY+label)
        require(len(ob.data.vertices)==n,'Source changed '+name)
        if name==TOWER:
            cut_components(ob,range(120,248),n)
        notch(ob)
        changes[name]=ob
    return on_master(changes)

def ring(g,r,R,y,Y,m,n=64):
    # Through opening assembled around the centre. R=None reaches the
    # square recess boundary at every angle, including its four corners.
    def xy(i,t):
        a=tau*i/n
        c,s=cos(a),sin(a)
        f=t or .945/max(abs(c),abs(s))
        return (c*f,CIRCLE+s*f)
    for i in range(n):
        rim=[xy(i,r),xy(i,R),xy(i+1,R),xy(i+1,r)]
        g.shell([(x,Y,z)for x,z in rim],[(x,y,z)for x,z in rim],m)

def windows(st,p):
    g=Shape()
    # Recessed oculus. The outer reveal and the inner wall share an opening.
    fascia=bpy.data.materials.get('面砖·暖陶') or p[3]
    for y,Y,m in ((-.257,-.019,p['抹灰']),(-.019,.001,fascia)):
        ring(g,.666,None,y,Y,m)
        for side in (-1,1):
            g.box(side*1.582, (y+Y)/2, CIRCLE,1.274,Y-y,1.89,m)
        cuboid(g,-2.219,y,3.766,2.219,Y,CIRCLE-.945,m)
        cuboid(g,-2.219,y,CIRCLE+.945,2.219,Y,6.109,m)
    ring(g,.627,.671,-.261,.082,p['窗框'])
    ring(g,.622,.756,.074,.17,p['窗框'])
    ring(g,.604,.63,.065,.111,p['窗胶'])
    st.add('北窗','圆窗墙与双层止口',g)
    g=Shape()
    g.rod((0,.091,CIRCLE),(0,.102,CIRCLE),.605,p['透玻'],64)
    st.add('北窗','圆窗玻璃',g)
    # Four bays of top lights, lower lights and two sliding sashes.
    g=Shape()
    h=1.21
    t=3.049
    for x in (-2.16,0.,2.16):
        g.box(x,.027,1.964,.098,.171,3.602,p['窗框'])
    for z in (.204,h,t,3.726):
        g.box(0,.029,z,4.287,.171,.093,p['窗框'])
    for k in (-2,-1,0,1):
        x=(k+.5)*1.063
        for z,Z in ((.255,h-.05),(t+.051,3.674),(h+.057,t-.056)):
            slide=(z>1 and Z<t and k in (-2,0))
            u=-.12 if slide else .041
            w=.069 if slide else .032
            dx=.102 if slide else 0.
            X=x+dx
            for s in (-1,1):
                g.box(X+s*(.528-w/2),u,(z+Z)/2,w,.081,Z-z,p['窗框'])
                g.box(X+s*(.527-w),u,(z+Z)/2,.012,.035,Z-z,p['窗胶'])
            for z1 in (z+w/2,Z-w/2):
                g.box(X,u,z1,1.058-2*w,.082,w,p['窗框'])
            g.box(X,u,(z+Z)/2,1.049-2*w,.008,Z-z-2*w,p['透玻'])
            if slide:
                g.box(X+.493,u-.05,1.941,.036,.02,.162,p['护窗栏'])
    for z in (1.253,3.004):
        g.box(0,-.078,z,4.196,.224,.022,p['窗框'])
    g.box(0,.128,.131,4.436,.292,.071,p['窗框'])
    g.box(0,-.182,.084,4.41,.398,.168,p['底座'])
    g.box(0,-.187,.169,4.414,.409,.014,p['护窗栏'])
    st.add('北窗','四格上亮和两组推窗',g)
    g=Shape()
    # Broad square top rail with three much finer bars.
    for x in (-1.928,-.959,.975,1.928):
        g.box(x,-.316,.712,.041,.043,1.078,p['护窗栏'])
        for d,z in ((.112,.188),(.086,.206),(.064,.223)):
            g.box(x,-.316,z,d,d,.018,p['护窗栏'])
    for z in (.445,.731,1.017):
        g.box(0,-.317,z,4.207,.028,.024,p['护窗栏'])
    g.box(0,-.316,1.232,3.91,.054,.046,p['护窗栏'])
    st.add('北窗','低护栏和压脚',g)

def enclosure(st,p):
    g=Shape()
    cuboid(g,-2.22,-6.145,6.044,2.22,.006,6.109,p['抹灰'])
    cuboid(g,-2.221,-6.157,-2.068,2.221,-6.021,6.061,p['抹灰'])
    for s in (-1,1):
        g.box(s*2.157,-3.137,2.018,.146,5.994,8.156,p['抹灰'])
        g.box(s*2.157,-.069,3.044,.146,.152,6.107,p['抹灰'])
        g.box(s*2.079,-3.355,.805,.024,5.39,5.59,p['抹灰'])
    cuboid(g,-2.22,-.197,-2.069,2.22,-.082,.166,p['抹灰'])
    cuboid(g,-2.22,-.082,-2.069,2.22,-.074,-.207,p['抹灰'])
    cuboid(g,-2.22,-.082,-.207,2.22,.001,.166,bpy.data.materials.get('面砖·暖陶') or p[3])
    cuboid(g,-2.219,-6.126,-2.088,2.219,-.113,-1.977,p['抹灰'])
    st.add('围合','梯井内壳',g)
    g=Shape()
    rng=Random(714)
    for s in (-1,1):
        # The top edge stays level by the window, then slopes with the run.
        for j in range(COUNT+7):
            if j<COUNT:
                y=END-(j+.5)*TREAD
                w=TREAD
                h=-(j+.5)*RISE/COUNT*s
                dz=RISE/COUNT*s/2.
            elif j<COUNT+3:
                w=(-END-.623)/3.
                y=-.623-(j-COUNT+.5)*w
                h=dz=0.
            else:
                w=(6.021+START)/4
                y=START-(j-COUNT-3+.5)*w
                h=-RISE*s
                dz=0.
            a,b=y-w/2,y+w/2
            for k in range(5):
                z=h+.011+k*.233
                def strip(x):
                    return [(x,a+.001,z-dz),(x,b-.001,z+dz),
                            (x,b-.001,z+dz+.231),(x,a+.001,z-dz+.231)]
                g.shell(strip(s*2.058-.013),strip(s*2.058+.013),p['墙砖'])
            beam(g,(s*2.054,a,h+1.177-dz),(s*2.054,b,h+1.177+dz),
                 .034,.022,p['底座'],(1,0,0))
        # Project the warm brick return on both sides of the frame.
        for j in range(55):
            y=-.664
            while y<-.018:
                Y=min(y+(.126 if j%2 and y==-.664 else .253),-.012)
                if Y-y>.005:
                    g.box(s*2.049,(y+Y)*.5,.036+j*.071,.075,Y-y-.004,.067,p[rng.randrange(6)])
                y=Y
        g.box(s*2.012,-.222,1.937,.278,.20,3.876,p['灰缝'])
        for j in range(55):
            g.box(s*2.016,-.333,.036+j*.071,.274,.029,.067,p[rng.randrange(6)])
        g.box(s*2.017,-.501,.078,.084,.366,.156,p['底座'])
    st.add('围合','陶砖窗垛与釉面墙裙',g)
    g=Shape()
    x,y,z=2.039,-.929,2.388
    g.box(x,y,z-.084,.037,.079,.243,p['黑铁'])
    g.rod((x,y,z-.136),(x-.047,y,z-.019),.028,p['黑铁'],12)
    g.rod((x-.048,y,z),(x-.39,y,z),.031,p['黑铁'],12)
    g.rod((x-.296,y,z),(x-.384,y,z),.046,p['黑铁'],12,.096)
    ball(g,x-.508,y,z,.169,.169,.169,p['灯罩'],28,18)
    st.add('灯具','东墙弯臂球灯',g)

def runs(st,p):
    g=Shape()
    # Stone border on four sides. Join at the front edges with no step lip.
    cuboid(g,-2.12,END,-.173,2.12,-.159,-.023,p['抹灰'])
    for y,Y in ((END,END+.15),(-.472,-.173)):
        cuboid(g,-2.115,y,-.023,2.115,Y,0,p['边带'])
    for s in (-1,1):
        g.box(1.984*s,(END+.15-.472)*.5,-.0115,.264,-.472-END-.15,.023,p['边带'])
    for k in range(4):
        for j in range(2):
            g.box((k-1.5)*.926,END+.15+(j+.5)*.556,-.0115,.924,.554,.023,p['米黄水磨石'])
    for z in (-RISE,RISE):
        cuboid(g,-2.119,-6.055,z-.161,2.119,START,z,p['米黄水磨石'])
        g.box(0,START-.038,z-.067,.26,.076,.132,p['边带'])
    st.add('梯段','黑边平台和两层廊端',g)
    g=Shape()
    rails=Shape()
    for s in (1,-1):
        z0=-RISE if s>0 else 0.
        y0=START if s>0 else END
        slope=RISE/(END-START)*s
        side=s*.128
        def at(y):
            return z0+(y-y0)*slope
        beam(g,(s*1.084,START,at(START)-.113),(s*1.084,END,at(END)-.113),
             1.955,.18,p['抹灰'])
        for j in range(COUNT):
            z=z0+(j+1)*RISE/COUNT
            y=y0+(j+.5)*TREAD*s
            g.box(s*1.084,y,z-.099,1.955,TREAD,.198,p['米黄水磨石'])
            for k in range(3):
                g.box(s*1.084,y-(TREAD*.5-.026-.009*k)*s,z+.0004,
                      1.847,.004,.0017,p['齿纹'])
            g.box(s*.157,y,z-.012,.102,TREAD,.026,p['边带'])
            g.box(s*1.936,y,z-.01,.237,TREAD,.021,p['边带'])
            g.box(s*2.027,y,z+.066,.055,TREAD,.132,p['底座'])
            for delta in (-.066,.066):
                Y=y+delta
                rails.box(side,Y,(z+at(Y)+.948)/2,.022,.022,at(Y)+.948-z,p['黑铁'])
                rails.box(side,Y,z+.019,.039,.039,.035,p['护窗栏'])
        for dz,w,h,m in ((.934,.064,.078,'暖木'),(.99,.098,.056,'暖木'),(.807,.029,.023,'黑铁')):
            beam(rails,(side,START,at(START)+dz),(side,END,at(END)+dz),
                 w,h,p[m],(1,0,0))
        for y in (START,END):
            rails.box(side,y,at(y)+.486,.056,.054,1.012,p['黑铁'])
            rails.box(side,y,at(y)+.043,.078,.082,.089,p['护窗栏'])
        for y in (START,END):
            # Short, rounded rail returns. The gap beyond the half-landing
            # has a second rail across the middle of the floor slab.
            rails.rod((side,y,at(y)+.99),(side,y+(.071 if y==END else -.05),at(y)+.99),
                      .047,p['暖木'],16)
    for z,w,h,m in ((.99,.084,.066,'暖木'),(.934,.042,.073,'暖木'),(.807,.027,.024,'黑铁')):
        rails.box(0,END+.06,z,.268,w,h,p[m])
    for x in (.114,.536,1.018,1.522,2.014):
        rails.box(x,START-.057,RISE+.479,.046,.041,.99,p['黑铁'])
    for j in range(15):
        rails.box(.171+j*.126,START-.057,RISE+.461,.019,.019,.964,p['黑铁'])
    rails.box(1.087,START-.057,RISE+.977,1.971,.083,.078,p['暖木'])
    st.add('梯段','水磨石梯和防滑条',g)
    st.add('梯段','双跑木扶手和平台保护栏',rails)

def line():
    for j in range(12):
        yield (1.,START-1.124+j*.096,-RISE)
    for j in range(COUNT):
        for k in (.15,.55,.88):
            yield (1.,START+(j+k)*TREAD,-RISE+(j+1)*RISE/COUNT)
    for j in range(6):
        yield (1.,END+.069+j*.109,0.)
    for j in range(22):
        yield (1.-j*2/21,END+.726,0.)
    for j in range(6):
        yield (-1.,END+.612-j*.109,0.)
    for j in range(COUNT):
        for k in (.15,.55,.88):
            yield (-1.,END-(j+k)*TREAD,(j+1)*RISE/COUNT)
    for j in range(13):
        yield (-1.,START-.071-j*.085,RISE)

def apply(full):
    if full:
        activate('31')
        hollow()
    st=Study('46  行政楼 · 北面圆窗梯间',KEY,FRAME,full,NOTE)
    p=palette()
    windows(st,p)
    enclosure(st,p)
    runs(st,p)
    for (label,f,eye,look,lens),mf in zip(VIEWS,MASTERS):
        st.view(label,f,eye,look,lens,mf)
    info=st.record()
    info['checks']=verify(full)
    return info

def verify(full):
    original=bpy.context.scene
    try:
        room=activate('46')
        check_views(room,KEY,[f[1] for f in VIEWS])
        sc=activate('31') if full else room
        if full:
            check_views(sc,KEY,MASTERS)
            for name in (TOWER,WING,ROOF,WINDOW):
                require(name in scene('01').objects and name not in sc.objects,name+' branch')
            require('铝合金窗组.222'in sc.objects,'Lower window retained')
        obs=nearby(sc,FRAME,(-2.17,-6.23,-2.18),(2.17,.34,6.15))
        bvh=tree(obs,FRAME)
        probes=0
        clear=8.
        last=None
        for i,(x,y,z) in enumerate(line()):
            require(last is None or abs(z-last)<.18,'Broken riser')
            last=z
            for k in range(-3,4):
                q=Vector((x+(0 if 51<=i<73 else k*.097),
                          y+(k*.097 if 51<=i<73 else 0),z+.033))
                hit=bvh.ray_cast(q,(0,0,-1),.055)[0]
                require(hit is not None and abs(hit.z-z)<.004,'Missing landing '+str(q))
                hit=bvh.ray_cast(q,(0,0,1),8.)[0]
                if hit:
                    clear=min(clear,hit.z-z)
                    require(clear>=2.03,'Stair blocked '+str(q)+' / '+str(hit))
                probes+=1
        # Exclude just the glass and sash frames, never any older walls.
        opaque=tree([o for o in obs if o.name not in (KEY+'圆窗玻璃',KEY+'四格上亮和两组推窗')],FRAME)
        rays=0
        def ray(x,z):
            hit=opaque.ray_cast((x,-.712,z),(0,1,0),1.015)[0]
            require(hit is None,'Opaque backing '+str(hit))
        for i in range(20):
            ray(.568*cos(i*tau/20),CIRCLE+.568*sin(i*tau/20))
            rays+=1
        for x in (-1.609,-.54,.54,1.609):
            for z in (.619,1.516,2.897,3.303):
                ray(x,z)
                rays+=1
        return dict(riser_estimate=[COUNT,COUNT],walk_probes=probes,
                    min_headroom_m=round(clear,3),glazing_probes=rays)
    finally:
        bpy.context.window.scene=original
