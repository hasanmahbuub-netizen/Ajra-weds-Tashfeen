# python ren.py shots.json size samples [names...]   coordinates are the web page's: x east, y up, z south
import bpy,sys,json,math,time
from mathutils import Vector
import importlib.util
bpy.ops.wm.open_mainfile(filepath='/root/b/real.blend');S=bpy.context.scene
src=open('/root/b/real.py').read();ns={};exec(src[src.index('class G:'):src.index('def base')],{'bpy':bpy,'math':math},ns);G=ns['G']
J=json.load(open(sys.argv[1]));W=int(sys.argv[2]);SP=int(sys.argv[3]);only=sys.argv[4:]
B=lambda v:Vector((v[0],-v[2],v[1]))
MOOD={ # painted sky, its strength, sun(colour,energy,direction toward it in page axes), window, lamp, wash
 'dawn':dict(sky='dawn',k=1.05,sun=((1.,.72,.50),3.6,(-.72,.52,.46)),win=.45,lamp=.22,city=.25,wash=.35),
 'gold':dict(sky='gold',k=1.0,sun=((1.,.66,.36),4.2,(-.62,.40,.62)),win=.5,lamp=.25,city=.3,wash=.3),
 'dusk':dict(sky='dusk',k=.95,sun=None,win=.95,lamp=.7,city=.8,wash=.55),
 'night':dict(sky='night',k=.85,sun=((.62,.74,1.),.30,(.5,.6,-.5)),win=1.,lamp=1.,city=1.,wash=.7)}
def mood(name):
  M=MOOD[name];w=S.world;g=G(w.node_tree)
  im=bpy.data.images.load(f"/root/b/env_{M['sky']}.png",check_existing=True)
  c=g.n('TexEnvironment',{'Vector':g.n('TexCoord').outputs['Generated']},image=im).outputs[0]
  c=g.n('HueSaturation',{'Color':c,'Saturation':1.12}).outputs[0]
  o=g.n('OutputWorld');g.t.links.new(g.n('Background',{0:c,1:M['k']}).outputs[0],o.inputs[0])
  sun=bpy.data.objects['Sun_late_afternoon'];sun.hide_render=M['sun'] is None
  if M['sun']:
    sun.data.color,sun.data.energy,d=M['sun'];sun.data.angle=math.radians(2.2);sun.rotation_mode='QUATERNION';sun.rotation_quaternion=Vector((d[0],-d[2],d[1])).to_track_quat('Z','Y')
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
  me.materials.append(m);ob=bpy.data.objects.new('photo',me);S.collection.objects.link(ob);panels.append(ob);ob.visible_camera=False
  fr=bpy.data.meshes.new('frame');t=.07;F=[];V=[]
  for (x0,x1,y0,y1) in((-w/2-t,w/2+t,-h/2-t,-h/2),(-w/2-t,w/2+t,h/2,h/2+t),(-w/2-t,-w/2,-h/2,h/2),(w/2,w/2+t,-h/2,h/2)):
    b=len(V);V+=[c+r*x+u*y+n*d for d in(-.12,.05) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))];F+=[(b+4,b+5,b+6,b+7),(b,b+1,b+5,b+4),(b+1,b+2,b+6,b+5),(b+2,b+3,b+7,b+6),(b+3,b,b+4,b+7)]
  fr.from_pydata(V,[],F);fr.materials.append(bpy.data.materials['NSU_frame']);fo=bpy.data.objects.new('frame',fr);S.collection.objects.link(fo);panels.append(fo);fo.visible_camera=False
# trees in flower: coral, rose and lavender, one colour drifting into the next
for nm in('Leaf_soft','Leaf_green'):
  m=bpy.data.materials.get(nm)
  if not m:continue
  g=G(m.node_tree);p=g.n('NewGeometry').outputs['Position'];big=g.noise(p,.035,1);fine=g.noise(p,3.,2)
  c=g.mix(g.sm(big,.42,.5),(.95,.18,.12),(.98,.36,.52));c=g.mix(g.sm(big,.52,.6),c,(.52,.34,.92))
  gr=g.mix(g.sm(fine,.3,.7),(.10,.17,.035),(.20,.26,.06));c=g.mix(g.sm(fine,.50,.56) if nm=='Leaf_soft' else g.sm(fine,.56,.62),c,gr)
  d=g.n('BsdfDiffuse',{'Color':c});t=g.n('BsdfTranslucent',{'Color':c});x=g.n('MixShader',{0:.45});g.t.links.new(d.outputs[0],x.inputs[1]);g.t.links.new(t.outputs[0],x.inputs[2]);g.out(x)
# the tile a little lighter and rosier, as in soft light
for m in bpy.data.materials:
  for n in(m.node_tree.nodes if m.node_tree else()):
    if n.type=='TEX_BRICK':
      for q in('Color1','Color2'):
        i=n.inputs[q]
        if not i.is_linked:c=i.default_value[:3];l=sum(c)/3;i.default_value=(*[min(.9,a*.45+b*.55*(.75+l*.6)) for a,b in zip(c,(.80,.52,.43))],1) if c[0]>c[2]*1.15 else i.default_value
for l in LMP:l.data.color=[a*.35+b*.65 for a,b in zip(l.data.color,(1.,.70,.52))]
bl=sorted([l for l in LMP if 16<l.location.x<21.5 and 10<l.location.z<15],key=lambda l:(round(l.location.y,1),l.location.x));print('bridge lamps',len(bl))
for i,l in enumerate(bl):l.data=l.data.copy();l.data.color=((1.,.42,.55),(1.,.76,.42),(.62,.52,1.))[(i//2)%3]
S.render.engine='CYCLES';C=S.cycles;C.samples=SP;C.use_adaptive_sampling=True;C.adaptive_threshold=.02;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.max_bounces=5;C.diffuse_bounces=3;C.glossy_bounces=3;C.transparent_max_bounces=6;C.sample_clamp_indirect=4;C.use_light_tree=True;C.caustics_reflective=False;C.caustics_refractive=False
S.render.use_persistent_data=True;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Punchy'
S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=95;S.render.resolution_percentage=100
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
  S.render.resolution_y=s.get('w',W);S.render.resolution_x=round(s.get('w',W)*s.get('a',1.));S.view_settings.exposure=s.get('ev',0)
  S.render.filepath=f"/root/b/fin2/{s['name']}.jpg";bpy.ops.render.render(write_still=True);print('OK',s['name'],round(time.time()-t),flush=True)
