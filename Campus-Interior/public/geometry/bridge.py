# SPDX-License-Identifier: GPL-3.0-or-later
"""Photo-based stone bridge refinement for the shared outdoor collection.
Apply once after selecting scene 01. No file access and no import-time edits.
Coordinates in this module refer to the bridge axes, in metres.
"""
import math
import random
from mathutils import Matrix, Vector
import bpy


_TAG="hz2_joint130_bridge"
_VER="bridge-1"
_TITLE="刻字 11 · 淳佑桥 · "
_NAMES=("单孔石拱 · 拱腹与桥台","桥面 · 两侧石阶与收口",
        "花岗岩栏板 · 立柱、透隙、卷云抱鼓")
_TREES=("湖畔修剪花木.006","垂柳.001")
_PARENT="◎ 碎心湖 · 拱桥"
_PREFIX="J2·淳佑桥 · "
_LABELS=("两端石阶与侧石","草坡接卵石步道","石径卵石与草缝",
         "西北栏救生圈与系绳","东南栏内题","西北栏内题")
_CREST=1.6849
_RISE=.158
_TREAD=.392
_HALF=.6141
_TOE=_HALF+4*_TREAD
_FOOT=_CREST-5*_RISE
_DIST=7.90


def _basis(scene):
    # x points out through the panel called 东南栏. Positive y runs toward
    # the end by the arcaded corridor. The seat by the lake is on the -x bank.
    east=scene.objects[_TITLE+"东南栏"].matrix_world.translation
    west=scene.objects[_TITLE+"西北栏"].matrix_world.translation
    n=east-west
    if not 1.80<n.length<1.83 or not .899<n.normalized().x<.910:
        raise RuntimeError("桥向或比例已变化，请核对现有题名。")
    T=Matrix.Rotation(math.atan2(n.y,n.x),4,'Z')
    T.translation=.5*(east+west)
    T.translation.z=0.
    return T


def _groups(me):
    adj={v.index:set()for v in me.vertices}
    for e in me.edges:
        a,b=e.vertices
        adj[a].add(b)
        adj[b].add(a)
    while adj:
        ids=set()
        todo=[next(iter(adj))]
        while todo:
            v=todo.pop()
            if v in ids:
                continue
            ids.add(v)
            todo.extend(adj.pop(v)-ids)
        yield ids


def _revised(ob,inv,kind):
    """Keep original materials and UVs on the crown, inner rail bay and scrolls."""
    old=ob.data
    if len(old.vertices)!=(676,592,5152)[kind] or len(old.uv_layers)!=1:
        raise RuntimeError("原桥网格已变化 "+ob.name)
    to_local=inv@ob.matrix_world
    to_object=to_local.inverted()
    local=[to_local@v.co for v in old.vertices]
    revised=_PREFIX+("拱顶垫层","平台原石","单段斜栏及抱鼓")[kind]
    if kind==0:
        new=old.copy()
        new.name=revised
        count=0
        for v,p in zip(new.vertices,local):
            if p.z>1.59 and .605<abs(p.y)<.610:
                # Only the four upper bedding corners sit above the first
                # replacement tread. Leave arch faces and voussoirs intact.
                p.z=1.504
                v.co=to_object@p
                count+=1
        if count!=4:
            raise RuntimeError("拱顶接触点未匹配")
        new.update()
        return new
    slots={v:p.material_index for p in old.polygons for v in p.vertices}
    kept,shifted={},{}
    for ids in _groups(old):
        lo=min(abs(local[i].y) for i in ids)
        hi=max(abs(local[i].y) for i in ids)
        width=max(local[i].x for i in ids)-min(local[i].x for i in ids)
        slot=slots[next(iter(ids))]
        scroll=False
        if kind==1:
            if hi>.62:
                continue
        else:
            scroll=(slot==5 or (slot==3 and len(ids)==40) or
                    (slot==2 and lo>2.70))
            if not scroll and (hi>2. or (slot==3 and width<.08)):
                continue
        for i in ids:
            if scroll:
                p=local[i].copy()
                p.y-=math.copysign(1.0233,p.y)
                p.z+=.4605
                shifted[i]=tuple(to_object@p)
            kept[i]=None
    if kind==1 and len(kept)!=24:
        raise RuntimeError("平台原石未匹配")
    if kind==2 and len(shifted)!=4544:
        raise RuntimeError("抱鼓构件未匹配")
    order=sorted(kept)
    remap={old_i:new_i for new_i,old_i in enumerate(order)}
    points=[shifted.get(i,tuple(old.vertices[i].co)) for i in order]
    polys=[p for p in old.polygons if p.vertices[0] in remap]
    faces=[[remap[i]for i in p.vertices] for p in polys]
    new=bpy.data.meshes.new(revised)
    new.from_pydata(points,[],faces)
    for m in old.materials:
        new.materials.append(m)
    uv=old.uv_layers[0]
    uv2=new.uv_layers.new(name=uv.name)
    for a,b in zip(polys,new.polygons):
        b.material_index=a.material_index
        b.use_smooth=a.use_smooth
        for i,j in zip(a.loop_indices,b.loop_indices):
            uv2.uv[j].vector=uv.uv[i].vector
    new.update()
    if new.validate(verbose=False):
        raise RuntimeError("保留的栏板或平台网格校验失败")
    return new


