import pickle,numpy as np
from ict import *
from scipy.optimize import nnls
D=pickle.load(open('lm.pkl','rb'));Z=np.load('corr.npz');ok=Z['ok']&(Z['sp']<.8);ok[468:]=False;ii=np.where(ok)[0];idx=Z['idx'][ii]
WHO=dict(ajra=[3,7,11,14,17,21,24,28,30,33,34,38,39,41],tash=[4,12,15,16,20,22,23,27,29,32,35,36,37,40,42])
en=[k for k,n in enumerate(names) if not n.startswith(('Pupil','eyeLook'))]
B=b[idx];Bi=I[:,idx];Be=E[en][:,idx];oval=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
w=np.where(np.isin(ii,oval),.45,1.);eyeb=[33,133,159,145,362,263,386,374,61,291,13,14,0,17,1,2,98,327,168,6,152,234,454];w=np.where(np.isin(ii,eyeb),np.maximum(w,1.)*2,w)
def rod(r):
    t=np.linalg.norm(r)+1e-12;k=r/t;K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def proj(X,R,t,f):
    Y=X@R.T+t;return np.stack([f*Y[:,0]/Y[:,2],f*Y[:,1]/Y[:,2]],1),Y
def dproj(Y,f):   # d uv/dY
    J=np.zeros((len(Y),2,3));J[:,0,0]=J[:,1,1]=f/Y[:,2];J[:,0,2]=-f*Y[:,0]/Y[:,2]**2;J[:,1,2]=-f*Y[:,1]/Y[:,2]**2;return J
def skew(v):
    O=np.zeros(len(v));return np.stack([np.stack([O,-v[:,2],v[:,1]],1),np.stack([v[:,2],O,-v[:,0]],1),np.stack([-v[:,1],v[:,0],O],1)],1)
def fit(who,lam=5e-5,le=.0015,it=30):
    fr=[]
    from PIL import Image,ImageOps
    for k in WHO[who]:
        d=D[k];W,H=ImageOps.exif_transpose(Image.open(d['f'])).size;p=d['p'][ii,:2]-[W/2,H/2]
        S=d['size'];f=.85*max(W,H)*(1 if d['size']<700 else 1);z=f*16/S/np.cos(np.radians(d['yaw']))
        R=np.diag([1.,-1,-1]);c=p.mean(0);fr.append(dict(p=p/S,f=f/S,R=R,t=np.array([c[0]/S*z/(f/S)/1.,c[1]/S*z/(f/S),z]),e=np.zeros(len(en)),k=k,S=S))
    a=np.zeros(100)
    sw=np.sqrt(w)[:,None]
    for n in range(it):
        AA=np.eye(100)*lam*len(fr)*1.;bb=-AA@a*1.;err=[]
        Xi=B+np.tensordot(a,Bi,1)
        for q in fr:
            for _ in range(12 if n==0 else 2):
                X=Xi+np.tensordot(q['e'],Be,1);u,Y=proj(X,q['R'],q['t'],q['f']);r=(q['p']-u)*sw;J=dproj(Y,q['f']);Jr=np.concatenate([-J@skew(Y-q['t']),J],2)*sw[:,:,None];A=Jr.reshape(-1,6)
                h=1/np.maximum(1,np.linalg.norm(r,axis=1)/.03);A=A*np.repeat(np.sqrt(h),2)[:,None];rr=(r*np.sqrt(h)[:,None]).ravel()
                x=np.linalg.solve(A.T@A+np.eye(6)*1e-7,A.T@rr);q['R']=rod(x[:3])@q['R'];q['t']=q['t']+x[3:]
            # expression
            if n>1:
                X=Xi+np.tensordot(q['e'],Be,1);u,Y=proj(X,q['R'],q['t'],q['f']);J=dproj(Y,q['f'])@q['R'];A=np.einsum('nij,knj->nik',J,Be)*sw[:,:,None];A=A.reshape(-1,len(en));y=((q['p']-u)*sw).ravel()+A@q['e'];q['e']=np.clip(nnls(np.vstack([A,np.eye(len(en))*np.sqrt(le)]),np.r_[y,np.zeros(len(en))])[0],0,1.2)
            X=Xi+np.tensordot(q['e'],Be,1);u,Y=proj(X,q['R'],q['t'],q['f']);J=dproj(Y,q['f'])@q['R'];A=(np.einsum('nij,knj->nik',J,Bi)*sw[:,:,None]).reshape(-1,100);r=((q['p']-u)*sw);h=np.repeat(1/np.maximum(1,np.linalg.norm(r,axis=1)/.03),2)
            AA+=(A*h[:,None]).T@A;bb+=(A*h[:,None]).T@r.ravel();err.append(np.sqrt((r**2).sum(1).mean()))
        if n>0:a=a+np.linalg.solve(AA,bb)*.8
    print(who,'err%',np.round(np.array(err)*100,1),'|a|',np.abs(a).max().round(2),np.linalg.norm(a).round(2),a[:8].round(1));return a,fr
if __name__=='__main__':
    o={k:fit(k) for k in WHO};pickle.dump((o,en),open('fit.pkl','wb'))
    m=lambda a:b+np.tensordot(a,I,1)
    for k,(a,fr) in o.items():
        v=m(a);g=lambda i,j:np.linalg.norm(v[i]-v[j]);np.save(k+'.npy',v);print(k,'dims',np.ptp(v[:9409],0).round(1))
