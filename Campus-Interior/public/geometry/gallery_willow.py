# SPDX-License-Identifier: GPL-3.0-or-later
"""Near-bank willow silhouettes after 01347 and 01323, for scene 31 only.

The two crown forms have different branch azimuths, branch lengths, and
curtains. Later copies share a mesh. No alpha cards or external resources.
"""
from math import sin,cos,pi,tau,exp
import random

import bpy
import numpy as np
from mathutils import Vector
from gallery_bark import surface
from gallery_boughs import UP,Mesh,unit,right,skin

# At yaw ~2.11 the local +X branch runs towards the lake in photo 01347.
# Width, lean and height of the obscured upper crown are estimates in metres.
MAX_TRIS=169000
VEIN='柳叶中脉'
PLANS=(
    # Swollen fork on a leaning main trunk. Arm endpoints followed by the
    # unsymmetrical shoulders, with higher leaders in the middle of the crown.
    ([(.27,-.01,1.60,.184),(.6,-.07,2.03,.157),(.76,-.04,2.52,.137),
      (.87,.13,3.06,.124),(1.26,.22,3.53,.098),(1.31,.17,4.12,.079)],
     [(2.74,.3,5.51),(2.68,-1.39,5.98),(1.94,1.38,7.28),(1.15,.44,8.15)]),
    ([(.3,.004,1.61,.139),(.14,.032,1.95,.114),(.177,.073,2.54,.109),
      (.053,.14,3.02,.096),(.217,.29,3.78,.085),(.094,.179,4.54,.071)],
     [(-1.55,-.51,7.67),(.34,-.85,8.41),(-.67,.79,8.07),(-1.44,1.86,6.95)]),
    ([(.24,.012,1.445,.131),(-.27,.07,1.755,.103),(-.67,.083,1.889,.095),
      (-1.08,.16,2.147,.086),(-1.53,.11,2.38,.067),(-1.75,.204,2.706,.057)],
     [(-3.04,.239,4.806),(-2.26,-1.46,5.75),(-2.646,1.73,4.728),(-1.83,.81,6.07)]),
    ([(.32,.01,1.69,.123),(.144,-.403,2.107,.103),(-.16,-.785,2.364,.095),
      (-.39,-1.063,2.66,.079),(-.434,-1.299,3.125,.066),(-.59,-1.541,3.538,.061)],
     [(-1.54,-2.556,5.026),(.47,-2.658,5.513),(-.637,-2.139,6.54),(1.242,-1.94,6.95)]),
    ([(.772,-.043,2.541,.1),(.947,-.417,2.783,.087),(1.37,-.708,3.092,.067),
      (1.59,-.822,3.421,.055)],
     [(2.45,-1.77,4.35),(2.88,-.42,4.75),(1.77,-2.35,5.897)]),
    ([(.135,.109,2.32,.099),(.269,.611,2.63,.084),(.426,1.049,2.84,.077),
      (.215,1.357,3.108,.069),(.256,1.533,3.558,.056)],
     [(.698,2.81,5.124),(-.556,2.494,6.245),(1.947,2.081,5.613),(.001,1.981,7.19)])
)


GRAIN='柳干顺纹'


def grain_space(v,paths):
    """Continuous local metres around each branch. At a fork, interpolate
    projections from the neighbouring limbs rather than cutting a UV seam.
    """
    total=np.zeros((len(v),1))
    grain=np.zeros_like(v)
    normal=np.zeros_like(v)
    for path in paths[:1+len(PLANS)]:
        for a,b in zip(path,path[1:]):
            d=b[:3]-a[:3]
            t=np.clip((v-a[:3])@d/(d@d),0.,1.)
            radius=a[3]+(b[3]-a[3])*t
            radial=v-a[:3]-t[:,None]*d
            w=np.exp(-(np.linalg.norm(radial,axis=1)-radius)/.023)[:,None]
            # Orthogonal projection into a frame with Z along this limb.
            axis=d/np.linalg.norm(d)
            ex=np.array((1.,0.,0.))-axis[0]/(1.+axis[2])*(axis+(0.,0.,1.))
            ey=np.cross(axis,ex)
            rel=v-a[:3]
            uvw=np.column_stack((rel@ex,rel@ey,a[2]+rel@axis))
            grain+=w*uvw
            normal+=w*radial
            total+=w
    grain/=total
    normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],1.e-7)
    u,vv,h=grain.T
    a=np.arctan2(vv,u)
    r=np.hypot(u,vv)
    # A few long, raised ridges and a slowly turning grain in the silhouette.
    # Retain the exact lower outline against the horizontal stone and turf.
    z=v[:,2]
    weight=np.clip((z-.41)*3.6,0.,1.)*np.clip((r-.042)*8.1,0.,1.)
    swell=(.0082*np.sin(8*a+h*3.7+np.sin(h*6.+3*a))+
           .0051*np.cos(13*a-h*2.43)+.0036*np.cos(21*a+h*6.2))
    v+=normal*(weight*swell)[:,None]
    return grain


