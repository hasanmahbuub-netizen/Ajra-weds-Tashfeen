# MakeHuman CC0 base mesh -> stylised numpy body. Blender coords (metres, Z up, facing -Y)
import numpy as np, json, os, pickle
D='/home/user/makehumancommunity/makehuman/makehuman/data/'
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
_c='/tmp/c/base.pkl'
def base():
    if os.path.exists(_c): return pickle.load(open(_c,'rb'))
    V=[];T=[];F={};g=None
    for l in open(D+'3dobjs/base.obj'):
        p=l.split()
        if not p: continue
        if p[0]=='v':V.append([float(x) for x in p[1:4]])
        elif p[0]=='vt':T.append([float(x) for x in p[1:3]])
        elif p[0]=='g':g=p[1]
        elif p[0]=='f':
            q=[x.split('/') for x in p[1:]]
            F.setdefault(g,[]).append(([int(x[0])-1 for x in q],[int(x[1])-1 for x in q]))
    r=(np.array(V),np.array(T),F);pickle.dump(r,open(_c,'wb'));return r
def tgt(n):
    f=D+'targets/'+n+'.target';d=np.zeros((19158,3))
    for l in open(f):
        if l[0]=='#' or not l.strip():continue
        p=l.split();d[int(p[0])]=[float(x) for x in p[1:4]]
    return d
