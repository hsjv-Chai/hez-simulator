# SPDX-License-Identifier: GPL-3.0-or-later
"""Two scale studies without a trustworthy world registration, retained in scene 40."""
import math
from math import sin, cos, pi
from kit import d, bpy, Shape, Vector, scene, activate, material
from garden_letters import GLYPHS

PREFIX='J1·待定位 | '
S='40'
STONE=PREFIX+'含英咀华 · 主石和两座垫石'
TEXT=PREFIX+'含英咀华 · 朱色字面'
BOARD=PREFIX+'木墙 · 横板与边柱'
HEADING=PREFIX+'木墙 · 学生活动风采'
SHELF=PREFIX+'木墙 · 左侧可见的书格'
SKY=PREFIX+'木墙 · 校园剪影和白字'
FRAMES=PREFIX+'木墙 · 浅木框与空白衬板'


def require(ok,what):
    if not ok:
        raise ValueError(what)


def inscription(g,word,x,z,pitch,w,h,back,front,tone):
    for j,c in enumerate(word):
        a=x+pitch*j
        for pts,outline,triangles in GLYPHS[c]:
            N=len(pts)
            coords=[(a+p*.001*w,z+q*.001*h) for p,q in pts]
            verts=[(u,f(u,v),v) for f in (back,front) for u,v in coords]
            faces=[(l,r,r+N,l+N) for l,r in outline]
            for i,k,l in triangles:
                faces.extend(((l,k,i),(i+N,k+N,l+N)))
            g.solid(verts,faces,tone)


def plane(x,z):
    return -.447 + (z-.77)*.12 + x*.009


def rounding(t,exp):
    return math.copysign(abs(t)**exp,t)


def granite(g,offset,radii,tone,phase,tablet=False):
    x0,y0,z0=offset
    width,depth,height=radii
    nu,nv=(104,48) if tablet else (40,18)
    verts=[]
    faces=[]
    for j in range(1,nv):
        t=-pi/2+pi*j/nv
        # Rounded, weathered granite. Multiple frequencies keep the point
        # distribution smooth at the shoulders and the visible flat surface.
        for i in range(nu):
            a=2*pi*i/nu
            rib=(.021*sin(3*a+.48+phase)*cos(2*t)+.013*cos(8*a+phase+2*t)
                 +.006*sin(11*a+17*t+phase)+.0035*sin(33*a-6*t))*cos(t)
            u=rounding(cos(a),.823)*rounding(cos(t),.826)*(1+rib)
            v=rounding(sin(a),.777)*rounding(cos(t),.753)*(1+rib*1.16)
            w=rounding(sin(t),.799)+.010*sin(5*a+7*t)*cos(t)
            x=x0+width*(u+.062*w)
            z=z0+height*(w+.055*u+.029*v)
            y=y0+depth*v
            if tablet:
                # Inscription plane intentionally shallow, never projected onto empty space.
                y=max(y,plane(x,z))
            verts.append((x,y,z))
            if j>1:
                lo=(j-2)*nu+i
                hi=(j-2)*nu+(i+1)%nu
                faces.append((lo,hi,hi+nu,lo+nu))
    end=len(verts)-nu
    faces+=[tuple(reversed(range(nu))),tuple(range(end,end+nu))]
    g.solid(verts,faces,tone,range(len(faces)))


def stone(ref):
    rock=Shape()
    ink=Shape()
    core=material(PREFIX+'细粒花岗石',(.247,.194,.164),.78)
    base=material(PREFIX+'石脚',(.195,.165,.142),.83)
    verm=material(PREFIX+'石上朱色',(.431,.033,.048),.58)
    granite(rock,(0,0,.763),(1.277,.666,.554),core,.1,True)
    granite(rock,(-.774,-.017,.151),(.423,.382,.205),base,1.71)
    granite(rock,(.884,.046,.221),(.434,.345,.268),base,3.86)
    def deep(u,v):
        return plane(u,v)+.005
    def face(u,v):
        return plane(u,v)-.0038
    inscription(ink,'含英咀华',-.415,.971,.359,.279,.284,deep,face,verm)
    obj=rock.finish(STONE,ref,(0,0,0))
    letters=ink.finish(TEXT,ref,(0,0,0))
    obj['HZ2_定位']='弧形步道旁，具体草地未确认。按局部坐标示意，不进校园道路。'
    letters['HZ2_范围']='四个朱字采用开源书体近似，未猜测小字和年份。'
    return [obj.name,letters.name]


