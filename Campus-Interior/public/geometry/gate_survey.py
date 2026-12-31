# SPDX-License-Identifier: GPL-3.0-or-later
"""Incremental exterior survey at the south gate and spring plaza.

Reuses the engraved front/back lettering, existing canopy footprints and
terrace landings. No images or attribution records are embedded.
"""
from math import cos, sin, pi, isfinite
from random import Random

from kit import bpy, d, scene, Shape, material, park, trim, Vector

BASE = '南门 · 石刻与花台'
STONE = '刻字 01 · 南门校名石 · 蘇步青題'
JOINTS = '石刻 01 · 石材拼缝'
LODGE = '门廊 · 抹灰檐带与值班室'
STEPS = '上下两段折线石阶与平台'
WALL = '弧形石壁与跌水槽'
NOZZLE = '花岗岩勾缝、叠级和滴水边'
ROCK = '泰山石与金属 · 七向轮廓拟合'
TOWER = '偏心折板 · 宽缓翼、窄陡翼与排水沟'
P = 'J2·南门·'
S = 'J2·大阶·'
M = 'J2·碑池·'
F = 'J2·涌泉·'
REVISED = {BASE: P+'花台与石座', STONE: P+'双面题刻', JOINTS: P+'石材拼缝',
           LODGE: P+'门房与檐口', STEPS: S+'两段各四级'}
LEAVES = tuple(P+'铁门'+i+j for i in ('西','东') for j in ('左扇','右扇'))
GROUPS = {
    'sign': [REVISED[BASE], REVISED[STONE], REVISED[JOINTS], P+'红石侧板', P+'前排矮篱与路缘'],
    'leaves': [P+'方柱与侧栏', *LEAVES],
    'lodges': [REVISED[LODGE], P+'门房檐带及灯架','门扇与拉手.001','铝合金窗组.001',
               'J0·拉手安装件 | 001','门扇与拉手.003','铝合金窗组.004','J0·拉手安装件 | 003'],
    'stair': [REVISED[STEPS], S+'踏面分缝'],
    'memorial': [M+'弧形压脚与碑板分缝', M+'两侧挺水阔叶', M+'陶盆与睡莲'],
    'cascade': [F+'出水缝下细流'],
}
CX, GATE_Y = 2.421708, 17.291
POST = 11.6679
# Frontal proportions from the edge of the engraved slab through the red
# stone to the inner post, scaled to the existing pair of exterior posts.
HALF = POST*4.34/13.19
SIDE = POST*6.08/13.19
INNER = POST*7.20/13.19
RAKE = .116
HINGE = .139
RISING = 2.974
LOW = 2.368
ARCH = RISING-LOW
TAG = '南门与广场补测'
ARCHIVE = 'J2·存档 | 南门与门廊补测前'


def _check(condition, detail):
    if not condition:
        raise ValueError(TAG+' | '+str(detail))


def _meta(obj, description):
    obj['HZ2_来源'] = TAG+' | '+description
    return obj


def _copy(name, description):
    """Archive an original without disconnecting other objects or collections."""
    ref=d.objects[name]
    _check(ref.type=='MESH' and not ref.children and (not ref.modifiers or
           (name==STONE and len(ref.modifiers)==1 and ref.modifiers[0].type=='BEVEL')), name)
    _check(REVISED[name] not in d.objects, name)
    o=ref.copy()
    o.data=ref.data.copy()
    o.name=o.data.name=REVISED[name]
    for col in list(ref.users_collection):
        col.objects.link(o)
    o['HZ2_基准']=name
    park(ref, ARCHIVE)
    return _meta(o, description)


def _span(ob):
    vals=[ob.matrix_world @ v.co for v in ob.data.vertices]
    return [tuple(round(fn(t),5) for t in zip(*vals)) for fn in (min,max)]


