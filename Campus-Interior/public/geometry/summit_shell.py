# SPDX-License-Identifier: GPL-3.0-or-later
"""Fork only scene 31's paths through the v1.2.0 exterior shell.

All vertex ranges below are components of the pinned campus release. Keep
the original overview and its materials untouched. Do not cut by world AABB.
"""
from math import pi
from mathutils import Vector
from kit import Shape, scene
from survey_parts import (require, beam, cuboid, place, clone, cut_components, on_master)
from summit_parts import KEY, NX, F4, TOP, BASE
from summit_hall import LEFT, RIGHT, BACK, TURN, CEIL
M=place(-35.0359,74.1042,0,pi/4)
BRICK='梯厅 · 双侧砖垛与石材基脚'
CORE='坡屋面下的双层芯墙'
JUNCTION='梯厅 · 砖柱与塔冠衔接'
GLASS='上下八行玻璃 · 上行浅背衬和下部蓝绿带'
SKY='顶层衬板 · 浅色板底和周边槽'
APRON='折返梯 · 中间休息平台'
STAIR='折返梯 · 4 至 5 层'
BLIND='梯间 · 顶层加高窗'
APR_ROOF='屋顶 · 分格平屋面与两侧天沟'
LOWER='折返梯 · 3 至 4 层'
PANEL='背墙 · 双格高窗与石材窗台'
FRONT='梯厅 · 正面窗楣与墙内衬'
GRID='幕墙 · 竖框、腰线与中间横格'
EAVES='四道宽檐与四道上檐 · 分段压边'
HOUSE='架空主梁与背墙'
SOCKETS='十跨凹窗 · 白框玻璃扇与侧壁'
OLD_GUARDS=('护栏.350','护栏.351')
OMIT=(STAIR,PANEL,GLASS,'北面下格 · 菱形透空细网','上层 · 浅色斜挡板与扶手',
      *OLD_GUARDS,*(f'铝合金窗组.{i}' for i in range(2530,2540)))
THIRD,HALF,SHIFT=8.543,10.333,4.109
RETURN=('未摄的三至四层回程仅在 31 内做衔接试配。保留下跑，调整半层高度，把上跑平移至廊后，'
        '从木格栅端返回。此处和 43 的截面均非现场测绘。')
GROUP='外皮衔接'

def deform(ob,count,start,end,func):
    require(len(ob.data.vertices)==count,ob.name+' source changed')
    t=M.inverted()@ob.matrix_world
    back=t.inverted()
    for v in list(ob.data.vertices)[start:end]:
        pt=t@v.co
        v.co=back@Vector(func(pt.x,pt.y,pt.z))
    ob.data.update()

def _return(st,p,items):
    # Keep all 24 original tread meshes. The former last flight passed
    # through the sofa. Its landing is deliberately separate from scene 43.
    lower=clone(LOWER,KEY+'原三至四层梯试配')
    deform(lower,2312,0,1156,lambda x,y,z:
           (x,y,THIRD+(z-THIRD)*(HALF-THIRD)/(10.558-THIRD)))
    deform(lower,2312,1156,2312,lambda x,y,z:
           (x,y+SHIFT,F4+(z-F4)*(F4-HALF)/(F4-10.558)))
    lower['HZ2_依据']=RETURN
    items[LOWER]=lower
    rail=clone('护栏.348',KEY+'半平台栏头回接')
    deform(rail,48,0,48,lambda x,y,z:(x,y,z+HALF-10.5582))
    items['护栏.348']=rail
    g=Shape()
    # Mid landing, rear landing and its turn. Extend the screen wall to
    # the original lower run without touching the outside gallery.
    cuboid(g,-3.079,-2.691,HALF-.184,-1.674,4.507,HALF,p['granite'])
    cuboid(g,1.708,BACK,F4-.156,RIGHT,4.507,F4,p['wax'])
    cuboid(g,-1.674,2.893,THIRD-.157,1.708,4.533,THIRD,p['granite'])
    cuboid(g,-3.114,-2.673,THIRD,-3.047,4.569,F4-.119,p['plaster'])
    cuboid(g,-3.114,4.497,THIRD,RIGHT+.076,4.625,F4-.118,p['plaster'])
    cuboid(g,1.671,4.497,F4-.119,RIGHT,4.625,CEIL,p['plaster'])
    cuboid(g,RIGHT,3.961,F4-.139,RIGHT+.101,4.525,CEIL,p['plaster'])
    cuboid(g,1.659,BACK,CEIL,RIGHT,4.587,CEIL+.169,p['plaster'])
    cuboid(g,1.658,BACK+.092,THIRD,RIGHT,3.008,F4-.147,p['plaster'])
    cuboid(g,-1.616,-1.12,THIRD,-1.547,2.94,F4-.122,p['plaster'])
    cuboid(g,-1.569,2.916,THIRD,1.699,2.979,F4-.143,p['plaster'])
    for h in (.064,1.216):
        g.box((1.68+RIGHT)/2,4.483,F4+h,RIGHT-1.68,.034,.109 if h<1 else .029,p['plinth'])
    # Open landing beneath the old shell. Keep a clear return around the posts.
    # The preceding stair arrives on the other side of the centre rail.
    # Continue the stone across the full turn and return the side guard.
    cuboid(g,2.1,-3.105,THIRD-.195,3.119,.622,THIRD+.0003,p['granite'])
    cuboid(g,2.068,-3.102,THIRD,3.111,-2.994,THIRD+.012,p['granite'])
    for z in (.071,1.016):
        g.box(2.535,-2.395,THIRD+z,.991,.044,.045,p['post'])
    for i in range(8):
        g.box(2.069+i*.128,-2.395,THIRD+.524,.018,.018,1.045,p['post'])
    cuboid(g,-3.075,-2.737,HALF,-1.603,-2.674,F4-.143,p['plaster'])
    cuboid(g,-1.67,.612,THIRD,2.069,.744,F4-.141,p['plaster'])
    st.add(GROUP,'三至四层试接段',g,note=RETURN,master=True)

