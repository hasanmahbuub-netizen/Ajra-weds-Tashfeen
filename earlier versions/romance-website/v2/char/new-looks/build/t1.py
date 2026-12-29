import bpy,sys,math;sys.path.insert(0,'/tmp/d')
bpy.ops.wm.read_factory_settings(use_empty=True)
from cast1 import *
S=bpy.context.scene;C=S.collection
who=sys.argv[-2];A=[int(x) for x in sys.argv[-1].split(',')]
M=head(who,C)
try:
    import groom;getattr(groom,who)(M,C)
except ModuleNotFoundError:pass
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.46,.55,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
def area(p,e,s,c):
    l=bpy.data.lights.new('k','AREA');l.energy=e;l.size=s;l.color=c;o=bpy.data.objects.new('k',l);o.location=p;C.objects.link(o);o.rotation_euler=(Vector((0,0,0))-Vector(p)).to_track_quat('-Z','Y').to_euler()
area((-.9,-1.2,.8),22,.6,(1,.86,.70));area((1.2,.7,.7),20,.5,(1,.72,.45));area((1,-1.2,0),4,1,(.8,.88,1))
c=bpy.data.cameras.new('c');c.lens=85;co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co
S.render.engine='CYCLES';S.cycles.samples=40;S.cycles.use_denoising=True;S.render.resolution_x=520;S.render.resolution_y=640;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
ce=Vector((0,-.02,-.02))
for a in A:
    r=math.radians(a);co.location=ce+Vector((math.sin(r)*1.0,-math.cos(r)*1.0,0));co.rotation_euler=(ce-co.location).to_track_quat('-Z','Y').to_euler();S.render.filepath=f'/tmp/d/t_{who}_{a}.png';bpy.ops.render.render(write_still=True)
