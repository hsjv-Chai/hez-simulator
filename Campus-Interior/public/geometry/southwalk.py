# SPDX-License-Identifier: GPL-3.0-or-later
"""The gallery outside the second-storey classroom.

Only gallery objects are used as references. The detailed, section, and
exterior-only variants have identical world anchors but separate scene links.
The windows, door leaves, classroom, plants, lights and lower floor are kept.
"""
import json
import math

import bpy
from mathutils import Matrix, Vector


PREFIX='J1·南廊 · '
KEY='J1·南廊校核'
HALL='24 白柱 · 花槽、托架与三叶铁艺'
SLAB='24 外廊挑板 · 石材压边和接缝'
BRICK='24 红砖柱与暗缝 '
CUT='剖 · '
OUT='仲云楼 · 两层铁艺花栏与白色花槽'
JOINT='合 · '+OUT


def _world(o):
    if o.parent:
        return _world(o.parent) @ o.matrix_parent_inverse @ o.matrix_basis
    return o.matrix_basis.copy()


def _link(name,mesh,ref,point=None,extra=None):
    ob=bpy.data.objects.new(PREFIX+name,mesh)
    groups=set(ref.users_collection)
    if extra:
        groups.update(extra.users_collection)
    for c in groups:
        c.objects.link(ob)
    ob.parent=ref.parent
    if point is None:
        ob.matrix_parent_inverse=ref.matrix_parent_inverse.copy()
        ob.matrix_basis=ref.matrix_basis.copy()
    else:
        if ob.parent:
            ob.matrix_parent_inverse=_world(ob.parent).inverted()
        ob.matrix_basis=Matrix.Translation(Vector(point))
    return ob


class _Builder:
    def __init__(self):
        self.v=[]
        self.f=[]
        self.i=[]
        self.materials=[]
        self.smooth=[]

    def face(self,verts,mat,smooth=False):
        if mat not in self.materials:
            self.materials.append(mat)
        self.i.append(self.materials.index(mat))
        self.f.append(tuple(verts))
        self.smooth.append(smooth)

    def solid(self,rings,mat,front=None,smooth=False):
        n=len(rings[0])
        base=len(self.v)
        for row in rings:
            self.v.extend(tuple(v) for v in row)
        self.face(range(base+n-1,base-1,-1),mat)
        for j in range(len(rings)-1):
            p=base+n*j
            for a in range(n):
                b=(a+1)%n
                self.face((p+a,p+b,p+b+n,p+a+n),mat,smooth)
        end=base+n*(len(rings)-1)
        self.face(range(end,end+n),front or mat)

    def box(self,a,b,c,d,e,f,mat):
        if min(b-a,d-c,f-e)<.0001:
            raise ValueError("Empty gallery profile")
        self.solid([[(a,c,z),(b,c,z),(b,d,z),(a,d,z)] for z in (e,f)],mat)

    def cylinder(self,x,y,low,high,r,mat,segments=16):
        t=[math.tau*i/segments for i in range(segments)]
        self.solid([[(x+r*math.cos(a),y+r*math.sin(a),z) for a in t]
                    for z in (low,high)],mat,smooth=True)

    def wire(self,points,width,depth,mat):
        # The decorative face lies in XZ, with the flat iron's normal along Y.
        rows=[]
        for j,(x,y,z) in enumerate(points):
            a=points[max(0,j-1)]
            b=points[min(len(points)-1,j+1)]
            dx,dz=b[0]-a[0],b[2]-a[2]
            r=.5*width/math.hypot(dx,dz)
            rows.append([(x+dz*r*s,y+t*depth*.5,z-dx*r*s)
                         for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))])
        self.solid(rows,mat)

    def mesh(self,label,offset=(0.,0.,0.)):
        out=bpy.data.meshes.new(PREFIX+label)
        out.from_pydata([(x-offset[0],y-offset[1],z-offset[2])for x,y,z in self.v],[],self.f)
        for mat in self.materials:
            out.materials.append(mat)
        out.polygons.foreach_set("material_index",self.i)
        out.polygons.foreach_set("use_smooth",self.smooth)
        out.update()
        if out.validate(verbose=False,clean_customdata=False):
            raise ValueError("Validation changed "+label)
        return out

    def place(self,label,ref):
        origin=_world(ref).translation
        return _link(label,self.mesh(label,origin),ref,origin)


