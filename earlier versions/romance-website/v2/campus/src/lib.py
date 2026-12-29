# Shared kit for the NSU sets: materials, a mesh builder that writes metre UVs, waffle ceilings, leaves, light
import bpy,bmesh,math,random,os,numpy as np
from mathutils import Vector,Matrix,Euler
T='/tmp/w/tex/'
def hx(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)];return tuple(((x+.055)/1.055)**2.4 if x>.04045 else x/12.92 for x in c)+(1.,)
class G:
  def __init__(s,nt,clear=True):
    s.t=nt
    if clear:nt.nodes.clear()
  def n(s,ty,inp={},**kw):
    x=s.t.nodes.new('ShaderNode'+ty)
    for k,v in kw.items():setattr(x,k,v)
    for k,v in inp.items():s.put(x.inputs[k],v)
    return x
  def put(s,sock,v):
    if isinstance(v,bpy.types.NodeSocket):s.t.links.new(v,sock)
    elif isinstance(v,bpy.types.Node):s.t.links.new(v.outputs[0],sock)
    else:
      try:sock.default_value=v
      except Exception:sock.default_value=(*v,1)
  def m(s,op,a,b=0,c=0,clamp=False):
    x=s.t.nodes.new('ShaderNodeMath');x.operation=op;x.use_clamp=clamp
    for i,v in enumerate((a,b,c)):s.put(x.inputs[i],v)
    return x.outputs[0]
  def mix(s,f,a,b,ty='MIX'):
    x=s.t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type=ty;s.put(x.inputs['Factor'],f)
    ins=[i for i in x.inputs if i.type=='RGBA'];s.put(ins[0],a);s.put(ins[1],b);return next(o for o in x.outputs if o.type=='RGBA')
  def sm(s,x,a,b):
    r=s.t.nodes.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';s.put(r.inputs[0],x);r.inputs[1].default_value=a;r.inputs[2].default_value=b;return r.outputs[0]
  def noise(s,vec,scale,det=3,rough=.55):return s.n('TexNoise',{'Vector':vec,'Scale':scale,'Detail':det,'Roughness':rough}).outputs[0]
  def out(s,b):s.t.links.new(b.outputs[0],s.n('OutputMaterial').inputs[0])
def new(name):
  m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
  if not m.node_tree:m.use_nodes=True
  return m
_im={}
def img(f,data=False):
  if f not in _im:
    i=bpy.data.images.load(T+f);i.name=f
    if data:i.colorspace_settings.name='Non-Color'
    i.pack();_im[f]=i
  return _im[f]
def pbr(name,tex,size,tint=(1,1,1,1),nrm=1.,rough=1.,grime=0.,rot=0,spec=.5,streak=True,flat=None,rset=None,wall=0):
  """image set on metre UVs + large soft weathering from world position"""
  m=new(name);g=G(m.node_tree);uv=g.n('UVMap',uv_map='UVMap')
  mp=g.n('Mapping',{'Vector':uv,'Scale':(1/size,)*3,'Rotation':(0,0,rot)})
  c=g.n('TexImage',{'Vector':mp},image=img(tex+'_c.jpg')).outputs[0]
  if flat:c=g.mix(flat[1],c,flat[0])
  if tuple(tint[:3])!=(1,1,1):c=g.mix(1.,c,tint,'MULTIPLY')
  if grime:
    p=g.n('NewGeometry').outputs['Position'];b=g.noise(p,.23,4,.6)
    d=g.sm(b,.35,.72)
    if streak:
      st=g.noise(g.n('Mapping',{'Vector':p,'Scale':(1.3,1.3,.06)}),1.,4,.6);d=g.m('ADD',g.m('MULTIPLY',d,.5),g.m('MULTIPLY',g.sm(st,.45,.75),.7))
    c=g.mix(g.m('MULTIPLY',d,grime,clamp=True),c,g.mix(1.,c,(.52,.47,.42,1),'MULTIPLY'))
  if wall:   # big facades: sun-bleached and damp areas, dark soldier courses at each floor, patterned panels
    p=g.n('NewGeometry').outputs['Position'];b1=g.noise(p,.055,3,.55);b2=g.noise(g.n('Mapping',{'Vector':p,'Scale':(.5,.5,.035)}),1.,4,.65)
    v=g.n('SeparateXYZ',{0:uv});f=g.m('FRACT',g.m('DIVIDE',g.m('ADD',v.outputs[1],.25),3.52));bd=g.m('MULTIPLY',g.m('LESS_THAN',f,.068),.30)
    f2=g.m('LESS_THAN',g.m('ABSOLUTE',g.m('SUBTRACT',f,.115)),.009);k=g.m('ADD',g.m('MULTIPLY',g.sm(b1,.35,.68),.46),g.m('MULTIPLY',g.sm(b2,.42,.70),-.24))
    k=g.m('SUBTRACT',g.m('ADD',.84,k),g.m('ADD',bd,g.m('MULTIPLY',f2,.22)));cc=g.n('CombineColor',{0:k,1:g.m('MULTIPLY',k,.985),2:g.m('MULTIPLY',k,.96)});c=g.mix(wall,c,g.mix(1.,c,cc,'MULTIPLY'))
  r=g.n('TexImage',{'Vector':mp},image=img(tex+'_r.jpg',True)).outputs[0];r=g.m('MULTIPLY',r,rough) if rset is None else rset
  N=g.n('NormalMap',{'Strength':nrm,'Color':g.n('TexImage',{'Vector':mp},image=img(tex+'_n.jpg',True))},uv_map='UVMap')
  g.out(g.n('BsdfPrincipled',{'Base Color':c,'Roughness':r,'Normal':N,'Specular IOR Level':spec}));m.diffuse_color=tint;return m
