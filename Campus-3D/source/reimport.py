"""Blender GLB readback comparison in a clean background session."""
from pathlib import Path
import bpy,numpy as np,json,sys
root=Path(__file__).resolve().parent.parent
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(root/'滨江校区.glb'))
sc=bpy.context.scene
bpy.context.view_layer.update()
summary={'meshObjects':0,'uniqueMeshes':len(bpy.data.meshes),'triangles':0,'images':len(bpy.data.images)}
lo=np.full(3,np.inf);hi=-lo
for o in sc.objects:
    if o.type!='MESH':continue
    me=o.data;summary['meshObjects']+=1;summary['triangles']+=len(me.loop_triangles)
    v=np.c_[np.array(o.bound_box),np.ones(8)]@np.array(o.matrix_world).T
    lo=np.minimum(lo,v.min(0)[:3]);hi=np.maximum(hi,v.max(0)[:3])
summary.update(bounds=[lo.tolist(),hi.tolist()],dimensions=(hi-lo).tolist())
# Confirm both components carry baked shade in the standard color attribute.
# Check the source primitives as well as Blender's conversion to color layers.
import struct
shading={}
for file in ['滨江校区.glb','reference/街区环境.glb']:
    with (root/file).open('rb') as handle:
        magic,ver,total,n,kind=struct.unpack('<4sIII4s',handle.read(20))
        assert magic==b'glTF' and ver==2 and kind==b'JSON'
        gltf=json.loads(handle.read(n))
    attrs=[p['attributes'] for m in gltf['meshes'] for p in m['primitives']]
    assert attrs and all('COLOR_0' in a for a in attrs)
    acc=gltf['accessors']
    assert all(acc[a['COLOR_0']]['count']==acc[a['POSITION']]['count'] for a in attrs)
    leaves=[i for i,mat in enumerate(gltf['materials']) if mat.get('extras',{}).get('key')=='spray']
    assert len(leaves)==1
    leaf_idx=leaves[0]
    assert gltf['materials'][leaf_idx]['alphaMode']=='MASK'
    sampled=[p for m in gltf['meshes'] for p in m['primitives'] if p['material']==leaf_idx]
    assert len(sampled)>0 and all('TEXCOORD_0' in p['attributes'] for p in sampled)
    shading[file]=dict(primitivesWithColor=len(attrs),positions=sum(acc[a['POSITION']]['count'] for a in attrs),
        leafBatches=len(sampled),images=len(gltf['images']))
summary.update(shading=shading,meshesWithColorLayers=sum(bool(m.color_attributes) for m in bpy.data.meshes))
print('Readback',summary,flush=True)
assert summary['meshesWithColorLayers']==summary['uniqueMeshes']
assert summary['triangles']>1000000 and summary['images']>20
assert lo[0]<-230 and hi[0]>260 and hi[1]>240 and hi[2]>48 and hi[2]<68
assert all(a.packed_file for a in bpy.data.images)
# Confirm glTF alpha survived an actual importer. A black, opaque proxy leaf
# is not equivalent even when the JSON happens to be well-formed.
ma=next(m for m in bpy.data.materials if m.name.startswith('叶丛'))
nodes=ma.node_tree.nodes
pl=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
assert pl.inputs['Alpha'].is_linked
img=next(n.image for n in nodes if n.type=='TEX_IMAGE' and n.image)
data=np.empty(len(img.pixels),dtype='f')
img.pixels.foreach_get(data)
rgba=data.reshape(-1,4)
solid=float(np.mean(rgba[:,3]>.364))
assert .21<solid<.86
summary.update(alphaLayer=ma.name,alphaLink=True,opaqueFraction=round(solid,3))
(root/'validation'/'glb-readback.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False))
