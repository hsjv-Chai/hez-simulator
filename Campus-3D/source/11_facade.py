"""Recover the academy's bay spacing from three rectified views.
Run with the registered 2304 by 1215 frame folder as argument. Coordinates
are in the reconstruction frame prior to the running-track scale factor.
Only the sampled window row is automatically segmented. The corner limits
and vertical opening bands were inspected separately on the video."""
import json
from pathlib import Path
import sys
import cv2
import numpy as np
from scipy import ndimage
import measure

frames=Path(sys.argv[1])
measure.survey()
x=np.arange(114.95,170.85,.02)
z=np.arange(41.12,42.75,.063)
X,Z=np.meshgrid(x,z)
wall=np.stack((X,np.full_like(X,204.76),Z),axis=-1)
seen=[]
for t in [18.018,21.588,24.391]:
    key=measure.shot(130,t,2304)[-1]
    im=cv2.imread(str(frames/key))
    if im is None or im.shape[:2]!=(1215,2304):
        raise ValueError('Expected a 2304 by 1215 frame at '+str(frames/key))
    uv=measure.xy(130,t,wall,2304)
    band=cv2.remap(im,uv.astype('f'),None,cv2.INTER_LINEAR).astype(float)
    band[(uv[...,0]<0)|(uv[...,0]>=2303)|(uv[...,1]<0)|(uv[...,1]>=1214)]=np.nan
    signal=ndimage.gaussian_filter1d(np.nanmean(band,axis=(0,2)),1.9)
    mask=ndimage.binary_closing(signal<np.nanpercentile(signal,42),iterations=18)
    regions=ndimage.find_objects(ndimage.label(mask)[0])
    mid=[float(round((x[a.start]+x[a.stop-1])*.5,3)) for (a,) in regions if x[a.stop-1]-x[a.start]>.75]
    if len(mid)!=14:raise ValueError(f'Check view {key} for partial occlusion: {mid}')
    seen.append(dict(frame=key,centres=mid))
rows=np.asarray([s['centres'] for s in seen])
indices=np.arange(14)
spacing,start=np.polyfit(indices,rows.mean(axis=0),1)
centre=float(start+spacing*6.5)
res=rows-(start+indices*spacing)
west=114.682
width=round(2*(centre-west),2)
record=dict(
    building='鹤琴书院',frame='pre-scale, work units; approximate centre plane y=204.76',
    sampledBandZ=[41.12,42.75],views=seen,
    interval=round(float(spacing),5),centroidX=round(centre,4),
    consistencyRMS=round(float(np.mean(res**2)**.5),4),
    caveat='Within-row fit, not absolute survey accuracy. Corners and heights interpreted by hand, north elevation extrapolated.',
    assumedWestCorner=west,estimatedWidthBySymmetry=width,
    interpretedEastEdge=170.76,interpretedUpperWestWindowY=[207.70,211.88,215.96,219.5,223.62,227.78],
    interpretedWindowBandsZ=[[10.4,12.7],[14.08,16.1],[17.93,20.02],[21.65,23.64],[25.45,27.64],[29.2,31.17],[32.95,35.18],[36.76,38.18],[40.5,42.6],[43.38,45.47]],
    interpretedEaveZ=47.46)
root=Path(__file__).resolve().parents[1]
(root/'reference/facade.json').write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n')
print(centre,spacing,width,record['consistencyRMS'])
