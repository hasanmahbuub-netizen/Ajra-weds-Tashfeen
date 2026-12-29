# wear('DRESS_BOISHAKH', booths=False): puts one of the campus thread's festival dressings on the plaza, in memory only
def wear(name, booths):
    if not booths:
        for o in [o for o in bpy.data.objects if (o.name.startswith('PHOTO_') and 1 <= int(o.name[6:].split('.')[0]) <= 54)]: bpy.data.objects.remove(o, do_unlink=True)
        for o in list(bpy.data.collections['BOOTHS'].all_objects): bpy.data.objects.remove(o, do_unlink=True)
    with bpy.data.libraries.load('sets/dress/plaza_dress.blend', link=False) as (a, b): b.collections = [name]
    c = b.collections[0]; sc.collection.children.link(c); bpy.context.view_layer.update(); print('WEAR', name, len(c.all_objects), [k for k in ('PHOTO_67', 'PHOTO_68') if k in bpy.data.objects])
