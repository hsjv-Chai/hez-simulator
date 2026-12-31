# SPDX-License-Identifier: GPL-3.0-or-later
"""Visible pool relics and removable match equipment. All marks are real geometry."""
import json
from math import pi, sin, cos, sqrt
from pathlib import Path
from mathutils import Matrix
from kit import Shape
from hall_current import MAT, DECK
from badminton_courts import bevel, strand
from badminton import group, EVENT, STOOLS

# The lettering follows the contours in the photograph, including fabric folds.
# Fit in the plane of the screen, then carry the outline through the textile relief.
TOP=((209.136,4.114),(210.428,4.013),(211.192,3.993),(211.962,3.984),
     (213.041,3.951),(213.709,3.905),(214.751,3.822),(216.434,3.750),
     (218.294,3.782),(220.747,3.899),(222.104,3.980),(223.071,4.059),(224.5,4.092))
BOTTOM=((209.136,3.052),(210.844,3.032),(212.340,2.999),(214.096,2.984),
        (216.438,2.971),(218.607,2.974),(220.503,2.963),(222.841,2.977),(224.5,3.015))


def _at(y,knots):
    for (a,u),(b,v) in zip(knots,knots[1:]):
        if y<=b:
            return u+(y-a)/(b-a)*(v-u)
    return knots[-1][1]


def _wave(y,z):
    v=(y-209.136)/15.364
    u=z-3.5
    return (58.727+.068*sin(pi*v)-.013*cos(4*pi*v)
            +.016*sin(y*1.6+u*4.)+.009*sin(7.3*u+3*v)+.003*sin(y*5-u*5))


def _conform(outline,triangles,ends):
    """Keep long straight strokes on the folds, including the sides of holes."""
    faces=[]
    middle={}
    def squared(a,b):
        u,v=outline[a]
        y,z=outline[b]
        return (u-y)**2+(v-z)**2
    def split(i,j,k):
        a,b,c=max(((i,j,k),(j,k,i),(k,i,j)),key=lambda t:squared(*t[:2]))
        if squared(a,b)<.073**2:
            faces.append((i,j,k))
            return
        edge=tuple(sorted((a,b)))
        if edge not in middle:
            middle[edge]=len(outline)
            outline.append(tuple((x+y)/2 for x,y in zip(outline[a],outline[b])))
        m=middle[edge]
        split(a,m,c)
        split(m,b,c)
    for tri in triangles:
        split(*tri)
    edges=[]
    def rim(a,b):
        mid=middle.get(tuple(sorted((a,b))))
        if mid is None:
            edges.append((a,b))
        else:
            rim(a,mid)
            rim(mid,b)
    for start,end in zip([0]+ends,ends):
        for i in range(start,end):
            rim(i,i+1 if i+1<end else start)
    return faces,edges


