from body import *
def tmp(V,F):
    me=bpy.data.meshes.new('t');me.from_pydata(np.asarray(V).tolist(),[],F);o=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(o);return o
def evalmesh(o):
    dg=bpy.context.evaluated_depsgraph_get();dg.update();m=o.evaluated_get(dg).to_mesh();V=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',V);F=[list(p.vertices) for p in m.polygons];o.evaluated_get(dg).to_mesh_clear();return V.reshape(-1,3),F
def remesh(parts,vox,sm=6):
    V,F=join(parts);o=tmp(V,F);m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=vox;V,F=evalmesh(o);bpy.data.objects.remove(o)
    V=lapl(V,fe(F),sm,.5);return V,F
def fe(F): return np.unique(np.sort(np.array([(f[i],f[(i+1)%len(f)]) for f in F for i in range(len(f))]),1),axis=0)
def cut(V,F,keepv):
    F=[f for f in F if all(keepv[i] for i in f)]
    # largest islands only
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    e=fe(F);n,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(V),)*2),directed=False)
    used=np.unique(np.array([i for f in F for i in f]));c=np.bincount(l[used],minlength=n);F=[f for f in F if c[l[f[0]]]>c.max()*.2]
    used=np.unique([i for f in F for i in f]);m=-np.ones(len(V),int);m[used]=np.arange(len(used));return V[used],[[int(m[i]) for i in f] for f in F]
def smooth_border(V,F,n=12):
    E=np.sort(np.array([(f[i],f[(i+1)%len(f)]) for f in F for i in range(len(f))]),1);u,c=np.unique(E,axis=0,return_counts=True);b=u[c==1];return lapl(V,b,n,.5,np.isin(np.arange(len(V)),b)*1.)
