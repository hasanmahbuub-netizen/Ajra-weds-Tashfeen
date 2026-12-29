import bpy,numpy as np,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mh import *
from scipy.spatial import cKDTree
def N(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def hexc(h): 
    c=np.array([int(h[i:i+2],16) for i in(0,2,4)])/255; return c
def lin(c): c=np.asarray(c,float); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def link(o,col): col.objects.link(o);return o
def mesh(name,V,F,col,mat=None,smooth=True,uv=None):
    me=bpy.data.meshes.new(name);me.from_pydata(np.asarray(V).tolist(),[],F if isinstance(F,list) else F.tolist())
    if uv is not None:
        l=me.uv_layers.new(name='UVMap');l.data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons));me.update()
    if mat:
        for m in (mat if isinstance(mat,list) else [mat]): me.materials.append(m)
    return link(bpy.data.objects.new(name,me),col)
def matP(name,color=(.8,.8,.8),rough=.6,**k):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name)
    if not m.node_tree: m.use_nodes=True
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*color[:3],1);b.inputs['Roughness'].default_value=rough
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def img(name,arr,cs='sRGB'):
    h,w=arr.shape[:2];im=bpy.data.images.new(name,w,h,alpha=False);im.colorspace_settings.name=cs
    a=np.ones((h,w,4),np.float32);a[...,:3]=arr if arr.ndim==3 else arr[...,None];im.pixels.foreach_set(a.ravel());im.update();im.pack();return im
def vnoise(P,f,seed=0):
    # cheap value noise on 3d points
    r=np.random.RandomState(seed).rand(64,64,64);q=P*f+100;i=np.floor(q).astype(int);t=q-i;t=t*t*(3-2*t);o=0
    for dx in(0,1):
        for dy in(0,1):
            for dz in(0,1):
                w=(t[...,0] if dx else 1-t[...,0])*(t[...,1] if dy else 1-t[...,1])*(t[...,2] if dz else 1-t[...,2])
                o=o+w*r[(i[...,0]+dx)&63,(i[...,1]+dy)&63,(i[...,2]+dz)&63]
    return o
def rasterise(uv,F,attrs,S):
    """uv per-corner tri list (n,3,2), attrs (n,3,k) -> image (S,S,k), mask"""
    out=np.zeros((S,S,attrs.shape[2]),np.float32);mask=np.zeros((S,S),bool)
    for t in range(len(uv)):
        a=uv[t]*S-.5;lo=np.floor(a.min(0)-1).astype(int).clip(0,S-1);hi=np.ceil(a.max(0)+1).astype(int).clip(0,S-1)
        X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1))
        d=(a[1,0]-a[0,0])*(a[2,1]-a[0,1])-(a[2,0]-a[0,0])*(a[1,1]-a[0,1])
        if abs(d)<1e-9: continue
        w1=((X-a[0,0])*(a[2,1]-a[0,1])-(a[2,0]-a[0,0])*(Y-a[0,1]))/d
        w2=((a[1,0]-a[0,0])*(Y-a[0,1])-(X-a[0,0])*(a[1,1]-a[0,1]))/d;w0=1-w1-w2
        e=-.6/max(1,min(np.ptp(a[:,0]),np.ptp(a[:,1])))
        m=(w0>=e)&(w1>=e)&(w2>=e)
        if not m.any(): continue
        out[Y[m],X[m]]=w0[m][:,None]*attrs[t,0]+w1[m][:,None]*attrs[t,1]+w2[m][:,None]*attrs[t,2];mask[Y[m],X[m]]=True
    return out,mask
def dilate(im,mask,n=8):
    for _ in range(n):
        for ax,s in((0,1),(0,-1),(1,1),(1,-1)):
            r=np.roll(im,s,ax);m=np.roll(mask,s,ax)&~mask;im[m]=r[m];mask=mask|m
    return im

