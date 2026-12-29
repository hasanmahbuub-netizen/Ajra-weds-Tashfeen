import bpy,sys,time
f,out,ex=sys.argv[1],sys.argv[2],float(sys.argv[3]);bpy.ops.wm.open_mainfile(filepath=f);s=bpy.context.scene
s.render.engine='BLENDER_EEVEE';o=bpy.data.objects['GI_VOLUME'];bpy.context.view_layer.objects.active=o;o.select_set(True)
t=time.time();print(bpy.ops.object.lightprobe_cache_bake(subset='ACTIVE'),round(time.time()-t),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
s.eevee.taa_render_samples=int(sys.argv[5]) if len(sys.argv)>5 else 2;s.render.resolution_x=480;s.render.resolution_y=270;s.camera=bpy.data.objects[sys.argv[4]];s.render.image_settings.file_format='JPEG';s.render.filepath='/tmp/w/b_.jpg';s.view_settings.exposure=ex;t=time.time();bpy.ops.render.render(write_still=True);print(round(time.time()-t))
