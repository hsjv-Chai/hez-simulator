"""Structural checks independent of Blender and Three. Standard Python 3.11+."""
from base64 import b64decode
from collections import Counter
from gzip import decompress
from hashlib import sha256
from pathlib import Path
from itertools import accumulate
import json
import math
import struct
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from paths import ROOT, WORK, OUT, CAMPUS, DISTRICT, KIT, ATLAS, BLEND, OPT_BLEND, originals, digest, write_json
from portable import read_glb

SOURCE = ROOT / 'Campus-3D'
RELEASE = ROOT / '滨江校区·离线查看器'
ASSETS = OUT / '离线查看器/assets'
STATS = json.loads((OUT/'模型统计.json').read_text())
REPORT = OUT/'验证'


def check_originals():
    expected = json.loads((WORK/'original.json').read_text())
    actual = originals()
    assert expected.keys() == actual.keys(), expected.keys() ^ actual.keys()
    for name, old in expected.items():
        assert actual[name] == old, name
    for file in (BLEND, CAMPUS, DISTRICT):
        assert not (SOURCE/file).samefile(OPT_BLEND if file == BLEND else OUT/file)
    return dict(sha256Files=len(actual), modified=0, added=0, removed=0,
                inputs={file:actual['Campus-3D/'+file] for file in (BLEND, CAMPUS, DISTRICT)})


def without(data, *keys):
    return {k:v for k,v in data.items() if k not in keys}