def _material(name,color,rough=.79):
    key=_PREFIX+name
    m=bpy.data.materials.get(key)
    if m is not None:
        if m.get(_TAG)!=_VER:
            raise RuntimeError("已有同名材质 "+key)
        return m
    m=bpy.data.materials.new(key)
    m[_TAG]=_VER
    m.diffuse_color=(*color,1.)
    m.roughness=rough
    m.use_nodes=True
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(*color,1.)
    bs.inputs['Roughness'].default_value=rough
    return m


class _Mesh:
    def __init__(self):
        self.v=[]
        self.f=[]
        self.mat=[]
        self.smooth=[]
        self.slots=[]

    def add(self,vertices,faces,material,smooth=False):
        start=len(self.v)
        self.v.extend(vertices)
        for k,p in enumerate(faces):
            m=material[k] if isinstance(material,list) else material
            if m not in self.slots:
                self.slots.append(m)
            self.mat.append(self.slots.index(m))
            self.smooth.append(smooth[k] if isinstance(smooth,list) else smooth)
            self.f.append(tuple(start+i for i in p))

    def span(self,x0,x1,yz,m):
        q=list(yz)
        if sum(y*zz-yy*z for (y,z),(yy,zz) in zip(q,q[1:]+q[:1]))<0:
            q.reverse()
        n=len(q)
        pts=[(x,y,z) for x in (x0,x1) for y,z in q]
        faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        for i in range(n):
            j=(i+1)%n
            faces.append((i,j,j+n,i+n))
        self.add(pts,faces,m)

    def box(self,x0,x1,y0,y1,z0,z1,m):
        self.span(x0,x1,[(y0,z0),(y1,z0),(y1,z1),(y0,z1)],m)

    def emit(self,label,linked,parent,T,note):
        name=_PREFIX+label
        me=bpy.data.meshes.new(name)
        me.from_pydata(self.v,[],self.f)
        for m in self.slots:
            me.materials.append(m)
        me.polygons.foreach_set('material_index',self.mat)
        me.polygons.foreach_set('use_smooth',self.smooth)
        me.update()
        if me.validate(verbose=False):
            raise RuntimeError("网格不合规 "+name)
        ob=bpy.data.objects.new(name,me)
        for col in linked:
            col.objects.link(ob)
        ob.parent=parent
        ob.matrix_parent_inverse=parent.matrix_world.inverted_safe()
        ob.matrix_basis=T.copy()
        ob[_TAG]=_VER
        ob["复原依据"]=note
        return ob


