"""Bake a campus atlas with RG normals, B roughness and A local wear.

Run with Blender's Python after extract.py. The material supplies the base
roughness, albedo and metric repeat length. The maps only add variation.
"""
import numpy as np
from render import CAMPUS, script
from source import labels, load, manifest, world

tools = script('textures')
source = tools.ROOT / 'Campus-3D/textures'
# Each 512 px square has a periodic 32 px gutter on every edge. Match the
# texel coordinates in finishShader.js, including the lower-left GL origin.
N = 448
Y, X = np.mgrid[:N, :N].astype('f') / N


def unit(a):
    return (a - a.mean()) / max(1.e-5, a.std())


def noise(rng, width, height, u=X, v=Y):
    """Periodic smooth value noise, with independent fibre directions."""
    cells = rng.standard_normal((height, width)).astype('f')
    x, y = u * width, v * height
    i, j = np.floor(x).astype('i'), np.floor(y).astype('i')
    tx, ty = x - i, y - j
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)

    def row(k):
        return cells[k % height, i % width] * (1 - tx) + cells[k % height, (i + 1) % width] * tx

    return unit(row(j) * (1 - ty) + row(j + 1) * ty)


def packed(nx, ny, roughness):
    # Centre every tile on neutral gray. Amplify the small signed variations
    # before WebP coding. Preserve ratios between X and Y for directional grain.
    n = np.stack((nx - nx.mean(), ny - ny.mean()), -1)
    n *= 31. / max(1.e-4, n.std())
    values = np.dstack((n, 34. * unit(roughness)))
    result = np.rint(127.5 + values).clip(0, 255).astype('uint8')
    return np.pad(result, ((32, 32), (32, 32), (0, 0)), mode='wrap')


def scanned(key):
    def read(channel):
        image = tools.read(source / f'{key}_{channel}.jpg')
        return tools.resize(image, N).astype('f')
    n = read('nor')
    # Dull inclusions also make darker pits. Keep the authored, separate
    # base-colour map for the brick wall, grass and bark.
    rough = unit(read('rough').mean(2))
    if key in ('concrete_floor_03', 'clean_asphalt', 'white_plaster_02'):
        rough = .52 * rough - .76 * unit(read('color').mean(2))
    return packed(n[..., 0], n[..., 1], rough)


def raised(height, roughness):
    # Height gradient in OpenGL texture coordinates (V points up).
    return packed(np.roll(height, 1, 1) - np.roll(height, -1, 1),
                  np.roll(height, -1, 0) - np.roll(height, 1, 0), roughness)


def walnut():
    rng = np.random.default_rng(431)
    # Slightly wandering longitudinal growth rings, with short open pores.
    v = Y + .011 * noise(rng, 2, 4) + .0026 * noise(rng, 7, 12)
    bands = noise(rng, 4, 34, X, v)
    fibres = noise(rng, 16, 178, X, v)
    pores = np.maximum(noise(rng, 64, 256, X, v) - 1.25, 0.)
    rings = np.cos(np.pi * 2 * (v * 19 + bands * .08))
    grain = .66 * bands + .52 * fibres + .38 * rings - 1.18 * pores
    return raised(grain, -grain + .18 * noise(rng, 5, 9))


def hide():
    rng = np.random.default_rng(1701)
    # Shallow, irregular cells in stretched leather. The distance between
    # the two nearest seeds falls to zero on the rolled edges of each cell.
    w, h = 71, 88
    sx, sy = rng.uniform(.07, .93, (2, h, w))
    x, y = X * w, Y * h
    a, b = np.full(X.shape, 9.), np.full(X.shape, 9.)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            i, j = x.astype('i') + di, y.astype('i') + dj
            d = np.hypot(i + sx[j % h, i % w] - x, j + sy[j % h, i % w] - y)
            b = np.minimum(b, np.maximum(a, d))
            a = np.minimum(a, d)
    grain = 1. - np.exp(-5. * (b - a)) + .065 * noise(rng, 210, 236)
    return raised(grain, -grain + .19 * noise(rng, 8, 13) + .12 * noise(rng, 53, 35))


