import bpy,sys,numpy as np,math
sys.path.insert(0,'/tmp/c')
from mh import *;from spec import *
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
for i,sp in enumerate([AJ,TA]):
    B=Body(sp);print(sp['name'],'eye',B.eye,B.eyer,B.V[B.idx['body']].min(0),B.V[B.idx['body']].max(0),'chin/neck',B.neckp)
    smile=B.key({'mouth-corner-puller':.6})
    for V,dx in((B.V,0),(smile,2)):
        for g in('body','helper-l-eye','helper-r-eye','helper-tights','helper-skirt','helper-hair'):
            if dx and 'eye' not in g and g!='body':continue
            ids,f,_=B.faces(g);me=bpy.data.meshes.new(g);P=V[ids]
            P=P+[i*.45+dx*.45-.7+(2.2 if g in('helper-tights','helper-skirt','helper-hair') else 0),0,-(0 if i==0 else .2)]
            me.from_pydata(P.tolist(),[],f);me.shade_smooth();o=bpy.data.objects.new(g,me);sc.collection.objects.link(o)
            if g=='body':m=o.modifiers.new('s','SUBSURF');m.render_levels=1
def cam(name,loc,look,lens,res):
    from mathutils import Vector
    c=bpy.data.cameras.new(name);c.lens=lens;o=bpy.data.objects.new(name,c);sc.collection.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler();sc.camera=o;sc.render.resolution_x,sc.render.resolution_y=res
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[1].default_value=.6
l=bpy.data.lights.new('k','AREA');l.energy=60;l.size=1.5;o=bpy.data.objects.new('k',l);sc.collection.objects.link(o);o.location=(-1.5,-2,3);o.rotation_euler=(.8,0,-.6)
sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=True
cam('a',(0,-3,1.5),(0,0,1.46),62,(1200,420));sc.render.filepath='/tmp/c/t0a.png';bpy.ops.render.render(write_still=True)
cam('b',(1.1,-7,1.0),(1.1,0,.85),62,(1000,560));sc.render.filepath='/tmp/c/t0b.png';bpy.ops.render.render(write_still=True)