def _brick(st,p,items):
    pier=clone(BRICK,KEY+'原砖垛饰带')
    brick=pier.data.materials[0]
    cut_components(pier,[*range(32),*range(72,80),*range(120,152)],152)
    items[BRICK]=pier
    g=Shape()
    for i in (-1,1):
        l,r=sorted((i*3.375,-1.996 if i<0 else 2.004))
        L,R=sorted((i*3.375,i*3.193))
        if i<0:
            cuboid(g,l,-3.375,1.494,r,3.375,9.959,brick)
        else:
            cuboid(g,l,-3.375,1.494,r,3.375,8.348,brick)
            cuboid(g,3.055,-3.375,8.348,r,3.375,9.959,brick)
            cuboid(g,l,-3.375,8.348,3.055,-3.093,9.959,brick)
            cuboid(g,l,.611,8.348,3.055,3.375,9.959,brick)
        cuboid(g,L,-3.375,9.959,R,3.375,F4-.146,brick)
        cuboid(g,L,-3.375,F4-.146,R,.718,16.172,brick)
        cuboid(g,L,-3.375,16.172,R,3.375,20.544,brick)
        cuboid(g,l,-3.375,9.956,r,-3.26,20.544,brick)
        cuboid(g,l,-3.257,9.921,r,-3.119,F4,p['plaster'])
    cuboid(g,-1.996,-3.375,18.495,2.004,-3.238,20.544,brick)
    # Brick returns seen on the roof side. Keep the whole gate rebate open.
    for l,r in ((-3.375,-2.775),(-1.823,3.375)):
        cuboid(g,l,3.337,16.594,r,3.377,20.544,brick)
    cuboid(g,-2.775,3.337,BASE+2.825,-1.823,3.377,20.544,brick)
    st.add(GROUP,'砖垛背面和过梁',g,master=True)
    trim=clone(FRONT,KEY+'旧窗楣与下部衬板')
    deform(trim,32,24,32,lambda x,y,z:(x,y,min(8.394,z)))
    items[FRONT]=trim

