"""Estimate treetop heights from stereo vegetation returns in the local frame.
Run after dense reconstruction. Results are intentionally low resolution to
avoid suggesting that inaccessible trunks have been surveyed."""
from pathlib import Path
import numpy as np,json,sys
from scipy.ndimage import gaussian_filter, maximum_filter, label
ref=Path(__file__).resolve().parents[1]/'reference'
align=json.loads((ref/'calibration.json').read_text())['pool_align']
def canopy(w):
    hist=np.zeros((265,565,28),'int32')
    for k in (124,134,138):
        a=np.load(w/('dense%d.npz'%k))
        p=a['p']
        if k==134:p=p*align[2]+[align[0],align[1],0]
        r,g,b=a['c'].astype('int16').T
        m=(g-b>11)&(g-r>=-3)&(g-r+g-b>=15)&(p[:,2]>1.1)&(p[:,2]<24)
        x,y,z=np.floor(p[m]+[250,10,0]).astype(int).T
        use=(x>=0)&(x<565)&(y>=0)&(y<265)
        np.add.at(hist,(y[use],x[use],z[use]),1)
    hh=gaussian_filter(np.minimum(hist,22).astype('f'),(.87,.87,.65))
    reliability=hh/np.maximum(.015,hh.max(axis=2)[:,:,None])
    reliable=(reliability>.177)&(hh>.312)
    h=np.maximum.reduce(reliable*np.arange(28),axis=2)
    h[h<2]=0
    typ=np.maximum(0,(h-.26))
    s=gaussian_filter(typ,1.47)/np.maximum(gaussian_filter((typ>0).astype(float),1.47),.66)
    keep=(s==maximum_filter(s,size=(7,7)))&(s>3.4)
    y,x=np.nonzero(keep)
    peaks=[[round(i-249.5,1),round(j-9.5,1),round(float(s[j,i]),2)] for i,j in zip(x,y)]
    np.savez_compressed(ref/'canopy.npz',y0=-9.5,x0=-249.5,z_dm=np.round(typ*10).astype('uint8'),crowns=np.array(peaks,'f'))
    print(len(peaks),'height maxima,',np.count_nonzero(h),'cells')
if __name__=='__main__':canopy(Path(sys.argv[1])/'work')
