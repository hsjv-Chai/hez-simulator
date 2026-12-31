# SPDX-License-Identifier: GPL-3.0-or-later
"""The two thresholds seen from the street. Keep both free of assumed room plans."""
from math import cos, sin, pi, ceil
import entrance
from kit import Shape, d
from survey_parts import beam, cuboid, require, ball
from porch_steps import RED, WOOD, add, paint


def _skin(g,m,x0,x1,y,z0,z1,holes=(),pitch=.30,width=.608):
    """Split each running-bond course at jambs. Coordinates refer to the stone face."""
    for row in range(ceil((z1-z0)/pitch)):
        b=z0+pitch*row
        t=min(b+pitch-.004,z1)
        start=x0-(row%2)*width*.5
        for i in range(ceil((x1-start)/width)):
            a=max(x0,start+i*width)+.0025
            c=min(x1,start+(i+1)*width)-.0025
            chunks=[(a,c,b,t)]
            for l,r,u,v in holes:
                out=[]
                for x,X,z,Z in chunks:
                    if x>=r or X<=l or z>=v or Z<=u:
                        out.append((x,X,z,Z))
                        continue
                    out.extend(((x,min(X,l),z,Z),(max(x,r),X,z,Z),
                                (max(l,x),min(X,r),z,min(u,Z)),
                                (max(l,x),min(X,r),max(v,z),Z)))
                chunks=out
            for x,X,z,Z in chunks:
                if X-x>.002 and Z-z>.003:
                    cuboid(g,x,y,z,X,y+.046,Z,m.ashlar[(3*row+7*i+i//3)%5])


def _sash(g,m,x0,x1,y,z0,z1,panes=4,upper=.31):
    glass=paint('窗影',(.059,.093,.092),.175,.4)
    half=(x1-x0)/panes
    mid=z1-upper*(z1-z0)
    cuboid(g,x0,y+.007,z0,x1,y+.036,z1,glass)
    for k in range(panes+1):
        x=x0+k*half
        w=.026 if k%2 else .039
        cuboid(g,x-w,y-.04,z0-.033,x+w,y+.038,mid if k%2 else z1+.034,m.frieze)
    for z in (z0,mid,z1):
        cuboid(g,x0-.035,y-.053,z-.026,x1+.035,y+.033,z+.026,m.frieze)
    cuboid(g,x0-.045,y-.084,z0-.071,x1+.045,y+.052,z0-.033,m.nose)


def _legacy(g,old,mapper):
    """Bring the original hand-drawn lettering or sewn edges into a local Shape."""
    assert not g.verts
    g.verts=[mapper(x,y,z) for x,y,z in old.v]
    g.faces=list(old.f)
    g.smooth=[False]*len(g.faces)
    g.indices=list(old.i)
    g.mats=list(old.materials)


def _controls(g,m,x,y,z):
    g.box(x,y,z,.112,.056,.192,m.zinc)
    g.box(x,y-.03,z+.017,.102,.016,.147,m.iron)
    g.box(x,y-.041,z-.007,.064,.008,.012,
          paint('感应灯',(.087,.466,.255),glow=.55))
    g.box(x+.142,y+.009,z-.047,.092,.051,.097,m.frieze)


def _english(g,ink):
    """The small second line on the bronze plate, outlined in metre space."""
    # Each pair is x then y on a ten-row cap height.
    glyph={
        'S':('584919080615445351401001',),
        't':('29213041','0646'),'u':('0601103041','4046'),
        'd':('4940','4536160501103041'),'e':('04444536160501103041',),
        'n':('0006','0516364540'),'D':('00093958513000',),
        'o':('011030414536160501',),'r':('0006','042636'),
        'm':('0006','0516263530','3546566560'),
        'i':('2026','2829'),'y':('062046',),'1':('072920','0040')
    }
    text='Student Dormitory 1'
    widths=[6 if c=='m' else 5 if c in ('S','D') else 3 if c in (' ','r') else 4 for c in text]
    step=.403/(sum(widths)+1.85*(len(text)-1))
    x=.115-.403/2
    for i,(ch,width) in enumerate(zip(text,widths)):
        strokes=glyph.get(ch,())
        for j,line in enumerate(strokes):
            pts=[(x+step*int(u),-.134+.00012*j,2.405+.0042*int(v))
                 for u,v in zip(line[0::2],line[1::2])]
            for a,b in zip(pts,pts[1:]):
                if a!=b:
                    beam(g,a,b,.006,.00325,ink,across=(0,1,0))
        if ch=='y':
            beam(g,(x+step*2,-.134,2.405),(x,-.134,2.393),.006,.003,ink,across=(0,1,0))
        x+=(width+1.85)*step


def red_door(study,m):
    # The previous detached option supplies its four glazing finishes and badge strokes.
    src=d.objects['J2·备选·门左窗右与一公寓牌']
    require(len(src.data.vertices)==2096 and not src.users_scene,'Detached alternative changed')
    def tint(key):
        return src.data.materials['J2·'+key]
    g=Shape()
    l,r=-3.115,-.405
    level=RED['high']
    top=level+2.04
    fascia=top+.635
    holes=((l,r,level,fascia),(.706,2.946,level+.895,level+2.645))
    cuboid(g,-3.385,-.035,.002,3.385,.244,4.61,m.cut)
    _skin(g,m,-3.384,3.384,-.076,level,4.59,holes,pitch=.298,width=.593)
    _sash(g,m,.736,2.916,-.089,level+.937,level+2.611,upper=.314)
    add(study,'立面','错缝墙与右手四格窗',g)
    g=Shape()
    line=(l,l+.515,-1.76,r-.515,r)
    for i,(x,X) in enumerate(zip(line,line[1:])):
        mat=tint('门窗·深灰绿玻璃' if i in (1,2) else '门窗·青灰玻璃')
        cuboid(g,x+.004,-.099,level+.015,X-.004,-.055,top-.012,mat)
        cuboid(g,x+.003,-.119,level+.014,X-.003,-.092,level+.103,m.zinc)
        cuboid(g,x+.003,-.102,level+.916,X-.003,-.098,level+1.046,tint('门窗·绿色腰带'))
        if i in (1,2):
            c=x+.095 if i==1 else X-.095
            g.box(c,-.123,level+.077,.178,.039,.056,m.iron)
            g.box(c,-.116,top-.024,.178,.039,.060,m.iron)
    for x in (l,r):
        g.box(x,-.084,(top+level)/2,.048,.087,2.053,m.zinc)
    for x in (-1.858,-1.662):
        g.rod((x,-.198,level+.614),(x,-.198,level+1.447),.0165,m.nose,14)
        for z in (level+.648,level+1.413):
            g.rod((x,-.2,z),(x,-.078,z),.014,m.zinc,12)
            g.rod((x,-.113,z),(x,-.098,z),.028,m.zinc,14)
    _controls(g,m,-3.276,-.102,2.286)
    add(study,'立面','对开玻璃门与两侧固定扇',g,
        '门中央两扇有长拉手与底铰，绿腰带横过两侧窄固定扇。保留备选门的玻璃材质。')
    g=Shape()
    # Temporary dates and screen messages are omitted.
    cuboid(g,l-.022,-.177,top,r+.022,-.04,fascia,m.iron)
    face=paint('电子屏',(.024,.0026,.0023),.68,.14)
    cuboid(g,l,-.181,top+.013,r,-.176,fascia-.013,face)
    lit=paint('屏边灯珠',(.71,.018,.004),glow=7.4)
    for i in range(15):
        for j in range(66):
            if not ((i in (0,14) and j%5<3) or (j in (0,65) and i%4<3)):
                continue
            x=l+.045+j*(r-l-.09)/65
            z=top+.047+i*(.635-.094)/14
            g.rod((x,-.185,z),(x,-.18,z),.0123,lit,8)
    add(study,'立面','红屏与分段灯点',g)
    g=Shape()
    label=entrance._Mesh()
    entrance._number_plate(label,tint('门牌·字'))
    _legacy(g,label,lambda x,y,z:(.115+(x-.1085)*.801,y-.011,2.515+(z-2.362)*.79))
    cuboid(g,-.196,-.132,2.297,.426,-.073,2.668,tint('门牌·深铜'))
    cuboid(g,-.124,-.136,2.459,.354,-.131,2.463,tint('门牌·字'))
    _english(g,tint('门牌·字'))
    g.box(-.192,-.085,2.792,.286,.039,.091,tint('门窗·绿色腰带'))
    g.box(-.324,-.092,2.175,.077,.045,.083,m.frieze)
    add(study,'立面','第一学生公寓铜牌',g,
        '门牌可辨第一学生公寓。沿用原备选的字形，不推定在整校中的东西位置。')


def fabric(study,m):
    shape=entrance._Mesh()
    # The canopy width is anchored to the pair of jambs. Retain sewn edges and stays.
    entrance._awning(shape,False,(m.frieze,paint('篷布',(.525,.504,.433)),m.nose,m.frieze,m.zinc))
    g=Shape()
    _legacy(g,shape,lambda x,y,z:(x,-1.72+.69*(y-.435),z+.241))
    g.box(0,-1.616,4.135,6.752,.317,1.065,m.wash)
    g.box(0,-1.619,3.588,6.743,.328,.051,m.frieze)
    g.box(.086,-.784,3.909,.242,1.437,.688,m.frieze)
    beam(g,(.204,-1.719,3.682),(.623,-3.242,3.827),.029,.036,m.iron)
    add(study,'雨篷','六幅斜篷与波边',g)
    g=Shape()
    for x in (-2.066,1.738):
        g.rod((x,-.837,4.346),(x,-.837,4.315),.171,m.zinc,20)
        ball(g,x,-.837,4.302,.142,.142,.066,paint('乳罩',(.792,.76,.662),glow=1.22),16)
    add(study,'雨篷','檐底灯',g,'檐下照明示意。灯距按入口宽度估计。')


def _louvre(g,m,x,y,z,w,h):
    g.box(x,y,z,w,.039,h,m.gap)
    for j in range(9):
        g.box(x,y-.026,z+h*((j+.5)/9-.5),w-.016,.027,h*.048,m.iron)


def red_reveals(study,m):
    g=Shape()
    for side in (-1,1):
        x=side*3.614
        cuboid(g,x-.237,-1.744,.0,x+.237,.438,4.601,m.cut)
        for i in range(13):
            z=.852+.296*i
            cuboid(g,x-.239,-1.753,z,x+.239,.405,z+.292,m.ashlar[(2*i)%5])
    g.box(0,-.805,4.438,7.726,1.883,.223,m.wash)
    add(study,'立面','两侧石柱与凹廊',g)
    g=Shape()
    # Front faces on this return lie in the YZ plane.
    g.box(3.373,-.578,1.388,.064,.73,.47,m.gap)
    for i in range(11):
        g.box(3.336,-.578,1.191+i*.039,.027,.675,.019,m.iron)
    for j in range(2):
        y=-.517-.508*j
        g.box(3.284,y,2.243,.212,.433,.637,m.zinc)
        g.box(3.168,y,2.243,.029,.398,.607,m.frieze if j else m.iron)
        g.box(3.143,y,2.253,.031,.307,.217,m.cut)
        g.box(3.116,y,2.298,.03,.142,.081,m.nose)
    g.box(3.359,-.735,2.963,.041,1.161,.413,m.frieze)
    add(study,'立面','墙侧箱体与暗百叶',g)


def _sign(g,m,x,z):
    """Raised wheelchair and ramp pictogram on the wall to the left of the door."""
    g.box(x,-.092,z,.334,.066,.354,m.zinc)
    g.box(x,-.129,z,.317,.013,.337,m.frieze)
    def p(i,j):
        return (x+i,-.138,z+j)
    def line(a,b,w):
        beam(g,p(*a),p(*b),.008,w,m.iron,across=(0,1,0))
    g.rod(p(-.069,.107),(x-.069,-.144,z+.107),.022,m.iron,16)
    for a,b in (((-.068,.09),(-.052,-.004)),((-.061,.041),(-.011,.041)),
                ((-.055,-.004),(.011,-.004)),((.01,-.003),(.045,-.065)),
                ((.042,-.063),(.076,-.053))):
        line(a,b,.013)
    pts=[(-.059+.067*cos(t),-.033+.067*sin(t)) for t in (2.18+i*.219 for i in range(17))]
    for v,w in zip(pts,pts[1:]):
        line(v,w,.013)
    g.solid([(x+a,y,z+b)for y in (-.143,-.134)
             for a,b in ((-.14,-.145),(.143,-.145),(.143,-.067))],
            [(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],m.cut)


def wood_door(study,m):
    level=WOOD['high']
    g=Shape()
    glass=paint('门玻璃',(.045,.084,.076),.146,.42)
    oak=paint('木门',(.256,.094,.042),.41,grain=27.)
    bevel=paint('木压条',(.181,.059,.023),.35)
    knob=paint('拉手',(.461,.296,.095),.34,.64)
    threshold=level+.018
    for side in (-1,1):
        x=side*.344
        g.box(x,-.092,level+1.046,.675,.073,2.077,oak)
        g.box(x,-.134,level+1.129,.524,.023,1.729,bevel)
        g.box(x,-.146,level+1.129,.489,.016,1.692,glass)
        for z in (.335,1.954):
            g.box(x,-.152,level+z,.496,.019,.012,oak)
        g.box(x,-.134,level+.158,.531,.021,.164,bevel)
        g.box(x,-.148,level+.158,.514,.017,.149,oak)
        k=side*.077
        g.rod((k,-.214,level+.858),(k,-.214,level+1.341),.014,knob,12)
        for z in (.896,1.304):
            g.rod((k,-.215,level+z),(k,-.124,level+z),.012,knob,10)
        g.box(.708*side,-.092,level+1.271,.081,.103,2.542,bevel)
        for z in (.32,1.664):
            g.rod((.678*side,-.142,level+z),(.678*side,-.142,level+z+.109),.009,m.zinc,10)
    g.box(0,-.113,threshold,1.448,.093,.028,m.zinc)
    g.box(0,-.113,level+2.303,1.342,.022,.386,glass)
    for z in (level+2.081,level+2.518):
        g.box(0,-.12,z,1.351,.062,.068,bevel)
    add(study,'木门','双扇木门与上亮',g,
        '门扇下部实木、上部玻璃，门楣内另有一块横亮。门后空间与具体楼号待核。')
    g=Shape()
    g.box(.328,-.156,level+1.342,.138,.006,.346,m.frieze)
    g.box(.341,-.157,level+1.081,.307,.008,.111,paint('浅红告示',(.679,.27,.234)))
    for i in range(4):
        g.box(.335,-.160,level+1.44-i*.023,.087,.005,.006,m.zinc)
    g.box(.13,-.156,level+1.602,.051,.007,.062,m.frieze)
    _controls(g,m,-1.061,-.088,2.236)
    _sign(g,m,-1.376,2.5)
    add(study,'木门','坡道图示与门边开关',g,'右扇告示只取短色条，墙边图示指向坡道。')
    g=Shape()
    g.box(.002,-.143,3.464,1.704,.357,.095,m.zinc)
    g.rod((-.611,-.232,3.408),(.611,-.232,3.408),.031,m.frieze,10)
    add(study,'木门','横灯槽',g)


def _sidebox(g,m,x):
    g.box(x,-.241,.909,1.05,.408,.679,m.frieze)
    _louvre(g,m,x+.118,-.459,.909,.696,.549)
    g.box(x-.35,-.447,1.089,.169,.018,.112,paint('蓝色小牌',(.06,.213,.395)))
    for X in (x-.391,x+.391):
        g.box(X,-.242,.55,.056,.476,.051,m.zinc)
        beam(g,(X,-.419,.55),(X,-.031,.294),.039,.044,m.zinc)


def wings(study,m,wide):
    g=Shape()
    if wide:
        zones=[(-8.91,-3.84), (3.84,10.744)]
        lights=[(-8.141,-4.854),(4.863,6.533),(6.941,8.566)]
        sills=(1.715,3.509)
    else:
        zones=[(-14.61,11.21)]
        lights=[(-8.183,-4.047),(-3.142,-2.025),(5.367,6.423)]
        sills=(1.736,3.43)
    holes=[(x,X,*sills)for x,X in lights]
    if not wide:
        holes.append((-.752,.752,.841,3.394))
    for x,X in zones:
        wall=-.011 if wide else -.024
        cuboid(g,x,wall,.003,X,.58,5.797,m.cut)
        _skin(g,m,x,X,wall-.038,.121,3.877,holes,pitch=.304,width=.612)
        cuboid(g,x,wall-.053,-.018,X,wall,.12,m.zinc)
        cuboid(g,x+.001,wall-.061,3.851,X-.001,wall+.032,4.031,m.wash)
    for x,X in lights:
        _sash(g,m,x+.027,X-.027,-.079,sills[0]+.036,sills[1]-.027,
              4 if X-x>2.0 else 2,(.341 if x<0 else .314) if wide else .29)
    add(study,'立面','两侧窗与方石墙',g)
    g=Shape()
    clay=[paint('面砖'+str(i),(.432*q,.161*q,.086*q),grain=66.) for i,q in enumerate((1.,1.08,.936))]
    for x,X in zones:
        _skin_ribbon(g,m,clay,x,X,-.11,4.031,5.81)
    if wide:
        _skin_ribbon(g,m,clay,-3.84,3.84,-.09,4.601,5.81)
        # Match the line of the jambs above the sill.
        g.box(0,.304,5.16,7.718,.701,1.266,m.cut)
        _sidebox(g,m,-5.237)
        _sidebox(g,m,4.782)
        _sidebox(g,m,6.395)
    else:
        cuboid(g,-1.713,-.633,3.559,1.713,.064,5.776,m.wash)
        _skin_ribbon(g,m,clay,-1.715,1.715,-.688,3.56,5.81)
    add(study,'立面','砖挑檐及侧墙' if not wide else '檐上砖带及侧墙外机',g,
        '门上外挑与两翼沿可见墙面截取。截断处不对应楼层高度或楼体边界。')


def _skin_ribbon(g,m,clay,x,X,y,z,Z):
    cuboid(g,x+.001,y+.007,z+.004,X-.001,y+.135,Z-.003,m.cut)
    pitch=.079
    for j in range(ceil((Z-z)/pitch)):
        zo=z+j*pitch
        zh=min(Z,zo+pitch-.004)
        if zh-zo<.004:
            continue
        start=x-(j%2)*.123
        for i in range(ceil((X-start)/.246)):
            a=max(x,start+i*.246)+.0019
            b=min(X,start+(i+1)*.246)-.0019
            if b-a>.005:
                cuboid(g,a,y,zo,b,y+.015,zh,clay[(i*7+j+i//4)%3])
