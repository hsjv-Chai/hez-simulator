# SPDX-License-Identifier: GPL-3.0-or-later
"""Low valley of the fan auditorium. Retain the v1.2 seating and wall axes.

Dimensions in metres. Survey heights constrain the upper envelope. The soffit
and suspension are clearance fits and have no claim to site measurement.
"""
import bmesh
from kit import Shape, Vector, activate, scene, d, bpy, trim
from math import floor

# Tangent along the garden chord, then normal pointing towards the stage.
O=(-102.54146004,121.61877465)
U=(.72895635,.68456018)
WIDTH=16.379344
REAR=10.49023
DEPTH=24.3616
BOW=2.540
FOLD=DEPTH*.678
VALLEY=8.640
GARDEN=11.28
STAGE=9.48
CAP=(11.76,9.35,10.17)
PITCH=.20
THICK=.086
# Two white window frame corners measure 9.05 / 8.96 m. In both baseline
# representations the seven frames peak at Z=7.6517 m.
LIFT=1.3483
BEND=13.20
SILL='J5·箴华 | 独立外景窗间墙延伸'
OPENINGS=['铝合金窗组.'+str(i) for i in range(2482,2489)]
FX='扇形礼堂 · 放射状前缘'
JOIN='合 · '+FX
GAR='面园弧墙 · 高窗与收边'
SKIN='31 箴华 · 五扇高侧窗洞口与外饰面'
BAND='J5·箴华 | '
PANEL=BAND+'前陡后缓的双坡金属板'
RIBS=BAND+'平行压型肋与横向低折'
WALL=BAND+'放射墙上部与舞台端封边'
EAVE=BAND+'两侧随坡压边及弧形前缘'
BOWWALL=BAND+'面园弧墙砖带与浅色方饰'

def loc(x,y,z):
    return (O[0]+U[0]*x-U[1]*y,O[1]+U[1]*x+U[0]*y,z)


def local(p):
    a,b=p[0]-O[0],p[1]-O[1]
    return a*U[0]+b*U[1],-a*U[1]+b*U[0],p[2]


def face(x):
    return BOW*((x/WIDTH)**2-1)


def width(y):
    return WIDTH+(REAR-WIDTH)*y/DEPTH


def roof(y):
    if y<=FOLD:
        return VALLEY+(FOLD-y)*(GARDEN-VALLEY)/FOLD
    return VALLEY+(y-FOLD)*(STAGE-VALLEY)/(DEPTH-FOLD)


def cap(y):
    if y<=FOLD:
        return CAP[1]+(FOLD-y)*(CAP[0]-CAP[1])/FOLD
    return CAP[1]+(y-FOLD)*(CAP[2]-CAP[1])/(DEPTH-FOLD)


def loft(body,poly,bottom,top,mat):
    """Ordered plan corners, with independent planes at the top and bottom."""
    area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,poly[1:]+poly[:1]))
    if abs(area)<1e-8:raise RuntimeError('Empty panel')
    if area<0:poly=poly[::-1]
    def line(z):
        return [loc(x,y,z(x,y) if callable(z) else z) for x,y in poly]
    a,b=line(bottom),line(top)
    assert min(j[2]-i[2] for i,j in zip(a,b))>1e-5
    body.shell(a,b,mat)


def arc(zero=0.,offset=0.):
    return [(x,face(x)+offset)for x in [(-1+i/21)*(WIDTH+zero)for i in range(43)]]


def skin(body):
    # Two planar leaves joined on one straight low line.
    v=width(FOLD)
    front=arc()+[(v,FOLD),(-v,FOLD)]
    rear=[(-v,FOLD),(v,FOLD),(REAR,DEPTH),(-REAR,DEPTH)]
    for p in [front,rear]:
        loft(body,p,lambda x,y:roof(y)-THICK,lambda x,y:roof(y),'浅灰压型屋面')