def flat(name,c,r=.5,met=0.,em=0,emc=None,coat=0,spec=.5,sheen=0,var=0):
  m=new(name);g=G(m.node_tree);c=hx(c) if isinstance(c,str) else c;cc=c
  if var:
    p=g.n('NewGeometry').outputs['Position'];cc=g.mix(g.noise(p,7.,4),tuple(x*(1-var) for x in c[:3])+(1,),tuple(min(1,x*(1+var)) for x in c[:3])+(1,))
  g.out(g.n('BsdfPrincipled',{'Base Color':cc,'Roughness':r,'Metallic':met,'Emission Color':(hx(emc) if emc else c),'Emission Strength':em,'Coat Weight':coat,'Specular IOR Level':spec,'Sheen Weight':sheen}));m.diffuse_color=c;return m
def glass(name,tint='#DfE6E4',dark=0.,refl=1.):
  """thin pane: tinted see-through with fresnel reflection; same in Eevee and Cycles"""
  m=new(name);g=G(m.node_tree);f=g.n('Fresnel',{'IOR':1.5});t=g.n('BsdfTransparent',{'Color':hx(tint)})
  gl=g.n('BsdfPrincipled',{'Base Color':(.01,.012,.013,1),'Roughness':.03})
  k=g.m('ADD',g.m('MULTIPLY',f,refl),dark,clamp=True);x=g.n('MixShader');g.put(x.inputs[0],k);g.put(x.inputs[1],t);g.put(x.inputs[2],gl);g.out(x)
  m.surface_render_method='BLENDED';m.use_transparent_shadow=True;m.diffuse_color=(.3,.4,.4,.4);return m
def leafm(name,a,b,tr=.45):
  m=new(name);g=G(m.node_tree);r=g.n('ObjectInfo').outputs['Random'];ri=g.n('NewGeometry').outputs['Random Per Island'];k=g.m('ADD',g.m('MULTIPLY',ri,.8),g.m('MULTIPLY',r,.2))
  c=g.mix(k,hx(a),hx(b));p=g.n('BsdfPrincipled',{'Base Color':c,'Roughness':.42,'Specular IOR Level':.4});t=g.n('BsdfTranslucent',{'Color':g.mix(1.,c,(1.5,1.6,.55,1),'MULTIPLY')})
  x=g.n('MixShader',{0:tr*.6});g.put(x.inputs[1],p);g.put(x.inputs[2],t);g.out(x);return m

