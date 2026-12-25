"""Read and write the project's embedded, non-interleaved glTF 2.0 files."""
import json
import struct
from pathlib import Path

from paths import CAMPUS, KIT, OUT


def read_glb(path: Path):
    with path.open('rb') as stream:
        magic, version, size, n, chunk = struct.unpack('<4sIII4s', stream.read(20))
        assert magic == b'glTF' and version == 2 and chunk == b'JSON' and size == path.stat().st_size
        doc = json.loads(stream.read(n))
        length, chunk = struct.unpack('<I4s', stream.read(8))
        binary = stream.read()
        assert chunk == b'BIN\0' and len(binary) == length
        assert doc['buffers'] == [{'byteLength': length}]
        return doc, binary


def save_glb(path, doc, binary):
    assert len(binary) % 4 == 0
    doc['buffers'] = [dict(byteLength=len(binary))]
    header = json.dumps(doc, ensure_ascii=False, allow_nan=False, separators=(',', ':')).encode()
    header += b' '*(-len(header) % 4)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix('.glb.part')
    with temporary.open('xb') as f:
        f.write(struct.pack('<4sIII4s', b'glTF', 2, 28+len(header)+len(binary), len(header), b'JSON'))
        f.write(header)
        f.write(struct.pack('<I4s', len(binary), b'BIN\0'))
        f.write(binary)
    temporary.replace(path)


def extract_trees():
    """Keep one of each tree, referencing the very same attribute bytes and leaf atlas."""
    scene, raw = read_glb(OUT/CAMPUS)
    book = {mesh['extras']['treeType']: mesh for mesh in scene['meshes'] if 'treeType' in mesh.get('extras', {})}
    centers = dict(wide=-22, street=-10.6, garden=1, spire=11.6, willow=21.1)
    assert book.keys() == centers.keys()
    nodes, meshes, accessors, views, materials = [], [], [], [], {}
    binary = bytearray()

    def view(index):
        v = scene['bufferViews'][index]
        start = v.get('byteOffset', 0)
        views.append(dict(v, byteOffset=len(binary)))
        binary.extend(raw[start:start+v['byteLength']])
        binary.extend(bytes(-len(binary) % 4))
        return len(views) - 1

    def accessor(index):
        a = scene['accessors'][index]
        accessors.append(dict(a, bufferView=view(a['bufferView'])))
        return len(accessors) - 1

    for key, x in centers.items():
        mesh = book[key]
        nodes.append(dict(name=mesh['name'], mesh=len(meshes), translation=[x, 0, 0],
                          extras=dict(leafTint=[1, 1, 1], variation=1)))
        for prim in mesh['primitives']:
            prim['indices'] = accessor(prim['indices'])
            prim['attributes'] = {k: accessor(i) for k, i in prim['attributes'].items()}
            prim['material'] = materials.setdefault(prim['material'], len(materials))
        meshes.append(mesh)
    bark, crown = [scene['materials'][i] for i in materials]
    assert (bark['extras']['key'], crown['extras']['key']) == ('surface', 'leafCard')
    bark['name'] = '主干与枝条'
    tex = crown['pbrMetallicRoughness']['baseColorTexture']
    img = scene['images'][scene['textures'][tex['index']]['source']]
    tex['index'] = 0
    atlas = dict(img, bufferView=view(img['bufferView']))
    doc = dict(asset=dict(version='2.0', generator='滨江校区 · 乔木模板'), scene=0,
               scenes=[dict(name='五种乔木', nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes,
               accessors=accessors, bufferViews=views, materials=[bark, crown], images=[atlas],
               textures=[dict(source=0, name='枝叶图集')])
    save_glb(OUT/KIT, doc, binary)
    print(KIT, len(meshes), 'templates', len(binary), 'bytes')


if __name__ == '__main__':
    extract_trees()
