from cast1 import *
RIM=1.
EXM=99.;DZ=0.;RX=0.;TEMPLE=True
def field(bv,b2):
    def push(p,off,free):
        # stay outside head, neck, shoulders
        h=bv.find_nearest(Vector(p));q=np.array(h[0]);n=np.array(h[1]);d=(p-q)@n
        if d<off and p[2]>-8:p=q+n*off
        if b2 is not None and p[2]<-11:
            h=b2.find_nearest(Vector(p),14.);
            if h[0] is not None:
                q=np.array(h[0]);n=np.array(h[1]);d=(p-q)@n
                if d<.25+off*.45:p=q+n*(.25+off*.45)
            return p
        for c,r in(((0,3.5,-48),(20.5,11.5,30.5)),((0,2.6,-14),(6.6,6.9,30))):
            c=np.array(c);r=np.array(r)+off*.7;e=(p-c)/r;k=np.linalg.norm(e)
            if k<1:p=c+e/k*r
        return p
    return push
def scalp(bv,n,line,seed=1):
    g=np.random.default_rng(seed);R=[];Nn=[]
    while len(R)<n:
        d=g.normal(size=3);d/=np.linalg.norm(d);c=np.array([0,1.5,3.]);h=bv.ray_cast(Vector(c+d*30),Vector(-d))
        if h[0] is None:continue
        p=np.array(h[0])
        if line(p):R.append(p);Nn.append(np.array(h[1]))
    return np.array(R),np.array(Nn)
def hairline(z0,peak=0,side=8.2,nape=-6.5):
    """True where hair grows"""
    def f(p):
        x,y,z=p;ax=abs(x)
        if y<-1.5:zl=z0-peak*np.exp(-(x/1.8)**2)-1.0*max(0,(ax-4.6)/2.2)**2.2;return z>zl
        if y<1.4:return z>1.0 and ax>5.5 or z>8
        if y<4.0:return z>2.3-(y-1.4)*2.0
        return z>nape+max(0,7.5-y)*.5
    return f
