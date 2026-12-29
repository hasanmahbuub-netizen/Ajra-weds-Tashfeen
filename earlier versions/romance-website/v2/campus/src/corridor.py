from lib import *
fresh();common();R=random.Random(12)
SET=coll('SET');PH=coll('PHOTOS');LG=coll('LIGHT');OUT=coll('OUTSIDE');PR=coll('PROPS');X=1.5;L=24.;H=3.05
flat('cork','#A58766',.92,var=.2);flat('alu','#C9CBCB',.35,.9);flat('pinred','#C32020',.3);flat('pinyel','#E2B21C',.3);flat('pinblue','#2050B0',.3);flat('paper','#EFEBDD',.8);flat('papery','#EFE3A8',.8);flat('papersky','#BFD9E6',.8);flat('paperpink','#EBC3C6',.8);flat('ink','#33363F',.8);flat('red','#B3161A',.35,coat=.4);flat('skirt','#7C5140',.5);flat('soil','#4A3A2C',.95,var=.3);flat('bark','#5A4A3C',.9,var=.3);flat('tape','#D8D2B8',.3);flat('tubeglow','#FFFFFF',.5,em=6,emc='#FFF4E2');flat('acwhite','#E9E8E3',.4);flat('navy','#1C2A55',.5);glass('dooglass','#E6ECEA')
mb=MB('FLOOR',SET);mb.quad((-X,-1,0),(X,-1,0),(X,L+.24,0),(-X,L+.24,0),'terracotta',[(-X,-1),(X,-1),(X,L+.24),(-X,L+.24)]);mb.box((X+.18,L/2,-.02),(.36,L+2,.04),'granite',.004);mb.obj()
cell=.75;ny=round((L+1)/cell);lit={(1,j) for j in range(2,ny,5)};lit|={(2,j) for j in range(2,ny,5)}
mb=MB('CEILING',SET);waffle(mb,-X,X,-1,L,H,'waffle',cell,.24,lit,'tubeglow',open=.62);mb.box((0,L/2,H+.40),(3.8,L+2.4,.2),'concrete');mb.obj()
# left: painted wall, doors, boards
doors=[(1.2,2.2),(10.4,11.4),(19.6,20.6)];mb=MB('WALL_LEFT',SET);ys=[-1.]+[q for d in doors for q in d]+[L]
for i in range(0,len(ys),2):mb.box((-X-.1,(ys[i]+ys[i+1])/2,H/2+.2),(.2,ys[i+1]-ys[i],H+.4),'wall',along=None);mb.box((-X+.009,(ys[i]+ys[i+1])/2,.055),(.018,ys[i+1]-ys[i],.11),'terracotta')
for a,b in doors:
  mb.box((-X-.1,(a+b)/2,(2.15+H+.4)/2),(.2,b-a,H+.4-2.15),'wall',along=None)
  for y in(a+.03,b-.03):mb.box((-X-.06,y,1.075),(.26,.07,2.15),'darkwood',.006)
  mb.box((-X-.06,(a+b)/2,2.12),(.26,b-a,.07),'darkwood',.006);w=b-a-.13;x=-X-.08
  for y in(a+.125,b-.125):mb.box((x,y,1.05),(.045,.12,2.06),'darkwood',.005)
  for z,h in((.14,.24),(.98,.16),(2.02,.12)):mb.box((x,(a+b)/2,z),(.044,w-.2,h),'darkwood',.005)
  mb.box((x,(a+b)/2,.58),(.025,w-.22,.70),'darkwood',.004);mb.quad((x,a+.18,1.05),(x,b-.18,1.05),(x,b-.18,1.97),(x,a+.18,1.97),'dooglass');mb.box((x-.4,(a+b)/2,1.3),(.02,1.6,2.6),'wall');mb.tube([(x+.05,b-.16,.98),(x+.05,b-.16,1.14)],.011,'steel')
  mb.box((-X+.012,b+.22,1.62),(.012,.24,.12),'navy',.003)
