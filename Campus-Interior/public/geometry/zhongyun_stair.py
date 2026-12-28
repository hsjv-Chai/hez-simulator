# SPDX-License-Identifier: GPL-3.0-or-later
"""Zhongyun east stair, ground south gallery to the gallery above it.

X east, Y north, Z up, metres. Looking east, start on the right (south).
The starting side and twelve rises per half flight follow the site report.
The switchback, wall returns, going, finishes and steelwork are provisional.
No export, light, physics proxy, or change to the archived classrooms.
"""
from mathutils import Vector, Matrix
from kit import Shape, activate, scene, d, park, trim, material, bpy
from east_bays import group, span, check, METAL, STONE, JOINT, DARK
from east_bays import KEY as BAY_KEY

KEY='J5·仲云东梯·'
FIRST='24 首层 · 东西收口'
SECOND='24 两端折入 · 楼梯口前墙与明窗'
CORE=BAY_KEY+'仲云合·原砖体与天沟'
STUB=BAY_KEY+'室内版·梯窗背衬范围'
BLOCK='合 · 教学楼主体与内凹走廊'
BACK=BAY_KEY+'仲云窗1·带下平台与石窗台'
BAY=KEY+'首道窗台和半层坪'
TREADS=('右跑·首层向东','左跑·折返向西')
SHARED=('首层廊口','二层廊口','洞口边墙与梁','两层门厅与墙裙',
        *TREADS,'窗前转台','梯井栏杆','二层临空收边')
# Top faces of the existing gallery tiles. Do not take the plinth heights
# or the sill of the bay as levels for a walking surface.
F0=1.103688
F2=4.551704
N=12
RISE=(F2-F0)/(2*N)
MID=F0+N*RISE
OLD=2.934
WALL=26.519
YS=81.633
YN=85.263
C=83.448
GAP=.202
LANES=((YS,C-GAP/2),(C+GAP/2,YN))
CENTER=tuple((a+b)*.5 for a,b in LANES)
# The twelfth rise in each run terminates at the destination landing.
PITCH=.315
TURN=33.064
START=TURN-(N-1)*PITCH
EAST=33.265
FAR=34.95
ORIGIN=(WALL,C,F0)
LINTEL=6.156
SOFFIT=8.10
LOW=KEY+'磨石面'
TILE=KEY+'白瓷'
CAP=KEY+'灰黑边'
STONEWALL='室内 · 白灰'
UNDER='室内 · 浅花岗石'

def palette():
    material(LOW,(.456,.388,.272),.48,.02)
    material(TILE,(.694,.707,.669),.32,.02)
    material(CAP,(.062,.065,.062),.25,.10)

def installed(o):
    return {s.name[:2] for s in o.users_scene}

def move_original(o,ids,mark):
    keep=installed(o)
    check(ids<=keep,('Stair selection',o.name,keep))
    o['HZ2_东梯原场景']=' '.join(sorted(keep))
    park(o,'J5旧 · 仲云东梯打通前对照')
    if keep-ids:
        other=group('J5旧 · 东梯对照 '+mark,keep-ids)
        other.objects.link(o)

def carve(o,name,col,ids,indices):
    """Delete only entire disjoint pieces on a live copy, keep every old scene."""
    check(len(indices)>0 and len(indices)%8==0,('Expected isolated solids',name))
    ob=o.copy()
    ob.name=KEY+name
    col.objects.link(ob)
    ob.matrix_world=o.matrix_world.copy()
    removed=trim(ob,lambda v,i:i in indices)
    check(removed==len(indices),'Incomplete trim '+name)
    ob.data.name=ob.name
    ob['HZ2_基准']=o.name
    ob['依据']='只移除现用分区里遮断首层至二层通路的原体块。'
    move_original(o,ids,name)
    return ob

def brick_block(o,query):
    pts=[o.matrix_world@v.co for v in o.data.vertices]
    chosen={i for i,p in enumerate(pts) if all(min(abs(p[k]-a),abs(p[k]-b))<.002
                                            for k,(a,b)in enumerate(zip(query[:3],query[3:])))}
    # Other disjoint pieces may touch the same corner. Only select a closed
    # solid with all of the requested vertices and no edge to another one.
    faces=[p for p in o.data.polygons if set(p.vertices)<=chosen]
    inds={i for p in faces for i in p.vertices}
    check(len(inds)==8 and len(faces)==6,('Review stair volume',o.name,len(inds),len(faces)))
    low=[min(pts[i][k] for i in inds)for k in range(3)]
    high=[max(pts[i][k] for i in inds)for k in range(3)]
    return inds,low,high,o.data.materials[faces[0].material_index]

