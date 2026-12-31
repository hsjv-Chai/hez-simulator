# SPDX-License-Identifier: GPL-3.0-or-later
"""Close the transverse slot at the top of the dining hall's east stair.

The complete and cutaway versions retain their own materials, collections and
transforms. Each replacement moves only the back face of the last tread.
Two narrow joints at the window and lintel are closed by separate pieces.
"""
import json

import bpy


SOURCE = '27 东门 · 门组和外廊'
PREFIX = 'J1·食堂东门 · '
KEY = 'J1·食堂末阶校核'
LAP = .001


def _locate(obj):
    """Identify the two adjoining horizontal surfaces in object-local metres."""
    mesh = obj.data
    tops = []
    for p in mesh.polygons:
        if p.normal.z < .999 or len(p.vertices) != 4:
            continue
        xyz = [mesh.vertices[i].co for i in p.vertices]
        x0, x1 = min(v.x for v in xyz), max(v.x for v in xyz)
        if x1 - x0 < 12:
            continue
        y0, y1 = min(v.y for v in xyz), max(v.y for v in xyz)
        tops.append((mesh.materials[p.material_index].name, x0, x1, y0, y1, p.center.z, p))
    steps = sorted((a for a in tops if a[0] == '室内 · 磨砂砖'), key=lambda a: a[5])
    slabs = [a for a in tops if a[0] == '室内 · 浅花岗石']
    if len(steps) != 3 or len(slabs) != 1:
        raise ValueError('Cannot identify the three east treads and landing')
    step, slab = steps[-1], slabs[0]
    gap = slab[3] - step[4]
    if not (.078 < gap < .085 and .004 < slab[5] - step[5] < .009
            and slab[1] < step[1] and step[2] < slab[2]):
        raise ValueError('East landing differs from the audited model')
    # Trace the edge from the top surface, independent of the mesh indices.
    edge = {i for i in step[6].vertices if abs(mesh.vertices[i].co.y - step[4]) < 1e-5}
    rear = [p for p in mesh.polygons if p.normal.y > .999 and edge.issubset(p.vertices)]
    if len(edge) != 2 or len(rear) != 1 or len(rear[0].vertices) != 4:
        raise ValueError('Unexpected back face of east stair')
    face = rear[0]
    if (face.material_index != step[6].material_index or
            any(abs(mesh.vertices[i].co.y - step[4]) > 1e-5 for i in face.vertices)):
        raise ValueError('Back of the top tread is not planar')
    return list(face.vertices), slab[3] + LAP, {
        'original_gap_m': round(gap, 6),
        'width_m': round(step[2] - step[1], 6),
        'retained_rise_m': round(slab[5] - step[5], 6),
        'underlap_m': LAP,
        'vertices_moved': len(face.vertices),
    }



POST = '27 白釉砖方柱 · 灰缝与扶角'
WINDOW = '27 白色窗框 · 低窗台与局部卷帘'
SEAM_KEY = 'J1·食堂侧窗校核'


def _faces(ref, ob):
    """Return original panel extents in the local basis of the door group."""
    if ob.parent != ref.parent:
        raise ValueError('The dining room has been regrouped')
    own = ref.matrix_parent_inverse @ ref.matrix_basis
    other = ob.matrix_parent_inverse @ ob.matrix_basis
    rel = own.inverted() @ other
    pts = [rel @ v.co for v in ob.data.vertices]
    for p in ob.data.polygons:
        v = [pts[i] for i in p.vertices]
        yield (ob.data.materials[p.material_index].name,
               *(fn(q[i] for q in v) for fn in (min, max) for i in range(3)))


