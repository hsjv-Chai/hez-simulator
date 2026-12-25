"""Survey queries: perspective rays, multi-view intersections and profiles."""
from pathlib import Path
import numpy as np,json
base=Path(__file__).resolve().parent.parent/'reference'
def survey(path=base):
    global cams
    cams={}
    for k in [0,1]:cams.update(json.loads((path/f'metric{k}.json').read_text())['cameras'])
def shot(k,t,width=850):
    key=min([n for n in cams if n.startswith(str(k)+'_')],key=lambda n:abs(int(n[4:9])*.001-t))
    camera=cams[key]
    c,r,f=[np.array(camera[s]) for s in ('c','r','f')]
    f[:3]*=width/2304.
    return c,r,f,key
def ray(k,t,uv,width=850):
    c,r,f,key=shot(k,t,width)
    inv=(np.asarray(uv)-f[1:3])/f[0]
    xy=inv
    for _ in range(6):xy=inv/(1+f[3]*np.sum(xy**2,axis=-1,keepdims=True))
    d=np.concatenate([xy,np.ones(xy.shape[:-1]+(1,))],axis=-1)@r
    return c,d/np.linalg.norm(d,axis=-1,keepdims=True)
def xyz(k,t,uv,z=0,w=850,ax=2):
    c,d=ray(k,t,uv,w)
    if type(ax)==int:u=np.eye(3)[ax]
    else:u=np.array(ax)
    return c+d*np.expand_dims((np.array(z)-np.dot(c,u))/(d@u),-1)
def xy(k,t,P,w=850):
    c,r,f,key=shot(k,t,w); q=(P-c)@r.T
    u=q[...,:2]/q[...,2:]
    return u*(f[0]*(1+f[3]*(u*u).sum(-1,keepdims=True)))+f[1:3]
def tri(*obs,stats=False):
    co=[];di=[]
    for tup in obs:
        c,d=ray(*tup)
        co.append(c);di.append(d)
    di=np.array(di)
    perp=np.eye(3)-di[...,None]*di[...,None,:]
    y=np.einsum('i...jk,ik->...j',perp,np.array(co))
    pt=(np.linalg.inv(np.sum(perp,axis=0))@y[...,None])[...,0]
    if stats:
        for k,t,uv,w in obs:print(np.round(xy(k,t,pt,w)-uv,2))
    return pt