def skeleton(rng,kind):
    # Weld the main wood with a continuous rounded surface. Each primary
    # endpoint stays inside the skin when upper branches begin there.
    rr=rng.uniform
    trunk=[(0.,0.,-.127,.315),(.018,.012,.048,.286),(.038,.023,.264,.253),
           (.054,.021,.536,.233),(.142,-.012,.971,.219),(.205,.002,1.294,.217),
           (.247,.007,1.471,.243),(.304,-.006,1.684,.247),(.371,-.025,1.812,.18)]
    paths=[trunk]+[arm for arm,_ in PLANS]
    paths+=([
        [(.16,.011,1.114,.102),(.181,.208,1.281,.066)],
        [(.305,.021,1.576,.112),(.435,.194,1.657,.087)],
        [(.874,.106,3.043,.07),(1.124,.041,3.14,.042)],
        [(-.73,.089,1.943,.078),(-.815,-.086,2.069,.046)]])
    if not kind:
        # Match the rising left shoulder and open Y in 01347. The second
        # willow keeps its lower, swept limb visible beyond the first.
        paths[3]=[(.24,.021,1.612,.142),(-.057,.051,1.96,.134),
                  (-.237,.108,2.341,.121),(-.513,.172,2.923,.096),
                  (-.879,.21,3.262,.072),(-1.46,.289,3.54,.056)]
        paths[10]=[(-.266,.108,2.339,.078),(-.199,-.015,2.522,.036)]
    for i in range(8):
        t=tau*i/8+rr(-.15,.15)
        a,b=cos(t),sin(t)
        r=rr(.451,.647)
        paths.append([(.08*a,.08*b,rr(.121,.25),.159),(.271*a,.271*b,.042,.097),
                      (r*.85*a,r*.85*b,-.045,.065),(r*a,r*b,-.123,.036)])
    def warp(pt):
        x,y,z,r=pt
        if kind:
            x=.861*x+.098*z*sin(z*1.27)+.135*z
            y=1.073*y-.129*z
        return x,y,z,r
    paths=[np.array([warp(v) for v in row]) for row in paths]
    for step in (.052,.051,.053):
        # Anchor the original sampling lattice at the root. Moving the
        # raised shoulder must not shift the bark next to the low stone.
        pad=(paths[3][-1,0]-PLANS[2][0][-1][0])/step if not kind else 0.
        result=skin([p*.55 for p in paths],step*.55,(.482+pad,.29,.739))
        if result is not None:break
    if result is None:
        raise ValueError('Lake willow junction')
    v,f=result
    v/=.55
    x,y,z=v.T
    # Coarse longitudinal plate edges in the bark, strongest below the fork.
    angle=np.arctan2(y-.012,x-z*(.274 if kind else .143))
    swell=(np.sin(25*angle-z*1.78)+np.cos(14*angle+z*2.28))*np.clip((1.53-z)*.006,0,.006)
    x+=np.cos(angle)*swell
    y+=np.sin(angle)*swell
    z[z<0]*=.433
    grain=grain_space(v,paths)
    tree=Mesh(v,f)
    tree.grain=grain
    return tree,paths[1:1+len(PLANS)]


def axis(mesh,rng,a,b,d,r0,r1,segments,sides,slot):
    """A tapering, curved woody shoot rooted inside its parent."""
    rr=rng.uniform
    radial=unit(Vector((b.x,b.y,0.)))
    delta=b-a
    side=right(unit(delta))
    h=min(.76,delta.length*.36)
    c=a+(unit(d)*.61+UP*.39)*h
    e=b-radial*(h*.69)+UP*h*.087
    phase=rr(0,tau)
    pts=[];rad=[]
    for j in range(segments+1):
        t=j/segments;u=1-t
        p=a*u**3+c*(3*t*u*u)+e*(3*u*t*t)+b*t**3
        p+=side*((sin(t*7+phase)*.166+rr(-.052,.052))*h*sin(pi*t))
        pts.append(p)
        rad.append(r1+(r0-r1)*(1.-t)**.88)
    mesh.tube(pts,rad,sides,slot)
    return pts