def _register(o,indoor,expected):
    if o.hide_viewport or o.hide_render:
        raise RuntimeError("The original gallery object is already inactive")
    mat=4 if indoor else 3
    W=_world(o)
    shapes=[]
    skip=set()
    for p in o.data.polygons:
        if p.material_index!=mat:
            continue
        v=W @ p.center
        if v.z<5.30 or v.y<81.02:
            continue
        skip.add(p.index)
        if len(p.vertices)==4 and p.normal.y>.98:
            shapes.append(v)
    if len(shapes)!=8*expected:
        raise RuntimeError("The flower register has changed: "+o.name)
    shapes.sort(key=lambda v:(round(v.z,3),v.x))
    result=[]
    for start in range(0,len(shapes),8):
        row=shapes[start:start+8]
        pitch=(row[-1].x-row[0].x)/7
        if not .445<pitch<.449 or max(abs(v.z-row[0].z) for v in row)>.0002:
            raise RuntimeError("The picket rhythm no longer agrees with the source")
        x=row[0].x-.5*pitch
        y=row[0].y-(.0155 if indoor else .0125)
        z=row[0].z-(.050 if indoor else .046)
        if not (81.06<y<81.08 and (5.37<z<5.41 or 9.52<z<9.55)):
            raise RuntimeError("The building is not in its original coordinate system")
        result.append((x,y,z))
    return skip,result,pitch


def _retain(ref,label,skip,old_count):
    # Retain the exact columns, rail bars, lower planter, fasteners, drain
    # strips, UVs and cut faces. Only the old three-disc motifs are omitted.
    source=ref.data
    verts=[]
    mapping={}
    faces=[]
    indices=[]
    smooth=[]
    loops=[]
    for p in source.polygons:
        if p.index in skip:
            continue
        face=[]
        for i in p.vertices:
            if i not in mapping:
                mapping[i]=len(verts)
                verts.append(tuple(source.vertices[i].co))
            face.append(mapping[i])
        faces.append(face)
        indices.append(p.material_index)
        smooth.append(p.use_smooth)
        loops.extend(p.loop_indices)
    if len(source.vertices)-len(verts)!=old_count:
        raise RuntimeError("Refusing to remove non-decorative islands")
    mesh=bpy.data.meshes.new(PREFIX+label)
    mesh.from_pydata(verts,[],faces)
    for material in source.materials:
        mesh.materials.append(material)
    mesh.polygons.foreach_set('material_index',indices)
    mesh.polygons.foreach_set('use_smooth',smooth)
    for layer in source.uv_layers:
        values=[x for j in loops for x in layer.data[j].uv]
        new=mesh.uv_layers.new(name=layer.name,do_init=False)
        new.data.foreach_set('uv',values)
    mesh.update()
    if mesh.validate(verbose=False,clean_customdata=False):
        raise ValueError("Invalid retained railing")
    ob=_link(label,mesh,ref)
    ob["原件"]=ref.name
    ob["保留范围"]="原花槽、廊柱、托架和栏杆。仅替换旧花片。"
    return ob

def _leaf(g,x,height,inner,front):
    # Face toward the planted side is pale. The indoor side is shaded iron.
    def petal(coords,offset):
        if sum(a*d-b*c for (a,b),(c,d) in zip(coords,coords[1:]+coords[:1]))<0:
            coords=list(reversed(coords))
        cx=sum(u for u,v in coords)/len(coords)
        cy=sum(v for u,v in coords)/len(coords)
        rows=[]
        for y,k in ((.012,.94),(.009,1.),(-.009,1.),(-.012,.94)):
            rows.append([(x+(cx+(u-cx)*k)*height,y+offset,(cy+(v-cy)*k)*height)
                         for u,v in coords])
        g.solid(rows,inner,front)
    centre=[(0,.236),(-.085,.31),(-.176,.437),(-.233,.593),(-.244,.729),
            (-.217,.823),(-.173,.902),(-.08,.984),(0,1.017),(.092,.99),
            (.18,.925),(.227,.84),(.25,.71),(.231,.6),(.173,.447),(.097,.32)]
    lobe=[(-.008,.249),(.089,.316),(.199,.35),(.312,.358),(.407,.324),
          (.488,.264),(.546,.209),(.618,.193),(.554,.155),(.51,.093),
          (.437,.017),(.356,-.014),(.245,.001),(.165,.043),(.078,.134)]
    small=[(.029,.24),(.111,.376),(.196,.467),(.29,.501),(.345,.49),
           (.411,.545),(.395,.441),(.341,.348),(.269,.282),(.18,.265)]
    for side in (-1,1):
        petal([(s*side,t) for s,t in small],-.004)
        petal([(s*side,t) for s,t in lobe],.0014*side)
    petal([(-.074,.055),(-.056,.198),(0,.253),(.068,.207),(.08,.061),
           (.029,.006),(-.023,.003)],-.002)
    petal(centre,.003)
    g.wire([(x,.015,height*.224),(x,.015,height*.49),
            (x-.003,.015,height*.764),(x,.015,height*.965)],.0045,.0037,inner)


