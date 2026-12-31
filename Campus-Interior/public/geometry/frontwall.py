# SPDX-License-Identifier: GPL-3.0-or-later
"""Front wall, sliding writing surfaces and teaching console of the sample room."""
from roomkit import *

HALF=2.667
CY=Y+.076
LOW=FLOOR+1.194
TOP=LOW+1.343
MID=(LOW+TOP)/2
DECK=4.70223

def teaching_wall(r):
    m=r.m;green=m['公告绿'];rail=m['奶白搪瓷'];black=m['烟灰钢'];ink=m['墨黑屏']
    c=Part()
    start=FLOOR+.943
    height=7.951-start
    back=X1-.04
    for h in (start+.148,6.657,7.795):
        c.box(X1-.010,CY,h,.020,6.98,.048,black)
    c.plate(back,CY,(start+7.951)/2,7.192,height,.041,green,.006)
    c.edge(back-.022,CY,(start+7.951)/2,7.192,height,.026,.025,black)
    c.box(back-.036,CY,start+.009,.032,7.19,.025,black)
    # The upper strip belongs to the full wall only, so it must follow the same
    # oblique cut as the other room fixtures rather than an arbitrary flat cap.
    o=r.emit(c,'前墙 | 绿色衬墙和腰线',4,(back,CY,start),False)
    r.cut.objects.link(o)
    x=X1-.088
    c=Part()
    for h in (LOW+.167,TOP-.167):
        c.box(X1-.0664,CY,h,.0118,2*HALF-.16,.049,rail)
    c.plate(x,CY,MID,2*HALF,TOP-LOW,.032,m['绿板粉尘'],.013)
    c.edge(x-.016,CY,MID,2*HALF+.029,TOP-LOW+.029,.028,.033,rail)
    for side in (-1,1):
        c.box(x-.035,CY+side*1.018,MID,.04,.030,TOP-LOW-.048,rail)
        zh=MID+side*((TOP-LOW)/2-.001)
        c.box(x-.073,CY,zh,.128,2*HALF+.033,.031,rail)
        for j in (0,1):
            c.box(x-.122+j*.044,CY,zh-side*.019,.012,2*HALF+.026,.009,black)
    c.plate(x-.044,CY,MID,2.010,1.241,.051,m['讲台深灰'],.033)
    c.plate(x-.073,CY,MID+.010,1.926,1.130,.009,ink,.015)
    c.box(x-.078,CY,MID-.591,.01,.81,.018,black)
    c.disk(x-.08,CY-.918,MID-.581,.005,.006,m['边框红'],8)
    c.box(x-.105,CY,LOW-.029,.171,2*HALF+.035,.015,m['反光铝'])
    c.box(x-.188,CY,LOW-.012,.012,2*HALF+.034,.019,rail)
    for i,k in enumerate(('纸卡','边框红','卡纸蓝')):
        # Keep all three pieces on the sill, between the swept shoe paths.
        u=CY-.1295+i*.096
        c.rod((x-.153,u,LOW-.0155),(x-.153,u+.067,LOW-.0155),.006,m[k],8)
    # Side teaching aids are neutral. No timetables or individual names.
    for j in range(8):
        c.plate(x-.025,CY-2.488,LOW+.266+j*.100,.265,.079,.008,
                m['纸卡']if j%3 else m['板面绿'],.006)
    r.emit(c,'前墙 | 中屏、固定板、粉笔槽与双轨',4,(x,CY,MID),
           tag='北窗侧活动板靠中，临门板外移，露出的屏幕偏向门侧。板画、名签和名单不复刻。')
    panels=[]
    for sign,label in ((1,'靠北窗'),(-1,'靠门')):
        sh=Part()
        a=x-.109;y=CY+(.584 if sign>0 else -1.59)
        w=1.113;h=TOP-LOW-.088
        sh.plate(a,y,MID,w,h,.022,m['板面绿'],.017)
        sh.edge(a-.011,y,MID,w+.042,h+.035,.028,.027,rail)
        for j in (-1,1):
            yy=y+j*w*.29
            # Fold back in front of both rails. The lower shoe sits above
            # the chalk ledge. The rollers run on the face of the guide.
            for level,v in ((LOW,1),(TOP,-1)):
                sh.box(x-.155,yy,level+v*.013,.021,.122,.055,rail)
                sh.box(x-.142,yy,level+v*.035,.042,.11,.012,rail)
                sh.disk(x-.143,yy,level+v*.002,.012,.011,m['反光铝'],16)
                sh.disk(x-.166,yy,level+v*.008,.008,.006,m['暗银白'],12)
        yy=y+sign*(w/2+.023)
        sh.line([(a,yy,MID-.051),(a-.033,yy+sign*.022,MID-.051),(a-.033,yy+sign*.022,MID+.051),
                 (a,yy,MID+.051)],.006,m['反光铝'])
        ob=r.emit(sh,'前墙 | 推拉绿板 · '+label,4,(a,y,MID),tag='沿局部 Y 轴调整开度。保留在独立滑道中。')
        ob.lock_location=(True,False,True)
        ob.lock_rotation=(True,True,True)
        ob.lock_scale=(True,True,True)
        ob['轨内中心Y范围_世界米']=sorted([CY+sign*.584,CY+sign*2.045])
        limit=ob.constraints.new('LIMIT_LOCATION')
        limit.name='两侧止动块之间'
        limit.owner_space='LOCAL'
        limit.use_min_y=limit.use_max_y=True
        limit.min_y,limit.max_y=ob['轨内中心Y范围_世界米']
        limit.use_transform_limit=True
        panels.append(ob.name)
    return panels

