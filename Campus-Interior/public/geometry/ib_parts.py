# SPDX-License-Identifier: GPL-3.0-or-later
"""HIS interior kit. All positions in the two wings are in the same metres as J13.
An elevation's positive d points into the corridor. Its hinged leaves open away from it.
"""
from math import cos, sin, pi, ceil
from functools import lru_cache
from mathutils import Vector
from kit import Shape, bpy, d
from survey_parts import beam, ball, cuboid, section, colour, grain
from international_parts import Face, frame, mat, pane, glazing, Finishes

# Finish levels, indexed by the first digit on the room signs, not an assumed storey number.
B=(.181,3.342,7.267,11.187)
C=(.196,3.663,7.572,11.478,14.742)
BR=(None,3.315,7.106,11.244)
# North end of the graded indoor bridges. Level off before the first door jamb.
LANDING=(None,145.437,144.531)
SOFFIT=(None,6.47,10.246)
HALL=(-158.846,-156.131)


def finish(label,rgb,rough=.52,metal=0.,detail=0.,vary=.19,stretch=(1.,1.,1.),glow=0.):
    m=colour('J14·'+label,rgb,rough,metal,glow=glow)
    if detail:
        grain(m,detail,.0008,vary,stretch)
    return m


class Palette(Finishes):
    def __init__(self):
        super().__init__()
        self.white=finish('象牙墙漆',(.813,.796,.738),.73,detail=93,vary=.041)
        self.chalk=finish('微孔矿棉板',(.702,.722,.694),.79,detail=182,vary=.109)
        self.grey=finish('灰铝龙骨',(.448,.471,.472),.49,.27)
        self.china=finish('白釉陶瓷',(.864,.858,.797),.214)
        self.speck=finish('水磨石·浅青',(.506,.531,.461),.366,detail=142,vary=.37)
        self.border=[finish('水磨石·'+name,c,.402,detail=116,vary=.343) for name,c in (
            ('深绿',(.127,.285,.212)),('薄荷',(.21,.526,.462)),('浅绯',(.552,.325,.247)),('雾蓝',(.186,.356,.443)))]
        self.creamstone=finish('教室米色地砖',(.641,.548,.436),.231,detail=88,vary=.161)
        self.line=finish('浅灰勾缝',(.265,.24,.195),.54)
        self.foot=finish('镜黑踢脚',(.045,.037,.033),.278,detail=94,vary=.28)
        self.ash=finish('银灰踏步',(.274,.361,.399),.471,detail=138,vary=.32)
        self.stairband=[finish('梯间·'+k,c) for k,c in (
            ('天蓝',(.241,.56,.788)),('青绿',(.223,.702,.542)),('珊瑚',(.789,.332,.365)),('淡绿',(.391,.665,.362)))]
        self.wrought=finish('黑锻铁',(.029,.024,.026),.333,.66)
        self.handrail=finish('枣木扶手',(.245,.072,.031),.257,detail=15,vary=.66,stretch=(.458,.458,5.2))
        self.oak=finish('榉木门套',(.568,.305,.138),.415,detail=8,vary=.382,stretch=(3.6,3.6,.173))
        self.birch=finish('白桦横纹',(.688,.455,.26),.382,detail=11,vary=.436,stretch=(.311,.317,4.21))
        self.walnut=finish('胡桃护墙',(.312,.13,.065),.437,detail=7,vary=.69,stretch=(5.8,5.8,.091))
        self.door=finish('灰蓝教室门',(.149,.223,.279),.463,.102)
        self.red=finish('深绛门套',(.163,.022,.019),.381,detail=39,stretch=(2.,2.,.1))
        self.frost=glazing('下窗磨砂膜',(.694,.767,.745),.237,.482)
        self.mirror=finish('银镜',(.862,.909,.932),.032,1.)
        self.gold=finish('黄铜小字',(.878,.537,.151),.331,.63)
        self.navy=finish('藏蓝铭牌',(.021,.047,.113),.398,.12)
        self.matblue=finish('青蓝弹性地面',(.107,.251,.321),.57,detail=84,vary=.19)
        self.rubber=finish('蓝灰软板',(.163,.212,.249),.6,detail=75)
        self.apricot=finish('豆沙胶面',(.569,.321,.29),.516,detail=113)
        self.lamp=finish('柔白灯罩',(1.,.956,.855),.36,glow=4.6)
        self.letter=finish('文字白',(.986,.971,.91),.47,glow=.095)
        self.blackglass=glazing('教学区明窗',(.291,.36,.339),.908,.057)