def _ribbon(b):
    k=b.col
    a=Shape()
    origin=(58.72,216.9,3.1)
    n=188
    rows=14
    verts=[]
    fs=[]
    for layer in (0,1):
        for j in range(rows+1):
            for i in range(n+1):
                y=209.136+15.364*i/n
                z=_at(y,BOTTOM)*(1-j/rows)+_at(y,TOP)*j/rows
                verts.append((_wave(y,z)-layer*.005,y,z))
    def ix(l,j,i):return (l*(rows+1)+j)*(n+1)+i
    for j in range(rows):
        for i in range(n):
            for l in (0,1):
                q=(ix(l,j,i),ix(l,j,i+1),ix(l,j+1,i+1),ix(l,j+1,i))
                fs.append(q[::-1] if l else q)
    smooth=range(len(fs))
    for i in range(n):
        fs.append((ix(1,0,i),ix(1,0,i+1),ix(0,0,i+1),ix(0,0,i)))
        fs.append((ix(0,rows,i),ix(0,rows,i+1),ix(1,rows,i+1),ix(1,rows,i)))
    for j in range(rows):
        fs.append((ix(0,j,0),ix(0,j+1,0),ix(1,j+1,0),ix(1,j,0)))
        fs.append((ix(1,j,n),ix(1,j+1,n),ix(0,j+1,n),ix(0,j,n)))
    a.solid(verts,fs,k['绛红'],smooth)
    for y,anchor in ((209.136,209.86),(224.50,224.84)):
        for z in (_at(y,BOTTOM)+.04,_at(y,TOP)-.04):
            a.rod((58.02,anchor,z),(58.185,anchor,z),.009,k['灰框'])
            a.rod((58.185,anchor,z),(_wave(y,z),y,z),.006,k['绳带'])
            a.rod((_wave(y,z),y,z),(_wave(y,z)+.011,y,z),.019,k['护栏'],12)
    note='照片中临时悬挂的气排球联赛横幅。可隐藏本集合还原日常场地。'
    cloth=b.add('活动陈设','联赛横幅 · 下垂布面与角绳',a,origin,note=note)
    data=json.loads(Path(__file__).with_name('badminton_letters.json').read_text(encoding='utf8'))
    crest=Shape()
    words=Shape()
    for coords,ends,tris in data['paths']:
        outline=[(209.+u*.0001,3.+v*.0001) for u,v in coords]
        front,rim=_conform(outline,tris,ends)
        verts=[(_wave(y,z)+offset,y,z) for offset in (.00285,.00185) for y,z in outline]
        m=len(outline)
        faces=front+[tuple(i+m for i in reversed(t)) for t in front]
        faces.extend((j,i,i+m,j+m) for i,j in rim)
        shape=crest if max(y for y,z in outline)<210.427 else words
        shape.solid(verts,faces,k['光字'])
    mark=b.add('活动陈设','联赛横幅 · 徽记',crest,origin,note=note)
    text=b.add('活动陈设','联赛横幅 · 2026 教职工气排球联赛',words,origin,note=note)
    text['字形说明']='按布面可辨笔画取轮廓，折痕与反光处只保留可见线条。'
    group(b,EVENT,[cloth,mark,text])
    return len(data['paths'])


# Local strokes for the small green depth legends. Only the unobscured
# portion of the second legend is present, with the arrow on both plates.
STROKES={
 '水': [[(1,6),(4,6),(2.9,3.1),(1,1)],[(5,10),(5,.8),(3.7,1.3)],
        [(5,8.5),(6.5,5),(8.1,2.4),(9,.8)],[(8.9,8.1),(6.3,5.8)]],
 '深': [[(.8,9.3),(2.3,8.1)],[(.3,6.6),(1.8,5.6)],[(.9,1.1),(2.4,4.1)],
        [(3.4,7.6),(3.4,9.2),(9.4,9.2),(9.4,7.7)],
        [(5.5,8.3),(4.8,7.1),(3.6,6.3)],[(7.2,8.4),(7.2,6.6),(9.3,6.6)],
        [(3.2,5),(9.7,5)],[(6.5,6.3),(6.5,.4)],
        [(6.4,4.9),(4.9,2.5),(3,1.1)],[(6.5,4.9),(8.3,2.5),(9.5,1.4)]],
 '浅': [[(.7,9.1),(2.7,8)],[(.2,6.6),(2.1,5.4)],[(.9,1.1),(2.5,4.2)],
        [(3.4,7.3),(9,8)],[(3.,5.2),(9.6,6.1)],[(5.5,10),(6.3,5.3),(7.7,2.2),(9.3,.6),(9.7,2.5)],
        [(8.8,4.9),(6.8,2.7),(3.8,.9)],[(7.4,9.8),(8.5,9)]],
 '米': [[(.6,5.7),(9.4,5.7)],[(5,9.9),(5,.25)],[(1.6,9),(3.3,6.7)],
        [(8.3,9),(6.6,6.7)],[(4.7,5.6),(3,3),(1,1.3)],[(5.1,5.6),(7.1,3.1),(9.1,1.3)]],
 '1': [[(3.5,8.5),(5.6,9.5),(5.6,.7)],[(3,.65),(8,.65)]],
 '.': [[(5.,.8),(5.,1.6)]],
 '2': [[(1.2,7.2),(2.1,8.7),(4.2,9.5),(7.8,9.1),(8.7,7.3),(8.1,5.8),
        (3.9,3.3),(1.,.7),(9.,.7)]],
 '6': [[(8.4,8.2),(7.4,9.3),(4.2,9.4),(2.1,8.2),(1.6,4.2),(1.94,1.8),
        (3.3,.8),(6.1,.7),(8.,1.6),(8.48,3.3),(7.9,4.7),(6.,5.4),(3.7,5.3),(1.8,4.2)]]
}


