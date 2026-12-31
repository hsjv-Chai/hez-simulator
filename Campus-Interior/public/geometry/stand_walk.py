# SPDX-License-Identifier: GPL-3.0-or-later
"""Through path between the grandstand and the covered basketball court.
Evidence: the two end views, the court photos and a local confirmation of
continuous north–south access, four or five people abreast. Not surveyed.
"""
from kit import Shape, d, scene, Vector
import stadium as st

PATH='J0·看台 | 球场侧南北通道'
LINTELS='J0·看台 | 通道上方砖梁'
STAIR='疏散楼梯 · 黑色竖杆扶手'
PLATFORM='主席台 · 米色分缝石材'
WIDTH=3.20
WEST=101.14
LEVEL=.1277
# y, lateral shift and surface z. Match the northern reveal rather than
# sliding the whole stand, its screen, the fence or the canopy footings.
SECTIONS=[(67.38,0.,.0103),(69.18,0.,LEVEL),(153.35,0.,LEVEL)]
for i in range(1,11):
    u=i/10.
    SECTIONS.append((153.35+9.95*u,u*u*(3-2*u),LEVEL))
SECTIONS.extend([(168.61,1.,LEVEL),(170.52,1.,.087),(170.86,1.,.0741)])
CROSSINGS=(95.62225,125.50615,151.07655)


def retreat(name,edits):
    """Target only the stored face endpoints, never translate the whole building.
    Each selection is checked against the v1.2.0 mesh. Preserve other attributes.
    """
    obj=d.objects[name]
    old=obj.data
    old.use_fake_user=True
    mesh=old.copy()
    mesh.name='J0·通道·'+name
    obj.data=mesh
    M=obj.matrix_world.copy()
    inv=M.inverted()
    used=set()
    counts=[]
    for mat,select,move,n in edits:
        # Read original coords for material boundaries even on shared corners.
        ids={i for p in old.polygons if old.materials[p.material_index].name==mat
             for i in p.vertices if select(M@old.vertices[i].co)}
        if len(ids)!=n or used.intersection(ids):
            raise ValueError((name,mat,len(ids),n,'Unexpected stand topology'))
        used.update(ids)
        for i in sorted(ids):
            p=M@old.vertices[i].co
            p.x=move(p)
            mesh.vertices[i].co=inv@p
        counts.append(len(ids))
    mesh.update()
    obj['HZ2_通道']='首层收入，给南北小路留净空。内侧墙、立杆位置为估计。'
    return counts


def clear_path():
    edits={}
    def edit(name,*rules):
        edits[name]=retreat(name,rules)
    edit(st.REAR,
         (st.BRICK,lambda p:p.x<101 and p.z<3.84,lambda p:104.545,12),
         ('砂岩·米色',lambda p:p.x<101 and p.z<.50,
          lambda p:p.x-100.9494+(105.65 if p.y>152 else 104.545),32))
    # Six near piers remain on the tunnel floors and reach the existing soffit.
    # No adjustment to stairs, lighting or handrails inside the three cross aisles.
    edit(st.TUNNEL,
         ('看台·塑胶铺地',lambda p:p.x<101,lambda p:104.489,12),
         ('砂岩·米色',lambda p:p.x<101.1,lambda p:104.545,24),
         ('不锈钢',lambda p:101.5<p.x<101.65,lambda p:p.x+3.83,96))
    edit(STAIR,(st.STONE,lambda p:abs(p.x-103.3174)<.001 and p.y<72.1,
                lambda p:104.535,4))
    edit(PLATFORM,(st.BRICK,lambda p:abs(p.x-102.8232)<.001 and 99<p.y<122,
                   lambda p:104.85,4))
    edit(st.COURT,('球场·松绿',lambda p:p.x>101,lambda p:101.005,4))
    return edits


def paving():
    q=Shape()
    # Continuous solid ribbons. No overlapping top faces at grade changes.
    for strip,mat in enumerate(('铺装·灰石','细沥青','铺装·灰石')):
        verts=[]
        faces=[(0,1,2,3)]
        for y,dx,z in SECTIONS:
            edges=[101.005+max(0.,dx-.065),WEST+dx,WEST+dx+WIDTH,104.489+dx]
            a,b=edges[strip:strip+2]
            n=len(verts)
            verts.extend([(a,y,-.095),(b,y,-.095),(b,y,z),(a,y,z)])
            if n:
                for k in range(4):
                    j=(k+1)%4
                    faces.append((n-4+k,n+k,n+j,n-4+j))
        faces.append((n+3,n+2,n+1,n))
        q.solid(verts,faces,mat)
    o=q.finish(PATH,d.objects[st.TUNNEL],(103.,119.,.12))
    o['HZ2_来源']='现场确认南北贯通、四五人并排。地面照确定北端洞口和柱网关系，航拍仅对位。'
    o['HZ2_估值']='横向铺面约 3.20 米。北端微转、坡度、铺装材质由相邻几何推算。'
    return o.name


def soffits():
    q=Shape()
    x=100.89
    for a,b,right in [(71.884,93.7951,104.545),(97.4494,123.6789,104.545),
                      (127.3333,149.2493,104.545),(152.9037,163.55,105.65)]:
        q.box((x+right)/2,(a+b)/2,(2.8489+3.845)/2,
              right-x,b-a,3.845-2.8489,st.BRICK)
    o=q.finish(LINTELS,d.objects[st.TUNNEL],(103.,119.,3.35))
    o['HZ2_来源']='按横通道梁底与楼板衔接，构造估计。'
    return o.name


def apply():
    edits=clear_path()
    return dict(new=[paving(),soffits()],width_estimate_m=WIDTH,
                profiles_y_dx_z_m=SECTIONS,crossings_y_m=CROSSINGS,
                edited_vertices=edits,continuous_access_confirmed=True)


def verify(report):
    from passage_clearance import verify_scene,require
    require(report['width_estimate_m']==WIDTH and
            report['profiles_y_dx_z_m']==[list(s) for s in SECTIONS],'Walk metadata')
    stations=[(y,WEST+dx,z) for y,dx,z in SECTIONS]
    crossings=[(y,WEST,110.25,LEVEL) for y in CROSSINGS]
    checks=[]
    for tag in ('01','31'):
        s=scene(tag)
        for name in (PATH,LINTELS,st.REAR,st.TUNNEL,st.COURT,STAIR,PLATFORM):
            require(s.objects.get(name)==d.objects[name] and not d.objects[name].hide_render,
                    ('Missing court path component',s.name,name))
        checks.append(verify_scene(s,stations,WIDTH,crossings=crossings))
    return checks
