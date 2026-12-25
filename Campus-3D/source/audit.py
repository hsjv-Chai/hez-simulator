"""QA for native project data and flights. No script in the .blend is executed."""
from pathlib import Path
import json,numpy as np,sys,math,bpy
from mathutils import Vector,Quaternion,Matrix
src=Path(__file__).resolve().parent
root=src.parent
sys.path.insert(0,str(src))
live=bpy.data.filepath!=''
if not live:
    import studio
    studio.assemble()
scenes=sorted(bpy.data.scenes,key=lambda sc:sc.name)
assert len(scenes)==5
site,city,survey,flight,compare=scenes
objects=[o for o in city.objects if o.type=='MESH' and not o.hide_render and not o.hide_viewport]
def trace():
    previous=bpy.context.scene
    bpy.context.window.scene=city
    bpy.context.view_layer.update()
    om=[]
    for o in objects:
        if o.name.startswith('远景'):continue
        lo,hi=map(Vector,(o.bound_box[0],o.bound_box[6]))
        mid=o.matrix_world@((lo+hi)*.5)
        if mid.z+o.dimensions.z*.5 < 5:continue
        inv=o.matrix_world.inverted_safe()
        A=np.array(o.matrix_world.to_3x3())
        extent=np.abs(A)@np.array(hi-lo)*.5
        om.append((o,inv,np.array(mid),extent,np.array(lo),np.array(hi)))
    centre=np.array([d[2] for d in om]);ext=np.array([d[3] for d in om])
    print('Possible occluders',len(om),flush=True)
    poses=[]
    sections=json.loads(flight['章节'])
    for mark,section in zip(sorted(flight.timeline_markers,key=lambda p:p.frame),sections):
        assert mark.frame==section['begin']
        obj=mark.camera
        flight.frame_set(mark.frame)
        assert flight.camera==obj, (mark.name,flight.camera.name,obj.name)
        action=obj.animation_data.action
        ch=action.layers[0].strips[0].channelbag(action.slots[0])
        curves=ch.fcurves
        fields={(c.data_path,c.array_index):c for c in curves}
        assert all(len(c.keyframe_points)==section['keys'] for c in curves)
        for f in sorted(set(range(section['begin'],section['end']+1,3))|{section['end']}):
            p=Vector([fields['location',i].evaluate(f) for i in range(3)])
            q=Quaternion([fields['rotation_quaternion',i].evaluate(f) for i in range(4)]).normalized()
            poses.append((f,p,q))
    flight.frame_set(1)
    # Ray bundle across a ~55 degree viewing cone. Probe only the near-field
    # corridor, not normal features of the scene the camera is observing.
    rays=[Vector((x,y,-1.)).normalized() for x,y in [(0,0),(-.39,0),(.39,0),(0,.246),(0,-.246),(-.52,-.29),(.52,-.29),(-.52,.29),(.52,.29)]]
    centres=np.array([p[1] for p in poses]);blocks=[];near=[]
    deps=bpy.context.evaluated_depsgraph_get()
    for f,p,q in poses:
        R=[q@r for r in rays];hits=[None]*len(rays)
        possible=np.where((np.abs(centre-np.array(p))<=ext+3.).all(axis=1))[0]
        for idx in possible:
            ob,inv,_,_,lo,hi=om[idx]
            origin=inv@p
            for j,rr in enumerate(R):
                d=inv.to_3x3()@rr
                L=d.length
                if L<1.e-8:continue
                hit,at,_,_=ob.ray_cast(origin,d.normalized(),distance=3.*L,depsgraph=deps)
                if not hit:continue
                d0=(at-origin).length/L
                if hits[j] is None or d0<hits[j][0]:hits[j]=(round(d0,3),ob.name)
        rows=[k for k in hits if k is not None]
        if rows:near.append((f,*(min(rows)),len(rows)))
        if hits[0] or len(rows)>4:blocks.append((f,*(min(rows)),len(rows)))
    bpy.context.window.scene=previous
    print('Near',len(near),'centreline or majority',len(blocks),blocks[:8],flush=True)
    return dict(fps=flight.render.fps,frames=flight.frame_end,takes=sections,checkedPoses=len(poses),raysPerPose=len(rays),probeLimitMetres=3.,anyRay=near,centreOrMajority=blocks)
