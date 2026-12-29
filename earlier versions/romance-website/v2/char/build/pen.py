import sys;sys.path.insert(0,'/tmp/c')
import bpy,os;from rig0 import *
bpy.ops.wm.open_mainfile(filepath='/tmp/c/couple_faces.blend');sc=bpy.context.scene;studio(8,.55,75);fs=[]
me=bpy.data.meshes.new('d');me.from_pydata([(-3,-.62,.70),(3,-.62,.70),(3,-.16,.70),(-3,-.16,.70)],[],[(0,1,2,3)]);sc.collection.objects.link(bpy.data.objects.new('d',me))
for n,x in(('AJRA',0),('TASHFEEN',1.2)):
    r=bpy.data.objects[n+'_rig'];r.location=(x,0,0);r.animation_data.action=bpy.data.actions[n+'_sit_chair_write'];r.animation_data.action_slot=r.animation_data.action.slots[0];c=bpy.data.collections[n+'_PEN'];c.hide_render=c.hide_viewport=False
for d in('DOLL_KITTY','DOLL_SPIDER'): bpy.data.collections[d].hide_render=True
sc.frame_set(12)
for n,x in(('AJRA',0),('TASHFEEN',1.2)):
    for k,(cam,look,l) in enumerate((((x+.25,-1.25,1.15),(x-.04,-.28,.74),80),((x+.5,-2.0,1.25),(x,-.15,.95),62))): fn=f'/tmp/c/_pen_{n}_{k}.png';shot(fn,cam,look,l,(520,420));fs.append(fn)
os.system('python3 /tmp/c/mont.py ct.jpg 2 '+' '.join(fs))
