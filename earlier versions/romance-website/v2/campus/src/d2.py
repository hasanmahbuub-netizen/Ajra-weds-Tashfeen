import bpy,time
exec(open('/tmp/w/bake2.py').read().split('for k in(')[0].replace("f,out=sys.argv[1:3]","f='/tmp/w/out/plaza_b.blend'"))
mode('morning');s.render.resolution_x=400;s.render.resolution_y=225;s.eevee.taa_render_samples=1;s.eevee.use_raytracing=False;s.camera=bpy.data.objects['CAM_canyon'];s.render.image_settings.file_format='JPEG';fs=[]
def go(n):s.render.filepath=f'/tmp/w/g_{n}.jpg';t=time.time();bpy.ops.render.render(write_still=True);print('OK',n,round(time.time()-t),flush=True)
bpy.data.objects['SUN_MORNING'].hide_render=True;s.view_settings.exposure=1.5
w=bpy.data.worlds['WORLD_MORNING'];o=bpy.data.objects['GI_MORNING'];bpy.context.view_layer.objects.active=o
def bk():print(bpy.ops.object.lightprobe_cache_bake(subset='ACTIVE'),flush=True)
go('sky_only_old')
bpy.data.objects['SUN_MORNING'].hide_viewport=True
nt=w.node_tree;bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
for l in list(bg.inputs[0].links):nt.links.remove(l)
bg.inputs[0].default_value=(.2,1,.2,1);bk();go('green')
o.data.capture_distance=200;o.data.surfel_density=1;bk();go('green200')
