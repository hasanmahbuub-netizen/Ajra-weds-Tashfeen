# Loads the campus model, re-surfaces it from the reference photos, swaps blob foliage for leaves.
from lib import *
def load(MAT,near,drop=(),skip=None,rebuild_far=True,origin_w=(57,3.5)):
  """MAT: world->set matrix; near: radius (m, set frame) that gets dense leaves"""
  global _im
  bpy.ops.wm.open_mainfile(filepath='/tmp/w/NSU-campus-scene.blend');import lib;lib._im.clear();lib._ph[0]=0
  s=bpy.context.scene
  for o in list(bpy.data.objects):
    if o.type!='MESH' or any(o.name.startswith(d) for d in drop):bpy.data.objects.remove(o)
  for w in list(bpy.data.worlds):bpy.data.worlds.remove(w)
  bpy.data.orphans_purge(do_recursive=True);setup();common()
  # palette for this model
  pbr('ring_dark','floorcream',1.5,tint=hx('#A59C96'),grime=.4,streak=False,rough=2.4,nrm=2.);pbr('ring_cream','floorcream',1.5,tint=hx('#F2E4C2'),grime=.35,streak=False,rough=2.4,nrm=2.)
  pbr('creamstone','brick',4.,tint=(1.36,1.33,1.26,1),grime=.35);pbr('asphalt','concrete',4.,tint=hx('#6E6E70'),grime=.4,streak=False);pbr('roofdeck','concrete',3.,tint=hx('#D9CDBE'),grime=.6,streak=False)
  flat('lawn','#4F6B2A',.95,var=.35);flat('soil','#4A3A2C',.95,var=.3);flat('bark','#5A4A3C',.9,var=.3);flat('palmbark','#8C7F70',.85,var=.25);flat('redband','#A4202A',.6);flat('lampdisc','#D8D8D4',.4);flat('lampglow','#FFF2DC',.4,em=1.5,emc='#FFE2B0');flat('trussm','#3B3A38',.5,.3);flat('water','#3B5B58',.06)
  flat('gold','#B98B3E',.3,.9);flat('letter','#E9E3D6',.45);flat('shop','#B9472E',.5,var=.1)
  glass('bridgeglass','#5E6664',.22,1.3)
  def pane(name,kind):
    m=new(name);g=G(m.node_tree);uv=g.n('UVMap',uv_map='UVMap');sx=g.n('SeparateXYZ',{0:uv});u,v=sx.outputs[0],sx.outputs[1];ri=g.n('NewGeometry').outputs['Random Per Island']
    st=g.m('ADD',.5,g.m('MULTIPLY',.5,g.m('SINE',g.m('MULTIPLY',u,69.8))))        # 90 mm vertical blinds
    bl=g.mix(st,hx('#6F6A5C'),hx('#D9D1BC'));dk=g.mix(g.noise(g.n('Mapping',{'Vector':uv,'Scale':(1.1,.6,1)}),1.2,3),hx('#0C1011'),hx('#3A4240'))
    thr={'blind':.78,'dark':.22,'sky':.40}[kind];k=g.m('LESS_THAN',ri,thr);c=g.mix(k,dk,bl)
    rf=g.sm(g.noise(g.n('Mapping',{'Vector':g.n('NewGeometry').outputs['Position'],'Scale':(.22,.22,.16),'Rotation':(.3,.5,.2)}),1.,4,.6),.42,.66);c=g.mix(g.m('MULTIPLY',rf,g.m('ADD',.18,g.m('MULTIPLY',.5,g.m('FRACT',g.m('MULTIPLY',ri,5.7))))),c,hx('#AFC4D6'))
    on=g.n('Value');on.name='LIT';on.label='room light 0..1';on.outputs[0].default_value=0.
    ln=g.m('MULTIPLY',g.m('GREATER_THAN',g.m('FRACT',g.m('MULTIPLY',ri,7.31)),.42),on)
    b=g.n('BsdfPrincipled',{'Base Color':c,'Roughness':.55,'Coat Weight':1.,'Coat Roughness':.025,'Coat IOR':1.55,'Emission Color':g.mix(g.m('GREATER_THAN',g.m('FRACT',g.m('MULTIPLY',ri,13.7)),.4),hx('#FFD9A0'),hx('#EAF3FF')),'Emission Strength':g.m('MULTIPLY',ln,g.m('ADD',.6,g.m('MULTIPLY',k,g.m('MULTIPLY',st,1.4))))});g.out(b)
  pane('pane_blind','blind');pane('pane_dark','dark');pane('pane_sky','sky')
  # neighbours: painted flats with a window grid
  TONES=('#C9BBA9','#B9BFBE','#D6C6AC','#A98F7E','#C7C7C0','#B87C64','#8E9A94','#DED6C8','#9C8F86','#C2A25F','#7F8B99','#CFA79A')
  for i,c in enumerate(TONES):
    m=pbr(f'city{i}','plaster',3.,tint=hx(c),grime=.75);g=G(m.node_tree,False);b=next(n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED');uv=g.n('UVMap',uv_map='UVMap');sx=g.n('SeparateXYZ',{0:uv})
    fu=g.m('FRACT',g.m('DIVIDE',sx.outputs[0],2.3+.37*(i%5)));fv=g.m('FRACT',g.m('DIVIDE',sx.outputs[1],3.0+.13*(i%4)));nz=g.n('SeparateXYZ',{0:g.n('NewGeometry').outputs['True Normal']}).outputs[2]
    k=g.m('MULTIPLY',g.m('MULTIPLY',g.m('LESS_THAN',g.m('ABSOLUTE',g.m('SUBTRACT',fu,.5)),(.17,.27,.36,.22)[i%4]),g.m('LESS_THAN',g.m('ABSOLUTE',g.m('SUBTRACT',fv,.52)),.24)),g.m('LESS_THAN',g.m('ABSOLUTE',nz),.5))
    cl=g.n('CombineXYZ',{0:g.m('FLOOR',g.m('DIVIDE',sx.outputs[0],2.3+.37*(i%5))),1:g.m('FLOOR',g.m('DIVIDE',sx.outputs[1],3.0+.13*(i%4)))});h=g.n('TexWhiteNoise',{'Vector':cl}).outputs['Value']
    g.put(b.inputs['Base Color'],g.mix(k,b.inputs['Base Color'].links[0].from_socket,g.mix(h,hx('#15191B'),hx('#4A5252'))));g.put(b.inputs['Roughness'],g.m('SUBTRACT',.8,g.m('MULTIPLY',k,.65)))
    on=g.n('Value');on.name='LIT';on.outputs[0].default_value=0.;g.put(b.inputs['Emission Color'],g.mix(g.m('FRACT',g.m('MULTIPLY',h,23.)),hx('#FFB868'),hx('#E9F0FF')));g.put(b.inputs['Emission Strength'],g.m('MULTIPLY',g.m('MULTIPLY',k,g.m('GREATER_THAN',h,.60+.045*(i%6))),g.m('MULTIPLY',on,g.m('ADD',.3,g.m('MULTIPLY',2.2,g.m('FRACT',g.m('MULTIPLY',h,41.)))))))
  RE={'brick':'brick','brick_in':'brick','brick_lt':'brick_light','brick_rev':'brick_dark','buffbrick':'creamstone','redbrick':'redbrick','redbrick_rev':'redbrick','stonewall':'creamstone','slate':'concrete','redtile':'creamstone',
   'stone':'redbrick','bluestone':'granite','greystone':'granite','granite':'granite','step':'granite','riser':'granite','gstep':'granite','griser':'granite','nosing':'granite','slatewall':'granite','greenslate':'granite',
   'tile_o':'paver','tile_b':'paver','pave':'paver','courtfloor':'paver','gardenfloor':'paver','redpave':'paver','loggiafloor':'terracotta','terrace':'terracotta','terracotta':'terracotta','roof_tan':'roofdeck','roof':'roofdeck','roof_green':'roofdeck','ctxroof':'roofdeck','metalroof':'roofdeck',
   'floor':'floorcream','lobbyfloor':'hallfloor','hallfloor':'hallfloor','hallfloor2':'hallfloor','bridgefloor':'floorcream','ring_br':'paver','ring_br2':'ring_dark','ring_c':'ring_cream','ring_y':'ring_cream',
   'waffle':'waffle','coffer':'waffle','bridgeceil':'waffle','hallceil':'waffle','voidceil':'black','concrete':'concrete','underlay':'concrete','kerb':'concrete','cityground':'asphalt','asphalt':'asphalt',
   'gdark':'pane_dark','gsky':'pane_sky','blind':'pane_blind','mir_sky':'pane_sky','mir_dark':'pane_dark','mir_bld':'pane_dark','mir_bld2':'pane_sky','mir_tree':'pane_dark','teal':'pane_dark',
   'frame':'frame','darkmetal':'frame','blackmetal':'blackmetal','steel':'steel','lamppost':'steel','grate':'blackmetal','seam':'trim','truss':'trussm','brace':'trussm','bridge_glass':'bridgeglass','doorwood':'darkwood','doorwood2':'darkwood','wood':'slat','tabletop':'desk','seat':'slat','seat_r':'slat','seatblue':'desk',
   'bark':'bark','trunk':'palmbark','leafstem':'palmbark','redband':'redband','white':'white','lawn':'lawn','soil':'soil','water':'water','disc':'lampdisc','lampglow':'lampglow','tube':'lampglow','goldletter':'gold','letter':'letter','whiteletter':'letter','medal':'letter','lanewhite':'white','board':'white','board2':'white','sg_red':'shop','ctxpink':'city5','loggiawall':'wall','shopwall':'wall'}
  for i in range(5):RE[f'ctx{i}']=f'city{i}'
  for me in list(bpy.data.meshes):
    for i,m in enumerate(me.materials):
      if m:me.materials[i]=bpy.data.materials[RE.get(m.name.replace('NSU_',''),'trim')] if not m.name.startswith('NSU_leaf') or m.name=='NSU_leafstem' else m
  BAS=coll('CAMPUS');FOL=coll('FOLIAGE');r=random.Random(1)
  lf=[leafm('leaf_mango_a','#2C4519','#6B8636'),leafm('leaf_mango_b','#3C5A1E','#86A246')];sh=[leafm('leaf_pothos','#3D6B22','#8DB54A'),leafm('leaf_croton','#5C6B1E','#B39A3A')];bg=[leafm('leaf_boug','#8E1E5A','#D8468E',.6),lf[0]];fe=[leafm('leaf_feather','#4B6A26','#93B254')]
  lib_={'leaf':([clump(f'cl_leaf{i}',lf,330,(.24,.075),i) for i in range(4)],[clump(f'cf_leaf{i}',lf,90,(.42,.17),i+9) for i in range(3)]),
   'shrub':([clump(f'cl_shrub{i}',sh,220,(.34,.17),i+20,fl=.12) for i in range(3)],[clump(f'cf_shrub{i}',sh,60,(.5,.26),i+29,fl=.12) for i in range(2)]),
   'boug':([clump(f'cl_boug{i}',bg,260,(.16,.12),i+40,fl=.25) for i in range(2)],)*2,'feather':([clump(f'cl_fea{i}',fe,420,(.30,.03),i+50) for i in range(3)],[clump(f'cf_fea{i}',fe,130,(.40,.06),i+59) for i in range(2)])}
  lib_['soft']=lib_['leaf'];cnt=[0,0]
  for n in('leaf','soft','shrub','feather','boug'):
    o=bpy.data.objects.get('Foliage_'+n)
    if not o:continue
    me=o.data;co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)@np.array(o.matrix_world.to_3x3()).T+np.array(o.matrix_world.translation);k=42 if len(co)%42==0 and len(me.polygons)//(len(co)//42)==40 else 48
    k=len(co)*40//len(me.polygons)
    for b in co.reshape(-1,k,3):
      lo,hi=b.min(0),b.max(0);c=MAT@Vector((lo+hi)/2);h=(hi-lo)/2;nr=c.length<near;cnt[not nr]+=1
      if c.length>330 or(skip and skip(c)):continue
      w=inst(r.choice(lib_[n][0 if nr else 1]),f'F_{n}',FOL,c,sc=tuple(float(x)*1.22 for x in (h[0],h[0],h[2])),rot=(r.gauss(0,.2),r.gauss(0,.2),r.uniform(0,6.28)))
    bpy.data.objects.remove(o)
  print('leaf masses near/far',cnt)
  city(MAT)
  for o in list(s.objects):
    if o.type!='MESH' or o.name.startswith('F_'):continue
    me=o.data
    if me.users>1:o.data=me=me.copy()
    me.transform(o.matrix_world);o.matrix_world=Matrix.Identity(4);boxuv(me);me.transform(MAT);me.update()
    for c in list(o.users_collection):c.objects.unlink(o)
    BAS.objects.link(o)
  # rounded concrete pans instead of sharp squares are added by the sets that come close
  return BAS,FOL,lf,sh
