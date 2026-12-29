from head import *
def grow(h,roots,nr,d0,steps,ds,accel,coll,lift):
    """integrate guides. accel(p,d,t,i)->force ; coll(p)->(closest,normal,signed dist) """
    n=len(roots);P=[roots+nr*.001];d=N(d0);NN=[nr]
    for k in range(steps):
        t=(k+1)/steps;d=N(d+accel(P[-1],d,t));p=P[-1]+d*(ds[:,None] if np.ndim(ds) else ds)
        nn=np.empty_like(p)
        for i in range(n):
            c,nm,dist=coll(p[i]);m=lift[i]*min(1,t*3)
            if dist<m: p[i]=p[i]+nm*(m-dist)
            nn[i]=nm
        d=N(p-P[-1]);P.append(p);NN.append(nn)
    return np.stack(P,1),np.stack(NN,1)
def roots(h,n,rs,ok):
    out=[];nr=[]
    while len(out)<n:
        d=N(rs.randn(3));el=np.degrees(np.arcsin(d[2]));az=np.degrees(np.arctan2(d[0],-d[1]))
        if not ok(el,az):continue
        r=h.bvh.ray_cast(Vector(h.hc+d*.4),Vector(-d))
        if r[0] is None: continue
        out.append(np.array(r[0]));nr.append(np.array(r[1]))
    return np.array(out),np.array(nr)
def poisson(P,nr,r):
    k=[]
    for i,p in enumerate(P):
        if all(np.linalg.norm(p-P[j])>r for j in k):k.append(i)
    return P[k],nr[k]
def sdf(h):
    def f(p):
        c,n,_,d=h.near(p);s=np.dot(p-c,n);return c,(n if s<0 or d<1e-5 else N(p-c)),(-d if s<0 else d)
    return f
def tash_hairline(az):
    a=np.abs(az);return np.interp(a,[0,25,42,55,72,88,98,112,135,180],[31,31,28,20,10,2,0,-10,-26,-30])
def ajra_hairline(az):
    a=np.abs(az);return np.interp(a,[0,20,40,58,75,90,110,140,180],[38,37,31,20,11,4,-12,-24,-28])
def tash_hair(h):
    rs=np.random.RandomState(4);h.hm=hairmat('TASH_hair',*h.B.spec.get('hc3',((.010,.008,.007),(.028,.021,.017),(.035,.024,.018))),.40)
    P,nr=roots(h,2600,rs,lambda e,a:e>tash_hairline(a)+1);e0,_=h.sph(P);hi=e0>30;Pa,na=poisson(P[hi],nr[hi],.0105);Pb,nb_=poisson(P[~hi],nr[~hi],.0066);P=np.concatenate([Pa,Pb]);nr=np.concatenate([na,nb_])
    el,az=h.sph(P);top=smooth(22,46,el);L=.021+h.B.spec.get('topl',.094)*top*(.75+.5*rs.rand(len(P)));front=smooth(70,20,np.abs(az))*top
    # flow: from a crown whorl forward, swept a little to one side
    crown=h.hc+np.array([.012,.055,.12])
    fl=N(P-crown);fl=fl-nr*np.sum(fl*nr,1)[:,None];fl=N(fl+np.array([-.28,-.35,0])*top[:,None]+np.array([0,.3,-.8])*(1-top)[:,None])
    up=nr*(.10+1.0*top)[:,None]
    ph=rs.rand(len(P))*6.28;am=(.015+h.B.spec.get('curl',.62)*top);hs=np.where(rs.rand(len(P))<.5,1,-1)
    def acc(p,d,t):
        side=N(np.cross(d,nr));return fl*(.30)+np.array([0,0,-1])*((.10+.55*t*t)*(.5+.5*top)+.40*smooth(60,20,np.abs(az))*t)[:,None]+side*(am*np.cos(ph+hs*t*6.0))[:,None]+nr*(am*.8*np.sin(ph+hs*t*6.0))[:,None]
    G,NN=grow(h,P,nr,up*(.35+.65*top)[:,None]+fl*(1.0-.35*top)[:,None],18,L/18,acc,sdf(h),.002+.030*top*rs.rand(len(P)))
    ok=(G[...,2].max(1)<h.top+.034)&(np.abs(G[...,0]).max(1)<h.hw+.036);G,NN,top=G[ok],NN[ok],top[ok]
    rad=.0066+.0024*top
    S,w,n=clump(G,NN,rad,h.B.spec.get('ns',52),rs,.0011*(52/h.B.spec.get('ns',52))**.6,.0007,lambda t:np.where(t<.2,.7+1.5*t,1-.72*np.clip((t-.35)/.65,0,1)**1.8));o=strandobj('TASH_hair',S,w,n,h.col,h.hm);return [o]
