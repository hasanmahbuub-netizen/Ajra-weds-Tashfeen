import bpy,json
def info(f):
    bpy.ops.wm.open_mainfile(filepath=f);sc=bpy.context.scene;o={'obj':sorted(x.name for x in bpy.data.objects),'col':sorted(x.name for x in bpy.data.collections),'act':sorted((a.name,a.frame_start,a.frame_end) for a in bpy.data.actions),'miss':[i.name for i in bpy.data.images if not i.packed_file and i.source!='VIEWER']};m={}
    for n in('AJRA','TASHFEEN'):
        r=bpy.data.objects[n+'_rig'];o[n]=[b.name for b in r.data.bones]
        for a in('meet','carry','sit_chair_write','lean_together'):
            r.animation_data.action=bpy.data.actions[n+'_'+a];r.animation_data.action_slot=r.animation_data.action.slots[0]
            for fr in(1,12,60):
                sc.frame_set(fr);b=r.pose.bones;m[n,a,fr]=[list(b[k].tail) for k in('hand.L','hand.R','head','foot.L')]
    return o,m
import numpy as np
a,ma=info('/mnt/project-files/romance-website/v2/char/couple_closed.blend');b,mb=info('/tmp/c/couple_faces.blend')
for k in a: print('S',k,a[k]==b[k],'' if a[k]==b[k] else (set(map(str,a[k]))^set(map(str,b[k]))))
d={k:np.linalg.norm(np.array(ma[k])-mb[k],axis=1).round(4).tolist() for k in ma}
for k,v in d.items(): print('S',k,v)