def _steps():
    g=_Mesh()
    face=_material("石阶剁斧面",(.302,.286,.261),.86)
    lip=_material("天青石边",(.344,.327,.302),.76)
    bed=_material("压顶下垫石",(.191,.175,.157),.92)
    # Small granite aggregate in true local metres.
    nodes=face.node_tree.nodes
    link=face.node_tree.links.new
    bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    tex=nodes.new('ShaderNodeTexCoord')
    tex.location=(-1030,100)
    noise=nodes.new('ShaderNodeTexNoise')
    noise.location=(-800,100)
    noise.inputs['Scale'].default_value=213.
    noise.inputs['Detail'].default_value=2.0
    ramp=nodes.new('ShaderNodeValToRGB')
    ramp.location=(-488,250)
    for k,u,color in ((0,.32,(.191,.183,.163)),(1,.706,(.444,.416,.378))):
        ramp.color_ramp.elements[k].position=u
        ramp.color_ramp.elements[k].color=(*color,1.)
    bump=nodes.new('ShaderNodeBump')
    bump.location=(-466,53)
    bump.inputs['Distance'].default_value=.0018
    bump.inputs['Strength'].default_value=.238
    link(tex.outputs['Object'],noise.inputs['Vector'])
    link(noise.outputs['Fac'],ramp.inputs['Fac'])
    link(ramp.outputs['Color'],bs.inputs['Base Color'])
    link(noise.outputs['Fac'],bump.inputs['Height'])
    link(bump.outputs['Normal'],bs.inputs['Normal'])
    g.box(-.918,.918,-_HALF,_HALF,1.495,1.566,bed)
    for sign in (-1,1):
        # Four lower treads plus the edge of the original level crown.
        for k in range(4):
            a=_HALF+k*_TREAD
            b=a+_TREAD
            z=_CREST-(k+1)*_RISE
            g.span(-.740,.740,[(sign*y,h) for y,h in (
                (a,z-.218),(b,z-.218),(b,z-.009),
                (b-.003,z-.003),(b-.009,z),(a,z))],face)
        for side in (-1,1):
            x0,x1=sorted((.716*side,.958*side))
            a,b=.597,_TOE+.081
            z0,z1=1.707,1.033
            g.span(x0,x1,[(sign*y,z)for y,z in (
                (a,1.384),(b,.736),(b,z1-.061),(a,z0-.061))],bed)
            g.span(x0-.005,x1+.005,[(sign*y,z)for y,z in (
                (a,z0-.061),(b,z1-.061),(b,z1-.009),
                (b-.009,z1+.004),(a,z0))],lip)
    return g


def _ease(u):
    u=max(0.,min(1.,u))
    return u*u*(3-2*u)


def _path(s,sign):
    # Zero slope at the bridge and where the old stone path resumes.
    u=(s-_TOE)/(_DIST-_TOE)
    v=_ease(u)
    h=_FOOT-(_FOOT-.212)*v-.078*_ease((s-_DIST)/.36)
    run=max(0,s-4.)
    center=.009*_ease((s-_TOE)/2.)-(.0211 if sign>0 else .0159)*run*run
    inner=.657-.049*_ease((s-_TOE)/1.85)
    shoulder=inner+.104+.065*(1.-v)
    skirt=.891+.195*_ease((s-2.333)/.70)-.147*v
    side=.115+(h-.173)*(1.-_ease((s-2.40)/.54))
    edge=h-.034-.028*v
    return center,inner,shoulder,skirt,h,edge,min(side,edge-.008)


def _grade():
    g=_Mesh()
    turf=_material("草坡",(.112,.171,.056),.93)
    turf2=_material("坡肩",(.143,.193,.071),.93)
    earth=_material("覆土",(.101,.076,.048),.97)
    bed=_material("卵石嵌灰",(.221,.201,.167),.94)
    n=59
    for sign in (-1,1):
        pts,faces,mats=[],[],[]
        for j in range(n+1):
            s=_TOE+(_DIST+.36-_TOE)*j/n
            c,w,t,b,h,e,o=_path(s,sign)
            cross=[(-b,o),(-t,e),(-w,h-.015),(-w*.77,h-.006),
                   (0,h),(w*.77,h-.006),(w,h-.015),(t,e),(b,o),
                   (b,.044),(-b,.044)]
            pts.extend((c+x,s*sign,z)for x,z in cross)
        k=len(cross)
        faces.extend([tuple(reversed(range(k))),tuple(range(k*n,k*n+k))])
        mats.extend((earth,earth))
        for j in range(n):
            for a,m in enumerate((turf,turf2,bed,bed,bed,bed,turf2,turf,earth,earth,earth)):
                p=j*k+a
                q=j*k+(a+1)%k
                faces.append((p,q,q+k,p+k))
                mats.append(m)
        if sign<0:
            faces=[tuple(reversed(f))for f in faces]
        g.add(pts,faces,mats)
    return g