def _depth(b,north=False):
    k=b.col
    a=Shape()
    width=.611 if north else .666
    cx=72.97 if north else 58.046
    cy=239.68 if north else 217.244
    base=1.726 if north else 1.248
    def p(u,z,t=.023):
        return (cx+u,cy-t,base+z) if north else (cx+t,cy+u,base+z)
    def rect(u,h,w,l,t,m):
        a.box(*p(u,h,t),w if north else .012,.012 if north else w,l,m)
    rect(0.,.601,width,1.202,0.,k['底牌'])
    for v in (-1,1):
        rect(v*(width*.5-.01),.601,.015,1.18,.009,k['旧标'])
    for z in (.018,1.18):
        rect(0,z,width-.032,.021,.009,k['旧标'])
    for j in range(2):
        strand(a,[p(width*(-.469+.938*i/20),1.051+.034*j-.041*cos(2*pi*i/20)) for i in range(21)],
               .008+(.007 if j else 0),k['旧标'])
    for z,legend in ((.68,'浅水' if north else '水深'),(.399,'1.2' if north else '1.6米')):
        widths=[.154 if c.isdigit() else .066 if c=='.' else .182 for c in legend]
        x=-.5*sum(widths)
        for w,c in zip(widths,legend):
            for stroke in STROKES[c]:
                strand(a,[p(x+w*i/10,z+j*.022)for i,j in stroke],.012,k['旧标'])
            x+=w
    coords=[(-.133,.31),(0.,.092),(.133,.31)]
    a.shell([p(x,z,.011)for x,z in coords],[p(x,z,.024)for x,z in coords],k['旧标'])
    o=b.add('内墙陈设','旧牌 · '+('浅水 1.2' if north else '水深 1.6 米'),a,p(0.,0.),
            note='按现况照片制作墙上仍可辨认的水深牌。右侧画面被帘布遮挡，仅按可读部分造字。')
    o['沿革']='墙面原有标识，与现况地胶的高度无关。'