def _sign():
    """Register the old engraved surfaces and their seams together."""
    stone=d.objects[STONE]
    lo,hi=_span(stone)
    _check(abs((hi[0]+lo[0])/2-CX)<.001 and abs(hi[2]-2.475)<.001, STONE)
    scale=2*HALF/(hi[0]-lo[0])
    old=d.objects[BASE]
    tiles=Shape()
    red=[material(P+'红花岗石'+str(i),rgb,.61)
         for i,rgb in enumerate(((.292,.115,.084),(.265,.094,.071),(.28,.104,.081)))]
    mortar=material(P+'红石接缝',(.108,.058,.044),.76)
    cap=material('压顶·银灰')
    # Two imposts stop below the central inscription. On both sides the
    # short screen is visible between the red stone and the iron gate.
    for sign in (-1,1):
        wid=SIDE-HALF
        x=CX+sign*(HALF+wid/2)
        tiles.box(x,17.401,1.014,wid-.013,.787,2.024,mortar)
        for i in range(2):
            for j in range(3):
                tiles.box(x+sign*(i-.5)*wid/2,17.401,.341+j*.674,
                          wid/2-.009,.839,.666,red[(i+2*j)%3])
        tiles.box(x,17.401,2.035,wid,.855,.024,cap)
    _meta(tiles.finish(GROUPS['sign'][3],old,(CX,17.401,0.)),
          '题名石两旁红褐石板低于主石。侧宽与分缝按正、斜面估计。')
    # Existing grass stays in the raised bed. A separate lower hedge meets
    # the pale stone border and keeps the dedication and stamp visible.
    q=Shape()
    for i in range(14):
        x=CX+(i-6.5)*.731
        q.box(x,15.374,.128,.726,.127,.204,'预制混凝土·压顶')
    for sg in (-1,1):
        q.box(CX+sg*5.046,15.778,.128,.126,.678,.204,'预制混凝土·压顶')
    q.box(CX,15.789,.138,9.965,.698,.151,'种植土')
    leaves=[material(P+'绛叶'+str(i),rgb,.69) for i,rgb in enumerate(
            ((.093,.041,.039),(.074,.039,.028),(.12,.061,.044),(.065,.053,.024)))]
    twigs=material('树皮·香樟')
    rng=Random(426)
    for i in range(48):
        for j in range(3):
            p=Vector((CX+(i-23.5)*.206+rng.uniform(-.026,.026),
                      15.58+j*.198+rng.uniform(-.018,.018),.204))
            top=p+Vector((rng.uniform(-.023,.023),.01,.164+j*.025+rng.uniform(-.017,.015)))
            q.rod(p,top,.012,twigs,5,.005)
            for k in range(12):
                a=2*pi*(k/12+rng.uniform(-.04,.04))
                p0=top-Vector((0,0,rng.uniform(.001,.098)))
                p1=p0+Vector((cos(a)*.104,sin(a)*.096,rng.uniform(.007,.047)))
                q.rod(p0,p1,.004,twigs,4,.002)
                u=Vector((-sin(a),cos(a),0))*.031
                mid=p0.lerp(p1,.57)
                leaf=[p0,mid-u,p1,mid+u]
                q.shell([v-Vector((0,0,.002)) for v in leaf],leaf,rng.choice(leaves))
    _meta(q.finish(GROUPS['sign'][4],old,(CX,15.8,.08)),
          '正面可见两级收边与前排小叶矮篱。植株色相和密度为示意。')
    _gate(old)
    for name in (STONE,JOINTS):
        o=_copy(name,'沿用原双面凹刻与印章轮廓。石面宽高比和后倾量按多视角比例估算。')
        # The source has a 90 degree rotation about X. Transform world
        # coordinates explicitly so that the grout stays on the raked face.
        T=d.objects[name].matrix_world.copy()
        inv=T.inverted()
        for v in o.data.vertices:
            pt=T@v.co
            pt.x=CX+(pt.x-CX)*scale
            pt.y+=RAKE*(pt.z-1.235)
            v.co=inv@pt
        o.data.update()
    o=_copy(BASE,'保留既有前后花台与花土。底座收进正面，原合体栏杆另归档。')
    bpy.context.view_layer.update()
    mesh=o.data
    keep={'铺装·灰石','预制混凝土·压顶','种植土'}
    discard={i for f in mesh.polygons if mesh.materials[f.material_index].name not in keep
             for i in f.vertices}
    trim(o,lambda pt,i:i in discard)
    _check(len(o.data.vertices)==40, BASE)
    T=o.matrix_world.copy()
    inv=T.inverted()
    for v in o.data.vertices:
        pt=T@v.co
        if 16.8<pt.y<18:
            pt.x=CX+(pt.x-CX)*(SIDE-.045)/4.9535
            pt.z=min(pt.z,.158)
            v.co=inv@pt
    o.data.update()
    return dict(anchor_x_m=CX, previous_width_m=round(hi[0]-lo[0],4),
                estimated_width_m=round(2*HALF,4), central_height_m=hi[2],
                estimated_rake=RAKE, side_height_m=2.047,
                post_offsets_m=[round(INNER,4),POST], leaf_pairs=2)


def _rail(g,points,w,h,mat):
    """A continuous rail with rectangular section, following an XZ profile."""
    pts=[]
    for x,y,z in points:
        pts.extend([(x,y-w/2,z-h/2),(x,y+w/2,z-h/2),
                    (x,y+w/2,z+h/2),(x,y-w/2,z+h/2)])
    fs=[(i+j,i+(j+1)%4,i+4+(j+1)%4,i+4+j) for i in range(0,len(pts)-4,4) for j in range(4)]
    g.solid(pts,[(3,2,1,0),*fs,tuple(range(len(pts)-4,len(pts)))],mat)


