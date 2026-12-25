"""CPU stereo analysis for surface estimates. Never uses the stills as textures.
All steps are optional during a normal .blend rebuild. Stage 1 computes each
stereo pair in local coordinates. Stage 2 validates cross-pair voxel support.
"""
from pathlib import Path
import numpy as np,cv2,sys,json,math,time,itertools
from concurrent.futures import ThreadPoolExecutor
from scipy.spatial.transform import Rotation
cv2.setNumThreads(1)
base=Path(sys.argv[1]); w=base/'work';d=w/'stereo'
d.mkdir(exist_ok=True)
I={}
for k in [0,1]:I.update(json.loads((w/('initial%d.json'%k)).read_text())['cameras'])
def camera(name):
    a=I[name]; return np.array(a['c']),np.array(a['r']),np.array(a['f'])
def unit(v):return v/np.linalg.norm(v)
def choose():
    pairs=[]
    for n in (124,134,138,130):
        names=sorted([key for key in I if key.startswith(str(n))])
        for i,left in enumerate(names):
            if n==134 and not (i<18 or i>=72 or i%6==0):continue
            if n==130 and i%4!=0:continue
            if n in (124,138) and i%2!=0:continue
            a,A,f=camera(left)
            hits=[]
            for j,right in enumerate(names[i+1:],i+1):
                b,B,g=camera(right)
                dl=b-a;D=np.linalg.norm(dl);bisect=unit(A[2]+B[2])
                if D<.15 or np.dot(A[2],B[2])<.76:continue
                slant=abs(np.dot(dl/D,bisect))
                if slant>.89:continue
                if n==124:goal=4.2 if i>=15 else 2.8
                if n==134:goal=2.6
                if n==138:goal=12.7
                if n==130:goal=11.8
                penalty=(1-np.dot(A[2],B[2]))*2+slant**3
                hits.append((abs(np.log(D/goal))+penalty,right,j))
            if not hits:continue
            hits.sort()
            p,r,idx=hits[0]
            if p>1.9:continue
            pairs.append((left,r))
            for pen,nm,ij in hits[1:]:
                if ij-idx>max(1,.48*(idx-i)) and pen<1.38 and i%4==0:
                    pairs.append((left,nm));break
    return pairs
W,H,F=1584,1280,855.
U,V=np.meshgrid(np.arange(W,dtype=np.float32)-W*.5,np.arange(H,dtype=np.float32)-H*.5)
def remap(name,R,shift):
    from_img=cv2.imread(str(base/'frames'/name),cv2.IMREAD_COLOR)
    _,A,f=camera(name)
    x=(U+np.float32(shift[0]))/F;y=(V+np.float32(shift[1]))/F
    T=(A@R.T).astype(np.float32)
    zz=T[2,0]*x+T[2,1]*y+T[2,2]
    zz=np.maximum(zz,.1)
    u=(T[0,0]*x+T[0,1]*y+T[0,2])/zz
    v=(T[1,0]*x+T[1,1]*y+T[1,2])/zz
    p=np.float32(f[0])*(1+np.float32(f[3])*(u*u+v*v))
    x=u*p+np.float32(f[1]);y=v*p+np.float32(f[2])
    frame=cv2.remap(from_img,x,y,cv2.INTER_LINEAR)
    gray=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
    eq=cv2.createCLAHE(clipLimit=2.,tileGridSize=(14,12)).apply(gray)
    return frame,eq
