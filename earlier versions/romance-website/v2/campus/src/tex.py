# Tileable surface maps, measured from the reference photos. Writes tex/<name>_{c,n,r}.png
import numpy as np
from PIL import Image
rng=np.random.default_rng(7)
def hx(h):h=h.lstrip('#');return np.array([int(h[i:i+2],16) for i in(0,2,4)],np.float32)/255
def spec(n,beta=1.6,lo=1,hi=None,seed=0,ax=(1,1),m=None):
    m=m or n;r=np.random.default_rng(seed);f=np.fft.rfft2(r.standard_normal((m,n)).astype(np.float32))
    ky=np.fft.fftfreq(m,1/m)[:,None]*ax[1];kx=np.fft.rfftfreq(n,1/n)[None]*ax[0];k=np.sqrt(kx*kx+ky*ky);k[0,0]=1
    a=k**(-beta/1.0);a[k<lo]=0
    if hi:a*=np.exp(-(k/hi)**2)
    x=np.fft.irfft2(f*a,s=(m,n));x-=x.mean();x/=x.std()+1e-9;return x.astype(np.float32)
def sm(x,a,b):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def put(name,c,h,r,size,depth):
    n=c.shape[1];px=n/size
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5*depth*px;gy=(np.roll(h,1,0)-np.roll(h,-1,0))*.5*depth*px
    nz=1/np.sqrt(gx*gx+gy*gy+1);N=np.stack([-gx*nz,-gy*nz,nz],-1)*.5+.5   # row 0 is the top: v = 1-row
    f=lambda x:(np.clip(x,0,1)*255+.5).astype(np.uint8)
    Image.fromarray(f(c)).save(f'tex/{name}_c.jpg',quality=93);Image.fromarray(f(N)).save(f'tex/{name}_n.jpg',quality=94,subsampling=0);Image.fromarray(f(r)).save(f'tex/{name}_r.jpg',quality=92)
    print(name,c.shape)
def grid(n,cols,rows,joint_px,offset=0.,soft=1.5,wob=0):
    y,x=np.mgrid[0:n,0:n].astype(np.float32);
    if wob:x=x+wob*spec(n,1.5,2,40,31);y=y+wob*spec(n,1.5,2,40,32)
    ch=n/rows;cw=n/cols;r=np.floor(y/ch);xo=x+(r%2)*offset*cw;c=np.floor(xo/cw)
    fx=(xo-c*cw);fy=(y-r*ch);d=np.minimum(np.minimum(fx,cw-fx),np.minimum(fy,ch-fy))
    return (r%rows).astype(int),(c%cols).astype(int),sm(d,joint_px*.5-soft*.5,joint_px*.5+soft),d
def brick(name,cols,mort,seed,size=4.,rows=62,nc=16,amp=.042):
    n=2048;r,c,k,d=grid(n,nc,rows,3.4,.5,1.6,.5);g=np.random.default_rng(seed)
    clus=spec(64,1.4,1,14,seed)[:rows,:nc]
    pick=(clus+.55*g.standard_normal((rows,nc)))[r,c]
    C=np.array([hx(x) for x in cols]);t=sm(pick,-1.6,1.9)[...,None]*(len(C)-1);i=np.clip(t.astype(int),0,len(C)-2);f=t-i
    col=C[i[...,0]]*(1-f)+C[i[...,0]+1]*f
    v=g.normal(0,amp,(rows,nc))[r,c][...,None];hue=g.normal(0,.007,(rows,nc,3))[r,c]
    fine=spec(n,.75,6,None,seed+1)[...,None];mid=spec(n,1.3,3,120,seed+2)[...,None]
    col=col*(1+v+hue)*(1+.035*fine+.03*mid)
    pit=sm(spec(n,.4,60,400,seed+3),2.7,3.4)[...,None];col=col*(1-.35*pit)
    m=hx(mort)*(1+.06*fine+.05*mid);K=k[...,None];col=col*K+m*(1-K)
    col*=1-.18*(1-sm(d,2,7))[...,None]*K
    tilt=g.normal(0,.12,(rows,nc))[r,c]
    h=k*(1+tilt)+.05*fine[...,0]-.3*pit[...,0]*k
    put(name,col,h,.80+.05*fine[...,0]-.04*v[...,0]*3,size,.0035)
def tiles(name,cols,mort,n_t,size,seed,rough=.45,joint=3.,amp=.05,mot=.05,depth=.0025,pat=None,wear=.08,n=2048):
    r,c,k,d=grid(n,n_t,n_t,joint,0,1.6,.25);g=np.random.default_rng(seed);C=np.array([hx(x) for x in cols])
    idx=pat if pat is not None else g.integers(0,len(C),(n_t,n_t));col=C[idx[r,c]]
    v=g.normal(0,amp,(n_t,n_t))[r,c][...,None];fine=spec(n,.8,8,None,seed+1)[...,None];mid=spec(n,1.6,2,60,seed+2)[...,None]
    col=col*(1+v)*(1+.03*fine+mot*mid);K=k[...,None];col=col*K+hx(mort)*(1+.06*fine)*(1-K)
    scr=sm(mid[...,0],.2,2.2);col*=1-wear*scr[...,None]
    tl=g.normal(0,.1,(n_t,n_t))[r,c]
    put(name,col,k*(1+tl)+.02*fine[...,0],np.clip(rough+.10*scr+.03*fine[...,0]+.3*(1-k),0,1),size,depth)
