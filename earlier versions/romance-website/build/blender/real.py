# The campus, made real: cladding, paving, painted floor, glass, leaves, lamps and sky. Writes real.blend
import bpy,math,random,json,numpy as np
from mathutils import Vector,Matrix
bpy.ops.wm.open_mainfile(filepath='/root/b/NSU-campus-scene.blend')
S=bpy.context.scene;random.seed(4);rng=np.random.default_rng(4)

# ---------- node helpers
class G:
  def __init__(s,nt):s.t=nt;nt.nodes.clear()
  def n(s,ty,inp={},**kw):
    x=s.t.nodes.new('ShaderNode'+ty)
    for k,v in kw.items():setattr(x,k,v)
    for k,v in inp.items():s.put(x.inputs[k],v)
    return x
  def put(s,sock,v):
    if isinstance(v,bpy.types.NodeSocket):s.t.links.new(v,sock)
    elif hasattr(v,'outputs'):s.t.links.new(v.outputs[0],sock)
    else:
      try:sock.default_value=v
      except Exception:sock.default_value=(*v,1)
  def m(s,op,a,b=0,c=0,clamp=False):
    x=s.t.nodes.new('ShaderNodeMath');x.operation=op;x.use_clamp=clamp
    for i,v in enumerate((a,b,c)):s.put(x.inputs[i],v)
    return x.outputs[0]
  def v(s,op,a,b=(0,0,0)):
    x=s.t.nodes.new('ShaderNodeVectorMath');x.operation=op;s.put(x.inputs[0],a);s.put(x.inputs[1],b)
    return x.outputs['Value' if op in('DOT_PRODUCT','LENGTH','DISTANCE') else 'Vector']
  def mix(s,f,a,b,ty='MIX'):
    x=s.t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type=ty
    s.put(x.inputs['Factor'],f)
    ins=[i for i in x.inputs if i.type=='RGBA'];s.put(ins[0],a);s.put(ins[1],b)
    return next(o for o in x.outputs if o.type=='RGBA')
  def sm(s,x,a,b):
    r=s.t.nodes.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';s.put(r.inputs[0],x);r.inputs[1].default_value=a;r.inputs[2].default_value=b
    return r.outputs[0]
  def noise(s,vec,scale,det=3,rough=.55):
    return s.n('TexNoise',{'Vector':vec,'Scale':scale,'Detail':det,'Roughness':rough}).outputs[0]
  def flat(s):  # metres along the wall and up, or metres on the ground
    g=s.n('NewGeometry');p=g.outputs['Position'];N=g.outputs['True Normal']
    sn=s.n('SeparateXYZ',{0:N});sp=s.n('SeparateXYZ',{0:p})
    l=s.m('SQRT',s.m('MAXIMUM',s.m('ADD',s.m('MULTIPLY',sn.outputs[0],sn.outputs[0]),s.m('MULTIPLY',sn.outputs[1],sn.outputs[1])),1e-6))
    u=s.m('DIVIDE',s.m('SUBTRACT',s.m('MULTIPLY',sp.outputs[1],sn.outputs[0]),s.m('MULTIPLY',sp.outputs[0],sn.outputs[1])),l)
    up=s.m('GREATER_THAN',s.m('ABSOLUTE',sn.outputs[2]),.7)
    U=s.m('ADD',s.m('MULTIPLY',u,s.m('SUBTRACT',1,up)),s.m('MULTIPLY',sp.outputs[0],up))
    W=s.m('ADD',s.m('MULTIPLY',sp.outputs[2],s.m('SUBTRACT',1,up)),s.m('MULTIPLY',sp.outputs[1],up))
    return s.n('CombineXYZ',{0:U,1:W}).outputs[0],p,N,sp,up,U,W
  def out(s,b):
    o=s.n('OutputMaterial');s.t.links.new(b.outputs[0],o.inputs[0])

def base(m):
  b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
  return tuple(b.inputs['Base Color'].default_value[:3])
def tint(c,k,s=1.):  # deepen and desaturate the model's flat colours
  g=.3*c[0]+.5*c[1]+.2*c[2];return tuple(max(0,(g+(x-g)*s)*k) for x in c)

