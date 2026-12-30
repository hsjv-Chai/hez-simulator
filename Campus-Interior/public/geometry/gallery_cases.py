# SPDX-License-Identifier: GPL-3.0-or-later
"""Two real recesses, visitor-side details and the independent medal wall."""
from math import pi, sin, cos, tau
from mathutils import Matrix, Vector

from kit import Shape
from survey_parts import beam, ball, grain, place, transform
from gallery_fittings import disc, finish, letter, masonry, seal


class Enamel:
    def __init__(self):
        self.gold = finish('金箔',(.855,.517,.126),.28,.58)
        self.satin = finish('缎金',(.663,.384,.111),.38,.47)
        self.brass = finish('铜边',(.215,.126,.039),.37,.62)
        self.bronze = finish('暗铜框',(.072,.053,.039),.32,.53)
        self.green = finish('墨绿烤漆',(.014,.091,.061),.33,.45)
        self.white = finish('骨白',(.892,.86,.765),.42)
        self.iron = finish('深灰',(.039,.048,.049),.41,.42)
        self.paper = finish('布纹纸',(.894,.827,.694),.83)
        self.red = finish('邮筒漆',(.516,.032,.025),.39,.29)
        self.stone = finish('米灰墙裙',(.533,.453,.363),.74)
        self.wood = finish('展柜木',(.233,.083,.031),.54)
        self.cover = finish('玻璃微青',(.168,.334,.358),.17,.124,.143)
        self.award = finish('翡翠',(.019,.208,.115),.42)
        self.blue = finish('钢蓝',(.021,.214,.513),.39)
        self.yellow = finish('铬黄',(.882,.521,.052),.37,.12)
        self.chalk = finish('柜体',(.592,.624,.565),.54)
        self.lamp = finish('微光筒灯',(.98,.902,.744),.35,glow=1.77)
        grain(self.stone,scale=132.,strength=.25,depth=.0008)
        grain(self.wood,scale=5.8,strength=.17,depth=.00049,stretch=(.8,6.,12.))


def rim(g,x,z,w,h,y,d,r,m):
    for j in (-1,1):
        g.box(x+j*(w-r)*.5,y,z,r,d,h,m)
        g.box(x,y,z+j*(h-r)*.5,w-2*r,d,r,m)


def ring(g,centre,r,t,m,count=22):
    x,y,z = centre
    vs,fs = [],[]
    for i in range(count):
        a = tau*i/count
        for j in range(8):
            b = tau*j/8
            u = r+t*cos(b)
            vs.append((x+u*cos(a),y+u*sin(a),z+t*sin(b)))
            v,w = 8*i,8*((i+1)%count)
            k = (j+1)%8
            fs.append((v+j,w+j,w+k,v+k))
    g.solid(vs,fs,m,range(len(fs)))


def spacecraft(g,x,z,height,m,boosters):
    def tube(dx,dy,a,b,r,col,rad=None):
        g.rod((x+dx*height,.234+dy*height,z+a*height),
              (x+dx*height,.234+dy*height,z+b*height),r*height,col,14,
              None if rad is None else rad*height)
    tube(0,0,.046,.756,.046,m.white)
    tube(0,0,.0,.056,.041,m.iron,.032)
    tube(0,0,.752,.784,.046,m.white,.066)
    tube(0,0,.779,.89,.066,m.white)
    tube(0,0,.889,1.,.066,m.white,.004)
    for h,col in ((.676,m.blue),(.612,m.red),(.179,m.iron)):
        tube(0,0,h,h+.021,.047,col)
    for j in range(boosters):
        dx,dy = .078*cos(tau*j/boosters),.078*sin(tau*j/boosters)
        tube(dx,dy,.025,.36,.032,m.white)
        tube(dx,dy,.357,.445,.032,m.white,.003)
        tube(dx,dy,0.,.031,.028,m.iron,.019)
        tube(dx,dy,.103,.122,.0326,m.blue)


