"""Draw engineering scatter plots from recovered point coordinates."""
import cv2, numpy as np, sys
from pathlib import Path
def plot(P,path,bounds,axes='xy',step=10,scale=4,mn=0,mx=30,rad=1,boxes=None,color=None):
    a,b,c,d=bounds
    i,j='xyz'.index(axes[0]),'xyz'.index(axes[1])
    t=3-i-j
    mask=(P[:,i]>=a)&(P[:,i]<=b)&(P[:,j]>=c)&(P[:,j]<=d)
    p=P[mask]
    w,h=round((b-a)*scale),round((d-c)*scale)
    frame=np.full((h+50,w+78,3),251,dtype='uint8')
    def xy(x,y):return int(round((x-a)*scale))+48,int(round((d-y)*scale))+24
    def label(text,pt):cv2.putText(frame,text,pt,0,.39,(55,55,55),1,cv2.LINE_AA)
    for X in np.arange(np.ceil(a/step)*step,b+.01,step):
        cv2.line(frame,xy(X,c),xy(X,d),(205,208,212) if X%50 else (178,178,178))
        label('%g'%X,(xy(X,d)[0]-9,15));label('%g'%X,(xy(X,d)[0]-9,h+42))
    for Y in np.arange(np.ceil(c/step)*step,d+.01,step):
        cv2.line(frame,xy(a,Y),xy(b,Y),(205,208,212) if Y%50 else (178,178,178))
        label('%g'%Y,(5,xy(a,Y)[1]+4));label('%g'%Y,(w+53,xy(a,Y)[1]+4))
    q=np.argsort(p[:,t]);p=p[q]
    if color is None:
        cols=cv2.applyColorMap((np.clip((p[:,t]-mn)/(mx-mn),0,1)*220+8).astype('uint8'),cv2.COLORMAP_TURBO).reshape(-1,3)*.85
    else:cols=color[mask][q][:,::-1]
    for r,col in zip(p,cols):cv2.circle(frame,xy(r[i],r[j]),rad,tuple(map(int,col)),-1)
    if boxes:
        for box in boxes:cv2.polylines(frame,[np.int32([xy(x,y) for x,y in box])],True,(30,30,30),1,cv2.LINE_AA)
    cv2.imwrite(str(path),frame)
if __name__=='__main__':
    w=Path(sys.argv[1])/'work'
    for k,lim,sc in [(0,(-240,280,0,250),3),(1,(-48,52,5,90),9)]:
        ds=np.load(w/('initial%d.npz'%k))
        P=ds['xyz'][(ds['n']>=3)&(ds['err']<1.2)]
        plot(P[(P[:,2]<75)&(P[:,2]>-4)],w/('plot%d.png'%k),lim,scale=sc,step=20 if k==0 else 5)