def _basket(g,a,b,cap,metal,bolt,detailed):
    # This shallow wire basket hangs on the outside of the handrail.
    # The lower masonry planter and all its vegetation are independent.
    outer=-.367
    inner=-.064
    bottom=cap-.225
    top=cap-.026
    # Wide edge wires and a grate across the bottom.
    for y in (outer,inner):
        for z in (bottom,top):
            g.box(a,b,y-.006,y+.006,z-.006,z+.006,metal)
    for x in (a+.005,b-.005):
        for z in (bottom,top):
            g.box(x-.005,x+.005,outer,inner,z-.006,z+.006,metal)
        for y in (outer,inner):
            g.box(x-.004,x+.004,y-.005,y+.005,bottom,top,metal)
    for j in range(1,6):
        y=outer+(inner-outer)*j/6.
        g.box(a+.004,b-.004,y-.004,y+.004,bottom-.004,bottom+.004,metal)
    for j in range(1,4):
        x=a+(b-a)*j/4
        g.box(x-.004,x+.004,outer,inner,bottom-.007,bottom+.003,metal)
    # Delicate opposed scrolls and rolled edges, modeled on the empty
    # basket. At overview scale only the larger curves are retained.
    steps=11
    pitch=(b-a-.012)/steps
    curve=[(.218,.745),(.314,.741),(.423,.796),(.468,.881),(.401,.97),
           (.322,.992),(.188,.947),(.044,.824),(.09,.712),(.263,.541),
           (.412,.378),(.456,.234),(.417,.084),(.323,.013),(.199,.044),
           (.111,.126),(.153,.203),(.248,.21),(.31,.167)]
    simple=[(.25,.75),(.439,.849),(.345,.992),(.047,.829),(.25,.53),
            (.455,.298),(.322,.012),(.11,.111),(.266,.21)]
    for j in range(steps):
        x=a+.006+pitch*(j+.5)
        for flip in (-1,1):
            points=[(x+flip*t*pitch,outer,bottom+(top-bottom)*v)
                    for t,v in (curve if detailed else simple)]
            g.wire(points,.0035,.004,metal)
    for side in (a,b):
        for j in range(1,4):
            y=outer+(inner-outer)*j/4
            g.box(side-.0025,side+.0025,y-.002,y+.002,bottom,top,metal)
    # Flat U-hooks, fixing studs, and two struts below each shelf.
    for frac in (.19,.81):
        x=a+frac*(b-a)
        g.box(x-.012,x+.012,-.053,.052,cap-.002,cap+.008,metal)
        g.box(x-.011,x+.011,.039,.052,cap-.101,cap+.005,metal)
        g.box(x-.011,x+.011,-.053,-.039,bottom-.002,cap+.005,metal)
        g.box(x-.012,x+.012,-.076,-.045,top-.013,top+.003,metal)
        g.box(x-.009,x+.009,outer+.009,-.044,bottom-.012,bottom+.002,metal)
        g.box(x-.007,x+.007,.047,.057,cap-.089,cap-.076,bolt)


def _iron(ref,pitch,indoor):
    mats=ref.data.materials
    if indoor:
        metal,inner,front,cap,bolt=mats[2],mats[3],mats[4],mats[5],mats[4]
    else:
        metal,inner,front,cap,bolt=mats[2],mats[1],mats[3],mats[1],mats[3]
    g=_Builder()
    height=.250 if indoor else .251
    rail=.316 if indoor else .299
    length=pitch*8
    g.box(.002,length-.002,-.041,.041,rail-.031,rail,cap)
    for j in range(9):
        x=pitch*j
        g.box(x-.0155,x+.0155,-.016,.016,-.006,height+.005,metal)
        if j<8:
            _leaf(g,x+.5*pitch,height,inner,front)
    for j in range(3):
        a=.043+(length-.086)*j/3
        b=.043+(length-.086)*(j+1)/3
        _basket(g,a+.018,b-.018,rail,metal,bolt,indoor)
    return g.mesh('半跨挂筐与铁花 · '+('近景' if indoor else '室外'))

def _bounds(o):
    W=_world(o)
    pts=[W @ Vector(v) for v in o.bound_box]
    return tuple(fn(p[j] for p in pts) for fn in (min,max) for j in range(3))


def _cut(x,y):
    # Oblique plane of the existing room section. Inset by two millimetres.
    return 5.55442+.127*(x+4.36918)+.046*(y-81.43938)


