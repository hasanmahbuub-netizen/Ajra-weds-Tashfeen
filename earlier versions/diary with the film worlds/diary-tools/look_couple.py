import bpy
from mathutils import Vector
f=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'../render/film/sets/couple.blend')
with bpy.data.libraries.load(f) as (a,b): print('COLS',a.collections); b.collections=[c for c in a.collections if c.startswith('DOLL')]
for c in b.collections:
    bpy.context.scene.collection.children.link(c)
bpy.context.view_layer.update()
for c in b.collections:
    lo=Vector((9e9,)*3);hi=-lo;n=0
    for o in c.all_objects:
        n+=1
        if o.type in('MESH','CURVE','CURVES'):
            for q in o.bound_box:
                p=o.matrix_world@Vector(q);lo=Vector(map(min,lo,p));hi=Vector(map(max,hi,p))
    print('DOLL',c.name,n,[round(x,3) for x in lo],[round(x,3) for x in hi],[ (o.name,o.type,o.parent.name if o.parent else None,[m.type for m in o.modifiers]) for o in list(c.all_objects)[:12]], [m.name for m in {s.material for o in c.all_objects for s in o.material_slots if s.material}])
