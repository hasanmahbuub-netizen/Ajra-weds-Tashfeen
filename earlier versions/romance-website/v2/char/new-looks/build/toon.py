"""Plain-faced cartoon pair. The head is one calm, sculpted form; hair is sculpted in locks. Heads built at the same scale and place as the measured ones, so rig, glasses and hair guides still fit."""
from cast1 import *
import groom,hair,base
from sdf import Vol,spline
def smat(n,c,r=.6,sss=.15,sheen=0,bump=0):
    m=plain(n,c,r,Subsurface_Weight=sss,Subsurface_Scale=.01,Sheen_Weight=sheen);p=m.node_tree.nodes['Principled BSDF'];p.inputs['Subsurface Radius'].default_value=(1,.4,.25);p.inputs['Specular IOR Level'].default_value=.3;return m
SKIN=None
def egg(who):
    """skull, soft cheeks, small chin, neat ears. No features."""
    V=Vol((-13,-14,-27),(13,14,15.5),.22);t=who=='tash'
    V.ell((0,.9,2.9),(9.5,10.4,10.3),k=6);V.ell((0,-1.4,-3.4 if not t else -3.8),(7.7 if not t else 7.9,8.2,8.6 if not t else 8.9),k=6);V.ell((0,-3.9,-7.6 if not t else -8.5),(4.6,3.8,3.6) if not t else (5.2,4.2,3.9),k=6)
    for s in(-1,1):V.ell((s*4.4,-4.7,-3.4),(3.9,3.9,3.9),k=5)
    0 and V.ell((0,-8.95,-2.6),(1.25,1.1,1.0) if not t else (1.45,1.25,1.15),k=1.9)       # the smallest hint of a nose, so the head has a front
    for s in(-1,1):V.ell((s*9.2,1.0,-1.2),(1.1,1.9,2.8),k=.8,rot=(8,s*14,s*-24));V.ell((s*10.25,.3,-1.0),(.7,1.05,1.7),k=.7,op=1,rot=(8,s*14,s*-24))
    return V.mesh(.6)
def locks(name,G,rad,mat,C,parent,h=.22,fl=.62,k=.22,cap=None,extra=1.):
    P=np.concatenate(G);lo=P.min(0)-3;hi=P.max(0)+3;V=Vol(lo,hi,h)
    if cap:
        for c,r in cap:V.ell(c,r,k=1.0)
    for g,r in zip(G,rad):
        n=len(g);t=np.linspace(0,1,n);w=r*(np.clip(.55+t*3,0,1))*(1-.80*np.clip((t-.45)/.55,0,1)**1.5);o=g-np.array([0,1.5,1.0]);o/=np.linalg.norm(o,axis=1)[:,None]+1e-9;V.tube(g,w,k=k,w=o,fl=fl)
    v,f=V.mesh(.55);print(name,len(v));return mesh(name,v,f,[mat],C,parent=parent)
