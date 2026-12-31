# SPDX-License-Identifier: GPL-3.0-or-later
"""Two backs on one arch. The last open bay is visible in both directions."""
from math import cos, sin, pi, tau
from mathutils import Vector
from kit import Shape, material
from gallery_surface import Finish, PREFIX
from survey_parts import require

_FRAME = '顺木板公制坐标'


def timber():
    f = Finish('廊椅旧木',(.153,.059,.022),.545)
    att = f.node('Attribute')
    att.attribute_name = _FRAME
    p = att.outputs['Vector']
    # The first coordinate runs along each rail, including those on the arc.
    waviness = f.noise(4.23,3.4,pos=p)
    wave = f.node('VectorMath',p,f.scale((.0,.017,.011),waviness))
    wave.operation = 'ADD'
    grain = f.node('VectorMath',wave.outputs[0],(.077,1.,1.))
    grain.operation = 'MULTIPLY'
    fibre = grain.outputs[0]
    bands = f.noise(42.,3.3,.62,fibre)
    fine = f.noise(315.,2.6,.58,fibre)
    age = f.ramp(f.noise(6.11,4.,pos=p),.44,.728,.0,.355)
    base = f.mix(f.tint,(.167,.117,.074,1.),age,'MIX')
    value = f.mul(f.ramp(bands,.28,.712,.48,1.331),f.ramp(fine,.27,.76,.69,1.348))
    f.set('Base Color',f.mix(base,value))
    f.set('Roughness',f.add(f.ramp(fine,.27,.77,.34,.56),f.mul(age,.612)))
    f.relief(f.add(fine,f.mul(.344,bands)),.00054,.481)
    return f.ready()


def bind(chairs,brace,bench,sites):
    wood = timber()
    paint = material(PREFIX+'廊椅深绿烤漆',(.011,.059,.042),.419,.41)

    def frame(ob,bays):
        mesh = ob.data
        require(_FRAME not in mesh.attributes and mesh.users==1,ob.name)
        attr = mesh.attributes.new(_FRAME,'FLOAT_VECTOR','POINT')
        for first,stop,u in bays:
            u = u.normalized()
            for v in mesh.vertices[first:stop]:
                x,y,z = ob.matrix_world@v.co
                attr.data[v.index].vector = (x*u.x+y*u.y,y*u.x-x*u.y,z)

    require(len(chairs.data.vertices)==5136 and len(sites)==8,'Check longitudinal bays')
    frame(chairs,[(k*1284,(k+1)*1284,sites[k+2][1]-sites[k+1][1]) for k in range(4)])
    frame(bench,[(0,len(bench.data.vertices),Vector((cos(.037),sin(.037))))])
    for ob,slot,name,mat in ((chairs,6,'木纹·暖棕',wood),(chairs,4,'座椅 · 墨绿烤漆',paint),
                             (brace,0,'墨绿烤漆',paint),(bench,0,'展柜木',wood),
                             (bench,1,'墨绿烤漆',paint)):
        require(ob.data.materials[slot].name.endswith(name),ob.name)
        ob.data.materials[slot] = mat


def sweep(g,rings,mat,smooth=False):
    n = len(rings[0])
    fs = [(i+j,i+(j+1)%n,i+n+(j+1)%n,i+j+n)
          for i in range(0,(len(rings)-1)*n,n) for j in range(n)]
    start = n*(len(rings)-1)
    caps = [tuple(reversed(range(n))),tuple(range(start,start+n))]
    g.solid([v for ring in rings for v in ring],fs+caps,mat,range(len(fs)) if smooth else ())


def board(g,a,b,y,z,depth,h,mat,lean=0.):
    # A small eased edge on all faces catches the skylight between slats.
    rings = []
    for x,off in ((a,.0024),(a+.0024,0),(b-.0024,0),(b,.0024)):
        ring = []
        for i,(sy,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(4):
                ang = (i+j/3)*pi/2
                v = (h*.5-.004)*sz+(.004-off)*sin(ang)
                u = (depth*.5-.004)*sy+(.004-off)*cos(ang)+v*lean
                ring.append((x,y+u,z+v))
        rings.append(ring)
    sweep(g,rings,mat)


def tube(g,points,r,mat):
    # Tangent in the XZ plane, with the cross-section following the bend.
    centers = [Vector(v) for v in points]
    rings = []
    for k,c in enumerate(centers):
        u = (centers[min(k+1,len(points)-1)]-centers[max(0,k-1)]).normalized()
        rings.append([tuple(c+Vector((-u.z*sin(a),cos(a),u.x*sin(a)))*r)
                      for a in (tau*j/16 for j in range(16))])
    sweep(g,rings,mat,True)


def corner_seat(put,m):
    g = Shape()
    # Each half rests on an end post and a separate inner post. The plate
    # joins the centre of the back visually. Its wording is not legible.
    for side in (-1,1):
        a,b = sorted((.009*side,2.144*side))
        for j in range(5):
            board(g,a,b,(j-2)*.097,1.349,.091,.042,m.wood)
        for j in range(4):
            board(g,a,b,.204+j*.013,1.518+j*.117,.033,.091,m.wood,.112)
    for side in (-1,1):
        left,right = sorted((.084*side,1.991*side))
        path = [(left,.273,1.789)]
        for k in range(10):
            q = pi-k*pi/18
            path.append((left+.102+.102*cos(q),.273,1.881+.102*sin(q)))
        for k in range(10):
            q = pi/2-k*pi/18
            path.append((right-.102+.102*cos(q),.273,1.881+.102*sin(q)))
        path.append((right,.273,1.789))
        tube(g,path,.021,m.green)
        for x in (left,right):
            g.rod((x,.209,1.01),(x,.273,1.799),.0235,m.green,16)
            g.rod((x,-.223,1.305),(x,.252,1.305),.023,m.green,16)
            for y in (-.172,.195):
                g.box(x,y,.894,.095,.081,.02,m.green)
                g.rod((x,y,.901),(x,y,1.304),.022,m.green,16)
                for offset in (-.032,.032):
                    g.rod((x+offset,y,.904),(x+offset,y,.91),.007,m.brass,6)
            for j in range(4):
                y = .186+j*.013
                z = 1.518+j*.117
                g.rod((x,y-.002,z),(x,y+.005,z),.008,m.brass,12)
                g.rod((x,y-.004,z),(x,y-.002,z),.0055,m.brass,6)
    for y in (-.172,.195):
        tube(g,[(2.144*k/32,y,.924+.37*(1-(k/32)**2)) for k in range(-32,33)],.032,m.green)
    g.box(0,.189,1.677,.893,.036,.157,m.brass)
    g.box(0,.169,1.677,.862,.006,.134,m.gold)
    g.box(0,.164,1.677,.846,.005,.121,m.brass)
    for x in (-.415,.415):
        for z in (1.629,1.725):
            g.rod((x,.156,z),(x,.163,z),.007,m.gold,10)
    put('柱廊','东端木长椅与弧托',g,'东端横椅有双靠背框、并排中脚、通长弧撑及铭牌。尺寸按照片估算，铭文待近照。')
