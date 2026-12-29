"""Ajra and Tashfeen as stylised figures. All geometry is made here from distance fields and swept locks.
BUILD : python3 char.py build out.blend         (python with bpy 5.3 + scikit-image)
USE   : import char; C=char.load('couple.blend'); char.play(C['T'],'walk',start=1,loops=6,loc=(0,0,0),heading=0)
Units are metres, front is -Y, feet on z=0."""
import bpy,math,sys,os,numpy as np
from mathutils import Vector,Matrix,Quaternion
pi=math.pi
A_=lambda *a:np.array(a,np.float32)
# ------------------------------------------------------------------ distance fields
def ell(p,c,r):
    q=(p-A_(*c));r=A_(*r);k0=np.linalg.norm(q/r,axis=1);k1=np.linalg.norm(q/r**2,axis=1)+1e-9;return k0*(k0-1)/k1
def sph(p,c,r):return np.linalg.norm(p-A_(*c),axis=1)-r
def cap(p,a,b,ra,rb=None,sq=None):
    a=A_(*a);b=A_(*b);rb=ra if rb is None else rb;d=b-a;t=np.clip(((p-a)@d)/(d@d),0,1);q=p-a-t[:,None]*d
    if sq is not None:q=q*A_(*sq)
    return np.linalg.norm(q,axis=1)-(ra+(rb-ra)*t)
def box(p,c,h,r):
    q=np.abs(p-A_(*c))-A_(*h)+r;return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
def su(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def ss(a,b,k):return -su(-a,b,k)          # a minus b
def si(a,b,k):return -su(-a,-b,k)
def tube(p,pts,rs,k=0):
    d=None
    for i in range(len(pts)-1):
        e=cap(p,pts[i],pts[i+1],rs[i],rs[i+1]);d=e if d is None else np.minimum(d,e)
    return d
def sstep(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def mesh_sdf(f,lo,hi,vox,tris=None,name='m',relax=2):
    from skimage.measure import marching_cubes
    lo=np.array(lo,float);hi=np.array(hi,float);ax=[np.arange(lo[i],hi[i]+vox,vox) for i in range(3)];sh=[len(a) for a in ax]
    vol=np.empty(sh,np.float32);Y,Z=np.meshgrid(ax[1],ax[2],indexing='ij');n=max(1,int(4e5//(sh[1]*sh[2])))
    for i in range(0,sh[0],n):
        xs=ax[0][i:i+n];pp=np.stack([np.repeat(xs,Y.size),np.tile(Y.ravel(),len(xs)),np.tile(Z.ravel(),len(xs))],1).astype(np.float32);vol[i:i+n]=f(pp).reshape(len(xs),*Y.shape)
    vol=np.pad(vol,1,constant_values=1.0);v,fc,_,_=marching_cubes(vol,0);v=(v-1)*vox+lo
    # settle vertices on the true surface
    for _ in range(relax):
        p=v.astype(np.float32);d=f(p);e=vox*.5;g=np.stack([f(p+A_(*(e*np.eye(3)[i])))-f(p-A_(*(e*np.eye(3)[i]))) for i in range(3)],1);g/=np.linalg.norm(g,axis=1)[:,None]+1e-9;v=v-g*np.clip(d,-vox,vox)[:,None]*.6
    me=bpy.data.meshes.new(name);me.from_pydata(v.tolist(),[],fc[:,::-1].tolist());o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    if tris and len(fc)>tris:
        m=o.modifiers.new('d','DECIMATE');m.ratio=tris/len(fc);dg=bpy.context.evaluated_depsgraph_get();me2=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me2;me2.name=name
    me=o.data
    # outward check
    if sum(p.area*(p.normal.dot(p.center-Vector(np.mean(co(me),0)))) for p in list(me.polygons)[::7])<0:me.flip_normals()
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));rest(o);return o
def co(me):
    a=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',a);return a.reshape(-1,3)
def rest(o):
    a=o.data.attributes.get('rest') or o.data.attributes.new('rest','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',co(o.data).ravel())
def colour(o,rgb,name='tint'):
    a=o.data.attributes.get(name) or o.data.attributes.new(name,'FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[rgb,np.ones(len(rgb))].astype(np.float32).ravel())
def raw(name,V,F,mats,mi=None,uvt=None):
    me=bpy.data.meshes.new(name);me.from_pydata(np.asarray(V).tolist(),[],[list(map(int,f)) for f in F]);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    for m in mats:me.materials.append(m)
    if mi is not None:me.polygons.foreach_set('material_index',np.asarray(mi,dtype=np.int32))
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);rest(o)
    if uvt is not None:a=me.attributes.new('t','FLOAT','POINT');a.data.foreach_set('value',np.asarray(uvt,np.float32))
    return o
def smooth_path(P,n):
    P=np.asarray(P,float);m=len(P);t=np.linspace(0,m-1,n);out=[]
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]])
    for s in t:
        i=min(int(s),m-2);f=s-i;a,b,c,d=Q[i:i+4];out.append(.5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f**3))
    return np.array(out)
