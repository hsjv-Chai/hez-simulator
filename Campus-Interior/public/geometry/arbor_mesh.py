# SPDX-License-Identifier: GPL-3.0-or-later
"""Read native nursery topology, route limbs to existing tips and keep leaf meshes."""
from math import pi, sin, cos
import hashlib
import numpy as np
from arbor_form import Wood, Path, crown, spire, shoot, circle, mix, norm, perp, unit, UP, X

BARK = '树皮·香樟'
PAINT = '泛水·粉白'
TWIG = '深褐·树枝'
LEAF = '叶片 · '
BRIDGE = 'J2·淳佑桥 · 通道上方柳梢'
STAIRS = 'J5·东端·西阶·树冠让行'
EXTRAS = ('梯厅外侧 · 伸向弧墙的树冠','门前西侧 · 挑枝与低垂树冠','垂枝 · 录屏 A')
PREFIX = ('乔木 · ','合 · 乔木 · ','J3·局部收冠·','J3·泳馆周边·','远树 · ')
# [base, left, tip, right, valley], matching nursery.blades.
BLADE_UV = np.array(((.5,0.),(0.,.493),(.5,1.),(1.,.493),(.5,.493)),'f')


def selected(name):
    return name.startswith(PREFIX) or name in (BRIDGE,STAIRS) or name in EXTRAS


def classify(name):
    if name in EXTRAS:
        return 'overhang'
    if name.startswith('远树 · '):
        return 'distant'
    if name.endswith(' 远') or '悬铃木' in name or '梧' in name:
        return 'street'
    if '柳' in name:
        return 'willow'
    if '杉' in name or '柏' in name:
        return 'spire'
    if '樟' in name or '桂0' in name or name==STAIRS:
        return 'wide'
    return 'garden'


def vertex_digest(v):
    return hashlib.sha256(np.ascontiguousarray(v,dtype='<f4')).hexdigest()


def intervals(mask):
    edges = np.flatnonzero(np.diff(np.r_[False,mask,False]))
    return [(int(a),int(b)) for a,b in edges.reshape((-1,2))]


