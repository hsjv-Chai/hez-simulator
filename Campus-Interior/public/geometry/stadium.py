# SPDX-License-Identifier: GPL-3.0-or-later
"""West grandstand. Preserve the surveyed asymmetric screen, tunnels and south exit.
The north face and the stair rhythm come from ground photos 3, 4, 01164 and 01165.
"""
import bpy
from kit import *
from math import sin,cos,pi
G=.121
H=4.170
FX=116.335
STEP=.820
DH=(H-G)/10
HX=FX-STEP*9.49
STONE='石灰岩·浅米'
STUB='细石压条'
MORTAR='石材分缝'
BARS='护栏·深炭'
BRICK='面砖·暖陶'
STONE2='踏步·花岗岩'
REGIONS=[(73.727,93.625),(127.493,149.090),(153.063,165.728)]
def chunk(o,slot,test):
    m=o.data;selected=set()
    for p in m.polygons:
        if slot and m.materials[p.material_index].name!=slot:continue
        ids=list(p.vertices)
        if test([o.matrix_world@m.vertices[i].co for i in ids]):
            selected.update(ids)
    return selected
def regrade():
    # A wide stair runs into the original blank concrete core. Recess that
    # core behind the last visible riser. Do not crop the underpass openings.
    wall=d.objects['后廊 · 砖墙、门扇与低窗']
    assert len(wall.data.vertices)==736 and wall.data.users==1
    # Last lower box is replaced by the north return with its visible shadow recess.
    M=wall.matrix_world.copy()
    blocks=chunk(wall,BRICK,lambda a:all(152.78<v.y<166 and v.z<3.86 for v in a))
    assert len(blocks)==8,len(blocks)
    trim(wall,lambda v,i:i in blocks)
    pieces=chunk(wall,BRICK,lambda a:all(v.z<3.84 for v in a) and
               (all(v.y<94.1 for v in a) or all(127.20<v.y<149.39 for v in a)))
    slab=chunk(wall,STONE2,lambda a:True)
    assert len(pieces)==16 and len(slab)==8
    inv=M.inverted()
    for i in pieces|slab:
        v=wall.data.vertices[i]
        p=M@v.co
        if p.x>109.5:
            p.x=HX-.018
            v.co=inv@p
    wall.data.update()
    end=d.objects['看台端部 · 侧向直梯']
    # Two ground finishes extend the full length. Reconstruct selection by material.
    mask={idx for f in end.data.polygons if f.material_index<6 for idx in f.vertices}
    n1=trim(end,lambda p,i:i in mask and p.y>160)
    end['HZ2_校核']='只保留航拍 0138 南端可见的外梯，北侧实拍为砖墙洞口和花池。'
    for key in ('护栏.334','护栏.337','护栏.338'):
        o=d.objects[key]
        assert min((o.matrix_world@v.co).y for v in o.data.vertices)>165.7
        park(o)
    stairs=d.objects['疏散楼梯 · 黑色竖杆扶手']
    n2=trim(stairs,lambda p,i:p.y>160)
    return wall,[n1,n2]
def tiers(ref):
    seats=Shape();blocks=Shape()
    dark=material('J0·坐阶 | 石墨踏块',(.087,.101,.122),.74)
    for a,b in REGIONS:
        y=(a+b)/2;w=b-a
        for j in range(10):
            x=FX-j*STEP
            level=G+DH*(j+1)
            right=x-.469*STEP
            left=right-STEP if j<9 else HX-.031
            span=right-left
            seats.box(.5*(left+right),y,.5*(G+level)-.023,span,w-.008,level-G+.034,'坐阶·浅水蓝')
            seats.box(.5*(left+right),y,level-.014,span+.005,w,.028,'坐阶·水磨石')
            seats.box(right+.007,y,level-.019,.018,w,.037,'坐阶·水磨石')
            # The first and last ends of each bank have dark half risers.
            # On the southern bank the upper risers are inferred by repetition.
            for sg in (1,-1):
                yy=(a+.742) if sg>0 else (b-.742)
                z=level-.5*DH
                mat=dark if sg>0 or j<2 else '坐阶·水磨石'
                blocks.box((x+right)*.5,yy,z-.5*(DH*.5+.008),x-right,1.411,DH*.5+.008,mat)
                blocks.box(x-.033,yy,z+.002,.069,1.417,.015,mat)
        # Deck return from the new stair run to the existing rear walkway.
        seats.box(HX-.028,y,H-.165,.061,w,.330,STONE2)
    main=seats.finish('J0·看台 | 三段连续坐阶 · 每段十级',ref,(112.,119.,G))
    main['HZ2_校核']='北两区实拍数到十列半级。南区可见下部，遮挡处按同一层高与级数衔接。'
    walk=blocks.finish('J0·看台 | 端部深色半级踏块',ref,(112.,119.,G))
    walk['HZ2_估值']='踏面约 0.82 m，级间约 0.40 m，端部小踏步为半高。'
    return [main.name,walk.name]
