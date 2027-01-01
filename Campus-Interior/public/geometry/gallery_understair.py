# SPDX-License-Identifier: GPL-3.0-or-later
"""The little return bed in the shade of the north-east stair, scene 31.

The two views of it are almost at right angles, V53 coming up the lane
and V37 looking back from the display windows. The round pier splits the
crown in the latter view. The dark area beyond is only partly visible.
Keep the door leaf from the source, with a return path to the side.
"""
from math import cos, sin, pi, tau
from mathutils import Vector
from random import Random

from kit import d, scene, Shape
from gallery_surface import PREFIX, stone
from gallery_east import frame, OLD_GLASS, STONE, SIDE, HEAD
from gallery_approach import CORNER, rim
from gallery_fittings import TAG
from gallery_hedge import _LEAF, _WOOD
from gallery_shrubs import Hedge, COLOURS
from survey_parts import require, section, tree

RECESS = '梯下门道与石柱脚'
BED = '梯下折边浅池和低石沿'
NOTES = 'V37 展窗回看，V53 从木廊沿园路抵达。低池在柱脚折向底层通道。门后不可见，沿用原门扇，门进深、石板和枝叶按近景推算。'
# x, v, elevation, half-width, half-depth, height, colour, sprays
SITES = (
    (-1.601,-2.417,.238,.621,.526,.934,'绿',7),
    (-1.012,-1.636,.237,.673,.562,.937,'绿',6),
    (-.973,-.462,.246,.678,.637,.898,'绿',7),
    (-1.04,.749,.244,.719,.627,1.101,'绿',8),
    (-1.635,.51,.242,.536,.414,.664,'黄',6),
    (-1.856,-.104,.238,.591,.32,.587,'绿',9),
    (-1.865,1.523,.24,.584,.416,.732,'红',6),
    (-1.158,1.776,.24,.703,.524,.534,'黄',7),
    (-.339,1.843,.245,.905,.831,2.254,'绿',9),
    (.788,1.924,.247,.927,.812,2.346,'绿',10),
    (1.013,1.491,.244,.567,.64,1.721,'绿',8),
    (-.877,2.743,.239,.637,.573,.658,'红',9),
    (-1.826,2.571,.238,.494,.349,.451,'黄',6),
    (.803,2.669,.246,.393,.425,.577,'绿',7),
    (-.461,2.307,.241,.367,.445,.614,'红',6),
    (-1.955,-2.938,.238,.584,.412,.511,'绿',8),
    (-1.825,-1.839,.239,.435,.431,.604,'绿',6),
    (-2.016,-1.091,.232,.427,.395,.591,'红',8),
    (-.479,.262,.244,.429,.582,.742,'绿',6),
    (-.218,-2.27,.245,.737,.732,.957,'绿',7),
    (-1.181,-1.771,.227,.466,.552,.625,'黄',6),
    (-1.983,.906,.234,.317,.463,.47,'黄',7),
    (-1.331,2.385,.244,.42,.337,.471,'黄',7),
    (-1.876,2.223,.243,.32,.294,.467,'绿',5),
)
SHRUB = '门下丛枝'



# A redundant sash in the old exterior overlaps the last narrow light.
EXTRA = '铝合金窗组.2493'
OUTER = '面园弧墙 · 高窗与收边'
SEAT = '29 舞台前平区与弧形梯席'
REAR = '29 面园后墙 · 七组高窗与窗间砖墙'
BASE = '合 · 扇形礼堂 · 放射状前缘'
BACK = TAG+'面园高窗与末跨下挂'
FLOOR = TAG+'原弧形座席及退入的末排板底'
ARC = TAG+'保留高窗与内退管脚'
CLEAR = 'V53 转过去能从挑檐下看见远处红篷。仅处理最后一跨台下和檐下，屋内台面、上窗和其余跨沿用原标高。'


