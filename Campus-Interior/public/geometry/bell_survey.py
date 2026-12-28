# SPDX-License-Identifier: GPL-3.0-or-later
"""The alumni bell in the forecourt, plus the two return windows behind it.

The survey fixes proportions to the original post pitch and does not move
the old datum to a map pin. Sculptural detail is approximate. All metres.
"""
from math import cos, sin, atan2, pi, sqrt, tau
from random import Random
from mathutils import Matrix, Vector
from kit import Shape, activate, d, material, park, scene
from east_bays import check, group, REFS
from bell_letters import GLYPHS

OLD='赤子之钟 · 铜钟与支架'
HIGH=('铝合金窗组.2520','铝合金窗组.2522')
KEY='J5·赤钟·'
WING='J5·达夫·'
PARTS=('放射石坪','地章与回纹','四段花带','三级柱础','立柱横梁与箍','双耳穿销',
       '龙钮','铜胎与内腔','凸弦与纹带','双面钟题','短柱与球头','四道垂链')
GLASS=('低翼南高窗','低翼东高窗','低翼压顶下双带')
DECK=.338
CX,CY=27.018858,137.648636
STEP=1.147
R0=3.271
YAW=atan2(1.116,.2644)
FRAME=Matrix.Translation((CX,CY,DECK)) @ Matrix.Rotation(YAW,4,'Z')
LIP=1.11
RIM=.559
# (height, radius) from the measured silhouette. The lower rim is open.
SIDE=((LIP,RIM),(1.124,.560),(1.142,.552),(1.34,.549),(1.59,.548),
      (1.79,.545),(1.97,.539),(2.10,.526),(2.23,.505),(2.35,.474),
      (2.424,.444),(2.468,.418),(2.48,.383))
BASES=((-1,-1),(1,-1),(1,1),(-1,1))

def polar(r,a,z):
    return (r*cos(a),r*sin(a),z)

def wheel(g,profile,tone,n=80,origin=(0,0,0),a=0.,arc=tau,curve=True):
    """Closed section spun about Z. Partial paving fans also get end caps."""
    loop=abs(arc-tau)<1e-6
    m=len(profile)
    dx,dy,dz=origin
    vv=[(dx+r*cos(a+arc*i/n),dy+r*sin(a+arc*i/n),dz+z)
        for i in range(n if loop else n+1) for r,z in profile]
    ff=[]
    smooth=[]
    for i in range(n):
        k=(i+1)%n if loop else i+1
        for j in range(m):
            q=(j+1)%m
            if curve and abs(profile[q][1]-profile[j][1])>1e-6:smooth.append(len(ff))
            ff.append((i*m+j,k*m+j,k*m+q,i*m+q))
    if not loop:
        ff.extend((tuple(range(m)),tuple(range(n*m+m-1,n*m-1,-1))))
    g.solid(vv,ff,tone,smooth)

def ball(g,c,r,tone,n=10,h=1.):
    u=Vector(c)
    vs=[tuple(u+Vector(polar(r*cos(pi*k/6),tau*j/n,r*h*sin(pi*k/6))))
        for k in (-2,-1,0,1,2) for j in range(n)]
    vs.extend((tuple(u-Vector((0,0,r*h))),tuple(u+Vector((0,0,r*h)))))
    fs=[]
    for i in range(n):
        j=(i+1)%n
        fs.extend(((5*n,j,i),(5*n+1,4*n+i,4*n+j)))
        for k in range(4):
            fs.append((k*n+i,k*n+j,k*n+n+j,k*n+n+i))
    g.solid(vs,fs,tone,range(len(fs)))

def height_r(z):
    for (za,ra),(zb,rb) in zip(SIDE,SIDE[1:]):
        if za<=z<=zb:return ra+(rb-ra)*(z-za)/(zb-za)
    raise ValueError(z)

def tube(g,path,r,tone,n=8):
    for a,b in zip(path,path[1:]):g.rod(a,b,r,tone,n)
    for p in path[1:-1]:ball(g,p,r,tone,n)

def ring(g,r,z,h,tone,n=80):
    wheel(g,[(r+h*cos(tau*i/8),z+h*sin(tau*i/8))for i in range(8)],tone,n)

