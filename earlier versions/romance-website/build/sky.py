# Four painted skies as equirectangular pictures: brush strokes laid along a flowing field over an under-painting.
import numpy as np,cv2,sys
W,H=4096,2048;rng=np.random.default_rng(5)
def noise(w,h,fx,oct=5,seed=0,gain=.5): # tiles in x
    r=np.random.default_rng(seed);o=np.zeros((h,w),np.float32);a=1;t=0
    for k in range(oct):
        n=max(2,int(fx*2**k));m=max(2,int(n*h/w));g=r.random((m+3,n)).astype(np.float32);g=np.concatenate([g[:,-2:],g,g[:,:3]],1)
        x=(np.arange(w)*n/w+2).astype(np.float32);y=(np.arange(h)*m/h+1).astype(np.float32);X,Y=np.meshgrid(x,y)
        o+=a*cv2.remap(g,X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT);t+=a;a*=gain
    return o/t
w,h=W//4,H//4
X,Y=np.meshgrid((np.arange(w)+.5)/w,(np.arange(h)+.5)/h);el=(0.5-Y)*np.pi;az=X*2*np.pi  # az 0..2pi
def sm(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def ramp(e,stops):
    c=np.zeros(e.shape+(3,),np.float32)+np.array(stops[0][1],np.float32)
    for (a,ca),(b,cb) in zip(stops,stops[1:]):k=sm(a,b,e)[...,None];c=c*(1-k)+np.array(cb,np.float32)*k
    return c
hx=lambda s:[int(s[i:i+2],16)/255 for i in(0,2,4)]
P={ # elevation stops (degrees), cloud light, cloud shadow, sun side colour, sun azimuth (0=-z? see dome), stars
 'dawn':dict(st=[(-5,'ffd9b8'),(6,'ffc3b0'),(16,'f9b5c8'),(32,'c9b4e4'),(55,'8fb6ea'),(88,'6f9fe0')],hi='fff4e2',mid='ffc9c4',lo='b79bd6',sun='ffe9a8',az=.30,cov=.50,stars=0,moon=0),
 'gold':dict(st=[(-5,'ffcf87'),(7,'ffb36b'),(18,'ff9f8a'),(34,'e88fb4'),(56,'8f8fdc'),(88,'4f7fd0')],hi='fff0c4',mid='ffab8c',lo='a86fb8',sun='fff0a0',az=.30,cov=.54,stars=0,moon=0),
 'dusk':dict(st=[(-5,'ff9e7a'),(6,'fb7f92'),(16,'d568b0'),(32,'8a5cc4'),(56,'4a4aa8'),(88,'26307c')],hi='ffd0b0',mid='f07fae',lo='5b3f9c',sun='ffc48a',az=.30,cov=.52,stars=.5,moon=1),
 'night':dict(st=[(-5,'3b4f9e'),(7,'2f4794'),(18,'233a86'),(36,'1a2c70'),(60,'121f58'),(88,'0c1644')],hi='8fb8e8',mid='4a78c4',lo='1c2f78',sun='6f8fd8',az=.30,cov=.44,stars=1,moon=1),
}
def paint(name,seed):
    p=P[name];e=np.degrees(el)
    warp=(noise(w,h,5,4,seed+1)-.5);warp2=(noise(w,h,5,4,seed+2)-.5)
    c=ramp(e+warp*16,[(a,hx(b)) for a,b in p['st']])
    da=np.abs(((X-p['az']+.5)%1)-.5)*360;sd=np.hypot(da,(e-9)*1.25);k=np.exp(-(sd/34)**1.5)[...,None]*.75;c=c*(1-k)+np.array(hx(p['sun']),np.float32)*k
    # clouds: billowing masses, lit from the glow, denser toward the horizon
    U=((X*1+warp*.05)%1);n=noise(w,h,7,6,seed+3,.55);Mx=((X+warp*.055)*w).astype(np.float32)%w;My=np.clip((Y+warp2*.05)*h,0,h-1).astype(np.float32);d=cv2.remap(n,Mx,My,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    big=noise(w,h,3,3,seed+9);dens=d*.7+big*.3;cov=1-p['cov']+.055*sm(35,80,e)-.035*sm(30,5,e)
    m=sm(cov-.005,cov+.075,dens)*sm(-3,3,e)
    up=np.roll(dens,-9,0);side=np.sin((X-p['az'])*2*np.pi);sh=(dens-np.roll(dens,9,0))*9+(dens-np.roll(dens,(-np.sign(side.mean())).astype(int)*7,1))*4;lit=np.clip(.52+sh*1.6,0,1)
    hi,mi,lo=[np.array(hx(p[q]),np.float32) for q in('hi','mid','lo')]
    cc=np.where(lit[...,None]>.5,mi+(hi-mi)*(lit[...,None]*2-1),lo+(mi-lo)*(lit[...,None]*2));cc=cc*(.55+.45*1)+0;cc=cc*(1-.25*sm(20,80,e)[...,None])+c*(.25*sm(20,80,e)[...,None])
    c=c*(1-m[...,None]*.93)+cc*m[...,None]*.93
    # flow: along the wind, curling round the clouds, with whirls when there are stars
    f=noise(w,h,4,3,seed+5)*1.3+dens*1.0
    if p['stars']>=1:
        S=[(rng.random(),rng.uniform(16,62),rng.uniform(6,13)) for _ in range(22)]
    else:S=[]
    gy,gx=np.gradient(cv2.GaussianBlur(f.astype(np.float32),(0,0),5));vx=gy*h*.55+.55;vy=-gx*w*.55*.5
    glow=np.zeros((h,w),np.float32)
    for a,b,r in S:
        dx=((X-a+.5)%1-.5)*360*np.cos(np.radians(b));dy=e-b;q=np.hypot(dx,dy)+1e-3;k=2.2*np.exp(-(q/(r*1.0))**2);vx+=(-dy/q)*-3.2*k*np.sign(r-8.);vy+=(dx/q)*3.2*k*np.sign(r-8.)
        ring=.5+.5*np.cos(q/r*11);g=np.exp(-(q/(r*.62))**2)*(.35+.5*ring)+1.6*np.exp(-(q/(r*.13))**2);glow+=g
    if len(S):
        k=np.clip(glow,0,1)[...,None];c=c*(1-k*.62)+np.array(hx('bcd6f2'),np.float32)*k*.62;k=np.clip(glow-.95,0,1)[...,None];c=c*(1-k)+np.array(hx('fff1b8'),np.float32)*k
    if p['moon']:
        a,b=.62,34;dx=((X-a+.5)%1-.5)*360*np.cos(np.radians(b));dy=e-b;q=np.hypot(dx,dy);k=np.clip(np.exp(-(q/11)**2)*.6,0,1)[...,None];c=c*(1-k)+np.array(hx('ffe7b0'),np.float32)*k
        disc=sm(3.3,3.0,q)*(1-sm(3.2,2.9,np.hypot(dx-1.3,dy-.8))*(1 if name=='night' else 1));k=disc[...,None];c=c*(1-k)+np.array(hx('fff6d8'),np.float32)*k
    n_=np.hypot(vx,vy)+1e-5;vx/=n_;vy/=n_
    base=np.clip(c,0,1)
    out=cv2.resize((base*255).astype(np.uint8),(W,H),interpolation=cv2.INTER_CUBIC);PAD=256;out=np.concatenate([out[:,-PAD:],out,out[:,:PAD]],1)
    j=np.random.default_rng(seed)
    for (cnt,L,T,jit) in((26000,150,30,.05),(60000,84,15,.05),(90000,46,8,.055),(60000,26,4,.05)):
        x=j.random(cnt)*w;y=np.arcsin(j.random(cnt)*1.10-.10).clip(-.09,1.56);y=(0.5-y/np.pi)*h
        ix=x.astype(int)%w;iy=np.clip(y.astype(int),0,h-1);col=base[iy,ix]*(1+j.normal(0,jit,(cnt,1)))+j.normal(0,jit*.35,(cnt,3))
        px,py=[x],[y];
        for s in range(5):
            i=np.clip(py[-1].astype(int),0,h-1);k=px[-1].astype(int)%w;st=1/np.maximum(np.cos(el[i,k]),.22);px.append(px[-1]+vx[i,k]*L/4/5*st);py.append(py[-1]+vy[i,k]*L/4/5)
        Q=np.stack([np.stack(px,1)*4+PAD,np.stack(py,1)*4],2);wd=T*(.6+.7*j.random(cnt));col=(np.clip(col,0,1)*255).astype(int);Q=np.round(Q*8).astype(np.int32)
        stx=(1/np.maximum(np.cos(el[iy,ix]),.35))
        for i in range(cnt):cv2.polylines(out,[Q[i]],False,col[i].tolist(),max(1,int(wd[i]*min(stx[i],1.8))),cv2.LINE_AA,3)
    out=out[:,PAD:-PAD]
    # the ridge of the paint
    g=cv2.cvtColor(out,cv2.COLOR_RGB2GRAY).astype(np.float32);r=g-cv2.GaussianBlur(g,(0,0),3);rel=np.clip((r-np.roll(np.roll(r,2,0),2,1))*.28,-14,14)
    out=np.clip(out.astype(np.float32)+rel[...,None],0,255).astype(np.uint8)
    if p['stars']:
        cnt=int(900*p['stars']);x=j.random(cnt)*W;y=(0.5-np.arcsin(j.uniform(.14,1,cnt))/np.pi)*H
        for a,b,s in zip(x,y,j.random(cnt)):cv2.circle(out,(int(a*8),int(b*8)),int((1.2+3.4*s**4)*8),(255,246,214) if s>.35 else (214,228,255),-1,cv2.LINE_AA,3)
    if name=='night':
        yy,xx=np.mgrid[0:H//2,0:W];a,b=.62,36;dx=((xx/W-a+.5)%1-.5)*360*np.cos(np.radians(b));dy=(0.5-yy/H)*180-b;q=np.hypot(dx,dy);k=np.clip(sm(4.2,3.95,q)*(1-sm(3.95,3.7,np.hypot(dx-1.9,dy-1.1))),0,1)[...,None]
        t=out[:H//2].astype(np.float32);out[:H//2]=np.clip(t*(1-k)+np.array([255,243,206])*k,0,255).astype(np.uint8)
    R={'dawn':.07,'gold':.12,'dusk':0,'night':0}[name];out=np.roll(out,int(R*W),1)
    F=np.stack([np.ones_like(vx)*.5,-vy*.5+.5,vx*.5+.5],2);F=np.roll(F,int(R*w),1)
    cv2.imwrite(f'/root/b/flow_{name}.png',cv2.resize((np.clip(F[:int(h*100/180)],0,1)*255).astype(np.uint8),(512,143),interpolation=cv2.INTER_AREA))
    cv2.imwrite(f'/root/b/sky_{name}.png',out[...,::-1]);print(name,flush=True)
    F=np.stack([vx*.5+.5,-vy*.5+.5,np.ones_like(vx)*.5],2);return F
for i,n in enumerate(sys.argv[1:]):paint(n,{'dawn':11,'gold':23,'dusk':37,'night':52}[n])
