import bpy,sys,time,numpy as np
from PIL import Image
W=int(sys.argv[1]);S=int(sys.argv[2])
bpy.ops.wm.open_mainfile(filepath='/tmp/w/NSU.blend')
s=bpy.context.scene;s.render.resolution_x=W;s.render.resolution_y=W*9//16;s.cycles.samples=S;s.render.use_persistent_data=True
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
for k in sys.argv[3:]:
  t=time.time();s.camera=bpy.data.objects[k];s.render.filepath=f'/tmp/w/{k}_{W}.jpg'
  s.view_settings.exposure={'Court_garden':.85,'Courtyard_bridge':.3,'Plaza_rings':.3,'Main_entrance':.25}.get(k,.08)
  bpy.ops.render.render(write_still=True);print('OK',k,round(time.time()-t),flush=True)