def plinth(deck,seal,flowers):
    grey=material('赤钟·花岗石收边',(.23,.212,.185),.77)
    stones=[material('赤钟·放射石板'+str(i),rgb,.72)for i,rgb in enumerate(
        ((.49,.46,.392),(.334,.324,.296),(.405,.371,.32),(.45,.429,.395)))]
    bronze=material('赤钟·地章',(.129,.117,.085),.56,.59)
    edge=material('赤钟·地章起线',(.226,.202,.142),.43,.65)
    deck.rod((0,0,-.179),(0,0,-.041),R0,grey,128)
    # Mortar below the radial joints; the joints are not slots in the slab.
    deck.rod((0,0,-.042),(0,0,-.002),2.676,grey,128)
    wheel(deck,[(2.672,-.042),(R0-.007,-.042),(R0-.007,-.011),(2.672,-.011)],grey,128)
    def fan(a,b,low,high,r1,r2,mat,n=8,sh=deck):
        wheel(sh,[(r1,low),(r2,low),(r2,high),(r1,high)],mat,n,a=a,arc=b-a)
    for i in range(16):
        a=i*pi/8
        fan(a+.001,a+pi/8-.001,-.043,0.,.68,2.672,stones[i%4])
    for i in range(32):
        a=i*pi/16
        fan(a+.0006,a+pi/16-.0006,-.043,-.003,2.676,2.946,stones[2],4)
        fan(a+.0006,a+pi/16-.0006,-.043,-.010,2.951,R0,grey,4)
        # Bordered inlays. No guesses for the many individual names.
        fan(a+.012,a+pi/16-.012,-.004,.0005,2.71,2.915,bronze,4,seal)
        fan(a+.018,a+pi/16-.018,.0002,.001,2.725,2.90,stones[1],4,seal)
    seal.rod((0,0,-.044),(0,0,.003),.68,bronze,96)
    for r in (.572,.587,.661,.675):ring(seal,r,.003,.003,edge,96)
    for j in range(48):
        a=j*tau/48
        # Segmented incised key pattern on the medallion.
        for u,v,l,h in ((.006,.111,.599,.606),(.006,.018,.605,.647),
                        (.018,.095,.639,.647),(.084,.095,.620,.639),
                        (.046,.084,.619,.627)):
            fan(a+u,a+v,.002,.005,l,h,edge,2,seal)
    plant_beds(flowers)

def plant_beds(g):
    earth=material('赤钟·花带土',(.067,.042,.021),.95)
    leaves=[material('赤钟·花叶'+str(k),rgb,.83)for k,rgb in enumerate(
        ((.037,.101,.012),(.088,.169,.029),(.073,.128,.013)))]
    hues=[material('赤钟·时花'+str(k),rgb,.69)for k,rgb in enumerate(
        ((.84,.245,.016),(.82,.411,.031),(.599,.142,.017)))]
    rng=Random(715)
    for j in range(4):
        a=j*pi/2+.384
        span=pi/2-.768
        wheel(g,[(2.683,-.008),(3.151,-.008),(3.151,.042),(2.683,.042)],
              earth,18,a=a,arc=span)
        for i in range(15):
            angle=a+span*(i+.5)/15
            for row in range(3):
                t=angle+rng.uniform(-.012,.012)
                r=2.771+row*.145+rng.uniform(-.028,.028)
                z=rng.uniform(.084,.134)
                x,y,_=polar(r,t,z)
                ball(g,(x,y,z),rng.uniform(.093,.121),rng.choice(leaves),7,1.11)
                for k in range(2):
                    p=x+rng.uniform(-.05,.05),y+rng.uniform(-.05,.05),z+.111
                    g.rod((x,y,z),p,.005,leaves[2],5)
                    ball(g,p,rng.uniform(.022,.034),rng.choice(hues),6,.78)

