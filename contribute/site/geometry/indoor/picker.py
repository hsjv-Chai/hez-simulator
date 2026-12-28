# SPDX-License-Identifier: GPL-3.0-or-later
"""Cutaways for the photo picker. Structural and seat locations from scene 31.
No images, camera data, desktop paths or user data are part of the result.
"""
from room_data import BASE, meta, find, one, root, mesh, transform, clusters, defaultdict, json, np, sh, Polygon, box
from functools import lru_cache
import math
import hashlib

# Warm mineral plaster, soft brick, maple and smoked blue glazing.
P={
    'ivory':'#F2EDE3','chalk':'#F8F6F0','plaster':'#E8DFCF','stone':'#D8D6CE',
    'limestone':'#D8C7B1','terra':'#C8795B','brick':'#BC705B','rust':'#A56153',
    'tile':'#E0DED5','tile2':'#E8E6DF','grout':'#BCBBB3','paving':'#C8CAC5','base':'#A3ABB0',
    'alum':'#677C86','frame':'#688394','glass':'#96BDCB','frost':'#B7D7DB',
    'birch':'#DBB382','maple':'#DAA66E','desk':'#E4BE83','wood':'#B67C55',
    'oak':'#A0654C','walnut':'#824F3C','green':'#49806E','blackboard':'#38695A',
    'mint':'#7AB7A0','sage':'#88ABA2','black':'#313F4D','metal':'#616C79',
    'satin':'#9CAFB0','gold':'#D59A49','amber':'#DB803C','leaf':'#689E78',
    'leaf2':'#86AB73','soil':'#8F7860','garden':'#97B981','red':'#B7564B',
    'cyan':'#428F9C','azure':'#73A0AF','court':'#D6A871','line':'#FFF6DB',
    'ochre':'#B67B4C','volley':'#FDE790','arch':'#D0A87D','seat':'#AA565A',
    'back':'#954449','seatdeck':'#DCCAB5','seatdeck2':'#D4C1AB','screen':'#415C6E',
    'copper':'#BC7A50','brushed':'#91A1AC','paper':'#ECE4CE','aisle':'#B79071',
    'burgundy':'#8D4654','charcoal':'#4C5054','gym-seat':'#3E8798','gym-back':'#32717E'
}

# Eight vertices. All faces are outward. Open bottoms of flat plinths and tables
# are omitted because only the top and sides can be seen in a cutaway.
FACES=np.array([[4,5,6],[4,6,7],[0,1,5],[0,5,4],[1,2,6],[1,6,5],
                [2,3,7],[2,7,6],[3,0,4],[3,4,7],[0,2,1],[0,3,2]])
CORNERS=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]])
def triplane(poly,z):
    """Triangulate the source footprint including re-entrant corners."""
    pp=sh.get_parts(sh.constrained_delaunay_triangles(poly))
    if not len(pp):return np.empty((0,3,3))
    xy=sh.get_coordinates(sh.orient_polygons(pp)).reshape(-1,4,2)[:,:3]
    return np.concatenate((xy,np.full((*xy.shape[:2],1),z)),axis=-1)
def prism(poly,z0,z1,side=True):
    triangles=[triplane(poly,z1)]
    if side:
        for g in sh.get_parts(sh.orient_polygons(poly)):
            for ring in (g.exterior,*g.interiors):
                x=np.array(ring.coords)
                lo=np.column_stack((x,np.full(len(x),z0)))
                hi=np.column_stack((x,np.full(len(x),z1)))
                triangles.extend([np.stack([lo[:-1],lo[1:],hi[1:]],axis=1),
                                  np.stack([lo[:-1],hi[1:],hi[:-1]],axis=1)])
    return np.vstack(triangles)
def projection(tri,tol=0.003):
    xy=tri[:,:,:2]
    a=xy[:,1]-xy[:,0];b=xy[:,2]-xy[:,0]
    xy=xy[np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])>1e-9]
    if not len(xy):return Polygon()
    return sh.union_all(sh.polygons(xy),grid_size=.0001).simplify(tol)

@lru_cache(None)
def localfoot(ind,idx,tol):
    v,t,_,_=mesh(ind)
    p=next(e for e in __import__('room_data').islands(ind) if e.idx==idx)
    return projection(v[t[p.ids]],tol)

def island(o,idx):
    p=clusters(o)[idx]
    assert p.idx==idx
    return p

def rr(x):
    # Convert to plain builtins for JSON (and canonicalize -0).
    return np.round(np.asarray(x),3).tolist()
