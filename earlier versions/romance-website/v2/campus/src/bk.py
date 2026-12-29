import bpy,sys
f,out=sys.argv[1:3];bpy.ops.wm.open_mainfile(filepath=f);bpy.context.scene.render.engine='BLENDER_EEVEE'
for o in [o for o in bpy.context.scene.objects if o.type=='LIGHT_PROBE']:
  bpy.context.view_layer.objects.active=o;print(o.name,bpy.ops.object.lightprobe_cache_bake(subset='ACTIVE'))
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True);print('saved')
