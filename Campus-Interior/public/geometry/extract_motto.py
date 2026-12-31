# SPDX-License-Identifier: GPL-3.0-or-later
"""Rebuild the eight-character relief asset from a local copy of Ma Shan Zheng.
Optional author tool. Python 3.12+, FontTools and Shapely >= 2.1.
"""
import sys,hashlib,json,math
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
import shapely as sh

MOTTO='行则将至做则必成'
DIGEST='6d2546bb189c732a8ca29af9e22457b152387d158aa459e4ac2ce1e51788b7fb'

class ReliefPen(BasePen):
    def __init__(self,gs):
        BasePen.__init__(self,gs)
        self.rings=[]
        self.r=[]
    def _moveTo(self,p):
        self._endPath()
        self.r=[p]
    def _lineTo(self,p):
        self.r.append(p)
    def _qCurveToOne(self,a,b):
        c=self._getCurrentPoint()
        n=max(2,min(6,round(math.sqrt(math.dist(c,a)+math.dist(a,b))*.4)))
        for k in range(1,n+1):
            t=k/n
            self.r.append(tuple(c[j]*(1-t)**2+a[j]*2*t*(1-t)+b[j]*t*t for j in (0,1)))
    def _closePath(self):
        self._endPath()
    def _endPath(self):
        if len(self.r)>2:self.rings.append(self.r)
        self.r=[]

def polygons(g):
    if g.geom_type=='Polygon':
        if g.area>.001:yield g
    elif hasattr(g,'geoms'):
        for h in g.geoms:yield from polygons(h)

def extrusion_faces(poly):
    p=sh.orient_polygons(poly)
    points=[];index={};sides=[]
    def idx(a):
        a=tuple(round(v,4) for v in a)
        if a not in index:
            index[a]=len(points)
            points.append(a)
        return index[a]
    for ring in [p.exterior,*p.interiors]:
        ids=[idx(q) for q in ring.coords[:-1]]
        sides.extend([a,b]for a,b in zip(ids,ids[1:]+ids[:1]))
    triangles=[]
    for tri in polygons(sh.constrained_delaunay_triangles(p)):
        triangles.append([idx(q)for q in sh.orient_polygons(tri).exterior.coords[:-1]])
    assert len(points)==len(sides) and len(triangles)==len(points)-2+2*len(p.interiors)
    return points,sides,triangles

def relief(g,gs):
    pen=ReliefPen(gs)
    g.draw(pen)
    w=sh.Polygon()
    for r in pen.rings:
        for p in polygons(sh.make_valid(sh.Polygon(r))):w=w.symmetric_difference(p)
    w=sh.simplify(w,.75,preserve_topology=True)
    x,y,u,v=w.bounds
    xy=sh.affinity.translate(w,-(x+u)/2,-(y+v)/2)
    # One relief per letter. No font program, student text or scans are bundled.
    return [extrusion_faces(t)for t in polygons(xy)if t.area>7]

def main(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==DIGEST
    f=TTFont(path);gs=f.getGlyphSet();mapping=f.getBestCmap()
    result=dict(credit='Ma Shan Zheng — Copyright 2018 The Ma Shan Zheng Project Authors. SIL OFL 1.1, see OFL.txt.',
                text=MOTTO,digest=DIGEST,em=f['head'].unitsPerEm,
                contours=[relief(gs[mapping[k]],gs)for k in map(ord,MOTTO)])
    out=Path(__file__).with_name('motto.json')
    out.write_text(json.dumps(result,separators=(',',':'),ensure_ascii=False)+'\n','utf8')
    print(out,out.stat().st_size,[len(q)for q in result['contours']])
if __name__=='__main__':main(Path(sys.argv[1]))