def ajra(M,C):
    bv=M['bv'];hb=M['hull'];push=field(hb,M.get('cloth'));root=M['root'];part=-.9
    line=hairline(8.3);R,Nn=scalp(bv,1100,line,2)
    pl=np.array([(part+rng.normal()*.12,y,0) for y in np.linspace(-7.4,3.5,130)]);pr=[]
    for q in pl:
        for s in(-1,1):
            h=bv.ray_cast(Vector((q[0]+s*.12,q[1],30)),Vector((0,0,-1)));pr.append((np.array(h[0]),np.array(h[1]),s))
    items=[(r,n,1 if r[0]>part else -1) for r,n in zip(R,Nn)]+pr;G=[]
    for r,n,s in items:
        front=np.clip((-r[1]+1)/8,0,1);wide=6.2+3.6*rng.random();layer=.25+rng.random()*1.7+.5*np.clip((r[2]-8)/5,0,1);p=r+n*.05;v=n*.35+np.array([s*1.,.15+.5*front*rng.random(),.25]);v/=np.linalg.norm(v);P=[p.copy()];end=-30-7*rng.random()+(3 if r[1]>2 else 0);st=.9;turn=rng.random()*6.3;am=.10+.16*rng.random()
        for i in range(70):
            z=p[2];onhead=z>-3
            t=np.array([s*(1.0 if z>9 else .35 if z>5 else 0.),(.30 if front>.5 and z>0 else .12 if z>0 else 0.),-1.0 if z<10 else -.55])
            if z<-6:   # a slow wave, and ends that turn in
                t=t+np.array([np.sin(z*.33+turn)*am*2.0,np.cos(z*.30+turn)*am*1.4,0])
            if z<-25:t=t+np.array([-s*.35*(-25-z)/8,-.12,0])
            t/=np.linalg.norm(t);v=v*.72+t*.28;v/=np.linalg.norm(v);p=p+v*st
            # keep the face open
            if p[1]<-1.0 and p[2]<8.5:
                lim=(6.9-.08*max(0,5-p[2])+.35*layer) if p[2]>-9 else 5.4+layer*.8
                if s*(p[0])<lim:p[0]+=(s*lim-p[0])*.45
            if p[1]<-6.8 and p[2]>-14:p[1]+=(-6.8-p[1])*.4
            
            off=.25+layer*min(1,(i+1)/5)
            if p[2]>-5:
                h=hb.find_nearest(Vector(p));q=np.array(h[0]);nn=np.array(h[1]);dd=(p-q)@nn
                if dd>off:p=p-nn*(dd-off)*(.6 if p[2]>2 else .25)
            elif p[2]>-22:
                tx=s*(wide+layer*.9) if r[1]<2 else p[0]*1.05;p[0]+=(tx-p[0])*.08
            p=push(p,off,0);P.append(p.copy())
            if p[2]<end:break
        G.append(np.array(P))
    G=resample(G,44)
    # calm the paths
    for _ in range(3):G[:,1:-1]=.25*G[:,:-2]+.5*G[:,1:-1]+.25*G[:,2:]
    M['G']=G
    hm=hairmat('hair_ajra',(.0035,.0024,.0022),(.016,.0065,.005),.8,.28)
    S=children(G,30,.60,.70,frizz=.35,cut=.10,clump=.8);curves('hair_ajra',S,hm,.0075,.3,coll=C,parent=root)
    S=children(G[::6],10,1.6,.9,frizz=1.3,cut=.25,clump=.4);curves('hair_ajra_fly',S,hm,.005,.3,coll=C,parent=root)
    # nose stud, small gold earrings
    V9=M['V'][idx[9]][2]+.35;p=M['V'][idx[129]];h=bv.find_nearest(Vector(p));gold=plain('gold',(.95,.62,.25),.18,Metallic=1)
    h2=bv.ray_cast(Vector((0,-30,V9)),Vector((0,1,0)));ball('bindi',np.array(h2[0]),(.17,.04,.17),plain('bindi',(.02,.006,.008),.35),C,root);ball('stud',(np.array(h[0])+np.array(h[1])*.03),.11,gold,C,root)
