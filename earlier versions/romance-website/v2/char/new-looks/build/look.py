# contact sheet: neutral fitted heads front/3q/side for average, ajra, tash + fitted expression beside a photo
import bpy,numpy as np,math,sys,pickle
from ict import *
from mathutils import Vector
exec(open('corr.py').read().split("ce=Vector")[0].replace("bpy.ops.wm.read_factory_settings(use_empty=True)","bpy.ops.wm.read_factory_settings(use_empty=True)"))
o_,en=pickle.load(open('fit.pkl','rb'));S.render.resolution_x=S.render.resolution_y=420;ce=Vector((0,-5,-1))
for who in('ajra','tash'):
    v=np.load(who+'.npy');P=np.stack([v[:,0],-v[:,2],v[:,1]],1);me.vertices.foreach_set('co',P.astype(np.float32).ravel());me.update()
    for a in(0,35,90):
        r=math.radians(a);co.location=ce+Vector((math.sin(r)*90,-math.cos(r)*90,0));co.rotation_euler=(ce-co.location).to_track_quat('-Z','Y').to_euler();S.render.filepath=f'/tmp/d/l_{who}{a}.png';bpy.ops.render.render(write_still=True)
