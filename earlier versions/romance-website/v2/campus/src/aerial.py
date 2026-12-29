from lib import *
import lib
bpy.ops.wm.open_mainfile(filepath='/tmp/w/out/plaza.blend');s=bpy.context.scene;R=random.Random(8)
T0=Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Translation((-57,-3.5,-.64));XF=T0.inverted()
for o in list(bpy.data.objects):
  if o.name.startswith(('CAM_','CUPS','ID_','BAG','NOTE')) and o.parent is None or o.type in('LIGHT','CAMERA') or any(c.name=='LIGHT_MORNING' for c in o.users_collection):bpy.data.objects.remove(o)
for o in list(s.objects):
  if o.type!='MESH' and o.type!='EMPTY':continue
  if o.parent is None:o.matrix_world=XF@o.matrix_world
  if o.name.startswith('PHOTO_'):o.name='FAR_'+o.name
bpy.data.collections['LIGHT_DUSK'].name='FESTIVAL';fc=bpy.data.collections['FESTIVAL'];fc.hide_render=fc.hide_viewport=False
bpy.data.collections.remove(bpy.data.collections['LIGHT_MORNING'])
for w in list(bpy.data.worlds):bpy.data.worlds.remove(w)
bpy.context.view_layer.update()
# ---- every pane of the campus lifted into one object, each with its own 0-1 UV
V=[];U=[];M=[];cnt=0
for o in bpy.data.collections['CAMPUS'].objects:
  me=o.data;ids={i:m.name for i,m in enumerate(me.materials) if m and m.name.startswith('pane_')}
  if not ids:continue
  bm=bmesh.new();bm.from_mesh(me);uvl=bm.loops.layers.uv.active;kill=[]
  for f in bm.faces:
    if f.material_index in ids:
      if len(f.verts)==4 and f.calc_area()>.12:
        n=f.normal;uv=[Vector(l[uvl].uv) for l in f.loops];lo=(min(a.x for a in uv),min(a.y for a in uv));hi=(max(a.x for a in uv),max(a.y for a in uv))
        V.append([o.matrix_world@(v.co+n*.004) for v in f.verts]);U.append(([((a.x-lo[0])/max(1e-5,hi[0]-lo[0]),(a.y-lo[1])/max(1e-5,hi[1]-lo[1])) for a in uv],[tuple(a) for a in uv]));M.append(ids[f.material_index]);kill.append(f)
  bmesh.ops.delete(bm,geom=kill,context='FACES');bm.to_mesh(me);bm.free()
print('panes',len(V))
# atlas-ready window glass: LIT 0..1 = share of rooms lit, PHOTO_SHARE = share of the lit ones that show a photograph
im=bpy.data.images.new('WINDOW_ATLAS',256,256);im.pixels=[.62,.58,.52,1.]*(256*256);im.pack()
def winmat(kind,thr):
  m=new('WINDOW_'+kind);g=G(m.node_tree);a=g.n('UVMap',uv_map='UVMap');b=g.n('UVMap',uv_map='Metres');sx=g.n('SeparateXYZ',{0:b});ri=g.n('Attribute',attribute_name='rnd').outputs['Fac'];ce=g.n('Attribute',attribute_name='cell').outputs['Fac'];st=g.m('ADD',.5,g.m('MULTIPLY',.5,g.m('SINE',g.m('MULTIPLY',sx.outputs[0],69.8))))
  h=lambda k:g.m('FRACT',g.m('MULTIPLY',ri,k));val=lambda n,v:(lambda q:(setattr(q,'name',n),setattr(q,'label',n),setattr(q.outputs[0],'default_value',v),q.outputs[0])[-1])(g.n('Value'))
  lit,share,gain,N=val('LIT',.5),val('PHOTO_SHARE',.5),val('GAIN',1.25),val('ATLAS_N',16.)
  bl=g.mix(st,hx('#6F6A5C'),hx('#D9D1BC'));k=g.m('LESS_THAN',ri,thr);base=g.mix(k,hx('#141A1B'),bl)
  on=g.m('LESS_THAN',h(17.31),lit);ph=g.m('LESS_THAN',h(53.7),share);ci=g.m('ADD',ce,.5);cy=g.m('FLOOR',g.m('DIVIDE',ci,N));cx=g.m('FLOOR',g.m('SUBTRACT',ci,g.m('MULTIPLY',cy,N)))
  uv=g.n('SeparateXYZ',{0:a});at=g.n('TexImage',{'Vector':g.n('CombineXYZ',{0:g.m('DIVIDE',g.m('ADD',cx,uv.outputs[0]),N),1:g.m('DIVIDE',g.m('ADD',cy,uv.outputs[1]),N)})},image=im)
  warm=g.mix(g.m('GREATER_THAN',h(7.7),.35),hx('#FFC98A'),hx('#F3F1E4'));room=g.mix(1.,warm,g.mix(g.m('MULTIPLY',k,.8),(1,1,1,1),g.mix(st,(.35,.33,.28,1),(1,.96,.86,1))),'MULTIPLY')
  em=g.mix(ph,room,at);g.out(g.n('BsdfPrincipled',{'Base Color':base,'Roughness':.5,'Coat Weight':1.,'Coat Roughness':.03,'Emission Color':em,'Emission Strength':g.m('MULTIPLY',g.m('MULTIPLY',on,g.n('SeparateXYZ',{0:g.n('ObjectInfo').outputs['Color']}).outputs[0]),g.m('MULTIPLY',gain,g.m('ADD',.6,g.m('MULTIPLY',h(31.3),.7))))}));return m