class Tailor:
    def __init__(s,R):
        s.R=R;B=R.B;s.B=B;ids,F,_=B.faces('body');s.ids=ids;s.V=B.V[ids];s.F=F;s.N=vnormals(s.V,F);s.W=R.W[ids]
        n=R.names;s.k={b:i for i,b in enumerate(n)}
        s.arm=sum(s.W[:,s.k[b+d]] for b in('upperarm','forearm','forearmtw','hand') for d in('.L','.R'))+sum(s.W[:,s.k[f'f{i}{j}{d}']] for i in range(1,6) for j in(1,2,3) for d in('.L','.R'))
        s.leg=sum(s.W[:,s.k[b+d]] for b in('thigh','shin','foot','toe') for d in('.L','.R'));s.H=R.H
    def offset(s,off): return s.V+s.N*np.asarray(off)[:,None],s.F
    def loft(s,z1,z0,mar,flare,n=60,nz=16,depth=0,back=0,P=None):
        """closed skirt-like solid from z1 (top) down to z0, around torso + thighs"""
        V=[];F=[];P=s.V[s.arm<.3] if P is None else P;zs=np.linspace(z1,z0,nz);X=[];Y0=[];Y1=[]
        for z in zs:
            q=P[np.abs(P[:,2]-max(z,s.H['shin.L'][2]))<.02];X.append(np.abs(q[:,0]).max());Y0.append(q[:,1].min());Y1.append(q[:,1].max())
        X=np.maximum.accumulate(X);Y0=np.minimum.accumulate(Y0);Y1=np.maximum.accumulate(Y1)
        for i,z in enumerate(zs):
            t=i/(nz-1);a=X[i]*1.0+mar+flare*t;yb=Y1[i]+mar+flare*.6*t+back*t;yf=Y0[i]-mar-flare*.6*t-depth*t
            for j in range(n):
                th=2*math.pi*j/n;c,sn=math.cos(th),math.sin(th);e=.8;V.append([a*np.sign(c)*abs(c)**e,(yb+yf)/2+(yb-yf)/2*np.sign(sn)*abs(sn)**e,z])
        F=[[i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n] for i in range(nz-1) for j in range(n)]+[list(range(n)),[(nz-1)*n+j for j in range(n)][::-1]];return np.array(V),F
    def armt(s,P):
        """param along nearest arm: 0 shoulder, 1 elbow, 2 wrist; distance; side"""
        out=np.full(len(P),-1.);dist=np.full(len(P),9.);ang=np.zeros(len(P))
        for d in 'LR':
            a,b,c=(s.H[x+'.'+d] for x in('upperarm','forearm','hand'))
            for o,(p,q) in enumerate(((a,b),(b,c))):
                t=np.clip(((P-p)@(q-p))/((q-p)@(q-p)),0,1.4 if o else 1);dd=np.linalg.norm(P-p-t[:,None]*(q-p),axis=1);m=dd<dist;out[m]=(o+t)[m];dist[m]=dd[m]
                ax=N(q-p);u=N(np.cross(ax,[0,1,0]));v=np.cross(ax,u);r=P-p;an=np.arctan2(r@v,r@u);ang[m]=an[m]
        return out,dist,ang
    def isarm(s,P): # weight based arm membership
        d,i=s.R.kd.query(P,4);return s.arm[i].mean(1)
    def uv(s,V,F,k=1.):
        """stripe-friendly uv in metres: torso (angle*r, z), sleeves (angle*r, along)"""
        ar=s.isarm(V);t,_,an=s.armt(V);c=np.array([0,s.H['spine2'][1]]);th=np.arctan2(V[:,0],-(V[:,1]-c[1]))
        L1=np.linalg.norm(s.H['forearm.L']-s.H['upperarm.L']);UV=[]
        for f in F:
            f=np.array(f)
            if ar[f].mean()>.62: a=an[f];r=.055;v=-t[f]*L1
            else: a=th[f];r=.15;v=V[f,2]
            a=np.where(a-a[0]>np.pi,a-2*np.pi,np.where(a-a[0]<-np.pi,a+2*np.pi,a))
            for q,w in zip(a,v): UV.append((q*r*k,w*k))
        return UV
    def drape(s,V,F,frames=28,pin=None,stiff=12,quality=5,shrink=0,coll=.004,mass=.25,extra=None,air=2):
        sc=bpy.context.scene;cv=lapl(s.V,fe(s.F),0) ;body=tmp(cv,s.F);cm=body.modifiers.new('c','COLLISION');body.collision.thickness_outer=coll;body.collision.cloth_friction=8;exs=[]
        for (v,f) in (extra or []):
            e=tmp(v,f);e.modifiers.new('c','COLLISION');e.collision.thickness_outer=coll;exs.append(e)
        o=tmp(V,F);m=o.modifiers.new('c','CLOTH');st=m.settings;st.quality=quality;st.mass=mass;st.tension_stiffness=stiff;st.compression_stiffness=stiff;st.shear_stiffness=stiff*.6;st.bending_stiffness=.35;st.air_damping=air;st.tension_damping=8;st.compression_damping=8;st.shear_damping=8
        if shrink: st.shrink_min=shrink
        m.collision_settings.collision_quality=2;m.collision_settings.distance_min=coll*.6;m.collision_settings.use_self_collision=False
        if pin is not None:
            g=o.vertex_groups.new(name='p')
            for i in np.where(pin>0)[0]: g.add([int(i)],float(pin[i]),'REPLACE')
            st.vertex_group_mass='p'
        m.point_cache.frame_start=1;m.point_cache.frame_end=frames+1;sc.frame_start=1;sc.frame_end=frames+1
        for f in range(1,frames+1): sc.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get();me=o.evaluated_get(dg).data;P=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',P)
        for q in [o,body]+exs: bpy.data.objects.remove(q)
        sc.frame_set(1);return P.reshape(-1,3)
    def wts(s,V,F,loose=None,n=8):
        W=s.R.weights(V);E=fe(F);W=lapl(W,E,n,.6)
        if loose is not None:
            for d in 'LR':
                for q in('shin','foot','toe'): W[:,s.k['thigh.'+d]]+=W[:,s.k[f'{q}.{d}']];W[:,s.k[f'{q}.{d}']]=0
            W=W*(1-loose[:,None])+lapl(W,E,16,.8)*loose[:,None]
        return W
def tex(m,im,sock='Base Color',scale=(1,1,1),bump=None):
    nt=m.node_tree;t=nt.nodes.new('ShaderNodeTexImage');t.image=im;mp=nt.nodes.new('ShaderNodeMapping');uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='UVMap';mp.inputs['Scale'].default_value=scale;nt.links.new(uv.outputs[0],mp.inputs[0]);nt.links.new(mp.outputs[0],t.inputs[0])
    if bump: b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.001;nt.links.new(t.outputs[0],b.inputs['Height']);nt.links.new(b.outputs[0],bsdf(m).inputs['Normal'])
    else: nt.links.new(t.outputs[0],bsdf(m).inputs[sock])
def weave(S=256):
    y,x=np.mgrid[0:S,0:S]/S*2*np.pi;rs=np.random.RandomState(0);a=.5+.25*np.sign(np.sin(x*16)*np.sin(y*16))*np.abs(np.cos(x*16)*np.cos(y*16));return img('weave',a+.15*rs.rand(S,S),'Non-Color')
