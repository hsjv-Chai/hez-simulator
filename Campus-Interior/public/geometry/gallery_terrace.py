# SPDX-License-Identifier: GPL-3.0-or-later
"""The shallow fan between the two outdoor walks, only in the integrated scene."""
from math import pi
from mathutils import Matrix, Vector
from kit import Shape, scene
from survey_parts import beam, clone, cut_components, grain, require, section
from gallery_fittings import TAG, finish

RETURN = '音乐厅侧直廊 · 镂空横窗'
PAVING = '合 · 长廊出口 · 音乐厅侧石坪'
WEST,EAST = -89.54,-74.157
HIGH,LOW = .8816,.209
GOING = .354
RISE = (HIGH-LOW)/5
WINDOWS = ((143.735,143.451),(144.896,144.422))


def fit_window(p,old,new):
    y = new+.81*(p.y-old)
    p.x -= .055+.02594*(y-p.y)
    p.y = y
    p.z = 1.084+(p.z-.991)*1.142
    return p


# Old decorative instances in the middle of the photographed apron. Move these
# instances to the planted side, retaining their species and the original data.
VERGE = (
    ('香樟.059',(-87.029,138.868),(-85.2,131.2)),
    ('水杉.014',(-86.211,141.869),(-82.373,133.596)),
    ('灌木 · 桂.377',(-82.822,140.635),(-85.52,134.363)),
    ('灌木 · 桂.378',(-82.275,140.300),(-84.73,134.493)),
)


