# look.py A.blend out.jpg cols "action:frame:view" ...   view f=front q=three-quarter s=side b=back h=head p=head34
import sys;sys.path.insert(0,'/tmp/c')
import bpy,os;from rig0 import *
f,out,cols=sys.argv[1:4];bpy.ops.wm.open_mainfile(filepath=f);sc=bpy.context.scene;rig=[o for o in sc.objects if o.type=='ARMATURE'][0]
studio(8,.55,75);me=bpy.data.meshes.new('fl');me.from_pydata([(-4,-4,0),(4,-4,0),(4,4,0),(-4,4,0)],[],[(0,1,2,3)]);o=bpy.data.objects.new('fl',me);sc.collection.objects.link(o)
fs=[]
for k,a in enumerate(sys.argv[4:]):
    n,fr,v=a.split(':');rig.animation_data.action=bpy.data.actions[rig.name[:-3]+n];rig.animation_data.action_slot=rig.animation_data.action.slots[0];sc.frame_set(int(fr));h=rig.matrix_world@rig.pose.bones['head'].head;hz=h.z
    p={'f':((0,-5.2,1.1),(0,-.1,.88),80),'q':((2.9,-4.2,1.4),(0,-.1,.85),80),'r':((-2.9,-4.2,1.4),(0,-.1,.85),80),'s':((5.2,0,1.0),(0,0,.88),80),'b':((-2.4,4.5,1.5),(0,0,.85),80),'h':((h.x,h.y-1.7,hz+.09),(h.x,h.y,hz+.07),85),'p':((h.x+.95,h.y-1.4,hz+.12),(h.x,h.y,hz+.07),85),'m':((h.x+.2,h.y-2.2,hz),(h.x,h.y,hz-.18),70)}[v]
    fn=f'/tmp/c/_{os.path.basename(out)}_{k}.png';shot(fn,*p,(400,520));fs.append(fn)
os.system('python3 /tmp/c/mont.py '+out+f' {cols} '+' '.join(fs))