def walk_height(x,y):
    """Top envelope at the three walks by the lake, in campus metres.

    Includes the existing bridge approach, lateral slabs and the gallery
    stepping stones. The extra width allows for the tips of the bent blades.
    """
    # Along the middle of the curved gallery, keep the tips clear
    # of the road and kerb. This tangent is on the water side of the
    # road margin, leaving extra room next to the nearest columns.
    if -66.<x<-53. and 121.<y<134. and (x+59.10)*.627+(y-127.12)*.779>1.41:
        return .267
    if 101.85<y<114.32:
        ax=np.interp(y,(102.,104.,106.,107.,108.,109.,112.,114.3),
                        (-56.82,-57.38,-57.68,-57.75,-57.89,-58.13,-59.22,-60.16))
        if abs(x-ax)<(1.43 if y>108.12 else 1.024):
            return min(.91,.238+max(0.,y-109.05)*.172)
    if -58.76<x<-50.16 and 99.22<y<104.69:return .246
    u,v=x+46.54,y-108.054
    if -.26<-.854*u-.52*v<9.874 and abs(-.52*u+.854*v)<.993:return .283
    return None


def shorten(path,origins,phase):
    # Trim whole shoots only. In a linked copy the same mesh must clear the
    # path at every planting. Keep a staggered lower edge beside the walk.
    bottom=path[-1].z
    floor=bottom
    for x,y,z,s,c,b in origins:
        if z+s*bottom>3.6:continue
        for p in path[::-1]:
            if z+s*p.z>3.6:break
            h=walk_height(x+c*p.x-b*p.y,y+c*p.y+b*p.x)
            if h is not None:
                floor=max(floor,(h-z+2.294)/s+.252+.151*(1+sin(phase)))
    if floor>bottom:
        start=path[0].z
        scale=max(.146,(start-floor)/(start-bottom))
        for p in path[1:]:
            if p.z<start:p.z=start+(p.z-start)*scale


def frond(mesh,rng,p,aim,target,colour,shoots):
    # Long pendant shoots straighten under gravity. The axes within a spray
    # are correlated at the top, then separate near their flexible tips.
    rr=rng.uniform
    side=unit(aim.cross(UP))
    fall=p.z-target
    segments=max(7,min(15,round(fall*1.87+4)))
    reach=rr(.145,.552)
    drift=rr(-.192,.258)
    phase=rr(0,tau)
    bend=rr(.016,.079)
    sway=Vector((.037,-.105,0.))*rr(.48,1.61)
    # Airflow separates the curtains on either side of the thick leaders.
    if not mesh.kind:
        sway+=Vector((.119,0.,0.)) if p.y>0 else Vector((-.02,-.07,0.))
    path=[p]
    rad=[rr(.0042,.0085)]
    for j in range(1,segments+1):
        t=j/segments
        s=1-exp(-9*t)
        h=(t-s/9)/.8889
        along=reach*s+bend*sin(7*t+phase)*s
        cross=drift*t+bend*cos(11*t+phase)*s
        path.append(p+aim*along+side*cross+sway*t*t+UP*(.189*s*(1.-t)-fall*h))
        rad.append(.00117+(rad[0]-.00117)*(1-t)**1.33)
    shorten(path,mesh.origins,phase)
    # A walk-side cut can flatten the shoot until its original sway creates
    # a tight hairpin. Relax that bend before sweeping three-sided twigs.
    for _ in range(3):
        changed=False
        for j in range(1,segments):
            a,b,c=path[j-1:j+2]
            if (b-a).dot(c-b)<0:
                path[j]=a*.36+b*.28+c*.36
                changed=True
        if not changed:break
    mesh.tube(path,rad,3,2)
    shoots.append((path,colour,rr(.82,1.19)))


def bank_turn(p):
    # Only the second crown. Deflect the leaders growing towards the first
    # willow before the flexible tips and walkway cuts are evaluated.
    t=max(0.,.55*p.x-.837*p.y-1.576)
    p.x-=.2487*t
    p.y+=.1961*t


