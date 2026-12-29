import sys;sys.path.insert(0,'/tmp/c')
from dress import *;from spec import AJ,TA;from moves import *;import copy,time
import people
_cl=people.clump
def lite(*a,**k):
    S,w,n=_cl(*a,**k);i=np.unique(np.linspace(0,S.shape[1]-1,8).astype(int));return S[:,i],w[:,i]*.85,n[:,i]
people.clump=lite
def sp(base,i,H,race,**k):
    s=copy.deepcopy(base);s.update(name=f'FRIEND_{i}',H=H,race=race);t=k.pop('t',{});s['t'].update(t);s.update(k);return s
h_=lambda x:hexc(x)
BLK=((.010,.008,.007),(.025,.019,.016),(.03,.02,.016))
def skin(a,w,d,**k): return dict(skin=h_(a),warm=h_(w),dark=h_(d),scalp=h_('1d1512'),brown=90,browd=2.0,lashn=14,**k)
F=[None,
 dict(s=sp(TA,1,1.74,dict(caucasian=.4,asian=.45,african=.15),glasses=False,curl=.16,topl=.060,ns=4,t={'nose/nose-scale-horiz-incr':0,'head/head-oval':.7},col=skin('c39470','b5745c','946a50')),top='tee',c='c99a3a',tr='39435c',look=(-14,22),ph=.1),
 dict(s=sp(AJ,2,1.58,dict(caucasian=.5,asian=.3,african=.2),ns=4,t={'head/head-round':.4,'head/head-oval':.6},col=skin('c8966f','bd7159','996a4e',lip=h_('a8504c'))),top='kurta',c='2f6f73',tr='24484b',hijab='c99a9a',look=(12,-24),ph=.35),
 dict(s=sp(TA,3,1.77,dict(caucasian=.55,asian=.1,african=.35),glasses=False,curl=.05,topl=.036,ns=4,t={'chin/chin-prominent-incr':.5,'head/head-square':.4},col=skin('99694a','8f523f','70493a')),top='shirt',c='check',tr='2a2a30',look=(18,10),ph=.6),
 dict(s=sp(AJ,4,1.63,dict(caucasian=.3,asian=.3,african=.4),hairlen=.27,ns=4,hc3=BLK,t={'nose/nose-scale-vert-decr':.2,'head/head-oval':.6,'head/head-round':.3},col=skin('a87552','a05c48','805540',lip=h_('9a4642'))),top='kurta',c='c8602e',tr='cbbfa6',look=(-10,-20),ph=.8),
 dict(s=sp(TA,5,1.70,dict(caucasian=.3,asian=.5,african=.2),glasses=True,curl=.35,topl=.052,ns=4,build={('average','average'):.6,('average','max'):.4},t={'cheek/l-cheek-volume-incr':.7,'head/head-fat-incr':.4},col=skin('b98662','ae6c55','8c6049')),top='hoodie',c='4a5a48',tr='24262c',look=(16,-18),ph=.2),
 dict(s=sp(AJ,6,1.55,dict(caucasian=.35,asian=.5,african=.15),hairlen=.13,ns=4,hc3=((.02,.011,.008),(.05,.024,.015),(.05,.024,.015)),glasses=False,t={'chin/chin-width-decr':.5},col=skin('d3a27c','c67a62','a47458',lip=h_('b8605a'))),top='tee',c='8b3a4a',tr='5e7796',look=(-18,16),ph=.5)]
def check():
    y,x=np.mgrid[0:512,0:512]/512;c=np.ones((512,512,3))*h_('dfe3e6')
    for p,w,k in((.25,.10,'3f5c86'),(.75,.10,'3f5c86'),(.5,.015,'8c3b3b')):
        for q in(x,y): m=(np.abs(q-p)<w)[...,None]*.55;c=c*(1-m)+h_(k)*m
    return img('check',c)
