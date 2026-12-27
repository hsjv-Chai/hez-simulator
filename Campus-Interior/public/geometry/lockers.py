# SPDX-License-Identifier: GPL-3.0-or-later
"""Rear wall of the Zhongyun classroom. Local photo evidence controls the count.
The cabinet, panel sizes and elevations are explicitly adjustable approximations.
"""
from roomkit import *
import json
from pathlib import Path

PITCH=.415
CENTRE=Y+.174
CASE_W=13*PITCH
CASE_H=1.131
CASE_D=.548
PLINTH=.108
BACK=X0+.038
FRONT=BACK+CASE_D
LEFT=CENTRE-CASE_W*.5
TOP=FLOOR+CASE_H
LOW=FLOOR+1.173
BW=4.205
BH=1.248
AXIS=Y+.039
U=LOW+BH

def serial(sh,n,x,y,z,ink):
    glyphs=('abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg')
    for k,digit in enumerate(f'{n:03}'):
        y1=y+(k-1)*.0112
        for i,(a,b)in enumerate(((0,1),(1,.5),(1,-.5),(0,-1),(-1,-.5),(-1,.5),(0,0))):
            if 'abcdefg'[i]not in glyphs[int(digit)]:continue
            w,h=(.00128,.00674)if a else (.0066,.00130)
            sh.box(x,y1+a*.00399,z+b*.00803,.0007,w,h,ink)

def lockers(r):
    m=r.m;plinth=m['浅灰铁'];green=m['墨绿柜边']
    w=CASE_W;ys=CENTRE;x=BACK+CASE_D/2;z=FLOOR
    case=Part()
    case.box(x-.014,ys,z+PLINTH/2,CASE_D-.046,w-.022,PLINTH,plinth)
    case.box(BACK+.007,ys,z+(CASE_H+PLINTH)/2,.014,w,CASE_H-PLINTH,plinth)
    # The vertical and horizontal case pieces do not span the door front.
    dy=.013;topH=.018
    step=(CASE_H-PLINTH-topH)/3
    for j in range(14):
        y=LEFT+PITCH*j
        case.box(x-.004,y,z+PLINTH+step*1.5,CASE_D-.020,dy,step*3,green)
    for row in range(4):
        H=TOP-topH-row*step
        if row==0:
            case.tile((x+.01,ys,H+topH/2),(1,0,0),(0,1,0),CASE_D+.029,w+.035,topH,plinth,.006)
        else:
            for i in range(13):case.box(x-.004,LEFT+(i+.5)*PITCH,H+.006,CASE_D-.021,PITCH-dy,.012,plinth)
    r.emit(case,'后墙 | 十三列钢柜与底座',6,(x,ys,z),tag='门号按现场可读序列，从靠后门的一列自上向下。')
    for i in range(13):
        y=LEFT+(i+.5)*PITCH
        for j in range(3):
            n=i*3+j+1
            c=Part()
            H=TOP-topH-step*(j+.5)
            x0=FRONT+.001
            c.plate(x0,y,H,PITCH-.0045,step-.0045,.020,m['薄荷柜门'],.005)
            # The folded rim and the recessed pull are separate solids.
            c.edge(x0-.014,y,H,PITCH-.031,step-.025,.009,.009,green)
            py=y-PITCH*.326
            c.plate(x0+.0125,py,H-.004,.060,.082,.005,m['奶白搪瓷'],.005)
            c.plate(x0+.016,py,H-.006,.040,.057,.003,m['孔内暗影'],.003)
            c.box(x0+.0184,py,H+.016,.003,.037,.009,m['反光铝'])
            c.disk(x0+.020,py,H,.0083,.005,m['反光铝'],12)
            c.box(x0+.0234,py,H,.002,.002,.009,m['孔内暗影'])
            for side in (-1,1):
                c.box(x0+.011,py+side*.028,H-.006,.004,.003,.073,m['反光铝'])
                c.box(x0-.018,y+PITCH*.5-.0155,H+side*step*.33,.024,.015,.042,m['反光铝'])
            hz=H+step*.375
            c.plate(x0+.0115,py,hz,.077,.033,.003,m['纸卡'],.002)
            serial(c,n,x0+.0135,py,hz,m['小黑字'])
            o=r.emit(c,'后墙 | 储物柜门 %03d'%n,6,(x0+.008,y+PITCH*.5-.002,H))
            o['格号']=n
            o['转轴']='门在右侧铰接，局部 +Z 轴正转开启。'
            o.lock_location=(True,True,True)
            o.lock_rotation=(True,True,False)
            o.lock_scale=(True,True,True)
            limit=o.constraints.new('LIMIT_ROTATION')
            limit.name='右铰开合 0° 到 90°'
            limit.owner_space='LOCAL';limit.use_limit_z=True
            limit.min_z=0.;limit.max_z=pi/2
            limit.use_transform_limit=True
    return dict(columns=13,rows=3,doors=39,width=round(w,4),pitch=PITCH,height=CASE_H,depth=CASE_D)

