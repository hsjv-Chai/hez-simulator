"""Geometry functions for the Binjiang survey model. Input axes are east,
north, up, in the coordinate space of metric0 before track scale adjustment.
All vertex and object translations are rescaled to metres at export.
"""
import os,sys,math,json,random,contextlib
from math import sin,cos,pi,atan2,hypot,sqrt,radians
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon,LineString,Point,box as bounds,MultiPolygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
import mapbox_earcut as earcut
root=Path(__file__).resolve().parent.parent
ref=root/'reference'
calib=json.loads((ref/'calibration.json').read_text())
S=calib['units_to_m']
TAU=2*pi
rng=random.Random(20041899)
scene=dict(objects=[],meshes=[],labels=[],cameras=[],scale=S)
blocks={};parts={}
path='';active=None
# Transform basis (x,y,z,cos,sin,scale)
xf=(0,0,0,1,0,1)
def pos(x,y,z=0):
    X,Y,Z,c,s,q=xf
    return X+q*(x*c-y*s),Y+q*(y*c+x*s),Z+q*z
@contextlib.contextmanager
def local(x=0,y=0,z=0,angle=0,scale=1):
    """Heading in radians. Front of the local model looks towards local -Y."""
    global xf
    old=xf
    a=angle+atan2(xf[4],xf[3])
    xf=(*pos(x,y,z),cos(a),sin(a),scale*xf[5])
    try: yield
    finally:xf=old
@contextlib.contextmanager
def edge(a,b,z=0):
    dx=b[0]-a[0];dy=b[1]-a[1]
    with local(*a,z,atan2(dy,dx)):yield hypot(dx,dy)
def group(p):
    global path,active
    path=p
    active=None
def part(name,**options):
    global active
    k=path+'/'+name
    if k not in blocks:
        blocks[k]=Mesh(name)
        instance(k,name,at_origin=True,**options)
    active=blocks[k]
    return active
def instance(k,name=None,x=0,y=0,z=0,angle=0,scale=1,at_origin=False,**options):
    if isinstance(scale,(float,int,np.number)):scale=[scale]*3
    loc=(0,0,0) if at_origin else pos(x,y,z)
    angle=angle if at_origin else angle+atan2(xf[4],xf[3])
    q=1 if at_origin else xf[5]
    scene['objects'].append(dict(mesh=k,path=path,name=name or k,p=[S*t for t in loc],angle=angle,scale=[q*t for t in scale],**options))
def asset(k,make):
    global xf,active
    if k in blocks:return k
    old=active,xf
    active=blocks[k]=Mesh(k)
    xf=(0,0,0,1,0,1)
    try:make()
    finally:active,xf=old
    return k
def sign(words,x,y,z,width,height,mat='gold',angle=0,depth=.035,bold=False,serif=False):
    p=[S*t for t in pos(x,y,z)]
    f=xf[5]*S
    scene['labels'].append(dict(path=path,text=words,p=p,w=width*f,h=height*f,angle=atan2(xf[4],xf[3])+angle,mat=mat,depth=depth*f,bold=bold,serif=serif))
class Mesh:
    def __init__(self,name):
        self.name=name
        self.verts=[];self.counts=[];self.index=[];self.mats={};self.matids=[];self.smooth=[]
    def material(self,mat):
        return self.mats.setdefault(mat,len(self.mats))
    def add(self,verts,faces,mat,smooth=False):
        start=len(self.verts)
        X,Y,Z,c,s,q=xf
        if xf==(0,0,0,1,0,1):self.verts.extend(verts)
        else:self.verts.extend((X+q*(x*c-y*s),Y+q*(x*s+y*c),Z+q*z) for x,y,z in verts)
        multi=not isinstance(mat,str)
        if not multi:idx=self.material(mat)
        for i,f in enumerate(faces):
            self.counts.append(len(f))
            self.index.extend(start+v for v in f)
            self.matids.append(self.material(mat[i]) if multi else idx)
            self.smooth.append(smooth[i] if isinstance(smooth,(tuple,list)) else smooth)
def raw(verts,faces,mat,smooth=False):active.add(verts,faces,mat,smooth)
def face(verts,mat,smooth=False):raw(verts,[range(len(verts))],mat,smooth)
BOXF=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def rect(a,b,c,d,low,high,mat):
    if a>c:a,c=c,a
    if b>d:b,d=d,b
    if low>high:low,high=high,low
    if min(c-a,d-b,high-low)<.00001:return
    raw(((a,b,low),(c,b,low),(c,d,low),(a,d,low),(a,b,high),(c,b,high),(c,d,high),(a,d,high)),BOXF,mat)
