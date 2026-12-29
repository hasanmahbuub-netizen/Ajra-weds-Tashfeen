import bpy,time
from PIL import Image
bpy.ops.wm.open_mainfile(filepath='/tmp/w/out/cb.blend');s=bpy.context.scene;s.render.resolution_x=320;s.render.resolution_y=180;s.render.resolution_percentage=100;s.eevee.taa_render_samples=1;s.render.image_settings.file_format='JPEG';s.camera=bpy.data.objects['CAM_door']
o=bpy.data.objects;fs=[]
def go(n):
  t=time.time();s.render.filepath=f'/tmp/w/d_{n}.jpg';bpy.ops.render.render(write_still=True);fs.append(s.render.filepath);print('OK',n,round(time.time()-t),flush=True)
def L(on):
  for x in o:
    if x.type=='LIGHT':x.hide_render=x.name not in on
s.eevee.use_raytracing=False;go('0_noRT')
L([]);go('1_probe_only');L(['SUN']);go('2_sun');L(['WIN_FILL_1','WIN_FILL_2','WIN_FILL_3']);go('3_win');L(['SCREEN_GLOW']);go('4_glow')
im=Image.new('RGB',(960,360))
for i,x in enumerate(fs):im.paste(Image.open(x),((i%3)*320,(i//3)*180))
im.save('/tmp/w/d.jpg')
