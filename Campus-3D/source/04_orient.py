"""Estimate final rotating panorama via calibrated unit-sphere feature bearings.
No triangulation of new points from the near-stationary tail. Uses image space only.
"""
import sqlite3, json, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from scipy.optimize import least_squares
def rays(uv,f):
    inv=(np.array(uv)-f[1:3])/f[0]
    und=inv.copy()
    for _ in range(6):und=inv/(1+f[3]*(und**2).sum(-1)[:,None])
    ds=np.c_[und,np.ones(len(und))]
    return ds/np.linalg.norm(ds,axis=-1,keepdims=True)
def panorama(w,I):
    db=sqlite3.connect(w/'survey.db')
    seq=[(name,i) for i,name in db.execute("SELECT image_id,name FROM images WHERE name LIKE '138_%' ORDER BY name") if int(name[4:9])>=29600]
    f=I[seq[0][0]]['f']
    feat=[]
    for name,i in seq:
        size,data=db.execute("SELECT cols,data FROM keypoints WHERE image_id=?",(i,)).fetchone()
        feat.append(rays(np.frombuffer(data,np.float32).reshape(-1,size)[:,:2],f))
    R=np.array([I[seq[0][0]]['r']])
    pairs=[]
    anchor=4
    for b,(nb,ib) in enumerate(seq):
        if b==0:continue
        pred=[]
        for a,(na,ia) in list(enumerate(seq))[:b]:
            idx=min(ia,ib)*2147483647+max(ia,ib)
            data=db.execute("SELECT data FROM two_view_geometries WHERE pair_id=?",(idx,)).fetchone()
            if data is None or not data[0]:continue
            matches=np.frombuffer(data[0],np.uint32).reshape(-1,2)
            if ib<ia:matches=matches[:,::-1]
            if len(matches)<16:continue
            va=feat[a][matches[:,0]];vb=feat[b][matches[:,1]]
            keep=np.ones(len(va),bool)
            for t in [.06,.008,.0036,.0023]:
                if sum(keep)<14:break
                dR,rms=Rot.align_vectors(vb[keep],va[keep])
                err=np.linalg.norm(dR.apply(va)-vb,axis=1)
                keep=err<t
            if sum(keep)<18 or sum(keep)<len(va)*.52:continue
            pairs.append((a,b,dR.as_matrix(),np.sqrt(min(750,sum(keep))*.01)))
            pred.append(pairs[-1][2]@R[a])
        if b<anchor:new=I[nb]['r']
        elif len(pred)>0:new=Rot.from_matrix(np.stack(pred)).mean().as_matrix()
        else:raise ValueError('No rotation correspondences '+nb)
        R=np.concatenate([R,[new]])
    ij=np.array([[a,b] for a,b,m,x in pairs]).T
    A,B=ij
    mat=np.stack([m for a,b,m,x in pairs])
    weights=np.array([x for a,b,m,x in pairs])[:,None,None]
    def rotations(x):
        return np.concatenate([R[:anchor],Rot.from_rotvec(x.reshape(-1,3)).as_matrix()@R[anchor:]])
    def residual(x):
        mats=rotations(x)
        return ((mat@mats[A]-mats[B])*weights).ravel()
    opt=least_squares(residual,np.zeros((len(R)-anchor)*3),loss='soft_l1',f_scale=.0008)
    Ms=rotations(opt.x)
    centre=np.mean([I[n]['c'] for n,i in seq[1:anchor]],axis=0)
    print(len(pairs),'rotation-only links, centre',centre,'90th-percentile discrepancy',np.percentile(abs(residual(opt.x)),90))
    result={}
    for (name,i),r in zip(seq[anchor:],Ms[anchor:]):
        result[name]={'c':centre.tolist(),'r':r.tolist(),'f':f,'count':0,'type':'panorama'}
    return result
def transform(data,slope,angle,scale,delta):
    a,b,z=slope
    unit=np.array([-a,-b,1]); unit/=np.linalg.norm(unit)
    rot,_=Rot.align_vectors([0.,0.,1.],unit)
    R=Rot.from_euler('z',angle,degrees=True).as_matrix()@rot.as_matrix()
    T=np.array(delta)-R[:,2]*z*scale
    data['tr']=(T+scale*R@np.array(data['tr'])).tolist()
    data['A']=(R@np.array(data['A'])).tolist()
    data['scale']*=scale
    for pose in data['cameras'].values():
        pose['c']=(T+scale*R@np.array(pose['c'])).tolist()
        pose['r']=(np.array(pose['r'])@R.T).tolist()
    return R*scale,T
def adjust(w,k,slope,angle,scale,delta,save=False):
    name='initial'+str(k)
    data=json.loads((w/(name+'.json')).read_text())
    if k==0:
        path=w/'tail.json'
        if not path.exists():path.write_text(json.dumps(panorama(w,data['cameras'])))
        for n,v in json.loads(path.read_text()).items():
            if n not in data['cameras']:data['cameras'][n]=v
    S,T=transform(data,slope,angle,scale,delta)
    arr=dict(np.load(w/(name+'.npz')))
    arr['xyz']=(T+arr['xyz']@S.T).astype('f')
    ident='metric'+str(k)
    (w/(ident+'.json')).write_text(json.dumps(data))
    np.savez(w/(ident+'.npz'),**arr)
    if save:
        base=Path(__file__).resolve().parent.parent/'reference'
        (base/(ident+'.json')).write_text(json.dumps(data,ensure_ascii=False))
        np.savez_compressed(base/(ident+'.npz'),**arr)
if __name__=='__main__':
    w=Path(sys.argv[1])/'work'
    adjust(w,0,(-.00345,.0152,-.61),-.15,1,[0,0,0],'save' in sys.argv)
    adjust(w,1,(-.04156,.02274,-.836),.44,1,[0,0,0],'save' in sys.argv)