# ---- mesh builder
class MB:
  def __init__(s,name,coll=None):s.name=name;s.coll=coll;s.v=[];s.f=[];s.u=[];s.mi=[];s.sm=[];s.mats=[];s.nv=0
  def mat(s,m):
    m=bpy.data.materials[m] if isinstance(m,str) else m
    if m not in s.mats:s.mats.append(m)
    return s.mats.index(m)
  def add(s,vs,fs,m,uv=None,smooth=False,along=None,M=None):
    """uv: per-loop list of lists, or None for metre box projection in local space"""
    vs=np.asarray(vs,float).reshape(-1,3);i=s.mat(m)
    if uv is None:
      uv=[]
      for f in fs:
        p=vs[list(f)];a=np.roll(p,-1,0);n=np.cross(p,a).sum(0);ax=int(np.argmax(np.abs(n)))
        L=[(1,2),(0,2),(0,1)][ax]
        if along is not None and along==L[1]:L=(L[1],L[0])
        uv.append(p[:,L])
    w=vs
    if M is not None:w=vs@np.array(M.to_3x3()).T+np.array(M.translation)
    s.v.append(w);s.f+= [[x+s.nv for x in f] for f in fs];s.u+=[np.asarray(x)[:,:2] for x in uv];s.mi+=[i]*len(fs);s.sm+=[smooth]*len(fs);s.nv+=len(vs);return s
  def box(s,c,d,m,bv=0.,M=None,rz=0,along='long',seg=1,rot=None):
    x,y,z=[q/2 for q in d];bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=d,verts=bm.verts)
    if bv:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bv,min(d)*.45),segments=seg,affect='EDGES',profile=.6)
    bm.verts.index_update();vs=np.array([v.co for v in bm.verts]);fs=[[v.index for v in f.verts] for f in bm.faces];bm.free()
    R=Euler(rot).to_matrix().to_4x4() if rot else Matrix.Rotation(rz,4,'Z');Q=Matrix.Translation(c)@R
    if M is not None:Q=M@Q
    al=int(np.argmax(d)) if along=='long' else along
    if al is None:  # keep brick courses level: world-anchored
      off=np.array(c);return s.add(vs+off,fs,m,smooth=False,M=(M@Matrix.Translation(c)@R@Matrix.Translation(-Vector(c))) if M is not None else Matrix.Translation(c)@R@Matrix.Translation(-Vector(c)))
    return s.add(vs,fs,m,smooth=False,along=al,M=Q)
  def tube(s,pts,r,m,n=8,cap=True,M=None,closed=False,flat=1.):
    P=[Vector(p) for p in pts];k=len(P);vs=[];fs=[];uv=[];L=0
    def tan(i):
      if closed:return (P[(i+1)%k]-P[i-1]).normalized()
      return (P[min(i+1,k-1)]-P[max(i-1,0)]).normalized()
    t=tan(0);a=t.orthogonal().normalized();ls=[]
    for i in range(k):
      t2=tan(i);a=(t.rotation_difference(t2)@a);a=(a-t2*a.dot(t2)).normalized();t=t2;b=t.cross(a);rr=r[i] if isinstance(r,(list,tuple)) else r
      if i:L+=(P[i]-P[i-1]).length
      ls.append(L);vs+=[P[i]+(a*math.cos(2*math.pi*j/n)+b*math.sin(2*math.pi*j/n)*flat)*rr for j in range(n)]
    R=k if closed else k-1;rr=r if not isinstance(r,(list,tuple)) else r[0]
    for i in range(R):
      for j in range(n):
        q=(i+1)%k;fs.append([i*n+j,i*n+(j+1)%n,q*n+(j+1)%n,q*n+j]);u0=ls[i];u1=ls[i+1] if i+1<k else ls[i]+.01;w=6.28*rr/n;uv.append([(u0,j*w),(u0,(j+1)*w),(u1,(j+1)*w),(u1,j*w)])
    if cap and not closed:
      fs.append(list(range(n))[::-1]);uv.append([(0,0)]*n);fs.append([(k-1)*n+j for j in range(n)]);uv.append([(0,0)]*n)
    return s.add(vs,fs,m,uv,True,M=M)
  def cyl(s,c,r,h,m,n=24,r2=None,M=None,axis='Z'):
    r2=r if r2 is None else r2;d={'Z':(0,0,1),'X':(1,0,0),'Y':(0,1,0)}[axis];c=Vector(c);q=Vector(d)*h
    vs=[];A=Vector((1,0,0)) if axis!='X' else Vector((0,1,0));B=Vector(d).cross(A)
    for z,rr in((0,r),(1,r2)):vs+=[c+q*z+(A*math.cos(2*math.pi*j/n)+B*math.sin(2*math.pi*j/n))*rr for j in range(n)]
    s.add(vs,[[j,(j+1)%n,n+(j+1)%n,n+j] for j in range(n)],m,[[(j*6.283*r/n,0),((j+1)*6.283*r/n,0),((j+1)*6.283*r/n,h),(j*6.283*r/n,h)] for j in range(n)],True,M=M)
    return s.add(vs,[list(range(n))[::-1],[n+j for j in range(n)]],m,None,False,M=M)
  def quad(s,a,b,c,d,m,uv=((0,0),(1,0),(1,1),(0,1)),M=None):return s.add([a,b,c,d],[[0,1,2,3]],m,[uv] if uv else None,M=M)
  def lathe(s,prof,m,c=(0,0,0),n=32,M=None):
    vs=[(c[0]+r*math.cos(2*math.pi*j/n),c[1]+r*math.sin(2*math.pi*j/n),c[2]+z) for r,z in prof for j in range(n)];k=len(prof)
    return s.add(vs,[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(k-1) for j in range(n)],m,None,True,M=M)
  def mesh(s):
    me=bpy.data.meshes.new(s.name)
    if s.f:
      V=np.concatenate(s.v);ls=np.array([len(f) for f in s.f]);me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype(np.float32).ravel())
      me.loops.add(int(ls.sum()));me.loops.foreach_set('vertex_index',np.concatenate([np.array(f) for f in s.f]).astype(np.int32));me.polygons.add(len(ls));me.polygons.foreach_set('loop_start',np.concatenate([[0],np.cumsum(ls)[:-1]]).astype(np.int32))
      me.polygons.foreach_set('material_index',np.array(s.mi,np.int32));me.update(calc_edges=True)
      me.polygons.foreach_set('use_smooth',np.array(s.sm,bool));l=me.uv_layers.new(name='UVMap');l.data.foreach_set('uv',np.concatenate(s.u).astype(np.float32).ravel())
    for m in s.mats:me.materials.append(m)
    me.validate();return me
  def obj(s,loc=(0,0,0),rz=0):
    o=bpy.data.objects.new(s.name,s.mesh());(s.coll or bpy.context.scene.collection).objects.link(o);o.location=loc;o.rotation_euler[2]=rz;return o
