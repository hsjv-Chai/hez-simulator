"""Approximate metric alignment from architectural reference points and verticals.
Motion estimated by COLMAP. Coordinates x east, y north, z up, units metres.
Input control points retain the original game frame convention (E, Up, South).
"""
from pathlib import Path
import sys, json, numpy as np, pycolmap as c
from scipy.spatial.transform import Rotation as Rot
from scipy.optimize import least_squares
root=Path(__file__).resolve().parent.parent
work=Path(sys.argv[1])/'work'
gcp=json.loads((root/'reference/control.json').read_text())
def camera(m,img):
    im=m.images[img]
    return im.projection_center(),im.cam_from_world().rotation.matrix(),m.cameras[im.camera_id].params
def guessrot(az,el):
    a,e=np.radians([az,el]);sa,ca,se,ce=np.sin(a),np.cos(a),np.sin(e),np.cos(e)
    return np.array([[ca,-sa,0],[-sa*se,-ca*se,-ce],[sa*ce,ca*ce,-se]])
def enu(x,y,z):return [x,-z,y]
def time(n):return int(n[4:9])/1000
def read(m,k):
    controls=[]
    for key,g in gcp.items():
        name,t=key.split('-')
        ids=[j for j,i in m.images.items() if i.has_pose and i.name.startswith(name)]
        if len(ids)==0:continue
        idx=min(ids,key=lambda j:abs(time(m.images[j].name)-float(t)*.1))
        if abs(time(m.images[idx].name)-float(t)*.1)>.29:continue
        C,R,f=camera(m,idx)
        x,y,z,a,e,_=g['est'];pts=np.array(g['points'])
        controls.append((key,C,R,f,enu(x,y,z),guessrot(a,e).T@R,np.array([enu(*p[:3]) for p in pts]),pts[:,3:]*2304/g['width']))
    return controls
def sim(v):return v[:3],Rot.from_rotvec(v[3:6]).as_matrix(),np.exp(v[6])
def init(controls):
    C=np.array([a[1] for a in controls])
    T=np.array([a[4] for a in controls])
    R=Rot.from_matrix(np.array([a[5] for a in controls])).mean()
    s=np.linalg.norm(T-T.mean(0))/np.linalg.norm(C-C.mean(0))
    return np.r_[T.mean(0)-s*R.apply(C.mean(0)),R.as_rotvec(),np.log(s)]
def project(P,C,R,f):
    q=(P-C)@R.T
    uv=q[:,:2]/np.maximum(.1,q[:,2:])
    return uv*(f[0]*(1+f[3]*np.sum(uv*uv,axis=1,keepdims=True))) + f[1:3]
def resid(v,controls,stats=False):
    tr,A,s=sim(v)
    out=[]
    for key,C,R,f,est,ar,P,uv in controls:
        pred=project(P,tr+s*A@C,R@A.T,f)
        px=(pred-uv)*850/2304
        out.extend(px.ravel())
        if stats:print(key,np.round(tr+s*A@C,1),'mean',round(np.abs(px).mean(),1),'max',round(np.abs(px).max(),1))
    return np.array(out)
def save(k,m,v,stem):
    T,A,s=sim(v)
    print(k,'Similarity',np.round(T,3),np.round(Rot.from_matrix(A).as_rotvec(),6),s)
    P=list(m.points3D.values())
    xyz=T+s*np.array([p.xyz for p in P])@A.T
    cams={}
    for i in m.reg_image_ids():
        C,R,f=camera(m,i)
        cams[m.images[i].name]=dict(c=(T+s*A@C).tolist(),r=(R@A.T).tolist(),f=f.tolist(),count=m.images[i].num_points3D)
    name=work/(stem+str(k))
    np.savez(name.with_suffix('.npz'),xyz=xyz.astype('f'),rgb=np.array([p.color for p in P]),err=np.array([p.error for p in P],dtype='f'),n=np.array([p.track.length() for p in P],dtype=np.int32))
    name.with_suffix('.json').write_text(json.dumps(dict(tr=T.tolist(),A=A.tolist(),scale=s,cameras=cams)))
    mask=(xyz[:,0]>-240)&(xyz[:,0]<265)&(xyz[:,1]>0)&(xyz[:,1]<240)&(xyz[:,2]<80)&(xyz[:,2]>-15)
    print('count',mask.sum(),'of',len(xyz))
    for X in xyz[mask].T:
        h,t=np.histogram(X,bins=np.arange(-246.25,270,.5))
        print([(round(t[i]+.25,1),int(h[i])) for i in np.argsort(h)[::-1][:7]])
if __name__=='__main__':
    for k in [0,1]:
        m=c.Reconstruction(work/'sparse'/str(k))
        pts=read(m,k)
        v=least_squares(resid,init(pts),args=(pts,),loss='soft_l1',f_scale=9).x
        resid(v,pts,1)
        save(k,m,v,'initial')
