# SPDX-License-Identifier: GPL-3.0-or-later
"""Static validation and vertical tap tests against the delivered triangles.

Can run without Blender or the mesh intermediates.
"""
import argparse,gzip,hashlib,json,re
from collections import Counter
from pathlib import Path
import numpy as np
import shapely as sh

BASE=Path(__file__).resolve().parent
SAMPLES={
    'zhongyun-class2':[
        ('学生课桌',1.548,87.534,5.317),('学生座椅',2.216,87.716,5.013),
        ('储物柜',-3.095,86.543,5.683),('讲台地台',5.721,86.320,4.702),
        ('教室地面',-.287,88.722,4.552)],
    'zhongyun-south2':[
        ('二层南廊地面',.967,82.147,4.552),('红砖柱',6.033,81.168,6.402),
        ('走廊栏杆',2.869,81.078,5.692)],
    'zhongyun-south1':[
        ('一层南廊地面',1.806,81.509,1.104),('红砖柱',-3.255,80.914,2.919),
        ('栏杆',.097,81.107,2.24)],
    'heqin-lobby':[('门厅地面',147.379,213.281,.846),('木条座椅',143.442,215.587,1.324)],
    'canteen-dining':[('餐桌',-105.439,202.618,1.352),('西侧取餐台',-120.505,198.886,2.292),
        ('餐厅地面',-109.906,202.211,.57)],
    'gym-court':[('木地板',81.585,45.401,1.963),('看台座椅',73.899,34.532,7.126),
        ('篮圈',87.373,47.789,5.079)],
    'music-auditorium':[('舞台',-118.11,138.088,1.698),('观众座椅',-110.388,129.648,2.190),
        ('观众席台阶',-100.944,120.573,3.416),('上台踏步',-123.828,129.306,1.698),
        ('前排窄桌',-117.302,132.551,1.642)]
}

def ray(tri,x,y):
    """Closest hit from +Z, no backface culling."""
    a,b,c=tri.transpose(1,0,2)
    v,w=b-a,c-a
    u=np.asarray([x,y])-a[:,:2]
    def cross(v,w):return v[:,0]*w[:,1]-v[:,1]*w[:,0]
    d=cross(v,w)
    ok=np.abs(d)>1e-10
    d[~ok]=1.
    s,t=cross(u,w)/d,cross(v,u)/d
    hits=ok&(s>=-1e-6)&(t>=-1e-6)&(s+t<=1+1e-6)
    assert np.any(hits),(x,y)
    z=np.where(hits,a[:,2]+s*v[:,2]+t*w[:,2],-np.inf)
    return int(z.argmax()),float(z.max())

def normals(x):
    return np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])