@lru_cache(None)
def glyphs(text):
    """Freeze the built-in font to triangles. No private files or font links in the output."""
    font=d.curves.new('IB typesetter','FONT')
    font.body=text
    font.align_x='CENTER'
    font.align_y='CENTER'
    font.resolution_u=4
    font.fill_mode='FRONT'
    obj=d.objects.new('IB typesetter',font)
    bpy.context.scene.collection.objects.link(obj)
    try:
        graph=bpy.context.evaluated_depsgraph_get()
        mesh=obj.evaluated_get(graph).to_mesh()
        pts=[(p.co.x,p.co.y)for p in mesh.vertices]
        faces=[tuple(p.vertices)for p in mesh.polygons]
        x,y=zip(*pts)
        return [(a-(min(x)+max(x))/2,b-(min(y)+max(y))/2)for a,b in pts],faces,max(x)-min(x),max(y)-min(y)
    finally:
        d.objects.remove(obj,do_unlink=True)
        d.curves.remove(font)


def text(g,f,word,u,d,z,w,h,tint):
    pts,faces,width,height=glyphs(word)
    s=-f.sign if f.ns else f.sign
    size=min(w/width,h/height)
    g.solid([f.xyz(u+s*x*size,d,z+y*size) for x,y in pts],faces,tint)


def number(g,f,code,u,z,material,pitch=.066,h=.063):
    """Individual metal letters with return edges. Positive depth faces the reader."""
    direction=-f.sign if f.ns else f.sign
    for j,char in enumerate(code):
        mid=u+direction*(j-(len(code)-1)*.5)*pitch
        pts,faces,width,height=glyphs(char)
        scale=min(.823*pitch/width,h/height)
        n=len(pts)
        vs=[f.xyz(mid+direction*x*scale,d,z+y*scale) for d in (-.001,.008) for x,y in pts]
        boundary={}
        fs=[]
        for tri in faces:
            fs.append(tuple(reversed(tri)))
            fs.append(tuple(t+n for t in tri))
            for a,b in zip(tri,tri[1:]+tri[:1]):
                if (b,a) in boundary:
                    del boundary[b,a]
                else:
                    boundary[a,b]=True
        fs.extend((a,b,b+n,a+n) for a,b in boundary)
        g.solid(vs,fs,material)


def plaque(g,f,m,word,u,z,w=.286,d=.011,sub='',wood=False):
    h=.113 if not sub else .166
    f.box(g,u,d,z,w,.018,h,m.walnut if wood else m.navy)
    text(g,f,word,u,d+.0095,z+(.026 if sub else 0),w-.042,h*.45,m.letter)
    if sub:
        text(g,f,sub,u,d+.0098,z-.041,w-.026,.036,m.letter)


def panel(g,f,m,u,z,w,h,material,d=.025):
    f.box(g,u,d,z,w,.044,h,material)
    for v in (u-w*.5,u+w*.5):
        f.box(g,v,d,z,.021,.059,h+.021,m.alloy)
    for t in (z-h*.5,z+h*.5):
        f.box(g,u,d,t,w,.059,.021,m.alloy)