def add(g,name,c,parent,note,base=ORIGIN):
    ob=g.finish(KEY+name,parent,base)
    for col in list(ob.users_collection):col.objects.unlink(ob)
    c.objects.link(ob)
    ob.parent=parent
    ob.matrix_parent_inverse=parent.matrix_world.inverted_safe()
    ob.matrix_basis=Matrix.Translation(base)
    ob['依据']=note
    ob['HZ2_基准']='仲云楼南廊首层和二层既有完成面'
    return ob

def envelope(full,ids,c,parent):
    key=CORE if full else STUB
    tower=d.objects[key]
    q=(26.451,80.388,.968,33.265,86.507,20.815) if full else (26.45,80.388,.965,33.265,86.507,20.816)
    ids0,(a,b,h),(x,y,z),mat=brick_block(tower,q)
    carve(tower,'原墙檐口' if full else '室内版原墙檐口',c,ids,ids0)
    g=Shape()
    # Keep the north and south outer skins and everything above this study.
    span(g,a,b,h,x,81.492,z,mat)
    span(g,a,85.404,h,x,y,z,mat)
    span(g,a,81.492,SOFFIT,x,85.404,z,mat)
    span(g,a,81.492,h,x,85.404,F0-.038,mat)
    span(g,33.002,81.492,F0-.038,x,85.404,2.422,mat)
    span(g,33.002,81.492,LINTEL,x,85.404,SOFFIT,mat)
    add(g,'两侧壳墙' if full else '室内版两侧壳墙',c,parent,'保持南北墙外边、原窗带和二层以上体量。')
    if full:
        # A second, overlapping extrusion belongs to the building behind it.
        # It exists only in the registered campus, not in either room scene.
        loc=group('31 · 仲云东梯后墙衔接',{'31'})
        ob=d.objects[BLOCK]
        take,(x0,y0,z0),(x1,y1,z1),mat=brick_block(ob,(26.517,83.014,.464,32.678,91.652,18.47))
        carve(ob,'北翼原件避让',loc,{'31'},take)
        g=Shape()
        span(g,x0,85.404,z0,x1,y1,z1,mat)
        span(g,x0,y0,z0,x1,85.404,.956,mat)
        span(g,x0,y0,SOFFIT,x1,85.404,z1,mat)
        add(g,'北翼局部补齐',loc,parent,'原楼体背面仅切去重合空间，不改变北立面。')

def open_gallery(c,ids):
    for name,tag,num in ((FIRST,'首层西端保留',8),(SECOND,'二层西端保留',32)):
        old=d.objects[name]
        M=old.matrix_world
        drop={v.index for v in old.data.vertices if (M@v.co).x>26.2}
        check(len(drop)==num and all(80.9<(M@old.data.vertices[i].co).y<83.1 for i in drop),
              'Review east gallery termination')
        carve(old,tag,c,ids,drop)

def sill(c,ids):
    src=d.objects[BACK]
    check(len(src.data.vertices)==728,'Review first corner window')
    # 0..223 are the stone bed, tiles, fascia and window cheeks. The rest
    # closed off the back in the exterior study. Stay below the glazed rail.
    ob=carve(src,'首道窗台和半层坪',c,ids,set(range(224,728)))
    M=ob.matrix_world.copy()
    inv=M.inverted_safe()
    for v in ob.data.vertices:
        p=M@v.co
        if 2.902<p.z<2.94:
            p.z+=MID-OLD
            v.co=inv@p
    ob.data.update()
    ob['依据']='原外窗、外沿和栏杆不动。调低内坪以等分两层净高，撤去窗后临时挡板。'