def north_end(ref):
    q=Shape();f=Shape();r=Shape()
    def box(xa,xb,ya,yb,za,zb,m,part=q):
        part.box((xa+xb)/2,(ya+yb)/2,(za+zb)/2,xb-xa,yb-ya,zb-za,m)
    # Shallow, shaded recess. No route beyond the visible opening is inferred.
    box(100.949,HX-.018,152.857,163.55,.035,3.834,BRICK)
    box(100.949,101.91,163.55,165.925,.035,3.834,BRICK)
    box(105.65,HX-.018,163.55,165.925,.035,3.834,BRICK)
    box(101.91,105.65,163.55,165.925,2.72,3.834,BRICK)
    box(101.91,105.65,163.55,165.925,.075,.136,'看台·塑胶铺地')
    box(101.918,105.641,163.55,163.582,.138,2.72,'门框·铜棕')
    box(100.962,HX-.018,165.68,165.935,3.83,4.108,BRICK)
    box(107.805,HX-.018,164.98,165.925,4.105,4.432,BRICK)
    # Retain slab extensions under the centre stage, former stair aisles and tunnels.
    for lo,hi in [(71.884,73.727),(93.625,127.493),(149.09,153.063)]:
        box(HX-.021,109.587,lo,hi,3.842,H,STONE2)
    # Stone cheek and a row of black vertical pickets at the planted end.
    cy=165.854;xa=HX-.045;xb=FX+.045
    def line(x):return .991+(4.697-.991)*(xb-x)/(xb-xa)
    # Normal of the CCW outline in x-z is -Y.
    f.shell([(u,cy+.123,h)for u,h in [(xa,G),(xb,G),(xb,line(xb)),(xa,line(xa))]],
            [(u,cy-.123,h)for u,h in [(xa,G),(xb,G),(xb,line(xb)),(xa,line(xa))]],STONE)
    for sg in (-1,1):
        yp=cy+sg*.127
        for j in range(1,10):
            u=xa+j*(xb-xa)/10
            f.box(u,yp,(line(u)+G-.025)/2,.013,.009,line(u)-G-.025,MORTAR)
        for j in range(1,9):
            z=G+j*.525
            if z>line(xa)-.03:continue
            high=min(xb,xb-(z-line(xb)+.018)*(xb-xa)/(line(xa)-line(xb)))
            if high>xa:f.box((xa+high)/2,yp,z,high-xa,.009,.012,MORTAR)
    for h,rad in ((.031,.034),(.641,.044)):
        r.rod((xa,cy,line(xa)+h),(xb,cy,line(xb)+h),rad,BARS,10)
    for i in range(49):
        x=xa+(xb-xa)*i/48
        r.box(x,cy,line(x)+.327,.041,.041,.649,BARS)
    r.rod((xa,cy,line(xa)+.642),(xa-.39,cy,line(xa)+.642),.044,BARS,10)
    r.box(xa-.384,cy,(line(xa)+.642+H)/2,.054,.055,line(xa)+.642-H,BARS)
    a=q.finish('J0·看台 | 北端砖墙与凹口',ref,(104,165,G))
    a['HZ2_估值']='北端洞口按地面照 3/4 校正，仅建可见进深，未推断穿行关系。'
    b=f.finish('J0·看台 | 北端斜压墙及石材分格',ref,(112,cy,G))
    c=r.finish('J0·看台 | 北端竖杆栏板',ref,(112,cy,G))
    return [o.name for o in (a,b,c)]
