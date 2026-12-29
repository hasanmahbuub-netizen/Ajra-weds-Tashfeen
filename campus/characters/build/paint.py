"""Hand-painted skin maps, guided by what was measured in the photos. No photo pixels are used as they are."""
import numpy as np,cv2
from ict import *
from PIL import Image
N=1024;Z=np.load('corr.npz');idx=Z['idx'];U=np.load('uvmap.npz')
v2t={}
for f,t in zip(F[:9230],T[:9230]):
    for a,c in zip(f,t):
        if a>=0:v2t[a]=c
uvp=lambda L:np.array([[VT[v2t[idx[i]]][0]*N,(1-VT[v2t[idx[i]]][1])*N] for i in L])
LIPO=[61,185,40,39,37,0,267,269,270,409,291,375,321,405,314,17,84,181,91,146];LIPI=[78,191,80,81,82,13,312,311,310,415,308,324,318,402,317,14,87,178,88,95]
BR=[70,63,105,66,107,55,65,52,53,46];BL=[300,293,334,296,336,285,295,282,283,276]
def poly(P,blur=0,hole=None):
    m=np.zeros((N,N),np.uint8);cv2.fillPoly(m,[np.rint(P).astype(int)],255)
    m=m.astype(np.float32)/255;return cv2.GaussianBlur(m,(0,0),blur) if blur else m
def smoothloop(P,n=80):
    from scipy.interpolate import splprep,splev
    t,_=splprep(np.vstack([P,P[:1]]).T,s=len(P)*2,per=1);return np.stack(splev(np.linspace(0,1,n),t),1)
def lin(c):c=np.array(c)/255.;return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
def paint(who):
    m=cv2.imread(who+'_uv.png')[:,:,::-1].astype(np.float32)
    ax=uvp([10,152,234,454,1,33,263,61,291]);cx,cy=uvp([1])[0];
    yy,xx=np.mgrid[:N,:N].astype(np.float32)
    # region of the face that every photo sees well
    ov=smoothloop(uvp([109,338,284,389,454,361,397,378,152,149,172,132,234,162,54]));face=cv2.GaussianBlur(cv2.erode(poly(ov),np.ones((60,60))),(0,0),28)
    m=np.maximum(m,1);sym=np.sqrt(m*m[:,::-1]);lum=np.log(sym);bad=np.zeros((N,N),np.float32)
    for e in((33,133,159,145),(263,362,386,374)):
        c=uvp(e).mean(0);bad=np.maximum(bad,np.exp(-(((xx-c[0])/(165 if who=='tash' else 110))**2+((yy-c[1]-(15 if who=='tash' else 0))/(150 if who=='tash' else 60))**2)**2))
    bad=np.maximum(bad,cv2.GaussianBlur(cv2.dilate(poly(uvp(LIPO)),np.ones((25,25))),(0,0),6))
    for B in(BR,BL):bad=np.maximum(bad,cv2.GaussianBlur(cv2.dilate(poly(uvp(B)),np.ones((45,45))),(0,0),8))
    c=uvp([2])[0];bad=np.maximum(bad,np.exp(-(((xx-c[0])/75)**2+((yy-c[1]-10)/28)**2)**2))
    w=(1-np.clip(bad,0,1))*np.clip(face,0,1)+1e-4;med=np.median(lum[(w>.7)],0)
    L=np.stack([cv2.GaussianBlur((lum[:,:,k]-med[k])*w,(0,0),16)/cv2.GaussianBlur(w,(0,0),16) for k in range(3)],2)*np.clip(cv2.GaussianBlur(face,(0,0),10),0,1)[:,:,None]
    L=np.clip(L,-.55,.35)
    base=dict(ajra=lin((206,151,118)),tash=lin((166,119,94)))[who];amt=dict(ajra=.45,tash=.95)[who]
    al=base*np.exp(L*amt*1.6)
    # warm zones a painter adds: cheeks, nose tip, ears
    def spot(i,rx,ry,col,k,dx=0,dy=0):
        nonlocal al
        c=uvp([i])[0];g=np.exp(-(((xx-c[0]-dx)/rx)**2+((yy-c[1]-dy)/ry)**2))[:,:,None]*k;al=al*(1-g)+al*np.array(col)*g
    warm=(1.12,.70,.62)
    k=dict(ajra=.42,tash=.30)[who]
    spot(50,95,75,warm,k);spot(280,95,75,warm,k);spot(4,60,45,(1.08,.80,.74),.5)
    lp=poly(smoothloop(uvp(LIPO)),2.2)[:,:,None];lc=dict(ajra=lin((176,58,62)),tash=lin((150,88,76)))[who];al=al*(1-lp*.92)+lc*lp*.92
    # upper lash line and a little depth in the lid crease
    lid=dict(ajra=.75,tash=.35)[who]
    for e in([33,246,161,160,159,158,157,173,133],[263,466,388,387,386,385,384,398,362]):
        P=uvp(e);t=np.zeros((N,N),np.uint8);cv2.polylines(t,[np.rint(P).astype(int)],False,255,16);g=cv2.GaussianBlur(t.astype(np.float32)/255,(0,0),7)[:,:,None]*lid;al=al*(1-g)+al*np.array([.30,.20,.18])*g
    # soft brow bed under the hairs
    for B in(BR,BL):g=cv2.GaussianBlur(poly(uvp(B)),(0,0),7)[:,:,None]*.55;al=al*(1-g)+al*np.array([.32,.25,.22])*g
    s=np.where(al<.0031308,al*12.92,1.055*np.clip(al,1e-6,1)**(1/2.4)-.055);Image.fromarray((np.clip(s,0,1)*255).astype(np.uint8)).save(f'skin_{who}.png');return m
if __name__=='__main__':
    for w in('ajra','tash'):
        m=paint(w);d=m.astype(np.uint8).copy()
        for B in(BR,BL,LIPO):cv2.polylines(d,[np.rint(uvp(B)).astype(int)],True,(0,255,0),1)
        cv2.imwrite(f'dbg_{w}.png',np.hstack([d,np.array(Image.open(f'skin_{w}.png'))])[:,:,::-1])
    cv2.imwrite('dbg.jpg',cv2.resize(np.vstack([cv2.imread('dbg_ajra.png'),cv2.imread('dbg_tash.png')]),(1200,1200)))