def old_edges():
    # 31 has its own copy of the hall paving, made in the initial join. 01 and
    # 29 do not share this object. Retain the full landing, joints and railing.
    sc = scene('31')
    ob = sc.objects[PAVING]
    require(list(ob.users_scene)==[sc] and len(ob.data.vertices)==2828,'Check the apron join')
    ob.data = ob.data.copy()
    ids = {i for p in ob.data.polygons if p.material_index==2 for i in p.vertices}
    require(ids==set(range(6))|set(range(16,50)),'New apron steps')
    # The two midrails belong to this original paving object. They must move
    # with the two window units or they hang at the previous frame positions.
    rails = {j for p in ob.data.polygons if p.material_index==3 for j in p.vertices}
    require(rails==set(range(441,457)),'New transoms on the apron')
    inv = ob.matrix_world.inverted()
    for i,j in enumerate(sorted(rails)):
        v = ob.data.vertices[j]
        p = ob.matrix_world@v.co
        # Relative height of the meeting rail in the lower lights.
        p = fit_window(p,*WINDOWS[i//8])
        p.z -= .449
        v.co = inv@p
    cut_components(ob,ids,2828)
    ob.data.materials[0] = sc.objects[RETURN].data.materials[0]
    ob['HZ2_外阶'] = '保留旧石坪边界。旧台口短阶改为照片可见的通长扇阶。'
    col = clone(RETURN,TAG+'直廊与展窗端柱')
    cut_components(col,range(288,352),352)
    # The central square support obscured the double case. Both side views
    # show a clear bay, with a square return to the left of the glazing.
    inv = col.matrix_world.inverted()
    for i in range(272,280):
        v = col.data.vertices[i]
        q = col.matrix_world@v.co
        require(abs(q.x+75.705)<.192 and abs(q.y-139.273)<.192,'Junction pier moved')
        v.co = inv@(q+Vector((-2.175,3.275,0)))
    # Return the end post behind the jamb so it cannot mask the doorway.
    for i in range(280,288):
        v = col.data.vertices[i]
        v.co = inv@(col.matrix_world@v.co+Vector((.042,.461,0)))
    col.data.update()
    swaps = {RETURN:col}
    for name,(x,y),(X,Y) in VERGE:
        ob = sc.objects[name]
        require((ob.matrix_world.translation.xy-Vector((x,y))).length<.003,name)
        tree = ob.copy()
        tree.name = TAG+'绿缘·'+name
        tree['HZ2_基准'] = name
        tree['HZ2_依据'] = '廊口至外梯一带是铺地和缓阶。沿用原种类，位置移至南侧绿化带，待复测。'
        mat = ob.matrix_world.copy()
        mat.translation += Vector((X-x,Y-y,0))
        tree.matrix_world = mat
        swaps[name] = tree
    # One low spray reached into the walk. Turn the existing tree in place
    # without changing its root position, mesh or scale.
    tree = sc.objects['水杉.019']
    pivot = tree.matrix_world.translation
    moved = tree.copy()
    moved.name = TAG+'绿缘·水杉.019'
    moved['HZ2_基准'] = tree.name
    moved['HZ2_依据'] = '原树根位置不动，转向使低枝避开步道。'
    moved.matrix_world = (Matrix.Translation(pivot) @ Matrix.Rotation(-pi/3,4,'Z')
                          @ Matrix.Translation(-pivot) @ tree.matrix_world)
    swaps[tree.name] = moved
    return swaps


def lip(x):
    # Original ends by the stair landing and return rail. A shallow arc in plan.
    t = (x-WEST)/(EAST-WEST)
    return 137.282+.488*t+9.56*t*(1-t)


def step_point(x,k):
    return (x,lip(x)-k*GOING,HIGH-k*RISE)


def build(put):
    deck = scene('01').objects[RETURN].data.materials[0]
    riser = finish('阶立面',(.431,.356,.299),.83)
    stone = finish('花岗岩面',(.57,.49,.392),.78)
    nose = finish('石阶圆口',(.653,.568,.481),.71)
    grout = finish('板缝',(.226,.183,.155),.83)
    drive = finish('园路',(.263,.249,.214),.82)
    grate = finish('铸铁',(.078,.068,.054),.47,.52)
    grain(stone,scale=135,depth=.00081,strength=.29)
    grain(drive,scale=103,depth=.0013,strength=.32)
    xs = [WEST+(EAST-WEST)*i/36 for i in range(37)]
    g = Shape()
    outline = [(x,lip(x)) for x in xs]+[(EAST,137.842),(-79.191,141.141),
              (-79.244,143.818),(-79.25,145.033),(-89.456,145.033)]
    section(g,outline,.04,HIGH-.046,riser)
    section(g,outline,HIGH-.047,HIGH,deck)
    # Follow the changing edge, stopping the joints before the original piers.
    for k,x in enumerate(xs[2:-3:3]):
        y = lip(x)
        far = min(144.983,140.844-(x+79.468)*.605 if x>-79.46 else 144.983)
        if far-y>.1:
            g.box(x,(y+far)*.5,HIGH,.006,far-y,.0016,grout)
    for y in (140.91,142.04,143.17,144.3):
        x0 = WEST+.0115*(y-137.282)
        x1 = -80.35+(145.08-y)*.218
        g.box((x0+x1)*.5,y,HIGH,x1-x0,.006,.0014,grout)
    put('扇阶','西端接直廊石坪',g,'展窗、外梯及门廊之间为连续石地，边界与分格沿基线估计。')
    g = Shape()
    for k in range(5):
        level = HIGH-k*RISE
        top = [(x,lip(x)-k*GOING) for x in xs]
        back = [(x,y+(GOING+.002 if k else .082)) for x,y in top]
        if k:
            section(g,top+back[::-1],.017,level-.034,riser)
            section(g,top+back[::-1],level-.035,level,stone)
        for j,((x,y),(u,v)) in enumerate(zip(top,top[1:])):
            beam(g,(x,y,level-.017),(u,v,level-.017),.021,.027,nose)
            if j and j%3==0 and k>0:
                g.box(x,y+.177,level,.005,.346,.0018,grout)
    put('扇阶','五级弧形石阶与压边',g,'从圆柱回栏及外梯两端数得五道高差，曲率、级宽及石缝据原有两端估计。')
    g = Shape()
    upper = [(x,lip(x)-4*GOING+.01) for x in xs]
    lower = [(x,lip(x)-4*GOING-1.525-1.207*(4*i*(36-i)/1296)) for i,x in enumerate(xs)]
    section(g,lower+upper[::-1],-.083,LOW,drive)
    put('扇阶','弧阶下园路接面',g)
    g = Shape()
    for x,w in ((-86.63,.29),(-77.478,.32)):
        y = lip(x)-4*GOING-.767
        g.box(x,y,LOW+.002,w,.437,.005,grate)
        for j in range(11):
            g.box(x,y+(j-5)*.037,LOW+.006,w-.022,.019,.006,grout)
        for sign in (-1,1):
            g.box(x+sign*w*.482,y,LOW+.006,.009,.433,.009,grate)
    put('扇阶','园路两处排水篦',g,'反向照片可见方形、长方形排水口，位置估算。')
