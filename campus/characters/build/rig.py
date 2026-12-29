"""Builds pair.blend: the cartoon pair on the existing rigs, with every existing action. No simulation, no scripts needed to play it."""
import sys;sys.path.insert(0,'/tmp/d')
import bpy,math,json,os,shutil,bmesh,numpy as np
bpy.ops.wm.open_mainfile(filepath='/mnt/project-files/romance-website/v2/char/couple_faces.blend')
from asm import *
import asm,toon,face
from PIL import Image
S=bpy.context.scene;OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/d/pair.blend'
asm.head=toon.head;asm.LIFT=.018;asm.HS=dict(ajra=1.13,tash=1.09)
class _G:ajra=staticmethod(lambda M,C:toon.style('ajra',M,C));tash=staticmethod(lambda M,C:toon.style('tash',M,C))
asm.groom=_G
ORDER=['smile','blink','glance','laugh','wonder','cheeky'];TARGET=dict(ajra=1.68,tash=1.88)
KEEP=dict(ajra=('trousers','kurta','piping','shoe','sole','body','pen'),tash=('trousers','shoe','sole','body','pen','TASH_coat','strap','watch'))
def un(l):
    l.exclude=False;l.hide_viewport=False;[un(x) for x in l.children]
def weight(o,r,W):
    """W: {bone: weights per vertex}"""
    for b,w in W.items():
        g=o.vertex_groups.new(name=b)
        for i in np.where(w>1e-4)[0]:g.add([int(i)],float(w[i]),'REPLACE')
    mw=o.matrix_world.copy();o.data.transform(mw);o.parent=None;o.matrix_world=Matrix.Identity(4);o.parent=r;o.matrix_parent_inverse=r.matrix_world.inverted();m=o.modifiers.new('rig','ARMATURE');m.object=r
