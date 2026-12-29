import sys;sys.path.insert(0,'/tmp/c')
import bpy,os;from rig0 import *
bpy.ops.wm.open_mainfile(filepath='/tmp/c/couple_faces.blend');sc=bpy.context.scene;studio(8,.55,75);fs=[]
for c,h in(('TASHFEEN_DAY',True),('TASHFEEN_EVENING',False),('AJRA',True),('DOLL_KITTY',True),('DOLL_SPIDER',True)): bpy.data.collections[c].hide_render=h;bpy.data.collections[c].hide_viewport=h
r=bpy.data.objects['TASHFEEN_rig']
bpy.ops.mesh.primitive_cube_add();st=bpy.context.object;st.scale=(1.5,.35,.16);st.location=(0,.22,.16)
for a,fr in(('sit_steps',5),('laugh',30)):
    r.animation_data.action=bpy.data.actions['TASHFEEN_'+a];r.animation_data.action_slot=r.animation_data.action.slots[0];sc.frame_set(fr)
    for k,(cam,l) in enumerate((((.0,-3.1,1.05),70),((1.9,-2.3,1.1),70))): fn=f'/tmp/c/_coat_{a}_{k}.png';shot(fn,cam,(0,-.1,.70),l,(460,460));fs.append(fn)
os.system('python3 /tmp/c/mont.py coat.jpg 4 '+' '.join(fs))
