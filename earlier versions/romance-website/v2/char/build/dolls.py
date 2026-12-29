src=open('/mnt/project-files/romance-website/build/doll.py').read().replace('LV,LF=lobe()','LV,LF=lobe(5,4)').replace('rng.random()<fuzz*.5','rng.random()<0')
exec(src)
hr,hH,hB=hero();kr,kH,kB=kitty()
for s in(-1,1): arm(f'kl{s}',[WHITE],(s*.15,-.12,.09),(s*.22,-.50,.05),.115,.125,(0,0,.02),kB);arm(f'hl{s}',[BLUE,RED],(s*.13,-.10,.09),(s*.20,-.56,.06),.095,.11,(s*.02,0,.03),hB,lambda u,v:1 if v>.5 else 0)
for s in(-1,1):
    a=empty('ka',kB);a.location=(s*.24,-.06,.50);arm('kaa',[PINK,WHITE],(0,0,0),(s*.07,-.24,-.20),.085,.095,(s*.03,0,0),a,lambda u,v:1 if v>.55 else 0)
    a=empty('ha',hB);a.location=(s*.24,-.04,.50);arm('haa',[RED],(0,0,0),(s*.10,-.22,-.20),.08,.09,(s*.03,0,0),a)
cord('kt',[[(0,.24,.12),(.10,.42,.10),(.22,.50,.22),(.18,.52,.36)]],WHITE,.05,kB)
kH.rotation_euler=(-.04,.07,0);hH.rotation_euler=(-.04,-.06,0);bpy.context.view_layer.update()
k=.28/1.48
for root,n in((kr,'DOLL_KITTY'),(hr,'DOLL_SPIDER')):
    c=bpy.data.collections.new(n);S.collection.children.link(c);dg=bpy.context.evaluated_depsgraph_get();V=[];F=[];MI=[];A=[];mats=[];o0=0
    for o in root.children_recursive:
        if o.type not in('MESH','CURVE'):continue
        e=o.evaluated_get(dg);m=e.to_mesh()
        if not len(m.vertices):continue
        v=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',v);v=v.reshape(-1,3);M=np.array(o.matrix_world);v=v@M[:3,:3].T+M[:3,3];a=np.full(len(v),.5)
        if 'v' in m.attributes: m.attributes['v'].data.foreach_get('value',a)
        ms=[x for x in m.materials];ix=[]
        for x in ms:
            x=bpy.data.materials[x.name]
            if x not in mats:mats.append(x)
            ix.append(mats.index(x))
        V.append(v);A.append(a);F+=[[i+o0 for i in p.vertices] for p in m.polygons];MI+=[ix[p.material_index] for p in m.polygons];o0+=len(v);e.to_mesh_clear()
    V=np.concatenate(V);V[:,2]-=V[:,2].min();V*=k;me=bpy.data.meshes.new(n);me.from_pydata(V.tolist(),[],F)
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index',MI);me.polygons.foreach_set('use_smooth',[True]*len(F));a=me.attributes.new('v','FLOAT','POINT');a.data.foreach_set('value',np.concatenate(A));o=bpy.data.objects.new(n,me);c.objects.link(o);print(n,len(F),V.min(0),V.max(0))
for m in bpy.data.materials:
    for q in m.node_tree.nodes:
        if q.type=='TEX_NOISE': q.inputs['Scale'].default_value/=k
        if q.type=='BUMP': q.inputs['Distance'].default_value*=k
        if q.type=='BSDF_PRINCIPLED': q.inputs['Subsurface Scale'].default_value*=k
for o in list(bpy.data.objects):
    if o.name not in('DOLL_KITTY','DOLL_SPIDER'): bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath='/tmp/c/dolls.blend')
