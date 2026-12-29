from cloth import *
def hem(T,V,r):
    # trouser legs end as straight tubes instead of following the feet
    V=V.copy()
    for d,sx in(('L',1),('R',-1)):
        a=T.H['foot.'+d];k=T.H['shin.'+d];z1=a[2]+.05;m=(T.V[:,2]<z1)&(T.V[:,0]*sx>0);ax=N(a-k);q=V[m]-a-[0,.012,0];an=np.arctan2(q[:,1],q[:,0]);R_=r*np.ones(len(q));inner=np.hypot(q[:,0],q[:,1])
        low=T.V[m][:,2]<.022;R_=np.where(low&(inner<r),inner,R_)
        V[m]=np.stack([a[0]+R_*np.cos(an)*.92,a[1]+.012+R_*np.sin(an)*1.05,np.where(low,.004,V[m][:,2])],1)
    return V
def finish(T,name,V,F,mat,W,t=.0022,uvk=1.,sub=0):
    o=mesh(name,V,F,T.R.o.users_collection[0],mat,uv=T.uv(V,F,uvk));T.R.skin(o,W);thick(o,t,sub);return o
def over(o,under,off,mask):
    g=o.vertex_groups.new(name='over');g.add(np.where(mask)[0].tolist(),1,'REPLACE')
    m=o.modifiers.new('Over','SHRINKWRAP');m.target=under;m.wrap_method='NEAREST_SURFACEPOINT';m.wrap_mode='OUTSIDE';m.offset=off;m.vertex_group='over'
    q=o.modifiers.new('Relax','SMOOTH');q.factor=.5;q.iterations=1;q.vertex_group='over'
    n=o.modifiers.find('thick')
    if n>=0: o.modifiers.move(n,len(o.modifiers)-1)
