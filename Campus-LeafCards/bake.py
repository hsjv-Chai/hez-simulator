"""Bake four real cuttings from the packed high-poly meshes in a separate Cycles scene."""
from pathlib import Path
import sys
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from source_mesh import branch_data
from paths import require_copy, ATLAS, WORK, write_json

require_copy(bpy.data.filepath)


def curved_blades(p, chosen, key):
    """Round the original folded blades for the orthographic bake only.

    Keep each leaf's stem, axis, fold, pigment and orientation. The additional
    edge and midrib samples exist solely in the temporary texture scene.
    """
    triangles = chosen.reshape(-1, 4, 3)
    count = len(triangles)
    root = p[triangles[:, 0, 0]]
    left = p[triangles[:, 0, 2]]
    tip = p[triangles[:, 1, 2]]
    right = p[triangles[:, 2, 2]]
    direction = tip-root
    side = (left-right)*.5
    fold = (left+right)*.5 - root - direction*.493
    # A thin central vein, a convex lamina and a tapered apex.
    t = np.array([.055, .14, .24, .35, .47, .59, .70, .80, .89, .957])
    s = np.array([-1., -.11, 0., .11, 1.])
    w, h = len(s), len(t)
    profile = np.sin(t*np.pi)**.81 * (1.13-.27*t)
    if key == '梧2':
        profile *= [1, 1.04, 1.13, .84, 1.18, .93, .85, 1., .97, 1.]
    rng = np.random.default_rng(19257+count)
    half = {'樟0':.77, '桂0':.75, '梧2':.81}[key]
    width = half * profile[None, :, None] * rng.uniform(.90, 1.08, (count, 1, 1))
    bend = rng.uniform(-.82, 1.2, (count, 1, 1))
    axis = root[:, None] + direction[:, None]*t[None, :, None] + fold[:, None]*profile[None, :, None]*bend
    edge = side[:, None, None, :] * s[None, None, :, None]
    edge += fold[:, None, None, :] * np.abs(s)[None, None, :, None]
    blade = axis[:, :, None, :] + width[:, :, None, :] * edge
    # The centre is brighter at the petiole. Tiny alternating edge highlights
    # prevent a single specular stripe from imprinting a fixed lighting direction.
    tone = (.87 + .22*t[None, :, None]) * np.array([1.06, .91, 1.45, .91, 1.055])[None, None, :]
    tone = tone * rng.uniform(.94, 1.06, (count, h, 1))
    points = np.concatenate([root[:, None], blade.reshape(count,-1,3), tip[:, None]], axis=1)
    gain = np.c_[np.full(count,.83), tone.reshape(count,-1), np.full(count,1.12)]
    faces = []
    for i in range(w-1):
        faces.append([0, 1+i, 2+i])
        for j in range(h-1):
            k = 1+j*w+i
            faces.extend([[k, k+w, k+w+1], [k, k+w+1, k+1]])
        faces.append([1+(h-1)*w+i, 1+h*w, 2+(h-1)*w+i])
    idx = (np.array(faces)[None] + np.arange(count)[:, None, None]*(w*h+2)).reshape(-1,3)
    return points.reshape(-1,3), idx, gain.ravel()


def conifer_sprays(p, chosen):
    """Use the source blades as axes for paired, tapered needles in the bake."""
    tris = chosen.reshape(-1, 2, 3)
    start = p[tris[:, 0, 0]]
    end = p[tris[:, 0, 1]]
    left, right = p[tris[:, 0, 2]], p[tris[:, 1, 2]]
    branch = end-start
    lateral = (left-right)*.5
    up = (left+right)*.5 - start - branch*.493
    rng = np.random.default_rng(5173)
    points, gains, faces = [], [], []

    def sliver(a, b, width, tone):
        k = len(points)
        points.extend([a, a + (b-a)*.19 + width, a + (b-a)*.19 - width,
                       a + (b-a)*.75 + width*.72, a + (b-a)*.75 - width*.72, b])
        faces.extend([[k, k+2, k+1], [k+1,k+2,k+4], [k+1,k+4,k+3], [k+3,k+4,k+5]])
        gains.extend(tone*f for f in (.76,.88,.87,1.03,1.07,1.18))

    sliver(start, end, lateral*.105, np.full(len(tris), .94))
    for t in np.linspace(.02,.84,7):
        for sign in (-1,1):
            f = t + rng.uniform(-.013, .013, (len(tris), 1))
            base = start + branch*f
            span = np.sin(np.pi*(f*.82+.13))**.71 * rng.uniform(.98, 1.23, (len(tris), 1))
            tip = base + span*(lateral*sign + up*1.14 + branch*.202)
            sliver(base, tip, (branch-lateral*sign*.33)*.056, rng.uniform(.93,1.09,len(tris)))
    xyz = np.stack(points, axis=1).reshape(-1,3)
    gain = np.stack(gains, axis=1).ravel()
    idx = (np.array(faces)[None] + np.arange(len(start))[:,None,None]*len(points)).reshape(-1,3)
    return xyz, idx, gain