def lobbies(c,parent):
    for i,(z,name)in enumerate(((F0,SHARED[0]),(F2,SHARED[1]))):
        g=Shape()
        # The edge of the old slab is at 26.521. Continue the tile from
        # 26.519, avoiding an air gap at the joint in both room editions.
        h=.318 if i else .12
        span(g,WALL,81.492,z-h,START,85.404,z-.026,UNDER)
        span(g,WALL,81.492,z-.026,START,85.404,z,LOW)
        span(g,WALL-.004,81.505,z-.011,WALL+.064,82.843,z+.001,JOINT)
        for y in (81.713,85.15):
            span(g,WALL+.064,y,z-.002,START,y+.083,z+.001,CAP)
        for j in (1,2,3):
            x=WALL+(START-WALL)*j/4
            g.box(x,C,z,.004,3.42,.0015,JOINT)
        for y in (82.619,83.472,84.328):
            g.box((WALL+START)/2,y,z,START-WALL,.004,.0015,JOINT)
        if not i:
            span(g,START,81.492,z-h,33.004,85.404,z,UNDER)
        else:
            span(g,START-.20,81.495,z-.437,START,85.402,z-.29,'室内 · 平顶')
        add(g,name,c,parent,'按现有廊面向东接入梯厅，转角和石材分缝暂估。',(WALL,C,z))
    g=Shape()
    span(g,26.435,82.813,F0,26.684,85.414,SOFFIT,STONEWALL)
    for z in (F0,F2):
        # Clear throat past the corner pilaster. Keep the last classroom leaf.
        span(g,26.43,81.483,z,26.675,81.59,z+2.59,STONEWALL)
        span(g,26.43,81.485,z+2.59,26.705,82.857,z+2.963,STONEWALL)
        span(g,26.43,81.485,z+2.960,26.688,82.845,z+(3.101 if z==F0 else 3.573),STONEWALL)
        span(g,26.651,82.798,z,26.694,85.313,z+.147,DARK)
        span(g,26.674,82.811,z+.148,26.69,85.314,z+1.256,TILE)
        span(g,26.671,82.807,z+1.25,26.699,85.317,z+1.279,CAP)
    span(g,WALL,81.489,SOFFIT-.095,33.013,85.407,SOFFIT,'室内 · 平顶')
    # Lintel over the corner glazing, clear of the twelfth rise.
    span(g,33.00,81.496,LINTEL,33.278,85.386,LINTEL+.176,STONEWALL)
    span(g,33.22,81.496,LINTEL,35.14,85.404,LINTEL+.065,'室内 · 平顶')
    add(g,SHARED[2],c,parent,'廊端沿用原末门和砖柱，洞口净宽按二者间距拟合。')
    g=Shape()
    for direction in (-1,1):
        # Finish the walls down to the stair pitch lines. A narrow cap
        # follows the slope visible at the edge of the corner photograph.
        south=direction<0
        wall=YS if south else YN
        y=wall+direction*.042
        g.box((WALL+EAST)/2,y,(F0+SOFFIT)/2,EAST-WALL,.22,SOFFIT-F0,STONEWALL)
        near=wall-direction*.072
        start_z=F0 if south else F2
        for z in (F0,F2):
            g.box((WALL+START)/2,near,z+.076,START-WALL,.021,.152,DARK)
            g.box((WALL+START)/2,near,z+.705,START-WALL,.015,1.106,TILE)
            g.box((WALL+START)/2,near,z+1.266,START-WALL,.024,.027,CAP)
        def band(a,b,u,v,mat):
            cross=((START,u+a),(TURN,v+a),(TURN,v+b),(START,u+b))
            g.shell([(x,near+.012,z)for x,z in cross],
                    [(x,near-.012,z)for x,z in cross],mat)
        band(-.15,.149,start_z,MID,DARK)
        band(.149,1.252,start_z,MID,TILE)
        band(1.252,1.280,start_z,MID,CAP)
        for dz,h,mat in ((.074,.148,DARK),(.7,1.104,TILE),(1.266,.028,CAP)):
            g.box((TURN+33.338)/2,near,MID+dz,33.338-TURN,.023,h,mat)
    add(g,SHARED[3],c,parent,'平台照片可见白色墙裙、深色压顶和踢脚。转折长度与色调可改。')

