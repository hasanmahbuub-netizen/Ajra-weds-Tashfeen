import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath='/tmp/c/couple_faces.blend');sc=bpy.context.scene
for n in('AJRA','TASHFEEN'):
    r=bpy.data.objects[n+'_rig']
    B=['head','hand.L','hand.R','foot.L','foot.R','hips','forearm.L','forearm.R']
    for a in sorted(x.name for x in bpy.data.actions if x.name.startswith(n+'_')):
        A=bpy.data.actions[a];r.animation_data.action=A;r.animation_data.action_slot=A.slots[0];s,e=int(A.frame_start),int(A.frame_end);P=[]
        fr=list(range(s,e+1))+([s,s+1] if A.use_cyclic else [])
        for f in fr: sc.frame_set(f);P.append([list(r.pose.bones[b].tail) for b in B])
        P=np.array(P);acc=np.linalg.norm(P[2:]-2*P[1:-1]+P[:-2],axis=2);k=np.unravel_index(acc.argmax(),acc.shape);v=np.linalg.norm(np.diff(P,axis=0),axis=2).max();seam=acc[-2:].max() if A.use_cyclic else 0
        fz=P[:,[3,4],2].min();print('J',a,s,e,'maxacc cm %.1f'%(acc.max()*100),B[k[1]],'f',k[0]+s+1,'maxv %.1f'%(v*100),'seam %.1f'%(seam*100),'toe z %.3f'%fz)