def framework(mesh,paths,kind,rng):
    rr=rng.uniform
    shoots=[]
    for i,(arm,targets) in enumerate(PLANS):
        p=Vector(paths[i][-1,:3])
        d=p-Vector(paths[i][-2,:3])
        for j,tip in enumerate(targets):
            q=Vector(tip)
            if kind:
                q=Vector((q.x*.93+.435+q.y*.135,q.y*.943-.504,q.z*.982))
            q+=Vector((rr(-.212,.212),rr(-.187,.187),rr(-.16,.19)))
            if kind:bank_turn(q)
            w=arm[-1][3]
            branch=axis(mesh,rng,p,q,d,w*rr(.459,.778),.012,9,6,0)
            radial=unit(Vector((q.x,q.y,0.)))
            if not radial.length:radial=Vector((1.,0.,0.))
            lateral=unit(radial.cross(UP))
            count=5 if (i+j+kind)%3 else 4
            for k in range(count):
                idx=9-k
                a=branch[idx]
                width=rr(.447,1.221)*(-1 if k%2 else 1)
                reach=rr(.453,.961)
                b=a+radial*reach+lateral*width
                radius=Vector((b.x,b.y,0.)).length
                if radius>3.64:
                    b.x*=3.64/radius
                    b.y*=3.64/radius
                if kind:bank_turn(b)
                b.z+=rr(.334,.948) if a.z<7.65 else rr(.145,.483)
                b.z=min(b.z,rr(8.744,9.027))
                span=axis(mesh,rng,a,b,branch[idx]-branch[idx-1],
                          .013+.0019*k,.0049,6,4,1)
                # Clear the path-side underside. The longest pendants land
                # just above the hedge, with shorter bright sprays between.
                rim=unit(Vector((b.x,b.y,0.)))
                side=unit(rim.cross(UP))
                floor=1.117+max(0,min(1.,(.068-b.x)/1.225))*1.34
                length_bias=rr(0.,.896)
                base=max(floor+.32*length_bias,b.z-rr(3.87,5.483))
                if k==4 or (i+j+k)%5==0:base+=rr(.43,1.03)
                shade=3+rng.randrange(4)
                for l in range(4 if k<3 else 3):
                    root=span[6-l]
                    target=base+rr(.017,.965)+l*rr(.145,.449)
                    target=min(target,root.z-rr(.703,1.611))
                    target=max(target,floor)
                    if root.z-target<.44:continue
                    aim=unit(rim+side*rr(-1.164,1.164))
                    frond(mesh,rng,root,aim,target,shade,shoots)
    # Fine, short switches break the edge of each curtain. A few low side
    # boughs follow the fork across the opening in the front view.
    for path,shade,density in shoots.copy():
        if rng.random()>.205 or len(path)<8:continue
        a=path[rng.choice((1,2,3))]
        if a.z<3.42:continue
        aim=unit(Vector((a.y,-a.x,0.)))*rng.choice((-1,1))
        frond(mesh,rng,a,aim,max(a.z-rr(.636,1.436),2.307),shade,shoots)
    for arm,idx,x,y,h in ((2,-2,-2.78,.04,3.52),(2,-3,-1.45,-.84,3.33),
                            (0,-3,1.768,.773,3.672),(5,-3,.397,1.677,3.418)):
        parent=paths[arm]
        start=Vector(parent[idx,:3])
        growth=start-Vector(parent[idx-1,:3])
        end=Vector((x+.42*kind,y-.383*kind,h))
        stem=axis(mesh,rng,start,end,growth,.034,.008,7,5,1)
        for j in range(3):
            d=stem[6-j]-stem[5-j]
            offset=Vector((rr(-.55,.11),rr(-.73,.68),rr(.386,.704)))
            sprig=axis(mesh,rng,stem[6-j],stem[6-j]+offset,d,.013,.005,5,4,1)
            aim=unit(Vector((x,y,0.)))
            for pos in sprig[-2:]:
                floor=rr(2.08,2.524) if x<0 else rr(1.24,1.969)
                frond(mesh,rng,pos,aim,floor,rng.choice((4,5,6)),shoots)
    return shoots


