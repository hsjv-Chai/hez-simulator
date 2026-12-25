"""Procedural Jiangnan summer foliage. Native, linked meshes. No cards,
outside tree libraries, modifiers or render-only textures are required."""
from geo import *
golden=2.399963229728653
def v(x,y,z):return np.array([x,y,z],float)
def radial(a,r,h):return np.array([cos(a)*r,sin(a)*r,h])
# Variegation within each leafy spray, from the shaded inside to spring tips.
shade={'樟':(0,1,2,3,4),'桂':(10,0,5,6,7),'槭':(0,6,7,8,9),'榉':(1,2,3,4,9),
       '梧':(0,1,6,7,4),'柳':(1,3,7,8,4),'杉':(10,11,5,6,7),'柏':(10,11,0,5,6),
       '石楠':(10,0,12,13,14),'金叶':(0,3,4,9,15),'乌桕':(1,6,3,7,9)}
def blades(C,A,E,L,W,M,R,fold=True,tilt=.77):
    """A set of bent leaf blades, rooted at C. A = azimuth, E = elevation."""
    C=np.asarray(C);N=len(C)
    c=np.cos(A);s=np.sin(A);h=np.sin(E);t=np.cos(E);k=R.uniform(-tilt,tilt,N)
    U=np.stack([c*t,s*t,h],axis=1)
    V=np.stack([-s,c,np.zeros(N)],axis=1)
    T=np.cross(U,V)
    X=np.cos(k)[:,None]*V+np.sin(k)[:,None]*T
    Y=np.cross(U,X)
    D=L[:,None]*U
    B=W[:,None]*X
    valley=C+D*.493
    left=valley+B+W[:,None]*.261*Y
    right=valley-B+W[:,None]*.261*Y
    tip=C+D
    if fold:
        vert=np.stack([C,left,tip,right,valley],axis=1)
        faces=np.array([[0,4,1],[1,4,2],[2,4,3],[3,4,0]])
    else:
        vert=np.stack([C,left,tip,right],axis=1)
        faces=np.array([[0,2,1],[2,0,3]])
    F=(faces[None,:,:]+np.arange(N)[:,None,None]*vert.shape[1]).reshape(-1,3)
    raw(vert.reshape(-1,3).tolist(),F.tolist(),[m for m in M for j in range(len(faces))])
def spray(clusters,kind,R,sz=.32,n=7,twigs=5,stretch=1,fold=True,woody=True):
    # Every rosette is a fan of sprays. Leaves share a stem, with an alternating
    # inclination, a small stem-level colour bias and an increase in light at its tip.
    q=shade[kind]
    K=len(clusters)
    A=(np.arange(twigs)*golden+R.uniform(-.45,.45,(K,twigs))+R.uniform(0,TAU,(K,1))).ravel()
    E=R.uniform(-.47,1.29,K*twigs)
    L=R.uniform(.40,.85,K*twigs)*stretch
    V=np.stack([np.cos(A)*np.cos(E),np.sin(A)*np.cos(E),np.sin(E)],axis=1)*L[:,None]
    C=np.repeat(np.asarray(clusters),twigs,axis=0)
    if woody:
        for a,b in zip(C,C+V):rod(a,b,.008*stretch,'bark',3,.003*stretch)
    D=np.tile(np.linspace(.095,1.004,n),K*twigs)
    O=np.repeat(C,n,axis=0)+np.repeat(V,n,axis=0)*D[:,None]
    m=len(O)
    a=np.repeat(A,n)+(1.-D*.614)*np.where(np.arange(m)%2,1.,-1.)*R.uniform(.74,1.83,m)
    e=np.repeat(E,n)*.35+R.normal(.137,.48,m)-.31*D
    ll=R.uniform(.72,1.28,m)*sz
    tone=R.normal(1.04,.73,m)+np.repeat(R.normal(0,.73,K*twigs),n)+D*1.505
    M=['leaf%d'%q[i] for i in np.clip(np.rint(tone).astype(int),0,4)]
    blades(O,a,e,ll,ll*R.uniform(.175,.377,m),M,R,fold)
def trunk(H,rad,R,paint=True):
    # Root flare and branching leader with the white lime paint used on avenue trees.
    pts=[v(0,0,-.112),v(0,0,.207),v(.023,-.013,1.186),v(*R.uniform(-.12,.12,2),H*.51),v(*R.uniform(-.175,.175,2),H)]
    rs=[rad*1.52,rad*1.226,rad,rad*.866,rad*.67]
    for i in range(4):rod(pts[i],pts[i+1],rs[i],'header' if i<2 and paint else 'pine',11,rs[i+1])
    for i in range(7):
        rod(v(0,0,.269),radial(i*golden,rad*R.uniform(1.95,3.74),-.086),rad*.66,'header' if paint else 'pine',6,rad*.16)
    return pts[-1]