def head(who,coll):
    from paint import lin
    root=bpy.data.objects.new('HEAD_'+who,None);coll.objects.link(root);v,f=egg(who);M=dict(V=headverts(who),root=root,toon=1);sk=lin((222,166,130) if who=='ajra' else (178,128,100));m=smat('toonskin_'+who,sk,.62,.22)
    # a breath of warmth on the cheeks, painted
    o=mesh('skin_'+who,v,f,[m],coll,parent=root);a=o.data.attributes.new('col','FLOAT_COLOR','POINT');ck=np.zeros(len(v))
    for s in(-1,1):ck=np.maximum(ck,np.exp(-(((v[:,0]-s*5.4)/2.7)**2+((v[:,2]+4.0)/2.0)**2))*(v[:,1]<-2))
    c=np.array(sk)[None]*(1-ck[:,None]*np.array([-.02,.17,.17])*(1. if who=='ajra' else .6));a.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype(np.float32).ravel());n=m.node_tree;q=n.nodes.new('ShaderNodeAttribute');q.attribute_name='col';n.links.new(q.outputs['Color'],n.nodes['Principled BSDF'].inputs['Base Color'])
    import face,os
    face.lay(who,o,m,(3.45,-.2) if who=='ajra' else (3.94,.62),os.environ.get('EXA' if who=='ajra' else 'EXT','smile'))
    M['bv']=BVHTree.FromPolygons(v.tolist(),f.tolist());e=np.array(M['V']);M['eyes']=[e[21451:23021].mean(0),e[23021:24591].mean(0)]
    import bmesh
    bm=bmesh.new();[bm.verts.new(p) for p in v[::9] if p[2]>-9.5 and not(abs(p[0])>8.3 and p[2]<3)];bmesh.ops.convex_hull(bm,input=bm.verts[:]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bmesh.ops.triangulate(bm,faces=bm.faces[:]);M['hull']=BVHTree.FromBMesh(bm);M['skin']=o;return M
def style(who,M,C):
    """hair, sculpted from the same guides the strands used"""
    keep=groom.curves;groom.curves=lambda *a,**k:None
    if who=='tash':gl=groom.glasses;groom.RIM=1.7;groom.DZ=-2.1;groom.RX=.42;groom.TEMPLE=False
    getattr(groom,who)(M,C);groom.curves=keep;G=M['G'];g_=np.random.default_rng(6);root=M['root']
    from paint import lin
    if who=='ajra':
        # a few broad, deliberate locks: neighbours averaged into one clean sweep
        n=len(G);pt=G[n-260:];L=[];r=[]
        for sd in(0,1):
            q=pt[sd::2]
            for j in range(0,130,13):L.append(q[j:j+13].mean(0));r.append(2.35)
        S=G[:n-260];S=S[S[:,0,1]>-1]
        from scipy.cluster.vq import kmeans2
        c,lb=kmeans2(S[:,0],26,seed=3,minit='++')
        for j in range(26):
            if (lb==j).sum()>2:L.append(S[lb==j].mean(0));r.append(2.5)
        L2=[]
        for j,g in enumerate(L):
            sg=np.sign(g[20:,0].mean());t=np.linspace(0,1,len(g))[:,None];g=g+np.array([sg,0,0])*(.9*np.sin(t*np.pi*2.1+.4*(j%3))*np.clip(t*3-1,0,1));L2.append(spline(g[::5],70))
        mat=smat('toonhair_ajra',lin((58,33,27)),.55,.0,sheen=.15);locks('hair_ajra',L2,r,mat,C,root,h=.24,fl=.50,k=.35,cap=[((0,2.1,3.3),(9.9,10.0,10.4))])
        # a small red bow, for the Hello Kitty fan
        d=np.array([.66,-.60,.60]);d/=np.linalg.norm(d);hv=BVHTree.FromObject(bpy.data.objects['hair_ajra'],bpy.context.evaluated_depsgraph_get());h=hv.ray_cast(Vector(d*.40),Vector(-d));p=np.array(h[0])/SC+d*.5;u=np.cross(d,[0,-.55,1]);u/=np.linalg.norm(u);B=Vol(p-6,p+6,.12);w=np.cross(u,d)
        for sg in(-1,1):B.cap(p+u*sg*.5,p+u*sg*2.1+w*.25,.55,1.45,k=.35,w=d,fl=.55);B.cap(p+u*sg*2.3+d*.55,p+u*sg*3.0+d*.8,.55,.3,k=.3,op=1)
        B.ell(p+d*.25,(.72,.72,.72),k=.12);v,f=B.mesh(.6);mesh('bow',v,f,[smat('bow',lin((206,32,48)),.5,0,sheen=.3)],C,parent=root)
        for ch in list(root.children):
            if ch.name.startswith('stud'):ch.hide_render=True
    else:
        mat=smat('toonhair_tash',lin((38,30,28)),.6,.0,sheen=.15);L=[];r=[]
        # straight, thick, untidy hair: long pointed locks thrown forward and across from the crown, none of them curled
        c=np.array([0,1.2,3.4]);R=np.array([9.7,10.4,10.4]);on=lambda th,ph,h:c+(R+h)*np.array([math.sin(th)*math.sin(ph),-math.sin(th)*math.cos(ph),math.cos(th)])
        def lock(th0,ph0,th1,ph1,h0,hm,h1,rr,bend=0):
            t=np.linspace(0,1,30);P=[]
            for u in t:
                th=th0+(th1-th0)*u;ph=ph0+(ph1-ph0)*u+bend*math.sin(math.pi*u);h=h0*(1-u)**2+2*hm*u*(1-u)*1.6+h1*u*u;P.append(on(th,ph,h))
            L.append(np.array(P));r.append(rr)
        D=math.radians;crown=-.25
        for layer,(n_,a0,a1,h) in enumerate(((13,18,66,.9),(12,8,56,2.0),(10,2,44,3.0))):   # under, middle, top
            for q in range(n_):
                ph=D(-118+236*(q+.5)/n_)+g_.normal()*.10;f=math.cos(ph/1.4)     # fan across the front half
                lock(D(a0+g_.normal()*4),ph*.55-.35,D(a1*(1.0 if abs(ph)<1.1 else .98)+g_.normal()*7+(6 if q%3==0 else 0)),ph+.42+g_.normal()*.13,h*.3,h+1.1+g_.random()*.7,h*.55+g_.random()*1.0,1.75+.35*g_.random(),g_.normal()*.10)
        for q in range(13):                                                          # back of the head, falling down
            ph=D(118+124*(q+.5)/13);lock(D(8),ph,D(88+g_.normal()*6),ph+g_.normal()*.15,.5,1.5,.4,2.1,g_.normal()*.1)
        for q,(ph,dh) in enumerate(((-.5,3.2),(.3,3.6),(1.0,2.9))):lock(D(14),ph-.6,D(38+6*q),ph+.5,1.2,3.4,dh+1.2,1.05,.15)   # the ones that never lie flat
        S_=M['Gs'];locks('hair_tash',L,r,mat,C,root,h=.2,fl=.55,k=.18,cap=[((0,1.7,5.6),(9.8,10.3,8.7)),((0,3.6,.6),(8.6,8.5,7.2))]);
        cp=Vol((-12,-12,-9),(12,14,16),.2);cp.ell((0,1.2,2.9),(9.85,10.55,10.5));cp.field(np.maximum(-(cp.coords()[1]+2.2-.0*cp.coords()[2])*1.,0)*1.0-.01,op=1) if False else None
        X,Y,Z=cp.coords();fr=np.where(Z>7.6,-7.5,-1.2+0*Z);cp.field(np.maximum(np.maximum(fr-Y,-(Z-(np.where(Y>2.6,-5.5,-.6)))),-50),k=1.2,op=2);v,f=cp.mesh(1.2);mesh('hair_sides',v,f,[mat],C,parent=root)

def fullskin(o,who,r,neckz):
    """the body under the clothes: same plain skin, head and neck removed"""
    import bmesh
    from paint import lin
    bm=bmesh.new();bm.from_mesh(o.data);n=np.array(r.matrix_world@r.pose.bones['neck'].head);h=np.array(r.matrix_world@r.pose.bones['head'].head);d=(h-n)/np.linalg.norm(h-n)
    # skin covered by clothes is always removed: only the neck, the arms, the hands and the lower legs are kept
    G=[g.name for g in bpy.data.objects[dict(ajra='AJRA_body',tash='TASHFEEN_body')[who]].vertex_groups];lim=[i for i,g in enumerate(G) if g.startswith(('upperarm','forearm','hand','shin','foot','toe')) or (g[0]=='f' and g[1].isdigit())];dl=bm.verts.layers.deform.verify()
    JO=[np.array(r.matrix_world@r.pose.bones[b].head) for b in('upperarm.L','upperarm.R')];keepr=.21 if who=='ajra' else .075
    hid=set()
    for v in bm.verts:
        p=np.array(o.matrix_world@v.co);dn=np.linalg.norm(p-n)
        if dn<keepr:continue
        if sum(v[dl].get(i,0) for i in lim)<.6 or min(np.linalg.norm(p-q) for q in JO)<.13:hid.add(v)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if (np.array(o.matrix_world@v.co)-n)@d>neckz or v in hid],context='VERTS');bm.to_mesh(o.data);bm.free();o.data.materials.clear();sk=lin((222,166,130) if who=='ajra' else (178,128,100));o.data.materials.append(smat('toonbody_'+who,sk,.62,.22));[setattr(q,'material_index',0) for q in o.data.polygons]
    s=o.modifiers.new('s','SUBSURF');s.render_levels=1;s.levels=0;o.hide_render=False