class Head:
    def __init__(s,B,col,keys):
        s.B=B;s.col=col;s.name=B.spec['name'];s.K={k:B.key(p) for k,p in keys.items()}
        V=B.V;ids,f,_=B.faces('body');s.bids=ids
        s.bvh=BVHTree.FromPolygons(V[ids].tolist(),f);s.kd=KDTree(len(ids))
        for i,j in enumerate(ids): s.kd.insert(V[j],i)
        s.kd.balance()
        H=V[ids][V[ids][:,2]>B.eye[2]];s.top=H[:,2].max();s.hw=np.percentile(np.abs(H[H[:,2]>B.eye[2]+.03][:,0]),99);s.Re=B.eyer;s.R=B.eyer*B.spec.get('eref',B.spec['eyes'])/B.spec['eyes']
        s.hc=np.array([0,(H[:,1].min()+H[:,1].max())/2+.004,B.eye[2]+.012])
    def near(s,p): c,n,i,d=s.bvh.find_nearest(Vector(p));return np.array(c),np.array(n),i,d
    def snap_front(s,x,z,off=0):
        h=s.bvh.ray_cast(Vector((x,-1,z)),Vector((0,1,0)));return np.array(h[0])+np.array(h[1])*off,np.array(h[1])
    def addkeys(s,o,mult=1):
        """shape keys for an attached object, displacement from the nearest skin vertices"""
        P=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',P);P=P.reshape(-1,3)
        o.shape_key_add(name='Basis');ii=[];ww=[]
        for p in P:
            r=s.kd.find_n(Vector(p),4);d=np.array([x[2] for x in r])+1e-5;w=1/d**2;ii.append([s.bids[x[1]] for x in r]);ww.append(w/w.sum())
        ii=np.array(ii);ww=np.array(ww)
        for k,Vk in s.K.items():
            D=((Vk-s.B.V)[ii]*ww[...,None]).sum(1)*mult
            if np.abs(D).max()<1e-5: continue
            sk=o.shape_key_add(name=k);sk.data.foreach_set('co',(P+D).ravel())
    def lashkeys(s,o,A):
        """lashes ride on the lid edge: the whole lash moves with its root and tips down as the lid closes"""
        B=s.B;P=A.reshape(-1,A.shape[-2],3);n,k,_=P.shape;q=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',q);q=q.reshape(-1,3);o.shape_key_add(name='Basis');rp=P[:,0];ids=np.concatenate([np.array(B.idx[x])[s.lashroot(B.V[B.idx[x]])] for x in('helper-l-eyelashes-1','helper-l-eyelashes-2')])
        m=rp*[1,1,1];m[:,0]=np.abs(m[:,0]);d,i=cKDTree(B.V[ids]).query(m,6);w=1/(d+1e-4)**2;w/=w.sum(1,keepdims=True)
        # which strand each ribbon vertex belongs to: ribbons are stored strand by strand
        per=len(q)//n;si=np.arange(len(q))//per
        for nm,Vk in s.K.items():
            D=((Vk-B.V)[ids][i]*w[...,None]).sum(1)
            if np.abs(D).max()<1e-5: continue
            D=D*np.stack([np.sign(rp[:,0]),np.ones(n),np.ones(n)],1);a=np.clip(-D[:,2]/s.Re,-.3,1.5)*np.radians(62);r=q-rp[si];c,sn=np.cos(a[si]),np.sin(a[si]);y=r[:,1]*c+r[:,2]*sn*1;z=-(-r[:,1])*sn*1+r[:,2]*c
            sk=o.shape_key_add(name=nm);sk.data.foreach_set('co',(rp[si]+D[si]+np.stack([r[:,0],y,z],1)).ravel())
    def paint(s,S,c):
        B=s.B;ids,f,ft=B.faces('body')
        lipm=np.zeros(19158)
        for n in('mouth/mouth-upperlip-volume-incr','mouth/mouth-lowerlip-volume-incr'): 
            d=np.linalg.norm(tgt(n),axis=1);lipm=np.maximum(lipm,d/d.max())
        # tri list only for face + neck + ears; others flat skin
        tri=[];tu=[]
        for a,t in zip(f,ft):
            for q in((0,1,2),(0,2,3)) if len(a)==4 else((0,1,2),): tri.append([ids[a[i]] for i in q]);tu.append([t[i] for i in q])
        tri=np.array(tri);tu=np.array(tu);keep=B.V[tri][:,:,2].min(1)>B.neckp[2]*B.scale+B.off-.25*0
        z=B.V[tri][:,:,2].mean(1);keep=z>B.eye[2]-.40
        A=np.concatenate([B.V[tri[keep]],lipm[tri[keep]][...,None]],2)
        im,m=rasterise(B.T[tu[keep]],None,A,S)
        P=im[...,:3];lip=im[...,3];R=s.R;Re=s.Re;E=B.eye
        col=np.ones((S,S,3),np.float32)*c['skin']
        if True:
            q=P.copy();ax=np.abs(q[...,0])
            def g(x,z_,rx,rz): return np.exp(-(((ax-x)/rx)**2+((q[...,2]-z_)/rz)**2))
            front=smooth(-.02,-.06,-0+(q[...,1]-s.hc[1]))
            def mix(a,cc,w): return a+(np.asarray(cc,np.float32)-a)*np.clip(w,0,1)[...,None]
            nz=s.nose;mz=s.mouth
            col=mix(col,c['warm'],.55*g(E[0]*1.45,E[2]-R*2.0,R*1.5,R*1.1)*front*c.get('blush',1))
            col=mix(col,c['warm'],.30*g(0,nz[2],R*.5,R*.4)*front)
            col=mix(col,c['dark'],.13*g(E[0],E[2]-Re*1.15,Re*1.1,Re*.35)*front)
            col=mix(col,c['dark'],.30*g(E[0]*1.02,E[2]+Re*.85,Re*1.15,Re*.38)*front*c.get('lid',1))
            # soft painted shading: sides of the nose, wings, under the tip, below the lower lip, temples, jaw
            sh=.26*g(E[0]*.42,(E[2]+nz[2])/2,R*.24,R*.95)+.34*g(R*.72,nz[2]-R*.02,R*.16,R*.30)+.30*g(0,nz[2]-R*.42,R*.60,R*.15)+.22*g(0,mz[2]-R*.62,R*.62,R*.16)+.18*g(R*1.55,(nz[2]+mz[2])/2-R*.1,R*.20,R*.55)+.20*g(E[0]*2.25,E[2]+R*.7,R*.7,R*1.4)
            col=mix(col,c['dark'],sh*front*c.get('shade',1));hi=.20*g(0,(E[2]+nz[2])/2,R*.17,R*1.0)+.20*g(0,nz[2]+R*.10,R*.26,R*.18)+.14*g(E[0]*1.3,E[2]-R*1.45,R*.9,R*.45)+.10*g(0,E[2]+R*1.9,R*1.4,R*.8);col=mix(col,np.minimum(1,c['skin']*1.22+.03),hi*front)
            ear=smooth(s.hc[0]+.07,.09,ax);col=mix(col,c['warm'],.25*ear)
            col=mix(col,c['dark'],.35*smooth(E[2]-R*4.6,E[2]-R*7.5,q[...,2])*smooth(E[2]-R*13,E[2]-R*9,q[...,2]))
            if 'stubble' in c:
                n=.35+.65*(vnoise(P,1500,3)*.75+vnoise(P,250,4)*.25)
                mo=np.exp(-((q[...,2]-(s.mline(0)+s.liph[0]+R*.24-.10*ax))/(R*.20))**2)*smooth(R*2.0,R*1.1,ax)*(.55+.45*smooth(0,R*.35,ax))
                ch=smooth(mz[2]-R*.75,mz[2]-R*1.3,q[...,2])*smooth(R*2.6,R*.8,ax)
                jaw=smooth(mz[2]+R*.2,mz[2]-R*1.2,q[...,2])*smooth(E[2]-R*6.5,E[2]-R*5.2,q[...,2])*.35
                col=mix(col,c['stubble'],np.clip(.42*mo+.34*ch+.62*jaw,0,.8)*smooth(.0,.75,n)*front)
            dz=q[...,2]-s.mline(ax);u=np.clip(ax/s.lipx,0,1);hu=s.liph[0]*(1-u**1.7)*(1-.22*np.exp(-(u/.16)**2));hl=s.liph[1]*np.clip(1-u**2.2,0,1)**.8;e_=R*.05
            l=np.where(dz>0,smooth(hu+e_,hu-e_,dz),smooth(hl+e_,hl-e_,-dz))*(u<.999)*front;lc=np.asarray(c['lip'])*(1-.30*smooth(0,-R*.5,dz)*smooth(-R*.6,-R*.3,dz))[...,None]*(1+.22*np.exp(-((dz+hl*.5)/(R*.13))**2)*np.exp(-(u/.5)**2))[...,None];col=mix(col,lc,l*c['lipw'])
            col=mix(col,np.array(c['lip'])*.45,np.exp(-(np.abs(q[...,2]-s.mline(ax))/(R*.035))**2)*l*.55)
            ib=(ax<s.lipx*1.2)&(np.abs(q[...,2]-s.mouth[2])<.030)&(q[...,1]<s.mouth[1]+.09)&m;yx=np.argwhere(ib);fy=np.array([(s.bvh.ray_cast(Vector((float(a),-1.,float(b))),Vector((0,1,0)))[0] or Vector((0,9,0))).y for a,b in P[ib][:,[0,2]]]);dp=P[ib][:,1]-fy;ib[:]=False;ib[tuple(yx[dp>.0055].T)]=True;col=np.where(ib[...,None],np.array([.30,.085,.08]),col);s.ib=int(ib.sum())
            # lash line
            lv=np.concatenate([B.V[B.idx[k]] for k in('helper-l-eyelashes-1','helper-l-eyelashes-2')]);
            sel=m&(np.linalg.norm((np.abs(P*[1,0,0])+P*[0,1,1])-E,axis=-1)<Re*2.2)
            Q=P[sel].copy();Q[:,0]=np.abs(Q[:,0]);root=[]
            for k in('helper-l-eyelashes-1','helper-l-eyelashes-2'):
                a=B.V[B.idx[k]];a=a[s.lashroot(a)];xs=np.linspace(a[:,0].min(),a[:,0].max(),12);cv=np.array([a[np.abs(a[:,0]-x).argsort()[:3]].mean(0) for x in xs]);t=np.linspace(0,11,90);root.append(np.stack([np.interp(t,np.arange(12),cv[:,i]) for i in range(3)],1))
            root=np.concatenate(root)
            d=np.min(np.linalg.norm(Q[:,None]-root[None],axis=2),1);col[sel]=mix(col[sel],c['line'],.9*smooth(Re*.20,Re*.06,d)*(1 if 1 else 0)*np.where(Q[:,2]>E[2]-Re*.1,1,c.get('lowline',.45))*(.18+.82*smooth(E[0]-Re*1.05,E[0]-Re*.25,Q[:,0])))
            if c.get('bindi'):
                b=np.hypot(ax,q[...,2]-(E[2]+R*1.5));col=mix(col,(.05,.01,.015),smooth(R*.15,R*.115,b)*front)
            # hair under-colour
            h=s.hairmask(P);col=mix(col,c['scalp'],h)
            col=col*(1+.035*(vnoise(P,160,8)-.5))[...,None]
        col[~m]=c['skin'];col=dilate(col,m.copy(),6);return img(s.name+'_skin',np.clip(col,0,1))
    def lashroot(s,lv):
        d=np.linalg.norm(lv-s.B.eye,axis=1);return d<np.percentile(d,45)
    def features(s):
        # nose tip = most forward point; mouth line from teeth/lips
        V=s.B.V[s.bids];F=V[np.abs(V[:,0])<.004];F=F[(F[:,2]<s.B.eye[2])&(F[:,2]>s.B.eye[2]-s.R*4)]
        s.nose=F[F[:,1].argmin()]
        up=np.linalg.norm(tgt('mouth/mouth-upperlip-volume-incr'),axis=1);lo=np.linalg.norm(tgt('mouth/mouth-lowerlip-volume-incr'),axis=1)
        U=s.B.V[(up>up.max()*.25)];L=s.B.V[(lo>lo.max()*.25)]
        s.mouth=(U.mean(0)+L.mean(0))/2;s.mouth[0]=0;s.lipx=np.abs(s.B.V[(up>up.max()*.13)|(lo>lo.max()*.13)][:,0]).max()*1.0
        xs=np.linspace(0,np.abs(U[:,0]).max(),7);zz=[]
        for x in xs:
            a=U[np.abs(np.abs(U[:,0])-x)<.004];b=L[np.abs(np.abs(L[:,0])-x)<.004]
            zz.append(((a[:,2].min() if len(a) else np.nan)+(b[:,2].max() if len(b) else np.nan))/2)
        zz=np.array(zz);ok=~np.isnan(zz);s.mline=lambda ax:np.interp(ax,xs[ok],zz[ok]);c0=lambda Q:Q[np.abs(Q[:,0])<s.lipx*.2][:,2];s.liph=(max(.002,c0(U).max()-zz[ok][0])*.92,max(.002,zz[ok][0]-c0(L).min())*.92);print('lips',s.lipx,s.liph)
    def hairmask(s,P):
        el,az=s.sph(P);return smooth(-1.5,3,el-s.hairline(az))
    def sph(s,P):
        d=P-s.hc;return np.degrees(np.arctan2(d[...,2],np.hypot(d[...,0],d[...,1]))),np.degrees(np.arctan2(d[...,0],-d[...,1]))

