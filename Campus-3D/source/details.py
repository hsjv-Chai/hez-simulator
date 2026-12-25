"""Editable, dimensioned building components. Window units face local -Y."""
from geo import *
def window(x,y,z,w,h,n=3,kind='white',trans=.24,ledge=True,variation=None):
    """Bottom of opening is z. Lintels, flashing, mullions and glazing are separate faces."""
    if w<.17 or h<.2:return
    v=(rng.randrange(6) if kind not in ['curtain','door','black','shade'] else 0) if variation is None else variation
    key='窗｜%s %d格 %.2f×%.2f %.2f %d-%d'%(kind,n,w,h,trans,v,int(ledge))
    def create():
        dark=kind in ['black','curtain','door','smoke']
        frame='graphite' if kind=='smoke' else 'darkMetal' if dark else 'alu' if kind in ['alu','blue'] else 'ivory'
        edge=.053 if dark else .05
        a=w*.5
        box(0,-.035,h/2,w+.085,.075,h+.072,'recess')
        rect(-a,-.108,a,-.065,0,h,'glassD' if dark else 'glass')
        if ledge:
            box(0,-.104,-.052,w+.25,.32,.118,'stone')
            box(0,-.119,h+.043,w+.18,.25,.094,'header')
            for e in (-1,1):box((a+.047)*e,-.061,h/2,.09,.17,h+.042,'reveal')
        for e in (-1,1):box((a-edge*.5)*e,-.145,h*.5,edge,.086,h,frame)
        for t in (edge*.5,h-edge*.5):box(0,-.142,t,w,.086,edge,frame)
        if trans:
            zt=h*(1-trans)
            box(0,-.151,zt,w,.097,.079,frame)
        else:zt=h
        unit=(w-2*edge)/n
        rand=random.Random(v*187+int(w*246))
        for i in range(n):
            left=-a+edge+unit*i
            if i:box(left,-.149,h*.5,.061,.1,h,frame)
            if kind=='shade':col='glassG'
            elif kind=='curtain':col='wallGlass'
            elif kind=='smoke':col=rand.choice(['greyGlaze','glassG','glassP','greyGlaze','glassB','faint','greyGlaze'])
            elif kind in ['dark','door','black']:col='glassD' if (i+v)%3 else 'glassB'
            else:col=rand.choice(['glass','glass','glassG','glassB','glass','glassD','glassP'])
            rect(left+.014,-.123,left+unit-.014,-.10,edge,zt-.025,col)
            if kind not in ('shade','door','black','curtain') and v in (1,2,4,5) and rand.random()<.44:
                # drawn curtains behind the dark rubber edge
                spanx=unit*rand.uniform(.18,.85)
                rect(left+.03,-.129,left+spanx,-.124,edge+.01,zt-.04,'curtain' if v in [1,5] else 'blinds')
            if kind=='smoke':
                # Top-hung sashes and half-drawn roller blinds remain visible in the close fly-by.
                if (v+i*3+int(w*137))%9==1 and trans and i in (0,n-1):
                    zz=zt-.037
                    dx=.147+max(.124,min(.36,h*.128))
                    rect(left+.016,-.134,left+unit-.017,-.124,.052,zz,'recess')
                    for xp in (left+.041,left+unit-.041):
                        beam((xp,-.164,zz),(xp,-dx,.176),.053,'graphite')
                    face([(left+.071,-dx,.176),(left+unit-.071,-dx,.176),(left+unit-.071,-.165,zz),(left+.071,-.165,zz)],'glassP')
                    box(left+unit*.5,-dx,.173,unit-.053,.051,.061,'graphite')
                elif (v+i*3)%7 in (1,3,6):
                    low=zt*rand.uniform(.061,.736)
                    rect(left+.013,-.138,left+unit-.013,-.124,low,zt-.031,'shadeLight' if v not in [3,5] else 'shadeWarm')
                    box(left+unit*.5,-.149,low,unit-.047,.02,.041,'blinds')
                if trans and zt>1.3:
                    rect(left+.019,-.122,left+unit-.022,-.108,zt+.05,h-.058,'greyGlaze' if v%3 else 'faint')
            elif kind in ('white','alu') and n>2:
                if (i+v)%7==4 and zt>1.08:
                    # Offset track in front of sliding casements.
                    xp=left+unit*.286
                    rect(left+.047,-.135,xp,-.125,.079,zt-.041,'recess')
                    box(xp,-.175,zt*.495,.044,.059,zt-.089,frame)
                    box(xp+.061,-.216,zt*.445,.014,.044,.197,'iron')
                elif v in (1,5) and rand.random()<.21:
                    for k in range(3):box(left+.057+k*.037,-.146,zt*.502,.024,.02,zt-.101,'shadeWarm')
            if trans and i%2==1 and v in (0,2,4):
                box(left+unit*.5,-.187,zt+.049,unit,.075,.038,frame)
            if kind=='door':
                box(left+unit*.5,-.164,.3,unit,.09,.055,frame)
                box(left+unit*(.82 if i%2==0 else .18),-.229,1.04,.034,.069,.49,'steel')
        if kind=='shade':
            for zz in span(.15,h-.08,9):box(0,-.226,zz,w-.14,.14,.08,'shutter')
    instance(asset(key,create),'铝合金窗组' if kind!='door' else '门扇与拉手',x,y,z)