def opening(g,f,m,center,z,w=1.02,h=2.133,trans=.496,style='class',label='',hinge=1,
            depth=.164,leaves=1,sign=1,angle=88.,top=None):
    """Framed, glazed or flush doors. The returned hole includes the real transom.
    Hinge=1 is the low-u side. Angle=0 leaves the door shut.
    """
    a,b=center-w*.5,center+w*.5
    col={'matte':m.alloy,'oak':m.oak,'red':m.red,'green':m.green,'glass':m.green,'dark':m.walnut,
         'class':m.door,'vision':m.door,'entry':m.door,'white':m.band,'plain':m.teal,'library':m.oak,'timber':m.oak}[style]
    if style=='timber':
        col=finish('栗褐窄窗木门',(.26,.082,.031),.402,detail=11,vary=.286,stretch=(3.2,3.2,.153))
    rim=.051
    Z=z+h
    for u in (a+rim*.5,b-rim*.5):
        f.box(g,u,-depth/2,z+(h+trans)*.5,rim,depth+.034,h+trans,col)
        f.box(g,u,-depth/2,z+.043,rim+.006,depth+.043,.086,m.foot)
    f.box(g,center,-depth/2,Z-rim*.5,w,depth+.03,rim,col)
    if trans>.01:
        frame(g,f,m,(a+rim*.92,b-rim*.92,Z-.014,Z+trans),leaves if w>1.4 else 2,
              d=-depth/2,metal=col,rim=.037,depth=.081,glass=m.blackglass)
    if label:
        plaque(g,f,m,label,center+sign*(w/2+.212),z+1.577,w=.296)
    if top:
        plaque(g,f,m,top,center,Z+trans+.113,.533)
    for j in range(leaves):
        direction=hinge if leaves==1 else (1 if not j else -1)
        u0=a+rim if direction>0 else b-rim
        l=(w-2*rim)/leaves-.008
        theta=(angle[j] if isinstance(angle,tuple) else angle)*pi/180
        # Unit tangent and normal in this elevation, so the leaf and latch rotate as one.
        def p(x,y,r):
            return f.xyz(u0+direction*(x*cos(theta)+y*sin(theta)),
                         -.055-x*sin(theta)+y*cos(theta),z+r)
        def plank(x,X,y,r,R,thick,finish):
            beam(g,p(x,y,(r+R)/2),p(X,y,(r+R)/2),thick,R-r,finish)
        if style in ('entry','vision','timber'):
            a0,b0=(l*.144,l*.855) if style=='vision' else (l*.64,l*.857)
            bot,cap=(.891,h-.204) if style=='vision' else (.938,h-.172)
            for aa,bb,low,high in ((0.,l,.012,bot),(0.,l,cap,h-rim-.004),
                                   (0.,a0,bot,cap),(b0,l,bot,cap)):
                plank(aa,bb,0,low,high,.044,col)
            plank(a0,b0,.0,bot,cap,.007,m.blackglass)
            for u in (a0,b0):
                plank(u-.014,u+.014,0,bot,cap,.054,col)
            for r in (bot,cap):
                plank(a0,b0,0,r-.013,r+.013,.054,col)
        elif style in ('green','glass','library','red','matte'):
            low=.786 if style=='green' else (.052 if style=='matte' else .119)
            trim=.021 if style=='matte' else (.069 if style!='red' else l*.347)
            for x in (0.,l-trim):
                plank(x,x+trim,0,.013,h-rim-.004,.05,col)
            plank(trim,l-trim,0,.013,low,.04,col)
            plank(trim,l-trim,0,h-rim-.112,h-rim-.004,.044,col)
            plank(trim,l-trim,0,low,h-rim-.112,.009,m.frost if style in ('red','matte') else m.blackglass)
            if style=='green':
                plank(trim,l-trim,.012,.088,low-.078,.026,m.teal)
            if style=='glass':
                plank(trim,l-trim,0,.814,.881,.053,col)
        else:
            plank(0,l,0,.014,h-rim-.006,.041,col)
        for level in (.253,h-.281,1.14):
            g.rod(p(.009,.019,level-.062),p(.009,.019,level+.062),.008,m.steel,8)
        for side in (-1,1):
            Y=side*.073
            x=l-(.053 if style in ('green','library','glass','timber') else .082)
            g.rod(p(x,0,1.001),p(x,Y,1.001),.017,m.steel)
            if style in ('glass','library','matte','timber'):
                g.rod(p(x,0,1.432),p(x,Y,1.432),.016,m.steel)
                g.rod(p(x,Y,.957),p(x,Y,1.48),.014,m.steel)
            else:
                g.rod(p(x,Y,1.001),p(x-.128,Y,1.001),.012,m.steel)
                g.rod(p(x,0,.926),p(x,side*.031,.926),.016,m.steel)
    return a,b,z-.002,Z+trans


def inside_window(g,f,m,a,b,z,sill=.869,head=2.625,n=4,frost=True,guard=0,depth=.164):
    bottom=z+sill
    top=z+head
    mid=min(bottom+.58,top-.26)
    frame(g,f,m,(a,b,bottom,top),n,(mid,) if frost else (),d=-depth*.494,
          glass=m.blackglass,metal=m.green,rim=.041)
    if frost:
        pane(g,f,a+.041,b-.041,bottom+.035,mid-.022,-depth*.49+.002,m.frost)
    f.box(g,(a+b)*.5,-depth/2,bottom-.015,b-a+.076,depth+.092,.034,m.edge)
    if guard:
        for j in range(guard):
            f.box(g,(a+b)/2,.034,z+.178+.154*j,b-a,.036,.039,m.green)
    return a,b,bottom,top


def wall(g,f,m,a,b,z,Z,holes=(),material=None,thick=.164,paint=True,foot=True):
    """A continuous wall with separate inside plaster and skirting, cut at every door."""
    skin=material or m.white
    f.infill(g,a,b,z-.008,Z,holes,skin,thick)
    if paint and skin!=m.white:
        f.infill(g,a,b,z-.005,Z-.004,holes,m.white,.009,-thick+.002)
    if foot:
        f.infill(g,a,b,z,z+.108,holes,m.foot,.014,.012)
        f.infill(g,a,b,z,z+.106,holes,m.foot,.016,-thick+.002)


def floor(g,m,x,y,X,Y,z,tint=None,tile=0.):
    cuboid(g,x,y,z-.042,X,Y,z,tint or m.creamstone)
    if tile:
        for j in range(1,round((X-x)/tile)):
            g.box(x+j*tile,(y+Y)*.5,z+.00035,.0028,Y-y,.00076,m.line)
        for j in range(1,round((Y-y)/tile)):
            g.box((X+x)*.5,y+j*tile,z+.00035,X-x,.0028,.00076,m.line)