def lab(put,m):
    g = Shape()
    for a,b in ((.0,.308),(2.015,2.472),(4.199,4.606),(5.998,6.457)):
        g.box((a+b)*.5,.31,2.56,b-a,.62,3.374,m.chalk)
        masonry(g,a,b,1.748 if a<5 else 1.746,4.242,.018)
    g.box(2.303,.311,1.317,4.606,.638,.883,m.stone)
    g.box(2.303,.24,1.767,4.606,.777,.047,m.stone)
    g.box(2.303,-.058,1.724,4.606,.056,.046,m.stone)
    for x in (.813,1.922,3.054,4.158):
        g.box(x,-.009,1.31,.005,.003,.84,m.brass)
    g.box(6.226,.26,1.308,.457,.684,.875,m.stone)
    g.box(6.226,.23,1.755,.465,.742,.047,m.stone)
    cases = ((.302,2.019),(2.465,4.204))
    for a,b in cases:
        x,w = (a+b)*.5,b-a
        g.box(x,.618,3.,w,.055,2.49,finish('展柜背衬',(.186,.218,.206)))
        g.box(x,.29,3.048,w,.587,.102,m.chalk)
        g.box(x,.29,4.068,w,.597,.344,m.chalk)
        masonry(g,a,b,3.016,3.253,.018)
        masonry(g,a,b,3.925,4.242,.018)
        g.box(x,.288,3.579,w,.083,.678,m.iron)
        for z,h in ((2.412,1.255),(3.59,.69)):
            rim(g,x,z,w,h,.041,.096,.041,m.bronze)
            g.box(x,.031,z,w-.08,.008,h-.081,m.cover)
        for j in range(6):
            u = a+(j+.5)*w/6
            g.rod((u,.27,2.985),(u,.27,3.),.041,m.lamp,14)
    put('科技展窗','两扇深柜与上亮窗',g)
    g = Shape()
    # Case on the left. Tall models on either side of a dark central panel.
    for x,h,n in ((.635,.801,2),(1.676,.697,4),(1.887,.582,2)):
        g.box(x,.251,1.83575,.196,.291,.0915,m.iron)
        spacecraft(g,x,1.881,h,m,n)
    g.box(1.154,.488,2.342,.758,.063,1.104,m.iron)
    for j in range(3):
        z = 2.068+j*.238
        g.box(1.154,.391,z,.739,.156,.018,m.chalk)
        for i in range(4):
            x = .916+.153*i
            g.rod((x,.37,z+.009),(x,.37,z+.03),.049,m.brass,12)
            g.rod((x,.37,z+.03),(x,.37,z+.137),.013,m.white,10)
            ball(g,x,.37,z+.153,.032,.032,.032,(m.white,m.yellow,m.blue,m.red)[(i+j)%4],9,5)
    put('科技展窗','左柜航天模型与层架',g,'可辨认多枚竖置白色模型和深色陈列架。型号与层架陈列为示意。')
    g = Shape()
    # The wire-frame models and rings are low-detail stand-ins, not the teams' names.
    for i in range(4):
        x = 2.832+.341*i
        g.box(x,.562,2.618,.185,.068,.274,m.paper)
        rim(g,x,2.618,.191,.281,.525,.014,.012,m.satin)
        g.box(x,.516,2.681,.108,.009,.021,m.red)
        for j in range(3):
            g.box(x,.516,2.622-.032*j,.123,.009,.006,m.brass)
        for s in (-1,1):
            beam(g,(x+.084*s,.55,2.487),(x,.398,2.297),.024,.009,m.blue)
        disc(g,x,2.282,.064,-.411,-.383,m.gold)
    for i in (0,1):
        x = 2.946+.751*i
        g.box(x,.277,1.83825,.479,.329,.0965,m.yellow)
        g.box(x,.288,1.94,.434,.237,.109,m.iron)
        for j in (-1,1):
            u = x+.155*j
            disc(g,u,1.938,.060,-.174,-.126,m.iron)
            disc(g,u,1.938,.035,-.128,-.119,m.satin)
            for k in (0,1):
                beam(g,(u,.191+.107*k,1.973),(x-.064*j,.211+.107*k,2.188+.097*i),
                     .019,.014,m.red if j==1 else m.chalk)
        beam(g,(x-.14,.247,2.142),(x+.142,.247,2.219+i*.078),.047,.084,m.iron)
        g.box(x,.101,1.905,.163,.029,.095,m.green)
        g.box(x,.085,1.928,.115,.005,.008,m.paper)
    g.box(2.624,.168,1.812,.185,.162,.044,m.wood)
    g.box(4.008,.213,1.81,.209,.151,.04,m.wood)
    for side,col in enumerate((m.blue,m.red,m.yellow,m.blue)):
        ring(g,(2.624,.168,1.854+.037*side),.082,.023,col)
    for i in range(2):
        ring(g,(4.008,.213,1.852+.042*i),.089,.024,m.yellow)
    for j in range(2):
        leaf = Shape()
        leaf.box(.071,.0,.0,.143,.224,.011,m.white)
        for i in range(4):
            leaf.box(.065,.044-.027*i,.007,.098,.003,.002,m.blue)
        mat = place(3.321,.203,1.897,(0 if j else pi))
        mat @= Matrix.Rotation((1 if j else -1)*.866,4,'X') @ Matrix.Rotation(.394,4,'Y')
        transform(leaf,mat)
        splice(g,leaf)
    put('科技展窗','右柜机械搭建与奖章',g,'近照可见搭建件、说明册、彩环、挂带、证书和奖牌。保留轮廓与配色。')

    g = Shape()
    x = 5.302
    g.box(x,.363,.891,1.409,.84,.043,m.iron)
    g.box(x,.658,2.342,1.402,.091,2.939,m.chalk)
    for j in (-1,1):
        g.box(x+j*.664,.337,2.57,.067,.674,3.345,m.chalk)
        u = x+j*.301
        rim(g,u,1.986,.604,2.142,.091,.077,.048,m.wood)
        g.box(u,.091,1.99,.516,.016,2.038,m.cover)
        g.box(u,.064,1.036,.55,.045,.181,m.wood)
        g.box(u,.075,1.974,.504,.022,.074,m.award)
        v = x+j*.107
        for z in (1.734,2.193):
            g.rod((v,-.042,z),(v,.111,z),.015,m.satin)
        g.rod((v,-.042,1.674),(v,-.042,2.253),.018,m.brass)
    rim(g,x,2.211,1.397,2.664,.071,.146,.083,m.wood)
    g.box(x,.034,3.055,1.318,.073,.077,m.wood)
    g.box(x,.09,3.278,1.269,.025,.397,m.cover)
    g.box(x,.306,3.886,1.409,.615,.74,m.chalk)
    masonry(g,4.606,5.998,3.537,4.242,.018)
    for i in range(3):
        g.box(x+(i-1)*.357,.58,2.205,.29,.018,.467,m.paper)
        g.box(x+(i-1)*.357,.562,2.36,.29,.016,.038,m.green)
    put('科技展窗','化学创新中心门口',g,'展窗右侧的深色双扇、上亮窗和绿条。只复原门面与内衬，未推断室内通道。')

    g = Shape()
    # Both signs are on the right reveal. Only legible headings are typeset.
    g.box(6.152,-.043,2.706,.232,.05,.195,m.satin)
    rim(g,6.152,2.706,.232,.195,-.068,.009,.006,m.brass)
    for j,ch in enumerate('高中化学学科基地'):
        letter(g,ch,6.152+.0256*(j-3.5),2.727,.0226,.0678,.0025,m.iron)
    g.box(6.224,-.057,2.366,.412,.051,.405,m.white)
    g.box(6.224,-.057,2.155,.401,.05,.019,m.blue)
    for x,title in ((6.096,'杭州二中'),(6.123,'化学创新中心')):
        for j,ch in enumerate(title):
            letter(g,ch,x,2.521-.024*j,.0218,.0822,.0024,m.blue)
    g.box(6.297,-.084,2.47,.168,.004,.109,m.chalk)
    for i,mat in enumerate((m.blue,m.red)):
        g.box(6.298,-.087,2.446+.048*i,.144,.003,.033,mat)
        for k in range(4):
            g.box(6.246+.034*k,-.089,2.446+.048*i,.015,.002,.005,m.white)
    for x in (6.163,6.316):
        for j in range(5):
            z = 2.369-.039*j
            g.box(x,-.084,z,.148,.004,.033,m.chalk)
            g.box(x-.041,-.0864,z,.024,.0012,.007,m.bronze)
            g.box(x+.021,-.0864,z,.074,.0012,.004,m.stone)
    disc(g,6.406,2.209,.017,.082,.087,m.green,16)
    put('科技展窗','化学基地铜牌和门右导览',g,'按近景补两道题名和两列五行的版式，室名细字留白。')


