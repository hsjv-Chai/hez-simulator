# SPDX-License-Identifier: GPL-3.0-or-later
"""Small, arching tufts around the trees and rocks, confined to 31.

At unit scale the leaves rise ~20 cm from a ~12 cm foot and spread ~35 cm.
Four reusable tufts include one with small flowering weeds at its edge.
Leaf habits and scattered dry tips are an interpretation of the winter views.
"""
from math import cos, sin, pi, tau
from random import Random

import numpy as np
from mathutils import Matrix, Vector

from kit import Shape, d, material
from survey_parts import ball, require

_TAG = 'J11·湖廊·'
_ID = _TAG+'沿阶草'
_COLOUR = '沿阶草叶色'
_Z = Vector((0.,0.,1.))
_GREENS = ((.019,.051,.014),(.026,.079,.019),(.039,.097,.019),
           (.051,.134,.031),(.077,.157,.036),(.105,.179,.036),
           (.131,.211,.042),(.171,.221,.053))
_DRY = ((.135,.083,.019),(.193,.144,.037),(.237,.179,.076),(.284,.223,.088))


def _dir(a):
    return Vector((cos(a),sin(a),0.))


def _leaf_material(name, rgb, rough):
    m = material(_ID+name,rgb,rough)
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['IOR'].default_value = 1.41
    shade = nt.nodes.new('ShaderNodeVertexColor')
    shade.layer_name = _COLOUR
    shade.location = (-520,270)
    nt.links.new(shade.outputs['Color'],bs.inputs['Base Color'])
    return m


class _Tuft:
    def __init__(self, variety, green, dry):
        self.rng = Random(3509+137*variety)
        self.green,self.dry = green,dry
        self.g = Shape()
        self.colours = []
        self.leaves = self.straw = self.flowers = 0
        self.variety = variety

    def blade(self, root, a, age):
        rng = self.rng
        rand = rng.uniform
        dry = age>.67 and rng.random() < (.29 if self.variety==2 else .17)
        tint = rng.choice(_DRY) if dry else _GREENS[min(7,rng.randrange(5)+int(3.45*(1.-age)))]
        faded = not dry and rng.random() < .195
        tip = rng.choice(_DRY) if faded else tint
        length = rand(.149,.232)+age*.047
        width = rand(.00169,.00304)*(.78 if dry else 1.)
        lean = rand(-.147,.186)+.18*age
        sag = rand(.91,1.58)+age*1.685+(.27 if dry else 0.)
        # Keep the tip above ground even on fully bent older blades.
        sag = min(sag,3.087-2*lean)
        power = 1.01+.17*(1.-age)
        sweep = rand(-.79,.81)
        roll,twist = rand(-.56,.56),rand(-1.13,1.13)
        segments = 8+int(age*5)
        pts,faces = [],[]
        p = root.copy()
        for j in range(segments+1):
            t = j/segments
            if j:
                # Integrate the blade tangent. Older outer blades turn more
                # sharply at the unsupported tip and lie down near the soil.
                mid = (j-.5)/segments
                angle = lean+sag*mid**power
                tangent = _dir(a+sweep*mid**1.47)*sin(angle)+_Z*cos(angle)
                p += tangent*(length/segments)
            base = .42+.58*min(1.,t*2.85)
            tint_t = tip if j==segments else tint
            if j==segments:
                pts.append(p.copy())
                self.colours.append((*tint_t,1.))
                break
            azimuth = a+sweep*t**1.47
            tilt = lean+sag*t**power
            axis = _dir(azimuth)*sin(tilt)+_Z*cos(tilt)
            side = _dir(azimuth+pi/2)
            turn = roll+twist*t
            side = side*cos(turn)+axis.cross(side)*sin(turn)
            normal = axis.cross(side)
            half = width*(.69+.31*sin(pi*t))*(1.-.64*t**4)
            pts.extend((p-half*side,p+half*side,p+normal*(half*.192)))
            for factor in (.84,1.05,1.31):
                self.colours.append(tuple(base*factor*c for c in tint_t)+(1.,))
        for j in range(segments):
            for k in range(3):
                u,v = 3*j+k,3*j+(k+1)%3
                faces.append((u,v,v+3,u+3) if j<segments-1 else (u,v,3*segments))
        faces.append((2,1,0))
        self.g.solid(pts,faces,self.dry if dry else self.green,range(len(faces)-1))
        self.leaves += 1
        self.straw += dry

    def clump(self):
        rand = self.rng.uniform
        count = (10,11,9,10)[self.variety]
        for k in range(count):
            phase = tau*k/count+rand(-.15,.15)
            base = _dir(phase)*rand(.049,.079) if k else Vector((0.,0.,0.))
            n = self.rng.randint(12,17)
            for j in range(n):
                age = (j+rand(.19,.89))/n
                a = phase+2.39996*j+rand(-.46,.46)
                root = base+_dir(a)*(.001+age*.010)-_Z*.002
                self.blade(root,a,age)
        p = np.asarray(self.g.verts,dtype=float)
        p[:,:2] *= .176/np.linalg.norm(p[:,:2],axis=1).max()
        # Widen the basal rosettes independently from the drooping tips.
        foot = np.linalg.norm(p[p[:,2]<0,:2],axis=1).max()
        weight = np.maximum(0.,1.-np.maximum(p[:,2],0.)/.095)**2
        radius = np.linalg.norm(p[:,:2],axis=1)
        weight *= np.clip((.131-radius)/.067,0.,1.)
        p[:,:2] *= (1.+(.059/foot-1.)*weight)[:,None]
        p[:,2] *= (.197+.008*sin(self.variety*4.18))/p[:,2].max()
        self.g.verts = p.tolist()
        if self.variety==3:
            self.weeds()
        self.colours.extend([(1.,1.,1.,1.)]*(len(self.g.verts)-len(self.colours)))

    def weeds(self):
        # Two very small flower heads and paired leaves grow beside one tuft.
        stem = material(_ID+'杂草',(.068,.137,.028),.57)
        petal = material(_ID+'小花瓣',(.67,.651,.572),.47)
        centre = material(_ID+'花蕊',(.53,.294,.041),.61)
        for s in range(2):
            a = -.98+.39*s
            root = _dir(a)*.059-_Z*.002
            bend = root+_dir(a+.49)*.053+_Z*(.066+.012*s)
            head = bend+_dir(a-.52)*.019+_Z*(.052+.018*s)
            self.g.rod(root,bend,.00082,stem,4,.00061)
            self.g.rod(bend,head,.00061,stem,4,.00046)
            for k in range(5):
                v = _dir(a+k*2.39996)
                w = _Z.cross(v)
                base = root.lerp(bend,.32+.146*k)
                mid = base+v*.013+_Z*.006
                ring = [base,mid-v*.005-w*.004,mid+v*.004-w*.005,
                        mid+v*.011-_Z*.001,mid+v*.004+w*.005,mid-v*.005+w*.004]
                faces = [(6,i,(i+1)%6) for i in range(6)]+[(7,(i+1)%6,i) for i in range(6)]
                self.g.solid(ring+[mid+_Z*.00036,mid-_Z*.00045],faces,stem,range(12))
            for k in range(5):
                p = head+_dir(a+tau*k/5)*.00293+_Z*(.00044*sin(k*2.12+a))
                ball(self.g,*p,.0023,.0023,.0012,petal,n=5,rows=3)
            ball(self.g,*head,.0021,.0021,.0017,centre,n=6,rows=3)
            self.flowers += 1

    def add(self, st, label, x, y, z, yaw):
        self.clump()
        self.g.verts = (np.asarray(self.g.verts)+(x,y,z)).tolist()
        ob = st.add('沿阶草',label,self.g,origin=(x,y,z),angle=yaw)
        me = ob.data
        me.set_sharp_from_angle(angle=1.33)
        layer = me.color_attributes.new(name=_COLOUR,type='FLOAT_COLOR',domain='POINT')
        layer.data.foreach_set('color',np.asarray(self.colours,dtype='f').ravel())
        me.update()
        ob['HZ2_草叶数'] = self.leaves
        ob['HZ2_枯叶数'] = self.straw
        ob['HZ2_小花数'] = self.flowers
        return ob