def flight(c,parent,run):
    g=Shape()
    a,b=LANES[run]
    sign=-1 if run else 1
    start=TURN if run else START
    bottom=MID if run else F0
    def x(j):return start+sign*PITCH*j
    pts=[(x(0),bottom-.178),(x(N-1),bottom+(N-1)*RISE-.178)]
    for j in range(N-2,-1,-1):
        z=bottom+(j+1)*RISE
        pts.extend(((x(j+1),z-.028),(x(j),z-.028)))
        x0,x1=sorted((x(j),x(j+1)))
        span(g,x0,a,z-.029,x1,b,z,LOW)
        for y in (a,b-.085):
            span(g,x0,y,z-.003,x1,y+.085,z+.0007,CAP)
        u=x(j)+sign*.042
        span(g,u-.007,a+.085,z-.003,u+.007,b-.085,z+.0008,JOINT)
    if sign<0:pts.reverse()
    g.shell([(x0,b,z)for x0,z in pts],[(x0,a,z)for x0,z in pts],UNDER)
    # The destination slab is the twelfth surface, not a thirteenth step.
    z=bottom+N*RISE
    u=x(N-1)
    u0,u1=sorted((u,u+sign*.074))
    span(g,u0,a,z-RISE-.23,u1,b,z-.001,UNDER)
    span(g,u0,a,z-.002,u1,b,z+.0005,LOW)
    for y in (a,b-.085):span(g,u0,y,z-.002,u1,y+.085,z+.0007,CAP)
    add(g,TREADS[run],c,parent,'面朝东右侧上。每跑十二个高差，十一个中间踏面，末级与平台齐平。',(start,(a+b)/2,bottom))

def landing(c,parent):
    g=Shape()
    span(g,TURN,81.445,MID-.405,33.25,85.45,MID-.03,STONE)
    span(g,TURN,81.445,MID-.03,33.25,85.45,MID,LOW)
    span(g,33.238,81.621,MID-.005,33.269,85.275,MID+.0005,JOINT)
    # Close the horizontal joint at the window sill, not the room behind it.
    span(g,33.225,81.652,MID-.283,33.263,85.244,MID-.029,STONE)
    add(g,SHARED[6],c,parent,'既有窗台外轮廓不动。半层标高取两层均值。',(TURN,C,MID))

def guard(c,parent):
    g=Shape()
    # Light, editable handrails. The switchback is outside the walking strip.
    y0,y1=C-GAP/2+.043,C+GAP/2-.043
    height=.94
    for run,(sy,u,z) in enumerate(((y0,START,F0),(y1,TURN,MID))):
        sign=-1 if run else 1
        def trajectory(i):
            return u+sign*i*PITCH,sy,z+(i+1)*RISE
        def pitch(j,h):
            x,y,v=trajectory(j)
            return x,y,v+h
        first=.10
        last=N-1
        g.rod(pitch(first,height),pitch(last,height),.031,METAL,12)
        g.rod(pitch(first,.185),pitch(last,.185),.017,METAL,10)
        for j in range(2*(N-1)+1):
            k=max(first,j*.5)
            x,y,top=pitch(k,height)
            base=z+min(N,1+int(k))*RISE
            big=(j%4==0 or j==2*(N-1))
            g.rod((x,y,base-.012),(x,y,top),.020 if big else .011,METAL,10)
            side=C-GAP/2 if not run else C+GAP/2
            g.box(x,(y+side)/2,base-.012,.074 if big else .035,abs(y-side)+.058,.046,METAL)
    for h,r in ((height,.031),(.185,.017)):
        # Last point of the eastbound run to first post on the westbound run.
        g.rod((TURN,y0,MID+h),(TURN+.075,y0,MID+h),r,METAL,12)
        g.rod((TURN+.075,y0,MID+h),(TURN+.075,y1,MID+RISE*1.1+h),r,METAL,12)
        g.rod((TURN+.075,y1,MID+RISE*1.1+h),(TURN-.10*PITCH,y1,MID+RISE*1.1+h),r,METAL,12)
    add(g,SHARED[7],c,parent,'窗前转身区域保留净空。梯井侧扶手式样、材料和间距为简化占位。')
    # No invented flight to floor 3. Provide a reversible guard at the
    # unbuilt continuation, entirely above the underside of the 2F gallery.
    g=Shape()
    for i in range(13):
        y=81.603+(y1-81.603)*i/12
        g.rod((START-.054,y,F2-.016),(START-.054,y,F2+1.053),.019 if i%4==0 else .012,METAL,10)
    for dz,r in ((.136,.018),(1.045,.033)):
        g.rod((START-.054,81.56,F2+dz),(START-.054,y1,F2+dz),r,METAL,12)
    g.rod((START-.054,y1,F2+1.045),(START,y1,F2+height),.031,METAL,12)
    add(g,SHARED[8],c,parent,'二层以上未接。临时收口独立可移，非已证实的固定栏杆。')

VIEWS=(('向东看右跑',(27.254,82.25,F0+1.62),(32.92,82.63,MID+.74)),
       ('窗前看两跑',(34.592,83.535,MID+1.33),(29.5,83.51,MID+.43)),
       ('二层返廊',(28.784,84.618,F2+1.58),(25.32,81.59,F2+1.22)),
       ('梯窗短边',(33.746,84.607,MID+1.565),(34.243,81.52,MID+.78)))