def planted(ref):
    q=Shape()
    x0,x1=106.45,117.85
    y0,y1=166.02,168.34
    loop=[]
    for x,y,ang in [(x1-.55,y1-.55,0),(x0+.55,y1-.55,90),(x0+.55,y0+.55,180),(x1-.55,y0+.55,270)]:
        for j in range(8):
            a=(ang+90*j/7)*pi/180
            loop.append((x+.55*cos(a),y+.55*sin(a)))
    for low,hi,m,k in [(.074,.208,'细石压条',1),(.205,.246,'草地·林下',.968)]:
        levels=[[(112.15+(x-112.15)*k,167.18+(y-167.18)*(k if k==1 else .88),z) for x,y in loop]for z in [low,hi]]
        q.shell(*levels,m)
    pl=q.finish('J0·看台 | 北端弧角树池',ref,(112,167,G))
    pl['HZ2_估值']='树池及绿篱按地面照片轮廓恢复，树种与石材规格为近似。'
    names=[pl.name]
    def plant(dat,name,x,y,z,scale,angle):
        obj=joint_obj('J0·看台 | '+name,d.meshes[dat],ref,(x,y,z))
        obj.scale=scale;obj.rotation_euler.z=angle
        names.append(obj.name)
    for i in range(16):
        plant('绿篱 · 樟'+str(i%2),'树池绿篱 %02d'%i,107.17+.657*i,167.734,.236,(.79,.55,.365+.028*cos(i*4)),.072*sin(i))
    for j,x in enumerate((108.94,115.49)):
        plant('乔木 · 桂1','树池小乔木 '+str(j),x,166.977,.221,(.264,.224,.312),2.7*j)
    plant('修剪矮灌 · green','树池球灌',111.91,166.979,.216,(1.23,.765,1.35),.024)
    return names
ROOF='悬臂屋盖 · 卷边铝板与曲面吊顶'
VENT='看台背面 · 通风百叶'
SCREEN='深灰穿孔饰面 · 运动剪影'
COURT='棚下篮球场 · 篮筐与界线'


def sample_layer(o,label):
    from mathutils.bvhtree import BVHTree
    m=o.data
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in m.vertices],
        [tuple(f.vertices)for f in m.polygons if m.materials[f.material_index].name==label])


def hit_z(layer,p,z,up=True):
    q=layer.ray_cast(Vector((p.x,p.y,z)),Vector((0.,0.,1 if up else -1)),9.)[0]
    if q is None:raise ValueError(('Outside contact zone',p,z))
    return q.z


def rear_closure():
    """Rejoin the rear facade to the real underside at each change of slope."""
    import bmesh
    roof=d.objects[ROOF]
    lower=sample_layer(roof,'悬臂·吊顶浅灰')
    upper=sample_layer(roof,'屋盖·银灰烤漆')
    pad=sample_layer(d.objects[COURT],'球场·松绿')
    # The old cladding used one flat horizontal top. Its western edge
    # projected through the roof and also buried the louvre backings.
    outline=chunk(roof,'悬臂·吊顶浅灰',lambda vs:True)
    bounds=sorted({round((roof.matrix_world@roof.data.vertices[i].co).x,5)for i in outline})
    cuts=[x for x in bounds if 100.881<x<107.641]
    cuts.append(107.18)
    values={}
    for name in (VENT,SCREEN):
        o=d.objects[name]
        base=o.data
        base.use_fake_user=True
        m=base.copy()
        m.name='J0·'+name
        o.data=m
        world=o.matrix_world.copy()
        inv=world.inverted_safe()
        if name==SCREEN:
            bm=bmesh.new()
            try:
                bm.from_mesh(m)
                normal=(world.to_3x3().transposed()@Vector((1.,0.,0.))).normalized()
                for x in sorted(cuts):
                    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                        dist=.000001,plane_co=inv@Vector((x,100.,10.)),plane_no=normal)
                bm.to_mesh(m)
            finally:
                bm.free()
        slots=(0,2) if name==SCREEN else (2,)
        inds=sorted({i for f in m.polygons if f.material_index in slots for i in f.vertices})
        diff=[];ground=[];dz=[]
        for i in inds:
            v=m.vertices[i]
            p=world@v.co
            if p.z>12.:diff.append(p.z-hit_z(upper,p,10.))
            if name==SCREEN and p.x<101.:
                p.x=100.881
            if p.z>12.:
                z=hit_z(lower,p,10.)+.0025
            elif name==VENT:
                h=hit_z(pad,p,1.,False)
                ground.append(p.z-h)
                z=h-.001
            elif p.x<=107.181:
                z=8.476
            else:
                continue
            dz.append(z-p.z)
            p.z=z
            v.co=inv@p
        m.update()
        n=12 if name==VENT else 44
        assert len(diff)==(48 if name==VENT else 44*(len(cuts)+2)*2),(name,len(diff),len(cuts))
        if name==VENT:assert len(ground)==48
        values[name]=dict(count=n,roof_samples=len(diff),old_excess_m=round(max(diff),6),
                          ground_points=len(ground),original_air_gap_m=round(max(ground,default=0.),6),
                          dz_m=[round(min(dz),6),round(max(dz),6)])
        o['HZ2_校核']='按存档挑檐板底逐折定位。背面立条落在球场地面，饰面在百叶后收口。'
    bpy.context.view_layer.update()
    return dict(parts=values,profile_breaks_x_m=sorted(cuts),back_x_m=100.881)


