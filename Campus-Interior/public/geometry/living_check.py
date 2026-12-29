"""Read back actual surfaces, including the existing r12 street on the campus."""
from math import ceil
from mathutils import Vector
from kit import bpy, d, scene, activate
from survey_parts import tree, check_views, require, place
import living_parts as parts
import living_shelter as shelter
import living_doors as doors
import dining_front as dining


def sample(cast, label, path, step=.137, radius=.285):
    """Three foot and head probes across the path, including every step."""
    count = 0
    last = None
    for a,b in zip(path,path[1:]):
        a,b = Vector(a),Vector(b)
        delta = b-a
        side = Vector((-delta.y,delta.x,0)).normalized()*radius
        n = max(1,ceil(delta.length/step))
        for j in range(n+1):
            centre = a.lerp(b,j/n)
            for s in (0,-1,1):
                p = centre+s*side
                floor = cast((p.x,p.y,p.z+.253),(0,0,-1),.486)
                require(floor is not None and abs(floor.z-p.z)<.19,
                        f'{label} missing surface at {p}: {floor}')
                if s==0:
                    require(last is None or abs(floor.z-last)<.187,
                            f'{label} discontinuity at {p}: {last} to {floor.z}')
                    last = floor.z
                hit = cast((p.x,p.y,floor.z+.034),(0,0,1),1.966)
                require(hit is None, f'{label} headroom at {p}: {hit}')
                count+=1
    return count


def check_entries():
    sc=activate('51')
    ident=place(0,0,0)
    base=tree(sc.objects,ident)
    def cast(pos,direction,length):
        return base.ray_cast(pos,direction,length)[0]
    z = parts.LANE_Z
    west,east = place(*doors.WEST),place(*doors.EAST)
    paths={}
    q = [(0,-6.986,z),(0,-2.623,z),(0,-2.589,z),
         (0,-2.501,z+.16),(0,-2.23,z+.16),(0,-2.03,doors.FLOOR),
         (0,-.64,doors.FLOOR),(-1.057,.218,doors.FLOOR),(-1.057,.753,doors.FLOOR)]
    for i,(x,start,s,h) in enumerate(doors.RUNS):
        q.append((x,start-s*.04,h))
        for j in range(doors.COUNT):
            q.append((x,start+s*(j+.5)*doors.GOING,h+(j+1)*doors.RISE))
        if i==0:
            q.extend([(x,doors.END+.612,doors.HALF),(doors.RUNS[1][0],doors.END+.612,doors.HALF)])
    q.extend([(.831,.516,doors.UPPER),(.05,-.166,doors.UPPER),(.05,-1.476,doors.UPPER)])
    paths['return_stairs']=sample(cast,'51 stairs',[west@Vector(v) for v in q],.092)
    right=[(0,-9.665,z),(0,-2.817,z)]
    for j in range(doors.DOOR_STEPS):
        right.append((0,-.698-(doors.DOOR_STEPS-j-.5)*.295,z+.15*(j+1)))
    right.append((0,-.339,doors.DOOR_Z))
    paths['side_door']=sample(cast,'51 facing door',[east@Vector(v) for v in right],.098)
    for i,(a,b) in enumerate(zip(parts.FLOWERS,parts.FLOWERS[1:])):
        x=(a+b)/2
        paths[f'lane_{i+1}'] = sample(cast,'51 planters',[
            (-77.071,197.622,z),(-77.011,216.296,z),(x,222.814,z),
            (x,226.113,z),(x,230.716,z)])
    # Nosing probes use the centre of the treads, independent of the approach.
    steps = 0
    for x,start,s,h in doors.RUNS:
        for i in range(doors.COUNT):
            p=west@Vector((x,start+s*(i+.44)*doors.GOING,h+(i+1)*doors.RISE))
            top=cast((p.x,p.y,p.z+.054),(0,0,-1),.076)
            require(top is not None and abs(top.z-p.z)<.003,'51 stair tread '+str(p))
            steps+=1
    front=place(*dining.ORIGIN)
    paths['measured_treads']=steps
    # Start at the open leaf of the straight entrance and walk north to the round steps.
    u=-3.729
    line=[(u,-4.262,z),(u,dining.EDGE-dining.TREADS*dining.RUN-.053,z)]
    for j in range(dining.TREADS):
        y=dining.EDGE-(dining.TREADS-j-.5)*dining.RUN
        p=front@Vector((u,y,z+(j+1)*dining.RISE))
        hit=cast((p.x,p.y,p.z+.048),(0,0,-1),.075)
        require(hit is not None and abs(hit.z-p.z)<.003,'51 straight step '+str(p))
        line.append((u,y,p.z))
    line.extend([(u,-1.726,dining.LEVEL),(u,.432,dining.LEVEL)])
    exterior=[front@Vector(v) for v in reversed(line)]
    exterior.extend([(-81.486,189.791,z),(-77.201,192.643,z),
                     (-77.086,203.872,z),(-77.119,210.115,z),(-81.483,210.115,z)])
    paths['between_entrances']=sample(cast,'51 two entrances',exterior,.074)
    paths['straight_steps']=dining.TREADS
    require(doors.WEST[1]>dining.ORIGIN[1],'51 recharge landing is north of dining hall door')
    return paths


