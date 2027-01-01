# SPDX-License-Identifier: GPL-3.0-or-later
"""The exposed return walk immediately outside the curved parapet in 31."""
from math import atan2, pi
from mathutils import Matrix, Vector
from kit import Shape, scene
from survey_parts import place, require, section, transform
from gallery_cases import splice
from gallery_fittings import TAG, finish
from gallery_terrace import EAST, LOW, curb

ROAD = .216
WIDTH = 2.728
CURB = WIDTH+.131
TURF = .268
# Reuse the original four bushes at the photographed hedge line. The exemplar
# trees and all planting in scene 01 stay untouched.
BUSHES = (
    ('灌木 · 樟.144',(-46.925,120.363),34.66,4.79),
    ('灌木 · 樟.145',(-48.324,121.876),30.87,4.92),
    ('灌木 · 樟.164',(-48.031,120.367),32.71,4.64),
    ('灌木 · 桂.404',(-50.068,124.601),28.54,4.47),
)


def relocate(arc):
    sc = scene('31')
    swaps = {}
    for name,(x,y),s,t in (*BUSHES,('水杉.020',(-70.386,133.411),4.105,4.253)):
        ob = sc.objects[name]
        pivot = ob.matrix_world.translation
        require((pivot.xy-Vector((x,y))).length<.003,name+' changed')
        dst = arc.pos(s,t,pivot.z+(.253 if t>4.5 else .286))
        moved = ob.copy()
        moved.name = TAG+'绿缘·'+name
        moved['HZ2_基准'] = name
        moved['HZ2_依据'] = '花栏外为连贯水泥路。原灌木移到草沿，低杉枝转向避开行人。绿化间距估计。'
        angle = pi/6 if name=='水杉.020' else 0.
        moved.matrix_world = (Matrix.Translation(dst) @ Matrix.Rotation(angle,4,'Z')
                              @ Matrix.Translation(-pivot) @ ob.matrix_world)
        if name=='水杉.020':
            moved.hide_render = moved.hide_viewport = True
            moved['HZ2_依据'] = '草地端为低位分叉的冬树。暂存早期杉树位置用于对比。'
        swaps[name] = moved
    # Keep the garden opening clear. Existing shrubs were stacked around
    # one trunk on the end lawn. Two of them make up the photographed low
    # red-tipped hedge on the right of the stone path.
    for suffix,x,y,z,size in (('082',-47.833,108.546,.224,.78),
                               ('083',-47.699,106.894,.203,.77),
                               ('084',-47.858,105.361,.154,.73),
                               ('136',-73.384,133.302,.232,.61),
                               ('137',-73.031,131.857,.153,.61)):
        source = sc.objects['灌木 · 石楠.'+suffix]
        pivot = source.matrix_world.translation
        require(-46.45<pivot.x<-44.68 and 107.2<pivot.y<108.5,'Check garden hedge')
        plant = source.copy()
        plant.name = TAG+'绿缘·'+source.name
        plant['HZ2_基准'] = source.name
        plant['HZ2_依据'] = '按实拍留空弧阶正前的草地。石径右侧为矮篱。品种、数量和修剪高度取近似。'
        plant.matrix_world = (Matrix.Translation((x,y,z)) @ Matrix.Scale(size,4)
                              @ Matrix.Translation(-pivot) @ source.matrix_world)
        swaps[source.name] = plant
    # The fan is visibly paved with the same light stone as the steps.
    # Start with the classroom surface in 01. Scene 31 later forks the mesh
    # to adjust the arc, with the source UV and diamond inlays retained.
    fan = sc.objects['面湖石阶 · 扇形收边与方块拼花']
    require(len(fan.data.vertices)==4416 and
            fan.material_slots[2].material.name=='院侧·浅釉瓦' and
            fan.material_slots[0].material.name=='踏步·花岗岩','Fan paving changed')
    paving = fan.copy()
    paving.name = TAG+'浅石扇形拼花平台'
    paving.material_slots[2].link = 'OBJECT'
    paving.material_slots[2].material = fan.material_slots[0].material
    paving['HZ2_基准'] = fan.name
    paving['HZ2_依据'] = '沿台阶上方可见浅色铺面和菱形拼花。沿用原梯面花岗岩材质。'
    swaps[fan.name] = paving
    return swaps


def append_at(g, part, arc, s, t, z=0.):
    # Positive local Y goes towards the balustrade.
    _,n = arc.at(s)
    splice(g,transform(part,place(*arc.pos(s,t,z),atan2(n.x,-n.y))))


