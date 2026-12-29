# usage: rl.py blend outprefix W S  name:x,y,z:tx,ty,tz:lens[:exp] ...
import bpy,sys,time
from mathutils import Vector
from PIL import Image
f,pre,W,S=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
bpy.ops.wm.open_mainfile(filepath=f);s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=S;s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.05
s.render.resolution_x=W;s.render.resolution_y=W*9//16;s.render.resolution_percentage=100;s.render.use_persistent_data=True
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93
c=bpy.data.cameras.new('sc');o=bpy.data.objects.new('sc',c);s.collection.objects.link(o);s.camera=o;c.clip_end=3000;c.clip_start=.05
fs=[];e0=s.view_settings.exposure
for a in sys.argv[5:]:
  p=a.split(':');v=lambda q:Vector(map(float,q.split(',')))
  o.location=v(p[1]);o.rotation_euler=(v(p[2])-v(p[1])).to_track_quat('-Z','Y').to_euler();c.lens=float(p[3])
  s.view_settings.exposure=float(p[4]) if len(p)>4 else e0
  t=time.time();s.render.filepath=f'{pre}{p[0]}.jpg';bpy.ops.render.render(write_still=True);print('OK',p[0],round(time.time()-t,1),flush=True);fs.append(s.render.filepath)
n=len(fs);k=1 if n==1 else 2 if n<5 else 3;h=W*9//16
im=Image.new('RGB',(k*W,h*((n+k-1)//k)))
for i,x in enumerate(fs):im.paste(Image.open(x),((i%k)*W,(i//k)*h))
im.save(pre+'sheet.jpg',quality=90)