def spurwood(mesh,paths,kind,shoots):
    """Short woody forks and failed shoots weathered back to the old wood."""
    rng=random.Random(531+71*kind)
    rr=rng.uniform
    for arm,at,dx,dy,h in ((0,2,-.165,-.168,.42),(0,3,.23,.153,.289),
                            (1,3,.24,-.098,.217),(2,2,.164,-.073,.381),
                            (2,4,-.035,-.217,.28),(3,2,.121,-.25,.38),
                            (3,3,-.124,-.196,.217),(5,3,-.075,.267,.361)):
        a=Vector(paths[arm][at,:3])
        d=Vector((dx,dy,h))
        bend=right(unit(d))
        pts=[a+d*t+bend*(.026*sin(8*t)) for t in (0.,.385,.681,.91,1.)]
        mesh.tube(pts,(.036,.025,.016,.012,.0094),6,1)
        if arm in (0,2,5) and pts[-1].z>3.11:
            for k in (0,1,2):
                stem=pts[-1-k]
                aim=unit(Vector((dx+rr(-.13,.13),dy+rr(-.21,.21),0.)))
                frond(mesh,rng,stem,aim,max(1.63,stem.z-rr(1.14,1.98)),
                      rng.choice((3,4,5,5,6)),shoots)
        for k in (1,2):
            u=unit(d+bend*((1 if k==1 else -1)*rr(.18,.49)))*rr(.246,.51)
            pts2=[pts[k]+u*t+bend*(.019*sin(8.3*t)) for t in (0.,.25,.61,.83,1.)]
            mesh.tube(pts2,(.010,.006,.004,.002,.001),4,1)
            if rng.random()<.66:
                v=u*.46+right(unit(u))*rr(-.126,.167)
                mesh.tube([pts2[2],pts2[2]+v*.41+bend*.019,pts2[2]+v],
                          (.0035,.002,.00084),3,1)


# The closest blades have a real bend and a second pair of shoulders.
# Distant leaves keep the two-triangle silhouette used across the canopy.
SIMPLE_UV=((.5,0.),(0.,.383),(.5,1.),(.5,0.),(.5,1.),(1.,.421))
FOLD_UV=((.5,0.),(0.,.383),(.5,.402),(1.,.421),
         (.17,.702),(.5,.702),(.83,.702),(.5,1.))
FOLD_FACES=((0,1,2),(0,2,3),(1,4,5),(1,5,2),(2,5,6),(2,6,3),(4,7,5),(5,7,6))
FOLD_MAP=tuple(FOLD_UV[i] for face in FOLD_FACES for i in face)


def fold(mesh,root,a,b,c,along,back,width,slot):
    n=len(mesh.v)
    rib=(a+b)*.5+back*(width*.124)
    end=rib.lerp(c,.514)+back*(width*.214)
    wing=(along+back*.16)*(.679*width)
    pts=(root,a-along*width,rib,b+along*width,end-wing,end,end+wing,c)
    mesh.v.extend(tuple(p) for p in pts)
    for i,j,k in FOLD_FACES:mesh.face((n+i,n+j,n+k),slot)
    mesh.veins.extend(FOLD_MAP)
    mesh.folded+=1


