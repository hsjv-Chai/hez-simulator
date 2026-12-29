# SPDX-License-Identifier: GPL-3.0-or-later
"""Correct the field and its east-side flag terrace in the joined v1.2.0 model."""
from kit import *
import math

def east_field():
    bad=d.objects['投掷圈与扇形落地区']
    good=d.objects['投掷圈 · 扇形草地与白线']
    assert (len(bad.data.vertices),len(good.data.vertices))==(414,668)
    assert set(bad.users_collection)==set(good.users_collection)
    assert not bad.children
    park(bad)
    good['HZ2_校核']='旗台后朝南的单一扇区 | 航拍 0138 20.687 / 29.696 / 30.297 秒'
    ref=d.objects['球场照明与升旗台']
    # Base, rails and poles are tied to the real field outline. The two side flags
    # change order between recordings, so retain them in a separate editable object.
    M=ref.matrix_world.copy()
    src=ref.data
    mi=[m.name for m in src.materials]
    assert mi[8:12]==['运动场·绿旗','红色织物','交通黄','运动场·蓝旗']
    q=Shape()
    white=material('J0·旗面 | 暖灰白',(.83,.84,.81),.76)
    ox,oy=224.60,113.46
    deck=.685
    spacing=1.56
    ztips={-1:15.55,0:16.32,1:15.55}
    flags={8:1,9:0,10:0,11:-1}
    fittings=Shape()
    for i,pm in flags.items():
        polys=[p for p in src.polygons if p.material_index==i]
        idx=sorted({j for p in polys for j in p.vertices})
        assert idx and all((M@src.vertices[j].co).x>220 for j in idx)
        num={j:t for t,j in enumerate(idx)}
        verts=[]
        ang=math.radians(-51)
        c,s=math.cos(ang),math.sin(ang)
        for j in idx:
            x,y,z=M@src.vertices[j].co
            ux=x-224.573
            uy=y-({1:115.82,-1:111.14,0:113.483}[pm])
            verts.append((ox+c*ux-s*uy,oy+pm*spacing+s*ux+c*uy,z+ztips[pm]-(14.334 if pm else 15.465)))
        faces=[tuple(num[j] for j in p.vertices) for p in polys]
        if i!=10:
            # The original fabric is a set of touching horizontal strips. Weld
            # them and hold the luff straight at the three small attachment rings.
            width=19 if pm else 32
            assert len(verts)==(152 if pm else 320)
            head=Vector((ox-.055,oy+pm*spacing-.0445,0.))
            unique={};new=[];lookup=[]
            for k,p in enumerate(verts):
                j=k%width
                u=Vector(p);root=Vector(verts[k-j]);root.z=0
                u+=(head-root)*max(0.,1-j/(4 if pm else 2))
                pt=tuple(u)
                if pt not in unique:unique[pt]=len(new);new.append(pt)
                lookup.append(unique[pt])
            assert len(new)==width*(5 if pm else 6)
            faces=[tuple(lookup[k]for k in face) for face in faces]
            verts=new
            high=verts[0][2];low=verts[-width][2]
            def at(z):return (head.x,head.y,z)
            fittings.rod(at(low),at(high),.008,white,10)
            for z in (low+.024,(low+high)/2,high-.024):
                fittings.rod((ox,oy+pm*spacing,z-.012),(ox,oy+pm*spacing,z+.012),.043,'不锈钢',16)
                fittings.rod((ox-.027,oy+pm*spacing-.022,z),at(z),.007,'不锈钢')
        q.solid(verts,faces,src.materials[i] if i!=11 else white,range(len(polys)))
    cloth=q.finish('J0·田径场 | 三幅旗面 · 可换',ref,(ox,oy,14.9))
    clips=fittings.finish('J0·田径场 | 旗绳与固定扣',ref,(ox,oy,14.9))
    clips['HZ2_估值']='补齐旗面与旗杆间的连接。每幅三扣为安装示意，非实测。'
    cloth['HZ2_时相']='以航拍 0138 为准，地面活动照两侧旗色对调。旗面可独立隐藏。'
    # The light heads, their masts, and the equipment building remain intact.
    cut=trim(ref,lambda p,i:p.x>220)
    base=Shape()
    x,y=224.62,oy
    stone='踏步·花岗岩'
    cap='细石压条'
    light='石灰岩·浅米'
    joint='接缝'
    plate='铺装·灰石'
    # End-on stair access instead of a broad flight facing the track.
    L,W=5.66,3.48
    base.box(x,y,.019,5.13,8.59,.225,'塑胶·绛红')
    base.box(x,y,.31,W-.06,L-.06,.45,plate)
    base.box(x,y,.55,W,L,.090,stone)
    for i in range(4):
        for j in range(6):
            base.box(x+(i-1.5)*W/4,y+(j-2.5)*L/6,.633,W/4-.008,L/6-.009,.104,stone)
    for pm in (-1,1):
        for i in range(4):
            up=.13+(i+1)*(deck-.13)/4
            yy=y+pm*(L*.5+.276*(3.5-i))
            base.box(x,yy,(up+.097)*.5,2.56,.277,up-.097,stone)
            base.box(x,yy+pm*.111,up+.002,2.57,.065,.019,cap)
        xx=x+pm*(W*.5-.113)
        for i in range(5):
            yy=y+(i-2)*(L-.25)/4
            base.box(xx,yy,deck+.34,.193,.183,.68,light)
            base.box(xx,yy,deck+.692,.200,.190,.046,cap)
            base.box(xx,yy,deck+.746,.157,.152,.062,light)
            if i<4:
                span=(L-.25)/4-.18
                u=yy+(L-.25)/8
                base.box(xx,u,deck+.244,.12,span,.468,light)
                base.box(xx,u,deck+.48,.154,span,.056,cap)
                base.box(xx-pm*.066,u,deck+.248,.021,span-.12,.293,light)
        # Small returns protect both sides of the stairs.
        for side in (-1,1):
            base.box(xx-pm*.153,y+side*(L*.5-.125),deck+.233,.275,.150,.462,light)
    plinth=base.finish('J0·田径场 | 旗台 · 两端踏步与石栏',ref,(x,y,.13))
    plinth['HZ2_估值']='三视图约束。台身 5.66 × 3.48 m，不含两端踏步。栏板分缝及进深为估值。'
    rods=Shape()
    for pm in (-1,0,1):
        xx,yy=ox,oy+pm*spacing
        top=ztips[pm]
        rods.box(xx,yy,deck+.023,.31,.31,.046,plate)
        rods.rod((xx,yy,deck+.04),(xx,yy,deck+.36),.095,'不锈钢',16,.073)
        rods.rod((xx,yy,deck+.34),(xx,yy,top-.116),.058,'不锈钢',16,.034)
        rods.rod((xx,yy,top-.136),(xx,yy,top-.034),.063,'不锈钢',16,.084)
        rods.rod((xx,yy,top-.034),(xx,yy,top),.084,'不锈钢',16,.042)
    poles=rods.finish('J0·田径场 | 三杆 · 中高侧低',ref,(ox,oy,deck))
    poles['HZ2_估值']='三视图相邻间距约 1.56 m，绝对高程受草地基面影响。'
    return dict(retired=bad.name,retained=good.name,original_vertices_removed=cut,
                base_m=[L,W],pitch_m=spacing,pole_top_m=list(ztips.values()),
                new=[o.name for o in (cloth,plinth,poles,clips)])

def apply():
    return east_field()
