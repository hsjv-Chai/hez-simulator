# SPDX-License-Identifier: GPL-3.0-or-later
"""Front reading pavilion. Separate infill, timberwork and rain-shedding tile profiles."""
from math import sin, cos, pi, ceil
from kit import Shape
from survey_parts import cuboid, beam
from international_parts import Face, frame, doors, DECK

BASE=DECK+.137
WEST,EAST=-179.55,-172.79
FRONT,BACK=61.36,67.58
POST_X=(-181.865,-177.341,-172.632)
POST_Y=(60.21,63.94,67.656)
X0,X1=-182.568,-171.81
Y0,Y1=59.742,68.181


def room(st,m):
    key='红檐·玻璃房'
    s=Shape()
    cuboid(s,-182.145,59.78,DECK,-172.156,61.37,BASE,m.step)
    cuboid(s,WEST,FRONT,DECK,-172.156,BACK+.345,BASE,m.paving[0])
    cuboid(s,-182.145,61.37,DECK,WEST,BACK+.345,BASE-.025,m.rafter)
    for i in range(49):
        dy=(BACK+.345-61.37)/49
        s.box((-182.145+WEST)/2,61.37+(i+.5)*dy,BASE-.016,WEST+182.145,dy-.003,.032,m.deck)
        for x in (-182.095,WEST-.059):
            s.rod((x,61.37+(i+.5)*dy,BASE-.003),(x,61.37+(i+.5)*dy,BASE+.001),.004,m.grate,6)
    for x in (-181.5,-180.65,-179.80,-178.95,-178.1,-177.25,-176.4,-175.55,-174.7,-173.85,-173.):
        s.box(x,60.572,BASE+.0002,.0024,1.576,.00085,m.joint)
    st.add(key,'红檐石台与侧向木地板',s)
    s=Shape()
    cuboid(s,WEST,FRONT,BASE,WEST+.495,FRONT+.49,6.277,m.cream)
    cuboid(s,WEST-.018,FRONT-.018,BASE,WEST+.512,FRONT+.505,BASE+.126,m.iron)
    cuboid(s,WEST,BACK-.203,BASE,EAST,BACK,6.27,m.red)
    cuboid(s,EAST-.226,FRONT,BASE,EAST,BACK-.203,6.27,m.red)
    cuboid(s,WEST+.003,FRONT+.003,5.985,EAST-.225,BACK-.202,6.206,m.cream)
    for u in range(1,11):
        s.box(WEST+.607*u,(FRONT+BACK)/2,5.981,.014,BACK-FRONT,.011,m.silver)
    for v in range(1,10):
        s.box((WEST+EAST)/2,FRONT+.625*v,5.982,EAST-WEST,.014,.01,m.silver)
    for y in (62.41,65.277,66.661):
        s.box(-176.461,y,5.919,5.613,.038,.046,m.band)
        for i in range(6):
            x=-178.862+i*.92
            s.rod((x,y,5.93),(x,y,5.812),.012,m.band,8)
            s.rod((x,y,5.853),(x-.039,y-.023,5.738),.044,m.cream,12)
    st.add(key,'白角柱与红砖侧墙',s)
    s=Shape()
    f=Face('S',FRONT)
    lo,hi=-177.149,-175.216
    for a,b,count in ((WEST+.491,lo,2),(hi,EAST-.218,2)):
        frame(s,f,m,(a,b,BASE+.103,5.988),count,d=-.055,metal=m.iron,glass=m.glass,rim=.057)
        f.slab(s,a,b,.014,-.133,BASE,BASE+.119,m.iron)
    doors(s,f,m,lo,hi,BASE+.005,5.966,style='plain',metal=m.iron,d=-.053)
    f.slab(s,lo,hi,.01,-.13,5.934,5.998,m.iron)
    side=Face('W',WEST)
    frame(s,side,m,(FRONT+.49,BACK-.194,BASE+.117,5.986),4,d=-.046,metal=m.iron,glass=m.glass,rim=.063)
    side.slab(s,FRONT+.49,BACK-.194,.018,-.171,BASE,BASE+.126,m.iron)
    side.box(s,FRONT+.196,.024,4.155,.073,.052,.143,m.iron)
    side.box(s,FRONT+.196,.054,4.155,.061,.014,.045,m.band)
    st.add(key,'四扇侧窗和正面双拉手',s)
    # Only silhouettes legible from outdoors. The back half is not an interior survey.
    s=Shape()
    for x in (-178.4,-174.55):
        y=63.72
        s.rod((x,y,BASE),(x,y,BASE+.037),.313,m.iron,24)
        s.rod((x,y,BASE),(x,y,BASE+.75),.051,m.alloy)
        s.rod((x,y,BASE+.723),(x,y,BASE+.766),.528,m.paving[1],36)
        for j in range(3):
            a=j*2*pi/3+.473
            cx=x+.845*cos(a)
            cy=y+.845*sin(a)
            s.rod((cx,cy,BASE+.372),(cx,cy,BASE+.454),.257,m.cream,16)
            for k in range(11):
                v=a+(k-5)*.25
                p=cx+.256*cos(v),cy+.256*sin(v)
                q=cx+.256*cos(v+.25),cy+.256*sin(v+.25)
                beam(s,(*p,BASE+.61),(*q,BASE+.61),.029,.352,m.cream)
            for k in range(4):
                v=a+pi*(k+.5)/2
                s.rod((cx+.225*cos(v),cy+.225*sin(v),BASE),
                      (cx+.193*cos(v),cy+.193*sin(v),BASE+.41),.013,m.steel,7)
    for i in range(5):
        s.box(-178.58+i*1.151,66.856,BASE+.205,1.138,.726,.41,m.bench if i==4 else m.blind)
    st.add(key,'隔窗可见圆桌与浅色座椅',s,note='按玻璃门外能辨认的桌椅轮廓近似，后排数量和间距待核。')


