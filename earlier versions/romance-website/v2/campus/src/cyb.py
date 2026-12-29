import bpy,sys,time
from PIL import Image
exec(open('/tmp/w/bake2.py').read().split('from dome')[0].replace("f,out=sys.argv[1:3]","f=sys.argv[1]"))
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(sys.argv[2]);s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.05;s.cycles.sample_clamp_indirect=4;s.render.resolution_x=1280;s.render.resolution_y=720;s.render.image_settings.file_format='JPEG';s.render.use_persistent_data=True;fs=[]
for a in sys.argv[3:]:
  c,k=a.split(':');mode(k);s.camera=bpy.data.objects[c];s.render.filepath=f'/tmp/w/big_{c}_{k}.jpg';t=time.time();bpy.ops.render.render(write_still=True);print('OK',a,round(time.time()-t),flush=True);fs.append(s.render.filepath)
im=Image.new('RGB',(1280,360*((len(fs)+1)//2)))
for i,x in enumerate(fs):im.paste(Image.open(x),((i%2)*640,(i//2)*360))
im.save('/tmp/w/big.jpg')
