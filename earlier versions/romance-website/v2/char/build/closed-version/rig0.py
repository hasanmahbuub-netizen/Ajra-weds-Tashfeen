import bpy
from mathutils import Vector
def studio(samples=24,world=.75,key=70):
    sc=bpy.context.scene;w=bpy.data.worlds.new('w');sc.world=w
    if not w.node_tree: w.use_nodes=True
    b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.75,.82,1,1);b.inputs[1].default_value=world
    for n,loc,e,s,c in(('key',(-1.9,-2.6,2.9),key*1.1,2.6,(1,.95,.88)),('rim',(1.8,1.8,2.6),key*.8,1.0,(1,.85,.7)),('fill',(2.2,-2,1.6),key*.22,2,(.8,.88,1))):
        l=bpy.data.lights.new(n,'AREA');l.energy=e;l.size=s;l.color=c;o=bpy.data.objects.new(n,l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,1.4))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    sc.render.engine='CYCLES';sc.cycles.samples=samples;sc.cycles.use_denoising=True;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.render.use_persistent_data=True
def shot(path,loc,look,lens,res):
    sc=bpy.context.scene;c=bpy.data.cameras.new('c');c.lens=lens;o=bpy.data.objects.new('c',c);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler();sc.camera=o
    sc.render.resolution_x,sc.render.resolution_y=res;sc.render.filepath=path;bpy.ops.render.render(write_still=True)
