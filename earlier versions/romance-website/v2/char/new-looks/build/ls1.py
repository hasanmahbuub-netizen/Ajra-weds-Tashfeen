import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='/mnt/project-files/romance-website/v2/char/couple_faces.blend')
for c in('AJRA','TASHFEEN'):
    def walk(k,d=0):
        print(' '*d,'#',k.name)
        for o in k.objects:
            print(' '*d,o.name,o.type,len(o.data.vertices) if o.type=='MESH' else '',[m.type+('*' if m.show_render else '') for m in o.modifiers][:6],[k.name for k in (o.data.shape_keys.key_blocks if o.type=='MESH' and o.data.shape_keys else [])][:12],np.round(o.dimensions,2)[:3])
        for x in k.children:walk(x,d+1)
    walk(bpy.data.collections[c])
print([a.name for a in bpy.data.actions]);r=bpy.data.objects['TASHFEEN_rig'];print([b.name for b in r.data.bones][:30],r.scale,r.location)
for n in('AJRA','TASHFEEN'):
    r=bpy.data.objects[n+'_rig']
    for b in('head','neck','spine2','upperarm.L','hand.L','thigh.L','foot.L'):print(n,b,np.round(r.data.bones[b].head_local,3) if b in r.data.bones else None)
