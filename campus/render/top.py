import bpy,sys,math
a=sys.argv[sys.argv.index('--')+1:]; x,y,z,w,out=float(a[0]),float(a[1]),float(a[2]),float(a[3]),a[4]
s=bpy.context.scene; c=bpy.data.cameras.new('t'); c.type='ORTHO'; c.ortho_scale=w; c.clip_start=.01; o=bpy.data.objects.new('t',c); s.collection.objects.link(o); o.location=(x,y,z); s.camera=o
r=s.render; r.engine='BLENDER_WORKBENCH'; s.display.shading.light='STUDIO'; s.display.shading.color_type='MATERIAL'; r.resolution_x=r.resolution_y=900; r.resolution_percentage=100; r.image_settings.file_format='JPEG'; r.filepath=out; bpy.ops.render.render(write_still=True)
