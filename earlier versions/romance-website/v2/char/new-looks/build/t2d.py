import bpy,sys,math;sys.path.insert(0,'/tmp/d')
bpy.ops.wm.read_factory_settings(use_empty=True)
from asm import *
S=bpy.context.scene;C=bpy.data.collections.new('LOOK');S.collection.children.link(C)
act=sys.argv[1];fr=int(sys.argv[2]);print("L",flush=True);load();print("L2",flush=True)
print("AT",__import__("inspect").currentframe().f_lineno,flush=True);ra=pose('ajra',act,fr,(-.30 if act!='lean_together' else -.2,0,0));rt=pose('tash',act,fr,(.30 if act!='lean_together' else .19,0,0));S.frame_set(fr);bpy.context.view_layer.update()
hide=('EV',)
print("AT",__import__("inspect").currentframe().f_lineno,flush=True);fa=freeze('ajra',C);ft=freeze('tash',C)
print("AT",__import__("inspect").currentframe().f_lineno,flush=True);Ma,_=attach('ajra',C,ra);Mt,_=attach('tash',C,rt)
for n in('AJRA','TASHFEEN'):
    c=bpy.data.collections[n];[setattr(o,'hide_render',True) for o in c.all_objects]
print("AT",__import__("inspect").currentframe().f_lineno,flush=True);coat=len(sys.argv)>4
for k,o in ft.items():
    ev_=any(x in k for x in('coat','snaps'));dy=any(x in k for x in('shirt','lanyard','card','clip','placket','buttons','pocket','collar','tie','belt','buckle')) and not ev_
    if (ev_ and not coat) or (dy and coat):o.hide_render=True
for f in(fa,ft):
    for k,o in f.items():
        if k.endswith('_body'):o.hide_render=False
print("AT",__import__("inspect").currentframe().f_lineno,flush=True);w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.46,.55,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
print("AT",__import__("inspect").currentframe().f_lineno,flush=True);top=max((Mt['root'].matrix_world@Vector((0,0,.13))).z,0);ce=Vector((0,0,top-float(sys.argv[3])*.42))
def area(p,e,s,c):
    l=bpy.data.lights.new('k','AREA');l.energy=e;l.size=s;l.color=c;o=bpy.data.objects.new('k',l);o.location=ce+Vector(p);C.objects.link(o);o.rotation_euler=(-Vector(p)).to_track_quat('-Z','Y').to_euler()
area((-1.8,-2.4,1.6),90,1.2,(1,.86,.70));area((2.4,1.4,1.4),80,1,(1,.72,.45))
c=bpy.data.cameras.new('c');c.lens=70;co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;h=float(sys.argv[3]);d=h*70/36*1.6;co.location=ce+Vector((0,-d,.05));co.rotation_euler=(ce-co.location).to_track_quat('-Z','Y').to_euler()
S.render.engine='CYCLES';S.cycles.samples=32;S.cycles.use_denoising=True;S.render.resolution_x=1200;S.render.resolution_y=750;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.render.filepath='/tmp/d/t2.png';bpy.ops.render.render(write_still=True)
