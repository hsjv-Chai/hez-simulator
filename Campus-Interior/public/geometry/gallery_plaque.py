# SPDX-License-Identifier: GPL-3.0-or-later
"""Narrow vertical strokes on the post facing the benches in 31.
Five hand laid-out signs in a 100 by 100 construction grid, no font input.
"""
from math import hypot
from kit import Shape
from gallery_fittings import face
from gallery_surface import stone

# x across, y down. Long uprights taper, horizontals finish in a small spur.
CHARACTERS = (
    ('竺', ((21,2,15,17,3,38),(14,18,46,18),(24,19,31,33),
            (63,2,57,17,46,32),(56,18,94,18),(68,18,78,34),
            (16,52,83,52),(5,89,96,89))),
    ('可', ((3,10,96,10),(77,10,77,90,73,95,61,88),
            (17,29,17,73),(17,31,53,31,53,68),(17,63,53,63))),
    ('桢', ((4,29,36,29),(21,2,21,96),(21,31,13,50,2,72),(21,38,33,54),
            (62,2,62,31),(62,15,93,15),
            (42,30,42,76),(42,32,85,32,85,76),
            (64,42,62,63,58,75,50,85,32,96),
            (64,75,80,83,94,95))),
    ('长', ((79,6,62,20,45,31),(36,4,36,92,59,78),
            (3,45,96,45),(46,45,54,59,66,73,80,83,95,89))),
    ('廊', ((54,1,61,12),(15,13,14,53,11,75,4,96),(15,14,96,14),
            (38,19,44,26),(29,28,29,88,47,76),(29,29,55,29,55,61),
            (29,43,55,43),(29,57,55,57),(44,66,59,81),
            (68,24,68,95),(68,25,92,25,80,47,90,58,94,68,92,77,86,81,77,78)))
)


def make(m):
    g = Shape()
    patina = stone('柱牌旧青铜',(.121,.1,.071),1.17,.247,.00031,.63,.25)
    line = stone('柱牌铜绿',(.263,.337,.256),.56,.218,.00011,.42,.41)
    g.box(0,-.224,2.723,.26,.049,1.232,patina)
    for z in (2.213,3.233):
        g.box(0,-.177,z,.127,.089,.037,m.brass)
        for x in (-.045,.045):
            g.rod((x,-.197,z),(x,-.163,z),.007,m.iron,10)
    for j,(_,strokes) in enumerate(CHARACTERS):
        def cast(outline,depth):
            face(g,[((x-50)*.001411,3.174-.227*j-(y-50)*.001595)
                    for x,y in outline],.248,.2499+depth*.000012,line)
        for i,coords in enumerate(strokes):
            points = list(zip(coords[::2],coords[1::2]))
            for k,((x,y),(u,v)) in enumerate(zip(points,points[1:])):
                dx,dy = u-x,v-y
                length = hypot(dx,dy)
                half = 1.25+1.19*abs(dy/length)
                a,b = -dy/length*half,dx/length*half
                f = 1.083 if k==0 else 1.
                h = .713 if k==len(points)-2 else 1.
                cast([(x-f*a,y-f*b),(x+f*a,y+f*b),(u+h*a,v+h*b),(u-h*a,v-h*b)],i*10+k)
                if dy==0 and dx>23:
                    cast([(u-10,v),(u-5,v-4.5),(u+2,v+1),(u-10,v+1)],i*10+6)
                if k or len(points)>2:
                    cast([(x,y-half),(x+half,y),(x,y+half),(x-half,y)],i*10+k+.4)
    return g
