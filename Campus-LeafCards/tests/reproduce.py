"""Check an independent build against the current one, allowing only render timestamps."""
from pathlib import Path
from hashlib import sha256
import struct
import sys

from verify import decode_bundle
from paths import OUT, ATLAS, KIT, CAMPUS, DISTRICT, digest
from portable import read_glb

CLOCK_FIELDS = {b'Date', b'RenderTime', b'cycles.ViewLayer.total_time',
                b'cycles.ViewLayer.render_time', b'cycles.ViewLayer.synchronization_time'}


def atlas_content(path):
    data = path.read_bytes()
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
    h = sha256(data[:8])
    i = 8
    while i < len(data):
        size, kind = struct.unpack_from('>I4s', data, i)
        end = i+12+size
        key = data[i+8:end-4].partition(b'\x00')[0] if kind == b'tEXt' else b''
        if key not in CLOCK_FIELDS:
            h.update(data[i:end])
        i = end
    assert i == len(data) and kind == b'IEND'
    return h.hexdigest()


def mesh_content(folder, name):
    doc, raw = read_glb(folder/name)
    atlas = doc['images'][-1]['bufferView']
    assert doc['images'][-1]['mimeType'] == 'image/png'
    h = sha256()
    for i, view in enumerate(doc['bufferViews']):
        start = view.pop('byteOffset', 0)
        data = memoryview(raw)[start:start+view['byteLength']]
        if i == atlas:
            assert data == (folder/ATLAS.name).read_bytes()
            del view['byteLength']
        else:
            h.update(data)
    del doc['buffers']
    return doc, h.hexdigest()


def standalone(folder):
    html = (folder/'滨江校区·独立沙盘.html').read_bytes()
    shared = {}
    for resource, glb in [('mesh',CAMPUS),('district',DISTRICT)]:
        payload = (folder/'离线查看器/assets'/(resource+'.js')).read_bytes()
        assert html.count(payload) == 1
        html = html.replace(payload, resource.encode())
        raw, _ = decode_bundle(payload,shared,glb==DISTRICT)
        assert raw == (folder/glb).read_bytes()
    return sha256(html).hexdigest()


def compare(other):
    assert OUT.resolve() != other.resolve()
    assert atlas_content(ATLAS) == atlas_content(other/ATLAS.name)
    print('Texture color profile, alpha and compressed pixels match')
    for name in (CAMPUS, DISTRICT, KIT):
        assert mesh_content(OUT,name)==mesh_content(other,name),name
        print('Identical scene data',name)
    assert standalone(OUT) == standalone(other)
    for name in ('模型统计.json','离线查看器/打开校园.html','离线查看器/assets/garden.js',
                 '验证/Blender对照.json','验证/glb-readback.json'):
        assert digest(OUT/name) == digest(other/name),name
    print('Identical web code, embedded model data, mesh statistics and import reports')


if __name__=='__main__':
    compare(Path(sys.argv[1]))
