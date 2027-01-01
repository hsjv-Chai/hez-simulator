# SPDX-License-Identifier: GPL-3.0-or-later
"""Read back shared trees, including the five seen through the sports hall."""
from collections import Counter
from hashlib import sha256

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
from arbor import REVISION, array, arrays, digest, placements, trees
from arbor_form import COLLARS, SIDES
from arbor_materials import BLADE, BLEND, LIME, RELIEF, TRUNK, UV, collar_weights, vein_pixels
from arbor_mesh import EXTRAS, selected, vertex_digest
from kit import activate, scene


def require(test, message):
    if not test:
        raise ValueError('Tree check: '+message)


def atlas():
    image = bpy.data.images[RELIEF]
    require(image.packed_file and tuple(image.size)==(128,256)
            and image.colorspace_settings.name=='Non-Color','unpacked leaf relief')
    data = np.empty(128*256*4,dtype='f')
    image.pixels.foreach_get(data)
    pixels = np.rint(data[::4]*255.).astype('uint8')
    require(np.array_equal(pixels,vein_pixels().ravel()),'changed leaf relief')
    return sha256(pixels).hexdigest()


def core(a, info):
    """The stem, paint boundary and scaffold limbs form one closed surface."""
    label = info['mesh']
    count = info['core_vertices']
    v = a['v'][:count].astype(float)
    f = a['f'][:info['core_faces']+1]
    l = a['l'][:f[-1]]
    other = np.roll(l,-1)
    other[f[1:]-1] = l[f[:-1]]
    edges = set(zip(l,other))
    require(len(edges)==len(l) and edges==set(zip(other,l)),label+' open or folded seam')
    require(len(np.unique(l))==count and count-len(edges)//2+len(f)-1==2,label+' trunk topology')
    faces = [l[p:q].tolist() for p,q in zip(f,f[1:])]
    tree = BVHTree.FromPolygons(v.tolist(),faces)
    intersections = [(i,j) for i,j in tree.overlap(tree)
                     if i<j and set(faces[i]).isdisjoint(faces[j])]
    require(not intersections,label+' self-intersection '+str(intersections[:4]))
    tri = np.array([(p[0],b,c) for p in faces for b,c in zip(p[1:],p[2:])])
    x,y,z = v[tri].transpose(1,0,2)
    normal = np.cross(y-x,z-x)
    area = np.linalg.norm(normal,axis=1)
    volume = np.einsum('ij,ij->',np.cross(x,y),z)/6.
    require(volume>0. and area.min()>1e-9,label+' winding or zero area')
    normal /= area[:,None]
    avg = np.zeros_like(v)
    for u in tri.T:
        np.add.at(avg,u,normal)
    avg /= np.linalg.norm(avg,axis=1)[:,None]
    require(np.all((avg[tri].mean(1)*normal).sum(axis=1)>0),label+' inverted collar')
    style = 'street' if info['style']=='distant' else info['style']
    heights = info['fork_z']
    require(len(heights)==len(COLLARS.get(style,()))==len(info['outlets']),label+' scaffold count')
    require(np.all(np.diff(heights)>.32),label+' crowded forks')
    split = f[info['stem_faces']]
    for loop,h in zip(info['outlets'],heights):
        require(len(loop)==10 and np.isin(loop,l[:split]).all() and np.isin(loop,l[split:]).all()
                and abs(v[loop,2].mean()-h)<.002,label+' detached bough')
    if 'paint_ring' in info:
        start = info['paint_ring']
        lo = a['mat'][:len(f)-1]==info['slots'].index(LIME)
        paint = np.repeat(lo,np.diff(f))
        joint = np.intersect1d(l[paint],l[~paint])
        require(np.array_equal(joint,np.arange(start,start+SIDES)),label+' lime junction')


def grafts(specs):
    """Check all 11 field-study attachments against the real host surfaces."""
    previous = bpy.context.window.scene
    joins = []
    try:
        activate('11')
        for name in EXTRAS:
            info = specs[name]
            host = bpy.data.objects[info['host']]
            obj = bpy.data.objects[name]
            m = host.data
            wood = specs[m.name]
            v = array(m.vertices,'co',3,'f')[:wood['core_vertices']]
            faces = [p.vertices[:] for p in m.polygons[:wood['core_faces']]]
            tree = BVHTree.FromPolygons(v.tolist(),faces)
            move = host.matrix_world.inverted()@obj.matrix_world
            points = array(obj.data.vertices,'co',3,'f')
            for _,_,i in info['grafts']:
                root = move@Vector(points[i:i+8].mean(0))
                point,normal,_,distance = tree.find_nearest(root)
                require(distance>1.e-4 and normal.dot(point-root)>0.,name+' detached graft')
                joins.append(tuple(round(x,5) for x in host.matrix_world@root))
    finally:
        bpy.context.window.scene = previous
        bpy.context.view_layer.update()
    require(len(joins)==len(set(joins))==11,'coincident grafts')
    return len(joins)


def surfaces(m,v):
    # Blender triangulates the new blade rims and the pruned twig quads.
    # Test the actual display diagonals, including the very narrow leaf tips.
    m.calc_loop_triangles()
    tri = array(m.loop_triangles,'vertices',3)
    parent = array(m.loop_triangles,'polygon_index')
    n = array(m.polygons,'normal',3,'f')
    a,b,c = v.astype(float)[tri].transpose(1,0,2)
    area = np.cross(b-a,c-a)
    require(np.all(np.einsum('ij,ij->i',area,n[parent])>1e-12),
            m.name+' reversed or collapsed triangle')
    return len(tri)


def mesh(m, info):
    name = m.name
    require(m.get('HZ2_树形')==REVISION and m.uv_layers.active.name==UV,name+' old version')
    require([t.name for t in m.materials]==info['slots'] and TRUNK in info['slots'],name+' slots')
    require(any(t.name.startswith(BLADE) for t in m.materials),name+' missing foliage')
    a = arrays(m)
    require(digest(**a)==info['sha256'] and np.isfinite(a['uv']).all()
            and np.isfinite(a['v']).all(),name+' geometry or UV mismatch')
    leaves = np.concatenate([a['v'][i:i+n*q] for i,n,q in info['blades']])
    require(vertex_digest(leaves)==info['canopy_sha256'],name+' displaced leaves')
    if name not in EXTRAS:
        core(a,info)
        if info['outlets']:
            weight = array(m.attributes[BLEND].data,'value',1,'f')
            require(np.allclose(weight,collar_weights(a['v'],info),atol=.0001),name+' collar mask')
    else:
        require(len(info['grafts'])==(1 if name==EXTRAS[2] else 5),name+' missing graft')
    return surfaces(m,a['v'])


def verify(report, standalone=False):
    require(report['revision']==REVISION,'wrong revision')
    specs = report['meshes']
    materials = set()
    targets = [m for m in bpy.data.meshes if selected(m.name)]
    triangles = 0
    for m in targets:
        triangles += mesh(m,specs[m.name])
        materials.update(m.materials)
    for t in materials:
        if t.name.startswith(BLADE):
            require(any(n.type=='TEX_IMAGE' and n.image==bpy.data.images[RELIEF]
                        for n in t.node_tree.nodes),t.name+' missing veins')
        elif t.name in (TRUNK,LIME):
            maps = {n.image for n in t.node_tree.nodes if n.type=='TEX_IMAGE'}
            require(len(maps)==3 and all(i.packed_file for i in maps),t.name+' external bark')
    result = dict(revision=REVISION,templates=len(targets),leaf_map_sha256=atlas(),
                  checked_triangles=triangles)
    campus = trees(scene('31'))
    if standalone:
        expected = {'香樟.090','香樟.091','香樟.093','榉树.029','悬铃木.051'}
        require({o.name for o in campus}==expected,'standalone trees')
    else:
        require(len(targets)==55 and set(specs)=={m.name for m in targets},'tree coverage')
        after = placements()
        require(all(report[k]==v for k,v in after.items()),'site or membership changed')
        # The lake pilot links two additional instances of existing templates.
        from gallery_surface import PREFIX
        sc = scene('31')
        for k,src in (('05','香樟.172'),('16','常绿阔叶.102')):
            ob = sc.objects[PREFIX+'汀步远景'+k]
            require(ob in campus and ob.data==sc.objects[src].data,'Lake site '+k)
        # At the north landing and cycle shelters six stock crowns stood in
        # the photographed buildings/ramps. Reconcile every template with 01,
        # including the two grafted instances with their "合 · " prefix.
        src = scene('01')
        retired = ('香樟.070','悬铃木.024','槭树.008','悬铃木.027','榉树.014','常绿阔叶.027')
        # Scene 31 replaces the generic crowns along the surveyed walk
        # with small trees fitted to the bank. Check their identities in
        # 01 and the independent replacement runs, not just a new total.
        from admin_glazing import OLD, PLANE
        from gallery_meadow import TREES as lawn
        from gallery_underwood import FORMER
        baseline = {ob.name for ob in trees(src)}
        grove = tuple(k for k,_ in FORMER if k in baseline)
        require(len(lawn)==22 and len(grove)==6 and len(OLD)==3,
                'Timber and west-wing planting groups')
        retired += lawn+grove+OLD[:2]
        require(len(set(retired))==36 and set(retired)<=baseline,
                'Duplicate or unknown former crown')
        west = sc.objects[PLANE]
        require(OLD[2] not in sc.objects and west in campus and
                west.data==src.objects[OLD[2]].data,'Retained west-wing plane')
        def inventory(group):
            return Counter(o.data.name.removeprefix('合 · ') for o in group)
        expected = inventory(trees(src))
        require(all(key not in sc.objects for key in retired),'Old crowns in rebuilt planting beds')
        expected.subtract(inventory(src.objects[key] for key in retired))
        expected.update(inventory(sc.objects[PREFIX+'汀步远景'+k] for k in ('05','16')))
        require(inventory(campus)==expected,'Integrated tree variants')
        require(all(after['scene_counts'][k]==n for k,n in [('31',541-len(retired)+2),('01',541),('02',2440)]),
                'campus trees')
        context = [o for o in trees(scene('02')) if o.data.name not in EXTRAS]
        require(len({tuple(o.location) for o in context})==2440,'duplicate tree locations')
        result.update(after)
        result.update(context_total=len(context),
                      street=sum(o.data.name.endswith(' 远') for o in context),
                      distant=sum(o.data.name.startswith('远树 · ') for o in context),
                      grafts=grafts(specs),
                      rounded_leaves=sum(i.get('rounded_leaves',0) for i in specs.values()),
                      closed_stems=sum('core_vertices' in i for i in specs.values()),
                      shared_faces=sum(i['faces'] for i in specs.values()),
                      preserved_leaves=sum(i['leaf_count'] for i in specs.values()))
    styles = Counter(specs[o.data.name]['style'] for o in campus if o.data.name not in EXTRAS)
    result.update(trees=sum(styles.values()),styles=dict(styles))
    tree = scene('31').objects['香樟.090']
    spec = specs[tree.data.name]
    heights = spec['fork_z']
    result.update(window_tree=tree.name,window_leaves=spec['leaf_count'],
                  fork_height_span_m=round((max(heights)-min(heights))*tree.scale.z,4))
    return result