def ajra(T):
    H=T.H;V0=T.V;hip=H['thigh.L'][2];knee=H['shin.L'][2];out={}
    we=weave()
    # wide black trousers
    off=.006+.034*smooth(hip-.02,knee-.05,V0[:,2])*T.leg+.012*smooth(knee,.05,V0[:,2])*T.leg
    P=T.N*[1,1,.0]+0;P=N(P+1e-6);V=V0+P*off[:,None];V=hem(T,V,.074)
    V,F=remesh([(V,T.F)],.010,10);V,F=cut(V,F,(V[:,2]<hip+.10)&(V[:,2]>.024)&(T.isarm(V)<.4));V=smooth_border(V,F)
    m=matP('AJRA_trousers',hexc('17171c')*.35,.85,Sheen_Weight=.25);tex(m,we,bump=.25,scale=(60,60,60))
    out['trousers']=finish(T,'AJRA_trousers',V,F,m,T.wts(V,F,n=14))
    # kurta
    lt=H['shin.L'][2]+.03
    waist=H['spine1'][2]
    V1,F1=T.offset(.010+.010*smooth(.3,.9,T.arm)+.006*(1-T.arm))
    TV,TF=V,F;L=T.loft(waist+.02,lt,.020,.03,P=np.concatenate([T.V[T.arm<.3],V]))
    V,F=remesh([(V1,F1),L],.0085,8)
    t,_,_=T.armt(V);ar=T.isarm(V);nb=H['neck'];nk=np.hypot(V[:,0]*1.0,(V[:,1]-nb[1])*1.0)
    zn=nb[2]-.005;front=V[:,1]<nb[1]
    neck=(V[:,2]>zn+.012)&(nk<.16)&(ar<.3);neck|=(nk<.078)&(V[:,2]>zn-.035)&(ar<.3);vs=front&(np.abs(V[:,0])<.030*smooth(zn-.115,zn-.02,V[:,2])-.002)&(V[:,2]>zn-.12)
    keep=~(neck|vs)&(V[:,2]>lt+.004)&~((ar>.5)&(t>1.62))&(V[:,2]<nb[2]+.06)
    # side slits
    yc=V[:,1]-H['hips'][1];sl=(np.abs(yc-.0)<.006)&(np.abs(V[:,0])>.10)&(V[:,2]<hip-.07)&(ar<.3);keep&=~sl
    V,F=cut(V,F,keep);V=smooth_border(V,F,45)
    V=T.drape(V,F,24,pin=smooth(nb[2]-.10,nb[2]-.03,V[:,2])*.98,coll=.006,extra=[(TV,TF)],shrink=-.03);V=lapl(V,fe(F),2,.4);V=seams(T,V,F,.0040)
    E=np.sort(np.array([(f[i],f[(i+1)%len(f)]) for f in F for i in range(len(f))]),1);u,c=np.unique(E,axis=0,return_counts=True);b=u[c==1];on=np.isin(np.arange(len(V)),b)&(V[:,2]>nb[2]-.16)&(T.isarm(V)<.5)
    for _ in range(60): V=lapl(V,b,1,.5,on*1.);V=lapl(V,b,1,-.5,on*1.) if _%8 else V
    V=lapl(V,fe(F),2,.4,((~on)&(V[:,2]>nb[2]-.16)&(np.abs(V[:,0])<.06)&(V[:,1]<nb[1]))*1.)
    loose=smooth(hip+.05,hip-.12,V[:,2])*(T.isarm(V)<.3)
    m=matP('AJRA_kurta',(1,1,1),.78,Sheen_Weight=.15);tex(m,zigzag(),scale=(1/.062,1/.09,1));tex(m,we,bump=.2,scale=(70,70,70))
    out['kurta']=finish(T,'AJRA_kurta',V,F,m,T.wts(V,F,loose))
    out['kurta_g']=(V,F);T.sim=[dict(o=out['kurta'],V=V,F=F,W=T.wts(V,F,loose),under=out['trousers'],att=[],step=4,off=.006)];over(out['kurta'],out['trousers'],.0025,V[:,2]<hip+.10)
    lanyard(T,V,F,T.R.o.users_collection[0],'AJRA','AJRA',half=.050,z1=-.215)
    # dark piping on the neckline and cuffs
    E=np.sort(np.array([(f[i],f[(i+1)%len(f)]) for f in F for i in range(len(f))]),1);u,c=np.unique(E,axis=0,return_counts=True);b=u[c==1];pm=matP('AJRA_piping',hexc('12162c')*.3,.6)
    nbr={}
    for a,d in b: nbr.setdefault(a,[]).append(d);nbr.setdefault(d,[]).append(a)
    seen=set();parts=[]
    for st in list(nbr):
        if st in seen: continue
        loop=[st];seen.add(st);cur=st
        while True:
            nx=[q for q in nbr[cur] if q not in seen]
            if not nx: break
            cur=nx[0];seen.add(cur);loop.append(cur)
        if len(loop)>12: LP=V[loop+[loop[0]]];parts.append(tube(LP,.0019,6))
    PV,PF=join(parts);o=mesh('AJRA_piping',PV,PF,T.R.o.users_collection[0],pm);d,i=cKDTree(V).query(PV);T.R.skin(o,T.wts(V,F,loose)[i]);out['piping']=o;T.sim[0]['att'].append((o,i[:,None] if np.ndim(i)==1 else i))
    for o,d in shoes(T,matP('AJRA_shoe',hexc('6b4a35')*.6,.55),matP('AJRA_sole',hexc('caa27a')*.6,.7),open_=True): T.R.skin(o,T.R.weights(co(o)))
    # jhumka earrings
    for d,sx in(('L',1),('R',-1)):
        V=T.B.V;ear=np.linalg.norm(tgt('ears/l-ear-lobe-incr'),axis=1);p=V[ear>ear.max()*.5].mean(0)*[sx,1,1]+np.array([sx*.003,0,-.008]);pr=[(.0,.0012),(-.006,.0012),(-.007,.0035),(-.009,.0035),(-.010,.002),(-.012,.0045),(-.016,.0085),(-.021,.0105),(-.0225,.0108),(-.0225,.001)]
        VV=[];n=18
        for z,r in pr: VV+=[p+np.array([r*math.cos(2*math.pi*j/n),r*math.sin(2*math.pi*j/n),z]) for j in range(n)]
        FF=[[i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n] for i in range(len(pr)-1) for j in range(n)];parts=[(np.array(VV),FF)]
        for j in range(9): a=2*math.pi*j/9;c=p+np.array([.0095*math.cos(a),.0095*math.sin(a),-.0245]);parts.append(tube([c+[0,0,.0018],c+[0,0,.0009],c-[0,0,.0009],c-[0,0,.0018]],[.0004,.0018,.0018,.0004],6))
        PV,PF=join(parts);o=mesh('AJRA_jhumka.'+d,PV,PF,T.R.o.users_collection[0],gold());T.R.skin(o,bone='head')
    return out