def ribs(body):
    # The stripes in the near views stay parallel. Their pitch is close to
    # 200 mm. Cut the outermost strips at the flared sides of the auditorium.
    count=0
    for i in range(-floor((WIDTH-.16)/PITCH),floor((WIDTH-.16)/PITCH)+1):
        x=i*PITCH
        end=min(DEPTH-.13,(WIDTH-.145-abs(x))*DEPTH/(WIDTH-REAR))
        start=face(x)+.128
        if end<=start+.06:continue
        count+=1
        for y0,y1 in [(start,min(end,FOLD-.074)),(FOLD+.074,end)]:
            if y1-y0<.035:continue
            # A folded strip, narrow at the raised seam.
            a=[];b=[]
            for xx,z in [(-.022,-.0018),(-.0105,.029),(.0105,.029),(.022,-.0018)]:
                a.append(loc(x+xx,y0,roof(y0)+z))
                b.append(loc(x+xx,y1,roof(y1)+z))
            body.shell(a,b,'铝板·灰线')
    for y0,y1 in [(FOLD-.083,FOLD),(FOLD,FOLD+.083)]:
        plan=[(t*(width(y)-.09),y)for t,y in [(-1,y0),(1,y0),(1,y1),(-1,y1)]]
        loft(body,plan,lambda x,y:roof(y)-.002,lambda x,y:roof(y)+.011,'铝合金')
    return count


def sides(wall,rim):
    for a,b in [(0,FOLD),(FOLD,DEPTH)]:
        for sign in (-1,1):
            def strip(out,inside):
                return [(sign*(width(y)+x),y) for x,y in [(out,a),(out,b),(inside,b),(inside,a)]]
            loft(wall,strip(.049,-.089),8.212,lambda x,y:cap(y)-.056,'面砖·暖陶')
            loft(wall,strip(-.086,-.112),lambda x,y:roof(y)-.011,lambda x,y:cap(y)-.048,'铝板·灰线')
            loft(rim,strip(.09,-.128),lambda x,y:cap(y)-.061,lambda x,y:cap(y),'铝合金')
    # The earlier continuous stone ring would run through all seven windows.
    # Replace only its sides and back. The garden front has a separate belt.
    for s in (-1,1):
        p=[(s*(width(y)+x),y) for x,y in [(.166,-.092),(-.094,-.092),(-.094,DEPTH+.146),(.166,DEPTH+.146)]]
        loft(wall,p,8.196,8.358,'石灰岩·浅米')
    # The rear stage surround covers the original backstage wall entirely.
    def rear(b,half,y0,y1,low,high,m):
        loft(b,[(-half,y0),(half,y0),(half,y1),(-half,y1)],low,high,m)
    rear(wall,REAR+.129,DEPTH-.145,DEPTH+.16,8.196,8.358,'石灰岩·浅米')
    rear(wall,REAR+.047,DEPTH-.095,DEPTH+.195,8.20,CAP[-1]-.05,'面砖·暖陶')
    rear(wall,REAR-.075,DEPTH-.113,DEPTH-.089,STAGE-.036,CAP[-1]-.05,'铝板·灰线')
    rear(rim,REAR+.082,DEPTH-.131,DEPTH+.22,CAP[-1]-.06,CAP[-1],'铝合金')
    # Front wall follows the 42 segments of the original garden edge.
    curve=arc()
    for (x0,y0),(x1,y1)in zip(curve,curve[1:]):
        loft(rim,[(x0,y0-.175),(x1,y1-.175),(x1,y1+.117),(x0,y0+.117)],
             CAP[0]-.064,CAP[0],'铝合金')


def garden(body,fill):
    curve=arc()
    def strip(x0,x1,dy0,dy1,lo,hi,mat):
        loft(body,[(x,face(x)+dy) for x,dy in [(x0,dy0),(x1,dy0),(x1,dy1),(x0,dy1)]],lo,hi,mat)
    for (x0,y0),(x1,y1) in zip(curve,curve[1:]):
        strip(x0,x1,-.048,.045,9.156,CAP[0]-.06,'面砖·浅红')
        # Scene 31 has a perforated rear wall. Only use this backing in
        # solid exterior scenes, where the lower solid ends at Z=8.32 m.
        loft(fill,[(x0,y0),(x1,y1),(x1,y1+.095),(x0,y0+.095)],8.318,9.166,'面砖·浅红')
        strip(x0,x1,.04,.104,lambda x,y:roof(y)-.032,CAP[0]-.056,'铝板·灰线')
        strip(x0,x1,-.15,-.04,9.62,9.85,'砂岩·米色')
    # The exact number of square details behind trees remains uncertain.
    for i in range(-6,7):
        x=2.452*i
        strip(x-.127,x+.127,-.189,-.096,10.515,10.798,'预制混凝土·压顶')