def leaves(mesh,rng,shoots):
    # Narrow blades carry UVs from the petiole to the tip. Reserve the
    # extra shoulder loops for leaves within arm’s reach at each trunk.
    rr=rng.uniform
    remain=(MAX_TRIS-sum(len(f)-2 for f in mesh.f))//2
    lengths=[]
    for path,_,density in shoots:
        parts=[(b-a).length for a,b in zip(path,path[1:])]
        lengths.append((parts,sum(parts),density))
    step=max(.0255,sum(l*d for _,l,d in lengths)/max(1,remain))
    mesh.leaf_start=len(mesh.f)
    mesh.veins=[]
    mesh.folded=0
    variance=random.Random(53195)
    for (path,shade,_),(dist,length,density) in zip(shoots,lengths):
        sparse=variance.random()<.126
        leaf_end=variance.uniform(.731,.971) if sparse else 1.
        gap=variance.random()
        tone=variance.choice((3,3,4,4,5,5,6))
        if variance.random()<.46:shade=tone
        count=int(length*density/step)
        phi=rr(0,tau)
        size=rr(.857,1.144)
        tilt=rr(.32,.763)
        begin=0.;k=0
        for j in range(count):
            t=(j+rr(.131,.856))/count
            h=t*length
            while k+1<len(dist) and h>=begin+dist[k]:
                begin+=dist[k];k+=1
            axis=unit(path[k+1]-path[k])
            root=path[k]+axis*(h-begin)
            phi+=rr(2.04,2.807)
            side=Vector((cos(phi),sin(phi),0.))
            spread=tilt+rr(-.119,.346)
            direction=unit(axis*.58-UP*.42+side*spread)
            across=unit(direction.cross(side))
            turn=rr(-1.398,1.398)
            along=across*cos(turn)+direction.cross(across)*sin(turn)
            back=unit(along.cross(direction))
            blade=rr(.104,.164)*size*(1.-.28*t**5)
            width=blade*rr(.072,.127)
            curl=rr(.045,.198)
            a=root+direction*blade*rr(.338,.436)+back*(blade*curl*.39)
            b=a+direction*(blade*rr(-.072,.126))
            c=root+direction*blade-UP*blade*curl+along*(width*rr(-.74,.74))
            n=len(mesh.v)
            r=rng.random()
            slot=shade if r<.733 else (3+rng.randrange(4) if r<.971 else 7)
            if t>leaf_end or (abs(t-gap)<.057 and variance.random()<.42):continue
            if mesh.folded<1370 and root.z<2.8 and root.x**2+root.y**2<3.1:
                fold(mesh,root,a,b,c,along,back,width,slot)
            else:
                mesh.v.extend([tuple(root),tuple(a-along*width),tuple(b+along*width),tuple(c)])
                mesh.face((n,n+1,n+3),slot)
                mesh.face((n,n+3,n+2),slot)
                mesh.veins.extend(SIMPLE_UV)
            mesh.leaves+=1


def leaf_material(title,rgb):
    m,bs=surface('岸柳·'+title,rgb,.59)
    nt=m.node_tree
    def node(name,x,y):
        n=nt.nodes.new('ShaderNode'+name)
        n.location=(x,y)
        return n
    link=nt.links.new
    uv=node('UVMap',-1310,280)
    uv.uv_map=VEIN
    channels=node('SeparateXYZ',-1120,280)
    link(uv.outputs[0],channels.inputs[0])
    def ramp(src,x,y,values):
        n=node('ValToRGB',x,y)
        link(src,n.inputs[0])
        stops=n.color_ramp.elements
        for i,(v,s) in enumerate(values):
            el=stops[i] if i<2 else stops.new(v)
            el.position=v
            el.color=(*[c*s for c in rgb],1.)
        return n.outputs[0]
    base=ramp(channels.outputs['X'],-864,456,
              [(0.,.65),(.412,1.),(.5,1.56),(.588,1.),(1.,.61)])
    tips=node('MixRGB',-567,182)
    tips.blend_type='MULTIPLY'
    link(channels.outputs['Y'],tips.inputs[0])
    link(base,tips.inputs[1])
    tips.inputs[2].default_value=(1.283,1.142,.985,1.)
    bs.location=(-209,578)
    link(tips.outputs[0],bs.inputs['Base Color'])
    bs.inputs['IOR'].default_value=1.363
    trans=node('BsdfTranslucent',-206,-166)
    link(tips.outputs[0],trans.inputs[0])
    mix=node('MixShader',139,232)
    mix.inputs[0].default_value=.394
    link(bs.outputs[0],mix.inputs[1])
    link(trans.outputs[0],mix.inputs[2])
    out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    out.location=(434,229)
    link(mix.outputs[0],out.inputs['Surface'])
    return m


