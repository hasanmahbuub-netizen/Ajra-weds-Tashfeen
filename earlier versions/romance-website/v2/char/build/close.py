import sys;sys.path.insert(0,'/tmp/c')
import bpy,os;from rig0 import *
# close.py X.blend out action:frame:dz:dist ...
f,out=sys.argv[1:3];bpy.ops.wm.open_mainfile(filepath=f);sc=bpy.context.scene;rig=[o for o in sc.objects if o.type=='ARMATURE'][0];studio(10,.55,75);fs=[]
for k,a in enumerate(sys.argv[3:]):
    n,fr,dz,di=a.split(':');rig.animation_data.action=bpy.data.actions[rig.name[:-3]+n];rig.animation_data.action_slot=rig.animation_data.action.slots[0];sc.frame_set(int(fr));h=rig.matrix_world@rig.pose.bones['head'].head;z=h.z+float(dz);fn=f'/tmp/c/_{out}_{k}.png';shot(fn,(h.x+.1,h.y-float(di),z),(h.x,h.y,z),85,(520,420));fs.append(fn)
os.system(f'python3 /tmp/c/mont.py {out}.jpg 2 '+' '.join(fs))
