"""Inspect a Blender 5.3.1 build of the Hangzhou No. 2 High School campus.
Compare the saved scene with the release inventory. Read only, no save.
"""
from pathlib import Path
import bpy,json,hashlib,sys,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
def hashjson(d):return hashlib.sha256(json.dumps(d,sort_keys=True,ensure_ascii=False).encode('utf8')).hexdigest()
def feed(digest,collection,field,dimension,dtype='f4'):
    m=np.empty(len(collection)*dimension,dtype=dtype)
    collection.foreach_get(field,m)
    digest.update(m)
def datahash(mesh):
    h=hashlib.sha256()
    feed(h,mesh.vertices,'co',3)
    feed(h,mesh.loops,'vertex_index',1,'i4')
    feed(h,mesh.polygons,'loop_start',1,'i4')
    feed(h,mesh.polygons,'material_index',1,'i4')
    return h.hexdigest()

R=Path(__file__).resolve().parents[1]
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def fingerprint():
    meshes={}
    for m in bpy.data.meshes:
        slots=[item.name if item else None for item in m.materials]
        meshes[m]=hashjson((datahash(m),slots))
    pointsets={}
    for p in bpy.data.pointclouds:
        h=hashlib.sha256()
        feed(h,p.attributes['position'].data,'vector',3)
        feed(h,p.attributes['radius'].data,'value',1)
        for key in ['survey_rgb','source_rgb']:
            if key in p.color_attributes:feed(h,p.color_attributes[key].data,'color',4)
        pointsets[p]=h.hexdigest()
    def xyz(ob):
        return np.array(ob.matrix_world,dtype='<f4').tobytes().hex()
    frames={}
    for prefix,fr in [('01',1),('02',1),('08',1),('11',49),('11',76),('16',1),('19',1),('21',1),('22',46),('22',181),('22',316)]:
        sc=next(s for s in bpy.data.scenes if s.name.startswith(prefix+' '))
        bpy.context.window.scene=sc
        sc.frame_set(fr)
        bpy.context.view_layer.update()
        def describe(o):
            if o.type=='MESH':key=meshes[o.data]
            elif o.type=='POINTCLOUD':key=pointsets[o.data]
            elif o.type=='CAMERA':
                key=[o.data.lens,o.data.shift_x,o.data.shift_y,o.data.sensor_width]
            else:key=o.type
            return hashjson([o.type,key,xyz(o),o.hide_render])
        observations=sorted(describe(ob) for ob in sc.objects)
        frames[prefix+'.'+str(fr)]={'count':len(observations),'sha256':hashjson(observations)}
    return dict(meshes=len(meshes),meshDigest=hashjson(sorted(meshes.values())),clouds=len(pointsets),
                cloudDigest=hashjson(sorted(pointsets.values())),frames=frames)
def display_assets():
    images={}
    for im in bpy.data.images:
        if Path(im.filepath).parent.name not in ('textures','lut'):continue
        assert im.packed_file and im.packed_file.size>4096
        images[im.name]=[im.filepath,im.colorspace_settings.name,hashlib.sha256(im.packed_file.data).hexdigest()]
    assert len(images)==40
    def val(a):
        if type(a) in (str,int,bool,float) or a is None:return a
        if isinstance(a,bpy.types.ID):return a.name
        try:return list(a)
        except TypeError:return a.__class__.__name__
    def describe(tree):
        nodes=[]
        for n in tree.nodes:
            props={}
            for k in ('blend_type','operation','interpolation','extension','distribution','subsurface_method',
                      'projection','projection_blend','mute','uv_map','attribute_name','mode','image','node_tree'):
                if hasattr(n,k):props[k]=val(getattr(n,k))
            for attr in ['inputs','outputs']:
                props[attr]=[(s.identifier,val(getattr(s,'default_value',None))) for s in getattr(n,attr)]
            if hasattr(n,'color_ramp'):
                props['ramp']=[(r.position,list(r.color)) for r in n.color_ramp.elements]
            nodes.append((n.name,n.bl_idname,props))
        links=sorted((k.from_node.name,k.from_socket.identifier,k.to_node.name,k.to_socket.identifier) for k in tree.links)
        return hashjson([sorted(nodes),links])
    mats={m.name:[list(m.diffuse_color),m.roughness,m.metallic,describe(m.node_tree) if m.node_tree else None] for m in bpy.data.materials}
    cam={c.name:[c.lens,c.shift_x,c.shift_y,c.sensor_width,c.type,c.clip_start,c.clip_end] for c in bpy.data.cameras}
    return dict(textures=len(images)-1,images=hashjson(images),materials=len(mats),shaders=hashjson(mats),
                cameras=len(cam),intrinsics=hashjson(cam))

def describe(public=True):
    if public:
        assert not bpy.data.libraries and not bpy.data.texts[0].use_module
        assert not bpy.data.movieclips and not bpy.data.sounds and not bpy.data.fonts
        assert not any(c.background_images for c in bpy.data.cameras)
        assert len(bpy.data.images)==40
        for image in bpy.data.images:
            assert image.filepath.startswith(('//textures/','//reference/lut/'))
            assert len(image.packed_files)==1 and image.packed_file
            assert image.packed_files[0].filepath==image.filepath
        assert all(p.startswith('//') for p in bpy.utils.blend_paths(absolute=False,packed=True))
    ids=sorted(int(s.name[:2]) for s in bpy.data.scenes)
    assert ids==list(range(1,23))
    sc=next(x for x in bpy.data.scenes if x.name.startswith('22 '))
    assert (sc.frame_start,sc.frame_end,sc.render.fps)==(1,360,30)
    assert sc.camera.parent==bpy.data.objects['◎ 方塔玻璃楼梯间']
    assert bpy.data.objects['◎ 楼梯间塔冠'].parent==sc.camera.parent
    appearance=display_assets()
    geometry=fingerprint()
    return dict(scenes=len(ids),display=appearance,geometry=geometry)

def main():
    record=json.loads((R/'validation'/'model.json').read_text(encoding='utf8'))
    assert sha(Path(bpy.data.filepath))==record['sha256']
    result=describe()
    assert result==record['content']
    print('Verified',result['scenes'],'scenes,',result['geometry']['meshes'],'meshes,',result['geometry']['clouds'],'point clouds, all material graphs, packed images and camera data.')

if __name__=='__main__':main()
