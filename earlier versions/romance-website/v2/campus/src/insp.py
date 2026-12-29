import bpy,sys
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/tmp/w/NSU-campus-scene.blend')
from collections import Counter
print(Counter(o.type for o in bpy.data.objects))
for m in bpy.data.materials: 
    n=sum(len([1 for p in o.data.polygons]) for o in bpy.data.objects if o.type=='MESH' and m.name in o.data.materials)
    print('M',m.name,n)
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    if o.type=='MESH':
        b=[o.matrix_world@Vector(c) for c in o.bound_box]
        lo=[round(min(v[i] for v in b),1) for i in range(3)];hi=[round(max(v[i] for v in b),1) for i in range(3)]
        print(o.name,len(o.data.polygons),lo,hi,[m.name for m in o.data.materials if m][:5],len(o.data.uv_layers))
    elif o.type=='CAMERA': print('CAM',o.name,[round(x,1) for x in o.location],round(o.data.lens))