def both(n): return tgt(n)+tgt(n.replace('/l-','/r-'))
def toB(v): return np.stack([v[:,0],-v[:,2],v[:,1]],1)/10
class Body:
    def __init__(s,spec):
        s.spec=spec;s.name0=spec['name'];V,T,F=base();s.T=T;s.F=F;v=V.copy();g=spec['g']
        for r,w in spec['race'].items(): v+=w*tgt(f'macrodetails/{r}-{g}-young')
        for (m,wt),w in spec['build'].items():
            v+=w*tgt(f'macrodetails/universal-{g}-young-{m}muscle-{wt}weight')
            for h,k in spec['height'].items(): v+=w*k*tgt(f'macrodetails/height/{g}-young-{m}muscle-{wt}weight-{h}')
            v+=w*spec.get('ideal',.5)*tgt(f'macrodetails/proportions/{g}-young-{m}muscle-{wt}weight-idealproportions')
        for n,w in spec['t'].items(): v+=w*(both(n) if '/l-' in n else tgt(n))
        E=np.unique(np.sort(np.array([(f[i],f[(i+1)%len(f)]) for f,_ in F['body'] for i in range(len(f))]),1),axis=0);s.E=E
        s.deg=np.bincount(E.ravel(),minlength=len(v)).clip(1)
        # keep eyelids, lips, nostrils, ears crisp; relax the rest of the face
        lip=np.linalg.norm(tgt('mouth/mouth-upperlip-volume-incr')+tgt('mouth/mouth-lowerlip-volume-incr'),axis=1);ear=np.linalg.norm(tgt('ears/l-ear-scale-incr')+tgt('ears/r-ear-scale-incr'),axis=1)
        ns=np.linalg.norm(tgt('nose/nose-volume-incr'),axis=1)+np.linalg.norm(tgt('nose/nose-point-width-incr'),axis=1);el=v[np.unique([i for f,_ in F['helper-l-eye'] for i in f])];ec=(el.min(0)+el.max(0))/2;er=np.ptp(el[:,0])/2
        q=v*1.;q[:,0]=np.abs(q[:,0]);de=np.linalg.norm(q-ec,axis=1)
        s.crisp=np.clip(smooth(.05,.25,lip/lip.max())+smooth(.0,.2,ear/ear.max())+smooth(er*1.9,er*1.35,de)+smooth(.0,.12,ns/ns.max()),0,1)
        rel=(1-s.crisp)*smooth(5.6,6.2,v[:,1])*spec.get('relax',0)
        v=s.lap(v,14,rel)
        s.raw=v
        if spec.get('rest'):
            d=np.zeros_like(v)
            for n,w in spec['rest'].items():
                for r,rw in spec['race'].items(): d+=w*rw*tgt(f'expression/units/{r}/{n}')
            v=v+s.lap(d,spec.get('ksoft',2),(1-s.crisp*.85))
        s.raw=v;b=toB(v)
        s.idx={k:np.unique([i for f,_ in fs for i in f]) for k,fs in F.items()}
        el=b[s.idx['helper-l-eye']];s.ec=(el.min(0)+el.max(0))/2;s.er=np.ptp(el,axis=0)[0]/2
        J=json.load(open(D+'rigs/default.mhskel'));s.J=J
        s.Jp=lambda n,X:X[J['joints'][n]].mean(0)
        s.neckp=s.Jp('neck02____head',b)
        s.z0=b[s.idx['body']][:,2].min()
        s.V=s.warp(b);w=s.V[s.idx['body']]
        s.scale=(spec['H']-.014)/(w[:,2].max()-w[:,2].min());s.off=-w[:,2].min()*s.scale
        s.V=s.fin(s.V)
        e=s.V[s.idx['helper-l-eye']];s.eye=(e.min(0)+e.max(0))/2;s.eyer=np.ptp(e,axis=0)[0]/2
    def lap(s,x,n,w):
        x=x.copy();a,b=s.E.T
        for _ in range(n):
            m=np.stack([np.bincount(a,x[b,i],len(x))+np.bincount(b,x[a,i],len(x)) for i in range(3)],1)/s.deg[:,None]
            has=(np.bincount(s.E.ravel(),minlength=len(x))>0)[:,None];x=np.where(has,x+(m-x)*np.asarray(w)[:,None]*.6,x)
        return x
    def fin(s,p): p=p*s.scale;p[:,2]+=s.off+s.spec.get('sole',.014);return p
    def warp(s,b):
        b=b.copy();sp=s.spec;p=s.neckp
        # head bigger around the neck
        k=smooth(p[2]-.02,p[2]+.075,b[:,2]);f=1+(sp['head']-1)*k
        c=np.array([0,p[1],p[2]]);q=c+(b-c)*f[:,None]
        # big eyes
        ec=c+(s.ec-c)*sp['head']
        R=s.er*sp['head'];q0=q.copy();mv=np.array(sp.get('emove',(0,0,0)))
        for sx in(1,-1):
            e=ec*[sx,1,1];d=q0-e;dz=np.where(d[:,2]<0,d[:,2]*sp.get('below',1.3),d[:,2]);r=np.sqrt(d[:,0]**2+(d[:,1]*.8)**2+dz**2);r1=np.linalg.norm(d*[1,.8,1],axis=1)
            w=1-smooth(R*1.25,R*sp.get('efall',3.0),r);w=np.maximum(w,1-smooth(R*1.3,R*2.6,r1)*1.0)
            w*=smooth(-R*1.3,R*1.3,q0[:,0]*sx)
            q=q+(d*(sp['eyes']-1)+mv*[sx,1,1]+np.array([0,R*(sp['eyes']-1)*sp.get('eback',.75),0]))*w[:,None]
        # sculpt in eye units, symmetric: (x,z, rx,rz, dx,dy,dz)
        e=ec+np.array(sp.get('emove',(0,0,0)))+np.array([0,s.er*sp['head']*(sp['eyes']-1)*sp.get('eback',.75),0]);R=s.er*sp['head']*sp.get('eref',sp['eyes']);fr=smooth(e[1]+R*4.5,e[1]+R*2.2,q[:,1]);out=q.copy()
        for x,z,rx,rz,dx,dy,dz in sp.get('sculpt',[]):
            sg=np.where(q[:,0]>=0,1.,-1.);ax=np.abs(q[:,0]);g=np.exp(-((ax-x*R)/(rx*R))**2-((q[:,2]-e[2]-z*R)/(rz*R))**2)*fr
            if x==0: sg=sg*np.clip(ax/(rx*R*.5),0,1)
            else: sg=sg*np.clip(ax/(R*.3),0,1)
            out+=np.stack([sg*g*dx*R,g*dy*R,g*dz*R],1)
        q=out
        if hasattr(s,'crisp'): q=s.lap(q,12,(1-s.crisp)*smooth(p[2]+.02,p[2]+.08,b[:,2])*.9)
        # shorter lower face: everything under the eyes slides up, the neck takes up the slack
        k=sp.get('face',1.);z=q[:,2]-e[2];head=smooth(p[2]-.02,p[2]+.055,b[:,2]);zz=np.where(z<-R*.7,-R*.7+(z+R*.7)*k,z);q[:,2]+=(zz-z)*head
        q[:,2]-=sp.get('neckcut',0)*smooth(p[2]-.055,p[2]+.05,b[:,2])
        return q
    def key(s,parts):
        d=np.zeros((19158,3))
        for n,w in parts.items():
            for r,rw in s.spec['race'].items(): d+=w*rw*tgt(f'expression/units/{r}/{n}')
        if s.spec.get('ksoft'): d=s.lap(d,s.spec['ksoft'],(1-s.crisp*.85))
        return s.fin(s.warp(toB(s.raw+d)))
    def faces(s,g,pick=None):
        """returns local verts idx, faces, uvs"""
        fs=s.F[g] if isinstance(g,str) else sum((s.F[x] for x in g),[])
        if pick is not None: fs=[f for f in fs if pick(f[0])]
        ids=np.unique([i for f,_ in fs for i in f]);m={int(j):k for k,j in enumerate(ids)}
        return ids,[[m[i] for i in f] for f,_ in fs],[t for _,t in fs]