def _stones():
    g=_Mesh()
    rng=random.Random(130028)
    mats=[_material("溪卵"+str(i+1),c,.796)for i,c in enumerate((
        (.376,.334,.271),(.233,.221,.195),(.169,.159,.14),
        (.318,.298,.263),(.512,.459,.361),(.348,.342,.313)))]
    blade=[_material("沿阶草"+str(i+1),c,.862)for i,c in enumerate((
        (.139,.245,.046),(.081,.147,.036),(.211,.306,.074)))]
    def hn(s,x,sign):
        c,w,t,b,h,e,o=_path(s,sign)
        r=abs(x-c)
        if r>t:
            return e+(o-e)*(r-t)/(b-t)
        if r>w:
            return h-.015+(e-h+.015)*(r-w)/(t-w)
        if r>.77*w:
            return h-.006-.009*(r-.77*w)/(.23*w)
        return h-.006*r/(.77*w)
    for sign in (-1,1):
        for j in range(64):
            s=_TOE+.087+j*.0831
            c,w,*_=_path(s,sign)
            for k in range(12):
                y=s+rng.uniform(-.011,.011)
                x=c+(k-5.5+.215*(-1)**j)*2*w/12+rng.uniform(-.006,.006)
                a=rng.uniform(.038,.054)
                b=rng.uniform(.023,.038)
                h=rng.uniform(.0075,.015)
                yaw=rng.uniform(-.31,.31)
                pts=[]
                for layer in (0,1):
                    for q in range(7):
                        f=math.tau*q/7+.16*layer
                        r=rng.uniform(.894,1.047)*(.718 if layer else 1.)
                        u=a*r*math.cos(f)
                        v=b*r*math.sin(f)
                        px=x+u*math.cos(yaw)-v*math.sin(yaw)
                        py=sign*y+v*math.cos(yaw)+u*math.sin(yaw)
                        z=hn(abs(py),px,sign)
                        pts.append((px,py,z+(h if layer else -.008)))
                pts.append((x,sign*y,hn(y,x,sign)+h+.004))
                fs=[tuple(reversed(range(7)))]
                for q in range(7):
                    r=(q+1)%7
                    fs.extend(((q,r,r+7,q+7),(7+q,7+r,14)))
                g.add(pts,fs,rng.choice(mats),True)
        # Small isolated tufts in the grass joint and on both shoulders.
        for k in range(150):
            s=rng.uniform(_TOE+.018,_DIST-.512)
            c,w,t,b,h,e,o=_path(s,sign)
            side=rng.choice((-1.,1.))
            x=c+side*rng.uniform(w-.022,t-.018)
            if k<29:
                s=_TOE+rng.uniform(.009,.082)
                x=rng.uniform(-.675,.675)
            z=hn(s,x,sign)
            for blade_id in range(4):
                a=rng.uniform(0,math.tau)
                r=rng.uniform(.011,.043)
                height=rng.uniform(.029,.084)
                cx=x+rng.uniform(-.008,.008)
                cy=sign*s+rng.uniform(-.006,.006)
                q=[(cx+.005*math.cos(a+u*math.tau/3),
                    cy+.005*math.sin(a+u*math.tau/3),z-.016)for u in range(3)]
                q.append((cx+r*math.cos(a),cy+r*math.sin(a),z+height))
                g.add(q,[(0,2,1),(0,1,3),(1,2,3),(2,0,3)],rng.choice(blade))
    return g


def _tube(g,points,r,m,sides=7,sub=3):
    """Rounded, closed lanyard, with a parallel-transported ring of vertices."""
    q=[Vector(p) for p in points]
    path=[]
    for i,(b,c) in enumerate(zip(q,q[1:])):
        a=q[max(0,i-1)]
        d=q[min(len(q)-1,i+2)]
        for k in range(sub):
            t=k/sub
            path.append(.5*(2*b+t*(c-a)+t*t*(2*a-5*b+4*c-d)
                             +t*t*t*(-a+3*b-3*c+d)))
    path.append(q[-1])
    pts=[]
    fs=[tuple(reversed(range(sides)))]
    u=None
    for j,p in enumerate(path):
        d=(path[min(j+1,len(path)-1)]-path[max(j-1,0)]).normalized()
        u=d.orthogonal().normalized() if u is None else (u-u.dot(d)*d).normalized()
        v=d.cross(u)
        for k in range(sides):
            a=k*math.tau/sides
            pts.append(tuple(p+r*(math.cos(a)*u+math.sin(a)*v)))
        if j:
            for k in range(sides):
                a=(j-1)*sides+k
                b=(j-1)*sides+(k+1)%sides
                fs.append((a,b,b+sides,a+sides))
    fs.append(tuple(range(len(pts)-sides,len(pts))))
    g.add(pts,fs,m,True)


