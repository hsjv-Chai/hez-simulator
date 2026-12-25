"""Central garden. Basin 544747729 is the mapped WATER edge, distinct
from the larger park area. Music hall uses the recovered flared plan."""
from details import *
from entrance import stone
ways=json.loads((ref/'osm-local.json').read_text())['ways']
def mapped(i):return ways[str(i)]['xy']
def soften(points,steps=2,closed=False):
    p=list(points)
    if closed and p[-1]==p[0]:p=p[:-1]
    for j in range(steps):
        q=[]
        if not closed:q.append(p[0])
        for (x,y),(u,v) in zip(p,p[1:]+(p[:1] if closed else [])):
            q.extend([(x*.76+u*.24,y*.76+v*.24),(x*.24+u*.76,y*.24+v*.76)])
        if not closed:q.append(p[-1])
        p=q
    return p
lake=Polygon(soften(mapped(544747729),3,True))
def path2(points,w):return LineString(soften(points,2)).buffer(w/2,quad_segs=7,join_style=1)
walk_specs=[(544747725,2.23),(544747726,1.66),(544747727,1.83),(544747730,2.57),(544747731,2.523),(544747733,1.763),(544747734,1.657),(544747736,1.6),(544747737,1.732),(544751991,2.851),(544743349,2.624),(544751437,1.635)]
paths=unary_union([path2(mapped(i),w) for i,w in walk_specs]+[path2([(-66,71),(-59.2,75.948),(-55.51,79.563),(-53.381,84.612),(-53,95.339)],2.204),path2([(-102,70),(-97,80),(-94,91),(-95,95),(-93,97),(-77.4,98.8)],1.55)])
def auditorium():
    group('10 中心花园/箴华音乐厅')
    part('音乐厅附翼与背台')
    rear=[(-129.88,115.537),(-120.131,115.431),(-115.974,119.426),(-110.997,124.737),(-99.592,138.768),(-99.819,147.52),(-129.775,147.52)]
    poly(rear,5.513,'brick',.245)
    poly(Polygon(rear).buffer(.092,join_style=2),5.654,'roof',5.514)
    loop_wall(Polygon(rear),5.631,.584,'rose',.174)
    with local(-129.882,146.75,0,-pi/2):
        for i,x in enumerate(bays(.445,30.821,7)):
            window(x,0,1.615,3.118,2.421,4,'white')
        downpipe(5.344,0,.235,5.959)
    with local(-99.89,147.53,0,pi):
        for x in bays(.367,28.539,7):window(x,0,1.173,3.176,2.687,4,'alu')
    for x in (-127.327,-124.176,-120.94):roof_unit(x,144.291,5.725,.762)
    ducts(-127.885,143.256,5.677,14.478)
    with local(-115.795,135.375,0,.754):
        part('扇形礼堂 · 放射状前缘')
        def profile(t,f=0):
            width=10.089+t*5.82+f
            return [(x,-23.662*t-2.467*t*(1.-(x/width)**2)-f) for x in span(-width,width,43)]
        arc0=profile(1)
        foot=Polygon(arc0+[(10.189,0),(-10.189,0)])
        poly(foot,8.615,'rose',.281)
        poly(foot.buffer(.579),.436,'sandstone',.08)
        # Flared slopes meet at a shallow break, matching the two visible roof panels.
        def zroof(t):
            return 11.247-.526*t-2.221*max(0,t-.397)
        stations=[0,.394,1]
        for i in range(2):
            a,b=stations[i:i+2]
            p=[(x,y,zroof(a)) for x,y in profile(a)]
            q=[(x,y,zroof(b)) for x,y in profile(b)]
            strip(q,p,'hallRoof',smooth=True)
            for idx in (0,-1):
                u=p[idx];v=q[idx]
                face([u,v,(*v[:2],7.766),(*u[:2],7.766)],'brick')
                beam(u,v,.186,'alu',.253)
            for j in range(91):
                xn=-1+2*j/90
                def spot(u):
                    return ((10.089+u*5.82)*xn,-23.662*u-2.467*u*(1-xn*xn),zroof(u)+.018)
                beam(spot(a),spot(b),.024,'swimEdge',.042)
        for t in stations:
            p=profile(t)
            line([(x,y,zroof(t)+.086) for x,y in p],.11 if t!=.394 else .046,'alu',6)
        for j in [0,1]:
            t=j
            p=profile(t)
            strip([(x,y,8.184) for x,y in p],[(x,y,zroof(t)+.055) for x,y in p],'sandstone',smooth=True,flip=not t)
        band(foot,.309,8.695,'stone',8.33)
        part('门厅 · 竖窗与雨檐')
        for i in range(12):
            a=arc0[int(42*i/12)];b=arc0[int(42*(i+1)/12)]
            with edge(a,b) as L:
                if i in (4,5,6,7):window(L*.5,0,.437,L-.19,3.519,3,'door',.23)
                else:window(L*.5,0,1.827,L-.243,2.049,3,'alu')
                window(L*.5,0,5.531,L-.281,1.742,3,'white',.313)
                box(0,-.197,4.226,.146,.306,7.687,'brick')
        box(0,-26.968,4.211,11.812,3.021,.419,'stone')
        for x in span(-5.74,5.74,9):box(x,-26.884,4.484,.139,2.675,.148,'alu')
        box(0,-26.785,4.536,11.427,2.634,.072,'roofGlass')
        sign('箴 华 音 乐 厅',0,-26.32,5.076,6.59,.576,'gold',serif=True)
        stairs(0,-28.841,.129,11.577,3,.127,.438)
        for a,b in [(arc0[-1],(10.189,0)),((-10.189,0),arc0[0])]:
            with edge(a,b) as L:
                for i,x in enumerate(bays(.72,L-.835,7)):
                    window(x,0,1.77,1.036,5.676,1,'alu',.467,False)
                    if i in (0,6):downpipe(x+.666,0,.477,8.671)
        rect(-9.973,-1.85,9.973,.049,8.114,11.253,'brick')