def tash(M,C):
    bv=M['bv'];root=M['root'];line=hairline(8.3,nape=-5.5);R,Nn=scalp(bv,1150,line,4);G=[];Gs=[]
    for r,n in zip(R,Nn):
        top=np.clip((r[2]-6.2)/3.2,0,1)*np.clip((8.5-r[1])/4,0,1)
        if top>.15:
            L=(3.8+4.0*top)*(.75+.5*rng.random());m=22;t=np.linspace(0,1,m)
            fr=np.clip((-r[1]-1)/5,0,1);sw=np.array([.45+.25*np.sin(r[1]*.9),-.55-.35*fr+.5*rng.normal()*.5,.35])+rng.normal(size=3)*.16
            d=n*.9;p=r.copy();P=[p.copy()];ph=rng.random()*6.3;wl=4.6+2.6*rng.random();am=.35+.45*rng.random();sg=rng.choice([-1,1])
            for i in range(1,m):
                k=i/m;v=d*(1-k)**1.5+sw*(.5+k)+np.array([0,0,-1.0])*k**2*1.2;v/=np.linalg.norm(v);p=p+v*L/m;h=bv.find_nearest(Vector(p));q=np.array(h[0]);nn=np.array(h[1]);dd=(p-q)@nn;mn=.15+1.6*min(1,k*2.5)*top
                if dd<mn:p=q+nn*mn
                a=np.cross(v,[.2,.3,.9]);a/=np.linalg.norm(a);bb=np.cross(v,a);u=k*L/wl*6.283*sg+ph;P.append(p+(a*np.cos(u)+bb*np.sin(u))*am*min(1,k*2.5))
            G.append(np.array(P))
        else:
            L=1.0+.9*rng.random();p=r.copy();P=[p.copy()]
            for i in range(1,8):
                v=n*.35+np.array([0,.45,-.75])+rng.normal(size=3)*.1;v=v/np.linalg.norm(v);p=p+v*L/8;h=bv.find_nearest(Vector(p));q=np.array(h[0]);nn=np.array(h[1]);dd=(p-q)@nn;mn=.10+.22*i/8
                if dd<mn:p=q+nn*mn
                P.append(p.copy())
            Gs.append(np.array(P))
    hm=hairmat('hair_tash',(.0025,.0022,.002),(.0055,.004,.0035),.5,.30);G=resample(G,26);M['G']=G;M['Gs']=resample(Gs,8)
    curves('hair_tash',children(G,46,.80,.16,frizz=.07,cut=.18),hm,.0085,.3,coll=C,parent=root);curves('hair_tash_fly',children(G[::4],4,1.0,.8,frizz=.5,cut=.3,clump=.3),hm,.006,.3,coll=C,parent=root)
    R2,N2=scalp(bv,9000,lambda p:line(p) and p[2]<9.2,9);S=np.zeros((len(R2),6,3))
    for i,(r,n) in enumerate(zip(R2,N2)):
        L=.9+.8*rng.random()+.25*max(0,r[2]-3);v=n*.30+np.array([0,.45,-.75])+rng.normal(size=3)*.12;v/=np.linalg.norm(v)
        for j in range(6):S[i,j]=r+v*L*j/5+n*.12*np.sin(j/5*2)
    curves('hair_tash_side',S,hm,.010,.3,coll=C,parent=root)
    # moustache and stubble
    V=M['V'];up=V[idx[[2]]][0];bm=hairmat('stubble',(.012,.008,.006),(.02,.012,.01),.2,.5);P=[]
    lip=V[idx[0]];cor=V[idx[291]]
    n=0
    while n<1100:
        x=rng.normal()*2.1;z0=lip[2];u=rng.random();
        if abs(x)>3.9:continue
        zt=lip[2]+.12-.055*x*x*.9;zz=zt+u*(.95-.12*abs(x));h=bv.ray_cast(Vector((x,-30,zz)),Vector((0,1,0)))
        if h[0] is None:continue
        r=np.array(h[0]);nn=np.array(h[1]);v=np.array([np.sign(x)*.45+x*.12,-.25,-1.]);v/=np.linalg.norm(v);l=.10+.14*rng.random();P.append([r+v*l*t+nn*.03*t for t in(0,.5,1)]);n+=1
    n=0;ch=V[idx[152]]
    while n<2600:
        x=rng.uniform(-8.5,8.5);z=rng.uniform(ch[2]-1.5,ch[2]+5.5);k=np.exp(-((z-ch[2]-.6)/1.7)**2) if abs(x)<4 else .45*np.exp(-((z-ch[2]-2.2-.10*(abs(x)-4)**2)/1.4)**2)
        if rng.random()>k:continue
        h=bv.ray_cast(Vector((x,-30,z)),Vector((0,1,0)))
        if h[0] is None or h[0][1]>-1.5 or abs(z-(lip[2]-1.2))<1.0 and abs(x)<2.6:continue
        r=np.array(h[0]);nn=np.array(h[1]);v=np.array([0,-.15,-1.])+rng.normal(size=3)*.15;v/=np.linalg.norm(v);l=.08+.10*rng.random();P.append([r+v*l*t+nn*.03*t for t in(0,.5,1)]);n+=1
    curves('stubble',np.array(P),bm,.008,.4,coll=C,parent=root)
    glasses(M,C)
def ball(n,c,r,mat,C,parent,k=10):
    r=np.ones(3)*r;V=[];F=[]
    for i in range(k+1):
        for j in range(2*k):a=math.pi*i/k;b_=math.pi*j/k;V.append(np.array(c)+r*[math.sin(a)*math.cos(b_),math.sin(a)*math.sin(b_),math.cos(a)])
    for i in range(k):
        for j in range(2*k):F.append([i*2*k+j,(i+1)*2*k+j,(i+1)*2*k+(j+1)%(2*k),i*2*k+(j+1)%(2*k)])
    return mesh(n,V,F,[mat],C,parent=parent)
