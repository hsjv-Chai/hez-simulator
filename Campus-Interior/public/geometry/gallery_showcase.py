# SPDX-License-Identifier: GPL-3.0-or-later
"""The calligraphy club case at the end of the four-bay walk, scene 31.

V37, 171.607–176.106 seconds and the long view through the hall at 298 s.
Absolute elevations meet the existing gallery. The projecting front, glass,
paper and lower wall have distinct measured planes. Only permanent signage
was outlined. The exhibits are newly drawn, anonymous graphic surrogates.
"""
from math import cos, sin, tau
from random import Random

import numpy as np
from mathutils import Matrix, Vector

from kit import Shape, bpy, d, scene
from survey_parts import ball, cuboid, require, tree
from gallery_fittings import TAG, finish
from gallery_surface import Finish
from gallery_tablet import triangulate

MID = 150.1385
FLOOR = .88543
PIER = 1.992
WIDTH = 1.935
SILL,TOP = 1.718,3.242
SOFFIT = 3.58
FACE,BACK = -80.937,-79.755
POST_FACE = -80.2665
PANEL = -80.112
SHELL = '书画窗·墙身与挑檐'
GILT = '书画窗·檐下金字'
LIGHTS = '书画窗·两盏嵌灯'
DRAIN = '书画窗·北柱雨水管'
CASE = '书画窗·双扇铜框'
GLASS = '书画窗·双侧玻璃'
HARDWARE = '书画窗·锁和插销'
PAPER = '书画窗·画卷与字幅'
INK = '书画窗·社名与圆印'
ATLAS = TAG+'书画窗·纸墨习作'
NOTE = ('音乐厅直廊东端书画社展窗。框、锁、灯、铭文、金字和水管参照连续实拍。'
        '落位与两侧既有方柱对齐。展纸为重新绘制的排版、山水色块与抽象笔触。')


def put(st,label,g):
    return st.add('书画社展窗',label,g,note=NOTE)


def panel(g,x0,x1,l,r,b,t,mat):
    """The case faces -X. Horizontal readings increase to the viewer's right."""
    require(x1>x0 and r>l and t>b,'Inverted case panel')
    cuboid(g,x0,MID-r,b,x1,MID-l,t,mat)


def paint(name,rgb,rough=.62,metal=0.,grain=.00017):
    f = Finish('书画窗·'+name,rgb,rough,metal)
    macro = f.noise(5.7,4.)
    fine = f.noise(274.,2.)
    fac = f.ramp(f.add(macro,f.mul(.34,fine)),.404,.94,.889,1.086)
    f.set('Base Color',f.mix(f.tint,fac))
    f.set('Roughness',f.ramp(fine,.178,.798,rough-.065,rough+.074))
    f.relief(fine,grain,.537)
    return f.ready()


def granite(n):
    tint = (1.,.968,1.041)[n]
    f = Finish('书画窗·粉麻'+str(n),(.363*tint,.26*tint,.211*tint),.681)
    coarse = f.noise(48.,3.,.641)
    fines = f.noise(255.,2.,.631)
    dot = f.noise(461.,2.,.578)
    mica = f.ramp(f.add(fines,f.mul(.333,dot)),.735,.816,0.,1.)
    colour = f.mix(f.tint,(.129,.086,.076,1.),mica,'MIX')
    shade = f.ramp(f.add(f.mul(.37,coarse),dot),.424,.883,.653,1.337)
    f.set('Base Color',f.mix(colour,shade))
    f.relief(fines,.00064,.667)
    return f.ready()


def cap(g,plaster):
    # Through the lower skin into two actual circular recesses.
    pts = [(FACE,-2.104),(POST_FACE,-2.104),(POST_FACE,2.104),(FACE,2.104)]
    loops = []
    for y in (-1.019,1.019):
        loops.append(list(range(len(pts),len(pts)+40)))
        pts.extend((-80.604+.057*cos(tau*i/40),y+.057*sin(tau*i/40)) for i in range(40))
    n = len(pts)
    vs = [(x,MID+y,z) for z in (SOFFIT,SOFFIT+.074) for x,y in pts]
    fs = []
    for tri,mask in triangulate(pts,loops):
        if not mask:
            fs.extend((tri[::-1],tuple(i+n for i in tri)))
    for row in [list(range(4)),*(q[::-1] for q in loops)]:
        fs.extend((a,b,b+n,a+n) for a,b in zip(row,row[1:]+row[:1]))
    g.solid(vs,fs,plaster)
    panel(g,FACE,POST_FACE,-2.104,2.104,SOFFIT+.074,4.3985,plaster)
    panel(g,FACE,POST_FACE,-2.052,2.052,4.3985,4.824,plaster)


def body(st):
    g = Shape()
    wall = paint('白砂',(.628,.579,.526),.78,grain=.00068)
    shadow = finish('书画窗·收口',(.096,.079,.061),.86)
    join = finish('书画窗·粉麻缝',(.155,.112,.088),.93)
    trim = paint('墙裙线',(.452,.373,.297),.723,grain=.00053)
    face = [granite(i) for i in range(3)]
    # The roof beam crosses x = -80.166 ... -79.814 above 4.4855.
    # Tuck both skins up to that beam. Keep the back of the pier clear.
    # Follow the existing plinth, lip and reveal of both gallery posts.
    for lo,hi,inset in ((-.003,.1465,.011),(.1465,.156,.012),(.156,.163,.0025),
                        (.163,4.4855-FLOOR,0.)):
        a,b = FLOOR+lo,FLOOR+hi
        span = PIER-inset
        panel(g,-79.975,BACK,-span,span,a,b,wall)
        for l,r in ((-span,-WIDTH),(WIDTH,span)):
            panel(g,-80.049,-79.975,l,r,max(a,FLOOR),min(b,TOP),shadow)
            panel(g,-80.074,-80.049,l+.003,r-.003,max(a,FLOOR+.094),min(b,TOP),wall)
    panel(g,POST_FACE,-79.975,-PIER,PIER,SOFFIT,4.4855,wall)
    panel(g,POST_FACE,-80.166,-PIER,PIER,4.4855,4.824,wall)
    panel(g,-79.814,BACK,-PIER,PIER,4.4855,4.824,wall)
    cap(g,wall)
    panel(g,-79.982,-79.975,-WIDTH,WIDTH,FLOOR,SILL,join)
    panel(g,-80.012,-79.982,-WIDTH,WIDTH,FLOOR-.002,FLOOR+.091,trim)
    lines = (-WIDTH,-1.298,-.643,.0,.665,1.325,WIDTH)
    for i,(a,b) in enumerate(zip(lines,lines[1:])):
        panel(g,-79.998,-79.982,a+.0016,b-.0016,FLOOR+.094,SILL,face[(2*i+1)%3])
    panel(g,-80.199,-79.975,-PIER,PIER,TOP,SOFFIT,shadow)
    for a,b in zip((-PIER,-.644,.678),(-.644,.678,PIER)):
        panel(g,-80.22,-80.199,a+.001,b-.001,TOP+.003,SOFFIT,wall)
    put(st,SHELL,g)


def lights(st):
    g = Shape()
    chrome = finish('嵌灯·银圈',(.417,.38,.348),.29,.67)
    dark = finish('嵌灯·灯腔',(.045,.037,.031),.423,.34)
    socket = finish('嵌灯·瓷座',(.628,.602,.581),.46)
    lens = finish('嵌灯·乳白罩',(.787,.723,.591),.364,glow=.099)
    for y in (MID-1.019,MID+1.019):
        def disc(a,b,r,m,r2=None):
            g.rod((-80.604,y,a),(-80.604,y,b),r,m,40,r2)
        disc(SOFFIT+.052,SOFFIT+.074,.055,dark)
        disc(SOFFIT+.022,SOFFIT+.054,.038,socket)
        disc(SOFFIT-.004,SOFFIT+.025,.034,lens)
        ball(g,-80.604,y,SOFFIT-.006,.034,.034,.013,lens,32,8)
        for r,R,z,h,m in ((.046,.0567,.0,.053,dark),(.048,.065,-.004,.004,chrome),
                           (.042,.048,-.003,.008,chrome),(.043,.047,.005,.011,socket)):
            vs = []
            for radius,dz in ((r,z),(R,z),(R,z+h),(r,z+h)):
                vs.extend((-80.604+radius*cos(i*tau/40),y+radius*sin(i*tau/40),SOFFIT+dz)
                          for i in range(40))
            fs = []
            for k in range(4):
                a,b = 40*k,40*((k+1)%4)
                fs.extend((a+i,a+(i+1)%40,b+(i+1)%40,b+i) for i in range(40))
            g.solid(vs,fs,m,(*range(40,80),*range(120,160)))
    put(st,LIGHTS,g)


def pipe(st):
    g = Shape()
    x,y = -80.517,152.176
    white = paint('排水立管',(.524,.461,.405),.698)
    lip = paint('活接',(.418,.353,.284),.723)
    gasket = finish('书画窗·管箍暗沿',(.113,.08,.056),.754)
    iron = finish('书画窗·管托',(.235,.187,.146),.504,.426)
    g.rod((x,y,FLOOR-.003),(x,y,SOFFIT),.057,white,36)
    for z,r,h,m in ((1.862,.068,.186,white),(2.571,.068,.142,white),
                    (2.732,.062,.064,white),(FLOOR+.019,.066,.081,lip)):
        g.rod((x,y,z-h*.5),(x,y,z+h*.5),r,m,32)
        for s in (-1,1):
            k = z+s*h*.42
            g.rod((x,y,k-.009),(x,y,k+.009),r+.005,lip,32)
            g.rod((x,y,k-.0017),(x,y,k+.0017),r+.0056,gasket,32)
    for z in (1.224,2.639,3.316):
        g.box(-80.37,y,z,.207,.032,.022,iron)
        g.box(-80.281,y,z,.029,.066,.079,iron)
        g.rod((x,y,z-.013),(x,y,z+.013),.074 if z==2.639 else .061,lip,32)
        for s in (-1,1):
            g.rod((x-.009,y+s*.066,z),(x+.021,y+s*.066,z),.005,iron,8)
    for a,b,r,m in ((-.073,.0,.063,white),(-.087,-.069,.072,lip),
                     (-.098,-.084,.064,white),(-.102,-.097,.048,lip)):
        g.rod((x+a,y,1.862),(x+b,y,1.862),r,m,32)
    g.rod((x-.114,y,1.862),(x-.102,y,1.862),.027,white,6)
    put(st,DRAIN,g)


