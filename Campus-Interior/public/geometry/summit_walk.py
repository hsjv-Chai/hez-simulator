# SPDX-License-Identifier: GPL-3.0-or-later
"""Floor, eye, knee and overhead walk tests, using the actual scene meshes."""
from math import ceil, hypot
from mathutils import Vector
from kit import scene, activate, bpy
from survey_parts import nearby, tree, require, check_views
from summit_parts import KEY, F4, BASE, TOP, MID1, MID2, NS, X0, X1, GO, UP, Y0, STONE, RISE
from summit_stone import RUNS
from summit_shell import M, THIRD, HALF, SHIFT, HOUSE, LOWER, BRICK, GLASS, STAIR, SOCKETS

def path(off,full):
    # Sample the flat landings as well as the centre of each tread. The
    # crown of the flexible guard is gathered in the default walk state.
    def walk(x,y,X,Y,z):
        count=max(1,ceil(hypot(X-x,Y-y)/.119))
        for j in range(count+1):
            yield x+(X-x)*j/count,y+(Y-y)*j/count,z
    if full:
        step=(1.713+1.676)/12
        y=-1.791+off
        # Include arrival from level 2 and the whole turn at level 3.
        near=-.438+off
        yield from walk(1.601,near,2.387+off,near,THIRD)
        yield from walk(2.387+off,near,2.387+off,y,THIRD)
        yield from walk(2.387+off,y,1.777,y,THIRD)
        for j in range(12):
            yield 1.713-(j+.5)*step,y,THIRD+(HALF-THIRD)*(j+1)/12
        x=-2.314+off
        yield from walk(-1.778,y,x,y,HALF)
        yy=SHIFT-.449+off
        yield from walk(x,y,x,yy,HALF)
        yield from walk(x,yy,-1.754,yy,HALF)
        for j in range(12):
            yield -1.676+(j+.5)*step,yy,HALF+(F4-HALF)*(j+1)/12
        yield from walk(1.772,yy,5.912+off,yy,F4)
        yield from walk(5.912+off,yy,5.912+off,1.623+off,F4)
    yield from walk(5.912+off,1.623+off,-32.133,1.623+off,F4)
    yield from walk(-32.133,1.623+off,2.164+off,1.623+off,F4)
    yield from walk(2.164+off,1.623+off,2.164+off,.863,F4)
    for k,(x,y,dx,dy,_,go,z) in enumerate(RUNS):
        for j in range(STONE[k]):
            u=(j+.5)*go
            yield x+u*dx-off*dy-(.147 if k==0 else 0),y+u*dy+off*dx,z+(j+1)*RISE
        a,b=(2.164 if k==0 else 2.311)+off,RUNS[1][1]-off
        if k==0:
            yield from walk(a,-1.585,a,b,MID1)
            yield from walk(a,b,1.648,b,MID1)
        elif k==1:
            yield from walk(-1.815,b,-a,b,MID2)
            yield from walk(-a,b,-a,-1.447,MID2)
    yield from walk(-a,.754,-a,Y0+off,BASE)
    yield from walk(-a,Y0+off,X0-.059,Y0+off,BASE)
    for j in range(NS):
        shift=.097*max(0.,(j-12)/4)
        yield X0+(j+.5)*GO,Y0+off-shift,BASE+(j+1)*UP
    yield from walk(X1+.073,Y0+off-.097,2.136+off,1.552+off,TOP)
    yield from walk(2.136+off,1.552+off,2.136+off,-1.4+off,TOP)
    yield from walk(2.136+off,-1.4+off,-2.064+off,-1.4+off,TOP)
    yield from walk(-2.064+off,-1.4+off,-2.064+off,1.412+off,TOP)
    yield from walk(-2.064+off,1.412+off,-1.418+off,1.412+off,TOP)