def gallery(ref):
    wall,letters,frames = Shape(),Shape(),Shape()
    dark=material(PREFIX+'深木板',(.079,.041,.026),.53)
    wood=material(PREFIX+'木板暖色',(.101,.056,.029),.58)
    light=material(PREFIX+'浅木相框',(.663,.423,.221),.39)
    mat=material(PREFIX+'空白背衬',(.355,.35,.324),.83)
    ivory=material(PREFIX+'白色立体字',(.845,.833,.784),.46)
    ink=material(PREFIX+'红色标题',(.43,.027,.033),.43)
    x=4.206
    for j in range(18):
        wall.box(x,.024,.072+j*.144,2.202,.048,.142,(wood,dark,dark,wood,dark)[j%5])
    for side in (-1,1):
        wall.box(x+side*1.17,-.012,1.296,.151,.138,2.592,wood)
        wall.box(x+side*1.093,-.008,1.296,.021,.052,2.592,dark)
    centres=[]
    w,h=.316,.243
    for j,n in enumerate((2,3,6,5)):
        for i in range(n):
            cx=x+(i-(n-1)/2)*.331
            z=1.756-j*.276
            centres.append([cx,z])
            frames.box(cx,-.0075,z,w-.008,.018,h-.007,dark)
            frames.box(cx,-.017,z,w-.024,.005,h-.024,mat)
            for s in (-1,1):
                frames.box(cx+s*(w-.017)/2,-.022,z,.017,.029,h,light)
                frames.box(cx,-.022,z+s*(h-.017)/2,w-.034,.029,.017,light)
                frames.box(cx,-.037,z+s*(h-.009)/2,w-.033,.003,.004,light)
    inscription(letters,'学生活动',x-.825,2.149,.155,.151,.149,
                lambda u,v:.002,lambda u,v:-.025,ivory)
    inscription(letters,'学生活动',x-.825,2.149,.155,.131,.129,
                lambda u,v:-.024,lambda u,v:-.031,ink)
    inscription(letters,'风采',x-.127,2.189,.272,.253,.278,
                lambda u,v:.001,lambda u,v:-.026,ivory)
    # An earlier, wider view shows the lower plaque and two short shelf ends.
    # Only the portion next to the visible upright is known.
    shelf,sky=Shape(),Shape()
    teal=material(PREFIX+'下缘青色剪影',(.009,.134,.139),.48)
    paper=material(PREFIX+'书口',(.545,.509,.413),.86)
    for j in range(18):
        shelf.box(x-1.468,.024,.072+j*.144,.459,.048,.142,dark)
    for z in (.185,1.565):
        shelf.box(x-1.464,-.128,z,.44,.26,.034,dark)
        shelf.box(x-1.465,-.261,z-.011,.438,.009,.045,wood)
        pos=x-1.652
        for j in range(12 if z<.5 else 6):
            t=.019+.007*(1+cos(j*4.23))
            h=.253+.05*sin(2.1+j*.45)+.013*cos(2*j)
            deep=.183+.019*sin(3*j)
            shelf.box(pos,-.015-deep*.5,z+.017+h*.5,t,deep,h,paper)
            for side in (-1,1):
                shelf.box(pos+side*(t+.0012)*.5,-.016-deep*.5,z+.017+h*.5,
                          .0012,deep+.009,h+.003,(ivory,mat,wood)[j%3])
            pos+=t+.006
    edge=[(-.107,.251),(-.083,.227),(.756,.227),(.793,.245),(.801,.304),
          (.789,.338),(.762,.351),(.697,.351),(.697,.417),(.622,.417),
          (.622,.385),(.561,.385),(.561,.353),(.506,.353),(.506,.521),
          (.463,.545),(.427,.545),(.427,.487),(.387,.487),(.387,.472),
          (.338,.472),(.338,.545),(.303,.545),(.303,.618),(.256,.638),
          (.217,.620),(.217,.524),(.158,.524),(.158,.397),(.147,.397),
          (.147,.486),(.107,.486),(.107,.367),(.094,.367),(.094,.436),
          (.060,.441),(.021,.429),(.021,.343),(-.050,.343),(-.096,.331)]
    sky.shell(*[[(x+u,y,z)for u,z in edge]for y in (.002,-.021)],teal)
    inscription(sky,'青春炫彩点亮校园',x-.051,.29,.113,.086,.086,
                lambda u,v:-.020,lambda u,v:-.028,ivory)
    objects=[body.finish(label,ref,(x,0,0)) for body,label in
             ((wall,BOARD),(letters,HEADING),(frames,FRAMES),(shelf,SHELF),(sky,SKY))]
    objects[0]['HZ2_定位']='横板墙和书格按可见部分示意。木屋所在楼及朝向未定。'
    objects[2]['HZ2_范围']='由上至下两、三、六、五框。留素色内衬。'
    return [ob.name for ob in objects],centres