def pillar_box(put,x,y,m,name):
    g = Shape()
    z = .885
    for z0,z1,r,mat in ((0,.123,.139,m.iron),(.118,.828,.132,m.red),
                         (.812,.849,.139,m.red),(.845,.945,.154,m.red),(.944,.985,.166,m.red)):
        g.rod((x,y,z+z0),(x,y,z+z1),r,mat,24)
    ball(g,x,y,z+.983,.166,.166,.052,m.red,20,6)
    g.box(x,y-.13,z+.766,.156,.021,.041,m.iron)
    g.box(x,y-.14,z+.805,.174,.033,.016,m.bronze)
    g.box(x,y-.134,z+.606,.124,.017,.177,m.white)
    for i in range(4):
        g.box(x,y-.144,z+.652-.034*i,.099,.003,.005,m.brass)
    put('柱廊',name,g)


def year(g,m,year,x,z):
    # Four small solid digits. Only endpoints of the visible chronology.
    for i,ch in enumerate(str(year)):
        for k in {0:'abcdef',1:'bc',2:'abdeg',3:'abcdg',4:'bcfg',5:'acdfg',
                  6:'acdefg',7:'abc',8:'abcdefg',9:'abcdfg'}[int(ch)]:
            if k in 'agd':
                g.box(x+.034*i,-.061,z+.024*(1-'agd'.index(k)),.021,.005,.0037,m.gold)
            else:
                g.box(x+.034*i+(.011 if k in 'bc' else -.011),-.061,
                      z+(.012 if k in 'bf' else -.012),.0038,.005,.024,m.gold)


