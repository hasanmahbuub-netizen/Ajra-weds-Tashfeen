# python ren.py shots.json size samples [names...]   coordinates are the web page's: x east, y up, z south
import bpy,sys,json,math,time
from mathutils import Vector
import importlib.util
bpy.ops.wm.open_mainfile(filepath='/root/b/real.blend');S=bpy.context.scene
src=open('/root/b/real.py').read();ns={};exec(src[src.index('class G:'):src.index('def base')],{'bpy':bpy,'math':math},ns);G=ns['G']
J=json.load(open(sys.argv[1]));W=int(sys.argv[2]);SP=int(sys.argv[3]);only=sys.argv[4:]
B=lambda v:Vector((v[0],-v[2],v[1]))
MOOD={ # zenith, middle, horizon (away, toward the glow), strength, sun(colour,energy), window, lamp, city, wash, haze
 'dusk':dict(top=(.020,.045,.150),mid=(.10,.13,.26),low=(.30,.22,.27),glow=(1.35,.50,.20),k=.55,sun=None,az=180,win=.75,lamp=.75,city=.8,wash=.45,stars=.15),
 'blue':dict(top=(.006,.016,.070),mid=(.018,.042,.150),low=(.055,.085,.20),glow=(.22,.14,.16),k=.62,sun=None,az=180,win=1.,lamp=1.,city=1.,wash=.8,stars=.5),
 'night':dict(top=(.0025,.006,.024),mid=(.006,.014,.045),low=(.020,.026,.055),glow=(.045,.036,.045),k=.6,sun=None,az=180,win=1.,lamp=1.,city=1.,wash=.7,stars=1.),
 'day':dict(top=(.20,.33,.60),mid=(.42,.55,.78),low=(.78,.82,.86),glow=(1.,.95,.86),k=1.7,sun=((1.,.90,.76),4.2),dir=(-.55,.62,.55),az=0,win=.12,lamp=0.,city=0.,wash=0.,stars=0),
 'sunrise':dict(top=(.075,.16,.40),mid=(.30,.34,.48),low=(.70,.52,.46),glow=(2.4,1.05,.42),k=.8,sun=((1.,.60,.32),4.6),dir=(.80,.20,.35),az=0,win=.3,lamp=.0,city=.1,wash=0.,stars=0)}
def mood(name):
  M=MOOD[name];w=S.world;w.use_nodes=True;g=G(w.node_tree)
  d=g.n('TexCoord').outputs['Generated'];s=g.n('SeparateXYZ',{0:d});z=g.m('MAXIMUM',s.outputs[2],0.)
  dr=M.get('dir',(-1,.1,.1));h=Vector((dr[0],-dr[2],0)).normalized();side=g.m('POWER',g.m('ADD',.5,g.m('MULTIPLY',g.v('DOT_PRODUCT',g.v('NORMALIZE',g.v('MULTIPLY',d,(1,1,0))),h),.5)),2.4)
  c=g.mix(g.sm(z,0,.20),g.mix(side,M['low'],M['glow']),M['mid']);c=g.mix(g.sm(z,.08,.75),c,M['top'])
  cl=g.noise(g.n('Mapping',{'Vector':g.v('DIVIDE',d,g.n('CombineXYZ',{0:g.m('ADD',z,.12),1:g.m('ADD',z,.12),2:1.}).outputs[0]),'Scale':(.55,.9,1.)}),1.3,8,.62)
  cf=g.m('MULTIPLY',g.sm(cl,.50,.78),g.m('MULTIPLY',g.sm(z,.02,.22),.55))
  c=g.mix(cf,c,g.mix(side,[x*1.7 for x in M['mid']],[x*.75 for x in M['glow']]))
  if M['stars']:
    v=g.n('TexVoronoi',{'Vector':d,'Scale':170.});r=g.m('LESS_THAN',v.outputs['Distance'],.055);br=g.m('GREATER_THAN',g.n('SeparateColor',{0:v.outputs['Color']}).outputs[0],.80)
    st=g.m('MULTIPLY',g.m('MULTIPLY',r,br),g.m('MULTIPLY',g.sm(z,.05,.4),M['stars']*1.6));c=g.mix(st,c,(.8,.88,1.))
  o=g.n('OutputWorld');g.t.links.new(g.n('Background',{0:c,1:M['k']}).outputs[0],o.inputs[0])
  sun=bpy.data.objects['Sun_late_afternoon'];sun.hide_render=M['sun'] is None
  if M['sun']:
    sun.data.color,sun.data.energy=M['sun'];sun.data.angle=math.radians(.9);dd=Vector((M['dir'][0],-M['dir'][2],M['dir'][1]));sun.rotation_mode='QUATERNION';sun.rotation_quaternion=dd.to_track_quat('Z','Y')
  for m in bpy.data.materials:
    for n in m.node_tree.nodes if m.node_tree else():
      if n.name in('WIN','LAMP','CITY'):n.outputs[0].default_value=M[{'WIN':'win','LAMP':'lamp','CITY':'city'}[n.name]]
  for l in LMP:l.data.energy=l['e']*(M['wash'] if l.name.startswith('Wash') else M['lamp']);l.hide_render=l.data.energy<.01
