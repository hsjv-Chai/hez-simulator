"""Track control and independent fountain similarity. The lane-line samples
below are from calibrated ground-plane intersections of line intensity peaks
in DJI_0138 at 16.200, 19.186, 22.189 and 31.532 s (see 03, 04, measure).
The calibrated length uses an assumed 0.30 metre measurement offset.
"""
import json,sys
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from measure import xy,survey
base=Path(__file__).resolve().parent.parent/'reference'
survey(base)
arc=[(150,192.2,24.01),(156,193.4,22.8),(162,193.75,22.42),(169,193.2,23.0),(175,191.9,24.4),(181,189.7,26.5),(187,186.4,29.8)]
def fit(v):
    x,y,r,l,b,a=v
    err=[]
    for xc,yn,ys in arc:
        for yc,i in [(yn,1),(ys,-1)]:err.append(np.hypot(xc-x-i*l*a*.5,yc-y-i*l*.5)-(r+8*b))
    for yy in [80,100,125,140]:err.append(198.3-x-(yy-y)*a-r)
    err.append((b-1.216)*9)
    return err
pos=least_squares(fit,[161.5,108,36.5,78,1.22,.002])
x,y,r,l,b,a=pos.x
scale=(400-2*np.pi*.30)/(2*np.pi*r+2*l)
P0=np.array([[9.14,33.2,.47],[-8.53,33.2,.47],[50.8,62.85,19.35],[50.8,21.4,19.35],[-12.6,13.5,.2]])
def err(v):
    x,y,s=v; Q=P0*s+[x,y,0]
    return np.r_[(xy(138,37.654,Q,2304)-[[861,629],[948,585],[778,663],[519,574],[870,548]]).ravel(),(79.8*s+y-78.2)*5]
f=least_squares(err,[2.85,9.36,.86],loss='soft_l1',f_scale=3)
calib=dict(units_to_m=scale,track=dict(x=x,y=y,radius=r,straight=l,lane=b,angle=a),pool_align=f.x.tolist(),pool_fit_2304_px=f.fun[:-1].reshape(-1,2).tolist(),track_standard='400m, 8 lanes, 0.30m measurement offset assumed')
(base/'calibration.json').write_text(json.dumps(calib,indent=2))
print(json.dumps(calib,indent=1))
