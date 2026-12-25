"""Recover the paving grid in the independent DJI_0134 reconstruction.
Rectify nine unobstructed patches and use Fourier phase on projected ground
samples. The glass pool is masked by choosing sampling windows outside its rim.
Pass the directory of registered 2304 x 1215 frames as the single argument.
"""
import json
from pathlib import Path
import sys
import cv2
import numpy as np
import scipy.ndimage as nd
from scipy.optimize import minimize
import measure as m

frames=Path(sys.argv[1])
m.survey()
def sample(t,x,y,z):
    width=2304
    frame=m.shot(134,t,width)[-1]
    im=cv2.imread(str(frames/frame))
    if im is None or im.shape[:2]!=(1215,2304):raise ValueError(frame)
    points=np.stack(np.broadcast_arrays(x,y,z),axis=-1)
    uv=m.xy(134,t,points,width)
    ok=(uv[...,0]>1)&(uv[...,0]<2303)&(uv[...,1]>1)&(uv[...,1]<1214)
    p=cv2.remap(im,uv.astype('f'),None,cv2.INTER_LINEAR).astype(float)
    p[~ok]=np.nan
    return p
boxes=[(0.,(-17,-9.5,30,55)),(12.596,(-14,21,24.5,32.1)),(17.,(-16,21,52,59)),(22.94,(-12,18.,23.,32.5)),(34.635,(10.85,24,24.,56.)),(40.04,(10.7,26,21,54)),(43.644,(11,25,24,56)),(43.644,(-14,9.,20.,32.)),(39.,(-15,-9.8,29,53))]
def data(t,box,z=.0,res=.065):
 x0,x1,y0,y1=box
 x,y=np.meshgrid(np.arange(x0,x1,res),np.arange(y0,y1,res))
 q=sample(t,x,y,z).mean(2)
 blur=nd.gaussian_filter(np.nan_to_num(q,nan=0),.48/res)
 bg=blur/np.maximum(nd.gaussian_filter(np.isfinite(q).astype(float),.48/res),.00001)
 norm=np.clip(np.nan_to_num(q-bg,nan=0),-8,8)
 u=((x-.305)+(y-42.055))*2**-.5
 v=((y-42.055)-(x-.305))*2**-.5
 return np.array([u.flatten(),v.flatten(),norm.flatten()])
def est(a,b,w):
 def cost(f):
  m=w*np.exp((a*f[0]+b*f[1])*(np.pi*2j))
  v=m.mean()
  j=np.array([(m*a).mean(),(m*b).mean()])*2j*np.pi
  return -np.abs(v),-np.real(j*np.conj(v))/np.abs(v)
 r=minimize(cost,[1.2,0.0],jac=True,method='L-BFGS-B',bounds=[(1.16,1.248),(-.026,.026)])
 fq,sy=r.x
 return [3./np.hypot(fq,sy),np.degrees(np.arctan2(sy,fq)),-r.fun]
def stats(u,v,w):
 return np.array([est(u,v,w),est(v,-u,w)])
def cuts(a,w,period):
    i=np.int32((a/period+.5)%1*70)
    profile=np.bincount(i,weights=w,minlength=70)/np.bincount(i,minlength=70).clip(1)
    profile=nd.gaussian_filter1d(profile,1.7,mode='wrap')
    return round(float((np.argmin(profile)+.5-35)*period/70),3),profile.round(4).tolist()

results=[]
observed=[]
for t,box in boxes:
    d=data(t,box)
    seen=stats(*d)
    results.append(dict(frame=m.shot(134,t,2304)[-1],window=box,estimates=seen.round(5).tolist()))
    observed.append(d)
u,v,w=np.hstack(observed)
overall=stats(u,v,w)
median=float(np.median(np.vstack([item['estimates'] for item in results])[:,0]))
angle=float(np.median(np.vstack([item['estimates'] for item in results])[:,1]))
period=round(median,3)
du,s1=cuts(u,w,period)
dv,s2=cuts(v,w,period)
output=dict(coordinates='DJI_0134 pool space prior to both scales. u northeast, v northwest, relative to (0.305,42.055).',
    method='Per patch, find peak near three paver joints per major repeat. Values are repeat in work units, angular offset in degrees from 45 or 135, and spectral amplitude.',
    limits='Tone and perspective vary. One nominal grid is used. Small dividing strips and replacement tiles interpreted visually.',
    patches=results,pooled=overall.round(4).tolist(),period=period,angle=round(45+angle,3),
    offsets=[du,dv],profiles=[s1,s2])
root=Path(__file__).resolve().parents[1]
(root/'reference/plaza.json').write_text(json.dumps(output,indent=2)+'\n')
print(period,45+angle,du,dv,overall)