LMP=[o for o in S.objects if o.type=='LIGHT' and not o.name.startswith('Sun')]
for l in LMP:l['e']=l.data.energy
panels=[]
def panel(q):  # a photograph, lit from behind: c centre, n normal, h height in metres
  im=bpy.data.images.load(q['f'],check_existing=True);a=im.size[0]/im.size[1];h=q['h'];w=h*a;c=B(q['c']);n=B(q['n']).normalized();r=Vector((0,0,1)).cross(n).normalized();u=n.cross(r)
  me=bpy.data.meshes.new('photo');me.from_pydata([c-r*w/2-u*h/2,c+r*w/2-u*h/2,c+r*w/2+u*h/2,c-r*w/2+u*h/2],[],[(0,1,2,3)]);uv=me.uv_layers.new()
  for i,t in enumerate(((0,0),(1,0),(1,1),(0,1))):uv.data[i].uv=t
  m=bpy.data.materials.new('photo');g=G(m.node_tree);tx=g.n('TexImage',image=im);lp=g.n('LightPath')
  cam=lp.outputs['Is Camera Ray'];k=q.get('k',1.)
  e=g.n('Emission',{0:tx.outputs[0],1:g.m('ADD',g.m('MULTIPLY',cam,1.*q.get('cam',1.)),g.m('MULTIPLY',g.m('SUBTRACT',1.,cam),3.2*k))});o=g.n('OutputMaterial');g.t.links.new(e.outputs[0],o.inputs[0])
  me.materials.append(m);ob=bpy.data.objects.new('photo',me);S.collection.objects.link(ob);panels.append(ob)
  fr=bpy.data.meshes.new('frame');t=.07;F=[];V=[]
  for (x0,x1,y0,y1) in((-w/2-t,w/2+t,-h/2-t,-h/2),(-w/2-t,w/2+t,h/2,h/2+t),(-w/2-t,-w/2,-h/2,h/2),(w/2,w/2+t,-h/2,h/2)):
    b=len(V);V+=[c+r*x+u*y+n*d for d in(-.12,.05) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))];F+=[(b+4,b+5,b+6,b+7),(b,b+1,b+5,b+4),(b+1,b+2,b+6,b+5),(b+2,b+3,b+7,b+6),(b+3,b,b+4,b+7)]
  fr.from_pydata(V,[],F);fr.materials.append(bpy.data.materials['NSU_frame']);fo=bpy.data.objects.new('frame',fr);S.collection.objects.link(fo);panels.append(fo)
S.render.engine='CYCLES';C=S.cycles;C.samples=SP;C.use_adaptive_sampling=True;C.adaptive_threshold=.02;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.max_bounces=5;C.diffuse_bounces=3;C.glossy_bounces=3;C.transparent_max_bounces=6;C.sample_clamp_indirect=4;C.use_light_tree=True;C.caustics_reflective=False;C.caustics_refractive=False
S.render.use_persistent_data=True;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=94;S.render.resolution_percentage=100
cd=bpy.data.cameras.new('shot');cam=bpy.data.objects.new('shot',cd);S.collection.objects.link(cam);S.camera=cam;cd.clip_end=6000;cd.clip_start=.05
for o in S.objects:
  if o.name=='Cinematic_camera':o.animation_data_clear()
if S.animation_data:S.animation_data_clear()
last=None
for s in J['shots']:
  if only and s['name'] not in only:continue
  t=time.time()
  if s['m']!=last:mood(s['m']);last=s['m']
  for o in panels:bpy.data.objects.remove(o)
  panels.clear()
  for q in J.get('photos',[]):
    if 'only' not in q or s['name'] in q['only']:panel(q)
  cam.location=B(s['p']);cd.sensor_fit='VERTICAL';cd.angle=math.radians(s['f']);cam.rotation_mode='QUATERNION';q=(B(s['l'])-B(s['p'])).to_track_quat('-Z','Y');cam.rotation_quaternion=q
  S.render.resolution_y=W;S.render.resolution_x=round(W*s.get('a',1.));S.view_settings.exposure=s.get('ev',0)
  S.render.filepath=f"/root/b/out/{s['name']}.jpg";bpy.ops.render.render(write_still=True);print('OK',s['name'],round(time.time()-t),flush=True)
