import bpy,sys,math,time;sys.path.insert(0,'/tmp/d')
import os
MOOD=os.environ.get('MOOD','MORNING')
W,H_,SPP=[int(x) for x in sys.argv[1:4]];OUT=sys.argv[4];SET='noset' not in sys.argv;t0=time.time()
if SET:bpy.ops.wm.open_mainfile(filepath='/tmp/plaza.blend')
else:bpy.ops.wm.read_factory_settings(use_empty=True)
src=open('/tmp/d/look1.py').read();i=src.index('from asm import *');j=src.index("Ma,_=attach(")
exec(src[i:j].replace("c0=np","c0=np"))
import knit as K
from paint import lin
ym=K.yarnmat();SK=dict(ajra=lin((222,168,134)),tash=lin((176,122,92)));HC=dict(ajra=lin((46,26,20)),tash=lin((24,19,18)))
BIG=dict(ajra=1.22,tash=1.20)
import asm,groom
groom.RIM=1.55
for k in BIG:asm.HS[k]*=BIG[k]
asm.curves=lambda *a,**k:None
def quiet(who,r,tilt,cloth):
    # run the same groom only for its guides
    import groom as g
    keep=g.curves;g.curves=lambda *a,**k:None;M,_=attach(who,C,r,tilt=tilt,cloth=cloth);g.curves=keep
    for o in list(M['root'].children):
        if not o.name.startswith(('rim','temple','bridge','hinge','lens','stud')):o.hide_render=True
    return M