def frame(foot,posts,sling,crown,bronze,edge):
    stone=material('赤钟·灰石圆础',(.158,.16,.14),.76)
    dark=material('赤钟·旧色立柱',(.078,.097,.094),.57,.52)
    coal=material('赤钟·旧色过梁',(.043,.048,.052),.54,.55)
    cuff=material('赤钟·包铜',(.314,.144,.064),.52,.66)
    brass=material('赤钟·吊耳',(.487,.356,.152),.47,.6)
    for x in (-STEP,STEP):
        for r,z,h in ((.353,0.,.16),(.282,.16,.145),(.203,.305,.138)):
            foot.rod((x,0,z-.004),(x,0,z+h-.018),r,stone,40)
            foot.rod((x,0,z+h-.018),(x,0,z+h),r,stone,40,r-.014)
        posts.box(x,0,1.753,.215,.215,2.626,dark)
        posts.box(x,0,3.14,.259,.278,.28,cuff)
        for sx in (-1,1):
            posts.box(x+sx*.116,0,3.14,.022,.29,.285,cuff)
    posts.box(0,0,3.14,2.25,.204,.218,coal)
    for y in (-.125,.125):
        sling.box(0,y,2.897,.092,.06,.303,brass)
        sling.rod((0,y-.031,2.751),(0,y+.031,2.751),.046,brass,24)
    sling.rod((0,-.177,2.751),(0,.177,2.751),.027,cuff,16)
    for y in (-.18,.18):ball(sling,(0,y,2.751),.033,cuff,12)
    # Two separate low relief beasts over the shoulder. The central loop
    # fits around the transverse pin. Only the photographed profile is known.
    crown.rod((0,0,2.468),(0,0,2.505),.285,bronze,56,.253)
    for s in (-1,1):
        def draw(points,r,mat=bronze,y=0.):
            tube(crown,[(s*x,y,z)for x,z in points],r,mat,10)
        draw([(.245,2.475),(.193,2.547),(.15,2.553),(.105,2.581),
              (.084,2.632),(.111,2.671),(.073,2.705),(.035,2.697)],.039)
        draw([(.164,2.531),(.198,2.585),(.25,2.563),(.291,2.492),(.336,2.488),
              (.34,2.53)],.014,edge)
        draw([(.11,2.653),(.139,2.724),(.125,2.752)],.012,edge)
        draw([(.058,2.685),(.021,2.669),(.015,2.677)],.015,edge)
        for j in (-1,1):
            draw([(.15,2.557),(.103,2.529),(.078,2.481)],.023,bronze,j*.05)
            draw([(.171,2.552),(.216,2.518),(.202,2.477)],.021,bronze,j*.05)
            draw([(.084,2.684),(.111,2.706),(.147,2.693)],.012,edge,j*.032)
            ball(crown,(s*.067,j*.034,2.704),.01,edge,8)
            draw([(.223,2.529),(.21,2.547),(.18,2.574),(.151,2.57),
                  (.119,2.58),(.092,2.609)],.008,edge,j*.032)
    start=len(crown.verts)
    wheel(crown,[(.05+.017*cos(tau*j/12),.017*sin(tau*j/12))for j in range(12)],edge,32)
    rot=Matrix.Rotation(pi/2,3,'X')
    for i in range(start,len(crown.verts)):
        crown.verts[i]=tuple(rot@Vector(crown.verts[i])+Vector((0.,0.,2.751)))

def inscription(g,front,tone,edge):
    # Keep the photographed title vertical on the two opposite faces.
    def at(x,z,amount):
        r=height_r(z)+amount
        return (front*x,-front*sqrt(r*r-x*x),z)
    def strip(x0,x1,z0,z1):
        corners=((x0,z0),(x1,z0),(x1,z1),(x0,z1))
        g.shell(*[[at(x,z,dz)for x,z in corners]for dz in (-.003,.012)],edge)
    for x in (-.151,.151):
        for j in range(6):strip(x-.004,x+.004,1.721+.103*j,1.824+.103*j)
    for z in (1.721,2.339):
        for i in range(10):strip(-.155+.031*i,-.124+.031*i,z-.004,z+.004)
    for j,c in enumerate('赤子之鐘'):
        z0=2.254-.149*j
        for pts,outline,triangles in GLYPHS[c]:
            n=len(pts)
            coords=[(.000133*p,z0+.000133*q)for p,q in pts]
            vs=[at(x,z,t)for t in (-.002,.009) for x,z in coords]
            fs=[(l,r,r+n,l+n)for l,r in outline]
            for a,b,cx in triangles:fs.extend(((cx,b,a),(a+n,b+n,cx+n)))
            g.solid(vs,fs,tone)

