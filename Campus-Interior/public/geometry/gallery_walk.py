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
from gallery_terrace import WEST, EAST, HIGH, LOW, COUNT, RISE, grade, lip, offset


def paths():
    from gallery_east import frame, path, Z
    arc = _Arc(d.objects[_DECK])
    from gallery_sweep import Road,point
    road = Road(arc)
    hall = frame()
    def wall(x,v,z=Z):
        return tuple(hall@Vector((x,-v,z)))
    gallery = [(-41.293,112.528,.903),(-41.38,114.307,.901),(-41.62,115.762,Z),
               (-42.267,117.056,Z),(-43.367,118.271,Z),(-43.83,119.094,Z),
               (-44.064,120.174,Z)]
    gallery += [point(arc,j/2,-1.97,Z) for j in range(69,5,-1)]
    gallery += [point(arc,2.,-2.337,Z),point(arc,.88,-2.853,Z),point(arc,0.,-3.013,Z),
                (-74.371,145.53,HIGH),(-76.86,145.74,HIGH),(-78.337,145.901,HIGH),
                (-80.921,145.477,HIGH)]
    square = [gallery[-1],(-83.924,144.833,HIGH),(-89.663,143.622,Z),(-94.,142.195,Z),
              (-97.367,142.49,Z),wall(10.852,2.879),wall(11.064,1.77),
              wall(10.926,.988),wall(9.292,.988)]
    stairs = path()
    drive = [(x,lip(x)-2.099,grade(x,lip(x)-2.099)) for x in np.linspace(-74.859,-88.77,55)]
    colonnade = [gallery[-1],(-82.192,144.38,HIGH),(-82.192,146.686,Z),
                 (-82.192,149.677,Z),(-94.03,149.704,Z),(-99.524,149.861,Z),
                 (-100.167,148.596,Z),(-100.167,144.012,Z),(-99.882,142.92,Z),square[5]]
    cases = [(-73.878,145.504,Z),(-76.974,145.69,HIGH),(-77.343,145.894,HIGH)]
    outside = [drive[0],(-74.475,140.217,LOW),(-73.731,139.609,LOW)]
    from gallery_bay import advance
    outside += [road.pos(i*.5,1.442+advance(i*.5)*.849,ROAD) for i in range(-1,82)]
    # The start and upper aisle stay fixed. Locate the intermediate gait
    # points on the same physical courses as before the north turn.
    from gallery_nosing import north_turn
    y = 112.528
    outside.append((-45.198,y,ROAD))
    outside.extend((x+north_turn(y),y,z) for x,z in (
        (-44.237,ROAD),(-43.495,ROAD),(-43.14,.376),(-42.804,.551),
        (-42.466,.726),(-42.031,.901)))
    outside.append(gallery[0])
    import gallery_trail
    west,pebbles = gallery_trail.paths()
    west += [(-74.574,138.712,LOW),(-75.4,139.527,LOW)]+ramp(-76.244)
    from gallery_drive import path_point
    spur = [(-44.16,107.85,ROAD),(-45.93,107.93,ROAD)]
    spur += [path_point(.093+.231*i) for i in range(41)]
    spur += [(-55.04,103.04,.195),(-55.60,102.9,.195)]
    arc_end = [(-44.46,112.528,ROAD),(-44.81,109.,ROAD),(-44.45,103.53,ROAD)]
    import gallery_crossing
    routes = dict(gallery=gallery,square=square,stairs=stairs,drive=drive,
                west_path=west,stone_fork=pebbles,side_path=spur,lower_end=arc_end,
                colonnade=colonnade,cases=cases,outside=outside)
    routes.update(gallery_crossing.routes())
    return routes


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
    y,d = lip(x),offset(x)
    return ([(x,u,grade(x,u)) for u in (y-2.099,y-(COUNT-.5)*d)]+
            [(x,y-(k-.5)*d,HIGH-k*RISE) for k in range(COUNT-1,-1,-1)]+[(x,y+.675,HIGH)])


def array(values,key,dtype):
    buf = np.empty((len(values),3),dtype=dtype)
    values.foreach_get(key,buf.ravel())
    return buf


