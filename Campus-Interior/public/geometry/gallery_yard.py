# SPDX-License-Identifier: GPL-3.0-or-later
"""The rear garden seen between the end bench and the eaves in scene 31.

Trace the visible forks, keeping the dark central opening between the two
crowns. Stem depth, the winter foliage and the species are estimates.
"""
from math import cos, sin, tau
from random import Random

import numpy as np
from mathutils import Matrix, Vector

from gallery_boughs import Mesh
from gallery_surface import Finish, PREFIX, plug
from gallery_hedge import _Hedge, _LEAF, _WOOD
from kit import Shape, d, material
from survey_parts import require


_NOTE = '东端横椅背后透见分叉、低篱和层叠树梢。树种、株数、冬态与景深按单一视角估计。'
_UP = Vector((0.,0.,1.))
_SOIL = -.093
# The central twin fork, leaning east trunk and overhanging west bough.
# Local x,y offsets, absolute elevation and radius. Later leaders fork
# directly from a node on the preceding path.
_MAPLES = (
    (-41.84,126.08,(
        (None,((0.,0.,-.134,.146),(.04,.01,.15,.121),(-.02,.05,.72,.093),
               (.01,.02,1.21,.102),(-.08,-.03,1.61,.074),(-.18,-.09,2.035,.058),
               (-.34,-.06,2.55,.044),(-.28,-.02,2.94,.038),(-.24,.06,3.15,.027),
               (-.38,.15,3.52,.019),(-.55,.16,4.03,.011))),
        ((0,3),((.14,-.02,1.65,.048),(.223,-.01,2.05,.036),
                (.26,-.035,2.43,.035),(.339,-.07,2.655,.032),(.26,-.18,2.88,.027),
                (.097,-.25,3.28,.018),(.041,-.33,3.54,.014),(.07,-.37,3.96,.009))),
        ((0,6),((-.73,-.17,2.81,.022),(-1.01,-.21,2.825,.014),(-1.45,-.12,2.91,.008))),
        ((0,7),((.046,.19,3.24,.021),(.29,.36,3.46,.014),(.59,.58,3.92,.008))),
        ((1,4),((.573,.08,2.91,.022),(.85,.21,3.23,.013),(1.05,.37,3.59,.006))),
        ((1,3),((.53,-.17,2.633,.017),(.772,-.35,2.75,.013),(1.02,-.555,2.822,.006))),
        ((1,6),((.42,-.46,3.49,.015),(.69,-.6,3.91,.008))),
        ((0,8),((-.5,.35,3.37,.017),(-.852,.67,3.49,.014),(-1.35,.78,3.87,.009))),
    )),
    (-40.126,125.89,(
        (None,((.09,0.,-.14,.121),(.051,.011,.23,.092),(.11,.012,1.14,.077),
               (.035,.02,1.51,.068),(.01,.012,2.087,.054),(-.176,-.057,2.734,.046),
               (-.304,-.06,3.304,.04),(-.326,-.055,3.52,.031),
               (-.458,-.112,3.905,.021),(-.671,-.175,4.22,.012))),
        ((0,4),((.135,.167,2.317,.028),(.41,.299,2.56,.016),(.724,.34,2.887,.009))),
        ((0,6),((-.117,.17,3.258,.023),(.081,.344,3.746,.018),(.032,.482,4.145,.011))),
        ((0,7),((-.69,-.21,3.533,.019),(-1.076,-.35,3.67,.012),(-1.353,-.3,3.618,.007))),
        ((0,5),((-.47,.27,2.949,.018),(-.78,.456,3.054,.009))),
        ((1,2),((.382,.523,3.08,.014),(.442,.61,3.33,.009))),
    )),
    (-44.13,127.83,(
        (None,((-.13,0.,-.15,.156),(-.04,.04,.5,.127),(-.03,.12,1.13,.093),
               (.10,.076,1.84,.082),(.24,.01,2.63,.069),(.167,.046,2.952,.054),
               (-.211,.28,3.37,.038),(-.57,.245,3.642,.031),(-.97,.357,4.1,.014))),
        ((0,4),((.44,.08,3.13,.037),(.41,.18,3.67,.026),(.26,.16,4.31,.012))),
        ((1,2),((.62,.11,4.066,.022),(1.12,-.16,4.285,.019),(1.67,-.51,3.91,.017),
                (2.01,-.92,3.683,.014),(2.54,-1.325,3.555,.008))),
        ((2,3),((1.95,-.97,3.41,.011),(2.218,-1.2,3.16,.006))),
        ((0,5),((.185,.53,3.26,.036),(.57,.93,3.63,.021),(1.128,.96,3.92,.012))),
        ((1,1),((.83,-.13,3.215,.02),(1.28,-.244,3.27,.016),(1.72,-.53,3.05,.009))),
    )),
)
# A shallow line following the outside of the arc, behind the new platform.
_HEDGE = ((-43.68,125.995,.719,.455,.963,-1.025),
          (-42.981,125.224,.754,.487,1.052,-.73),
          (-42.156,124.787,.75,.478,1.104,.027),
          (-41.145,124.859,.822,.518,1.074,3.284),
          (-40.188,125.106,.706,.493,1.047,.428),
          # Small plants visible beyond the last bench in both directions.
          (-49.04,132.773,0.86999,0.3731,0.66923,-0.768),
          (-47.84,131.425,0.74776,0.36218,0.84549,-0.73),
          (-46.62,130.067,0.83404,0.37765,0.72292,-0.888),
          (-45.536,128.946,0.70462,0.37037,1.00555,-0.933),
          (-44.665,127.622,0.72691,0.38675,0.99238,-1.045))