def loops(o):
    """ordered boundary loops of a mesh, world space"""
    import bmesh
    bm=bmesh.new();bm.from_mesh(o.data);E={}
    for e in bm.edges:
        if e.is_boundary:
            a,b=[v.index for v in e.verts];E.setdefault(a,[]).append(b);E.setdefault(b,[]).append(a)
    P=np.array([o.matrix_world@v.co for v in bm.verts]);bm.free();out=[];seen=set()
    for s in E:
        if s in seen:continue
        L=[s];seen.add(s);c=s
        while True:
            nx=[q for q in E[c] if q not in seen]
            if not nx:break
            c=nx[0];seen.add(c);L.append(c)
        if len(L)>20:out.append(P[L])
    return out
def band(name,P,r,mat,C,flat=1.,smooth_=6,down=0):
    for _ in range(smooth_):P=.25*np.roll(P,1,0)+.5*P+.25*np.roll(P,-1,0)
    P=P[::2];return groom.tube(name,P/SC+np.array([0,0,down]),r,mat,C,None,closed=True)
def jersey_image():
    from PIL import Image,ImageDraw,ImageFont
    W,H=2048,1024;im=Image.new('RGB',(W,H),(244,243,240));d=ImageDraw.Draw(im)
    import glob
    fs=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'Bold' in f and 'Oblique' not in f and 'Italic' not in f];f=(sorted(fs,key=lambda x:('Condensed' not in x,'Sans' not in x))+[None])[0];ft=lambda s:ImageFont.truetype(f,s) if f else ImageFont.load_default(size=s)
    # sash of a slightly deeper red, woven tone on tone; no maker or team marks
    for k in range(-20,60):
        x=k*64;d.line([(x,0),(x+420,H)],fill=(238,237,235),width=22)
    # 0.80 m across each half: x from -0.4 to 0.4; z from 0.75 to 1.55 (1024 px = 0.8 m)
    def at(half,x,z):return (int((x+.4)/.8*1024)+half*1024,int((1.55-z)/.8*1024))
    gold=(214,170,72);wh=(38,40,92)
    x,y=at(0,.0,1.262);d.text((x,y),'7',font=ft(120),fill=wh,anchor='mm')
    x,y=at(0,.066,1.335);d.ellipse((x-27,y-27,x+27,y+27),fill=gold);d.ellipse((x-20,y-20,x+20,y+20),fill=(248,247,244));d.polygon([(x-20,y+6),(x+6,y-20),(x+16,y-12),(x-12,y+16)],fill=(70,66,150));d.polygon([(x-20,y-28),(x-24,y-46),(x-10,y-37),(x,y-50),(x+10,y-37),(x+24,y-46),(x+20,y-28)],fill=gold)
    x,y=at(1,.0,1.16);d.text((x,y),'7',font=ft(380),fill=wh,anchor='mm');x,y=at(1,.0,1.345);d.text((x,y),'RONALDO',font=ft(78),fill=wh,anchor='mm')
    im.save('/tmp/d/jersey.png');print('font',f)
