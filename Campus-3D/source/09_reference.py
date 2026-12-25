"""Prepare optional decimated carriage of photo correspondences for Blender.
The point cloud is a diagnostic. Not a watertight surface or geodetic record."""
import sys
from pathlib import Path
from mapplan import *
from scipy.spatial import cKDTree
from shapely import contains_xy
def prepare(w):
    P=[];C=[];t=[]
    px,py,s=calib['pool_align']
    # Different baselines are rectified separately. Preserve a higher density in 134.
    for i,k in enumerate([124,134,138,0,1]):
        dense=k>1
        source=w/('dense%d.npz'%k) if dense else ref/('metric%d.npz'%k)
        a=np.load(source)
        p=a['p' if dense else 'xyz']
        c=a['c' if dense else 'rgb']
        if k in (134,1):p=p*s+np.float32([px,py,0])
        ok=(p[:,2]>-.219)&(p[:,2]<55.974)
        if not dense:ok&=(a['n']>=3)&(a['err']<1.16)
        p=p[ok];c=c[ok]
        q={124:.187,134:.148,138:.351,0:.146,1:.084}[k]
        key=np.floor(p/q).astype('int64')@np.array([1,32768,32768*32768])
        # Choose observed points nearest to each local spatial cell centre.
        ix=np.unique(key,return_index=True)[1]
        p=p[ix];c=c[ix]
        ok=contains_xy(site,p[:,0],p[:,1])
        p=p[ok];c=c[ok]
        if dense:
            d=cKDTree(p).query(p,k=[5],workers=3)[0][:,0]
            ok=d<q*3.634
            p=p[ok];c=c[ok]
        print(k,len(p),'points',flush=True)
        P.append(p);C.append(c);t.append(np.full(len(p),k,'u1'))
    p=np.concatenate(P)*S
    data=dict(position=np.rint(p*100).astype('int16'),color=np.concatenate(C).astype('u1'),view=np.concatenate(t))
    np.savez_compressed(ref/'photo-cloud.npz',**data)
    print(len(p),'total points, position cm, RGB from video')
if __name__=='__main__':prepare(Path(sys.argv[1])/'work')