def ajra_hair(h,coll):
    rs=np.random.RandomState(7);h.hm=hairmat('AJRA_hair',*h.B.spec.get('hc3',((.016,.0085,.007),(.055,.020,.014),(.10,.028,.020))),.36)
    P,nr=roots(h,2600,rs,lambda e,a:e>ajra_hairline(a)+1);P,nr=poisson(P,nr,.0088)
    part=.016;xp=[];xn=[]   # extra rows right at the parting, so no scalp shows
    for e_ in np.arange(38,150,3.0):
        for s_ in(-1,1):
            d=N(np.array([0,-math.cos(math.radians(e_)),math.sin(math.radians(e_))]));o_=h.hc+d*.4;o_[0]=part+s_*.0022;r=h.bvh.ray_cast(Vector(o_),Vector(-d))
            if r[0] is not None: xp.append(np.array(r[0]));xn.append(np.array(r[1]))
    P=np.concatenate([P[np.abs(P[:,0]-part)>.004],xp]) if 0 else np.concatenate([P,xp]);nr=np.concatenate([nr,xn]);
    el,az=h.sph(P);side=np.where(P[:,0]>part,1.,-1.);a=np.abs(az)
    top=smooth(40,65,el);fr=smooth(75,30,a)
    zend=h.B.eye[2]-h.B.spec.get('hairlen',.36)+.10*fr*rs.rand(len(P))+.05*rs.rand(len(P))
    sh=(a<34)&(rs.rand(len(P))<.22)&(P[:,0]>part);zend=np.where(sh,h.B.eye[2]-.05-.09*rs.rand(len(P)),zend);L=(P[:,2]-zend)+.03+.04*top
    out=np.stack([side,np.zeros(len(P)),np.zeros(len(P))],1)
    back=np.stack([np.zeros(len(P)),np.ones(len(P)),np.zeros(len(P))],1)
    bh=smooth(h.hc[1]+.005,h.hc[1]+.040,P[:,1]);spr=1-bh*(1-np.clip(np.abs(P[:,0]-.004)/.055,0,1));out[:,0]=np.where(bh>.5,np.sign(P[:,0]-.004+1e-9),out[:,0])*spr
    fl=out*(.62*fr+.40)[:,None]+back*(.05+.55*(1-fr)+.10*fr)[:,None]+np.array([0,0,-.35])
    np_=(np.abs(P[:,0]-part)<.012)&(P[:,1]<h.hc[1]+.012);fl[np_]=out[np_]*1.15+back[np_]*.12
    fl=fl-nr*np.sum(fl*nr,1)[:,None];ph=az*math.pi/180*2.2+rs.rand(len(P))*1.1
    amp=.16+.12*rs.rand(len(P))
    def acc(p,d,t):
        f=np.zeros_like(p);below=smooth(h.B.eye[2]-.02,h.B.eye[2]-.12,p[:,2])[:,None]
        f+=np.array([0,0,-1])*(.42+.45*t);f+=fl*(.42*max(0,1-t*2.8))
        # face-framing: keep clear of the face, then curl softly inward at the ends
        inface=(np.abs(p[:,0])<np.interp(p[:,2]-h.B.eye[2],[-.1,-.03,0,.03,.07],[.078,.094,.095,.088,.058])*h.B.eye[0]/.0352)&(p[:,1]<h.hc[1]-.03)&(p[:,2]<h.B.eye[2]+.055);f+=out*(inface*.8)[:,None]
        f+=np.stack([np.sin(ph+t*13),np.cos(ph+t*13),0*ph],1)*(amp*smooth(.25,.6,np.array(t)))[:,None]
        curl=smooth(.72,1,np.full(len(p),t))[:,None];f+=-out*curl*.75+np.array([0,.0,.10])*curl
        f+=-out*below*.16
        return f
    G,NN=grow(h,P,nr,nr*np.where(np_,.12,.42)[:,None]+fl,26,L/26,acc,coll,.006+.020*(.4+.6*top)*rs.rand(len(P)))
    hw=h.hw;l0=hw+.018;x_=np.abs(G[...,0]);G[...,0]=np.sign(G[...,0])*np.where(x_>l0,l0+.016*np.tanh((x_-l0)/.016),x_)
    # strands stop where they would slide out over the shoulders
    for g in range(len(G)):
        bad=np.where((np.hypot(G[g,:,0],G[g,:,1]-h.hc[1])>hw+.050)&(G[g,:,2]<h.B.eye[2]-.12))[0]
        if len(bad):
            k=max(6,bad[0]);t=np.linspace(0,k,G.shape[1]);i=np.minimum(t.astype(int),k-1);f=(t-i)[:,None];G[g]=G[g][i]*(1-f)+G[g][i+1]*f;NN[g]=NN[g][i]
    ok=~((G[...,1]<h.hc[1]-.012)&(np.abs(G[...,0])<h.B.eye[0]*1.75)&(G[...,2]<h.B.eye[2]-h.R*3.4)).any(1);G=G[ok];NN=NN[ok];P=P[ok];print('GUIDES',len(ok),'dropped',int((~ok).sum()),'crown roots',int(((el>60)).sum()))
    # outward normals below the jaw point away from the head axis
    ax=G-h.hc;ax[...,2]=0;m=smooth(h.hc[2]+.02,h.hc[2]-.05,G[...,2])[...,None];NN=N(NN*(1-m)+N(ax)*m)
    S,w,n=clump(G,NN,.008+.004*rs.rand(len(P)),h.B.spec.get('ns',40),rs,.0011*(40/h.B.spec.get('ns',40))**.6,.0012,lambda t:np.where(t<.2,.45+2.75*t,1-.6*np.clip((t-.45)/.55,0,1)**1.7));o=strandobj('AJRA_hair',S,w,n,h.col,h.hm);h.G=G;return [o]