def tracery(g,path,tone,width=.0035):
    """Round relief following an unwrapped (angle,height) path."""
    n=6
    vs=[]
    for j,(a,z) in enumerate(path):
        p,q=path[max(j-1,0)],path[min(j+1,len(path)-1)]
        r=height_r(z)
        tangent=Vector(((q[0]-p[0])*r,q[1]-p[1])).normalized()
        for k in range(n):
            b=tau*k/n
            h=width*cos(b)
            vs.append(polar(r+.0014+width*sin(b),a-h*tangent.y/r,z+h*tangent.x))
    fs=[]
    for j in range(len(path)-1):
        for i in range(n):
            x,y=j*n+i,j*n+(i+1)%n
            fs.append((x,y,y+n,x+n))
    fs.extend((tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))))
    g.solid(vs,fs,tone,range(len(fs)-2))

def blossoms(g,z,cells,tone):
    for angle in cells:
        r=height_r(z)
        def petal(t):
            w=.016+.0056*cos(5*t)
            return (angle+cos(t)*w/r,z+sin(t)*w)
        tracery(g,[petal(tau*j/30)for j in range(31)],tone,.0031)
        ball(g,polar(r+.002,angle,z),.0052,tone,6)

def scrolls(g,start,z,tone):
    # Two registers of undulating stems and paired inward curling leaves.
    pitch=(pi-.668)/6
    for side in (-1,1):
        def arc(t,off=0.):
            return (start+.334+pitch*t,z+.033*side*sin(tau*t)+off)
        tracery(g,[arc(j/14)for j in range(85)],tone,.0038)
        for i in range(6):
            phase=.25 if side==1 else .75
            pts=[]
            for j in range(16):
                t=j*.316
                r=.021*(1-j/22)
                pts.append((start+.334+pitch*(i+phase)+r*sin(t)/height_r(z),
                            z+side*.012+r*cos(t)))
            tracery(g,pts,tone,.0031)

def casting(bell,ribs,words,bronze,edge):
    # One continuous return from the flared lip to the underside of the cap.
    outer=[(r,z)for z,r in SIDE]
    inside=[(r-.041,z)for z,r in reversed(SIDE[:-2])]
    wheel(bell,outer+[(.013,2.48),(.013,2.423)]+inside,bronze,96)
    bell.rod((0,0,2.423),(0,0,2.48),.014,bronze,16)
    for z in (1.136,1.593,1.681,2.347,2.402,2.462):
        ring(ribs,height_r(z),z,.009,edge,96)
    for z in (1.636,2.374):blossoms(ribs,z,[tau*j/24 for j in range(24)],edge)
    for j in range(2):
        angle=pi*j-pi/2
        inscription(words,(-1)**j,edge,bronze)
        for z in (1.724,1.848,1.958,2.057,2.191):
            r=height_r(z)
            gap=.316
            wheel(ribs,[(r-.004,z-.008),(r+.008,z-.006),(r+.008,z+.006),(r-.004,z+.008)],
                  edge,44,a=angle+gap,arc=pi-gap*2)
        blossoms(ribs,1.9,[angle+.34+(i+.5)*(pi-.68)/10 for i in range(10)],edge)
        for z in (1.786,2.121):scrolls(ribs,angle,z,edge)

def link(g,p,t,b,r,l,metal):
    # Oval links on alternating local planes along the drape.
    w=t.cross(b).normalized()
    ns,n=12,5
    vv=[]
    for i in range(ns):
        u=tau*i/ns
        c=p+t*(l*cos(u))+b*(r*sin(u))
        a=(t*(r*cos(u))+b*(l*sin(u))).normalized()
        for j in range(n):vv.append(tuple(c+.0026*(a*cos(tau*j/n)+w*sin(tau*j/n))))
    ff=[]
    for i in range(ns):
        x,y=i*n,((i+1)%ns)*n
        for j in range(n):
            k=(j+1)%n
            ff.append((x+j,y+j,y+k,x+k))
    g.solid(vv,ff,metal,range(ns*n))