def willow_bark():
    """Split, dark bark on thick limbs. The two image maps are already
    packed in the campus master. No changes to the winter-tree materials.
    """
    mat,bs=surface('岸柳·风化干与涂白',(.056,.034,.019),.87)
    nt=mat.node_tree
    link=nt.links.new
    def node(kind,title,x,y):
        n=nt.nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        n.label=title
        return n
    def feed(socket,value):
        if hasattr(value,'node'):link(value,socket)
        else:socket.default_value=value
    def vec(op,a,b,x,y):
        n=node('VectorMath','',x,y)
        n.operation=op
        feed(n.inputs[0],a)
        feed(n.inputs[1],b)
        return n.outputs[0]
    def calc(op,a,b,x,y):
        n=node('Math','',x,y)
        n.operation=op
        feed(n.inputs[0],a)
        feed(n.inputs[1],b)
        return n.outputs[0]
    def mix(op,w,a,b,x,y,title=''):
        n=node('MixRGB',title,x,y)
        n.blend_type=op
        for socket,value in zip(n.inputs,(w,a,b)):feed(socket,value)
        return n.outputs[0]
    def ramp(src,x,y,title,stops):
        n=node('ValToRGB',title,x,y)
        link(src,n.inputs[0])
        for i,(p,c) in enumerate(stops):
            el=n.color_ramp.elements[i] if i<2 else n.color_ramp.elements.new(p)
            el.position=p
            el.color=(*((c,)*3 if type(c)==float else c),1.)
        return n.outputs[0]
    def noise(src,freq,detail,x,y):
        n=node('TexNoise','',x,y)
        n.inputs['Scale'].default_value=freq
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.62
        link(src,n.inputs['Vector'])
        return n
    p=node('TexCoord','局部米',-2610,1030).outputs['Object']
    tex=vec('MULTIPLY',p,(1.53,1.53,.95),-2380,1300)
    def packed(layer,y):
        n=node('TexImage','原件树皮',-2120,y)
        n.image=bpy.data.images['japanese_camphor_bark_'+layer+'.jpg']
        if not n.image.packed_file:raise ValueError('Expected embedded bark')
        n.projection='BOX'
        n.projection_blend=.39
        link(tex,n.inputs['Vector'])
        return n.outputs['Color']
    base=packed('color',1240)
    rough=packed('rough',1590)

    grain=node('Attribute','树杈顺纹',-2620,427)
    grain.attribute_name=GRAIN
    warp=noise(p,5.7,4.,-2370,863).outputs['Color']
    warp=vec('MULTIPLY',warp,(.068,.068,.066),-2140,711)
    grain=vec('ADD',grain.outputs['Vector'],warp,-1914,519)
    space=vec('MULTIPLY',grain,(1.,1.,.191),-1710,517)
    vor=node('TexVoronoi','纵向裂板',-1483,687)
    vor.feature='DISTANCE_TO_EDGE'
    vor.inputs['Scale'].default_value=31.
    link(space,vor.inputs['Vector'])
    ridge=ramp(vor.outputs['Distance'],-1223,683,'裂谷与翘边',
               [(0.,.04),(.022,.277),(.059,.887),(.123,1.),(.38,.83)])
    flake=noise(space,47.,3.5,-1455,173).outputs['Fac']
    grain=ramp(flake,-1223,155,'浮皮',[(.25,.16),(.46,.68),(.62,1.)])
    fine=noise(p,127.,3.,-1730,-1089).outputs['Fac']
    relief=mix('MULTIPLY',.54,ridge,grain,-941,559,'顺纹起伏')
    relief=mix('MIX',.231,relief,fine,-865,294,'风蚀')
    scab=ramp(fine,-1220,-1066,'鳞片断痕',[(.387,.0),(.622,.63)])
    relief=mix('MIX',scab,relief,grain,-638,129)
    shade=ramp(relief,-432,571,'片状老皮',
               [(0.,(.008,.005,.004)),(.36,(.019,.013,.009)),
                (.65,(.035,.024,.017)),(.93,(.077,.053,.036))])
    dark=mix('MULTIPLY',.975,base,(.132,.145,.133,1.),-937,1040)
    bark=mix('MIX',.588,dark,shade,-407,983)
    patches=noise(p,6.,4.,-2080,-193).outputs['Fac']
    chips=noise(p,79.,3.,-2080,-646).outputs['Fac']
    mark=mix('MIX',.28,patches,chips,-1729,-646)
    dry=ramp(mark,-1382,-785,'剥蚀边缘',[(.574,0.),(.68,.583)])
    skin=mix('MIX',dry,bark,(.145,.138,.125,1.),-140,989,'灰斑')
    z=node('SeparateXYZ','根颈',-2090,-1162)
    link(p,z.inputs[0])
    height=calc('MULTIPLY',patches,.65,-1816,-183)
    edge=calc('SUBTRACT',height,z.outputs['Z'],-1564,-211)
    edge=calc('ADD',edge,.866,-1294,-240)
    margin=ramp(edge,-1060,-228,'斑驳边缘',[(.414,0.),(.566,1.)])
    wear=ramp(mark,-1110,-675,'涂白脱落',[(.351,.01),(.531,.92)])
    wash=calc('MULTIPLY',wear,margin,-722,-356)
    wash=calc('MULTIPLY',wash,relief,-468,-388)
    paint=mix('MIX',wash,skin,(.295,.315,.311,1.),127,963,'残留石灰')
    foot=ramp(z.outputs['Z'],-1100,-1122,'泥迹',[(.054,.147),(.254,1.)])
    body=mix('MIX',foot,(.017,.011,.006,1.),paint,392,970)
    link(body,bs.inputs['Base Color'])
    link(rough,bs.inputs['Roughness'])
    bs.inputs['Specular IOR Level'].default_value=.227
    # Derive the surface normals from full-scale relief, never from the
    # low-albedo display colour, so the dark grooves keep their side light.
    high=mix('ADD',.351,relief,base,-182,385)
    high=mix('ADD',.357,high,chips,46,369)
    high=mix('ADD',.237,high,wash,263,364)
    bump=node('Bump','裂隙与翘皮',518,379)
    bump.inputs['Distance'].default_value=.0147
    bump.inputs['Strength'].default_value=.72
    link(high,bump.inputs['Height'])
    link(bump.outputs[0],bs.inputs['Normal'])
    bs.location=(774,973)
    next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').location=(1112,979)
    return mat


