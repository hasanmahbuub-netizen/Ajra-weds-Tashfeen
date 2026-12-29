import sys;sys.path.insert(0,'/tmp/c')
import bpy,os,math;from rig0 import *
bpy.ops.wm.open_mainfile(filepath='/tmp/c/A.blend');sc=bpy.context.scene;r=bpy.data.objects['AJRA_rig'];studio(10,.55,75);fs=[]
r.animation_data.action=bpy.data.actions['AJRA_meet'];r.animation_data.action_slot=r.animation_data.action.slots[0];r.rotation_euler=(0,0,math.radians(-65))
for f in(48,60): sc.frame_set(f);h=r.matrix_world@r.pose.bones['head'].head;fn=f'_fc{f}.png';shot('/tmp/c/'+fn,(h.x,h.y-1.1,h.z+.05),(h.x-.02,h.y,h.z+.05),85,(520,420));fs.append(fn)
os.system('cd /tmp/c;python3 mont.py fc.jpg 2 '+' '.join(fs))