def _seat(b,index,x,y,angle,low,back=False):
    k=b.col
    c,s=cos(angle),sin(angle)
    a=Shape()
    def p(u,v,w):
        return (x+c*u-s*v,y+s*u+c*v,low+w)
    def plate(l,r,u,v,z,Z,m):
        path=[(l,u),(r,u),(r,v),(l,v)]
        a.shell([p(i,j,z)for i,j in path],[p(i,j,Z)for i,j in path],k[m])
    plate(-.199,.199,-.173,.173,.419,.446,'座面')
    plate(-.198,.198,-.172,.172,.446,.451,'白漆')
    for sign in (-1,1):
        t=sign*.143
        plate(t-.019,t+.019,-.211,.211,.004,.039,'白漆')
        for v in (-.196,.196):
            plate(t-.021,t+.021,v-.022,v+.022,0,.023,'机脚')
        # Pressed triangular side plate and three through-bolt heads.
        shape=[(-.031,.037),(.031,.037),(.031,.252),(.058,.318),(.147,.417),
               (-.147,.417),(-.058,.318),(-.031,.252)]
        a.shell([p(t-.011,i,j)for i,j in shape],[p(t+.011,i,j)for i,j in shape],k['白漆'])
        for w in (.086,.193,.352):
            a.rod(p(t-.015,0.,w),p(t+.015,0.,w),.008,k['灰框'],10)
        if back:
            a.rod(p(t,.121,.367),p(t,.224,.838),.013,k['白漆'],10)
    plate(-.144,.144,-.017,.017,.083,.112,'白漆')
    plate(-.144,.144,.097,.109,.346,.382,'护栏')
    if back:
        plate(-.188,.188,.184,.21,.668,.844,'座面')
    label='活动座 '+str(index)
    obj=b.add('活动陈设',label,a,(x,y,low),note='按画面中裁判椅与矮凳的侧影做成可移件。')
    bevel(obj,.0034)
    group(b,STOOLS,[obj])
    if index==3:
        # Folded towel hanging over the back of the chair.
        cloth=Shape()
        path=[(-.141,.46),(-.08,.461),(.049,.48),(.122,.508),(.151,.587),
              (.166,.79),(.178,.853),(.213,.868),(.239,.852),(.254,.77),(.271,.569),(.319,.415)]
        # One folded textile, with a connected edge seam and two faces.
        m=len(path)
        for i in range(32):
            def section(j):
                u=(j/32-.5)*.31
                outline=[]
                for ix,(v,z) in enumerate(path):
                    a0,b0=path[max(0,ix-1)]
                    a1,b1=path[min(m-1,ix+1)]
                    length=sqrt((a1-a0)**2+(b1-b0)**2)
                    dv=-(b1-b0)/length*.0016
                    dz=(a1-a0)/length*.0016
                    vv=v+.014*sin(j*.921)*(.94 if z>.57 else .34)
                    zz=z+.012*cos(j*.93)
                    outline.append((p(u,vv-dv,zz-dz),p(u,vv+dv,zz+dz)))
                return [a for a,c in outline]+[c for a,c in reversed(outline)]
            vs=section(i)+section(i+1)
            n=2*m
            fs=[(j,(j+1)%n,n+(j+1)%n,n+j)for j in range(n)]
            if i==0:
                fs.extend((n-1-j,n-2-j,j+1,j)for j in range(m-1))
            if i==31:
                fs.extend((n+j,n+j+1,2*n-2-j,2*n-1-j) for j in range(m-1))
            # Share vertices along the warp across stripes.
            if i==0:
                cloth.solid(vs,fs,k['底牌'],range(n))
            else:
                shade=k['挂布' if i%8>1 else '底牌']
                if shade not in cloth.mats:cloth.mats.append(shade)
                cloth.verts.extend(vs[n:])
                cloth.smooth.extend(j<n for j in range(len(fs)))
                cloth.faces.extend(tuple(j+i*n for j in face)for face in fs)
                cloth.indices.extend([cloth.mats.index(shade)]*len(fs))
        o=b.add('活动陈设','椅背蓝白巾',cloth,(x,y,low))
        o.parent=obj
        o.matrix_parent_inverse=Matrix.Translation((-x,-y,-low))
        group(b,STOOLS,[o])


def _stool(b,index,x,y,z,color,bar):
    k=b.col
    a=Shape()
    height=.385 if bar else .34
    a.box(x,y,z+height,.292,.27,.026,k[color])
    for u in (-1,1):
        for v in (-1,1):
            px,py=x+u*.133,y+v*.124
            if bar:
                a.rod((px,py,z),(x+u*.106,y+v*.096,z+height-.01),.009,k[color],10)
                a.rod((px,py,z),(px,py,z+.03),.012,k['灰框'],10)
            else:
                a.box(px,py,z+.154,.036,.036,.308,k[color])
        if not bar:
            a.box(x+.128*u,y,z+.289,.029,.276,.088,k[color])
            a.box(x,y+.118*u,z+.289,.27,.026,.088,k[color])
    if not bar:
        a.box(x,y,z+height+.014,.08,.021,.004,k['灰框'])
    obj=b.add('活动陈设','场边矮凳 '+str(index),a,(x,y,z))
    bevel(obj,.005)
    group(b,STOOLS,[obj])