def brows(h,c):
    R=h.R*.86;E=h.B.eye;rs=np.random.RandomState(2);A=[];W=[];NN=[]
    n=c['brown'];pts=np.array(c['brow'])  # (x,z) in eye radii from the eye centre, inner->outer
    for sx in(1,-1):
        for i in range(n):
            u=rs.rand();f=u*(len(pts)-1);j=min(int(f),len(pts)-2);q=pts[j]*(1-f+j)+pts[j+1]*(f-j);tg=N(pts[j+1]-pts[j])
            th=c['browt']*(.30+1.0*np.sin(np.pi*min(1,u*.80+.14)))*(1-.6*smooth(.6,1,np.array(u)));v=rs.rand()*2-1
            q=q+np.array([-tg[1],tg[0]])*v*th;ang=(.95-.95*min(1,u*1.6))-v*.45;dr=np.array([tg[0]*math.cos(ang)-tg[1]*math.sin(ang),tg[0]*math.sin(ang)+tg[1]*math.cos(ang)])
            Ln=c['browl']*(.7+.5*rs.rand());p=[];nn=[]
            for k in range(4):
                a=q+dr*Ln*k/3+np.array([0,-.05])*(k/3)**2;pp,no=h.snap_front(sx*(E[0]+a[0]*R),E[2]+a[1]*R,.0006+.0012*math.sin(k/3*3.1));p.append(pp);nn.append(no)
            A.append(p);NN.append(nn);W.append([.0007,.00085,.0006,.0001])
    o=strandobj(h.name+'_brows',np.array(A),np.array(W)*c.get('browd',1),np.array(NN),h.col,h.hm);h.addkeys(o);return o
def lashes(h,c):
    B=h.B;E=B.eye;R=h.Re;A=[];W=[];NN=[];rs=np.random.RandomState(3)
    for sx in(1,-1):
        for key,ln,n in(('helper-l-eyelashes-2',c['lash'],c.get('lashn',60)),('helper-l-eyelashes-1',c['lash']*(.25 if h.B.spec['g']=='female' else 0),18)):
            lv=B.V[B.idx[key]];rt=lv[h.lashroot(lv)];rt=rt[np.argsort(rt[:,0])]
            # average into a clean curve
            xs=np.linspace(rt[0,0],rt[-1,0],12);cv=np.array([rt[np.abs(rt[:,0]-x).argsort()[:3]].mean(0) for x in xs]);up=1 if key.endswith('2') else -1
            for i in range(n):
                u=(i+.5*rs.rand())/n;u=(.45+.55*u) if h.B.spec['g']=='female' else u;f=min(u,.999)*11;j=min(int(f),10);p=cv[j]*(1-f+j)+cv[j+1]*(f-j)
                o=N(p-E);d=N(np.array([o[0]*.9+.35*u,-.75,up*.12]));l=R*ln*(.45+.75*u)*(.8+.4*rs.rand());ps=[]
                for k in range(5):
                    t=k/4;ps.append(p+d*l*t+np.array([0,0,up*l*.62*t*t]))
                ps=np.array(ps)*[sx,1,1];A.append(ps);NN.append(np.tile([0,-.3,up],(5,1)));W.append(np.array([.0009,.0008,.0006,.0004,.0001])*c.get('lashw',1))
    o=strandobj(h.name+'_lashes',np.array(A),np.array(W),np.array(NN,float),h.col,matP('lash',(.006,.004,.004),.6));h.lashkeys(o,np.array(A));return o