def remap(o,fn,archive=True):
    """Edit Z only. Keep UVs, indices, split normals and transforms intact."""
    if archive:
        old=o.data
        old.use_fake_user=True
        o.data=old.copy()
        o.data.name='J5·'+o.name
    M=o.matrix_world.copy()
    up=M.inverted_safe().to_3x3()@Vector((0,0,1))
    changed=0;bottom=0.;top=0.
    for v in o.data.vertices:
        x,y,z=local(M@v.co)
        delta=fn(x,y,z,v.index)-z
        if abs(delta)<1e-6:continue
        v.co+=up*delta
        changed+=1;bottom=min(delta,bottom);top=max(delta,top)
    if not changed:raise ValueError('Empty adjustment '+o.name)
    o.data.update()
    o['HZ2_箴华']='保留平面坐标。屋盖取航拍端边与低折，内顶及吊杆只按模型净空调整。'
    return dict(vertices=changed,vertical_adjustment_m=[round(bottom,6),round(top,6)])


def retire_top(o):
    # Both the solid exterior and the punched shell use the same material
    # partition, but the latter has several additional cut islands.
    M=o.matrix_world
    old=o.data
    drop=set()
    for p in old.polygons:
        i=p.material_index
        if i in (2,3,4,5) or (i==1 and (M@p.center).z>7.):
            drop.update(p.vertices)
    assert len(drop)==(3368 if o.name==FX else 3728)
    drop.update(v for p in old.polygons if p.material_index==6 for v in p.vertices)
    old.use_fake_user=True
    trim(o,lambda p,i:i in drop)
    o.data.name='J5·'+o.name
    # Recess the legacy upper ring locally below the valley. Its underside
    # is still above the openings. The entrance, floor and plinth are intact.
    row=remap(o,lambda x,y,z,i:z-.57*max(0,z-7.91),False)
    row['retired_vertices']=len(drop)
    return row


def exterior():
    activate('01')
    base=d.objects[FX];joined=d.objects[JOIN]
    records={FX:retire_top(base)}
    front=d.objects[GAR]
    high=set(v for p in front.data.polygons if p.material_index<3 for v in p.vertices)
    apron=set(v for p in front.data.polygons if p.material_index==4 for v in p.vertices)
    def upper(x,y,z,i):
        if i in high:return 9.766+(z-8.351)*1.45
        if i in apron:return z+LIFT
        return z
    records[GAR]=remap(front,upper)
    for name in OPENINGS:
        o=d.objects[name]
        assert o.name in scene('01').objects and o.name not in scene('31').objects
        parent=o.parent.matrix_world@o.matrix_parent_inverse if o.parent else None
        up=Vector((0,0,LIFT))
        o.location+=parent.to_3x3().inverted_safe()@up if parent else up
        o['HZ2_箴华']='高窗上缘接近两处可辨窗角的平均标高，开间沿用原模型。'
    bpy.context.view_layer.update()
    activate('31')
    records[JOIN]=retire_top(joined)
    records[SKIN]=remap(d.objects[SKIN],lambda x,y,z,i:z-.46*max(0,z-7.91))
    activate('01')
    groups={tag:Shape()for tag in (PANEL,RIBS,WALL,EAVE,BOWWALL)}
    skin(groups[PANEL])
    count=ribs(groups[RIBS])
    sides(groups[WALL],groups[EAVE])
    fill=Shape()
    garden(groups[BOWWALL],fill)
    fill.finish(SILL,base,loc(0.,0.,8.32))
    assert SILL not in scene('31').objects
    for name,body in groups.items():
        obj=body.finish(name,base,loc(0.,FOLD,VALLEY),tuple(joined.users_collection))
        obj['HZ2_依据']='低空与俯斜实景交会，花园侧高于舞台侧，中间横向低折。保留上一版本扇厅平面。'
        obj['HZ2_取舍']='檐口和谷线取近似高度。金属肋按约 0.2 米排布。封边断面、厚度和被树遮挡的方饰按可见段拟合。'
    bpy.context.view_layer.update()
    for sid in ('01','27','31','36'):
        assert all(n in scene(sid).objects for n in groups)
    return dict(base=records,new=list(groups),windows=OPENINGS,backing=SILL,window_lift_m=LIFT,
                frame_top_m=9.00,belt_z_m=[9.62,9.85],ribs=count,seam_spacing_m=PITCH,depth_m=DEPTH,
                fold_depth_m=round(FOLD,6),fold_fraction=.678,edge_z_m=CAP,
                sheet_z_m=[GARDEN,VALLEY,STAGE],sheet_thickness_m=THICK)


