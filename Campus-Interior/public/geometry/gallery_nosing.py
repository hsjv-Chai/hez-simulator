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


def ease(y):
    # Fit the tangent at the curb and at the two visible door bays. Endpoints
    # ease into the older stair on the south and remain fixed to the north.
    f = (y-102.48)/(10.03 if y>102.48 else 12.3)
    return .716*(.5+.5*cos(pi*min(1.,abs(f))))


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
    ob['HZ2_依据'] = '从园路折角反望教室，结合廊下反向照片估算弧阶走向，保留四级原踏面及上层拼花。'
    for i,slot in enumerate(ob.material_slots):
        if i<3:
            slot.link = 'OBJECT'
            slot.material = stone('阶面温灰',(.324,.302,.252),1.899,.193,.00164,
                                  tile='granite_tile',avg=.122) if i!=1 else stone(
                                      '阶边磨石',(.266,.245,.201),1.673,.193,.0017)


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
    end = list(map(edge,(-43.567,-43.17,-42.766,-42.359,-39.576)))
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
        section(g,[tuple(p),tuple(q),tuple(end[-1]),tuple(end[k])],
                extent-.207 if k else -.078,extent,surface)
        edgevec = (end[k]-p).normalized()
        d = Vector((-edgevec.y,edgevec.x))
        a1,b1 = p+tang*.012,end[k]-edgevec*.039
        section(g,[tuple(a1+d*.024),tuple(b1+d*.024),tuple(b1-d*.035),
                   tuple(a1-d*.035)],extent-.028,extent+.0058,trim)
    st.add('廊道','廊口接弧阶的扇面收口',g,
           note='原台基延伸至教学楼梯端，逐级从可见弧边接到廊面。被遮住的角为插值。')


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
            segment(lo+.0018,hi-.0018,((-.028,-.036),(.048,-.036),(.048,.0076),
                     (-.019,.0076),(-.028,.001)),rng.choice(lip))
    st.add('廊道','弧阶分石与倒角',g,note='沿四条踏步边逐块分石，收口厚度、石长及纹理为估计。')


def install(st,deck):
    sc = scene('31')
    ob = sc.objects[FAN]
    bend(ob)
    bpy.context.view_layer.update()
    shoulder(st,ob,deck)
    front(st,ob)
    gallery_return.install(st,ob)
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
