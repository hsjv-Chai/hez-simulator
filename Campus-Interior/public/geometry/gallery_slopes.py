# SPDX-License-Identifier: GPL-3.0-or-later
"""Winter garden next to the painted bays and the south end of the hall.

Plant crowns are located from the two approaching shots in V53. Heights
come from the actual turf triangles. Retain the gap between the two masses
of foliage where the pavilion path meets the apron at x=-126.45.
"""
from math import pi, sin, cos
from random import Random

from mathutils import Vector, Matrix

from kit import scene
from gallery_surface import PREFIX
from gallery_fittings import TAG
from gallery_forecourt import KERB, strip
from gallery_grass import collider, tuft, populate
from survey_parts import require

ROOTS = ((-120.497,103.365,.738,9),(-121.057,102.841,.867,11),
         (-121.31,102.272,1.091,14),(-120.267,102.661,.857,9),
         (-120.007,103.197,.588,7),(-121.932,102.266,1.096,14),
         (-122.551,101.993,1.206,15),(-122.94,101.412,.835,12),
         (-124.022,101.448,1.071,12),(-129.768,100.795,.933,10))

CLIPPED = ((-119.781,102.487,.577,.512,.44),(-120.813,102.111,.937,.768,.617),
           (-120.938,101.378,1.072,.763,.734),(-122.824,102.099,.719,.568,.519),
           (-123.437,101.745,.932,.605,.589),(-124.025,100.738,.722,.612,.662),
           (-124.841,101.059,.396,.379,.483),(-128.047,100.822,.921,.643,.703),
           (-129.214,100.068,1.191,.791,.853),(-130.36,99.881,.708,.476,.71),
           (-137.272,114.694,1.058,.815,.894),(-137.485,115.635,.961,.695,.88),
           (-138.974,114.454,.576,.429,.484))
AUTUMN = ((-123.043,101.074,.702,.628,.718),(-122.191,101.244,.643,.592,.783),
          (-124.973,101.835,.521,.419,.371),(-127.856,101.639,.559,.417,.386),
          (-128.557,101.337,.687,.584,.634),(-129.386,101.238,.623,.453,.59),
          (-130.197,100.945,.631,.497,.685),(-131.016,100.156,.664,.462,.484))
GOLD = ((-124.272,101.511,.494,.437,.517),(-129.146,100.939,.449,.466,.546),
        (-131.242,100.711,.669,.527,.687))


class Ramp:
    def __init__(self):
        self.ground = collider(scene('31').objects[TAG+KERB])

    def root(self,x,y,depth=.023):
        p,n,_,_ = self.ground(x,y)
        require(p is not None and p.z>.09,'Apron bed '+str((x,y,p)))
        return x,y,p.z-depth

    def plant(self,st,garden):
        from gallery_palm import group
        group(st,self.root,ROOTS,'木廊边掌状叶',4913,False)
        rng = Random(1442)
        rand = rng.uniform
        for dest,sites in ((garden.regular,CLIPPED),(garden.purple,AUTUMN),
                           (garden.gold,GOLD)):
            for x,y,a,b,c in sites:
                dest.append((*self.root(x,y),a,b,c,rand(-1.3,1.3)))
        for x,y,r,n in ((-119.786,103.504,.36,9),(-120.526,103.519,.311,13),
                         (-121.123,102.964,.385,13),(-122.16,102.475,.293,13),
                         (-123.872,102.193,.295,11),(-124.989,102.016,.362,13),
                         (-127.852,101.868,.282,9),(-129.421,101.536,.26,12)):
            for j in range(n):
                a = rand(-.123,.123)+2*pi*j/n
                u,v = x+r*cos(a),y+r*.743*sin(a)
                garden.sedges.append((*self.root(u,v,.009),rand(.727,1.341),a))

    def carpet(self,st):
        col = st.group('可隐藏·短草')
        base = next(o for o in col.objects if o.get('丛数'))
        tree = base.modifiers[0].node_group
        mat = base.data.materials[0]
        units = (143,129,89)
        sets = [[] for n in units]
        up = Vector((0.,0.,1.))
        rng = Random(7288)
        u = rng.uniform
        for i in range(107):
            for j in range(98):
                x = -139.6+.204*i+u(-.087,.087)
                y = 98.97+.17*j+u(-.068,.068)
                if 104.26<y<109.3 or (y<104.26 and strip(x,y)[0]<.92):
                    continue
                p,n,f,_ = self.ground(x,y)
                if not p or p.z<.214 or n.z<.689:
                    continue
                if abs(p.z-.284)<.001 or abs(p.z-.279)<.001 or abs(p.z-.262)<.001:
                    continue
                field = sin(2.881*y+2.54*sin(x))+sin(3.118*x-1.547*y)
                if rng.random()>.654+field*.218:
                    continue
                turn = up.rotation_difference(n).to_matrix()@Matrix.Rotation(u(-pi,pi),3,'Z')
                size = u(.638,1.13)
                scale = (size,size,u(.362,.754)+.118*field)
                sets[rng.randrange(3)].append((p,tuple(turn.to_euler()),scale))
        for i,(pts,n) in enumerate(zip(sets,units)):
            mesh = tuft(126+i,n,mat)
            mesh.name = PREFIX+'地被丛·红坪'+str(i)
            populate(st,col,tree,mesh,pts)
        return dict(instances=sum(map(len,sets)),sources=len(units),
                    blades=sum(len(group)*n for group,n in zip(sets,units)))
