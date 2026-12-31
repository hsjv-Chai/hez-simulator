"""Reproject actual upper/lower brick vertices with the saved cameras.
Run in a clean background Blender process. This check uses neither nominal
building dimensions nor any fitted camera JSON. No action is saved in the file.
"""
from pathlib import Path
import bpy, hashlib, json
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
MODEL=Path(bpy.data.filepath)
WINDOW=bpy.context.window
def sha():
    with MODEL.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def mesh_points(obj,deps):
    active=obj.evaluated_get(deps)
    data=active.data
    vertices=np.empty(3*len(data.vertices),dtype='f4')
    data.vertices.foreach_get('co',vertices)
    m=np.asarray(active.matrix_world,dtype='f8')
    return vertices.reshape(-1,3).astype('f8')@m[:3,:3].T+m[:3,3]

def contact(lower,upper):
    # Vertices on top of the rectangular piers and at the feet of the
    # crown corners. Discard interior returns; shared endpoints lie on
    # the two outside faces. Each such corner has two endpoints.
    a=lower[lower[:,2]>np.max(lower[:,2])-1e-5]
    b=upper[upper[:,2]<np.min(upper[:,2])+1e-5]
    a,b=np.unique(a,axis=0),np.unique(b,axis=0)
    delta=np.linalg.norm(a[:,None,:]-b[None,:,:],axis=2)
    i,j=np.nonzero(delta<.00005)
    assert len(i)==len(set(i))==len(set(j))==8,(len(a),len(b),len(i))
    return a[i],b[j]

def project(scene,deps,pts):
    render=scene.render
    camera=scene.camera.evaluated_get(deps)
    w,h=render.resolution_x,render.resolution_y
    clip=np.array(camera.calc_matrix_camera(deps,x=w,y=h,scale_x=render.pixel_aspect_x,scale_y=render.pixel_aspect_y),dtype='f8')
    view=np.linalg.inv(np.array(camera.matrix_world.normalized(),dtype='f8'))
    screen=np.column_stack((pts,np.ones(len(pts))))@(clip@view).T
    assert np.min(screen[:,3])>0
    ndc=screen[:,:2]/screen[:,3:]
    return (ndc*[.5,-.5]+.5)*[w,h]

def main():
    native=sha()
    scenes={int(s.name[:2]):s for s in bpy.data.scenes}
    root=bpy.data.objects['◎ 方塔玻璃楼梯间']
    cap=bpy.data.objects['◎ 楼梯间塔冠']
    assert cap.parent==root
    followers=[o for o in root.children_recursive if o.type=='MESH' and not o.hide_render]
    assert len(followers)==31
    def part(prefix):
        matches=[o for o in followers if o.name.startswith(prefix)]
        assert len(matches)==1,prefix
        return matches[0]
    lower=part('梯厅 · 双侧砖垛与石材基脚')
    upper=part('砖角柱 · 四边下段')
    assert upper in cap.children_recursive
    studied={13:[1],14:[1],16:[1,2,3],17:[1,2],18:[1],22:range(1,361)}
    records=[];cameras=[];reference=None;worst=0.
    # The three point-only scenes intentionally have no solid building.
    for number,s in sorted(scenes.items()):
        if number in (3,7,8):continue
        WINDOW.scene=s
        layer=bpy.context.view_layer
        layer.update()
        deps=bpy.context.evaluated_depsgraph_get()
        for o in followers:
            assert layer.objects.get(o.name)==o and o.visible_get(view_layer=layer),(number,o.name)
        for o in (lower,upper):
            linked=[item for item in layer.objects if item.type=='MESH' and item.data==o.data and not item.hide_render]
            assert linked==[o],(number,o.name,[item.name for item in linked])
        xyz={o:mesh_points(o,deps) for o in followers}
        if reference is None:reference=xyz
        maximum=max(np.linalg.norm(xyz[o]-reference[o],axis=1).max(initial=0.) for o in followers)
        assert maximum<.00001,(number,maximum)
        a,b=contact(xyz[lower],xyz[upper])
        gap=np.linalg.norm(a-b,axis=1).max()
        records.append(dict(scene=number,objects=len(xyz),vertices=sum(map(len,xyz.values())),
                            maxSceneChangeM=float(maximum),pairs=len(a),max3dGapMm=float(gap*1e3)))
        original=s.frame_current
        for f in studied.get(number,[]):
            s.frame_set(f)
            layer.update()
            dep=bpy.context.evaluated_depsgraph_get()
            lo,hi=contact(mesh_points(lower,dep),mesh_points(upper,dep))
            assert np.max(np.abs(a-lo))<1e-5 and np.max(np.abs(b-hi))<1e-5
            pa,pb=project(s,dep,lo),project(s,dep,hi)
            residual=np.linalg.norm(pa-pb,axis=1)
            assert residual.max()<.01,(number,f,residual)
            worst=max(worst,float(residual.max()))
            entry=dict(scene=number,frame=f,camera=s.camera.get('id',''),maxPx=round(float(residual.max()),7))
            if number!=22:
                w,h=s.render.resolution_x,s.render.resolution_y
                entry['film']=[w,h]
                entry['lowerXY']=pa.round(5).tolist()
                entry['upperXY']=pb.round(5).tolist()
                entry['pairsInsideFilm']=int(np.all((pa>=0)&(pa<[w,h]),axis=1).sum())
            cameras.append(entry)
        s.frame_set(original)
        print('Shared tower',number,records[-1]['vertices'],'vertices, projected poses',len(studied.get(number,[])),flush=True)
    assert len(records)==19 and len(cameras)==368
    same=next(e for e in cameras if e['camera']=='jointSame')
    assert same['scene']==16 and same['frame']==1 and same['film']==[1884,1452] and same['pairsInsideFilm']>=4,same
    assert native==sha()
    out=dict(native=native,method='All visible static stair meshes in the saved model are evaluated in each solid scene. Pair unique vertices by position at the minimum crown and maximum wall heights, independent of the fitted dimensions. Project the same eight pairs with the active Blender film matrices, including shift, at scene resolution. Errors describe the model seam, not site accuracy or occlusion. Only scene 22 visibility is separately ray tested.',
             scenes=records,projected=cameras,totalPairs=8*len(cameras),largestProjectedGapPx=round(worst,7),problemShotMaxPx=same['maxPx'])
    (ROOT/'validation/seam-views.json').write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
    print('Shared meshes in',len(records),'scenes.',len(cameras),'camera poses, screenshot',same['maxPx'],'pixels, worst',worst)

if __name__=='__main__':main()
