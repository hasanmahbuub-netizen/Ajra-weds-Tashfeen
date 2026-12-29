"""Oil painting made of real strokes: each stroke takes its direction from the forms and its size from how much is going on there."""
import numpy as np,cv2,sys,numba as nb
src,out=sys.argv[1:3];SUB=sys.argv[3] if len(sys.argv)>3 else None
im=cv2.imread(src);H,W=im.shape[:2];rng=np.random.default_rng(4);k=W/1800
f=im.astype(np.float32)/255
# grade first: richer colour, violet shadows, golden lights
L=f.mean(2,keepdims=True);f=L+(f-L)*1.16;sh=np.clip(1-L*2.2,0,1);hi=np.clip(L*1.7-.7,0,1);f=f+sh*np.array([.075,.0,.035])+hi*np.array([-.05,.012,.045]);f=np.clip(f,0,1)
mask=cv2.imread(SUB,cv2.IMREAD_GRAYSCALE).astype(np.float32)/255 if SUB else np.zeros((H,W),np.float32)
face=mask  # 1 where the drawing has to be exact
g=cv2.cvtColor((f*255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)/255;g=cv2.GaussianBlur(g,(0,0),1.6*k)
gx=cv2.Scharr(g,cv2.CV_32F,1,0);gy=cv2.Scharr(g,cv2.CV_32F,0,1);s=7*k;a=cv2.GaussianBlur(gx*gx,(0,0),s);b=cv2.GaussianBlur(gy*gy,(0,0),s);c=cv2.GaussianBlur(gx*gy,(0,0),s)
an=.5*np.arctan2(2*c,a-b)+np.pi/2;co=np.sqrt((a-b)**2+4*c*c)/(a+b+1e-6);en=np.sqrt(a+b)
# where forms are calm, a slow swirling wind leads the brush
def noise(n,seed):
    r=np.random.default_rng(seed);return cv2.resize(r.random((n,int(n*W/H))).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
n=noise(5,2)*1.0+noise(9,3)*.4;n=cv2.GaussianBlur(n,(0,0),20*k);wy,wx=np.gradient(n);wa=np.arctan2(-wx,wy)
w=np.clip(co*np.clip(en*9,0,1)*1.6,0,1);vx=w*np.cos(2*an)+(1-w)*np.cos(2*wa)*.6;vy=w*np.sin(2*an)+(1-w)*np.sin(2*wa)*.6;ang=.5*np.arctan2(vy,vx)
det=cv2.GaussianBlur(np.abs(g-cv2.GaussianBlur(g,(0,0),6*k)),(0,0),5*k);det=np.clip(det/np.percentile(det,96),0,1);det=np.maximum(det*.8,face)
canvas=cv2.GaussianBlur(f,(0,0),14*k);height=np.zeros((H,W),np.float32)
@nb.njit(fastmath=True)
def lay(cv,ht,xs,ys,L,T,col,ang,seed,op):
    H,W=ht.shape;np.random.seed(seed);bn=24
    for i in range(len(xs)):
        x=xs[i];y=ys[i];n=int(L[i]);t=T[i];br=np.random.random(bn)
        a0=ang[int(y),int(x)];px=x-np.cos(a0)*n*.5;py=y-np.sin(a0)*n*.5;pa=a0
        for s in range(n):
            ix=int(px);iy=int(py)
            if ix<0 or iy<0 or ix>=W or iy>=H:
                px+=np.cos(pa);py+=np.sin(pa);continue
            a=ang[iy,ix];d=a-pa
            while d>np.pi/2:d-=np.pi
            while d<-np.pi/2:d+=np.pi
            pa+=max(-.12,min(.12,d));px+=np.cos(pa);py+=np.sin(pa);u=s/n;w=t*min(1.,(u*7)**.5,((1-u)*5)**.5) if u<1 else 0
            nx=-np.sin(pa);ny=np.cos(pa);m=int(w*2)+1
            for j in range(-m,m+1):
                q=j*.5
                if abs(q)>w:continue
                X=int(px+nx*q);Y=int(py+ny*q)
                if X<0 or Y<0 or X>=W or Y>=H:continue
                b=br[int((q/t*.5+.5)*(bn-1))];e=1-(abs(q)/(w+.5))**4;al=op*e*(1. if b>.18+.5*u*u else .25);sh=.93+.13*b
                for c in range(3):cv[Y,X,c]=cv[Y,X,c]*(1-al)+min(1.,col[i,c]*sh)*al
                ht[Y,X]=ht[Y,X]*(1-al)+(b*.7+.5*(abs(q)/w if w>0 else 0)+.2)*al*min(1.,t/6.)
smooth=[cv2.GaussianBlur(f,(0,0),z*k) for z in(9,5,2.6,1.4,.7)]
#  count, length, half width, needs detail >=, opacity
for li,(cnt,Ln,Tn,dm,op) in enumerate(((9000,120,17,-1,.95),(22000,84,9.5,-1,.92),(60000,50,5,.16,.9),(90000,30,2.7,.38,.88),(150000,17,1.35,.62,.85))):
    m=int(cnt);xs=rng.random(m)*(W-1);ys=rng.random(m)*(H-1);d=det[ys.astype(int),xs.astype(int)];kp=d>dm+rng.random(m)*.14
    if li<2:kp=np.ones(m,bool)
    xs,ys=xs[kp],ys[kp];o=np.argsort(rng.random(len(xs)));xs,ys=xs[o],ys[o];d=det[ys.astype(int),xs.astype(int)];col=smooth[li][ys.astype(int),xs.astype(int)]
    jt=(.045 if li<3 else .02)*(1-.75*face[ys.astype(int),xs.astype(int)]);col=np.clip(col*(1+rng.normal(size=(len(xs),1))*jt[:,None])+rng.normal(size=(len(xs),3))*jt[:,None]*.5,0,1)
    lay(canvas,height,xs,ys,Ln*k*(.7+.6*rng.random(len(xs))),Tn*k*(.8+.4*rng.random(len(xs)))*(1-.35*d if li<2 else 1),col.astype(np.float32),ang.astype(np.float32),li,op)
# exact places keep a little of the drawing itself
fm=(face*.60)[:,:,None];canvas=canvas*(1-fm)+f*fm
hx=cv2.GaussianBlur(height,(0,0),.7*k);rel=(cv2.Sobel(hx,cv2.CV_32F,1,0)+cv2.Sobel(hx,cv2.CV_32F,0,1));canvas=np.clip(canvas+np.clip(rel,-.6,.6)[:,:,None]*.055*(1-.6*face[:,:,None]),0,1)
cv2.imwrite(out,(canvas*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,95])
