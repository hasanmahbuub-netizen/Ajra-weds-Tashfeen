import bpy
bpy.ops.wm.open_mainfile(filepath='/tmp/w/NSU.blend')
s=bpy.context.scene
for o in list(s.objects):
  if o.type=='LIGHT': bpy.data.objects.remove(o)
c=bpy.data.objects['Cinematic_camera'];import json
P=[]
from mathutils import Vector
for f in range(1,1429,7):
  s.frame_set(f);m=c.matrix_world;q=m.to_quaternion();t=m.translation
  P.append([round(x,3) for x in (*t,q.x,q.y,q.z,q.w,c.data.angle_y if c.data.sensor_fit=='VERTICAL' else c.data.lens)])
json.dump(P,open('/tmp/w/path.json','w'));print(P[0],P[-1],s.render.fps,c.data.sensor_width)
for m in bpy.data.materials:
  b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if b and (b.inputs['Emission Strength'].default_value>0 and max(b.inputs['Emission Color'].default_value[:3])>0 or b.inputs['Metallic'].default_value>0 or b.inputs['Alpha'].default_value<1):print(m.name,'em',b.inputs['Emission Strength'].default_value,list(b.inputs['Emission Color'].default_value)[:3],'met',b.inputs['Metallic'].default_value,'a',b.inputs['Alpha'].default_value)
for o in list(s.objects):
  if o.type!='MESH': bpy.data.objects.remove(o)
bpy.ops.export_scene.gltf(filepath='/tmp/w/raw.glb',export_yup=True,export_normals=True,export_texcoords=False,export_animations=False,export_cameras=False)