class File:
    def __init__(self, path):
        self.d, self.data = read_glb(path)
        self.meshes = {m['name']:m for m in self.d['meshes']}
        self.triangles = {name:sum(self.d['accessors'][p['indices']]['count']//3 for p in m['primitives'])
                          for name, m in self.meshes.items()}
        assert len(self.meshes) == len(self.d['meshes'])

    def view(self, index):
        buf = self.d['bufferViews'][index]
        start = buf.get('byteOffset', 0)
        return memoryview(self.data)[start:start+buf['byteLength']]

    def value(self, index):
        a = self.d['accessors'][index]
        v = self.d['bufferViews'][a['bufferView']]
        return (without(a, 'bufferView'), without(v,'byteOffset'), self.view(a['bufferView']))

    def mesh_name(self, node):
        return self.d['meshes'][node['mesh']]['name'] if 'mesh' in node else ''

    def values(self, attr):
        a, _, data = self.value(attr)
        assert a['componentType'] == 5126 and a['type'] == 'VEC3' and not a.get('byteOffset')
        return list(struct.iter_unpack('<3f', data))

    def counts(self):
        total, trees, count = 0, 0, 0
        for obj in self.d['nodes']:
            name = self.mesh_name(obj)
            if not name:
                continue
            total += self.triangles[name]
            if name.startswith(('乔木','远树')):
                trees += self.triangles[name]
                count += 1
        return dict(sceneTriangles=total, treeTriangles=trees, trees=count, meshes=len(self.meshes))


def compare_mesh(a, b, name, compare_material=True):
    m, n = a.meshes[name], b.meshes[name]
    assert without(m, 'primitives') == without(n, 'primitives'), name
    for p, q in zip(m['primitives'], n['primitives'], strict=True):
        if compare_material:
            assert p['material'] == q['material']
        assert without(p, 'attributes','indices','material') == without(q,'attributes','indices','material')
        assert a.value(p['indices']) == b.value(q['indices'])
        assert p['attributes'].keys() == q['attributes'].keys()
        for key, i in p['attributes'].items():
            assert a.value(i) == b.value(q['attributes'][key]), (name,key)


def check_template(file, mesh):
    params = mesh['extras']
    stat = STATS['templates'][params['treeType']]
    assert 800 <= file.triangles[mesh['name']] == stat['triangles'] <= 2500
    trunk, leaves = mesh['primitives']
    d = file.d
    material = d['materials'][leaves['material']]
    assert material['doubleSided'] and material['alphaMode']=='MASK' and material['alphaCutoff']==.5
    assert d['materials'][trunk['material']]['extras']['key'] == 'surface'
    tex = material['pbrMetallicRoughness']['baseColorTexture']['index']
    img = d['images'][d['textures'][tex]['source']]
    assert file.view(img['bufferView']) == ATLAS.read_bytes()
    attrs = leaves['attributes']
    assert set(attrs) == {'POSITION','NORMAL','COLOR_0','TEXCOORD_0'}
    pos, normal = (file.values(attrs[k]) for k in ['POSITION','NORMAL'])
    assert len(pos) == len(normal) == stat['cards']*9
    assert d['accessors'][leaves['indices']]['count'] == stat['cards']*8*3
    center = params['crownCenter']
    low = 1.
    for v,n in zip(pos,normal):
        assert abs(math.hypot(*n)-1.) < 1.e-5
        direction = [x-y for x,y in zip(v,center)]
        dot = sum(x*y for x,y in zip(direction,n)) / math.hypot(*direction)
        low = min(low, dot)
    assert low > .99999
    for i in range(0,len(pos),9):
        # Non-planar fan. The middle of the bowed patch must lift off the rim.
        rim = [sum(v[j] for v in pos[i:i+8])/8 for j in range(3)]
        assert math.dist(rim,pos[i+8]) > .01
    return round(low,7)


def check_model(file, key, kit):
    before, after = File(SOURCE/file), File(OUT/file)
    orig, new = before.d, after.d
    assert before.counts() == STATS[key]['before'] and after.counts() == STATS[key]['after']
    assert orig['scenes'] == new['scenes'] and orig['scene'] == new['scene']
    assert orig['materials'] == new['materials'][:-1] and orig['textures'] == new['textures'][:-1]
    for a, b in zip(orig['images'], new['images'][:-1], strict=True):
        assert without(a,'bufferView') == without(b,'bufferView')
        assert before.view(a['bufferView']) == after.view(b['bufferView'])
    saved = {k for k in before.meshes if not k.startswith(('乔木','远树'))}
    for name in saved:
        compare_mesh(before, after, name)
    canopy = set(after.meshes)-saved
    assert canopy.issubset(kit.meshes)
    for name in canopy:
        compare_mesh(after, kit, name, compare_material=False)
        check_template(after, after.meshes[name])
    counts, rotations, variations, tints = Counter(), [], [], set()
    for a, b in zip(orig['nodes'],new['nodes'],strict=True):
        name = before.mesh_name(a)
        if name in saved or not name:
            assert without(a,'mesh') == without(b,'mesh') and after.mesh_name(b)==name
            continue
        assert without(a,'mesh','scale','rotation','extras') == without(b,'mesh','scale','rotation','extras')
        assert a.get('extras',{}) == without(b['extras'],'leafTint','variation')
        assert name.startswith(('乔木','远树')) and after.mesh_name(b) in canopy
        counts[after.meshes[after.mesh_name(b)]['extras']['treeType']] += 1
        x,y,z,w = b['rotation']
        assert x == z == 0. and abs(y*y+w*w-1.) < 1.e-7
        rotations.append(math.degrees(2*math.atan2(y,w)))
        variations.append(b['extras']['variation'])
        tints.add(tuple(b['extras']['leafTint']))
    assert counts == STATS['instances'][key]
    assert .85<=min(variations)<.86 and 1.14<max(variations)<=1.15
    assert 0<=min(rotations)<5 and 355<max(rotations)<=360
    assert len(tints) == len(rotations)
    old, current = before.counts(), after.counts()
    tris = current['treeTriangles']
    return dict(unchangedMeshes=len(saved), unchangedTextures=len(orig['images']),
                unchangedOtherNodes=len(orig['nodes'])-len(rotations), unchangedRoots=len(rotations),
                treeTriangles=tris, fromNativePercent=round((1-tris/STATS['sourceTriangles'][key])*100, 3),
                fromOriginalGlbPercent=round((1-tris/old['treeTriangles'])*100, 3),
                wholeSceneFromGlbPercent=round((1-current['sceneTriangles']/old['sceneTriangles'])*100, 3),
                variants=len(tints), widthMultiplier=[min(variations), max(variations)],
                rotationDegrees=[round(min(rotations),4), round(max(rotations),4)])


def decode_bundle(payload, images, dependent):
    """Independent inverse of the JS filter, including all embedded picture bytes."""
    raw = bytearray(decompress(b64decode(payload.split(b'"')[1], validate=True)))
    assert raw[:4] == (b'LCD1' if dependent else b'LCA1')
    raw[:4] = b'glTF'
    n, = struct.unpack_from('<I', raw, 12)
    doc = json.loads(raw[20:20+n])
    for a in doc['accessors']:
        count = a['count']
        if count < 64:
            continue
        v = doc['bufferViews'][a['bufferView']]
        start = v['byteOffset'] + 28 + n
        size = v['byteLength']
        stride = size//count
        encoded = raw[start:start+size]
        for k in range(stride):
            sequence = encoded[k*count:(k+1)*count]
            raw[start+k:start+size:stride] = bytes(c & 255 for c in accumulate(sequence))
    for img in doc['images']:
        v = doc['bufferViews'][img['bufferView']]
        start = v['byteOffset']+28+n
        end = start + v['byteLength']
        if dependent:
            assert not any(raw[start:end])
            raw[start:end] = images[img['name']]
        else:
            images[img['name']] = raw[start:end]
    return raw,len(doc['images'])


def check_viewers():
    standalone = (OUT/'滨江校区·独立沙盘.html').read_bytes()
    assert b'window.SURVEY=' in standalone
    images = {}
    for name, tag, file in [('mesh','BINJIANG_GLB', CAMPUS),('district','DISTRICT_GLB', DISTRICT)]:
        payload = (ASSETS/(name+'.js')).read_bytes()
        assert payload in standalone and payload.startswith(('window.'+tag+'="').encode())
        raw, reused = decode_bundle(payload, images, file==DISTRICT)
        assert raw == (OUT/file).read_bytes(), file
    garden = decompress(b64decode((ASSETS/'garden.js').read_bytes().split(b'"')[1], validate=True))
    table = json.loads(garden[4:4+int.from_bytes(garden[:4],'little')])
    assert len(table) == 17 and sum(t['count'] for t in table.values()) == 1347
    assert all(n.startswith(('绿篱','花丛')) for n in table)
    assert not (ASSETS/'native.js').exists()
    copied = Counter()
    for folder in ['pano', 'prints', 'thumbs', 'licenses']:
        for f in (RELEASE/'assets'/folder).rglob('*'):
            if f.is_file() and f.name != '.DS_Store':
                assert digest(f) == digest(ASSETS/f.relative_to(RELEASE/'assets'))
                copied[folder]+=1
    get_data = lambda f: json.loads(f.read_text().split('const CAMPUS=',1)[1].split(';\n',1)[0])
    old = get_data(RELEASE/'打开校园.html')
    new = get_data(ASSETS.parent/'打开校园.html')
    gate = next(p['raw'] for p in old['places'] if p['id']=='gate')
    gate[6:9]=[32,0,18]
    assert old == new
    assert copied['pano']==10 and copied['prints']==45
    original_bytes = (SOURCE/'滨江校区·独立沙盘.html').stat().st_size
    assert len(standalone) < original_bytes
    return dict(standaloneBefore=original_bytes, standaloneAfter=len(standalone), sharedImages=reused,
                reductionPercent=round(100*(1-len(standalone)/original_bytes),3), embeddedModelsEqual=True, retainedAssets=copied, fullDetailUnderstory=1347, reloadedHighPolyTrees=0)


def verify():
    atlas = ATLAS.read_bytes()
    assert atlas[:8] == b'\x89PNG\r\n\x1a\n' and struct.unpack('>IIBB',atlas[16:26]) == (1024,1024,8,6)
    report = dict(originals=check_originals(), artwork=sha256(atlas).hexdigest())
    kit = File(OUT/KIT)
    assert len(kit.meshes) == 5
    report['minimumNormalDot'] = {k:check_template(kit,m) for k,m in kit.meshes.items()}
    for file,key in ((CAMPUS, 'campus'), (DISTRICT,'district')):
        report[key] = check_model(file,key,kit)
    report['viewers'] = check_viewers()
    for filename, name in ((CAMPUS, 'glTF'), (DISTRICT,'glTF-district'),(KIT,'glTF-templates')):
        validation = json.loads((REPORT/(name+'.json')).read_text())
        assert validation['issues']['numErrors']==validation['issues']['numWarnings']==0
        assert validation['info']['resources'][0]['byteLength'] == len(read_glb(OUT/filename)[1])
    write_json(REPORT/'数据对照.json', report)
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=='__main__':
    verify()