def cladding(m,c,w=.245,h=.074,joint=.006,vary=.16,bump=.35):
  g=G(m.node_tree);uv,p,N,sp,up,U,W=g.flat()
  b=g.n('TexBrick',{'Vector':uv,'Scale':1.,'Mortar Size':joint,'Mortar Smooth':.2,'Bias':0.,'Brick Width':w,'Row Height':h,'Color1':(*[x*(1-vary) for x in c],1),'Color2':(*[min(1,x*(1+vary)) for x in c],1),'Mortar':(*[x*.62 for x in c],1)})
  streak=g.noise(g.n('Mapping',{'Vector':p,'Scale':(1.4,1.4,.07)}),1.,5,.6);broad=g.noise(p,.16,4)
  dirt=g.m('MULTIPLY',g.sm(streak,.30,.62),g.sm(broad,.22,.6))
  col=g.mix(1.,b.outputs[0],g.mix(dirt,(.80,.77,.74),(1.05,1.03,1.)),'MULTIPLY')
  fine=g.noise(p,60.,2)
  hgt=g.m('ADD',g.m('MULTIPLY',b.outputs[1],-1.),g.m('MULTIPLY',fine,.25))
  bm=g.n('Bump',{'Height':hgt,'Strength':bump,'Distance':.006})
  g.out(g.n('BsdfPrincipled',{'Base Color':col,'Roughness':g.m('ADD',.62,g.m('MULTIPLY',fine,.25)),'Normal':bm}))
def plaster(m,c,rough=.8,stain=.5):
  g=G(m.node_tree);uv,p,N,sp,up,U,W=g.flat()
  streak=g.noise(g.n('Mapping',{'Vector':p,'Scale':(1.2,1.2,.08)}),1.,5,.6);broad=g.noise(p,.35,5)
  col=g.mix(g.m('MULTIPLY',g.m('MULTIPLY',streak,broad),2.6*stain,clamp=True),c,[x*.55 for x in c])
  bm=g.n('Bump',{'Height':g.noise(p,35.,3),'Strength':.12,'Distance':.01})
  g.out(g.n('BsdfPrincipled',{'Base Color':col,'Roughness':rough,'Normal':bm}))
def paving(m,c,t=.30,wet=1.,vary=.13):
  g=G(m.node_tree);uv,p,N,sp,up,U,W=g.flat()
  b=g.n('TexBrick',{'Vector':uv,'Scale':1.,'Mortar Size':.004,'Mortar Smooth':.3,'Brick Width':t,'Row Height':t,'Color1':(*[x*(1-vary) for x in c],1),'Color2':(*[min(1,x*(1+vary)) for x in c],1),'Mortar':(*[x*.4 for x in c],1)},offset=0.)
  n=g.noise(p,.22,5,.6);d=g.noise(p,2.4,6,.65)
  pud=g.m('MULTIPLY',g.sm(n,.47,.60),wet)                              # where last night's rain still lies
  damp=g.m('MULTIPLY',g.sm(n,.33,.55),wet)
  col=g.mix(g.m('MULTIPLY',g.sm(d,.35,.75),.45),b.outputs[0],[x*.45 for x in c])
  col=g.mix(damp,col,g.mix(1.,col,(.52,.50,.50),'MULTIPLY'))
  r=g.m('ADD',g.m('MULTIPLY',g.m('SUBTRACT',1.,damp),.30),g.m('ADD',.13,g.m('MULTIPLY',d,.16)))
  r=g.m('ADD',g.m('MULTIPLY',r,g.m('SUBTRACT',1.,pud)),g.m('MULTIPLY',pud,.035))
  hgt=g.m('MULTIPLY',g.m('ADD',g.m('MULTIPLY',b.outputs[1],-1.),g.m('MULTIPLY',g.noise(p,9.,4),.5)),g.m('SUBTRACT',1.,pud))
  bm=g.n('Bump',{'Height':hgt,'Strength':.28,'Distance':.006})
  g.out(g.n('BsdfPrincipled',{'Base Color':col,'Roughness':r,'Specular IOR Level':.6,'Normal':bm}))
