import sys;sys.path.insert(0,'/tmp/c')
import bpy,math,os;from rig0 import *;from mathutils import Matrix
eng=sys.argv[1];pick=[int(x) for x in sys.argv[2]];bpy.ops.wm.open_mainfile(filepath='/tmp/c/couple_faces.blend');sc=bpy.context.scene;studio(10,.55,75)
if eng=='E': sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=16
me=bpy.data.meshes.new('fl');me.from_pydata([(-6,-6,0),(6,-6,0),(6,6,0),(-6,6,0)],[],[(0,1,2,3)]);sc.collection.objects.link(bpy.data.objects.new('fl',me))
R={n:bpy.data.objects[n+'_rig'] for n in('AJRA','TASHFEEN')};C=bpy.data.collections
def hid(n,h): C[n].hide_render=C[n].hide_viewport=h
def act(a,fr,xa=(-.27,0,0),xt=(.30,0,0),ra=0,rt=0,eve=False,pen=False,doll=False,only=None):
    for n,x,r_ in(('AJRA',xa,ra),('TASHFEEN',xt,rt)):
        r=R[n];r.location=x;r.rotation_euler=(0,0,math.radians(r_));r.animation_data.action=bpy.data.actions[f'{n}_{a}'];r.animation_data.action_slot=r.animation_data.action.slots[0];hid(n+'_PEN',not pen);hid(n,only not in(None,n))
    hid('TASHFEEN_DAY',eve);hid('TASHFEEN_EVENING',not eve);hid('AJRA_DAY',eve);[hid(d,not doll) for d in('DOLL_KITTY','DOLL_SPIDER')];sc.frame_set(fr)
    if doll:
        for n,d in(('AJRA','DOLL_SPIDER'),('TASHFEEN','DOLL_KITTY')):
            for o in C[d].all_objects:
                if not o.parent: b=R[n].pose.bones;m=(b['hand.L'].tail+b['hand.R'].tail)/2;o.matrix_world=R[n].matrix_world@Matrix.Translation((m.x,m.y-.02,m.z-.09))
desk=None
def go(k):
    global desk
    f=f'/tmp/c/k{k}.png';res=(800,560)
    if k==0: act('sit_wave',42);shot(f,(1.25,-2.6,1.12),(0,0,.98),75,res)
    if k==1:
        for l in sc.objects:
            if l.type=='LIGHT': l.hide_render=l.name!='nk'
        sc.world.node_tree.nodes['Background'].inputs[1].default_value=.10;L=bpy.data.lights.new('nk','AREA');L.energy=70;L.size=1.2;L.color=(1,.72,.45);o=bpy.data.objects.new('nk',L);sc.collection.objects.link(o);o.location=(1.6,-1.7,2.8);o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
        act('sit_steps',5,eve=True);shot(f,(0,-2.8,1.08),(0,0,.98),75,res);o.hide_render=True;sc.world.node_tree.nodes['Background'].inputs[1].default_value=.55
        for l in sc.objects:
            if l.type=='LIGHT': l.hide_render=l.name=='nk'
    if k==2: act('meet',60,(-.5,0,0),(.5,0,0),90,-90,doll=True);shot(f,(0,3.0,1.42),(0,0,1.40),95,res)
    if k in(3,4,5):
        if not desk: m=bpy.data.meshes.new('d');m.from_pydata([(-3,-.62,.70),(3,-.62,.70),(3,-.16,.70),(-3,-.16,.70)],[],[(0,1,2,3)]);desk=bpy.data.objects.new('d',m);sc.collection.objects.link(desk)
        n='AJRA' if k!=4 else 'TASHFEEN';act('sit_chair_write' if k!=5 else 'sit_chair_look_up',12 if k!=5 else 55,(0,0,0),(0,0,0),pen=True,only=n);shot(f,(.12,-1.9,1.38),(0,-.1,1.05),68,res)
for k in sorted(pick): go(k)