def _north(ref, cut):
    """Trace the actual tile, column and sign edges without changing the jamb."""
    post = bpy.data.objects[('剖 · ' if cut else '') + POST]
    end, = [p for p in ref.data.polygons
            if p.normal.x > .999 and 7.48 < p.center.x < 7.50 and p.area > .17
            and ref.data.materials[p.material_index].name == '室内 · 米白铝']
    corners = [ref.data.vertices[j].co for j in end.vertices]
    start = end.center.x
    # A recessed, 4.5 mm aluminium cover on the inner lip clears the
    # existing overhead fixture. Do not extrude a solid over the fixture.
    y1 = max(c.y for c in corners) - .01025
    y0 = y1 - .0045
    panels = list(_faces(ref, ref))
    sill = max(z for m, a, b, c, x, y, z in panels
               if m == '室内 · 白灰' and x > 7.55 and z < .66)
    if cut:
        cap, = [p for p in ref.data.polygons
                if ref.data.materials[p.material_index].name == '室内 · 剖切线'
                and len(set(p.vertices).intersection(end.vertices)) == 2]
        # Use the donor's oblique cut plane for both sides of the trim.
        p, n = cap.center.copy(), cap.normal.copy()
        def top(x, y):
            return p.z - (n.x*(x-p.x) + n.y*(y-p.y))/n.z - .0003
        high = min(top(start, y0), top(start, y1)) - .003
    else:
        high = min(c for m, a, b, c, x, y, z in panels
                   if m == '室内 · 石色' and x > start and b < y0 and y > y1)
        def top(x, y):
            return high + .0002
    profiles = []
    for m, a, b, c, x, y, z in _faces(ref, post):
        if (start + .02 < a < start + .07 and x-a < .00005 and
                b <= y0 and y >= y1 and c < high and z > sill):
            profiles.append((a, max(sill, c), min(high, z)))
    levels = sorted({z for _, low, up in profiles for z in (low, up)})
    bands = []
    tails = []
    for z0, z1 in zip(levels, levels[1:]):
        h = (z0+z1)*.5
        xs = sorted({a for a, c, z in profiles if c <= h <= z})
        r = xs[0]
        # Two mortar joints cross behind the backing plate. The face plate
        # sits forward of the actual pier there. Seal the rear separately.
        if (len(xs) >= 3 and .0015 < z1-z0 < .0025 and xs[-1]-start > .066
                and xs[-1]-xs[-2] > .012 and not any(.046 < q-start < .048 for q in xs)):
            tails.append((xs[-2]-.0002, xs[-1]+.0002, z0-.0002, z1+.0002))
        if not bands or abs(r-bands[-1][0]) > .00001:
            bands.append((r, z0))
    gaps = [r-start for r, z in bands]
    if (not .027 < min(gaps) < .030 or not .046 < max(gaps) < .069
            or len(bands) < 10 or abs(levels[0]-sill) > .0001):
        raise ValueError('Unexpected dining-room column profile')
    # A submillimetre engagement ends inside the existing solid. The plate
    # narrows around the small wall signs and follows each recessed grout line.
    x0 = start-.0002
    line = [(x0, sill-.0002), (bands[0][0]+.0002, sill-.0002)]
    for i in range(1, len(bands)):
        z = bands[i][1]
        line.extend(((bands[i-1][0]+.0002, z), (bands[i][0]+.0002, z)))
    line.extend(((bands[-1][0]+.0002, None), (x0, None)))
    return line, y0, y1, top, '室内 · 米白铝', {
        'min_width_m': round(min(gaps), 6),
        'max_width_m': round(max(gaps), 6),
        'profile_bands': len(bands),
        'backing_joints': len(tails),
    }, tails


def _south(ref):
    """Close the narrow slot above the opposite end post up to the slab."""
    windows = bpy.data.objects[WINDOW]
    door = list(_faces(ref, ref))
    lhs = max(x for m,a,b,c,x,y,z in _faces(ref, windows)
              if m == '室内 · 白灰' and -7.51 < x < -7.50 and z > 3.95)
    rhs = min(a for m,a,b,c,x,y,z in door if m == '室内 · 石色' and a < -7.46)
    high = max(z for m,a,b,c,x,y,z in door if m == '室内 · 石色' and a < -7.46)
    low = max(z for m,a,b,c,x,y,z in door if m == '室内 · 廊柱' and a < -7.5)
    if not (.024 < rhs-lhs < .026 and .61 < high-low < .62):
        raise ValueError('Unexpected east lintel joint')
    line = [(lhs-.0002, low-.0002), (rhs+.0002, low-.0002),
            (rhs+.0002, None), (lhs-.0002, None)]
    return line, .0025, .179, lambda x, y: high+.0002, '室内 · 白灰', {
        'width_m': round(rhs-lhs, 6), 'height_m': round(high-low, 6),
    }, []