def glazing(m,seed,lit):
  g=G(m.node_tree);uv,p,N,sp,up,U,W=g.flat()
  cell=g.n('CombineXYZ',{0:g.m('FLOOR',g.m('DIVIDE',U,1.55)),1:g.m('FLOOR',g.m('DIVIDE',W,3.4)),2:g.m('FLOOR',g.m('MULTIPLY',g.v('DOT_PRODUCT',p,N),.4))})
  room=g.n('CombineXYZ',{0:g.m('FLOOR',g.m('DIVIDE',U,6.2)),1:g.m('FLOOR',g.m('DIVIDE',W,3.4)),2:g.m('FLOOR',g.m('MULTIPLY',g.v('DOT_PRODUCT',p,N),.4))})
  a=g.n('TexWhiteNoise',{'Vector':cell});q=g.n('TexWhiteNoise',{'Vector':room});q1=q.outputs['Value']
  on=g.m('MULTIPLY',g.m('LESS_THAN',q1,lit),g.m('GREATER_THAN',a.outputs['Value'],.18))
  f=g.m('FRACT',g.m('DIVIDE',W,3.4));u=g.m('FRACT',g.m('DIVIDE',U,1.55))
  blind=g.m('ADD',.72,g.m('MULTIPLY',g.m('SINE',g.m('MULTIPLY',W,150.)),.22))
  half=g.m('GREATER_THAN',f,g.m('ADD',.30,g.m('MULTIPLY',a.outputs['Value'],.5)))
  tube=g.m('MULTIPLY',g.sm(g.m('ABSOLUTE',g.m('SUBTRACT',f,.80)),.035,.010),g.m('GREATER_THAN',g.m('FRACT',g.m('MULTIPLY',U,.45)),.35))
  clutter=g.noise(g.n('Mapping',{'Vector':uv,'Scale':(1.6,2.4,1.)}),1.3,4,.7)
  inside=g.m('ADD',g.m('MULTIPLY',g.m('ADD',.18,g.m('MULTIPLY',g.sm(clutter,.2,.9),.35)),g.m('ADD',.35,f)),g.m('MULTIPLY',tube,5.))
  br=g.m('ADD',g.m('MULTIPLY',half,g.m('MULTIPLY',blind,.75)),g.m('MULTIPLY',g.m('SUBTRACT',1.,half),inside))
  warm=g.m('GREATER_THAN',q.outputs['Color'],.5) if 0 else g.m('GREATER_THAN',g.m('FRACT',g.m('MULTIPLY',q1,37.)),.34)
  ec=g.mix(warm,(.78,.93,1.),(1.,.60,.27))
  val=g.n('Value');val.name='WIN';val.outputs[0].default_value=1.
  wob=g.noise(p,.55,2);bm=g.n('Bump',{'Height':wob,'Strength':.018,'Distance':.3})
  g.out(g.n('BsdfPrincipled',{'Base Color':(.012,.020,.024),'Roughness':.03,'IOR':1.9,'Normal':bm,'Emission Color':ec,'Emission Strength':g.m('MULTIPLY',g.m('MULTIPLY',on,br),g.m('MULTIPLY',val,2.6))}))
def metal(m,c,r=.35,me=1.):
  g=G(m.node_tree);p=g.n('NewGeometry').outputs['Position']
  g.out(g.n('BsdfPrincipled',{'Base Color':c,'Metallic':me,'Roughness':g.m('ADD',r-.1,g.m('MULTIPLY',g.noise(p,7.,4),.25))}))
def simple(m,c,r=.6,amt=.35,sc=6.):
  g=G(m.node_tree);p=g.n('NewGeometry').outputs['Position'];n=g.noise(p,sc,5,.6)
  g.out(g.n('BsdfPrincipled',{'Base Color':g.mix(g.m('MULTIPLY',n,amt*2,clamp=True),c,[x*.45 for x in c]),'Roughness':r,'Normal':g.n('Bump',{'Height':n,'Strength':.2,'Distance':.02})}))
def glow(m,c,k,name):
  g=G(m.node_tree);v=g.n('Value');v.name=name;v.outputs[0].default_value=1.
  g.out(g.n('BsdfPrincipled',{'Base Color':(.8,.75,.65),'Roughness':.4,'Emission Color':c,'Emission Strength':g.m('MULTIPLY',v,k)}))

