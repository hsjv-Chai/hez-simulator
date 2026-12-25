"""Swap only tree batches in the existing, AO-baked, extension-free glTF 2.0 assets."""
from collections import Counter
import numpy as np

from paths import ATLAS, INPUT, OUT
from portable import read_glb, save_glb


def to_gl(values):
    return np.asarray(values, dtype='<f4')[..., [0, 2, 1]] * np.array([1, 1, -1], '<f4')


def summarize(doc):
    by_mesh = Counter(n['mesh'] for n in doc['nodes'] if 'mesh' in n)
    total, trees, count = 0, 0, 0
    for i, mesh in enumerate(doc['meshes']):
        tris = sum(doc['accessors'][p['indices']]['count']//3 for p in mesh['primitives'])
        total += by_mesh[i] * tris
        if mesh['name'].startswith(('乔木', '远树')):
            trees += by_mesh[i] * tris
            count += by_mesh[i]
    return dict(trees=count, treeTriangles=trees, sceneTriangles=total, meshes=len(by_mesh))


class Writer:
    def __init__(self, name):
        self.name = name
        self.doc, self.raw = read_glb(INPUT/name)
        self.before = summarize(self.doc)
        self.bin = bytearray()
        self.meshes = []
        self.accessors = []
        self.views = []

    def view(self, data, target=None):
        v = dict(buffer=0, byteOffset=len(self.bin), byteLength=len(data))
        if target:
            v['target'] = target
        self.views.append(v)
        self.bin.extend(data)
        self.bin.extend(bytes(-len(self.bin) % 4))
        return len(self.views)-1

    def attribute(self, arr, pos=False, index=False):
        arr = np.ascontiguousarray(arr)
        v = self.view(arr.tobytes(), 34963 if index else 34962)
        dims = 1 if index else arr.shape[1]
        acc = dict(bufferView=v, count=len(arr), type='SCALAR' if index else 'VEC'+str(dims),
                   componentType={'f':5126, 'B':5121, 'H':5123}[arr.dtype.char])
        if arr.dtype == np.uint8:
            acc.update(normalized=True)
        if pos:
            acc.update(min=arr.min(0).tolist(), max=arr.max(0).tolist())
        self.accessors.append(acc)
        return len(self.accessors)-1

    def keep_other_meshes(self):
        # Compact the file. Copy every retained accessor exactly, including the
        # original architecture's baked occlusion. Drop all unused tree payloads.
        g = self.doc
        views, attributes, retained = {}, {}, {}
        def copy_view(i):
            if i not in views:
                v = g['bufferViews'][i]
                assert not v.get('byteStride')
                ofs = v.get('byteOffset', 0)
                views[i] = self.view(self.raw[ofs:ofs+v['byteLength']], v.get('target'))
            return views[i]

        def copy_acc(i):
            if i not in attributes:
                a = g['accessors'][i]
                attributes[i] = len(self.accessors)
                self.accessors.append(dict(a, bufferView=copy_view(a['bufferView'])))
            return attributes[i]

        for i, mesh in enumerate(g['meshes']):
            if mesh['name'].startswith(('乔木', '远树')):
                continue
            for part in mesh['primitives']:
                part['indices'] = copy_acc(part['indices'])
                part['attributes'] = {k:copy_acc(v) for k,v in part['attributes'].items()}
            retained[i] = len(self.meshes)
            self.meshes.append(mesh)
        for image in g['images']:
            image['bufferView'] = copy_view(image['bufferView'])
        return retained

    def add_materials(self):
        g = self.doc
        view = self.view(ATLAS.read_bytes())
        g['images'].append(dict(bufferView=view, mimeType='image/png', name='原树枝叶 · 四格正交烘焙'))
        g['textures'].append(dict(source=len(g['images'])-1, name='枝叶图集'))
        g['materials'].append(dict(
            name='叶簇 · 球化法线', doubleSided=True, alphaMode='MASK', alphaCutoff=.5,
            pbrMetallicRoughness=dict(baseColorTexture=dict(index=len(g['textures'])-1),
                                      metallicFactor=0, roughnessFactor=.87),
            extras=dict(key='leafCard')))
        self.leaves = len(g['materials'])-1
        self.wood = next(i for i,m in enumerate(g['materials']) if m['extras']['key'] == 'surface')

    def add_tree(self, tree):
        primitives = []
        for part, material in [(tree.wood, self.wood), (tree.crown, self.leaves)]:
            assert len(part.xyz) < 65535
            color = np.clip(np.rint(np.c_[part.color, np.ones(len(part.xyz))]*255), 0, 255).astype('u1')
            attrs = dict(POSITION=self.attribute(to_gl(part.xyz), pos=True),
                         NORMAL=self.attribute(to_gl(part.normal)), COLOR_0=self.attribute(color))
            if part is tree.crown:
                uv = part.uv.copy()
                uv[:, 1] = 1 - uv[:, 1]
                attrs['TEXCOORD_0'] = self.attribute(uv)
            idx = self.attribute(part.faces.ravel().astype('<u2'), index=True)
            primitives.append(dict(attributes=attrs, indices=idx, material=material))
        self.meshes.append(dict(name=tree.name, primitives=primitives,
                                extras=dict(treeType=tree.style, cards=tree.cards,
                                            crownCenter=to_gl(tree.center).tolist())))
        return len(self.meshes)-1

    def replace(self, trees, placements):
        kept = self.keep_other_meshes()
        self.add_materials()
        map_tree = {}
        for node in self.doc['nodes']:
            if 'mesh' not in node:
                continue
            if node['mesh'] in kept:
                node['mesh'] = kept[node['mesh']]
                continue
            placement = placements[node['name']]
            key = placement['style']
            assert self.doc['meshes'][node['mesh']]['name'] == placement['source']
            assert np.max(abs(to_gl(placement['origin']) - node['translation'])) < 1.e-4
            if key not in map_tree:
                map_tree[key] = self.add_tree(trees[key])
            q = placement['yaw']*.5
            node.update(mesh=map_tree[key], rotation=[0., float(np.sin(q)), 0., float(np.cos(q))],
                        scale=[placement['scale'][i] for i in (0, 2, 1)])
            node.setdefault('extras', {}).update(leafTint=placement['tint'], variation=placement['variation'])
        self.doc.update(meshes=self.meshes, accessors=self.accessors, bufferViews=self.views,
                        buffers=[dict(byteLength=len(self.bin))])
        self.doc['asset']['generator'] = '滨江校区 · 叶簇优化副本'
        after = summarize(self.doc)
        assert after['trees'] == self.before['trees']
        assert after['sceneTriangles']-after['treeTriangles'] == self.before['sceneTriangles']-self.before['treeTriangles']
        path = OUT/self.name
        save_glb(path, self.doc, self.bin)
        print('GLB', self.name, self.before, '=>', after, flush=True)
        return dict(before=self.before, after=after, bytes=path.stat().st_size)