def ribbons(paths,width,nrm,closed=False):
    """paths (n,k,3), width (n,k), nrm(n,k,3) outward -> verts, faces, uv per loop, normals"""
    n,k,_=paths.shape;T=N(np.gradient(paths,axis=1));S=N(np.cross(T,nrm));O=N(np.cross(S,T))
    L=paths-S*width[...,None]/2;Rr=paths+S*width[...,None]/2
    V=np.stack([L,Rr],2).reshape(-1,3);nn=np.stack([N(O-S*.8),N(O+S*.8)],2).reshape(-1,3)
    b=(np.arange(n)[:,None]*k+np.arange(k-1)[None]).ravel()*2
    F=np.stack([b,b+1,b+3,b+2],1);t=np.tile(np.linspace(0,1,k),n);u=np.repeat(np.random.RandomState(1).rand(n),k)
    uvv=np.stack([np.stack([u,t],1),np.stack([u,t],1)],1).reshape(-1,2);return V,F,uvv[F].reshape(-1,2),nn
def strandobj(name,paths,width,nrm,col,mat):
    V,F,uv,nn=ribbons(paths,width,nrm);o=mesh(name,V,F,col,mat,uv=uv);o.data.normals_split_custom_set_from_vertices(nn.tolist());return o
def hairmat(name,c1,c2,tip,rough=.42):
    m=matP(name,c1,rough,Specular_IOR_Level=.55)
    nt=m.node_tree;b=bsdf(m);uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='UVMap';sp=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(uv.outputs[0],sp.inputs[0])
    r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(*c1,1);r.color_ramp.elements[1].color=(*c2,1);nt.links.new(sp.outputs[0],r.inputs[0])
    mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs['B'].default_value=(*tip,1) if False else (0,0,0,1)
    cs=[i for i in mx.inputs if i.type=='RGBA'];cs[1].default_value=(*tip,1);nt.links.new(r.outputs[0],cs[0])
    rr=nt.nodes.new('ShaderNodeMapRange');rr.inputs[1].default_value=.25;rr.inputs[2].default_value=1;rr.inputs[4].default_value=.75;nt.links.new(sp.outputs[1],rr.inputs[0]);nt.links.new(rr.outputs[0],mx.inputs[0])
    nt.links.new([o for o in mx.outputs if o.type=='RGBA'][0],b.inputs['Base Color']);return m