def coll(name,parent=None):
  c=bpy.data.collections.get(name) or bpy.data.collections.new(name)
  p=parent or bpy.context.scene.collection
  if c.name not in p.children:p.children.link(c)
  return c
def inst(me,name,c,loc,rz=0,sc=1,rot=None):
  o=bpy.data.objects.new(name,me);c.objects.link(o);o.location=loc;o.rotation_euler=rot or (0,0,rz);o.scale=(sc,)*3 if not hasattr(sc,'__len__') else sc;return o
_ph=[0]
def photo(w,h,loc,face,c,n=None,name=None,tilt=0,lean=0,color='#D9D5CC',em=0):
  """PHOTO_n: upright plane, 0-1 UVs, picture side towards `face` (angle of the outward normal about Z; -Y = -pi/2)"""
  if n is None:_ph[0]+=1;n=_ph[0]
  me=bpy.data.meshes.new(f'PHOTO_{n}');me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)])
  l=me.uv_layers.new(name='UVMap');l.data.foreach_set('uv',[0,0,1,0,1,1,0,1]);me.materials.append(flat('PHOTO_blank' if not em else 'PHOTO_screen',color,.45,em=em))
  o=bpy.data.objects.new(f'PHOTO_{n}',me);c.objects.link(o);o.location=loc;o.rotation_mode='XYZ';o.rotation_euler=(lean,tilt,face+math.pi/2);o['width_m']=w;o['height_m']=h;return o

