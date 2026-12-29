import bpy,os,sys
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=24
src=[('A','AJRA'),('T','TASHFEEN')]+[(f,None) for f in('dolls',) if os.path.exists(f'/tmp/c/{f}.blend')]
for f,n in src:
    with bpy.data.libraries.load(f'/tmp/c/{f}.blend') as (a,b):
        b.collections=[n] if n else [c for c in a.collections if c.isupper()];b.actions=a.actions
    for c in b.collections: sc.collection.children.link(c)
    for a in b.actions: a.use_fake_user=True
T=bpy.data.collections['TASHFEEN'];d=bpy.data.collections.new('TASHFEEN_DAY');e=bpy.data.collections.new('TASHFEEN_EVENING')
for c in(d,e): T.children.link(c)
for o in list(T.objects):
    t=d if o.name in('TASH_shirt','TASH_collar','TASH_tie','TASH_belt','TASH_buckle','TASH_placket','TASH_buttons','TASH_pocket','TASH_lanyard','TASH_card','TASH_clip') else e if o.name.startswith('TASH_coat') or o.name=='TASH_snaps' else None
    if t: t.objects.link(o);T.objects.unlink(o);o.hide_render=o.hide_viewport=False
e.hide_render=e.hide_viewport=True
A=bpy.data.collections['AJRA'];d=bpy.data.collections.new('AJRA_DAY');A.children.link(d)
for o in list(A.objects):
    if o.name in('AJRA_lanyard','AJRA_card','AJRA_clip'): d.objects.link(o);A.objects.unlink(o)
for n in('AJRA','TASHFEEN'):
    r=bpy.data.objects[n+'_rig'];r.animation_data.action=bpy.data.actions[n+'_idle_stand'];r.animation_data.action_slot=r.animation_data.action.slots[0]
for m in list(bpy.data.meshes):
    if not m.users: bpy.data.meshes.remove(m)
# pens: hidden by default, for the writing actions
import numpy as np
from mathutils import Vector,Matrix
for n,colr in(('AJRA',(.55,.10,.14,1)),('TASHFEEN',(.05,.09,.22,1))):
    r=bpy.data.objects[n+'_rig'];keep=r.animation_data.action;r.animation_data.action=bpy.data.actions[n+'_sit_chair_write'];r.animation_data.action_slot=r.animation_data.action.slots[0];sc.frame_set(12);bpy.context.view_layer.update()
    b=r.pose.bones;mid=(b['f13.R'].tail+b['f23.R'].tail)/2;up=Vector((-.38,.50,.78)).normalized();tip=mid-up*((mid.z-.7015)/up.z);me=bpy.data.meshes.new(n+'_pen');V=[];F=[];pr=[(0,.0004),(.010,.0026),(.016,.0040),(.128,.0042),(.130,.0036),(.140,.0034),(.1405,.0002)];a_=up.orthogonal().normalized();c_=up.cross(a_);M=b['hand.R'].matrix.inverted()
    for h_,ra in pr:
        for j in range(14): t=j/14*6.28318;V.append(M@(tip+up*h_+(a_*np.cos(t)+c_*np.sin(t))*ra))
    F=[(i*14+j,i*14+(j+1)%14,(i+1)*14+(j+1)%14,(i+1)*14+j) for i in range(len(pr)-1) for j in range(14)];me.from_pydata(V,[],F);me.polygons.foreach_set('use_smooth',[True]*len(F));m=bpy.data.materials.new(n+'_pen');m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=colr;q.inputs['Roughness'].default_value=.3;me.materials.append(m)
    o=bpy.data.objects.new(n+'_pen',me);k=bpy.data.collections.new(n+'_PEN');bpy.data.collections[n].children.link(k);k.objects.link(o);o.parent=r;o.parent_type='BONE';o.parent_bone='hand.R';o.matrix_parent_inverse=Matrix.Translation((0,-r.data.bones['hand.R'].length,0));k.hide_render=k.hide_viewport=True
    print('PEN',n,'mid',tuple(round(x,3) for x in mid),'tip',tuple(round(x,3) for x in tip));r.animation_data.action=keep;r.animation_data.action_slot=keep.slots[0]
sc.frame_set(1)
bpy.ops.file.pack_all();out=sys.argv[1];bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
print('OK',os.path.getsize(out)/1e6,'MB',[a.name for a in bpy.data.actions],{c.name:sum(len(p.data.polygons) for p in c.all_objects if p.type=='MESH') for c in sc.collection.children},'missing',[i.name for i in bpy.data.images if not i.packed_file])