def shots(full):
    result=[]
    for n in ('24','31')if full else ('24',):
        s=activate(n)
        for i,(name,pos,target) in enumerate(VIEWS):
            frame=(211 if n=='31'else 91)+i*10
            label=KEY+n+'·'+name
            check(not any(m.frame==frame for m in s.timeline_markers),'Frame occupied')
            ob=d.objects.new(label,d.cameras.new(label))
            ob.data.lens=19 if i in (1,2)else 21
            ob.data.clip_start=.024
            ob.data.clip_end=300
            s.collection.objects.link(ob)
            ob.location=pos
            ob.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
            s.timeline_markers.new(name,frame=frame).camera=ob
            s.frame_end=max(frame,s.frame_end)
            result.append((n,frame,label))
    return result

def apply(full):
    s=activate('24')
    palette()
    ids={'24','25','31'}if full else {'24','25'}
    c=group('24 · 13  仲云东梯一至二层',ids)
    parent=s.objects[SECOND].parent
    check(parent is not None,'Missing gallery reference')
    envelope(full,ids,c,parent)
    open_gallery(c,ids)
    sill(c,ids)
    lobbies(c,parent)
    for j in range(2):flight(c,parent,j)
    landing(c,parent)
    guard(c,parent)
    markers=shots(full)
    bpy.context.view_layer.update()
    return dict(objects=sorted(o.name for o in c.objects),markers=markers,checks=verify(full))

def body_tree(s):
    """Triangulate visible, evaluated surfaces near the actual passage."""
    import numpy as np
    from mathutils.bvhtree import BVHTree
    dg=bpy.context.evaluated_depsgraph_get()
    lo=np.array((24.,80.92,.82))
    hi=np.array((35.6,85.96,8.7))
    points=[]
    triangles=[]
    owners=[]
    n=0
    def array(seq,prop,dtype):
        buf=np.empty(len(seq)*3,dtype=dtype)
        seq.foreach_get(prop,buf)
        return buf.reshape(-1,3)
    for obj in s.objects:
        if obj.type!='MESH' or not obj.visible_get():continue
        o=obj.evaluated_get(dg)
        M=np.array(o.matrix_world)
        def world(ps):return ps@M[:3,:3].T+M[:3,3]
        bounds=world(np.array(o.bound_box))
        if (bounds.max(0)<lo).any() or (bounds.min(0)>hi).any():continue
        m=o.data
        v=world(array(m.vertices,'co','f'))
        ts=array(m.loop_triangles,'vertices','i')
        mask=np.ones(len(ts),bool)
        for i in range(3):
            q=v[ts,i]
            mask&=(q.min(1)<=hi[i]) & (q.max(1)>=lo[i])
        if not mask.any():continue
        keys,inv=np.unique(ts[mask],return_inverse=True)
        points.append(v[keys])
        triangles.append(inv.reshape(-1,3)+n)
        owners.extend([obj.name]*int(mask.sum()))
        n+=len(keys)
    tree=BVHTree.FromPolygons(np.vstack(points).tolist(),np.vstack(triangles).tolist(),all_triangles=True)
    def ray(loc,vec,dist):
        p,_,idx,travel=tree.ray_cast(Vector(loc),Vector(vec),dist)
        return (p,owners[idx],travel) if idx is not None else (None,None,None)
    return ray

def track(offset):
    """Ordered tread centres and riser edges, with elevations from the gallery datum."""
    south,north=[y+offset for y in CENTER]
    arc=34.04+offset
    x0,y0=27.809+offset,82.178+offset
    pts=[(24.38,y0,F0),(26.813,y0,F0),(x0,south,F0),(START-.045,south,F0)]
    for i in range(N):
        x=START+PITCH*i
        pts.extend(((x+.017,south,F0+(i+1)*RISE),(x+PITCH-.017,south,F0+(i+1)*RISE)))
    pts.extend(((arc,south,MID),(arc,north,MID),(TURN+.016,north,MID)))
    for i in range(N):
        x=TURN-PITCH*i
        pts.extend(((x-.017,north,MID+(i+1)*RISE),(x-PITCH+.017,north,MID+(i+1)*RISE)))
    pts.extend(((x0,north,F2),(x0,y0,F2),(26.813,y0,F2),(24.38,y0,F2)))
    return pts