PIPES='悬臂屋盖 · 两列吊灯与嵌灯'
TUNNEL='出入口 · 三条下穿通道'
CLIPS='J0·看台 | 三道下穿通道扶手支托'


def fit_equipment():
    lower=sample_layer(d.objects[ROOF],'悬臂·吊顶浅灰')
    court=sample_layer(d.objects[COURT],'球场·松绿')
    def editable(name):
        ob=d.objects[name]
        old=ob.data
        old.use_fake_user=True
        ob.data=old.copy()
        ob.data.name='J0·'+name
        world=ob.matrix_world.copy()
        return ob,world,world.inverted_safe()
    o,M,I=editable(PIPES)
    pipe=chunk(o,'雨水管',lambda vs:True)
    assert len(pipe)==40
    gaps=[]
    for v in o.data.vertices:
        q=M@v.co
        if v.index in pipe:
            if q.z>7.:
                z=hit_z(lower,q,10.)
                gaps.append(z-q.z)
                q.z=z+.0025
            else:q.z=hit_z(court,q,1.,False)-.001
        else:
            # Move the first fitting within the fascia. Keep the diffuser
            # below the grey liner and its frame in contact with the liner.
            if q.y<74.:q.y+=.215
            q.z+=hit_z(lower,q,10.)+.0025-13.9671
        v.co=I@q
    o.data.update()
    o['HZ2_校核']='两根雨水管立段接至板底和现有地面，七个嵌灯贴合吊顶曲线。'
    t,M,I=editable(TUNNEL)
    deck=sample_layer(t,'看台·塑胶铺地')
    slab=sample_layer(t,'灰混凝土')
    posts=chunk(t,'不锈钢',lambda vs:True)
    diffusers=chunk(t,'灯罩',lambda vs:True)
    assert len(posts)==96 and len(diffusers)==48
    for i in sorted(posts|diffusers):
        v=t.data.vertices[i]
        q=M@v.co
        if i in posts and q.z<1.:q.z=hit_z(deck,q,1.,False)-.001
        elif i in posts or q.z>2.82:q.z=hit_z(slab,q,2.)+.001
        else:continue
        v.co=I@q
    t.data.update()
    t['HZ2_校核']='下穿通道立杆和顶灯接现有板面，补扶手背面支托。支托位置依据原杆件估算。'
    # Six brass bars are offset from the sandstone. Connect them from the
    # concealed side without altering the finished face or passage width.
    bracket=Shape()
    walls=sample_layer(t,'砂岩·米色')
    plates=[]
    for f in t.data.polygons:
        if t.data.materials[f.material_index].name!='黄铜旧化':continue
        if (M.to_3x3().inverted().transposed()@f.normal).normalized().z<.998:continue
        p=M@f.center
        plates.append(p)
    count=0
    for p in sorted(plates,key=lambda p:p.y):
        for u in (-1.932,0.,1.932):
            q=Vector((p.x+u,p.y,p.z-.050))
            hits=[]
            for s in (-1,1):
                end=walls.ray_cast(q,Vector((0.,s,0.)),.13)[0]
                if end is not None:hits.append((s,end))
            assert len(hits)==1
            s,end=hits[0]
            bracket.rod(q+Vector((0.,s*.018,0.)),end+Vector((0.,s*.003,0.)),.016,'黄铜旧化',12)
            bracket.rod(end-Vector((0.,s*.011,0.)),end+Vector((0.,s*.002,0.)),.031,'黄铜旧化',12)
            count+=1
    assert count==18
    ob=bracket.finish(CLIPS,t,(108.,126.,1.442))
    ob['HZ2_校核']='每个原铜扶手有三道估计的墙面支托，数量与式样有待近照。'
    return dict(parts=[PIPES,TUNNEL,CLIPS],brackets=count,pipes=2,passage_pillars=6,
                recessed_lights=7,passage_lights=6,pipe_gap_m=[round(min(gaps),6),round(max(gaps),6)])