def rail(x1,x2,y,z,h=1.1,mat='rail',type='picket',maxw=1.52):
    length=x2-x1
    if length<.06:return
    key='栏｜%.2f×%.2f %s %s'%(length,h,mat,type)
    def create():
        n=max(1,math.ceil(length/maxw))
        for xx in span(0,length,n+1):box(xx,0,h*.5,.052,.057,h,mat)
        box(length*.5,0,h,length+.02,.075,.055,mat)
        box(length*.5,0,.12,length,.048,.043,mat)
        if type=='picket':
            box(length*.5,0,h-.17,length,.038,.04,mat)
            for i in range(n):
                for xx in span(length*i/n,length*(i+1)/n,max(3,round(length/n/.16)+1))[1:-1]:
                    box(xx,0,h*.5+.055,.021,.026,h-.118,mat)
        elif type=='glass':box(length*.5,.015,h*.5+.05,length-.04,.03,h-.17,'glassG')
        elif type=='bar':
            for zz in span(.29,h-.17,4):box(length*.5,0,zz,length,.028,.028,mat)
    instance(asset(key,create),'护栏',x1,y,z)
def ac(x,y,z,cover=True,wide=False):
    w=1.14 if wide else .88;h=.83 if wide else .69
    key='空调｜%s%s'%('宽' if wide else '窄',' 百叶罩' if cover else ' 室外机')
    def create():
        box(0,-.245,h*.5,w,.43,h,'ac')
        box(0,-.34,-.051,w+.13,.62,.085,'coping')
        with local(-w*.114,-.463,h*.52):
            rod((0,-.017,0),(0,.009,0),h*.39,'filter',16,caps=True)
            for a in range(5):
                dz=(a-2)*h*.123
                box(0,-.026,dz,2*sqrt((h*.37)**2-dz**2),.018,.016,'ac')
            box(0,-.04,0,.043,.02,h*.74,'ac')
        box(w*.36,-.473,h*.74,w*.14,.012,.05,'acLabel')
        for i in [-1,1]:box(i*w*.38,-.22,-.11,.055,.36,.072,'steel')
        if cover:
            for i in [-1,1]:box(i*(w*.5+.044),-.3,h*.52,.065,.58,h+.1,'vent')
            for a in span(.03,h+.05,10):box(0,-.56,a,w+.095,.09,.048,'vent')
            box(0,-.3,h+.112,w+.19,.61,.063,'cap')
    instance(asset(key,create),'空调百叶' if cover else '室外机',x,y,z)
def downpipe(x,y,z1,z2,mat='pipe',r=.052):
    rod((x,y-.115,z1),(x,y-.115,z2),r,mat,9)
    rod((x,y-.115,z2-.06),(x,y+.12,z2+.15),r,mat,9)
    for z in np.arange(z1+.32,z2-.07,2.95):box(x,y-.08,z,r*2.54,.18,.066,'steel')
