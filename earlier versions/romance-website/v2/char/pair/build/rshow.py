import bpy,sys,numpy as np
from mathutils import Vector
# rshow.py out action frames... ; both side by side, plain studio
bpy.ops.wm.open_mainfile(filepath='/tmp/d/pair.blend');S=bpy.context.scene;out,act=sys.argv[1:3];FR=[int(x) for x in sys.argv[3].split(',')];yaw=float(sys.argv[4]) if len(sys.argv)>4 else 0;wide=float(sys.argv[5]) if len(sys.argv)>5 else 2.3
for o in list(bpy.data.objects):
    if o.type in('LIGHT','CAMERA'):bpy.data.objects.remove(o)
for c in S.collection.children:c.hide_render=c.name not in('AJRA','TASHFEEN')
for o in bpy.data.objects:
    if 'pen' in o.name:o.hide_render=True
for N,x in(('AJRA',-.36),('TASHFEEN',.36)):
    r=bpy.data.objects[N+'_rig'];r.animation_data_create();a=bpy.data.actions[N+'_'+act];r.animation_data.action=a;r.animation_data.action_slot=a.slots[0];r.location=(x,0,0)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.6,.58,1)
l=bpy.data.lights.new('k','AREA');l.energy=160;l.size=2;lo=bpy.data.objects.new('k',l);S.collection.objects.link(lo);lo.location=(-2,-3,3);lo.rotation_euler=(-Vector((-2,-3,2))).to_track_quat('-Z','Y').to_euler()
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co;c.type='ORTHO';c.ortho_scale=wide;d=Vector((np.sin(yaw)*5,-np.cos(yaw)*5,.5));co.location=Vector((0,0,float(__import__("os").environ.get("CZ",".95"))))+d;co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
S.render.engine='CYCLES';S.cycles.samples=5;S.cycles.use_denoising=True;S.cycles.max_bounces=3;S.render.resolution_x=S.render.resolution_y=int(__import__("os").environ.get("PX","480"));S.render.resolution_percentage=100;S.view_settings.view_transform='AgX';S.render.use_compositing=False;S.render.use_sequencer=False;S.render.image_settings.file_format='PNG'
S.render.use_persistent_data=False
for f in FR:S.frame_set(f);S.render.filepath=f'/tmp/d/rs_{out}_{f}.png';bpy.ops.render.render(write_still=True)
