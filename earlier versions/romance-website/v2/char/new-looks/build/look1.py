import bpy,sys,math,time;sys.path.insert(0,'/tmp/d')
import os
MOOD=os.environ.get('MOOD','MORNING')
W,H_,SPP=[int(x) for x in sys.argv[1:4]];OUT=sys.argv[4];SET='noset' not in sys.argv;t0=time.time()
if SET:bpy.ops.wm.open_mainfile(filepath='/tmp/plaza.blend')
else:bpy.ops.wm.read_factory_settings(use_empty=True)
from asm import *
S=bpy.context.scene;C=bpy.data.collections.new('LOOK');S.collection.children.link(C)
if SET:
    for o in bpy.data.objects:
        if o.type=='LIGHT':pass
    print([c.name for c in S.collection.children_recursive][:40],[w.name for w in bpy.data.worlds])
FOL=[o for o in bpy.data.collections['FOLIAGE'].objects if o]+[o for c in bpy.data.collections['FOLIAGE'].children_recursive for o in c.objects if o] if SET else []
DUSK=[o for o in bpy.data.collections['LIGHT_DUSK'].all_objects if o] if SET else [];MORN=[o for o in bpy.data.collections['LIGHT_MORNING'].all_objects if o] if SET else []
load();OLD=[o for n in('AJRA','TASHFEEN') for o in bpy.data.collections[n].all_objects if o]
for o in OLD:o.hide_render=True
cx=float(os.environ.get('CX','-1.25'));FR=1
ra=pose('ajra','sit_steps',FR,(cx-.27,0,0),math.radians(9));rt=pose('tash','sit_steps',FR,(cx+.29,0,0),math.radians(-9));S.frame_set(FR);bpy.context.view_layer.update()
fa=freeze('ajra',C);ft=freeze('tash',C)
for k,o in ft.items():
    if any(x in k for x in('coat','snaps','lanyard','card','clip','tie')):o.hide_render=True
for k,o in fa.items():
    if any(x in k for x in('lanyard','card','clip')):o.hide_render=True
def pinr(r,zs):
    J=[np.array(r.matrix_world@r.pose.bones[b].head) for b in('neck','upperarm.L','upperarm.R','hand.L','hand.R')]
    return lambda V:np.maximum.reduce([1-smooth(.085,.13,np.linalg.norm(V-J[0]-[0,0,.02],axis=1)),.5*(1-smooth(.02,.06,np.linalg.norm(V-J[1]-[0,0,.05],axis=1))),.5*(1-smooth(.02,.06,np.linalg.norm(V-J[2]-[0,0,.05],axis=1))),.9*(1-smooth(.04,.06,np.linalg.norm(V-J[3],axis=1))),.9*(1-smooth(.04,.06,np.linalg.norm(V-J[4],axis=1))),.9*(V[:,2]<zs)])
follow([fa['AJRA_piping']],*cached('kurta',fa['AJRA_kurta'],[fa['full'],fa['AJRA_trousers']],pinr(ra,.50),grow=.035,frames=16,lap=.60))
follow([ft[k] for k in('TASH_placket','TASH_buttons','TASH_pocket')],*cached('shirt',ft['TASH_shirt'],[ft['full'],ft['TASH_trousers']],pinr(rt,.56),grow=.035,frames=16,sub=1))
print('cloth',time.time()-t0,flush=True)
cl=ft['TASH_collar'];q=np.array([v.co for v in cl.data.vertices]);c0=np.array([q[:,0].mean(),q[:,1].mean(),q[:,2].max()]);cl.data.vertices.foreach_set('co',(c0+(q-c0)*[.93,.95,.80]).astype(np.float32).ravel())
Ma,_=attach('ajra',C,ra,tilt=(-2,9,4),cloth=[fa['AJRA_kurta']]);Mt,_=attach('tash',C,rt,tilt=(3,-7,-5))
hands_only(fa['AJRA_body'],'ajra');hands_only(ft['TASHFEEN_body'],'tash')
tuck(Ma,[fa['AJRA_kurta']],rad=.084);tuck(Mt,[ft['TASH_shirt'],ft['TASH_collar']],rad=.063);print('heads',time.time()-t0,flush=True)
def cuff(r,s,mat):
    f=np.array(r.matrix_world@r.pose.bones['forearm.'+s].head);h=np.array(r.matrix_world@r.pose.bones['hand.'+s].head);d=(h-f)/np.linalg.norm(h-f);X=np.cross(d,[.2,1,.1]);X/=np.linalg.norm(X);Y=np.cross(d,X);V=[];R_=[(-.062,.0385),(-.058,.0405),(-.045,.0405),(-.030,.0395),(-.016,.0385),(-.012,.0375),(-.013,.0350),(-.040,.0345)]
    for a,q in R_:
        for k in range(40):t=2*math.pi*k/40;V.append(h+d*a+(X*math.cos(t)+Y*math.sin(t)*.93)*q)
    o=mesh('cuff',np.array(V)/SC,[[i*40+k,(i+1)*40+k,(i+1)*40+(k+1)%40,i*40+(k+1)%40] for i in range(len(R_)-1) for k in range(40)],[mat],C,sub=1)
    b=h+d*-.036+Y*.041;groom.ball('cuffb',b/SC,.45*np.array([1,1,1])*.9,plain('btn',(.8,.78,.74),.3),C,None);return o
