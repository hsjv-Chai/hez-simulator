# SPDX-License-Identifier: GPL-3.0-or-later
"""Lower court return at the classroom colonnade. Scene 31 only.
Keep the landing, four elevations and inlaid diamonds from the older model.
"""
from math import cos, pi
from random import Random
from kit import Shape, scene, bpy
from mathutils import Vector
from survey_parts import require, section
from gallery_fittings import TAG
import gallery_return
from gallery_surface import PREFIX, stone

FAN = TAG+'浅石扇形拼花平台'
LIPS = (6,665,1785,2905)


def north_turn(y):
    """Additional westward setback of each lip within the north approach."""
    turn = max(0.,y-107.5)
    return -.016*turn*turn


def ease(y):
    # The classroom return and lawn corner retain their old tie-ins. The
    # lower lip turns back towards the lake at the north approach. Keep the
    # same horizontal displacement at every rise, including the inlays.
    f = (y-102.48)/(10.03 if y>102.48 else 12.3)
    return .716*(.5+.5*cos(pi*min(1.,abs(f))))+north_turn(y)


def bend(ob):
    base = scene('01').objects[ob['HZ2_基准']]
    require(ob.data==base.data and len(ob.data.vertices)==4416,'Classroom steps')
    ob.data = base.data.copy()
    ob.data.name = PREFIX+'弧阶与拼花'
    mat = ob.matrix_world
    inv = mat.inverted()
    for v in ob.data.vertices:
        p = mat@v.co
        if p.x < -41.70:
            p.x += ease(p.y)
            v.co = inv@p
    ob.data.update()
    ob['HZ2_依据'] = '根据教室廊口、园路折角及长廊三个方向估计弧阶曲线，保留四级踏面标高及上层拼花。'
    for i,slot in enumerate(ob.material_slots):
        if i<3:
            slot.link = 'OBJECT'
            slot.material = stone('阶面温灰',(.324,.302,.252),1.899,.193,.00164,
                                  tile='granite_tile',avg=.122) if i!=1 else stone(
                                      '阶边磨石',(.266,.245,.201),1.673,.193,.0017)


def refit_caps(ob):
    """Reuse each tread and trim outline after bending it. Flat triangles
    inherited from straight runs can overlap on the new concave profile.
    Preserve the separate trim holes, vertex order and material. Reproject
    the horizontal metric UVs on the bent coordinates like metric_uv.
    """
    import bmesh
    from mathutils.geometry import tessellate_polygon
    bm = bmesh.new()
    try:
        bm.from_mesh(ob.data)
        bm.verts.ensure_lookup_table()
        bm.verts.index_update()
        layers = list(bm.loops.layers.uv.values())
        require(all(layer.name=='公制投影' for layer in layers),'Unknown stair UV')
        require(len(bm.verts)==4352,'Trimmed stair required')
        for start,outer,inner in ((0,55,0),(220,56,55),
                                  (664,93,0),(1036,94,93),
                                  (1784,93,0),(2156,94,93),
                                  (2904,93,0),(3276,94,93)):
            count = outer+inner
            for bottom in (False,True):
                first = start+bottom*count
                vs = [bm.verts[j] for j in range(first,first+count)]
                fs = {f for v in vs for f in v.link_faces}
                need = count if inner else count-2
                require(len(fs)==need and all(len(f.verts)==3 for f in fs) and
                        {v for f in fs for v in f.verts}==set(vs),'Stair cap outline')
                mats = {f.material_index for f in fs}
                require(len(mats)==1,'Cap material')
                pts = [(ob.matrix_world@v.co).xy for v in vs]
                rings = [pts[:outer]]+([pts[outer:]] if inner else [])
                triangles = tessellate_polygon(rings)
                require(len(triangles)==need,'Cap triangulation')
                edges = {e for f in fs for e in f.edges}
                for f in sorted(fs,key=lambda f:tuple(v.index for v in f.verts)):
                    bm.faces.remove(f)
                for e in sorted(edges,key=lambda e:tuple(v.index for v in e.verts)):
                    if e.is_valid and not e.link_faces:
                        bm.edges.remove(e)
                for i,j,k in triangles:
                    cross = (pts[j]-pts[i]).cross(pts[k]-pts[i])
                    require(abs(cross)>1.e-8,'Flat stair sliver')
                    if (cross>0)==bottom:
                        j,k = k,j
                    f = bm.faces.new((vs[i],vs[j],vs[k]))
                    f.material_index = next(iter(mats))
                    for p in f.loops:
                        x,y = pts[p.vert.index-first]
                        for layer in layers:
                            p[layer].uv = x,-y if bottom else y
        bm.to_mesh(ob.data)
    finally:
        bm.free()
    ob.data.update()