def medals(put,m):
    # x increases from the shrubs towards the classroom opening. The backing
    # stands in front of the existing facade. The old window is retained behind.
    w = 4.792
    g = Shape()
    g.box(w/2,.119,2.535,w,.247,3.303,m.stone)
    g.box(w/2,-.022,1.317,w,.076,.861,m.stone)
    for j in range(3):
        g.box(w/2,-.06,1.113+.216*j,w,.005,.006,m.brass)
    for j in range(4):
        g.box(.626+1.132*j,-.06,1.314,.005,.004,.834,m.brass)
    for y,z,d,h in ((-.038,1.732,.128,.032),(-.034,1.77,.175,.043)):
        g.box(w/2,y,z,w+.021,d,h,m.stone)
    for j in range(96):
        g.box(w*(j+.5)/96,-.026,1.863,w/96-.004,.062,.143,m.wood if j%7 else m.brass)
    masonry(g,0,w,1.936,4.123,.026)
    g.box(w/2,-.013,4.135,w+.053,.212,.138,m.bronze)
    g.box(w/2,-.073,4.208,w+.136,.34,.125,m.chalk)
    g.box(.018,-.015,2.505,.058,.212,3.231,m.bronze)
    g.box(w-.018,-.015,2.505,.054,.212,3.231,m.bronze)
    g.box(w/2,-.04,2.706,w-.074,.038,.171,m.bronze)
    put('奖牌墙','东端面砖与纪年带',g)
    g = Shape()
    seal(g,.309,3.76,.095,.029,m.green,m.gold)
    for j,ch in enumerate('奥林匹克'):
        letter(g,ch,.521+j*.113,3.771,.096,.028,.016,m.paper)
    for j,ch in enumerate('金牌之路'):
        letter(g,ch,1.086+j*.17,3.767,.164,.031,.022,m.gold)
    year(g,m,1998,.22,2.708)
    year(g,m,2025,4.194,2.708)
    # The centre band includes several repeated years. Only transcribe
    # the clear date groups. Use brass ticks in the illegible sections.
    for j in range(1,15):
        disc(g,.219+j*.196,2.706,.009,.057,.066,m.gold,10)
        if j%2:
            g.box(.219+j*.196,-.061,2.659,.004,.011,.046,m.gold)
    for j,v in enumerate((2022,2022,2023,2024,2025)):
        year(g,m,v,3.244+.19*j,2.708)
        g.box(3.389+.19*j,-.061,2.708,.025,.005,.004,m.brass)
    put('奖牌墙','奥林匹克金牌之路',g)
    g = Shape()
    hues = [m.iron,m.blue,m.brass,m.green,m.chalk,m.bronze]
    from random import Random
    rng = Random(1321)
    matt = finish('金属展框底',(.361,.258,.107),.473,.53)
    sealant = finish('展卡内边',(.042,.072,.039),.438,.29)
    for row in (0,1):
        z = 3.055-.648*row
        for i in range(11-row):
            x = .359+i*.388+row*.194
            g.box(x,-.048,z,.313,.036,.397,matt)
            rim(g,x,z,.314,.397,-.065,.014,.007,sealant)
            rim(g,x,z,.302,.388,-.066,.014,.004,m.satin)
            # Tonal blocks reproduce the density of the print, not its
            # photographs, identifiable individuals, names or results.
            g.box(x,-.069,z+.061,.281,.009,.216,m.iron)
            for j in range(4):
                g.box(x,-.075,z+.133-.05*j,.278,.006,.049,
                      hues[rng.randrange(len(hues))] if j!=1 else m.bronze)
            for j in range(rng.randrange(3,8)):
                dx = rng.uniform(-.116,.116)
                length = rng.uniform(.016,.05)
                g.box(x+dx,-.079-j*.0006,z+rng.uniform(.018,.128),length,.0019,
                      rng.uniform(.017,.1),rng.choice([m.green,m.chalk,m.paper,m.bronze,m.brass]))
            if (i+row)%4==1:
                g.box(x-.027,-.085,z+.068,.157,.002,.049,m.red)
                for j in range(7):
                    g.box(x-.086+j*.019,-.086,z+.069,.01,.002,.006,m.paper)
            for j in range(3):
                g.box(x,-.069,z-.082-j*.029,.173-j*.033,.007,.006,m.bronze)
            for dx in (-.139,.139):
                disc(g,x+dx,z-.177,.004,.073,.078,m.gold,8)
    put('奖牌墙','两行错列的金边卡框',g,'按近景调整两排卡片的间距与短边比例，年份为可辨片段，卡面只留疏密色块。')