def apply():
    sc=d.scenes.new('40  待定位 · 含英咀华与木屋展墙')
    sc.use_fake_user=True
    sc.unit_settings.system='METRIC'
    sc['复原说明']='局部尺寸取自比例拟合。两处尚不能在校园中精确落位，在此并列以便核对，二者没有相邻关系。'
    sc['快捷操作']='1 题石，11 木屋展墙。只比较物体本身，原楼定位待确认。'
    group=d.collections.new('J1·局部待定位 · 题石与木屋')
    sc.collection.children.link(group)
    root=d.objects.new(PREFIX+'局部原点',None)
    root.empty_display_size=.08
    group.objects.link(root)
    activate(S)
    names=stone(root)
    panels,centres=gallery(root)
    for i,n in enumerate((STONE,BOARD)):
        title=PREFIX+'核对视角 '+str(i+1)
        cam=d.cameras.new(title)
        cam.lens=46
        cam.display_size=.176
        obj=d.objects.new(title,cam)
        group.objects.link(obj)
        target=(Vector((0,-.15,.725)),Vector((4.01,0,1.294)))[i]
        obj.location=target+Vector(((-1.136,-4.4,.62),(.31,-6.29,.122))[i])
        obj.rotation_euler=(target-obj.location).to_track_quat('-Z','Y').to_euler()
        marker=sc.timeline_markers.new(('题石','木屋活动墙')[i],frame=1+i*10)
        marker.camera=obj
        if not i:
            sc.camera=obj
    sc.frame_end=20
    sc.frame_set(1)
    bpy.context.view_layer.update()
    return dict(stone=names,wall=panels,centres=centres,registered=False)


def verify():
    from mathutils.bvhtree import BVHTree
    current=activate(S)
    for n in (STONE,TEXT,BOARD,HEADING,FRAMES,SHELF,SKY):
        o=d.objects[n]
        require(o in list(current.objects) and len(o.users_scene)==1,'Unexpected study in campus '+n)
        require(len(o.data.vertices)>90 and not o.hide_render, n)
    def tree(label):
        o=d.objects[label]
        return BVHTree.FromPolygons([o.matrix_world@p.co for p in o.data.vertices],
                                    [tuple(t.vertices) for t in o.data.loop_triangles],
                                    all_triangles=True)
    s=tree(STONE)
    hits=0
    for v in d.objects[TEXT].data.vertices:
        x,y,z=v.co
        if abs(y-plane(x,z)+.0038)>.0001:
            continue
        gap=s.ray_cast((x,y,z),(0,1,0),.008)[3]
        require(gap is not None and .002<gap<.006,('letter gap',x,y,z,gap))
        hits+=1
    require(hits>500,'Missing lettering')
    board=tree(BOARD)
    frames=tree(FRAMES)
    obj=d.objects[FRAMES]
    slot=obj.data.materials.find(PREFIX+'空白背衬')
    require(slot>=0,'Liner')
    lands=[]
    for f in obj.data.polygons:
        if f.material_index==slot and f.normal.y<-.9999:
            v=obj.matrix_world@f.center
            lands.append(v)
            require(board.ray_cast(v,(0,1,0),.025)[0] is not None,'Frame not backed')
    rows=sorted({round(v.z,3)for v in lands},reverse=True)
    counts=[sum(abs(v.z-z)<.001 for v in lands)for z in rows]
    require(counts==[2,3,6,5] and frames.overlap(board),'Panel rows')
    require(tree(SKY).overlap(board) and tree(SHELF).overlap(board),'Detached lower detail')
    require([m.frame for m in current.timeline_markers]==[1,11],'Study viewpoints')
    return dict(rays_to_engraving=hits,frames=len(lands),rows=counts,registered=False)