import sys
if __name__=='__main__':
    only=sys.argv[1:]
    if only:
        _p=put
        def put(name,*a):
            if name in only:_p(name,*a)
    brick('brick',['#A18A7B','#B9A28F','#C4B09D','#CEBEAB'],'#ABA196',3)
    brick('redbrick',['#6E3527','#84432F','#93503A','#A2624A'],'#8A7568',9)
    tiles('terracotta',['#A05C40','#97563C','#A96649','#8E5038'],'#6E5a4e',8,2.4,11,.38,4,.05,.06)
    tiles('floorcream',['#CDC1AB','#CABDA6','#D1C6B1'],'#9A907f',6,2.4,15,.26,2.6,.018,.025,.0012,wear=.05)
    # hall floor: cream tile with large terracotta squares
    p=np.zeros((8,8),int)
    for i in range(8):
        for j in range(8):p[i,j]=3 if (i%4<2 and j%4<2) else (i*3+j)%3
    tiles('hallfloor',['#CBB9A0','#C6B297','#D0BFA8','#9C5B42'],'#8d8070',8,3.2,19,.24,3,.03,.04,.0015,p,.07)
    # plaza pavers: cream field with grey interlocking stepped motif (ref 03), 200 mm units on an 8 m repeat
    N=40;P=(np.random.default_rng(5).random((N,N))*3).astype(int);M=np.zeros((20,20),int)
    key=["....................",".....####..####.....",".....#..#..#..#.....","..####..####..####..","..#..##......##..#..","..#..#........#..#..","..####...##...####..",".....#...##...#.....","..####........####..","..#......##......#..","..#......##......#..","..####........####..",".....#...##...#.....","..####...##...####..","..#..#........#..#..","..#..##......##..#..","..####..####..####..",".....#..#..#..#.....",".....####..####.....","....................","...................."]
    for i in range(20):
        for j in range(20):M[i,j]=key[i][j]=='#'
    big=np.tile(M,(2,2));g=np.random.default_rng(6);big[0:20,20:40]=np.where(M,1,0);P=np.where(big>0,3+(g.random((N,N))*2).astype(int),P)
    P[:, [0,20]]=np.where(g.random((N,2))<1,3,3);P[[0,20],:]=4
    tiles('paver',['#C9BC9C','#C2B391','#CFC4A8','#948775','#8B7E6E'],'#7f7565',N,8.,23,.74,1.8,.045,.05,.004,P,.10)
    # granite
    n=2048;a=spec(n,.35,40,None,41);b=spec(n,.5,30,500,42);c=spec(n,.5,25,420,43);m=spec(n,1.5,2,50,44)
    col=np.ones((n,n,3),np.float32)*hx('#B9B5AE');col=col*(1+.035*a+.03*m)[...,None]
    col=np.where(sm(b,1.15,1.5)[...,None]>0,col*(1-sm(b,1.15,1.5)[...,None])+hx('#5B5855')*sm(b,1.15,1.5)[...,None],col)
    k=sm(c,1.1,1.6)[...,None]*.75;col=col*(1-k)+hx('#DCD8CF')*k;k=sm(-c,1.5,2.)[...,None]*.5;col=col*(1-k)+hx('#A58F7C')*k
    put('granite',col,.5*a+.3*b,np.clip(.55+.06*m-.12*sm(b,1.1,1.5),0,1),1.6,.00022)
    # painted plaster (neutral, tinted in the shader)
    f=spec(n,1.,10,None,51);m=spec(n,1.9,1,40,52);roll=spec(n,.9,40,None,53,(1,.35))
    v=1+.010*f+.010*m;put('plaster',np.ones((n,n,3),np.float32)*.86*v[...,None],.6*roll+.8*spec(n,2.,2,60,54),np.clip(.72+.05*m,0,1),3.,.0011)
    # concrete
    st=spec(n,1.4,1,80,55,(1,.12));put('concrete',(np.ones((n,n,3),np.float32)*hx('#A49C90'))*(1+.05*f+.06*m+.06*st)[...,None],f+.6*m,np.clip(.85+.05*m,0,1),3.,.0016)
    # plywood / desk wood: grain runs along u
    def wood(name,cs,size,seed,ring=9.,rough=.38):
        w=spec(n,2.,1,18,seed,(3.2,1.));y=np.mgrid[0:n,0:n][0]/n;ph=(y*ring+.55*w);g1=.5+.5*np.sin(2*np.pi*np.round(ring)*y+2.6*w)
        fib=spec(n,.7,10,None,seed+1,(9.,1.));pore=sm(spec(n,.5,60,700,seed+2,(12.,1.)),1.4,2.4)
        t=np.clip(.25+.5*g1**2+.16*fib,0,1)[...,None];col=hx(cs[0])*(1-t)+hx(cs[1])*t;col*=(1-.16*pore)[...,None]
        put(name,col,.4*fib-.5*pore,np.clip(rough+.06*fib+.12*pore,0,1),size,.00028)
    wood('ply',['#CDA66E','#B98D53'],1.2,61,6.,.36);wood('desk',['#AE7B49','#8B5C33'],1.6,65,8.,.36);wood('slat',['#8C7660','#6B5745'],1.6,69,10.,.7);wood('darkwood',['#6A3A22','#4A2513'],1.6,73,8.,.34)
