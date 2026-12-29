import bpy,numpy as np,collections
bpy.ops.wm.open_mainfile(filepath='/root/b/NSU-campus-scene.blend')
A=collections.Counter()
for o in bpy.data.objects:
  if o.type=='MESH':
    for p in o.data.polygons:
      if len(o.data.materials): A[o.data.materials[p.material_index].name]+=p.area
for m in bpy.data.materials:
  b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
  print(m.name,round(A[m.name]),[round(x,2) for x in b.inputs['Base Color'].default_value[:3]],'r',round(b.inputs['Roughness'].default_value,2),'e',b.inputs['Emission Strength'].default_value,'a',b.inputs['Alpha'].default_value,'t',b.inputs['Transmission Weight'].default_value)
print('OBJ')
C=collections.Counter()
for o in bpy.data.objects:
  k=o.name.split('.')[0]
  C[(o.type,k)]+=1
for (t,k),n in C.items():
  o=bpy.data.objects.get(k)
  print(t,k,n,(len(o.data.polygons),[round(x) for x in o.matrix_world.translation],[round(x,1) for x in o.dimensions],[m.name for m in o.data.materials][:5]) if o and t=='MESH' else '')