report=trace()
checks=[]
before_compare=bpy.context.scene
bpy.context.window.scene=compare
bpy.context.view_layer.update()
for mark in sorted(compare.timeline_markers,key=lambda m:m.frame):
    compare.frame_set(mark.frame)
    obj=mark.camera;data=obj.data
    assert obj==compare.camera and data.show_background_images and len(data.background_images)==1
    layer=data.background_images[0]
    assert layer.image.packed_file and layer.display_depth=='FRONT' and layer.show_background_image
    assert tuple(layer.image.size)==(2304,1215)
    orig=next(o for o in site.objects if o.type=='CAMERA' and o.get('id')==obj.get('id'))
    assert np.allclose(np.array(orig.matrix_world),np.array(obj.matrix_world),atol=.00025),(mark.name,orig.name,obj.name,orig.matrix_world,obj.matrix_world)
    assert abs(orig.data.lens-data.lens)<.00001
    checks.append(dict(frame=mark.frame,key=obj.get('id'),source=layer.image.name,alpha=round(layer.alpha,3)))
assert len(checks)==25
compare.frame_set(1)
bpy.context.window.scene=before_compare
images=[im for im in bpy.data.images if im.source=='FILE' and im.type=='IMAGE']
missing=[im.name for im in images if not im.packed_file]
assert len(bpy.data.pointclouds)==5 and len(bpy.data.libraries)==0
if live:
    assert not missing and site.camera.get('id')=='hero'
    assert city.camera.get('id')=='city' and survey.camera.get('id')=='hero'
    assert bpy.context.scene==site and len(bpy.data.texts)==1
    assert all(o.data==bpy.data.objects[o.name].data for o in objects)
# Check light visibility per view layer. A hidden reference SUN must not
# contribute in a presentation view, or vice versa.
lightref=json.loads((root/'reference/daylight.json').read_text())
lighting={}
for sc in scenes:
    layer=sc.view_layers[0]
    layer.update()
    suns=[o for o in layer.objects if o.type=='LIGHT' and o.data.type=='SUN' and not o.hide_render]
    if sc==survey:
        assert not suns
        lighting[sc.name]=None
        continue
    assert len(suns)==1,(sc.name,[o.name for o in suns])
    ob=suns[0]
    direction=ob.matrix_world.to_quaternion()@Vector((0,0,1))
    elevation=math.degrees(math.asin(direction.z))
    azimuth=math.degrees(math.atan2(direction.x,direction.y))%360.
    sky=next(n for n in sc.world.node_tree.nodes if n.bl_idname=='ShaderNodeTexSky')
    assert not sky.sun_disc
    assert abs(math.degrees(sky.sun_elevation)-elevation)<.02
    assert abs((math.degrees(sky.sun_rotation)-azimuth+180.)%360.-180.)<.02
    if sc in (flight,compare):
        assert abs(elevation-lightref['solarElevationDeg'])<.005
        assert abs(azimuth-lightref['solarAzimuthFromNorthDeg'])<.005
    else:
        assert 40<elevation<42 and 241<azimuth<243
    lighting[sc.name]=dict(sun=ob.name,elevationDeg=round(elevation,3),azimuthDeg=round(azimuth,3))
counts={}
for sc in scenes:
    geo=[o for o in sc.objects if o.type=='MESH']
    counts[sc.name]=dict(objects=len(sc.objects),meshObjects=len(geo),uniqueMeshes=len({o.data for o in geo}),facesBeforeInstancing=sum(len(m.polygons) for m in {o.data for o in geo}),faces=sum(len(o.data.polygons) for o in geo),cameras=sum(o.type=='CAMERA' for o in sc.objects),camera=sc.camera.name)
summary=dict(blender=bpy.app.version_string,checksOnSavedFile=live,scenes=counts,lighting=lighting,collections=len(bpy.data.collections),pointSamples=sum(len(p.points) for p in bpy.data.pointclouds),materials=len(bpy.data.materials),geographicObjects=len(objects),packedTextures=sum(im.name.startswith('原帧 ')==False and im.packed_file is not None for im in images),referenceStills=checks,externalImages=missing,externalLibraries=len(bpy.data.libraries),groupHandles=sum(o.name.startswith('◎') for o in bpy.data.objects),flights=report)
dest=root/'validation'/'blender.json' if live else Path(sys.argv[sys.argv.index('--')+1])/'logs'/'audit.json'
dest.write_text(json.dumps(summary,ensure_ascii=False,indent=2))
print('Verified',dest,flush=True)
