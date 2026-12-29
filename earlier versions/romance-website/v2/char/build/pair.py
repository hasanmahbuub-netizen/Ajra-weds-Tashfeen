import sys;sys.path.insert(0,'/tmp/c')
import bpy;from rig0 import *
def go(jobs,res=(960,600),samples=12):
    bpy.ops.wm.open_mainfile(filepath='/tmp/c/couple_faces.blend');sc=bpy.context.scene;studio(samples,.55,75);me=bpy.data.meshes.new('fl');me.from_pydata([(-6,-6,0),(6,-6,0),(6,6,0),(-6,6,0)],[],[(0,1,2,3)]);sc.collection.objects.link(bpy.data.objects.new('fl',me))
    for out,act,fr,ax,tx,ty,cam,look,lens,eve in jobs:
        for n,x,y in(('AJRA',ax,0),('TASHFEEN',tx,ty)):
            r=bpy.data.objects[n+'_rig'];r.location=(x,y,0);a=act if isinstance(act,str) else act[n];r.animation_data.action=bpy.data.actions[f'{n}_{a}'];r.animation_data.action_slot=r.animation_data.action.slots[0]
        for c,h in(('TASHFEEN_DAY',eve),('TASHFEEN_EVENING',not eve)): bpy.data.collections[c].hide_render=h;bpy.data.collections[c].hide_viewport=h
        st=bpy.data.objects.get('st')
        if ('sit' in str(act) or 'laugh' in str(act) or 'look_up' in str(act)):
            if not st: bpy.ops.mesh.primitive_cube_add();st=bpy.context.object;st.name='st';st.scale=(1.5,.35,.16);st.location=(0,.22,.16)
        elif st: bpy.data.objects.remove(st)
        sc.frame_set(fr);[setattr(bpy.data.objects[d],'hide_render',True) for d in ('DOLL_KITTY','DOLL_SPIDER') if d in bpy.data.objects];shot(out,cam,look,lens,res)
if __name__=='__main__':
    w=sys.argv[1];[bpy for _ in ()]
    J={'1':[('/tmp/c/p1.png','sit_wave',42,-.27,.30,0,(0,-3.1,1.05),(0,0,.80),70,False)],
     '2':[('/tmp/c/p2.png','lean_together',8,-.20,.19,.05,(0,-5.0,1.25),(0,0,.98),70,True)],
     '3':[('/tmp/c/p3.png','laugh',30,-.27,.30,0,(0,-3.1,1.05),(0,0,.80),70,False)],'4':[('/tmp/c/p4.png','walk_together',42,-.32,.32,0,(1.5,-5.6,1.3),(0,0,.93),70,False)]}
    go(sum([J[k] for k in w],[]))