def clock(r):
    m=r.m
    c=Part();x=X1-.154;y=CY-3.040;z=TOP-.283;R=.158
    c.disk(x+.033,y,z,R,.073,m['烟灰钢'],48)
    c.disk(x-.005,y,z,R-.009,.012,m['反光铝'],48)
    c.disk(x-.014,y,z,R-.017,.008,m['纸卡'],48)
    for j in range(60):
        a=j*2*pi/60
        v=Vector((0,-sin(a),cos(a)))
        t=Vector((0,-cos(a),-sin(a)))
        c.tile(Vector((x-.019,y,z))+.128*v,t,v,.0038 if not j%5 else .0012,
               .018 if not j%5 else .006,.0015,m['小黑字'])
    # A static photographic reference. No driver or system clock.
    for deg,w,L in ((-56,.007,.076),(61,.004,.113)):
        a=math.radians(deg)
        c.rod((x-.026,y,z),(x-.026,y-sin(a)*L,z+cos(a)*L),w/2,m['墨黑屏'],8)
    c.disk(x-.028,y,z,.009,.01,m['边框红'])
    # Wall bracket and intercom unit. Original switch plates are retained below.
    c.box(x+.078,y,z,.030,.054,.082,m['暗银白'])
    c.box(x+.07875,y,LOW+.462,.0295,.107,.179,m['暗银白'])
    c.box(x+.07675,y,LOW+.13,.0335,.117,.123,m['暗银白'])
    c.plate(x+.045,y,LOW+.462,.224,.293,.056,m['奶白搪瓷'],.012)
    c.plate(x+.013,y,LOW+.501,.152,.179,.012,m['墨黑屏'],.007)
    c.box(x+.010,y,LOW+.365,.023,.121,.017,m['反光铝'])
    c.plate(x+.037,y,LOW+.13,.249,.196,.050,m['奶白搪瓷'],.008)
    for i in range(6):c.box(x+.009,y,LOW+.064+i*.025,.008,.184,.007,m['孔内暗影'])
    r.emit(c,'前墙 | 圆钟和门侧控制盒',3,(x,y,z),tag='钟针固定，仅表示钟面。')

def emblems(r):
    m=r.m;c=Part()
    # Front faces west, so screen right runs towards -Y.
    x=X1-.086;y=CY;z=TOP+.305
    w=.777;h=w*2/3
    for dz in (-.152,.152):
        c.box(X1-.0695,y,z+dz,.018,w-.11,.036,m['暗银白'])
    c.plate(x,y,z,w,h,.016,m['旗面红'])
    def star(u,v,rad,theta):
        a=[]
        for j in range(10):
            t=theta+j*pi/5
            radius=rad*(.381966 if j%2 else 1)
            a.append((y+w*(.5-(u+radius*cos(t))/30),z+h*(.5-(v+radius*sin(t))/20)))
        c.outline(a,x-.0105,.003,m['星黄'])
    star(5,5,3,-pi/2)
    for a,b in ((10,2),(12,4),(12,7),(10,9)):star(a,b,1,math.atan2(5-b,5-a))
    r.emit(c,'前墙 | 五星红旗',4,(x,y,z),False)
    c=Part()
    for side in (-1,1):
        y=CY+side*1.818;z=TOP+.329
        c.box(X1-.113,y,z,.105,.119,.119,m['反光铝'])
        c.plate(X1-.193,y,z,.194,.274,.152,m['墨黑屏'],.014)
        for dz,rad in ((-.041,.056),(.071,.027)):
            c.disk(X1-.273,y,z+dz,rad+.005,.015,m['烟灰钢'],18)
            c.disk(X1-.282,y,z+dz,rad-.006,.008,m['孔内暗影'],18)
            c.disk(X1-.289,y,z+dz,rad*.35,.008,m['讲台深灰'],16)
    r.emit(c,'前墙 | 一对壁挂音箱',3,(X1,CY,z),False)