def jersey(o,src,r,C):
    """a football shirt cut from the coat block: short sleeves, crew neck, loose hem"""
    import bmesh
    R0=np.array([v.co for v in src.data.vertices]);assert len(R0)==len(o.data.vertices);b=r.data.bones;ua=np.array(b['upperarm.L'].head_local);fa_=np.array(b['forearm.L'].head_local);d=fa_-ua;L=np.linalg.norm(d);d/=L
    m=np.abs(R0);m[:,1]=R0[:,1];t=((m-ua)@d)/L;arm=m[:,0]>.19+.0*t;sleeve=(t>.74)&(m[:,0]>.23);neck=R0[:,2]>1.492;hem=R0[:,2]<.835
    neck|=(np.hypot(R0[:,0]/.078,(R0[:,1]+.028)/.078)<1)&(R0[:,2]>1.36)
    me=o.data;uv=me.uv_layers.new(name='J');vi=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',vi);p=R0[vi]
    nf=np.zeros(len(me.polygons));cy=np.array([np.mean(R0[list(q.vertices)][:,1]) for q in me.polygons]);lt=np.array([q.loop_total for q in me.polygons]);back=np.repeat(cy>-.015,lt);x=np.where(back,-p[:,0],p[:,0]);u=(np.clip(x,-.399,.399)+.4)/.8*.5+back*.5;v=(p[:,2]-.75)/.8;uv.data.foreach_set('uv',np.stack([u,v],1).astype(np.float32).ravel());me.uv_layers.active=uv
    bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();kill=sleeve|neck|hem;bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.where(kill)[0]],context='VERTS')
    # close the front opening of the coat
    bm.verts.ensure_lookup_table();bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0004)
    for _ in range(10):
        bv_=[v for v in bm.verts if v.is_boundary];new={v:v.co*.5+sum((e.other_vert(v).co for e in v.link_edges if e.is_boundary),Vector())/max(1,sum(e.is_boundary for e in v.link_edges))*.5 for v in bv_}
        for v,c in new.items():v.co=c
    bm.to_mesh(me);bm.free()
    m_,t_,p_=nodes('jersey');im=t_.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load('/tmp/d/jersey.png');uvn=t_.nodes.new('ShaderNodeUVMap');uvn.uv_map='J';t_.links.new(uvn.outputs[0],im.inputs[0]);t_.links.new(im.outputs[0],p_.inputs['Base Color']);p_.inputs['Roughness'].default_value=.55;p_.inputs['Sheen Weight'].default_value=.25
    me.materials.clear();me.materials.append(m_);[setattr(q,'material_index',0) for q in me.polygons];return o