def foot(ob,idx):
    return ob.matrix_world@ob.data.vertices[idx].co


def shoulder(st,ob,deck):
    # Top of the widened walk is ~16 mm lower than the stair landing. The
    # short walk fans out to meet it instead of cutting off at the old mitre.
    a,b = [foot(deck,i).xy for i in (101,102)]
    start = [foot(ob,i) for i in LIPS]
    start.append(foot(ob,2904))
    def edge(x):
        v = a.lerp(b,(x-a.x)/(b.x-a.x))
        return Vector((v.x,v.y+.047))
    # Continue each lip towards the exposed apron before turning into the
    # deck. The fourth edge meets the end of the granite cap. Its inner end
    # stays put against the teaching wing.
    end = list(map(edge,(-44.304,-43.977,-43.65,-43.323,-39.576)))
    g = Shape()
    trim = ob.material_slots[1].material
    surface = ob.material_slots[0].material
    for k,u in enumerate(start[:-1]):
        # Cap height always follows the corresponding measured level.
        v = start[-1]
        tang = (v.xy-u.xy).normalized()
        p = u.xy+Vector((.0005,-.009))
        q = v.xy+Vector((-.01,-.009))
        extent = u.z
        # At the top course take up the 16 mm change in grade across the
        # apron, instead of leaving a vertical edge at the old deck.
        ramp = extent-(foot(deck,101).z+.0008) if k==3 else 0.
        plate = [p,q,end[-1],end[k]]
        g.shell([(*x,extent-.207 if k else -.078) for x in plate],
                [(*x,extent-(ramp if j>1 else 0.)) for j,x in enumerate(plate)],surface)
        edgevec = (end[k]-p).normalized()
        d = Vector((-edgevec.y,edgevec.x))
        a1,b1 = p+tang*.012,end[k]-edgevec*.039
        band = [a1-d*.035,b1-d*.035,b1+d*.024,a1+d*.024]
        g.shell([(*x,extent-.028) for x in band],
                [(*x,extent+.0058-(ramp if j in (1,2) else 0.))
                 for j,x in enumerate(band)],trim)
    st.add('廊道','廊口接弧阶的扇面收口',g,
           note='北端各级沿可见弧边接到廊面，按廊柱和台基边缘约束，遮挡处为插值。')


