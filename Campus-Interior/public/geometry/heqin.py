# SPDX-License-Identifier: GPL-3.0-or-later
"""South facade and roof of Heqin Academy.

Use the untransformed exterior in scene 01. The lobby, adjacent rooms, lower
sign, existing roof perimeter, air conditioners, and foundation remain intact.
No external file reads, operators, or background jobs.
"""
import json
import math

import bpy
from mathutils import Vector


PREFIX = 'J1·鹤琴 · '
SKIN = '书院 · 面砖与束柱'
MECH = '光伏阵列、风冷机组与线槽'
EXTERIOR = '主楼'
JOINT = '31 · 26  旧景接缝 · 主楼'
KEY = 'J1·鹤琴外观校核'


def _bounds(obj):
    pts = [obj.matrix_world @ Vector(p) for p in obj.bound_box]
    return tuple(func(p[j] for p in pts) for func in (min,max) for j in range(3))


def _close(actual, expected, tolerance):
    if abs(actual-expected)>tolerance:
        raise RuntimeError("The source building is no longer in its registered frame")


def _assert_outside(obj):
    names={c.name for c in obj.users_collection}
    if EXTERIOR not in names or not names.issubset({EXTERIOR,JOINT}):
        raise RuntimeError("Unexpected sharing of " + obj.name)
    if obj.hide_render or obj.hide_viewport:
        raise RuntimeError("Expected an active exterior object: " + obj.name)


def _project_uv(mesh,world):
    # Match the donor's metre-based texture coordinates on each face.
    layer=mesh.uv_layers.new(name="公制投影",do_init=False)
    z=Vector((0,0,1))
    rotation=world.to_3x3().inverted().transposed()
    verts=[world @ p.co for p in mesh.vertices]
    values=[]
    for face in mesh.polygons:
        n=(rotation @ face.normal).normalized()
        u=z.cross(n).normalized() if abs(n.z)<.99999 else Vector((1,0,0))
        v=n.cross(u).normalized()
        for j in face.vertices:
            values.extend((u.dot(verts[j]),v.dot(verts[j])))
    layer.data.foreach_set("uv",values)
    mesh.update()


