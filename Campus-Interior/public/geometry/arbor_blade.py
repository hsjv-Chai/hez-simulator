# SPDX-License-Identifier: GPL-3.0-or-later
"""Translate the tour shader's leaf outline to editable Blender faces."""
import numpy as np


def edge(t):
    # Campus-Plaza/src/surfaces.js clips the web blade to this profile.
    # The native folded blades already have a pair of vertices at t=.493.
    return 4.*t*(1.-t)*(1.13-.32*t)


def outline(data, leaf_slots):
    """Add four rim points per leaf without moving the root, tip or midrib.

    Keep the number of faces and the two sides of the fold. The outer edges
    of each native triangle become a short arc, also visible in solid mode.
    No alpha sorting, texture cutouts or camera-facing geometry are required.
    """
    info = data['meta']
    count = info['blades'][0][2]
    if count==76:
        return  # The film-only closeup already has a sculpted edge and veins.
    if count==5:
        # 0=root, 1=left, 2=tip, 3=right, 4=fold, 5..8=added edge samples.
        faces = np.array(((0,4,1,5),(1,4,2,6),(2,4,3,7),(3,4,0,8)))
    elif count==4:
        faces = np.array(((0,2,6,1,5),(2,0,8,3,7)))
    else:
        raise ValueError('Unexpected blade '+info['mesh'])
    v,l,sizes = data['v'],data['l'],data['sizes']
    leaf = np.isin(data['mat'],leaf_slots)
    rows = np.flatnonzero(leaf).reshape((-1,len(faces)))
    before = np.cumsum(sizes,dtype='i')-sizes
    base = l[before[rows[:,0]]]
    total = len(base)
    if total!=info['leaf_count']+info.get('inner_blades',0) or not np.all(sizes[leaf]==3):
        raise ValueError('Unexpected spray layout '+info['mesh'])
    root,left,tip,right = (v[base+i] for i in range(4))
    mid = v[base+4] if count==5 else root+.493*(tip-root)
    coords = []
    uv = [[.5,0.],[0.,.493],[.5,1.],[1.,.493],[.5,.493]]
    lo,hi = v.min(0),v.max(0)
    for end,sign,t in ((left,-1,.195),(left,-1,.765),(right,1,.765),(right,1,.195)):
        w = edge(t)/edge(.493)
        # Near a facade the crown has been locally compressed and its
        # midrib can be bent. Stay in the actual plane of each half-blade.
        u = t/.493 if t<.493 else (1.-t)/.507
        end0 = root if t<.493 else tip
        chord = (1.-u)*end0+u*end
        bulge = (w-u)*(end-mid)
        # Limit the step along the plane, not individual XYZ components.
        limit = np.where(bulge>0.,hi,lo)
        cap = np.divide(limit-chord,bulge,out=np.ones_like(bulge),where=abs(bulge)>1.e-9)
        coords.append(chord+bulge*np.clip(cap.min(1,keepdims=True),.001,1.))
        uv.append([.5+.5*sign*w,t])
    add = np.stack(coords,axis=1).reshape((-1,3))
    new = np.arange(4*total,dtype='i').reshape((-1,4))+len(v)
    ids = np.column_stack((base[:,None]+np.arange(5,dtype='i'),new))
    old_mask = np.repeat(leaf,sizes)
    sizes[leaf] = faces.shape[1]
    mask = np.repeat(leaf,sizes)
    loops = np.empty(len(mask),dtype='i')
    uvs = np.empty((len(mask),2),dtype='f')
    loops[~mask] = l[~old_mask]
    loops[mask] = ids[:,faces].ravel()
    uvs[~mask] = data['uv'][~old_mask]
    uvs[mask] = np.tile(np.asarray(uv,'f')[faces.ravel()],(total,1))
    data.update(v=np.vstack((v,add)),l=loops,uv=uvs)
    info['rounded_leaves'] = total
