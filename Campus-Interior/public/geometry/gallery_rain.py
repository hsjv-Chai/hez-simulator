# SPDX-License-Identifier: GPL-3.0-or-later
"""A few occupied bays on the third floor of Zhongyun, beside the south rail."""
from math import pi, sin, cos, tau
from random import Random
from mathutils import Vector, Matrix
from kit import Shape, scene, bpy, d
from survey_parts import Study, colour, check_views, require, tree
from zhongyun_stair import LEVELS, KEY as STAIR

KEY='J5·廊下·'
NOTE='三层南廊西段的挂伞实景。挂法、间距、配色及占用的栏跨为估计，不推定教室门序。'
F=LEVELS[2]
BAYS=(
    ('西一',(-22.22,-21.90,-21.69,-21.45,-21.21,-20.56,-20.31,-20.09,-19.84,-19.52)),
    ('西二',(-18.05,-17.84,-17.36,-16.61,-16.39,-16.19,-15.95,-15.74,-15.48)),
    ('西三',(-12.02,-11.80,-11.57,-11.36,-10.94,-10.23,-9.99,-9.74,-9.48)),
    ('西四',(-7.87,-7.41,-6.97,-6.74,-6.51,-6.04,-5.82,-5.58)),
)
VIEWS=(
    ('三层望东',241,531,(-18.211,81.978,F+1.542),(-11.16,81.941,F+1.291),17.4),
    ('雨伞和花栏',251,541,(-19.454,82.431,F+1.366),(-20.639,81.057,F+.861),24.),
)

def canopy(g,x,y,z,length,r,phase,mat,trim,slack):
    # Alternating ridges and valleys: a bound section and the loose folded hem.
    n=16
    tilt=.028*sin(phase)
    def pt(t,a,size,drop):
        return (x+tilt*t+size*cos(a),y+.011*t+size*sin(a),z-length*t-drop)
    levels=[(.002,.334),(.113,.564),(.258,.656),(.285,.619),
            (.37,.786),(.60,1.025),(.788,.692),(1.,.122)]
    vs=[]
    fs=[tuple(range(n))]
    for row,(t,width) in enumerate(levels):
        for j in range(n):
            a=j*tau/n+phase+sin(t*pi)*.34-t*.16
            ridge=1. if j%2==0 else .727
            flare=(slack if 3<row<7 else 1.)
            size=r*width*ridge*flare*(1+.093*sin(j*4+phase))
            drop=sin(t*pi)*length*(.038*cos(j*pi)+.026*sin(j*5.8))
            vs.append(pt(t,a,size,drop))
            if row:
                u=(row-1)*n+j
                v=(row-1)*n+(j+1)%n
                fs.extend(((u,u+n,v),(v,u+n,v+n)))
    fs.append(tuple(reversed(range(len(vs)-n,len(vs)))))
    g.solid(vs,fs,mat)
    def center(t):
        return pt(t,0.,0.,0.)
    g.rod(center(.30),center(.236),r*.73,trim,16)
    g.rod(center(.986),center(1.034),.008,trim,8)

def umbrellas(st):
    rng=Random(309)
    dark=colour(KEY+'炭色橡胶',(.014,.013,.011),.49)
    silver=colour(KEY+'伞扣',(.32,.302,.265),.29,.5)
    cloth=[colour(KEY+'伞布'+str(i),c,.56)for i,c in enumerate((
        (.012,.015,.019),(.026,.039,.08),(.063,.066,.079),
        (.196,.064,.028),(.234,.326,.447),(.75,.476,.236),(.592,.609,.564)))]
    for group,xx in BAYS:
        g=Shape()
        for k,x in enumerate(xx):
            u=rng.random()
            t=F+1.117
            y=81.211+rng.uniform(-.012,.008)
            # Railing cap is slightly deeper and lower in the interior study.
            # U-shaped hanging loops bridge both versions of the same rail.
            loop=[(x-.012,81.026,t-.063),(x-.012,81.026,t+.028),
                  (x,81.089,t+.027),(x,81.116,t-.013),(x,y,t-.108)]
            for a,b in zip(loop,loop[1:]):
                g.rod(a,b,.0054,dark,7)
            z=t-.108
            g.rod((x,y,z+.011),(x,y,z-.081),.022,dark,12)
            g.rod((x,y,z-.064),(x,y,z-.072),.024,silver,12)
            cloth_id=rng.choice((0,0,0,1,1,2,2,2,4,6))
            if group=='西一' and k==7:cloth_id=5
            if group=='西二' and k==3:cloth_id=3
            length=(.673+.126*u) if k%4==0 else .292+.232*u
            canopy(g,x,y,z-.074,length,.054+.014*u,tau*rng.random(),cloth[cloth_id],
                   dark,1.209 if k%3==1 else 1.)
        st.add('三层南廊','挂伞·'+group,g,(xx[0],81.10,F+1.125))

