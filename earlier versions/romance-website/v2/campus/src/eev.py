import bpy,sys,time
f,pre,W,S=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);bpy.ops.wm.open_mainfile(filepath=f);s=bpy.context.scene
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=S;s.render.resolution_x=W;s.render.resolution_y=W*9//16;s.render.image_settings.file_format='JPEG'
for a in sys.argv[5:]:
  s.camera=bpy.data.objects[a];t=time.time();s.render.filepath=f'{pre}{a}.jpg';bpy.ops.render.render(write_still=True);print('OK',a,round(time.time()-t,1),flush=True)