class _Batch:
    """Solid details in world coordinates, linked at the original local pivot."""
    def __init__(self):
        self.v=[]
        self.f=[]
        self.m=[]
        self.smooth=[]
        self.materials=[]

    def face(self,indices,material,smooth=False):
        if not material:
            raise ValueError("Material could not be resolved")
        if material not in self.materials:
            self.materials.append(material)
        self.f.append(tuple(indices))
        self.m.append(self.materials.index(material))
        self.smooth.append(smooth)

    def from_source(self,src,map_point,skip=None):
        old=src.data
        new={}
        M=src.matrix_world
        for v in old.vertices:
            if skip and v.index in skip:
                continue
            new[v.index]=len(self.v)
            self.v.append(tuple(map_point(M @ v.co)))
        for poly in old.polygons:
            verts=poly.vertices[:]
            if not any(j in new for j in verts):
                continue
            if not all(j in new for j in verts):
                raise ValueError("A seam splits a source polygon")
            self.face([new[j] for j in verts],old.materials[poly.material_index],poly.use_smooth)

    def solid(self,lo,hi,material):
        p=len(self.v)
        self.v.extend(lo)
        self.v.extend(hi)
        self.face((p+3,p+2,p+1,p),material)
        self.face((p+4,p+5,p+6,p+7),material)
        for j in range(4):
            k=(j+1)%4
            self.face((p+j,p+k,p+k+4,p+j+4),material)

    def box(self,a,b,c,d,e,f,mat,slope=0.):
        if min(b-a,d-c,f-e)<.0002:
            raise ValueError("Empty prism")
        self.solid(*[[(a,c,z),(b,c,z),(b,d,z+slope),(a,d,z+slope)]
                     for z in (e,f)],mat)

    def brace(self,x,y1,z1,y2,z2,w,mat):
        v=Vector((0.,y2-y1,z2-z1)).normalized()
        a=Vector((w*.5,0,0))
        b=v.cross(a)
        self.solid(*[[Vector((x,y,z))+a*s+b*t for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
                     for y,z in ((y1,z1),(y2,z2))],mat)

    def close_returns(self, glazing=False):
        # The source uses one-sided awning glass and open-ended round rods.
        # Give the glass a thin inward return. Close each exposed rod end.
        edge={}
        for j,face in enumerate(self.f):
            for a,b in zip(face,face[1:]+face[:1]):
                if (b,a) in edge:
                    del edge[b,a]
                else:
                    edge[a,b]=j
        nxt={a:b for a,b in edge}
        while nxt:
            a=next(iter(nxt))
            idx=edge[a,nxt[a]]
            ring=[]
            p=a
            while p in nxt:
                ring.append(p)
                p=nxt.pop(p)
            if p!=a or len(ring)<3:
                raise ValueError("Unexpected open profile")
            mat=self.materials[self.m[idx]]
            if glazing:
                if len(ring)!=4:
                    raise ValueError("Unsupported glazing section")
                rear=list(range(len(self.v),len(self.v)+4))
                self.v.extend((self.v[i][0],self.v[i][1]+.007,self.v[i][2]) for i in ring)
                self.face(rear[::-1],mat)
                for i in range(4):
                    j=(i+1)%4
                    self.face((ring[j],ring[i],rear[i],rear[j]),mat)
            else:
                self.face(ring[::-1],mat)

    def link(self,label,ref):
        name=PREFIX+label
        inverse=ref.matrix_world.inverted()
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata([tuple(inverse @ Vector(p)) for p in self.v],[],self.f)
        for mat in self.materials:
            mesh.materials.append(mat)
        mesh.polygons.foreach_set("material_index",self.m)
        mesh.polygons.foreach_set("use_smooth",self.smooth)
        mesh.update()
        if mesh.validate(verbose=False,clean_customdata=False):
            raise RuntimeError("Geometry correction was required for " + name)
        if any(m.node_tree and any(n.type=='TEX_COORD' and n.outputs['UV'].is_linked
                                    for n in m.node_tree.nodes) for m in self.materials):
            _project_uv(mesh,ref.matrix_world)
        obj=bpy.data.objects.new(name,mesh)
        for c in ref.users_collection:
            c.objects.link(obj)
        obj.parent=ref.parent
        obj.matrix_parent_inverse=ref.matrix_parent_inverse.copy()
        obj.matrix_basis=ref.matrix_basis.copy()
        return obj


def _windows(col):
    south=[]
    rails=[]
    for ob in col.objects:
        if ob.type!='MESH' or not ob.name.startswith(('铝合金窗组','护栏.')):
            continue
        a,c,e,b,d,f=_bounds(ob)
        if d>211.1 or e<10.45:
            continue
        _assert_outside(ob)
        if ob.name.startswith('护栏.'):
            rails.append(ob)
        else:
            south.append((ob,(a,c,e,b,d,f)))
    rows={}
    for ob,B in south:
        a,c,e,b,d,f=B
        rows.setdefault(round(e,2),[]).append((ob,B))
    ordered=[sorted(rows[z],key=lambda u:u[1][0]) for z in sorted(rows)]
    if [len(line) for line in ordered]!=[12]*8+[14]*2 or len(rails)!=54:
        raise RuntimeError("South elevation window or guard register has changed")
    for row in ordered[:8]:
        for j in range(5):
            left,right=row[1+2*j][1],row[2+2*j][1]
            _close((left[0]+right[3])*.5,146.9827+8.147*(j-2),.03)
            _close(right[3]-left[0],6.157,.03)
    return ordered,rails


def _copy_window(target,item,xcenter,width,zlo,zhi,offset,split=None):
    # Keep the original glass, mullions, shades, subdivisions, and tilt geometry.
    obj,(a,c,e,b,d,f)=item
    def place(p):
        rel=(p.z-e)/(f-e)
        if split:
            u,v=split
            rel=(rel/u*v if rel<u else v+(rel-u)*(1.-v)/(1.-u))
        return (xcenter+(p.x-(a+b)/2)*width/(b-a),p.y+offset,zlo+rel*(zhi-zlo))
    target.from_source(obj,place)


def _guard(batch,left,right,y,z0,z1,count,mat):
    # Fine vertical pickets are visible through the lower portions of the bays.
    batch.box(left,right,y-.025,y+.025,z1-.05,z1,mat)
    batch.box(left,right,y-.019,y+.019,z0,z0+.039,mat)
    reach=210.167 if y<210.0 else 210.232
    for a,b in ((left-.052,left+.028),(right-.028,right+.052)):
        for z in (z0+.020,z1-.024):
            batch.box(a,b,y-.010,reach,z-.023,z+.023,mat)
    for i in range(count):
        x=left+.015+(right-left-.030)*i/(count-1)
        w=.015 if i in (0,count-1) else .008
        batch.box(x-w,x+w,y-.012,y+.012,z0+.032,z1-.038,mat)

def _front(skin,rows,rails):
    brick,sand,red,band,grout,white,stone,metal=skin.data.materials[:8]
    iron=rails[0].data.materials[0]
    frame,glass,trim=_Batch(),_Batch(),_Batch()
    replace=rails[:]
    center=(rows[0][5][1][0]+rows[0][6][1][3])*.5
    left,right=center-22.03,center+22.03
    bays=[]
    for j in range(5):
        a=rows[0][1+2*j][1][0]
        b=rows[0][2+2*j][1][3]
        bays.append((a,b,(a+b)*.5))
    # Coordinates of the original entrance cap in both versions of the lobby.
    # Preserve the entire lower fascia and the two independent 26 references.
    base=11.356
    frame.box(left,right,209.869,210.902,base,39.62,brick)
    for a,b in ((left,131.48),(162.49,right)):
        frame.box(a,b,209.57,210.871,10.60,base+.008,brick)
        frame.box(a,b,209.403,210.233,10.521,10.704,stone)
    for a,b in ((left,bays[0][0]),(bays[-1][1],right)):
        frame.box(a,b,209.57,209.906,base,39.62,brick)

    # The paired bays alternate a narrow lower sill and a wide upper apron.
    # Each opening retains its own source colors and partial awning panels.
    lower=(11.485,19.009,26.558,34.067)
    upper=(15.014,22.625,30.247,37.923)
    header=(17.187,24.797,32.432,39.329)
    for j,(a,b,x) in enumerate(bays):
        half=.315
        for k in range(4):
            z1=lower[k]
            z2=z1+2.185
            z3,z4=upper[k],header[k]
            # Side returns and inset jambs project out beyond the window glass.
            for edge in (a,b):
                frame.box(edge-.050,edge+.050,209.531,209.892,z1-.018,z4+.022,sand)
            frame.box(x-half,x+half,209.61,209.891,z1-.05,z4+.044,red)
            frame.box(a-.074,b+.074,209.342,209.914,z1-.167,z1+.008,stone)
            for start,end in ((a,x-half),(x+half,b)):
                frame.box(start,end,209.683,209.898,z2-.010,z3-.594,brick)
                frame.box(start,end,209.511,209.895,z3-.674,z3-.602,sand)
                frame.box(start,end,209.583,209.892,z4-.009,z4+.197,stone)
            frame.box(a-.044,b+.044,209.407,209.897,z3-.613,z3+.019,sand)
            for col,(u,v) in enumerate(((a+.034,x-half+.013),(x+half-.013,b-.034))):
                for q,(lo,hi) in enumerate(((z1,z2),(z3,z4))):
                    item=rows[2*k+q][2*j+1+col]
                    # The short openings directly under the stone band have
                    # no visible crossbar. Its return fits behind the head.
                    short=(k==3 and q==1)
                    _copy_window(glass,item,(u+v)/2,v-u,lo,hi+(.114 if short else 0.),
                                 -.931,(.72,.95) if short else None)
                    replace.append(item[0])

    # Four shallow vertical grooves stop at the double brick courses.
    for k,(z,top) in enumerate(zip(lower,header)):
        for j in range(4):
            a,b=bays[j][1],bays[j+1][0]
            mid=(a+b)/2
            frame.box(a,b,209.679,209.922,z-.171,top+.20,red)
            for l,r in ((a,mid-.116),(mid+.116,b)):
                frame.box(l,r,209.557,209.691,z-.167,top+.195,brick)
            for t in (mid-.098,mid+.098):
                frame.box(t-.022,t+.022,209.603,209.690,z-.161,top+.183,red)
        if k<3:
            ceil=lower[k+1]-.161
            frame.box(bays[0][0],bays[-1][1],209.579,209.886,top+.187,ceil,brick)
            mid=(top+.19+ceil)/2
            for dz in (-.244,.244):
                trim.box(left,right,209.54,209.615,mid+dz-.074,mid+dz+.074,band)
                for l,r in ((118.03,120.65),(124.04,left),(right,169.925),(173.32,175.935)):
                    trim.box(l,r,209.896,210.162,mid+dz-.074,mid+dz+.074,band)
    # Two shallow cornices and a projecting central fascia, visible on both
    # oblique approaches to the western corner of the southern elevation.
    for a,b in ((117.74,left),(right,176.22)):
        trim.box(a,b,209.89,210.243,39.571,39.726,stone)
        trim.box(a,b,209.91,210.096,40.873,41.019,stone)
        trim.box(a,b,209.886,210.093,41.171,41.39,stone)
    for over,y,low,high in ((.07,209.297,39.518,39.682),(.015,209.36,39.671,40.917),
                            (.06,209.307,40.908,41.051),(.01,209.354,41.039,41.162),
                            (.108,209.265,41.157,41.423)):
        trim.box(left-over,right+over,y,210.258,low,high,stone)
    for i in range(1,43):
        x=left+(right-left)*i/43
        trim.box(x-.005,x+.005,209.355,209.371,39.681,40.908,grout)
    # Shallow block reveals on the two upper floors. The west and east
    # jambs stay aligned with the original glass. Central six guards only.
    prior=117.983
    for i in range(15):
        end=rows[-1][i][1][0]-.017 if i<14 else 175.981
        trim.box(prior,end,210.033,210.402,41.469,47.769,stone)
        for j in range(1,9):
            u=41.47+j*.699
            trim.box(prior,end,210.028,210.042,u-.007,u+.007,grout)
        if i==14:
            break
        item=rows[-1][i]
        a,c,e,b,d,f=item[1]
        trim.box(a-.035,b+.035,210.054,210.398,f-.012,f+.171,stone)
        trim.box(a-.035,b+.035,210.034,210.411,e-.14,e+.008,stone)
        trim.box(a-.035,b+.035,210.108,210.405,43.841,e-.128,stone)
        _copy_window(glass,item,(a+b)/2,b-a,e,f,0.,(.742,.397))
        replace.append(item[0])
        prior=b+.017
        if 4<=i<10:
            _guard(trim,a+.015,b-.015,210.111,e+.013,e+.849,17,iron)
    for row in (1,2,3,6,7):
        for item in (rows[row][0],rows[row][-1]):
            a,c,e,b,d,f=item[1]
            _guard(trim,a+.028,b-.028,min(209.823,c-.041),e+.025,e+.820,26,iron)
    glass.close_returns(glazing=True)
    return frame,glass,trim,replace

def _equipment(mech):
    # Each old panel has one silicon face, four posts, a frame, and four
    # thin seams. Keep all other HVAC, parapet, and conduit geometry.
    silicon=mech.data.materials.find("光伏·硅蓝")
    if silicon<0 or len(mech.data.vertices)!=9920:
        raise RuntimeError("Roof equipment layout has changed")
    ids=[min(p.vertices) for p in mech.data.polygons if p.material_index==silicon]
    if sorted(ids)!=list(range(312,7873,76)):
        raise RuntimeError("Unexpected original panel grouping")
    excluded=set()
    for a in ids:
        excluded.update(range(a-40,a+36))
    equipment=_Batch()
    def remap(p):
        # The small front post previously passed through a panel.
        if 170.74<p.x<171.72 and 212.70<p.y<213.84:
            p.y-=1.71
        return p
    equipment.from_source(mech,remap,excluded)
    if len(equipment.v)!=2320 or len(equipment.f)!=1658:
        raise RuntimeError("Only the existing panel assembly can be replaced")
    equipment.close_returns()
    equipment.box(170.93,171.23,211.424,211.716,49.095,49.229,mech.data.materials[9])
    return equipment


def _solar(mech):
    frame,cell,bar,stone=mech.data.materials[6:10]
    plane=_Batch()
    supports=_Batch()
    pitch=1.03
    step=2.00
    # Approximation of the stepped outline and rack gaps seen from the
    # south-west. Adjacent blocks share the same pitch. Counts refer to the
    # model construction, not the installed electrical capacity.
    x0=154.27
    layouts=[(x0+pitch*6,212.06,13,2),(x0+pitch*6,216.13,13,2),
             (x0+pitch*6,220.20,13,2),(x0,224.27,19,2),
             (x0+.25,222.266,4,1),(155.46,212.06,3,2)]
    for x,y,n,k in layouts:
        L=n*pitch
        D=k*step
        def z(t):
            return 50.326+.091*t
        for j in range(k):
            lo,hi=j*step+.012,(j+1)*step-.012
            for i in range(n):
                l,r=x+i*pitch+.010,x+(i+1)*pitch-.010
                plane.box(l,r,y+lo,y+hi,z(lo)-.064,z(lo)-.007,frame,z(hi)-z(lo))
                plane.box(l+.019,r-.019,y+lo+.019,y+hi-.019,z(lo)-.010,z(lo),
                          cell,z(hi)-z(lo)-.00345)
                m=(lo+hi)*.5
                plane.box(l+.003,r-.003,y+m-.010,y+m+.010,z(m)-.013,z(m)+.004,bar,.00182)
                for frac in (.25,.50,.75):
                    s=l+(r-l)*frac
                    plane.box(s-.002,s+.002,y+lo+.021,y+hi-.021,z(lo)-.007,
                              z(lo)+.001,bar,z(hi)-z(lo)-.00382)
        # Braced support frames. Place the feet clear of the original
        # longitudinal pipe runs to the west of the larger panel array.
        rungs=max(1,math.ceil(L/3.42))
        for j in range(rungs+1):
            u=x+.218+(L-.436)*j/rungs
            if x<156.80 and 156.28<u<157.12:
                u=157.43
            supports.box(u-.039,u+.039,y+.067,y+D-.067,z(.067)-.220,
                         z(.067)-.135,frame,z(D-.067)-z(.067))
            for side in (0,1):
                t=.42 if side==0 else D-.42
                c=y+t
                height=z(t)-.171
                supports.box(u-.119,u+.119,c-.119,c+.119,49.097,49.231,stone)
                supports.box(u-.035,u+.035,c-.035,c+.035,49.218,height,frame)
                sign=1.-2.*side
                supports.brace(u,c,height-.40,c+.46*sign,z(t+.46*sign)-.171,.043,frame)
        for j in range(k):
            for t in (.355+j*step,1.645+j*step):
                supports.box(x+.031,x+L-.031,y+t-.042,y+t+.042,
                             z(t)-.153,z(t)-.047,frame)
    return plane,supports,layouts


def apply():
    """Fit the shared upper facade and roof to the unmodified building."""
    col=bpy.data.collections[EXTERIOR]
    if KEY in col:
        return json.loads(col[KEY])
    skin=bpy.data.objects[SKIN]
    mech=bpy.data.objects[MECH]
    for source in (skin,mech):
        _assert_outside(source)
    for a,b in zip(_bounds(skin),(117.497,209.911,9.795,176.468,238.280,48.844)):
        _close(a,b,.012)
    rows,rails=_windows(col)
    frame,glass,trim,replaced=_front(skin,rows,rails)
    equipment=_equipment(mech)
    plane,supports,layouts=_solar(mech)
    groups=[
        frame.link("五跨砖砌窗间墙",skin),
        glass.link("双窗与上层横档",skin),
        trim.link("凸出边框、浅色束柱与窗栏",skin),
        equipment.link("保留机房与管线",mech),
        plane.link("屋面阶梯光伏与独立小阵",mech),
        supports.link("光伏支架与支座",mech)
    ]
    for o in groups[:3]:
        o["外观依据"]="南面中段凸出，五跨双窗，两侧单窗和顶层中六窗见竖栏。原轴网和门厅不变。"
        o["几何精度"]="窗位沿用原轴线。窗深、腰线出挑和开启状态为近似。"
    for o in groups[3:]:
        o["外观依据"]="东侧主阵、靠北短翼及南檐小阵。机房和风冷机组沿用原景。"
        o["几何精度"]="按俯视影像估计台阶轮廓与分格。支架和片数是表现性近似。"
    for o in replaced+[mech]:
        o.hide_render=True
        o.hide_viewport=True
    report={
        "objects":[o.name for o in groups],
        "collections":sorted(c.name for c in skin.users_collection),
        "vertices":sum(len(o.data.vertices) for o in groups),
        "faces":sum(len(o.data.polygons) for o in groups),
        "paired_bays":5,
        "red_storeys":8,
        "top_bays_per_row":14,
        "inherited_glazing":len(replaced)-len(rails),
        "swapped_exterior_guards":len(rails),
        "top_guarded_from_west":[5,6,7,8,9,10],
        "south_fascia_step":.634,
        "separate_entrance_ceiling":11.355,
        "solar_groups":[[n,k] for x,y,n,k in layouts],
        "pv_blocks_for_display":sum(n*k for x,y,n,k in layouts),
        "kept_originals_hidden":len(replaced)+1
    }
    col[KEY]=json.dumps(report,ensure_ascii=False)
    return report