def _roof(st,p,items):
    # Two low steps reach a weathered flat terrace through the gate. The
    # former centre strip was a metre *above* its sill. Lower this inset
    # alone; leave both roof wings, the gutter and exterior views intact.
    from summit_gate import LEDGE
    patch=clone(APR_ROOF,KEY+'门外原铺砖降板')
    shift=17.9082-(BASE+LEDGE-.013)
    deform(patch,2688,1944,2352,lambda x,y,z:(x,y,z-shift))
    patch['HZ2_依据']='拉闸外可见平屋面。仅调整原中间铺砖至门槛下，屋面高差和侧缘待复核。'
    items[APR_ROOF]=patch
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
                t.x=-3.322
                v.co=inv@t
        cuboid(add,3.322,y,z,X,Y,H,core.data.materials[0])
        if Y>11.08:
            cuboid(add,-3.322,11.08,z,3.322,Y,H,core.data.materials[0])
    for y in (-3.353,3.353):
        add.box(y,7.228,17.364,.062,7.74,1.114,p['putty'])
        add.box(y,7.226,17.91,.083,7.755,.06,p['alum'])
    add.box(0,11.063,17.48,6.646,.066,1.328,p['putty'])
    core.data.update()
    items[CORE]=core
    st.add(GROUP,'邻屋墙芯回接',add,master=True)

def _house(st,p,items):
    shell=clone(HOUSE,KEY+'原墙身后片')
    brick=shell.data.materials[0]
    # An opaque rectangular core across both landings. Keep the rear intact.
    deform(shell,1700,0,8,lambda x,y,z:(x,max(y,4.623),z))
    deform(shell,1700,24,32,lambda x,y,z:(x,y,min(z,F4-.152)))
    deform(shell,1700,220,228,lambda x,y,z:(x,min(-.573,y),z))
    # Upper brick course across the transoms. Retain its exterior face.
    deform(shell,1700,228,236,lambda x,y,z:(x,min(-.511,y),z))
    items[HOUSE]=shell
    g=Shape()
    # Refill only the non-walkable cheeks. Keep the corridor light wells.
    cuboid(g,-35.745,.3177,6.776,7.768,4.624,8.366,brick)
    for l,r in ((-35.745,-3.33),(3.317,7.768)):
        cuboid(g,l,.3177,8.366,r,4.624,F4-.133,brick)
    cuboid(g,-35.745,.3177,F4-.133,LEFT-.08,4.624,16.658,brick)
    cuboid(g,LEFT+2.117,BACK+.129,F4-.133,-3.332,4.624,16.658,brick)
    cuboid(g,-34.001,3.88,F4-.133,LEFT+2.12,4.624,16.658,brick)
    cuboid(g,RIGHT+.087,.3177,F4-.133,7.768,4.624,16.658,brick)
    cuboid(g,-35.745,.3177,16.369,-3.328,4.624,16.658,brick)
    cuboid(g,3.324,.3177,16.369,7.768,4.624,16.658,brick)
    cuboid(g,-3.328,3.35,16.352,3.328,4.624,16.658,brick)
    for x,X in ((3.327,3.501),(5.644,7.768)):
        cuboid(g,x,-1.53,F4-.16,X,-.514,15.86,brick)
    cuboid(g,3.5,-1.53,F4-.159,5.644,-.514,13.48,brick)
    cuboid(g,3.5,-1.53,15.349,5.644,-.514,15.858,brick)
    st.add(GROUP,'原翼楼墙体及回边',g,master=True)
    bays=clone(SOCKETS,KEY+'原十跨外窗座')
    for i in range(10):
        # Retain stone sills and the external brick blades.
        deform(bays,736,i*72+16,i*72+40,lambda x,y,z:(x,min(-.541,y),z))
    cut_components(bays,[i*72+j for i in range(10) for j in range(40,48)],736)
    items[SOCKETS]=bays

def connect(st,p):
    items={n:None for n in OMIT}
    _brick(st,p,items)
    _roof(st,p,items)
    # The upper transoms occupy the upper outer rings' place, not a second
    # rank behind them. Retain the coping and all four projecting sills.
    # Only the top projecting sill follows the underside of the ring beam.
    crown=clone(EAVES,KEY+'四道下檐与顶压边')
    deform(crown,2560,960,1280,lambda x,y,z:(x,y,z+.302))
    cut_components(crown,range(1280,2304),2560)
    items[EAVES]=crown
    _house(st,p,items)
    _return(st,p,items)
    for name,label,count,indices in (
            (GRID,'首层至三层竖框',704,range(516,688)),
            (BLIND,'保留旧梯窗顶压条',144,range(136)),
            (JUNCTION,'旧塔檐口',48,range(32)),
            (SKY,'顶格压边',120,[*range(8),*range(40,120)]),
            (APRON,'原三层以下休息平台',384,[*range(192,352),*range(368,384)])):
        ob=clone(name,KEY+label)
        cut_components(ob,indices,count)
        items[name]=ob
    return on_master(items)
