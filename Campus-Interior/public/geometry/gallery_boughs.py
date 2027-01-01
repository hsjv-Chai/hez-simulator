# SPDX-License-Identifier: GPL-3.0-or-later
"""The low winter forks along the lakeside walk. Native deterministic geometry.

A single closed surface connects the old trunk, root flares and the main fork.
Sprays grow along woody axes. Nothing touches the original tree templates.
"""
from math import pi,sin,cos,tau
import random

import numpy as np
from mathutils import Vector
from gallery_bark import palette,WASH

# Eastward photo alignment, seed, fork pattern, lower stem diameter,
# first fork, height and twig density. All dimensions in metres.
TREES=[
 ('沿路近株', .478,723,0,.230,.730,4.52,.84),
 ('沿路中株', .651,361,1,.207,.697,4.31,.78),
 ('沿路远株',-.429,482,3,.194,.79,4.68,.53),
 ('汀步近株',-2.873,537,2,.238,.718,4.50,.83),
 ('东阶远株',-2.824,712,3,.196,.78,4.29,.63),
]
UP=Vector((0,0,1))
X=Vector((1,0,0))
def unit(v):return v.normalized()
def right(v):return unit(v.cross(X if abs(v.z)>.87 else UP))
def blend(a,b,t):return a*(1-t)+b*t

