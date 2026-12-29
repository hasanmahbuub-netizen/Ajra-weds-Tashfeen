import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read())
def down(x,y,z=6):
    h,p,n,i,o,m=sc.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((x,y,z)),Vector((0,0,-1))); return round(p.z,2) if h else None
scene(HERE_+'/sets/gallery/gallery.blend'); bpy.context.view_layer.update(); print('M gallery x=-1',[(round(-2+i*.2,1),down(-1,-2+i*.2,3)) for i in range(28)]); print('M gx0',[(round(-2+i*.2,1),down(-2.6,-2+i*.2,3)) for i in range(16)])
scene(F_+'/sets/classroom.blend'); bpy.context.view_layer.update()
def mid(o): b=[o.matrix_world@Vector(c) for c in o.bound_box]; return [round(sum(v[i] for v in b)/8,2) for i in range(3)]
print('M chairs',[(o.name,mid(o)[:2],round(math.degrees(o.matrix_world.to_euler().z))) for o in bpy.data.objects if o.name.startswith('CHAIR_')])
for n in ('PHOTO_1','WHITEBOARD','BOARD'):
    for o in bpy.data.objects:
        if o.name.startswith(n) and o.type=='MESH' and (n!='PHOTO_1' or o.name==n): bb=[o.matrix_world@Vector(c) for c in o.bound_box]; print('M',o.name,[round(min(v[i] for v in bb),2) for i in range(3)],[round(max(v[i] for v in bb),2) for i in range(3)])
print('M props',[o.name for o in bpy.data.collections['PROPS'].objects],[o.name for o in bpy.data.collections['SET'].objects])