def apply(full):
    st=Study(None,KEY,Matrix.Identity(4),full,NOTE)
    umbrellas(st)
    c=st.group('三层南廊')
    for n in ('24','25'):
        scene(n).collection.children.link(c)
    for title,f,k,eye,target,lens in VIEWS:
        cam=st.view(title,f,eye,target,lens,k)
        sc=scene('24')
        require(all(m.frame!=f for m in sc.timeline_markers),'Missing view slot')
        sc.timeline_markers.new(title,frame=f).camera=cam
        sc.frame_end=max(sc.frame_end,f)
    scene('24').collection.children.link(st.group('机位'))
    rec=st.record()
    rec['checks']=verify(full)
    return rec

def verify(full):
    check_views(scene('24'),KEY,[q[1] for q in VIEWS])
    if full:
        check_views(scene('31'),KEY,[q[2] for q in VIEWS])
    for n in ('31','24','25') if full else ('24','25'):
        sc=scene(n)
        names=[KEY+'挂伞·'+g for g,_ in BAYS]
        drops=[sc.objects[q] for q in names]
        for o in drops:
            bounds=[o.matrix_world@Vector(b) for b in o.bound_box]
            require(max(p.y for p in bounds)<81.348 and min(p.z for p in bounds)>F+.041,
                    'Umbrella outside rail margin '+o.name)
        # Confirm loops intersect the real railing, including the separate study variant.
        name='J1·南廊 · 合模 · 上层原柱栏与花槽' if n=='31' else STAIR+'三廊·外侧'
        gallery='J6·仲云三层·'
        current=gallery+'三瓣铁花与扶手' in sc.objects
        if current:name=gallery+'三瓣铁花与扶手'
        rail=tree([sc.objects[name]],Matrix.Identity(4))
        for o in drops:
            hits=rail.overlap(tree([o],Matrix.Identity(4)))
            require(hits,'Floating umbrella group '+n+o.name)
            if current:
                # Each individual U-loop must meet the cap, independently of its neighbours.
                contacts=[(o.matrix_world @ o.data.vertices[o.data.polygons[j].vertices[0]].co)
                          for _,j in hits]
                for x in next(xs for key,xs in BAYS if o.name==KEY+'挂伞·'+key):
                    require(any(abs(p.x-x)<.028 and p.z>F+1.062 for p in contacts),
                            ('Loop outside rail',n,x))
        if current:
            roof=sc.objects[gallery+'横木格栅']
            slats=(len(roof.data.vertices)-24)//12
            tubes=sc.objects[gallery+'灯管灯脚与托片']
            bulbs=sum(1 for p in tubes.data.polygons if
                len(p.vertices)==16 and tubes.data.materials[p.material_index].name.endswith('日光灯管'))//2
            require(slats==585 and bulbs>12,('Revised slat assembly',slats,bulbs))
            continue
        top=sc.objects[STAIR+'三廊·格栅与灯']
        require(len(top.data.vertices)==535*8,'Third floor slat assembly')
    return dict(bays=len(BAYS),umbrellas=sum(len(v)for _,v in BAYS),cross_slats=slats if current else 512,lights=bulbs if current else 10)
