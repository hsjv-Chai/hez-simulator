# SPDX-License-Identifier: GPL-3.0-or-later
"""Sparse understory at the lakeside, with separate, rooted patches in 31.

The sweep and colours are inferred from the views across the stepping stones.
Do not fill the spaces between sites. The pond remains visible through them.
"""
from math import cos, sin, pi, tau
from random import Random

import numpy as np
from mathutils import Vector, Matrix

from kit import Shape, material, d
from survey_parts import require

_TAG = 'J11·湖廊·'
_KEY = _TAG+'岸丛'
_Z = Vector((0.,0.,1.))
_LEAF = ((.034,.078,.023),(.044,.11,.035),(.073,.144,.043),
         (.074,.179,.046),(.119,.214,.048),(.156,.232,.066),(.226,.288,.074))
# A narrow rim and two midribs. No foliage cards or opaque filler.
_FACES = tuple((6,i,(i+1)%6) for i in range(6)) + tuple((7,(i+1)%6,i) for i in range(6))


def _dir(a):
    return Vector((cos(a),sin(a),0.))


class _Patch:
    def __init__(self, seed, wood, tips, leaves):
        self.rng = Random(seed)
        self.wood,self.tips,self.leaves = wood,tips,leaves
        self.g = Shape()
        self.count = 0

    def leaf(self, root, a, tilt, tint):
        rand = self.rng.uniform
        length = rand(.086,.149)
        axis = _dir(a)*cos(tilt)+_Z*sin(tilt)
        roll = rand(-.88,.88)
        side = _dir(a+pi/2)
        side = side*cos(roll)+axis.cross(side)*sin(roll)
        n = axis.cross(side)
        span = side*(length*rand(.093,.129))
        rise = n*(length*rand(.063,.135))
        mid = root+axis*(length*.45)+rise*.86
        low = root+axis*(length*.24)+rise*.72
        high = root+axis*(length*.67)+rise*.84
        rim = [root,low-span,high-span*.78,root+axis*length,high+.84*span,low+.95*span]
        self.g.solid(rim+[mid+.00032*n,mid-.00032*n],_FACES,self.leaves[tint],range(12))
        self.count += 1

    def spray(self, p, angle, vigor):
        rand = self.rng.uniform
        direction = _dir(angle)
        cross = _dir(angle+pi/2)
        h = rand(.128,.274)*vigor
        reach = rand(.15,.325)
        sag = min(p.z+h-.146,rand(.091,.394))
        skew = rand(-.115,.115)
        tint = self.rng.randint(0,2)
        prev = p
        for k in range(3):
            t = (k+1)/3
            tip = p+direction*(reach*t*(1.34-.34*t))+cross*(skew*t*t)+_Z*(h*t-sag*t*t)
            self.g.rod(prev,tip,.00245-.0006*k,self.tips,3,.00185-.0006*k)
            count = self.rng.randint(6,9)
            for j in range(count):
                leaf_base = prev.lerp(tip,(j+rand(.03,.97))/count)
                a = angle+(-1 if j%2 else 1)*rand(.49,1.82)
                tilt = rand(-.41,.50)+h-.22-1.64*t*sag
                tone = min(6,tint+self.rng.randint(0,3)+int(t>.77 and h>.15))
                self.leaf(leaf_base,a,tilt,tone)
            prev = tip

    def grow(self, site):
        x,y,z,rx,ry,rz,yaw = site
        rand = self.rng.uniform
        phase = rand(0,tau)
        for i in range(11):
            a = tau*i/11+phase+rand(-.22,.22)
            outward = _dir(a)
            side = _dir(a+pi/2)
            spread = rand(.153,.615)
            height = rand(.83,1.31)-.274*spread
            root = _dir((i%3)*tau/3+phase)*.102+outward*rand(.022,.091)
            skew = rand(-.122,.155)
            bend = root+outward*(spread*.24)+side*skew+_Z*(height*rand(.233,.364))
            end = root+outward*spread+side*(skew*1.31)+_Z*height
            self.g.rod(root,bend,.0091,self.wood,5,.0057)
            self.g.rod(bend,end,.0057,self.wood,4,.0023)
            # Alternate side branches and finish with a slender arch.
            for j in range(8):
                u = (j+rand(.09,.92))/7 if j<7 else 1.
                p = bend.lerp(end,u)
                self.spray(p,a+(-1 if j%2 else 1)*rand(.49,2.13),.78+.77*u)
        coords = np.asarray(self.g.verts,dtype=float)
        coords[:,:2] *= np.asarray((rx,ry))/np.abs(coords[:,:2]).max(axis=0)
        coords[:,2] *= (.1+2*rz)/coords[:,2].max()
        self.g.verts = (coords+(x,y,z)).tolist()


def install(st,arc,sites):
    """Each site is (root x,y,z, canopy rx,ry,rz, yaw in radians)."""
    require(st.key==_TAG and st.full and st.s is None,'Bank vegetation belongs to 31')
    if not sites:
        return []
    require(not any(m.name.startswith(_KEY) for m in d.materials),'Bank foliage name collision')
    wood = material(_KEY+'细干',(.101,.074,.039),.77)
    tips = material(_KEY+'柔梢',(.111,.116,.046),.66)
    leaves = [material(_KEY+'叶'+str(i),rgb,.409+.026*(i%3)) for i,rgb in enumerate(_LEAF)]
    reports,variants = [],[]
    for i,site in enumerate(sites):
        x,y,z,rx,ry,rz,yaw = site
        label = '岸丛%02d'%(i+1)
        require(np.isfinite(site).all() and min(rx,ry,rz)>.18 and _TAG+label not in d.objects,label)
        if i<2:
            b = _Patch(1627+i*535,wood,tips,leaves)
            b.grow(site)
            ob = st.add('岸丛',label,b.g,origin=(x,y,z),angle=yaw)
            ob.data.set_sharp_from_angle(angle=1.17)
            ob['HZ2_叶片数'] = b.count
            variants.append((ob,rx,ry,rz))
            reports.append(dict(name=ob.name,triangles=len(ob.data.loop_triangles),leaves=b.count))
        else:
            source,width,depth,height = variants[i%2]
            ob = source.copy()
            ob.name = _TAG+label
            scales = Matrix.Diagonal((rx/width,ry/depth,(rz+.05)/(height+.05),1.))
            ob.matrix_world = st.basis @ Matrix.Translation((x,y,z)) @ Matrix.Rotation(yaw,4,'Z') @ scales
            st.group('岸丛').objects.link(ob)
            st.objects.append(ob.name)
            reports.append(dict(name=ob.name,triangles=0,shared=source.name))
    return reports
