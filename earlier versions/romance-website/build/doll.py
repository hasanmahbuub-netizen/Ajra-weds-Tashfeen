# Two crochet dolls: a small hero in a red mask and a white kitten with a red bow. Every stitch is real geometry.
import bpy,sys,math,random,numpy as np
from mathutils import Vector,Matrix,Euler
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;random.seed(4);rng=np.random.default_rng(4)
def yarn(name,col,rough=.85):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;b=n.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value=rough;b.inputs['Sheen Weight'].default_value=.5;b.inputs['Sheen Roughness'].default_value=.4;b.inputs['Subsurface Weight'].default_value=.08;b.inputs['Subsurface Scale'].default_value=.02
    at=n.nodes.new('ShaderNodeAttribute');at.attribute_name='v';mx=n.nodes.new('ShaderNodeHueSaturation');mx.inputs['Color'].default_value=(*col,1);mr=n.nodes.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=.80;mr.inputs['To Max'].default_value=1.12
    n.links.new(at.outputs['Fac'],mr.inputs['Value']);n.links.new(mr.outputs['Result'],mx.inputs['Value']);n.links.new(mx.outputs['Color'],b.inputs['Base Color'])
    # twisted plies
    tc=n.nodes.new('ShaderNodeTexCoord');wv=n.nodes.new('ShaderNodeTexNoise');wv.inputs['Scale'].default_value=90;bp=n.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.45;bp.inputs['Distance'].default_value=.01
    n.links.new(tc.outputs['Object'],wv.inputs['Vector']);n.links.new(wv.outputs['Fac'],bp.inputs['Height']);n.links.new(bp.outputs['Normal'],b.inputs['Normal']);return m
RED=yarn('red',(.52,.012,.018));BLUE=yarn('blue',(.022,.065,.34));WHITE=yarn('white',(.80,.76,.70));PINK=yarn('pink',(.80,.22,.32));BLACK=yarn('black',(.010,.009,.012));YEL=yarn('yellow',(.85,.46,.04));FELT=yarn('felt',(.86,.86,.84))
# one stitch lobe: a fat grain of yarn
def lobe(ns=8,nr=6):
    v=[];f=[]
    for i in range(nr+1):
        t=i/nr;z=(t-.5)*2;r=math.sqrt(max(0,1-abs(z)**2.4))
        for j in range(ns):a=2*math.pi*j/ns;v.append((math.cos(a)*r,math.sin(a)*r,z))
    for i in range(nr):
        for j in range(ns):f.append((i*ns+j,i*ns+(j+1)%ns,(i+1)*ns+(j+1)%ns,(i+1)*ns+j))
    return np.array(v),np.array(f)