def palette():
    bark=willow_bark()
    mats=[bark,surface('岸柳·栗色枝',(.029,.016,.008),.8)[0],
          surface('岸柳·嫩条',(.133,.117,.035),.75)[0]]
    for title,rgb in (('深绿',(.045,.106,.036)),('青绿',(.084,.182,.056)),
                      ('浅绿',(.138,.254,.089)),('银绿',(.216,.31,.124)),
                      ('残黄',(.326,.267,.083))):
        mats.append(leaf_material(title,rgb))
    return mats


def build(st,label,kind,mats,sites):
    rng=random.Random(17561+kind*413)
    tree,paths=skeleton(rng,kind)
    tree.kind=kind
    tree.origins=[(x,y,z,s,s*cos(a),s*sin(a)) for x,y,z,s,a in sites]
    shoots=framework(tree,paths,kind,rng)
    spurwood(tree,paths,kind,shoots)
    leaves(tree,rng,shoots)
    tree.verts,tree.faces,tree.indices,tree.mats=tree.v,tree.f,tree.mi,mats
    ob=st.add('岸柳',label,tree,(0.,0.,0.),
              note='汀步反向及廊中段。岸边斜伸干、低垂细叶和透光间隙依实景估建。被挡根部、上冠和准确树种待核。')
    ob['HZ2_连续树干面数']=tree.core[1]
    ob['HZ2_垂枝数']=len(shoots)
    ob['HZ2_叶片数']=tree.leaves
    ob['HZ2_近景弧叶数']=tree.folded
    ob['HZ2_最低条梢']=min(path[-1].z for path,_,_ in shoots)
    me=ob.data
    grain=me.attributes.new(GRAIN,'FLOAT_VECTOR','POINT')
    vec=np.zeros((len(me.vertices),3),dtype='f')
    vec[:tree.core[0]]=tree.grain
    grain.data.foreach_set('vector',vec.ravel())
    uv=me.uv_layers.new(name=VEIN)
    coords=np.zeros((len(me.loops),2),dtype='f')
    start=me.polygons[tree.leaf_start].loop_start
    coords[start:]=np.asarray(tree.veins,dtype='f')
    uv.data.foreach_set('uv',coords.ravel())
    me.update()
    if len(me.loop_triangles)>MAX_TRIS:raise ValueError('Willow budget')
    return ob


def install(st,arc,sites):
    """World root, uniform scale, yaw in radians. The first tree is the hero."""
    if not len(sites):return []
    mats=palette()
    objects=[]
    for i,(x,y,z,scale,yaw) in enumerate(sites):
        if not scale>0:raise ValueError('Expected positive willow scale')
        label='近岸垂柳%02d'%(i+1)
        if i<2:
            ob=build(st,label,i,mats,sites[i::2])
        else:
            ob=objects[i%2].copy()
            ob.name=st.key+label
            st.group('岸柳').objects.link(ob)
            st.objects.append(ob.name)
        ob.location=(x,y,z)
        ob.scale=(scale,)*3
        ob.rotation_euler.z=yaw
        objects.append(ob)
    return objects
