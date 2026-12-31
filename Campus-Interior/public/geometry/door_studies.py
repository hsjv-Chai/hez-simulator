# SPDX-License-Identifier: GPL-3.0-or-later
"""Two unregistered teaching door studies, one per local origin in scene 41.

A is the observation-room door, right-hand hinges from the corridor.
B is the photographed upper part of a door and a pair of open transoms.
Their offsets on the study sheet have no geographic interpretation.
"""
from math import radians, hypot
from mathutils import Matrix
from kit import d, bpy, activate, material, Shape, Vector
from east_bays import check, span, METAL, GLASS, DARK

KEY='J6·门廊·'
A='西103·'
B='Ⅱ101·'
LEAF=A+'观察室门扇'
SASH=(B+'左亮窗',B+'右亮窗')
HINGES=((LEAF,(.602,.172,.012),-49.),(SASH[0],(19.414,.127,2.302),58.),
        (SASH[1],(20.586,.127,2.302),-58.))
WOOD,EDGE,TEAL,INK,PLASTER,GRAIN,MORTAR,TRIM,BRASS=(KEY+n for n in (
    '红褐门扇','深色门梃','墨绿牌','乳白字','上墙','磨石板','砖缝','格顶','黄铜'))
TERRA=tuple(KEY+'砖'+str(n)for n in range(4))

def palette():
    for k,rgb in [(WOOD,(.174,.045,.016)),(EDGE,(.092,.027,.012)),
                  (TEAL,(.009,.126,.088)),(INK,(.901,.906,.799)),
                  (PLASTER,(.755,.753,.680)),(GRAIN,(.565,.437,.277)),
                  (MORTAR,(.253,.208,.166)),(TRIM,(.415,.232,.103))]:
        material(k,rgb,.45)
    material(BRASS,(.574,.354,.12),.27,.64)
    for i,k in enumerate(TERRA):
        t=(.86,.965,1.,1.064)[i]
        material(k,(.55*t,.213*t,.105*t),.66)

def part(root,g,label,origin,angle=0.):
    obj=g.finish(KEY+label,root,origin)
    obj.parent=root
    obj.matrix_parent_inverse=root.matrix_world.inverted_safe()
    obj.matrix_basis=Matrix.Translation(origin)@Matrix.Rotation(radians(angle),4,'Z')
    obj['局部核对']='只在场景 41 中，A 与 B 各自独立。以照片比例估算尺寸。'
    if angle:
        obj['合页轴']='绕本地 Z 轴调整，0 度闭合'
        obj['试开角度']=angle
    return obj

# Original linework for the ten small raised characters. The paths below
# use a 10 by 10 drafting grid with positive vertical coordinates downward.
STROKES={
 '观':'1,2 4,2 3,6 1,9/1,4 4,8/5,6 5,1 9,1 9,6/7,2 7,5 6,7 4,9/7,6 7,9 9.5,9 9.5,7.5',
 '察':'4.6,.1 5.1,.9/.8,2.8 1,1.4 9,1.4 9,2.6/3,2 1.1,4/2.5,2.6 4.6,2.6 3.3,4.8 .4,6.4/2.5,3.4 3.6,4.1/1.4,4.3 2.5,5.2/5.2,2.5 6.9,4.9 9.7,6.2/6.5,2.8 8.8,2.8 7.2,4.7/3.9,5.5 6.2,5.5/1.7,6.8 8.4,6.8/5,6.8 5,9.4 3.9,9.4/3,7.6 1,9/7,7.6 9,9',
 '室':'4.7,.1 5.1,1.3/.8,3 1,1.5 9,1.5 9.2,3/2.1,3.2 8,3.2/4.1,3.2 2.3,5.3 7.9,5/6.4,4 8.6,5.8/5,5.4 5,9/2.1,7 7.9,7/.6,9 9.4,9',
 '教':'.8,2.2 4.4,2.2/2.7,.4 2.7,4/.4,4 5.4,4/5.2,1 3.4,3.7 .4,6.1/2,5.3 4.7,5.3 3.1,6.8 3.1,9.4 1.9,9.4/.4,7.8 5,7/7,.4 6.5,2.4 5.4,4.8/6.6,2.5 9.6,2.5/8.6,2.7 8.1,5.6 6.9,7.7 4.8,9.5/6.3,3.7 6.9,6.1 8,8 9.6,9.5',
 '学':'1.5,.7 2.7,2.5/4.3,.4 5.2,2.4/8.4,.4 7,2.6/.8,4.5 1,2.9 9,2.9 9.2,4.5/2.6,4.6 7.3,4.6 5,6.2 5,9.3 3.3,9.3/.4,6.8 9.6,6.8',
 '西':'.5,1 9.5,1/3.7,1 3.7,4.6 3.2,6 1.9,7/6.2,1 6.2,6.2 8.6,6.2/1.1,9.5 1.1,3.5 8.9,3.5 8.9,9.5/1.1,8.7 8.9,8.7',
 'Ⅱ':'2,1 8,1/3.5,1 3.5,9/6.5,1 6.5,9/2,9 8,9',
 '1':'3,2.6 5,1 5,9/3.3,9 6.7,9',
 '0':'4,1 6,1 7.6,2.4 7.6,7.6 6,9 4,9 2.4,7.6 2.4,2.4 4,1',
 '3':'2.3,1.8 3.6,1 6.1,1 7.6,2.6 7,4.3 5.7,4.9 4.2,4.9/5.7,4.9 7.6,6.2 7.6,7.7 6.1,9 3.7,9 2.1,8'
}