WALL=(.560,.390,.270)     # the peach-beige clay tile in Anik's friends' own photographs
for m in list(bpy.data.materials):
  k=m.name.replace('NSU_','');c=base(m) if m.node_tree and any(n.type=='BSDF_PRINCIPLED' for n in m.node_tree.nodes) else (.5,.5,.5)
  if k in('brick','brick_in'):cladding(m,WALL)
  elif k=='brick_lt':cladding(m,tuple(x*1.10 for x in WALL))
  elif k=='brick_rev':cladding(m,tuple(x*.80 for x in WALL))
  elif k in('creamwall','cream_br','stucco','cream','sill','cream_sh','white','loggiawall','concrete','shopwall','panel','panel_u','terrace','hallceil','waffle','coffer','soffit','bridgeceil','buffstone'):plaster(m,tint(c,.66,.9))
  elif k in('buffbrick','redbrick','redbrick_rev','redtile','stone','terracotta'):cladding(m,tint(c,.62,.95),.22,.072,.008,.22)
  elif k in('stonewall','slate','slatewall','bluestone','greystone','granite','greenslate'):cladding(m,tint(c,.55,.8),.62,.31,.006,.25,.6)
  elif k in('tile_o','tile_b','pave','courtfloor','gardenfloor','lobbyfloor','hallfloor','hallfloor2','floor','loggiafloor','redpave','underlay'):paving(m,tint(c,.60,.85),.30)
  elif k in('ring_br','ring_br2'):paving(m,(.330,.280,.300),.30)
  elif k in('ring_y','ring_c'):paving(m,(.620,.530,.320),.30)
  elif k in('step','riser','gstep','griser','nosing'):paving(m,tint(c,.55,.8),.9,.7,.08)
  elif k=='grate':metal(m,(.06,.06,.065),.45)
  elif k in('gdark','gsky','blind'):glazing(m,1,.34)
  elif k.startswith('mir_'):glazing(m,2,.16)
  elif k in('frame','blackmetal','darkmetal'):metal(m,(.045,.045,.05),.4,.7)
  elif k in('steel','lamppost'):metal(m,(.42,.44,.46),.3)
  elif k in('truss','brace','seam'):metal(m,(.050,.075,.055),.45,.4)
  elif k=='bridge_glass':
    g=G(m.node_tree);g.out(g.n('BsdfPrincipled',{'Base Color':(.75,.60,.36),'Roughness':.06,'Alpha':.22}))
  elif k in('bark','trunk'):simple(m,(.085,.060,.042),.85,.6,9.)
  elif k=='soil':simple(m,(.030,.020,.014),.95,.5,14.)
  elif k in('lawn','cityground'):simple(m,(.040,.075,.018),.9,.6,3.)
  elif k=='asphalt':simple(m,(.045,.046,.050),.55,.4,2.)
  elif k=='lampglow':glow(m,(1.,.68,.36),14.,'LAMP')
  elif k=='tube':glow(m,(1.,.93,.80),9.,'LAMP')
  elif k in('goldletter','whiteletter'):glow(m,(1.,.80,.50),4.,'LAMP')
  elif k=='water':
    g=G(m.node_tree);p=g.n('NewGeometry').outputs['Position'];g.out(g.n('BsdfPrincipled',{'Base Color':(.01,.03,.03),'Roughness':.02,'IOR':1.4,'Normal':g.n('Bump',{'Height':g.noise(p,3.,3),'Strength':.25,'Distance':.05})}))
  elif k.startswith('ctx') :plaster(m,tint(c,.42,.7),.85,.9)
  elif k in('leaf','soft','shrub','feather','boug','marigold','leafstem'):pass
  elif m.node_tree and len(m.node_tree.nodes):simple(m,tint(c,.7,.9),.6,.25)