def rail(stubs,chains):
    iron=material('赤钟·护链',(.081,.084,.079),.54,.63)
    grey=material('赤钟·链座',(.268,.238,.192),.74)
    corners=[Vector((x*.635,y*.675,.605))for x,y in BASES]
    for p in corners:
        x,y=p.x,p.y
        stubs.rod((x,y,0.),(x,y,.046),.157,grey,24,.145)
        stubs.rod((x,y,.046),(x,y,.105),.145,grey,24,.062)
        stubs.rod((x,y,.099),(x,y,.684),.028,iron,14)
        for z,r in ((.125,.041),(.169,.036),(.603,.049),(.651,.042)):
            stubs.rod((x,y,z-.011),(x,y,z+.011),r,iron,16)
        ball(stubs,(x,y,.692),.044,iron,14)
    nlinks=0
    for p,q in zip(corners,corners[1:]+corners[:1]):
        w=(q-p).cross(Vector((0,0,1))).normalized()
        def at(u):return p+(q-p)*u-Vector((0.,0.,1.22*u*(1-u)))
        n=round((p-q).length/.032)
        for i in range(n):
            t=(i+.5)/n
            stride=at((i+1)/n)-at(i/n)
            axis=stride.normalized()
            b=w if i%2 else axis.cross(w)
            link(chains,at(t),axis,b,.009,stride.length*.5+.0042,iron)
            nlinks+=1
    return nlinks

def wing(south,east,bands):
    # The other, recessed, tall light is partly obscured; keep it unchanged.
    pale=material('赤钟·银白窗梃',(.634,.675,.659),.38,.29)
    dark=material('赤钟·框内阴影',(.028,.031,.034),.66)
    for g in (south,east):
        g.box(0,.001,0,1.526,.076,.796,dark)
        for s in (-1,1):
            g.box(.717*s,-.044,0,.048,.108,.737,pale)
            g.box(0,-.044,.343*s,1.403,.108,.051,pale)
            g.box(.359*s,-.054,0,.674,.038,.648,'推窗·绿灰'if s==1 else'幕墙·蓝灰')
            g.box(.016*s,-.066,0,.026,.074,.641,pale)
        g.box(0,-.089,0,.008,.018,.64,dark)
        g.box(0,-.067,-.4,1.571,.145,.042,'石灰岩·浅米')
        g.box(0,-.054,.406,1.566,.149,.037,'石灰岩·浅米')
        g.box(0,-.074,-.293,1.42,.073,.023,pale)
    trim=material('赤钟·浅灰檐板',(.452,.45,.405),.71)
    for z,h in ((9.58,.312),(10.045,.514)):
        bands.box(13.417,150.03,z,.054,4.678,h,trim)
        bands.box(10.193,147.694,z,6.394,.045,h,trim)
    # Close the shallow return under the pilaster so the fascia sits on it.
    bands.box(13.372,150.033,9.53,.098,4.655,.268,'石灰岩·浅米')
    bands.box(10.186,147.716,9.53,6.393,.032,.268,'石灰岩·浅米')

def live(o):
    return {s.name[:2]for s in o.users_scene}.difference(REFS)

def replace(src,names,geos,frames,tag):
    ids=live(src)
    original=sorted(s.name[:2]for s in src.users_scene if s.name[:2]in REFS)
    col=group('J5 · 赤钟 | '+tag,ids)
    for name,g,matrix in zip(names,geos,frames,strict=True):
        obj=g.finish(name,src,(0.,0.,0.))
        for c in list(obj.users_collection):c.objects.unlink(obj)
        col.objects.link(obj)
        obj.matrix_basis=matrix
        obj['HZ2_来源']='多向实景对读 · 沿用原轴位，比例估计'
    src['HZ2_沿用场景']=' '.join(sorted(ids))
    src['HZ2_原件场景']=' '.join(original)
    park(src,'J5旧 · 赤钟与低翼')
    if original:group('J5旧 · 赤钟原件 | '+tag,original).objects.link(src)

def apply():
    activate('01')
    pack=[Shape()for _ in PARTS]
    bronze=material('赤钟·青铜胎',(.093,.107,.103),.53,.64)
    edge=material('赤钟·铜胎凸纹',(.163,.168,.145),.48,.65)
    plinth(*pack[:3])
    frame(*pack[3:7],bronze,edge)
    casting(*pack[7:10],bronze,edge)
    count=rail(*pack[10:])
    south,east,bands=Shape(),Shape(),Shape()
    wing(south,east,bands)
    old=d.objects[OLD]
    check((old.matrix_world.translation.xy-Vector((CX,CY))).length<.0001,'Bell datum')
    replace(old,[KEY+x for x in PARTS],pack,[FRAME]*len(pack),'广场')
    replace(d.objects[HIGH[0]],[WING+GLASS[0]],[south],
            [Matrix.Translation((9.566,147.755,8.645))],'南窗')
    replace(d.objects[HIGH[1]],[WING+x for x in GLASS[1:]],[east,bands],
            [Matrix.Translation((13.243,151.025,8.64))@Matrix.Rotation(pi/2,4,'Z'),
             Matrix.Identity(4)],'东窗')
    return dict(objects=len(PARTS)+len(GLASS),links=count,retired=[OLD,*HIGH],
                checks=verify())