def lettering(g,word,x,y,z,size):
    widths=[(.76 if p.isdigit() else 1.11)*size for p in word]
    u=x-sum(widths)*.5
    for p,w in zip(word,widths):
        u+=w*.5
        for line in STROKES[p].split('/'):
            points=[tuple(map(float,s.split(','))) for s in line.split()]
            for (a,b),(c,e) in zip(points,points[1:]):
                dx,dz=(c-a),(b-e)
                t=.404/hypot(dx,dz)
                corners=[(a-dx*t*.60+dz*t,b+dz*t*.60+dx*t),
                         (c+dx*t*.60+dz*t,e-dz*t*.60+dx*t),
                         (c+dx*t*.60-dz*t,e-dz*t*.60-dx*t),
                         (a-dx*t*.60-dz*t,b+dz*t*.60-dx*t)]
                def side(dep):
                    return [(u+(h-5)*size*.1,dep,z+(5-v)*size*.1) for h,v in corners]
                g.shell(side(y+.00012),side(y-.00059),INK)
        u+=w*.5

def badge(g,word,x,y,z,w,h,font):
    g.box(x,y,z,w,.003,h,TEAL)
    lettering(g,word,x,y-.0015,z,font)

def jambs(g,x,base,top,wide):
    for m in (-1,1):
        g.box(x+m*(wide+.046),.052,(base+top)/2,.092,.287,top-base,EDGE)
        g.box(x+m*(wide+.069),-.095,(base+top)/2,.125,.032,top-base,WOOD)
    g.box(x,.052,2.256,wide*2,.285,.082,WOOD)
    g.box(x,.052,top-.043,wide*2,.285,.086,EDGE)

def observation(root):
    g=Shape()
    jambs(g,0,.0,2.888,.612)
    g.box(0,.12,2.554,1.146,.016,.434,GLASS)
    for m in (-1,1):
        g.box(.583*m,.121,2.55,.053,.071,.504,WOOD)
        g.box(.589*m,.073,2.589,.025,.024,.091,BRASS)
    for z in (2.325,2.774):
        g.box(0,.12,z,1.17,.069,.052,WOOD)
    badge(g,'教学西103',0,-.0915,2.256,.194,.039,.024)
    # Door hardware belongs to the leaf except for the three hinge pins.
    for z in (.233,1.51,1.998):
        g.rod((.602,.172,z-.056),(.602,.172,z+.056),.01,METAL,12)
        g.box(.612,.17,z,.023,.027,.078,METAL)
    part(root,g,A+'门框与上亮',(0,0,0))
    g=Shape()
    g.box(0,.147,1.111,1.195,.046,2.198,WOOD)
    g.box(-.595,.144,1.111,.011,.05,2.198,EDGE)
    g.box(-.511,.117,.983,.046,.019,.175,METAL)
    g.rod((-.511,.077,1.014),(-.511,.115,1.014),.012,METAL)
    g.rod((-.511,.077,1.014),(-.389,.077,1.014),.011,METAL,16)
    g.box(.028,.116,1.659,.468,.014,.301,EDGE)
    badge(g,'观察室',.028,.1075,1.659,.452,.284,.090)
    for z in (.233,1.51,1.998):
        g.box(.576,.164,z,.047,.022,.09,METAL)
    label,origin,ang=HINGES[0]
    part(root,g,label,origin,ang)
    return corridor(root)