def audit(area,places):
    uid=area['id']
    assert re.fullmatch('[a-z][a-z0-9-]{1,46}',uid)
    assert area['place'] in places
    assert area['floor'] and area['label']
    shape=sh.Polygon(area['boundary'])
    assert shape.is_valid and shape.is_simple and shape.area>50
    center=np.asarray(area['center'])
    assert shape.contains(sh.Point(*center[:2]))
    groups=area['groups']
    merged=set()
    for g in groups:
        assert set(g)=={'part','color','xyz'}
        assert re.fullmatch('#[A-Fa-f0-9]{6}',g['color'])
        assert 0<len(g['part'])<=60 and not re.search('泳池|历史|示意|活动方案|演出',g['part'])
        assert len(g['xyz']) and len(g['xyz'])%9==0
        merged.add((g['part'],g['color']))
    assert len(merged)==len(groups)
    xyz=np.vstack([np.asarray(g['xyz']).reshape(-1,3,3) for g in groups])
    labels=np.asarray([g['part'] for g in groups for _ in range(len(g['xyz'])//9)])
    vv=xyz.reshape(-1,3)
    assert np.all(np.isfinite(vv)) and np.array_equal(vv,vv.round(3))
    assert abs(max(np.ptp(vv[:,:2],axis=0))-area['span'])<1e-5
    assert np.min(vv[:,2])<=center[2]<=np.max(vv[:,2])
    assert np.min(np.linalg.norm(normals(xyz),axis=1))>1e-6
    assert len({tuple(sorted(map(tuple,tri))) for tri in xyz})==len(xyz)
    assert (vv[:,0]>-249).all() and (vv[:,0]<291).all()
    assert (vv[:,1]>-19).all() and (vv[:,1]<281).all()
    flat=xyz[np.abs(normals(xyz)[:,2])>1e-5,:,:2]
    surface=sh.union_all(sh.polygons(flat),grid_size=.001)
    gaps=shape.difference(surface).area
    assert gaps/shape.area<.0001,(uid,gaps)
    unit=np.asarray([.002,.002,.001])
    encoded=np.rint((xyz-center)/unit)
    assert np.max(np.abs(encoded))<32768
    packed=encoded.astype('<i2')*unit+center
    collapsed=int((np.linalg.norm(normals(packed),axis=1)<1e-10).sum())
    assert collapsed==0
    assert len({tuple(sorted(map(tuple,tri))) for tri in encoded})==len(xyz)
    for part,x,y,z in SAMPLES[uid]:
        assert shape.contains(sh.Point(x,y)),(uid,part,'outside')
        for tri in (xyz,packed):
            i,h=ray(tri,x,y)
            assert labels[i]==part and abs(z-h)<.004,(uid,x,y,z,part,h,labels[i])
    print(uid,len(xyz),'triangles,',len(SAMPLES[uid]),'probes x 2,',
          'coverage',round(100*(1-gaps/shape.area),5),'%, collapsed',collapsed)
    return {'id':uid,'place':area['place'],'label':area['label'],'floor':area['floor'],
            'groups':len(groups),'triangles':len(xyz),'span':area['span'],
            'center':center.tolist(),'area_m2':round(shape.area,3),
            'uncovered_m2':round(gaps,5),'collapsed_after_packing':collapsed,
            'vertical_probes':SAMPLES[uid]}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--places',type=Path,help='../../lib/places.json')
    opts=ap.parse_args()
    path=opts.places or BASE.parents[1]/'lib'/'places.json'
    places={o['id'] for o in json.loads(path.read_bytes())}
    payload=(BASE/'indoor.json').read_bytes()
    rows=json.loads(payload)['areas']
    assert [a['id'] for a in rows]==list(SAMPLES.keys())
    reports=[audit(a,places) for a in rows]
    stats={'sha256':hashlib.sha256(payload).hexdigest(),'bytes':len(payload),
        'gzip_bytes':len(gzip.compress(payload,9,mtime=0)),
        'triangles':sum(r['triangles'] for r in reports),
        'groups':sum(r['groups'] for r in reports),
        'probes':sum(len(r['vertical_probes']) for r in reports)}
    print(stats)
    assert stats['triangles']<65000
    footprint={a['id']:sh.Polygon(a['boundary']) for a in rows}
    r=footprint['zhongyun-class2']
    p=footprint['zhongyun-south2']
    q=footprint['zhongyun-south1']
    # Two elevations legitimately overlap in plan. The classroom and passage
    # meet in the thickness of a single wall only.
    assert p.intersection(q).area>.99*p.area
    assert r.intersection(p).area<2.0
    assert r.intersection(q).area<3.0
    for a,b in [('heqin-lobby','canteen-dining'),('gym-court','music-auditorium')]:
        assert footprint[a].disjoint(footprint[b])
    if (BASE/'sources.json').is_file():
        src=json.loads((BASE/'sources.json').read_bytes())
        assert src['scene'].startswith('31 ')
        used=set()
        for group,objects in src['objects'].items():
            assert group in footprint
            used.update(objects)
            assert not any(re.search('泳池|演出示意|活动方案|历史|琴房|钢琴',s) for s in objects)
        stats['unique_sources']=len(used)
    (BASE/'audit.json').write_text(json.dumps({**stats,'areas':reports},ensure_ascii=False,indent=2),
                                   encoding='utf8')
if __name__=='__main__':main()