def _edge_object(ref, target, cut, package):
    line, y0, y1, top, material, report, tails = package
    n = len(line)
    vs = [(x, y, z if z is not None else top(x,y))
          for y in (y0,y1) for x,z in line]
    fs = [tuple(range(n)), tuple(reversed(range(n, 2*n)))]
    for j in range(n):
        k = (j+1) % n
        fs.append((j, j+n, k+n, k))
    for a,b,c,d in tails:
        i = len(vs)
        vs.extend((x,y,z) for y in (y0,y1) for x,z in ((a,c),(b,c),(b,d),(a,d)))
        fs.extend([(i,i+1,i+2,i+3),(i+7,i+6,i+5,i+4)])
        for j in range(4):
            k = (j+1) % 4
            fs.append((i+j, i+j+4, i+k+4, i+k))
    mesh = bpy.data.meshes.new(target)
    mesh.from_pydata(vs, [], fs)
    mesh.materials.append(ref.data.materials[material])
    if cut:
        mesh.materials.append(ref.data.materials['室内 · 剖切线'])
        mesh.polygons[n].material_index = 1
    mesh.update()
    if mesh.validate(verbose=False):
        raise ValueError('Invalid dining-room seam')
    obj = bpy.data.objects.new(target, mesh)
    obj.parent = ref.parent
    obj.matrix_parent_inverse = ref.matrix_parent_inverse.copy()
    obj.matrix_basis = ref.matrix_basis.copy()
    for c in ref.users_collection:
        c.objects.link(obj)
    report['object'] = obj.name
    obj[SEAM_KEY] = json.dumps(report, ensure_ascii=False)
    return report


def _joints(variants):
    joints = {}
    for label, name, suffix in variants:
        ref = bpy.data.objects.get(name)
        if not ref:
            continue
        cut = label == '32'
        for edge in (['北侧窗框收边'] if cut else ['北侧窗框收边', '南端门楣收边']):
            target = PREFIX + ('剖面' if cut else '') + edge
            prior = bpy.data.objects.get(target)
            if prior:
                joints[target] = json.loads(prior[SEAM_KEY])
            else:
                shape = _north(ref, cut) if edge.startswith('北') else _south(ref)
                joints[target] = _edge_object(ref, target, cut, shape)
    return joints


def apply():
    """Repair present variants. Scene 31 references the same mesh as scene 27."""
    variants = [('27', SOURCE, '末阶接平台'), ('32', '剖 · ' + SOURCE, '剖面末阶接平台')]
    changes = {}
    planned = []
    for label, name, suffix in variants:
        source = bpy.data.objects.get(name)
        if not source:
            continue
        target = PREFIX + suffix
        prior = bpy.data.objects.get(target)
        if prior:
            if KEY not in prior:
                raise ValueError('Existing object conflicts with east stair repair')
            changes[label] = json.loads(prior[KEY])
            continue
        if not source.users_collection or source.hide_viewport or source.hide_render:
            raise ValueError('East stair source is already disabled')
        planned.append((label, source, target, _locate(source)))
    for label, source, target, (corners, y, report) in planned:
        obj = source.copy()
        obj.name = target
        obj.data = source.data.copy()
        obj.data.name = target
        for i in corners:
            obj.data.vertices[i].co.y = y
        obj.data.update()
        for c in source.users_collection:
            c.objects.link(obj)
        report['object'] = obj.name
        obj[KEY] = json.dumps(report, ensure_ascii=False)
        obj['范围'] = '只延长最上一级踏步背面至平台下方，原门组、踏面标高及防滑条原位保留。'
        source.hide_viewport = True
        source.hide_render = True
        changes[label] = report
    seams = _joints(variants)
    return {'objects': [v['object'] for v in changes.values()] + list(seams),
            'variants': changes, 'seams': seams}