def neck(who,r,M,C):
    from paint import lin
    n=np.array(r.matrix_world@r.pose.bones['neck'].head);b=np.array((r.matrix_world@r.pose.bones['chest'].matrix).to_3x3()@Vector((0,1,0)));b/=np.linalg.norm(b);R=np.array(M['root'].matrix_world);h=np.array([0,2.0,-6.0])*SC@R[:3,:3].T+R[:3,3];a=n-b*.05;m=n+b*.015;P=spline([a,m,(m+h)/2,h],16)/SC;c0=P.mean(0);V=Vol(P.min(0)-12,P.max(0)+12,.25);w=np.array([6.2,4.7,4.1,3.9]) if who=='ajra' else np.array([7.0,5.5,4.9,4.7]);V.tube(P,np.interp(np.linspace(0,1,16),[0,.3,.6,1],w),k=.8);v,f=V.mesh(.6);return mesh('neck',v,f,[bpy.data.materials['toonbody_'+who]],C)
smooth=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def ease(o,r,k=14):
    """soften the creases the settling leaves across the shoulders"""
    import bmesh
    n=np.array(r.matrix_world@r.pose.bones['neck'].head);bm=bmesh.new();bm.from_mesh(o.data);vs=[(v,1-float(smooth(.24,.34,np.linalg.norm(np.array(v.co)-n)))) for v in bm.verts if not v.is_boundary];vs=[(v,w) for v,w in vs if w>0]
    for _ in range(k):
        for v,c in [(v,v.co.lerp(sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges),.6*w)) for v,w in vs]:v.co=c
    bm.to_mesh(o.data);bm.free()
def print_front(o,r):
    """lay the shirt's badge and numbers flat on the finished cloth, so that they never stretch"""
    J_=lambda b:np.array(r.matrix_world@r.pose.bones[b].head);n=J_('neck');up=n-J_('hips');up/=np.linalg.norm(up);la=J_('upperarm.L')-J_('upperarm.R');la-=up*(la@up);la/=np.linalg.norm(la);z0=float(r.data.bones['neck'].head_local[2])
    me=o.data;uv=me.uv_layers['J'].data;V=np.array([v.co for v in me.vertices])-n
    for q in me.polygons:
        L=list(q.loop_indices);U=np.array([uv[i].uv for i in L]);bk=U[:,0].mean()>=.5;x=(U[:,0]-.5*bk)*1.6-.4
        if np.abs(x).mean()>.19:continue
        for i in L:
            p=V[me.loops[i].vertex_index]/1.06;a=p@la;a=np.clip(-a if bk else a,-.399,.399);uv[i].uv=((a+.4)/1.6+.5*bk,(z0+p@up-.75)/.8)
def trim_under(o,garment,keep=.05):
    """no trouser cloth where the long kurta hides it"""
    import bmesh
    z=min((garment.matrix_world@v.co).z for v in garment.data.vertices);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if (o.matrix_world@v.co).z>z+keep],context='VERTS');bm.to_mesh(o.data);bm.free()