def waffle(mb,x0,x1,y0,y1,z,m,cell=.9,depth=.26,lights=(),lm=None,open=.80,n=28):
  """concrete waffle slab seen from below: rounded square pans, soft shoulders (ref 02, 06, 08, 12)"""
  nx=max(1,round((x1-x0)/cell));ny=max(1,round((y1-y0)/cell));cx=(x1-x0)/nx;cy=(y1-y0)/ny
  th=(np.arange(n)+.5)/n*2*np.pi;C,S=np.cos(th),np.sin(th)
  def se(k,p):r=(np.abs(C)**p+np.abs(S)**p)**(-1/p);return C*r*k,S*r*k
  sq=1/np.maximum(np.abs(C),np.abs(S))
  prof=[(open/2,0,4.5),(open/2-.012,.03,4.5),(open/2-.035,depth*.45,4.2),(open/2-.075,depth*.82,3.8),(open/2-.13,depth*.97,3.4),(open/2-.20,depth,3.)]
  for i in range(nx):
    for j in range(ny):
      ox=x0+(i+.5)*cx;oy=y0+(j+.5)*cy;vs=[]
      # border ring: snap outline to cell edge, with true corners
      e=[(C[k]*sq[k]*cx/2,S[k]*sq[k]*cy/2) for k in range(n)];vs+=[(ox+a,oy+b,z) for a,b in e]
      for k,d,p in prof:
        X,Y=se(k,p);vs+=[(ox+X[q]*cx/cell,oy+Y[q]*cy/cell,z+d) for q in range(n)]
      fs=[]
      for r in range(len(prof)):
        for q in range(n):fs.append([r*n+(q+1)%n,r*n+q,(r+1)*n+q,(r+1)*n+(q+1)%n])
      b=len(vs);vs+=[(ox+a*cx/2,oy+c*cy/2,z) for a,c in((1,1),(-1,1),(-1,-1),(1,-1))]
      for q0,vi in((0,0),(1,1),(2,2),(3,3)):
        k=int(n/8+q0*n/4-.0001);fs.append([(k+1)%n,k,b+vi][::-1] if 0 else [(k+1)%n,k%n,b+vi])
      mb.add(vs[:2*n]+vs[b:],[[ (x if x<2*n else x-b+2*n) for x in f] for f in fs if max(x for x in f if x<b)<2*n],m)
      mb.add(vs[n:b],[[x-n for x in f] for f in fs if min(f)>=n and max(f)<b],m,None,True)
      top=[x for x in range(b-n,b)];lit=(i,j) in lights
      mb.add([vs[x] for x in top],[list(range(n))[::-1]],lm if lit else m,None,False)
      if lit:
        q=.27;mb.add([(ox-q,oy-q,z+depth*.55),(ox-q,oy+q,z+depth*.55),(ox+q,oy+q,z+depth*.55),(ox+q,oy-q,z+depth*.55)],[[0,1,2,3]],lm)
def boxuv(me,M=None,keep=False):
  """metre UVs on any mesh: along the wall and up; x,y on floors"""
  n=len(me.polygons);L=len(me.loops);co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
  if M is not None:co=co@np.array(M.to_3x3()).T+np.array(M.translation)
  N=np.empty(n*3,np.float32);me.polygons.foreach_get('normal',N);N=N.reshape(-1,3)
  if M is not None:N=N@np.array(M.to_3x3()).T
  vi=np.empty(L,np.int32);me.loops.foreach_get('vertex_index',vi);tot=np.empty(n,np.int32);me.polygons.foreach_get('loop_total',tot);pi=np.repeat(np.arange(n),tot)
  P=co[vi];Q=N[pi];h=np.hypot(Q[:,0],Q[:,1]);up=np.abs(Q[:,2])>.7;hh=np.maximum(h,1e-6);u=(-P[:,0]*Q[:,1]+P[:,1]*Q[:,0])/hh
  uv=np.where(up[:,None],P[:,:2],np.stack([u,P[:,2]],-1)).astype(np.float32)
  while me.uv_layers:me.uv_layers.remove(me.uv_layers[0])
  me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.ravel())

