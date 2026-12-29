import bpy,sys
from mathutils import Vector
bpy.context.view_layer.update()
s=bpy.context.scene
print('ENGINE',s.render.engine,'EXP',s.view_settings.exposure,s.view_settings.view_transform,s.view_settings.look,'WORLD',s.world and s.world.name)
def tree(c,d=0):
    print('  '*d+c.name,len(c.objects),'hidden' if c.hide_render else '')
    for k in c.children: 
        if d<3: tree(k,d+1)
tree(s.collection)
for o in bpy.data.objects:
    if o.name.startswith(('PHOTO','CAM_','DIARY','BOOTH','CHAIR_HERO','CHAIR_EMPTY','WALL_CUT','DOOR')):
        print(o.name,o.type,[round(x,2) for x in o.matrix_world.translation],[round(x,2) for x in o.dimensions],o.get('width_m'),o.get('height_m'),o.hide_render)
print('tris',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'), len(bpy.data.objects))