mb.obj()
# notice boards: aluminium frames, cork, prints pinned deep
nb=MB('NOTICE_BOARDS',SET);pins=('pinred','pinyel','pinblue');cnt=0
B=[(2.75,9.95),(11.95,19.15)]
for a,b in B:
  z0,z1=.88,2.28;nb.box((-X+.015,(a+b)/2,(z0+z1)/2),(.03,b-a,z1-z0),'cork')
  for z in(z0,z1):nb.box((-X+.026,(a+b)/2,z),(.052,b-a+.06,.045),'alu',.004)
  for y in(a,b,(a+b)/2):nb.box((-X+.026,y,(z0+z1)/2),(.052,.045,z1-z0),'alu',.004)
  # filler sheets first, photographs over them
  for k in range(34):
    w,h=(.21,.297) if R.random()<.75 else (.297,.21);y=R.uniform(a+.2,b-.2);z=R.uniform(z0+.2,z1-.2)
    if abs(y-(a+b)/2)<.17:y+=.4
    d=.0322+.0004*k;m=R.choice(('paper','paper','paper','papery','papersky','paperpink'));t=R.gauss(0,.05);nb.box((-X+d,y,z),(.0006,w,h),m,rot=(t,0,0),along=None)
    for q in range(7):nb.box((-X+d+.0008,y+(R.uniform(-.02,.0) if q else 0),z+h*.36-q*h*.105),(.0003,w*(.7 if q else .5),h*(.018 if q else .045)),'ink',rot=(t,0,0))
  half=[(a+.06,(a+b)/2-.05),((a+b)/2+.05,b-.06)]
  for y0,y1 in half:
    y=y0+.02;row=0
    rows=[(z1-.06,1),(z1-.52,1),(z1-.95,1)]
    for zt,_ in rows:
      y=y0+R.uniform(0,.12)
      while True:
        w,h=R.choice(((.42,.28),(.30,.40),(.36,.27),(.27,.36),(.45,.30),(.30,.30)))
        if y+w>y1:break
        z=zt-h/2-R.uniform(0,.06);z=max(z,z0+h/2+.04);cnt+=1;d=.049+.0012*(cnt%5);t=R.gauss(0,.03);photo(w,h,(-X+d,y+w/2,z),0,PH,tilt=t,lean=R.gauss(0,.006))
        nb.cyl((-X+d,y+w/2+R.gauss(0,.01),z+h/2-.018),.0065,.014,R.choice(pins),8,axis='X');y+=w+R.uniform(-.03,.05)
nb.obj();print('prints',cnt)
# right: brick piers, parapet, steel rails, open to the court
op=MB('WALL_RIGHT',SET);bay=4.;y=-1.
piers=[0,4,8,12,16,20,24]
for p in piers:op.box((X+.25,p,H/2+.2),(.5,.75,H+.4),'brick',along=None);op.box((X+.25,p,H-.02),(.62,.90,.10),'trim',.01)
op.box((X+.25,L/2,H+.12),(.46,L+2,.56),'brick_light',along=None);op.box((X+.25,L/2-.0,.13),(.46,L+2,.26),'brick_light',along=None);op.box((X+.22,L/2,.275),(.50,L+2,.035),'terracotta',.004)
for a,b in zip(piers[:-1],piers[1:]):
  for z,r in((.42,.012),(.56,.012),(.70,.012),(.84,.012),(1.02,.028)):op.tube([(X+.22,a+.37,z),(X+.22,b-.37,z)],r,'steel',10,False)
  for y in(a+1.2,b-1.2):op.box((X+.22,y,.64),(.05,.012,.74),'steel',.003)
op.obj()
# posters taped to the brick, slightly loose
for p,w,h,z in((4,.42,.594,1.72),(8,.42,.594,1.66),(12,.50,.40,1.75),(16,.42,.594,1.70),(20,.42,.594,1.68)):
  photo(w,h,(X-.004,p+R.gauss(0,.03),z),math.pi,PH,tilt=R.gauss(0,.02));tp=MB('TAPE',PR)
  for sy in(-1,1):
    for sz in(-1,1):tp.box((X-.0055,p+sy*w/2,z+sz*h/2),(.0006,.06,.022),'tape',rot=(sy*sz*.78,0,0))
  tp.obj()