def skywalk(points,w=4.632,h=4.67):
    # Continuous elevated concrete passage with open sides.
    p=soften(points,2)
    g=LineString(p).buffer(w*.5,cap_style=2,join_style=1)
    poly(g,h,'roofLight',h-.371,'cap')
    band(g,.193,h+.49,'stone',h)
    band(g.buffer(-.27),.29,h+.042,'gutter')
    poly(g,.17,'step',.037)
    L=LineString(p)
    for s in np.arange(.84,L.length,4.795):
        x,y=L.interpolate(s).coords[0]
        u,v=L.interpolate(min(L.length,s+.041)).coords[0]
        with local(x,y,0,atan2(v-y,u-x)):
            for k in (-1,1):
                box(0,k*(w*.5-.3),h*.478,.322,.329,h-.184,'stone')
                box(0,k*(w*.5-.3),h-.347,.437,.441,.197,'header')
            box(0,0,h-.369,.377,w,.324,'stone')
def drop():
    group('10 中心花园/水滴与碎心湖')
    part('水滴 · 抛光不锈钢')
    # The brightest three cusps (frames 124 at 4.938, 6.039, 7.691 and
    # 9.343 s). Backproject the asymmetric splash, not a repeated radial fan.
    import measure
    measure.survey()
    from scipy.interpolate import PchipInterpolator
    outline=[(213,171),(237,156),(257,167),(274,196),(289,204),(328,195),
             (357,183),(420,213),(420,253),(421,283),(444,266),(461,249),
             (479,264),(475,291),(452,282),(431,285),(428,314),(410,334),
             (379,371),(400,397),(385,419),(358,429),(357,446),(375,464),
             (349,491),(322,475),(330,445),(346,437),(331,411),(323,382),
             (305,359),(295,332),(269,343),(263,365),(246,388),(212,367),
             (221,324),(255,315),(276,307),(279,278),(263,268),(244,287),
             (219,265),(241,238),(255,242),(280,252),(290,222),(265,207),(231,212)]
    mat='polished'
    def splash(polyline,H):
        pts=measure.xyz(124,9.343,np.array(polyline)+[1110,660],H,2304)[:,:2]
        P=np.array(soften(pts.tolist(),2,True))
        if not Polygon(P).exterior.is_ccw:P=P[::-1]
        T=np.roll(P,-1,axis=0)-np.roll(P,1,axis=0)
        I=np.stack([-T[:,1],T[:,0]],axis=1)/np.linalg.norm(T,axis=1)[:,None]
        v=[];f=[];n=len(P)
        for j,(q,z) in enumerate([(.24,-.137),(.03,-.097),(0,-.053),(.06,-.024),(.21,-.006),(.346,0)]):
            for i,(x,y) in enumerate(P+q*I*H):
                v.append((x,y,H+z))
                a=j*n+i;b=j*n+(i+1)%n
                if j:f.append((a-n,b-n,b,a))
        raw(v,f,mat,True)
        poly(P+.346*H*I,H,mat)
        poly(P+.24*H*I,H-.134,mat,-.063)
    splash(outline,.221)
    splash([(470,319),(483,283),(506,289),(534,274),(552,302),(548,342),(501,334)],.159)
    splash([(185,410),(191,400),(222,407),(239,421),(222,417),(224,446),(212,442),(212,420)],.147)
    for x,y,r in [(-63.39,84.45,.123),(-60.30,85.2,.057),(-60.65,84.96,.092),(-63.6,86.43,.088),(-61.29,86.75,.082),(-63.58,85.64,.115)]:
        ball(x,y,.117,(r*1.41,r*.827,r*.89),mat,18,8)
    # Low, irregular lip meeting the larger droplet.
    a=ringpts(-61.967,85.564,.741,64)
    for j,(xp,yp) in enumerate(a):
        if j%5 or xp<-62.46:continue
        ball(xp,yp,.288,(.052,.052,.108),mat,12,8)
    curve=PchipInterpolator([0,.018,.061,.156,.257,.349,.501,.716,.923,1.],[.06,.401,.717,.945,1,.948,.785,.407,.096,.004])
    for i,(tx,ty,tz,base,r,dx,dy) in enumerate([(-61.85,85.44,2.741,.149,.763,-.121,.143),(-62.47,85.31,3.95,1.612,.525,-.064,-.021),(-61.23,86.03,2.48,.672,.378,-.035,.02)]):
        v=[];f=[];n=64
        for j,t in enumerate(np.linspace(.019,pi-.001,46)):
            u=.5-.5*cos(t);z=base+(tz-base)*u;R=curve(u)*r
            for k in range(n):
                a=k*TAU/n
                q=R*(1+.0051*sin(a*17+t*.64)+.0037*sin(a*11-t*2.3))
                v.append((tx+dx*(1.-u)+cos(a)*q,ty+dy*(1.-u)+sin(a)*q,z))
                a=j*n+k;b=j*n+(k+1)%n
                if j:f.append((a-n,b-n,b,a))
        f.extend([tuple(range(n-1,-1,-1)),tuple(range(45*n,46*n))])
        raw(v,f,mat,True)