def top(T,f):
    H=T.H;hip=H['thigh.L'][2];nb=H['neck'];k=f['top'];col=T.R.o.users_collection[0]
    fat={'tee':.004,'shirt':.004,'hoodie':.014,'kurta':.003}[k];V1,F1=T.offset(.010+fat+.008*smooth(.3,.9,T.arm));lt={'tee':hip-.03,'shirt':hip-.04,'hoodie':hip-.01,'kurta':H['shin.L'][2]+.04}[k]
    L=T.loft(H['spine1'][2]+.05,lt,.016+fat*.5,.03 if k=='kurta' else .004);V,F_=remesh([(V1,F1),L],.019,4);t,_,_=T.armt(V);ar=T.isarm(V);nk=np.hypot(V[:,0],V[:,1]-nb[1]);zn=nb[2]+.004-.03*smooth(0,-.07,V[:,1]-nb[1])
    sl={'tee':.72,'shirt':1.9,'hoodie':1.93,'kurta':1.6}[k];V,F_=cut(V,F_,(V[:,2]>lt+.005)&~((ar<.3)&(V[:,2]>zn)&(nk<.2))&~((ar>.5)&(t>sl)));V=smooth_border(V,F_,14)
    V=T.drape(V,F_,16,pin=smooth(nb[2]-.06,nb[2]-.01,V[:,2]),coll=.006,stiff=9,shrink=-.05);V=lapl(V,fe(F_),1,.4)
    m=matP('top',(1,1,1) if f['c']=='check' else lin(h_(f['c'])),.85,Sheen_Weight=.15)
    if f['c']=='check': tex(m,check(),scale=(1/.05,1/.05,1))
    tex(m,weave(),bump=.2,scale=(70,70,70));loose=smooth(hip+.05,hip-.12,V[:,2])*(T.isarm(V)<.3) if k=='kurta' else None;o=finish(T,'top',V,F_,m,T.wts(V,F_,loose))
    if k in('tee','kurta'):   # a clean neck band along the opening
        E=np.sort(np.array([(q[i],q[(i+1)%len(q)]) for q in F_ for i in range(len(q))]),1);u,ct=np.unique(E,axis=0,return_counts=True);nbr={}
        for a,d in u[ct==1]:
            if V[a,2]>nb[2]-.12 and V[d,2]>nb[2]-.12 and T.isarm(V)[a]<.5: nbr.setdefault(a,[]).append(d);nbr.setdefault(d,[]).append(a)
        st=min(nbr,key=lambda q:V[q,1]);lp=[st];seen={st}
        while True:
            nx=[q for q in nbr[lp[-1]] if q not in seen]
            if not nx: break
            seen.add(nx[0]);lp.append(nx[0])
        Q=V[lp].copy()
        for _ in range(12): Q=(np.roll(Q,1,0)+2*Q+np.roll(Q,-1,0))/4
        [setattr(o.data.vertices[i],'co',Vector(p)) for i,p in zip(lp,Q)];Q=Q+N(Q-Q.mean(0))*.0008;BV,BF=tube(np.concatenate([Q,Q[:2]]),.0062,8,cap=False);BV=np.array(BV);bo=mesh('neckband',BV,BF,col,m,uv=[(BV[i][0],BV[i][2]) for q in BF for i in q]);W=T.wts(V,F_,loose);ki=cKDTree(V).query(BV,3)[1];T.R.skin(bo,W[ki].mean(1));print('neckband',len(lp))
    if k in('tee','kurta'): over(o,bpy.data.objects['trousers'],.009,(V[:,2]<hip+.08)&(T.isarm(V)<.3)&((V[:,1]<H['hips'][1]+.01)|(k=='tee')));o.modifiers['Relax'].iterations=3 if k=='tee' else 1
    if k in('shirt','hoodie'):
        nv=T.V[(np.abs(T.V[:,2]-(nb[2]+.02))<.012)&(T.arm<.2)];rn=max(np.ptp(nv[:,0]),np.ptp(nv[:,1]))/2
        for z0,z1,r_,fl in(((-.02,.03,0,.004),) if k=='shirt' else((-.03,.045,.016,.012),(-.045,.02,.034,.01))):
            CV,CF=collar_band(T,nb[2]+z0,nb[2]+z1,rn+r_,.12,m,'c',flare=fl,tilt=.03);o=mesh('collar',CV,CF,col,m,uv=[(CV[i][0]+CV[i][1],CV[i][2]) for q in CF for i in q]);W=np.zeros((len(CV),len(T.R.names)));W[:,T.k['neck']]=.35;W[:,T.k['chest']]=.65;T.R.skin(o,W);thick(o,.003 if k=='shirt' else .009,1)
import cloth
cloth.SHOEVOX=.0085
def trousers(T,f):
    H=T.H;V0=T.V;hip=H['thigh.L'][2];knee=H['shin.L'][2];off=.009+.012*smooth(hip,knee,V0[:,2])*T.leg;P=N(T.N*[1,1,0]+1e-6);V=hem(T,V0+P*off[:,None],.066);V,F_=remesh([(V,T.F)],.019,4);V,F_=cut(V,F_,(V[:,2]<hip+.12)&(V[:,2]>.035)&(T.isarm(V)<.4)&(V[:,2]<(knee+.075 if f['top']=='kurta' else 9)));V=smooth_border(V,F_)
    m=matP('trousers',lin(h_(f['tr'])),.85);tex(m,weave(),bump=.25,scale=(50,50,50));finish(T,'trousers',V,F_,m,T.wts(V,F_,n=12))
    for o,d in shoes(T,matP('shoe',(.75,.73,.70) if f['s']['g']=='male' else (.12,.07,.05),.5),matP('sole',(.5,.48,.45),.6)): T.R.skin(o,T.R.weights(co(o)))