def wpts(M,P):R=np.array(M['root'].matrix_world);P=np.asarray(P)*SC;return P@R[:3,:3].T+R[:3,3]
def wdir(M,D):R=np.array(M['root'].matrix_world)[:3,:3];D=D@R.T;return D/(np.linalg.norm(D,axis=1)[:,None]+1e-12)
def knithead(who,M,st=.56):
    V=M['V'][:11248].copy();f=[[k for k in q if k>=0] for q in F[:11144]]
    # soften: a knitted face keeps the big forms only; eye and mouth openings are closed over
    from scipy.sparse import coo_matrix,diags
    e=np.array([(q[a],q[(a+1)%len(q)]) for q in f for a in range(len(q))]);A=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(len(V),)*2).tocsr();A.data[:]=1;L=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    S_=V.copy()
    for _ in range(26):S_=S_*.4+.6*(L@S_)
    nose=np.exp(-((V-V[idx[1]])**2/np.array([2.2,3.5,2.6])**2).sum(1)*1.0)[:,None];S_=S_+(V-S_)*nose*.95
    bv=BVHTree.FromPolygons(S_.tolist(),f);bb=BVHTree.FromPolygons(V.tolist(),f)
    # fill eyes and mouth by dropping to a hull-like average
    c=np.array([0,.6,.8]);R0=12.;P=[];N_=[];Du=[];Dv=[];hh=[]
    def surf(d):
        h=bv.ray_cast(Vector(c+d*40),Vector(-d));return np.array(h[0]) if h[0] is not None else None
    ths=[];th=math.radians(6)
    while th<math.radians(138):
        ths.append(th);d=np.array([0,-math.sin(th),math.cos(th)]);r=np.linalg.norm(surf(d)-c) if surf(d) is not None else 11;th+=st*1.02/max(8,r)
    grid=[]
    for a,th in enumerate(ths):
        ring=[]
        n0=72
        for k in range(n0):
            ph=2*math.pi*k/n0;d=np.array([math.sin(th)*math.sin(ph),-math.sin(th)*math.cos(ph),math.cos(th)]);p=surf(d);ring.append(np.linalg.norm(p-c) if p is not None else np.nan)
        ring=np.array(ring);ring=np.where(np.isnan(ring),np.nanmedian(ring),ring);grid.append(ring)
    grid=np.array(grid);
    from scipy.ndimage import median_filter,gaussian_filter,map_coordinates
    g=np.pad(grid,((0,0),(4,4)),mode='wrap');g=np.maximum(g,median_filter(g,(5,5)));g=gaussian_filter(g,(.8,.8))[:,4:-4]
    def pos(a,ph):
        a=np.atleast_1d(a).astype(float);ph=np.atleast_1d(ph);th=np.interp(a,np.arange(len(ths)),ths);r=map_coordinates(np.c_[g,g[:,:1]],[np.clip(a,0,len(ths)-1),(ph/(2*np.pi)*72)%72],order=1);return c+r[:,None]*np.stack([np.sin(th)*np.sin(ph),-np.sin(th)*np.cos(ph),np.cos(th)],1)
    for a in range(len(ths)):
        ph=np.linspace(0,2*np.pi,72,endpoint=False);q=pos(np.full(72,a),ph);per=np.linalg.norm(np.roll(q,-1,0)-q,axis=1).sum();n=max(6,int(round(per/st)));ph=(np.arange(n)+.5*(a%2)+K.rng.normal(size=n)*.04)/n*2*np.pi;p=pos(np.full(n,a),ph);du=pos(np.full(n,a),ph+.02)-pos(np.full(n,a),ph-.02);dv=pos(np.full(n,max(0,a-.5)),ph)-pos(np.full(n,min(len(ths)-1,a+.5)),ph);P.append(p);Du.append(du);Dv.append(dv);hh.append(np.linalg.norm(dv,axis=1)/max(.5,min(len(ths)-1,a+.5)-max(0,a-.5)))
    P=np.concatenate(P);Du=np.concatenate(Du);Dv=np.concatenate(Dv);hh=np.concatenate(hh);N_=np.cross(Du,Dv);N_*=np.sign((N_*(P-c)).sum(1))[:,None]
    ln=lambda v:v/(np.linalg.norm(v,axis=1)[:,None]+1e-12);Du,Dv,N_=ln(Du),ln(Dv),ln(N_)
    col=np.repeat(np.array(SK[who])[None],len(P),0)
    for s_,i_ in((-1,50),(1,280)):
        q=V[idx[i_]];w=np.exp(-((P-q-[0,0,-.3])**2).sum(1)/(1.9**2))[:,None]*(.55 if who=='ajra' else .3);col=col*(1-w)+lin((214,104,92))*w*(1 if who=='ajra' else .75)+col*0
    s=HS[who]*SC;K.stitches('khead_'+who,wpts(M,P),wdir(M,N_),wdir(M,Du),wdir(M,Dv),np.full(len(P),st*s)[:,None],(hh*s)[:,None],col,ym,C,thick=1.05)
    K.fuzz('kf',wpts(M,P+N_*.1),wdir(M,N_),col,.006,ym,C,per=1.0)
    # stuffing under the stitches
    q=[];fa_=[]
    for a in range(len(ths)):
        for k in range(48):q.append(c+(pos(a,2*np.pi*k/48)[0]-c)*.985)
    for a in range(len(ths)-1):
        for k in range(48):fa_.append([a*48+k,(a+1)*48+k,(a+1)*48+(k+1)%48,a*48+(k+1)%48])
    o=mesh('stuff',q,fa_,[plain('stuff_'+who,SK[who]*.6,.9)],C,parent=M['root'])
    tb=BVHTree.FromPolygons([tuple(x) for x in q],fa_)
    def on(x,z,l=.0):
        h=tb.ray_cast(Vector((x,-40,z)),Vector((0,1,0)));return np.array(h[0])+np.array(h[1])*(l)*(1 if h[1][1]<0 else -1)+np.array([0,-.10,0])
    return on
