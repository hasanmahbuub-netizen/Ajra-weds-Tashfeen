import pickle,numpy as np,mediapipe as mp,cv2
from ict import *
from scipy.spatial import cKDTree
from mediapipe.tasks import python as Py;from mediapipe.tasks.python import vision as Vn
L=Vn.FaceLandmarker.create_from_options(Vn.FaceLandmarkerOptions(base_options=Py.BaseOptions(model_asset_path='m/face.task')))
V,lens,sw=pickle.load(open('corr.pkl','rb'));P=np.stack([b[:,0],-b[:,2],b[:,1]],1)
tr=[]
for f in F[:9230]:
    f=[k for k in f if k>=0];tr.append(f[:3]);len(f)==4 and tr.append([f[0],f[2],f[3]])
tr=np.array(tr);A=P[tr[:,0]];e1=P[tr[:,1]]-A;e2=P[tr[:,2]]-A;hits=[[] for _ in range(478)];ims=[]
for a,M in V:
    im=cv2.imread(f'corr{a}.png')[:,:,::-1].copy();r=L.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=im))
    if not r.face_landmarks:print('none',a);continue
    o=M[:3,3]
    for i,q in enumerate(r.face_landmarks[0]):
        d=M[:3,:3]@np.array([(q.x-.5)*sw/lens,-(q.y-.5)*sw/lens,-1.]);d/=np.linalg.norm(d);cv2.circle(im,(int(q.x*600),int(q.y*600)),1,(0,255,0),-1)
        h=np.cross(d,e2);dt=(e1*h).sum(1);s=o-A;u=(s*h).sum(1)/dt;qv=np.cross(s,e1);v=(qv@d)/dt;t=(qv*e2).sum(1)/dt;ok=(u>=0)&(v>=0)&(u+v<=1)&(t>0)
        n=np.cross(e1,e2);n/=np.linalg.norm(n,axis=1)[:,None]
        if ok.any():
            k=np.where(ok)[0][np.argmin(t[ok])];hits[i].append((o+d*t[k],abs(n[k]@d)))
    ims.append(im)
cv2.imwrite('corr.jpg',np.hstack(ims)[:,:,::-1]);X=np.full((478,3),np.nan);sp=np.zeros(478)
for i,h in enumerate(hits):
    if len(h)>1:w=np.array([q[1]**2 for q in h]);p=np.array([q[0] for q in h]);X[i]=(p*w[:,None]).sum(0)/w.sum();sp[i]=np.linalg.norm(p-X[i],axis=1).mean()
ok=~np.isnan(X[:,0]);d,idx=cKDTree(P[:9409]).query(np.nan_to_num(X,nan=1e3));print(ok.sum(),'spread',np.percentile(sp[ok],[50,90,99]))
np.savez('corr.npz',idx=idx,ok=ok&(sp<1.0),sp=sp)