def sweep(paths,ns=9,close=True):
    """paths: (pts Nx3, width N, thick N, normal hint Nx3 or None, ridges, tshift). Returns V,F,t"""
    V=[];F=[];T=[];n=0
    for P,w,h,N,rd,ph in paths:
        m=len(P);tg=np.gradient(P,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None]+1e-9
        if N is None:
            X=np.cross(tg[0],[.3,.8,.5]);X/=np.linalg.norm(X);Xs=[X]
            for i in range(1,m):X=Xs[-1]-tg[i]*(Xs[-1]@tg[i]);Xs.append(X/np.linalg.norm(X))
            X=np.array(Xs);Y=np.cross(tg,X)
        else:X=np.cross(tg,N);X/=np.linalg.norm(X,axis=1)[:,None]+1e-9;Y=np.cross(X,tg)
        a=np.linspace(0,2*pi,ns,endpoint=False);r=1+rd*np.where(np.arange(ns)%2,-1,1)
        ring=(P[:,None]+X[:,None]*(np.cos(a)*r)[None,:,None]*w[:,None,None]+Y[:,None]*(np.sin(a)*r)[None,:,None]*h[:,None,None]).reshape(-1,3)
        V.append(ring);T.append(np.repeat(np.linspace(0,1,m),ns)*.999+ph*0)
        for i in range(m-1):
            for j in range(ns):F.append((n+i*ns+j,n+i*ns+(j+1)%ns,n+(i+1)*ns+(j+1)%ns,n+(i+1)*ns+j))
        F.append([n+j for j in range(ns)][::-1]);F.append([n+(m-1)*ns+j for j in range(ns)]);n+=m*ns
    return np.concatenate(V),F,np.concatenate(T)
def merge(objs,name):
    dg=None
    with bpy.context.temp_override(active_object=objs[0],object=objs[0],selected_objects=objs,selected_editable_objects=objs):bpy.ops.object.join()
    objs[0].name=name;return objs[0]