def fret(g,m,f,a,b,line):
    """Stepped open fretwork mirroring around each bay centre, with clear negative spaces."""
    mid=(a+b)/2
    for hand in (-1,1):
        u0=mid
        for i,(left,right,h,k) in enumerate(((0.,.44,.226,.105),(.294,.722,.343,.207),
                                            (.592,1.0,.239,.116))):
            x=u0+hand*left*(b-a)*.5
            y=u0+hand*right*(b-a)*.5
            for z in (5.987-h,5.987-k):
                f.box(g,(x+y)/2,line,z,abs(y-x)+.013,.027,.023,m.lacquer)
            for u in (x,y):
                if i==0 and u==mid:
                    continue
                f.box(g,u,line,5.987-.5*(h+k),.024,.027,h-k,m.lacquer)
        x=mid+hand*.23*(b-a)
        f.box(g,x,line,5.919,.024,.028,.186,m.lacquer)
        x=mid+hand*.372*(b-a)
        f.box(g,x,line,5.928,.024,.028,.139,m.lacquer)


def structure(st,m):
    s=Shape()
    for x,y in [(x,POST_Y[0]) for x in POST_X]+[(POST_X[0],y) for y in POST_Y[1:]]:
        s.rod((x,y,BASE),(x,y,6.112),.096,m.lacquer,24,.087)
        s.rod((x,y,BASE),(x,y,BASE+.023),.104,m.rafter,24)
        for q in (-1,1):
            s.box(x+q*.116,y,5.856,.052,.121,.376,m.lacquer)
            s.box(x,y+q*.116,5.856,.121,.052,.376,m.lacquer)
        s.box(x,y,6.01,.331,.312,.086,m.rafter)
    for f,seq in ((Face('S',POST_Y[0]),POST_X),(Face('W',POST_X[0]),POST_Y)):
        f.slab(s,seq[0]-.284,seq[-1]+.296,.102,-.104,5.972,6.132,m.lacquer)
        for a,b in zip(seq,seq[1:]):
            fret(s,m,f,a+.075,b-.075,-.02)
    st.add('红檐·木作','五根圆柱与两面回纹挂落',s)


