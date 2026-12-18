# Weicher Übergang: Saum aus eigener Randtextur über der oberen Silhouette und links, blendet über die Kachel dahinter
from PIL import Image
import numpy as np, cv2, math, sys
B=30
def apron(src,dst,seed=3):
    a=np.asarray(Image.open(src).convert('RGBA')).astype(float);al=a[:,:,3]>128;H,W=al.shape
    cols=np.where(al.any(0))[0];rows=np.where(al.any(1))[0]
    L=np.array([np.where(al[y])[0].min() if al[y].any() else np.nan for y in range(H)])
    y0,y1=rows[0],rows[-1];h=y1-y0;band=slice(int(y0+.45*h),int(y0+.7*h))
    xl=np.nanmedian(L[band]);xr=np.nanmedian([np.where(al[y])[0].max() for y in range(band.start,band.stop)])
    vert=np.abs(L-xl)<=4;yc1=next(y for y in range(y0,y1) if vert[y:y+20].mean()>=.8)
    R=(xr-xl)/math.sqrt(3);ylim=yc1-R/2*.9-6
    rng=np.random.default_rng(seed)
    nz=cv2.resize(rng.random((H//5+1,W//5+1)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
    out=a.copy()
    # obere Kanten
    for x in range(int(xl)+1,int(xr)-1):
        ys=np.where(al[:,x])[0]
        if not len(ys):continue
        t=ys[0]
        if t<ylim:continue                      # Objekt ragt hoch (Palme, Mühle): kein Saum
        c=a[t+3:t+10,x,:3].mean(0)
        for d in range(1,B):
            y=t-d
            if y<0 or al[y,x]:break
            out[y,x,:3]=c;out[y,x,3]=max(out[y,x,3],255*(1-d/B)**1.4*(.5+.5*nz[y,x]))
    # linke Seite (Nachbar in derselben Reihe)
    for y in range(int(yc1),int(yc1+R*.62)):
        x0=int(L[y]) if not np.isnan(L[y]) else None
        if x0 is None:continue
        c=a[y,x0+3:x0+10,:3].mean(0)
        for d in range(1,B):
            x=x0-d
            if x<0:break
            out[y,x,:3]=c;out[y,x,3]=max(out[y,x,3],255*(1-d/B)**1.4*(.5+.5*nz[y,x]))
    # Saumfarben weichzeichnen, damit keine Streifen entstehen
    m=(out[:,:,3]>0)&(~al)
    bl=cv2.GaussianBlur(out[:,:,:3].astype(np.float32),(0,0),3)
    out[m,:3]=bl[m]
    Image.fromarray(np.clip(out,0,255).astype('uint8')).save(dst)
if __name__=="__main__":
    for n in sys.argv[1:]:apron(n+'.png','a_'+n+'.png')