def brick(g,a,b):
    # Lay stretchers in half bond, clipping the ends at jambs and reveals.
    span(g,a,-.044,0,b,.178,1.312,MORTAR)
    span(g,a,-.051,1.31,b,.179,3.395,PLASTER)
    span(g,a,-.064,0,b,-.039,.141,DARK)
    span(g,a,-.066,1.28,b,-.038,1.312,DARK)
    for j in range(16):
        x=a-(j%2)*.107
        while x<b:
            lo=max(a,x)+.0027
            hi=min(b,x+.214)-.0027
            if hi-lo>.009:
                n=(j*13+int((x+12)*14.4))%4
                span(g,lo,-.058,.143+j*.071,hi,-.042,.209+j*.071,TERRA[n])
            x+=.214

def corridor(root):
    g=Shape()
    # Only the visible approach to the next opening. Its room is unknown.
    brick(g,-2.13,-.704)
    brick(g,.704,4.405)
    brick(g,5.815,7.44)
    g.box(0,.033,3.141,1.408,.231,.507,PLASTER)
    g.box(5.11,.033,3.141,1.410,.231,.507,PLASTER)
    jambs(g,5.11,0,2.888,.613)
    for m in range(10):
        g.box(4.57+m*.12,.034,2.547,.023,.08,.496,WOOD)
    g.box(5.11,.128,2.547,1.215,.021,.509,GLASS)
    g.box(-1.023,-.065,1.431,.10,.038,.096,INK)
    for u in (-1.045,-1.001):
        g.box(u,-.088,1.43,.04,.01,.054,PLASTER)
    part(root,g,A+'砖裙与相邻开口',(0,0,0))
    g=Shape()
    span(g,-2.13,-2.47,-.135,7.44,.194,-.014,MORTAR)
    for j in range(16):
        for k in range(4):
            g.box(-1.831+j*.598,-.343-k*.525,-.008,.595,.522,.016,GRAIN)
    for y in (-.103,-2.345):
        g.box(2.655,y,.001,9.57,.169,.005,DARK)
    for x in (-1.99,3.046,7.286):
        g.box(x,-2.331,1.681,.284,.256,3.384,PLASTER)
        g.box(x,-2.331,.642,.299,.272,1.286,TERRA[1])
        g.box(x,-2.331,1.296,.311,.278,.03,DARK)
        g.box(x,-2.331,.063,.303,.279,.14,DARK)
    g.box(2.655,-1.26,3.419,9.57,2.435,.089,DARK)
    for j in range(119):
        g.box(-2.09+j*.0804,-1.251,3.352,.064,2.412,.05,TRIM)
    part(root,g,A+'外廊地坪和格顶',(0,0,0))
    return {'visible_openings':2,'assigned_rooms':1}

def transoms(root):
    g=Shape()
    jambs(g,20,1.445,2.903,.594)
    # Only the photographed head of this leaf. Leave the bottom unmodelled.
    g.box(20,.094,2.07,1.178,.047,.274,WOOD)
    for m in (-1,1):
        g.box(20+m*.475,.094,1.689,.228,.047,.488,WOOD)
        g.box(20+m*.362,.094,1.69,.026,.052,.49,EDGE)
    g.box(20,.094,1.693,.707,.009,.49,GLASS)
    g.box(20,.09,1.931,.747,.052,.026,EDGE)
    badge(g,'教学Ⅱ101',20,-.0916,2.256,.244,.046,.031)
    for _,(u,y,z),_ in HINGES[1:]:
        for h in (z+.071,z+.395):
            g.rod((u,y,h-.033),(u,y,h+.033),.009,BRASS,12)
    part(root,g,B+'门楣与观察窗上缘',(20,0,1.445))
    for label,(u,y,z),angle in HINGES[1:]:
        g=Shape()
        sign=1 if angle>0 else -1
        width=.577
        q=u+sign*.293
        for m in (-1,1):
            g.box(q+m*(width-.052)*.5,y-.023,z+.251,.052,.049,.502,WOOD)
            g.box(q,y-.023,z+.251+m*.226,width-.104,.049,.05,WOOD)
        g.box(q,y-.021,z+.251,width-.099,.009,.406,GLASS)
        for h in (.071,.395):
            g.box(u+.024*sign,y-.008,z+h,.036,.015,.059,BRASS)
        part(root,g,label,(u,y,z),angle)