def pocket():
    """Cut back only the plinth and the underside of the top step.

    No opening into the auditorium. The platform at this corner is
    3.416 m above datum. Its old 0.769 m underside and the low ends of
    the lining hid the whole bed in the reverse view. Keep the profiles
    on top of every riser and duplicate the shared meshes in 31 only.
    """
    from survey_parts import clone, on_master
    from gallery_east import INNER, SHELL
    from hall_current import OUTER as root
    sc = scene('31')
    require(len(sc.objects[EXTRA].data.vertices)==64 and EXTRA in scene('01').objects,
            'Unexpected leftover casement')
    arc = clone(OUTER,ARC)
    back = clone(REAR,BACK)
    row = clone(SEAT,FLOOR)
    on_master({EXTRA:None,OUTER:arc},local_roots=(root,))
    on_master({REAR:back,SEAT:row},source_scene='29')
    mx = frame().inverted()
    for ob,n in ((arc,1744),(back,976),(row,23866),(sc.objects[INNER],8824),
                 (sc.objects[SHELL],320),(sc.objects[BASE],1386)):
        require(len(ob.data.vertices)==n and list(ob.users_scene)==[sc],ob.name)
        if ob.data.users>1:
            ob.data=ob.data.copy()
        mat = mx@ob.matrix_world
        inv = mat.inverted()
        count = 0
        for i,a in enumerate(ob.data.vertices):
            if ob==row and not 22702<=i<23090:
                continue
            p = mat@a.co
            x,v,h = p.x,-p.y,p.z
            if h>2.85:
                continue
            if ob==back and i>=928:
                p.z = 2.947
            elif ob==row and 22787<=i<=22810:
                p.z = 2.949
            elif ob.name==SHELL and 160<=i<176:
                p.z = 2.929
            elif ob.name==INNER and i<16:
                p.z = 2.947
            elif ob.name==BASE and v> -3.506 and x< -1.52:
                p.x = .21+(x+2.4)*.69
            elif ob==arc and (1448<=i<1456 or 1504<=i<1512 or
                              1684<=i<1702 or 1720<=i<1728):
                p.z = 2.876+.124*h
            elif ob==arc and 1392<=i<1400 and v> -3.441:
                p.y = 3.441
            else:
                continue
            a.co = inv@p
            count += 1
        require(count>0,ob.name+' unchanged')
        ob.data.update()
        ob['檐下退让'] = count
        ob['内退说明'] = CLEAR
    # Two chords subdivide the 194-sided underside where the elevation
    # changes. Leaving a single twisted n-gon creates diagonal triangles
    # across the gap in the exported file.
    import bmesh
    bm = bmesh.new()
    try:
        bm.from_mesh(row.data)
        bm.verts.ensure_lookup_table()
        for j in (84,85):
            a,b = bm.verts[22702+j],bm.verts[22895-j]
            faces = [f for f in a.link_faces if b in f.verts and len(f.verts)>12]
            require(len(faces)==1,'Underside outline')
            bmesh.utils.face_split(faces[0],a,b)
        bm.to_mesh(row.data)
    finally:
        bm.free()
    row.data.update()