_f={}
def font(p='/usr/share/fonts/opentype/inter/Inter-Bold.otf'):
  if p not in _f or 1:
    f=next((x for x in bpy.data.fonts if x.filepath==p),None) or bpy.data.fonts.load(p)
  return f
def text(body,size,mat,c,loc,rz,ext=.004,name=None,align='CENTER',width=None):
  cu=bpy.data.curves.new('t','FONT');cu.body=body;cu.size=size;cu.align_x=align;cu.align_y='CENTER';cu.extrude=ext;cu.font=font();cu.resolution_u=3;o=bpy.data.objects.new('t',cu);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update()
  me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);me.materials.clear();me.materials.append(bpy.data.materials[mat])
  o=bpy.data.objects.new(name or 'TXT_'+body[:18],me);c.objects.link(o);o.location=loc;o.rotation_euler=(math.pi/2,0,rz)
  if width:
    w=max(v.co.x for v in me.vertices)-min(v.co.x for v in me.vertices)
    if w>width:o.scale=(width/w,)*3
  return o

def city(MAT):
  r=random.Random(77);nb=0
  for o in list(bpy.data.objects):
    if o.type!='MESH' or not(o.name.startswith('Neighbours_') or o.name=='Bashundhara_context'):continue
    me=o.data;me.transform(o.matrix_world);o.matrix_world=Matrix.Identity(4);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005);bm.verts.ensure_lookup_table();seen=set();isl=[]
    for v in bm.verts:
      if v.index in seen:continue
      st=[v];seen.add(v.index);c=[]
      while st:
        a=st.pop();c.append(a)
        for e in a.link_edges:
          q=e.other_vert(a)
          if q.index not in seen:seen.add(q.index);st.append(q)
      x=[a.co.x for a in c];y=[a.co.y for a in c];z=[a.co.z for a in c];isl.append((c,min(x),max(x),min(y),max(y),min(z),max(z)))
    big=[q for q in isl if q[6]-q[5]>6 and (q[2]-q[1])*(q[4]-q[3])>30];mt=[bpy.data.materials[f'city{k}'] for k in range(12)];n0=len(me.materials)
    for m in mt:me.materials.append(m)
    own=[(r.choice((.55,.7,.85,1.,1.15,1.35,1.6,1.9)),r.randrange(12)) for _ in big];nb+=len(big)
    for q in isl:
      cx,cy=(q[1]+q[2])/2,(q[3]+q[4])/2;k=None;best=0
      for i,B in enumerate(big):
        if B[1]-.6<=cx<=B[2]+.6 and B[3]-.6<=cy<=B[4]+.6 and (B[2]-B[1])*(B[4]-B[3])>best:k=i;best=(B[2]-B[1])*(B[4]-B[3])
      if k is None:continue
      B=big[k];f,t=own[k];d=math.hypot(cx-10,cy);f=1+(f-1)*min(1,max(0,(d-85)/40));top=B[5]+(B[6]-B[5])*f
      for a in q[0]:
        a.co.z=B[5]+(a.co.z-B[5])*f if a.co.z<=B[6]+.01 and q is B else (top+(a.co.z-B[6]) if q[5]>=B[6]-1.5 else B[5]+(a.co.z-B[5])*f)
      for fc in {fc for a in q[0] for fc in a.link_faces}:
        if fc.material_index<n0 and me.materials[fc.material_index].name.startswith('city'):fc.material_index=n0+t
    bm.to_mesh(me);bm.free()
  print('city buildings',nb)