def broadleaf(kind,index,lite=False):
    R=np.random.default_rng(9213+ord(kind[0])*13+index*521+int(lite)*236)
    s=R.uniform
    detail=kind in ('樟','桂') and index==0 and not lite
    H=s(2.08,2.65) if detail else s(2.22,3.51);half=kind in ('桂','樟','乌桕')
    top=trunk(H,s(.17,.232),R,kind!='柳')
    groups=[]
    count=9 if half else 8
    if lite:count=7
    if detail:count=13
    start=s(0,TAU)
    for j in range(count):
        a=j*golden+start+s(-.28,.28)
        u=j/(count-1)
        z=(3.874+4.41*u if detail else 4.32+3.711*u)+s(-.267,.434)
        r=(2.897 if half else 2.451)*s(.834,1.102)*math.sqrt(1.-.939*u**2)
        if detail:r*=.787+.352*math.sin(u*pi)
        if kind=='柳':r*=1.088
        axis=radial(a,r,z)
        mid=(axis-top)*.483+top+radial(a+s(-1.4,1.4),s(.093,.48),s(-.36,.38))
        fork=top+v(0,0,s(-.17,.058))
        rod(fork,mid,.117 if j<5 else .097,'pine',7,.078)
        rod(mid,axis,.079,'pine',6,.055)
        for k in range(8 if detail else 6 if not lite else 5):
            az=golden*k+a*1.347+s(-.37,.37)
            c=axis+radial(az,s(.432,1.454),s(-.194,1.04))
            if j>=count-2:c[2]=min(8.813,c[2])
            junction=axis+s(.036,.345)*(mid-axis)
            rod(junction,c,s(.023,.049),'bark',5,.017)
            groups.append(c)
            for l in range(6 if detail else 4 if not lite else 3):
                p=c+radial(az+l*golden+s(-.31,.31),s(.315,.873),s(-.473,.812))
                rod(c,p,.015,'bark',4,.008)
                groups.append(p)
    if kind=='柳':
        spray(groups,kind,R,.28,6,4,.92,False)
        hanging=[]
        for u in groups:
            if np.linalg.norm(u[:2])<1.79 or R.random()<.28:continue
            a=atan2(u[1],u[0]);dp=radial(a+.21,s(.127,.337),-.489)
            p=u.copy()
            for j in range(R.integers(4,11)):
                q=p+dp+R.normal(0,.073,3);dp[:2]*=.616
                if q[2]<1.355:break
                rod(p,q,.011,'bark',4,.008)
                hanging.append(q)
                p=q
        spray(hanging,kind,R,.217,4,2,.52,False,False)
    elif detail:
        # Low, pendant branches over the two gatehouses in DJI_0134.
        hanging=[]
        for i in range(17):
            a=start+i*golden
            twig=top+radial(a,s(1.55,2.127),s(1.153,2.621))
            rod(top,twig,.071,'pine',7,.036)
            tip=twig+radial(a,s(.689,1.174),s(-.61,.152))
            rod(twig,tip,.033,'pine',6,.012)
            for j in range(6):
                node=tip+radial(j*golden+a,s(.24,.731),s(-.379,.441))
                rod(tip,node,.015,'bark',4,.007)
                hanging.append(node)
        spray(hanging,kind,R,.196,6,6,.91,True,False)
        spray(groups,kind,R,.224,7,6,.973)
    elif lite:spray(groups,kind,R,.476,5,4,1.195,False,False)
    else:spray(groups,kind,R,.316 if half else .347,7,6,1.08)

def spire(kind,index):
    R=np.random.default_rng(719837+ord(kind)*31+index*6719)
    s=R.uniform;slim=kind=='柏'
    p=trunk(2.821,.167 if slim else .201,R,False)
    rod(p,v(0,0,9.946),.126,'pine',8,.012)
    C=[]
    for j in range(16):
        u=j/15
        z=(1.83 if slim else 1.464)+(7.819 if slim else 8.282)*u
        radial_scale=(.79 if slim else 2.258)*(1.-.935*u**1.753)*s(.932,1.036)
        for k in range(6):
            a=golden*j+k*TAU/6+s(-.18,.18)
            r=radial_scale*s(.617,1.222)
            base=v(p[0],p[1],z)*(1.-u)+v(0,0,z)*u
            bend=base+radial(a,.736*r,s(-.137,.245)*r)
            end=bend+radial(a,.312*r,(.56 if slim else .21)*r)
            rod(base,bend,.031,'pine',5,.016);rod(bend,end,.019,'bark',4,.009)
            for l in range(5):
                t=l/5
                twig=bend+(base-bend)*t
                e=twig+radial(a+(-1)**l*1.043,(.171+.19*t)*r,s(.056,.316))
                rod(twig,e,.009,'bark',4,.004)
                C.append(e)
            C.append(end)
    spray(C,kind,R,.235 if slim else .249,4,3,.597,False,False)
