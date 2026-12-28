#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Compact joint-campus geometry. No pictures, source paths or Blender metadata."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from array import array
import gzip, json, math, re, struct, sys

def read(file):
    return json.loads(file.read_text(encoding='utf-8'))

def dump(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode()

def as_ring(points):
    assert len(points)>=3
    assert all(len(p)==2 and all(math.isfinite(v) for v in p) for p in points)
    return [[round(v,3) for v in p] for p in points]

def pack(name, origin, unit, groups, folder):
    rows=[]
    xyz=array('h')
    for group in groups:
        coords=group['xyz']
        if not coords:
            continue
        assert len(coords)%9==0 and re.fullmatch('#[0-9a-fA-F]{6}', group['color'])
        place=group.get('place','')
        part=group.get('part','')
        assert place=='' or place in allowed,(name,place)
        assert isinstance(part,str) and len(part)<=60,part
        pos=len(xyz)
        for i,x in enumerate(coords):
            j=i%3
            step=round((x-origin[j])/unit[j])
            if not -32768<=step<=32767:
                raise ValueError((name,part,x,origin[j],unit[j]))
            xyz.append(step)
        rows.append([place,part,group['color'],len(xyz)-pos,int(bool(group.get('decor')))])
    assert rows and xyz
    if sys.byteorder!='little':
        xyz.byteswap()
    header=dump(dict(v=1,o=origin,u=unit,g=rows))
    raw=struct.pack('<I',len(header))+header+xyz.tobytes()
    assert len(raw)<16*1024*1024
    body=gzip.compress(raw,compresslevel=8,mtime=0)
    digest=sha256(body).hexdigest()
    url='/picker/'+name+'-'+digest[:12]+'.dat'
    (folder/url.lstrip('/')).write_bytes(body)
    print('%s: %d groups / %d triangles / %d bytes'%(name,len(rows),len(xyz)//9,len(body)))
    return dict(url=url,sha256=digest,bytes=len(body),count=len(xyz)//9)

def pack_all(outside,inside,site,plan):
    static=site/'public'
    (static/'picker').mkdir(parents=True,exist_ok=True)
    metadata=read(plan/'meta.json')
    assert [metadata[k] for k in ('west','south','east','north')]==[-249,-19,291,281]
    for f in metadata['files']:
        assert f['file'] in ('ground.svg','overview.svg')
        vector=(plan/f['file']).read_bytes()
        assert sha256(vector).hexdigest()==f['sha256']
        (static/'picker'/f['file']).write_bytes(vector)
    (static/'picker/plan.json').write_bytes((plan/'meta.json').read_bytes())
    labels=metadata['labels']
    assert labels and all(p['place'] in allowed for p in labels)
    outdoor=read(outside)
    areas=read(inside)['areas']
    zones=[]
    for z in outdoor['zones']:
        assert z['place'] in allowed,z['place']
        zone=dict(place=z['place'],polygon=as_ring(z['polygon']),priority=z.get('priority',0))
        if z.get('label'):
            zone['label']=str(z['label'])
            assert len(zone['label'])<=60
        zones.append(zone)
    rooms=[]
    for area in areas:
        key=area['id']
        assert re.fullmatch('[a-z][a-z0-9-]{1,46}',key) and not any(r['id']==key for r in rooms)
        assert area['place'] in allowed
        card={k:area[k] for k in ['id','place','floor','label','center','span']}
        card['footprints']=[as_ring(p) for p in (area.get('footprints') or [area['boundary']])]
        assert 1<=card['span']<=125 and len(card['center'])==3
        origin=[round(x,3) for x in card['center']]
        # Two millimetres for interiors, with room to represent long galleries.
        card['file']=pack(key,origin,[.002,.002,.001],area['groups'],static)
        rooms.append(card)
    exterior=pack('campus',[18,131,24],[.01,.01,.001],outdoor['groups'],static)
    model=dict(frame='bj31',extent=[-249,-19,291,281],exterior=exterior,zones=zones,rooms=rooms,labels=labels)
    (site/'lib/coverage.json').write_bytes(dump(model)+b'\n')
    print('%d zones, %d indoor areas, %d total packed bytes'%(len(zones),len(rooms),
        sum(v['file']['bytes'] for v in rooms)+exterior['bytes']))

if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('outside',type=Path)
    p.add_argument('inside',type=Path)
    p.add_argument('site',type=Path,help='site root containing lib/places.json and public/')
    p.add_argument('--plan',type=Path,default=Path(__file__).resolve().parent/'plan')
    args=p.parse_args()
    allowed={r['id'] for r in read(args.site/'lib/places.json')}
    pack_all(args.outside,args.inside,args.site,args.plan)