def trunk_paths(kind,rng):
    # Normalized lower trunk and large fork. X follows the corresponding
    # photograph to preserve the visible direction of the first lateral.
    main=[(0.,0.,-.066,.147),(.008,0.,.034,.129),(-.004,.009,.164,.113),
          (-.018,.016,.429,.103),(-.029,.015,.639,.102),(-.027,.013,.774,.118),(-.004,.027,.863,.099)]
    branch=[
       [(-.026,.018,.736,.085),(-.128,.051,1.021,.078),(-.182,.046,1.31,.067),(-.223,.061,1.47,.059),(-.343,.118,1.82,.054),(-.429,.159,2.24,.035)],
       [(-.028,.01,.762,.091),(.117,-.018,.973,.085),(.17,-.012,1.163,.072),(.194,-.046,1.351,.063),(.278,-.11,1.571,.061),(.341,-.133,1.839,.053),(.45,-.158,2.162,.034)],
       [(-.02,.022,.788,.074),(.008,.142,.967,.065),(.024,.268,1.215,.057),(.049,.351,1.594,.045),(.028,.38,1.81,.037),(-.034,.473,2.012,.027)],
       [(.18,-.029,1.32,.039),(.002,-.099,1.437,.03),(-.137,-.144,1.587,.025),(-.11,-.182,1.801,.017)],
       [(-.206,.06,1.431,.045),(-.313,-.033,1.543,.034),(-.486,-.148,1.672,.026),(-.69,-.25,1.842,.022)],
       [(.354,-.123,1.877,.044),(.48,-.054,1.955,.038),(.68,.002,2.015,.028),(.825,.054,2.114,.021)]
    ]
    if kind==1:
        branch[0]=[(-.028,.009,.699,.088),(-.157,.011,.888,.068),(-.418,.1,.989,.052),(-.709,.215,1.178,.044),(-.897,.273,1.369,.035),(-1.24,.311,1.68,.026)]
        branch[1]=[(-.03,.02,.751,.084),(.123,.066,.955,.076),(.33,.126,1.15,.057),(.687,.263,1.46,.041),(.967,.277,1.881,.026)]
        branch[3]=[(-.03,.007,.797,.06),(-.085,-.096,1.075,.056),(-.198,-.115,1.32,.043),(-.16,-.19,1.695,.037),(-.263,-.196,2.133,.023)]
        branch[4]=[(-.715,.216,1.18,.029),(-.846,.115,1.424,.024),(-.851,.122,1.731,.018)]
        branch[5]=[(.33,.126,1.15,.041),(.27,.211,1.412,.033),(.292,.122,1.729,.029),(.32,.029,1.973,.021)]
    if kind==3:
        branch[1]=[(-.017,.012,.728,.086),(.109,.042,.919,.076),(.322,.025,1.209,.066),(.44,.003,1.469,.051),(.686,.03,1.762,.045),(.92,-.009,2.011,.031)]
        branch[3]=[(-.027,.01,.78,.068),(-.12,-.208,1.082,.062),(-.182,-.373,1.304,.05),(-.25,-.533,1.459,.042),(-.4,-.604,1.511,.029)]
        branch[5]=[(.683,.03,1.754,.039),(.755,.23,1.922,.03),(.762,.378,2.12,.019)]
    # Compact bases retain the protrusions from old pruning cuts.
    scars=[((-.028,.016,.788,.067),(-.07,-.101,.856,.043)),
           ((-.014,.012,.689,.047),(.075,-.053,.73,.026))]
    if kind in (0,2):
        scars.extend([((.182,-.034,1.332,.043),(.293,-.048,1.376,.029)),
                      ((-.178,.057,1.291,.044),(-.182,-.016,1.339,.022)),
                      ((.302,-.117,1.721,.036),(.277,-.185,1.735,.025))])
    if kind==1:
        scars.extend([((.302,.121,1.147,.033),(.331,.051,1.187,.022)),
                      ((-.196,-.115,1.32,.036),(-.24,-.162,1.393,.026))])
    if kind==3:
        scars.extend([((.441,.002,1.472,.046),(.434,-.082,1.512,.031)),
                      ((-.202,.061,1.451,.049),(-.269,-.006,1.493,.033))])
    if kind==2:
        # The visible leader leans towards the viewer at the taped section.
        branch[0]=[(-.031,.015,.717,.095),(-.145,.029,.975,.092),
                   (-.259,.056,1.194,.083),(-.354,.073,1.477,.07),
                   (-.457,.081,1.881,.065),(-.594,.107,2.177,.042)]
        branch[1]=[(-.03,.01,.744,.093),(.137,-.061,.916,.079),
                   (.291,-.221,1.103,.076),(.398,-.359,1.318,.057),
                   (.509,-.513,1.683,.052),(.629,-.667,2.108,.037)]
        branch[2]=[(-.02,.022,.788,.072),(.147,.058,1.061,.056),
                   (.339,.037,1.312,.051),(.487,-.028,1.685,.041),
                   (.693,.027,1.974,.031),(.925,.102,2.231,.023)]
        branch[3]=[(.399,-.358,1.314,.036),(.272,-.39,1.479,.033),
                   (.235,-.462,1.659,.024),(.087,-.519,1.91,.021)]
        branch[4]=[(-.424,.073,1.886,.039),(-.57,.196,2.,.034),
                   (-.732,.405,2.102,.026),(-.913,.623,2.118,.022)]
        branch[5]=[(.522,-.516,1.685,.041),(.708,-.461,1.759,.032),
                   (.912,-.422,1.922,.025),(1.15,-.393,2.188,.022)]
        scars=[((-.018,.021,.766,.061),(-.097,-.076,.822,.044)),
               ((-.144,.028,.976,.064),(-.197,.134,1.024,.053)),
               ((-.161,.035,1.014,.045),(-.218,.099,1.07,.038)),
               ((-.251,.055,1.204,.039),(-.313,.003,1.221,.025)),
               ((-.42,.076,1.864,.053),(-.48,.156,1.925,.037)),
               ((.395,-.353,1.317,.037),(.382,-.421,1.376,.022))]
    roots=[]
    for i in range(7):
        t=i*tau/7+rng.uniform(-.25,.25)
        r=rng.uniform(.187,.375)
        roots.append([(0,0,rng.uniform(.051,.13),.079),(.122*cos(t),.122*sin(t),-.019+.044*sin(t+kind)+.013*sin(3*t+kind),.061),(r*cos(t),r*sin(t),-.078-.028*sin(t*3.),.024)])
    paths=[main]+branch+scars+roots
    sx=(1.,.91,1.025,1.04)[kind]
    sy=(.98,1.11,1.04,1.2)[kind]
    def vary(pt):
        x,y,z,r=pt
        a=sin(z*2.31+kind)*.023
        zz=z*(1 if kind==0 else (.92,1.13,1.09)[kind-1])
        return (x*sx+a*z*.63,y*sy+sin(zz*2.93+2*kind)*z*.021,zz,r*(1.,.96,1.09,.98)[kind])
    return [np.asarray([vary(p) for p in path],dtype=float) for path in paths],len(branch),len(scars)

