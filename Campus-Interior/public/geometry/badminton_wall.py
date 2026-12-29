# SPDX-License-Identifier: GPL-3.0-or-later
"""Long wall, short return, curtain tracks and the retained pool details."""
from math import pi,sin,cos,exp
from kit import Shape,material
import hall_current as h
from hall_current import _block, DECK, MAT
from badminton_courts import bevel

# The western brick piers and the spacing come from the existing exterior.
# Heights below follow the indoor view. The low lights reach down to the two gates.
BAYS=tuple(198.723+7.40395*i for i in range(6))
SHORT=((68.86,72.62),(73.34,77.08),(77.82,81.895))
GATES=((196.81,200.73),(233.49,237.88))
SILL=1.227
HEAD=5.657
CORNICE=6.708
TRANSOM=8.454


def _rect(a,north,t,T,u,U,z,Z,mat):
    if north:
        _block(a,u,U,t,T,z,Z,mat)
    else:
        _block(a,t,T,u,U,z,Z,mat)


def _pane(a,k,lo,hi,z,Z,n=5,north=False,upper=False,door=None,at=None):
    # Separate panes, jambs, opening lights, horizontal top vents and sill.
    if at is None:
        at=239.91 if north else 57.875
    steel=k['窗钢']
    def strip(u,v,w,t,mat=steel,depth=.102,offset=0):
        _rect(a,north,at+offset-depth/2,at+offset+depth/2,u,v,w,t,mat)
    strip(lo,hi,Z-.083,Z)
    if door:
        l,r=door
        strip(lo,l,z,SILL,k['暖灰墙脚'],.277)
        strip(r,hi,z,SILL,k['暖灰墙脚'],.277)
        strip(lo,l,SILL-.073,SILL,steel,.334)
        strip(r,hi,SILL-.073,SILL,steel,.334)
        strip(l,r,z,z+.014,k['钢架'],.145)
        vertical=[lo,l,(l+r)/2,r,hi]
    else:
        strip(lo,hi,z,z+.063,steel,.345)
        vertical=[lo+(hi-lo)*j/n for j in range(n+1)]
    for j,p in enumerate(vertical):
        bot=2.481 if door and j==2 else SILL if door and j in (0,4) else z+.013
        strip(max(lo,p-.026),min(hi,p+.026),bot,Z-.083)
    rails=[Z-.47] if upper else [2.446,3.77,4.610]
    if north and not upper:
        rails=[2.39,3.40,4.45]
    if door:
        for l,r in (door,):
            for pos in (l+.916,(l+r)/2+.933):
                if l+.13<pos<r-.13:
                    strip(pos-.019,pos+.019,2.48,Z-.086)
    if not upper:
        rails+=[Z-.779,Z-.577,Z-.389,Z-.202]
    for h0 in sorted(rails):
        if h0<z+.12 or h0>Z-.13:
            continue
        thick=.061 if h0==2.446 or h0==2.39 else .042 if h0<Z-.82 else .020
        strip(lo+.026,hi-.026,h0-thick*.5,h0+thick*.5,steel,.056)
    for j,(l,r) in enumerate(zip(vertical,vertical[1:])):
        bot=(2.479 if j in (1,2) else SILL) if door else z+.064
        strip(l+.026,r-.026,bot,Z-.083,'室内 · 玻璃',.008,-.015 if not north else .015)
    if door:
        l,r=door
        for pos in (l,r):
            strip(pos-.029,pos+.029,z,2.48,steel,.152)
        strip(l,r,2.474,2.52,steel,.134)