# ---------- city: windows that somebody left on
ctx=[m for m in bpy.data.materials if m.name.startswith('NSU_ctx') and m.name!='NSU_ctxroof']
for m in ctx:
  g=G.__new__(G);g.t=m.node_tree;uv,p,N,sp,up,U,W=g.flat()
  b=next(n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED')
  cu,cw=g.m('DIVIDE',U,2.9),g.m('DIVIDE',W,3.2);h=g.n('TexWhiteNoise',{'Vector':g.n('CombineXYZ',{0:g.m('FLOOR',cu),1:g.m('FLOOR',cw),2:g.m('FLOOR',g.m('MULTIPLY',g.v('DOT_PRODUCT',p,N),.3))})}).outputs['Value']
  fu,fw=g.m('FRACT',cu),g.m('FRACT',cw)
  bx=g.m('MULTIPLY',g.m('LESS_THAN',g.m('ABSOLUTE',g.m('SUBTRACT',fu,.5)),.29),g.m('LESS_THAN',g.m('ABSOLUTE',g.m('SUBTRACT',fw,.52)),.25))
  bx=g.m('MULTIPLY',bx,g.m('SUBTRACT',1.,up));v=g.n('Value');v.name='CITY';v.outputs[0].default_value=1.
  lit=g.m('MULTIPLY',bx,g.m('LESS_THAN',h,.30))
  old=b.inputs['Base Color'].links[0].from_socket;g.put(b.inputs['Base Color'],g.mix(bx,old,(.02,.025,.03)))
  g.put(b.inputs['Emission Color'],g.mix(g.m('LESS_THAN',h,.23),(.80,.92,1.),(1.,.55,.22)));g.put(b.inputs['Emission Strength'],g.m('MULTIPLY',g.m('MULTIPLY',lit,v),g.m('ADD',.5,g.m('MULTIPLY',h,6.))))

# ---------- leaves: every blob in the model becomes a branch full of real ones
def leafmat(name,c,tr):
  m=bpy.data.materials.new(name);g=G(m.node_tree)
  r=g.n('ObjectInfo').outputs['Random'];col=g.mix(r,[x*.55 for x in c],[min(1,x*1.5) for x in c])
  g.out(g.n('BsdfPrincipled',{'Base Color':col,'Roughness':.42,'Specular IOR Level':.45,'Transmission Weight':0.,'Subsurface Weight':0.}));b=[n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED'][0]
  t=g.n('BsdfTranslucent',{'Color':g.mix(.5,col,(.35,.45,.05))});mx=g.n('MixShader',{0:tr,1:b.outputs[0],2:t.outputs[0]});o=[n for n in g.t.nodes if n.type=='OUTPUT_MATERIAL'][0];g.t.links.new(mx.outputs[0],o.inputs[0])
  return m
def spray(name,mat,n,ln,wd,R,flat=False):  # a small spray of bent leaves
  V=[];F=[]
  for i in range(n):
    d=Vector(rng.normal(size=3));d.normalize();o=d*R*(.25+.75*random.random());ax=(d+Vector(rng.normal(size=3))*.55+Vector((0,0,-.25))).normalized()
    s=ax.cross(Vector(rng.normal(size=3))).normalized();up=s.cross(ax);L=ln*(.7+.6*random.random());w=wd*L/ln
    b=len(V)
    for t,q,z in((0,0,0),(.30,.5,.06),(.30,-.5,.06),(.30,0,0),(.68,.40,-.02),(.68,-.40,-.02),(.68,0,-.07),(1,0,-.22)):V.append(o+ax*L*t+s*w*q+up*L*z)
    F+=[(b,b+3,b+1),(b,b+2,b+3),(b+1,b+3,b+6,b+4),(b+3,b+2,b+5,b+6),(b+4,b+6,b+7),(b+6,b+5,b+7)]
  me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.materials.append(mat);me.shade_smooth();o=bpy.data.objects.new(name,me);return o
lib=bpy.data.collections.new('Sprays');S.collection.children.link(lib)
Lg=leafmat('Leaf_green',(.055,.115,.022),.38);Ls=leafmat('Leaf_soft',(.070,.135,.030),.42);Lb=leafmat('Bract',(.62,.020,.21),.45)
K={'Foliage_leaf':[spray(f'l{i}',Lg,16,.17,.070,.30) for i in range(3)],'Foliage_soft':[spray(f's{i}',Ls,20,.13,.050,.28) for i in range(3)],'Foliage_shrub':[spray(f'h{i}',Lg,18,.085,.040,.17) for i in range(3)],'Foliage_feather':[spray(f'f{i}',Ls,26,.30,.022,.36) for i in range(2)],'Foliage_boug':[spray(f'b{i}',Lb,30,.055,.045,.18) for i in range(2)]+[spray('bg',Lg,10,.08,.045,.18)]}
hide=bpy.data.collections.new('hidden');S.collection.children.link(hide)
for l in K.values():
  for o in l:hide.objects.link(o)
S.view_layers[0].layer_collection.children['hidden'].exclude=False
for o in hide.objects:o.location=(0,0,-400)
DENS={'Foliage_leaf':16,'Foliage_soft':17,'Foliage_shrub':42,'Foliage_feather':12,'Foliage_boug':60}
tot=0
for name,prot in K.items():
  o=bpy.data.objects[name];me=o.data;me.calc_loop_triangles();n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
  t=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('vertices',t);T=co[t].reshape(-1,3,3)
  cr=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);ar=np.linalg.norm(cr,axis=1)/2;nn=cr/(ar[:,None]*2+1e-9);c=T.mean(1)
  camp=(c[:,0]>-135)&(c[:,0]<115)&(c[:,1]>-60)&(c[:,1]<108);d=DENS[name]*np.where(camp,1.,.10);cnt=rng.poisson(ar*d)
  idx=np.repeat(np.arange(len(T)),cnt);r=rng.random((len(idx),2));q=np.sqrt(r[:,:1]);P=(1-q)*T[idx,0]+q*(1-r[:,1:])*T[idx,1]+q*r[:,1:]*T[idx,2]
  jit={'Foliage_shrub':.10,'Foliage_boug':.12}.get(name,.28);P=P+nn[idx]*rng.normal(-.05,jit,(len(idx),1))+rng.normal(0,.08,P.shape)
  sc=np.where(camp[idx],1.,2.6)*rng.uniform(.7,1.35,len(idx));tot+=len(idx)
  for j,pr in enumerate(prot):
    sel=np.arange(len(idx))%len(prot)==j;pts=P[sel];pm=bpy.data.meshes.new(f'{name}_pts{j}');pm.from_pydata(pts.tolist(),[],[])
    a=pm.attributes.new('rot','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',(rng.random((len(pts),3))*6.283).astype(np.float32).ravel())
    a=pm.attributes.new('siz','FLOAT','POINT');a.data.foreach_set('value',sc[sel].astype(np.float32))
    po=bpy.data.objects.new(f'{name}_sprays{j}',pm);S.collection.objects.link(po)
    ng=bpy.data.node_groups.new(f'{name}{j}','GeometryNodeTree');ng.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');ng.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    N=ng.nodes;I=N.new('NodeGroupInput');O=N.new('NodeGroupOutput');ip=N.new('GeometryNodeInstanceOnPoints');oi=N.new('GeometryNodeObjectInfo');oi.inputs[0].default_value=pr
    ar_=N.new('GeometryNodeInputNamedAttribute');ar_.data_type='FLOAT_VECTOR';ar_.inputs[0].default_value='rot';az=N.new('GeometryNodeInputNamedAttribute');az.data_type='FLOAT';az.inputs[0].default_value='siz'
    L=ng.links;L.new(I.outputs[0],ip.inputs['Points']);L.new(oi.outputs['Geometry'],ip.inputs['Instance']);L.new(ar_.outputs[0],ip.inputs['Rotation']);L.new(az.outputs[0],ip.inputs['Scale']);L.new(ip.outputs[0],O.inputs[0])
    po.modifiers.new('sprays','NODES').node_group=ng
  # the old blob stays inside, small and dark, so no tree is see-through
  vn=np.empty(n*3,np.float32);me.vertices.foreach_get('normal',vn);co2=co-vn.reshape(-1,3)*(.09 if name in('Foliage_shrub','Foliage_boug') else .42)
  me.vertices.foreach_set('co',co2.ravel());me.update();dk=bpy.data.materials.new(name+'_core');G(dk.node_tree).out(G(dk.node_tree).n('BsdfPrincipled',{'Base Color':(.010,.020,.006),'Roughness':1.}));me.materials.clear();me.materials.append(dk)
print('sprays',tot)

# ---------- the painted floor of the lower court (alpana), as it is on the real one
img=bpy.data.images.load('/root/b/alpana.png');am=bpy.data.materials.new('Alpana');g=G(am.node_tree)
R=8.6;cx,cy=-11.5,0.
p=g.n('NewGeometry').outputs['Position'];uv=g.v('ADD',g.v('DIVIDE',g.v('SUBTRACT',p,(cx-R,cy-R,0)),(2*R,2*R,1)))
tx=g.n('TexImage',{'Vector':uv},image=img);wear=g.noise(p,1.7,7,.7);n=g.noise(p,.22,5,.6);pud=g.sm(n,.47,.60)
g.out(g.n('BsdfPrincipled',{'Base Color':g.mix(.35,tx.outputs[0],(.20,.18,.16)),'Alpha':g.m('MULTIPLY',tx.outputs[1],g.sm(wear,.28,.50)),'Roughness':g.m('SUBTRACT',.36,g.m('MULTIPLY',pud,.31)),'Specular IOR Level':.6}))
me=bpy.data.meshes.new('Alpana');me.from_pydata([(cx-R,cy-R,-3.992),(cx+R,cy-R,-3.992),(cx+R,cy+R,-3.992),(cx-R,cy+R,-3.992)],[],[(0,1,2,3)]);me.materials.append(am);S.collection.objects.link(bpy.data.objects.new('Alpana',me))

# ---------- lights
for o in S.objects:
  if o.type=='LIGHT' and o.name.startswith('Lamp'):
    o.data.color=(1.,.70,.42);o.data.energy=85;o.data.shadow_soft_size=.16
def pt(x,y,z,e,c=(1,.72,.44),r=.07):
  l=bpy.data.lights.new('Extra','POINT');l.energy=e;l.color=c;l.shadow_soft_size=r;q=bpy.data.objects.new('Extra_lamp',l);q.location=(x,y,z);S.collection.objects.link(q)
bulb=bpy.data.materials.new('Bulb');glow(bulb,(1.,.80,.50),34.,'LAMP')
import bmesh
bm=bmesh.new()
for z in range(-15,16,2):              # the row of bulbs under the bridge roof, and the string along its edge
  for x in(17.05,20.35):bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.055,matrix=Matrix.Translation((x,-z,13.95)))
  if z%4==1:pt(18.7,-z,13.7,38,(1.,.70,.40))
