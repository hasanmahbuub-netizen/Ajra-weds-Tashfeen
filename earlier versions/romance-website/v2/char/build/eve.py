import sys;sys.path.insert(0,'/tmp/c')
import bpy;from rig0 import *
bpy.ops.wm.open_mainfile(filepath='/tmp/c/couple_faces.blend');sc=bpy.context.scene;studio(10,.55,75)
C=bpy.data.collections
for c,h in(('TASHFEEN_DAY',True),('TASHFEEN_EVENING',False),('DOLL_KITTY',True),('DOLL_SPIDER',True)): C[c].hide_render=C[c].hide_viewport=h
bpy.data.objects['AJRA_rig'].location.x=-.7
for i,(a,f) in enumerate((('lean_together',8),('walk',8),('sit_steps',5))):
    for n in('AJRA','TASHFEEN'): r=bpy.data.objects[n+'_rig'];r.animation_data.action=bpy.data.actions[n+'_'+a];r.animation_data.action_slot=r.animation_data.action.slots[0]
    sc.frame_set(f);shot(f'/tmp/c/_e{i}.png',(-.05,-4,1.0),(-.35,0,.95),70,(560,700))
