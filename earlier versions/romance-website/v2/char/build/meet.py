import sys;sys.path.insert(0,'/tmp/c')
import bpy,math;from rig0 import *
from mathutils import Matrix
# meet.py gap w h samples out frames... [T = table only]
gap,w,h,sp=float(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);out=sys.argv[5];frs=[int(x) for x in sys.argv[6:]]
bpy.ops.wm.open_mainfile(filepath='/tmp/c/couple_faces.blend');sc=bpy.context.scene;studio(sp,.55,75)
rg={}
for n in('AJRA','TASHFEEN'):
    r=bpy.data.objects[n+'_rig'];rg[n]=r;r.animation_data.action=bpy.data.actions[n+'_meet'];r.animation_data.action_slot=r.animation_data.action.slots[0]
def mid(n): r=rg[n];return (r.pose.bones['hand.L'].tail+r.pose.bones['hand.R'].tail)/2
if out=='T':
    for f in [1]+list(range(16,50,2))+[72]:
        sc.frame_set(f);print('TAB',f,*[f'{n[:1]} {-mid(n).y:.4f} {mid(n).z:.4f}' for n in rg])
    sys.exit()
import os;SD=int(os.environ.get('SD',1));T=float(os.environ.get('T',0))
own={'AJRA':'DOLL_SPIDER','TASHFEEN':'DOLL_KITTY'}
for n,sx,a in(('AJRA',-1,90),('TASHFEEN',1,-90)): rg[n].location=(sx*gap/2,0,0);rg[n].rotation_euler=(0,0,math.radians(a-sx*T*SD))
for f in frs:
    sc.frame_set(f)
    for n in rg:
        c=bpy.data.collections[own[n]]
        for o in c.all_objects:
            if o.parent: continue
            m=mid(n);o.matrix_world=rg[n].matrix_world@Matrix.Translation((m.x,m.y-.02,m.z-.09))
    shot(f'/tmp/c/mt_{f}_{SD}.png',(0.0,-3.0*SD,1.33),(0,0,1.30),75,(w,h))