def stamp(mask, points, origin, scale, spread):
    """A soft, bounded falloff around the actual feet, not the object centres."""
    pixels = np.unique(np.rint((points - origin) * scale).astype('i'), axis=0)
    radius = int(np.ceil(spread * np.max(scale) * 2.5))
    y, x = np.mgrid[-radius:radius+1, -radius:radius+1]
    sx, sy = np.broadcast_to(scale, (2,)) * spread
    r2 = (x/sx)**2 + (y/sy)**2
    dirt = .65 * np.exp(-r2 * 3.3) + .35 * np.exp(-r2 * .63)
    for x, y in pixels:
        if radius <= x < mask.shape[1]-radius and radius <= y < mask.shape[0]-radius:
            patch = mask[y-radius:y+radius+1, x-radius:x+radius+1]
            np.maximum(patch, dirt, out=patch)


def wear():
    # Alpha has its own non-repeating world projection. North is positive V.
    # The four patches are disjoint and the shader rejects out-of-bounds
    # lookups before sampling. Nothing is projected onto another floor.
    mask = np.zeros((1024, 2048), 'f')
    lawn = mask[:768, :1536]
    colonnade = mask[:768, 1536:]
    lounge = mask[768:, 1536:1792]
    timber = mask[768:, :512]
    trees = [(p[1], -p[3]) for p in manifest['plants'] if len(p) == 5 and p[2] < 1.5]
    stamp(lawn, np.array(trees), (-240., 0.), 3., .77)
    for obj in manifest['objects']:
        name = obj['name']
        if obj['col'].endswith('楼梯下休息区'):
            p, _, _ = load(obj['key'])
            q = world(p, obj).reshape(-1, 3)
            stamp(lounge, q[np.abs(q[:, 2]-12.573) < .025, :2], (-39., 69.), 32., .104)
        elif name.startswith(('J9·湖廊·', 'J11·湖廊·')) and any(
                part in name for part in ('柱脚分瓣', '七跨三叶栏', '木长椅与弧托', '临廊木连椅',
                                          '弧形钢托', '展墙左端红筒', '青绿展面')):
            p, _, m = load(obj['key'])
            q = world(p, obj).reshape(-1, 3)
            low = np.abs(q[:, 2]-.88543) < .045
            low &= np.repeat(labels[m] != 'J11·湖廊·廊下暖灰火烧面', 3)
            stamp(colonnade, q[low, :2], (-57., 106.), 24., .146)
        elif name.startswith('J9·湖廊·') and any(part in name for part in
                ('木廊折段双柱', '首跨双柱', '格屏下四条凳', '木廊柱脚')):
            p, _, _ = load(obj['key'])
            q = world(p, obj).reshape(-1, 3)
            stamp(timber, q[q[:, 2] < .55, :2], (-135., 53.), np.array([12., 5.]), .18)
    for patch in (lawn, colonnade, lounge, timber):
        assert patch.max() > .9
    return (255 - np.rint(mask[::-1]*31)).astype('uint8')


def save():
    # One upload and one shader binding regardless of the current building.
    atlas = np.vstack((
        np.hstack((scanned('concrete_floor_03'), scanned('white_plaster_02'),
                   scanned('leafy_grass'), scanned('japanese_camphor_bark'))),
        np.hstack((hide(), walnut(), scanned('red_bricks_04'), scanned('clean_asphalt')))))
    alpha = wear()
    # The WebP writer unassociates RGB in linear light. Limit the alpha range
    # to preserve the independent normal data through browser decoding.
    rgb = np.rint(atlas * (alpha[..., None] / 255.)**(1/2.2)).astype('uint8')
    sheet = np.dstack((rgb, alpha))
    tools.write(CAMPUS / 'assets/finish.webp', sheet, 68)
    tools.write(CAMPUS / 'assets/finish-lite.webp', tools.resize(sheet, 1280), 71)


if __name__ == '__main__':
    save()