def _plaster(g,post,white,edge,section):
    a,c,e,b,d,f=_bounds(post)
    a+=.026
    b-=.026
    if section and f<5.811:
        return
    if abs(d-81.486)>.013:
        raise RuntimeError("Unidentified corridor side of a brick pier")
    g.box(a,b,81.454,81.473,5.804,5.836,edge)
    rect=[(a,81.455),(b,81.455),(b,81.469),(a,81.469)]
    g.solid([[(x,y,5.833) for x,y in rect],
             [(x,y,_cut(x,y) if section else 8.303)for x,y in rect]],white)


def _column(g,x,section,brick,grout,edge,body,clamp):
    # The brick lower return is visible from the corridor. Keep the street-
    # facing side of the slender centre column white.
    a,b=x-.298,x+.298
    base=4.704
    pitch=(5.806-base)/14.
    g.box(a,b,81.579,81.591,base,5.807,grout)
    for s in (-1,1):
        t=x+s*.298
        # The planted ledge already wraps round the foot of this post.
        # Return its cladding behind the foliage for the first three courses.
        g.box(t-.005,t+.005,81.156,81.588,base,5.807,grout)
        g.box(t-.005,t+.005,81.005,81.157,base+3*pitch,5.807,grout)
    for j in range(14):
        z=base+pitch*j
        for i in range(3):
            p=(i-(.50 if j%2 else 0.))/2.38
            u=max(0.,p)
            v=min(1.,p+1./2.38)
            if (v-u)<.026:
                continue
            l=a+(b-a)*u
            r=a+(b-a)*v
            m=brick[(j*3+i*5)%len(brick)]
            g.box(l+.003,r-.003,81.590,81.599,z+.002,z+pitch-.003,m)
            for s in (-1,1):
                t=x+s*.306
                y=81.156 if j<3 else 81.005
                g.box(t-.006,t+.006,y+(81.588-y)*u+.003,y+(81.588-y)*v-.003,
                      z+.002,z+pitch-.003,m)
    g.box(a-.015,b+.015,81.003,81.602,5.804,5.836,edge)
    # The visible white downpipe is tucked against the inside face. Both
    # end collars bear against the post. Leave the original exterior pipes.
    y=81.649
    top=_cut(x-.054,y-.054) if section else 8.302
    g.cylinder(x,y,4.549,top,.047,body)
    for z in (4.60,5.357,6.188,7.6,8.235):
        if z+.025>top:
            continue
        g.cylinder(x,y,z-.017,z+.017,.053,clamp)
        g.box(x-.030,x+.030,81.578,y-.036,z-.014,z+.014,clamp)


def _finish_hall(ref,section):
    slab=bpy.data.objects[(CUT if section else '')+SLAB]
    white=ref.data.materials[0]
    dark=ref.data.materials[2]
    edge=bpy.data.materials['室内 · 深花岗石']
    bricks=[bpy.data.materials['室内 · 砖'+t] for t in ('红','褐','赭','粉','红','浅')]
    grout=bpy.data.materials['室内 · 砖缝']
    drain=bpy.data.materials['室内 · 米白铝']
    ferrule=bpy.data.materials['室内 · 银灰']
    g=_Builder()
    piers=[bpy.data.objects[(CUT if section else '')+BRICK+str(j).zfill(2)]
           for j in ((3,4) if section else range(1,7))]
    for p in piers:
        _plaster(g,p,white,dark,section)
    x0,_,_,x1,_,_=_bounds(slab)
    if not section:
        x0,x1=x0+.164,x1-.164
    left=x0+.002
    centers=[]
    for a,b in zip(piers,piers[1:]):
        x=(_world(a).translation.x+_world(b).translation.x)*.5
        centers.append(x)
        _column(g,x,section,bricks,grout,dark,drain,ferrule)
        # The donor's outer black line lies under the low planter. Add the
        # visible line inside the gallery, stepped around each stone base.
        g.box(left,x-.32,81.49,81.619,4.551,4.5545,edge)
        g.box(x-.32,x+.32,81.603,81.734,4.551,4.5545,edge)
        left=x+.32
    g.box(left,x1-.002,81.49,81.619,4.551,4.5545,edge)
    title=('剖面' if section else '二层')+' · 内侧砖裙、白灰与石边'
    ob=g.place(title,ref)
    ob['范围']='只处理廊柱面向走廊的一侧。原花岗石柱脚保留。'
    ob['依据范围']='按可见内侧竖管与压条在各同形柱位重复，构件断面为近似。'
    return ob,centers