def corner_seat(put,m):
    g = Shape()
    # Arm-free seat spanning the end of the planting gap.
    for j in range(5):
        g.box(0,(j-2)*.096,1.353,2.459,.089,.043,m.wood)
    for j in range(4):
        g.box(0,.204+j*.014,1.457+j*.102,2.456,.035,.082,m.wood)
    for x in (-1.127,0,1.127):
        g.rod((x,.23,1.),(x,.281,1.842),.027,m.green)
        g.rod((x,-.204,1.32),(x,.262,1.32),.025,m.green)
        for y in (-.179,.212):
            g.box(x,y,.895,.094,.09,.02,m.green)
            g.rod((x,y,.91),(x,y,1.331),.022,m.green)
        for j in range(4):
            disc(g,x,1.457+j*.102,.007,-.194-j*.014,-.18-j*.014,m.brass,8)
    g.rod((-1.194,.278,1.827),(1.194,.278,1.827),.025,m.green)
    g.box(0,.166,1.638,.402,.033,.087,m.brass)
    for i in (-1,1):
        g.box(0,.145,1.634+.014*i,.27,.011,.004,m.gold)
    arcs(g,2.442,m)
    put('柱廊','东端木长椅与弧托',g,'红筒左侧、绿化前有带靠背的木长椅，中央小牌内容留空。')