def apply():
    sc=d.scenes.new('41  教学门廊 · 观察室与上亮窗')
    sc.use_fake_user=True
    sc.unit_settings.system='METRIC'
    sc['核对说明']='两个独立样件。教学西 103 与教学Ⅱ 101 的相邻房间、楼内朝向均待确认。'
    palette()
    roots=[]
    for prefix,x in ((A,0),(B,20)):
        c=d.collections.new('41 · '+prefix+'局部样件')
        sc.collection.children.link(c)
        root=d.objects.new(KEY+prefix+'局部原点',None)
        c.objects.link(root)
        root.location.x=x
        root.empty_display_size=.085
        roots.append(root)
    activate('41')
    report=observation(roots[0])
    transoms(roots[1])
    for frame,title,eye,at,lens in (
        (1,'教学西门廊',(-1.83,-1.76,1.605),(1.261,-.635,1.458),22),
        (11,'观察室',(.031,-3.17,1.53),(0,.061,1.509),19),
        (21,'教学Ⅱ门楣',(19.891,-1.931,1.738),(20,.111,2.214),25),
        (31,'亮窗合页',(20.967,1.328,2.683),(20.026,.105,2.518),32)):
        data=d.cameras.new(KEY+title)
        cam=d.objects.new(KEY+title,data)
        sc.collection.objects.link(cam)
        cam.data.lens=lens
        cam.data.display_size=.071
        cam.location=eye
        cam.rotation_euler=(Vector(at)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        sc.timeline_markers.new(title,frame=frame).camera=cam
        if frame==1:sc.camera=cam
    sc.frame_end=40
    sc.frame_set(1)
    bpy.context.view_layer.update()
    return dict(registered=False,observation=report,checks=verify())

def verify():
    from mathutils.bvhtree import BVHTree
    sc=activate('41')
    meshes=[o for o in sc.objects if o.type=='MESH']
    check(len(meshes)==7 and all(o.name.startswith(KEY) and len(o.users_scene)==1 and
          o.parent and not o.hide_render for o in meshes),'Door studies leaked or missing')
    check(sorted(m.frame for m in sc.timeline_markers if m.camera)==[1,11,21,31],'Door cameras')
    def surface(o):
        o.data.calc_loop_triangles()
        return BVHTree.FromPolygons([o.matrix_world@p.co for p in o.data.vertices],
               [tuple(t.vertices)for t in o.data.loop_triangles],all_triangles=True)
    trees={o.name:surface(o)for o in meshes}
    for n,p,a in HINGES:
        m=sc.objects[KEY+n].matrix_world
        check((m.translation-Vector(p)).length<.0001 and
              abs(m.to_euler().z-radians(a))<.0001,'Hinge '+n)
    check(not trees[KEY+SASH[0]].overlap(trees[KEY+SASH[1]]),'Meeting rails')
    # The wall has a real opening. Verify it independently from the leaf.
    count=0
    for x in (-.5,-.25,0,.25,.50):
        for z in (.16,.74,1.2,1.81,2.127):
            for name,t in trees.items():
                if name!=KEY+LEAF:
                    check(t.ray_cast((x,-1.,z),(0,1,0),1.7)[0] is None,('Blocked doorway',name))
            count+=1
    for y in (-1.78,-1.19,-.63):
        for i in range(115):
            x=-1.81+i*.078
            t=trees[KEY+A+'外廊地坪和格顶']
            check(t.ray_cast((x,y,.15),(0,0,-1),.205)[0] is not None,('Floor',x,y))
    return dict(keys=sorted(trees),clear_opening_samples=count,corridor_samples=345,
                shots=4,estimated_angles_deg=[v for _,_,v in HINGES])