def embroider(who,M,on):
    s=HS[who]*SC;V=M['V'];blk=lin((26,18,16));W=lambda P:wpts(M,np.array(P))
    for sd,e in((-1,[33,159,133,145]),(1,[263,386,362,374])):
        E_=V[idx[e]];cx,cz=E_[:,0].mean(),E_[:,2].mean()
        # eye: satin stitched oval with a caught light
        rx,rz=(1.02,1.24) if who=='ajra' else (.90,1.08);L=[]
        for x in np.arange(-rx,rx+.01,.105):
            h=rz*math.sqrt(max(0,1-(x/rx)**2));L.append(W([on(cx+x+.02*math.sin(z*9),cz+z,.24+.16*(1-(x/rx)**2)*(1-(z/rz)**2)) for z in np.linspace(-h,h,9)]) if h>.1 else None)
        K.yarn('eye',[l for l in L if l is not None],.07*s,blk,C,vary=.05)
        K.yarn('glint',[W([on(cx-.30*rx+x,cz+.42*rz+z,.52) for z in np.linspace(-.17,.17,5)]) for x in(-.14,-.05,.05,.14)],.055*s,lin((250,246,238)),C,vary=.02)
        if who=='ajra':
            for a_ in(.35,.62,.90):K.yarn('lash',[W([on(cx+sd*(rx*math.cos(a_)*k),cz+rz*math.sin(a_)*k,.26) for k in(1.0,1.2,1.42)])],.055*s,blk,C)
        up=V[idx[(BR if sd<0 else BL)[:5]]];x=np.interp(np.linspace(0,4,14),range(5),up[:,0]);z=np.interp(np.linspace(0,4,14),range(5),up[:,2])+(.35 if who=='ajra' else .75)
        for k,dz in enumerate((-.24,-.08,.08,.24) if who=='ajra' else(-.34,-.17,0,.17,.34)):K.yarn('brow',[W([on(a,b_+dz*(1-.5*abs(t-.4)),.38) for t,a,b_ in zip(np.linspace(0,1,14),x,z)])],.105*s,HC[who],C)
    mw=V[idx[291]][0];mz=V[idx[13]][2];cz=V[idx[291]][2]
    if who=='ajra':
        red=lin((178,40,48));t=np.linspace(-1,1,19);w=mw*.92
        for a0,b0,l in((.62,.30,.30),(.30,.20,.36),(-.02,.06,.32),(-.36,-.02,.38),(-.68,-.10,.32)):K.yarn('lip',[W([on(w*x*(1-.10*abs(a0)),mz-.1+a0*(1-abs(x)**2.2)*.95-(.12*math.exp(-(x/.14)**2) if a0>.5 else 0)+.55*abs(x)**2,l) for x in t])],.15*s,red,C,vary=.03)
    else:
        w=mw*1.0;t=np.linspace(-1,1,23);wh=lin((246,240,228));dk=lin((98,44,40));top=lambda x:mz+.42+.65*abs(x)**2.2;bot=lambda x:mz+1.05-2.45*max(0,1-abs(x)**2.4)
        K.yarn('teeth',[W([on(w*x,top(x)+(bot(x)-top(x))*k,.24) for k in np.linspace(.08,.92,6)]) for x in np.arange(-.90,.91,.052)],.085*s,wh,C,vary=.02)
        K.yarn('mouth',[W([on(w*x,top(x),.30) for x in t]),W([on(w*x,bot(x),.30) for x in t])],.105*s,dk,C,vary=.02)
        L=[]
        for _ in range(230):
            x=K.rng.uniform(-1,1);sx=np.sign(x);z=mz+1.15-.35*x*x*1.2+K.rng.uniform(-.22,.25);p=[on(w*x*.95,z,.2),on(w*x*.95+sx*.22,z-.16,.34),on(w*x*.95+sx*.42,z-.30,.24)];L.append(W(p))
        K.yarn('tache',L,.030*s,HC[who],C,ply=1)
    if who=='ajra':p=V[idx[129]];q=on(p[0]-.1,p[2]+.05,.42);groom.ball('stud',q,.17,plain('goldk',(.95,.62,.25),.2,Metallic=1),C,M['root'])
