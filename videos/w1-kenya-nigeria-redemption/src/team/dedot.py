import numpy as np
from PIL import Image
try:
    from scipy import ndimage
    HAVE=True
except Exception:
    HAVE=False

def remove_dots(path, out, dbg=False):
    im = Image.open(path).convert('RGB'); a=np.asarray(im).astype(np.int16)
    R,G,B = a[:,:,0],a[:,:,1],a[:,:,2]
    # cyan dot mask: ~ (12,158,218)
    mask = (R<105)&(G>110)&(G<205)&(B>165)&(B>R+70)&(B>=G-10)
    lbl,n = ndimage.label(mask)
    out_a = np.asarray(im).copy()
    removed=0
    for i in range(1,n+1):
        ys,xs = np.where(lbl==i)
        h=ys.max()-ys.min()+1; w=xs.max()-xs.min()+1; area=len(xs)
        if 40<=area<=520 and 6<=w<=34 and 6<=h<=34 and 0.55<=w/h<=1.8:
            # expand bbox, sample ring outside for pill fill
            y0,y1,x0,x1=ys.min()-3,ys.max()+4,xs.min()-3,xs.max()+4
            ry0,ry1,rx0,rx1=max(0,y0-5),min(a.shape[0],y1+5),max(0,x0-6),min(a.shape[1],x1+6)
            ring=np.asarray(im)[ry0:ry1,rx0:rx1].reshape(-1,3)
            # exclude cyan-ish from ring sample
            rr,rg,rb=ring[:,0].astype(int),ring[:,1].astype(int),ring[:,2].astype(int)
            keep=~((rr<105)&(rg>110)&(rb>165)&(rb>rr+70))
            if keep.sum()<10: continue
            fill=np.median(ring[keep],axis=0).astype(np.uint8)
            out_a[max(0,y0):y1,max(0,x0):x1]=fill
            removed+=1
    Image.fromarray(out_a).save(out)
    return removed

if __name__=='__main__':
    import sys
    print('have scipy', HAVE)
    r=remove_dots('team/t04.png','team/t04_nodot.png')
    print('screen4 dots removed:', r)