def verify():
    activate('01')
    def links(source,names):
        old=d.objects[source]
        ids=set(old['HZ2_沿用场景'].split())
        check({s.name[:2]for s in old.users_scene}==set(old['HZ2_原件场景'].split()),source)
        check({'01','31'}<=ids and not ids.intersection(REFS),'Live views '+source)
        for n in names:
            obj=d.objects[n]
            check(obj.name in scene('31').objects and {s.name[:2]for s in obj.users_scene}==ids,n)
            check(obj.parent==old.parent,'Parent '+n)
        return sorted(ids)
    views=links(OLD,[KEY+x for x in PARTS])
    links(HIGH[0],[WING+GLASS[0]])
    windows=links(HIGH[1],[WING+x for x in GLASS[1:]])
    objs=[d.objects[KEY+x]for x in PARTS]
    deck,seal,beds,foot,posts,sling,crown,bell,ribs,title,guards,chains=objs
    for o in objs:
        for v in ((0,0,0),(1,0,0)):
            pt=Vector(v)
            check((o.matrix_world@pt-FRAME@pt).length<.0001,'Bell transform '+o.name)
    count=0
    def probe(o,p,dir,expected=True,far=6.):
        nonlocal count
        hit,xyz,_,_=o.ray_cast(Vector(p),Vector(dir),distance=far)
        check(hit==expected,('Probe',o.name,p,dir))
        count+=1
        return xyz
    def top(o,x,y,tol,from_z=4.):
        z=probe(o,(x,y,from_z),(0,0,-1)).z
        check(abs(z-tol)<.003,(o.name,x,y,z,tol))
    top(seal,0,0,.003)
    for i in (-1,1):
        x=STEP*i
        top(posts,x,0,3.28)
        for y in (-.13,0,.13):top(deck,x,y,0)
        for off,z in ((.31,.16),(.238,.305),(.141,.443)):top(foot,x,off,z)
        for z in (.46,1.2,2.76,3.14):
            probe(posts,(x,-1.,z),(0,1,0))
        for z in (1.60,1.88,2.21,2.398):
            q=probe(bell,(0,i,z),(0,-i,0))
            check(abs(abs(q.y)-height_r(z))<.0005,'Bell profile')
        probe(title,(0,i,2.339),(0,-i,0),far=.66)
        probe(sling,(0,i,2.751),(0,-i,0))
    for a in range(24):
        theta=a*pi/12
        probe(bell,polar(.42,theta,.71),(0,0,1),False,.72)
        probe(bell,polar(.538,theta,.71),(0,0,1),True,.45)
        check(abs(probe(bell,polar(.252,theta,.75),(0,0,1)).z-2.423)<.005,'Bell cap')
    for x,y in BASES:
        top(guards,x*.635,y*.675,.736)
        top(deck,x*.635,y*.675,0)
        probe(beds,(2.04*x,2.04*y,.9),(0,0,-1))
    for a in range(4):
        probe(beds,polar(2.84,a*pi/2,1.),(0,0,-1),False)
    low=min(v.co.z for v in chains.data.vertices)
    check(.26<low<.31,'Chain sag')
    for label in GLASS[:2]:
        window=d.objects[WING+label]
        for x in (-.72,-.33,-.016,0.,.016,.33,.72):
            hit=probe(window,(x,-1.,.05),(0,1,0))
            check((hit.y<-.09)==(abs(x)<.02 or abs(x)>.7),'Double casement')
        for x,z in ((0,-1.),(.889,0),(-.9,.2),(0,.6)):
            probe(window,(x,-1.,z),(0,1,0),False)
    return dict(bell_views=views,wing_views=windows,rays=count,platform_diameter_m=2*R0,
                post_spacing_m=2*STEP,frame_top_m=3.28,lip_m=LIP,bell_opening_m=round(2*(RIM-.041),3),
                chain_min_m=round(low,4),stanchions=4,planting_arcs=4,paired_high_windows=2)
