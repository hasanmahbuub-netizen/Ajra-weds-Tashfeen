import bpy,sys,math,numpy as np
sys.path.insert(0,'/tmp/d')
from base import *;import hair as H;from hair import curves,children,resample
from paint import uvp,BR,BL,LIPO
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import warnings;warnings.filterwarnings('ignore')
rng=np.random.default_rng(5);SC=.01
def nodes(n):
    m=bpy.data.materials.new(n);m.use_nodes=True;return m,m.node_tree,m.node_tree.nodes['Principled BSDF']
def skinmat(who):
    m,t,p=nodes('skin_'+who);im=t.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(f'/tmp/d/skin_{who}.png');t.links.new(im.outputs[0],p.inputs['Base Color'])
    p.inputs['Roughness'].default_value=.55;p.inputs['Subsurface Weight'].default_value=.35;p.inputs['Subsurface Radius'].default_value=(1,.35,.2);p.inputs['Subsurface Scale'].default_value=.012;p.inputs['Specular IOR Level'].default_value=.4
    n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=900;bu=t.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.06;bu.inputs['Distance'].default_value=.0005;t.links.new(n.outputs[0],bu.inputs['Height']);t.links.new(bu.outputs[0],p.inputs['Normal']);return m
def plain(n,c,r=.5,**k):
    m,t,p=nodes(n);p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r
    for a,v in k.items():p.inputs[a.replace('_',' ')].default_value=v
    return m
def hairmat(n,dark,light,mix=.5,rough=.34):
    m,t,p=nodes(n);t.nodes.remove(p);h=t.nodes.new('ShaderNodeBsdfHairPrincipled');h.parametrization='COLOR';h.inputs['Roughness'].default_value=rough;h.inputs['Radial Roughness'].default_value=.5
    a=t.nodes.new('ShaderNodeAttribute');a.attribute_name='along';r=t.nodes.new('ShaderNodeAttribute');r.attribute_name='rnd'
    mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(*dark,1);mx.inputs[7].default_value=(*light,1)
    ma=t.nodes.new('ShaderNodeMath');ma.operation='MULTIPLY_ADD';ma.inputs[1].default_value=mix;ad=t.nodes.new('ShaderNodeMath');ad.operation='MULTIPLY';ad.inputs[1].default_value=.25;t.links.new(r.outputs['Fac'],ad.inputs[0]);t.links.new(a.outputs['Fac'],ma.inputs[0]);t.links.new(ad.outputs[0],ma.inputs[2]);t.links.new(ma.outputs[0],mx.inputs[0]);t.links.new(mx.outputs[2],h.inputs['Color'])
    t.links.new(h.outputs[0],t.nodes['Material Output'].inputs[0]);return m