def clump(guides,gn,rad,ns,rs,width,frizz=.0,taper=lambda t:np.where(t<.25,.6+1.6*t,1-.85*((t-.25)/.75)**1.6)):
    """guides (g,k,3), gn normals, rad (g,) -> strands"""
    g,k,_=guides.shape;t=np.linspace(0,1,k);T=N(np.gradient(guides,axis=1));S=N(np.cross(T,gn));O=N(np.cross(S,T))
    a=rs.rand(g,ns)*2*np.pi;r=np.sqrt(rs.rand(g,ns));x=np.cos(a)*r;y=np.sin(a)*r*.55
    tp=taper(t)[None,None,:]*rad[:,None,None]
    tw=(rs.rand(g,ns)-.5)[...,None]*t*1.2
    X=(x[...,None]*np.cos(tw)-y[...,None]*np.sin(tw))*tp;Y=(x[...,None]*np.sin(tw)+y[...,None]*np.cos(tw))*tp
    ph=rs.rand(g,ns,1)*6.28;X=X+frizz*np.sin(t*9+ph)*t;Y=Y+frizz*np.cos(t*7+ph*2)*t
    P=guides[:,None]+S[:,None]*X[...,None]+O[:,None]*Y[...,None]
    # random length
    L=1-.18*rs.rand(g,ns);s0=.014*rs.rand(g,ns)[...,None];tt=np.clip(s0+t[None,None]*(L[...,None]-s0),0,1)*(k-1);i=np.minimum(tt.astype(int),k-2);fr=(tt-i)[...,None]
    G=np.arange(g)[:,None,None];M=np.arange(ns)[None,:,None];P=P[G,M,i]*(1-fr)+P[G,M,i+1]*fr
    P=P-O[:,None]*(.0045*np.clip(1-t/.03,0,1))[None,None,:,None]
    nn=O[:,None]+S[:,None]*(x[...,None]*.9)[...,None];nn=np.broadcast_to(nn,P.shape)
    w=width*(.75+.5*rs.rand(g,ns,1))*np.where(t<.7,1,1-.85*(t-.7)/.3)
    return P.reshape(-1,k,3),np.broadcast_to(w,P.shape[:3]).reshape(-1,k),nn.reshape(-1,k,3)