REAR='后廊 · 砖墙、门扇与低窗'


def porch():
    wall=d.objects[REAR]
    data=wall.data
    M=wall.matrix_world
    inv=M.inverted_safe()
    adjusted={}
    for slot in (5,6,8,10):
        name=data.materials[slot].name
        inds=chunk(wall,name,lambda vs:True)
        key=2 if slot==10 else 0
        val=max if key==2 else min
        edge=val((M@data.vertices[i].co)[key]for i in inds)
        count=0
        for i in sorted(inds):
            p=M@data.vertices[i].co
            if abs(p[key]-edge)<.0001:
                p[key]=7.788 if slot==10 else 103.835
                data.vertices[i].co=inv@p
                count+=1
        assert count==(16 if slot==10 else 28),(name,count)
        adjusted[name]=count//4
    data.update()
    # The seven doors share one mesh. Keep all local axes and the rest of
    # the door leaves. Adjust just the back and bottom of each dark frame.
    doors=[]
    for j in range(70,77):
        o=d.objects['门扇与拉手.%03d'%j]
        m=o.data.copy()
        m.name='J0·'+o.name
        o.data=m
        M=o.matrix_world
        inv=M.inverted_safe()
        ids=chunk(o,'窗框·暗部',lambda vs:True)
        assert len(ids)==8
        for i in sorted(ids):
            p=M@m.vertices[i].co
            if p.x<103.86:p.x=103.835
            if p.z<4.20:p.z=4.168
            m.vertices[i].co=inv@p
        m.update()
        doors.append(o.name)
    return dict(parts=adjusted,doors=doors)


def plinth():
    # Keep the playing level, coloured zones, markings and stairs intact.
    # The pavement on the south edge was visibly clear of the ground.
    result={}
    for name,label in [(COURT,'球场·松绿'),('看台端部 · 侧向直梯','看台·塑胶铺地')]:
        o=d.objects[name]
        base=o.data
        base.use_fake_user=True
        m=base.copy()
        m.name='J0·'+name
        o.data=m
        M=o.matrix_world
        inv=M.inverted_safe()
        ids=chunk(o,label,lambda v:True)
        assert len(ids)==8
        low=min((M@m.vertices[i].co).z for i in ids)
        n=0
        for i in sorted(ids):
            p=M@m.vertices[i].co
            if abs(p.z-low)<.00005:
                p.z=-.095
                m.vertices[i].co=inv@p
                n+=1
        assert n==4
        o['HZ2_铺底']='保持铺装顶面位置不变。补齐南缘原有悬缝。'
        m.update()
        result[name]=dict(was_z=round(low,6),now_z=-.095)
    return result


def apply():
    main=d.objects['灰蓝水磨石 · 分段坐阶']
    assert len(main.data.vertices)==3416
    wall,cut=regrade()
    names=tiers(main)+north_end(main)+planted(main)
    for old in (main,d.objects['坐阶间的踏步']):park(old)
    return dict(new=names,removed_north_stair_vertices=cut,seat_blocks_m=REGIONS,
                risers=10,tread_pitch_m=STEP,deck_m=H,screen_y_m=110.564,
                south_external_stair_kept=True,rear_closure=rear_closure(),service=fit_equipment(),
                porch=porch(),plinth=plinth())