def eyemat(n):
    """painted eye: warm white, dark brown iris with lighter lower half, soft limbus, wet surface"""
    m,t,p=nodes(n);a=t.nodes.new('ShaderNodeAttribute');a.attribute_name='ang';r=t.nodes.new('ShaderNodeValToRGB');cr=r.color_ramp
    st=[(0,(.003,.002,.002)),(.20,(.003,.002,.002)),(.235,(.025,.009,.004)),(.46,(.030,.011,.005)),(.54,(.010,.005,.003)),(.575,(.014,.008,.006)),(.63,(.60,.54,.50)),(1,(.70,.62,.58))]
    while len(cr.elements)<len(st):cr.elements.new(.5)
    for e,(x,c) in zip(cr.elements,st):e.position=x;e.color=(*c,1)
    t.links.new(a.outputs['Fac'],r.inputs[0]);t.links.new(r.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.35;p.inputs['Coat Weight'].default_value=1;p.inputs['Coat Roughness'].default_value=.03;return m
def mesh(name,V,F,mats,coll,mi=None,uv=None,sub=0,parent=None):
    me=bpy.data.meshes.new(name);me.from_pydata((np.asarray(V)*SC).tolist(),[],[list(map(int,f)) for f in F]);[me.materials.append(m) for m in mats];me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if mi is not None:me.polygons.foreach_set('material_index',mi)
    if uv is not None:l=me.uv_layers.new(name='uv');l.data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    o=bpy.data.objects.new(name,me);coll.objects.link(o);o.parent=parent
    if sub:s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
    return o
def sub(V,lo,hi,fl,fh):
    f=[[k-lo for k in q if k>=0] for q in F[fl:fh+1]];return V[lo:hi+1],f
def head(who,coll,neckcut=-19.4):
    V=headverts(who);M={}
    root=bpy.data.objects.new('HEAD_'+who,None);coll.objects.link(root)
    fs=[(f,t) for f,t in zip(F[:14034],T[:14034])];ff=[[k for k in f if k>=0] for f,_ in fs];uv=[VT[k] for f,t in fs for a,k in zip(f,t) if a>=0]
    mi=[1 if 11144<=i<=13225 else 0 for i in range(14034)]
    o=mesh('skin_'+who,V[:14062],ff,[skinmat(who),plain('mouth',(.12,.02,.02),.4)],coll,mi=mi,uv=uv,sub=1,parent=root)
    v,f=sub(V,17039,21450,17006,21495);mesh('teeth_'+who,v,f,[plain('teeth',(.78,.72,.64),.25,Subsurface_Weight=.2,Subsurface_Scale=.003)],coll,parent=root)
    v,f=sub(V,14062,17038,14034,17005);mesh('gums_'+who,v,f,[plain('gums',(.32,.07,.07),.35)],coll,parent=root)
    eyes=[]
    for s,(lo,fl) in enumerate(((21451,21496),(23021,23094))):
        v=V[lo:lo+770].copy();f=[[k-lo for k in q if k>=0] for q in F[fl:fl+800]];c=V[lo:lo+1570].mean(0);ir=V[lo+770:lo+1570].mean(0);g=ir-c;g/=np.linalg.norm(g)
        tgt=np.array([0 ,-1.,0]);d=v-c;ang=np.arccos(np.clip((d@g)/np.linalg.norm(d,axis=1),-1,1));o=mesh(f'eye{s}_{who}',v,f,[eyemat('eye_'+who)],coll,sub=1,parent=root);a=o.data.attributes.new('ang','FLOAT','POINT');a.data.foreach_set('value',ang.astype(np.float32));eyes.append(c)
    lash=plain('lash_'+who,(.012,.008,.007),.6)
    M.update(V=V,root=root,eyes=eyes)
    bv=BVHTree.FromPolygons(V[:11248].tolist(),ff[:11144]);M['bv']=bv
    # a smooth hull without ears, so hair falls cleanly
    import bmesh
    bm=bmesh.new();[bm.verts.new(p) for p in V[:11248] if p[2]>-9.5 and abs(p[0])<8.9 and not(abs(p[0])>7.6 and -1.5<p[1]<5 and p[2]<4)];r=bmesh.ops.convex_hull(bm,input=bm.verts[:]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bmesh.ops.triangulate(bm,faces=bm.faces[:]);M['hull']=BVHTree.FromBMesh(bm)
    # lashes: real little hairs along the rim
    for sd,e in((-1,[33,246,161,160,159,158,157,173,133]),(1,[263,466,388,387,386,385,384,398,362])):
        P=V[idx[e]]+[0,-.03,-.02];d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];d/=d[-1];n=120 if who=='ajra' else 90;L=.42 if who=='ajra' else .38;t=.17+np.sort(rng.random(n))*.72;R=np.stack([np.interp(t,d,P[:,k]) for k in range(3)],1);xs=np.sign(R[:,0].mean())
        out=np.stack([xs*(.75-1.15*t),-1.0+0*t,.35+.25*np.sin(t*3)],1);out/=np.linalg.norm(out,axis=1)[:,None];l=L*(.55+.55*np.sin(np.clip(1-t,0,1)*2.4)**1)*(.8+.3*rng.random(n));q=np.linspace(0,1,7)[None,:,None]
        S=R[:,None]+out[:,None]*q*l[:,None,None]+np.array([0,-.05,.75])*(q**2)*l[:,None,None]*.6+rng.normal(size=(n,1,3))*.03*q;curves('lash',S,lash,.013,.1,coll=coll,parent=root)
    # brows
    hm=hairmat('brow_'+who,(.012,.007,.005),(.022,.013,.009),.2,.5)
    for sd,B in((-1,BR),(1,BL)):
        up=V[idx[B[:5]]].copy();dn=V[idx[B[5:][::-1]]].copy()
        if who=='ajra':up[:,2]-=np.array([.05,.34,.58,.50,.25]);dn[:,2]-=np.array([.05,.34,.58,.50,.28])

        if who=='tash':up[:,2]+=.12;dn[:,2]+=.12
        n=950 if who=='ajra' else 900;u=rng.random(n);w=rng.random(n);g=lambda P,u:np.stack([np.interp(u,np.linspace(0,1,5),P[:,k]) for k in range(3)],1);th=1.3 if who=='ajra' else 1.1
        a_=g(up,u);b_=g(dn,u);w2=(w-.5)*th+.5;R=a_*(1-w2[:,None])+b_*w2[:,None]
        T_=g(up,np.clip(u-.05,0,1))-g(up,np.clip(u+.05,0,1));T_/=np.linalg.norm(T_,axis=1)[:,None]
        lift=(w2*.9+u*.35)[:,None]*np.array([0,0,1.]);D=T_+lift*np.where(u>.6,1,.55)[:,None];D/=np.linalg.norm(D,axis=1)[:,None];l=(.55+.35*rng.random(n))*np.where(u<.12,.6,1)
        S=np.zeros((n,6,3))
        for i in range(n):
            for j in range(6):
                p=R[i]+D[i]*l[i]*j/5;h=bv.find_nearest(Vector(p));S[i,j]=np.array(h[0])+np.array(h[1])*(.02+.10*math.sin(j/5*2.2))
        curves('brow',S,hm,.0095,.2,coll=coll,parent=root)
    return M