def eyeballs(h,iris):
    S=512;y,x=np.mgrid[0:S,0:S]/(S-1.)*2-1;r=np.hypot(x,y)*1.0;a=np.arctan2(y,x)   # planar map of front hemisphere
    rs=np.random.RandomState(1);k=np.interp(((a+np.pi)/(2*np.pi)*180)%180,np.arange(181),np.append(rs.rand(180),0));I=.62 if h.B.spec['g']=='female' else .60
    wh=np.array([.96,.94,.92])*np.ones((S,S,3));wh=wh*(1-.12*smooth(.7,1,r))[...,None];wh=wh*np.array([1,1-.0,1])
    ir=np.array(iris)*(.55+.9*smooth(.1,I,r)*(.55+.6*k))[...,None];ir=ir*(1+.35*smooth(.15,-.9,y)*smooth(I*1.1,I*.5,r))[...,None]
    ir*=(1-.85*smooth(I*.82,I,r))[...,None];m=smooth(I+.02,I-.02,r)[...,None];c=wh*(1-m)+ir*m;c*=(1-smooth(I*.52,I*.47,r))[...,None]*.985+.015
    hl=np.clip(smooth(.125,.10,np.hypot(x+.24,y-.27))+.55*smooth(.07,.05,np.hypot(x-.20,y+.26)),0,1)[...,None];c=c*(1-hl)+hl
    im=img(h.name+'_eye',np.clip(c,0,1));m=matP(h.name+'_eye',(1,1,1),.25,Specular_IOR_Level=.3,Coat_Weight=.12,Coat_Roughness=.03);nt=m.node_tree;t=nt.nodes.new('ShaderNodeTexImage');t.image=im;nt.links.new(t.outputs[0],bsdf(m).inputs['Base Color'])
    os=[]
    for sx,sd in((1,'L'),(-1,'R')):
        V=[];F=[];UV=[];nr,ns=20,40;R=h.Re*.985
        for i in range(nr+1):
            th=math.pi*i/nr
            for j in range(ns):
                ph=2*math.pi*j/ns;V.append([R*math.sin(th)*math.cos(ph),-R*math.cos(th)-(.012*R*math.exp(-(th/.42)**4)),R*math.sin(th)*math.sin(ph)])
        for i in range(nr):
            for j in range(ns): F.append([i*ns+j,i*ns+(j+1)%ns,(i+1)*ns+(j+1)%ns,(i+1)*ns+j])
        V=np.array(V);uv=[]
        for f in F:
            for q in f: uv.append([.5+.5*V[q][0]/R*.98,.5+.5*V[q][2]/R*.98] if V[q][1]<0 else [.99,.5])
        o=mesh(f'{h.name}_eye.{sd}',V+h.B.eye*[sx,1,1],[f[::-1] for f in F],h.col,m,uv=uv);os.append(o)
    return os
def tube(P,r,n=10,cap=True):
    P=np.asarray(P,float);T=N(np.gradient(P,axis=0));up=np.array([0,0,1.]) if abs(T[0][2])<.9 else np.array([1.,0,0]);V=[];r=np.broadcast_to(r,(len(P),))
    for p,t,q in zip(P,T,r):
        s=N(np.cross(t,up));u=np.cross(s,t)
        for j in range(n): a=2*math.pi*j/n;V.append(p+s*q*math.cos(a)+u*q*math.sin(a))
    F=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(len(P)-1) for j in range(n)]
    if cap: F+= [list(range(n))[::-1],[(len(P)-1)*n+j for j in range(n)]]
    return np.array(V),F
def join(parts):
    V=[];F=[];o=0
    for v,f in parts: V.append(v);F+=[[i+o for i in q] for q in f];o+=len(v)
    return np.concatenate(V),F
