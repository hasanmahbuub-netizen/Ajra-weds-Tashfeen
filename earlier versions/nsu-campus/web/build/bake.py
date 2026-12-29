import numpy as np,time,json,sys
from multiprocessing import Pool
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
t0=time.time();log=lambda *a:print(round(time.time()-t0),*a,flush=True)
z=np.load('/tmp/w/tri.npz');T,N,M,O,mats,names,on=[z[k] for k in('T','N','M','O','mats','names','on')]
fol=np.array([n.startswith(('Foliage','Palms')) for n in on])[O]
mem=np.array(['_members' in n or 'amp' in n for n in on])[O]
c=T.mean(1);camp=(c[:,0]>-130)&(c[:,0]<112)&(c[:,1]>-54)&(c[:,1]<104)
big=np.array([n.startswith(('City_ground','Road_')) for n in on])[O]
L=np.where(camp,2.2,8.);L[mem]=5;L[big]=10;L[big&camp]=6;L[fol]=1e9
# conforming per-edge subdivision
out=[]
while len(T):
  A,B,C=T[:,0],T[:,1],T[:,2];ln=np.stack([np.linalg.norm(A-B,axis=1),np.linalg.norm(B-C,axis=1),np.linalg.norm(C-A,axis=1)],1)
  s=ln>L[:,None]*1.0001;s&=ln>ln.max(1,keepdims=True)*.5
  k=s.any(1);out.append((T[~k],N[~k],M[~k],O[~k]))
  T,N,M,O,L,ln=T[k],N[k],M[k],O[k],L[k],ln[k]
  if not len(T):break
  e=ln.argmax(1);r=np.arange(len(T));i=e;j=(e+1)%3;h=(e+2)%3   # longest-edge bisection
  mp=(T[r,i]+T[r,j])/2;mn=N[r,i]+N[r,j];mn/=np.linalg.norm(mn,axis=1,keepdims=True)
  f=lambda X,m:np.concatenate([np.stack([X[r,i],m,X[r,h]],1),np.stack([m,X[r,j],X[r,h]],1)])
  T,N=f(T,mp),f(N,mn);M,O,L=[np.concatenate([x,x]) for x in(M,O,L)]
T,N,M,O=[np.concatenate([o[i] for o in out]) for i in range(4)]
ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2;g=ar>1e-6;T,N,M,O=T[g],N[g],M[g],O[g]
fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);fn/=np.linalg.norm(fn,axis=1,keepdims=True)
flip=(fn*N.mean(1)).sum(1)<0;fn[flip]*=-1;T[flip]=T[flip][:,::-1];N[flip]=N[flip][:,::-1]
log('tris',len(T))
P=T.reshape(-1,3);Q=N.reshape(-1,3);mm=np.repeat(M,3)
key=np.concatenate([np.round(P*1000).astype(np.int32),np.round(Q*60).astype(np.int32),mm[:,None].astype(np.int32)],1)
key=np.ascontiguousarray(key).view(np.dtype((np.void,28))).ravel()
_,fi,inv=np.unique(key,return_index=True,return_inverse=True);inv=inv.ravel()
VP,VN,VM=P[fi],Q[fi],mm[fi];nv=len(VP)
cen=np.repeat(T.mean(1),3,0);cnt=np.bincount(inv,minlength=nv);ac=np.stack([np.bincount(inv,cen[:,i],nv)/cnt for i in range(3)],1)
VN=VN/np.linalg.norm(VN,axis=1,keepdims=True)
d=ac-VP;dl=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;S=VP+d*np.minimum(.25,.25/dl)+VN*.02
log('verts',nv)
sc=rs.EmbreeScene();TriangleMesh(sc,T.astype(np.float32))
sun=-np.array([.7410,.2003,-.6409]);sun/=np.linalg.norm(sun);sunL=4.5/np.pi*np.array([1,.9,.76]);sky=.55*np.array([.5,.68,1])
K=96;i=np.arange(K)+.5;ph=i*2.399963;rr=np.sqrt(i/K);H=np.stack([rr*np.cos(ph),rr*np.sin(ph),np.sqrt(1-i/K)],1)
def gather(a):
  p,n=S[a[0]:a[1]],VN[a[0]:a[1]];h=np.where(abs(n[:,2:3])>.9,[[1.,0,0]],[[0,0,1.]])
  u=np.cross(h,n);u/=np.linalg.norm(u,axis=1,keepdims=True);v=np.cross(n,u)
  D=H[None,:,0:1]*u[:,None]+H[None,:,1:2]*v[:,None]+H[None,:,2:3]*n[:,None]
  return sc.run(np.repeat(p,K,0).astype(np.float32),D.reshape(-1,3).astype(np.float32)).astype(np.int32).reshape(-1,K)
fc=T.mean(1)+fn*.02
def shade(a):
  p=fc[a[0]:a[1]];return sc.run(p.astype(np.float32),np.tile(sun.astype(np.float32),(len(p),1)))<0
def vlit(a):
  p=S[a[0]:a[1]];return (sc.run(p.astype(np.float32),np.tile(sun.astype(np.float32),(len(p),1)))<0)
ch=lambda n,s=20000:[(i,min(i+s,n)) for i in range(0,n,s)]
with Pool(4) as pool:
  lit=np.concatenate(pool.map(shade,ch(len(T))));vl=np.concatenate(pool.map(vlit,ch(nv)));log('sun')
  hit=np.concatenate(pool.map(gather,ch(nv,8000)));log('gather')
alb=mats[M,:3];em=mats[M,3:6];nd=np.clip(fn@sun,0,None)*lit
dirE=nd[:,None]*sunL;vi=inv.reshape(-1,3);irr=np.full((nv,3),.12)
for it in range(3):
  LF=np.concatenate([alb*(dirE+irr[vi].mean(1))+em,sky[None]]).astype(np.float32)
  irr=np.concatenate([LF[hit[a:b]].mean(1) for a,b in ch(nv)]) # -1 -> sky
  log('bounce',it,irr.mean(0))
np.savez('/tmp/w/baked.npz',VP=VP,VN=VN,VM=VM,irr=irr.astype(np.float32),vl=vl,F=vi.astype(np.uint32),O=O,M=M,mats=mats,names=names,on=on)
log('done irr max',irr.max(0))