def _line(g,points,r,mat):
    for a,b in zip(points,points[1:]):
        g.rod(a,b,r,mat,5)


def _gate(ref):
    iron=material('深色烤漆')
    trim_metal=material(P+'门花黑铁',(.025,.028,.031),.37,.61)
    edge=material(P+'门花浅棱',(.092,.079,.066),.43,.54)
    q=Shape()
    for side in (-1,1):
        for k in (INNER,POST):
            x=CX+side*k
            q.box(x,GATE_Y,1.306,.204,.213,2.612,iron)
            q.box(x,GATE_Y,2.616,.239,.249,.038,trim_metal)
            q.box(x,GATE_Y,.157,.235,.233,.284,iron)
            for z in (.326,2.26):
                q.rod((x-.145,GATE_Y,z),(x+.145,GATE_Y,z),.026,trim_metal,8)
        # Shallow open side fence returns to the slab. No temporary barriers.
        center=CX+side*(INNER-.105+SIDE)*.5
        width=INNER-.093-SIDE
        for z in (.14,.42,1.03,1.356,1.552):
            q.box(center,GATE_Y,z,width,.046,.031,iron)
        for k in range(8):
            x=center+side*(k-3.5)*width/8
            q.box(x,GATE_Y,.903,.023,.029,1.568,iron)
            q.rod((x,GATE_Y,1.65),(x,GATE_Y,1.713),.012,iron,4,.036)
            q.rod((x,GATE_Y,1.713),(x,GATE_Y,1.811),.036,iron,4,.002)
            for z in (.31,.98,1.43):
                q.box(x,GATE_Y,z,.055,.044,.038,trim_metal)
    _meta(q.finish(GROUPS['leaves'][0],ref,(CX,GATE_Y,0)),
          '保留两侧外柱轴位，重设靠题字石立柱。短栏连接较低侧石。')
    idx=0
    for side in (-1,1):
        center=CX+side*(INNER+POST)/2
        for s in (-1,1):
            half=(POST-INNER)/2-HINGE
            # t=0 is the meeting stile, t=1 the hinge. The crest is flat
            # at the meeting point and drops towards each side post.
            def pt(t,dz=0.,dy=0.):
                t1=max(0.,min(1.,(t-.082)/.881))
                base=RISING-ARCH*(t1*t1*(3.-2.*t1))
                return (center+s*(.019+t*(half-.019)),GATE_Y+dy,base+dz)
            def fixed(t,z,h,a=.035,b=.051):
                g.box(pt(t)[0],GATE_Y,z,a,b,h,iron)
            g=Shape()
            for dz,h,w in ((0.,.044,.072),(-.144,.034,.062),(-.317,.034,.062)):
                path=[pt(i/32,dz) for i in range(33)]
                _rail(g,path if s>0 else path[::-1],w,h,iron)
            for z,h in ((.147,.058),(.26,.022),(.861,.042),(.937,.023)):
                fixed(.5,z,h,half-.019,.069)
            for t,w in ((.015,.082),(.083,.032),(.935,.041),(.985,.071)):
                h=pt(t)[2]-.119
                fixed(t,h*.5+.119,h,w,.08)
            for k in range(14):
                t=.15+.71*k/13
                upper=pt(t,-.313)[2]
                fixed(t,(upper+.13)/2,upper-.13,.024,.034)
                for z in (.29,.76):
                    fixed(t,z,.037,.051,.048)
                x=pt(t)[0]
                shape=[(x+dx,GATE_Y,z) for dx,z in ((-.047,.209),(0,.166),(.047,.209),(0,.255),(-.047,.209))]
                _line(g,shape,.007,trim_metal)
            # Meander along the top band, and round quatrefoils in the open rail.
            key=[(0,.02),(0,.083),(.59,.083),(.59,.052),(.286,.052),
                 (.286,.02),(1,.02)]
            for k in range(19):
                _line(g,[pt(.084+(k+u)*.85/19,-.002-1.19*z,-.004) for u,z in key],.007,edge)
            def rosette(x,z,r):
                path=[]
                for t in range(25):
                    a=2*pi*t/24
                    rad=r*(.923+.077*cos(4*a))
                    path.append((x+rad*cos(a),GATE_Y,z+rad*sin(a)))
                _line(g,path,.009,trim_metal)
                for a in (0,pi/2,pi,3*pi/2):
                    g.rod((x+.027*cos(a),GATE_Y,z+.027*sin(a)),
                          (x+r*cos(a),GATE_Y,z+r*sin(a)),.009,iron,5)
                g.rod((x,GATE_Y-.017,z),(x,GATE_Y+.017,z),.032,iron,8)
            for k in range(8):
                x,_,z=pt(.117+k*.113,-.23)
                rosette(x,z,.081)
            for k in range(7):
                t=.068+k*.14
                x,_,z=pt(t,.014)
                scroll=[]
                for j in range(18):
                    a=1.58*pi*j/17
                    r=.082*(1-.69*j/17)
                    scroll.append((x+s*r*sin(a),GATE_Y,z+.080-r*cos(a)))
                _line(g,scroll,.008,trim_metal)
                g.rod(scroll[0],(x-.085*s,GATE_Y,z+.076),.008,iron,5)
            # Front-on photographs resolve curls at both edges of each leaf.
            for t in (.119,.899):
                top=pt(t,-.326)[2]
                count=max(1,int((top-.932)/.166))
                for j in range(count):
                    rosette(pt(t)[0],.944+(top-.944)*(j+.5)/count,(top-.944)/count*.485)
            o=g.finish(LEAVES[idx],ref,(center+s*half,GATE_Y,0.))
            _meta(o,'双扇镂空铁门。两条曲边夹回纹和圆花，按闭门姿态分件。铁花数量估计。')
            idx+=1