def yarnhair(who,M):
    s=HS[who]*SC;G=M['G'];rg=K.rng;hc=HC[who]
    if who=='ajra':
        L=[]
        for g in G:
            for k in range(1):L.append(wpts(M,g+rg.normal(size=(1,3))*.10+rg.normal(size=(1,3))*.18*np.linspace(0,1,len(g))[:,None]))
        K.yarn('yhair',L,.17*s,hc,C,vary=.22)
        hm=bpy.data.objects['skin_ajra'];
    else:
        L=[wpts(M,g+rg.normal(size=(1,3))*.25*k) for g in G for k in(0,1,1)];K.yarn('yhair',L,.17*s,hc,C,vary=.2);L=[wpts(M,g) for g in M['Gs']];K.yarn('yhair2',L,.13*s,hc,C,vary=.2)
    # cap so no skin shows through
def knitcloth(name,o,colf,st,thick=1.):
    P,Nr,Du,Dv,uv,w,h=K.onuv(o,st);cl=colf(P,uv);o.hide_render=False
    for m in o.data.materials:pass
    o.data.materials.clear();o.data.materials.append(plain('under_'+name,tuple(np.median(cl,0)*.85),.9));[setattr(q,'material_index',0) for q in o.data.polygons]
    # normals outwards
    c0=P.mean(0);w=np.clip(w,st[0]*.6,st[0]*1.5);h=np.clip(h,st[1]*.6,st[1]*1.5)
    K.stitches('k_'+name,P+Nr*.0006,Nr,Du,Dv,w[:,None],h[:,None],cl,ym,C,thick);K.fuzz('kf_'+name,P+Nr*.002,Nr,cl,.006,ym,C,per=.6);print(name,len(P),time.time()-t0,flush=True)
def param(name,Pf,st,col,cap=(0,1)):
    """rows of stitches on any P(u,v) in world metres"""
    v=0;P=[];Du=[];Dv=[];hh=[];ww=[];vs=[];x=np.linspace(0,1,200);q=np.array([Pf(.0,t) for t in x]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];n=max(2,int(L[-1]/(st*1.0)));V_=np.interp((np.arange(n)+.5)/n*L[-1],L,x)
    for a,v in enumerate(V_):
        r=np.array([Pf(u,v) for u in np.linspace(0,1,24,endpoint=False)]);per=np.linalg.norm(np.roll(r,-1,0)-r,axis=1).sum();k=max(5,int(round(per/st)))
        for i in range(k):
            u=(i+.5*(a%2))/k;P.append(Pf(u,v));Du.append(Pf(u+.01,v)-Pf(u-.01,v));Dv.append(Pf(u,min(1,v+.02))-Pf(u,max(0,v-.02)));ww.append(per/k);hh.append(L[-1]/n)
    P,Du,Dv=map(np.array,(P,Du,Dv));ln=lambda v:v/(np.linalg.norm(v,axis=1)[:,None]+1e-12);Du=ln(Du);Dv=ln(Dv);N_=ln(np.cross(Du,Dv));K.stitches(name,P,N_,Du,Dv,np.array(ww)[:,None],np.array(hh)[:,None],np.repeat(np.array(col)[None],len(P),0),ym,C);K.fuzz(name+'f',P+N_*.001,N_,np.repeat(np.array(col)[None],len(P),0),.005,ym,C,per=.8)
    U=20;R=24;vv=[tuple(Pf(i/U,j/R)*.0+((Pf(i/U,j/R)-Pf(0,j/R)*.5-Pf(.5,j/R)*.5)*.96+Pf(0,j/R)*.5+Pf(.5,j/R)*.5)) for j in range(R+1) for i in range(U)];mesh(name+'c',np.array(vv)/SC,[[j*U+i,j*U+(i+1)%U,(j+1)*U+(i+1)%U,(j+1)*U+i] for j in range(R) for i in range(U)],[plain(name+'c',tuple(np.array(col)*.6),.9)],C)
def limb(a,b,ra,rb,flat=1.,side=None,r0=.16,r1=.25):
    a,b=np.array(a),np.array(b);T_=(b-a)/np.linalg.norm(b-a);X=np.cross(T_,[.2,1,.1] if side is None else side);X/=np.linalg.norm(X);Y=np.cross(T_,X)
    def P(u,v):
        w=2*math.pi*u;r=ra+(rb-ra)*v;c=1.
        if r0 and v<r0:c=math.sqrt(max(0,1-((r0-v)/r0)**2))
        if r1 and v>1-r1:c=math.sqrt(max(0,1-((v-1+r1)/r1)**2))
        return a+(b-a)*v+(X*math.cos(w)*r+Y*math.sin(w)*r*flat)*max(c,.05)
    return P
