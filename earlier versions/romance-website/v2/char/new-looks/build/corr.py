import bpy,numpy as np,math,pickle
from ict import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
P=np.stack([b[:,0],-b[:,2],b[:,1]],1)   # to Z up, facing -Y
def mat(n,c,r=.5):
    m=bpy.data.materials.new(n);m.use_nodes=True;x=m.node_tree.nodes['Principled BSDF'];x.inputs['Base Color'].default_value=(*c,1);x.inputs['Roughness'].default_value=r;return m
MS=[mat('skin',(.45,.25,.17)),mat('white',(.8,.8,.8),.2),mat('iris',(.03,.015,.01),.2),mat('brow',(.03,.02,.015)),mat('lip',(.45,.09,.09))]
NF=21496+1598*2
def grp(i):
    if i<14034:return 0
    if i<17006:return 4
    if i<21496:return 1
    j=(i-21496)%1598;return 1 if j<800 else 2
me=bpy.data.meshes.new('h');me.from_pydata(P.tolist(),[],[[k for k in f if k>=0] for f in F[:NF]]);[me.materials.append(m) for m in MS]
me.polygons.foreach_set('material_index',[grp(i) for i in range(NF)]);me.polygons.foreach_set('use_smooth',[True]*NF);o=bpy.data.objects.new('h',me);S.collection.objects.link(o)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.6,.62,1)
l=bpy.data.lights.new('k','AREA');l.energy=60000;l.size=60;lo=bpy.data.objects.new('k',l);lo.location=(-40,-80,60);S.collection.objects.link(lo);lo.rotation_euler=Vector((40,80,-60)).to_track_quat('-Z','Y').to_euler()
c=bpy.data.cameras.new('c');c.lens=85;co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co
S.render.engine='CYCLES';S.cycles.samples=16;S.cycles.use_denoising=True;S.render.resolution_x=S.render.resolution_y=600;S.view_settings.view_transform='Standard'
ce=Vector(P[:9409].mean(0));print(ce,P[:9409].min(0),P[:9409].max(0));V=[]
for a in(-30,-15,0,15,30):
    r=math.radians(a);co.location=ce+Vector((math.sin(r)*90,-math.cos(r)*90,0));co.rotation_euler=(ce-co.location).to_track_quat('-Z','Y').to_euler();S.render.filepath=f'/tmp/d/corr{a}.png';bpy.ops.render.render(write_still=True);bpy.context.view_layer.update();V.append((a,np.array(co.matrix_world)))
pickle.dump((V,c.lens,c.sensor_width),open('corr.pkl','wb'))