def zigzag(S=1024):
    """vertical zigzag stripes like the blue kurta: navy, white, sky, on two blues"""
    y,x=np.mgrid[0:S,0:S]/S;zz=np.abs(((y*10)%1)-.5)*2*.030;u=(x+zz)%1  # tile = 6cm wide
    base=np.where((((x*1+zz)%1)*2).astype(int)[...,None]%2==0,hexc('3f63b5'),hexc('5877c4'));c=base.astype(float)
    def st(p,w,col):
        nonlocal c
        d=np.abs((u-p+.5)%1-.5);k=smooth(w,w*.75,d)[...,None];c=c*(1-k)+np.array(hexc(col))*k
    for p,w,col in((.08,.030,'141a38'),(.155,.026,'e9eef8'),(.30,.022,'9db9ec'),(.42,.028,'141a38'),(.58,.030,'141a38'),(.655,.026,'e9eef8'),(.80,.022,'9db9ec'),(.92,.026,'141a38')): st(p,w,col)
    return img('kurta',c)
def thick(o,t,sub=0):
    m=o.modifiers.new('thick','SOLIDIFY');m.thickness=t;m.offset=-1;m.use_rim=True
    if sub: o.modifiers.new('s','SUBSURF').render_levels=sub
def disc(p,n,r,h):
    n=N(n);u=N(np.cross(n,[0,0,1.]) if abs(n[2])<.9 else np.array([1.,0,0]));v=np.cross(n,u);V=[];k=14
    for rr,hh in((r,0),(r,h*.7),(r*.8,h)):
        for j in range(k): a=2*math.pi*j/k;V.append(p+u*rr*math.cos(a)+v*rr*math.sin(a)+n*hh)
    return np.array(V),[[i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j] for i in(0,1) for j in range(k)]+[[2*k+j for j in range(k)]]
def seams(T,V,F,elbow=.0045,waist=0,hip=0):
    # armhole seam and soft folds pressed into the finished cloth
    n=vnormals(V,F);ar=T.isarm(V);t,_,an=T.armt(V);d=np.zeros(len(V));a=smooth(.5,.9,ar);nz=vnoise(V,9,5)*6
    d-=.0022*np.exp(-((ar-.52)/.07)**2)*smooth(.02,.10,np.abs(V[:,0]))
    e=np.exp(-((t-1.0)/.20)**2)*a;d+=elbow*e*np.sin(t*34+an*1.3+nz)
    e=np.exp(-((t-1.75)/.18)**2)*a;d+=elbow*.6*e*np.sin(t*40+an*.8+nz)
    if waist: th=np.arctan2(V[:,0],-V[:,1]);e=np.exp(-((V[:,2]-hip-.135)/.045)**2)*(1-a);d+=waist*e*np.sin(th*17+nz*1.4)
    e=(1-a)*smooth(.06,.13,np.abs(V[:,0]))*np.exp(-((V[:,2]-T.H['upperarm.L'][2]+.10)/.06)**2);d+=.003*e*np.sin((V[:,2]+np.abs(V[:,0])*.9)*130+nz)
    return V+n*d[:,None]
def lanyard(T,Vg,Fg,col,name,label,half=.062,z1=-.235,lift=0):
    """ribbon lying on the garment, with a card"""
    from PIL import Image,ImageDraw,ImageFont
    nb=T.H['neck'];bv=BVHTree.FromPolygons(Vg.tolist(),Fg);L=[]
    for s in(-1,1):
        p=[]
        for k in np.linspace(0,1,22):
            x=s*(half*(1-k)**.85+.004);z=nb[2]-.030+(z1+.030)*k;h=bv.ray_cast(Vector((x,-1,z)),Vector((0,1,0)));p.append([x,h[0][1]-.004 if h[0] is not None else np.nan,z])
        p=np.array(p);ok=~np.isnan(p[:,1]);p[:,1]=np.interp(np.arange(22),np.where(ok)[0],p[ok,1])
        for _ in range(3): p[1:-1,1]=np.minimum(p[1:-1,1],(p[:-2,1]+p[2:,1])/2)
        p[:,1]-=lift*smooth(.052,.034,np.abs(p[:,0]));L.append(p)
    P=np.array(L);n_=np.tile([0,-1.,0],P.shape[:2]+(1,));V,F,uv,nn=ribbons(P,np.full(P.shape[:2],.011),n_);m=matP('lanyard',lin(hexc('1f3566')),.6);o=mesh(name+'_lanyard',V,F,col,m,uv=uv);kd=cKDTree(Vg);W=T.wts(Vg,Fg);_,i=kd.query(V,6);T.R.skin(o,W[i].mean(1));thick(o,.0012)
    e=(P[0,-1]+P[1,-1])/2;c=e+np.array([0,-.004,-.052]);w,h_=.029,.043;y=min(e[1],min((lambda q:q[0][1] if q[0] is not None else 9)(bv.ray_cast(Vector((x,-1,c[2]+z)),Vector((0,1,0)))) for x in(-w,0,w) for z in(-h_,0,h_)))-.005-lift*.8
    I=Image.new('RGB',(464,688),(247,245,240));D_=ImageDraw.Draw(I);ft=lambda s:ImageFont.load_default(size=s);D_.rectangle((0,0,464,132),fill=(31,53,102));D_.text((232,46),'NORTH SOUTH',font=ft(44),fill=(255,255,255),anchor='mm');D_.text((232,94),'UNIVERSITY',font=ft(36),fill=(214,222,240),anchor='mm')
    D_.rounded_rectangle((132,176,332,416),12,fill=(196,208,222));D_.ellipse((190,214,274,304),fill=(118,134,156));D_.pieslice((158,312,306,500),180,360,fill=(118,134,156));D_.rectangle((132,417,332,520),fill=(247,245,240));D_.text((232,486),label,font=ft(66 if len(label)<6 else 58),fill=(28,34,48),anchor='mm');D_.rectangle((60,566,404,574),fill=(160,170,186));D_.rectangle((60,598,300,606),fill=(190,198,210))
    im=img(name+'_card',np.asarray(I)[::-1]/255.);cm=matP(name+'_card',(1,1,1),.3);t=cm.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;cm.node_tree.links.new(t.outputs[0],bsdf(cm).inputs['Base Color'])
    q=np.array([[-w,y,c[2]-h_],[w,y,c[2]-h_],[w,y,c[2]+h_],[-w,y,c[2]+h_]]);o2=mesh(name+'_card',q,[[0,1,2,3]],col,cm,smooth=False,uv=[(0,0),(1,0),(1,1),(0,1)]);thick(o2,.0014);g=np.zeros((4,len(T.R.names)));_,i=kd.query(c[None],8);g[:]=W[i[0]].mean(0) if W.shape[1]==g.shape[1] else np.pad(W[i[0]].mean(0),(0,g.shape[1]-W.shape[1]));T.R.skin(o2,g)
    cl=tube([[0,y+.001,c[2]+h_+.012],[0,y-.0005,c[2]+h_+.004],[0,y-.001,c[2]+h_-.004]],.0028,8);o3=mesh(name+'_clip',*cl,col,matP('steel',(.55,.55,.57),.3,Metallic=1.));T.R.skin(o3,g[:1].repeat(len(cl[0]),0));return [o,o2,o3]