def pair(item):
    first,second=item
    dst=d/(first[:-4]+'-'+second[:-4]+'.npz')
    if dst.exists():return
    a,A,_=camera(first);b,B,_=camera(second)
    dx=unit(b-a); avg=unit(A[2]+B[2])
    dy=unit(np.cross(avg,dx));dz=np.cross(dx,dy)
    R=np.stack((dx,dy,dz))
    D=np.linalg.norm(b-a)
    shift=(avg@R.T)[:2]*F/(dz@avg)
    shift=shift+np.array([0.,0.])
    rgb,l=remap(first,R,shift);bgr,r=remap(second,R,shift)
    # Common area, trimmed vertically for faster processing
    mask=(rgb[:,:,1]>6)&(bgr[:,:,1]>6)
    u=np.nonzero(mask.any(axis=1))[0]
    if not len(u):return
    y0,y1=u.min(),u.max()+1
    l,r=l[y0:y1],r[y0:y1];rgb=rgb[y0:y1];bgr=bgr[y0:y1]
    bw=256
    matcher=cv2.StereoSGBM_create(minDisparity=0,numDisparities=bw,blockSize=5,P1=8*25,P2=28*25,disp12MaxDiff=1,preFilterCap=45,uniquenessRatio=11,speckleWindowSize=90,speckleRange=2,mode=cv2.STEREO_SGBM_MODE_SGBM_3WAY)
    disp=matcher.compute(l,r)/np.float32(16.)
    valid=(disp>=23)&(disp<=bw-2)&(rgb[:,:,1]>14)
    y,x=np.where(valid)
    i=x-np.rint(disp[y,x]).astype(int)
    error=np.abs(rgb[y,x].astype(np.float32)-bgr[y,i]).mean(axis=1)
    keep=(error<11)&(bgr[y,i,1]>14)
    y=y[keep];x=x[keep]
    z=D*F/disp[y,x]
    local=np.stack([(x-W*.5+shift[0])*z/F,(y+y0-H*.5+shift[1])*z/F,z],axis=1)
    p=(local@R)+a
    use=(p[:,0]>-265)&(p[:,0]<284)&(p[:,1]>-14)&(p[:,1]<257)&(p[:,2]>-4)&(p[:,2]<61)
    p=p[use];col=rgb[y[use],x[use],::-1]
    q=(.049 if first.startswith("134") else .142 if first.startswith("138") else .085)
    flat=np.floor(p/q).astype('int64')@np.array([1,32768,32768*32768])
    sel=np.unique(flat,return_index=True)[1]
    np.savez(dst,p=p[sel].astype('f'),c=col[sel])
    print(first,second,'baseline %.2f'%D,len(sel),flush=True)
def pack(k):
    name0=json.loads((w/('initial%d.json'%k)).read_text());name=json.loads((w/('metric%d.json'%k)).read_text())
    S=np.array(name['A'])@np.array(name0['A']).T*name['scale']/name0['scale']
    T=name['tr']-S@np.array(name0['tr'])
    for clip in ([124,130,138] if k==0 else [134]):
        sets=[p for p in d.glob('*.npz') if p.name.startswith(str(clip))]
        sets.sort()
        if not sets:continue
        q={124:.24,130:.33,134:.123,138:.46}[clip]
        def flat(p):return np.floor((p+q/2)/q).astype('int64')@np.array([1,32768,32768*32768])
        per=[]
        for path in sets:
            pts=np.load(path)['p']
            per.append(np.unique(flat(pts)))
        allv,count=np.unique(np.concatenate(per),return_counts=True)
        enough=allv[count>=2];del per,allv,count
        keep=[]
        for path in sets:
            ds=np.load(path);pts=ds['p']
            mask=np.isin(flat(pts),enough,assume_unique=False,kind='sort')
            keep.append((pts[mask],ds['c'][mask]))
        p=np.concatenate([a for a,b in keep]);c=np.concatenate([b for a,b in keep]);del keep
        q*=.57
        order=np.random.default_rng(217).permutation(len(p))
        ids=order[np.unique(flat(p[order]),return_index=True)[1]]
        pp=(p[ids]@S.T+T).astype('f')
        np.savez(w/('dense%d.npz'%clip),p=pp,c=c[ids])
        print('packed',clip,len(sets),'files',len(ids),'points',flush=True)
if __name__=='__main__':
    if 'pack' not in sys.argv:
        items=choose()
        print('Selected pairs',len(items),flush=True)
        with ThreadPoolExecutor(3) as ex:list(ex.map(pair,items))
    for k in (0,1):pack(k)
