# rc.py blend outprefix W S cams...   (Cycles CPU check of what Eevee will be given)
import bpy,sys,time
from PIL import Image
f,pre,W,S=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);bpy.ops.wm.open_mainfile(filepath=f);s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=S;s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.04;s.cycles.max_bounces=6;s.cycles.transparent_max_bounces=12;s.cycles.sample_clamp_indirect=4
s.render.resolution_x=W;s.render.resolution_y=W*9//16;s.render.resolution_percentage=100;s.render.use_persistent_data=True;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93;fs=[]
for a in sys.argv[5:]:
  s.camera=bpy.data.objects[a];t=time.time();s.render.filepath=f'{pre}{a}.jpg';bpy.ops.render.render(write_still=True);print('OK',a,round(time.time()-t,1),flush=True);fs.append(s.render.filepath)
n=len(fs);k=1 if n==1 else 2 if n<5 else 3;h=W*9//16;im=Image.new('RGB',(k*W,h*((n+k-1)//k)))
for i,x in enumerate(fs):im.paste(Image.open(x),((i%k)*W,(i//k)*h))
im.save(pre+'sheet.jpg',quality=90)