def aperture():
    from gallery_east import INNER, SHELL
    from gallery_cheek import DADO
    sc = scene('31')
    require(all(k not in sc.objects for k in (EXTRA,OUTER,REAR,SEAT)) and
            all(k in scene('01').objects for k in (EXTRA,OUTER))
            and all(k in scene(q).objects for q in ('29','33') for k in (REAR,SEAT)),
            'Recess original references')
    for name,old,q in ((FLOOR,SEAT,'29'),(BACK,REAR,'29'),(ARC,OUTER,'01')):
        ob,src = sc.objects[name],scene(q).objects[old]
        require(ob.data!=src.data and len(ob.data.vertices)==len(src.data.vertices)
                and list(ob.users_scene)==[sc],name)
        if name==FLOOR and ob.get('HZ2_座区'):
            from gallery_seats import check_floor
            check_floor()  # 逐顶点检查前排踏鼻和原板底退入量。
            continue
        changed = 0
        for a,b in zip(ob.data.vertices,src.data.vertices):
            if (a.co-b.co).length<.0001:
                continue
            require((src.matrix_world@b.co).z<1.2 and (ob.matrix_world@a.co).z<3.001,
                    'Moved top profile '+name)
            changed += 1
        require(changed==ob['檐下退让'] and changed>0,'Edited another course '+name)
    matter = [sc.objects[k] for k in (FLOOR,BACK,ARC,BASE,INNER,SHELL,TAG+RECESS,TAG+DADO)]
    cast = tree(matter,frame()).ray_cast
    count = 0
    for i in range(15):
        x = -1.497+i*.092
        for j in range(10):
            at = (x,3.112,.667+j*.199)
            p = cast(at,(0.,-1.,0.),6.568)[0]
            require(p is None,'Sealed soffit '+str((at,p)))
            top = cast((x,2.467+.046*j,1.871),(0.,0.,1.),1.32)[0]
            require(top is not None and 2.816<top.z<3.004,'Open soffit '+str((x,top)))
            count += 1
    return count


def reset(door):
    # The brick corner was set back by DELTA when the staircase was
    # re-fitted. Under the platform the old frame sat to the left of the
    # pillar in full view from the path. Align with the passage instead.
    require(door.name==OLD_GLASS and len(door.data.vertices)==224,
            'Door at foot of north stair')
    T = frame().inverted()@door.matrix_world
    inv = T.inverted()
    for i,p in enumerate(door.data.vertices):
        v = T@p.co
        if i<136:
            v.x += 1.584
            v.y -= .587
        elif 152<=i<216:
            # Close the pier shoe's small step within the planter.
            v.z = .158 if .2<v.z<.34 else v.z
        else:
            continue
        p.co = inv@v
    door.data.update()
    door['HZ2_依据'] = NOTES