# ---- plants
def clump(name,mats,n=260,leaf=(.13,.05),seed=0,shape='blade',flat_=.8,fl=None,rad=1.):
  """a unit-radius mass of real folded leaves, denser at the skin, some hanging"""
  r=random.Random(seed);mb=MB(name)
  for i in range(n):
    d=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized();R=(r.random()**.45)*rad*(1+.18*math.sin(d.x*5+seed)*math.cos(d.y*4+d.z*3))
    p=Vector((d.x*R,d.y*R,d.z*R*flat_));k=r.uniform(.7,1.3);l,w=leaf[0]*k,leaf[1]*k
    dirn=(d+Vector((r.gauss(0,.6),r.gauss(0,.6),r.gauss(-.35,.5)))).normalized();side=dirn.cross(Vector((r.gauss(0,.35),r.gauss(0,.35),1))).normalized();up=side.cross(dirn)
    a=p;b=p+dirn*l*.45+side*w/2+up*w*.18;c=p+dirn*l-up*l*.12;e=p+dirn*l*.45-side*w/2+up*w*.18;mid=p+dirn*l*.5
    mb.add([a,b,c,e],[[0,1,2],[0,2,3]],mats[0] if not fl or r.random()>fl else mats[1],[((0,0),(1,.5),(0,1)),((0,0),(0,1),(1,.5))],True)
  return mb.mesh()
def tree(name,mats,bark,h=6.,seed=0,crown=2.2,leaves=9000,leaf=(.12,.042),spread=.62,trunk=.13,first=.34):
  """branching trunk with leaves carried in whorls on the outer twigs"""
  r=random.Random(seed);mb=MB(name);tips=[]
  def grow(p,d,L,rad,lv):
    pts=[p.copy()];q=p.copy();D=d.copy();n=5
    for i in range(n):D=(D+Vector((r.gauss(0,.13),r.gauss(0,.13),r.gauss(.03,.08)))).normalized();q=q+D*L/n;pts.append(q.copy())
    mb.tube(pts,[rad*(1-.42*i/n) for i in range(n+1)],bark,8 if lv<2 else 5,cap=False)
    if lv>=2:tips.extend(pts[2:])
    if lv>=4:return
    for i in range(3 if lv<3 else 2):
      a=r.uniform(0,6.283);t=D.orthogonal().normalized();t=Matrix.Rotation(a+i*2.1,3,D)@t
      nd=(D*(1-spread)+t*spread*r.uniform(.75,1.25)+Vector((0,0,.16))).normalized();s=pts[-1] if i<2 else pts[-2];grow(s,nd,L*r.uniform(.62,.82),rad*.55,lv+1)
  grow(Vector((0,0,0)),Vector((r.gauss(0,.05),r.gauss(0,.05),1)).normalized(),h*first,trunk,0)
  for i in range(leaves//7):
    t=r.choice(tips)+Vector((r.gauss(0,.17),r.gauss(0,.17),r.gauss(0,.14)));ax=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(.2,.6))).normalized()
    for j in range(7):
      a=j*6.283/7+r.random();o=ax.orthogonal().normalized();dirn=(Matrix.Rotation(a,3,ax)@o+ax*.25+Vector((0,0,-.35))).normalized();k=r.uniform(.7,1.35);l,w=leaf[0]*k,leaf[1]*k
      sd=dirn.cross(ax).normalized();up=sd.cross(dirn);mb.add([t,t+dirn*l*.45+sd*w/2+up*w*.2,t+dirn*l-up*l*.15,t+dirn*l*.45-sd*w/2+up*w*.2],[[0,1,2],[0,2,3]],mats[r.randrange(len(mats))],[((0,0),(1,.5),(0,1)),((0,0),(0,1),(1,.5))],True)
  return mb.mesh()

