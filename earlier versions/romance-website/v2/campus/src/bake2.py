# bakes GI volumes per light collection; renders optional Eevee checks: bake2.py in out [cam:morning|dusk ...]
import bpy,sys,time
f,out=sys.argv[1:3];bpy.ops.wm.open_mainfile(filepath=f);s=bpy.context.scene;s.render.engine='BLENDER_EEVEE'
def mode(k):
  for c,w,n in(('LIGHT_MORNING','WORLD_MORNING','morning'),('LIGHT_DUSK','WORLD_DUSK','dusk')):
    c=bpy.data.collections[c];on=n==k;c.hide_render=c.hide_viewport=not on
    if on:s.world=bpy.data.worlds[w]
  for m in bpy.data.materials:
    if m.node_tree:
      for n in m.node_tree.nodes:
        if n.name.startswith('LIT'):n.outputs[0].default_value=(0. if k=='morning' else 3.)
  s.view_settings.exposure=s.get('exp_'+k,.5);bpy.context.view_layer.update()
from dome import dome
SKY={'morning':('#7FA3C9','#EFE6D8',2.3),'dusk':('#1C2450','#C98A78',.30)}
for k in('dusk','morning'):
  mode(k);o=bpy.data.objects['GI_'+k.upper()];d=dome((0,-10,-2),62,*SKY[k]);o.data.capture_world=False;o.data.capture_distance=66;bpy.context.view_layer.objects.active=o;bpy.context.view_layer.update();t=time.time();print(k,bpy.ops.object.lightprobe_cache_bake(subset='ACTIVE'),round(time.time()-t),flush=True);bpy.data.objects.remove(d)
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True);print('saved',flush=True)
