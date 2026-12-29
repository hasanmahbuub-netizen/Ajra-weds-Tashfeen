import bpy,os
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=24
for i in range(1,7):
    with bpy.data.libraries.load(f'/tmp/c/F{i}.blend') as (a,b): b.collections=[f'FRIEND_{i}'];b.actions=a.actions
    sc.collection.children.link(b.collections[0])
    for a in b.actions: a.use_fake_user=True
    r=bpy.data.objects[f'FRIEND_{i}_rig'];r.animation_data.action=bpy.data.actions[f'FRIEND_{i}_sit_steps'];r.animation_data.action_slot=r.animation_data.action.slots[0]
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath='/tmp/c/friends.blend',compress=True);print('OK',os.path.getsize('/tmp/c/friends.blend')/1e6,len(bpy.data.actions))