def box(x,y,z,w,d,h,mat):
    a=w*.5;b=d*.5;c=h*.5
    rect(x-a,y-b,x+a,y+b,z-c,z+c,mat)
def panel(a,b,c,d,z,mat):
    face(((a,b,z),(c,b,z),(c,d,z),(a,d,z)),mat)
def ringpts(x,y,r,n=32,theta=0,span=TAU,close=False):
    rx,ry=(r,r) if isinstance(r,(float,int,np.number)) else r
    return [(x+rx*cos(theta+span*i/n),y+ry*sin(theta+span*i/n)) for i in range(n+int(close))]
def tube(x,y,z1,z2,r,mat,n=24,r2=None,theta=0,top=True,bottom=True,smooth=True):
    r2=r if r2 is None else r2
    v=[(i,j,z) for rad,z in [(r,z1),(r2,z2)] for i,j in ringpts(x,y,rad,n,theta)]
    f=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)];s=[smooth]*n
    if top:f.append(tuple(range(n,n*2)));s.append(False)
    if bottom:f.append(tuple(reversed(range(n))));s.append(False)
    raw(v,f,mat,s)
def cross(u,v):
    a,b,c=u;d,e,f=v
    return b*f-c*e,c*d-a*f,a*e-b*d
def norm(v):
    m=sqrt(sum(x*x for x in v)) or 1.
    return tuple(x/m for x in v)
def beam(a,b,w,mat,depth=None):
    x,y,z=a;X,Y,Z=b
    dx,dy,dz=X-x,Y-y,Z-z
    l=hypot(dx,dy)
    if l<1e-6:
        box(x,y,(z+Z)*.5,w,depth or w,abs(dz),mat)
        return
    h=atan2(dy,dx);inv=1/hypot(l,dz)
    j=-dz*inv*(depth or w)*.5;k=l*inv*(depth or w)*.5
    with local(x,y,z,h):
        v=[(u+s*j,t*w*.5,v+s*k) for s in (-1,1) for u,t,v in [(0,-1,0),(l,-1,dz),(l,1,dz),(0,1,0)]]
        raw(v,BOXF,mat)
def rod(a,b,r,mat,n=8,r2=None,caps=False,smooth=True):
    if r2 is None:r2=r
    A,B,C=(e-d for d,e in zip(a,b))
    if A*A+B*B+C*C<1.e-11:return
    if abs(A)+abs(B)<1.e-6 and C>0:
        tube(a[0],a[1],a[2],b[2],r,mat,n,r2,top=caps,bottom=caps,smooth=smooth);return
    u=norm((A,B,C))
    s=norm(cross((0,0,1) if abs(u[2])<.97 else (1,0,0),u))
    t=cross(u,s)
    v=[]
    for (x,y,z),rad in [(a,r),(b,r2)]:
        for i in range(n):
            ca=rad*cos(i*TAU/n);sa=rad*sin(i*TAU/n)
            v.append((x+s[0]*ca+t[0]*sa,y+s[1]*ca+t[1]*sa,z+s[2]*ca+t[2]*sa))
    fs=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    if caps:fs.extend([list(reversed(range(n))),list(range(n,n*2))])
    raw(v,fs,mat,[smooth]*n+[False,False])
def line(path,r,mat,n=8,closed=False,square=False):
    for a,b in zip(path,path[1:]+path[:int(closed)]):
        if square:beam(a,b,r*2,mat)
        else:rod(a,b,r,mat,n)
def lathe(x,y,profile,mat,n=32,smooth=True,wrap=False):
    pts=[(x+cos(i*TAU/n)*r,y+sin(i*TAU/n)*r,z) for r,z in profile for i in range(n)]
    f=[];m=[]
    for j in range(len(profile)-int(not wrap)):
        for i in range(n):
            a=j*n+i;b=j*n+(i+1)%n
            f.append((a,b,(b+n)%len(pts),(a+n)%len(pts)))
            m.append(mat if isinstance(mat,str) else mat[j])
    raw(pts,f,m,smooth)
def ball(x,y,z,rad,mat,n=12,l=8,smooth=True):
    rx,ry,rz=(rad,rad,rad) if isinstance(rad,(int,float,np.number)) else rad
    v=[(x,y,z-rz)]
    for j in range(1,l):
        a=pi*(j/l-.5);r=cos(a)
        v.extend((i,k,z+rz*sin(a)) for i,k in ringpts(x,y,(r*rx,r*ry),n))
    last=len(v);v.append((x,y,z+rz))
    fs=[]
    for i in range(n):
        a=i+1;b=(i+1)%n+1
        fs.append((0,b,a))
        for j in range(1,l-1):
            fs.append((a,b,b+n,a+n));a+=n;b+=n
        fs.append((a,b,last))
    raw(v,fs,mat,smooth)