def atlas(who,eyes):
    A=Image.new('RGBA',(4608,3072),(38,24,22,0))
    for i,n in enumerate(ORDER):
        f=f'/tmp/d/face_{who}_{n}.png';face.draw(who,n,f,eyes);A.paste(Image.open(f).resize((1536,1536),Image.LANCZOS),(i%3*1536,i//3*1536))
    f=f'/tmp/d/faces_{who}.png';A.save(f);return f
info={}
for who,N in(('ajra','AJRA'),('tash','TASHFEEN')):
    [un(x) for x in bpy.context.view_layer.layer_collection.children if x.name==N];col=bpy.data.collections[N];r=bpy.data.objects[N+'_rig']
    for o in list(col.all_objects):
        o.hide_viewport=False;o.hide_render=False
        if o.type=='MESH' and (o.name=='TASH_coatcollar' or not any(k in o.name for k in KEEP[who]) or o.name in('TASH_coatplacket',)):bpy.data.objects.remove(o)
    r.data.pose_position='REST';r.location=(0,0,0);r.rotation_euler=(0,0,0);r.scale=(1,1,1);bpy.context.view_layer.update()
    body=bpy.data.objects[N+'_body'];[body.modifiers.remove(m) for m in list(body.modifiers) if m.type=='MASK']
    shape=body.copy();shape.data=body.data.copy();shape.name=N+'_shape';col.objects.link(shape);shape.hide_render=True;shape.display_type='WIRE'
    for o in col.all_objects:
        for m in getattr(o,'modifiers',[]):
            if m.type=='SHRINKWRAP':print(o.name,'wraps',m.target and m.target.name,m.offset,m.vertex_group,m.wrap_method,m.wrap_mode);m.target=shape if m.target in(body,None) else m.target
    if who=='tash':
        toon.jersey_image();J=bpy.data.objects['TASH_coat'];
        for c in list(J.users_collection):c.objects.unlink(J)
        col.objects.link(J);toon.jersey(J,J,r,col);J.name='TASH_jersey'
        n=np.array(r.pose.bones['neck'].head);h=np.array(r.pose.bones['head'].head);ax=(h-n)/np.linalg.norm(h-n);V=np.array([v.co for v in J.data.vertices]);d=V-n;a=d@ax;rv=d-a[:,None]*ax;rr=np.linalg.norm(rv,axis=1);w=(1-smooth(.15,.24,rr))*(a>-.12);k=1-w*(1-np.minimum(1,.074/np.maximum(rr,1e-4)))*.95;V=n+a[:,None]*ax+rv*k[:,None]+ax*(w*np.clip(.020-a,-.05,.05)*.75)[:,None];J.data.vertices.foreach_set('co',V.astype(np.float32).ravel());J.data.update()
        toon.ease(J,r);toon.print_front(J,r)
        # crew neck: the neckline is laid on a neat ring round the neck, the cloth near it follows
        from scipy.spatial import cKDTree
        Lp=max(toon.loops(J),key=lambda p:p[:,2].mean());V=np.array([v.co for v in J.data.vertices]);d=Lp-n;a=d@ax;rv=d-a[:,None]*ax;u=rv/np.linalg.norm(rv,axis=1)[:,None];fr=np.clip(-u[:,1],0,1);T=n+u*(.066+.006*fr)[:,None]+ax*(.016-.030*fr**1.5)[:,None];ds,ix=cKDTree(Lp).query(V);V=V+(T-Lp)[ix]*(1-smooth(.0,.11,ds))[:,None];J.data.vertices.foreach_set('co',V.astype(np.float32).ravel());J.data.update();toon.ease(J,r,6)
        for m in list(J.modifiers):
            if m.type in('SHRINKWRAP','SMOOTH'):print('jersey',m.type,m.vertex_group);J.modifiers.remove(m)
        from paint import lin
        gr=toon.smat('trim',lin((58,54,128)),.55,0);VJ=np.array([v.co for v in J.data.vertices]);tree=cKDTree(VJ);GN=[g.name for g in J.vertex_groups];lo=VJ[:,2].min()
        for P in toon.loops(J):
            if P[:,2].mean()<lo+.10:continue
            had=set(bpy.data.objects);cl=P[:,2].mean()>n[2]-.12;toon.band('collar' if cl else 'cuffT',P,.55 if cl else .42,gr,col);bpy.context.view_layer.update()
            for o in set(bpy.data.objects)-had:
                if o.type!='MESH':
                    me=ev(o);nm=o.name;bpy.data.objects.remove(o);o=bpy.data.objects.new(nm,me);col.objects.link(o)
                X=np.array([o.matrix_world@v.co for v in o.data.vertices]);_,jx=tree.query(X,k=6);W={}
                for vi_,js in enumerate(jx):
                    for j in js:
                        for g in J.data.vertices[int(j)].groups:W.setdefault(GN[g.group],np.zeros(len(X)))[vi_]+=g.weight/6
                weight(o,r,W)
        s=J.modifiers.new('s','SUBSURF');s.levels=0;s.render_levels=1
        for k_ in('L','R'):
            for q,cx in(('shoe',(236,234,228)),('sole',(70,66,140))):
                o=bpy.data.objects[f'TASHFEEN_{q}.{k_}'];o.data.materials.clear();o.data.materials.append(bpy.data.materials.get('sneaker_'+q) or toon.smat('sneaker_'+q,lin(cx),.5,0));[setattr(p,'material_index',0) for p in o.data.polygons]
    M,_=attach(who,col,r,cloth=[bpy.data.objects['AJRA_kurta' if who=='ajra' else 'TASH_jersey']]);root=M['root'];bpy.context.view_layer.update()
    toon.fullskin(body,who,r,.02);[body.modifiers.remove(m) for m in list(body.modifiers) if m.type=='SUBSURF'][1:]
    s=body.modifiers.new('s','SUBSURF');s.levels=0;s.render_levels=1
    ne=toon.neck(who,r,M,col);ne=ne or [o for o in col.objects if o.name.startswith('neck')][-1];ne.name=N+'_neck';bpy.context.view_layer.update()
    b=r.data.bones;nz=b['neck'].head_local.z;hz=b['head'].head_local.z;Z=np.array([(ne.matrix_world@v.co).z for v in ne.data.vertices]);u=smooth(nz-.03,nz+.02,Z);q=smooth(hz-.03,hz+.03,Z);weight(ne,r,dict(chest=1-u,neck=u*(1-q),head=u*q))
    if who=='ajra':
        H=bpy.data.objects['hair_ajra'];Z=np.array([(H.matrix_world@v.co).z for v in H.data.vertices]);u=smooth(nz-.10,hz+.04,Z);weight(H,r,dict(chest=1-u,head=u))
    else:                                                                       # neck stays inside the collar
        P=[p for p in toon.loops(J) if p[:,2].mean()>nz-.12];P=max(P,key=lambda p:p[:,2].mean());c0=P.mean(0);nn=np.linalg.svd(P-c0)[2][2];nn*=np.sign(nn[2])
        for o in(ne,body):
            bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if (np.array(o.matrix_world@v.co)-c0)@nn<-.004 and np.linalg.norm(np.array(o.matrix_world@v.co)-c0)<.17],context='VERTS');bm.to_mesh(o.data);bm.free()
    garment=bpy.data.objects['AJRA_kurta' if who=='ajra' else 'TASH_jersey'];tr=bpy.data.objects['AJRA_trousers' if who=='ajra' else 'TASH_trousers']
    zc=min(v.co.z for v in garment.data.vertices)+(.10 if who=='ajra' else .035);bm=bmesh.new();bm.from_mesh(tr.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>zc],context='VERTS');bm.to_mesh(tr.data);bm.free()
    # the head follows the head bone
    mw=root.matrix_world.copy();root.parent=r;root.parent_type='BONE';root.parent_bone='head';bpy.context.view_layer.update();root.matrix_world=mw;bpy.context.view_layer.update()
    for o in col.all_objects:
        if o.name.startswith('stud'):o.hide_render=True
    # six expressions in one picture; the mapping node FACE_MAP picks one
    m=bpy.data.materials['toonskin_'+who];t=m.node_tree;im=t.nodes['FACE'];im.image=bpy.data.images.load(atlas(who,(3.45,-.2) if who=='ajra' else (3.94,.62)));im.image.alpha_mode='STRAIGHT'
    sk=M['skin'].data.uv_layers['face'].data;uv=np.empty(len(sk)*2,np.float32);sk.foreach_get('uv',uv);sk.foreach_set('uv',np.clip(uv,.004,.996));mp=t.nodes.new('ShaderNodeMapping');mp.name='FACE_MAP';mp.inputs['Scale'].default_value=(1/3,.5,1);mp.inputs['Location'].default_value=(0,.5,0);src=im.inputs[0].links[0].from_socket;t.links.new(src,mp.inputs[0]);t.links.new(mp.outputs[0],im.inputs[0])
    top=max((root.matrix_world@v.co).z for v in M['skin'].data.vertices);k=TARGET[who]/top;r.scale=(min(k,1.05),min(k,1.05),k);info[who]=(top,k);print(who,'skull top',top,'scale',k)
    r.data.pose_position='POSE'
    root.name=N+'_head'
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True);print('saved',os.path.getsize(OUT)/1e6,info)