def glasses(h):
    B=h.B;E=B.eye;R=h.R;r=R*1.17;cx=E[0]*1.05
    # push the frame just in front of brows and nose bridge
    yb=min(h.snap_front(x,z)[0][1] for x in(cx,cx+r*.55,cx-r*.5) for z in(E[2]+r*.75,E[2],E[2]-r*.7))-.0045
    wrap=lambda x:.10*max(0,abs(x)-cx*.4)**1*0+1.2*x*x
    parts=[];lens=[];z0=E[2]-R*.10
    for sx in(1,-1):
        ring=[];n=48
        for i in range(n):
            a=2*math.pi*i/n;x=sx*cx+r*math.cos(a);z=z0+r*.965*math.sin(a);ring.append([x,yb+wrap(x)-.0+.06*(z-z0),z])
        ring=np.array(ring);V=[];m=10;c=ring.mean(0)
        for i in range(n):
            o=N(ring[i]-c);
            for j in range(m):
                b=2*math.pi*j/m;V.append(ring[i]+o*.0023*math.cos(b)+np.array([0,1,0])*.0029*math.sin(b))
        F=[[i*m+j,i*m+(j+1)%m,((i+1)%n)*m+(j+1)%m,((i+1)%n)*m+j] for i in range(n) for j in range(m)];parts.append((np.array(V),F))
        lv=[c+(p-c)*s_ +np.array([0,-.0012*(1-s_*s_),0]) for s_ in(1,.66,.33) for p in ring]+[c+np.array([0,-.0012,0])]
        lf=[[k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i] for k in(0,1) for i in range(n)]+[[2*n+i,2*n+(i+1)%n,3*n] for i in range(n)];lens.append((np.array(lv),lf))
        hx=sx*(cx+r*.97);y0=yb+wrap(hx);ear=B.V[s_ear(h)]*[sx,1,1]
        def side(y,z):   # the arm runs straight from hinge to ear and lies against the temple
            t=np.clip((y-y0)/(ear[1]-y0),0,1);xl=abs(hx)*(1-t)+abs(ear[0])*t;q=h.bvh.ray_cast(Vector((.4,y,z)),Vector((-1,0,0)))[0];return sx*max(xl if t<.25 else 0,(q.x if q else 0)+.0032)
        pts=[[hx,y0,z0+r*.28]]+[[side(y0+(ear[1]-y0)*t,z0+r*.28+(ear[2]-z0-r*.28)*t*t),y0+(ear[1]-y0)*t,z0+r*.28+(ear[2]-z0-r*.28)*t*t] for t in(.2,.4,.6,.8)]+[[ear[0]+sx*.001,ear[1],ear[2]+.001],[ear[0]-sx*.001,ear[1]+.012,ear[2]-.012],[ear[0]-sx*.003,ear[1]+.018,ear[2]-.03]]
        parts.append(tube(resamp(pts,24),np.linspace(.0024,.0019,24)))
    g=[[ -(cx-r)*k, yb+wrap(0)-.0022*(1-k*k), z0+r*.22+.004*(1-k*k)] for k in np.linspace(-1,1,9)];parts.append(tube(g,.0021))
    V,F=join(parts);o=mesh('TASH_glasses',V,F,h.col,matP('glasses',(.013,.008,.006),.22,Coat_Weight=.4))
    V,F=join(lens);gm=matP('lens',(.55,.62,.8),.03,Alpha=.03,Specular_IOR_Level=.5);gm.surface_render_method='BLENDED';l=mesh('TASH_lenses',V,F,h.col,gm);l.visible_shadow=False
    return [o,l]
def s_ear(h):
    V=h.B.V;ids=h.bids;e=V[ids];m=(e[:,2]>h.B.eye[2]-.01)&(e[:,2]<h.B.eye[2]+.03)&(e[:,0]>0)&(e[:,1]>h.hc[1]-.045);q=np.where(m)[0]
    # top of the ear root: widest point near the eye line
    k=q[e[q][:,0].argmax()];zt=e[k];c=[i for i in q if abs(e[i][1]-zt[1])<.02 and abs(e[i][0]-(zt[0]-.012))<.005];return ids[c[np.argmax(e[c][:,2])]] if c else ids[k]
def resamp(p,n):
    p=np.array(p,float)
    for _ in range(3):  # chaikin
        q=[p[0]]
        for a,b in zip(p[:-1],p[1:]): q+=[a*.75+b*.25,a*.25+b*.75]
        p=np.array(q+[p[-1]])
    d=np.append(0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1)));t=np.linspace(0,d[-1],n);return np.stack([np.interp(t,d,p[:,i]) for i in range(3)],1)
