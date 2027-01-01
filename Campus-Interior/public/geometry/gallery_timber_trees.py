# SPDX-License-Identifier: GPL-3.0-or-later
"""Two existing camphors next to the new timber walk, in scene 31 only.

Both old trunks occluded smaller trees in V07. Retain the linked crowns
on the slope and behind the pavilion. Lean is estimated for clearance.
"""
from math import radians
from mathutils import Matrix, Vector

from kit import scene
from gallery_fittings import TAG
from gallery_pergola import basis, baseline
from survey_parts import require, tree

# Source, horizontal coordinates in the garden, ground level, outward normal,
# outward inclination, vertical scale. Preserve the original linked crowns.
TREES = (
    ('香樟.040',-.2834,27.9015,1.494,-.94,.34,2.1,1.109),
    ('香樟.058',18.364,32.4526,1.150,.45,-.89,3.8,1.07),
)


LANDINGS = {'香樟.040':(-7.25,21.25),'香樟.058':(24.3,20.7)}


def pose(ob,row):
    _,u,v,level,nx,ny,angle,tall = row
    local = baseline().inverted()@ob.matrix_world
    p = local.translation
    require(abs(p.x-u)<.002 and abs(p.y-v)<.002,'Camphor origin')
    lean = Matrix.Rotation(radians(angle),4,Vector((-ny,nx,0.)).normalized())
    eye = lean@local@Matrix.Diagonal((1.,1.,tall,1.))
    eye.translation = (*LANDINGS[row[0]],level-.038)
    return basis()@eye


def originals():
    sc,src = scene('31'),scene('01')
    changes = {}
    for row in TREES:
        name = row[0]
        ob = sc.objects[name]
        require(src.objects[name]==ob and not ob.parent and len(ob.data.vertices)>100000,
                'Timber camphors must be single source instances')
        copy = ob.copy()
        copy.name = TAG+'廊侧'+name
        copy.matrix_world = pose(ob,row)
        copy['HZ2_基准'] = name
        copy['HZ2_依据'] = 'V06 与 V07，避开木廊近处的细树，保留远坡及亭后的宽冠，遮挡侧位置和倾角估计。'
        changes[name] = copy
    return changes


def verify():
    from gallery_wood import MOUND,EAVES,BEAMS,POSTS,SCREENS,TABLETS,SEATS
    sc,src = scene('31'),scene('01')
    mx = basis()
    bed = tree([sc.objects[TAG+MOUND]],mx)
    porch = tree([sc.objects[TAG+k] for k in (EAVES,BEAMS,POSTS,SCREENS,TABLETS,SEATS)],mx)
    positions = []
    for row in TREES:
        name = row[0]
        old = src.objects[name]
        ob = sc.objects[TAG+'廊侧'+name]
        require(name not in sc.objects and ob.data==old.data and list(ob.users_scene)==[sc],
                'Original and timber walk must share the tree mesh')
        target = pose(old,row)
        require(max(abs(x-y) for a,b in zip(target,ob.matrix_world) for x,y in zip(a,b))<.002,
                'Camphor transform')
        p = mx.inverted()@ob.matrix_world.translation
        foot = bed.ray_cast(p+Vector((0.,0.,1.)),(0.,0.,-1.),2.)[0]
        require(foot and .033<foot.z-p.z<.043,'Timber root contact')
        require(not porch.overlap(tree([ob],mx)),name+' in timber structure')
        positions.append([round(x,3) for x in p])
    return dict(collars=positions,overlaps=0)
