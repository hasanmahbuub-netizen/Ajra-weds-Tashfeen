import pickle,numpy as np,cv2
from ict import *
from PIL import Image,ImageOps
import numba as nb
o_,en=pickle.load(open('fit.pkl','rb'));D=pickle.load(open('lm.pkl','rb'));N=1024
tr=[];tt=[]
for f,t in zip(F[:9230],T[:9230]):
    n=4 if f[3]>=0 else 3
    for q in([0,1,2],[0,2,3])[:n-2]:tr.append(f[q]);tt.append(t[q])
tr=np.array(tr);tt=np.array(tt)
@nb.njit
def rast(uv,N):
    I=np.full((N,N),-1,np.int32);B=np.zeros((N,N,3),np.float32)
    for k in range(len(uv)):
        a,b,c=uv[k]*N;d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(d)<1e-9:continue
        for y in range(max(0,int(min(a[1],b[1],c[1]))),min(N,int(max(a[1],b[1],c[1]))+2)):
            for x in range(max(0,int(min(a[0],b[0],c[0]))),min(N,int(max(a[0],b[0],c[0]))+2)):
                v=((x-a[0])*(c[1]-a[1])-(y-a[1])*(c[0]-a[0]))/d;w=((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]))/d
                if v>=-.01 and w>=-.01 and v+w<=1.01:I[y,x]=k;B[y,x]=np.array([1-v-w,v,w])
    return I,B
@nb.njit
def depth(P,tr,W,H):
    Z=np.full((H,W),1e9,np.float32)
    for k in range(len(tr)):
        a,b,c=P[tr[k,0]],P[tr[k,1]],P[tr[k,2]];d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(d)<1e-9:continue
        for y in range(max(0,int(min(a[1],b[1],c[1]))),min(H,int(max(a[1],b[1],c[1]))+2)):
            for x in range(max(0,int(min(a[0],b[0],c[0]))),min(W,int(max(a[0],b[0],c[0]))+2)):
                v=((x-a[0])*(c[1]-a[1])-(y-a[1])*(c[0]-a[0]))/d;w=((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]))/d
                if v>=0 and w>=0 and v+w<=1:
                    z=a[2]+(b[2]-a[2])*v+(c[2]-a[2])*w
                    if z<Z[y,x]:Z[y,x]=z
    return Z
uv=VT[tt].copy();uv[:,:,1]=1-uv[:,:,1];Ix,Bc=rast(uv,N);mk=Ix>=0;np.savez('uvmap.npz',I=Ix,B=Bc,tr=tr)
over=[]
for who,(a,fr) in o_.items():
    acc=[];Ws=[]
    for q in fr:
        d=D[q['k']];im=np.array(ImageOps.exif_transpose(Image.open(d['f'])).convert('RGB'));H,W=im.shape[:2]
        X=(b+np.tensordot(a,I,1)+np.tensordot(q['e'],E[en],1))[:9409];Y=X@q['R'].T+q['t'];s=q['S'];u=q['f']*Y[:,:2]/Y[:,2:]*s+[W/2,H/2]
        c=d['c'];hs=d['size']*.75;sc=512/(2*hs);M=np.array([[sc,0,-(c[0]-hs)*sc],[0,sc,-(c[1]-hs)*sc]]);cr=cv2.warpAffine(im,M,(512,512),flags=cv2.INTER_AREA if sc<1 else cv2.INTER_CUBIC)
        P=np.concatenate([(u-[c[0]-hs,c[1]-hs])*sc,Y[:,2:]],1);Zb=depth(P,tr,512,512)
        n=np.cross(Y[tr[:,1]]-Y[tr[:,0]],Y[tr[:,2]]-Y[tr[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;ctr=Y[tr].mean(1);fc=-(n*ctr/np.linalg.norm(ctr,axis=1)[:,None]).sum(1)
        T3=P[tr[Ix[mk]]];p=(T3*Bc[mk][:,:,None]).sum(1);fc=fc[Ix[mk]]
        qx=np.clip(np.rint(p[:,0]).astype(int),0,511);qy=np.clip(np.rint(p[:,1]).astype(int),0,511);zz=Zb[qy,qx];vis=(np.abs(zz-p[:,2])<.6)*np.clip(np.abs(fc)-.35,0,1)**1.5*(p[:,0]>1)*(p[:,0]<510)*(p[:,1]>1)*(p[:,1]<510)
        cxy=cv2.GaussianBlur(cr,(0,0),.7)[qy,qx].astype(np.float32)
        m=vis>.1;g=np.median(cxy[m],0);acc.append(np.log(cxy+4)-np.log(g+4));Ws.append(vis*min(1,d['size']/250));acc[-1]=acc[-1]+0;q['g']=g
        v=cr.copy();
        for e in np.unique(np.sort(np.concatenate([tr[::6,[0,1]]]),1),axis=0):cv2.line(v,tuple(P[e[0],:2].astype(int)),tuple(P[e[1],:2].astype(int)),(0,255,0),1)
        over.append(np.hstack([cr,v]))
    A=np.array(acc);Wt=np.array(Ws);g=np.median([q['g'] for q in fr],0);print(who,'median skin',g.astype(int))
    # weighted median
    out=np.zeros((N,N,3),np.uint8);res=[]
    for ch in range(3):
        o=np.argsort(A[:,:,ch],0);w=np.take_along_axis(Wt,o,0);cs=np.cumsum(w,0);k=(cs<cs[-1]*.5).sum(0);k=np.minimum(k,len(A)-1);res.append(np.take_along_axis(np.take_along_axis(A[:,:,ch],o,0),k[None],0)[0])
    c=np.exp(np.stack(res,1)+np.log(g+4))-4;out[mk]=np.clip(c,0,255);Image.fromarray(out).save(who+'_uv.png')
over=[cv2.resize(x,(340,170)) for x in over];over+=[over[0]*0]*((-len(over))%5);Image.fromarray(np.vstack([np.hstack(over[i:i+5]) for i in range(0,len(over),5)])).save('over.jpg')
