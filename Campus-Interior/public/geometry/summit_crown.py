# SPDX-License-Identifier: GPL-3.0-or-later
"""A single removable spray above the existing camphor in scene 31.

The yellow-green tips move against the far brick facade in several views.
Depth is approximate. The stem behind the old crown is an interpolation,
not a new survey of the trunk. Nothing is grown on the distant gate trees.
"""
from math import sin, cos, tau
from random import Random

import bpy
import numpy as np
from arbor import arrays, digest, write
from arbor_blade import outline
from arbor_form import Wood, Path, unit, perp, UP, mix
from kit import scene
from summit_shell import M
from survey_parts import require

NAME='J5·窗外·旧樟侧枝'
HOST='香樟.002'
RING=289
# (fraction of leader, end of bough). Dimensions in the lookout's local axes.
TIPS=((.51, (7.63,-15.92,12.27)),(.57,(9.28,-17.38,12.15)),
      (.61, (7.86,-17.85,12.88)),(.66,(8.25,-15.32,13.05)),
      (.73, (9.56,-17.67,13.54)),(.76,(9.93,-16.29,13.68)),
      (.80, (8.15,-15.89,13.81)),(.82,(8.84,-14.64,13.74)),
      (.85, (9.13,-16.14,14.35)),(.87,(9.97,-15.44,14.47)),
      (.90, (9.86,-15.98,14.39)),(.915,(8.44,-14.33,14.23)),
      (.93, (9.14,-14.83,14.60)),(.954,(9.42,-15.31,14.51)))


def joint(host):
    mat=M.inverted()@host.matrix_world
    q=np.mean([mat@host.data.vertices[k].co for k in range(RING,RING+16)],axis=0)
    require(host.data.name=='乔木 · 樟0' and np.linalg.norm(q-[7.427,-17.329,6.548])<.005,
            'Camphor trunk moved')
    return q


def grow(base):
    rng=Random(123113)
    uniform=rng.uniform
    wood=Wood(1,0,2)
    spray=[]
    leader=Path([base,(7.70,-17.06,7.08),(7.89,-17.01,7.98),
                 (7.83,-16.79,9.06),(8.03,-16.74,10.22),(8.36,-17.08,11.56),
                 (8.56,-17.15,12.66),(8.65,-17.02,13.02),(8.99,-16.41,13.47),
                 (9.02,-15.87,13.85),(9.32,-15.28,14.29)],
                [.067,.064,.061,.057,.049,.044,.035,.030,.023,.019,.010])
    wood.tube(leader,12,origin=base[2])
    for i,(fraction,target) in enumerate(TIPS):
        p,r,tangent=leader.at(fraction)
        tip=np.asarray(target)
        curve=mix(p,tip,.45)+.123*tangent-.106*UP
        arm=Path([p,curve,tip],(r*.65,r*.47,.0058))
        wood.tube(arm,7,origin=p[2])
        phase=uniform(0,tau)
        for j in range(9):
            a,_,axis=arm.at(.21+j*.098)
            theta=phase+j*2.39996
            lateral=np.array([cos(theta),sin(theta),uniform(.06,.93)])
            end=a+unit(lateral+axis*.46)*uniform(.26,.59)
            bend=mix(a,end,.44)+.064*axis-.055*UP
            shoot=Path([a,bend,end],(.0051,.0038,.0018))
            wood.tube(shoot,5,2,origin=a[2])
            for k in range(6):
                start,_,d=shoot.at(.315+k*.134)
                theta+=2.4
                twig=unit([cos(theta),sin(theta),uniform(-.1,.9)]+.65*d)
                last=start+twig*uniform(.172,.324)
                stem=Path([start,mix(start,last,.5)-.033*UP,last],(.0023,.0014,.00068))
                wood.tube(stem,5,2,origin=start[2])
                # Along a curved stem, vary both tilt and fold. Each blade
                # shares its host's UV map and translucent reverse surface.
                for u in range(11):
                    root,_,dirn=stem.at(.083+.091*u)
                    theta+=2.4
                    delta=unit([cos(theta),sin(theta),uniform(-.95,.28)]+.65*dirn)
                    side=unit(perp(delta))
                    tilt=uniform(-.64,.64)
                    side=cos(tilt)*side+sin(tilt)*np.cross(delta,side)
                    normal=np.cross(delta,side)
                    length=uniform(.075,.154)
                    mid=root+length*(.493*delta+.078*normal)
                    span=side*length*uniform(.169,.253)
                    fold=mid-normal*length*uniform(.035,.083)
                    slot=rng.choice((7,3,6,6,4) if root[2]<13.31 else (6,4,4,5,5,5,5,5))
                    spray.append(((root,fold+span,root+length*delta,fold-span,mid),slot))
    v,l,n,mat,uv=wood.arrays()
    count=len(spray)
    shapes,slots=zip(*spray)
    ids=np.arange(count,dtype='i')[:,None,None]*5+len(v)
    faces=np.asarray(((0,4,1),(1,4,2),(2,4,3),(3,4,0)),dtype='i')
    meta=dict(mesh=NAME,blades=[[len(v),count,5]],leaf_count=count)
    data=dict(v=np.vstack((v,np.asarray(shapes,'f').reshape((-1,3)))),
              l=np.r_[l,(ids+faces).ravel()],
              sizes=np.r_[n,np.full(4*count,3,dtype='i')],
              mat=np.r_[mat,np.repeat(np.asarray(slots,'i'),4)],
              uv=np.vstack((uv,np.zeros((12*count,2),'f'))),
              sm=np.r_[np.ones(len(n),bool),np.zeros(4*count,bool)],meta=meta)
    outline(data,[3,4,5,6,7])
    return data


def apply():
    sc=scene('31')
    host=sc.objects[HOST]
    data=grow(joint(host))
    m=bpy.data.meshes.new(NAME)
    for mat in host.data.materials:
        m.materials.append(mat)
    write(m,data)
    ob=bpy.data.objects.new(NAME,m)
    sc.collection.objects.link(ob)
    ob.parent=host
    ob.matrix_parent_inverse=host.matrix_world.inverted()
    ob.matrix_basis=M
    ob['参考']='窗外近枝。叶梢为多帧估计，归干与枝杈走向为推测。仅场景 31。'
    sc.view_layers[0].update()
    return verify()


def verify():
    sc=scene('31')
    host=sc.objects[HOST]
    ob=sc.objects[NAME]
    require(ob.parent==host and list(ob.users_scene)==[sc] and
            list(ob.data.materials)==list(host.data.materials),'Camphor host or materials')
    d=arrays(ob.data)
    v=d['v']
    require(np.linalg.norm(np.mean(v[:12],axis=0)-joint(host))<.0002 and
            max(abs(a) for row in ob.matrix_world-M for a in row)<.0001,'Camphor joint')
    high=v[v[:,2]>14.25]
    require(len(high)>140 and 14.71<v[:,2].max()<15.65 and
            np.ptp(high[:,:2],axis=0).max()<3.55,'High spray')
    return dict(host=host.name,mesh=digest(**d),leaves=int(ob.data['HZ2_保留叶片']),
                tip_height_m=round(float(v[:,2].max()),3))