Ma=quiet('ajra',ra,(-2,9,4),[fa['AJRA_kurta']]);Mt=quiet('tash',rt,(3,-7,-5),None);print('guides',time.time()-t0,flush=True)
for o in(fa['AJRA_body'],ft['TASHFEEN_body'],fa['full'],ft['full']):o.hide_render=True
for who,M in(('ajra',Ma),('tash',Mt)):
    on=knithead(who,M);embroider(who,M,on);yarnhair(who,M);print(who,time.time()-t0,flush=True)
Nv,Bl,Wh,Sk_=lin((30,38,84)),lin((62,98,186)),lin((236,236,232)),lin((138,172,226))
seq=[Nv,Wh,Bl,Sk_,Bl,Nv,Bl,Bl]
def kurta(P,uv):
    t=np.abs(((uv[:,1]/.052)%1)-.5)*2*.020;i=np.floor((uv[:,0]+t)/.0066).astype(int)%8;return np.array(seq)[i]
S1=(.0064,.0060)
knitcloth('kurta',fa['AJRA_kurta'],kurta,S1);cr=lin((232,220,196))
knitcloth('jumper',ft['TASH_shirt'],lambda P,uv:np.repeat(cr[None],len(P),0),(.0080,.0074));knitcloth('collar',ft['TASH_collar'],lambda P,uv:np.repeat(cr[None],len(P),0),(.0070,.0066))
gr=lin((52,54,62));bk=lin((30,30,36))
knitcloth('trA',fa['AJRA_trousers'],lambda P,uv:np.repeat(bk[None],len(P),0),(.0085,.008));knitcloth('trT',ft['TASH_trousers'],lambda P,uv:np.repeat(gr[None],len(P),0),(.0085,.008))
for k,o in list(fa.items())+list(ft.items()):
    if any(x in k for x in('placket','pocket','piping','watch','strap','belt','buckle')):o.hide_render=True
for who,r,M in(('ajra',ra,Ma),('tash',rt,Mt)):
    B=lambda b,e='head':np.array(r.matrix_world@getattr(r.pose.bones[b],e));sc=1. if who=='ajra' else 1.12
    for s in 'LR':
        f=B('forearm.'+s);h=B('hand.'+s);m=B('f31.'+s,'tail');th=B('f12.'+s,'tail') if 'f12.'+s in r.pose.bones else B('f11.'+s,'tail');d=h-f
        param('arm'+who+s,limb(f+d*(.35 if who=='ajra' else .74),h+d/np.linalg.norm(d)*.01,.031 if who=='ajra' else .026,.027 if who=='ajra' else .026,r1=0),.0060,SK[who]);param('mit'+who+s,limb(h-d/np.linalg.norm(d)*.012,m,.036*sc,.030*sc,flat=.66,side=B('f21.'+s)-B('f51.'+s) if 'f51.'+s in r.pose.bones else None),.0060,SK[who]);param('th'+who+s,limb(h+(th-h)*.2,th,.0135*sc,.012*sc),.0055,SK[who])
    n=B('neck');hd=np.array(M['root'].matrix_world.translation);param('neck'+who,limb(n+(n-hd)*.45,hd+(n-hd)*.15,.066 if who=='ajra' else .068,.052 if who=='ajra' else .058,r0=0,r1=0),.0062,SK[who])
    if who=='ajra':param('chest',limb(n+[0,.02,-.16],n+[0,.02,.02],.085,.07,r0=0,r1=.3),.0064,SK[who])
print('knit',time.time()-t0,flush=True)
s2=open('/tmp/d/look1.py').read();exec(s2[s2.index("ha=Ma['root']"):])