LV,LF=lobe()
def crochet(name,P,mats,rows,st,col=lambda u,v:0,thick=1.0,fuzz=2.2,parent=None):
    """P(u,v) -> point; u around 0..1, v from bottom 0 to top 1. Rows of V stitches follow the surface."""
    V=[];F=[];A=[];MI=[];n=0;hairs=[];cenP=np.mean([P(u,v) for u in(0,.25,.5,.75) for v in(.2,.5,.8)],0)
    for r in range(rows):
        v=(r+.5)/rows;ring=np.array([P(u,v) for u in np.linspace(0,1,40,endpoint=False)]);per=np.linalg.norm(np.roll(ring,-1,0)-ring,axis=1).sum()
        k=max(5,int(round(per/st)));cc=(ring.mean(0)*.6+cenP*.4)
        for i in range(k):
            u=(i+.5*(r%2)+rng.normal()*.05)/k;p=np.array(P(u%1,v));e=1e-3;du=np.array(P((u+e)%1,v))-np.array(P((u-e)%1,v));dv=np.array(P(u%1,min(1,v+e)))-np.array(P(u%1,max(0,v-e)))
            du/=np.linalg.norm(du)+1e-9;dv/=np.linalg.norm(dv)+1e-9;N=np.cross(du,dv);N/=np.linalg.norm(N)+1e-9
            if N@(p-cc)<0:N=-N;du=-du
            val=min(1,max(0,.5+rng.normal()*.2));c=col(u%1,v);w=per/k
            h=np.linalg.norm(np.array(P(u%1,min(1,v+.5/rows)))-np.array(P(u%1,max(0,v-.5/rows))))
            for sgn in(-1,1):
                ax=dv*.92+du*sgn*.42+N*.10;ax/=np.linalg.norm(ax);sd=np.cross(N,ax);sd/=np.linalg.norm(sd);nn=np.cross(ax,sd)
                c0=p+du*sgn*w*.235+N*w*.06
                M=np.stack([sd*w*.285*thick,nn*w*.27*thick,ax*max(h,w*.8)*.66],0)
                V.append(LV@M+c0);F.append(LF+n);n+=len(LV);A.append(np.full(len(LV),val+rng.normal()*.05));MI.append(np.full(len(LF),c))
            if rng.random()<fuzz*.5:
                q=p+N*w*.2;d=N*.6+rng.normal(size=3)*.7;d/=np.linalg.norm(d);L=st*(.45+rng.random()*.95);b=rng.normal(size=3)*.5;hairs.append((q,q+d*L*.5+b*L*.12,q+d*L+b*L*.5,c))
    V=np.concatenate(V);F=np.concatenate(F);me=bpy.data.meshes.new(name);me.from_pydata(V.tolist(),[],F.tolist())
    me.polygons.foreach_set('material_index',np.concatenate(MI).astype(int));me.polygons.foreach_set('use_smooth',[True]*len(F));a=me.attributes.new('v','FLOAT','POINT');a.data.foreach_set('value',np.concatenate(A))
    for m in mats:me.materials.append(m)
    o=bpy.data.objects.new(name,me);S.collection.objects.link(o)
    # stuffing, so nothing shows through
    core=[];cf=[];R=14;U=28
    for r in range(R+1):
        for i in range(U):core.append(P(i/U,r/R))
    cen=np.mean(core,0);core=[tuple(cen+(np.array(x)-cen)*.955) for x in core]
    for r in range(R):
        for i in range(U):cf.append((r*U+i,r*U+(i+1)%U,(r+1)*U+(i+1)%U,(r+1)*U+i))
    cm=bpy.data.meshes.new(name+'c');cm.from_pydata(core,[],cf);cm.materials.append(mats[int(col(.5,.5))]);co=bpy.data.objects.new(name+'c',cm);S.collection.objects.link(co);co.parent=o
    for ci in set(h[3] for h in hairs):strands(name+'h',[h[:3] for h in hairs if h[3]==ci],mats[ci],st*.018).parent=o
    if parent:o.parent=parent
    return o
def strands(name,L,mat,rad,taper=False):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=rad;c.bevel_resolution=2 if rad>.004 else 0;c.resolution_u=6
    for pts in L:
        s=c.splines.new('POLY' if len(pts)>8 else 'BEZIER')
        if s.type=='POLY':
            s.points.add(len(pts)-1)
            for q,p in zip(s.points,pts):q.co=(*p,1)
        else:
            s.bezier_points.add(len(pts)-1)
            for q,p in zip(s.bezier_points,pts):q.co=tuple(p);q.handle_left_type=q.handle_right_type='AUTO'
    c.materials.append(mat);o=bpy.data.objects.new(name,c);S.collection.objects.link(o);return o
