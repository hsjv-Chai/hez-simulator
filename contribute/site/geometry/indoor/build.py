# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the lightweight current-use room cutaways from the shared campus."""
from room_parts import (areas,classroom,passage1,passage2,lobby,canteen,court,
                        auditorium,find,meta,BASE)
import json,gzip,hashlib

SOURCE = '4a91a3c4f488d6a945fa32f9a34366cbf13755e013b353fe10fe35973e3dec4c'
SIGNATURE='dac975531a761ced377903ebc9c44de454f00327629e3f43ae36279fc075a225'

def mesh_signature():
    """Fingerprint usable source data without Blender's mutable file/session IDs."""
    import numpy as np
    from room_data import mesh
    h=hashlib.sha256()
    def add(seq):
        h.update(json.dumps(seq,ensure_ascii=False,separators=(',',':')).encode('utf8'))
        h.update(b'\0')
    used=set()
    for o in meta['objects']:
        add((o['name'],o['room'],o['mesh'],o['modifiers']))
        for mat in ('matrix','root'):
            h.update(np.rint(np.asarray(o[mat])*1e5).astype('<i8').tobytes())
        if o['mesh'] in used:continue
        used.add(o['mesh'])
        v,t,m,n=mesh(o['mesh'])
        add((len(v),len(t),n))
        h.update(np.rint(v*1e5).astype('<i8').tobytes())
        h.update(t.astype('<u4').tobytes())
        h.update(m.astype('<u2').tobytes())
    return h.hexdigest()

def compact_for_picker(record):
    """Drop faces that become zero-area or coincident at the site's 2/2/1 mm grid.
    Retained coordinates are still the original three-decimal world coordinates."""
    import numpy as np
    center=np.asarray(record['center'])
    step=np.asarray([.002,.002,.001])
    used=set()
    keep=[]
    for g in record['groups']:
        tri=np.asarray(g['xyz']).reshape(-1,3,3)
        quant=np.rint((tri-center)/step).astype(np.int64)
        assert quant.min()>=-32768 and quant.max()<=32767
        normal=np.cross(quant[:,1]-quant[:,0],quant[:,2]-quant[:,0])
        valid=np.any(normal!=0,axis=1)
        for i in np.flatnonzero(valid):
            key=tuple(sorted(map(tuple,quant[i])))
            if key in used:valid[i]=False
            else:used.add(key)
        if np.any(valid):
            g['xyz']=tri[valid].reshape(-1).tolist()
            keep.append(g)
    record['groups']=keep
    return record

def build():
    actual=mesh_signature()
    if actual!=SIGNATURE:
        raise ValueError('Review changed model components before using this cutaway mapping. Geometry SHA-256 '+actual)
    if meta['source_sha256']!=SOURCE:print('Regenerated Blender source; matching geometry signature.')
    for key,n in [('24 课桌',48),('24 课椅',48),('后墙 | 储物柜门',39),
                  ('26 候场',4),('27 两侧连凳',133),('28 观众席',280),('29 排 ',740)]:
        assert len(find(key))==n,(key,len(find(key)),n)
    result,sources=[],{}
    functions=(classroom,passage2,passage1,lobby,canteen,court,auditorium)
    for a,func in zip(areas(),functions,strict=True):
        func(a)
        record=compact_for_picker(a.export())
        result.append(record)
        sources[a.uid]=sorted(a.source)
    payload=json.dumps(dict(areas=result),ensure_ascii=False,separators=(',',':'),
        allow_nan=False).encode('utf8')
    (BASE/'indoor.json').write_bytes(payload)
    (BASE/'sources.json').write_text(json.dumps(dict(scene=meta['scene'],
        sha256=meta['source_sha256'],geometry_sha256=actual,objects=sources),ensure_ascii=False,indent=2),encoding='utf8')
    print('bytes',len(payload),'gzip',len(gzip.compress(payload,9,mtime=0)))
    print(hashlib.sha256(payload).hexdigest())
if __name__=='__main__':build()
