# SPDX-License-Identifier: GPL-3.0-or-later
"""Sample the actual surfaces in 31. The local viewer reuses these same route nodes."""
from math import ceil
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from kit import bpy, d, scene
from survey_parts import require
from lake_details import _Arc, _DECK
from gallery_path import ROAD
from gallery_terrace import WEST, EAST, HIGH, LOW, GOING, RISE, lip


def paths():
    from lakeside import hall_frame, Z
    arc = _Arc(d.objects[_DECK])
    hall = hall_frame()
    def wall(x,v,z=Z):
        return tuple(hall@Vector((x,-v,z)))
    gallery = [(-41.293,112.528,.903),(-41.38,114.307,.901),(-41.62,115.762,Z),
               (-42.267,117.056,Z),(-43.367,118.271,Z),(-43.83,119.094,Z),
               (-44.064,120.174,Z)]
    gallery += [arc.pos(j/2,-1.97,Z) for j in range(69,5,-1)]
    gallery += [arc.pos(2.,-2.198,Z),arc.pos(.88,-2.459,Z),arc.pos(0.,-2.551,Z),
                (-75.86,140.681,HIGH),(-78.612,141.525,HIGH),(-80.921,142.051,HIGH)]
    square = [gallery[-1],(-83.924,142.586,HIGH),(-89.663,142.633,Z),(-94.,142.195,Z),
              (-97.367,142.49,Z),wall(11.815,2.526),wall(11.674,1.363),
              wall(10.926,.988),wall(9.292,.988)]
    stairs = [square[-1]]
    for i in range(15):
        stairs.append(wall(8.932-.334875*i,.988,.8844+(3.44904-.8844)*i/15))
    stairs += [wall(3.941,.988,3.44904),wall(2.221,.988,3.44904)]
    drive = [(x,lip(x)-2.099,LOW) for x in np.linspace(-74.859,-88.77,55)]
    colonnade = [gallery[-1],(-81.726,144.38,HIGH),(-81.726,146.686,Z),
                 (-96.564,146.686,Z),(-100.167,146.592,Z),(-100.167,144.012,Z),
                 (-99.882,142.92,Z),square[5]]
    cases = [(-73.878,140.886,Z),(-76.974,141.32,HIGH),(-77.343,141.365,HIGH)]
    outside = [drive[0],(-74.475,136.014,LOW)]
    from gallery_bay import advance
    outside += [arc.pos(i*.5,1.346+advance(i*.5)*.893,ROAD) for i in range(-1,82)]
    # The start and upper aisle stay fixed. Locate the intermediate gait
    # points on the same physical courses as before the north turn.
    from gallery_nosing import north_turn
    y = 112.528
    outside.append((-45.198,y,ROAD))
    outside.extend((x+north_turn(y),y,z) for x,z in (
        (-44.237,ROAD),(-43.495,ROAD),(-43.14,.376),(-42.804,.551),
        (-42.466,.726),(-42.031,.901)))
    outside.append(gallery[0])
    west = [(-74.394,128.507,.195),(-74.733,130.103,.195),(-75.052,131.573,.195),
            (-75.423,133.069,.195),(-75.789,134.056,.195),(-76.166,135.341,LOW),
            (-76.179,135.85,LOW)]+ramp(-76.179)[1:]
    from gallery_drive import path_point
    spur = [(-44.16,107.85,ROAD),(-45.93,107.93,ROAD)]
    spur += [path_point(.093+.231*i) for i in range(41)]
    spur += [(-55.04,103.04,.195),(-55.60,102.9,.195)]
    arc_end = [(-44.46,112.528,ROAD),(-44.81,109.,ROAD),(-44.45,103.53,ROAD)]
    return dict(gallery=gallery,square=square,stairs=stairs,drive=drive,
                west_path=west,side_path=spur,lower_end=arc_end,
                colonnade=colonnade,cases=cases,outside=outside)


def loop():
    """Visit both ends and the upper landing, then circle back by the garden."""
    r = paths()
    x = -82.214
    going = r['gallery']+r['square'][1:]+r['stairs'][1:]
    back = r['stairs'][-2::-1]+r['square'][-2:0:-1]
    back += ramp(x)[::-1]+[p for p in reversed(r['drive']) if p[0]>x]
    return going+back+r['outside'][1:]


def ramp(x):
    """A walk up the fanned steps in the northward direction."""
    y = lip(x)
    return ([(x,y-2.099,LOW),(x,y-4.5*GOING,LOW)]+
            [(x,y-(k-.5)*GOING,HIGH-k*RISE) for k in range(4,-1,-1)]+[(x,y+.675,HIGH)])


def array(values,key,dtype):
    buf = np.empty((len(values),3),dtype=dtype)
    values.foreach_get(key,buf.ravel())
    return buf