def windows_for_hall(b):
    k=b.col
    spans={}
    def store(src,shape,span,label):
        b.hull.objects.unlink(b.old.objects[src])
        name='场馆窗 · '+label
        obj=b.add('窗洞',name,shape,outer=True,
                  note='保留既有外墙坐标。窗台和帘顶按入口、旧水深牌与黑屏的投影估算。')
        obj['HZ2_基准']=src
        b.labels['窗洞']['before'].append(src)
        spans[src]=span
    for i,y in enumerate(BAYS):
        start=max(y-3.298,195.71)
        end=y+3.298
        gate=GATES[0] if not i else GATES[1] if i==5 else None
        for upper in (0,1):
            part=Shape()
            if upper:
                z,Z=CORNICE,TRANSOM
            else:
                z,Z=DECK if gate else SILL,HEAD
            _pane(part,k,start,end,z,Z,n=6,upper=upper,door=gate if not upper else None)
            store(h.WEST[10-2*i+upper],part,(start,end,z,Z),f'西 {i+1} '+('高' if upper else '低'))
    # Keep the outer pier strips intact. The upper windows behind the north-west
    # equipment bay remain visible only through the high return.
    openings=((83.998,88.229,6.566,9.303),(77.82,81.895,1.169,7.687),
              (73.34,77.08,1.169,7.687),(68.86,72.62,1.169,7.687),
              (58.376,62.546,6.584,9.302))
    for no,(src,span) in enumerate(zip(h.NORTH,openings)):
        a=Shape()
        lo,hi,z,Z=span
        if no in (0,4):
            _pane(a,k,*span,3,north=True,upper=True)
        else:
            _pane(a,k,lo,hi,z,5.193,4,north=True)
            _rect(a,True,239.74,240.104,lo,hi,5.193,6.093,k['米灰内墙'])
            _pane(a,k,lo,hi,6.093,Z,4,north=True,upper=True)
        store(src,a,span,f'北 {5-no}')
    a=Shape()
    spans['return']=(66.32,68.21,5.94,8.19)
    _pane(a,k,*spans['return'],3,north=True,upper=True)
    b.add('窗洞','转角两层窄窗',a,(67.22,239.82,6.0),outer=True)
    # Previous exterior-sill strips penetrated both new folding gates.
    plinth=Shape()
    for lo,hi in ((195.26,GATES[0][0]),(GATES[0][1],GATES[1][0]),(GATES[1][1],240.104)):
        _block(plinth,57.643,57.8,lo,hi,.062,.94,'深色烤漆')
        _block(plinth,57.605,57.796,lo,hi,.94,1.026,'压顶·银灰')
    for lo,hi in GATES:
        _block(plinth,57.412,58.02,lo,hi,.075,DECK,k['石面'])
        _block(plinth,57.238,57.412,lo,hi,.067,.138,k['石面'])
        _block(plinth,57.435,57.459,lo,hi,DECK,DECK+.003,k['灰框'])
    b.add('窗洞','门洞两侧墙裙与压顶',plinth,(57.7,209.,DECK),outer=True,
          note='沿两处可见落地门中断旧连续墙裙，继承墙裙外缘和压顶高度。')
    return spans


def _gate(b,index):
    a=Shape()
    k=b.col
    lo,hi=GATES[index]
    x=58.025
    for u in (lo,hi,(lo+hi)/2):
        a.box(x,u,1.342,.067,.052,2.225,k['窗钢'])
    for z in (.25,2.427):
        a.box(x,(lo+hi)/2,z,.07,hi-lo,.045,k['窗钢'])
    count=26 if not index else 30
    pitch=(hi-lo)/count
    for j in range(1,count):
        a.box(x,lo+pitch*j,1.332,.032,.024,2.154,k['铁花'])
    # Three horizontal bands of alternating links with exposed knuckles.
    for i in range(count):
        u=lo+i*pitch
        for z in (.645,1.345,2.024):
            for sign in (-1,1):
                depth=x+.019*sign
                a.rod((depth,u,z-sign*.144),(depth,u+pitch,z+sign*.144),
                      .010,k['铁花'],6)
            a.rod((x+.019,u+pitch*.5,z),(x+.045,u+pitch*.5,z),.018,k['接口'],8)
    for off in (-.052,.052):
        yc=(lo+hi)*.5+off
        a.rod((58.095,yc,1.092),(58.095,yc,1.426),.012,k['灰框'],8)
        for z in (1.109,1.41):
            a.rod((58.037,yc,z),(58.095,yc,z),.011,k['灰框'],8)
    b.add('西门',('南端' if index==0 else '远端')+'菱格伸缩门',a,
          (x,lo,.222),note='照片中的交叉杆与下轨。按拍摄时闭合状态复原，保留独立西门通行。')