def cord(name,L,mat,rad,parent):
    """embroidery yarn: two plies wound around each other"""
    out=[]
    for pts in L:
        pts=np.array(pts,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))];n=max(12,int(d[-1]/(rad*.9)));t=np.linspace(0,d[-1],n);q=np.stack([np.interp(t,d,pts[:,k]) for k in range(3)],1)
        T=np.gradient(q,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;A=np.cross(T,[.13,.31,.94]);A/=np.linalg.norm(A,axis=1)[:,None]+1e-9;B=np.cross(T,A)
        for ph in(0,math.pi):a=t/(rad*2.4)+ph;out.append(q+(A*np.cos(a)[:,None]+B*np.sin(a)[:,None])*rad*.55)
    o=strands(name,out,mat,rad*.62);o.parent=parent;return o
def ell(rx,ry,rz,c=(0,0,0),e=2.0,flat=0):
    def P(u,v):
        a=2*math.pi*u;f=-math.pi/2+math.pi*(.02+.96*v);cf=math.cos(f);x=math.copysign(abs(math.cos(a))**(2/e),math.cos(a));y=math.copysign(abs(math.sin(a))**(2/e),math.sin(a))
        return(c[0]+rx*x*cf,c[1]+ry*y*cf,c[2]+rz*math.sin(f))
    return P
def limb(a,b,ra,rb,bend=(0,0,0)):
    a,b,bend=map(np.array,(a,b,bend));T=(b-a)/np.linalg.norm(b-a);X=np.cross(T,[.2,1,.1]);X/=np.linalg.norm(X);Y=np.cross(T,X);L=np.linalg.norm(b-a)
    def P(u,v):
        w=2*math.pi*u;r=ra+(rb-ra)*v
        z=v;cap=min(1,math.sqrt(max(0,1-(max(0,(.16-v)/.16))**2)),math.sqrt(max(0,1-(max(0,(v-.80)/.20))**2))) ;cap=max(cap,.06)
        return tuple(a+(b-a)*z+bend*math.sin(math.pi*v)+(X*math.cos(w)-Y*math.sin(w))*r*cap)
    return P
def empty(n,parent=None):
    o=bpy.data.objects.new(n,None);S.collection.objects.link(o);o.parent=parent;return o
# front of both dolls is -Y, up +Z; head radius ~ .5
def onhead(x,z,rx,ry,rz,cz,lift=.0):
    y=-ry*math.sqrt(max(0,1-(x/rx)**2-((z-cz)/rz)**2));n=Vector((x/rx**2,y/ry**2,(z-cz)/rz**2)).normalized();return tuple(Vector((x,y,z))+n*lift)
def patch(name,outline,mat,surf,parent,lift=.03,th=.03,edge=None,erad=.016):
    """felt cut to a shape and laid on the head"""
    import mathutils.geometry as mg
    o2=[Vector((x,z)) for x,z in outline];xs=[p.x for p in o2];zs=[p.y for p in o2];inner=[]
    g=.028
    from mathutils.geometry import delaunay_2d_cdt
    for x in np.arange(min(xs),max(xs),g):
        for z in np.arange(min(zs),max(zs),g):inner.append(Vector((x,z)))
    n=len(o2);v,_,f,_,_,_=delaunay_2d_cdt(o2+inner,[],[list(range(n))],1,1e-5)
    me=bpy.data.meshes.new(name);me.from_pydata([surf(p.x,p.y,lift) for p in v],[],[list(q) for q in f]);me.materials.append(mat);o=bpy.data.objects.new(name,me);S.collection.objects.link(o);o.parent=parent
    m=o.modifiers.new('s','SOLIDIFY');m.thickness=th;m.offset=0
    for p in me.polygons:p.use_smooth=True
    if edge:cord(name+'e',[[surf(p.x,p.y,lift+th*.5) for p in o2+[o2[0]]]],edge,erad,parent)
    return o
def hero():
    root=empty('hero');H=empty('heroH',root);H.location=(0,0,.98)
    R=(.56,.52,.50);sf=lambda x,z,l:onhead(x,z,*R,0,l)
    crochet('hhead',ell(*R),[RED],24,.075,parent=H)
    # web, embroidered in black: spokes from between the eyes and hanging arcs
    L=[];cx,cz=0,-.02;ns=14
    def rad(a,r):return(cx+math.sin(a)*r,cz+math.cos(a)*r)
    def full(a,r):# polar angle from the nose over the whole head
        p=np.array([math.sin(a)*math.sin(r)*R[0],-math.cos(r)*R[1],math.cos(a)*math.sin(r)*R[2]]);n=p/np.array(R)**2;n/=np.linalg.norm(n);return tuple(p+n*.028)
    for i in range(ns):
        a=2*math.pi*(i+.5)/ns;L.append([full(a,r) for r in np.linspace(.03,2.5,34)])
    for r in(.22,.46,.72,1.0,1.3,1.62,1.95,2.25):
        for i in range(ns):
            a0=2*math.pi*(i+.5)/ns;a1=a0+2*math.pi/ns;L.append([full(a0+(a1-a0)*t,r-.075*min(1,r*1.4)*math.sin(math.pi*t)) for t in np.linspace(0,1,9)])
    cord('web',L,BLACK,.0085,H)
    for s in(-1,1):
        E=[(.085,-.10),(.20,-.155),(.33,-.10),(.405,.03),(.41,.17),(.33,.145),(.20,.06),(.11,-.02)]
        # round the corners
        pts=[];n=len(E)
        for i in range(n):
            p0,p1,p2,p3=[np.array(E[(i+k-1)%n]) for k in range(4)]
            for t in np.linspace(0,1,6,endpoint=False):pts.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
        patch(f'eye{s}',[(s*x,z) for x,z in pts][::s],FELT,sf,H,.04,.03,BLACK,.024)
    B=empty('heroB',root)
    crochet('hbody',ell(.30,.25,.34,(0,0,.30)),[RED,BLUE],15,.07,col=lambda u,v:0 if v>.9 or(v>=.40 and abs(u-.75)<.17) else 1,parent=B)
    # little spider
    s=lambda x,z:onhead(x,z,.30,.25,.34,.30,.035);cord('sp',[[s(0,.47),s(0,.36)],*[[s(0,.43),s(k*.05,.43+d*.05),s(k*.085,.43+d*.10)] for k in(-1,1) for d in(-1,-.35,.4,1.1)]],BLACK,.011,B)
    crochet('hbelt',ell(.305,.255,.06,(0,0,.20)),[RED],3,.07,parent=B,fuzz=1)
    return root,H,B
def kitty():
    root=empty('kitty');H=empty('kittyH',root);H.location=(0,0,.93)
    R=(.64,.50,.47);sf=lambda x,z,l:onhead(x,z,*R,0,l)
    crochet('khead',ell(*R),[WHITE],23,.075,parent=H,fuzz=3)
    for s in(-1,1):
        ear=empty(f'ear{s}',H);ear.location=(s*.41,.0,.34);ear.rotation_euler=(0,s*.55,0)
        def P(u,v):
            a=2*math.pi*u;r=(1-v)**.72*.21+.012;return(r*math.cos(a),r*.62*math.sin(a),v*.34-.06)
        crochet(f'kear{s}',P,[WHITE],7,.07,parent=ear,fuzz=3)
    oval=lambda cx,cz,a,b:[(cx+a*math.cos(t),cz+b*math.sin(t)) for t in np.linspace(0,2*math.pi,26,endpoint=False)]
    for s in(-1,1):patch(f'ke{s}',oval(s*.30,-.05,.042,.066),BLACK,sf,H,.036,.035)
    patch('kn',oval(0,-.135,.062,.042),YEL,sf,H,.038,.045)
    W=[]
    for s in(-1,1):
        for d in(-1,0,1):
            a=sf(s*.42,-.10-d*.075,.03);b=Vector(a)+Vector((s*.30,-.02,-d*.05-.01));W.append([a,tuple((Vector(a)+b)/2+Vector((0,-.015,.012))),tuple(b)])
    cord('wh',W,BLACK,.0095,H)
    # the bow, over one ear
    bow=empty('bow',H);bow.location=(.36,-.17,.40);bow.rotation_euler=(.35,.50,.15);bow.scale=(1.28,1.28,1.28)
    for s in(-1,1):
        def P(u,v,s=s):
            a=2*math.pi*u;x=.03+v*.27;r=.05+.155*math.sin(min(1,v*1.12)*math.pi*.62);c=1 if v<.86 else math.sqrt(max(0,1-((v-.86)/.14)**2))*.97+.03;return(s*x,.55*r*c*math.sin(a)*s,r*c*math.cos(a))
        crochet(f'bw{s}',P,[RED],8,.062,parent=bow,fuzz=1.6)
    crochet('bk',ell(.075,.085,.085,(0,-.03,0)),[RED],5,.055,parent=bow,fuzz=1.6)
    B=empty('kittyB',root)
    crochet('kbody',ell(.30,.25,.33,(0,0,.29)),[PINK,WHITE],15,.07,col=lambda u,v:1 if v>.86 else 0,parent=B)
    return root,H,B
def arm(n,mats,a,b,ra,rb,bend,parent,col=lambda u,v:0):return crochet(n,limb(a,b,ra,rb,bend),mats,9,.066,col=col,parent=parent,fuzz=1.8)
