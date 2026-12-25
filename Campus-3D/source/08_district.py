"""Crop OpenStreetMap ways to an exterior-context layer.
Source: https://api.openstreetmap.org/api/0.6/map?bbox=120.1250,30.1730,120.1425,30.1875
© OpenStreetMap contributors, ODbL 1.0. Geometry only. No imagery.
"""
from pathlib import Path
import xml.etree.ElementTree as ET, json,sys
import numpy as np
from shapely.geometry import Polygon,box,LineString
root=Path(__file__).resolve().parent.parent
def convert(src):
    osm=ET.parse(src)
    nodes={n.get('id'): (round((float(n.get('lon'))-120.133214)*96312,3),round((float(n.get('lat'))-30.178533)*110856,3)) for n in osm.iter('node')}
    data={}
    outer=box(-781,-596,889,975)
    for w in osm.iter('way'):
        t={s.get('k'):s.get('v') for s in w.iter('tag')}
        if not ('building' in t or t.get('highway') in ('primary','secondary','residential','tertiary','trunk','unclassified') or t.get('natural')=='water' or 'waterway' in t):continue
        points=[nodes[n.get('ref')] for n in w.iter('nd')]
        m=LineString(points)
        if m.disjoint(outer):continue
        if 'building' in t and (len(points)<4 or Polygon(points).area<42):continue
        allow=['building','building:levels','height','highway','width','natural','waterway','lanes']
        data[w.get('id')]=dict(tag={k:v for k,v in t.items() if k in allow},xy=points)
    info=dict(credit='© OpenStreetMap contributors | ODbL 1.0 | https://www.openstreetmap.org/copyright',origin_lon_lat=[120.133214,30.178533],axes='local east, north',ways=data)
    (root/'reference/osm-district.json').write_text(json.dumps(info,ensure_ascii=False,separators=(',',':')))
    print(len(data),'ways',sum('building' in q['tag'] for q in data.values()),'buildings')
if __name__=='__main__':convert(Path(sys.argv[1])/'work'/'district.osm')