def runner(g,m,x,y,X,Y,z,level,side=.218,along_y=True):
    floor(g,m,x,y,X,Y,z,m.speck)
    for s in (-1,1):
        d=side*.5
        if along_y:
            g.box(x+d if s<0 else X-d,(y+Y)*.5,z+.001,side,Y-y,.002,m.border[level])
        else:
            g.box((x+X)*.5,y+d if s<0 else Y-d,z+.001,X-x,side,.002,m.border[level])


def ceiling(g,m,x,y,X,Y,z,grid=.604,lamps='spot',spacing=4):
    """Fine T bars below a mineral fibre plane. Recessed lamps and real grilles."""
    g.box((x+X)/2,(y+Y)/2,z+.034,X-x,Y-y,.068,m.chalk)
    nx=max(1,round((X-x)/grid))
    ny=max(1,round((Y-y)/grid))
    w,h=(X-x)/nx,(Y-y)/ny
    for i in range(nx+1):
        g.box(x+w*i,(y+Y)/2,z-.002,.013,Y-y,.004,m.grey)
    for j in range(ny+1):
        g.box((x+X)/2,y+h*j,z-.002,X-x,.014,.004,m.grey)
    if lamps=='none':
        return
    ix=[nx//2] if nx<7 else list(range(2,nx-1,spacing))
    iy=[ny//2] if ny<7 else list(range(2,ny-1,spacing))
    for i in ix:
        for j in iy:
            u,v=x+(i+.5)*w,y+(j+.5)*h
            if lamps=='spot':
                for a,r,s in ((.018,.097,m.steel),(.023,.082,m.cream),(.025,.069,m.lamp)):
                    g.rod((u,v,z-.003),(u,v,z-a),r,s,16)
            else:
                g.box(u,v,z-.009,w-.018,h-.018,.016,m.alloy)
                g.box(u,v,z-.019,w-.05,h-.05,.009,m.lamp)
                for t in range(-3,4):
                    g.box(u,v+t*h/8,z-.029,w-.054,.014,.021,m.band)
                for t in (-.153,.153):
                    g.box(u+w*t,v,z-.03,.02,h-.051,.027,m.band)


def lum(st,label,p,watts,size=2.4,h=None,color=(1.,.946,.867)):
    name=st.key+'光·'+label
    light=d.lights.new(name,'AREA')
    light.shape='RECTANGLE' if h else 'DISK'
    light.size=size
    if h:
        light.size_y=h
    light.energy=watts
    light.color=color
    obj=d.objects.new(name,light)
    obj.location=p
    st.group('室内照明').objects.link(obj)
    return obj


def edge_trim(g,f,m,a,b,z,d=.034):
    f.box(g,(a+b)/2,d,z+.876,b-a,.065,.129,m.oak)
    f.rod(g,(a,d+.029,z+.947),(b,d+.029,z+.947),.017,m.birch)
    f.rod(g,(a,d+.032,z+.817),(b,d+.032,z+.817),.012,m.walnut)


def sink(g,f,m,start,end,z,count,child=False,mirror=True):
    h=.594 if child else .817
    w=end-start
    u=(start+end)/2
    f.box(g,u,.033,z+h+.219,w,.062,.551,m.china)
    for y,Y,t in ((.303,.59,-.104),(.572,.048,-.034),(.154,.209,.003)):
        f.box(g,u,y,z+h+t,w,Y,.057 if t!=-.034 else .142,m.china)
    for x in (start+.032,end-.032):
        f.box(g,x,.293,z+h-.036,.062,.586,.136,m.china)
    if not child and mirror:
        panel(g,f,m,u,z+h+.666,w,.914,m.mirror,.023)
    for j in range(count):
        x=start+w*(j+.5)/count
        if child:
            panel(g,f,m,x,z+h+.494,w/count-.089,.681,m.mirror,.052)
        f.rod(g,(x,.182,z+h),(x,.182,z+h+.176),.021,m.steel)
        f.rod(g,(x,.181,z+h+.157),(x,.328,z+h+.157),.014,m.steel)
        f.rod(g,(x,.325,z+h+.165),(x,.325,z+h+.134),.015,m.steel)
        f.rod(g,(x,.182,z+h+.196),(x,.112,z+h+.205),.011,m.steel)
        f.rod(g,(x,.349,z+h-.082),(x,.349,z+h-.066),.028,m.steel)
        if j%2==0:
            f.rod(g,(x,.356,z+h-.118),(x,.356,z+.3),.027,m.band)
            f.rod(g,(x,.356,z+.3),(x,.0,z+.3),.027,m.band)
    if child:
        f.box(g,end-.152,.16,z+h+.185,.114,.137,.201,m.gold)
        f.box(g,end-.152,.223,z+h+.174,.042,.026,.084,m.china)