def sprig(roots, ends, selected):
    # Keep fine twigs supporting the cutting. Do not leave bare, disconnected
    # segments sticking out at the edge when a rosette is outside the camera.
    a, b = ends[selected].transpose(1, 0, 2)
    d = b-a
    r = roots[:, None] - a[None]
    t = (r*d).sum(2)/(d*d).sum(1)
    dist = np.linalg.norm(r-d*t[:,:,None], axis=2)
    hit = ((dist < .009) & (t > .25) & (t < 1.02)).any(0)
    for _ in range(2):
        if not hit.any():
            break
        hit |= (np.linalg.norm(a[hit][:,None] - b[None], axis=2) < .012).any(0)
    selected[selected] = hit
    return selected


def cutting(key, twig_index, radius, angle, top, folded=True):
    # nursery.py creates 4 triangles per folded blade (2 for needles) and
    # independent, tapered quads for each twig. Sample whole connected parts.
    m = bpy.data.meshes['乔木 · ' + key]
    co, offsets, sizes, ids, mats, rgb, tags, wood, quads, sides, starts, ends = branch_data(m)
    anchors = ends[(sides[starts] == 5) & (tags[mats[wood[starts]]] == 'bark'), 1]
    if not len(anchors):
        anchors = ends[sides[starts] == 5, 1]
    center = anchors[twig_index]
    # The camera is orthographic. Rotate the cutting into its XY plane.
    a, e = np.deg2rad([angle, top])
    u = np.array([np.cos(a), np.sin(a), 0])
    v = np.array([-np.sin(a)*np.sin(e), np.cos(a)*np.sin(e), np.cos(e)])
    p = (co - center) @ np.stack([u, v, np.cross(u, v)]).T
    p[:, 2] *= .67
    foliage = np.flatnonzero(sizes == 3)
    tris = ids[offsets[foliage, None] + np.arange(3)]
    n = 4 if folded else 2
    roots = p[tris[::n, 0]]
    # Feather the perimeter by selecting complete sprigs within a lobed volume.
    phi = np.arctan2(roots[:, 1], roots[:, 0])
    reach = radius * (1 + .09*np.cos(4*phi + a) + .081*np.sin(7*phi))
    keep = np.linalg.norm(roots, axis=1) < reach
    if not folded:
        # The source conifer uses four-leaf sprays. Keep entire sprays.
        keep = np.repeat(keep.reshape(-1,4).sum(1) >= 2, 4)
    take = np.repeat(keep, n)
    if folded:
        leaves, blade, gain = curved_blades(p, tris[take], key)
    else:
        leaves, blade, gain = conifer_sprays(p, tris[take])
    count = take.sum().item()//n
    near = (ends - center) @ np.stack([u, v, np.cross(u, v)]).T
    near[:, :, 2] *= .67
    distance = np.linalg.norm(near, axis=2)
    eligible = (distance.min(axis=1) < radius) & (distance.max(axis=1) < radius+.24) & (sides[starts] <= 5)
    if folded:
        supports = roots[keep]
    else:
        axes = roots[keep].reshape(-1,4,3)
        a = axes[:,0] - .095/.909 * (axes[:,-1]-axes[:,0])
        b = axes[:,-1]
        supports = a
    stems = np.repeat(sprig(supports, near, eligible), sides[starts])
    stem = quads[stems][:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3)
    ids, inverse = np.unique(stem, return_inverse=True)
    faces = np.vstack([blade, inverse.reshape(-1,3) + len(leaves)])
    per_leaf = mats[foliage[take]][::n]
    materials = np.r_[np.repeat(per_leaf, len(blade)//count), np.repeat(mats[wood[stems]], 2)]
    xyz = np.vstack([leaves, p[ids]])
    if not folded:
        # Connect the four axes of each original spray back to its branch.
        perp = np.cross(b-a, [0.,0.,1.])
        perp *= .0048/np.maximum(np.linalg.norm(perp,axis=1,keepdims=True), 1.e-8)
        rods = np.stack([a-perp, a+perp, b+perp*.5, b-perp*.5], axis=1)
        idx = np.array([[0,1,2],[0,2,3]]) + (len(xyz)+np.arange(len(a))*4)[:,None,None]
        faces = np.vstack([faces, idx.reshape(-1,3)])
        materials = np.r_[materials, np.full(2*len(a),np.flatnonzero(tags=='bark')[0])]
        xyz = np.vstack([xyz, rods.reshape(-1,3)])
    xyz -= (xyz.max(0) + xyz.min(0)) * .5
    xyz *= 1.91 / np.ptp(xyz, axis=0)[:2].max()
    # Keep the original pigment and fold contrast, without baking the outdoor sun
    # direction into a card that can be rotated to face any direction.
    A, B, C = xyz[faces].transpose(1, 0, 2)
    normals = np.cross(B-A, C-A)
    normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-9)
    luminance = .75 + .42*abs(normals @ np.array([.45, -.31, .84]))
    luminosity = luminance * np.clip(1.10 + .26 * A[:, 2], .71, 1.28)
    colors = rgb[materials] * luminosity[:, None]
    # Equalize mean lightness across donors. Retain variation within the leaf clusters,
    # so the outline of an individual card is not revealed by a different pigment.
    balance = {'樟0': [.84, 1.01, 1.11], '桂0': [1.43, 1.34, 1.10],
               '梧2': [1.01, 1.04, 1.03], '杉1': [1.18, 1.26, 1.08]}
    colors[:len(blade)] *= balance[key]
    colors = np.repeat(colors, 3, axis=0)
    colors[:3*len(blade)] *= gain[blade.ravel(), None]
    print(key, 'blades', count, 'wood triangles', len(stem), flush=True)
    return xyz, faces, colors, dict(mesh=m.name, leaves=count, triangles=len(faces),
                                   branch=twig_index, radius=radius, azimuth=angle, elevation=top)


def bake():
    cuts = [('樟0', 38, 1.17, 26, 61), ('桂0', 46, 1.27, -21, 74),
            ('梧2', 19, 1.48, 63, 54), ('杉1', 30, 1.12, -41, 28, False)]
    vertices, indices, rgba, records = [], [], [], []
    for i, recipe in enumerate(cuts):
        xyz, tri, colors, meta = cutting(*recipe)
        xyz += [2*(i % 2)-1, 1-2*(i//2), 0]
        indices.extend((tri + len(vertices)).tolist())
        vertices.extend(xyz.tolist())
        rgba.append(np.c_[colors, np.ones(len(colors))])
        records.append(meta)
    # Release the entire school before the temporary render. No save in this process.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 16
    sc.cycles.use_denoising = False
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.max_bounces = 0
    sc.render.resolution_x = sc.render.resolution_y = 1024
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.image_settings.color_depth = '8'
    sc.render.dither_intensity = 0
    sc.render.use_stamp = False
    sc.view_settings.view_transform = 'Standard'
    sc.render.filepath = str(ATLAS)
    camera = bpy.data.cameras.new('正交投影')
    camera.type = 'ORTHO'
    camera.ortho_scale = 4
    sc.camera = bpy.data.objects.new('制图机位', camera)
    sc.camera.location = (0, 0, 6)
    sc.collection.objects.link(sc.camera)
    mesh = bpy.data.meshes.new('原树枝叶切片')
    mesh.from_pydata(vertices, [], indices)
    mesh.update()
    layer = mesh.color_attributes.new(name='叶色', type='FLOAT_COLOR', domain='CORNER')
    layer.data.foreach_set('color', np.vstack(rgba).astype('f').ravel())
    mat = bpy.data.materials.new('校色')
    mat.use_nodes = True
    graph = mat.node_tree
    leaf = graph.nodes.new('ShaderNodeVertexColor')
    leaf.layer_name = layer.name
    emit = graph.nodes.new('ShaderNodeEmission')
    graph.links.new(leaf.outputs['Color'], emit.inputs[0])
    graph.links.new(emit.outputs[0], graph.nodes.get('Material Output').inputs['Surface'])
    mesh.materials.append(mat)
    sc.collection.objects.link(bpy.data.objects.new('四组枝梢', mesh))
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(str(ATLAS))
    px = np.empty(len(im.pixels), 'f')
    im.pixels.foreach_get(px)
    alpha = px.reshape(1024, 1024, 4)[::-1, :, 3]
    for i, data in enumerate(records):
        y, x = i//2*512, i%2*512
        a = alpha[y:y+512, x:x+512]
        data['coverage'] = round(float((a >= .5).mean()), 4)
        assert not a[[0,-1]].any() and not a[:,[0,-1]].any()
        print(data, flush=True)
    write_json(WORK/'atlas.json', records)


bake()