def surface(bounds=None):
    """Trace vertical segments against all visible evaluated meshes.

    Index object bounds in XY, including the large slabs that span cells.
    Each unique mesh needs just one local BVH even when a branch occurs
    thousands of times. Transform both the ray and its length so that the
    hit order stays in metres under nonuniform instance scales.
    """
    from math import floor
    lo,hi = map(np.asarray,bounds or ((-107.,99.,-.58),(-38.,154.,6.)))
    sc = scene('31')
    deps = bpy.context.evaluated_depsgraph_get()
    active = {}
    buckets = {}
    def cells(a,b):
        return range(floor(a),floor(b)+1)
    for ob in sc.objects:
        if ob.type!='MESH' or ob.hide_render or not ob.visible_get():
            continue
        obj = ob.evaluated_get(deps)
        if not obj.data.polygons:
            continue
        mat = obj.matrix_world
        m = np.asarray(mat)
        corner = np.asarray(obj.bound_box) @ m[:3,:3].T+m[:3,3]
        a,b = corner.min(0)-.0001,corner.max(0)+.0001
        if (b<lo).any() or (a>hi).any():
            continue
        inv = mat.inverted_safe()
        vector = inv.to_3x3().col[2].copy()
        n = vector.length
        require(n>0.,'Zero vertical scale in '+ob.name)
        up = vector/n
        slot = active.setdefault(obj.data.as_pointer(),[None,ob])
        entry = (*a.tolist(),*b.tolist(),slot,ob.name,inv,up,-up,n)
        for i in cells(max(lo[0],a[0]),min(hi[0],b[0])):
            for j in cells(max(lo[1],a[1]),min(hi[1],b[1])):
                buckets.setdefault((i,j),[]).append(entry)
    def cast(x,y,z,up,distance):
        near = distance
        target = None
        start = Vector((x,y,z))
        out = z+up*distance
        z0,z1 = (z,out) if up>0. else (out,z)
        for x0,y0,l,x1,y1,h,slot,name,inv,v,w,n in buckets.get((floor(x),floor(y)),()):
            if x<x0 or x>x1 or y<y0 or y>y1 or z1<l or z0>h:
                continue
            if slot[0] is None:
                slot[0] = BVHTree.FromObject(slot[1],deps)
            p,_,_,d0 = slot[0].ray_cast(inv@start,v if up>0. else w,n*near)
            if p is not None:
                near = d0/n
                target = name
        return (z+up*near,target) if target is not None else (None,None)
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
    ways['crossing_back'] = ways['crossing'][::-1]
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
    ways.update({'fan_%02d'%i:ramp(x) for i,x in enumerate(np.linspace(WEST+2.132,EAST-.52,23))})
    from gallery_east import path as approach
    for j,v in enumerate((.453,.988,1.724,2.35,2.891)):
        route = approach(v)
        ways['side_%d'%j] = route
        ways['side_%d_back'%j] = route[::-1]
    from gallery_return import walk
    from gallery_south import routes
    for j,t in enumerate((.482,.734,1.,1.251,1.434)):
        route = walk(fan,t)
        ways['return_%d'%j] = route
        ways['return_%d_back'%j] = route[::-1]
    for key,route in routes().items():
        ways[key] = route
        ways[key+'_back'] = route[::-1]
    from gallery_approach import routes as garden
    for key,route in garden().items():
        ways[key] = route
        ways[key+'_back'] = route[::-1]
    from gallery_pergola import walk as pergola
    timber = [pergola(v) for v in (16.56,12.,8.,5.9,2.54,.72,.0,-.292,-.49,-1.14,-2.)]
    timber.extend([(-114.12,106.624,.21518),(-113.748,107.417,.21518)])
    timber.extend(ways['garden_walk_1'][:6])
    ways['pergola'] = timber
    ways['pergola_back'] = timber[::-1]
    from gallery_forecourt import routes as apron
    for key,route in apron().items():
        ways[key] = route
        ways[key+'_back'] = route[::-1]
    from gallery_wood import routes as wood
    from gallery_meadow import routes as meadow
    for key,route in {**wood(),**meadow()}.items():
        ways[key] = route
        ways[key+'_back'] = route[::-1]
    records = {}
    errors = []
    for name,path in ways.items():
        if name=='return_0':
            cast = surface(((-55.,77.,-.3),(-39.,94.,5.)))
        elif name=='south_main':
            cast = surface(((-135.,105.,-.6),(-113.,126.,8.1)))
        elif name=='garden_walk_0':
            cast = surface(((-121.,98.,-.6),(-82.,142.,5.2)))
        elif name=='pergola':
            cast = surface(((-122.,83.,-.6),(-103.,111.,5.2)))
        elif name=='timber_run':
            cast = surface(((-136.,53.,-.55),(-65.,108.,6.1)))
        elif name=='plaza':
            cast = surface(((-141.,96.,-.6),(-111.,121.,7.4)))
        step = .026 if name.startswith(('return_','south_','fan_','crossing','garden_walk','pergola','plaza','timber','stone_climb','pavilion_entry','lawn_')) else .064
        count,jump,failed = run(cast,path,interval=step)
        records[name] = (count,round(jump,4))
        if failed:
            errors.append((name,len(failed),failed[0]))
    require(not errors,'Lakeside path '+str(errors[:7]))
    return dict(samples=sum(c for c,_ in records.values()),routes=len(ways),
                highest_rise=max(j for _,j in records.values()),half_width=.29)
