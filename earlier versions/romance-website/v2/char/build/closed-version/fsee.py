import sys;sys.path.insert(0,'/tmp/c')
import bpy;from rig0 import *
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
for i in range(1,7):
    with bpy.data.libraries.load(f'/tmp/c/F{i}.blend') as (a,b): b.collections=[f'FRIEND_{i}'];b.actions=a.actions
    sc.collection.children.link(b.collections[0]);r=bpy.data.objects[f'FRIEND_{i}_rig'];r.location=((i-3.5)*.62,0,0);r.animation_data.action=bpy.data.actions[f'FRIEND_{i}_sit_steps'];r.animation_data.action_slot=r.animation_data.action.slots[0]
studio(8,.55,75);bpy.ops.mesh.primitive_cube_add();o=bpy.context.object;o.scale=(3,.35,.16);o.location=(0,.22,.16);bpy.ops.mesh.primitive_plane_add(size=14)
sc.frame_set(60);shot('/tmp/c/fr1.png',(0,-7,1.25),(0,0,.68),62,(1500,560));shot('/tmp/c/fr2.png',(3.5,5.5,1.9),(0,0,.7),62,(1500,560))