def check_court():
    sc = activate('52')
    base=tree(sc.objects,place(*shelter.ORIGIN))
    def cast(pos,direction,length):
        return base.ray_cast(pos,direction,length)[0]
    z=parts.LANE_Z
    circuit=sample(cast,'52 pass around tables',[
        (0,-4.723,z),(-10.225,-1.286,z),(-10.225,4.044,z),(-16.53,7.68,z),
        (14.274,9.26,z),(10.36,4.953,z),(10.36,-2.253,z),(0,-4.723,z)])
    points=0
    for i in range(shelter.BAYS*3):
        x=(i-(shelter.BAYS*3-1)*.5)*shelter.TABLE_PITCH
        for dx,h in ((0,.764),(.683,.436),(-.683,.436)):
            pt=cast((x+dx,1.124,1.585),(0,0,-1),1.585)
            require(pt is not None and abs(pt.z-shelter.DECK-h)<.004,'52 table/seat')
            points+=1
    return {'around_shelters':circuit,'table_and_seat_tops':points}


def check_walk():
    sc=activate('31')
    deps=bpy.context.evaluated_depsgraph_get()
    def cast(pos,direction,length):
        ok,p,*_=sc.ray_cast(deps,pos,direction,distance=length)
        return p if ok else None
    x=sum(parts.FLOWERS[1:])*.5
    return sample(cast,'31 cross-campus walk',[
        (-14.1,192.55,.14),(-14.1,186.48,.05),(-43.17,186.405,.026),
        (-70.13,186.418,.046),(-77.151,186.53,.025),(-77.21,196.946,.01),
        (-77.148,215.026,.046),(x,223.225,.046),(x,227.493,.026)],.184)


def verify(full, views):
    for number, cameras in views.items():
        check_views(scene(number),parts.KEY,[k for k,*_ in cameras])
    def names(number,prefix):
        return {ob.name for ob in scene(number).objects
                if ob.type=='MESH' and ob.name.startswith(prefix)}
    yard=names('52',parts.COURT)
    require(yard and names('51',parts.COURT)==yard,'52 arbour link to 51')
    require(len([x for x in yard if '桌凳' in x])==3*shelter.BAYS,'52 table runs')
    result={'entries':check_entries(),'court':check_court(),'courtyard_meshes':len(yard)}
    if full:
        shared=names('31',parts.WAY)
        common=shared & names('51',parts.WAY)
        require(len(common)==13 and shared-common=={parts.WAY+'直阶玻璃横条'},'31 and 51 street')
        require({parts.WAY+'直阶挑台栏杆',parts.WAY+'挑台南端风机'}<=common,'31 rail and fans')
        require(not names('31',parts.COURT) and not names('01',parts.KEY),'No study in 31 or 01')
        require(all(not n.endswith(('楼梯','扶手','充值处','侧门')) for n in shared),'51 door leaked')
        require(len(names('31',parts.BOOTH))==10,'31 pavilion and displays')
        result['master_samples']=check_walk()
        result['linked_street_meshes']=len(common)
    return result