def _lodges():
    orig=d.objects[LODGE]
    door=d.objects['门扇与拉手.001']
    window=d.objects['铝合金窗组.001']
    mount=d.objects['J0·拉手安装件 | 001']
    _check(mount.parent==door and abs(_span(door)[0][0]+17.748)<.002,door.name)
    # The window faced the clear approach. The door faced the raised tree
    # island. The north door is visible by the eastern column of the west bay.
    east=d.objects['门扇与拉手.003']
    east_window=d.objects['铝合金窗组.004']
    column_clearance=.233
    shifts={}
    for ob,target in ((door,-10.558),(window,-11.911),
                      (east,_span(east)[1][0]+column_clearance),
                      (east_window,_span(east_window)[1][0]+column_clearance)):
        dx=target-_span(ob)[1][0]
        T=ob.matrix_world.copy()
        T.translation.x+=dx
        ob.matrix_world=T
        ob['HZ2_本轮位移米']=dx
        _meta(ob,'西门房北向入口对准树池旁的通道，东门房门窗避让方柱。保留原框与玻璃拉手。')
        shifts[ob.name]=round(dx,5)
    bpy.context.view_layer.update()
    q=Shape()
    # Resolve small gaps between the reveals and the frames without changing
    # original glazing, the north pulling direction or the handle anchors.
    for k in (door.name, window.name, '门扇与拉手.003','铝合金窗组.004'):
        lo,hi=_span(d.objects[k])
        q.box((lo[0]+hi[0])/2,(lo[1]+21.852)/2,(lo[2]+hi[2])/2,
              hi[0]-lo[0],lo[1]-21.849,hi[2]-lo[2],'窗框·暗部')
    # Shallow step down from each north doorway. The door centres face a
    # narrow pavement between the existing square column and the tree curb.
    for x in (-11.18,15.979):
        q.box(x,22.878,.119,1.563,.32,.103,'踏步·花岗岩')
        q.box(x,23.034,.151,1.562,.037,.033,'细石压条')
        q.box(x,22.715,.247,1.564,.051,.033,'细石压条')
    # The existing blue return sign lacked its front corner. Only the visible
    # section is continued. The far end is not established in the frontal view.
    q.box(15.565,15.773,4.131,2.717,.192,1.32,'灯箱·靛蓝')
    for z in (3.451,4.813):
        q.box(15.545,15.737,z,2.76,.207,.057,'压顶·银灰')
    for x in (14.85,16.403):
        q.box(x,16.271,3.593,.111,.839,.108,'阳极氧化铝')
    for x in (14.873,15.783,16.678):
        q.box(x,15.676,4.131,.009,.006,1.299,'接缝')
    q.box(-9.493,19.647,3.35,.33,6.268,.394,'泛水·粉白')
    for x in (-18.57,-9.479):
        q.box(x,19.645,3.606,.267,6.12,.021,'压顶·银灰')
    for x,y,z in ((-9.707,22.193,3.138),(-9.709,17.087,3.138),
                  (14.442,16.718,3.138),(14.442,22.233,3.138)):
        # Small soffit floodlights with two stirrups. No scene lights.
        q.box(x,y,z,.271,.138,.041,'深色烤漆')
        for s in (-1,1):
            q.box(x+s*.122,y,z-.076,.019,.024,.131,'深色烤漆')
        q.box(x,y,z-.135,.239,.178,.059,'深色烤漆')
        q.box(x,y,z-.168,.187,.135,.01,'灯罩')
    _meta(q.finish(GROUPS['lodges'][1],orig,(CX,19.,0.)),
          '两处门房内侧低阶、西门房白檐、东门房蓝色转角、檐下灯架。转角长度与灯具间距估计。')
    booth=_copy(LODGE,'门房白檐与方柱后为红砖实墙。保留门房主体、挑檐和柱网尺度。')
    slots=list(booth.data.materials)
    old=slots.index(d.materials['白灰泥'])
    brick=slots.index(d.materials['面砖·暖陶'])
    exposed=[f for f in booth.data.polygons if f.material_index==old]
    _check(len(exposed)==12,'门房墙面')
    for face in exposed:
        face.material_index=brick
    booth.data.update()
    return dict(door_and_window_shift_m=shifts, approach_width_m=1.563,
                original_window=window.name, anchor_child=mount.name)