me=bpy.data.meshes.new('Bulbs');bm.to_mesh(me);me.materials.append(bulb);S.collection.objects.link(bpy.data.objects.new('Bulbs',me))
for x in range(-32,34,11):             # warm floods that wash the two long facades
  for s in(1,-1):
    l=bpy.data.lights.new('Wash','AREA');l.energy=300;l.color=(1.,.72,.50);l.size=2.2;l.spread=math.radians(120);q=bpy.data.objects.new('Wash_lamp',l);q.location=(x,s*6.2,.6);q.rotation_euler=Vector((0,s*.62,1)).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(q)
# ---------- the front: uplit columns, a warm hall, and a branch of bougainvillea over the pavement
for z in(-11,-3.8,3.8,11):
  l=bpy.data.lights.new('Wash','AREA');l.energy=300;l.color=(1.,.72,.46);l.size=.5;l.spread=math.radians(80);q=bpy.data.objects.new('Wash_front',l);q.location=(-107.5,-z,2.4);q.rotation_euler=Vector((.42,0,1)).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(q)
pt(-126.4,-8.6,2.4,26,(1.,.84,.70),.25)
pts=[];gp=[]
for b in range(16):
  o=Vector((-124.4+random.uniform(-.7,.9),-(9.9+random.uniform(-1.2,2.4)),6.0+random.uniform(-.4,.6)));d=Vector((random.uniform(.1,.5),random.uniform(.2,1.),random.uniform(-.2,.15)));
  for i in range(26):
    o=o+d*.075;d=(d+Vector((random.uniform(-.1,.1),random.uniform(-.06,.12),-.055))).normalized()
    for k in range(2):(pts if i>10 and random.random()<.62 else gp).append(tuple(o+Vector(rng.normal(0,.075,3))))
for nm,P,pr in(('fb',pts,K['Foliage_boug'][0]),('fg',gp,K['Foliage_boug'][2])):
  for p in P:
    q=bpy.data.objects.new(nm,pr.data);q.location=p;q.rotation_euler=rng.random(3)*6.28;q.scale=[random.uniform(.5,.95)]*3;S.collection.objects.link(q)
bpy.ops.wm.save_as_mainfile(filepath='/root/b/real.blend',compress=False)
