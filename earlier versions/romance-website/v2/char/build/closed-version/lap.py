import sys;sys.path.insert(0,'/tmp/c')
import bpy,os;from rig0 import *
bpy.ops.wm.open_mainfile(filepath='/tmp/c/T.blend');sc=bpy.context.scene;studio(8,.55,75);fs=[]
for o in sc.objects:
    if o.name.startswith('TASH_') and any(k in o.name for k in('shirt','collar','tie','belt','buckle','placket','buttons','pocket','lanyard','card','clip')) and not o.name.startswith('TASH_coat'): o.hide_render=True
    elif o.name.startswith('TASH_coat') or o.name=='TASH_snaps': o.hide_render=o.hide_viewport=False
bpy.ops.mesh.primitive_cube_add();st=bpy.context.object;st.scale=(1.5,.35,.16);st.location=(0,.22,.16)
r=bpy.data.objects['TASHFEEN_rig']
for a in('sit_steps','sit_chair_write'):
    r.animation_data.action=bpy.data.actions['TASHFEEN_'+a];r.animation_data.action_slot=r.animation_data.action.slots[0];sc.frame_set(5)
    print('LAP',[(k,round(v.value,2)) for k,v in bpy.data.objects['TASH_coat'].data.shape_keys.key_blocks.items() if 'ck' in k])
    for k,cam in enumerate(((.35,-1.8,1.35),(1.3,-1.3,.8))): fn=f'/tmp/c/_lap_{a}{k}.png';shot(fn,cam,(0,-.25,.45),55,(480,400));fs.append(fn)
os.system('python3 /tmp/c/mont.py lap.jpg 2 '+' '.join(fs))