def _rescue():
    g=_Mesh()
    bright=_material("橙红浮圈",(.846,.064,.021),.497)
    strip=_material("反光带",(.809,.832,.803),.331)
    white=_material("白色抓索",(.781,.746,.656),.821)
    line=_material("暖色抛绳",(.778,.267,.084),.787)
    line2=_material("抛绳明股",(.876,.362,.136),.773)
    X,Y,Z=-1.062,1.362,1.581
    def torus(c,a,b,R,r,n,k,bands):
        a,b,c=Vector(a),Vector(b),Vector(c)
        w=a.cross(b)
        pts,fs,mats=[],[],[]
        for i in range(n):
            t=math.tau*i/n+.209
            v=math.cos(t)*a+math.sin(t)*b
            for j in range(k):
                p=math.tau*j/k
                pts.append(tuple(c+(R+r*math.cos(p))*v+r*math.sin(p)*w))
                h=(i+1)%n
                l=(j+1)%k
                fs.append((i*k+j,h*k+j,h*k+l,i*k+l))
                mats.append(strip if bands and (i+2)%24<4 else bright)
        g.add(pts,fs,mats,True)
    torus((X,Y,Z),(0,1,0),(0,0,1),.317,.073,96,14,True)
    # A small separate pull handle is visible INSIDE the same sloping panel.
    torus((-.668,1.411,1.793),(1,0,0),(0,0,1),.065,.0145,40,10,False)
    # Continuous white grab cord, resting on the four reflective wraps.
    for k in range(4):
        pts=[]
        for j in range(13):
            a=.209+(k+j/12)*math.pi/2
            r=.385+.019*math.sin(math.pi*j/12)
            pts.append((X-.020,Y+r*math.cos(a),Z+r*math.sin(a)-.013*math.sin(math.pi*j/12)))
        _tube(g,pts,.0064,white,7,1)
    # The actual sloping stone handrail spans x -0.912 to -0.780. The
    # haul line turns over it and drops through the clear slot below.
    def cap(t):
        return 2.508-.450*(t-.701)
    for k in range(5):
        t=1.341+.024*k
        h=cap(t)
        path=[(-1.125,t-.040,1.909),(-1.138,t-.016,1.963),
              (-.986,t,h-.028),(-.916,t,h+.008),
              (-.781,t,h+.009),(-.760,t,h-.046),
              (-.785,t,h-.131),(-.916,t,h-.143),
              (-.993,t,1.922),(-1.011,t-.010,1.831-.005*k),
              (-1.071,t-.023,1.806-.005*k),(-1.130,t-.041,1.840),
              (-1.125,t-.040,1.909)]
        _tube(g,path,.0082,line if k%2 else line2)
    _tube(g,[(-1.092,1.732,1.647),(-1.064,1.729,1.788),
             (-.962,1.658,1.979),(-.925,1.480,cap(1.480)+.009),
             (-.784,1.480,cap(1.480)+.009),(-.758,1.479,2.118),
             (-.746,1.488,2.095)],.0076,white)
    _tube(g,[(-.825,1.473,cap(1.473)+.012),(-.768,1.467,2.143),
             (-.701,1.432,1.981),(-.663,1.408,1.874),
             (-.662,1.423,1.846),(-.674,1.402,1.841),
             (-.669,1.391,1.866),(-.658,1.412,1.881),
             (-.708,1.455,1.884),(-.767,1.49,1.858)],.0056,line)
    return g