def install(st,arc,sites):
    """Each site gives the world root x,y,z, uniform scale and yaw in radians."""
    require(st.key==_TAG and st.full and st.s is None,'Sedge belongs to the lake walk in 31')
    if not sites:
        return []
    require(not any(m.name.startswith(_ID) for m in d.materials),'Sedge material name collision')
    green = _leaf_material('青叶',(.052,.125,.029),.419)
    dry = _leaf_material('枯叶',(.207,.152,.042),.647)
    variants,reports = [],[]
    rng = Random(11243)
    previous,flower = 3,3
    for i,site in enumerate(sites):
        x,y,z,scale,yaw = site
        label = '沿阶草%03d'%(i+1)
        require(np.isfinite(site).all() and scale>0 and _TAG+label not in d.objects,label)
        if i<4:
            plant = _Tuft(i,green,dry)
            ob = plant.add(st,label,x,y,z,yaw)
            variants.append(ob)
            reports.append(dict(name=ob.name,triangles=len(ob.data.loop_triangles),
                                leaves=plant.leaves,dry=plant.straw,flowers=plant.flowers))
        else:
            choices = [j for j in range(3) if j!=previous]
            if i-flower>=7 and rng.random()<.25:
                previous,flower = 3,i
            else:
                previous = rng.choice(choices)
            source = variants[previous]
            ob = source.copy()
            ob.name = _TAG+label
            st.group('沿阶草').objects.link(ob)
            st.objects.append(ob.name)
            reports.append(dict(name=ob.name,triangles=0,shared=source.name))
        ob.matrix_world = st.basis @ Matrix.Translation((x,y,z)) @ Matrix.Rotation(yaw,4,'Z') @ Matrix.Scale(scale,4)
    return reports
