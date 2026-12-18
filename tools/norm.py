# Vermisst jede Kachel robust (Seitenkanten + untere Schräge) und richtet sie auf eine Standard-Hexform aus
from PIL import Image
import numpy as np, sys, json
TW,TSY=400,0.80
def measure(path):
    a=np.asarray(Image.open(path).convert('RGBA'));al=a[:,:,3]>128;H=al.shape[0]
    L=np.full(H,np.nan);Rt=np.full(H,np.nan)
    for y in range(H):
        r=np.where(al[y])[0]
        if len(r):L[y]=r.min();Rt[y]=r.max()
    ys=np.where(~np.isnan(L))[0];y0,y1=ys[0],ys[-1];h=y1-y0
    band=slice(int(y0+.45*h),int(y0+.7*h))
    xl,xr=np.nanmedian(L[band]),np.nanmedian(Rt[band])
    vert=(np.abs(L-xl)<=6)&(np.abs(Rt-xr)<=6)
    win=30
    yc1=next(y for y in range(y0,y1) if vert[y:y+win].mean()>=.8)
    yc2=next(y for y in range(y1,y0,-1) if vert[y-win:y].mean()>=.8)
    def fit(seg,sgn):
        pl=np.polyfit(seg,L[seg],1);pr=np.polyfit(seg,Rt[seg],1)
        res=np.sqrt(np.mean((np.polyval(pl,seg)-L[seg])**2))+np.sqrt(np.mean((np.polyval(pr,seg)-Rt[seg])**2))
        return np.sqrt(3)/((abs(pl[0])+abs(pr[0]))/2),res
    syT,resT=fit(np.arange(y0+12,yc1-12),-1)
    syB,resB=fit(np.arange(yc2+15,y1-15),1)
    yt=next(y for y in range(y0,y1) if (al[y].sum()>=8))
    syV=(yc1-yt)/((xr-xl)/np.sqrt(3)/2)
    sy=float(np.median([syV,syB,syT if resT<40 else syB]))
    W=xr-xl;R=W/np.sqrt(3)
    return dict(syT=float(syT),resT=float(resT),syB=float(syB),W=float(W),cx=float((xl+xr)/2),yc1=int(yc1),yc2=int(yc2),ybot=int(y1),sy=float(sy),R=float(R),T=float(yc2-yc1-R*sy))
def normalize(path,out):
    m=measure(path);im=Image.open(path).convert('RGBA')
    sx=TW/m['W'];sy=sx*TSY/m['sy']
    im=im.resize((round(im.width*sx),round(im.height*sy)),Image.LANCZOS)
    ax=m['cx']*sx;ay=(m['yc1']+m['R']*m['sy']/2)*sy
    im.save(out);return dict(m,ax=ax,ay=ay,w=im.width,h=im.height,Tn=m['T']*sy)
if __name__=='__main__':
    res={}
    for src,name in zip(sys.argv[1::2],sys.argv[2::2]):
        res[name]=normalize(src,name+'.png')
        print(name,{k:round(v,2) if isinstance(v,float) else v for k,v in res[name].items()})
    json.dump(res,open('meta.json','w'))