def build(st):
    from lakeside import writer
    old = scene('31').objects[OLD_GLASS]
    pocket()
    reset(old)
    put = writer(st,frame())
    base = stone('底层门侧壁',(.154,.133,.119),.807,.293,.0019)
    dark = stone('门内黑石',(.041,.038,.041),.719,.215,.0013)
    edge = stone('柱侧旧条石',(.349,.307,.285),1.279,.184,.0018)
    damp = stone('浅池压暗',(.206,.171,.164),.864,.232,.0015)
    pavement = stone('梯下灰石板',(.178,.169,.164),1.378,.245,.00093)
    earth = stone('坡脚枯苔',(.069,.047,.017),.754,.407,.004)
    s = Shape()
    # The wall is continuous behind the closed door. The existing hall
    # footing rises 0.21 m above the path and ends at v=.517 m.
    # A three metre open recess behind the last buttress. The fascia
    # cantilevers out over the shrubs, with a narrow drop beam below.
    s.box(1.708,-.259,1.557,3.331,.598,2.893,base)
    s.box(1.708,-.564,.318,3.33,.043,.389,dark)
    s.box(.137,1.596,1.548,.266,3.958,2.953,base)
    s.box(-.953,3.563,1.548,2.018,.233,2.953,base)
    s.box(-.926,3.427,.413,1.927,.058,.406,dark)
    s.box(-.934,1.86,2.948,2.143,3.902,.186,base)
    s.box(-.549,-.261,2.893,1.242,.842,.196,base)
    s.box(-.991,.255,2.691,.181,3.535,.422,base)
    s.box(-1.094,.255,2.677,.034,3.491,.359,damp)
    s.box(.021,1.577,.309,.093,3.775,.252,dark)
    s.box(2.35,-.542,1.657,1.597,.065,2.691,dark)
    for i in range(4):
        z = .264+.616*i
        for k in range(3):
            s.box(.303+k*.498,-.56,z+.304,.493,.021,.604,base)
    # Two grey slabs split at the door. A darker return and a saw cut
    # turn into the brick recess beside the grille.
    for j in range(4):
        for i in range(2):
            x = 1.475+.494+i*.984
            v = .703+.351+j*.708
            s.box(x,-v,.232,.978,.702,.042,dark if j<3 else pavement)
    s.box(2.369,-.723,.255,1.632,.157,.032,edge)
    s.box(3.312,-2.076,.242,.178,2.91,.029,pavement)
    s.box(2.421,-3.539,.233,1.947,.044,.038,edge)
    # Horizontal circular joints in the granite cladding at the pier.
    for row in range(4):
        a = .276+row*.678
        b = a+.674
        for k in range(4):
            angles = [(k+(s+.003)/12.006)*pi*.5 for s in range(13)]
            ring = [(.073+cos(t)*r,-3.174+sin(t)*r)
                    for r in (.259,.244)
                    for t in (angles if r>.25 else reversed(angles))]
            section(s,ring,a,b,edge if (row+k)%3 else damp)
    put('弧路',RECESS,s,NOTES)

    g = Shape()
    # Complete the return to the pillar with individual mitred lengths.
    left = [CORNER,(-.929,3.404),(-.413,3.449),(.108,3.475),
            (.813,3.495),(1.431,3.501)]
    for (a,u),(b,v) in zip(left,left[1:]):
        section(g,[(a,-u),(a,-u+.098),(b-.003,-v+.098),
                   (b-.003,-v)],.128,.287,edge)
    # Join the curved apron and the existing sill with a lower tongue.
    section(g,[(CORNER[0],-CORNER[1]),(-1.331,-3.591),
               (-.024,-3.587),(.15,-3.401),(-.95,-3.268)],.092,.215,pavement)
    section(g,[(.212,-3.502),(1.48,-3.502),(1.48,-.511),
               (.212,-.511)],.113,.263,earth)
    section(g,[(-.108,-3.422),(.382,-3.422),(.382,-.395),
               (-.108,-.395)],.13,.261,earth)
    section(g,[(-1.498,-3.242),(-1.472,-3.337),
               (.085,-3.45),(.092,-3.228)],.13,.255,earth)
    for j in range(5):
        g.box(1.45,-.862-.585*j,.203,.094,.583,.176,edge)
    section(g,[(-2.473,3.436),(-2.465,.021),(.132,-.028),
               (.132,3.436)],.123,.247,earth)
    # A few chips and bark fragments on the soil below the canopy.
    rng = Random(28115)
    u = rng.uniform
    for _ in range(181):
        x,v = u(-2.31,1.339),u(-.601,3.36)
        if x>-.04 and v<.596 or x<rim(v)[0]+.14 or x<-.42 and v>3.235:
            continue
        r = u(.011,.047)
        footprint = [(x+r*cos(j*tau/5),-v+r*u(.63,.91)*sin(j*tau/5))
                     for j in range(5)]
        z = .26 if x>-.087 else .245
        section(g,footprint,z-.011,z+u(.003,.017),damp if rng.random()<.15 else earth)
    put('弧路',BED,g,NOTES)



