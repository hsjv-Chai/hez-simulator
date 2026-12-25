"""Bake short-range occlusion for the portable campus directly in GLB colors.
Blender's native BVH runs on the CPU. The editable Cycles scene is never shaded twice.
Inputs are the extension-free GLBs produced by portable.py, with separate buffer views.
"""
from pathlib import Path
import json, math, struct, sys, time
from collections import defaultdict
from mathutils import Vector, Quaternion, Matrix
from mathutils.bvhtree import BVHTree
import numpy as np

class Campus:
    def __init__(self, path):
        with open(path, 'rb') as stream:
            tag, version, size, n, kind = struct.unpack('<4sIII4s',stream.read(20))
            assert tag == b'glTF' and version == 2 and kind == b'JSON'
            self.meta = json.loads(stream.read(n))
            length, tag = struct.unpack('<I4s',stream.read(8))
            assert tag == b'BIN\0'
            self.buf = bytearray(stream.read(length))
        self.ranges = self.meta['bufferViews']
        self.acc = self.meta['accessors']
        self.baked = {}
        self.xforms = defaultdict(list)
        self.zones = {}
        self.n = 0
        for entry in self.meta['scenes'][0]['nodes']:
            self.map(entry,Matrix.Identity(4),'')

    def map(self, index, mat, zone):
        ob = self.meta['nodes'][index]
        q = ob.get('rotation',[0,0,0,1])
        local = Matrix.LocRotScale(Vector(ob.get('translation',[0,0,0])),Quaternion([q[3],*q[:3]]),Vector(ob.get('scale',[1,1,1])))
        pose = mat @ local
        zone = ob.get('extras',{}).get('zone',zone)
        if 'mesh' in ob:
            self.xforms[ob['mesh']].append(np.array(pose,'f'))
            self.zones[ob['mesh']] = zone
        for child in ob.get('children',[]): self.map(child,pose,zone)

    def data(self,i):
        a=self.acc[i]
        v=self.ranges[a['bufferView']]
        assert not v.get('byteStride')
        dt={5126:'f',5125:'uint32',5123:'uint16',5121:'uint8'}[a['componentType']]
        return np.frombuffer(self.buf,offset=v['byteOffset'],count=v['byteLength']//np.dtype(dt).itemsize,dtype=dt).reshape(a['count'],-1)

    def eligible(self,mi):
        zone=self.zones[mi]
        name=self.meta['meshes'][mi]['name']
        return (zone[:2] in ('01','02','03','04','05','06','07','09','10','12')
                and not zone.startswith(('09 小品', '11 '))
                and '街树' not in zone
                and not name.startswith(('字面','乔木','远树','绿篱','花丛','城市轮廓'))
                and not any(k in name for k in ['防护围网','金属栏杆与砖柱','蓝绿色场地','围栏与绿带','网架与球网']))

    def geometry(self,p):
        a=p['attributes']
        return self.data(a['POSITION']),self.data(a['NORMAL']),self.data(p['indices']).reshape(-1,3)

    def tag(self,p):
        return self.meta['materials'][p['material']]['extras']['key']

    def accel(self):
        items=[]
        for mi,mats in self.xforms.items():
            if not self.eligible(mi): continue
            for p in self.meta['meshes'][mi]['primitives']:
                P,N,tri=self.geometry(p)
                A,B,C=P[tri].transpose(1,0,2)
                mag=np.linalg.norm(np.cross(B-A,C-A),axis=1)
                ix=tri[mag>.0058]
                if not len(ix):continue
                for mat in mats:
                    t=P@mat[:3,:3].T+mat[:3,3]
                    items.append(t[ix])
        allpts=np.concatenate(items).reshape(-1,3)
        del items
        # Sort equal coordinates only once. Reduces peak Python list overhead for the BVH.
        unique,ret=np.unique(allpts.view(np.dtype('V12')).ravel(),return_inverse=True)
        pos=unique.view('f').reshape(-1,3)
        print('Occluders',len(pos),'points',len(ret.ravel())//3,'triangles',flush=True)
        return BVHTree.FromPolygons(pos.tolist(),ret.reshape(-1,3).tolist(),all_triangles=True)

    def compute(self,bvh,samples):
        # Cosine-weighted Fibonacci disk oriented independently to each shading normal.
        u=(np.arange(samples,dtype='f')+.5)/samples
        phi=np.arange(samples,dtype='f')*2.39996323
        t=np.sqrt(u)*np.cos(phi); b=np.sqrt(u)*np.sin(phi); n=np.sqrt(1-u)
        query=bvh.ray_cast
        start=time.time()
        for order,(mi,mats) in enumerate(self.xforms.items()):
            if not self.eligible(mi):continue
            mesh=self.meta['meshes'][mi]
            mat=mats[0]
            normal_matrix=np.linalg.inv(mat[:3,:3])
            for p in mesh['primitives']:
                tag=self.tag(p)
                if tag in ('liquid','pitch','pitchL','court','courtB','courtR','track','grass','roughGrass','path','road','yard','tilePale','redTile'): continue
                P,N,tri=self.geometry(p)
                pos=P@mat[:3,:3].T+mat[:3,3]
                z=N@normal_matrix
                z/=np.maximum(np.linalg.norm(z,axis=1,keepdims=True),.0001)
                # Sample inside each corner. A sample directly at the boundary would leak
                # light through a thin reveal or catch the coplanar neighbouring facet.
                cent=pos[tri].mean(axis=1)
                ids=tri.ravel()
                tot=np.bincount(ids,minlength=len(pos)).clip(1)
                inset=np.stack([np.bincount(ids,weights=np.repeat(col,3),minlength=len(pos))/tot for col in cent.T],axis=1).astype('f')-pos
                inset-=z*np.einsum('ij,ij->i',inset,z)[:,None]
                extent=np.linalg.norm(inset,axis=1)
                locations=pos+z*.012+inset*np.minimum(.56,.42/np.maximum(.0001,extent))[:,None]
                # A well conditioned tangent around the least-aligned axis.
                x=np.cross(np.eye(3,dtype='f')[np.argmin(np.abs(z),axis=1)],z)
                x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),.0001)
                y=np.cross(z,x)
                weights=np.zeros(len(pos),dtype='f')
                r=2.55 if tag!='glazing' else 3.6
                for off in range(0,len(pos),12000):
                    sl=slice(off,off+12000)
                    dirs=x[sl,None,:]*t[None,:,None]+y[sl,None,:]*b[None,:,None]+z[sl,None,:]*n[None,:,None]
                    dirs=dirs.tolist()
                    for i,loc in enumerate(locations[sl].tolist()):
                        origin=Vector(loc)
                        closed=0.
                        for ray in dirs[i]:
                            dist=query(origin,ray,r)[3]
                            if dist is not None: closed+=(1.-dist/r)**.77
                        weights[off+i]=closed/samples
                # Broad surfaces need less occlusion than narrow reveals. Prevent
                # spreading one dark corner across an entire playing field or roof.
                effect=weights*np.clip(1.39-.17*extent,.46,1.)
                factor=np.maximum(.22,1.-1.10*effect)
                if tag in ('metal','glazing'):factor=.32+.68*factor
                if tag=='square':factor=.55+.45*factor
                self.baked[p['attributes']['POSITION']]=factor
                self.n+=len(pos)
            if order%60==0:
                print('Shaded',order,'of',len(self.xforms),self.n,'corners',round(time.time()-start,1),'s',flush=True)

    def write(self,target):
        # Keep the GLB extension-free and avoid modifying texture files. glTF linearly
        # multiplies COLOR_0 into baseColorTexture. Every textured draw has a color.
        assert not self.meta['asset'].get('extras',{}).get('occlusion')
        self.meta['asset'].setdefault('extras',{})['occlusion']='Short-range hemisphere visibility, baked per corner in linear RGB'
        for m in self.meta['meshes']:
            for p in m['primitives']:
                a=p['attributes']; pos=a['POSITION']
                factor=self.baked.get(pos)
                if 'COLOR_0' not in a:
                    count=self.acc[pos]['count']
                    index=len(self.ranges)
                    self.ranges.append(dict(buffer=0,byteOffset=len(self.buf),byteLength=4*count,target=34962))
                    a['COLOR_0']=len(self.acc)
                    self.acc.append(dict(bufferView=index,componentType=5121,count=count,type='VEC4',normalized=True))
                    self.buf+=b'\xff'*(4*count)
                if factor is not None:
                    rgb=self.data(a['COLOR_0'])[:,:3]
                    rgb[:]=np.rint(rgb*factor[:,None]).astype('uint8')
                    del rgb
        self.meta['buffers'][0]['byteLength']=len(self.buf)
        header=json.dumps(self.meta,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
        header+=b' '*(-len(header)%4)
        size=28+len(header)+len(self.buf)
        with target.open('wb') as f:
            f.write(struct.pack('<4sIII4s',b'glTF',2,size,len(header),b'JSON'))
            f.write(header)
            f.write(struct.pack('<I4s',len(self.buf),b'BIN\x00'))
            f.write(self.buf)
        print('Baked',self.n,'surface corners,',size,'bytes',target,flush=True)

def bake(source,target,samples=24):
    campus=Campus(Path(source))
    bvh=campus.accel()
    campus.compute(bvh,samples)
    campus.write(Path(target))

if __name__=='__main__':
    cli=sys.argv[sys.argv.index('--')+1:]
    bake(cli[0],cli[1],int(cli[2]) if len(cli)>2 else 24)
