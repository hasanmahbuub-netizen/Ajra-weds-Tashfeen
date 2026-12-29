# builds /tmp/w/NSU.blend: imported model + daylight, haze, named cameras
import bpy,math
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/tmp/w/c.blend')
s=bpy.context.scene
for m in bpy.data.materials:
  nt=m.node_tree
  if not nt: continue
  b=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if m.name.endswith('_crest'):
    for n in [n for n in nt.nodes if n.type=='TEX_IMAGE']: nt.nodes.remove(n)
    b.inputs['Base Color'].default_value=(.80,.72,.55,1);b.inputs['Alpha'].default_value=1
  if m.name in('NSU_gdark','NSU_gsky','NSU_mir_sky','NSU_mir_dark','NSU_mir_bld','NSU_mir_bld2','NSU_mir_tree','NSU_water'): b.inputs['Roughness'].default_value=.07
for i in list(bpy.data.images):
  if 'crest' in i.name: bpy.data.images.remove(i)
for n in('Foliage_leaf','Foliage_soft','Foliage_shrub','Foliage_feather','Foliage_boug'):
  o=bpy.data.objects.get(n)
  if o: o.data.shade_smooth()
sun=bpy.data.objects['Sun_late_afternoon'];d=-(sun.matrix_world.to_3x3()@Vector((0,0,-1))).normalized()
sun.data.energy=4.5;sun.data.color=(1,.90,.76);sun.data.angle=math.radians(.6)
w=bpy.data.worlds.new('Daylight');s.world=w;nt=w.node_tree or (setattr(w,'use_nodes',True) or w.node_tree)
nt.nodes.clear();N=nt.nodes;L=nt.links
out=N.new('ShaderNodeOutputWorld');mix=N.new('ShaderNodeMixShader');lp=N.new('ShaderNodeLightPath')
a=N.new('ShaderNodeBackground');c=N.new('ShaderNodeBackground')
a.inputs[0].default_value=(.50,.68,1,1);a.inputs[1].default_value=.55
tc=N.new('ShaderNodeTexCoord');sx=N.new('ShaderNodeSeparateXYZ');r=N.new('ShaderNodeValToRGB')
e=r.color_ramp.elements;e[0].position=0;e[0].color=(.80,.86,.90,1);e[1].position=.55;e[1].color=(.13,.32,.68,1);k=e.new(.14);k.color=(.42,.63,.86,1)
L.new(tc.outputs['Generated'],sx.inputs[0]);L.new(sx.outputs[2],r.inputs[0]);L.new(r.outputs[0],c.inputs[0]);c.inputs[1].default_value=1.15
L.new(lp.outputs['Is Camera Ray'],mix.inputs[0]);L.new(a.outputs[0],mix.inputs[1]);L.new(c.outputs[0],mix.inputs[2]);L.new(mix.outputs[0],out.inputs[0])
w.mist_settings.start=180;w.mist_settings.depth=900;w.mist_settings.falloff='QUADRATIC'
s.render.engine='CYCLES';C=s.cycles;C.samples=64;C.use_adaptive_sampling=True;C.adaptive_threshold=.03;C.use_denoising=True;C.max_bounces=5;C.transparent_max_bounces=12
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.08
s.render.resolution_x=2560;s.render.resolution_y=1440;s.render.resolution_percentage=100
V={'Whole_campus':((-150,-122,122),(-4,0,0),29),'Front_aerial':((-130,30,40),(-84,-2,14),17),'Main_entrance':((-131,-9,9),(-85,1,16),18),'Courtyard_bridge':((-17,5,12),(6,14,12),16),
'Plaza_rings':((26,-3,13),(58,14,1),18),'Court_garden':((-48,-5,12),(-26,3,0),18),'Back_of_campus':((165,85,75),(40,5,5),30),'From_above':((-5,3,360),(-5,3.01,0),46)}
for k,(p,t,l) in V.items():
  cd=bpy.data.cameras.new(k);o=bpy.data.objects.new(k,cd);s.collection.objects.link(o);cd.clip_end=5000;cd.lens=l
  o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
bpy.data.objects['Cinematic_camera'].data.clip_end=5000
s.camera=bpy.data.objects['Whole_campus'];s.frame_end=1428
s.view_layers[0].use_pass_mist=True
bpy.ops.wm.save_as_mainfile(filepath='/tmp/w/NSU.blend',compress=True)