class Native:
    def __init__(self, name, materials, v, l, f, mat, sm, uv=None, **_):
        self.name = name
        self.style = classify(name)
        self.v, self.l, self.mat, self.sm = v,l,mat,sm
        self.f = np.r_[f[:len(mat)],np.int32(len(l))]
        self.sizes = np.diff(self.f)
        self.uv = np.zeros((len(l),2),'f') if uv is None else uv
        self.leaf = np.array([x.startswith(LEAF) for x in materials])[mat]
        self.blades = []
        self.keep = np.ones(len(mat),bool)
        bark = materials.index(BARK) if BARK in materials else len(materials)
        self.wood = Wood(bark,materials.index(PAINT) if PAINT in materials else bark,
                         materials.index(TWIG))
        self.wood.meta.update(style=self.style,mesh=name)
        self.runs = intervals(self.leaf)
        self.twig_count = 0

    def tube(self, i, n):
        """Decode one native, uncapped cylinder and schedule it for replacement."""
        j = int(self.l[self.f[i]])
        if (not self.keep[i:i+n].all() or self.sizes[i]!=4 or
            self.l[self.f[i]+3]-j != n or self.l[self.f[i+n]-1]!=j+2*n-1):
            raise ValueError(('Unexpected wood layout',self.name,i,j,n))
        self.keep[i:i+n] = False
        points = self.v[j:j+2*n].astype(float).reshape((2,n,3))
        c = points.mean(1)
        r = np.linalg.norm(points-c[:,None,:],axis=2).mean(1)
        return (c[0],r[0]),(c[1],r[1])

    def broadleaf(self, stations):
        # A native crown has 7, 8, 9 or 13 woody targets. Two high detail
        # species also have 17 pendant groups originally radiating from the top.
        i = 86
        ends, sprouts = [], []
        while i < self.runs[0][0] and self.mat[i]==self.wood.bark:
            _,mid = self.tube(i,7)
            elbow,tip = self.tube(i+7,6)
            if norm(mid[0]-elbow[0])>.045:
                raise ValueError(('Detached upper arm', self.name,i))
            ends.append(tip[0])
            i += 13
            follow = []
            while i < self.runs[0][0] and self.mat[i]==self.wood.twig:
                step = int(self.l[self.f[i]+3]-self.l[self.f[i]])
                if step==3:
                    break
                if step==5:
                    _,b = self.tube(i,5)
                    follow.append(b[0])
                elif step!=4:
                    raise ValueError(('Unexpected twig',self.name,i,step))
                i += step
            sprouts.append(follow)
        if len(ends) not in (7,8,9,30):
            raise ValueError(('Unknown broadleaf crown',self.name,len(ends)))
        high = 12 if len(ends)==30 else len(ends)-1
        crown(self.wood,stations,ends,self.style,high)
        # All the original tertiary twigs are retained. Route one new shoot to
        # every original endpoint, including the willow curtains by the bridge.
        for i,(path,tips) in enumerate(zip(self.wood.paths,sprouts)):
            offsets = (.69,.53,.79,.60,.86,.725,.64,.81)
            if self.style=='willow':
                offsets = (.55,.83,.91,.74,.64,.88)
            if i==high:
                offsets = (.918,.85,.96,.878,.89,.94,.82,.865)
            for j,target in enumerate(tips):
                shoot(self.wood,path,offsets[j],target,i*11+j)
        self.wood.meta['endpoints'] = len(ends)
        self.wood.meta['shoot_count'] = sum(map(len,sprouts))

    def conifer(self, stations):
        _,tip = self.tube(86,8)
        stem = spire(self.wood,stations,tip[0])
        k = 94
        for j in range(96):
            a,elbow = self.tube(k,5)
            _,end = self.tube(k+5,4)
            base = stem.at(a[0][2],height=True)[0]
            path = Path((base,elbow[0],end[0]),(a[1],elbow[1],end[1]))
            self.wood.tube(path,6,origin=base[2])
            k += 9
            for i in range(5):
                _,b = self.tube(k,4)
                start = mix(elbow[0],base,i/5.)
                self.wood.tube(Path((start,b[0]),(.0093,.0041)),4,self.wood.twig)
                k += 4
        if k!=self.runs[0][0]:
            raise ValueError('Unexpected conifer tier count')
        self.wood.meta.update(endpoints=96,shoot_count=480)

    def blades_uv(self, start, stop, count, missing=0):
        """Map the midrib along the blade. Keep every existing leaf and fold."""
        per = 4 if count==5 else 2
        n = (stop-start)//per
        first,last = self.f[start],self.f[stop]
        vi = self.l[first:last]
        base = int(vi[0])
        if not n or n*per!=stop-start or vi.max()-base!=n*count-1:
            raise ValueError(('Unknown blade layout',self.name,start,stop))
        self.uv[first:last] = BLADE_UV[(vi-base)%count]
        self.blades.append((base,n,count))
        if missing:
            # Sparse source meshes omit the stems carrying a spray. The two
            # end leaves recover its original centreline exactly (nursery.spray).
            bases = self.v[base:base+count*n:count].reshape((-1,missing,3)).astype(float)
            axes = (bases[:,-1]-bases[:,0])/(1.004-.095)
            feet = bases[:,0]-.095*axes
            self.add_stems(feet,bases[:,-1])
            return feet

    def add_stems(self, roots, tips):
        # Batched triangular shoots match the close-up canopy in the web model.
        # A small diameter is sufficient even for the smallest crown templates.
        for root,tip in zip(roots,tips):
            d = norm(tip-root)
            if d<.0001:
                raise ValueError('Short twig')
            r = min(.008,d*.0105)
            self.wood.tube(Path((root,tip),(r,r*.47)),3,self.wood.twig)
        self.twig_count += len(roots)

    def align_sprays(self):
        # Locally pruned trees can have twisted three-sided twigs where the
        # old clearance deformation squeezed only one end of a spray. Test
        # both triangulations. Reframe the two rims about the same centres.
        rows = np.where(self.keep & (self.sizes==4) & (self.mat==self.wood.twig))[0]
        ids = self.l[self.f[rows,None]+np.arange(4)]
        a,b,c,d = self.v[ids].astype(float).transpose(1,0,2)

        def folded(x,y,z,w):
            u,v = np.cross(y-x,z-x),np.cross(z-x,w-x)
            return (u*v).sum(1) < .5*np.linalg.norm(u,axis=1)*np.linalg.norm(v,axis=1)

        repairs = set()
        for i,j,k,h in ids[folded(a,b,c,d)|folded(b,c,d,a)]:
            if h-i!=3:
                raise ValueError('Unexpected compressed twig')
            repairs.add(int(min(i,j)))
        fixed = set()
        for first in sorted(repairs):
            # Locate the whole connected rod independently of its orientation.
            group = np.flatnonzero(np.any(ids==first,axis=1))
            rim = int(ids[group].min())
            if not (len(group)==2 and np.max(ids[group])==rim+5):
                raise ValueError('Changed twig layout '+self.name)
            if rim in fixed:
                continue
            verts = self.v[rim:rim+6].astype(float).reshape(2,3,3)
            centre = verts.mean(1)
            axis = unit(centre[1]-centre[0])
            offset = verts-centre[:,None]
            radial = offset-(offset@axis)[:,:,None]*axis
            direction = unit(radial[0,0])
            size = np.linalg.norm(radial,axis=2).mean(1)
            frame = circle(3)@np.stack((direction,np.cross(axis,direction)))
            self.v[rim:rim+6] = (centre[:,None]+size[:,None,None]*frame).reshape(-1,3)
            fixed.add(rim)
        self.wood.meta['reframed_twigs'] = len(fixed)

    def tree(self):
        stations = []
        for i in range(4):
            a,b = self.tube(11*i,11)
            if i==0:
                stations.append(a)
            stations.append(b)
        for k in range(7):
            self.tube(44+6*k,6)
        if self.style=='spire':
            self.conifer(stations)
        else:
            self.broadleaf(stations)
        self.align_sprays()
        for i,(start,stop) in enumerate(self.runs):
            if self.style=='willow':
                self.blades_uv(start,stop,4,4 if i else 0)
            elif self.style=='spire':
                self.blades_uv(start,stop,4,4)
            elif self.name.endswith(' 远'):
                self.blades_uv(start,stop,4,5)
            elif len(self.runs)==2 and i==0:
                self.blades_uv(start,stop,5,6)
            else:
                self.blades_uv(start,stop,5)

    def finish(self):
        """Concatenate new wood with untouched native vertices and polygon loops."""
        nv, nl, sizes, nm, nuv = self.wood.arrays()
        meta = self.wood.meta
        kept = np.repeat(self.keep,self.sizes)
        loops = self.l[kept]
        used = np.zeros(len(self.v),bool)
        used[loops] = True
        mapping = np.cumsum(used,dtype='i') - 1 + len(nv)
        # Record compact ranges for an independent check after reopening.
        meta.update(wood_vertices=len(nv),wood_faces=len(nm),new_twigs=self.twig_count)
        blocks = []
        for base,n,count in self.blades:
            ids = mapping[base:base+n*count]
            if len(ids)!=n*count or not np.all(np.diff(ids)==1):
                raise ValueError('Crown indices broken')
            blocks.append([int(ids[0]),int(n),int(count)])
        meta['blades'] = blocks
        meta['leaf_count'] = sum(n for _,n,_ in blocks)
        meta['canopy_sha256'] = vertex_digest(np.concatenate(
            [self.v[a:a+n*q] for a,n,q in self.blades]))
        meta['source_vertices'] = len(self.v)
        meta['source_faces'] = len(self.mat)
        return dict(v=np.concatenate((nv,self.v[used])), l=np.r_[nl,mapping[loops]],
                    sizes=np.r_[sizes,self.sizes[self.keep]], mat=np.r_[nm,self.mat[self.keep]],
                    uv=np.concatenate((nuv,self.uv[kept])),
                    sm=np.r_[np.ones(len(nm),bool),self.sm[self.keep]],meta=meta)


    def distant(self):
        # context.low_tree places 21 opaque balls behind 126 outer sprays.
        # Reuse their centres and the original extremities, grow wood between
        # them and replace the solid fill with individual, folded inner leaves.
        if (len(self.v)!=6692 or self.l[self.f[744]]!=644 or
            self.runs!=[(9,3768)]):
            raise ValueError('Unknown distant tree')
        centres = self.v[14:644].astype(float).reshape((21,30,3)).mean(1)
        self.keep[:744] = False
        z = self.v[0,2]
        stations = [(np.array((x,y,h)),r) for x,y,h,r in (
                    (0.,0.,z,.275),(0.,0.,.2,.224),(.025,-.012,1.194,.19),
                    (-.046,-.022,1.62,.157),(.046,.085,2.91,.124))]
        crown(self.wood,stations,centres,'street',20)
        feet = self.blades_uv(744,3768,4,4).reshape((21,6,3,3)).mean(axis=2)
        rng = np.random.default_rng(8234+int(self.name[-1]))
        for i,group in enumerate(feet):
            p = centres[i]
            for j,q in enumerate(group):
                u = unit(q-p)
                a = unit(np.cross(u, X if abs(u[2])>.94 else UP))
                b = np.cross(u,a)
                self.wood.tube(Path((p,q),(.019,.006)),3,self.wood.twig)
                for h in range(8):
                    t = (h+.65)/8.5
                    angle = (i*6+j+h)*2.39996 + rng.uniform(-.39,.39)
                    side = cos(angle)*a+sin(angle)*b
                    start = mix(p,q,t)
                    direction = unit(u*.49+side+UP*rng.uniform(-.37,.56))
                    length = rng.uniform(.45,.88)
                    mid = start+.49*length*direction
                    cross = np.cross(u,side)*length*.31
                    mid += .047*u
                    ring = self.wood.ring([start,mid+cross,start+direction*length,mid-cross])
                    color = int(self.mat[744+(i*6+j)*24+2*h])
                    for face in ((0,2,1),(2,0,3)):
                        self.wood.face([ring[k] for k in face],color,BLADE_UV[list(face)])
        self.wood.meta.update(endpoints=21,inner_blades=21*6*8,shoot_count=126)

    def overhang(self, supports, transform):
        # The clock project added two canopy extensions and a film-only
        # foreground limb rooted at the old camphor's elbow. Each former
        # five-rod fan now grows on the actual supporting camphor branches.
        bark = self.mat==self.wood.bark
        caps = np.where(bark & (self.sizes>=8))[0]
        pts = np.array([self.v[self.l[self.f[i]:self.f[i+1]]].mean(0)
                        for i in caps],dtype=float).reshape((-1,10,3))
        film = self.name==EXTRAS[2]
        if len(pts)!=(2 if film else 5):
            raise ValueError('Different camphor overlay')
        self.keep[bark] = False
        def pos(q):
            return transform[:3,:3]@q+transform[:3,3]
        chosen = []
        joins = []
        for i,cap in enumerate(pts[:1] if film else pts):
            near,tip = (pts[-1,7],pts[-1,9]) if film else (cap[7],cap[9])
            options = []
            for j,path in enumerate(supports):
                # Give the film-only foreground branch its own staggered
                # attachment when it is visible with the two public crowns.
                if film:
                    levels = (.332,.452,.572,.745) if j<4 else (.56,.64)
                elif j<4:
                    levels = (.315,.385,.49,.595,.70,.81)
                else:
                    levels = (.49,.695,.81)
                for t in levels:
                    pt,r,d = path.at(t)
                    p = pos(pt)
                    delta = near-p
                    if p[2]>near[2]-.38 or norm(delta)<.57:
                        continue
                    tangent = unit(transform[:3,:3]@d)
                    need = min(.081,.012+.011*norm(delta))
                    score = (norm(delta) - .61*float(tangent@unit(delta)) +
                             48.*max(0.,need-.78*r) +
                             sum(max(0.,1.-norm(p-x))*1.8 for x in chosen))
                    options.append((score,j,t))
            _,j,t = min(options)
            start,r,d = supports[j].at(t)
            p = pos(start)
            chosen.append(p)
            joins.append([j,t,len(self.wood.verts)])
            r = min(.081,r*.78)
            delta = near-p
            steer = unit(transform[:3,:3]@d)
            path = [(p,r)]
            for u in (.15,.33,.52,.73,.89):
                point = mix(p,near,u) + (.13*norm(delta)*steer+UP*.17)*sin(pi*u)
                point += perp(delta)*.04*sin(pi*u)*cos(i*2.39)
                path.append((point,r*(1.-.66*u)))
            path.extend([(near,r*.36),(tip,r*.21)])
            self.wood.tube(Path(*zip(*path)),8,origin=p[2])
        self.wood.meta['grafts'] = joins
        if film:
            # Veins in the nearest foreground shot have their own geometry.
            # The outer 20 vertices form the folded blade, followed by ribs.
            uv = np.array([(.5,0.),*((x,y) for y in (.083,.216,.43,.63,.789,.909)
                                     for x in (0.,.5,1.)),(.5,1.)])
            for a,b in self.runs:
                if b-a!=42:
                    raise ValueError('Unexpected hero leaf')
                i,j = self.f[a],self.f[a+14]
                base = int(self.l[i])
                self.uv[i:j] = uv[self.l[i:j]-base]
                self.uv[j:self.f[b]] = (.5,.5)
                self.blades.append((base,1,76))
        else:
            self.blades_uv(*self.runs[0],5)