class Fountain(Hedge):
    """Open stems carrying a broader, slightly domed crown under the stair."""
    def grow(self,rx,ry,rz):
        from gallery_hedge import _BASIC, _TIP, _radial
        h = 2.*rz
        _,density,red = self.habit
        rng = self.rng
        u = rng.uniform

        def point(a,span,rise):
            return Vector((rx*cos(a)*span,ry*sin(a)*span,h*rise))

        def leaflet(p,q,az,j):
            self.stem(p,q,.00203,.00074,4)
            n = 8 if red else 7
            for k in range(n):
                f = (k+u(.34,.91))/n
                a = az+2.3947*k+u(-.33,.33)
                angle = .34*f+u(-.49,.313)
                colour = rng.choice((3,5,7,7,8) if red else (0,1,2,3,4))
                if f>.69:
                    colour = rng.choice((4,6,7,8) if red else (3,4,5,6,6))
                self.blade(p.lerp(q,f),a,angle,colour,_TIP if j==0 else _BASIC)

        for i in range(11 if h>1.4 else 7):
            a = i*2.389+u(-.038,.073)
            gap = u(.528,.926) if i%4 else u(.051,.316)
            foot = point(a,u(.007,.087),-.031)
            crotch = point(a+u(-.423,.38),gap*u(.14,.354),u(.233,.437))
            joint = point(a+u(-.339,.346),gap*u(.412,.728),u(.46,.627))
            dia = u(.011,.023)
            self.stem(foot,crotch,dia,dia*.751,8)
            self.stem(crotch,joint,dia*.799,dia*.425,7)
            for j in range(5):
                az = a+u(-.121,.162)+(j-1.97)*.281
                branch = crotch.lerp(joint,(j+u(.1,.989))/5.)
                r = gap+u(-.071,.141)
                top = .998-.217*r*r+u(-.10,.057)
                elbow = point(az+.099,r*.928,top*u(.816,.931))
                tip = point(az,r,top)
                self.stem(branch,elbow,.0065,.0042,6)
                self.stem(elbow,tip,.0046,.0022,5)
                for m in range(9):
                    if rng.random()>density:
                        continue
                    bearing = m*2.393+u(-.15,.11)
                    start = elbow.lerp(tip,(m+u(.051,.991))/9.)
                    if m%5==1:
                        start = branch.lerp(elbow,u(.642,.962))
                    end = start+_radial(bearing)*u(.049,.14)+Vector((0.,0.,u(.023,.106)))
                    leaflet(start,end,bearing,m)
                    if m%4==2:
                        spur = end+_radial(bearing+.781)*.068+Vector((0.,0.,u(.006,.067)))
                        leaflet(end,spur,bearing+.741,m)


def shades(st):
    wood = d.materials[_WOOD]
    m = frame()
    for i,(x,v,z,rx,ry,h,c,n) in enumerate(SITES):
        leaves = [d.materials[_LEAF+label+str(j)] for label,j in COLOURS[c]]
        kind = Fountain if h>1.4 or i in (3,6,8,11) else Hedge
        plant = kind(6471+43*i,'紫叶' if c=='红' else '修剪',leaves,wood,
                      close=False)
        plant.habit = n,.943 if h>1. else .87,c=='红'
        site = (*tuple(m@Vector((x,-v,z))),rx,ry,h*.5,m.to_euler().z)
        data = plant.add(st,SHRUB+'%02d'%(i+1),site)
        d.objects[data['name']]['HZ2_依据'] = NOTES


def verify():
    sc = scene('31')
    M = frame()
    door,wall,soil = [sc.objects[k] for k in (OLD_GLASS,TAG+RECESS,TAG+BED)]
    shrubs = [sc.objects[PREFIX+SHRUB+'%02d'%(i+1)] for i in range(len(SITES))]
    require(all(list(o.users_scene)==[sc] and not o.hide_render for o in
                [door,wall,soil]+shrubs),'Recess leaks to another study')
    base = tree([door,wall,soil,sc.objects[TAG+STONE]]+shrubs,M)
    for i in range(4):
        for j in range(26):
            at = (1.866+i*.351,-1.024-j*.093,.711)
            p = base.ray_cast(at,(0.,0.,-1.),.65)[0]
            q = base.ray_cast(at,(0.,0.,1.),1.544)[0]
            require(p is not None and .234<p.z<.275 and q is None,
                    'Planting blocks door path '+str((at,p,q)))
    for v in (1.1,1.58,2.48):
        p = base.ray_cast((2.345,-2.514,v),(0.,1.,0.))[0]
        require(p and .6 < -p.y < .83,'Under-stair door')
    return dict(view_checks=aperture(),recess_checks=107,plants=len(shrubs),
                leaves=sum(o['HZ2_叶片数'] for o in shrubs))