def _stairs():
    """Keep the upper and lower edges and intermediate landing fixed."""
    ob=_copy(STEPS,'广场向门廊为下四级、平台、上四级。平台与门厅标高沿用合模，踏高按各段均分。')
    bpy.context.view_layer.update()
    T=ob.matrix_world.copy()
    inv=T.inverted()
    verts=ob.data.vertices
    world=[T@v.co for v in verts]
    _check(len(world)==1248,STEPS)
    # The source holds closed, independent step/edge groups plus the
    # two horizontal grout patterns. The landing and its planter stay put.
    bands=[592+96*i for i in range(5)]
    _check(all(abs(world[start].z-z)<.0003 for start,z in zip(
        bands,(.90252,1.08022,1.25792,1.43562,1.61333))),STEPS)
    landing=world[288].z
    upper=world[976].z
    rise=(upper-landing)/4.
    tread_edges=[]
    for n,start in enumerate((592,688,880,976)):
        z=landing+(n+1)*rise
        for j in range(96):
            pt=world[592+j].lerp(world[976+j],n/3.)
            pt.z=(z-rise+world[592+j].z-landing
                  if 8<=j<24 else z+world[592+j].z-world[592].z)
            verts[start+j].co=inv@pt
        tread_edges.append([T@verts[start+j].co for j in range(4)])
    ob.data.update()
    removed=trim(ob,lambda pt,i:784<=i<880)
    _check(removed==96,'上段只移除一整级和对应压边')
    seams=Shape()
    for run in ([world[j:j+4] for j in (0,96,192,288)],tread_edges):
        for near,far in zip(run,run[1:]):
            for i in range(3):
                a,b=near[i:i+2]
                c,e=far[i:i+2]
                u=(b-a).normalized()*.00265
                number=max(2,round((b-a).length/1.14))
                for j in range(1,number):
                    p=a.lerp(b,j/number)
                    r=c.lerp(e,j/number)
                    r.z=p.z
                    p=p.lerp(r,.015)
                    r=r.lerp(p,.077)
                    poly=[p-u,p+u,r+u,r-u]
                    if (poly[1]-poly[0]).cross(poly[2]-poly[0]).z<0:
                        poly.reverse()
                    seams.shell([v-Vector((0,0,.002)) for v in poly],
                                [v+Vector((0,0,.0013)) for v in poly],'石材分缝')
    _meta(seams.finish(GROUPS['stair'][1],ob,T.translation),
          '外侧踏面短向石缝，间距按相邻铺砖估计。')
    return dict(before=[4,5],after=[4,4],landing_z_m=round(landing,5),
                upper_z_m=round(upper,5),estimated_upper_rise_m=round(rise,5))


def _cascade():
    """Fine falling strands in the recess below the wet stone edge."""
    lip=d.objects[NOZZLE]
    points=[lip.matrix_world@v.co for v in lip.data.vertices[32:36]]
    _check(all(abs(v.z-.3264)<.001 for v in points),NOZZLE)
    # Existing thin film only wraps the coping. Extend discrete groups from
    # the lower slot to the trough. The pump state varies from view to view.
    rng=Random(143)
    q=Shape()
    number=0
    for p,r in zip(points,points[1:]+points[:1]):
        u=(r-p).normalized()
        v=Vector((u.y,-u.x,0))
        length=(r-p).length
        for j in range(14):
            center=(.25+rng.random()*.49) if j==0 else (
                     length-.29 if j==13 else j*length/13+rng.uniform(-.32,.32))
            for k in range(rng.randint(4,11)):
                pos=center+(k-4)*.027+rng.uniform(-.008,.008)
                start=p+u*pos-v*.009
                start.z=.309
                w=rng.uniform(.005,.012)
                # Slight bulge and taper. Keep a continuous vertical section.
                rings=[]
                for z,offset,width in ((.309,0.,w),(.292,.002,w*1.12),
                                       (.232,.009,w*.89),(.115,.013,w*.69)):
                    arc=start+v*offset
                    arc.z=z
                    rings.extend([arc+u*(cos(t*pi/3.)*width)+v*(sin(t*pi/3.)*.004)
                                  for t in range(6)])
                fs=[(k+i,k+(i+1)%6,k+6+(i+1)%6,k+6+i) for k in (0,6,12) for i in range(6)]
                q.solid(rings,fs+[(5,4,3,2,1,0),tuple(range(18,24))],
                        '涌泉·水膜',range(18))
                number+=1
    _meta(q.finish(GROUPS['cascade'][0],lip,(2.426,47.063,.116)),
          '保留原有石口与池角卵石。泵开启时缝下可见不连续的竖向细流，疏密为示意，可单独隐藏。')
    return dict(strands=number,slot_z_m=.309,trough_z_m=.115)


