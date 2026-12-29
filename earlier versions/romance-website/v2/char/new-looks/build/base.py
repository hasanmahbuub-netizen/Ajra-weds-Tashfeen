"""Shared: measured head -> stylised head geometry, in centimetres, Z up, looking along -Y, origin between the ears."""
import numpy as np,pickle
from ict import *
from scipy.spatial import cKDTree
FIT,_en=pickle.load(open('/tmp/d/fit.pkl','rb'));idx=np.load('/tmp/d/corr.npz')['idx']
def zup(v):return np.stack([v[:,0],-v[:,2],v[:,1]],1)
STY=dict(
 ajra=dict(ex=.85,eye=1.38,expr=dict(mouthSmile_L=.62,mouthSmile_R=.62,cheekSquint_L=.35,cheekSquint_R=.35,mouthDimple_L=.15,mouthDimple_R=.15,eyeWide_L=.03,eyeWide_R=.03)),
 tash=dict(ex=1.3,eye=1.12,expr=dict(mouthSmile_L=.85,mouthSmile_R=.85,cheekSquint_L=.45,cheekSquint_R=.45,jawOpen=.10,mouthUpperUp_L=.40,mouthUpperUp_R=.40,mouthLowerDown_L=.25,mouthLowerDown_R=.25)))
def headverts(who,expr=None,ex=None,eye=None):
    s=STY[who];a=FIT[who][0].copy();mid=(FIT['ajra'][0]+FIT['tash'][0])/2
    k=ex or s['ex'];a=mid*1.15+(a-mid)*k*1.5
    a=np.clip(a,-3.2,3.2);v=b+np.tensordot(a,I,1)
    # both sides even: a designed face is calmer than a measured one
    v=.5*v+.5*mirror(v)
    e=eye or s['eye']
    for lo,hi,sg in((21451,23020,1),(23021,24590,-1)):
        c=v[lo:hi+1].mean(0);d=v-c;d2=d.copy();d2[:,2]*=.6;w=np.exp(-(np.linalg.norm(d2,axis=1)/2.6)**4)[:,None];w[lo:hi+1]=1
        v=v+d*w*(e-1)*np.array([1,1.0,.9])
    if who=='ajra':   # full lips, as in every picture
        c=(v[idx[13]]+v[idx[14]])/2;d=v-c;w=np.exp(-((d[:,0]/3.1)**2+(d[:,1]/1.7)**2+(d[:,2]/4)**2)**1.5)[:,None];v=v+d*w*np.array([.03,.26,.10])
    # what the pictures show more strongly than the average face does
    n=v[idx[1]];nw=dict(ajra=.13,tash=.07)[who];w=np.exp(-((v[:,0]/2.6)**2+((v[:,1]-n[1])/1.9)**2+((v[:,2]-n[2])/3.2)**2)**1.5);v[:,0]*=1+nw*w
    ck=v[idx[50]][1];w=np.exp(-((v[:,1]-ck+1.8)/4.2)**2)*np.clip((v[:,2]+1.5)/4,0,1);v[:,0]*=1+dict(ajra=-.055,tash=.055)[who]*w
    x=s['expr'] if expr is None else expr
    for n,t in x.items():v=v+t*E[names.index(n)]
    return zup(v)
_mir=None
def mirror(v):
    global _mir
    if _mir is None:_mir=cKDTree(b).query(b*[-1,1,1])[1]
    return v[_mir]*[-1,1,1]