_GREEN = ((.089,.204,.043),(.153,.251,.072),(.202,.313,.125),
          (.281,.378,.136),(.378,.460,.155),(.451,.553,.207))
# Five lobes around a palm, narrowing to the petiole at the base.
_RIM = ((0.,0.),(.154,-.421),(.262,-.178),(.622,-.442),(.478,-.124),
        (1.,0.),(.496,.117),(.672,.395),(.257,.175),(.184,.403))
# The smaller leaves need only three lobes inside each dense tuft.
_INNER = ((0.,0.),(.573,-.422),(.491,-.124),(1.,0.),(.491,.124),(.603,.441))


def _palette():
    require(not any(m.name.startswith(PREFIX+'院槭') for m in d.materials),'Maple names occupied')
    f = Finish('院槭树皮',(.099,.074,.057),.77)
    grain = f.noise(17.)
    f.set('Base Color',f.mix((.052,.035,.025,1.),(.165,.134,.102,1.),
                             f.ramp(grain,.29,.71,0.,1.),'MIX'))
    f.relief(grain,.0012)
    out = [f.ready(),material(PREFIX+'院槭小枝',(.074,.051,.026),.71)]
    for i,rgb in enumerate(_GREEN):
        f = Finish('院槭叶'+str(i),rgb,.48)
        f.set('Specular IOR Level',.23)
        glow = f.node('BsdfTranslucent',f.mix(f.tint,(1.63,1.72,1.39,1.)))
        mix = f.node('MixShader',.585,f.bs.outputs[0],glow.outputs[0])
        target = next(n for n in f.t.nodes if n.type=='OUTPUT_MATERIAL')
        # Exit through the back of the closed leaf without a second scatter.
        side = f.pos.node
        clear = f.node('BsdfTransparent')
        filter_light = f.node('BsdfTransparent',(.834,.94,.643,1.))
        filtered = f.node('MixShader',.225,mix.outputs[0],filter_light.outputs[0])
        skin = f.node('MixShader',side.outputs['Backfacing'],filtered.outputs[0],clear.outputs[0])
        plug(f.t,target.inputs['Surface'],skin.outputs[0])
        out.append(f.ready())
    return out


