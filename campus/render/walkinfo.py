import bpy,json
from mathutils import Vector
s=bpy.context.scene; W=sorted((o for o in bpy.data.objects if o.name.startswith('WALK_')),key=lambda o:o.name)
print('SCENE',s.render.engine,round(s.view_settings.exposure,2),s.view_settings.look)
for o in W:
    m=o.matrix_world; d=m.to_3x3()@Vector((0,0,-1)); print('WALK',o.name[5:],[round(x,2) for x in m.translation],[round(x,2) for x in d])
for o in bpy.data.objects:
    if o.name.startswith(('SPOT_','DOOR_')) and o.type=='EMPTY': print('EMPTY',o.name,[round(x,2) for x in o.matrix_world.translation])
    if o.name.startswith('PHOTO_'): c=sum((o.matrix_world@Vector(b) for b in o.bound_box),Vector())/8; print('PHOTO',o.name[6:],[round(x,2) for x in c],[round(x,2) for x in o.dimensions],o.get('screen'))