def _pleat(a,k,at,start,end,base,top,north=False,shade=False,gather=0,seed=0.):
    # A single continuous double-sided fabric skin. Each pleat changes depth
    # toward the hem and receives a small lateral pull near the curtain tie.
    amp=.046 if not shade else .022
    waves=max(4,round((end-start)/(.181 if shade else .146)))
    cols=waves*6
    rows=12 if gather else 5
    verts=[]
    faces=[]
    for side in (0,1):
        for j in range(rows+1):
            t=j/rows
            cinch=exp(-((t-.242)/.215)**2)
            for i in range(cols+1):
                s=i/cols
                phase=2*pi*s*waves+.326*sin(23*s+seed)+.38*sin(8*s+seed+4*t)
                u=start+s*(end-start)
                pull=(s if gather<0 else 1-s)*gather
                u+=pull*(.29*cinch+.36*(1.-t))
                h=base+(top-base)*t
                h+=.017*(1.-t)*sin(phase+1.34*seed)+.003*sin(s*9)
                v=at+amp*(.88*cos(phase)+.18*cos(2*phase)+.33*sin(7*s+3*t))
                v+=side*.005
                verts.append((u,v,h) if north else (v,u,h))
    def ix(l,j,i):return (l*(rows+1)+j)*(cols+1)+i
    for j in range(rows):
        for i in range(cols):
            for l in (0,1):
                face=(ix(l,j,i),ix(l,j,i+1),ix(l,j+1,i+1),ix(l,j+1,i))
                faces.append(face if l else face[::-1])
    smooth=range(len(faces))
    for i in range(cols):
        faces.append((ix(0,0,i),ix(0,0,i+1),ix(1,0,i+1),ix(1,0,i)))
        faces.append((ix(0,rows,i+1),ix(0,rows,i),ix(1,rows,i),ix(1,rows,i+1)))
    for j in range(rows):
        faces.append((ix(0,j+1,0),ix(0,j,0),ix(1,j,0),ix(1,j+1,0)))
        faces.append((ix(0,j,cols),ix(0,j+1,cols),ix(1,j+1,cols),ix(1,j,cols)))
    if north:
        faces=[f[::-1]for f in faces]
    a.solid(verts,faces,k['高帘' if shade else '布帘'],smooth)


