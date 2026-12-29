# extra surfaces for the gallery, canteen and auditorium, measured from Anik's pictures (v2/ref/places)
import tex;from tex import *
import sys
def mosaic(name,cols,mort,n_t,size,seed,amp=.10,rough=.62,depth=.006,joint=4.):
    n=2048;r,c,k,d=grid(n,n_t,n_t,joint,0,2.4,1.4);g=np.random.default_rng(seed);C=np.array([hx(x) for x in cols])
    col=C[g.integers(0,len(C),(n_t,n_t))][r,c];v=g.normal(0,amp,(n_t,n_t))[r,c][...,None];fine=spec(n,.8,8,None,seed+1)[...,None];mid=spec(n,1.4,3,160,seed+2)[...,None];cl=spec(n,1.2,6,60,seed+3)[...,None]
    col=col*(1+v)*(1+.06*fine+.10*mid);col=col*(1-.25*sm(cl,.6,1.6))+hx('#6E5F4A')*.25*sm(cl,.6,1.6);K=k[...,None];col=col*K+hx(mort)*(1+.08*fine)*(1-K)
    st=np.floor(spec(n,1.3,3,60,seed+4)*2.2)/2.2;tl=g.normal(0,.35,(n_t,n_t))[r,c];put(name,col,k*(1+tl)+.45*st*k+.12*mid[...,0],np.clip(rough+.08*mid[...,0]+.2*(1-k),0,1),size,depth)
mosaic('slatewall',['#8B7568','#7A6A62','#96806F','#6F6360','#A08C7C','#857A74'],'#5F564E',14,3.,101)
mosaic('slatecol',['#7E7D66','#6E6F5C','#8C8A72','#5F6153','#97927A','#757058'],'#55534a',14,3.,111)
brick('cladding',['#B08A5C','#BD9767','#C6A274','#A98254'],'#8D7150',121,4.,26,9,.05)
brick('stonegrey',['#7F8683','#8F9592','#A39A90','#B5A99B','#75807F','#C0B6A8'],'#6B6A64',131,4.,34,11,.09)
tiles('tantile',['#C39C65','#BE965F','#C8A26C'],'#8E734C',8,3.2,141,.34,2.6,.022,.03,.0012,wear=.10)
def panels():
    n=2048;cols_,rows=4,10;y,x=np.mgrid[0:n,0:n].astype(np.float32);g=np.random.default_rng(151)
    r,c,k,d=grid(n,cols_,rows,4.,.5,1.6,0);w=spec(n,2.,1,18,152,(1.,3.));fib=spec(n,.7,10,None,153,(9.,1.));v=g.normal(0,.055,(rows,cols_))[r,c]
    t=np.clip(.45+.16*w+.18*fib,0,1)[...,None];col=(hx('#C98E3C')*(1-t)+hx('#DDA651')*t)*(1+v[...,None])
    perf=(g.random((rows,cols_))<.38)[r,c];s=n/160;dx=(x%s)-s/2;dy=(y%s)-s/2;hole=(1-sm(np.sqrt(dx*dx+dy*dy),1.7,2.9))*perf*(d>14)
    col=col*(1-.8*hole[...,None]);K=k[...,None];col=col*K+hx('#5A3A18')*(1-K);put('honeypanel',col,k*1.-.8*hole+.03*fib,np.clip(.30+.05*fib+.4*hole,0,1),4.8,.0025)
panels()
n=2048;a=spec(n,.5,30,500,161);b=spec(n,.55,22,420,162);m=spec(n,1.6,2,50,163);col=np.ones((n,n,3),np.float32)*hx('#968C80')*(1+.03*m)[...,None]
for q,cc,s in((sm(a,.9,1.3),'#5E564F',.8),(sm(b,1.,1.4),'#C2B8AB',.8),(sm(-a,1.5,1.9),'#7E5F4C',.6)):col=col*(1-(q*s)[...,None])+hx(cc)*(q*s)[...,None]
put('terrazzo',col,.1*a,np.clip(.36+.06*m,0,1),1.6,.0001)