def tube(name,P,r,mat,C,parent,closed=False,flat=1.):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r*SC;c.bevel_resolution=6;c.resolution_u=8;s=c.splines.new('NURBS');s.points.add(len(P)-1)
    for q,p in zip(s.points,P):q.co=(*[a*SC for a in p],1)
    s.use_cyclic_u=closed;s.order_u=4;s.use_endpoint_u=not closed;c.materials.append(mat);o=bpy.data.objects.new(name,c);C.objects.link(o);o.parent=parent;return o
def glasses(M,C):
    V=M['V'];root=M['root'];E=sorted(M['eyes'],key=lambda e:e[0]);bv=M['bv'];ac=plain('acetate',(.008,.007,.007),.16,Coat_Weight=.6,Coat_Roughness=.05);me=plain('steel',(.75,.72,.68),.22,Metallic=1)
    ct=(abs(E[0][0])+abs(E[1][0]))/2+.12+RX*.8;ez=(E[0][2]+E[1][2])/2-.55+DZ;fy=min(V[idx[159]][1],V[idx[105]][1],V[idx[50]][1])-1.25
    rx,rz=2.52+RX,2.36+RX;wrap=.10
    pt=lambda x,z:np.array([x,fy+wrap*.55*max(0,abs(x)-1)**1.35*.45,z])
    lm,t,p=nodes('lens');t.nodes.remove(p);gl=t.nodes.new('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.02;tr=t.nodes.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.98,.985,.99,1);fr=t.nodes.new('ShaderNodeValue');fr.outputs[0].default_value=.045;mx=t.nodes.new('ShaderNodeMixShader');t.links.new(fr.outputs[0],mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(gl.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],t.nodes['Material Output'].inputs[0])
    for s in(-1,1):
        an=np.linspace(0,2*np.pi,40,endpoint=False);loop=[pt(s*ct+rx*np.cos(a),ez+rz*np.sin(a)*(1.0+.03*np.sin(a))) for a in an]
        for dy,r in((-.08,.19*RIM),(.08,.19*RIM)):tube('rim',[q+[0,dy,0] for q in loop],r,ac,C,root,True)
        vs=[pt(s*ct,ez)-[0,.12,0]]+loop;mesh('lens',vs,[[0,1+i,1+(i+1)%40] for i in range(40)],[lm],C,parent=root)
        xo=s*(ct+rx+.05);hz=ez+.95;a0=pt(xo,hz);ear=np.array([s*9.3,.8,1.4]);h=bv.ray_cast(Vector((s*30,.6,1.6)),Vector((-s,0,0)));ex=min(abs(h[0][0]) if h[0] else 8.6,EXM)
        mid=np.array([s*(ex-.0),-4,hz-.05]);k=max(abs(mid[0]),abs(xo)+.3);tube('temple',[a0+[-s*.15,.05,0],a0+[s*.30,.25,0],[s*max(k,abs(xo)+.55),a0[1]+1.3,hz],[s*k,-3,hz-.1],[s*(ex+.1),.6,1.9],[s*(ex+.0),2.6,.6],[s*(ex-.5),3.4,-1.6]] if TEMPLE else [pt(xo-s*.1,hz),pt(xo-s*.1,hz)+[s*.5,.6,0],[s*9.55,-4.5,hz-.1],[s*10.0,-1.5,hz-.5],[s*10.1,.8,hz-1.0]],.135 if TEMPLE else .24,ac,C,root)
        for dz in(-.13,.13):
            pass
        ball('hinge',a0+[s*.12,-.16,0],(.24,.05,.08),me,C,root)
    tube('bridge',[pt(-(ct-rx)-.05,ez+.55),pt(-.55,ez+.95)+[0,-.05,0],pt(0,ez+1.05)+[0,-.08,0],pt(.55,ez+.95)+[0,-.05,0],pt(ct-rx+.05,ez+.55)],.135,ac,C,root)