def skin(paths,step,offset):
    # Surface nets on a narrow-band smooth union of tapered capsules.
    pts=np.vstack(paths)
    origin=pts[:,:3].min(0)-.222-step*np.asarray(offset)
    size=np.ceil((pts[:,:3].max(0)+.22-origin)/step).astype(int)
    field=np.full(size,.4,np.float32)
    for path in paths:
        pad=path[:,3].max()+.07
        a=np.maximum(0,np.floor((path[:,:3].min(0)-pad-origin)/step).astype(int))
        b=np.minimum(size,np.ceil((path[:,:3].max(0)+pad-origin)/step).astype(int)+1)
        block=tuple(slice(int(i),int(j)) for i,j in zip(a,b))
        ax=[np.arange(i,j,dtype='f')*step+v for i,j,v in zip(a,b,origin.astype('f'))]
        X,Y,Z=np.ix_(*ax)
        local=np.full(b-a,.4,np.float32)
        for p,q in zip(path[:-1].astype('f'),path[1:].astype('f')):
            v=q-p
            u=X-p[0];v1=Y-p[1];w=Z-p[2]
            t=np.clip((u*v[0]+v1*v[1]+w*v[2])/np.dot(v[:3],v[:3]),0.,1.)
            d=np.sqrt((u-t*v[0])**2+(v1-t*v[1])**2+(w-t*v[2])**2)-(p[3]+v[3]*t)
            np.minimum(local,d,out=local)
        old=field[block]
        k=min(.043,max(.012,path[0,3]*.37))
        field[block]=np.minimum(old,local)-np.maximum(k-np.abs(old-local),0)**2*(.25/k)
    near=np.where(np.abs(field)<.045)
    x,y,z=origin[:,None]+step*np.asarray(near)
    field[near]+=np.clip(1.35-z*.48,.29,1)*(
        .0028*np.sin(x*39+z*5)*np.sin(y*47-z*8)+.0017*np.sin(x*75+y*59+z*11)+.0009*np.sin(y*135-x*69+z*16))
    return contour(field,step,origin)


