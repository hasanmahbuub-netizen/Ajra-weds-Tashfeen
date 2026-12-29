import sys;sys.path.insert(0,'/tmp/c')
import bpy,os,math;from rig0 import *
bpy.ops.wm.open_mainfile(filepath='/tmp/c/A.blend');sc=bpy.context.scene;r=bpy.data.objects['AJRA_rig'];studio(10,.55,75)
r.animation_data.action=bpy.data.actions['AJRA_meet'];r.animation_data.action_slot=r.animation_data.action.slots[0];r.rotation_euler=(0,0,math.radians(-65));sc.frame_set(60);h=r.matrix_world@r.pose.bones['head'].head;shot('/tmp/c/_pr.png',(h.x-.06,h.y-.9,h.z),(h.x-.09,h.y,h.z),140,(520,420))