def rise(y):
    # Return to the lower ceiling before the roof valley.
    return 1.15*max(0.,1.-y/BEND)


def shift(y):
    return -.046*(y+1.10)+rise(y)


def split_ceiling(o):
    """Cut long faces at the change of slope. Keep texturing and material IDs."""
    world=o.matrix_world
    local_point=world.inverted_safe()@Vector(loc(0.,BEND,8.))
    normal=(world.to_3x3().transposed()@Vector((-U[1],U[0],0.))).normalized()
    original=o.data
    original.use_fake_user=True
    mesh=original.copy()
    mesh.name='J5·'+o.name
    bm=bmesh.new()
    try:
        bm.from_mesh(mesh)
        result=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                                      dist=.000001,plane_co=local_point,plane_no=normal)
        assert result['geom_cut']
        bm.to_mesh(mesh)
    finally:
        bm.free()
    mesh.update()
    o.data=mesh


def high_wall(x,y,z,i):
    if z>9.:return 9.72
    if z>6.4:return z+LIFT
    return z


def woodwork(x,y,z,i):
    # Only the old transverse head trim, not the clock, columns or base.
    if 7.396<z<7.401:return 9.128
    if 8.236<z<8.242:return 8.239+rise(y)
    return z


def interior():
    s=activate('29')
    def move(prefix,fn):
        matches=[o for o in s.objects if o.type=='MESH' and o.name.startswith('29 '+prefix)]
        if len(matches)!=1:raise ValueError(prefix)
        o=matches[0]
        assert o.name in scene('33').objects
        assert o.name not in scene('32').objects
        split=prefix=='浅木顶面'
        if split:split_ceiling(o)
        changes[o.name]=remap(o,fn,not split)
    changes={}
    # Highest side window covering is below 7.85 m. Do not lower that opening.
    for tag in ('西南 · 放射墙','东北 · 放射墙'):
        move(tag,lambda x,y,z,i:z-.78*max(0,z-7.91)+rise(y)*min(1.,max(0.,(z-7.91)/.62)))
    for tag in ('浅木顶面','平行反射板'):
        move(tag,lambda x,y,z,i:z+shift(y))
    # The entire truss and all its light heads move as a rigid set.
    # Only the tops of its suspension rods end at the adjusted soffit.
    def beam(x,y,z,i):
        return 8.28 if z>9.50 else z-1.055
    move('前场 · 铝桁架',beam)
    def light(x,y,z,i):
        if y<19.:return z-1.055
        if z>8.65:return 8.28
        return z
    move('音响与舞台灯',light)
    # The stage floor, stairs, the screen and its perimeter retain their
    # original size. Only the upper, concealed part of the surround changes.
    move('镜框 · 深木场墙',lambda x,y,z,i:z-.655*max(0,z-7.60))
    move('边幕 · 酒红侧帷',lambda x,y,z,i:z-.21*max(0,z-7.66))
    move('面园后墙',high_wall)
    move('弧形隔墙',woodwork)
    positions={}
    for o in s.objects:
        if o.type!='LIGHT':continue
        x,y,z=local(o.matrix_world.translation)
        if o.name.startswith(('29 座席暖光','29 顶面反射')):step=shift(y)
        elif o.name.startswith('29 舞台横向面光'):step=-1.055
        else:continue
        assert not o.parent and not o.constraints
        o.location.z+=step
        positions[o.name]=round(step,6)
    assert len(positions)==21
    bpy.context.view_layer.update()
    for k in ('29','33'):
        scene(k)['HZ2_箴华']='扇形平面、舞台、屏幕与座席沿用底模，调整吊顶与前场灯架以避开屋面低谷。内部净高待现场复核。'
    return dict(meshes=changes,lights=positions,ceiling_basis='clearance-fit',truss_drop_m=1.055)


def apply(full):
    output={}
    if full:output['exterior']=exterior()
    output['interior']=interior()
    return output