def points(poly):
    return rr(np.asarray(sh.orient_polygons(poly).exterior.coords[:-1]))

class Area:
    def __init__(self,uid,place,floor,label,datum):
        self.uid=uid
        self.place,self.floor,self.label=place,floor,label
        self.datum=datum
        self.items=defaultdict(list)
        self.foot=[]
        self.source=set()
    def put(self,o,part,c,tri,foot=False):
        if len(tri)==0:return
        tr=transform(np.array(tri).reshape(-1,3,3),o['matrix'])
        self.items[(part,P[c])].append(tr)
        self.source.add(o['name'])
        if foot:self.foot.append(projection(tr))
    def rect(self,o,part,c,lo,hi,side=True,foot=False,closed=False):
        low,high=np.array(lo),np.array(hi)
        if min(high[:2]-low[:2])<.0008 or high[2]<low[2]:return
        corners=low+CORNERS*(high-low)
        self.put(o,part,c,corners[FACES[:(12 if closed else 10) if side else 2]],foot)
    def plate(self,o,part,c,lo,hi,dim):
        # Orthogonal centre plane for narrow supports, anchored in measured bounds.
        xyz=np.array(lo)+CORNERS*(np.array(hi)-lo)
        xyz[:,dim]=(np.array(hi)[dim]+np.array(lo)[dim])/2
        faces=(FACES[4:6] if dim==0 else FACES[2:4] if dim==1 else FACES[:2])
        self.put(o,part,c,xyz[faces])
    def block(self,o,p,part,c,cut=None,side=True,foot=False,z0=None,z1=None,shape=False,tol=.008):
        lo,hi=p.low.copy(),p.high.copy()
        if z0 is not None:lo[2]=z0
        if z1 is not None:hi[2]=z1
        if cut is not None:hi[2]=min(hi[2],cut)
        if hi[2]<=lo[2]+.0002:return
        if shape:
            poly=localfoot(o['mesh'],p.idx,tol)
            if poly.is_empty:return
            self.put(o,part,c,prism(poly,lo[2],hi[2],side),foot)
        else:self.rect(o,part,c,lo,hi,side,foot)
    def exact(self,o,p,part,c):
        vv,tt,_,_=mesh(o['mesh'])
        self.put(o,part,c,vv[tt[p.ids]])
    def box_at(self,o,i,*args,**kwargs):
        self.block(o,island(o,i),*args,**kwargs)
    def panel(self,o,p,part,c,cut=None):
        lo,hi=p.low.copy(),p.high.copy()
        if cut is not None:hi[2]=min(hi[2],cut)
        if hi[2]-lo[2]<.001:return
        self.plate(o,part,c,lo,hi,np.argmin(p.size))
    def export(self):
        groups=[]
        all_xyz=[]
        for (part,color),chunks in self.items.items():
            a=np.round(np.concatenate(chunks,axis=0),3)
            n=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
            a=a[np.einsum('ij,ij->i',n,n)>1e-12]
            if not len(a):continue
            a[a==0.]=0.
            all_xyz.append(a.reshape(-1,3))
            groups.append(dict(part=part,color=color,xyz=a.reshape(-1).tolist()))
        vv=np.concatenate(all_xyz)
        assert np.isfinite(vv).all()
        lo,hi=vv.min(0),vv.max(0)
        mid=(lo+hi)/2
        mid[2]=self.datum
        # Only ground-contact slabs contribute. Overhangs, neighbouring rooms
        # and provisional furniture must never create extra room coverage.
        poly=sh.union_all(self.foot,grid_size=.001)
        poly=poly.buffer(.003,join_style='mitre').buffer(-.003,join_style='mitre').simplify(.008)
        polys=sorted((p for p in sh.get_parts(poly) if p.area>.05),key=lambda p:-p.area)
        assert len(polys) and all(not p.interiors for p in polys), (self.uid,poly)
        assert all(p.is_valid for p in polys)
        result=dict(id=self.uid,place=self.place,floor=self.floor,label=self.label,
                    center=rr(mid),span=round(float(max(hi[:2]-lo[:2])),3),
                    boundary=points(polys[0]),groups=groups)
        if len(polys)>1:result['footprints']=[points(p) for p in polys]
        print(self.uid,len(groups),'groups',len(vv)//3,'tri','bounds',rr(lo),rr(hi),
              'coverage',round(sum(p.area for p in polys),2),
              'sources',len(self.source),'parts',len(polys))
        return result
