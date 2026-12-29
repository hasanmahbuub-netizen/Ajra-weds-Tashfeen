import numpy as np,bpy
rng=np.random.default_rng(3)
def resample(G,n):
    """G: (m,k,3) guides -> n points each by arc length"""
    out=np.zeros((len(G),n,3))
    for i,g in enumerate(G):
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(g,axis=0),axis=1))];t=np.linspace(0,d[-1],n)
        for c in range(3):out[i,:,c]=np.interp(t,d,g[:,c])
    return out
def children(G,per,spread,tip=.25,frizz=.0,wave=0,wl=6.,cut=.12,clump=1.):
    """clumps of hairs around guides. spread = width at the root (cm), tip = share of it left at the end"""
    m,n,_=G.shape;t=np.linspace(0,1,n)[None,:,None];T=np.gradient(G,axis=1);T/=np.linalg.norm(T,axis=2,keepdims=True)+1e-9
    up=np.array([.3,.1,.9]);A=np.cross(T,up);A/=np.linalg.norm(A,axis=2,keepdims=True)+1e-9;B=np.cross(T,A);S=[]
    L=np.linalg.norm(np.diff(G,axis=1),axis=2).sum(1)[:,None,None]
    for k in range(per):
        r=np.sqrt(rng.random((m,1,1)));an=rng.random((m,1,1))*2*np.pi;w=spread*((1-t**1.4*clump)+tip*t**1.4*clump)
        off=A*np.cos(an)*r*w+B*np.sin(an)*r*w*.55
        if wave:ph=rng.random((m,1,1))*.9;off=off+wave*(A*np.sin(2*np.pi*(t*L/wl)+ph*2)+B*np.cos(2*np.pi*(t*L/wl)+ph*2))*np.clip(t*3,0,1)
        if frizz:
            p=rng.normal(size=(m,4,3));tt=t*3;i0=np.clip(np.floor(tt).astype(int),0,2);f=tt-i0;f=f*f*(3-2*f);q=np.take_along_axis(p,np.broadcast_to(i0,(1,n,1)).repeat(m,0).repeat(3,2),1)*(1-f)+np.take_along_axis(p,np.broadcast_to(i0+1,(1,n,1)).repeat(m,0).repeat(3,2),1)*f;off=off+q*frizz*t
        P=G+off;c=1-cut*rng.random(m);
        if cut:P=np.stack([np.stack([np.interp(np.linspace(0,c[i],n),np.linspace(0,1,n),P[i,:,x]) for x in range(3)],1) for i in range(m)])
        S.append(P)
    return np.concatenate(S)
def curves(name,P,mat,r=.012,tip=.25,sc=.01,coll=None,parent=None):
    m,n,_=P.shape;c=bpy.data.hair_curves.new(name);c.add_curves([n]*m);c.points.foreach_set('position',(P*sc).astype(np.float32).ravel())
    t_=np.linspace(0,1,n);rr=np.tile(r*sc*(1-(1-tip)*t_**2)*np.clip(.15+t_*n/3.,0,1),m).astype(np.float32);c.points.foreach_set('radius',rr);c.materials.append(mat)
    a=c.attributes.new('rnd','FLOAT','CURVE');a.data.foreach_set('value',rng.random(m).astype(np.float32));a=c.attributes.new('along','FLOAT','POINT');a.data.foreach_set('value',np.tile(np.linspace(0,1,n),m).astype(np.float32))
    o=bpy.data.objects.new(name,c);(coll or bpy.context.scene.collection).objects.link(o);o.parent=parent;return o