def verify(full):
    from summit_ink import PREFIX, SHEETS
    from summit_views import VIEWS
    original=bpy.context.scene
    try:
        room=activate('43')
        check_views(room,KEY,[q[2] for q in VIEWS])
        sc=activate('31') if full else room
        if full:
            check_views(sc,KEY,[q[3] for q in VIEWS])
            for n in (BRICK,GLASS,STAIR,LOWER,HOUSE,SOCKETS):
                require(n in scene('01').objects and n not in sc.objects,'Tower remnant '+n)
            require(all(o.name in sc.objects for o in room.objects),'Tower membership')
        from mathutils import Matrix
        for _,label,frm,big,c,r,focal,_ in VIEWS:
            cam=room.objects[KEY+'视角·'+label]
            pose=M@Matrix.Translation(c)@Matrix(r).transposed().to_4x4()@Matrix.Diagonal((1,-1,-1,1))
            require(max(abs(q)for row in (cam.matrix_world-pose)for q in row)<.000025 and
                    abs(cam.data.lens-focal)<.00007 and not cam.data.background_images,
                    'Camera or lens changed '+label)
            require(cam.data.sensor_fit=='HORIZONTAL' and abs(cam.data.sensor_width-36)<.001,
                    'Unexpected sensor '+label)
        ink=[o for o in room.objects if o.type=='MESH' and o.name.startswith(PREFIX)]
        require(len(ink)==len(SHEETS),'Missing pen layer')
        for obj in ink:
            require(len(obj.data.uv_layers)==2 and obj['覆盖片数']==len(obj.data.polygons),
                    'Incomplete UVs '+obj.name)
            im=[n.image for n in obj.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE']
            require(len(im)==1 and im[0].packed_file and im[0].size[0]>1024,
                    'Packed ink sheet '+obj.name)
        flap=room.objects[KEY+'出口活动网片']
        require(abs(flap.data.shape_keys.key_blocks['放下'].value)<1e-5,'Guard not gathered')
        items=nearby(sc,M,(-33.3,-3.09,8.30),(6.65,4.27,23.37))
        bvh=tree([o for o in items if not o.name.startswith(PREFIX)],M)
        mins,count,checks=3.,0,0
        for off in (-.221,-.115,0.,.115,.221):
            old=None
            for x,y,z in path(off,full):
                v=Vector((x,y,z))
                ground=bvh.ray_cast(v+Vector((0,0,.029)),Vector((0,0,-1)),.071)[0]
                require(ground and abs(ground.z-z)<.015,f'Tower floor {v} {ground}')
                ceiling=bvh.ray_cast(v+Vector((0,0,.026)),Vector((0,0,1)),3.)[0]
                if ceiling:
                    mins=min(mins,ceiling.z-z)
                    require(ceiling.z-z>=2.01,f'Tower overhead {v} {ceiling.z-z}')
                if old is not None:
                    r=v-old
                    if r.length>1e-5:
                        for h in (.371,.964,1.604,1.912):
                            blocked=bvh.ray_cast(old+Vector((0,0,h)),r.normalized(),r.length)[0]
                            require(not blocked,f'Tower section {v} {blocked}')
                            checks+=1
                count+=1
                old=v
        # Leading and trailing corners of 17 treads. An overhead bar
        # can easily slip through a centre-only test at a step transition.
        edges=0
        for j in range(NS):
            for delta in (.002,GO-.002):
                for off in (-.264,-.117,0.,.117,.264):
                    v=Vector((X0+j*GO+delta,Y0+off-.097*max(0.,(j-12)/4),BASE+(j+1)*UP))
                    q=bvh.ray_cast(v+Vector((0,0,.029)),Vector((0,0,-1)),.065)[0]
                    require(q and abs(q.z-v.z)<.014,f'Steel nosing {v} {q}')
                    h=bvh.ray_cast(v+Vector((0,0,.026)),Vector((0,0,1)),3.)[0]
                    if h:
                        mins=min(mins,h.z-v.z)
                        require(h.z-v.z>=2.01,f'Leading edge {v} {h.z-v.z}')
                    edges+=1
        return dict(probes=count,tread_edges=edges,section_rays=checks,stone_risers=list(STONE),
                    steel_plates=NS,upper_flights=1,ink_patches=sum(o['覆盖片数']for o in ink),
                    min_overhead_m=round(mins,3),top_m=TOP,panels=12,views=len(VIEWS))
    finally:
        bpy.context.window.scene=original
