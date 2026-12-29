import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='/tmp/c/T.blend');k=bpy.data.objects['TASH_coat'].data.shape_keys.key_blocks
def g(b): a=np.empty(len(b.data)*3,np.float32);b.data.foreach_get('co',a);return a.reshape(-1,3)
b0=g(k[0])
for j,n in(('walk',7),('sit',1),('chair',1),('stand',1)): np.save(f'/tmp/c/sim_TASHFEEN_rig_{j}.npy',np.stack([g(k[f'ck_{j}_{i}'])-b0 for i in range(n)]))