if 'look2' not in sys.argv[0]:
    for s_ in 'LR':cuff(rt,s_,ft['TASH_shirt'].data.materials[0])
    [setattr(ft[k],'hide_render',True) for k in ft if 'watch' in k or 'strap' in k]
ha=Ma['root'].matrix_world.translation;ht=Mt['root'].matrix_world.translation;ce=(ha+ht)/2
def area(p,e,s,c,tgt=None):
    l=bpy.data.lights.new('k','AREA');l.energy=e;l.size=s;l.color=c;o=bpy.data.objects.new('k',l);o.location=ce+Vector(p);C.objects.link(o);o.rotation_euler=(-Vector(p)).to_track_quat('-Z','Y').to_euler();return o
if not SET:
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.46,.55,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
    area((-1.8,-2.4,1.6),90,1.2,(1,.86,.70));area((2.4,1.4,1.4),80,1,(1,.72,.45))
c=bpy.data.cameras.new('look');c.lens=75;co=bpy.data.objects.new('look',c);C.objects.link(co);S.camera=co
wide=float(os.environ.get('WIDE','1.45'));d=wide*75/36;t=ce+Vector((0,0,-.13*wide));co.location=t+Vector((-.10*d,-d,.10));co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler()
c.dof.use_dof=True;c.dof.focus_distance=(ce+Vector((0,-.12,0))-co.location).length;c.dof.aperture_fstop=2.8
if MOOD=='DUSK':
    c.lens=42;d=wide*42/36;t=ce+Vector((.10,0,.07));co.location=ce+Vector((.55*d*.5,-d,-.28));co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler();c.dof.focus_distance=(ce+Vector((0,-.12,0))-co.location).length;S.render.film_transparent=True
if SET:
    ON,OFF=(MORN,DUSK) if MOOD=='MORNING' else (DUSK,MORN)
    for o in OFF:o.hide_render=True
    for n in('LIGHT_MORNING','LIGHT_DUSK'):bpy.data.collections[n].hide_render=False
    for o in ON:o.hide_render=False
    S.world=bpy.data.worlds['WORLD_'+MOOD];S.view_settings.exposure=.1 if MOOD=='MORNING' else .9
    for o in FOL:o.visible_shadow=False
    area((-1.6,-2.6,.9),float(os.environ.get('KEY','40')),1.4,(1,.80,.60));area((1.9,1.0,.9),float(os.environ.get('RIM','30')),.7,(1,.70,.42))
else:S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.render.engine='CYCLES';S.cycles.samples=SPP;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.04;S.cycles.max_bounces=6;S.cycles.use_denoising=True;S.render.resolution_x=W;S.render.resolution_y=H_;S.render.resolution_percentage=100;S.cycles.transparent_max_bounces=16;S.render.use_compositing=False;S.render.image_settings.file_format='PNG'
if 'save' in sys.argv:bpy.ops.wm.save_as_mainfile(filepath='/tmp/d/look1.blend')
S.render.filepath=OUT;bpy.ops.render.render(write_still=True);print('done',time.time()-t0)
