# SPDX-License-Identifier: GPL-3.0-or-later
"""Timber handrail profiles, with one shared section at every landing turn."""
from mathutils import Vector
from survey_parts import require
from summit_parts import UPRIGHT

# Side of the moulding, read from the underside up. Vertical dimensions
# are measured on the plumb section, including where the pitch changes.
# (half-width, height above the lower rail path, material on outgoing face)
PROFILE=(
    (.034, .8135, 'paint'), (.037, .816, 'paint'), (.037,.831,'wood'),
    (.039,.833,'wood'), (.040,.836,'wood'), (.040,.929,'paint'),
    (.043,.931,'paint'), (.0435,.938,'ridge'), (.046,.941,'wood'),
    (.046,.972,'paint'), (.045,.975,'paint'), (.045,.9765,'ridge'),
    (.048,.9775,'ridge'), (.0495,.98,'ridge'), (.0495,.986,'wood'),
    (.0475,.988,'wood'), (.0465,.99,'wood'), (.0465,.996,'wood'),
    (.046,.999,'wood'), (.044,1.002,'wood'), (.041,1.0035,'wood'),
    (.038,1.004,'wood'),
)


def moulding(g,p,ink,path,marked):
    """Mitre in plan, keeping the entire section vertical through the bends."""
    z=Vector(UPRIGHT)
    nodes=list(map(Vector,path))
    axes=[(b-a).to_2d().normalized().to_3d() for a,b in zip(nodes,nodes[1:])]
    normals=[z.cross(d) for d in axes]
    joins=[normals[0]]
    for l,r in zip(normals,normals[1:]):
        require(l.dot(r)>-.9,'Reversed handrail')
        joins.append((l+r)/(1+l.dot(r)))
    joins.append(normals[-1])
    # Winding of a section faces along the flight. Both sides of a bend
    # reference the same vertices. Only the ends of a whole run are capped.
    ring=[(x,h) for x,h,k in PROFILE]+[(-x,h) for x,h,k in reversed(PROFILE)]
    sides=[k for x,h,k in PROFILE]
    sides+=sides[-2::-1]+['paint']
    n=len(ring)
    vertices=[tuple(a+m*x+z*h) for a,m in zip(nodes,joins) for x,h in ring]
    faces=[]
    for i,axis in enumerate(axes):
        run=nodes[i+1]-nodes[i]
        length=axis.dot(run)
        for sign in (1,-1):
            straight=length+axis.dot(joins[i+1]-joins[i])*sign*.0495
            require(straight>.025,'Short mitre inside corner')
        for j in range(n):
            a,b=i*n+j,i*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
        if i not in marked or length<.214:
            continue
        # Keep ink on each face and out of the bevels and mitre lines.
        side=-normals[i]
        inset=.012+.0495*max(abs(axis.dot(q)) for q in joins[i:i+2])
        a=nodes[i]+run*(inset/length)
        b=nodes[i+1]-run*(inset/length)
        dw=length-2*inset
        for s,corner in ((1,a),(-1,b)):
            ink.patch(corner+side*(s*.0408)+z*.840,axis*s,z,dw,.084,
                      'rail',31+i+s,rise=(b.z-a.z)*s)
        ink.patch(a+side*.037+z*1.00473,axis,-side,dw,.074,'rail',
                  184+i,rise=b.z-a.z)
    end=(len(nodes)-1)*n
    faces.extend((tuple(reversed(range(n))),tuple(range(end,end+n))))
    first=len(g.faces)
    g.solid(vertices,faces,p['wood'])
    for mat in (p['paint'],p['ridge']):
        if mat not in g.mats:
            g.mats.append(mat)
    idx=[g.mats.index(p[k]) for k in sides]
    g.indices[first:first+len(axes)*n]=idx*len(axes)
