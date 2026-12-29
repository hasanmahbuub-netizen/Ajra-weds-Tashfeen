import bpy,sys,time
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);s=bpy.context.scene;s.eevee.taa_render_samples=int(sys.argv[2]);s.render.resolution_x=480;s.render.resolution_y=270;s.render.image_settings.file_format='JPEG'
for c in sys.argv[3:]:s.camera=bpy.data.objects[c];s.render.filepath=f'/tmp/w/e1_{c}.jpg';t=time.time();bpy.ops.render.render(write_still=True);print('OK',c,round(time.time()-t),flush=True)