def _clear_verge(ob,inv,k):
    # The survey's shrub is centred in the path, while the approach photo
    # places it on the right bank. Keep the willow trunk and high crown fixed.
    source=ob.data
    if len(source.vertices)!=(10227,63316)[k] or source.shape_keys:
        raise RuntimeError("原桥边植被已有修订，请先核对。")
    to_local=inv@ob.matrix_world
    to_object=to_local.inverted()
    me=source.copy()
    me.name=_PREFIX+("引道东侧花木","通道上方柳梢")[k]
    moved=0
    for v in me.vertices:
        p=to_local@v.co
        if k==0:
            if not (-.45<p.x<.80 and -5.06<p.y<-3.85):
                raise RuntimeError("引道灌木位置已变。")
            p.x=.971+.582*(p.x-.178)
        else:
            s=-p.y
            if not (2.6<s<9.12 and -2.1<p.x<1.40 and p.z<3.6):
                continue
            c,_,_,_,h,_,_=_path(min(s,_DIST),-1)
            cap=h+2.655
            wt=(1.-_ease((abs(p.x-c)-.724)/.604))
            wt*=1.-_ease((s-8.25)/.87)
            if p.z>=cap or wt<=0.:
                continue
            p.z+=.84*wt*(cap-p.z)
        v.co=to_object@p
        moved+=1
    if not moved:
        raise RuntimeError("未找到引道遮挡。")
    me["局部调整顶点"]=moved
    me.update()
    return me


def _report(scene,again):
    obs=[scene.objects[_PREFIX+n]for n in _LABELS]
    if not all(o.get(_TAG)==_VER for o in obs):
        raise RuntimeError("备份或对照组件同名，请先核对。")
    return dict(objects=[o.name for o in obs],already_applied=again,
                vertices=sum(len(o.data.vertices) for o in obs),
                faces=sum(len(o.data.polygons) for o in obs),
                changed={n:scene.objects[n].data.name for n in _NAMES+_TREES},
                original={n:scene.objects[n]["原桥网格"] for n in _NAMES+_TREES},
                risers_per_end=5,treads_below_crown=4,run=_TREAD,rise=_RISE,
                foot_z=_FOOT,crest_z=_CREST,stair_width=1.422,
                ring_side="西北栏靠长廊端",ring_outer_diameter=.780,
                ring_count=1,pull_handle_count=1,reused_inner_titles=2)


def apply():
    scene=bpy.context.scene
    if not scene.name.startswith("01 "):
        raise ValueError("请在 01 室外场景中应用桥梁细化。")
    if _PREFIX+_LABELS[0] in scene.objects:
        return _report(scene,True)
    if any(bpy.data.objects.get(_PREFIX+n) for n in _LABELS):
        raise RuntimeError("桥面组件同名，请先核对。")
    T=_basis(scene)
    inv=T.inverted()
    parent=scene.objects[_PARENT]
    refs=[scene.objects[n]for n in _NAMES+_TREES]
    linked=tuple(refs[1].users_collection)
    old=[ob.data for ob in refs]
    alt=[_revised(ob,inv,k) for k,ob in enumerate(refs[:3])]
    alt.extend(_clear_verge(ob,inv,k) for k,ob in enumerate(refs[3:]))
    notes=(
        "两端各五道石级高差，原平台与拱腹保留，石阶进深按斜栏和桥头位置拟合。",
        "两端卵石引道在石级前渐升为草坡。高程沿原平台和既有步道拟合。",
        "石径铺卵石，沿肩布稀疏草缝。石子和植株的位置不是逐颗实测。",
        "坐像背景和两端近照交叉确认西北栏近长廊一侧。外侧一只带反光条救生圈，内侧有小拉环。")
    for k,build in enumerate((_steps,_grade,_stones,_rescue)):
        build().emit(_LABELS[k],linked,parent,T,notes[k])
    # Translate the opposite plate without mirroring the writing.
    for i,(which,sign) in enumerate((("西北栏",1),("东南栏",-1))):
        src=scene.objects[_TITLE+which]
        label=src.copy()
        label.name=_PREFIX+_LABELS[4+i]
        label[_TAG]=_VER
        label["复原依据"]="桥头近照能辨内侧题名，沿用原桥外侧同向字形。"
        for col in linked:
            col.objects.link(label)
        mat=src.matrix_world.copy()
        mat.translation+=T.to_3x3().col[0]*(sign*1.6926)
        label.matrix_world=mat
    for ob,new,src in zip(refs,alt,old):
        src.use_fake_user=True
        ob.data=new
        ob["原桥网格"]=src.name
        ob[_TAG]=_VER
    bpy.context.view_layer.update()
    return _report(scene,False)