def surface(bounds=None):
    """Build a small BVH from every visible mesh crossing the route bounds.

    Select intersecting triangle *bounds*, not just points inside the box.
    This includes the large campus slabs and any foliage or soffit in the way.
    """
    lo,hi = map(np.asarray,bounds or ((-104.,99.,-.58),(-38.,148.,6.)))
    sc = scene('31')
    deps = bpy.context.evaluated_depsgraph_get()
    vs,ts,keys = [],[],[]
    offset = 0
    for ob in sc.objects:
        if ob.type!='MESH' or ob.hide_render or not ob.visible_get():
            continue
        obj = ob.evaluated_get(deps)
        mat = np.asarray(obj.matrix_world)
        corner = np.asarray(obj.bound_box) @ mat[:3,:3].T+mat[:3,3]
        if (corner.max(0)<lo).any() or (corner.min(0)>hi).any():
            continue
        mesh = obj.data
        if not mesh.polygons:
            continue
        p = array(mesh.vertices,'co','f') @ mat[:3,:3].T+mat[:3,3]
        t = array(mesh.loop_triangles,'vertices','i')
        v = p[t]
        mask = ((v.max(1)>=lo)&(v.min(1)<=hi)).all(1)
        if not mask.any():
            continue
        unique,ids = np.unique(t[mask].ravel(),return_inverse=True)
        vs.append(p[unique])
        ts.append(ids.reshape(-1,3)+offset)
        keys.extend([ob.name]*int(mask.sum()))
        offset += len(unique)
    bvh = BVHTree.FromPolygons(np.vstack(vs).tolist(),np.vstack(ts).tolist(),all_triangles=True)
    def cast(x,y,z,up,distance):
        p,n,i,k = bvh.ray_cast((x,y,z),(0,0,up),distance)
        return (p.z,keys[i]) if p is not None else (None,None)
    return cast


def run(cast, path, width=.29, interval=.064):
    count = 0
    failures = []
    last = [None]*5
    largest = 0
    for a,b in zip(path,path[1:]):
        a,b = Vector(a),Vector(b)
        u = b-a
        n = max(1,ceil(u.length/interval))
        side = Vector((-u.y,u.x,0)).normalized()*width
        for j in range(n+1):
            c = a.lerp(b,j/n)
            for i,s in enumerate((0.,-1.,1.,-.5,.5)):
                x,y,z = c+s*side
                floor,obj = cast(x,y,z+.234,-1,.465)
                count += 1
                error = None
                if floor is None or abs(z-floor)>.188:
                    error = 'tread',floor,obj
                else:
                    jump = abs(last[i]-floor) if last[i] is not None and j>0 else 0.
                    largest = max(largest,jump)
                    if jump>.187:
                        error = 'riser',jump,obj
                    high,blocker = cast(x,y,floor+.029,1.,1.971)
                    if high is not None:
                        error = 'clearance',high,blocker
                last[i] = floor
                if error:
                    failures.append((round(x,3),round(y,3),round(z,3),*error))
    return count,largest,failures


def verify():
    cast = surface()
    ways = paths()
    ways['loop'] = loop()
    # Walk the run-out as well as the old central approach. Source x is
    # read at the actual start of each tread before the correction.
    from gallery_nosing import FAN,foot
    fan = scene('31').objects[FAN]
    vs = [foot(fan,i) for i in range(6,35)]
    for j,y in enumerate((103.976,105.151,106.751,108.23,111.21,113.58,114.304,
                          111.92,112.528,113.15)):
        x = float(np.interp(y,[p.y for p in vs[::-1]],[p.x for p in vs[::-1]]))
        if y>113.8:
            from gallery_surface import PREFIX
            shoulder = scene('31').objects[PREFIX+'廊口接弧阶的扇面收口']
            a,b = [foot(shoulder,i) for i in (4,7)]
            x = a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y)
        ways['teaching_%d'%j] = [(x-.804,y,ROAD),(x-.113,y,ROAD),
            (x+.148,y,.376),(x+.464,y,.551),(x+.788,y,.726),(x+1.146,y,.901),
            (-40.472,y,.901)]
    ways['bench'] = [(-43.63,119.48,.885),(-42.43,119.61,.885),
                     (-41.967,120.39,.885),(-41.548,122.894,.884),
                     (-40.074,122.903,.884),(-40.076,119.033,.884)]
    ways.update({'fan_%02d'%i:ramp(x) for i,x in enumerate(np.linspace(WEST+.52,EAST-.52,23))})
    from gallery_return import world, START, RUN, STEPS, joins
    low,high,end,_ = joins(fan)
    rise = (high-low)/STEPS
    # The older platform ends diagonally at the foot of the stair. Enter
    # through the wider outside half and return to centre on the low pad.
    flight = [(.427,.066),(.773,(.066+low)/2),(1.044,low),(1.378,low)]
    flight += [(START+(i+.5)*RUN,low+(i+1)*rise) for i in range(STEPS)]
    flight.append((end+.178,high))
    ways['return'] = [world(s,.853 if i<3 else .603,z) for i,(s,z) in enumerate(flight)]
    records = {}
    errors = []
    for name,path in ways.items():
        if name=='return':
            cast = surface(((-51.,80.,-.3),(-44.,87.,4.)))
        count,jump,failed = run(cast,path)
        records[name] = (count,round(jump,4))
        if failed:
            errors.append((name,len(failed),failed[0]))
    require(not errors,'Lakeside path '+str(errors[:7]))
    return dict(samples=sum(c for c,_ in records.values()),routes=len(ways),
                highest_rise=max(j for _,j in records.values()),half_width=.29)