# ---- light
def sky2(strength,zen,mid,hor,warm,sun_glow,cover=.5,edge='#FFF3E2',shade='#B9BECB'):
  """morning/evening sky with lit cumulus and thin high cloud, colour already changing low over the roofs"""
  w=bpy.data.worlds.new('Sky');s=bpy.context.scene;s.world=w;w.use_nodes=True;g=G(w.node_tree);tc=g.n('TexCoord').outputs['Generated'];sp=g.n('SeparateXYZ',{0:tc});z=g.m('MAXIMUM',sp.outputs[2],0.)
  r=g.n('ValToRGB',{0:z});e=r.color_ramp.elements;e[0].position=0;e[0].color=hx(hor);e[1].position=.85;e[1].color=hx(zen);q=e.new(.13);q.color=hx(warm);q=e.new(.34);q.color=hx(mid);c=r.outputs[0]
  d=g.n('VectorMath',{0:tc,1:sun_glow[0]},operation='DOT_PRODUCT').outputs['Value'];gl=g.m('POWER',g.m('MAXIMUM',d,0),sun_glow[2])
  k=g.m('ADD',z,.16);pl=g.n('CombineXYZ',{0:g.m('DIVIDE',sp.outputs[0],k),1:g.m('DIVIDE',sp.outputs[1],k),2:0.})
  n=g.noise(pl,1.25,8,.58);n2=g.noise(g.n('Mapping',{'Vector':pl,'Location':(.10,-.05,0.)}),1.25,8,.58);cv=g.sm(n,cover,cover+.13);lt=g.m('ADD',.5,g.m('MULTIPLY',g.m('SUBTRACT',n,n2),6.),clamp=True)
  c=g.mix(g.m('MULTIPLY',cv,.88),c,g.mix(lt,hx(shade),hx(edge)));ci=g.sm(g.noise(g.n('Mapping',{'Vector':pl,'Scale':(.35,1.9,1.),'Rotation':(0,0,.5)}),1.6,6,.62),.50,.78);c=g.mix(g.m('MULTIPLY',ci,.38),c,hx(edge));c=g.mix(g.m('MULTIPLY',gl,.75,clamp=True),c,hx(sun_glow[1]))
  b=g.n('Background',{'Color':c,'Strength':strength});g.t.links.new(b.outputs[0],g.n('OutputWorld').inputs[0]);return w
def sky(strength=.8,zen='#5E86B8',hor='#DCE2E4',sun_glow=None):
  w=bpy.data.worlds.new('Hazy');s=bpy.context.scene;s.world=w;w.use_nodes=True;g=G(w.node_tree);tc=g.n('TexCoord').outputs['Generated'];z=g.n('SeparateXYZ',{0:tc}).outputs[2]
  r=g.n('ValToRGB',{0:z});e=r.color_ramp.elements;e[0].position=0;e[0].color=hx(hor);e[1].position=.75;e[1].color=hx(zen);c=r.outputs[0]
  n=g.noise(g.n('Mapping',{'Vector':tc,'Scale':(1.6,1.6,5.)}),1.8,6,.6);c=g.mix(g.m('MULTIPLY',g.sm(n,.48,.78),.5),c,hx('#F3EEE6'))
  if sun_glow:
    d=g.n('VectorMath',{0:tc,1:sun_glow[0]},operation='DOT_PRODUCT').outputs['Value'];c=g.mix(g.m('MULTIPLY',g.m('POWER',g.m('MAXIMUM',d,0),sun_glow[2]),.8,clamp=True),c,hx(sun_glow[1]))
  b=g.n('Background',{'Color':c,'Strength':strength});g.t.links.new(b.outputs[0],g.n('OutputWorld').inputs[0]);return w
def sun(c,energy,el,az,col='#FFE3BF',ang=1.2,name='SUN'):
  """az: compass direction the light comes FROM, degrees, 0=+X, 90=+Y"""
  l=bpy.data.lights.new(name,'SUN');l.energy=energy;l.color=hx(col)[:3];l.angle=math.radians(ang);o=bpy.data.objects.new(name,l);c.objects.link(o)
  e,a=math.radians(el),math.radians(az);d=Vector((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)));o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return o
def area(c,name,loc,to,size,energy,col='#FFFFFF',shape=None,cam=False):
  l=bpy.data.lights.new(name,'AREA');l.energy=energy;l.color=hx(col)[:3];l.shape='RECTANGLE';l.size,l.size_y=size;o=bpy.data.objects.new(name,l);c.objects.link(o);o.location=loc
  o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=cam;return o
def setup(exp=0.,look='AgX - Medium High Contrast'):
  s=bpy.context.scene;s.unit_settings.system='METRIC';s.render.fps=24;s.render.resolution_x=1600;s.render.resolution_y=900
  s.view_settings.view_transform='AgX';s.view_settings.look=look;s.view_settings.exposure=exp
  s.render.engine='BLENDER_EEVEE';e=s.eevee
  for k,v in dict(use_fast_gi=True,fast_gi_distance=0,shadow_pool_size='1024',use_raytracing=True,taa_render_samples=48,use_shadows=True,shadow_ray_count=2,shadow_step_count=6).items():
    try:setattr(e,k,v)
    except Exception as x:print('eevee',k,x)