# furniture
bn=MB('bench')
for i in range(5):bn.box((-.18+i*.09,0,.45),(.075,1.8,.035),'slat',.005)
for y in(-.75,.75):
  for x in(-.17,.17):bn.box((x,y,.215),(.045,.045,.43),'blackmetal')
  bn.box((0,y,.42),(.40,.045,.035),'blackmetal')
me=bn.mesh();inst(me,'BENCH_1',PR,(X-.28,6.,0));inst(me,'BENCH_2',PR,(X-.28,14.,0))
sh=[leafm('leaf_pothos','#3D6B22','#8DB54A'),leafm('leaf_croton','#5C6B1E','#B39A3A')];lf=[leafm('leaf_mango_a','#2C4519','#6B8636'),leafm('leaf_mango_b','#3C5A1E','#86A246')]
cl=[clump(f'pot{i}',sh,300,(.36,.20),70+i,fl=.12,flat_=.8) for i in range(3)]
pt=MB('POTS',PR)
for i,y in enumerate((1.3,9.9,10.6,18.2,22.6)):
  pt.lathe([(0,0),(.13,0),(.17,.26),(.185,.27),(.185,.31),(.16,.31),(.15,.27),(0,.27)],'terracotta',(X-.24,y,0),24);inst(cl[i%3],'POT_PLANT',PR,(X-.24,y,.50),sc=.30,rot=(0,0,i*1.3))
pt.obj()
ex=MB('EXTINGUISHER',PR);ex.lathe([(0,0),(.075,0),(.08,.02),(.08,.40),(.05,.47),(.02,.49),(.02,.53),(0,.53)],'red',(-X+.10,22.3,.75),20);ex.box((-X+.12,22.3,1.30),(.10,.025,.04),'black',.005);ex.tube([(-X+.10,22.3,1.28),(-X+.16,22.36,1.22),(-X+.17,22.37,.95)],.010,'black',8);ex.obj()
u=MB('FITTINGS',SET);u.tube([(-X+.02,-1,2.72),(-X+.02,L,2.72)],.012,'acwhite',8);u.tube([(-X+.02,2.45,2.72),(-X+.02,2.45,1.42)],.010,'acwhite',8);u.box((-X+.02,2.45,1.35),(.03,.15,.13),'acwhite',.005);u.box((-X+.10,14.5,2.55),(.18,.20,.04),'acwhite',.015);u.obj()
# the bridge doors at the far end, standing open
d=MB('END_DOORS',SET);dw=2.1;dh=2.45
for s in(-1,1):d.box((s*(dw/2+(X-dw/2)/2),L+.1,H/2+.2),(X-dw/2,.2,H+.4),'brick',along=None);d.box((s*(dw/2-.03),L+.08,dh/2),(.07,.24,dh),'frame',.005)
d.box((0,L+.1,(dh+H+.4)/2),(dw,.2,H+.4-dh),'brick',along=None);d.box((0,L+.08,dh-.03),(dw,.24,.07),'frame',.005)
for s in(-1,1):
  M=Matrix.Translation((s*(dw/2-.07),L+.16,0))@Matrix.Rotation(-s*math.radians(82),4,'Z');w=dw/2-.09
  for q in(.04,w-.04):d.box((-s*q,0,1.19),(.08,.045,2.36),'frame',.005,M=M)
  for z in(.09,1.05,2.33):d.box((-s*w/2,0,z),(w,.045,.10),'frame',.005,M=M)
  d.quad((-s*.08,0,.14),(-s*(w-.08),0,.14),(-s*(w-.08),0,2.28),(-s*.08,0,2.28),'dooglass',M=M);d.tube([(-s*(w-.05),-.05,.9),(-s*(w-.05),-.05,1.25)],.012,'steel',M=M)
d.obj()
with bpy.data.libraries.load('/tmp/w/out/bridge.blend') as (src,dst):dst.collections=['BRIDGE']
bc=bpy.data.collections['BRIDGE'];bc.name='BRIDGE_BEYOND';s_=bpy.context.scene;s_.collection.children.link(bc)
for o in list(bc.objects):
  if o.name.startswith('PORTAL_S'):bpy.data.objects.remove(o)
  else:o.location.y+=L+13.24
