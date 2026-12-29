"""Knitted version: every V stitch is real yarn geometry laid on the measured heads and on the clothes."""
import bpy,sys,math,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
rng=np.random.default_rng(8)
def lobe(ns=7,nr=5):
    v=[];f=[]
    for i in range(nr+1):
        t=i/nr;z=(t-.5)*2;r=max(.0,1-abs(z)**2.4)**.5
        for j in range(ns):a=2*math.pi*j/ns;v.append((math.cos(a)*r,math.sin(a)*r,z))
    for i in range(nr):
        for j in range(ns):f.append((i*ns+j,i*ns+(j+1)%ns,(i+1)*ns+(j+1)%ns,(i+1)*ns+j))
    return np.array(v),np.array(f)
LV,LF=lobe()
def yarnmat(name='yarn',rough=.85):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=rough;b.inputs['Sheen Weight'].default_value=.45;b.inputs['Sheen Roughness'].default_value=.4;b.inputs['Subsurface Weight'].default_value=.12;b.inputs['Subsurface Scale'].default_value=.003;b.inputs['Specular IOR Level'].default_value=.2
    a=n.nodes.new('ShaderNodeAttribute');a.attribute_name='col';n.links.new(a.outputs['Color'],b.inputs['Base Color'])
    t=n.nodes.new('ShaderNodeTexCoord');w=n.nodes.new('ShaderNodeTexNoise');w.inputs['Scale'].default_value=1500;w.inputs['Detail'].default_value=3;bp=n.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.5;bp.inputs['Distance'].default_value=.0006;n.links.new(t.outputs['Object'],w.inputs['Vector']);n.links.new(w.outputs[0],bp.inputs['Height']);n.links.new(bp.outputs[0],b.inputs['Normal']);return m
def stitches(name,P,Nr,DU,DV,w,h,col,mat,C,thick=1.):
    """P points, Nr normals, DU across, DV up (unit), w,h stitch size, col linear colours"""
    n=len(P);V=[];cc=[]
    ax_=lambda s:(lambda a:a/np.linalg.norm(a,axis=1)[:,None])(DV*.92+DU*s*.42+Nr*.10)
    jit=rng.normal(size=(n,1))*.05
    for s in(-1,1):
        ax=ax_(s);sd=np.cross(Nr,ax);sd/=np.linalg.norm(sd,axis=1)[:,None];nn=np.cross(ax,sd);c0=P+DU*s*(w*.235)+Nr*w*.06+DU*w*jit
        M=np.stack([sd*(w*.30*thick),nn*(w*.27*thick),ax*(np.maximum(h,w*.8)*.68)],1);V.append(np.einsum('kj,nji->nki',LV,M)+c0[:,None]);cc.append(np.repeat(col*np.clip(1+rng.normal(size=(n,1))*.07,.75,1.2),len(LV),0))
    V=np.concatenate(V).reshape(-1,3);k=2*n;F=(LF[None]+(np.arange(k)*len(LV))[:,None,None]).reshape(-1,4);me=bpy.data.meshes.new(name);me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype(np.float32).ravel());me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.update()
    a=me.attributes.new('col','FLOAT_COLOR','POINT');cc=np.concatenate(cc);a.data.foreach_set('color',np.c_[cc,np.ones(len(cc))].astype(np.float32).ravel());me.materials.append(mat);o=bpy.data.objects.new(name,me);C.objects.link(o);return o
def fuzz(name,P,Nr,col,L,mat_of,C,per=1.2,r=.00005):
    n=int(len(P)*per);i=rng.integers(0,len(P),n);d=Nr[i]*.55+rng.normal(size=(n,3))*.7;d/=np.linalg.norm(d,axis=1)[:,None];l=L*(.4+rng.random((n,1)));b=rng.normal(size=(n,3))*.5
    S=np.stack([P[i],P[i]+d*l*.5+b*l*.12,P[i]+d*l+b*l*.5],1);c=bpy.data.hair_curves.new(name);c.add_curves([3]*n);c.points.foreach_set('position',S.astype(np.float32).ravel());c.points.foreach_set('radius',np.full(3*n,r,np.float32));a=c.attributes.new('col','FLOAT_COLOR','CURVE');a.data.foreach_set('color',np.c_[col[i],np.ones(n)].astype(np.float32).ravel());c.materials.append(mat_of);o=bpy.data.objects.new(name,c);C.objects.link(o);return o