def cam(name,p,t,lens,c=None):
  cd=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,cd);(c or bpy.context.scene.collection).objects.link(o);cd.lens=lens;cd.clip_start=.03;cd.clip_end=2500;o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();return o
def fresh():
  bpy.ops.wm.read_factory_settings(use_empty=True);_im.clear();_ph[0]=0;setup()
def save(path):
  tri=sum(len(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons)*2 for o in bpy.context.scene.objects if o.type=='MESH');print('approx tris',tri,'objects',len(bpy.context.scene.objects))
  bpy.data.orphans_purge(do_recursive=True);bpy.ops.wm.save_as_mainfile(filepath=path,compress=True);print('saved',os.path.getsize(path)//1024,'KB')
def common():
  """the building's palette"""
  pbr('brick','brick',4.,tint=(1.16,1.18,1.20,1),nrm=1.,grime=.4,wall=1.);pbr('brick_dark','brick',4.,tint=(.90,.90,.90,1),grime=.45,wall=.6);pbr('brick_light','brick',4.,tint=(1.34,1.36,1.38,1),grime=.35);pbr('redbrick','redbrick',4.,grime=.5)
  pbr('terracotta','terracotta',2.4,tint=hx('#EDEAE6'),flat=(hx('#8A6A58'),.35),grime=.2,streak=False);pbr('floorcream','floorcream',2.4);pbr('hallfloor','hallfloor',3.2,grime=.2,streak=False);pbr('paver','paver',10.,grime=.35,streak=False);pbr('granite','granite',1.6,grime=.4,streak=False)
  pbr('wall','plaster',3.,tint=hx('#FFFBF0'),nrm=.45,grime=0);pbr('waffle','plaster',3.,tint=hx('#FAF7EF'),nrm=.8,grime=.09,streak=False);pbr('trim','plaster',3.,tint=hx('#E3D8C6'),grime=.5)
  pbr('concrete','concrete',3.,grime=.4);pbr('ply','ply',1.2,spec=.5);pbr('desk','desk',1.6);pbr('slat','slat',1.6);pbr('darkwood','darkwood',1.6)
  flat('blackmetal','#1B1B1D',.38,.6);flat('frame','#2A2523',.42,.5);flat('steel','#A9ADB0',.28,1.);flat('black','#151516',.45);flat('white','#ECEAE4',.45);flat('rubber','#101010',.8)
  flat('blackplastic','#17181A',.42,spec=.4);flat('tablet','#26272B',.36);glass('glass')
def probe(c,lo,hi,res,dist=None):
  l=bpy.data.lightprobes.new('GI_VOLUME','VOLUME');o=bpy.data.objects.new('GI_VOLUME',l);c.objects.link(o);o.location=[(a+b)/2 for a,b in zip(lo,hi)];o.scale=[(b-a)/2 for a,b in zip(lo,hi)]
  l.resolution_x,l.resolution_y,l.resolution_z=res
  for k,v in dict(bake_samples=512,surfel_density=14,capture_distance=dist or 25,capture_world=True,capture_indirect=True,capture_emission=True,clamp_indirect=0.,normal_bias=.1,facing_bias=.5,intensity=1.6).items():
    try:setattr(l,k,v)
    except Exception as e:print('probe',k,e)
  return o

def sky_suns(c,zen=2.6,w=1.1,e=.9,cz='#D5E2F0',cw='#E8E6E0',ce='#E0E6EE',azw=268,aze=100):
  """open-sky light with real shadows: very soft suns stand in for the sky dome (Eevee has no sky occlusion of its own)"""
  sun(c,zen,88,0,cz,95,'SKY_ZENITH');sun(c,w,42,azw,cw,60,'SKY_WEST');sun(c,e,45,aze,ce,60,'SKY_EAST')
def split_world(w,cam_k,amb_k):
  g=G(w.node_tree,False);bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');lp=g.n('LightPath').outputs[0];g.put(bg.inputs[1],g.m('ADD',g.m('MULTIPLY',lp,cam_k-amb_k),amb_k))