SHOEVOX=.0045
def shoes(T,mat,sole,h=.014,high=.055,open_=False):
    B=T.B;out=[]
    for d,sx in(('L',1),('R',-1)):
        ak=T.H['foot.'+d];m=(T.V[:,2]<ak[2]+.06)&(T.V[:,0]*sx>0);off=np.where(m,.0065,0)
        V,F=T.offset(np.full(len(T.V),.0065));keep=m;V,F=cut(V,F,keep)
        # close the ankle opening
        E=np.sort(np.array([(f[i],f[(i+1)%len(f)]) for f in F for i in range(len(f))]),1);u,c=np.unique(E,axis=0,return_counts=True);bv=np.unique(u[c==1]);ce=V[bv].mean(0);a=np.argsort(np.arctan2(V[bv][:,1]-ce[1],V[bv][:,0]-ce[0]));F=F+[[int(i) for i in bv[a]]]
        V[:,2]=np.maximum(V[:,2],.006)
        V,F=remesh([(V,F)],SHOEVOX,14 if SHOEVOX<.006 else 5);V[:,2]=np.maximum(V[:,2],.008)
        top=ak[2]+(.0 if not open_ else -.02);kv=V[:,2]<top+.02*smooth(ak[1]-.02,ak[1]+.05,V[:,1])
        if open_: kv&=~((V[:,2]>.03+0*V[:,1])&(V[:,1]>ak[1]-.115)&(V[:,1]<ak[1]+.03))
        U,G=cut(V,F,kv);U=smooth_border(U,G,20);o=mesh(f'{B.spec["name"]}_shoe.{d}',U,G,T.R.o.users_collection[0],mat);thick(o,.003);out.append((o,d))
        # sole: outline extruded
        q=V[V[:,2]<.03][:,:2];c=q.mean(0);n=48;ang=np.arctan2(q[:,1]-c[1],(q[:,0]-c[0])*2.2);r=[]
        for j in range(n):
            a=-math.pi+2*math.pi*j/n;dd=np.abs((ang-a+np.pi)%(2*np.pi)-np.pi);k=q[dd<.18];r.append(k[np.linalg.norm(k-c,axis=1).argmax()])
        r=np.array(r)
        for _ in range(3): r=(np.roll(r,1,0)+2*r+np.roll(r,-1,0))/4
        r=c+(r-c)*1.05;SV=[];
        for z,sc_ in((0,.97),(.003,1),(h,1),(h+.002,.97)): SV+= [[*(c+(p-c)*sc_),z] for p in r]
        SF=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(3) for j in range(n)]+[list(range(n))[::-1],[3*n+j for j in range(n)]]
        o=mesh(f'{B.spec["name"]}_sole.{d}',np.array(SV),SF,T.R.o.users_collection[0],sole);out.append((o,d))
    return out