def onuv(o,st,scale=1.):
    """a stitch grid in the garment's own uv (metres) -> points, normals, axes, face index, uv"""
    me=o.data;me.calc_loop_triangles();n=len(me.loop_triangles);T=np.empty(n*3,int);me.loop_triangles.foreach_get('vertices',T);Lp=np.empty(n*3,int);me.loop_triangles.foreach_get('loops',Lp);uv=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)[Lp].reshape(n,3,2)*scale;V=np.array([o.matrix_world@v.co for v in me.vertices]);X=V[T].reshape(n,3,3)
    st_u,st_v=st;R=[[] for _ in range(6)]
    # where the pattern has no room (armholes, seams) measure on the cloth itself
    cr=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]);A3=np.linalg.norm(cr,axis=1);e=uv[:,1]-uv[:,0];g=uv[:,2]-uv[:,0];A2=np.abs(e[:,0]*g[:,1]-e[:,1]*g[:,0]);bad=(A2<A3*.45)|(A2>A3*2.6)
    Nn=cr/(A3[:,None]+1e-12);c0=X.reshape(-1,3).mean(0);side=np.sign(X.mean(1)[:,0]-c0[0]);ax=np.stack([side*-.45,-.15+0*side,.9+0*side],1);dv0=ax-Nn*(ax*Nn).sum(1)[:,None];dv0/=np.linalg.norm(dv0,axis=1)[:,None]+1e-9;du0=np.cross(dv0,Nn)
    pu=np.stack([np.einsum('nij,nj->ni',X-c0,du0),np.einsum('nij,nj->ni',X-c0,dv0)],2);uv=np.where(bad[:,None,None],pu,uv);print('patched',bad.sum(),'of',n)
    for k in range(n):
        a,b,c=uv[k];lo=uv[k].min(0);hi=uv[k].max(0);j0=math.ceil(lo[1]/st_v-.5);j1=math.floor(hi[1]/st_v-.5);d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(d)<1e-12:continue
        e1=X[k,1]-X[k,0];e2=X[k,2]-X[k,0]
        for j in range(j0,j1+1):
            of=.0;y=(j+.5)*st_v
            for i in range(math.ceil(lo[0]/st_u-.5-of),math.floor(hi[0]/st_u-.5-of)+1):
                x=(i+.5+of)*st_u;p=((x-a[0])*(c[1]-a[1])-(y-a[1])*(c[0]-a[0]))/d;q=((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]))/d
                if p<0 or q<0 or p+q>1:continue
                du=(e1*(c[1]-a[1])-e2*(b[1]-a[1]))/d;dv=(-e1*(c[0]-a[0])+e2*(b[0]-a[0]))/d;N=np.cross(e1,e2);R[0].append(X[k,0]+p*e1+q*e2);R[1].append(N);R[2].append(du);R[3].append(dv);R[4].append((x,y));R[5].append(k)
    R=[np.array(r) for r in R];ln=lambda v:v/(np.linalg.norm(v,axis=1)[:,None]+1e-12);return R[0],ln(R[1]),ln(R[2]),ln(R[3]),R[4],np.linalg.norm(R[2],axis=1)*st_u,np.linalg.norm(R[3],axis=1)*st_v
def yarn(name,G,r,col,C,mat=None,ply=2,vary=.12):
    """strands of twisted yarn, G in metres: list of (n,3)"""
    out=[];cs=[]
    for g in G:
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(g,axis=0),axis=1))];n=max(6,int(d[-1]/(r*1.3)));t=np.linspace(0,d[-1],n);q=np.stack([np.interp(t,d,g[:,k]) for k in range(3)],1)
        for _ in range(2):q[1:-1]=.25*q[:-2]+.5*q[1:-1]+.25*q[2:]
        T=np.gradient(q,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;A=np.cross(T,[.13,.31,.94]);A/=np.linalg.norm(A,axis=1)[:,None]+1e-9;B=np.cross(T,A);p0=rng.random()*6.3;k=1+rng.normal()*vary
        for j in range(ply):a=t/(r*2.6)+p0+2*np.pi*j/ply;out.append(q+(A*np.cos(a)[:,None]+B*np.sin(a)[:,None])*r*.52);cs.append(np.array(col)*max(.5,k))
    c=bpy.data.hair_curves.new(name);c.add_curves([len(p) for p in out]);c.points.foreach_set('position',np.concatenate(out).astype(np.float32).ravel());c.points.foreach_set('radius',np.full(sum(len(p) for p in out),r*.60,np.float32));a=c.attributes.new('col','FLOAT_COLOR','CURVE');a.data.foreach_set('color',np.c_[np.array(cs),np.ones(len(cs))].astype(np.float32).ravel());c.materials.append(mat or bpy.data.materials['yarn']);o=bpy.data.objects.new(name,c);C.objects.link(o);return o