def _memorial():
    """Keep the known relief. Recover the base and two kinds of growth."""
    ref=d.objects['J2·滴水壁·校史纪念碑与压顶']
    wall=d.objects[WALL]
    p=ref.matrix_world.translation.copy()
    _check(abs(p.x-2.56439)<.001 and abs(p.y-70.48483)<.001,WALL)
    water=max((wall.matrix_world@wall.data.vertices[i].co).z for f in wall.data.polygons
              if wall.data.materials[f.material_index].name=='池水·浅纹' for i in f.vertices)
    _check(abs(water-.25059)<.001,'碑前浅池')
    radius=22.2227

    def curved(x,depth,z):
        return Vector((p.x+(radius-depth)*sin(x/radius),
                       p.y+(radius-depth)*cos(x/radius)-radius,z))

    q=Shape()
    foot=material(M+'墨色压脚',(.049,.053,.056),.42)
    joint=material(M+'拼缝',(.209,.179,.142),.72)
    for i in range(18):
        x=i-9
        pts=[]
        for j in range(9):
            u=x+.004+.992*j/8
            pts.extend([curved(u,dy,z) for dy,z in
                        ((.203,.219),(-.016,.219),(-.016,.307),(.203,.307))])
        faces=[(i+j,i+(j+1)%4,i+4+(j+1)%4,i+4+j) for i in range(0,len(pts)-4,4)
               for j in range(4)]
        q.solid(pts,[(3,2,1,0),*faces,tuple(range(len(pts)-4,len(pts)))],foot)
    # No invented inscription. Follow the vertical joints of the backing
    # stone only. The original title and continuous bronze relief remain.
    for x in (-2.51,-1.73,-.94,-.13,.684,1.49,2.30,3.1):
        lo=curved(x,.122,.545)
        hi=curved(x,.122,2.406)
        q.rod(lo,hi,.0044,joint,7)
    _meta(q.finish(GROUPS['memorial'][0],ref,p),
          '碑身下沿有沿弧连续的深色压脚，碑面为竖向石板拼接。正文无法逐字核对，仍留空。')

    # The group is detachable. The mix of tall and floating leaves varies by
    # season, so foliage is never used to infer a different built footprint.
    rng=Random(76)
    clay=material(M+'陶盆',(.281,.102,.056),.85)
    stalk=material(M+'红褐茎',(.198,.046,.027),.64)
    vein=material(M+'叶脉',(.197,.281,.049),.65)
    greens=[material(M+'叶绿'+str(i),rgb,.66) for i,rgb in enumerate(
            ((.132,.232,.018),(.087,.178,.022),(.162,.296,.043),(.071,.132,.027)))]
    soil=material('种植土')
    up=Vector((0,0,1))

    def pot(sh,center,r):
        x,y,z=center
        def ring(h,rho):
            return [Vector((x+r*rho*cos(a*pi/12),y+r*rho*sin(a*pi/12),z+h)) for a in range(24)]
        pts=[]
        rings=[(-.172,.644),(-.009,.965),(-.006,1.),(.011,1.),(.011,.922),
               (-.009,.90),(-.151,.575)]
        for h,rho in rings:
            pts.extend(ring(h,rho))
        faces=[(i+j,i+(j+1)%24,i+24+(j+1)%24,i+24+j)
               for i in range(0,len(pts)-24,24) for j in range(24)]
        sh.solid(pts,faces+[tuple(reversed(range(24))),tuple(range(len(pts)-24,len(pts)))],
                 clay,list(range(48))+list(range(96,144)))
        sh.rod((x,y,z-.15),(x,y,z-.018),r*.57,soil,18,r*.9)
        sh.box(x,y,.066,r*1.48,r*1.48,.052,'滴水壁·湿石')

    tall=Shape()
    for sign in (-1,1):
        origin=curved(sign*4.964,.946,water-.011)
        pot(tall,origin,.242)
        for k in range(12):
            a=k*2.4+rng.uniform(-.19,.19)
            u=Vector((cos(a),sin(a),0))
            root=origin+u*rng.uniform(.03,.116)-up*.039
            height=rng.uniform(.72,1.289)
            tip=root+up*height+u*rng.uniform(.031,.246)
            tall.rod(root,tip,.018,stalk,7,.009)
            for side in (-1,1):
                angle=a+side*.83
                growth=Vector((cos(angle),sin(angle),0))
                tangent=Vector((-sin(angle),cos(angle),0))
                base=tip if side>0 else root.lerp(tip,.71)
                width=rng.uniform(.069,.128)
                length=rng.uniform(.32,.481)
                lift=rng.uniform(.13,.396)
                pts=[]
                for i in range(8):
                    t=i/7.
                    middle=base+t*length*growth+up*(lift*t+.07*sin(t*pi))
                    span=width*(.041+.959*sin(t*pi)**.73)
                    pts.extend([middle+span*tangent, middle+.013*up, middle-span*tangent,
                                middle-.004*up])
                fs=[(j+k,j+(k+1)%4,j+4+(k+1)%4,j+4+k) for j in range(0,28,4) for k in range(4)]
                tall.solid(pts,[(3,2,1,0),*fs,(28,29,30,31)],rng.choice(greens),range(1,29))
                _line(tall,pts[1::4],.002,vein)
    _meta(tall.finish(GROUPS['memorial'][1],ref,p),
          '中央碑两侧观察到挺水阔叶和红褐色长茎。株高与疏密随季节变化。')

    pads=Shape()
    centers=[]
    for i,x in enumerate((-6.54,-4.09,-1.51,.99,3.41,5.97)):
        base=Vector((p.x+x,66.85+rng.uniform(-.127,.127),water-.013))
        pot(pads,base,.214)
        centers.append([round(v,3) for v in base])
        for j in range(15):
            a=2.39996*j+rng.uniform(-.081,.081)
            b=Vector((cos(a),sin(a),0))
            reach=.101+.026*j
            pt=base+b*reach
            pt.z=water+rng.uniform(.003,.011)
            pads.rod(base-up*.035,pt,.0031,stalk,5)
            rad=rng.uniform(.051,.086)
            # An open radial notch, using one concave perimeter per face.
            outline=[pt]
            for k in range(20):
                angle=a-pi+.245+(2*pi-.49)*k/19.
                outline.append(pt+Vector((cos(angle),sin(angle)*.93,0))*rad)
            pads.shell([v-up*.0031 for v in outline],outline,rng.choice(greens))
    _meta(pads.finish(GROUPS['memorial'][2],ref,p),
          '浅池中部可见分盆睡莲和缺口圆叶。各盆为示意排布，未采用水中倒影。')
    return dict(water_m=round(water,5),foot_top_m=.307,clumps=2,pots=centers,
                seasonal=True,body_text=False)