def _slats(ref,centers):
    g=_Builder()
    cedar=bpy.data.materials['室内 · 杉木y']
    recess=bpy.data.materials['室内 · #413530']
    steps=0
    for j,x in enumerate(centers):
        # Leave the existing transverse beams, tube fixtures, sign rods and
        # top of the door wall clear. The visible boards run across the hall.
        half=4.857
        holes=[(x+offset-.092,x+offset+.092) for offset in (-1.7235,1.7235)]
        if 0<j<4:
            holes.append((x+3.32,x+3.412))
        sections=[(-half,-.33,81.469),(-.33,-.082,81.605),
                  (-.082,.082,81.711),(.082,.33,81.605),(.33,half,81.469)]
        for l,r,y in sections:
            ranges=[(x+l,x+r)]
            for a,b in holes:
                remaining=[]
                for p,q in ranges:
                    if p<a-.003:
                        remaining.append((p,min(q,a)))
                    if q>b+.003:
                        remaining.append((max(p,b),q))
                ranges=remaining
            for a,b in ranges:
                g.box(a,b,y,82.741,8.293,8.305,recess)
        for i in range(124):
            u=x-half+2*half*(i+.5)/124
            if any(a-.024<u<b+.024 for a,b in holes):
                continue
            y=81.711 if abs(u-x)<.106 else (81.605 if abs(u-x)<.354 else 81.469)
            g.box(u-.022,u+.022,y,82.741,8.238,8.295,cedar)
            steps+=1
    obj=g.place('二层 · 横向木格栅',ref)
    obj['依据范围']='影像确认条栅方向及灯位关系。板宽和格数按现有净跨估计。'
    return obj,steps

def apply():
    """Apply only to existing variants. The active gallery is in scene 24."""
    refs=[(bpy.data.objects.get(name),indoor,expected,label)
          for name,indoor,expected,label in
          ((HALL,True,10,'二层 · 原柱栏与花槽'),
           (CUT+HALL,True,2,'剖面 · 原柱栏与花槽'),
           (OUT,False,20,'室外 · 两层原柱栏与花槽'),
           (JOINT,False,10,'合模 · 上层原柱栏与花槽'))]
    refs=[row for row in refs if row[0] is not None]
    if not refs:
        return dict(objects=[],variants=[])
    ledger=refs[0][0].users_collection[0]
    if KEY in ledger:
        return json.loads(ledger[KEY])
    specs=[]
    for obj,inside,n,label in refs:
        skip,anchors,pitch=_register(obj,inside,n)
        specs.append((obj,inside,n,label,skip,anchors,pitch))
    created=[]
    panels={}
    prototypes={}
    counts={}
    for obj,inside,n,label,skip,anchors,pitch in specs:
        copy=_retain(obj,label,skip,n*8*(116 if inside else 80))
        created.append(copy)
        if inside not in prototypes:
            prototypes[inside]=_iron(obj,pitch,inside)
        for j,(x,y,z) in enumerate(anchors):
            point=(x,y,z)
            key=(inside,round(x,3),round(z,3))
            if key in panels:
                shared=panels[key]
                if (_world(shared).translation-Vector(point)).length>.0002:
                    raise RuntimeError("Section railing registration differs")
                for c in obj.users_collection:
                    if shared.name not in c.objects:
                        c.objects.link(shared)
                continue
            band=('二层' if inside else ('室外二层' if z<7 else '室外三层'))
            index=j%10+1 if n>=10 else j+5
            ob=_link(band+' · 三叶与挂筐 '+str(index).zfill(2),prototypes[inside],obj,point)
            ob['依据范围']='保留八格花纹节奏，一段独立栏配三个细铁丝筐。挂钩数与卷丝细节为近似。'
            created.append(ob)
            panels[key]=ob
        counts[obj.name]=dict(half_spans=n,motifs=8*n,baskets=3*n)
    boards=0
    hall=bpy.data.objects.get(HALL)
    if hall:
        wall,centers=_finish_hall(hall,False)
        ceiling,boards=_slats(hall,centers)
        created.extend([wall,ceiling])
    cut=bpy.data.objects.get(CUT+HALL)
    if cut:
        section,_=_finish_hall(cut,True)
        created.append(section)
    for source,_,_,_ in refs:
        source.hide_viewport=True
        source.hide_render=True
    distinct={o.data for o in created}
    result={
        "objects":[o.name for o in created],
        "variants":counts,
        "unique_half_spans":len(panels),
        "ceiling_boards":boards,
        "unique_meshes":len(distinct),
        "vertices":sum(len(m.vertices) for m in distinct),
        "faces":sum(len(m.polygons) for m in distinct),
        "kept_originals_hidden":len(refs)
    }
    ledger[KEY]=json.dumps(result,ensure_ascii=False)
    return result