def fitneck(T,CV,gap):
    # let the band sit on the real shape of the neck
    bv=BVHTree.FromPolygons(T.V.tolist(),T.F);nk=T.H['neck'];hd=T.H['head'];V=CV.copy();nz=6;n=len(V)//nz
    for i,p in enumerate(V):
        k=np.clip((p[2]-nk[2])/(hd[2]-nk[2]),-.5,1.2);c=nk+(hd-nk)*k;c[2]=p[2];d=p-c;d[2]=0;d=N(d);h=bv.ray_cast(Vector(c),Vector(d))
        if h[0] is not None: r=min(max(h[3]+gap,.03),np.hypot(*(p-c)[:2])+.004);V[i]=c+d*r
    G=V.reshape(nz,n,3)
    for _ in range(8): G[:,1:-1,:2]=(G[:,:-2,:2]+2*G[:,1:-1,:2]+G[:,2:,:2])/4;G[1:-1,:,:2]=(G[:-2,:,:2]+2*G[1:-1,:,:2]+G[2:,:,:2])/4
    return G.reshape(-1,3)
def collar_band(T,z0,z1,r_out,open_,mat,name,flare=0,tilt=.02,y=0,n=64,bone='neck'):
    """standing collar around the neck; open_ = half angle of the front gap"""
    nk=T.H['neck'];hd=T.H['head'];V=[];nz=6
    for i in range(nz):
        t=i/(nz-1);z=z0+(z1-z0)*t;c=nk+(hd-nk)*np.clip((z-nk[2])/(hd[2]-nk[2]),-.5,1.2)
        for j in range(n):
            a=open_+(2*math.pi-2*open_)*j/(n-1);x=math.sin(a);yy=-math.cos(a);r=r_out+flare*t;V.append([c[0]+x*r*.97,c[1]+y+yy*r*1.03,z-tilt*max(0,-yy)*(1-.0*t)])
    F=[[i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j] for i in range(nz-1) for j in range(n-1)]
    return np.array(V),F
