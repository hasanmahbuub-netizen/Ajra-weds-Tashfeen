import bpy,time,math
from lib import *
exec(open('/tmp/w/bake2.py').read().split('from dome')[0].replace("f,out=sys.argv[1:3]","f='/tmp/w/out/plaza.blend'"))
mode('morning');s.render.resolution_x=480;s.render.resolution_y=270;s.eevee.taa_render_samples=6;s.camera=bpy.data.objects['CAM_canyon'];s.render.image_settings.file_format='JPEG'
def go(n):s.render.filepath=f'/tmp/w/g_{n}.jpg';t=time.time();bpy.ops.render.render(write_still=True);print('OK',n,round(time.time()-t),flush=True)
for n in('GI_MORNING','GI_DUSK'):bpy.data.objects.remove(bpy.data.objects[n])
w=bpy.data.worlds['WORLD_MORNING'];g=G(w.node_tree,False);bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');lp=g.n('LightPath').outputs[0];g.put(bg.inputs[1],g.m('ADD',g.m('MULTIPLY',lp,1.6),.5))
c=bpy.data.collections['LIGHT_MORNING'];s.eevee.shadow_pool_size='1024'
sun(c,2.6,88,0,'#D5E2F0',95,'SKY_ZENITH');sun(c,1.1,42,268,'#E8E6E0',60,'SKY_WEST');sun(c,.9,45,100,'#E0E6EE',60,'SKY_EAST')
s.eevee.use_fast_gi=True;s.eevee.fast_gi_distance=0
go('suns');s.camera=bpy.data.objects['CAM_booth'];go('suns2')
