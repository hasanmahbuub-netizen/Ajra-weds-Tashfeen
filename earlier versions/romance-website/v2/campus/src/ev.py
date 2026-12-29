import bpy,sys,time
exec(open('/tmp/w/bake2.py').read().split('from dome')[0].replace("f,out=sys.argv[1:3]","f=sys.argv[1]"))
s.render.resolution_x=480;s.render.resolution_y=270;s.render.resolution_percentage=100;s.eevee.taa_render_samples=int(sys.argv[2]);s.render.image_settings.file_format='JPEG'
for a in sys.argv[3:]:
  c,k=a.split(':');mode(k);s.camera=bpy.data.objects[c];s.render.filepath=f'/tmp/w/ev_{c}_{k}.jpg';t=time.time();bpy.ops.render.render(write_still=True);print('OK',a,round(time.time()-t),flush=True)
