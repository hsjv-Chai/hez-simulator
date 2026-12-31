# SPDX-License-Identifier: GPL-3.0-or-later
"""Transfer the existing lettering onto the measured bays in scene 31.
Each position is a station along the original fascia, before gallery_bay.stretch.
"""
import numpy as np
from mathutils import Vector
from lake_details import _WHITE, _START, _PITCH
from survey_parts import require

CREST = '横幅 17 · 竺可桢长廊校徽'
MID = 4.64745


def station(j):
    # Emblem, 培 through 与, 人 through comma, 追 through 引. The remaining
    # stations are interpolated using the reverse view and the last columns.
    if j==-1:
        return 3.92
    if j<=7:
        return 4.92+1.03*j
    if j<=12:
        return 12.13+1.27*(j-7)-(.17 if j==12 else 0.)
    if j<=18:
        return 19.75+1.39*(j-13)-(.14 if j==17 else 0.)
    return 26.70+1.38*(j-18)


def fit(arc,ob,key):
    # Nearest projection onto the actual segments. Recover both skins of
    # each extruded character rather than shifting the whole mesh rigidly.
    vertices = ob.data.vertices
    mat = ob.matrix_world
    inv = mat.inverted()
    pts = np.array([tuple(mat@v.co) for v in vertices])
    edge = np.array(arc.points)[:,:2]
    step = np.diff(edge,axis=0)
    length = np.linalg.norm(step,axis=1)
    unit = step/length[:,None]
    delta = pts[:,None,:2]-edge[None,:-1]
    along = np.clip((delta*unit).sum(axis=2),0.,length)
    offset = delta-unit*along[:,:,None]
    i = (offset**2).sum(axis=2).argmin(axis=1)
    row = np.arange(len(pts))
    depth = (offset[row,i]*unit[i,::-1]*[1.,-1.]).sum(axis=1)
    s = np.array(arc.station)[i]+along[row,i]
    if key==CREST:
        # The original red motif lies above the white disk. Keep that depth
        # order and its curvature. Flattening to two skins erases the motif.
        require(len(vertices)==1952 and 5.58<(min(s)+max(s))*.5<5.64,key)
        centre = (min(s)+max(s))*.5
        mat.translation = arc.pos(station(-1),.035,MID)
        ob.matrix_world = mat
        inv = mat.inverted()
        for k,v in enumerate(vertices):
            position = station(-1)+(s[k]-centre)*.824
            face = .035+1.23*(depth[k]-.038)
            v.co = inv@Vector(arc.pos(position,face,MID+(pts[k,2]-MID)*.824))
        ob.data.update()
        ob['图文位置'] = '按两向视线取首跨柱间，保留原有校徽分色与浮雕层次。'
        return
    index = np.rint((s-_START)/_PITCH).astype(int)
    groups = list(range(14) if key==_WHITE else range(14,27))
    require(sorted(set(index))==groups,'Check the source inscription')
    for j in groups:
        group = np.flatnonzero(index==j)
        lo,hi = min(s[group]),max(s[group])
        require(.21<hi-lo<.94,key)
        centre = (lo+hi)*.5
        size = .79 if j<8 else .941
        for k in group:
            position = station(j)+(s[k]-centre)*size
            z = MID+(pts[k,2]-MID)*.887
            face = .044 if depth[k]>.0354 else .027
            vertices[int(k)].co = inv@Vector(arc.pos(position,face,z))
    ob.data.update()
    ob['图文位置'] = '以首跨柱间的校徽、培字和对向中段各字排布复核。保持字形源网格，末段间隔为估计。'