for q in(-1,1):sun_=None
# the campus around the bridge, only what can be seen from the doors, cut off at the end of this corridor
DY=L+13.24;NEED=('NAC_','SAC_','Admin_','SAC_blank_tower','NAC_court_facade','SAC_court_facade','Plaza_paving','Court_floor','NAC_loggia','NAC_lower_storeys','NAC_projecting_storey','NAC_undercroft','NAC_pilasters','NAC_ledge','Hanging_garden','Podium_walkway','Admin_court_face','Flying_stair','Court_stair','Court_colonnade','Lamp_posts','NAC_parapet','Plaza_edge_members','NAC_outer_loggia_frame','SAC_ledge','NAC_west_end','Bashundhara_context','Ring_paving','Palms','F_soft','F_shrub','F_boug','BOOTH_')
with bpy.data.libraries.load('/tmp/w/out/bridge.blend') as (src,dst):dst.objects=[n for n in src.objects if n.startswith(NEED)]
VW=coll('BRIDGE_VIEW');vo=[o for o in dst.objects if o and o.type=='MESH'];[VW.objects.link(o) for o in vo];bpy.context.view_layer.update()
for o in vo:
  mw=o.matrix_world.copy();ys=[(mw@Vector(c)).y for c in o.bound_box]
  if max(ys)<-12.9:bpy.data.objects.remove(o);continue
  if o.name.startswith(('F_','BOOTH_')):
    if o.name.startswith('F_') and min(ys)<-12.9:bpy.data.objects.remove(o);continue
    o.parent=None;o.matrix_world=Matrix.Translation((0,DY,0))@mw;continue
  o.parent=None;o.data=o.data.copy();o.data.transform(mw);o.matrix_world=Matrix.Translation((0,DY,0))
  if min(ys)<-12.9:
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,-12.9,0),plane_no=(0,-1,0),clear_outer=True);bm.to_mesh(o.data);bm.free()
print('view objects',len(VW.objects))
# the open sky of this set is brighter than the bridge's: hold the outside walls down to match
cp={}
for o in VW.objects:
  for sl in o.data.materials.keys() and range(len(o.data.materials)):
    m=o.data.materials[sl]
    if not m:continue
    if m not in cp.values():
      if m.name not in cp:
        k=m.copy();k.name='far_'+m.name;cp[m.name]=k
        for b in [n for n in k.node_tree.nodes if n.type=='BSDF_PRINCIPLED']:
          i=b.inputs['Base Color'];x=k.node_tree.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[7].default_value=(.58,.58,.58,1)
          if i.links:k.node_tree.links.new(i.links[0].from_socket,x.inputs[6])
          else:x.inputs[6].default_value=i.default_value
          k.node_tree.links.new(x.outputs[2],i)
      o.data.materials[sl]=cp[m.name]
bw=MB('BACK_WALL',SET);bw.box((0,-1.1,H/2),(3.4,.2,H+.4),'wall',along=None);bw.obj()
# the court beyond the rail
ob=MB('WING_ACROSS',OUT);ox=26.;ob.box((ox+3,-4.5,2),(6,57,36),'brick',along=None)
m=new('farpane');g=G(m.node_tree);uv=g.n('UVMap',uv_map='UVMap');sx=g.n('SeparateXYZ',{0:uv});ri=g.n('NewGeometry').outputs['Random Per Island'];st=g.m('ADD',.5,g.m('MULTIPLY',.5,g.m('SINE',g.m('MULTIPLY',sx.outputs[0],69.8))))
g.out(g.n('BsdfPrincipled',{'Base Color':g.mix(g.m('GREATER_THAN',ri,.5),hx('#141A1B'),g.mix(st,hx('#6F6A5C'),hx('#D9D1BC'))),'Roughness':.5,'Coat Weight':1.,'Coat Roughness':.03}))
for z in(-12.8,-9.2,-5.6,-2.,1.6,5.2,8.8,12.4,16.):
  for y in range(-30,24,6):
    for q in range(3):ob.quad((ox-.01,y-2.2+q*1.5+1.42,z+.45),(ox-.01,y-2.2+q*1.5,z+.45),(ox-.01,y-2.2+q*1.5,z+2.15),(ox-.01,y-2.2+q*1.5+1.42,z+2.15),'farpane',[(y+q*1.5+1.42,z),(y+q*1.5,z),(y+q*1.5,z+1.7),(y+q*1.5+1.42,z+1.7)])
    for q in range(4):ob.box((ox-.04,y-2.24+q*1.5,z+1.3),(.10,.07,1.75),'frame')
    ob.box((ox-.18,y,z+.36),(.40,5.0,.13),'trim');ob.box((ox-.18,y,z+2.28),(.40,5.0,.13),'trim')