def skinmat(h,im,rough=.62):
    m=matP(h.name+'_skin',(1,1,1),rough,Specular_IOR_Level=.22,Subsurface_Weight=.20,Subsurface_Scale=.012);bsdf(m).inputs['Subsurface Radius'].default_value=(1,.45,.3)
    t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;m.node_tree.links.new(t.outputs[0],bsdf(m).inputs['Base Color']);return m
CA=dict(lipr=(.30,.5),skin=hexc('d29c7c'),warm=hexc('c96a58'),dark=hexc('8f5a45'),lip=hexc('a8434a'),lipw=.8,line=hexc('1c100e'),bindi=0,scalp=hexc('2a1814'),blush=.6,lid=.8,lowline=.4,
  brow=[(-.86,.93),(-.3,1.05),(.4,1.13),(1.0,1.02),(1.42,.78)],brown=420,browt=.125,browl=.28,lash=.27,lashn=46,lashw=1.0)
CT=dict(skin=hexc('ad7d5e'),warm=hexc('a8644f'),dark=hexc('734c3a'),lip=hexc('a05a50'),lipw=.6,line=hexc('20130f'),stubble=hexc('4a3329'),scalp=hexc('1d1512'),blush=.3,lid=.6,lowline=.25,
  brow=[(-.86,1.02),(-.3,1.16),(.45,1.24),(1.05,1.12),(1.45,.86)],brown=460,browt=.17,browl=.32,browd=.9,lash=.10,lashn=30,lashw=.8)
KEYS=dict(blink={'eye-left-closure':1,'eye-right-closure':1},smile={'mouth-corner-puller':.55,'eye-left-slit':.05,'eye-right-slit':.05},grin={'mouth-corner-puller':.40,'mouth-part-later':.55,'mouth-elevation':.75,'eye-left-slit':.14,'eye-right-slit':.14},open={'mouth-open':.8},browup={'eyebrows-left-up':.8,'eyebrows-right-up':.8},look_down={'eye-left-closure':.42,'eye-right-closure':.42})
def head(B,col,S=2048,hair=True,bodycoll=None):
    aj=B.spec['g']=='female';h=Head(B,col,KEYS);h.hairline=ajra_hairline if aj else tash_hairline;h.features();c=dict(CA if aj else CT);c.update(B.spec.get('col',{}));h.c=c
    ids,f,ft=B.faces('body');h.skin=skinmat(h,h.paint(S,c));uv=[B.T[i] for t in ft for i in t]
    o=mesh(h.name+'_body',B.V[ids],f,col,h.skin,uv=uv);o.shape_key_add(name='Basis')
    for k,V in h.K.items(): o.shape_key_add(name=k).data.foreach_set('co',V[ids].ravel())
    m=o.modifiers.new('sub','SUBSURF');m.levels=0;m.render_levels=1;h.body=o;h.parts=[o]
    h.eyes=eyeballs(h,(.27,.125,.055) if aj else (.30,.15,.075))
    tm=matP('teeth',(.80,.76,.68),.25);gm=matP('gum',(.45,.12,.11),.4)
    for g,m_ in(('helper-upper-teeth',tm),('helper-lower-teeth',tm),('helper-tongue',gm)):
        i2,f2,_=B.faces(g);q=mesh(h.name+'_'+g[7:],B.V[i2],f2,col,m_);h.parts.append(q)
        q.shape_key_add(name='Basis')
        for k in('open','grin'): q.shape_key_add(name=k).data.foreach_set('co',h.K[k][i2].ravel())
        q.modifiers.new('sub','SUBSURF').render_levels=1
    if hair: h.hairs=ajra_hair(h,bodycoll or sdf(h)) if aj else tash_hair(h)
    else: h.hairs=[];h.hm=hairmat(h.name+'_hair',(.012,.008,.007),(.03,.02,.016),(.03,.02,.016))
    h.parts+=[brows(h,c),lashes(h,c)]
    h.extra=glasses(h) if B.spec.get('glasses',not aj) else []
    if B.name0=='AJRA':  # nose stud
        n=h.nose;p,nn=h.snap_front(-h.R*.62,n[2]+h.R*.10,.0008);import bmesh;bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.0019);bmesh.ops.translate(bm,verts=bm.verts,vec=p);me=bpy.data.meshes.new('stud');bm.to_mesh(me);me.shade_smooth();me.materials.append(gold());o=link(bpy.data.objects.new('AJRA_nosestud',me),col);h.addkeys(o);h.parts.append(o)
    return h
def gold(): return matP('gold',(.83,.55,.20),.28,Metallic=1.)
