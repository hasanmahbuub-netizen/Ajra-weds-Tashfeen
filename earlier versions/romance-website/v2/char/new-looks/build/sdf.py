"""Small signed-distance sculpting kit (centimetres). Parts are built on a grid, then meshed."""
import numpy as np, numba as nb
from skimage.measure import marching_cubes
J=nb.njit(parallel=True,fastmath=True,cache=True)
@nb.njit(fastmath=True,inline='always')
def comb(a,b,k,op):
    if op==0:   # add
        if k<=0:return min(a,b)
        h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25
    if op==1:   # cut
        b=-b
        if k<=0:return max(a,b)
        h=max(k-abs(a-b),0.)/k;return max(a,b)+h*h*k*.25
    h=max(k-abs(a-b),0.)/k if k>0 else 0.;return max(a,b)+h*h*k*.25  # keep
@J
def _cap(F,o,h,lo,hi,a,b,ra,rb,k,op,w,fl):
    ab=b-a;L2=ab@ab+1e-9
    for i in nb.prange(lo[0],hi[0]):
        x=o[0]+i*h-a[0]
        for j in range(lo[1],hi[1]):
            y=o[1]+j*h-a[1]
            for l in range(lo[2],hi[2]):
                z=o[2]+l*h-a[2];t=(x*ab[0]+y*ab[1]+z*ab[2])/L2;t=min(1.,max(0.,t))
                dx=x-t*ab[0];dy=y-t*ab[1];dz=z-t*ab[2]
                if fl!=1.:   # flattened along w
                    q=dx*w[0]+dy*w[1]+dz*w[2];e=(1/fl-1)*q;dx+=e*w[0];dy+=e*w[1];dz+=e*w[2]
                d=np.sqrt(dx*dx+dy*dy+dz*dz)-(ra+(rb-ra)*t)
                if fl!=1. and d>0:d*=max(fl,.5)
                F[i,j,l]=comb(F[i,j,l],d,k,op)
@J
def _ell(F,o,h,lo,hi,c,R,r,k,op,rnd):
    for i in nb.prange(lo[0],hi[0]):
        for j in range(lo[1],hi[1]):
            for l in range(lo[2],hi[2]):
                x=o[0]+i*h-c[0];y=o[1]+j*h-c[1];z=o[2]+l*h-c[2]
                p=x*R[0,0]+y*R[1,0]+z*R[2,0];q=x*R[0,1]+y*R[1,1]+z*R[2,1];s=x*R[0,2]+y*R[1,2]+z*R[2,2]
                if rnd<0:
                    a=np.sqrt((p/r[0])**2+(q/r[1])**2+(s/r[2])**2);b=np.sqrt((p/r[0]**2)**2+(q/r[1]**2)**2+(s/r[2]**2)**2)
                    d=a*(a-1)/b if b>1e-9 else -min(r[0],r[1],r[2])
                else:
                    X=abs(p)-r[0]+rnd;Y=abs(q)-r[1]+rnd;Z=abs(s)-r[2]+rnd
                    d=np.sqrt(max(X,0)**2+max(Y,0)**2+max(Z,0)**2)+min(max(X,Y,Z),0.)-rnd
                F[i,j,l]=comb(F[i,j,l],d,k,op)
class Vol:
    def __init__(s,lo,hi,h):
        s.o=np.array(lo,float);s.h=h;n=np.ceil((np.array(hi)-s.o)/h).astype(int)+1;s.F=np.full(n,1e3,np.float32)
    def box(s,lo,hi,op):
        if op==2:return np.zeros(3,int),np.array(s.F.shape)
        a=np.floor((np.array(lo)-s.o)/s.h).astype(int);b=np.ceil((np.array(hi)-s.o)/s.h).astype(int)+1
        return np.clip(a,0,s.F.shape),np.clip(b,0,s.F.shape)
    def cap(s,a,b,ra,rb=None,k=0,op=0,w=None,fl=1.):
        rb=ra if rb is None else rb;a=np.array(a,float);b=np.array(b,float);m=max(ra,rb)+k*1.6+1.5*s.h+.6
        lo,hi=s.box(np.minimum(a,b)-m,np.maximum(a,b)+m,op);w=np.array([0,1.,0]) if w is None else np.array(w,float)/np.linalg.norm(w)
        _cap(s.F,s.o,s.h,lo,hi,a,b,float(ra),float(rb),float(k),op,w,float(fl));return s
    def ell(s,c,r,k=0,op=0,rot=None,rnd=-1.):
        c=np.array(c,float);r=np.array(r,float)*np.ones(3);R=np.eye(3) if rot is None else rotm(rot)
        m=np.abs(R)@r+k*2.2+1.5*s.h+.6;lo,hi=s.box(c-m,c+m,op);_ell(s.F,s.o,s.h,lo,hi,c,R,r,float(k),op,float(rnd));return s
    def rbox(s,c,r,rnd=.5,k=0,op=0,rot=None):return s.ell(c,r,k,op,rot,rnd)
    def tube(s,P,R,k=0,op=0,w=None,fl=1.,kj=.0):
        for i in range(len(P)-1):s.cap(P[i],P[i+1],R[i],R[i+1],k if i==0 or k<=kj else k,op,None if w is None else (w if np.ndim(w)==1 else w[i]),fl)
        return s
    def coords(s):
        n=s.F.shape;return [(s.o[a]+np.arange(n[a])*s.h).astype(np.float32).reshape([-1 if b==a else 1 for b in range(3)]) for a in range(3)]
    def field(s,D,k=0,op=0):
        F=s.F
        if op==1:D=-D
        if op==0:
            h=np.maximum(k-np.abs(F-D),0)/max(k,1e-6);s.F=(np.minimum(F,D)-h*h*k*.25).astype(np.float32)
        else:
            h=np.maximum(k-np.abs(F-D),0)/max(k,1e-6);s.F=(np.maximum(F,D)+h*h*k*.25).astype(np.float32)
        return s
    def mesh(s,smooth=0):
        F=s.F
        if smooth:
            from scipy.ndimage import gaussian_filter;F=gaussian_filter(np.clip(F,-3,3),smooth)
        F=np.pad(np.clip(F,-5,5),1,constant_values=5.);v,f,n,_=marching_cubes(F,0.,spacing=(s.h,)*3);return v+s.o-s.h,f[:,::-1]
    def at(s,p):
        q=(np.array(p)-s.o)/s.h;from scipy.ndimage import map_coordinates
        return map_coordinates(s.F,np.atleast_2d(q).T,order=1,mode='nearest')
def rotm(e):
    x,y,z=np.radians(e);X=np.array([[1,0,0],[0,np.cos(x),-np.sin(x)],[0,np.sin(x),np.cos(x)]]);Y=np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]]);Z=np.array([[np.cos(z),-np.sin(z),0],[np.sin(z),np.cos(z),0],[0,0,1]])
    return Z@Y@X
def spline(P,n=12):
    P=np.array(P,float);from scipy.interpolate import PchipInterpolator,CubicSpline
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1)**.5+1e-6)];return CubicSpline(d,P,axis=0)(np.linspace(0,d[-1],n))