def hijab(T,h,hx):
    B=T.B;R=h.R;E=B.eye;nb=T.H['neck'];m=(T.arm<.25)&(T.V[:,2]>nb[2]-.13);off=np.where(m,.016+.012*smooth(nb[2]+.10,nb[2]+.02,T.V[:,2]),0);V,F_=T.offset(off);V,F_=cut(V,F_,m)
    # soften the neck into one fall of cloth
    el=[];z=np.linspace(E[2]-R*3.2,nb[2]-.075,9)
    for i,zz in enumerate(z): a=.090+.050*(i/8)**1.4;b=.088+.022*(i/8);el.append([[a*math.cos(q),h.hc[1]+.004-.010*(i/8)+b*math.sin(q),zz] for q in np.linspace(0,2*math.pi,40,endpoint=False)])
    LV=np.array(el).reshape(-1,3);LF=[[i*40+j,(i+1)*40+j,(i+1)*40+(j+1)%40,i*40+(j+1)%40] for i in range(8) for j in range(40)]+[list(range(40)),[320+j for j in range(40)][::-1]]
    ids,f0,_=B.faces('body');V1=B.V[ids]+vnormals(B.V[ids],f0)*np.where((T.arm<.2)&(T.V[:,2]>nb[2]-.09),.016,-.004)[:,None]
    V,F_=remesh([(V1,f0),(LV,LF)],.0075,24);nk=(V[:,1]<h.hc[1]-.01)&(((V[:,0]/(R*2.75))**2+((V[:,2]-(E[2]-R*.75))/(R*3.45))**2)<1)
    low=nb[2]-.055-.045*smooth(.02,-.10,V[:,1]-h.hc[1]);V,F_=cut(V,F_,~nk&(V[:,2]>low)&(T.isarm(V)<.35));V=smooth_border(V,F_,14)
    V=V+vnormals(V,F_)*(.0018*np.sin(V[:,2]*170+np.abs(V[:,0])*60+V[:,1]*50)*smooth(E[2]+.02,E[2]-.10,V[:,2]))[:,None]
    m=matP('hijab',lin(h_(hx)),.8,Sheen_Weight=.3);tex(m,weave(),bump=.15,scale=(90,90,90));W=T.R.weights(V);s=smooth(nb[2]+.05,nb[2]+.0,V[:,2]);W=lapl(W,fe(F_),20,.6);HW=np.zeros_like(W);HW[:,T.k['head']]=1;W=HW*(1-s[:,None])+W*s[:,None];o=mesh('hijab',V,F_,h.col,m,uv=T.uv(V,F_));T.R.skin(o,W);thick(o,.003)
def make(i):
    f=F[i];s=f['s'];n=s['name'];t0=time.time();c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);B=Body(s);R=Rig(B,c);T=Tailor(R);trousers(T,f);top(T,f)
    h=head(B,c,1024,hair='hijab' not in f);o=h.body;R.skin(o,R.W[h.bids]);nb=R.H['neck'];t_,_,_=T.armt(T.V);sl={'tee':.55,'kurta':1.45}.get(f['top'],1.75)
    cov=~(T.V[:,2]>nb[2]-.08);cov|=(T.arm>.8)&(t_<sl);cov&=~((T.arm>.5)&(t_>sl));cov&=~(T.V[:,2]<.02);g=o.vertex_groups.new(name='covered');g.add(np.where(cov)[0].tolist(),1,'REPLACE');m=o.modifiers.new('Mask','MASK');m.vertex_group='covered';m.invert_vertex_group=True;o.modifiers.move(len(o.modifiers)-1,0)
    for q in h.parts[1:]+h.extra+h.hairs: R.skin(q,bone='head')
    for q,d in zip(h.eyes,'LR'): R.skin(q,bone='eye.'+d)
    if 'hijab' in f: hijab(T,h,f['hijab'])
    prep(R);drive(R,[q for q in c.objects if q.type=='MESH']);mk(R);a,b=f['look'];ph=f['ph']
    def sit(t,k):
        u=(t+ph)%1;w1=bump(u,.08,.16,.38,.46);w2=bump(u,.55,.63,.84,.92);y=a*w1+b*w2;P=R.steps(t,k,look=(-4,y,0),eyes=(y*.35,0),sm=.5+.4*w1);P.face['grin']=.55*w2;P.face['smile']=(.5+.4*w1)*(1-w2*.7);P.face['blink']=wide(blinkf(k,[int(20+ph*30),int(75+ph*20),150]),-.24);return P
    bake(R,n+'_sit_steps',sit,192);bake(R,n+'_laugh',R.laugh,72);bake(R,n+'_idle_stand',R.stand,96);bake(R,n+'_walk',lambda t,k:R.walk(t,k),28)
    for q in c.objects:
        for m in list(q.modifiers):
            if m.type in('SUBSURF','SOLIDIFY'): q.modifiers.remove(m)
    dg=bpy.context.evaluated_depsgraph_get();dg.update();tri=0
    for q in c.objects:
        if q.type=='MESH': me=q.evaluated_get(dg).data;tri+=sum(len(p.vertices)-2 for p in me.polygons)
    print(n,'triangles as rendered',tri)
    for x in list(c.objects)+[q.data for q in c.objects]+list(bpy.data.materials)+list(bpy.data.images):
        if not x.name.startswith(n): x.name=n+'_'+x.name
    print(n,'built',round(time.time()-t0),sum(len(q.data.polygons) for q in c.objects if q.type=='MESH'))
if __name__=='__main__':
    for i in map(int,sys.argv[1]):
        bpy.ops.wm.read_factory_settings(use_empty=True);make(i);bpy.ops.wm.save_as_mainfile(filepath=f'/tmp/c/F{i}.blend')