def lectern(r):
    m=r.m;black=m['讲台深灰'];silver=m['浅灰铁'];chrome=m['反光铝'];dark=m['孔内暗影']
    x=5.128;y=CY+.05;z=DECK
    c=Part()
    c.tile((x,y,z+.035),(1,0,0),(0,1,0),.584,.94,.070,black,.024)
    c.tile((x,y,z+.099),(1,0,0),(0,1,0),.580,.926,.066,silver,.024)
    c.box(x,y,z+.442,.507,.837,.652,silver)
    c.plate(x-.262,y,z+.461,.588,.616,.019,black,.007)
    c.box(x-.257,y,z+.137,.009,.773,.012,chrome)
    c.box(x+.255,y,z+.414,.007,.642,.406,black)
    c.box(x+.263,y,z+.513,.015,.213,.021,chrome)
    c.box(x+.267,y,z+.512,.009,.152,.013,silver)
    for s in (-1,1):
        for j in range(12):
            c.box(x-.022,y+s*.420,z+.207+j*.019,.27,.004,.006,dark)
    c.tile((x,y,z+.802),(1,0,0),(0,1,0),.620,1.17,.066,black,.037)
    c.tile((x,y,z+.949),(1,0,0),(0,1,0),.629,1.192,.306,silver,.029)
    c.plate(x-.320,y,z+.962,.571,.323,.025,black,.006)
    c.plate(x-.327,y,z+1.073,.582,.137,.031,m['机柜橙'],.006)
    # The two pale side perforation panels have an even pitch, including the
    # shortened first and last rows. Details are geometry, not a texture.
    for s in (-1,1):
        yc=y+s*.459
        c.plate(x-.321,yc,z+.966,.245,.34,.017,m['暗银白'],.018)
        for j in range(19):
            for i in range(-3,4):
                if (j==0 or j==18)and abs(i)>=2:continue
                c.disk(x-.331,yc+i*.015,z+.966+(j-9)*.015,.00285,.0032,dark,6)
        for j in range(5):c.box(x+.048,y+s*.596,z+.868+j*.038,.31,.005,.014,black)
    # Recessed top and teacher side slope, without fabricated data on the display.
    c.tile((x,y,z+1.113),(1,0,0),(0,1,0),.61,1.18,.024,silver,.024)
    slope=(cos(.157),0,-sin(.157))
    c.tile((x+.01,y,z+1.168),slope,(0,1,0),.405,.62,.024,black,.018)
    c.tile((x+.013,y,z+1.182),slope,(0,1,0),.347,.559,.012,m['墨黑屏'],.009)
    c.box(x,y+.457,z+1.134,.38,.158,.019,black)
    for j in range(4):
        c.rod((x-.104+j*.068,y+.46,z+1.143),(x-.104+j*.068,y+.46,z+1.157),.015,chrome,12)
    ob=r.emit(c,'讲台 | 橙边多媒体机柜与双侧孔板',4,(x,y,z),tag='照片可见机柜正面、橙边、浅色双孔板和下柜轮廓。背面和台面供试配。')
    a=Part();x=5.661;y=CY+1.488
    a.rod((x,y,z),(x,y,z+.02),.214,chrome,36,.194)
    a.rod((x,y,z+.02),(x,y,z+.061),.194,chrome,36,.047)
    a.rod((x,y,z+.061),(x,y,z+.322),.036,black,18)
    a.rod((x,y,z+.322),(x,y,z+.588),.023,chrome,18)
    a.rod((x,y,z+.56),(x,y,z+.596),.07,black,18,.155)
    a.tile((x,y,z+.617),(1,0,0),(0,1,0),.355,.419,.049,m['樱桃木门'],.104,6)
    for side in (-1,1):a.rod((x+.131,y+side*.137,z+.616),(x+.186,y+side*.141,z+.829),.013,black,12)
    a.plate(x+.184,y,z+.821,.443,.154,.034,m['樱桃木门'],.05)
    a.plate(x+.182,y,z+.813,.134,.05,.035,black,.023)
    a.line([(x,y,z+.241),(x-.162,y-.082,z+.211),(x-.162,y+.082,z+.211),(x,y,z+.241)],.011,chrome)
    sr=r.emit(a,'讲台 | 可移动高凳',6,(x,y,z),tag='由正面和侧门近照判断高凳轮廓。位置为示意。')
    return [ob.name,sr.name]

def apply(r):
    boards=teaching_wall(r)
    clock(r);emblems(r)
    console=lectern(r)
    for n in ('24 粉笔槽、推拉书写面与中央黑屏','剖 · 24 粉笔槽、推拉书写面与中央黑屏',
              '24 讲桌 · 触控台、话筒、脚座'):
        r.discard(d.objects[n])
    return dict(movable=boards,default_centres_from_screen_m=[.584,-1.59],chalk_on_sill=True,console=console,board_size=[HALF*2,round(TOP-LOW,3)],stage_kept=True)