def hedge(kind,index):
    # Unit diameter: shaped low bushes for parterres and clipped azaleas.
    R=np.random.default_rng(23392+ord(kind[0])*16+index*231)
    q=shade[kind]
    centre=v(0,0,.359)
    rod((0,0,-.08),centre,.054,'pine',8,.035)
    ball(0,0,.404,(.412,.417,.322),'leaf%d'%q[0],10,6)
    pts=[]
    for j in range(36):
        h=R.uniform(-.767,.983)
        p=centre+radial(j*golden,R.uniform(.342,.423)*sqrt(1-h*h),.376*h+.047)
        rod(centre,p,.014,'pine',4,.006)
        pts.append(p)
    spray(pts,kind,R,.154,5,4,.238,False,False)
def flowers(index):
    R=np.random.default_rng(4119+index*281)
    pts=[]
    for j in range(24):
        a=j*golden
        base=radial(a,R.uniform(.084,.305),.003)
        c=base+radial(a,R.uniform(.035,.115),R.uniform(.301,.49))
        rod(base,c,.008,'leaf0',4,.004)
        pts.extend([(base+c)*.5,c-v(0,0,.068)])
        f=R.choice([index,index,index,index,2]) if index!=2 else 2
        for u in range(5):
            mid=c+radial(a+u*TAU/5,.033,.01)
            ball(*mid,(.032,.035,.024),'petal%d'%f,5,3)
        ball(*c+v(0,0,.026),(.024,.024,.017),'petal1',5,3)
    spray(pts,'桂',R,.109,4,2,.12,False,False)
def form(kind,index=0,lite=False):
    def grow():
        if kind in ('杉','柏'):spire(kind,index)
        else:broadleaf(kind,index,lite)
    return asset('乔木 · '+kind+str(index)+(' 远' if lite else ''),grow)
def orb(x,y,z,w,d,h,kind='桂',a=None):
    i=rng.randint(0,1)
    k=asset('绿篱 · '+kind+str(i),lambda:hedge(kind,i))
    instance(k,'灌木 · '+kind,x,y,z,rng.uniform(0,TAU) if a is None else a,(w*.87,d*.87,h*1.027))
def flower(x,y,z,col=3,sz=1.):
    k=asset('花丛 · '+str(col),lambda:flowers(col))
    instance(k,'花丛',x,y,z,rng.uniform(0,TAU),sz)
def plant(kind,x,y,h,ratio=1.,z=-.075,angle=None,lite=False,name=None):
    i=rng.randint(0,1 if kind in ('杉','柏') else (3 if kind in ('樟','梧') and not lite else 1))
    if not lite and kind in ('樟','桂'):
        if y<70 and abs(x)<24:i=0
        elif h>11 and i==0:i=1
    mesh=form(kind,i,lite)
    q=h/10.11*ratio
    m=blocks[mesh]
    if not hasattr(m,'top'):m.top=max(j[2] for j in m.verts)
    if angle is None:angle=rng.uniform(0,TAU)
    instance(mesh,name or kind+'树',x,y,z,angle,(q*rng.uniform(.89,1.07),q*rng.uniform(.876,1.067),h/m.top))

def clipped_mesh(index):
    """Small dense leaves on the clipped overhanging mounds at the gym."""
    R=np.random.default_rng(82049+index*23)
    # Close pitch in the horizontal plane; sparse geometry in the dark core.
    bottom=v(0,0,.058)
    top=v(0,0,.413)
    rod(bottom,top,.052,'pine',7,.031)
    q=shade['樟' if index==0 else '桂']
    ball(.0,.0,.52,(.436,.427,.391),'leaf%d'%q[0],16,10)
    pts=[]
    for j in range(209):
        h=(j+.5)/209*2.-1.
        a=j*golden+R.uniform(-.033,.033)
        r=(1-abs(h)**2.78)**(1/2.78)
        c=v(0,0,.534+.417*h)+radial(a,r*R.uniform(.397,.432),R.uniform(-.011,.012))
        if j%3==0:
            rod(top,c,.007,'bark',4,.002)
        pts.append(c)
    spray(pts,'樟' if index==0 else '桂',R,.059,5,4,.084,False,False)

def clipped(x,y,z,w,d,h):
    i=rng.randint(0,1)
    k=asset('绿篱 · 修剪垂冠'+str(i),lambda:clipped_mesh(i))
    instance(k,'灌木 · 体育馆西阶',x,y,z,(x+y)*.06,(w,d,h))