def stairs(x,y,z,w,n,rise=.15,tread=.33,mat='step',railings=False):
    # Start at the bottom; progress into +Y.
    for i in range(n):
        q=y+i*tread
        rect(x-w*.5,q,x+w*.5,y+n*tread+.035,z+rise*i-.02,z+rise*(i+1),mat)
        box(x,q-.021,z+rise*(i+1)-.02,w,.063,.042,'stepEdge')
    if railings:
        for k in (-1,1):
            u=x+k*(w*.5-.11)
            for j in [0,n//2,n-1]:
                rod((u,y+tread*j,z+rise*j),(u,y+tread*j,z+rise*j+.98),.033,'steel')
            rod((u,y,z+.98),(u,y+n*tread,z+n*rise+.98),.039,'steel')
def hip(x,y,z,w,d,rise,mat='tile',edge='ridge',inset=None,hip=.5,ribs=0):
    """Pitched roof from four planes, optionally with a flat centre or ribbed metal roof."""
    m=min(w,d)*hip if inset is None else inset
    a=w*.5;b=d*.5
    l=max(0.,a-m);t=max(0.,b-m)
    low=[(x+v*a,y+u*b,z) for v,u in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    up=[(x+v*l,y+u*t,z+rise) for v,u in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for i in range(4):
        j=(i+1)%4
        pts=[low[i],low[j],up[j]]
        if up[i]!=up[j]:pts.append(up[i])
        face(pts,mat)
        rod(low[i],up[i],.075,edge,9,caps=True)
        if ribs:
            length=math.dist(low[i],low[j]);n=round(length/ribs)
            delta=np.array(low[j])-np.array(low[i])
            for k in range(1,n):
                t0=k/n
                mid=np.array(low[i])+t0*delta
                stop=min(1,min(t0,1-t0)*length/m)
                end=mid+stop*(np.array(up[i])-low[i]-m*delta/length)
                if math.dist(mid,end)>.06:beam(tuple(mid),tuple(end),.028,edge,.041)
    if t>0 and l>0:
        face(up,mat)
        line(up,.063,edge,closed=True)
    else:rod(up[0],up[2],.105,edge,10,caps=True)
    box(x,y,z-.069,w,d,.144,edge)
def flat_roof(x,y,z,w,d,h=.63,mat='wall',railmat='cap',rain=True,light=False):
    top='roofLight' if light else 'roof'
    box(x,y,z-.065,w,d,.15,top)
    for xx,yy,W,D in [(x-w*.5+.1,y,.20,d),(x+w*.5-.1,y,.2,d),(x,y-d*.5+.105,w-.4,.21),(x,y+d*.5-.105,w-.4,.21)]:
        box(xx,yy,z+.5*h,W,D,h,mat)
        box(xx,yy,z+h,W+.083,D+.083,.087,railmat)
    if rain:
        for k in (-1,1):
            box(x,y+(d*.5-.39)*k,z+.016,w-.5,.31,.033,'gutter')
            box(x+(w*.5-.42)*k,y,z+.025,.23,d-1,.036,'gutter')
        for xx in np.arange(x-w*.5+3.5,x+w*.5-.8,3.65):
            box(xx,y,z+.025,.023,d-1.1,.027,'joint')
def roof_unit(x,y,z,s=1,fan=True):
    def create():
        for i in (-1,1):box(i*.39,0,.123,.118,1,.235,'coping')
        box(0,0,.786,1.1,.94,1.18,'ac')
        box(0,-.475,.744,.9,.035,1.01,'filter')
        for i in range(8):box(0,-.506,.29+i*.127,.99,.037,.036,'ac')
        for k in (-1,1):box(k*.5,-.5,.74,.068,.05,1.19,'ivory')
        if fan:
            tube(0,0,1.369,1.42,.405,'filter',16)
            for r in (.12,.24,.36):circle(0,0,r,1.425,.019,'steel',16)
            for a in [0,pi*.5]:
                with local(angle=a):box(0,0,1.429,.033,.83,.014,'ac')
            tube(0,0,1.42,1.458,.093,'ac',10)
    instance(asset('屋面｜风冷机组'+str(fan),create),'风冷机组',x,y,z,scale=s)
def ducts(x,y,z,length,angle=0):
    with local(x,y,z,angle):
        for xx in np.arange(0,length,3):
            box(xx,0,.119,.17,.75,.24,'coping')
            for v in [-1,1]:box(xx,v*.224,.356,.064,.062,.31,'alu')
        for v in (-1,1):
            rod((0,v*.142,.33),(length,v*.142,.33),.081,'pipe',8,caps=True)
            for xx in np.arange(.3,length,2.7):box(xx,v*.142,.331,.045,.178,.182,'steel')
def mast(x,y,z,h=2.15):
    box(x,y,z+.105,.24,.24,.21,'cap')
    rod((x,y,z+.17),(x,y,z+h),.041,'steel',8,.018)
    for ang in [0,TAU/3,TAU*2/3]:
        rod((x,y,z+h*.6),(x+cos(ang)*.5,y+sin(ang)*.5,z),.011,'pipe',5)
def rim(x,y,z,w,d,mat='stone',scale=1):
    for elev,W,D,h,col in [(z,w+.18*scale,d+.18*scale,.235*scale,mat),(z+.143*scale,w+.55*scale,d+.55*scale,.1*scale,'cap'),(z+.25*scale,w+.67*scale,d+.67*scale,.14*scale,'header')]:
        if min(W,D)<1.6:box(x,y,elev,W,D,h,col)
        else:
            t=.68*scale
            for k in [-1,1]:
                box(x,y+k*(D-t)*.5,elev,W,t,h,col)
                box(x+k*(W-t)*.5,y,elev,t,D-2*t,h,col)
def roof_shed(x,y,z,w,d,h,mat='wall',door=True):
    box(x,y,z+h*.5,w,d,h,mat)
    flat_roof(x,y,z+h,w+.08,d+.08,.32,'stone',rain=False)
    if door:
        rect(x-.51,y-d*.5-.054,x+.51,y-d*.5,z,z+min(h-.1,2.21),'vent')
        for i in range(3):box(x,y-d*.5-.09,z+.2+i*.057,.8,.03,.029,'filter')
def skylight(x,y,z,w,d,mat='glassB'):
    box(x,y,z+.16,w,d,.32,'stone')
    box(x,y,z+.36,w+.07,d+.07,.136,mat)
    for yy in (-d*.5,d*.5):box(x,y+yy,z+.42,w+.08,.08,.06,'alu')
    for xx in span(-w*.5,w*.5,round(w/1.25)+1):box(x+xx,y,z+.42,.082,d+.07,.079,'alu')
def plan_edge(x,y,w,d,side):
    points=[(x-w*.5,y-d*.5),(x+w*.5,y-d*.5),(x+w*.5,y+d*.5),(x-w*.5,y+d*.5)]
    return edge(points[side],points[(side+1)%4])