def front(st,ob):
    """Individually jointed cap pieces, recessed granite risers and a fine
    bevel. Follow the source polygon rather than assuming concentric arcs.
    """
    import numpy as np
    rng = Random(1348)
    risers = [stone('立板芝麻石'+str(i),(.213*k,.20*k,.175*k),1.7,.267,.0018,
                    tile='granite_tile',avg=.122) for i,k in enumerate((.907,.981,1.06,1.124))]
    lip = [stone('阶沿'+str(i),(.276*k,.261*k,.225*k),1.39,.276,.00143,
                 tile='granite_tile',avg=.122) for i,k in enumerate((.846,.963,1.061,1.09))]
    joint = stone('弧阶缝',(.064,.055,.044),.97,.24)
    g = Shape()
    for k,index in enumerate(LIPS):
        pts = [foot(ob,i) for i in range(index,index+(40 if not k else 74))]
        pts = [p for p in pts if p.y>91. and p.x<-40.]
        z = pts[0].z
        ys = [p.y for p in pts][::-1]
        xs = [p.x for p in pts][::-1]
        require(all(a<=b+.0003 for a,b in zip(ys,ys[1:])), 'Arc changed')
        def segment(y0,y1,profile,mat):
            at = [y0]+[y for y in ys if y0+.016<y<y1-.016]+[y1]
            # Cull virtually coincident offset points from the release.
            at = [y for j,y in enumerate(at) if not j or y-at[j-1]>.001]
            verts = []
            count = len(profile)
            for y in at:
                x = float(np.interp(y,ys,xs))
                verts.extend((x+u,y,z+t) for u,t in profile)
            faces = [tuple(range(count)),tuple(range(len(verts)-1,len(verts)-count-1,-1))]
            for start in range(0,len(verts)-count,count):
                for j in range(count):
                    m = start+(j+1)%count
                    n = start+j
                    faces.append((n,n+count,m+count,m))
            g.solid(verts,faces,mat)
        if not k:
            # The old platform stopped above the lower end of the sloping
            # lawn. Follow the same piecewise edges below grade, including
            # the return beyond the last classroom window.
            skirt = [foot(ob,i) for i in range(6,54)]
            skirt = [p for p in skirt if p.y<104.16]
            for a,b in zip(skirt,skirt[1:]):
                if a.y-b.y<.0002:
                    continue
                section(g,[(a.x+.001,a.y),(b.x+.001,b.y),
                           (b.x+.324,b.y),(a.x+.324,a.y)],-.153,.208,risers[1])
        bottom = -.178 if k else -.192
        stop = ys[-1]-.003
        start = max(ys[0]+.001,92.)
        n = round((stop-start)/1.204)
        for i in range(n):
            lo = start+i*(stop-start)/n
            hi = start+(i+1)*(stop-start)/n
            # Shaded reveal at the lower edge. A few millimetres below
            # the next tread keep its horizontal surface continuous.
            segment(lo,hi,((-.009,bottom),(.018,bottom),(.018,-.011),(-.009,-.011)),joint)
            segment(lo+.0018,hi-.0018,((-.012,bottom),(.018,bottom),(.018,-.017),
                                      (-.012,-.017)),rng.choice(risers))
            # Keep the round front edge. The back feather sits almost flush
            # with the tread in the reverse view from the end of the gallery.
            segment(lo+.0018,hi-.0018,((-.028,-.036),(.054,-.036),(.054,.00065),
                     (.018,.0076),(-.019,.0076),(-.028,.001)),rng.choice(lip))
    st.add('廊道','弧阶分石与倒角',g,note='沿四条踏步边逐块分石，收口厚度、石长及纹理为估计。')


def install(st,deck):
    sc = scene('31')
    ob = sc.objects[FAN]
    bend(ob)
    bpy.context.view_layer.update()
    shoulder(st,ob,deck)
    gallery_return.install(st,ob)
    front(st,ob)
    refit_caps(ob)
    footing = sc.objects[TAG+'教学廊柱脚和落水管']
    for i,m in enumerate(footing.data.materials):
        if m.name==TAG+'米灰墙裙':
            footing.data.materials[i] = stone('教学廊柱基浅岩',(.328,.298,.254),1.74,.197,.00116)


def verify():
    ob = scene('31').objects[FAN]
    base = scene('01').objects[ob['HZ2_基准']]
    gallery_return.verify()
    require(base.material_slots[2].material.name=='院侧·浅釉瓦'
            and ob.material_slots[2].material==ob.material_slots[0].material,'Fan stone override')
    for i in (*LIPS,29,30,31,33,35,44,4200):
        # A scene not visited yet after file open may still have unevaluated
        # matrices. Compare source local vertex positions in the shared frame.
        a,b = foot(ob,i),ob.matrix_world@base.data.vertices[i].co
        require(abs(a.y-b.y)+abs(a.z-b.z)<.00008 and
                abs(a.x-b.x-(ease(b.y) if b.x<-41.70 else 0.))<.00008,'Fan shape')