def grass_bank(g,arc,grass):
    # Tuck the outer edge down into the original planted strip. Stop short of
    # the lake. The side path branches from the straight apron.
    s0,s1 = -.398,40.81
    samples = [s0]+[s for s in arc.station if s0+.001<s<s1-.001]+[s1]
    profile = ((5.464,-.09),(CURB-.012,-.09),(CURB-.012,TURF),
               (3.662,TURF),(4.531,.231),(5.202,.153),(5.464,-.055))
    vs = [arc.pos(s,t,z) for s in samples for t,z in profile]
    count = len(profile)
    fs = [tuple(reversed(range(count))),tuple(range(len(vs)-count,len(vs)))]
    for j in range(0,len(vs)-count,count):
        for k in range(count):
            a,b = j+k,j+(k+1)%count
            fs.append((a,b,b+count,a+count))
    g.solid(vs,fs,grass)


def lawn(g,lines,mat):
    """Taper a gridded strip down to the old terrain. Rows run left to right."""
    n = len(lines[0])
    vs = [v for line in lines for v in line]
    edge = [*range(n),*range(2*n-1,len(vs),n),
            *range(len(vs)-2,len(vs)-1-n,-1),*range(len(vs)-2*n,0,-n)]
    fs = []
    for j in range(0,len(vs)-n,n):
        for i in range(j,j+n-1):
            fs.extend(((i,i+1,i+n+1),(i,i+n+1,i+n)))
    count = len(vs)
    # Keep a compact closed base below all neighbouring surfaces.
    for a in edge:
        x,y,_ = vs[a]
        vs.append((x,y,-.128))
    for j,a in enumerate(edge):
        k = (j+1)%len(edge)
        fs.append((edge[k],a,count+j,count+k))
    fs.append(tuple(reversed(range(count,len(vs)))))
    g.solid(vs,fs,mat)


def drive_edge(g,stone,grass):
    from gallery_trail import ENTRY
    # The lamp is immediately behind the last western kerbstone. The angled
    # lead-in is wider than the flagstone path, with a short east return.
    for start,end,n in ((-84.78,ENTRY[0],20),(ENTRY[1],EAST,2)):
        edge = [(x,curb(x)) for x in (start+(end-start)*j/n for j in range(n+1))]
        for j in range(0,n,2):
            a = edge[j:j+3]
            b = [(x,v-.131) for x,v in a]
            top = [(x,v+.006) for x,v in a]
            section(g,top+b[::-1],-.092,LOW+.086,stone)
        lines = []
        for depth in (2.25,1.405,.812,.556,.231,0.):
            row = []
            for i,(x,v) in enumerate(edge):
                f = min(1.,depth/1.15)
                t = max(0.,min((x+81.)/1.3,1.))
                z = TURF-f*(.104*t+.325*(1.-t))
                if start<-80.:
                    dx = .25*depth*i/n
                    if x>-76.2:
                        z = max(z,.267-.11*max(0.,depth-.602))
                else:
                    dx = .315*max(0.,depth-.129)
                    if depth>.129:
                        z = min(z,.179+.076*min(1.,(x-start+.036+dx)/.426))
                row.append((x+dx,v-depth,z))
            lines.append(row)
        lawn(g,lines,grass)


def teaching(put,m):
    """Raise the visible plinth band from the level of the stepped landing."""
    wall = scene('31').objects['五开间砖柱 · 主体凹进']
    vs = wall.data.vertices
    require(len(vs)==20912,'Classroom arcade changed')
    g = Shape()
    joint = finish('柱脚灰缝',(.133,.122,.105),.91)
    for k in range(0,192,32):
        a,b,c = (wall.matrix_world@vs[i].co for i in range(k,k+3))
        require(abs(a.x+39.673)<.002 and .88<a.y-b.y<1.27,'Classroom pier')
        x,y = (a.x+c.x)*.5-.014,(a.y-b.y)*.5+b.y
        w,d = c.x-a.x+.092,a.y-b.y+.101
        # The existing stone base itself rises to 1.0115 at the ledge.
        g.box(x,y,1.354,w,d,.699,m.stone)
        for z in (1.019,1.357,1.699):
            g.box(x,y,z,w+.003,d+.003,.005,joint)
        g.box(x-w/2,y,1.358,.004,.005,.677,joint)
        g.box(x,y,1.727,w+.043,d+.043,.053,m.stone)
        g.box(x,y,1.788,w+.106,d+.106,.072,m.stone)
    x,y = -39.875,114.622
    g.rod((x,y,.9),(x,y,4.169),.047,m.white,18)
    for z in (1.232,2.295,3.966):
        g.rod((x,y,z-.034),(x,y,z+.034),.055,m.chalk,18)
        g.box(x+.116,y,z,.217,.041,.044,m.chalk)
    put('园路','教学廊柱脚和落水管',g,'按原五开间柱距补石座、挑边和端柱边明管。以平台地面为准估计高度。')


def fittings(put,arc):
    from gallery_iron import drains, lamps
    put('园路','泄水篦与双孔方盖',drains(arc),'双列铁篦、中脊和同一横排的双孔，靠音乐厅一组沿用估计位置。')
    put('园路','绿漆矮灯',lamps(arc),'薄平圆盖与筒身透光花，汀步侧兰草与弧道侧字根据近照区分。另一面与灯距为估计。')