def _loose_items(b):
    k=b.col
    # Only the silhouette of the dark loose strip on the edge of the roll is clear.
    dark=Shape()
    path=[(78.173,200.757),(78.225,200.821),(78.237,201.124),
          (78.209,201.525),(78.163,201.602),(78.127,201.576),
          (78.112,201.183),(78.131,200.912)]
    for scale,z,dz,tone in ((1.,.001,.012,'机脚'),(.81,.013,.002,'灰框')):
        def loop(height):
            return [(78.176+(u-78.176)*scale,201.17+(v-201.17)*scale,MAT+height)
                    for u,v in path]
        dark.shell(loop(z),loop(z+dz),k[tone])
    strand(dark,[(78.165,200.966,MAT+.015),(78.163,201.052,MAT+.024),
                 (78.165,201.33,MAT+.019),(78.178,201.522,MAT+.013)],.003,k['接口'])
    slim=b.add('活动陈设','近侧地胶边黑色小件',dark,(78.176,201.17,MAT),
               note='按地面可见轮廓估算，具体用途不明。')
    bevel(slim,.0018)
    # Short stool with gathered cloth in front of the distant pair of bases.
    x,y=78.208,213.732
    seat=Shape()
    for s in (-1,1):
        for t in (-1,1):
            p=(x+s*.148,y+t*.133,MAT)
            q=(x+s*.094,y+t*.096,MAT+.357)
            seat.rod(p,q,.012,k['灰框'],10)
            seat.rod(p,(p[0],p[1],MAT+.018),.017,k['机脚'],10)
        seat.rod((x-.121,y+s*.11,MAT+.13),(x+.121,y+s*.11,MAT+.13),.008,k['灰框'])
    seat.box(x,y,MAT+.36,.293,.266,.02,k['排凳'])
    for i in range(8):
        u=x+(i-3.5)*.043
        z=MAT+.395+.012*sin(i*2.74)
        tint=k['座面' if i%3==0 else '帘底' if i in (2,5) else '白漆']
        strand(seat,[(u-.019,y-.196,z-.138-.061*cos(i*2.96)),
                     (u+.014,y-.181,z-.018),(u,y-.11,z),
                     (u-.015,y+.036,z+.025),(u,y+.141,z),
                     (u+.005,y+.179,z-.066)],.031,tint)
    far=b.add('活动陈设','远侧矮凳与折叠织物',seat,(x,y,MAT),
              note='远排右端网架前的矮凳与覆盖物。颜色及褶皱近似。')
    group(b,STOOLS,[slim,far])


def _props(b):
    # Centre coordinates back-projected to the local floor plane.
    chairs=[(59.24,196.01,-.939,DECK,True),(69.00,195.786,-.552,MAT,True),
            (70.643,200.295,-.752,MAT,True),(85.578,199.45,.011,DECK,False),
            (63.47,217.18,-.91,MAT,False)]
    for i,args in enumerate(chairs,1):
        _seat(b,i,*args)
    stools=[(69.432,196.618,MAT,'灰凳',True),(59.194,201.318,DECK,'红漆',False),
            (71.245,217.795,MAT,'白漆',False),(79.66,220.10,MAT,'灰凳',True)]
    for i,args in enumerate(stools,1):
        _stool(b,i,*args)
    k=b.col
    a=Shape()
    # Slim rack at the wall and two leaning poles beside the bay.
    for j in range(3):
        a.rod((58.83+j*.091,193.912+.128*j,DECK),
              (58.14,194.49+.264*j,2.06+.544*j),.015,k['护栏'],8)
    a.box(58.47,195.152,DECK+.028,.224,.356,.056,k['机脚'])
    a.rod((58.47,195.152,DECK+.056),(58.47,195.152,DECK+.334),.019,k['灰框'])
    o=b.add('活动陈设','墙根收纳杆',a,(58.47,195.06,DECK))
    group(b,STOOLS,[o])
    _loose_items(b)
    return len(chairs)+len(stools)+1


def build(b):
    _depth(b)
    _depth(b,True)
    count=_ribbon(b)
    seats=_props(b)
    return dict(temporary=EVENT,outline_count=count,depth_signs=2,chair_and_stool_count=seats)