def _curtains(b):
    k=b.col
    rails=Shape()
    draw=((1.05,.941),(1.755,2.35),(1.29,1.842),(1.29,1.45),(2.071,1.52),(1.67,1.69))
    for i,y in enumerate(BAYS):
        left=max(195.71,y-3.298)
        right=y+3.298
        f=Shape()
        # The upper drape closes almost the entire bay. Leave a small uneven
        # slit where daylight is visible in the fourth opening.
        _pleat(f,k,58.108,left+(.228 if i==3 else .017),right-.015,
               CORNICE-.009,TRANSOM-.035,shade=True,seed=i+1)
        l,r=draw[i]
        for start,end,g in ((left+.008,left+l,-.18),(right-r,right-.008,.77 if not i else .16)):
            _pleat(f,k,58.128,start,end,SILL-.015,HEAD-.051,gather=g,seed=2.*i+g)
        for z in (HEAD-.037,TRANSOM-.012):
            rails.rod((58.117,left-.026,z),(58.117,right+.026,z),.022,k['窗钢'],10)
            for pos in (left+.031,right-.031):
                rails.rod((58.,pos,z),(58.192,pos,z),.014,k['接口'],8)
        for pos in (left,right):
            rails.rod((58.117,pos-.21,7.935),(58.117,pos+.21,7.935),.017,k['窗钢'],8)
            rails.box(58.117,pos,7.935,.064,.064,.085,k['窗钢'])
        if not i:
            rails.rod((58.199,right-.375,2.318),(58.199,right+.062,2.387),.015,k['绳带'])
        b.add('内墙陈设',f'西窗褶帘 {i+1}',f,(58.11,y,1.22))
    f=Shape()
    for i,(lo,hi) in enumerate(SHORT):
        _pleat(f,k,239.578,lo+.018,hi-.018,6.082,7.66,True,True,seed=i)
        for start,end in ((lo+.01,lo+.554),(hi-1.101,hi-.016)):
            _pleat(f,k,239.565,start,end,1.166,5.128,True,gather=.11,seed=i+2)
        for z in (5.128,7.672):
            rails.rod((lo-.04,239.572,z),(hi+.04,239.572,z),.021,k['窗钢'])
            for x in (lo+.038,hi-.038):
                rails.rod((x,239.572,z),(x,239.81,z),.016,k['接口'])
    _pleat(f,k,239.566,84.04,88.20,6.578,9.213,True,True)
    b.add('内墙陈设','短墙褶帘',f,(73.,239.57,1.16))
    b.add('内墙陈设','黑色双轨与扣件',rails,(58.08,218.31,5.5))


def _screen(b):
    k=b.col
    a=Shape()
    # A shallow box, no invented graphics on the switched-off display.
    for y in (215.87,216.94,218.1):
        a.box(58.232,y,6.407,.366,.051,1.33,k['接口'])
        a.rod((58.024,y,6.958),(58.42,y,6.958),.028,k['接口'])
    for z in (4.18,6.398):
        a.box(58.406,216.95,z,.086,7.81,.079,k['接口'])
    for y in (213.367,215.87,216.944,218.1,220.46):
        a.box(58.446,y,5.32,.054,.068,2.34,k['灰框'])
    a.box(58.525,216.95,5.221,.132,8.125,2.778,k['灰框'])
    a.box(58.595,216.95,5.221,.014,7.923,2.566,k['屏面'])
    for side in (-1,1):
        a.box(58.592,216.95+side*4.003,5.221,.032,.081,2.76,k['接口'])
    obj=b.add('内墙陈设','长边黑屏和背撑',a,(58.525,216.95,5.22))
    bevel(obj,.005)