def motto(r):
    """Extrude an outlined inscription. There are no runtime fonts or bitmaps."""
    src=json.loads(Path(__file__).with_name('motto.json').read_bytes())
    assert src['text']=='行则将至做则必成'
    c=Part();m=r.m
    y=AXIS;z=U+.637
    for h in (-.164,.164):
        c.box(X0+.0044,y,z+h,.0088,BW-.175,.041,m['烟灰钢'])
    c.plate(X0+.028,y,z,BW+.032,.513,.040,m['暗银白'],.008)
    c.box(X0+.049,y,z+.252,.021,BW+.055,.019,m['反光铝'])
    for i,letter in enumerate(src['contours']):
        yc=y+(i-3.5)*.457+(.113 if i>=4 else -.113)
        # A small pale backing remains visible below and to the right.
        for x,t,dy,dz,mat in [(X0+.047,.005,.010,-.012,m['纸卡']),(X0+.052,.011,0.,0.,m['朱漆字'])]:
            for points,sides,triangles in letter:
                n=len(points);s=.364/src['em']
                vs=[(u,yc+dy+v*s,z+dz+w*s)for u in (x,x+t)for v,w in points]
                fs=[tuple(reversed(f))for f in triangles]+[tuple(n+k for k in f)for f in triangles]+[(a,b,b+n,a+n)for a,b in sides]
                c.solid(vs,fs,mat)
    r.emit(c,'后墙 | 行则将至　做则必成',4,(X0,y,z),False,
           '实拍八字，使用马善政毛笔楷书的轮廓近似原字形。')
    return src['text']

def boards(r):
    m=r.m
    x=X0+.006;y=AXIS;z=(U+LOW)/2
    c=Part()
    # The lower wall trim runs at z=5.819. The battens bridge that
    # projection and reach the wall at two unobstructed heights.
    for level in (z-.434,z+.434):
        c.box(X0+.0059,y,level,.0118,BW-.096,.054,m['烟灰钢'])
    c.plate(x+.026,y,z,BW,BH,.042,m['板面绿'],.012)
    c.edge(x+.047,y,z,BW+.018,BH+.014,.023,.021,m['烟灰钢'])
    c.box(x+.068,y,LOW-.009,.118,BW+.036,.017,m['反光铝'])
    c.box(x+.122,y,LOW+.002,.010,BW+.036,.01,m['反光铝'])
    # Only the wall furniture is replicated. Leave worn chalk drawings and personal data out.
    for sign,w in ((-1,1.327),(1,1.284)):
        mid=y+sign*(BW/2+w/2+.009)
        for level in (z-.434,z+.434):
            c.box(X0+.0053,mid,level,.0106,w-.096,.054,m['烟灰钢'])
        c.plate(x+.024,mid,z,w,BH,.040,m['公告绿'])
        c.edge(x+.046,mid,z,w,BH,.022,.023,m['边框红']if sign<0 else m['烟灰钢'])
        c.plate(x+.047,mid,z,w-.117,BH-.25,.003,m['纸卡'],.006)
        c.plate(x+.050,mid,z+.014,w-.20,BH-.425,.002,m['卡纸蓝'])
        for u in (-1,1):
            for v in (-1,1):
                c.disk(x+.05,mid+u*(w/2-.075),z+v*(BH/2-.14),.009,.006,m['旧铜细边'],8)
    r.emit(c,'后墙 | 黑板、粉笔槽与地图栏',4,(x,y,z),tag='留空版心，未复制班级板画、地图和校内个人信息。')
    c=Part();dh=.308
    for j in range(8):
        yi=y+(j-3.5)*BW/8;w=BW/8-.042
        hi=U+.027+dh/2
        c.box(X0+.0066,yi,hi+.075,.0132,w-.086,.039,m['烟灰钢'])
        c.plate(x+.017,yi,hi,w,dh,.021,m['证书衬底'],.003)
        c.edge(x+.023,yi,hi,w+.006,dh+.006,.025,.013,m['旧铜细边'])
        c.plate(x+.028,yi,hi,w-.063,dh-.062,.003,m['纸卡'])
        c.edge(x+.030,yi,hi,w-.074,dh-.072,.002,.003,m['证书衬底'])
    r.emit(c,'后墙 | 八联奖框',4,(x,y,U+.19))
    return dict(award_frames=8,writing_surface=[BW,BH],sign=motto(r))

