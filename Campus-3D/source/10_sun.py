"""Estimate a local light direction from DJI_0138. Plane coordinates in the
work survey frame. These are shadow fits, not solar ephemerides."""
from pathlib import Path
import math, json
import numpy as np
import measure

measure.survey()
# Width at observation time, two field corners of the shadow of the
# cantilevered stand roof and the shadow at the first floodlight.
obs=[
    (13.197,960,[(534,303),(921,343),(526,277)]),
    (14.398,915,[(451,310),(820,333),(434,284)]),
    (16.200,1030,[(405,399),(846,403),(393,360)]),
    (17.684,960,[(348,418),(801,417),(333,373)]),
    (18.585,915,[(326,362),(780,364),(312,315)])]
mast=[
    (138,13.197,[460,271],960),(138,14.398,[372,284],915),
    (138,16.200,[297,389.5],1030),(138,17.684,[217.5,429.5],960),
    (138,18.585,[185,386.5],915),(130,10.01,[540.5,288.4],930),
    (130,17.184,[539.5,383.6],930)]
lamp=measure.tri(*mast)
origins=np.array([[112.153,161.263,14.629],[112.153,69.862,14.629],lamp])
ends=np.array([measure.xyz(138,t,uv,.145,w) for t,w,uv in obs])
lengths=origins[:,2]-.145
slopes=(ends[:,:,:2]-origins[:,:2])/lengths[:,None]
slope=np.median(slopes,axis=(0,1))
elevation=math.degrees(math.atan2(1,np.linalg.norm(slope)))
azimuth=math.degrees(math.atan2(-slope[0],-slope[1]))%360
residual=ends[:,:,:2]-origins[:,:2]-lengths[:,None]*slope
record=dict(observations='DJI_0138, pitches and mast. Indicative only. +X east, +Y north. Not a timestamp.',
            localSurveyLightHead=lamp.round(4).tolist(),
            receivers=ends[:,:,:2].round(3).tolist(),
            shadowPerHeight=slope.round(6).tolist(),solarElevationDeg=round(elevation,3),
            solarAzimuthFromNorthDeg=round(azimuth,3),
            shadowEdgeMedianResidualInWorkUnits=round(float(np.median(np.linalg.norm(residual,axis=2))),3))
root=Path(__file__).resolve().parents[1]
(root/'reference/daylight.json').write_text(json.dumps(record,indent=2))
print(record['localSurveyLightHead'],record['shadowPerHeight'],record['solarElevationDeg'],record['solarAzimuthFromNorthDeg'])
