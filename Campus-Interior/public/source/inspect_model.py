"""Verify mesh topology, spatial data, materials and camera settings in Blender.
Read-only unless explicitly given --record with a new file as argument.
"""
from pathlib import Path
import sys, hashlib, json, argparse
import bpy, numpy as np

db=bpy.data
def sha(f):
    with f.open('rb')as src:return hashlib.file_digest(src,'sha256').hexdigest()
def jhash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def add(h,data,name,width,fmt='f4'):
    v=np.empty(len(data)*width,dtype=fmt)
    data.foreach_get(name,v);h.update(v)
def geometry(m):
    h=hashlib.sha256()
    add(h,m.vertices,'co',3)
    add(h,m.loops,'vertex_index',1,'i4')
    add(h,m.polygons,'loop_start',1,'i4')
    add(h,m.polygons,'material_index',1,'i4')
    return (m.name,h.hexdigest(),[a.name if a else '' for a in m.materials])
def cloud(p):
    h=hashlib.sha256()
    for k in ('position','radius','survey_rgb','source_rgb'):
        if k=='position':add(h,p.attributes[k].data,'vector',3)
        elif k=='radius' and p.attributes.get(k):add(h,p.attributes[k].data,'value',1)
        elif k in p.color_attributes:add(h,p.color_attributes[k].data,'color',4)
    return (p.name,h.hexdigest())
def camera(obj):
    c=obj.data;d=c.dof
    return (obj.name,tuple(obj.location),tuple(obj.rotation_euler),tuple(obj.rotation_quaternion),
        c.type,c.lens,c.shift_x,c.shift_y,c.sensor_width,c.clip_start,c.clip_end,
        d.use_dof,d.focus_distance,d.aperture_fstop)
def structure():
    images=sorted((x.name,hashlib.sha256(x.packed_file.data).hexdigest(),x.colorspace_settings.name)
        for x in db.images if Path(x.filepath).parent.name in ('textures','lut'))
    return dict(meshes=len(db.meshes),materials=len(db.materials),clouds=len(db.pointclouds),
        vertices=sum(len(m.vertices)for m in db.meshes),
        mesh_polygons=sum(len(m.polygons)for m in db.meshes),
        objects=len(db.objects),camera_data=len(db.cameras),lights=len(db.lights),
        mesh_sha256=jhash(sorted(geometry(m)for m in db.meshes)),
        cloud_sha256=jhash(sorted(cloud(p)for p in db.pointclouds)),
        camera_sha256=jhash(sorted(camera(o)for o in db.objects if o.type=='CAMERA')),
        image_sha256=jhash(images),display_images=len(images),
        by_scene=[(s.name[:2],len(s.objects),s.camera.name if s.camera else '',
            [(m.frame,m.camera.name if m.camera else '') for m in s.timeline_markers])for s in sorted(db.scenes,key=lambda x:x.name)])
def release(path,check):
    info=structure()
    if check:
        assert not db.libraries and not db.sounds and not db.movieclips and not db.fonts
        assert all(not t.use_module for t in db.texts)
        assert all(not c.background_images for c in db.cameras)
        assert all(i.source=='FILE' and i.packed_file and i.filepath.startswith('//') and
            all(p.filepath==i.filepath for p in i.packed_files)for i in db.images)
        assert len(db.images)==info['display_images']
        if path.stem=='Campus-Ten-Views':
            assert len(db.scenes)==10 and len(db.images)==39
            for sc in db.scenes:
                assert sc.render.engine=='CYCLES' and sc.camera
                assert (sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage)==(4096,2304,100)
                assert sc.render.image_settings.color_depth=='16'
                assert sc.render.compositor_device=='CPU'
    info['scene_content_sha256']=jhash(info.pop('by_scene'))
    return dict(model=path.name,sha256=sha(path),bytes=path.stat().st_size,content=info,
        scenes=[s.name for s in sorted(db.scenes,key=lambda x:x.name)],
        background_slots=sum(len(c.background_images) for c in db.cameras),
        packed_images=sum(1 for i in db.images if i.packed_file),linked_libraries=len(db.libraries))
def run():
    parser=argparse.ArgumentParser()
    parser.add_argument('--record',type=Path);parser.add_argument('--baseline',type=Path)
    parser.add_argument('--editing-copy',action='store_true')
    opts=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    path=Path(db.filepath)
    report=release(path,not opts.editing_copy)
    if opts.baseline:
        prev=json.loads(opts.baseline.read_text())['content']
        diff=[s for s in prev if prev[s]!=report['content'][s]]
        assert not diff,('Content mismatch',diff)
    if opts.record:
        with opts.record.open('x')as f:json.dump(report,f,indent=2,ensure_ascii=False);f.write('\n')
    else:
        assert report==json.loads((path.parent/'validation'/(path.stem+'.json')).read_text())
    print('OK',path.name,len(report['scenes']),report['content']['mesh_polygons'],report['packed_images'],flush=True)
if __name__=='__main__':run()