def arcs(g,span,m):
    for y in (-.182,.189):
        points = [(span*(u/16-.5),y,.929+1.459*(u/16)*(1-u/16)) for u in range(17)]
        for p,q in zip(points,points[1:]):
            g.rod(p,q,.029,m.green,10)
        for x,_,z in points[3:14:5]:
            g.rod((x,y,z),(x,y,1.339),.017,m.green,9)


def easel(g,w,m,white,k):
    """One self-supporting folding leaf, with a pitched display surface."""
    rim_mat = m.bronze if white else m.green
    paper = (finish('临展乳白板',(.855,.855,.84),.79,glow=.054) if white
             else finish('青绿喷绘',(.043,.241,.202),.77))
    edge = m.red if white else m.chalk
    y,z = .173,2.156
    # The page leans in along with its frame. A real back leg reaches the deck.
    for sign in (-1,1):
        x = (w/2-.021)*sign
        for p in (-y,y):
            beam(g,(x,p,.885),(x,0,z+.031),.022,.022,rim_mat)
            g.box(x,p,.897,.048,.058,.023,m.iron)
        g.rod((x,-.112,1.295),(x,.112,1.295),.0075,m.iron,7)
        g.rod((x-.02,0,z),(x+.02,0,z),.019,m.brass,8)
    mat = place(0.,-.075,1.635) @ Matrix.Rotation(-.135,4,'X')
    def box(x,y,z,w,h,material):
        item = Shape()
        item.box(x,-y,z,w,.009,h,material)
        g.solid([tuple(mat@Vector(p)) for p in item.verts],item.faces,material)
    box(0,0,0,w-.033,1.04,rim_mat)
    box(0,.009,0,w-.06,1.006,paper)
    box(0,.015,.357,w-.082,.062,edge)
    for sign in (-1,1):
        box(sign*(w*.5-.061),.015,-.016,.013,.942,edge)
        box(0,.016,sign*.466,w-.109,.014,edge)
    if white:
        for j in range(5):
            box(-.017*(j%2),.018,.226-.069*j,w*.61-.035*(j%2),.012,m.iron)
        for j in (-1,1):
            box(j*w*.176,.018,-.223,w*.232,.125,m.chalk if j==1 else m.satin)
        box(0,.018,-.382,.326,.022,m.red)
    else:
        for j in range(2):
            box(0,.016,.263-j*.068,w*.598,.029,m.gold)
        for i in range(4):
            box((1 if i%2 else -1)*w*.19,.017,-.019-(i//2)*.24,w*.355,.214,
                (m.blue,m.chalk,m.wood,m.stone,m.bronze)[(i+k)%5])
            box((1 if i%2 else -1)*w*.19,.026,-.061-(i//2)*.24,w*.355,.025,m.white)


def splice(g,part):
    first = len(g.verts)
    g.verts.extend(part.verts)
    for face,k,smooth in zip(part.faces,part.indices,part.smooth):
        mat = part.mats[k]
        if mat not in g.mats:
            g.mats.append(mat)
        g.faces.append(tuple(first+j for j in face))
        g.indices.append(g.mats.index(mat))
        g.smooth.append(smooth)


def temporary(put,arc,m):
    from math import atan2
    from gallery_bay import advance
    for first,last,count,white,label in ((8.22,14.95,10,True,'白底红边'),(14.95,26.87,14,False,'青绿展面')):
        pitch = (last-first)/count
        g = Shape()
        for j in range(count):
            s = first+pitch*(j+.5)
            def centre(at):
                return Vector(arc.pos(at,advance(at)-3.17,.0))
            a,b = centre(s-pitch/2),centre(s+pitch/2)
            u,v = centre(s),b-a
            leaf = Shape()
            easel(leaf,v.length-.028,m,white,j)
            splice(g,transform(leaf,place(u.x,u.y,0,atan2(v.y,v.x))))
        put('临展可隐藏',label,g,'临时折架，按内外两张实景中的换色处估定范围。数量与图文简化，无原图与姓名。')