def passage(s):
    """Check floors, headspace and horizontal sweeps along both galleries and the turn."""
    from math import ceil
    ray=body_tree(s)
    total=0
    rays=0
    clear=100.
    for j in range(-6,7):
        chain=track(.045*j)
        actual=[]
        for a,b in zip(chain,chain[1:]):
            w=Vector(b)-Vector(a)
            rise=b[2]-a[2]
            check(abs(rise)<.0001 or abs(rise-RISE)<.0001,'Stair interpolation')
            count=1 if rise>.04 else max(1,ceil(w.xy.length/.045))
            for i in range(count):
                p=Vector(a)+w*(i/count)
                foot,label,dist=ray((p.x,p.y,p.z+.056),(0.,0.,-1.),.076)
                check(foot and abs(foot.z-p.z)<.015,('Missing tread',s.name,p,label,dist))
                head,tag,h=ray(foot+Vector((0.,0.,.019)),(0.,0.,1.),4.5)
                if h is not None:
                    clear=min(clear,h+.019)
                    check(h+.019>2.10,('Overhead',s.name,tag,p,h))
                actual.append(foot.z)
                total+=1
            # Sweep the higher of the two adjacent walking surfaces across
            # each rise. Test low obstructions as well as chest/eye level.
            for h in (.030,.115,.32,.63,.93,1.16,1.43,1.68,1.83,2.02,2.10):
                q=Vector((a[0],a[1],max(a[2],b[2])+h))
                v=Vector((w.x,w.y,0))
                hit,tag,dist=ray(q,v.normalized(),v.length)
                check(hit is None,('Horizontal clearance',s.name,tag,q,hit))
                rays+=1
        jumps=[b-a for a,b in zip(actual,actual[1:]) if abs(b-a)>.045]
        check(len(jumps)==2*N and all(abs(t-RISE)<.004 for t in jumps),'Rise sequence')
    # Probe each riser from the lower side and the twelve landings at several
    # transverse offsets. A hollow or misregistered step will fail here.
    noses=0
    for j,y0 in enumerate(CENTER):
        start,z0,dx=(TURN,MID,-1)if j else(START,F0,1)
        for i in range(N):
            x=start+i*dx*PITCH
            z=z0+(i+1)*RISE
            for m in range(-5,6):
                y=y0+m*.12
                f,k,_=ray((x-.069*dx,y,z-RISE*.5),(dx,0,0),.185)
                check(f and abs(f.x-x)<.002,('Riser face',i,k,x,y,f))
                p,k,_=ray((x+.116*dx,y,z+.035),(0,0,-1),.06)
                check(p and abs(p.z-z)<.002,('Tread finish',i,k,p))
                noses+=1
    return dict(sweep_tracks=13,checked_width_m=.54,clearance_checked_m=2.10,
                floor_and_head_samples=total,horizontal_rays=rays,
                riser_and_tread_pairs=noses,min_headroom_m=round(clear,3))

def verify(full):
    ids=['24','25']+(['31']if full else [])
    for key in [KEY+x for x in SHARED]+[BAY]:
        obj=d.objects[key]
        check(installed(obj)==set(ids),'Stair sharing '+key)
    for n in ids:
        s=scene(n)
        check(not any(k in s.objects for k in (BACK,FIRST,SECOND,STUB,CORE,BLOCK)),'Live blockage')
        check(BAY in s.objects and KEY+SHARED[0]in s.objects and KEY+SHARED[1]in s.objects,n)
    for ref in ['37']+(['36']if full else []):
        s=scene(ref)
        check(FIRST in s.objects and SECOND in s.objects and not any(o.name.startswith(KEY)for o in s.objects),ref)
    if full:
        check(BACK in scene('01').objects and BLOCK in scene('36').objects,'Preserve uncut references')
    for n in ('24','31')if full else ('24',):
        for i,(label,_,_)in enumerate(VIEWS):
            time=(211 if n=='31' else 91)+10*i
            check(any(m.frame==time and m.camera and m.camera.name==KEY+n+'·'+label
                      for m in scene(n).timeline_markers),'Missing stair camera')
    checks={k:passage(activate(k))for k in ids if k!='25'}
    return dict(vertical_connection=True,scenes=ids,risers_per_flight=[N,N],
                direction=['east_south_lane','west_north_lane'],floor_levels_m=[F0,round(MID,6),F2],
                guessed_going_m=PITCH,model_rise_m=round(RISE,6),checks=checks)
