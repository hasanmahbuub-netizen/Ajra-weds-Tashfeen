import bpy
from mathutils import Vector
for l in bpy.data.objects:
    if l.type=='LIGHT' and l.data.type=='SUN': print('SUN',l.name,[round(x,2) for x in (l.matrix_world.to_3x3()@Vector((0,0,-1)))],round(l.data.energy,2),[round(c,2) for c in l.data.color],l.users_collection[0].name)
c={}
for o in bpy.data.objects:
    if o.type!='MESH' or o.hide_render: continue
    for s in o.material_slots:
        if s.material: c.setdefault(s.material.name,set()).add(o.name.split('.')[0])
for m,o in sorted(c.items()): 
    M=bpy.data.materials[m]; print('MAT',m,len(o),list(o)[:3],[ (n.type,n.name) for n in M.node_tree.nodes][:9] if any(k in m.lower() for k in('brick','road','asph','granite','black','dark','ring','pav')) else '')