# ------------------------------------------------------------------ materials
def mat(name,col=(.8,.8,.8),rough=.6,attr=None,sheen=0,sss=0,coat=0,metal=0,spec=.5,bump=None,alpha=None,extra=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links;b=N['Principled BSDF'];I=b.inputs
    I['Base Color'].default_value=(*col,1);I['Roughness'].default_value=rough;I['Metallic'].default_value=metal;I['Specular IOR Level'].default_value=spec
    I['Sheen Weight'].default_value=sheen;I['Sheen Roughness'].default_value=.45;I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.08
    if sss:I['Subsurface Weight'].default_value=sss;I['Subsurface Radius'].default_value=(1,.35,.18);I['Subsurface Scale'].default_value=.012
    if attr:a=N.new('ShaderNodeAttribute');a.attribute_name=attr;L.new(a.outputs['Color'],I['Base Color'])
    if alpha is not None:I['Alpha'].default_value=alpha
    r=N.new('ShaderNodeAttribute');r.attribute_name='rest'
    if bump:
        kind,sc,st=bump;bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=st;bp.inputs['Distance'].default_value=.0015
        if kind=='weave':
            s=N.new('ShaderNodeVectorMath');s.operation='SCALE';s.inputs['Scale'].default_value=sc;L.new(r.outputs['Vector'],s.inputs[0]);t=N.new('ShaderNodeTexVoronoi');t.inputs['Scale'].default_value=1;L.new(s.outputs[0],t.inputs['Vector']);L.new(t.outputs['Distance'],bp.inputs['Height'])
        else:
            t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=3;L.new(r.outputs['Vector'],t.inputs['Vector']);L.new(t.outputs['Fac'],bp.inputs['Height'])
        L.new(bp.outputs['Normal'],I['Normal'])
    if extra:extra(nt,b,r)
    return m
def ramp(nt,fac,stops,interp='LINEAR'):
    r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.interpolation=interp;e=r.color_ramp.elements
    while len(e)<len(stops):e.new(.5)
    for q,(p,c) in zip(e,stops):q.position=p;q.color=(*c,1)
    nt.links.new(fac,r.inputs['Fac']);return r
def hairmat(name,root,tip,start=.35):
    def ex(nt,b,r):
        a=nt.nodes.new('ShaderNodeAttribute');a.attribute_name='t';k=ramp(nt,a.outputs['Fac'],[(0,root),(start,root),(1,tip)]);nt.links.new(k.outputs[0],b.inputs['Base Color'])
    return mat(name,root,.36,spec=.45,sheen=.12,extra=ex)
def leopard(nt,b,r):
    N=nt.nodes;L=nt.links
    ns=N.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=55;L.new(r.outputs['Vector'],ns.inputs['Vector'])
    mx=N.new('ShaderNodeVectorMath');mx.operation='MULTIPLY_ADD';mx.inputs[1].default_value=(.012,.012,.012);L.new(ns.outputs['Color'],mx.inputs[0]);L.new(r.outputs['Vector'],mx.inputs[2])
    v=N.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=44;L.new(mx.outputs[0],v.inputs['Vector'])
    n2=N.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=60;L.new(r.outputs['Vector'],n2.inputs['Vector'])
    ad=N.new('ShaderNodeMath');ad.operation='MULTIPLY_ADD';ad.inputs[1].default_value=.55;L.new(n2.outputs['Fac'],ad.inputs[0]);L.new(v.outputs['Distance'],ad.inputs[2])
    k=ramp(nt,ad.outputs[0],[(0,(.40,.27,.12)),(.40,(.40,.27,.12)),(.43,(.018,.014,.012)),(.60,(.018,.014,.012)),(.635,(.80,.72,.54)),(1,(.84,.77,.61))]);L.new(k.outputs[0],b.inputs['Base Color'])
def denim(nt,b,r):
    N=nt.nodes;L=nt.links;t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=9;L.new(r.outputs['Vector'],t.inputs['Vector'])
    k=ramp(nt,t.outputs['Fac'],[(.3,(.26,.42,.60)),(.7,(.44,.60,.75))]);L.new(k.outputs[0],b.inputs['Base Color'])
# ------------------------------------------------------------------ characters
CH=dict(
 T=dict(u=.146,hz=1.545,skin=(.46,.245,.135),lip=(.40,.145,.105),blush=.35,
   cheek=.335,jawx=.70,chin=(.30,.25,.20),chinz=-.93,nose=1.16,ear=1.22,eyeh=(.150,.105),eyew=.235,tilt=.01,mouthw=.36,open=.13,smile=.15,lipr=(.045,.055),brow=(.066,.045),
   sh=(.178,1.268),up=.235,fo=.215,hip=(.088,.80),knee=.445,ank=.085,armr=(.072,.056),glasses=True),
 A=dict(u=.140,hz=1.385,skin=(.56,.315,.185),lip=(.50,.055,.075),blush=1.0,
   cheek=.385,jawx=.68,chin=(.23,.22,.18),chinz=-.90,nose=.93,ear=.9,eyeh=(.185,.110),eyew=.262,tilt=.045,mouthw=.29,open=.05,smile=.12,lipr=(.050,.064),brow=(.042,.028),
   sh=(.146,1.115),up=.200,fo=.185,hip=(.080,.70),knee=.385,ank=.075,armr=(.060,.052),glasses=False))
AR=math.radians(38)
def joints(c):
    s=c['sh'];d=np.array([math.sin(AR),0,-math.cos(AR)]);S=np.array([s[0],.005,s[1]]);E=S+d*c['up'];W=E+(d+np.array([0,-.10,0]))/np.linalg.norm(d+np.array([0,-.10,0]))*c['fo']
    H=np.array([c['hip'][0],0,c['hip'][1]]);K=np.array([c['hip'][0]+.006,-.008,c['knee']]);N=np.array([c['hip'][0]+.010,.012,c['ank']]);return S,E,W,H,K,N
class Head:
    def __init__(s,k):
        s.c=c=CH[k];s.k=k
        s.ex=.37 if k=='T' else .375;s.ez=.0
        y=s.sy(s.ex,s.ez,s.base);s.eye=np.array([s.ex,y+.185,s.ez]);s.er=.27
        s.mz=-.60;w=c['mouthw'];xs=np.linspace(-1,1,13);s.up=[];s.lo=[]
        for q in xs:
            zu=s.upper(q*w);zl=s.lower(q*w);s.up.append((q*w,s.sy(q*w,zu,s.base),zu));s.lo.append((q*w,s.sy(q*w,zl,s.base),zl))
        s.xs=xs
    def upper(s,x):w=s.c['mouthw'];q=np.clip(x/w,-1.4,1.4);return s.mz+s.c['smile']*q*q-(.018*np.exp(-(x/.06)**2) if s.k=='A' else 0)
    def gap(s,x):q=np.clip(np.abs(x)/s.c['mouthw'],0,1);return s.c['open']*(1-q**2.2)
    def lower(s,x):return s.upper(x)-s.gap(x)
    def base(s,p):
        c=s.c;m=p.copy();m[:,0]=np.abs(m[:,0])
        d=ell(p,(0,.10,.26),(.90,.97,.90));d=su(d,ell(p,(0,-.14,-.36),(c['jawx'],.74,.70)),.30)
        d=su(d,ell(p,(0,-.56,c['chinz']),c['chin']),.26);d=su(d,sph(m,(.40,-.50,-.36),c['cheek']),.20);return d
    def sy(s,x,z,f):
        a,b=-1.6,0.
        for _ in range(26):
            y=(a+b)/2
            if f(A_(x,y,z)[None])[0]>0:a=y
            else:b=y
        return (a+b)/2
    def lens(s,m):
        c=s.c;X=m[:,0]-s.ex;Z=m[:,2]-s.ez-c['tilt']*(X/.25);w=c['eyew'];q=np.clip(np.abs(X-.0)/w,0,1);g=(1-q**2.3)
        up=c['eyeh'][0]*g;lo=-c['eyeh'][1]*(1-q**2);return np.maximum(np.maximum(Z-up,lo-Z),np.abs(X)-w)*.75
    def lips(s,p):
        c=s.c;q=np.abs(s.xs);ru=c['lipr'][0]*(1-.72*q**2.2);rl=c['lipr'][1]*(1-.80*q**2.0)
        U=[(x,y+.012,z+.55*r) for (x,y,z),r in zip(s.up,ru)];L=[(x,y+.012,z-.55*r) for (x,y,z),r in zip(s.lo,rl)]
        return np.minimum(tube(p,U,ru),tube(p,L,rl))
    def full(s,p):
        c=s.c;n=c['nose'];m=p.copy();m[:,0]=np.abs(m[:,0]);d=s.base(p)
        d=su(d,cap(p,(-.45,-.66,.34),(.45,-.66,.34),.13),.14)                                 # brow
        ny=s.sy(0,-.22,s.base)
        d=su(d,cap(p,(0,ny+.10,.10),(0,ny-.03*n,-.17),.060*n,.085*n),.12);d=su(d,ell(p,(0,ny-.045*n,-.235),(.115*n,.112*n,.095*n)),.055)
        d=su(d,ell(m,(.105*n,ny+.035,-.265),(.078*n,.085*n,.066*n)),.045);d=ss(d,ell(m,(.062*n,ny-.03*n,-.335),(.036,.045,.032)),.03)
        # eyes
        d=su(d,sph(m,s.eye,s.er+.028),.07);op=np.maximum(s.lens(m),m[:,1]-(s.eye[1]-.06));d=ss(d,op,.022)
        # ears
        e=c['ear'];q=m-A_(.90,.13,-.04);a=.42;ex=q[:,0]*math.cos(a)-q[:,1]*math.sin(a);ey=q[:,0]*math.sin(a)+q[:,1]*math.cos(a);Q=np.stack([ex,ey,q[:,2]],1)/e
        ear=np.maximum(ell(Q,(.05,.10,0),(.075,.17,.235)),-ell(Q,(.125,.10,.03),(.06,.105,.155)));ear=su(ear,ell(Q,(.07,.03,-.03),(.045,.04,.07)),.03);d=su(d,ear*e,.05)
        # mouth
        lp=s.lips(p);d=su(d,lp,.022 if s.k=='A' else .05)
        x=p[:,0];u=s.upper(x);l=s.lower(x);cut=np.maximum(np.maximum(p[:,2]-u,l-p[:,2])-.008,np.abs(x)-s.c['mouthw']-.02);cut=np.maximum(cut,p[:,1]-(s.up[6][1]+.17));cut=np.maximum(cut,p[:,1]+.2);d=ss(d,cut*.9,.016)
        for sg in(1,):d=ss(d,sph(m,(s.c['mouthw']+.045,s.up[-1][1]-.012,s.up[-1][2]+.012),.030),.05)
        # neck
        d=su(d,cap(p,(0,.16,-.70),(0,.26,-1.62),.40 if s.k=='T' else .325,.42 if s.k=='T' else .34),.16);return d
def build_head(k,arm=None):
    h=Head(k);c=h.c;u=c['u'];O=np.array([0,-.015,c['hz']])
    o=mesh_sdf(h.full,(-1.35,-1.35,-1.62),(1.35,1.2,1.25),.0185,46000,k+'_head');me=o.data;p=co(me);m=p.copy();m[:,0]=np.abs(m[:,0])
    # paint
    sk=A_(*c['skin']);C=np.tile(sk,(len(p),1));mix=lambda C,col,w:C*(1-w[:,None])+A_(*col)*w[:,None]
    C=mix(C,tuple(sk*A_(1.12,.66,.60)),c['blush']*.55*np.exp(-((m[:,0]-.50)**2/.05+(m[:,2]+.27)**2/.035))*(p[:,1]<0))
    C=mix(C,tuple(sk*A_(1.10,.72,.66)),.35*np.exp(-(p[:,0]**2+(p[:,2]+.24)**2)/.03)*(p[:,1]<-.8));C=mix(C,tuple(sk*A_(1.1,.7,.62)),.4*sstep(.86,1.0,m[:,0]))
    if k=='T':
        # light stubble: moustache, soul patch, chin
        z=p[:,2];x=m[:,0];st=np.exp(-((z-h.upper(np.minimum(x,.4))-.095-.0*x)**2)/.0028)*sstep(.42,.30,x)*.62
        st=np.maximum(st,.55*np.exp(-((z+.93)**2/.022+x**2/.075)));st=np.maximum(st,.24*sstep(-.45,-.8,z)*sstep(-1.2,-.95,z)*sstep(.1,-.2,p[:,1]));C=mix(C,(.085,.045,.032),np.clip(st,0,1)*(p[:,1]<.1))
    else:C=mix(C,tuple(sk*A_(.62,.42,.42)),.55*np.exp(-((h.lens(m)-.03)/.045)**2)*(p[:,1]<-.4)*(m[:,2]>0))
    lw=sstep(.016,.002,h.lips(p))*(p[:,1]<-.3);C=mix(C,c['lip'],lw*(1 if k=='A' else .75))
    inside=((p[:,2]<h.upper(p[:,0])+.004)&(p[:,2]>h.lower(p[:,0])-.004)&(m[:,0]<c['mouthw'])&(p[:,1]>np.interp(p[:,0],[q[0] for q in h.up],[q[1] for q in h.up])+.035)&(p[:,1]<-.2));C[inside]=A_(.10,.012,.015)
    colour(o,C);me.materials.append(mat(k+'_skin',rough=.48,attr='tint',sss=.22,sheen=.06,spec=.38,bump=('noise',900,.05)))
    # closing the mouth is one analytic warp
    me.vertices.foreach_get
    o.shape_key_add(name='Basis');x=p[:,0];z=p[:,2];up=h.upper(x);g=h.gap(x);lo=up-g;f=np.where(z>=up,0,np.where(z>lo,(up-z)/np.maximum(g,1e-4),1-sstep(0,.42,lo-z)))*(np.abs(x)<c['mouthw']+.02)*sstep(-.25,-.45,p[:,1])
    dz=f*g;dn=.055*np.exp(-((m[:,0]-c['mouthw'])**2/.03+(z-h.up[-1][2])**2/.03))*sstep(-.25,-.45,p[:,1]);K=p.copy();K[:,2]+=dz-dn;K[:,0]*=1-.07*np.exp(-((m[:,0]-c['mouthw'])**2/.03+(z-h.up[-1][2])**2/.03))
    sk1=o.shape_key_add(name='mouth_close');sk1.data.foreach_set('co',K.ravel())
    parts=[o]
    # teeth
    if c['open']>.03:
        w=c['mouthw']*1.02;V=[];F=[];n=26
        for i in range(n+1):
            xx=-w+2*w*i/n;y0=h.sy(xx,h.upper(xx),h.base)+.055;zt=float(h.upper(xx))+.05;zb=float(h.upper(xx))-(.078 if k=='T' else .04)*(1-.25*abs(xx/w)**2)-.004*abs(math.sin(i*pi/2.6))
            for a,b in((zt,0),(zb+.012,0),(zb,.012),(zb,.08)):V.append((xx,y0+b,a))
        for i in range(n):
            for j in range(3):F.append((i*4+j,i*4+j+1,i*4+j+5,i*4+j+4))
        t=raw(k+'_teeth',V,F,[mat(k+'_teeth',(.86,.82,.74),.3,coat=.3)]);parts.append(t)
    # eyes: pole looks forward
    for sg,nm in((1,'L'),(-1,'R')):
        E=h.eye*[sg,1,1];r=h.er;an=np.r_[0,np.linspace(.05,.36,7),np.linspace(.37,.62,8),.64,np.linspace(.67,2.2,12)];S_=36;V=[];C=[]
        for a in an:
            for j in range(S_):
                b=2*pi*j/S_;V.append((E[0]+r*math.sin(a)*math.cos(b),E[1]-r*math.cos(a)*(1+.03*max(0,1-a/.6)),E[2]+r*math.sin(a)*math.sin(b)))
                if a<.33:q=(.006,.004,.004)
                elif a<.60:
                    t=(a-.33)/.27;lowb=.55+.45*max(0,-math.sin(b));s=1+.22*math.sin(b*11)*t;q=tuple(np.array((.16,.062,.022))*(.45+1.5*lowb*t*(1-t)*2.2)*s)
                elif a<.655:q=(.014,.008,.007)
                else:q=(.80,.765,.735)
                C.append(q)
        F=[(i*S_+j,i*S_+(j+1)%S_,(i+1)*S_+(j+1)%S_,(i+1)*S_+j) for i in range(len(an)-1) for j in range(S_)]
        e=raw(f'{k}_eye.{nm}',V,F,[bpy.data.materials.get(k+'_eye') or mat(k+'_eye',rough=.12,attr='tint',coat=1,spec=.6)]);colour(e,np.array(C));e.data.flip_normals() if e.data.polygons[S_*6].normal.y>0 else None;parts.append(e)
        # lid that slides down for a blink; modelled closed, bone holds it open
        V=[];F=[];n,mm=20,12;R=r+.0135
        for i in range(mm+1):
            el=-.40+1.45*i/mm
            for j in range(n+1):az=-1.25+2.5*j/n;V.append((E[0]+R*math.cos(el)*math.sin(az),E[1]-R*math.cos(el)*math.cos(az),E[2]+R*math.sin(el)))
        F=[(i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j) for i in range(mm) for j in range(n)]
        l=raw(f'{k}_lid.{nm}',V,F,[bpy.data.materials[k+'_skin']]);colour(l,np.tile(sk*(A_(.86,.72,.70) if k=='A' else .9),(len(V),1)));parts.append(l)
        ed=np.array([V[j] for j in range(1,n)]);ed=E+(ed-E)*1.02;ww=.018*np.ones(len(ed))*(1.3 if k=='A' else .8);ww[[0,-1]]*=.3;v,f,t=sweep([(ed,ww,ww,None,0,0)],6);l2=raw(f'{k}_lidlash.{nm}',v,f,[LASH()]);parts.append(l2)
        # lash line on the open lid
        ws=c['eyew'];q=np.linspace(-1,1,17);X=ws*q;Z=c['eyeh'][0]*(1-np.abs(q)**2.3)+c['tilt']*(X/.25)+.004;R2=r+.030;Yv=-np.sqrt(np.maximum(R2**2-X**2-Z**2,1e-4));P=np.stack([X,Yv,Z],1)
        if k=='A':P=np.vstack([P,P[-1]+[.045,.035,.040],P[-1]+[.080,.075,.085]])
        wd=np.r_[np.linspace(.006,.024,9),np.linspace(.025,.028,8)] if k=='A' else np.r_[np.linspace(.004,.013,9),np.linspace(.013,.008,8)]
        if k=='A':wd=np.r_[wd,.016,.003]
        P=(P+h.eye)*[sg,1,1];P=smooth_path(P,30);wd=np.interp(np.linspace(0,1,30),np.linspace(0,1,len(wd)),wd);v,f,t=sweep([(P,wd,wd,None,0,0)],7);parts.append(raw(f'{k}_lash.{nm}',v,f,[LASH()]))
        # brow: overlapping short hairs that make one clean shape
        B=[];rb=np.random.default_rng(3);bz=.375 if k=='T' else .355;span=(.115,.66) if k=='T' else (.13,.64)
        nb=46
        for i in range(nb):
            t=i/(nb-1);x0=span[0]+(span[1]-span[0])*t;z0=bz+(.045*math.sin(pi*min(1,t*1.15)*.72) if k=='T' else .085*math.sin(pi*t*.80))-(.05*t**3);th=np.interp(t,[0,.12,.6,1],[.55,1,.9,.25])*c['brow'][0]
            for j in(-.75,0,.75) if k=='T' else(-.6,.55):
                a=(x0,z0+j*th*.62);L=.115*(1-.3*t);an=(1.0-.95*min(1,t*2.2)-.28*t)+rb.normal()*.10;pts=[]
                for s_ in(0,.5,1):X=a[0]+math.cos(an)*L*s_;Zz=a[1]+math.sin(an)*L*s_*.75-.012*s_;pts.append((sg*X,h.sy(X,Zz,h.surfb)-.012-.010*math.sin(pi*s_),Zz))
                B.append((smooth_path(pts,5),np.array([.010,.017,.017,.012,.002])*(c['brow'][0]/.06)**.5,np.array([.007,.012,.012,.008,.002]),None,0,0))
        v,f,t=sweep(B,5);parts.append(raw(f'{k}_brow.{nm}',v,f,[BROW()]))
    if c['glasses']:parts+=glasses(k,h)
    else:parts+=jewel(k,h)
    for q in parts:
        M=q.data;a=co(M)*u+O;M.vertices.foreach_set('co',a.astype(np.float32).ravel());rest(q)
        if M.shape_keys:
            for kb in M.shape_keys.key_blocks:
                a=np.empty(len(M.vertices)*3,np.float32);kb.data.foreach_get('co',a);kb.data.foreach_set('co',(a.reshape(-1,3)*u+O).astype(np.float32).ravel())
        M.update()
    return h,parts,O
def _sb(s,p):return su(s.base(p),cap(p,(-.45,-.66,.34),(.45,-.66,.34),.13),.14)
Head.surfb=_sb
def once(n,f):return bpy.data.materials.get(n) or f()
LASH=lambda:once('lash',lambda:mat('lash',(.010,.007,.007),.4))
BROW=lambda:once('brow',lambda:mat('brow',(.018,.012,.010),.6))
GOLD=lambda:once('gold',lambda:mat('gold',(.85,.55,.20),.25,metal=1))
def glasses(k,h):
    P=[];r=.325;y=h.eye[1]-h.er-.125;cz=h.ez-.015;cx=h.ex+.005;wrap=.10
    def ring(sg):
        a=np.linspace(0,2*pi,49);x=cx+r*np.cos(a)*1.0;z=cz+r*np.sin(a)*.97;return np.stack([sg*x,y+wrap*(x-.05)**2+.0*z,z],1),.024+.010*np.clip(np.sin(a),0,1)
    for sg in(1,-1):q,w=ring(sg);P.append((q,w,np.full(len(q),.026),np.tile([0,-1.,0],(len(q),1)),0,0))
    b=smooth_path([(-(cx-r)-.0,y,cz+.07),(-.02,y-.02,cz+.115),(.02,y-.02,cz+.115),(cx-r,y,cz+.07)],12);P.append((b,np.full(12,.024),np.full(12,.024),None,0,0))
    for sg in(1,-1):
        yy=y+wrap*(cx+r)**2;t=smooth_path([(sg*(cx+r-.01),yy,cz+.10),(sg*(cx+r+.10),yy+.05,cz+.10),(sg*.93,-.45,cz+.10),(sg*1.0,.16,cz+.10),(sg*.99,.30,cz-.02)],26);P.append((t,np.full(26,.020),np.full(26,.030),None,0,0))
    v,f,t=sweep(P,10);fr=raw(k+'_frames',v,f,[mat('frames',(.012,.011,.012),.18,coat=.6)])
    H=[]
    for sg in(1,-1):yy=y+wrap*(cx+r)**2;H.append((np.array([(sg*(cx+r-.035),yy-.030,cz+.10),(sg*(cx+r+.055),yy-.012,cz+.10)]),np.array([.017,.017]),np.array([.012,.012]),None,0,0))
    v,f,t=sweep(H,8);hg=raw(k+'_hinges',v,f,[GOLD()])
    V=[];F=[]
    for sg in(1,-1):
        n=len(V);V.append((sg*cx,y-.02,cz))
        for i in range(40):a=2*pi*i/40;x=cx+r*math.cos(a);V.append((sg*x,y+wrap*(x-.05)**2,cz+r*.97*math.sin(a)))
        F+=[(n,n+1+i,n+1+(i+1)%40) for i in range(40)]
    def ex(nt,b,r):
        N=nt.nodes;L=nt.links;tr=N.new('ShaderNodeBsdfTransparent');gl=N.new('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.03;gl.inputs['Color'].default_value=(.75,.8,1,1);fr=N.new('ShaderNodeFresnel');fr.inputs['IOR'].default_value=1.35;mx=N.new('ShaderNodeMixShader');L.new(fr.outputs[0],mx.inputs[0]);L.new(tr.outputs[0],mx.inputs[1]);L.new(gl.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],N['Material Output'].inputs['Surface'])
    m=mat('lens',extra=ex);m.surface_render_method='BLENDED';l=raw(k+'_lens',V,F,[m]);l.visible_shadow=False;return [fr,hg,l]
def jewel(k,h):
    P=[]
    for sg in(1,-1):
        a=np.linspace(0,2*pi,25);P.append((np.stack([sg*(.985+.0*a),.10+.075*np.sin(a),-.36+.085*np.cos(a)],1),np.full(25,.018),np.full(25,.018),None,0,0))
    v,f,t=sweep(P,8);o=raw(k+'_earrings',v,f,[GOLD()]);y=h.sy(.112,-.262,h.full);v,f,t=sweep([(np.array([(.118,y-.018,-.250),(.118,y+.02,-.250)]),np.full(2,.013),np.full(2,.013),None,0,0)],8);return [o,raw(k+'_nosestud',v,f,[GOLD()])]
# ------------------------------------------------------------------ hair
def hair_T(h,O,seed=5):
    rng=np.random.default_rng(seed);u=h.c['u'];skull=lambda p:ell(p,(0,.10,.26),(.90,.97,.90))
    def hl(p):# hairline: positive inside hair. front high, temples, round the ears, nape
        y=p[:,1];z=p[:,2];x=np.abs(p[:,0]);lim=np.interp(y,[-.95,-.62,-.42,-.28,-.05,.16,.34,.62,1.1],[.66,.60,.42,.02,-.02,.30,.02,-.42,-.50]);return z-lim
    capf=lambda p:si(skull(p)-.055-.075*sstep(.35,.95,p[:,2]),-hl(p)*.7,.05)
    c=mesh_sdf(capf,(-1.15,-1.1,-.6),(1.15,1.3,1.5),.03,9000,'T_haircap');M=hairmat('T_hairm',(.016,.012,.011),(.050,.033,.026),.4)
    a=c.data.attributes.new('t','FLOAT','POINT');a.data.foreach_set('value',np.full(len(c.data.vertices),.12,np.float32))
    fade=mat('T_fade',(.026,.019,.017),.75,bump=('noise',420,1.0));c.data.materials.append(fade)
    def sp(th,ph):# direction to skull point
        d=np.array([math.sin(th)*math.cos(ph),-math.cos(th)*math.cos(ph),math.sin(ph)]);return np.array([0,.10,.26])+d*[.90,.97,.90]
    L=[];gold=pi*(3-math.sqrt(5));n=0
    for i in range(420):
        zz=1-(i+.5)/420*1.15;r=math.sqrt(max(0,1-zz*zz));a=i*gold;d=np.array([r*math.cos(a),r*math.sin(a),zz]);p=np.array([0,.10,.26])+d*[.92,.99,.92]
        if hl(p[None])[0]<.05:continue
        top=sstep(.30,.72,np.array([p[2]+.16*(p[1]<-.3)]))[0]
        if p[2]<.42 and top<.12:continue
        N=d/np.linalg.norm(d)
        # flow: from a crown whorl forward and over to one side
        fl=np.array([.55*np.sign(p[0]+.12)*abs(p[0])**.5+.22,-.75 if p[1]<.45 else .7,-.15]);fl-=N*(fl@N);fl/=np.linalg.norm(fl)+1e-9;fl+=rng.normal(size=3)*.30;fl-=N*(fl@N);fl/=np.linalg.norm(fl)
        ln=(.36+.34*top)*(.85+.4*rng.random());cr=(.075+.055*rng.random())*(.55+.6*top);tn=rng.choice([-1,1])*(1.15+.65*rng.random())*(1 if top>.4 else .4);S=np.cross(N,fl);m=17;pts=[];lift=.10+.26*top
        ph=rng.random()*6.28
        for s in np.linspace(0,1,m):
            b=p+fl*ln*s*.95+N*(lift*math.sin(min(1,s*1.25)*pi*.62)-.32*top*s**2.2*.5)
            q=2*pi*tn*s+ph;e=min(1,s*3);b=b+(S*math.cos(q)+N*math.sin(q))*cr*e
            if s>.5 and p[1]<-.35:b=b+np.array([.05,-.02,-.22])*(s-.5)*2*(.6+.5*rng.random()*0)
            pts.append(b)
        pts=np.array(pts);f=skull(pts.astype(np.float32));gn=(pts-np.array([0,.10,.26]));gn/=np.linalg.norm(gn,axis=1)[:,None];pts+=gn*np.maximum(0,.075-f)[:,None]
        w0=(.088+.040*rng.random())*(.62+.42*top);t=np.linspace(0,1,m);w=w0*(np.minimum(1,.45+t*3))*np.sqrt(np.maximum(0,1-t**3.2))+.004;L.append((pts,w,w*.80,None,.13,0));n+=1
    v,f,t=sweep(L,12);lo=raw('T_locks',v,f,[M],uvt=t);out=[c,lo]
    for q in out:M_=q.data;M_.vertices.foreach_set('co',(co(M_)*u+O).astype(np.float32).ravel());rest(q);M_.update()
    return out
def hair_A(h,O,body,seed=11):
    rng=np.random.default_rng(seed);u=h.c['u'];cen=np.array([0,.10,.26]);R=np.array([.90,.97,.90])
    part=.10
    def hl(p):
        y=p[:,1];x=np.abs(p[:,0]);lim=np.interp(y,[-.95,-.70,-.52,-.36,-.10,.2,1.1],[.74,.62,.36,.02,-.35,-.75,-.80]);return p[:,2]-lim+.10*np.exp(-((p[:,0]-part)/.10)**2)*(y<-.3)
    capf=lambda p:si(ell(p,cen,R)-.085-.02*sstep(.4,1.1,p[:,2])+.05*np.exp(-((p[:,0]-part)/.030)**2)*(p[:,2]>.5)*(p[:,1]<.45),-hl(p)*.7,.05)
    c=mesh_sdf(capf,(-1.15,-1.15,-.9),(1.15,1.3,1.5),.03,9000,'A_haircap');a=c.data.attributes.new('t','FLOAT','POINT');a.data.foreach_set('value',np.zeros(len(c.data.vertices),np.float32));M=hairmat('A_hairm',(.020,.011,.010),(.115,.026,.024),.42);c.data.materials.append(M)
    L=[];bodyu=lambda P:body((P*u+O).astype(np.float32))/u
    def lock(sg,s,layer,ln,w0,wave):
        """s 0..1: 0 face frame, 1 back centre. Starts on the parting, follows the skull, then falls."""
        py=-.72+1.05*s;x0=part+sg*.015;st=np.array([x0,py,0.]);q=1-((st[0]-cen[0])/R[0])**2-((st[1]-cen[1])/R[1])**2;st[2]=cen[2]+R[2]*math.sqrt(max(.02,q))
        az=np.interp(s,[0,.18,.5,1],[-.72,-.30,.45,1.50])     # where it leaves the head: angle from the ear forward(-) to back(+)
        eq=cen+np.array([sg*math.cos(az)*R[0],math.sin(az)*R[1],-.18]);off=.10+.055*layer;pts=[]
        d0=(st-cen)/R;d1=(eq-cen)/R;d0/=np.linalg.norm(d0);d1/=np.linalg.norm(d1);om=math.acos(np.clip(d0@d1,-1,1))
        for t in np.linspace(0,1,10):d=(d0*math.sin((1-t)*om)+d1*math.sin(t*om))/math.sin(om);pts.append(cen+d*(R+off+.05*math.sin(pi*t)))
        out=np.array([sg*math.cos(az),math.sin(az),0]);e=pts[-1];side=np.array([-out[1],out[0],0]);ph=rng.random()*1.2+(0 if layer else 1.5);nn=17
        for i in range(1,nn):
            t=i/(nn-1);z=e[2]-ln*t;b=e+out*(-.14*math.sin(min(1,t*1.6)*pi)*(.8)+.02*t)+np.array([0,.0,-ln*t]);b=b+out*wave*math.sin(ph+t*7.2)*t+side*wave*1.1*math.cos(ph+t*6.4)*t
            if t>.78:b=b-out*.22*((t-.78)/.22)**2*(1 if layer else .5)+np.array([0,0,.06*((t-.78)/.22)**2])
            pts.append(b)
        P=smooth_path(np.array(pts),30);
        # rest on the shoulders and back
        for _ in range(4):
            dd=bodyu(P);ee=.02;g=np.stack([bodyu(P+ee*np.eye(3)[i])-bodyu(P-ee*np.eye(3)[i]) for i in range(3)],1);g/=np.linalg.norm(g,axis=1)[:,None]+1e-9;P=P+g*np.maximum(0,.075+.03*layer-dd)[:,None]
        P[1:-1]=.25*P[:-2]+.5*P[1:-1]+.25*P[2:]
        N=P-(cen+np.array([0,.0,0]));N[:,2]*=np.where(P[:,2]>0,1,0);N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
        t=np.linspace(0,1,30);w=w0*np.minimum(1,.35+t*3.2)*np.sqrt(np.maximum(0,1-t**5))+.004;return(P,w,w*.40+.004,N,.10,0)
    for sg in(1,-1):
        for i in range(17):L.append(lock(sg,(i+.5)/17,0,1.55+.1*rng.random(),.150,.03))
        for i in range(21):s=(i+.3+.4*rng.random())/21;L.append(lock(sg,s,1,1.62+.28*rng.random()-.25*(s<.12),.105+.035*rng.random(),.055+.03*rng.random()))
        for i in range(9):s=rng.random();L.append(lock(sg,s,1.7,1.45+.5*rng.random(),.060,.085))
        # curtain fringe: leaves the parting, sweeps to the cheekbone
        for i,(a,dl) in enumerate(((0,0),(.05,.10),(.10,.22),(.03,-.12))):
            P=smooth_path([(part+sg*.01,-.66+a,.96),(part+sg*(.20+a),-.90+a,.80),(sg*(.52+a*.7)+part*.5,-.88+a,.44),(sg*(.76+a*.6),-.72+a,.04),(sg*(.84+a*.6),-.62+a,-.34-dl),(sg*(.95+a*.5),-.52+a,-.60-dl)],26);t=np.linspace(0,1,26);w=(.085-.01*i)*np.minimum(1,.4+t*3)*np.sqrt(np.maximum(0,1-t**4))+.004;N=P-cen;N/=np.linalg.norm(N,axis=1)[:,None];L.append((P,w,w*.42,N,.10,0))
    v,f,t=sweep(L,12);lo=raw('A_locks',v,f,[M],uvt=t);out=[c,lo]
    for q in out:M_=q.data;M_.vertices.foreach_set('co',(co(M_)*u+O).astype(np.float32).ravel());rest(q);M_.update()
    return out
