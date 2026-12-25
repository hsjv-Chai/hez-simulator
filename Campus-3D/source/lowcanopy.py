"""Real-time canopy proxies. The same origins, measured tree heights and
point distribution as the fully modelled branches and foliage are retained."""
from pathlib import Path
import sys,json
import numpy as np
from scipy.cluster.vq import kmeans2
def distill(info,src,outdir,serial):
    tree=info['name'].startswith(('乔木','远树'))
    background=info['name'].startswith('远树') or info['name'].endswith('远')
    flowers=info['name'].startswith('花丛')
    a=np.load(src/info['file'])
    v=a['verts'];idx=a['idx'];n=a['sizes']
    slot=a['matids']
    material=np.array(info['slots'])
    labels=np.repeat(slot,n)
    names=material[labels]
    crown=np.char.startswith(names,'leaf')|np.char.startswith(names,'petal')
    first=np.cumsum(n)-n
    faceq=np.nonzero((n==4)&(~crown[first])&(names[first]!='bark' if not background else np.isin(names[first],['pine','bark','header'])))[0]
    quads=idx[(first[faceq,None]+np.arange(4)).ravel()].reshape(-1,4)
    tris=quads[:,[0,1,2,0,2,3]].reshape(-1,3)
    unique,renum=np.unique(tris,return_inverse=True)
    P=[v[unique]];F=[renum.reshape(-1,3)]
    M=[np.repeat(slot[faceq],2)]
    rng=np.random.default_rng(2263+serial)
    p=idx[crown]
    glob=rng.choice(len(p),size=min(len(p),16451),replace=False)
    p=v[p[glob]]
    m=labels[crown][glob]
    # Fit in the original geometry, rather than resampling tree positions.
    k=9 if background else 40 if tree else 6 if flowers else 8
    centres,cluster=kmeans2(p,k,8,minit='++',rng=rng)
    count=len(P[0])
    UV=[np.zeros((len(F[0]),3,2),'f')]
    def norm(a):
        return a/max(np.linalg.norm(a),.0001)
    def add(points,faces,texcoords,mat):
        nonlocal count
        P.append(points)
        F.append(faces+count)
        UV.append(texcoords[faces])
        count+=len(points)
        M.append(np.full(len(faces),mat,dtype='i'))
    # Each shoot has a middle ridge, so even edge-on it retains some volume.
    # The texture repeats a rendered branch rather than the whole tree.
    folded=np.array([[0,1,4],[1,2,4],[2,3,4],[3,0,4]])
    flat=np.array([[0,1,2],[2,3,0]])
    coords=np.float32([[0,1],[1,1],[1,0],[0,0],[.5,.5]])*.478+.011
    for i,mid in enumerate(centres):
        pp=p[cluster==i];mm=m[cluster==i]
        if len(pp)<5:continue
        spread=np.std(pp,axis=0)
        rad=np.quantile(np.linalg.norm(pp-mid,axis=1),.83)
        size=np.clip(spread*1.962,rad*.595,rad*1.21)
        if flowers:
            petals=mm[np.char.startswith(material[mm],'petal')]
            if len(petals)>4:mm=np.r_[mm,petals,petals]
        # A small closed dimensional core prevents see-through crowns at
        # distance. Face UVs use just the solid cell of the baked atlas.
        theta=rng.random()*6.28
        core=np.array([[np.cos(a),np.sin(a),.0] for a in theta+np.arange(6)*np.pi/3]+[[0,0,1],[0,0,-1.]])
        faces=np.int32([[t,(t+1)%6,6] for t in range(6)]+[[(t+1)%6,t,7] for t in range(6)])
        core_uv=np.float32([[.527 if t%2 else .966,.959] for t in range(6)]+[[.745,.527],[.767,.527]])
        add(mid+.738*size*core,faces,core_uv,rng.choice(mm))
        count_x=9 if background else 15 if tree else 8 if flowers else 10
        for j in range(count_x):
            rise=(j+.5)/count_x*2.-1.
            a=theta+2.39996*j
            axis=np.array([np.sqrt(1.-rise**2)*np.cos(a),np.sqrt(1.-rise**2)*np.sin(a),rise])
            # Vary both the inclination and azimuth. Geometry is fixed in the
            # canopy and independent of the direction of the viewer.
            normal=norm(axis+rng.normal(0,.25,3))
            X=norm(np.cross(normal,rng.normal(size=3)))
            Y=np.cross(normal,X)
            u=X*rng.uniform(.868,1.135)
            v=Y*rng.uniform(.887,1.171)
            c=mid+size*axis*rng.uniform(.392,.647)
            quad=np.array([-u-v,u-v,u+v,v-u,normal*.285])
            points=c+quad*size
            cell=rng.integers(3)
            tex=coords+[.5*(cell%2),.5*(cell//2)]
            if not tree or background:
                add(points[:4],flat,tex,rng.choice(mm))
            else:
                add(points,folded,tex,rng.choice(mm))
    np.savez(outdir/(info['name']+'.npz'),v=np.vstack(P).astype('f'),f=np.vstack(F).astype('i'),m=np.concatenate(M).astype('i'),uv=np.vstack(UV).astype('f'),mats=material)
if __name__=='__main__':
    work=Path(sys.argv[1]);src=work/'ready';outdir=work/'foliage'
    outdir.mkdir(parents=True,exist_ok=True)
    scene=json.loads((src/'scene.json').read_text())
    jobs=[a for a in scene['meshes'] if a['name'].startswith(('乔木','绿篱','花丛')) and not a['name'].endswith('远')]
    for i,info in enumerate(jobs):distill(info,src,outdir,i)
    distant=[a for a in scene['meshes'] if a['name'].startswith('远树') or (a['name'].startswith('乔木') and a['name'].endswith('远'))]
    for i,info in enumerate(distant):distill(info,src,outdir,500+i)
    print(len(jobs)+len(distant),'foliage variants reduced')
