"""Extension-free glTF 2.0 model of the school, in metres, Y up.
Preserve mesh sharing, real geometry, Chinese object names and material tints.
Run inside Blender after studio. Does not alter the editable scene.
"""
from pathlib import Path
from collections import defaultdict
import numpy as np
import json,bpy,struct
from mathutils import Matrix,Vector
from palette import DB,linear
root=Path(__file__).resolve().parent.parent
conv=Matrix(((1.,0.,0.,0.),(0.,0.,1.,0.),(0.,-1.,0.,0.),(0.,0.,0.,1.)))
def coordinates(v):
    v=v[:,[0,2,1]];v[:,2]*=-1;return v
def normalized(v):
    q=np.linalg.norm(v,axis=1);good=q>1.e-9
    v[good]/=q[good,None];v[~good]=[0,0,1]
    return v
def get(data,name,n,kind='f'):
    a=np.empty((len(data),n),dtype=kind);data.foreach_get(name,a.reshape(-1));return a
def plain_matrix(m):
    mm=conv@m@conv.transposed()
    p,q,s=mm.decompose()
    out={}
    if p.length_squared>1.e-14:out['translation']=list(p)
    if abs(q.w)<.999999999 or abs(q.x)+abs(q.y)+abs(q.z)>1.e-7:
        q=q.normalized();out['rotation']=[q.x,q.y,q.z,q.w]
    if (s-Vector((1,1,1))).length_squared>1.e-12:out['scale']=list(s)
    return out
def first_use_rows(array):
    a=np.ascontiguousarray(array)
    k=a.view(np.dtype((np.void,a.shape[1]*a.dtype.itemsize))).ravel()
    _,take,inv=np.unique(k,return_index=True,return_inverse=True)
    return take,inv.ravel()
def arrays(m,work):
    path=work/'foliage'/(m.name+'.npz')
    if m.name.startswith(('乔木','绿篱','花丛','远树')) and path.exists():
        load=np.load(path)
        vert=load['v'];tri=load['f'];mats=load['mats'].tolist()
        A,B,C=vert[tri].transpose(1,0,2)
        raw=np.cross(B-A,C-A);normals=np.zeros_like(vert)
        for j in [0,1,2]:np.add.at(normals,tri[:,j],raw)
        normal=normalized(normals)[tri]
        return vert,tri,normal,load['uv'],load['m'],mats
    m.calc_loop_triangles()
    looptris=get(m.loop_triangles,'loops',3,'i')
    tri=get(m.loop_triangles,'vertices',3,'i')
    positions=get(m.vertices,'co',3)
    materials=get(m.loop_triangles,'material_index',1,'i').ravel()
    uv=get(m.uv_layers.active.data,'uv',2)[looptris] if m.uv_layers.active else None
    normals=get(m.corner_normals,'vector',3)[looptris]
    return positions,tri,normals,uv,materials,[s['key'] for s in m.materials]
