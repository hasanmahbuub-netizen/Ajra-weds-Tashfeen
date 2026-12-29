import bpy
from mathutils import Vector
from collections import Counter
bpy.context.view_layer.update()
c=Counter()
for o in bpy.data.objects:
    k=o.name.rsplit('.',1)[0]
    c[(k,o.type,o.instance_type)]+=1
for k,n in c.most_common(45): print('KIND',n,k)
dg=bpy.context.evaluated_depsgraph_get()
for i in dg.object_instances:
    n=i.object.name; p=i.matrix_world.translation
    if abs(p.x)<2.6 and 4<p.y<11 and ('eat' in n or 'hair' in n or 'ushion' in n): print('SEAT',n,[round(v,2) for v in p],[round(v,2) for v in i.matrix_world.to_euler()],[round(v,2) for v in i.object.dimensions])
sc=bpy.context.scene
for x in(-4.9,-4,-3,-2,-1,0,1):
    for y in(5,5.5,6,6.5,7,7.5,8,8.5,9,9.5):
        h,l,_,_,ob,_=sc.ray_cast(dg,Vector((x,y,4.2)),Vector((0,0,-1)))
        print('DOWN',x,y,round(l.z,2),ob.name if ob else None)