def _maple(st,index,site,mats):
    x,y,leaders = site
    m = Mesh(np.zeros((0,3)),np.zeros((0,3)))
    rng = Random(620+index*33)
    rand = rng.uniform

    def blade(base,a,tone,small):
        u = Vector((cos(a),sin(a),rand(-.58,.31))).normalized()
        v = _UP.cross(u).normalized()
        roll = rand(-.86,.86)
        v = v*cos(roll)+u.cross(v)*sin(roll)
        normal = u.cross(v)
        length = rand(.085,.156)
        width = rand(.905,1.26)
        start = len(m.v)
        rim = _INNER if small else _RIM
        n = len(rim)
        for t,w in rim:
            m.v.append(tuple(base+length*(u*t+v*(w*width)+normal*(.13*abs(w)-.14*t*t))))
        centre = base+length*(u*.253-normal*.008)
        m.v.extend([tuple(centre+normal*h) for h in (.00032,-.00032)])
        for i in range(n):
            left,right = start+i,start+(i+1)%n
            m.face((start+n,left,right),tone)
            m.face((start+n+1,right,left),tone)
        m.leaves += 1

    def spray(p,along,amount):
        angle = rand(0.,tau)
        tint = rng.randint(0,2)
        for k in range(amount):
            a = angle+2.4*k
            side = Vector((cos(a),sin(a),rand(-.34,.67)))
            reach = (side*.81+along*.57+_UP*.14).normalized()*rand(.236,.65)
            points = [p,p+reach*.394+side*.091,p+reach*.722+_UP*.124,p+reach+_UP*.12]
            m.tube(points,[.0069,.0047,.0027,.0015],4)
            for j in range(5):
                a += 2.4
                q = points[1+j//3].lerp(points[2+j//3],(j%3+rand(.1,.93))/3.)
                shoot = Vector((cos(a),sin(a),rand(-.27,.63)))*rand(.13,.276)
                tip = q+shoot+reach*.117
                m.tube([q,tip],[.0027,.0009],3)
                for h in range(9):
                    t = rand(.13,.987)
                    blade(q.lerp(tip,t),a+2.4*h,2+tint+rng.randint(0,3),h<7)

    paths = []
    for parent,rows in leaders:
        pts = [Vector(v[:3]) for v in rows]
        radii = [v[3] for v in rows]
        if parent:
            stem,node = parent
            pts.insert(0,paths[stem][node])
            radii.insert(0,radii[0]*1.23)
        paths.append(pts)
        m.tube(pts,radii,10 if not parent else 7,0)
        spray(pts[-1],(pts[-1]-pts[-2]).normalized(),6 if pts[-1].z>3.1 else 3)
    # Secondary shoots from the rear forks, leaving the lower trunks visible.
    # Indices refer to the original leaders, followed by local xyz offsets.
    for stem,node,delta in (
        ((0,8,(.132,.565,.423)),(3,2,(.335,.452,.072)),
         (4,2,(.504,.265,.468)),(4,2,(.124,.752,-.37)),
         (1,6,(-.212,.432,.215)),(0,7,(-.21,.52,-.13)),
         (0,6,(-.19,.65,-.304)),(3,1,(.43,.534,.03)),
         (1,4,(.45,.83,-.054)),(2,2,(-.04,.45,-.263)),(0,7,(.154,.924,-.194)),
         (0,6,(.217,.831,.064)),(0,7,(.512,.621,.41))),
        ((0,7,(.415,.494,.235)),(0,7,(.093,.854,-.125)),
         (1,2,(.016,.52,.367)),(2,2,(.379,.427,.334)),
         (0,5,(-.422,.25,.208)),(0,6,(.56,.64,.736)),
         (1,2,(.28,.296,-.238)),(1,1,(.017,.732,.789)),(0,7,(.451,.221,.502)),
         (2,2,(.815,.537,.494)),(0,8,(.945,.813,.117)),
         (2,2,(1.087,.824,.183)),(1,1,(-.348,.936,.189))),
        ((1,2,(.405,.347,-.095)),(2,4,(.21,.467,.251)),
         (2,3,(.032,.244,-.204)),(5,2,(.117,.02,-.50)),
         (5,1,(-.354,-.412,-.566)),(2,5,(.664,-.279,.441))),
    )[index]:
        base = paths[stem][node]
        u = Vector(delta)
        tip = base+u
        m.tube([base,base+u*.523+_UP*.078,tip],[.012,.007,.004],6,0)
        spray(tip,u.normalized(),8 if tip.z>3.45 else 6)
    g = Shape()
    g.verts = [(x+u,y+v,z) for u,v,z in m.v]
    g.faces,g.indices,g.smooth,g.mats = m.f,m.mi,m.smooth,mats
    ob = st.add('椅后小院','院槭%02d'%(index+1),g,(x,y,_SOIL),note=_NOTE)
    ob.data.set_sharp_from_angle(angle=1.17)
    ob['HZ2_叶片数'] = m.leaves
    return ob.name


def install(st,arc):
    """Run after gallery_hedge to share the evergreen materials and vein map."""
    require(st.key==PREFIX and st.full and st.s is None,'Rear garden belongs to 31')
    mats = _palette()
    names = [_maple(st,i,site,mats) for i,site in enumerate(_MAPLES)]
    # The light layer behind the fork: reuse the native palmate crowns.
    for i,(x,y,yaw,s) in enumerate(((-40.63,129.41,-.72,.841),(-39.28,129.35,1.712,.663))):
        name = PREFIX+'院槭远株%02d'%(i+1)
        require(name not in d.objects,name)
        src = d.objects[names[i*2]]
        ob = d.objects.new(name,src.data)
        ob.matrix_world = (st.basis @ Matrix.Translation((x,y,_SOIL)) @
                           Matrix.Rotation(yaw,4,'Z') @ Matrix.Diagonal((s*1.28,s*1.28,s,1.)))
        for k in range(2,8):
            ob.material_slots[k].link = 'OBJECT'
            ob.material_slots[k].material = mats[min(k+2,7)]
        ob['HZ2_依据'] = _NOTE
        ob['HZ2_叶片数'] = src['HZ2_叶片数']
        st.group('椅后小院').objects.link(ob)
        st.objects.append(ob.name)
        names.append(ob.name)
    leaves = [d.materials[_LEAF+'修剪'+str(i)] for i in range(9)]
    for i,(x,y,rx,ry,rz,yaw) in enumerate(_HEDGE):
        label = '椅后低篱%02d'%(i+1)
        if i==0:
            src = _Hedge(2903,'修剪',leaves,d.materials[_WOOD])
            src.add(st,label,(x,y,_SOIL,rx,ry,rz,yaw))
            ob = prototype = d.objects[PREFIX+label]
            width,depth,height = rx,ry,rz
        else:
            require(PREFIX+label not in d.objects,label)
            ob = prototype.copy()
            ob.name = PREFIX+label
            scales = Matrix.Diagonal((rx/width,ry/depth,(rz+.05)/(height+.05),1.))
            ob.matrix_world = st.basis @ Matrix.Translation((x,y,_SOIL)) @ Matrix.Rotation(yaw,4,'Z') @ scales
            st.group('绿篱').objects.link(ob)
            st.objects.append(ob.name)
        ob['HZ2_依据'] = _NOTE
        names.append(ob.name)
    return names
