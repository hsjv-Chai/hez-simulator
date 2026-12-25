"""Independent 3-D distance checks, on a stratified sample of image returns.
The scores include outliers from vegetation, nearby objects and reconstruction
noise. They are residuals of alignment, not a survey accuracy claim."""
import json
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
src=Path(__file__).resolve().parent
root=src.parent
def assembly_tree(items):
    verts=[];faces=[];offset=0
    for o in items:
        if o.type!='MESH' or o.hide_viewport:continue
        m=o.data;m.calc_loop_triangles()
        p=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',p)
        q=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',q)
        transform=np.array(o.matrix_world,dtype='f')
        verts.append(p.reshape(-1,3)@transform[:3,:3].T+transform[:3,3])
        faces.append(q.reshape(-1,3)+offset);offset+=len(m.vertices)
    if not verts:return None
    v=np.concatenate(verts);f=np.concatenate(faces)
    return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True),v.min(0),v.max(0)
def assess(groups,work):
    a=np.load(root/'reference/photo-cloud.npz')
    p=a['position']*.01
    r,g,b=a['color'].astype('i').T
    use=(p[:,2]>2.7)&(p[:,2]<54)&~((g-b>11)&(g-r>=-2)&(g-r+g-b>15))
    p=p[use]
    RNG=np.random.default_rng(2026)
    stats=[]
    for path,g in list(groups.items()):
        if '/' not in path or not path[:2] in ['01','02','03','04','05','06','07','09','10']:continue
        if path.endswith(('广场铺装','赤子广场','田径场','东南球场','步道与廊架','北侧服务带','路灯与座椅','围栏与出入口','水滴与碎心湖')):continue
        result=assembly_tree(g.objects)
        if result is None:continue
        tree,lo,hi=result
        pts=np.where(((p>lo-.6)&(p<hi+.6)).all(1))[0]
        if len(pts)<48:continue
        v=p[RNG.choice(pts,min(len(pts),5000),replace=False)]
        hit=[tree.find_nearest(Vector(row)) for row in v]
        diff=v-np.array([r[0] for r in hit])
        d=np.linalg.norm(diff,axis=1)
        q=np.percentile(d,[50,75,90])
        bias=np.median(diff[d<2.],axis=0) if np.any(d<2.) else np.full(3,np.nan)
        label=path.split('/')[-1]
        print(label,len(pts),np.round(q,2),'offset',np.round(bias,2),flush=True)
        stats.append(dict(group=path,count=len(pts),sample=len(v),median=round(q[0],3),p75=round(q[1],3),p90=round(q[2],3),medianVector=bias.round(4).tolist()))
        del result,tree
    (work/'logs'/'alignment.json').write_text(json.dumps(stats,ensure_ascii=False,indent=1))
def groundtest(groups,work):
    result=assembly_tree(o for path,g in groups.items() if path[:2] in ['08','07','01','02','03','04','05','06','09','10'] and not path.startswith('09 小品') for o in g.objects)
    terrain=result[0]
    S=json.loads((root/'reference/calibration.json').read_text())['units_to_m']
    errors=[]
    for path,g in groups.items():
        if not (path.startswith(('14','09 小品','11 '))) or '/' not in path:continue
        for o in g.objects:
            if o.type!='MESH' or not o.name.startswith(('长椅','比例人','果皮箱','路桩','校园灯','香樟','悬铃木','榉树','常绿阔叶','水杉','槭树','桧柏','垂柳')):continue
            x,y,z=o.matrix_world.translation
            hit=terrain.ray_cast(Vector((x,y,z+2.54)),Vector((0,0,-1.)),5.2)[0]
            delta=z-hit[2] if hit is not None else 999.
            if o.name.startswith(('香樟','悬铃木','榉树','常绿阔叶','水杉','槭树','桧柏','垂柳')):
                if -.481<delta<.075:continue
            elif abs(delta)<.072:continue
            errors.append([o.name,*np.round(np.array([x,y,z,delta])/S,3).tolist()])
    (work/'logs'/'ground.json').write_text(json.dumps(errors,ensure_ascii=False))
    print('Check contact',len(errors),errors[:6],flush=True)

def contact_fit(groups):
    """Align the foot of street furniture to the actual paving/step height."""
    bpy.context.view_layer.update()
    terrain=assembly_tree(o for path,g in groups.items() if path[:2] in ['08','07','01','02','03','04','05','06','09','10'] and not path.startswith('09 小品') for o in g.objects)[0]
    n=0
    for path,g in groups.items():
        if not path.startswith(('14','09 小品')) or '/' not in path: continue
        for o in g.objects:
            if o.type!='MESH' or not o.name.startswith(('长椅','比例人','果皮箱','路桩','校园灯')):continue
            x,y,z=o.matrix_world.translation
            p=terrain.ray_cast(Vector((x,y,z+.38)),Vector((0,0,-1.)),.76)[0]
            if p is None:continue
            o.location.z=p.z-.005
            n+=1
    print('Aligned with hardscape:',n,flush=True)