class Builder:
    def __init__(self,work):
        self.work=work
        self.images={p.stem:p for p in (work/'tiles').glob('*.jpg')}
        self.raw=bytearray()
        self.obj=dict(asset=dict(version='2.0',generator='滨江校区 · Blender 制作管线',copyright='Campus reconstruction • geographical data © OpenStreetMap contributors, ODbL 1.0 https://www.openstreetmap.org/copyright • CC0 textures by Poly Haven https://polyhaven.com/license'),scene=0,
            scenes=[dict(name='浙江省杭州第二中学 · 滨江校区',nodes=[],extras=dict(unit='metre',axes='X east, Y up, -Z north',note='Approximate photogrammetric reconstruction. Not for surveying.'))],
            nodes=[],materials=[],meshes=[],accessors=[],bufferViews=[],images=[],textures=[])
        self.mcache={};self.mats={};self.labels={};self.ntri=0
    def add(self,t,**obj):
        q=self.obj[t];q.append(obj);return len(q)-1
    def view(self,data,**kw):
        start=len(self.raw)
        self.raw+=data;self.raw+=bytes(-len(self.raw)%4)
        return self.add('bufferViews',buffer=0,byteOffset=start,byteLength=len(data),**kw)
    def acc(self,a,idx=False,limits=False,normalize=False):
        a=np.ascontiguousarray(a)
        v=self.view(a.tobytes(),target=34963 if idx else 34962)
        n=a.shape[1] if a.ndim==2 else 1
        meta={}
        if limits:meta.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        if normalize:meta['normalized']=True
        return self.add('accessors',bufferView=v,componentType=dict(uint8=5121,uint16=5123,uint32=5125,float32=5126)[str(a.dtype)],count=len(a),type='SCALAR' if n==1 else 'VEC%d'%n,**meta)
    def surface(self,s):
        if s in self.images:return s
        if s.startswith(('leaf','petal')):return 'foliage'
        if s in ('pond','water'):return 'liquid'
        if s in ('glass','glassP','greyGlaze','glassG','faint','glassB','glassD','carGlass','wallGlass','roofGlass','vestibule'):return 'glazing'
        if s=='mirrorRock' or (DB[s]['m']>.64 and DB[s]['r']<.36):return 'metal'
        return 'surface'
    def mat(self,tag):
        if tag in self.mats:return self.mats[tag]
        if tag=='spray':
            k=self.view((self.work/'tiles/leaves.png').read_bytes())
            i=self.add('images',bufferView=k,mimeType='image/png',name='枝叶 · 四组枝梢')
            tex=self.add('textures',source=i,name='叶丛')
            pbr=dict(baseColorTexture={'index':tex},metallicFactor=0.,roughnessFactor=.85)
            name='叶丛 · 层叠叶片'
        elif tag in self.images:
            k=self.view(self.images[tag].read_bytes())
            i=self.add('images',bufferView=k,mimeType='image/jpeg',name=DB[tag]['name'])
            tex=self.add('textures',source=i,name=tag)
            pbr=dict(baseColorTexture={'index':tex},metallicFactor=DB[tag]['m'],roughnessFactor=DB[tag]['r'])
            name=DB[tag]['name']
        else:
            name,metal,rough={'surface':('建筑与设施',.068,.685),'liquid':('水面',.189,.19),'glazing':('玻璃',.182,.278),
                'foliage':('枝叶',0,.758),'metal':('金属',.671,.251)}[tag]
            pbr=dict(roughnessFactor=rough,metallicFactor=metal)
        self.mats[tag]=self.add('materials',name=name,pbrMetallicRoughness=pbr,doubleSided=True,extras={'key':tag})
        if tag=='spray':
            self.obj['materials'][self.mats[tag]].update(alphaMode='MASK',alphaCutoff=.364)
        return self.mats[tag]

    def mesh(self,m):
        if m in self.mcache:return self.mcache[m]
        vert,tri,normal,uv,ids,keys=arrays(m,self.work)
        faces=[];tags=[self.surface(s) for s in keys]
        if m.name.startswith(('乔木','绿篱','花丛','远树')) and uv is not None:
            tags=['spray' if tag=='foliage' else tag for tag in tags]
        cc=np.float32([linear(DB[s]['color']) for s in keys])
        # Preserve normals at hard edges. Reuse compatible corners within each primitive.
        A,B,C=vert[tri].transpose(1,0,2)
        keep=(np.linalg.norm(np.cross(B-A,C-A),axis=1)>1.e-10)
        sub=defaultdict(list)
        for i,t in enumerate(tags):sub[t].append(i)
        count=0
        for tag,indices in sub.items():
            use=np.flatnonzero(keep&np.isin(ids,indices))
            if not len(use):continue
            ids0=tri[use].ravel();nr=normal[use].reshape(-1,3)
            nr=np.rint(nr*511).astype('i')
            fields=[ids0[:,None],nr]
            textured=tag in self.images
            if textured:
                assert uv is not None
                sz=DB[tag]['sz']
                if not isinstance(sz,tuple):sz=(sz,sz)
                u=uv[use].reshape(-1,2)/np.float32([sz[0],-sz[1]])
                fields.append(np.rint(u*8192.).astype('i'))
            else:
                fields.append(np.repeat(ids[use],3)[:,None])
                if tag=='spray':
                    u=uv[use].reshape(-1,2)
                    fields.append(np.rint(u*8192.).astype('i'))
            take,I=first_use_rows(np.concatenate(fields,axis=1))
            P=coordinates(vert[ids0[take]])
            N=normalized(coordinates(nr[take].astype('f')))
            attrib=dict(POSITION=self.acc(P,limits=True),NORMAL=self.acc(N))
            if textured:attrib['TEXCOORD_0']=self.acc(u[take])
            else:
                rgb=cc[ids[use[take//3]]]
                if tag=='spray':
                    attrib['TEXCOORD_0']=self.acc(u[take])
                    rgb=rgb.copy()
                    gain=1.492+np.clip((P[:,1]-5)*.066,-.173,.224)
                    rgb[:,:3]*=gain[:,None]
                if tag=='foliage':
                    rgb=rgb.copy()
                    gain=1.+np.clip((P[:,1]-5)*.073,-.241,.193)
                    rgb[:,:3]*=gain[:,None]
                if tag=='glazing':
                    rgb=rgb.copy();rgb[:,:3]*=1.308
                attrib['COLOR_0']=self.acc(np.clip(np.rint(rgb*255.),0,255).astype('uint8'),normalize=True)
            idx=self.acc(I.astype('uint16' if len(take)<65535 else 'uint32'),idx=True)
            faces.append(dict(attributes=attrib,indices=idx,material=self.mat(tag)))
            count+=len(use)
        if not count:raise ValueError('No triangles in '+m.name)
        self.ntri+=count
        index=self.add('meshes',primitives=faces,name=m.name)
        self.mcache[m]=(index,count)
        return index,count
    def convert(self,scene,district_only=False):
        def sub(g,path):
            subs=[]
            for c in g.children:
                n=sub(c,path+'/'+c.name)
                if n is not None:subs.append(n)
            users=list(g.objects)
            handle=next((o for o in users if o.type=='EMPTY'),None)
            for o in users:
                if o.type!='MESH' or o.hide_viewport or o.hide_render:continue
                mi,n=self.mesh(o.data)
                tr=o.matrix_local if handle and o.parent==handle else o.matrix_world
                subs.append(self.add('nodes',mesh=mi,name=o.name,**plain_matrix(tr)))
                self.rendertris+=n
            if not subs:return None
            return self.add('nodes',name=g.name,children=subs,extras=dict(zone=path),**(plain_matrix(handle.matrix_world) if handle else {}))
        self.rendertris=0
        for g in scene.collection.children:
            if not g.name[:2].isdigit():continue
            code=int(g.name[:2])
            if (code not in (12,14) if district_only else code>13 or code==12):continue
            n=sub(g,g.name)
            if n is not None:self.obj['scenes'][0]['nodes'].append(n)
    def save(self,path):
        self.obj['buffers']=[dict(byteLength=len(self.raw))]
        header=json.dumps(self.obj,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
        header+=b' '*(-len(header)%4)
        size=28+len(header)+len(self.raw)
        with path.open('wb') as g:
            g.write(struct.pack('<4sIII4s',b'glTF',2,size,len(header),b'JSON'))
            g.write(header)
            g.write(struct.pack('<I4s',len(self.raw),b'BIN\x00'))
            g.write(self.raw)
        print('PORTABLE',size,'bytes',len(self.obj['nodes']),'nodes',len(self.obj['meshes']),'meshes',len(self.obj['images']),'tiles',self.ntri,'unique triangles',self.rendertris,'display triangles',flush=True)
def build(site,work):
    exp=Builder(work)
    exp.convert(site)
    exp.save(root/'滨江校区.glb')

def surroundings(scene,work):
    # Aligned to the campus and usable as an optional second layer.
    exp=Builder(work)
    exp.convert(scene,district_only=True)
    exp.obj['scenes'][0]['name']='街区和比例参照 · 配套背景'
    exp.save(root/'reference'/'街区环境.glb')