mt={'pane_blind':winmat('BLIND',.78),'pane_dark':winmat('DARK',.22),'pane_sky':winmat('SKY',.40)};mats=list(mt)
WC=coll('WINDOWS_SET')
# a fixed random picture cell for every pane, never the same picture as any of its nearest neighbours (the atlas repeats every 85 pictures)
from mathutils.kdtree import KDTree
Q=[sum(v,Vector())/4 for v in V];kd=KDTree(len(Q));[kd.insert(q,i) for i,q in enumerate(Q)];kd.balance();key=lambda c:((15-c//16)*16+c%16)%85;CE=[-1]*len(Q);R3=random.Random(5);RN=[R3.random() for _ in Q]
for i,q in enumerate(Q):
  near={key(CE[j]) for _,j,_ in kd.find_n(q,40) if CE[j]>=0};CE[i]=R3.choice([c for c in range(256) if key(c) not in near])
IDX=list(range(len(V)))
for w_ in range(6):
  ix=[i for i in range(len(V)) if R.random()<1/(6-w_)] if w_<5 else list(range(len(V)))
  me=bpy.data.meshes.new(f'WINDOWS_{w_+1}');me.from_pydata([v for i in ix for v in V[i]],[],[[4*i+j for j in range(4)] for i in range(len(ix))])
  a=me.uv_layers.new(name='UVMap');b=me.uv_layers.new(name='Metres');a.data.foreach_set('uv',[x for i in ix for p in U[i][0] for x in p]);b.data.foreach_set('uv',[x for i in ix for p in U[i][1] for x in p])
  for k in mats:me.materials.append(mt[k])
  for n_,src in(('rnd',RN),('cell',CE)):me.attributes.new(n_,'FLOAT','FACE').data.foreach_set('value',[float(src[IDX[i]]) for i in ix])
  me.polygons.foreach_set('material_index',[mats.index(M[i]) for i in ix]);wo=bpy.data.objects.new(f'WINDOWS_{w_+1}',me);WC.objects.link(wo);wo.color=(1,1,1,1)
  if w_<5:
    if w_==0:Vall,Uall=list(V),list(U)
    st_=set(ix);IDX=[v for i,v in enumerate(IDX) if i not in st_];V=[v for i,v in enumerate(V) if i not in st_];U=[v for i,v in enumerate(U) if i not in st_];M=[v for i,v in enumerate(M) if i not in st_]
V=Vall
# ---- rooftops: tanks, condensers, ducts, parapet lights, a green room or two
RF=coll('ROOFTOPS');exec(open('/tmp/w/roofs.py').read());flat('tankblack','#1D1E20',.45);flat('acgrey','#A3A29C',.5);flat('louvre','#3A3B3C',.6);flat('galv','#A9ACAC',.4,.8)
def mk(n,f):b=MB(n);f(b);return b.mesh()
def acu(b):
  b.box((0,0,.45),(.95,.40,.72),'acgrey',.02);b.lathe([(0,0),(.27,0),(.29,.01),(.27,.02)],'louvre',M=Matrix.Translation((.10,-.205,.47))@Matrix.Rotation(math.pi/2,4,'X'),n=20)
  for x in(-.35,.35):b.box((x,0,.05),(.06,.46,.10),'galv')
def tank(b):b.lathe([(0,0),(.72,0),(.72,.25),(.75,.28),(.72,.31),(.72,.60),(.75,.63),(.72,.66),(.72,1.0),(.75,1.03),(.70,1.08),(.32,1.32),(.30,1.42),(0,1.44)],'tankblack',n=28)
def duct(b):
  b.box((0,0,.55),(5.,.7,.55),'galv',.02);[b.box((x,0,.14),(.08,.6,.28),'galv') for x in(-2,-.7,.7,2)];b.box((2.4,0,.9),(.7,.7,1.2),'galv',.02)
ma,mtk,md=mk('acu',acu),mk('tank',tank),mk('duct',duct);dg=bpy.context.evaluated_depsgraph_get()
def top(x,y):
  h,p,n,i,o,m=s.ray_cast(dg,Vector((x,y,70)),Vector((0,0,-1)));return p.z if h and n.z>.9 else None
def put(m_,n,x,y,rz):
  z=top(x,y)
  if z is None or z<18 or any(a-1.2<x<c+1.2 and b-1.2<y<d+1.2 for a,b,c,d in TERR):return
  if any(abs((top(x+a,y+b) or -9)-z)>.1 for a,b in((.8,0),(-.8,0),(0,.8),(0,-.8))):return
  inst(m_,n,RF,(x,y,z),rz)
for sy in(1,-1):
  for i in range(34):
    x=-48+i*2.75+R.gauss(0,.2);put(ma,'ACU',x,sy*(17.2+R.gauss(0,.15)),0 if sy<0 else math.pi)
    if i%2:put(ma,'ACU',x+.4,sy*(33.+R.gauss(0,.2)),0)
  for i in range(9):put(mtk,'TANK',-45+i*10.5+R.uniform(-2,2),sy*R.uniform(20,31),0);put(md,'DUCT',-42+i*10.5,sy*R.uniform(21,30),R.choice((0,math.pi/2)))
for i in range(26):put(R.choice((ma,ma,mtk,md)),'ROOF_U',R.uniform(58,98),R.uniform(-34,2),R.choice((0,1.57)))
for i in range(8):put(R.choice((ma,mtk)),'ROOF_U',R.uniform(-76,-54),R.uniform(-30,30),0)
print('roof items',len(RF.objects))
# neighbours light up too
for m in bpy.data.materials:
  if m.node_tree and m.name.startswith('city'):
    for n in m.node_tree.nodes:
      if n.name.startswith('LIT'):n.outputs[0].default_value=.42
# street lamps and plaza lamps glow
g=bpy.data.materials['lampglow'].node_tree;next(n for n in g.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value=9
# ---- 40 whole windows that hold a photograph, chosen among those the hero camera can see
HERO=Vector((60,-32,64));AIM=Vector((6,6,5));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
rows={}
for q in V:
  n=(q[1]-q[0]).cross(q[2]-q[0]).normalized();c=sum(q,Vector())/4;z0=min(v.z for v in q);z1=max(v.z for v in q)
  if abs(n.z)>.1 or z1-z0<1.0:continue
  t=Vector((-n.y,n.x,0));us=[v.dot(t) for v in q];rows.setdefault((round(n.x,1),round(n.y,1),round(c.dot(n),1),round(z0,1),round(z1,1)),[]).append((min(us),max(us),n.copy(),t))
win=[]
for k,l in rows.items():
  l.sort(key=lambda a:a[0]);g=[l[0]]
  for a in l[1:]+[None]:
    if a and a[0]-g[-1][1]<.25:g.append(a);continue
    win.append((g[0][0],g[-1][1],k[3],k[4],k[2],g[0][2],g[0][3]));g=[a]
cand=[]
for u0,u1,z0,z1,d,n,t in win:
  h=z1-z0;w=min(u1-u0,h*1.55)
  if w<1.3:continue
  c=n*d+t*((u0+u1)/2)+Vector((0,0,(z0+z1)/2));v=HERO-c
  if v.normalized().dot(n)<.17:continue
  p0=c+n*.35;hit=s.ray_cast(dg,p0,(HERO-p0).normalized(),distance=(HERO-p0).length-1)
  if hit[0]:continue
  cand.append((c,w,h,n))
R.shuffle(cand);pk=[]
for c in sorted(cand,key=lambda c:(HERO-c[0]).length+R.uniform(0,40)):
  if len(pk)<40 and all((c[0]-q[0]).length>3.2 for q in pk):pk.append(c)
lib._ph[0]=0;PH=coll('PHOTO_WINDOWS')
for c,w,h,n in pk:photo(w,h,c+n*.03,math.atan2(n.y,n.x),PH,color='#D8CFC0',em=.9)
print('photo windows',len(pk),'of',len(cand))
LG=coll('LIGHT');w=sky(1.,'#22356E','#C99A94',((-.93,-.30,.06),'#FFB070',3.));split_world(w,.75,.16);sun(LG,.45,9,198,'#FFA98A',5.,'SUN_LOW');sky_suns(LG,.95,.40,.22,'#6F8FE6','#A9A6DC','#6F86D8',azw=195,aze=20)
for x,y in((14,-8),(14,8),(30,3),(44,4),(56,3),(-36,0),(-10,0),(60,24)):
  l=bpy.data.lights.new('PLAZA_GLOW','POINT');l.energy=210;l.color=hx('#FFBE78')[:3];l.shadow_soft_size=1.2;o=bpy.data.objects.new('PLAZA_GLOW',l);LG.objects.link(o);o.location=(x,y,5.2)
for a,b,c,d in TERR:
  for x in(a+(c-a)*.27,a+(c-a)*.73):
    l=bpy.data.lights.new('TERRACE_GLOW','POINT');l.energy=210;l.color=hx('#FFD7A4')[:3];l.shadow_soft_size=.8;o=bpy.data.objects.new('TERRACE_GLOW',l);LG.objects.link(o);o.location=(x,(b+d)/2,RZ+2.7)
setup(.6);s.camera=cam('CAM_hero',HERO,AIM,25);cam('CAM_high',(-70,-78,92),(10,0,6),30);cam('CAM_top',(6,0,150),(6.01,0,0),28);cam('CAM_fall',(38,2,58),(56,3,0),24);cam('CAM_dive',(20,-2,46),(-40,0,10),20)
save('/tmp/w/out/aerial.blend')
