"""Process the new Cycles outputs into repeatable web assets with OpenImageIO."""
import argparse
from pathlib import Path
import json
import math
import struct
import numpy as np
import OpenImageIO as oiio

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / '.test/plaza'
OUT = ROOT / 'Campus-Plaza/assets'
VIEWS = json.loads((ROOT / 'Campus-Plaza/src/views.json').read_text())


def read(path):
    file = oiio.ImageInput.open(str(path))
    if not file:
        raise ValueError(str(path) + ': ' + oiio.geterror())
    data = file.read_image('uint8')
    file.close()
    return data


def resize(image, width):
    if width == image.shape[1]:
        return image
    h = round(width*image.shape[0]/image.shape[1])
    src = oiio.ImageBuf(np.ascontiguousarray(image))
    dst = oiio.ImageBuf(oiio.ImageSpec(width, h, image.shape[2], oiio.UINT8))
    assert oiio.ImageBufAlgo.resize(dst, src, filtername='lanczos3')
    return dst.get_pixels(oiio.UINT8)


def write(path, image, quality=88, *, lossless=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    h, w, n = image.shape
    file = oiio.ImageOutput.create(str(path))
    spec = oiio.ImageSpec(w, h, n, oiio.UINT8)
    spec.attribute('CompressionQuality', quality)
    spec.attribute('compression', ('lossless:' if lossless else 'webp:') + str(quality))
    assert file.open(str(path), spec), file.geterror()
    assert file.write_image(np.ascontiguousarray(image)), file.geterror()
    assert file.close(), file.geterror()


def viewport(pano, v, w, h, fov=None):
    # Rectilinear preview from exactly the same direction as the web camera.
    f = math.tan(math.radians(fov or v['fov'])/2)
    pitch = math.radians(v['pitch'])
    yaw = math.radians(v['yaw'])
    nx, ny = np.meshgrid(np.arange(w, dtype='f')+.5, np.arange(h, dtype='f')+.5)
    x, y = (2*nx-w)/h*f, (h-2*ny)/h*f
    z = math.cos(pitch)-y*math.sin(pitch)
    up = math.sin(pitch)+y*math.cos(pitch)
    u = ((np.arctan2(x, z)+yaw)/(2*math.pi)+.5)*pano.shape[1]-.5
    v0 = (.5-np.arctan2(up, np.hypot(z, x))/math.pi)*pano.shape[0]-.5
    i = np.floor(u).astype(int)
    j = np.floor(v0).astype(int)
    x, y = (u-i)[..., None], (v0-j)[..., None]
    a, b = i % pano.shape[1], (i+1) % pano.shape[1]
    return np.rint(((1-x)*pano[j, a] + x*pano[j, b])*(1-y)
                   + ((1-x)*pano[j+1, a]+x*pano[j+1, b])*y).astype('uint8')


def materials(hd=False):
    for key, source, size in [('brick', 'red_bricks_04', 512), ('grain', 'granite_tile', 768)]:
        original = read(ROOT / 'Campus-Clock/textures' / (source + '_color.jpg'))
        if hd:
            size = original.shape[1]
            key += '-hd'
        # Monochrome luminance near 0.5. Keep the original material tints in the GLB.
        pixels = resize(original, size).astype('f').mean(axis=2)
        # At matching mip sizes the 1K sources lose 9–13% of their contrast
        # when filtered. Compensate in the map, without sharpening the frame.
        contrast = 32 if hd else 27
        pixels = np.clip((pixels-pixels.mean()) / pixels.std()*contrast+128, 0, 255).astype('uint8')
        write(OUT / (key + '.webp'), np.repeat(pixels[:, :, None], 3, axis=2), 88 if hd else 84)


def environment():
    light = read(WORK / 'light.png')
    sky = read(WORK / 'sky.png')
    write(WORK / 'lighting.webp', resize(light, 816))
    write(OUT / 'light.webp', light, 90)
    write(OUT / 'sky.webp', resize(sky, 3072), 88)
    materials()
    # Reuse only the transparent branch atlas from the tracked tree library.
    glb = (ROOT / 'Campus-LeafCards/demo/trees.glb').read_bytes()
    length, = struct.unpack_from('<I', glb, 12)
    doc = json.loads(glb[20:length+20])
    img = doc['images'][0]
    bv = doc['bufferViews'][img['bufferView']]
    start = 28 + length + bv.get('byteOffset', 0)
    (WORK / 'atlas.png').write_bytes(glb[start:start + bv['byteLength']])
    atlas = read(WORK / 'atlas.png')
    write(OUT / 'leaves.webp', atlas, 89)


def pano(view, draft):
    res = 1600 if draft else 8192
    key = view['id']
    img = read(WORK / ('pano-%s' % res) / (key + '.png'))
    assert img.shape[:2] == (res//2, res)
    folder = OUT / 'pano' / key
    write(folder/'preview.webp', resize(img, 1536), 84)
    shot = viewport(img, view, 640, 400)
    write(folder/'thumb.webp', resize(shot, 248), 89)
    if key == 'spring':
        cover = viewport(img, view, 1280, 800)
        write(OUT/'cover.webp', cover, 84)
    if not draft:
        # Two-pixel gutters keep bilinear filtering continuous across tile joins.
        for j in range(4):
            rows = (np.arange(1028)+1024*j-2).clip(0, 4095)
            for i in range(8):
                cols = (np.arange(1028)+1024*i-2) % 8192
                tile = img[rows[:, None], cols[None, :]]
                write(folder / ('%d-%d.webp' % (i, j)), tile, 89)
    print(key, res, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--env', action='store_true')
    parser.add_argument('--hd', action='store_true')
    parser.add_argument('--probe', action='store_true')
    parser.add_argument('--horizon', action='store_true')
    parser.add_argument('--thumbs', action='store_true')
    parser.add_argument('--draft', action='store_true')
    parser.add_argument('--views', nargs='*')
    args = parser.parse_args()
    if args.env:
        environment()
    if args.hd:
        materials(hd=True)
    if args.probe:
        write(OUT/'probe.webp', resize(read(WORK/'reflection.png'), 1536), 81)
    if args.horizon:
        strip = read(WORK/'horizon.png')
        assert strip.shape == (384, 4096, 4)
        write(OUT/'horizon.webp', strip, 80)
    if args.thumbs:
        for v in VIEWS:
            img = read(WORK / 'pano-8192' / (v['id'] + '.png'))
            thumb = resize(viewport(img, v, 640, 400), 248)
            write(OUT / 'pano' / v['id'] / 'thumb.webp', thumb, 89)
    if args.views is not None:
        for v in VIEWS:
            if not args.views or v['id'] in args.views:
                pano(v, args.draft)