def aircon(r):
    """Face into the room. The two visible sides alternate across the three views."""
    c=Part();case=r.m['奶白搪瓷'];silver=r.m['暗银白'];dark=r.m['烟灰钢']
    z=FLOOR;w=.590;d=.350;h=1.950
    yaw=math.radians(-34.0);cs,sn=math.cos(yaw),math.sin(yaw)
    # Leading vertical strips in metres from the rear wall and lateral centre.
    tx=X0+.802;ty=Y+3.239
    cx=tx-(d*.5+.020)*cs;cy=ty-(d*.5+.020)*sn
    f=cx+d*.5
    c.box(cx,cy,z+.042,d-.026,w-.030,.084,dark)
    c.tile((cx,cy,z+.836),(1,0,0),(0,1,0),d,w,1.516,case,.016)
    c.tile((cx-.021,cy,z+1.767),(1,0,0),(0,1,0),d-.044,w,.366,case,.015)
    c.plate(f-.015,cy,z+1.771,w-.032,.35,.065,silver,.008)
    c.plate(f+.015,cy,z+1.772,w-.049,.331,.013,dark,.005)
    for j in range(7):
        c.tile((f+.025,cy,z+1.624+j*.047),(0,1,0),(-.696,0,.718),
               w-.052,.052,.011,case)
    for s in (-1,1):
        c.plate(f,cy+s*(w/2-.015),z+1.767,.030,.366,.047,case,.006)
    c.plate(f+.011,cy,z+1.932,w-.035,.033,.027,case,.005)
    c.plate(f+.005,cy,z+1.419,.096,.139,.011,silver,.007)
    c.plate(f+.013,cy,z+1.437,.071,.061,.006,r.m['墨黑屏'],.004)
    for i in range(3):
        c.disk(f+.016,cy+(i-1)*.022,z+1.379,.006,.006,silver,10)
    for s in (-1,1):
        for i in range(17):
            c.box(cx-.083,cy+s*(w/2+.001),z+.125+i*.021,.127,.002,.008,silver)
    c.box(cx-.008,cy,z+h-.009,d-.032,w-.01,.018,silver)
    # A rigid rotation keeps the grille and front controls in the same local axes.
    def rotated(p):
        x,y,h=p
        return (cx+(x-cx)*cs-(y-cy)*sn,cy+(x-cx)*sn+(y-cy)*cs,h)
    c.verts=[rotated(p)for p in c.verts]
    # Only the case is rotated. The outlet remains on the rear wall.
    sy=Y+3.346
    c.plate(X0+.020,sy,z+.34,.043,.048,.014,case,.005)
    lead=rotated((cx-d/2+.004,cy-.144,z+.30))
    c.line([lead,(lead[0]-.038,lead[1]+.01,z+.272),
            (X0+.118,sy+.013,z+.255),(X0+.058,sy,z+.30),
            (X0+.025,sy,z+.34)],.007,silver)
    o=r.emit(c,'北窗后角 | 柜式空调及七道风叶',3,(cx,cy,z),
             tag='三张后墙照可见风口两边的侧面宽度变化。以储物柜为参照，向教室中央转约 34 度。')
    return dict(name=o.name,height=h,width=w,depth=d,yaw_deg=-34.,
                front_axis_m=[.802,3.239],socket_y_m=round(sy,5))

def apply(room):
    cabinet=lockers(room)
    artwork=boards(room)
    ac=aircon(room)
    for name in ('24 后排 · 资料柜','24 后墙 · 软木板与留空栏','剖 · 24 后墙 · 软木板与留空栏',
                 '24 窗台侧 · 盆栽','24 壁挂内机 · 外接管道'):
        room.discard(d.objects[name])
    return dict(storage=cabinet,backwall=artwork,conditioner=ac)