for y in range(-27,24,12):ob.box((ox-.3,y,2),(.7,.9,36),'brick_light',along=None)
ob.quad((X+.6,-60,-14),(ox,-60,-14),(ox,L+.3,-14),(X+.6,L+.3,-14),'paver',[(0,-60),(24,-60),(24,24.3),(0,24.3)]);ob.obj()
t1=tree('tree_a',lf,'bark',9.,5,leaves=15000,leaf=(.20,.06));t2=tree('tree_b',lf,'bark',8.5,8,leaves=13000,leaf=(.19,.06))
for i,(me,x,y,z,r,s_) in enumerate(((t1,8.5,3,-9.6,.4,1.35),(t2,9.5,10,-10.5,2.,1.4),(t1,8,17,-9.9,3.3,1.3),(t2,10,24,-10.2,1.,1.4),(t1,13,-4,-9.8,5.,1.4))):inst(me,f'TREE_{i}',OUT,(x,y,z),r,s_)
sky(2.2,'#7FA3C9','#EFE8DC',((.7,.35,.55),'#FFE2B4',5.));sun(LG,9.,38,38,'#FFD9A8',1.2);setup(.2)
for i,(a,b) in enumerate(zip(piers[:-1],piers[1:])):area(LG,f'BAY_FILL_{i+1}',(X+.45,(a+b)/2,1.9),(-X,(a+b)/2,1.3),(1.7,3.1),42,'#EAF0F4')
# the bridge keeps its own sun, fills and lobby lamp (linked to it alone), scaled for this exposure
LB=bpy.data.collections.new('LL_BRIDGE');LB.use_fake_user=True;[LB.objects.link(o) for c in(bc,VW) for o in c.objects];LC=bpy.data.collections.new('LL_CORRIDOR');LC.use_fake_user=True;[LC.objects.link(o) for c in(SET,PH,OUT,PR) for o in c.objects]
KX=1.55;bl=[sun(LG,9*KX,25,182,'#FFCF96',1.1,'BRIDGE_SUN'),area(LG,'BRIDGE_LOBBY',(0,DY+14.9,3.),(0,DY+14.9,0),(2.4,1.6),70*KX,'#FFE9CC')]+[area(LG,'BRIDGE_FILL_'+str(q),(q*1.65,DY,1.7),(0,DY,1.5),(2.6,25),210*KX,'#EDF1F2') for q in(-1,1)]
for o in bl:o.light_linking.receiver_collection=LB;o.light_linking.blocker_collection=LB
for o in LG.objects:
  if o.type=='LIGHT' and o not in bl:o.light_linking.receiver_collection=LC;o.light_linking.blocker_collection=LC
P2=probe(LG,(-2.05,L+.62,-.35),(2.05,L+27.,3.55),(8,50,8),12);P2.name='GI_BRIDGE';P2.data.intensity=2.1*.7
probe(LG,(-1.95,-1.45,-.4),(2.2,L+.6,H+.65),(10,56,9))
bpy.context.scene.camera=cam('CAM_walk',(.25,.6,1.55),(-.1,14,1.45),22);cam('CAM_board',(.75,3.6,1.55),(-1.5,7.2,1.5),24);cam('CAM_rail',(-.9,8.8,1.6),(1.6,13.2,1.3),24);cam('CAM_end',(0,17.,1.55),(0,24.5,1.45),26)
cam('CAM_door',(0,23.4,1.55),(0,37.24,1.45),24);cam('CAM_door_far',(0,18.,1.55),(0,37.,1.5),24)
save('/tmp/w/out/corridor.blend')