def pond():
    part('碎心湖 · 自然岸线')
    poly(lake.buffer(.36),.061,'soil',-.076)
    poly(lake,.092,'pond',.03,'poolLip')
    for a in np.arange(0,lake.length,.85):
        p=lake.exterior.interpolate(a);q=rng.uniform(.293,.742)
        if a%4.59>3.78:continue
        stone(p.x,p.y,.099,q*.934,q*.75,q*rng.uniform(.442,.98),'stoneRock',int(a*173))
    part('湖上短桥与石栏')
    a,b=mapped(544747738)
    with edge(a,b) as L:
        for i in range(21):
            t=i/20
            u=-.744+t*(L+.929)
            z=.369+.438*sin(pi*t)
            box(u,0,z-.135,(L+.93)*.05+.032,2.38,.363,'step')
            if not i%2:
                for dy in [-1.074,1.074]:
                    box(u,dy,z+.363,.158,.161,.834,'stone')
                    box(u,dy,z+.825,.211,.211,.077,'header')
        for dy in [-1.074,1.074]:
            for h in [.237,.68]:
                line([(-.744+t*(L+.929),dy,.369+h+.438*sin(t*pi)) for t in span(0,1,21)],.059,'stone',6,square=True)
    part('荷叶')
    for x,y,r in [(-72.664,96.933,1.4),(-63.04,110.17,1.86),(-59,101.184,1.16)]:
        for i in range(41):
            a=rng.random()*TAU;rr=r*rng.random()**.5;u=x+rr*cos(a);v=y+rr*sin(a)
            if not lake.contains(Point(u,v)):continue
            poly([(u,v)]+arc(u,v,rng.uniform(.078,.231),a,a+TAU-.4,14),.108+rng.random()*.017,'leaf'+str(rng.choice([0,2,5,7])))
def walks():
    group('10 中心花园/步道与廊架')
    part('花园步道')
    # The edge alongside the water-drop lawn has individual stepping stones,
    # built in teaching.py. No continuous concrete footway under them.
    own=path2([(-67.6,69.493),(-59.2,75.948),(-55.51,79.563),(-54.311,82.46)],2.616)
    own=own.union(path2([(-66.293,69.842),(-67.034,73.157),(-55.074,82.979),(-54.741,83.336)],2.58))
    paved=paths.difference(own)
    poly(paved.buffer(.068),.189,'path',-.014,'granite')
    band(paved,.122,.206,'coping')
    part('连接实验楼的双向廊道')
    skywalk([(-107.221,143.261),(-87.616,143.771),(-75.311,142.204)],4.722,4.134)
    skywalk([(-74.241,140.078),(-65.36,137.73),(-51.755,132.31),(-40.773,124.462),(-33.112,115.25)],4.354,4.567)
    part('木格花架')
    with local(-95.096,85.378,0,.84):
        rect(-10.662,-2.286,10.651,2.381,.018,.216,'path')
        for u in span(-9.943,9.946,6):
            for v in [-1.727,1.727]:
                box(u,v,1.999,.27,.266,3.638,'stone')
                box(u,v,.441,.413,.411,.458,'coping')
            box(u,0,3.478,.134,4.692,.226,'wood')
        for v in [-1.727,1.727]:box(0,v,3.638,21.34,.197,.269,'wood')
        for u in span(-10.566,10.566,38):box(u,0,3.872,.142,4.554,.226,'wood')
    part('林下休憩处')
    x=-115.734;y=83.866
    for a,b in ringpts(x,y,1.927,8):
        tube(a,b,.033,2.934,.096,'wood',8)
    tube(x,y,.088,.267,2.391,'stone',8)
    tube(x,y,2.87,3.035,2.546,'ridge',8)
    tube(x,y,3.012,4.271,2.543,'tile',8,.057,smooth=False)
def build():
    auditorium();drop();pond();walks()