def roof(st,m):
    """Rolled eaves, round end tiles and upturned tips. Four slopes meet on diagonal hips."""
    mid=(Y0+Y1)/2
    def corner(x,y):
        sx=max(0.,1-min(x-X0,X1-x)/1.138)
        sy=max(0.,1-min(y-Y0,Y1-y)/1.16)
        return .298*(sx*sy)**2.23
    def h(x,y):
        v=min(x-X0,X1-x,y-Y0,Y1-y)
        return 6.258+v*(.116+.014*v)+corner(x,y)
    g,s,t=Shape(),Shape(),Shape()
    for side,base,a,b in (('S',Y0,X0,X1),('N',Y1,X0,X1),
                          ('E',X1,Y0,Y1),('W',X0,Y0,Y1)):
        f=Face(side,base)
        def pos(u,v,d=0.):
            x,y,_=f.xyz(u,-v,0)
            return (x,y,h(x,y)+d)
        span=mid-Y0
        n=ceil((b-a)/.146)
        pitch=(b-a)/n
        for i in range(n):
            x=a+i*pitch
            X=x+pitch
            u=(x+X)/2
            end=min(u-a,b-u,span)
            color=m.pan[(i*11+i//7)%3]
            # One full shallow slab per strip, mitred at the hips.
            ls=[x,X]
            vs=[pos(x,0),pos(X,0),pos(X,min(X-a,b-X,span)),pos(x,min(x-a,b-x,span))]
            if i==0:
                vs=vs[:3]
            elif i==n-1:
                vs=vs[:2]+vs[3:]
            if not f.ns:
                vs.reverse()
            if f.sign>0:
                vs.reverse()
            g.shell([(p,q,z-.114) for p,q,z in vs],vs,color)
            beam(s,pos(x,0,-.099),pos(X,0,-.099),.09,.129,m.lacquer)
            for k in range(3):
                p=pos(u,end*k/3,.011)
                q=pos(u,end*(k+1)/3,.011)
                t.rod(p,q,.047,color,10)
            t.rod(pos(u,.044,.008),pos(u,-.044,.008),.058,color,14)
            t.rod(pos(u,-.044,.008),pos(u,-.054,.008),.043,m.pan[i%3],14)
            t.rod(pos(u,-.054,.008),pos(u,-.059,.008),.019,m.pan[1],9)
            if i%2==0 and end>.41:
                beam(s,pos(u,.049,-.16),pos(u,min(end,2.84),-.154),.072,.086,m.rafter)
        for hand in (-1,1):
            pts=[]
            for j in range(22):
                v=j*span/21
                u=(a+v if hand<0 else b-v)
                pts.append(pos(u,v,.049))
            for p,q in zip(pts,pts[1:]):
                if f.ns:
                    t.rod(p,q,.087,m.pan[0],14)
    for x in (X0,X1):
        for y in (Y0,Y1):
            dx=1 if x==X1 else -1
            dy=1 if y==Y1 else -1
            seq=[(x+dx*k,y+dy*k,h(x,y)+.05+.8*k+3.6*k*k) for k in (0.,.05,.092,.122,.14)]
            for p,q in zip(seq,seq[1:]):
                t.rod(p,q,.081,m.pan[0],12,.071)
    t.rod((X0+mid-Y0,mid,h(X0+mid-Y0,mid)+.032),
          (X1-mid+Y0,mid,h(X1-mid+Y0,mid)+.032),.093,m.pan[0],16)
    st.add('红檐·木作','曲面瓦垄与檐下木底',g)
    st.add('红檐·木作','方椽和檐口木枋',s)
    st.add('红檐·木作','筒瓦端头与起翘四角',t)


def install(st,m):
    room(st,m)
    structure(st,m)
    roof(st,m)