def contour(field,step,origin,euler=2):
    """Closed surface net of a signed scalar field with a margin of air."""
    size=np.asarray(field.shape)
    # A checkerboard face would give a non-manifold edge. Resolve it by
    # pulling the most central outside sample into the body at the crotch.
    for _ in range(6):
        fixed=0
        for k in range(3):
            g=np.moveaxis(field,k,-1)
            u=g<0
            check=(u[:-1,:-1]==u[1:,1:])&(u[1:,:-1]==u[:-1,1:])&(u[:-1,:-1]!=u[:-1,1:])
            for a,b,c in zip(*np.where(check)):
                q=g[a:a+2,b:b+2,c]
                i,j=np.unravel_index(np.argmin(np.where(q>=0,q,np.inf)),(2,2))
                q[i,j]=-step*.085
                fixed+=1
        if not fixed:break
    mask=field<0
    pp=[];cc=[]
    for k in range(3):
        l=(k+1)%3;m=(k+2)%3
        ijk=np.stack(np.where(np.diff(mask,axis=k)),axis=1)
        delta=np.eye(3,dtype=int)
        f=field[tuple(ijk.T)];g=field[tuple((ijk+delta[k]).T)]
        pos=ijk.astype(float)
        pos[:,k]+=f/(f-g)
        pp.append(pos)
        # In cyclic axes the winding is positive when first endpoint is inside.
        boxes=np.stack((ijk-delta[l]-delta[m],ijk-delta[m],ijk,ijk-delta[l]),axis=1)
        boxes[f>0]=boxes[f>0,::-1]
        cc.append(np.ravel_multi_index(tuple(boxes.transpose(2,0,1)),size))
    p=np.vstack(pp)
    index,inv=np.unique(np.vstack(cc).ravel(),return_inverse=True)
    faces=inv.reshape(-1,4)
    counts=np.bincount(inv)
    verts=np.column_stack([np.bincount(inv,np.repeat(row,4))/counts for row in p.T])
    edges=np.stack((faces.ravel(),np.roll(faces,-1,axis=1).ravel()),axis=1)
    if (np.unique(edges,axis=0).shape[0]!=len(edges) or
        len(index)-len(edges)//2+len(faces)!=euler):
        return None
    # Taubin relaxation evens out quads while retaining the silhouette.
    src,dst=edges.T
    for f in (.31,-.19,.28):
        lap=np.column_stack([np.bincount(src,row[dst])/counts for row in verts.T])
        verts=blend(verts,lap,f)
    return verts*step+origin,faces

class Mesh:
    def __init__(self,v,f):
        self.v=v.tolist()
        self.f=f.tolist()
        self.core=(len(v),len(f))
        self.mi=[0]*len(f)
        self.smooth=[True]*len(f)
        self.stems=0
        self.buds=0
        self.leaves=0
    def face(self,idx,slot=0,smooth=True):
        self.f.append(idx);self.mi.append(slot);self.smooth.append(smooth)
    def tube(self,path,rad,n,slot=1,cap=None,axis=None):
        offset=len(self.v)
        normal=right(unit(path[1]-path[0]))
        angles=[(cos(a*tau/n),sin(a*tau/n)) for a in range(n)]
        for i,(p,r) in enumerate(zip(path,rad)):
            tan=axis if axis is not None else unit(path[min(i+1,len(path)-1)]-path[max(i-1,0)])
            normal=unit(normal-tan*normal.dot(tan));other=tan.cross(normal)
            if cap is None:
                self.v.extend([tuple(p+(normal*x+other*y)*r) for x,y in angles])
            else:
                # Pruned ends are callused ovals with an uneven rolled lip.
                # Keep the same winding on the slightly sunken cut face.
                for k,(x,y) in enumerate(angles):
                    w=1.+.083*sin(k*tau*3/n+axis.z*23)+.026*cos(k*tau*7/n)
                    self.v.append(tuple(p+(normal*(x*.88)+other*y)*r*w
                                        +axis*(.073*x*r)))
            start=offset+i*n
            if not i:
                self.face(list(range(start+n-1,start-1,-1)),slot,False)
            else:
                for j in range(n):
                    a=start+j;b=start+(j+1)%n
                    self.face((a-n,b-n,b,a),slot)
        self.face(list(range(start,start+n)),cap if cap is not None else slot,False)
        self.stems+=1
    def leaf(self,root,axis,length,rank):
        # Folded lanceolate blade, a remnant near this year's tips.
        a=len(self.v);b=right(axis)
        normal=unit(axis.cross(b))
        span=length*.213
        self.v.extend([tuple(root),tuple(root+axis*(length*.135))])
        for t,w in ((.30,.71),(.54,1.),(.83,.55)):
            mid=root+axis*(length*t)-UP*(length*.27*t*t)
            self.v.extend([tuple(mid+span*(u*w*b+(.23*abs(u))*normal)) for u in (-1,0,1)])
        self.v.append(tuple(root+axis*length-UP*(length*.32)))
        for ids in ((0,1,2),(1,0,4),(1,3,2),(1,4,3),(2,3,6,5),(3,4,7,6),(5,6,9,8),(6,7,10,9),(8,9,11),(9,10,11)):
            self.face(tuple(a+i for i in ids),rank,False)
        self.leaves+=1

def twigs(mesh,paths,nfork,stub,rng,kind,detail):
    # A second random stream keeps the wood stable while tuning leaf loss.
    late=random.Random(3131+kind*71+round(detail*113.))
    # A fork starts on the preceding axis. Lower lateral, upright leader,
    # short spurs and some bare dead ends alternate instead of a radial spray.
    rr=rng.uniform
    def branch(p,d,length,r0,order):
        d=unit(d)
        n=(11,7,4,3)[order]
        sides=(8,5,4,3)[order]
        path=[p];rad=[r0]
        outward=unit(Vector((p.x,p.y,0)))
        target=unit(d*.82+outward*.22+UP*(.16 if order<2 else -.04))
        phase=rr(-pi,pi)
        for i in range(1,n+1):
            t=i/n
            lateral=unit(d.cross(UP)) if abs(d.z)<.999 else X
            heave=right(d)
            sway=sin(t*7.3+phase)*.082
            d=unit(d*.84+target*.16+UP*(.036 if order==0 else .004)+
                   lateral*(sway+rr(-.117,.117))+heave*rr(-.121,.12))
            path.append(path[-1]+d*(length/n*rr(.82,1.17)))
            rad.append(max(.00072,r0*(1.-.931*t)**.95*(1.+.05*sin(t*11+phase))))
        mesh.tube(path,rad,sides,0 if order<1 else 1)
        if order==1 and kind==2 and detail>.75 and late.random()<.098:
            lateral=right(d)
            for j in range(late.randint(4,8)):
                a=late.randint(1,n-1)
                at=path[a].lerp(path[a+1],late.uniform(.11,.94))
                phi=j*2.399
                tip=unit(lateral*cos(phi)+d.cross(lateral)*sin(phi)-UP*late.uniform(.16,.71))
                mesh.leaf(at,tip,late.uniform(.058,.092),late.choice((4,4,5)))
        # Buds and remnant leaves on a minority of terminal shoots.
        if order>=2:
            if rng.random()<.33*detail:
                size=rr(.0032,.0053)
                root=path[-1]-d*size*.69
                mesh.tube([root+d*(size*t) for t in (0.,1.16,2.51)],
                          [size*.34,size*.77,size*.164],4,3)
                mesh.buds+=1
            if rng.random()<(.052 if order==2 else .03)*detail:
                for j in range(rng.randint(1,3)):
                    i=rng.randint(max(1,n-2),n)
                    side=right(d)
                    axis=unit(d*rr(.22,.6)+side*((-1)**j)*rr(.42,.8)-UP*rr(.23,.84))
                    # Seat the petiole inside the terminal twig.
                    attach=path[i]-(path[i]-path[i-1]).normalized()*.0018
                    mesh.leaf(attach,axis,rr(.037,.076),rng.choice((4,5)))
            if order==3:return
        k=(7,4,2)[order]
        if order>=1 and rng.random()<.28:k-=1
        if order>=2 and rng.random()>.45*detail:return
        if order==1:k=max(2,round(k*detail))
        indices=sorted(rng.sample(range(1,n),min(n-1,k)))
        rot=rr(-pi,pi)
        for j,i in enumerate(indices):
            t=i/n
            forward=unit(path[i+1]-path[i-1])
            u=right(forward);v=forward.cross(u)
            rot+=rr(2.12,3.12)
            side=u*cos(rot)+v*sin(rot)
            spread=rr(.32,.83)+(.17 if order==2 else 0.)
            lateral=unit(forward*cos(spread)+side*sin(spread)+UP*rr(.04,.34))
            L=length*rr(.25,.68)*(1.18-t*.71)
            if order>0:L=min(L,(.69 if order==1 else .37))
            if L<.065:continue
            R=max(.00143,min(rad[i]*rr(.48,.84),L*rr(.011,.022)))
            branch(path[i],lateral,L,R,order+1)
    for j,stem in enumerate(paths[1:nfork+1]):
        stop=Vector(stem[-1,:3]);prev=Vector(stem[-2,:3])
        axis=unit(stop-prev);r=stem[-1,3]
        start=stop-axis*.064
        outward=unit(Vector((stop.x,stop.y,0)))
        direction=unit(axis*.63+UP*.37+outward*.13)
        for side in (-1,1):
            v=direction*rr(.79,1)+right(direction)*side*rr(.17,.61)+outward*.12
            if side<0:v+=UP*rr(-.24,.18)
            length=(rr(1.48,2.31) if j<3 else rr(1.18,1.88))
            branch(start,unit(v),length,r*(.84 if side>0 else .66),0)
    for s in paths[nfork+1:nfork+1+stub]:
        p,q=Vector(s[0,:3]),Vector(s[-1,:3])
        axis=unit(q-p);r=s[-1,3]
        mesh.tube([q+axis*(r*h) for h in (-.32,.106,.733,.88,.956,.922,.795)],
                  [r*k for k in (1.,1.016,.939,.867,.748,.612,.498)],20,0,2,axis)
    return mesh


def arm_wrap(mesh,arm):
    """The narrow, uneven light band on the near fork in 01347 and 01348."""
    from mathutils.bvhtree import BVHTree
    # Sample the existing bark. Embed the inner wall of the binding in the
    # trunk so it stays seated as the root and branch settle into position.
    shell=BVHTree.FromPolygons(mesh.v[:mesh.core[0]],mesh.f[:mesh.core[1]])
    p,q=Vector(arm[3,:3]),Vector(arm[4,:3])
    d=unit(q-p)
    center=p.lerp(q,.161)
    u=right(d);v=d.cross(u)
    section=((-30,-5),(-30,2),(-28,4),(-26,2),(-8,2),(-7.5,3),
             (-5,3),(-4,1.8),(18,1.8),(20,2.9),(23,2),(23,-5))
    start=len(mesh.v)
    slices=36
    for h,r in section:
        for k in range(slices):
            t=tau*k/slices
            n=u*cos(t)+v*sin(t)
            ripple=sin(t*4.)*.0016+sin(t*11.)*.00078
            # Higher edges and a folded return where the two ends overlap.
            seam=max(0.,cos(t-.994))**42
            root=center+d*(h*.001+sin(t+.47)*.011+ripple+seam*.002)
            point=shell.ray_cast(root,n,.178)[0]
            if point is None:raise ValueError('Missing bark under band')
            ridge=(seam*.0043 if r>0 else 0.)
            mesh.v.append(tuple(point+n*(r*.001+ripple*.44+ridge)))
    for i in range(len(section)):
        a=start+i*slices
        b=start+(i+1)%len(section)*slices
        for k in range(slices):
            j=(k+1)%slices
            mesh.face((a+k,a+j,b+j,b+k),6 if i in (1,2,3,4,7,8) else 7,i in (2,3,4,6,7,8))


def spur_sprays(mesh,stems,seed,kind,detail):
    # Bud spurs emerge along last year's wood. Most are bare, with a small
    # cluster of curled ochre leaves on just a few sheltered shoulders.
    rng=random.Random(seed+80931)
    rr=rng.uniform
    for j,stem in enumerate(stems):
        start=Vector(stem[-2,:3])
        forward=unit(Vector(stem[-1,:3])-start)
        across=unit(Vector((start.x,start.y,0.)))
        side=right(forward)
        for k in range(3 if detail>.7 else 2):
            t=(.19,.47,.81)[k]
            p=start.lerp(Vector(stem[-1,:3]),t)
            phi=k*2.39+j*1.178+rr(-.521,.438)
            radial=side*sin(phi)+forward.cross(side)*cos(phi)
            d=unit(forward*.36+across*.17+radial+UP*rr(.3,.88))
            span=rr(.152,.587)
            path=[p]
            for i in range(5):
                d=unit(d+side*rr(-.271,.166)+UP*rr(.024,.171))
                path.append(path[-1]+d*span*.2)
            r=rr(.0035,.008)
            mesh.tube(path,[r,r*.75,r*.64,r*.39,r*.25,.00082],4)
            for ix in (2,4):
                tip=path[ix]
                end=unit(d*.7+right(d)*rr(-1.,1.)+UP*.24)
                l=rr(.077,.256)
                q=tip+end*l*.51
                mesh.tube([tip,q,q+unit(end+UP*.21+side*.12)*l*.49],
                          [.0023,.00127,.00061],3)
            if (j*3+k+seed)%(3 if kind==2 else 5)==(1 if kind==2 else 0):
                count=rng.randint(3,7)+(2 if kind==2 else 0)
                for n in range(count):
                    p=path[2+n%3].lerp(path[3+n%3],rr(.27,.88))
                    q=2.399*n+phi
                    d=unit(Vector((cos(q),sin(q),rr(-1.08,.06))))
                    mesh.leaf(p,d,rr(.042,.093),rng.choice((4,4,5)))

def form(kind,seed,detail=1.,step=.021,wrap=False):
    rng=random.Random(seed)
    paths,forks,stubs=trunk_paths(kind,rng)
    for attempt in range(8):
        bias=np.mod(np.array([.13,.57,.77])+attempt*np.array([.68,.41,.27]),1)
        result=skin(paths,step,bias)
        if result is not None:break
    if result is None:raise ValueError('Ambiguous junctions '+str(kind))
    mesh=Mesh(*result)
    twigs(mesh,paths,forks,stubs,rng,kind,detail)
    if wrap:arm_wrap(mesh,paths[1])
    spur_sprays(mesh,paths[1:forks+1],seed,kind,detail)
    return mesh

def variant(i):
    if i<len(TREES):
        return TREES[i]
    from gallery_pond import TRUNKS
    if 8<=i<8+len(TRUNKS):
        return TRUNKS[i-8]
    from gallery_verge import CANOPIES
    n=8+len(TRUNKS)
    if n<=i<n+len(CANOPIES):
        return CANOPIES[i-n]
    # Additional winter trees keep stable labels and seeds if the sites expand.
    rng=random.Random(7189+i*347)
    return ('沿岸补株%02d'%(i+1),rng.uniform(-pi,pi),4100+97*i,i%4,
            rng.uniform(.18,.218),rng.uniform(.671,.97),rng.uniform(3.89,4.81),.54)


def install(st,arc,sites,offset=0):
    """Add individually editable trees. The first five correspond to TREES."""
    if not len(sites):
        return []
    mats=palette()
    planted=[]
    for i,site in enumerate(sites,offset):
        label,angle,seed,kind,diameter,fork,height,detail=variant(i)
        # The eighth plotted tree is very close to the curving drive. Turn
        # its low fork towards the bank, without moving the root.
        if i==7:angle+=tau*(172./360.)
        # Smaller voxels on the nearest pair of trunks. No external mesher.
        step=.019 if detail>.8 else (.022 if detail>.67 else .026)
        tree=form(kind,seed,detail,step,wrap=i==3)
        verts=np.asarray(tree.v)
        z=verts[:,2]
        z0=(1.,.92,1.13,1.09)[kind]*.745
        z1=float(z.max())
        z[:]=np.where(z<z0,z*(fork/z0),fork+(z-z0)*(height-fork)/(z1-z0))
        verts[:,:2]*=diameter/(.223*(1.,.96,1.09,.98)[kind])
        # The second trunk inclines towards the lake below its first fork.
        lean=(-.128,-.178,.119,.057,-.122)[i%5]
        verts[:,0]+=lean*np.tanh(z/.987)
        verts[:,1]+=.028*np.sin(z*2.317+kind)*np.tanh(z)
        if i>=8:
            crown=np.clip((z-fork)/(height-fork),0.,1.)
            z+=.328*np.sin(pi*crown)**2
        if i>=16:
            # The trees beside the music hall are grown in open ground.
            # Each photographed main fork has a different spread. Keep
            # continuous bark at the junction and broaden into the sky.
            run,across,tilt,twist=(
                (1.16,1.259,-.211,.074),(1.21,.948,.247,-.351),(.886,.967,.194,.072),
                (1.263,1.087,-.165,.341),(1.246,1.288,.144,.153),(1.394,1.547,-.289,-.244),
                (1.833,1.739,-.418,.163),(1.391,1.262,.296,-.288))[(i-16)%8]
            w=np.clip((z-fork+.269)/(height*.412),0.,1.)
            fade=w*w*(3.-2.*w)
            x,y=verts[:,:2].T.copy()
            c,s=np.cos(fade*twist),np.sin(fade*twist)
            verts[:,0]=(x*c-y*s)*(1.+(run-1.)*fade)+tilt*fade
            verts[:,1]=(x*s+y*c)*(1.+(across-1.)*fade)-.3*tilt*fade
            foot=np.clip((.442-z)/.44,0.,1.)**2
            verts[:,:2]*=(1.+foot*.186)[:,None]
            z-=.318*fade*(.5+.5*np.sin(3.55*np.arctan2(y,x)+.59*i))*crown
        if i==7:
            crown=np.clip((z-fork)/(height-fork),0.,1.)
            z+=.316*np.sin(pi*crown)**2
        if not np.isfinite(verts).all():
            raise ValueError('Non-finite winter tree geometry')
        # Build near the origin to retain precision on the smallest buds.
        tree.verts=verts.tolist()
        tree.faces=tree.f
        tree.indices=tree.mi
        tree.mats=mats
        ob=st.add('近树','低叉冬树·'+label,tree,(0.,0.,0.),angle=angle,
                  note=('V53 · 从木廊红坪往北，弧墙外草坡。' if i>=16 else
                        '01327、01348、01320、01322、01323、01328、01347。')+
                       '分叉、旧涂白和疏枝按冬态估建。树位、树种和树高待核。')
        ob.location=Vector(site)
        # Object-local paint retention, preserving instances of the winter
        # palette. The foreground tree on the right of 01347 has lost most.
        level=(.919,1.43,1.22,.046,1.59,1.21,.89,1.18)[i%8]
        if i>=8:
            # The foreground trunks on the later walk have new limewash.
            # Its nearly horizontal cutoff is lower than the first fork.
            level=(2.78,2.83,2.782,2.621,2.65,2.871,2.893,2.798)[(i-8)%8]
        wear=ob.data.attributes.new(name=WASH,type='FLOAT',domain='POINT')
        retain=np.full(len(verts),level,dtype='f')
        if i==3:
            corner=.39*verts[:,0]-.92*verts[:,1]
            retain+=.205*np.clip((corner-.057)*15.,0.,1.)**2
        wear.data.foreach_set('value',retain)
        ob['HZ2_连续树干面数']=tree.core[1]
        ob['HZ2_分枝与芽体']=tree.stems
        ob['HZ2_冬芽']=tree.buds
        ob['HZ2_残叶']=tree.leaves
        ob['HZ2_树高估计']=height
        planted.append(ob)
    return planted