def _returns(b):
    a=Shape()
    k=b.col
    # Shallow return, projecting lintels and cupboards at the darkest corner.
    k=dict(k)
    k['米灰内墙']=material('羽馆 · 角部墙面',(.177,.177,.157),.87)
    k['暖灰墙脚']=material('羽馆 · 角部护板',(.136,.120,.097),.79)
    for y,Y in ((239.16,239.74),(237.01,237.103)):
        _block(a,58.17,68.168,y,Y,3.21,3.768,k['暖灰墙脚'])
    _block(a,58.17,68.17,237.103,239.16,3.21,3.329,k['暖灰墙脚'])
    _block(a,58.17,68.17,237.103,239.16,3.73,3.768,k['暖灰墙脚'])
    for x in (60.90,64.14,68.02):
        a.box(x,238.41,3.236,.385,2.55,6.028,k['米灰内墙'])
    # Keep the two dark slots above the return in line with the existing pier.
    for u,v in ((58.21,66.289),(66.289,68.229)):
        z=8.85 if u<60 else 5.95
        _block(a,u,v,239.385,239.74,3.768,z,k['米灰内墙'])
    _block(a,66.29,68.23,239.362,239.71,6.419,7.275,k['米灰内墙'])
    _block(a,58.211,68.207,237.083,237.194,3.768,5.625,k['暖灰墙脚'])
    for x in (58.226,68.11):
        a.box(x,238.41,4.71,.161,2.47,1.834,k['暖灰墙脚'])
    # End returns and shadow reveals link the two shallow recesses to the soffit.
    for x in (58.281,61.14,64.19,68.071):
        _block(a,x-.098,x+.098,237.143,239.390,5.615,8.895,k['米灰内墙'])
        _block(a,x-.104,x+.104,237.112,237.155,3.773,5.587,k['暖灰墙脚'])
    _block(a,58.170,68.183,237.136,239.558,5.610,5.706,k['暖灰墙脚'])
    _block(a,58.17,68.19,237.04,237.142,3.741,3.787,k['灰框'])
    _block(a,58.18,68.18,237.139,239.55,8.86,9.066,k['米灰内墙'])
    for level in (1.632,2.304):
        _block(a,58.271,68.127,239.39,239.709,level,level+.036,k['接口'])
    for z in (1.227,1.967):
        a.box(58.155,194.976,z,.166,.47,.106,k['暖灰墙脚'])
    a.box(58.091,230.72,.777,.126,1.46,.481,k['红漆'])
    a.box(58.163,230.72,.795,.023,1.366,.373,k['灰框'])
    a.box(58.181,230.72,.795,.014,1.309,.352,k['红漆'])
    a.box(58.197,230.226,.78,.021,.058,.159,k['钢架'])
    for i,lo in enumerate((195.758,202.762,210.325,217.795,225.253,232.62)):
        hi=BAYS[i]+3.282
        if i in (0,5):
            start,end=GATES[i//5]
            _block(a,58.02,58.139,lo,start,1.185,1.23,k['灰框'])
            _block(a,58.02,58.139,end,hi,1.185,1.23,k['灰框'])
        else:
            _block(a,58.02,58.139,lo,hi,1.185,1.23,k['灰框'])
    b.add('内墙陈设','角部挑梁与转角收纳间',a,(63.,238.,DECK),
          note='依据角落可见梁下暗部和高窗。梁后空间深度及其用途未经测量。')
    a=Shape()
    for i in range(3):
        cx=60.333+i*3.015
        cy=237.295-.084*i
        a.box(cx,cy,.631,2.756,.733,.569,k['排凳'])
        a.box(cx,cy,1.213,2.847,.626,.543,k['灰框'])
        for z in (.542,.983,1.481):
            a.rod((cx-1.37,cy-.39,z),(cx+1.37,cy-.39,z),.02,k['护栏'])
        for j in range(13):
            x=cx-1.226+.201*j
            a.rod((x-.108,cy-.424,.366),(x+.063,cy-.457,.827),.012,k['护栏'],8)
            a.rod((x+.063,cy-.457,.827),(x+.129,cy-.166,1.195),.012,k['护栏'],8)
        for t in (-1,1):
            a.rod((cx+1.365*t,cy-.424,.322),(cx+1.365*t,cy-.424,1.491),.028,k['护栏'])
            for u in (-1,1):
                x=cx+1.203*t
                a.rod((x,cy+.277*u-.018,MAT+.072),(x,cy+.277*u+.018,MAT+.072),.072,k['机脚'],12)
    for j in range(7):
        cx=69.34+j*1.855
        a.box(cx,239.398,.756,1.797,.095,.96,k['排凳'])
        a.box(cx,239.185,.592,1.805,.389,.074,k['排凳'])
        for off in (-.761,.761):
            a.box(cx+off,239.19,.391,.073,.38,.337,k['灰框'])
    b.add('内墙陈设','远端收拢器材及沿墙长凳',a,(64.95,236.38,DECK),
          note='轮廓按照片中远处的堆放状态示意，具体器材种类与件数待核。')


def finish(b):
    for index in range(2):
        _gate(b,index)
    _curtains(b)
    _screen(b)
    _returns(b)
    return dict(bays_west=BAYS,grilles=GATES,sill=SILL,head=HEAD,upper_band=(CORNICE,TRANSOM),
                return_bays=SHORT,display_width=8.125,display_height=2.778)