def tash(T,evening=False):
    H=T.H;V0=T.V;hip=H['thigh.L'][2];knee=H['shin.L'][2];we=weave();col=T.R.o.users_collection[0];nb=H['neck']
    off=.011+.013*smooth(hip-.05,knee,V0[:,2])*T.leg;P=N(T.N*[1,1,.0]+1e-6);V=V0+P*off[:,None];V=hem(T,V,.066)
    V,F=remesh([(V,T.F)],.0095,8);V,F=cut(V,F,(V[:,2]<hip+.115)&(V[:,2]>.045)&(T.isarm(V)<.4));V=smooth_border(V,F)
    V=T.drape(V,F,18,pin=smooth(hip+.05,hip+.09,V[:,2]),coll=.005,stiff=15,shrink=-.03);V=lapl(V,fe(F),2,.4)
    m=matP('TASH_trousers',hexc('2b2f3a')*.30,.85,Sheen_Weight=.2);tex(m,we,bump=.3,scale=(50,50,50))
    tro=finish(T,'TASH_trousers',V,F,m,T.wts(V,F,n=10))
    for o,d in shoes(T,matP('TASH_shoe',hexc('33231b')*.35,.35),matP('TASH_sole',(.02,.017,.015),.6)): T.R.skin(o,T.R.weights(co(o)))
    # shirt
    V1,F1=T.offset(.009+.002*smooth(.3,.9,T.arm)+.007*(1-T.arm)*smooth(hip,hip+.2,V0[:,2]))
    L=T.loft(H['spine2'][2],hip+.02,.008,.0);V,F=remesh([(V1,F1),L],.0085,7)
    t,_,_=T.armt(V);ar=T.isarm(V);nk=np.hypot(V[:,0],V[:,1]-nb[1]);zn=nb[2]+.016-.030*smooth(0,-.07,V[:,1]-nb[1])
    keep=(V[:,2]>hip+.098)&~((ar<.3)&(V[:,2]>zn)&(nk<.20))&~((ar>.5)&(t>1.93));V,F=cut(V,F,keep);V=smooth_border(V,F,16)
    V=T.drape(V,F,26,pin=np.maximum(smooth(nb[2]-.05,nb[2]-.0,V[:,2]),smooth(hip+.130,hip+.105,V[:,2])*(T.isarm(V)<.3)),coll=.005,stiff=9,shrink=-.05);V=lapl(V,fe(F),2,.4)
    m=matP('TASH_shirt',hexc('eceae4')*.80,.8,Sheen_Weight=.1,Subsurface_Weight=.05);tex(m,we,bump=.22,scale=(80,80,80));V=seams(T,V,F,.0050,.0045,hip);S=(V,F);WS=T.wts(V,F)
    sh=[finish(T,'TASH_shirt',V,F,m,WS)];bv=BVHTree.FromPolygons(V.tolist(),F);kd=cKDTree(V)
    def fr(x,z,o):
        h=bv.ray_cast(Vector((x,-1,z)),Vector((0,1,0)));return np.array(h[0])+np.array([0,-o,0]),np.array(h[1])
    def follow(o,n=6): 
        d,i=kd.query(co(o),n);T.R.skin(o,WS[i].mean(1))
    sh+=lanyard(T,V,F,col,'TASH','TASHFEEN',lift=.016)
    PL=[]
    for i in range(34):
        z=nb[2]-.04+(hip+.115-nb[2]+.04)*i/33
        for x in(-.016,-.012,0,.012,.016): PL.append(fr(x,z,.0012 if abs(x)>.015 else .0034)[0])
    PF=[[i*5+j,(i+1)*5+j,(i+1)*5+j+1,i*5+j+1] for i in range(33) for j in range(4)];o=mesh('TASH_placket',PL,PF,col,m,uv=[(PL[i][0],PL[i][2]) for f in PF for i in f]);follow(o);sh.append(o)
    bt=[disc(fr(.0,nb[2]-.075-k*.068,.0036)[0],np.array([0,-1.,.15]),.0052,.0018) for k in range(5)];PV,PF=join(bt);o=mesh('TASH_buttons',PV,PF,col,matP('button',(.72,.70,.66),.35));follow(o);sh.append(o)
    # chest pocket
    pk=[];xs=np.linspace(.055,.112,7);zs=np.linspace(-.150,-.215,8)
    for zz in zs:
        for x in xs: pk.append(fr(x,nb[2]+zz-.008*(1-abs(x-.0835)/.0285)*(zz<-.21),.0022)[0])
    PF=[[i*7+j,(i+1)*7+j,(i+1)*7+j+1,i*7+j+1] for i in range(7) for j in range(6)];o=mesh('TASH_pocket',pk,PF,col,m,uv=[(pk[i][0],pk[i][2]) for f in PF for i in f]);follow(o);thick(o,.0015);sh.append(o)
    # neck circumference
    nv=T.V[(np.abs(T.V[:,2]-(nb[2]+.03))<.012)&(T.arm<.2)];rn=max(np.ptp(nv[:,0]),np.ptp(nv[:,1]))/2+.006
    CV,CF=collar_band(T,nb[2]-.022,nb[2]+.030,rn-.017,.03,m,'c',tilt=.022,flare=-.002);CV=fitneck(T,CV,.0045)
    n=64;n2=8;LV=[]   # folded leaf
    top=CV[5*n:6*n]
    for i in range(n2):
        t=i/(n2-1)
        for j in range(n):
            a=.03+(2*math.pi-.06)*j/(n-1);x=math.sin(a);y=-math.cos(a);fr_=smooth(.35,1,np.array(-y));dn=.043+.027*fr_;r=.003+.010*t;side=np.sign(x)*fr_*.026*t
            LV.append(top[j]+np.array([x*r+side,y*r*1.05,.003*math.sin(t*3.14)-dn*t]))
    LF=[[i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j] for i in range(n2-1) for j in range(n-1)]
    PV,PF=join([(CV,CF),(np.array(LV),LF)]);o=mesh('TASH_collar',PV,PF,col,m,uv=[(PV[i][0]+PV[i][1],PV[i][2]) for f in PF for i in f]);W=np.zeros((len(PV),len(T.R.names)));W[:,T.k['neck']]=.45;W[:,T.k['chest']]=.55;T.R.skin(o,W);thick(o,.0022);sh.append(o)
    # tie: knot + blade following the shirt
    zt=nb[2]-.018;zb=hip+.115;rows=26;TV=[];sec=9
    for i in range(rows):
        t=i/(rows-1);z=zt+(zb-zt)*t;w=.013+.026*smooth(0,.93,np.array(t));w=w if t<.93 else w*(1-(t-.93)/.07*.98)
        p,_=fr(.0,min(z,nb[2]-.045),.0);pp=[fr(x_,min(z,nb[2]-.045),0)[0][1] for x_ in(-.02,0,.02)];y=min(pp)-.0085
        for j in range(sec): u=j/(sec-1)*2-1;TV.append([u*w,y-.004*(1-u*u),z])
    TF=[[i*sec+j,(i+1)*sec+j,(i+1)*sec+j+1,i*sec+j+1] for i in range(rows-1) for j in range(sec-1)]
    TV=np.array(TV);ys=TV[:,1].reshape(rows,sec)
    for _ in range(6): ys[1:-1]=(ys[:-2]+2*ys[1:-1]+ys[2:])/4
    TV[:,1]=np.minimum(ys.ravel(),TV[:,1])
    ky=min(TV[0,1]-.004,CV[:,1].min()-.004,np.array(LV)[:,1].min()+.004);k_=smooth(9,0,np.repeat(np.arange(rows),sec));TV[:,1]=np.minimum(TV[:,1],TV[:,1]*(1-k_)+(ky-.002+.004*np.tile((np.linspace(-1,1,sec))**2,rows))*k_);KV=[];kn=20;pr=[(.012,.0125,.008),(.006,.0165,.0105),(-.006,.0150,.0105),(-.020,.0115,.0085),(-.027,.0095,.006)]
    for dz,a,b in pr: KV+=[[a*math.cos(2*math.pi*j/kn),ky+b*math.sin(2*math.pi*j/kn),zt+dz+.008] for j in range(kn)]
    KF=[[i*kn+j,(i+1)*kn+j,(i+1)*kn+(j+1)%kn,i*kn+(j+1)%kn] for i in range(4) for j in range(kn)]+[list(range(kn)),[4*kn+j for j in range(kn)][::-1]]
    PV,PF=join([(TV,TF),(np.array(KV),KF)]);tm=matP('TASH_tie',hexc('5a1522')*.45,.55,Sheen_Weight=.3);S_=256;yy,xx=np.mgrid[0:S_,0:S_]/S_;d=((xx+yy)*4)%1;ti=np.where((d<.16)[...,None],hexc('c9a86a'),np.where(((d>.22)&(d<.27))[...,None],hexc('e8dcc4'),hexc('5c1524')));tex(tm,img('tie',ti*1.),scale=(8,8,8));tex(tm,we,bump=.3,scale=(90,90,90))
    o=mesh('TASH_tie',PV,PF,col,tm,uv=[(PV[i][0]*1.4,PV[i][2]) for f in PF for i in f]);follow(o,12);thick(o,.003,1);sh.append(o)
    # buttons, belt
    parts=[]
    for d in 'LR':
        pass
    if parts: pass
    BV,BF=T.loft(hip+.118,hip+.086,.019,0,nz=3);BF=BF[:-2];o=mesh('TASH_belt',BV,BF,col,matP('TASH_beltm',(.02,.013,.01),.4));T.R.skin(o,T.wts(BV,BF,n=20));thick(o,.003);bz=hip+.102;by=BV[:,1].min()
    b=tube([[-.021,by-.002,bz-.016],[.021,by-.002,bz-.016],[.021,by-.002,bz+.016],[-.021,by-.002,bz+.016],[-.021,by-.002,bz-.016]],.0022,6);o=mesh('TASH_buckle',*b,col,gold());T.R.skin(o,bone='hips')
    # evening coat
    lt=knee+.02;V1,F1=T.offset(.024+.012*smooth(.3,.9,T.arm)+.006*(1-T.arm));L=T.loft(H['spine2'][2]+.02,lt,.030,.050);V,F=remesh([(V1,F1),L],.0105,9)
    t,_,_=T.armt(V);ar=T.isarm(V);nk=np.hypot(V[:,0],V[:,1]-nb[1]);zn=nb[2]+.012-.03*smooth(0,-.07,V[:,1]-nb[1])
    keep=(V[:,2]>lt+.005)&~((ar<.3)&(V[:,2]>zn)&(nk<.2))&~((ar>.5)&(t>1.97))
    V,F=cut(V,F,keep);V=smooth_border(V,F,16)
    V=T.drape(V,F,24,pin=smooth(nb[2]-.06,nb[2]-.0,V[:,2]),coll=.012,stiff=22,shrink=-.035);V=lapl(V,fe(F),2,.4);loose=smooth(hip+.05,hip-.12,V[:,2])*(T.isarm(V)<.3);WC=T.wts(V,F,loose)
    cm=matP('TASH_coat',hexc('24222a')*.28,.62,Sheen_Weight=.25);tex(cm,we,bump=.15,scale=(40,40,40));ev=[finish(T,'TASH_coat',V,F,cm,WC,.004)];over(ev[0],tro,.004,V[:,2]<hip+.05);T.sim=[dict(o=ev[0],V=V,F=F,W=WC,under=tro,att=[],step=4,off=.012,soft=True)];bv=BVHTree.FromPolygons(V.tolist(),F);kd2=cKDTree(V)
    CV,CF=collar_band(T,nb[2]-.022,nb[2]+.078,rn+.004,.10,cm,'c',tilt=.03,flare=.006);_n=64;_b=np.array(CV);_t=np.linspace(0,1,6).repeat(_n);_c=_b[:_n].mean(0);_o=_b-_c;_o[:,2]=0;_sd=np.abs(_b[:,0])/np.abs(_b[:,0]).max();CV=_b+N(_o)*(.020*(1-_t)**2*_sd)[:,None]-np.array([0,0,1])*(.016*(1-_t)**2*_sd)[:,None];o=mesh('TASH_coatcollar',CV,CF,col,cm,uv=[(CV[i][0]+CV[i][1],CV[i][2]) for f in CF for i in f]);W=np.zeros((len(CV),len(T.R.names)));W[:,T.k['neck']]=.35;W[:,T.k['chest']]=.65;T.R.skin(o,W);thick(o,.007,1);ev.append(o)
    # placket and snaps
    PL=[];nr=40
    for i in range(nr):
        z=nb[2]-.03+(lt+.012-nb[2]+.03)*i/(nr-1)
        for x in(-.018,-.005,.012,.030):
            h=bv.ray_cast(Vector((x,-1,z)),Vector((0,1,0)));h=h if h[0] is not None else bv.ray_cast(Vector((x+.02,-1,z)),Vector((0,1,0)));PL.append(np.array([x,h[0][1]-.0035,z]))
    PL=np.array(PL);y_=PL[:,1].reshape(nr,4)
    for _ in range(4): y_[1:-1]=np.minimum(y_[1:-1],(y_[:-2]+2*y_[1:-1]+y_[2:])/4)
    PL[:,1]=y_.ravel();PF=[[i*4+j,(i+1)*4+j,(i+1)*4+j+1,i*4+j+1] for i in range(nr-1) for j in range(3)];o=mesh('TASH_coatplacket',PL,PF,col,cm,uv=[(PL[i][0],PL[i][2]) for f in PF for i in f]);d,i=kd2.query(PL,6);T.sim[0]['att'].append((o,i));T.R.skin(o,WC[i].mean(1));thick(o,.004);ev.append(o)
    parts=[disc(np.array([.004,y_[k,1]-.0005,PL[k*4,2]]),np.array([0,-1.,0]),.0068,.0025) for k in(1,4,10,17,24,31,38)];PV,PF=join(parts);o=mesh('TASH_snaps',PV,PF,col,matP('steel',(.55,.55,.57),.3,Metallic=1.));d,i=kd2.query(PV,6);T.sim[0]['att'].append((o,i));T.R.skin(o,WC[i].mean(1));ev.append(o)
    # watch
    a=H['hand.L'];b=H['forearm.L'];ax=N(b-a);c=a+ax*.028;u=N(np.cross(ax,[0,1,0]));v=np.cross(ax,u);q=T.V[(np.linalg.norm(T.V-c,axis=1)<.05)];r=q-c;m_=np.abs(r@ax)<.007;ru=np.abs(r[m_]@u).max()+.002;rv=np.abs(r[m_]@v).max()+.002;c=c+u*((r[m_]@u).max()+(r[m_]@u).min())/2+v*((r[m_]@v).max()+(r[m_]@v).min())/2;n=28;WV=[]
    for dz,s_ in((-.009,.98),(-.009,1.04),(.009,1.04),(.009,.98)): WV+=[c+ax*dz+u*ru*s_*math.cos(2*math.pi*j/n)+v*rv*s_*math.sin(2*math.pi*j/n) for j in range(n)]
    WF=[[i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n] for i in range(3) for j in range(n)];back=-u if (u@np.array([0,0,1]))<0 else u;o=mesh('TASH_strap',np.array(WV),WF,col,matP('strap',(.012,.012,.013),.6));T.R.skin(o,bone='forearmtw.L');o=mesh('TASH_watch',*disc(c+back*ru*.98,back,.018,.007),col,matP('watchm',(.03,.03,.035),.25,Metallic=.6));T.R.skin(o,bone='forearmtw.L')
    return dict(shirt=sh,coat=ev)