def strip(a,b,mat,closed=False,smooth=False,flip=False):
    p=len(a)
    if p<2 or p!=len(b):raise ValueError((p,len(b)))
    fs=[(i,(i+1)%p,(i+1)%p+p,i+p) for i in range(p-int(not closed))]
    if flip:fs=[f[::-1] for f in fs]
    raw(list(a)+list(b),fs,mat,smooth)
def ribbon(path,width,z,mat,closed=False):
    a=[];b=[]
    for i,(x,y) in enumerate(path):
        left=path[i-1 if i or closed else 0]
        right=path[(i+1)%len(path) if i+1<len(path) or closed else -1]
        dx=right[0]-left[0];dy=right[1]-left[1]
        s=width*.5/(hypot(dx,dy) or .01)
        a.append((x+dy*s,y-dx*s,z));b.append((x-dy*s,y+dx*s,z))
    strip(a,b,mat,closed)
def arc(x,y,r,a,b,n=32):return ringpts(x,y,r,n,a,b-a,True)
def circle(x,y,r,z,width,mat,n=64):
    ribbon(ringpts(x,y,r,n),width,z,mat,True)
def poly(geom,z,mat,z0=None,side=None):
    if isinstance(geom,(list,tuple,np.ndarray)):geom=Polygon(geom)
    if geom.is_empty:return
    if geom.geom_type in ['GeometryCollection','MultiPolygon']:
        for g in geom.geoms:poly(g,z,mat,z0,side)
        return
    if geom.geom_type!='Polygon' or geom.area<.000005:return
    if not geom.is_valid:
        return poly(geom.buffer(0),z,mat,z0,side)
    geom=orient(geom,sign=1)
    loops=[list(q.coords)[:-1] for q in [geom.exterior,*geom.interiors]]
    p=np.concatenate(loops)
    e=np.cumsum([len(q) for q in loops],dtype=np.uint32)
    tri=earcut.triangulate_float64(p,e).reshape(-1,3).tolist()
    pts=[(x,y,z) for x,y in p]
    raw(pts,tri,mat)
    if z0 is not None:
        raw([(x,y,z0) for x,y in p],[t[::-1] for t in tri],side or mat)
        for q in loops:strip([(x,y,z0) for x,y in q],[(x,y,z) for x,y in q],side or mat,True)
def band(shape,width,z,mat,h=None):
    poly(shape.buffer(width*.5,join_style=2).difference(shape.buffer(-width*.5,join_style=2)),z,mat,h)
def bounds2(x,y,w,d):return bounds(x-w*.5,y-d*.5,x+w*.5,y+d*.5)
def loop_wall(shape,z,h,mat,width=.19):
    if not hasattr(shape,'is_empty'):shape=Polygon(shape)
    band(shape,width,z+h,mat,z)
def span(a,b,n):
    return [a+(b-a)*i/(n-1) for i in range(n)] if n>1 else [(a+b)*.5]
def bays(a,b,n):
    return [a+(b-a)*(i+.5)/n for i in range(n)]
def export(dest):
    dest.mkdir(parents=True,exist_ok=True)
    used=set()
    for idx,(key,m) in enumerate(blocks.items()):
        if len(m.verts)==0:continue
        verts=np.array(m.verts,dtype='f')
        if not np.all(np.isfinite(verts)):raise ValueError(key)
        assert sum(m.counts)==len(m.index)
        assert min(m.index)>=0 and max(m.index)<len(m.verts),key
        # Each assembly has its origin centred at its foot for easier Blender editing.
        anchor=np.zeros(3)
        if '/' in key:
            anchor=(verts.min(0)+verts.max(0))*.5
            anchor[2]=verts[:,2].min()
        name='mesh%04d.npz'%idx
        np.savez(dest/name,verts=((verts-anchor)*S).astype('f'),idx=np.array(m.index,np.int32),sizes=np.array(m.counts,np.int32),matids=np.array(m.matids,np.int32),smooth=np.array(m.smooth,bool))
        scene['meshes'].append(dict(key=key,name=m.name,file=name,slots=list(m.mats),anchor=(anchor*S).tolist(),verts=len(m.verts),faces=len(m.counts)))
        used.update(m.mats)
    (dest/'scene.json').write_text(json.dumps(scene,ensure_ascii=False))
    print('Unique meshes',len(scene['meshes']),'objects',len(scene['objects']),'verts',sum(len(m.verts) for m in blocks.values()),'faces',sum(len(m.counts) for m in blocks.values()))
    print('Materials',len(used),' '.join(sorted(used)),flush=True)