def verify():
    """Reopen checks independent of construction order, and on both live views."""
    import bmesh
    for scene_id in ('01','31'):
        s=scene(scene_id)
        for key in REVISED:
            _check(key not in s.objects,key)
            _check(key in d.collections[ARCHIVE].objects,key)
        for item in [n for group in GROUPS.values() for n in group]:
            _check(item in s.objects and not s.objects[item].hide_viewport,item)
    for name in REVISED:
        a=d.objects[name]
        b=d.objects[REVISED[name]]
        _check(a.data!=b.data and a.parent==b.parent,name)
    for name in (STONE,JOINTS):
        a=d.objects[name]
        b=d.objects[REVISED[name]]
        _check(len(a.data.vertices)==len(b.data.vertices) and
               len(a.data.polygons)==len(b.data.polygons),name)
        lo,hi=_span(b)
        if name==STONE:
            _check(abs(hi[0]-lo[0]-2*HALF)<.001, name)
            _check(abs(hi[2]-2.475)<.001,name)
            front=min((b.matrix_world@v.co).y for v in b.data.vertices
                      if (b.matrix_world@v.co).z>2.47)
            _check(abs((front-lo[1])/2.475-RAKE)<.001, name)
    for name in LEAVES:
        lo,hi=_span(d.objects[name])
        _check(hi[2]>3.052 and hi[2]<3.18 and 2.45<hi[0]-lo[0]<2.612, name)
    coverage=[]
    for left,right in ((LEAVES[0],LEAVES[1]),(LEAVES[2],LEAVES[3])):
        lo,hi=_span(d.objects[left])
        lo2,hi2=_span(d.objects[right])
        _check(0.<lo2[0]-hi[0]<.045,'铁门合缝')
        coverage.append(round(lo2[0]-hi[0],5))
    main=d.objects[REVISED[STEPS]]
    v=[main.matrix_world@k.co for k in main.data.vertices]
    heights=sorted({round(pt.z,4) for pt in v if pt.x<-57 and pt.z>.16})
    _check(len(v)==1152 and len(heights)>10,'石阶与平台')
    # Each tread has a broad horizontal stone surface, independent of
    # the bevel strip, seams and the overlapping underside of each slab.
    levels=sorted({round((main.matrix_world@f.center).z,4) for f in main.data.polygons
                   if f.material_index==0 and f.normal.z>.999 and f.area>1})
    _check(len(levels)==8 and abs(levels[3]-.7248)<.001 and abs(levels[7]-1.6133)<.001,
           ('踏面标高',levels))
    _check(abs(_span(d.objects[GROUPS['cascade'][0]])[0][2]-.115)<.001,'池边落水')
    _check(abs(_span(d.objects[GROUPS['memorial'][2]])[1][2]-.258)<.011,'浮水叶高')
    door=d.objects['门扇与拉手.001']
    win=d.objects['铝合金窗组.001']
    _check(_span(door)[0][0]>_span(win)[1][0], '门窗次序')
    _check(d.objects['J0·拉手安装件 | 001'].parent==door,'拉手随门')
    _check(_span(door)[0][0]>-11.9 and _span(door)[1][0]<-10.55,'西门房踏步')
    # Check a clear pedestrian prism in front of each door. Use only the
    # nearby planted areas and structural surfaces, excluding the display base.
    from mathutils.bvhtree import BVHTree
    wall=d.objects[WALL]
    plants=d.objects[GROUPS['memorial'][1]]
    stone=BVHTree.FromPolygons([wall.matrix_world@v.co for v in wall.data.vertices],
                               [tuple(f.vertices) for f in wall.data.polygons
                                if wall.data.materials[f.material_index].name=='滴水壁·湿石'])
    canopy=BVHTree.FromPolygons([plants.matrix_world@v.co for v in plants.data.vertices],
                                [tuple(f.vertices) for f in plants.data.polygons])
    _check(not stone.overlap(canopy),'叶片穿入石壁')
    for x in (-11.18,15.979):
        q=Shape()
        q.box(x,23.14,1.296,1.146,2.045,2.02,'灯罩')
        path=BVHTree.FromPolygons(q.verts,q.faces)
        for ob in [*d.collections['南门 · 树池与花篱'].objects,d.objects[REVISED[LODGE]],
                   d.objects[GROUPS['lodges'][1]],door,d.objects['门扇与拉手.003']]:
            if ob.type!='MESH':
                continue
            pts=[ob.matrix_world@Vector(v) for v in ob.bound_box]
            lo,hi=[tuple(fn(t) for t in zip(*pts)) for fn in (min,max)]
            if (lo[0]>x+.574 or hi[0]<x-.574 or lo[1]>24.163 or hi[1]<22.117 or
                    lo[2]>2.307 or hi[2]<.285):
                continue
            mesh=BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],
                                      [tuple(f.vertices) for f in ob.data.polygons])
            _check(not path.overlap(mesh),'门前通道 '+ob.name)
    # The stair and inscription preserve the existing surveyed geometry.
    # The added pieces are closed solids. Do not require the older,
    # independent bevel and seam surfaces to close.
    generated=[]
    for name in (GROUPS['sign'][3:]+GROUPS['leaves']+[GROUPS['lodges'][1],
                 GROUPS['stair'][1]]+GROUPS['memorial']+GROUPS['cascade']):
        obj=d.objects[name]
        geo=bmesh.new()
        try:
            geo.from_mesh(obj.data)
            _check(all(e.is_manifold and e.is_contiguous for e in geo.edges),
                   '未闭合或反面 '+name)
            _check(all(isfinite(k) for v in geo.verts for k in v.co),'坐标 '+name)
            _check(all(f.calc_area()>1e-11 for f in geo.faces),'退化面 '+name)
            generated.append(name)
        finally:
            geo.free()
    for key in (ROCK,TOWER):
        _check(key in scene('01').objects and key in scene('31').objects,key)
    return dict(stair_levels_m=levels,gate_seams_m=coverage,approach_prism_m=[1.146,2.045,2.02],
                closed_additions=len(generated),lettering_topology_preserved=True)


def apply():
    _check(bpy.context.window.scene==scene('01'),'先激活场景 01')
    survey=dict(sign=_sign(),lodges=_lodges(),stairs=_stairs(),
                memorial=_memorial(),cascade=_cascade())
    bpy.context.view_layer.update()
    results=verify()
    return dict(groups=GROUPS,objects=[n for items in GROUPS.values() for n in items],
                replacements=REVISED,measurements=survey,checks=results,
                retained=[ROCK,TOWER,'J2·滴水壁·塔树桥楼浅浮雕'])