def inscription(g,rings,origin,scale,front,depth,tint,edge):
    # U and V in each tracing point toward the right and down. Both
    # change sign in world YZ. The front-facing faces therefore use -X.
    points,loops = [],[]
    for raw in rings:
        loops.append(list(range(len(points),len(points)+len(raw)//2)))
        points.extend((origin[0]-u*.25/scale,origin[1]-v*.25/scale)
                      for u,v in zip(raw[::2],raw[1::2]))
    n = len(points)
    vs = [(x,y,z) for x in (front+depth,front) for y,z in points]
    fs = []
    for tri,mask in triangulate(points,loops):
        if len(mask)%2:
            fs.extend((tri,tuple(n+i for i in reversed(tri))))
    end = len(g.faces)+len(fs)
    for row in loops:
        fs.extend((b,a,n+a,n+b) for a,b in zip(row,row[1:]+row[:1]))
    g.solid(vs,fs,tint)
    if edge not in g.mats:
        g.mats.append(edge)
    for i in range(end,len(g.faces)):
        g.indices[i] = g.mats.index(edge)


def letters(st):
    g = Shape()
    gold = paint('金字面',(.63,.325,.109),.394,.722,.000068)
    edge = paint('金字侧',(.305,.145,.046),.475,.638,.000082)
    inscription(g,GOLD,(151.7335,4.814),800.,-.019+FACE,.019,gold,edge)
    g.box(FACE-.0095,MID-.884,4.281,.019,.019,.969,gold)
    put(st,GILT,g)
    g = Shape()
    tint = finish('书画窗·题头墨',(.029,.031,.044),.727)
    inscription(g,CLUB,(149.2055,3.183),1170.,PANEL-.00092,.00092,tint,tint)
    put(st,INK,g)



def mitre(g,x0,x1,a,b,c,e,width,m):
    outer = ((a,c),(b,c),(b,e),(a,e))
    inner = ((a+width,c+width),(b-width,c+width),(b-width,e-width),(a+width,e-width))
    for i in range(4):
        row = (outer[i-1],inner[i-1],inner[i],outer[i])
        g.shell([(x0,MID-u,v) for u,v in row],
                [(x1,MID-u,v) for u,v in row],m)


def cabinet(st):
    frame,glass,hardware = Shape(),Shape(),Shape()
    lining = paint('柜内白毡',(.691,.682,.627),.841,grain=.00036)
    casing = paint('香槟框',(.375,.212,.094),.473,.536)
    sash = paint('推扇细边',(.422,.242,.112),.421,.591)
    dull = paint('铜框内角',(.172,.098,.048),.536,.474)
    ledge = paint('亮沿',(.495,.323,.153),.381,.612)
    strip = finish('书画窗·橡胶压条',(.067,.041,.025),.648)
    steel = finish('书画窗·锁舌',(.244,.198,.156),.31,.643)
    key = finish('书画窗·圆锁',(.526,.474,.374),.276,.677)
    wool = finish('书画窗·锁眼',(.017,.012,.008),.94)
    clear = finish('书画窗·低反白玻',(.401,.529,.557),.128,.077,.038)
    panel(frame,PANEL,-79.975,-WIDTH,WIDTH,SILL,TOP,lining)
    mitre(frame,-80.208,PANEL,-WIDTH,WIDTH,SILL,TOP,.048,dull)
    mitre(frame,-80.241,-80.208,-WIDTH,WIDTH,SILL,TOP,.055,casing)
    mitre(frame,-80.243,-80.241,-WIDTH,WIDTH,SILL,TOP,.0033,ledge)
    panel(frame,-80.24,-80.21,-.026,.026,SILL+.054,TOP-.054,casing)
    panel(frame,-80.212,PANEL,-.022,.022,SILL+.046,TOP-.046,dull)
    for block,(a,b) in enumerate(((-WIDTH+.057,-.028),(.028,WIDTH-.057))):
        c,e = SILL+.057,TOP-.057
        mitre(frame,-80.221,-80.205,a-.0024,b+.0024,c-.0024,e+.0024,.059,strip)
        mitre(frame,-80.249,-80.221,a,b,c,e,.044,sash)
        mitre(frame,-80.25,-80.249,a+.039,b-.039,c+.039,e-.039,.0047,ledge)
        mitre(frame,-80.24,-80.222,a+.044,b-.044,c+.044,e-.044,.0055,strip)
        panel(glass,-80.236,-80.23,a+.0495,b-.0495,c+.0495,e-.0495,clear)
        for u in (a+.222,b-.222):
            y = MID-u
            z = SILL+.078
            for x0,x1,r,tint in ((-.001,.0,.017,dull),(-.0037,-.001,.015,steel),
                                  (-.005,-.0037,.011,key),(-.0056,-.005,.0073,steel)):
                hardware.rod((-80.249+x0,y,z),(-80.249+x1,y,z),r,tint,22)
            hardware.box(-80.255,y,z,.0009,.0031,.011,wool)
            hardware.rod((-80.256,y,z+.003),(-80.255,y,z+.003),.0026,wool,12)
            hardware.box(-80.219,y,z,.009,.017,.057,steel)
        # A shallow bottom rail is visible through the empty lower corners.
        panel(hardware,-80.169,-80.115,a+.043,b-.043,SILL+.084,SILL+.101,lining)
        for j in range(8):
            u = a+.078+(b-a-.156)*j/7
            hardware.box(-80.139,MID-u,SILL+.118,.015,.0032,.035,dull)
    put(st,CASE,frame)
    put(st,GLASS,glass)
    put(st,HARDWARE,hardware)



# Horizontal extent as viewed from the hall, then bottom and top.
STRIP = (-1.81,-1.685,2.049,3.055)
GRID = (-1.641,-1.206,2.207,2.945)
TAN = (-1.153,-.778,1.853,3.126)
INK_WASH = (-.635,-.304,2.043,2.806)
HILLS = (.074,.558,2.085,2.856)
LONG = (.544,1.817,2.492,2.876)
NOTELET = (1.084,1.802,2.059,2.427)
TEXTILE = '展幅坐标'
# The blue scroll hangs 14 mm over the horizontal page. Reserve separate
# samples in the atlas to keep the overlaid edges distinct at an angle.
SHIFT = .054
BLUE_UV = (HILLS[0]-SHIFT,HILLS[1]-SHIFT,*HILLS[2:])


def sheet(g,extents,tint,forward,curl=.0011):
    # Thin folded edge and a slight bow between the pins. The back and
    # front share their boundary with the return around the perimeter.
    l,r,b,t = extents
    m,n = 8,12
    points,fs = [],[]
    for j in range(n+1):
        v = j/n
        for i in range(m+1):
            u = i/m
            wave = (.45+.23*sin(19.*u+2.74*v)+.284*cos(9.5*u-1.6*v))*sin(v*tau*.5)
            corner = ((2*u-1.)**6)*(1.-v)**6
            x = PANEL-forward-curl*(.752*wave+corner)
            points.append((x,MID-l-(r-l)*u,b+(t-b)*v))
            if i<m and j<n:
                k = j*(m+1)+i
                fs.append((k,k+1,k+m+2,k+m+1))
    count = len(points)
    points += [(x+.00061,y,z) for x,y,z in points]
    fs += [tuple(k+count for k in reversed(row)) for row in fs]
    rim = (list(range(m))+[j*(m+1)+m for j in range(n)]+
           [count-1-i for i in range(m)]+[j*(m+1) for j in range(n,0,-1)])
    for a,k in zip(rim,rim[1:]+rim[:1]):
        fs.append((k,a,a+count,k+count))
    g.solid(points,fs,tint,range(2*m*n))


def contents(st):
    g = Shape()
    art = ink_material()
    silk = paint('绢边',(.682,.599,.441),.834,grain=.0002)
    jade = paint('细绫',(.477,.526,.446),.79,grain=.00014)
    wood = paint('木轴',(.054,.021,.017),.571)
    cord = finish('书画窗·挂绳',(.064,.041,.036),.78)
    pin = finish('书画窗·图钉',(.691,.533,.252),.371,.215)
    colours = [finish('书画窗·针头'+str(j),shade,.517) for j,shade in
               enumerate(((.284,.033,.019),(.019,.102,.084),(.044,.057,.186),(.37,.253,.046)))]
    for i,extent in enumerate((GRID,TAN,LONG,NOTELET)):
        sheet(g,extent,art,.00106,.00228 if i%2 else .003)
        l,r,b,t = extent
        for j,(x,z) in enumerate(((l+.012,t-.009),(r-.012,t-.009),
                                  (l+.011,b+.009),(r-.011,b+.009))):
            ball(g,PANEL-.0041,MID-x,z,.0039,.0056,.0056,colours[(i+j)%4],9,5)
    sheet(g,STRIP,art,.00083,.000146)
    for i,(l,r,b,t,inside,material) in enumerate(((-.688,-.239,1.848,3.092,INK_WASH,jade),
                                                 (.069,.563,1.919,3.085,HILLS,silk))):
        sheet(g,(l,r,b,t),material,.007,.0022)
        start = len(g.verts)
        sheet(g,inside,art,.0106,.00177)
        if inside==HILLS:
            blue = range(start,len(g.verts))
        for h in (inside[2]-.002,inside[3]+.002):
            panel(g,PANEL-.0118,PANEL-.0095,inside[0],inside[1],h-.0016,h+.0016,cord)
        for z,a in ((t,.0061),(b,.0138)):
            x = PANEL-(.007 if z==t else .014)
            g.rod((x,MID-r,z),(x,MID-l,z),a,material,20)
            for u,s in ((l,-1.),(r,1.)):
                dz = .039 if not i and z==b else .006
                g.rod((x,MID-u,z),(x,MID-u-s*dz,z),a*1.142,wood if not i else silk,16)
        mid = (l+r)*.5
        prev = None
        for k in range(9):
            w = k/8-.5
            q = (PANEL-.0112,MID-mid+.178*w,t+.006+.019*(1.-4.*w*w))
            if prev:
                g.rod(prev,q,.0038,cord,6)
            prev = q
        g.rod((PANEL,MID-mid,t+.025),(PANEL-.017,MID-mid,t+.025),.0051,pin,12)
    ob = put(st,PAPER,g)
    me = ob.data
    uv = me.uv_layers.new(name=TEXTILE)
    mapped = [((MID-p[1]+2.-(SHIFT if k in blue else 0.))/4.,(p[2]-1.7)/1.75)
              for k,p in enumerate(g.verts)]
    uv.data.foreach_set('uv',[v for loop in me.loops for v in mapped[loop.vertex_index]])




# The texture is made entirely from ellipses, tapered lines, washes and
# broken ridgelines. Do not place photos or a facsimile of a student piece here.
class Paper:
    def __init__(self,atlas,rect,shade,random):
        a,b,c,e = rect
        x0,x1 = round((a+2.)*512)-2,round((b+2.)*512)+2
        z0,z1 = round((c-1.7)*512)-2,round((e-1.7)*512)+2
        self.image = atlas[z0:z1,x0:x1][::-1]
        self.image[:] = shade
        self.rng = random
        self.h,self.w = self.image.shape[:2]
        self.y,self.x = np.mgrid[:self.h,:self.w].astype('f')+.5

    def dash(self,a,b,r,t,shade,opacity=.9):
        x,y = a
        dx,dy = b[0]-x,b[1]-y
        margin = max(r,t)+1.
        i = max(0,int(min(x,b[0])-margin))
        j = max(0,int(min(y,b[1])-margin))
        I = min(self.w,int(max(x,b[0])+margin+1))
        J = min(self.h,int(max(y,b[1])+margin+1))
        if i>=I or j>=J:
            return
        u,v = self.x[j:J,i:I]-x,self.y[j:J,i:I]-y
        s = np.clip((dx*u+dy*v)/max(.0001,dx*dx+dy*dy),0.,1.)
        delta = np.hypot(u-dx*s,v-dy*s)
        mask = np.clip(r+(t-r)*s+.5-delta,0.,1.)[:,:,None]*opacity
        patch = self.image[j:J,i:I]
        patch += mask*(np.asarray(shade,dtype='f')-patch)

    def seal(self,x,y,size):
        r = (.381,.042,.028)
        self.dash((x,y),(x,y+size),.73,.57,r)
        self.dash((x+size,y),(x+size,y+size),.73,.71,r)
        self.dash((x,y),(x+size,y),.712,.64,r)
        self.dash((x,y+size),(x+size,y+size),.731,.594,r)
        for k in (.23,.5,.73):
            self.dash((x+size*k,y+.24*size),(x+size*k,y+.73*size),.64,.52,r,.84)

    def practice(self,cols,rows,guide=False,margin=.052,spacing=.16):
        rand = self.rng.uniform
        left = self.w*margin
        top = self.h*margin
        w,h = (self.w-left*2)/cols,(self.h-top*2)/rows
        line = (.273,.192,.138)
        if guide:
            for k in range(cols+1):
                u = left+w*k
                self.dash((u,top),(u,self.h-top),.39,.42,line,.38)
            for k in range(rows+1):
                v = top+h*k
                self.dash((left,v),(self.w-left,v),.35,.35,line,.381)
        for i in range(cols):
            drift = rand(-.158,.158)
            for k in range(rows):
                if k==rows-1 and i==0 and cols>2:
                    self.seal(left+w*.3,top+h*(k+.25),min(w,h)*.349)
                    continue
                u = left+w*(i+.5+rand(-.063,.062))
                v = top+h*(k+.514+rand(-.028,.028)+drift)
                side = min(w,h)*rand(.764,.989)
                weight = max(.979,side*rand(.049,.071))
                q = rand(.009,.042)
                colour = (q,q*.865,q*.761)
                def move(a,b):
                    return u+side*a,v+side*b
                # Vary pressure along a quadratic stroke. Narrow returns,
                # dry dots and broken sweeps suggest brush exercises.
                def stroke(x0,y0,cx,cy,x1,y1,thick=1.):
                    a = move(x0,y0)
                    radius = weight*rand(.156,.526)*thick
                    for n in range(1,7):
                        t = n/6.
                        s = 1.-t
                        b = move(x0*s*s+2*s*t*cx+x1*t*t,y0*s*s+2*s*t*cy+y1*t*t)
                        pressure = weight*thick*(.127+.785*sin(t*tau*.5))*rand(.781,1.19)
                        self.dash(a,b,radius,pressure,colour,rand(.779,.991))
                        a,radius = b,pressure
                    return a
                qty = self.rng.randrange(4) if guide else self.rng.randrange(3)
                for j in range(qty):
                    y = -.274+.445*j/qty+rand(-.057,.052)
                    end = rand(-.018,.435)
                    stroke(rand(-.413,-.071),y,end-.133,y-.021,end,y+rand(-.14,.046))
                x = rand(-.183,.161)
                lean = rand(-.196,.07)
                modes = self.rng.sample(range(6),self.rng.choice((2,2,3)))
                for n in modes:
                    if n==0:
                        p = stroke(x,-.443,x+.136,.468,x+lean,.421,1.177)
                        self.dash(p,move(x-.204,.309),weight*.637,.166,colour)
                    elif n==1:
                        p = stroke(-.201,-.356,.485,-.401,x-.294,.215)
                        p = stroke(x-.294,.215,.26,-.131,.106,.434,1.114)
                    elif n==2:
                        p = stroke(x+.184,-.313,.064,.255,-.412,.379,1.131)
                    elif n==3:
                        p = stroke(-.349,-.23,-.326,.45,x+.062,.26)
                        stroke(-.038,-.148,.15,-.12,.244,-.003)
                    elif n==4:
                        p = stroke(.062,-.217,-.418,.357,.407,.339,1.142)
                    else:
                        p = stroke(x-.129,-.122,.084,.249,.424,.232,1.337)
                ex,ey = p
                for _ in range(self.rng.randrange(1,5)):
                    dx,dy = move(rand(-.352,.337),rand(-.402,.259))
                    self.dash((dx,dy),(dx+rand(-.112,.149)*side,dy+.107*side),
                              .126,weight*rand(.686,1.14),colour,.947)
                if k+1<rows and rand(0.,1.)<spacing and not guide:
                    self.dash((ex,ey),(u+rand(-.15,.15)*side,v+.72*h),.821,.29,colour,.827)

    def branch(self,x,y,size,a,depth,shade):
        rand = self.rng.uniform
        f = (x+size*cos(a),y+size*sin(a))
        self.dash((x,y),f,size*.083,size*.033,shade,.869)
        if depth:
            for sign in (-1.,1.):
                self.branch(*f,size*rand(.53,.851),a+sign*rand(.203,.827),depth-1,shade)
        else:
            for _ in range(8):
                px,py = f[0]+rand(-5.,5.),f[1]+rand(-3.,3.)
                self.dash((px,py),(px+rand(-4.,4.),py+rand(-2.,2.)),
                          rand(.368,1.34),.29,shade,rand(.39,.888))

    def hills(self,blue):
        # Broken ridges, pale paper between hills and brush trees.
        rand = self.rng.uniform
        u,v = self.x/self.w,self.y/self.h
        water = (.209,.443,.416) if blue else (.307,.494,.406)
        self.image += (np.asarray(water)-self.image)*np.clip((v-.713)*1.923,0.,.39)[:,:,None]
        tones = ((.356,.296,.388),(.058,.214,.466),(.034,.228,.214),(.013,.068,.098))
        if not blue:
            tones = ((.485,.289,.216),(.302,.344,.234),(.106,.311,.278),(.047,.173,.145))
        for k,tone in enumerate(tones):
            p = rand(.086,.933)
            elev = (.31 if blue else .481)+k*(.128 if blue else .086)
            frequency = (3.33+k*.29)*tau
            line = elev-.139*np.sin(u*5.15+p*8.64)-.037*np.sin(u*frequency)
            line += .014*np.sin(u*68.5+p*14)+.007*np.cos(u*154.6+p*6.6)
            line += .0036*np.sin(u*356.1)
            rise = v-line
            wet = np.clip(2.82-v*3.27,0.,1.) if k<3 else np.clip((.931-v)*15.,0.,1.)
            wash = np.clip(rise*127.,0.,1.)*np.exp(-np.maximum(rise,0.)*3.32)*wet
            vein = np.sin((u+rise*.394)*211.+np.sin(v*37.34)*.757)
            brush = (.931+.134*vein+.139*np.cos(u*109.+v*112.))*wash
            self.image += (np.asarray(tone)-self.image)*brush[:,:,None]
            for j in range(163):
                x = self.rng.randrange(self.w)
                y = line[0,x]*self.h+rand(.0,12.)
                self.dash((x,y),(x+rand(-9.,3.),y+rand(1.,47.)),rand(.35,1.2),.17,tone,rand(.487,.911))
            for x in range(2,self.w-2):
                self.dash((x-1,line[0,x-1]*self.h),(x,line[0,x]*self.h),.65,.495,tone,.714)
        for _ in range(29):
            x,y = self.w*rand(.02,.93),self.h*rand(.788,.962)
            self.dash((x,y),(x+rand(4.,26.),y+rand(-.522,.737)),.49,.172,water,.74)
        shade = (.009,.022,.018) if blue else (.032,.014,.011)
        if blue:
            # Short, wet strokes join the bases of the three trees.
            for _ in range(271):
                q = rand(.0,1.)
                x = self.w*(.439+.535*q)
                y = self.h*(.959-.201*q+.016*sin(17.*q))+rand(-4.,5.)
                tone = self.rng.choice((tones[2],tones[3],shade,(.207,.113,.057)))
                self.dash((x,y),(x+rand(1.,14.),y+rand(-2.,4.)),
                          rand(.776,3.167),.377,tone,rand(.31,.884))
                self.dash((x,y),(x-rand(-2.,5.),y+rand(3.,19.)),1.33,.31,tone,.566)
            for px,py,size in ((.69,.861,.128),(.824,.801,.077),(.592,.895,.084)):
                self.branch(px*self.w,py*self.h,self.h*size,-1.848,5,shade)
            for _ in range(41):
                x = rand(.51,.857)*self.w
                y = (.877+.076*sin(28.*x/self.w))*self.h+rand(-6.,14.)
                self.dash((x-4.,y+1.),(x+rand(1.,12.),y),rand(.287,1.673),.26,shade,.727)
        else:
            self.branch(1.079*self.w,self.h*.831,self.h*.196,-2.278,6,shade)
            for _ in range(51):
                x,y = self.w*rand(.135,.684),self.h*rand(.247,.477)
                self.dash((x,y),(x+rand(-3.,4.),y+rand(-2.,1.)),
                          rand(.6,1.972),.42,(.373,.065,.028),rand(.47,.84))
        self.seal(.878*self.w,self.h*.197,6.41)


def ink_material():
    rng = Random(17561)
    data = np.full((896,2048,4),1.,dtype='f')
    atlas = data[:,:,:3]
    Paper(atlas,STRIP,(.689,.673,.631),rng).practice(1,6,spacing=.517)
    Paper(atlas,GRID,(.638,.556,.414),rng).practice(4,6,True)
    banner = Paper(atlas,TAN,(.612,.411,.223),rng)
    banner.practice(3,17)
    for i in range(13):
        banner.dash((12,8+i*.953),(banner.w-12,8+i*.953),
                    .54,.61,(.238,.169,.117) if i%2 else (.149,.216,.246))
    Paper(atlas,LONG,(.738,.701,.631),rng).practice(17,8,spacing=.327)
    Paper(atlas,NOTELET,(.681,.58,.435),rng).practice(11,7,True)
    for rect,blue in ((INK_WASH,False),(BLUE_UV,True)):
        Paper(atlas,rect,(.788,.692,.565),Random(9052+blue)).hills(blue)
    fibres = np.random.default_rng(7362).standard_normal(atlas.shape[:2],dtype='f')
    atlas += .009*fibres[:,:,None]
    require(ATLAS not in d.images,'Case texture collision')
    image = d.images.new(ATLAS,width=data.shape[1],height=data.shape[0],alpha=False,float_buffer=False)
    image.colorspace_settings.name = 'Non-Color'
    image.pixels.foreach_set(np.clip(data,0.,1.).ravel())
    image.update()
    image.pack()
    f = Finish('书画窗·宣纸绘色',(.623,.549,.438),.831)
    texture = f.node('TexImage')
    texture.image = image
    texture.interpolation = 'Linear'
    source = f.node('UVMap')
    source.uv_map = TEXTILE
    f.t.links.new(source.outputs[0],texture.inputs[0])
    f.set('Base Color',texture.outputs[0])
    f.relief(f.noise(659.,2.),.000224,.468)
    return f.ready()



def install(st):
    body(st)
    lights(st)
    pipe(st)
    cabinet(st)
    letters(st)
    contents(st)


def verify():
    bpy.context.view_layer.update()
    sc,old = scene('31'),scene('01')
    keys = (SHELL,LIGHTS,DRAIN,CASE,GLASS,HARDWARE,PAPER,GILT,INK)
    objects = {key:sc.objects[TAG+key] for key in keys}
    require(not any(o.name in old.objects for o in objects.values()),'Shared art case')
    image = d.images[ATLAS]
    require(tuple(image.size)==(2048,896) and image.packed_file and
            objects[PAPER].data.uv_layers.get(TEXTILE),'Unpacked paper ink')
    require(len(objects[GLASS].data.vertices)==16 and
            len(objects[GILT].data.vertices)==4122 and len(objects[INK].data.vertices)==1600,
            'Missing case detail')
    vols = {k:tree([ob],Matrix.Identity(4)) for k,ob in objects.items()}

    def probe(key,point,vector,level,index=0):
        q = vols[key].ray_cast(point,vector,4.)[0]
        require(q and abs(q[index]-level)<.00082,'Art case hit '+str((key,point,q)))
    for s in (-1,1):
        # Leave room for the gallery post's wider stone base and lip.
        rim = MID+s*(PIER-.008)
        for dz in (.065,.151):
            hit = vols[SHELL].ray_cast((-80.42,rim,FLOOR+dz),(1.,0.,0.),.82)[0]
            require(hit is None,'Stone base intersects gallery post')
        for dz in (.159,.227):
            probe(SHELL,(-80.42,rim,FLOOR+dz),(1.,0.,0.),-80.074)
        y = MID+s*1.019
        start = (-80.604,y,SOFFIT-.21)
        up = (0.,0.,1.)
        probe(SHELL,start,up,SOFFIT+.074,2)
        probe(LIGHTS,start,up,SOFFIT-.019,2)
        probe(SHELL,(-80.452,y,SOFFIT-.21),up,SOFFIT,2)
        for u in (.25,1.656):
            probe(HARDWARE,(-81.2,MID+s*u,SILL+.081),(1.,0.,0.),-80.256)
    probe(DRAIN,(-81.2,152.176,1.862),(1.,0.,0.),-80.631)
    for u in (-1.63,-.96,-.318,.339,.986,1.617):
        probe(SHELL,(-81.4,MID-u,1.359),(1.,0.,0.),-79.998)
    for rect in (GRID,TAN,INK_WASH,HILLS,LONG,NOTELET):
        a,b,c,e = rect
        start = (-81.2,MID-(a+b)*.5,(c+e)*.5)
        probe(GLASS,start,(1.,0.,0.),-80.236)
        q = vols[PAPER].ray_cast(start,(1.,0.,0.),2.)[0]
        require(q and -80.16<q.x<PANEL,'Missing exhibit '+str(rect))
    for key in (GILT,INK,GLASS,PAPER):
        for other in ((GLASS,PAPER,INK) if key==GILT else (GLASS,) if key!=GLASS else ()):
            require(not vols[key].overlap(vols[other]),'Case interference '+key+other)
    # Sample a broad part on the actual letter face, not its bounding box.
    code = [(-1.37,-1.014,-.532,-.18,.3,.639),(4.66,4.421,4.111,3.871)]
    marks = [(u,z,.106,.106) for u in code[0] for z in code[1]]
    marks += [(1.105,z,.135,.083) for z in (4.539,4.368,4.207,4.009,3.858)]
    marks += [(1.343,z,.121,.087) for z in (4.656,4.486,4.309,4.153)]
    title = [(.933+u/1170.,3.051,w/1170.,.095) for u,w in
             ((75.,55.),(236.,75.),(397.,59.),(556.,55.),(725.,71.),(956.,98.))]
    for key,samples,surface in ((GILT,marks,FACE-.019),(INK,title,PANEL-.00092)):
        ob = objects[key]
        front = [(p.area,ob.matrix_world@p.center) for p in ob.data.polygons if p.normal.x<-.999]
        for u,z,w,h in samples:
            pts = [(a,q) for a,q in front if abs(q.y-MID+u)<w and abs(q.z-z)<h]
            require(pts and sum(a for a,q in pts)>.00074,'Missing art case lettering')
            q = max(pts,key=lambda pair:pair[0])[1]
            probe(key,(surface-.16,q.y,q.z),(1.,0.,0.),surface)
    for ob in objects.values():
        for p in ob.bound_box:
            point = ob.matrix_world@Vector(p)
            require(-80.96<point.x< -79.749 and 148.023<point.y<152.263 and
                    .847<point.z<4.825,'Case extends past its bay '+ob.name)
    return dict(raised=len(marks),club=5,seal=1,locks=4,glass=2,
                lamps=2,granite=6,rolls=2,ink=(2048,896))


GOLD = (
    (612,278,668,292,790,292,790,188,859,189,865,292,920,292,929,287,
     881,224,900,189,995,252,978,293,1027,332,1012,359,869,360,883,474,
     905,397,999,425,960,548,922,605,960,656,976,590,1031,628,1032,704,
     1051,728,1012,784,968,791,869,732,854,703,812,756,772,787,710,749,
     784,676,820,620,792,484,790,360,680,360,678,422,712,420,736,397,
     787,425,780,620,763,664,716,699,661,652,665,620,712,612,716,484,
     675,484,664,596,624,728,604,776,564,791,521,756,566,670,527,731,
     496,728,449,673,472,644,472,448,428,435,421,365,480,364,500,345,
     582,384,560,424,556,592,597,548),
    (500,1256,443,1314,421,1271,476,1132,536,961,628,980,643,1004,632,1032,
     755,1032,733,949,764,937,843,992,840,1032,884,1032,936,1005,1035,1084,
     1019,1104,625,1104,615,1071,604,1096,591,1551,501,1551),
    (672,2320,665,2306,584,2428,489,2515,429,2480,496,2380,588,2192,601,2143,
     477,2143,450,2077,618,2073,646,1969,760,1985,775,2005,755,2071,896,2068,
     936,2041,1043,2112,1027,2140,732,2142,711,2195,824,2188,860,2165,986,2247,
     936,2280,864,2393,1046,2456,988,2547,872,2500,804,2455,764,2492,599,2559,
     550,2515,688,2444,735,2393),
    (781,2334,828,2264,709,2261),
    (502,2885,680,2884,680,2856,497,2855,477,2809,609,2807,581,2745,604,2729,
     726,2784,719,2806,768,2806,792,2760,844,2733,910,2760,865,2805,924,2804,
     964,2773,1023,2828,1004,2855,772,2856,772,2884,888,2884,933,2861,995,2920,
     976,2943,957,2944,1023,2997,1003,3020,905,3020,869,3064,932,3064,976,3037,
     1051,3101,1035,3124,456,3123,438,3065,562,3064,536,3020,496,3019,470,2965,
     680,2964,680,2944,521,2943),
    (772,2964,904,2964,944,2944,772,2944),
    (772,3064,791,3064,810,3020,772,3020),
    (680,3020,624,3020,654,3064,680,3064),
    (576,327,551,343,457,232,465,193,555,220,603,264),
    (529,3130,608,3148,868,3148,901,3125,971,3180,956,3208,955,3339,861,3339,
     860,3320,636,3320,631,3340,537,3339),
    (636,3212,636,3264,860,3264,860,3212),
    (872,1528,748,1528,743,1552,648,1551,637,1285,708,1304,904,1304,930,1288,
     657,1287,641,1217,888,1216,928,1197,995,1264,979,1288,939,1288,995,1356,
     984,1388,983,1551,893,1552),
    (728,1460,876,1460,876,1376,728,1376),
    (995,1172,975,1196,657,1196,637,1126,888,1124,936,1105),
    (1965,1985,2056,1993,2067,2020,2035,2096,2096,2096,2124,2073,2195,2125,2180,2167,
     2152,2168,2124,2300,2089,2388,2100,2404,2206,2505,2136,2579,2029,2480,2012,2504,
     1901,2575,1862,2549,1855,2564,1807,2583,1729,2512,1752,2485,1808,2496,1816,2240,
     1696,2240,1680,2261,1720,2264,1740,2249,1795,2296,1780,2336,1779,2475,1717,2472,
     1716,2448,1684,2448,1683,2503,1621,2503,1618,2340,1607,2351,1565,2315,1663,2143,
     1652,2143,1651,2115,1581,2115,1577,2057,1650,2054,1649,1985,1727,1989,1723,2052,
     1782,2050,1781,1989,1858,1988,1858,2048,1900,2025,1935,2086),
    (2059,2168,2003,2168,1995,2182,2008,2193,2032,2279,2040,2260),
    (1930,2296,1915,2318,1890,2296,1884,2489,1924,2452,1967,2400),
    (1924,2124,1933,2089,1904,2112,1857,2112,1855,2139,1785,2139,1783,2113,1718,2114,
     1715,2136,1669,2142,1746,2172,1742,2180,1808,2180,1833,2149,1895,2197),
    (1684,2324,1684,2412,1720,2412,1720,2324),
    (1664,640,1740,544,1641,544,1634,491,1569,468,1620,350,1664,372,1691,372,
     1666,303,1660,303,1615,253,1844,236,2060,205,2122,275,2034,283,2078,305,
     2023,372,2060,372,2108,349,2191,428,2124,483,2114,482,2139,520,2124,543,
     2020,544,2094,624,2036,656,1989,693,2158,728,2124,811,1988,788,1896,757,
     1824,792,1696,819,1647,780,1796,720,1817,710,1772,680,1754,656,1680,728,
     1615,771,1565,727),
    (2061,469,2057,466,2060,424,1867,424,1850,474,2056,472),
    (2009,544,1826,544,1816,564,1972,564),
    (1892,291,1919,363,1904,372,1938,372,1990,286),
    (1848,652,1891,667,1944,620,1813,623),
    (1819,295,1737,300,1779,363,1760,372,1847,372),
    (1644,424,1638,476,1767,475,1787,424),
    (2011,2792,2001,3242,2080,3240,2109,3213,2203,3285,2179,3320,1600,3311,1582,3248,
     1761,3245,1765,2773,1863,2781,1857,3244,1897,3243,1901,2773,1984,2772),
    (2032,992,2065,965,2175,1032,2160,1068,2159,1575,2061,1576,2040,1544,1716,1544,
     1715,1575,1609,1575,1609,981,1696,992),
    (2052,1060,1696,1060,1696,1464,2052,1464),
    (1747,3012,1747,3084,1692,3142,1609,2912,1633,2901),
    (1726,1436,1714,1372,1820,1372,1820,1276,1737,1275,1721,1218,1820,1216,1820,1164,
     1733,1163,1717,1097,1980,1096,2012,1070,2047,1141,2027,1164,1904,1164,1904,1216,
     1944,1216,1980,1189,2047,1249,2023,1276,1904,1276,1904,1372,1980,1372,2016,1353,
     2051,1413,2023,1436),
    (1925,1297,1961,1277,2015,1324,1979,1371,1952,1367),
    (2009,3127,2058,2885,2187,2925,2067,3163),
    (3093,2137,3113,2113,3200,2136,3255,2180,3261,2173,3314,2196,3305,2224,3413,2224,
     3414,2144,3321,2143,3297,2069,3415,2068,3417,1965,3500,1965,3523,1988,3521,2068,
     3540,2068,3576,2041,3667,2113,3651,2144,3519,2144,3517,2224,3588,2224,3621,2193,
     3703,2268,3687,2300,3480,2300,3502,2309,3392,2444,3512,2436,3493,2372,3525,2329,
     3679,2487,3664,2519,3608,2563,3564,2508,3316,2539,3288,2520,3277,2457,3336,2424,
     3397,2300,3301,2299,3290,2262,3260,2340,3244,2436,3240,2551,3141,2544,3152,2456,
     3089,2396,3096,2337,3144,2332,3192,2288,3230,2223,3208,2251,3176,2239),
    (3094,1441,3184,1440,3185,1141,3267,1140,3292,1169,3288,1440,3360,1440,3360,1080,
     3157,1079,3133,1001,3552,1000,3584,965,3671,1047,3655,1080,3468,1080,3468,1196,
     3536,1196,3565,1165,3643,1244,3627,1276,3468,1276,3468,1440,3568,1440,3609,1401,
     3699,1480,3680,1515,3116,1515),
    (3192,352,3253,213,3344,244,3359,280,3280,416,3155,551,3097,503),
    (3152,3220,3128,3164,3101,3151,3104,3101,3160,3096,3192,3056,3208,3029,3168,3003,
     3109,2905,3128,2881,3235,2928,3252,2950,3261,2938,3303,2969,3252,3116,3251,3296,
     3220,3319,3141,3307),
    (3564,608,3631,689,3619,732,3569,779,3516,716,3177,751,3145,645,3204,628,
     3284,512,3333,405,3423,444,3424,480,3316,619,3276,644,3480,632,3425,561,
     3456,541),
    (3252,2111,3212,2103,3153,2000,3168,1969,3252,2008,3295,2044),
    (3236,2871,3172,2799,3169,2753,3192,2741,3292,2784,3307,2824,3279,2883),
    (3545,2852,3573,2829,3711,2940,3668,3014,3608,2972,3324,2999,3301,2940,3356,2900,
     3432,2729,3527,2760,3539,2780,3452,2904,3576,2896),
    (3424,3032,3556,3032,3600,3005,3683,3068,3660,3108,3659,3315,3573,3315,3560,3288,
     3420,3288,3419,3315,3333,3315,3329,3013),
    (3424,3216,3560,3216,3560,3108,3424,3108),
    (3401,201,3444,189,3524,316,3620,400,3699,456,3616,551,3524,468,3444,324),
    (4265,3092,4243,3024,4480,3024,4480,2992,4320,2991,4302,2933,4427,2932,4408,2923,
     4377,2849,4384,2844,4364,2844,4280,2947,4241,2912,4333,2733,4422,2756,4400,2792,
     4484,2792,4512,2769,4547,2798,4589,2733,4675,2752,4679,2776,4666,2792,4732,2792,
     4764,2765,4827,2820,4815,2851,4726,2852,4755,2896,4731,2921,4779,2972,4764,2991,
     4577,2992,4577,3024,4740,3024,4772,2997,4843,3060,4827,3092,4700,3092,4700,3128,
     4732,3128,4760,3105,4827,3161,4803,3188,4700,3188,4699,3268,4672,3308,4617,3327,
     4517,3267,4537,3229,4608,3240,4609,3188,4438,3188,4503,3232,4463,3287,4428,3271,
     4352,3188,4288,3187,4273,3130,4610,3128,4612,3092),
    (4579,2932,4680,2932,4653,2852,4610,2852,4567,2891,4579,2904),
    (4481,2885,4493,2884,4518,2844,4439,2844,4471,2888,4439,2932,4480,2932),
    (4584,2346,4582,2564,4481,2559,4480,2345,4276,2343,4246,2268,4480,2266,4480,2072,
     4321,2071,4302,2000,4664,1996,4704,1965,4787,2036,4771,2072,4584,2072,4584,2265,
     4720,2264,4756,2237,4839,2312,4823,2348),
    (4664,1520,4396,1520,4391,1552,4293,1551,4293,1069,4356,1068,4416,1092,4482,1092,
     4484,957,4559,953,4580,981,4579,1092,4656,1092,4708,1069,4795,1128,4772,1168,
     4771,1555,4685,1556),
    (4578,1260,4680,1260,4680,1160,4578,1160),
    (4576,1436,4680,1436,4680,1332,4577,1332),
    (4481,1160,4384,1160,4384,1260,4480,1260),
    (4479,1332,4384,1332,4384,1436,4477,1436),
    (4669,792,4648,760,4404,760,4399,792,4301,791,4297,261,4421,268,4453,181,
     4544,201,4551,240,4529,268,4636,268,4676,245,4783,304,4756,348,4755,791),
    (4396,540,4656,540,4656,468,4396,468),
    (4396,336,4396,404,4656,404,4656,336),
    (4396,680,4656,680,4656,604,4396,604),
    (4380,2239,4317,2131,4337,2105,4380,2112,4451,2187,4408,2251),
    (4609,2223,4678,2077,4759,2129,4656,2247),
    (5729,2432,5800,2308,5837,2212,5772,2211,5753,2149,5876,2146,5876,2089,5781,2099,
     5770,2040,6016,1973,6055,2063,5972,2077,5972,2145,6000,2144,6032,2113,6068,2163,
     6069,2045,6132,2048,6160,2064,6216,2064,6260,2041,6327,2092,6312,2120,6311,2499,
     6237,2499,6220,2452,6148,2452,6143,2503,6069,2503,6068,2330,6031,2383,6004,2363,
     5972,2302,5971,2575,5877,2568,5876,2307,5856,2352,5776,2467),
    (6228,2368,6228,2144,6148,2144,6148,2368),
    (6068,2193,6051,2212,5972,2212,5972,2215,6039,2260,6068,2316),
    (6015,3053,6056,2989,6142,3016,6117,3056,6192,3056,6232,3033,6307,3092,6284,3120,
     6283,3339,6197,3340,6184,3316,6048,3316,6047,3339,5961,3339,5960,3200,5833,3323,
     5797,3272,5804,3012,5749,3011,5737,2929,5808,2932,5844,2905,5907,2964,5884,3004,
     5884,3176,5943,3141,5960,3185,5960,3042),
    (6196,3256,6196,3212,6044,3212,6044,3256),
    (6196,3160,6196,3116,6044,3116,6044,3160),
    (5742,740,5892,672,5961,620,5908,528,5875,392,5777,391,5757,305,5996,304,
     5961,205,5996,181,6084,228,6095,287,6083,304,6208,304,6244,273,6323,340,
     6303,391,6219,392,6176,508,6119,610,6180,644,6330,684,6264,803,6136,748,
     6052,696,6036,682,5908,760,5784,799),
    (6032,532,6060,488,6102,392,5943,392,6000,496),
    (5976,1567,5933,1527,5983,1436,5913,1436,5904,1412,5840,1412,5839,1451,5765,1451,
     5765,989,5824,988,5860,1004,5904,1004,5936,977,6007,1036,5984,1072,5984,1432,
     6020,1320,6032,973,6099,976,6124,992,6208,988,6237,965,6315,1017,6296,1056,
     6296,1492,6276,1531,6220,1559,6137,1496,6164,1461,6212,1460,6212,1348,6112,1348,
     6071,1456),
    (6120,1052,6116,1132,6212,1132,6212,1052),
    (6116,1196,6112,1272,6212,1272,6212,1196),
    (5840,1224,5840,1328,5904,1328,5904,1224),
    (5840,1060,5840,1152,5904,1152,5904,1060),
    (5793,2777,5825,2753,5903,2816,5868,2903,5836,2887),
    (6115,2962,5953,3031,5925,2996,5941,2749,6015,2749,6016,2824,6056,2824,6088,2793,
     6122,2836,6125,2745,6199,2741,6202,2828,6276,2773,6326,2834,6203,2889,6204,2920,
     6256,2920,6288,2877,6327,2900,6316,2956,6295,2996,6252,3016,6168,3016,6121,2988,
     6122,2868,6111,2888,6016,2888,6016,2952,6087,2921),
    (6932,1481,7000,1480,7016,1344,6964,1344,6947,1375,6873,1335,6896,1137,7008,1136,
     7012,1092,6909,1091,6881,1026,7004,1024,7036,997,7115,1048,7096,1080,7088,1239,
     7017,1240,7012,1208,6972,1208,6968,1272,7020,1272,7045,1245,7107,1301,7088,1484,
     7056,1552,6980,1583,6905,1508),
    (7304,321,7348,368,7368,316,6972,316,6947,411,6877,403,6912,245,6956,264,
     7121,264,7110,204,7144,205,7222,244,7215,264,7356,264,7385,237,7471,301,
     7395,407,7342,388,7339,392,6997,391,6986,340,7272,340),
    (7124,3246,7124,3124,6960,3123,6942,3048,7124,3048,7124,2952,6929,2952,6917,2881,
     7144,2878,7093,2788,7124,2757,7207,2796,7208,2878,7336,2876,7376,2845,7435,2908,
     7416,2951,7224,2952,7224,3048,7312,3048,7344,3021,7399,3081,7371,3124,7224,3124,
     7224,3245,7340,3244,7388,3213,7471,3276,7452,3315,6908,3315,6894,3248),
    (7165,2404,7158,2356,7024,2356,7024,2424,7127,2389,7151,2451,6956,2587,6909,2512,
     6928,2472,6925,2005,7012,2012,7288,2012,7328,1993,7395,2044,7380,2076,7379,2239,
     7297,2240,7292,2212,7235,2212,7244,2280,7320,2280,7360,2257,7439,2320,7419,2356,
     7259,2356,7292,2424,7356,2480,7388,2409,7432,2421,7440,2468,7467,2493,7424,2563,
     7384,2584,7308,2572,7229,2520),
    (7296,2084,7016,2084,7016,2152,7296,2152),
    (7024,2280,7148,2280,7139,2212,7024,2212),
    (7027,831,6940,830,6941,557,7008,572,7280,572,7316,556,7269,555,7268,536,
     7064,536,7062,552,6981,551,6981,401,7036,412,7268,412,7296,393,7355,435,
     7344,464,7343,555,7331,556,7399,596,7388,624,7387,831,7309,831,7304,812,
     7028,812),
    (7308,704,7208,704,7208,744,7308,744),
    (7308,624,7208,624,7208,656,7308,656),
    (7064,492,7268,492,7268,464,7064,464),
    (7128,704,7028,704,7028,744,7128,744),
    (7128,624,7028,624,7028,656,7128,656),
    (7192,1400,7190,1424,7117,1423,7116,1226,7184,1232,7228,1232,7228,1176,7208,1176,
     7203,1200,7121,1199,7120,1002,7192,1016,7316,1016,7352,993,7427,1044,7408,1076,
     7408,1202,7337,1203,7328,1176,7308,1176,7308,1232,7328,1232,7368,1213,7435,1256,
     7416,1288,7415,1431,7395,1432,7471,1528,7412,1583,7384,1572,7365,1514,7132,1575,
     7093,1473,7228,1463,7228,1400),
    (7308,1288,7308,1344,7352,1344,7352,1288),
    (7350,1421,7344,1400,7308,1400,7308,1458,7345,1455,7337,1429),
    (7332,1124,7332,1076,7204,1076,7204,1124),
    (7192,1344,7228,1344,7228,1288,7192,1288),
    (8406,2421,8417,2414,8432,2413,8476,2438,8500,2420,8548,2411,8584,2392,8599,2380,
     8617,2352,8643,2280,8657,2262,8668,2257,8682,2268,8690,2308,8703,2332,8735,2360,
     8745,2376,8735,2402,8692,2411,8678,2428,8712,2461,8730,2508,8738,2692,8756,2713,
     8835,2746,8845,2765,8843,2780,8832,2793,8816,2799,8672,2796,8588,2808,8508,2827,
     8488,2826,8448,2794,8416,2782,8403,2768,8375,2705,8387,2672,8387,2660,8380,2654,
     8352,2667,8340,2663,8325,2628,8326,2588,8355,2548,8379,2500,8391,2461,8402,2444),
    (8698,2548,8688,2539,8676,2538,8632,2557,8623,2568,8625,2579,8648,2584,8692,2570,
     8699,2560),
    (8691,2617,8680,2612,8660,2615,8630,2636,8627,2648,8633,2654,8672,2656,8691,2644,
     8696,2628),
    (8684,2469,8672,2464,8660,2467,8638,2496,8639,2507,8645,2511,8676,2507,8692,2492,
     8692,2480),
    (8661,2356,8672,2363,8682,2356,8683,2344,8675,2329,8665,2329),
    (8671,2728,8664,2716,8652,2710,8636,2710,8609,2725,8609,2739,8636,2748,8667,2739),
    (8460,2736,8469,2743,8484,2739,8516,2719,8537,2715,8527,2692,8530,2664,8547,2620,
     8574,2512,8605,2464,8596,2450,8576,2450,8536,2470,8488,2456,8481,2458,8474,2468,
     8466,2508,8440,2588,8447,2624,8452,2700),
    (8528,2756,8526,2770,8540,2772,8555,2763,8557,2753,8544,2747),
    (8443,2976,8457,2953,8472,2945,8528,2933,8564,2933,8583,2941,8598,2967,8608,2971,
     8648,2942,8704,2925,8752,2889,8784,2874,8820,2873,8838,2881,8850,2900,8855,2940,
     8839,3056,8819,3128,8803,3155,8780,3161,8776,3168,8804,3191,8848,3181,8876,3160,
     8918,3108,8934,3081,8949,3076,8959,3108,8954,3148,8939,3192,8915,3224,8876,3251,
     8816,3267,8792,3263,8760,3248,8700,3201,8684,3204,8640,3232,8624,3235,8614,3232,
     8596,3204,8593,3184,8596,3164,8634,3111,8664,3119,8679,3104,8672,3091,8647,3083,
     8642,3056,8632,3051,8618,3068,8618,3094,8592,3119,8564,3136,8520,3146,8509,3152,
     8466,3224,8452,3238,8420,3251,8408,3249,8392,3236,8381,3216,8384,3185,8407,3160,
     8424,3130,8448,3118,8458,3100,8444,3086,8406,3085,8401,3076,8403,3065,8416,3055,
     8452,3046,8480,3048,8494,3032,8487,3018,8453,3004,8445,2995),
    (8793,2988,8809,2972,8819,2932,8811,2917,8796,2915,8776,2928,8768,2944),
    (8770,3040,8773,3053,8780,3053,8788,3044,8794,3008,8790,3002),
    (8746,3124,8763,3136,8768,3128,8764,3112,8756,3103,8746,3105),
    (8728,824,8684,816,8677,800,8688,772,8710,741,8740,723,8752,708,8755,688,
     8739,667,8748,658,8776,657,8792,662,8810,673,8821,692,8823,708,8816,748,
     8827,792,8808,848,8814,864,8848,900,8859,928,8859,964,8845,1012,8845,1028,
     8857,1048,8908,1092,8930,1120,8939,1148,8934,1168,8920,1188,8904,1185,8820,1100,
     8804,1094,8744,1142,8724,1152,8709,1149,8705,1143,8706,1120,8696,1113,8688,1114,
     8678,1124,8670,1148,8648,1171,8616,1196,8600,1193,8589,1180,8581,1160,8581,1120,
     8586,1105,8628,1066,8692,1028,8707,1008,8722,973,8712,965,8668,982,8632,969,
     8582,1012,8552,1008,8539,1016,8526,1176,8514,1206,8496,1208,8476,1187,8451,1128,
     8454,1072,8440,1062,8413,1068,8403,1055,8398,1036,8405,1004,8419,972,8433,958,
     8468,942,8474,932,8475,920,8460,906,8416,903,8394,894,8389,876,8392,844,
     8405,834,8452,840,8483,820,8495,792,8511,692,8518,677,8530,671,8542,688,
     8545,728,8557,764,8598,816,8603,836,8601,852,8592,867,8576,878,8548,885,
     8541,896,8542,903,8568,915,8596,919,8624,935,8640,933,8676,904,8694,877,
     8720,860,8734,840,8734,829),
    (8800,932,8784,944,8768,968,8752,1004,8753,1018,8772,1012,8809,968,8818,940,
     8811,931),
    (8808,735,8784,731,8765,741,8763,748,8768,754,8796,756,8811,748,8813,741),
    (8491,1021,8480,1021,8473,1032,8472,1056,8476,1072,8484,1079,8491,1072,8496,1036),
    (8652,1505,8672,1495,8684,1476,8682,1432,8664,1421,8632,1428,8620,1425,8602,1404,
     8593,1380,8593,1357,8598,1347,8668,1343,8685,1390,8716,1390,8732,1404,8802,1528,
     8799,1556,8784,1579,8764,1591,8728,1589,8722,1577,8712,1572,8616,1571,8512,1524,
     8492,1529,8448,1565,8436,1565,8421,1555,8405,1528,8401,1484,8406,1456,8472,1376,
     8493,1362,8508,1366,8520,1380,8525,1444,8540,1471,8576,1491,8624,1504),
    (8512,1912,8503,1898,8481,1889,8473,1879,8461,1852,8462,1828,8473,1808,8531,1752,
     8549,1724,8568,1677,8588,1662,8604,1664,8652,1689,8684,1664,8700,1663,8713,1673,
     8725,1712,8740,1729,8752,1731,8836,1717,8859,1726,8869,1740,8865,1756,8852,1769,
     8768,1806,8749,1824,8752,1836,8782,1880,8792,1964,8791,2116,8775,2264,8765,2287,
     8752,2296,8723,2289,8717,2260,8717,2057,8737,2039,8728,1944,8720,1939,8710,1948,
     8698,2016,8683,2045,8668,2046,8653,2035,8641,2016,8633,1988,8633,1952,8660,1844,
     8676,1813,8692,1805,8697,1796,8691,1785,8671,1771,8663,1752,8662,1728,8674,1704,
     8668,1695,8660,1695,8651,1704,8642,1724,8639,1752,8631,1772,8578,1840,8562,1868,
     8555,2004,8547,2032,8538,2046,8529,2050,8513,2039,8490,1992,8490,1956,8510,1928),
    (8834,1381,8858,1360,8861,1340,8848,1329,8828,1324,8812,1326,8787,1339,8753,1330,
     8747,1320,8750,1309,8764,1294,8780,1286,8828,1285,8876,1296,8900,1313,8926,1340,
     8938,1368,8934,1392,8921,1419,8907,1427,8876,1427,8852,1423,8838,1414,8832,1403),
    (9084,459,9077,432,9080,396,9106,356,9171,286,9196,275,9206,264,9203,249,
     9176,224,9176,219,9184,214,9220,222,9256,238,9278,260,9282,280,9268,301,
     9228,313,9200,328,9169,364,9163,376,9165,386,9176,387,9224,373,9264,375,
     9279,384,9286,396,9286,436,9296,459,9312,466,9356,455,9380,443,9402,420,
     9414,328,9429,303,9452,297,9470,306,9484,329,9484,388,9490,404,9508,417,
     9555,431,9567,452,9563,472,9552,495,9492,556,9480,580,9483,596,9492,606,
     9536,623,9549,633,9557,652,9551,666,9524,679,9452,684,9336,704,9304,702,
     9280,681,9269,679,9260,700,9252,780,9242,793,9224,798,9210,791,9172,736,
     9166,720,9169,692,9163,681,9152,677,9146,681,9138,712,9112,733,9100,729,
     9090,720,9081,692,9089,648,9098,628,9134,576,9150,545,9196,508,9207,488,
     9202,468,9184,456,9100,475),
    (9512,432,9500,435,9485,448,9477,464,9479,480,9492,490,9516,478,9531,456,
     9524,437),
    (9412,601,9396,596,9380,601,9365,624,9372,641,9400,641,9419,628,9421,616),
    (9401,488,9388,474,9368,475,9353,488,9350,504,9368,522,9388,529,9399,516),
    (9328,521,9312,525,9300,544,9298,564,9288,584,9290,595,9359,587,9364,568,
     9339,528),
    (9125,1147,9112,1142,9103,1128,9093,1088,9093,1056,9100,1032,9109,1021,9160,995,
     9280,852,9324,810,9356,794,9380,793,9390,801,9381,856,9389,871,9452,900,
     9515,938,9536,964,9539,984,9531,1000,9516,1010,9444,1022,9416,1060,9417,1071,
     9442,1089,9447,1104,9442,1120,9409,1156,9403,1171,9448,1195,9466,1216,9471,1236,
     9455,1268,9420,1296,9396,1306,9381,1306,9375,1303,9375,1292,9393,1256,9391,1249,
     9380,1248,9340,1280,9319,1312,9292,1329,9272,1332,9257,1326,9250,1316,9242,1256,
     9246,1246,9270,1220,9274,1201,9260,1193,9220,1206,9205,1205,9198,1192,9193,1156,
     9206,1121,9246,1086,9257,1083,9276,1088,9291,1080,9296,1068,9291,1056,9261,1017,
     9252,1015,9242,1028,9237,1051,9222,1068,9210,1092,9189,1115,9168,1131),
    (9306,968,9309,978,9324,980,9388,969,9420,971,9444,961,9455,948,9444,930,
     9412,916,9384,912,9344,915,9311,956),
    (9384,1052,9344,1063,9320,1080,9286,1120,9285,1134,9304,1131,9388,1076,9397,1064,
     9395,1057),
    (9356,1210,9375,1192,9377,1181,9364,1179,9346,1196,9342,1208,9345,1213),
    (9352,2062,9366,2044,9366,2033,9360,2027,9308,2007,9294,1995,9264,1952,9263,1917,
     9276,1909,9332,1904,9400,1854,9432,1853,9463,1864,9483,1885,9487,1912,9479,1952,
     9443,2040,9397,2128,9389,2152,9390,2164,9408,2186,9464,2225,9576,2264,9632,2296,
     9645,2309,9655,2328,9652,2348,9640,2360,9600,2362,9524,2336,9460,2302,9376,2242,
     9356,2232,9344,2233,9332,2240,9260,2327,9232,2348,9204,2358,9188,2358,9164,2347,
     9137,2316,9121,2288,9102,2224,9110,2202,9128,2199,9168,2235,9192,2240,9212,2228,
     9241,2185,9272,2167,9282,2152,9276,2136,9252,2122,9188,2124,9165,2117,9158,2104,
     9166,2085,9180,2076,9200,2073,9316,2079),
    (9420,1886,9408,1883,9392,1892,9382,1908,9381,1916,9388,1926,9416,1927,9429,1916,
     9429,1896),
    (9201,1508,9207,1493,9217,1486,9268,1483,9308,1472,9323,1463,9325,1452,9307,1431,
     9295,1397,9304,1383,9320,1387,9343,1408,9386,1476,9380,1496,9358,1528,9358,1548,
     9368,1558,9407,1577,9419,1597,9417,1628,9384,1676,9382,1692,9396,1702,9440,1712,
     9479,1733,9489,1748,9490,1760,9485,1772,9475,1779,9360,1768,9300,1772,9188,1794,
     9172,1789,9161,1776,9159,1757,9172,1733,9208,1709,9240,1706,9257,1695,9257,1684,
     9248,1674,9208,1657,9213,1636,9303,1567,9315,1548,9315,1524,9304,1514,9292,1513,
     9225,1531,9207,1523),
    (9378,1611,9384,1596,9376,1589,9364,1593,9357,1608,9368,1617),
    (9307,1622,9288,1618,9269,1628,9262,1644,9272,1658,9292,1664,9307,1656,9315,1636),
    (9284,1696,9272,1701,9259,1720,9272,1737,9292,1737,9312,1720,9311,1708,9300,1699),
)

CLUB = (
    (172,809,166,826,156,827,148,819,141,804,143,791),
    (232,402,200,418,184,419,173,414,163,390,165,386,188,386,216,377,
     304,327,356,306,372,307,395,316,406,325,411,340,399,376,347,448,
     340,464,339,504,352,519,374,530,379,540,374,556,339,612,337,636,
     348,650,377,659,380,667,348,693,297,699,287,692,278,664,248,628,
     239,597,242,596,260,620,284,637,296,637,309,624,312,580,307,565,
     292,558,258,566,264,558,308,535,315,524,311,505,286,483,282,453,
     288,449,308,453,320,444,328,428,326,394,330,392,348,398,356,395,
     387,348,390,328,372,316,348,319,296,350),
    (290,849,297,840,309,854,316,856,326,844,312,822,322,800,321,788,
     294,761,404,722,436,723,445,729,447,740,434,757,427,737,412,731,
     364,745,345,760,341,780,368,816,371,832,347,903,342,909,321,917,
     319,928,328,935,340,934,380,917,428,888,448,884,463,891,474,904,
     479,924,478,947,472,955,462,953,457,943,460,920,457,904,448,896,
     432,896,404,916,367,964,352,977,320,989,300,987,281,972,273,952,
     277,928,299,888),
    (737,616,739,628,748,637,764,644,784,642,798,632,886,484,929,428,
     988,365,1020,346,1032,346,1043,351,1050,360,1050,372,1010,504,973,592,
     988,606,1028,606,1068,625,1087,648,1111,704,1127,722,1120,744,1115,812,
     1100,876,1068,917,1052,923,1024,923,981,904,926,844,930,838,940,839,
     1020,875,1040,876,1052,871,1073,840,1077,812,1064,799,1025,783,1005,754,
     1040,762,1052,762,1084,746,1096,728,1095,708,1076,656,1056,634,1044,628,
     1020,628,964,638,953,633,945,620,943,608,949,584,991,492,1015,424,
     1014,408,1000,401,956,432,917,476,868,544,819,628,812,664,835,724,
     843,816,834,860,820,899,800,914,780,912,764,903,742,879,732,840,
     743,772,779,680,768,663,729,647,721,636,718,616,740,552,803,428,
     807,408,800,401,784,405,719,458,704,466,676,465,666,456,662,447,
     692,437,788,386,816,383,834,393,838,408,829,436),
    (752,812,762,856,776,870,788,875,800,871,810,856,820,788,814,720,
     804,705,788,702,779,712,760,760),
    (927,798,917,796,901,768,902,753,924,777,929,791),
    (1207,720,1209,718,1234,744,1238,792,1229,812,1216,822,1198,825,1193,819,
     1216,772,1221,740),
    (1456,709,1396,697,1387,691,1385,684,1388,668,1409,636,1487,556,1488,532,
     1465,412,1467,392,1476,390,1488,394,1510,416,1524,444,1537,492,1548,506,
     1564,510,1616,497,1631,503,1638,512,1561,668,1529,772,1525,804,1536,818,
     1552,817,1584,795,1617,764,1634,740,1642,720,1652,658,1663,740,1660,768,
     1642,803,1623,822,1568,866,1540,874,1497,868,1474,843,1473,784,1484,736,
     1479,721),
    (1570,533,1560,529,1550,540,1553,548,1564,554,1571,551,1574,544),
    (1414,680,1424,693,1448,700,1480,696,1496,688,1506,676,1512,656,1507,612,
     1496,593,1484,592,1461,612,1417,668),
    (1778,621,1795,660,1794,680,1787,690,1776,693,1714,673,1731,644,1736,624,
     1731,608,1713,583,1728,582,1748,592),
    (2180,417,2144,425,2133,422,2129,415,2192,389,2206,376,2218,308,2211,297,
     2198,290,2212,280,2223,283,2230,293,2234,351,2244,358,2258,360,2229,377,
     2216,396,2208,448,2210,464,2217,473,2232,468,2302,376,2306,347,2324,341,
     2340,343,2354,353,2357,364,2346,388,2299,444,2200,544,2192,564,2191,628,
     2197,637,2204,637,2244,604,2276,589,2316,590,2341,609,2354,628,2366,672,
     2368,740,2358,776,2331,828,2330,840,2344,854,2384,857,2404,866,2427,881,
     2434,894,2428,899,2412,899,2364,884,2292,884,2180,907,2120,913,2088,930,
     2065,935,2049,923,2046,914,2050,909,2160,880,2171,868,2157,800,2156,764,
     2172,584,2146,544,2141,513,2144,506,2168,514,2182,504,2192,456,2192,432,
     2187,421),
    (2292,834,2303,828,2314,808,2336,720,2336,656,2330,632,2316,614,2288,601,
     2272,603,2259,620,2275,652,2273,688,2301,732,2300,739,2280,753,2272,768,
     2274,816,2280,828),
    (2240,773,2224,772,2202,792,2200,816,2213,839,2236,850,2250,836,2252,792),
    (2203,664,2188,700,2188,752,2200,767,2212,765,2232,751,2244,728,2238,656,
     2228,644,2216,645),
    (2780,599,2772,602,2724,646,2688,667,2644,662,2633,655,2627,644,2630,638,
     2668,631,2772,582,2788,581,2804,587,2834,621,2837,636,2821,672,2825,684,
     2832,689,2844,684,2885,648,2823,736,2816,760,2815,828,2809,851,2801,857,
     2790,848,2783,816,2776,807,2760,812,2739,838,2726,831,2718,808,2726,760,
     2795,616,2791,605),
    (2832,369,2866,401,2869,412,2866,419,2816,449,2806,451,2805,447,2819,424,
     2822,408,2794,357,2812,359),
    (3008,783,3025,764,3032,716,3032,660,3020,642,2972,632,2948,615,3008,594,
     3027,576,3036,484,3036,376,3029,316,3036,318,3051,332,3069,368,3083,444,
     3080,504,3084,540,3107,572,3080,628,3068,716,3070,736,3080,750,3116,753,
     3132,762,3151,780,3156,796,3147,806,3104,806,3056,831,2976,831,2961,826,
     2954,813),
    (3430,820,3437,811,3444,810,3453,817,3464,843,3462,848,3452,846,3433,831),
    (3477,708,3488,672,3481,620,3481,544,3524,436,3546,396,3581,349,3608,328,
     3640,312,3688,272,3740,246,3780,238,3944,245,3992,260,4024,265,4064,282,
     4104,309,4132,316,4171,352,4202,393,4207,412,4212,496,4208,620,4211,656,
     4173,767,4180,770,4200,759,4209,743,4210,767,4140,851,4072,903,4064,902,
     4079,892,4086,873,4068,862,4060,850,4028,854,4017,869,4000,872,3976,891,
     3920,917,3913,916,3900,903,3880,895,3972,871,4056,827,4120,760,4140,732,
     4163,692,4184,624,4188,536,4179,492,4154,420,4130,399,4114,364,4088,339,
     4081,339,4067,355,4032,378,4005,365,4001,356,4013,336,4015,296,4008,284,
     3988,272,3896,252,3820,260,3768,258,3712,292,3669,306,3641,332,3595,404,
     3580,436,3553,520,3552,584,3561,612,3568,617,3588,614,3600,636,3598,641,
     3581,649,3557,680,3552,700,3587,780,3625,831,3654,857,3656,864,3651,870,
     3636,873,3596,847,3544,792,3517,771,3512,760,3516,732,3504,713,3492,711,
     3477,719),
    (4146,836,4142,816,4132,809,4117,813,4112,824,4115,844,4124,850,4139,846),
    (3514,876,3523,879,3540,905,3564,905,3590,921,3595,948,3587,962,3556,975,
     3528,970,3513,959,3491,908),
    (3582,574,3580,573,3581,536,3594,480,3609,464,3645,408,3696,358,3772,312,
     3804,298,3884,289,3892,292,3891,294,3824,305,3768,320,3708,361,3676,392,
     3637,440,3618,472),
    (3752,633,3740,631,3720,642,3680,652,3643,616,3643,604,3673,564,3648,532,
     3648,520,3700,460,3715,465,3730,488,3736,512,3734,556,3765,620,3775,616,
     3787,592,3787,580,3774,557,3795,536,3780,512,3791,484,3806,469,3820,482,
     3844,497,3844,508,3834,528,3836,544,3844,555,3870,574,3836,569,3807,596,
     3810,611,3839,640,3848,660,3832,696,3821,708,3818,705,3828,680,3828,660,
     3823,651,3814,653,3795,676,3799,652,3795,647,3788,649,3759,678,3764,656),
    (3667,596,3667,612,3680,625,3692,626,3724,617,3738,604,3740,584,3733,568,
     3720,555,3708,557),
    (3715,485,3700,482,3681,508,3682,520,3692,527,3716,522,3723,512,3722,500),
    (3812,980,3828,985,3835,979,3833,968,3824,958,3752,942,3690,912,3708,905,
     3732,905,3772,918,3779,915,3791,897,3799,901,3809,920,3820,929,3872,939,
     3851,980,3846,998,3817,999,3810,995),
    (3992,488,3987,479,3980,479,3944,498,3935,491,3934,484,3941,474,3972,454,
     4008,442,4060,437,4088,447,4098,461,4099,480,4091,496,4048,512,4035,524,
     4037,555,4028,580,4033,600,4044,609,4068,605,4088,593,4112,597,4128,609,
     4131,628,4126,639,4116,645,4080,648,4042,661,4041,686,4024,694,4019,704,
     4032,718,4054,716,4057,724,4054,729,3985,742,3975,735,3974,724,3981,716,
     3995,710,3997,700,3988,693,3970,689,3967,684,3973,672,3995,656,3999,644,
     3994,632,3974,607,3976,584,3970,557,3987,524),
    (4080,639,4097,627,4092,617,4069,614,4062,628,4065,638),
    (4036,470,4020,470,4003,480,4009,499,4032,504,4051,495,4055,484,4051,477),
    (4017,616,4008,608,4002,610,4006,636,4016,646,4027,646,4029,636),
)
